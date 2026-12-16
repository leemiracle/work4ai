# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-zh.md](README-zh.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



AgentTuning is a framework for enabling generalized agent abilities in Large Language Models (LLMs) through instruction tuning using agent interaction trajectories. The system represents the first attempt to enhance LLMs' capabilities to act as agents for complex tasks while maintaining their general language understanding abilities.

The repository implements a complete pipeline for dataset creation, model training, evaluation, and deployment of agent-enhanced language models. AgentTuning addresses the gap between open-source models and commercial ones like GPT-3.5 and GPT-4 when they function as agents that can plan, utilize tools, and execute complex tasks.

For specific aspects of the system, refer to the following wiki pages:
- For dataset construction details, see [AgentInstruct Dataset](#2)
- For model architecture and training methodology, see [AgentLM Models](#3)
- For evaluation methodology and benchmarks, see [Evaluation Framework](#4)
- For deployment instructions and configurations, see [Deployment](#5)

## Key Components

The AgentTuning system consists of three primary components:

1. **AgentTuning Method**: The instruction tuning methodology that enhances agent capabilities without compromising general language abilities
2. **AgentInstruct Dataset**: A curated dataset of 1,866 high-quality agent interaction trajectories across 6 diverse tasks
3. **AgentLM Models**: Llama-2 models fine-tuned using the AgentTuning method, available in 7B, 13B, and 70B parameter versions

### System Architecture

The following diagram illustrates the high-level architecture of the AgentTuning system:

```mermaid
graph TD
    subgraph "AgentTuning Framework"
        AT["AgentTuning Method"]
        AI["AgentInstruct Dataset<br>(THUDM/AgentInstruct)"]
        AL["AgentLM Models"]
    end
    
    subgraph "Model Variants"
        AL --> AL7["THUDM/agentlm-7b"]
        AL --> AL13["THUDM/agentlm-13b"]
        AL --> AL70["THUDM/agentlm-70b"]
    end
    
    subgraph "Evaluation Framework"
        EB["AgentBench.old/"]
        EH["eval_heldout/"]
        EG["eval_general/"]
    end
    
    subgraph "Deployment"
        TGI["text-generation-inference<br>(docker/*.yml)"]
    end
    
    AT -->|produces| AI
    AI -->|fine-tunes| AL
    SG["ShareGPT Dataset"] -->|mixed with| AI
    L2["Llama-2-chat"] -->|base model for| AL
    
    AL -->|evaluated on| EB
    AL -->|evaluated on| EH
    AL -->|evaluated on| EG
    
    AL -->|deployed via| TGI
    
    EB -->|held-in tasks| HI["alfworld/, webshop/, mind2web/,<br>knowledge_graph/, os/, database/"]
    EH -->|held-out tasks| HO["science-world/, miniwob++/,<br>hotpotQA/, rewoo/, webarena/"]
    EG -->|general tasks| GT["evaluate_mmlu_hf.py,<br>evaluate_gsm8k_tgi.py,<br>eval_mt_bench_tgi.py"]
```

Sources: [README.md:1-42](), [docs/index.html:1-305]()

## AgentInstruct Dataset

The AgentInstruct dataset is a meticulously curated collection of 1,866 high-quality agent interactions across 6 diverse task domains. These interactions follow the ReAct (Reasoning + Acting) prompting paradigm, providing detailed thought explanations for each action step.

### Dataset Composition and Construction

The dataset includes the following tasks:

| Task | Source | Instructions | Filtered Trajectories | Avg. Turns | Success Rate |
|------|--------|--------------|----------------------|------------|--------------|
| ALFWorld | Train split | 954 | 336 | 13.52 | 35.2% |
| WebShop | Train split | 1,485 | 351 | 3.68 | 23.6% |
| Mind2Web | Train split | 23,378 | 122 | 1.00 | 0.52% |
| Knowledge Graph | Train split | 2,501 | 324 | 6.04 | 13.0% |
| Operating System | Self-Instruct | 647 | 195 | 3.85 | 30.1% |
| Database | Self-Instruct & Task Deriv. | 6,376 | 538 | 2.06 | 8.4% |
| **Total** | - | **35,341** | **1,866** | **5.24** | **5.28%** |

The dataset creation process follows a three-stage pipeline:

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        IG["Instruction Generation"]
        TI["Trajectory Interaction"]
        TF["Trajectory Filtering"]
    end
    
    subgraph "AgentInstruct Tasks"
        ALF["ALFWorld (336)"]
        WS["WebShop (351)"]
        MW["Mind2Web (122)"]
        KG["Knowledge Graph (324)"]
        OS["Operating System (195)"]
        DB["Database (538)"]
    end
    
    IG --> TI
    TI --> TF
    TF --> AI["THUDM/AgentInstruct<br>1,866 high-quality interactions"]
    
    ALF --> AI
    WS --> AI
    MW --> AI
    KG --> AI
    OS --> AI
    DB --> AI
    
    AI --> FT["Instruction Tuning"]
    SG["ShareGPT Dataset"] --> FT
    L2["Llama-2-chat"] --> FT
    
    FT --> AL["AgentLM Models<br>(THUDM/agentlm-*)"]
```

Sources: [README.md:18-27](), [docs/index.html:348-442]()

## AgentLM Models

The AgentLM models are produced by fine-tuning Llama-2-chat models using a mixture of the AgentInstruct dataset and ShareGPT dataset. The models maintain the conversation format of Llama-2-chat, with the system prompt fixed as `You are a helpful, respectful and honest assistant.`

### Model Variants

The models are available in three sizes:

| Model | Parameters | Huggingface Repository | Inference Port |
|-------|------------|------------------------|---------------|
| AgentLM-7B | 7 billion | THUDM/agentlm-7b | 30007 |
| AgentLM-13B | 13 billion | THUDM/agentlm-13b | 30013 |
| AgentLM-70B | 70 billion | THUDM/agentlm-70b | 30070 |

Sources: [README.md:29-41](), [docs/index.html:151-171]()

## Deployment and Runtime

The AgentLM models are deployed using Text-Generation-Inference (TGI), a high-performance serving solution for transformer models. The deployment architecture is configured using Docker Compose files in the `docker/` directory.

```mermaid
graph TD
    subgraph "Docker Deployment"
        DC["docker-compose -f docker/*.yml"] --> TGI7["TGI Server<br>THUDM/agentlm-7b<br>Port 30007"]
        DC --> TGI13["TGI Server<br>THUDM/agentlm-13b<br>Port 30013"]
        DC --> TGI70["TGI Server<br>THUDM/agentlm-70b<br>Port 30070"]
    end
    
    subgraph "GPU Allocation"
        TGI7 --> GPU1["Single GPU<br>CUDA_VISIBLE_DEVICES=0"]
        TGI13 --> GPU2["Single GPU<br>CUDA_VISIBLE_DEVICES=0"]
        TGI70 --> GPU3["Multiple GPUs<br>CUDA_VISIBLE_DEVICES=0,1,2,3"]
    end
    
    subgraph "Client Applications"
        EV["Evaluation Scripts<br>(eval_*/*)"]
        API["API Clients<br>(curl requests)"]
    end
    
    EV -->|"POST /generate"| TGI7
    EV -->|"POST /generate"| TGI13
    EV -->|"POST /generate"| TGI70
    
    API -->|"POST /generate"| TGI7
    API -->|"POST /generate"| TGI13
    API -->|"POST /generate"| TGI70
```

The API follows a standard request format:

```json
{
  "inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nHello! [/INST]",
  "parameters": {
    "temperature": 1.0
  }
}
```

Sources: [README.md:43-63](), [README.md:55-61]()

## Evaluation Framework

The evaluation framework consists of three categories of tasks:

1. **Held-in Tasks**: Six tasks from AgentBench that were included in the training data
   - ALFWorld, WebShop, Mind2Web, Knowledge Graph, Operating System, Database

2. **Held-out Tasks**: Six tasks not seen during training, to test generalization
   - SciWorld, MiniWoB++, HotpotQA, ReWOO, WebArena, Digital Card Game

3. **General Tasks**: Standard language understanding benchmarks
   - MMLU, GSM8k, MT-Bench

The evaluation code for held-in tasks is located in the `AgentBench.old/` directory, while code for held-out tasks is in `eval_heldout/` and general tasks in `eval_general/`.

### Evaluation Results Summary

The key findings from evaluations:
- AgentLM models significantly outperform Llama-2 counterparts on agent tasks
- AgentLM-70B shows 176% improvement over Llama-2-70B on held-out tasks
- Performance on general language tasks is maintained (±1% change)
- AgentLM-70B achieves performance comparable to GPT-3.5-turbo on held-out tasks

Sources: [README.md:67-140](), [docs/index.html:446-716]()

## Conclusion

AgentTuning represents a significant advancement in enabling generalized agent abilities for LLMs. By using a lightweight instruction-tuning approach with carefully filtered interaction trajectories, it produces models that excel in agent tasks while maintaining strong general language capabilities. The AgentInstruct dataset and AgentLM models provide valuable resources for researchers and developers working on agent-based applications.

Sources: [README.md:142-154](), [docs/index.html:719-797]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



## Purpose and Scope

This document introduces the core concepts of AgentTuning, a framework that enables generalized agent capabilities for Large Language Models (LLMs). We cover the key components, their relationships, and how they work together to enhance LLMs' ability to act as agents. For implementation details of each component, see the respective sections in [System Architecture](#1.2).

## Core Components

AgentTuning comprises three primary components that work together to create LLMs with enhanced agent capabilities:

```mermaid
graph TD
    subgraph "AgentTuning Framework"
        AT["AgentTuning Method"]
        AI["AgentInstruct Dataset"]
        AL["AgentLM Models"]
    end
    
    AT -->|"produces"| AI
    AI -->|"used to train"| AL
    SG["ShareGPT Dataset"] -->|"augments training"| AL
    L2["Llama-2-chat"] -->|"base model for"| AL
```

Sources: [README.md:9-10](), [README.md:18-34]()

### AgentTuning Method

AgentTuning represents the first attempt to instruction-tune LLMs using interaction trajectories across multiple agent tasks. The method enhances agent capabilities while maintaining general language abilities, and consists of several key stages:

```mermaid
flowchart LR
    subgraph "AgentTuning Method"
        IG["Instruction Generation"] --> TI["Trajectory Interaction"]
        TI --> TF["Trajectory Filtering"]
        TF --> FT["Instruction Tuning"]
    end
    
    subgraph "Data Sources"
        AB["AgentBench Tasks"] -->|"provides tasks"| IG
        SI["Self-Instruct"] -->|"provides tasks"| IG
        TD["Task Derivation"] -->|"provides tasks"| IG
    end
    
    AI["AgentInstruct Dataset"] -.->|"1,866 high-quality\ninteractions"| FT
    SG["ShareGPT Dataset"] -.->|"general instruction\nfollowing"| FT
    
    FT -->|"produces"| AL["AgentLM Models"]
```

Sources: [README.md:10](), [docs/index.html:215-249]()

### AgentInstruct Dataset

AgentInstruct is a meticulously curated dataset featuring 1,866 high-quality interactions designed to enhance AI agents across 6 diverse real-world tasks:

```mermaid
graph TD
    subgraph "AgentInstruct Dataset"
        AI["AgentInstruct\n1,866 high-quality interactions"]
    end
    
    subgraph "Task Domains"
        ALF["ALFWorld\n336 trajectories\n(Daily household routines)"]
        WS["WebShop\n351 trajectories\n(Online shopping)"]
        MW["Mind2Web\n122 trajectories\n(Web navigation)"]
        KG["Knowledge Graph\n324 trajectories\n(Graph operations)"]
        OS["Operating System\n195 trajectories\n(Command line operations)"]
        DB["Database\n538 trajectories\n(SQL operations)"]
    end
    
    ALF --> AI
    WS --> AI
    MW --> AI
    KG --> AI
    OS --> AI
    DB --> AI
```

Key characteristics of AgentInstruct:

- **Chain-of-Thought (CoT)**: Utilizes the ReAct approach, providing detailed thought explanations for each action
- **Diversity**: Spans 6 real-world scenarios, with interaction turns ranging from 5 to 35
- **Quality Control**: Trajectories are rigorously filtered using strict rewards to ensure high quality
- **Data Integrity**: Checks to avoid data leakage, ensuring dataset quality

Sources: [README.md:18-27](), [docs/index.html:360-441]()

### AgentLM Models

AgentLM models are produced by mixed training on the AgentInstruct dataset and ShareGPT dataset using Llama-2-chat series models as the base. The models follow the conversation format of Llama-2-chat, with the system prompt fixed as "You are a helpful, respectful and honest assistant."

```mermaid
graph TD
    subgraph "AgentLM Model Family"
        AL7["AgentLM-7B"]
        AL13["AgentLM-13B"]
        AL70["AgentLM-70B"]
    end
    
    subgraph "Base Models"
        L2_7B["Llama-2-7B-chat"]
        L2_13B["Llama-2-13B-chat"]
        L2_70B["Llama-2-70B-chat"]
    end
    
    subgraph "Training Process"
        FT["Fine-tuning with\nmixed dataset"]
    end
    
    AI["AgentInstruct Dataset"] --> FT
    SG["ShareGPT Dataset"] --> FT
    
    L2_7B --> FT --> AL7
    L2_13B --> FT --> AL13
    L2_70B --> FT --> AL70
```

Sources: [README.md:29-41]()

## Evaluation Framework

AgentLM models are evaluated on a comprehensive suite of tasks to assess both their agent capabilities and general language understanding abilities:

```mermaid
graph TD
    subgraph "Evaluation Framework"
        HI["Held-in Tasks\n(Seen during training)"]
        HO["Held-out Tasks\n(Unseen during training)"]
        GT["General Tasks\n(Language understanding)"]
    end
    
    HI --> ALF["ALFWorld"]
    HI --> WS["WebShop"]
    HI --> MW["Mind2Web"]
    HI --> KG["Knowledge Graph"]
    HI --> OS["Operating System"]
    HI --> DB["Database"]
    
    HO --> SW["SciWorld"]
    HO --> MWP["MiniWoB++"]
    HO --> HPQ["HotpotQA"]
    HO --> RW["ReWOO"]
    HO --> WA["WebArena"]
    HO --> DCG["Digital Card Game"]
    
    GT --> MMLU["MMLU\n(Knowledge)"]
    GT --> GSM["GSM8K\n(Math reasoning)"]
    GT --> MTB["MT-Bench\n(Conversation)"]
    
    subgraph "Models Evaluated"
        AL7["AgentLM-7B"]
        AL13["AgentLM-13B"]
        AL70["AgentLM-70B"]
    end
    
    AL7 --> EVAL["Evaluation Process"]
    AL13 --> EVAL
    AL70 --> EVAL
    
    EVAL --> HI
    EVAL --> HO
    EVAL --> GT
```

Sources: [README.md:66-140](), [docs/index.html:462-716]()

## Deployment Architecture

The models are deployed using Text-Generation-Inference (TGI) for efficient serving:

```mermaid
graph TD
    subgraph "Docker Deployment"
        DC["docker-compose"]
        TGI7["TGI Server\nAgentLM-7B\nPort 30007"]
        TGI13["TGI Server\nAgentLM-13B\nPort 30013"]
        TGI70["TGI Server\nAgentLM-70B\nPort 30070"]
    end
    
    DC -->|"starts"| TGI7
    DC -->|"starts"| TGI13
    DC -->|"starts"| TGI70
    
    subgraph "Client Applications"
        CURL["curl HTTP Requests"]
        EVAL["Evaluation Scripts"]
    end
    
    CURL -->|"sends prompt to"| TGI7
    CURL -->|"sends prompt to"| TGI13
    CURL -->|"sends prompt to"| TGI70
    
    EVAL -->|"evaluates"| TGI7
    EVAL -->|"evaluates"| TGI13
    EVAL -->|"evaluates"| TGI70
    
    YML7["agentlm-7b.yml"]-.->|"configures"| TGI7
    YML13["agentlm-13b.yml"]-.->|"configures"| TGI13
    YML70["agentlm-70b.yml"]-.->|"configures"| TGI70
```

Sources: [README.md:43-65]()

## Key Capabilities

### Enhanced Agent Abilities

The AgentTuning method significantly improves LLMs' agent capabilities across various dimensions:

| Capability | Description | Improvement Over Base Models |
|------------|-------------|------------------------------|
| Task Solving | Ability to complete complex, multi-step tasks | Up to 176% improvement on held-out tasks |
| Error Handling | Better recovery from failures and invalid actions | Significant reduction in repetition and invalid action errors |
| Tool Usage | More accurate use of tools and APIs | Better function calling and tool manipulation |
| Adaptability | Ability to adjust strategy after failures | More flexible problem-solving approaches |

Sources: [README.md:12-16](), [docs/index.html:722-752](), [docs/index.html:757-775]()

### Generalization to Unseen Tasks

A key strength of AgentLM models is their ability to generalize to agent tasks not seen during training, demonstrating that the models have acquired generalizable agent capabilities rather than just memorizing specific task patterns.

Sources: [README.md:10](), [docs/index.html:215-249]()

### Maintained General Language Abilities

Despite specialization in agent tasks, AgentLM models maintain strong performance on general language tasks, showing minimal regression (<1% for AgentLM-70B) compared to the base Llama-2 models.

Sources: [docs/index.html:659-716]()

This comprehensive overview of the key concepts in AgentTuning provides a foundation for understanding the system's architecture, components, and capabilities. For implementation details, see the other sections of this wiki.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



This page provides a high-level overview of the AgentTuning system architecture, explaining how the different components interact with each other. For specific details about the AgentInstruct dataset, see [AgentInstruct Dataset](#2), and for information about the AgentLM models, see [AgentLM Models](#3).

## Core System Components

The AgentTuning framework consists of three primary components:

1. **AgentTuning Method**: The methodology for enhancing agent capabilities in LLMs
2. **AgentInstruct Dataset**: A curated collection of high-quality agent interaction trajectories
3. **AgentLM Models**: The resulting fine-tuned models based on Llama-2

These components work together in a pipeline from data collection to model deployment and evaluation.

## Overall System Architecture

The following diagram illustrates the high-level architecture and workflow of the AgentTuning system:

```mermaid
graph TD
    subgraph "AgentTuning Framework"
        AT["AgentTuning Method"]
        AI["AgentInstruct Dataset<br>1,866 interactions"]
        MLT["Mixed Learning Training"]
        ALM["AgentLM Models"]
        
        AT --> AI
        AI --> MLT
        SGPT["ShareGPT Dataset"] --> MLT
        L2["Llama-2 Models"] --> MLT
        MLT --> ALM
    end
    
    subgraph "Model Variants"
        ALM --> AL7["AgentLM-7B"]
        ALM --> AL13["AgentLM-13B"]
        ALM --> AL70["AgentLM-70B"]
    end
    
    subgraph "Utilization"
        AL7 & AL13 & AL70 --> EVAL["Evaluation"]
        AL7 & AL13 & AL70 --> DEPLOY["Deployment (TGI)"]
        
        EVAL --> HI["Held-in Tasks<br>(AgentBench)"]
        EVAL --> HO["Held-out Tasks"]
        EVAL --> GT["General Tasks"]
    end
```

Sources: [README.md:9-11](), [README.md:18-27](), [README.md:30-41]()

## Data Processing Pipeline

The creation of the AgentInstruct dataset follows a three-stage process:

```mermaid
flowchart LR
    subgraph "Data Creation Process"
        IG["Instruction Generation"] --> TI["Trajectory Interaction"]
        TI --> TF["Trajectory Filtering"]
    end
    
    TF --> AI["AgentInstruct Dataset"]
    
    subgraph "Task Domains"
        AI --> ALF["ALFWorld<br>(Household Tasks)"]
        AI --> WS["WebShop<br>(Online Shopping)"]
        AI --> MW["Mind2Web<br>(Web Navigation)"]
        AI --> KG["Knowledge Graph<br>(Graph Operations)"]
        AI --> OS["Operating System<br>(Shell Commands)"]
        AI --> DB["Database<br>(SQL Operations)"]
    end
```

Sources: [README.md:18-27](), [docs/index.html:297-303]()

The dataset contains carefully filtered trajectories with detailed statistics:

| Task | Instructions | Filtered Trajectories | Avg Turns | Ratio |
|------|--------------|----------------------|-----------|-------|
| ALFWorld | 954 | 336 | 13.52 | 35.2% |
| WebShop | 1,485 | 351 | 3.68 | 23.6% |
| Mind2Web | 23,378 | 122 | 1.00 | 0.52% |
| Knowledge Graph | 2,501 | 324 | 6.04 | 13.0% |
| Operating System | 647 | 195 | 3.85 | 30.1% |
| Database | 6,376 | 538 | 2.06 | 8.44% |
| **Total** | **35,341** | **1,866** | **5.24** | **5.28%** |

Sources: [docs/index.html:360-442]()

## Model Training Architecture

The AgentLM models are produced through a mixed training approach, combining agent interaction data with general instruction data:

```mermaid
flowchart LR
    subgraph "Training Input"
        AI["AgentInstruct Dataset"] 
        SGPT["ShareGPT Dataset"]
    end
    
    subgraph "Base Models"
        L2["Llama-2 Models"]
        L2 --> L27["Llama-2-7B"]
        L2 --> L213["Llama-2-13B"]
        L2 --> L270["Llama-2-70B"]
    end
    
    subgraph "Training Process"
        L27 & AI & SGPT --> MT7["Mixed Training 7B"]
        L213 & AI & SGPT --> MT13["Mixed Training 13B"]
        L270 & AI & SGPT --> MT70["Mixed Training 70B"]
    end
    
    subgraph "Output Models"
        MT7 --> AL7["AgentLM-7B"]
        MT13 --> AL13["AgentLM-13B"]
        MT70 --> AL70["AgentLM-70B"]
    end
```

Sources: [README.md:30-41](), [docs/index.html:297-303]()

The models follow the Llama-2-chat conversation format with the system prompt:
```
You are a helpful, respectful and honest assistant.
```

Sources: [README.md:33]()

## Evaluation Framework

The evaluation framework is designed to assess both agent capabilities and general language abilities. The models are evaluated on three categories of tasks:

```mermaid
graph TD
    subgraph "Evaluation System Organization"
        AB["AgentBench.old/"] 
        EH["eval_heldout/"]
        EG["eval_general/"]
    end
    
    subgraph "Held-in Tasks"
        AB --> HI1["ALFWorld"]
        AB --> HI2["WebShop"]
        AB --> HI3["Mind2Web"]
        AB --> HI4["Knowledge Graph"]
        AB --> HI5["Operating System"]
        AB --> HI6["Database"]
    end
    
    subgraph "Held-out Tasks"
        EH --> HO1["SciWorld"]
        EH --> HO2["MiniWoB++"]
        EH --> HO3["HotpotQA"]
        EH --> HO4["ReWOO"]
        EH --> HO5["WebArena"]
        AB --> HO6["Digital Card Game<br>(Extend Split)"]
    end
    
    subgraph "General Tasks"
        EG --> GT1["MMLU"]
        EG --> GT2["GSM8k"]
        EG --> GT3["MT-Bench"]
    end
    
    subgraph "Models"
        AL["AgentLM Models"] --> AL7["AgentLM-7B"]
        AL --> AL13["AgentLM-13B"]
        AL --> AL70["AgentLM-70B"]
    end
    
    AL7 & AL13 & AL70 --> AB & EH & EG
```

Sources: [README.md:68-139]()

### Evaluation Framework Details

The evaluation consists of specific directories and scripts for different categories:

1. **Held-in Tasks**:
   - Located in `AgentBench.old` directory
   - Includes the 6 task domains used in training

2. **Held-out Tasks**:
   - Located in `eval_heldout` directory with subdirectories:
     - `science-world` for SciWorld
     - `miniwob++` for MiniWoB++
     - `hotpotQA` for HotpotQA
     - `rewoo` for ReWOO
     - `webarena` for WebArena
   - Digital Card Game uses AgentBench's `Extend` split

3. **General Tasks**:
   - Located in `eval_general` directory with scripts:
     - `evaluate_mmlu_hf.py` for MMLU
     - `evaluate_gsm8k_tgi.py` for GSM8K
     - `eval_mt_bench_tgi.py` for MT-Bench

Sources: [README.md:72-139]()

## Deployment Architecture

The AgentLM models are deployed using Text Generation Inference (TGI) for efficient inference. The deployment is containerized with Docker:

```mermaid
graph TD
    subgraph "Docker Deployment"
        DC["docker/"] --> YML["Docker Compose Files"]
        YML --> Y7["agentlm-7b.yml"]
        YML --> Y13["agentlm-13b.yml"]
        YML --> Y70["agentlm-70b.yml"]
    end
    
    subgraph "TGI Servers"
        Y7 --> T7["TGI Server<br>Port 30007"]
        Y13 --> T13["TGI Server<br>Port 30013"]
        Y70 --> T70["TGI Server<br>Port 30070"]
    end
    
    subgraph "Model Sources"
        T7 --> M7["THUDM/agentlm-7b"]
        T13 --> M13["THUDM/agentlm-13b"]
        T70 --> M70["THUDM/agentlm-70b"]
    end
    
    subgraph "GPU Allocation"
        T7 --> G7["Single GPU<br>CUDA Device 0"]
        T13 --> G13["Single GPU<br>CUDA Device 0"]
        T70 --> G70["Multiple GPUs<br>CUDA Device 0,1,2,3"]
    end
    
    subgraph "Client Interface"
        T7 & T13 & T70 --> API["HTTP API"]
        API --> EVAL["Evaluation Scripts"]
        API --> CLI["Client Applications"]
    end
```

Sources: [README.md:44-66]()

### Deployment Workflow

The deployment process involves:

1. Starting the TGI server using Docker Compose:
   ```bash
   cd docker
   docker compose -f agentlm-70b.yml up
   ```

2. Accessing the model through the HTTP API:
   ```bash
   curl 127.0.0.1:30070/generate \
       -X POST \
       -H 'Content-Type: application/json' \
       -d '{"inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nHello! [/INST]", "parameters":{"temperature": 1.0}}'
   ```

3. The API returns generated text from the model:
   ```json
   {"generated_text":"Hello! How can I help you today? "}
   ```

Sources: [README.md:49-63]()

## End-to-End System Flow

The complete system flow from data creation to evaluation is illustrated in the following sequence diagram:

```mermaid
sequenceDiagram
    participant DC as "Data Collection"
    participant DP as "Data Processing"
    participant MT as "Model Training"
    participant DEP as "Deployment"
    participant EV as "Evaluation"
    
    DC->>DP: Generate instructions for agent tasks
    DC->>DP: Create interaction trajectories with GPT-4
    DP->>DP: Filter trajectories based on quality
    DP->>MT: Provide AgentInstruct dataset (1,866 interactions)
    
    MT->>MT: Mix AgentInstruct with ShareGPT data
    MT->>MT: Fine-tune Llama-2 models (7B, 13B, 70B)
    MT->>DEP: Produce AgentLM models
    
    DEP->>DEP: Set up Docker containers
    DEP->>DEP: Start TGI servers on appropriate ports
    DEP->>EV: Make models available via HTTP API
    
    EV->>EV: Test on held-in tasks (AgentBench)
    EV->>EV: Test on held-out tasks
    EV->>EV: Test on general language tasks
    EV->>EV: Compile evaluation results
```

Sources: [README.md:1-154](), [docs/index.html:259-305]()

## Code to Component Mapping

This table maps high-level system components to their corresponding code locations:

| Component | Code Location | Description |
|-----------|---------------|-------------|
| AgentInstruct Dataset | [HuggingFace THUDM/AgentInstruct](https://huggingface.co/datasets/THUDM/AgentInstruct) | Dataset of 1,866 high-quality agent interactions |
| AgentLM-7B | [HuggingFace THUDM/agentlm-7b](https://huggingface.co/THUDM/agentlm-7b) | 7B parameter model fine-tuned with AgentTuning method |
| AgentLM-13B | [HuggingFace THUDM/agentlm-13b](https://huggingface.co/THUDM/agentlm-13b) | 13B parameter model fine-tuned with AgentTuning method |
| AgentLM-70B | [HuggingFace THUDM/agentlm-70b](https://huggingface.co/THUDM/agentlm-70b) | 70B parameter model fine-tuned with AgentTuning method |
| Held-in Evaluation | `AgentBench.old/` | Evaluation code for tasks included in training |
| Held-out Evaluation | `eval_heldout/` | Evaluation code for tasks not seen during training |
| General Evaluation | `eval_general/` | Evaluation code for general language abilities |
| Deployment | `docker/` | Docker configuration files for model deployment |

Sources: [README.md:27](), [README.md:36-41](), [README.md:73-86]()

---

# Page: AgentInstruct Dataset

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

# Page: Dataset Composition

# Dataset Composition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



This document provides a detailed overview of the AgentInstruct dataset composition used in the AgentTuning framework. It covers the various task domains included, their statistical breakdown, and how they collectively form the dataset used to train the AgentLM models. For information about the data collection process and filtering methodology, see [Data Collection Process](#2.2).

## Overview

AgentInstruct is a meticulously curated dataset featuring 1,866 high-quality interaction trajectories designed to enhance AI agent capabilities across 6 diverse real-world tasks. The dataset includes Chain-of-Thought reasoning through the implementation of [ReAct](http://arxiv.org/abs/2210.03629) methodology, offering detailed thought explanations for each action.

The dataset was assembled from multiple sources with a strong focus on quality over quantity, as evidenced by the rigorous filtering process (overall acceptance rate of only 5.28%).

```mermaid
graph TD
    AI["AgentInstruct Dataset<br>(1,866 trajectories)"] --> ALF["ALFWorld<br>Daily Household Tasks<br>336 trajectories"]
    AI --> WS["WebShop<br>Online Shopping<br>351 trajectories"]
    AI --> M2W["Mind2Web<br>Web Navigation<br>122 trajectories"]
    AI --> KG["Knowledge Graph<br>Graph Operations<br>324 trajectories"]
    AI --> OS["Operating System<br>Shell Commands<br>195 trajectories"]
    AI --> DB["Database<br>SQL Operations<br>538 trajectories"]
```

Sources: [README.md:17-25](), [docs/index.html:360-441]()

## Task Domains and Statistics

The AgentInstruct dataset spans 6 distinct task domains, each representing different types of agent interactions in various environments. Below is a detailed breakdown of each domain:

| Task | Instruction Source | # Instructions | # Filtered Trajectories | Avg # Turns | Acceptance Ratio |
|------|-------------------|----------------|------------------------|-------------|-----------------|
| ALFWorld | Train split | 954 | 336 | 13.52 | 35.2% |
| WebShop | Train split | 1,485 | 351 | 3.68 | 23.6% |
| Mind2Web | Train split | 23,378 | 122 | 1.00 | 0.52% |
| Knowledge Graph | Train split | 2,501 | 324 | 6.04 | 13.0% |
| Operating System | Self-Instruct | 647 | 195 | 3.85 | 30.1% |
| Database (Self-Instruct) | Self-Instruct | 1,074 | 178 | 2.13 | 16.6% |
| Database (Task Derivation) | Task Derivation | 5,302 | 360 | 2.03 | 6.79% |
| **Total** | - | **35,341** | **1,866** | **5.24** | **5.28%** |

Sources: [docs/index.html:360-441]()

### Distribution Visualization

The following diagram illustrates the distribution of filtered trajectories across task domains in the AgentInstruct dataset:

```mermaid
pie
    title "Distribution of Filtered Trajectories by Task Domain"
    "ALFWorld" : 336
    "WebShop" : 351
    "Mind2Web" : 122
    "Knowledge Graph" : 324
    "Operating System" : 195
    "Database" : 538
```

Sources: [docs/index.html:377-431]()

## Task Domain Details

### 1. ALFWorld

ALFWorld consists of household tasks simulating daily activities in indoor environments. These trajectories have the highest average number of turns (13.52) among all tasks, indicating more complex and extended interactions.

- **Source**: Train split from original ALFWorld dataset
- **Filtered Trajectories**: 336 out of 954 initial instructions (35.2% acceptance rate)
- **Average Turns**: 13.52 turns per trajectory
- **Nature of Tasks**: Navigation and interaction with household objects in simulated environments

Sources: [README.md:20-22](), [docs/index.html:377-384]()

### 2. WebShop

WebShop involves online shopping tasks where the agent must navigate product listings, assess options, and make purchase decisions based on user requirements.

- **Source**: Train split from original WebShop dataset
- **Filtered Trajectories**: 351 out of 1,485 initial instructions (23.6% acceptance rate)
- **Average Turns**: 3.68 turns per trajectory
- **Nature of Tasks**: E-commerce interaction, product selection, and purchasing

Sources: [docs/index.html:385-392]()

### 3. Mind2Web

Mind2Web represents web navigation tasks where agents interact with various websites to accomplish specific goals. This task has the lowest acceptance rate (0.52%), indicating a highly selective filtering process.

- **Source**: Train split from original Mind2Web dataset
- **Filtered Trajectories**: 122 out of 23,378 initial instructions (only 0.52% acceptance rate)
- **Average Turns**: 1.00 turn per trajectory
- **Nature of Tasks**: Web navigation and interaction across diverse websites

Sources: [docs/index.html:393-400]()

### 4. Knowledge Graph

Knowledge Graph tasks involve graph operations, querying, and reasoning about relationships in structured data.

- **Source**: Train split from original Knowledge Graph dataset
- **Filtered Trajectories**: 324 out of 2,501 initial instructions (13.0% acceptance rate)
- **Average Turns**: 6.04 turns per trajectory
- **Nature of Tasks**: Graph operations, relationship queries, and knowledge reasoning

Sources: [docs/index.html:401-408]()

### 5. Operating System

Operating System tasks involve shell command operations and system management activities.

- **Source**: Self-Instruct methodology (not derived from existing datasets)
- **Filtered Trajectories**: 195 out of 647 initial instructions (30.1% acceptance rate)
- **Average Turns**: 3.85 turns per trajectory
- **Nature of Tasks**: Shell commands, file operations, system management

Sources: [docs/index.html:409-416]()

### 6. Database

Database tasks consist of SQL operations and database management activities. This domain stands out as it uses two different instruction sources:

#### Self-Instruct Source
- **Filtered Trajectories**: 178 out of 1,074 initial instructions (16.6% acceptance rate)
- **Average Turns**: 2.13 turns per trajectory

#### Task Derivation Source
- **Filtered Trajectories**: 360 out of 5,302 initial instructions (6.79% acceptance rate)
- **Average Turns**: 2.03 turns per trajectory

- **Combined Database Tasks**: 538 filtered trajectories (largest single task group)
- **Nature of Tasks**: SQL queries, database management, data retrieval and manipulation

Sources: [docs/index.html:417-431]()

## Filtering Process

The filtering process was a critical component in ensuring high-quality trajectories for the AgentInstruct dataset. The following diagram illustrates the journey from initial instructions to filtered trajectories:

```mermaid
flowchart LR
    subgraph "Instruction Generation"
        IG1["Train Split<br>Instructions<br>(ALFWorld, WebShop,<br>Mind2Web, KG)"]
        IG2["Self-Instruct<br>Instructions<br>(OS, Database)"]
        IG3["Task Derivation<br>Instructions<br>(Database)"]
    end
    
    subgraph "Processing Pipeline"
        TI["Trajectory<br>Interaction<br>35,341 total<br>instructions"]
        TF["Trajectory<br>Filtering<br>using strict<br>rewards"]
    end
    
    subgraph "Final Dataset"
        FD["AgentInstruct<br>1,866 high-quality<br>trajectories<br>(5.28% acceptance)"]
    end
    
    IG1 --> TI
    IG2 --> TI
    IG3 --> TI
    TI --> TF
    TF --> FD
```

Sources: [README.md:23-25](), [docs/index.html:432-439]()

## Quality Characteristics

The AgentInstruct dataset exhibits several key quality characteristics that distinguish it from other instruction-tuning datasets:

1. **Chain-of-Thought Reasoning**: Implements ReAct methodology to provide detailed reasoning for each action
2. **Diverse Task Domains**: Spans 6 distinct real-world scenarios with varying complexity
3. **Multi-turn Interactions**: Average of 5.24 turns per trajectory, with ALFWorld having the highest at 13.52 turns
4. **Rigorous Filtering**: Only 5.28% of initial instructions passed the quality filters
5. **Quality Assurance**: Checks performed to avoid data leakage and ensure dataset integrity

Sources: [README.md:20-25]()

## Integration with Training Pipeline

The AgentInstruct dataset integrates with ShareGPT data in the training pipeline to produce the AgentLM models, maintaining a balance between agent capabilities and general language abilities:

```mermaid
flowchart LR
    subgraph "Datasets"
        AI["AgentInstruct<br>1,866 trajectories<br>6 agent tasks"]
        SG["ShareGPT Dataset<br>General language<br>capabilities"]
    end
    
    subgraph "Base Model"
        L2["Llama-2-chat<br>7B/13B/70B variants"]
    end
    
    subgraph "Training"
        FT["Mixed Instruction<br>Tuning"]
    end
    
    subgraph "Result Models"
        ALM7["AgentLM-7B"]
        ALM13["AgentLM-13B"]
        ALM70["AgentLM-70B"]
    end
    
    AI --> FT
    SG --> FT
    L2 --> FT
    FT --> ALM7
    FT --> ALM13
    FT --> ALM70
```

Sources: [README.md:29-41]()

## Dataset Access

The AgentInstruct dataset has been publicly released and is available on the Hugging Face model hub for research and development purposes.

- Dataset Location: [🤗 Hugging Face Repo](https://huggingface.co/datasets/THUDM/AgentInstruct)

Sources: [README.md:27]()

---

# Page: Data Collection Process

# Data Collection Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



## Purpose and Scope

This document details the methodology used to create the AgentInstruct dataset, focusing on how interaction trajectories were collected, filtered, and processed. It covers the three-phase process: instruction generation, trajectory interaction, and trajectory filtering. For information about the dataset's composition and statistics, see [Dataset Composition](#2.1).

## Overview of the Data Collection Process

The AgentInstruct dataset creation follows a systematic pipeline designed to generate high-quality agent interaction data. The process starts with generating diverse instructions across six task domains, followed by executing these instructions to create interaction trajectories, and finally applying rigorous filtering to ensure only high-quality interactions are retained.

```mermaid
flowchart TD
    subgraph "AgentInstruct Data Collection Pipeline"
        IG["Instruction Generation"]
        TI["Trajectory Interaction"]
        TF["Trajectory Filtering"]
        
        IG -->|"35,341 Instructions"| TI
        TI -->|"Raw Trajectories"| TF
        TF -->|"1,866 High-quality Trajectories"| AD["AgentInstruct Dataset"]
    end
    
    subgraph "Instruction Sources"
        TS["Train Split"] -->|"ALFWorld, WebShop, Mind2Web, Knowledge Graph"| IG
        SI["Self-Instruct"] -->|"Operating System, Database"| IG
        TD["Task Derivation"] -->|"Database"| IG
    end
    
    subgraph "Quality Filters"
        RF["Reward-based Filtering"]
        SC["Success Criteria"]
        DL["Data Leakage Prevention"]
        
        RF --> TF
        SC --> TF
        DL --> TF
    end
```

Sources: README.md, docs/index.html

## Instruction Generation

The first phase involves collecting and generating instructions for agent tasks across six diverse domains. The instructions come from three primary sources:

1. **Train Splits**: For ALFWorld, WebShop, Mind2Web, and Knowledge Graph tasks, instructions are sourced from the training splits of existing datasets.

2. **Self-Instruct**: For Operating System and part of the Database tasks, instructions are generated using a self-instruct approach where GPT-4 is prompted to create diverse task instructions.

3. **Task Derivation**: For the remaining Database tasks, instructions are derived by systematically exploring the task space to cover various database operations.

```mermaid
flowchart LR
    subgraph "Instruction Generation Process"
        direction LR
        TS["Train Split Source"]
        SI["Self-Instruct Source"]
        TD["Task Derivation Source"]
        
        TS -->|"28,318 instructions"| IC["Instruction Collection"]
        SI -->|"1,721 instructions"| IC
        TD -->|"5,302 instructions"| IC
        
        IC -->|"Total: 35,341 instructions"| FI["Final Instructions"]
    end
    
    subgraph "Domain Distribution"
        ALF["ALFWorld\n954 instructions"]
        WS["WebShop\n1,485 instructions"]
        MW["Mind2Web\n23,378 instructions"]
        KG["Knowledge Graph\n2,501 instructions"]
        OS["Operating System\n647 instructions"]
        DB["Database\n6,376 instructions"]
        
        FI --> ALF
        FI --> WS
        FI --> MW
        FI --> KG
        FI --> OS
        FI --> DB
    end
```

Sources: README.md, docs/index.html

## Trajectory Interaction

In the second phase, the generated instructions are executed to create interaction trajectories. These trajectories capture the step-by-step reasoning and actions taken by an agent (GPT-4) to accomplish the tasks.

The trajectory interaction process follows the ReAct (Reasoning + Acting) methodology, where the agent provides:
1. **Thought**: Detailed reasoning about the current state and possible next actions
2. **Action**: The specific action to take
3. **Observation**: The result or feedback from the environment after taking the action

```mermaid
sequenceDiagram
    participant I as "Instruction"
    participant A as "Agent (GPT-4)"
    participant E as "Environment"
    participant T as "Trajectory"
    
    I->>A: Task instruction
    loop For each step
        A->>A: Generate thought
        A->>E: Execute action
        E->>A: Return observation
        A->>T: Record (thought, action, observation)
    end
    T->>T: Complete trajectory
```

The average number of turns (interaction steps) varies significantly across tasks, ranging from 1.00 for Mind2Web to 13.52 for ALFWorld, reflecting the varying complexity of different tasks.

Sources: README.md, docs/index.html

## Trajectory Filtering

The final phase applies strict filtering to ensure only high-quality trajectories are included in the dataset. This is critical as not all trajectories generated by GPT-4 are effective for learning.

```mermaid
flowchart TD
    subgraph "Trajectory Filtering Process"
        RT["Raw Trajectories"]
        RF["Reward-based Filtering"]
        SC["Success Criteria Verification"]
        DL["Data Leakage Prevention"]
        QC["Quality Check"]
        FT["Filtered Trajectories"]
        
        RT --> RF
        RF --> SC
        SC --> DL
        DL --> QC
        QC --> FT
    end
    
    subgraph "Filtering Statistics"
        ALF["ALFWorld\n954→336 (35.2%)"]
        WS["WebShop\n1,485→351 (23.6%)"]
        MW["Mind2Web\n23,378→122 (0.52%)"]
        KG["Knowledge Graph\n2,501→324 (13.0%)"]
        OS["Operating System\n647→195 (30.1%)"]
        DB["Database\n6,376→538 (8.4%)"]
        
        FT --> ALF
        FT --> WS
        FT --> MW
        FT --> KG
        FT --> OS
        FT --> DB
    end
```

The filtering process is particularly stringent, with acceptance rates varying drastically across tasks:
- ALFWorld: 35.2% accepted
- WebShop: 23.6% accepted
- Mind2Web: only 0.52% accepted
- Knowledge Graph: 13.0% accepted
- Operating System: 30.1% accepted
- Database: 8.4% accepted

Overall, only 5.28% of all trajectories (1,866 out of 35,341) passed the quality filters to be included in the final dataset.

Sources: README.md, docs/index.html

## Dataset Composition and Statistics

The final AgentInstruct dataset consists of 1,866 high-quality interaction trajectories across six diverse task domains. Each task domain represents a different aspect of agent capabilities:

| Task | Instruction Source | # Instructions | # Filtered Trajectories | Avg # Filtered Traj. Turns | Acceptance Ratio |
|------|-------------------|---------------|------------------------|---------------------------|-----------------|
| ALFWorld | Train split | 954 | 336 | 13.52 | 35.2% |
| WebShop | Train split | 1,485 | 351 | 3.68 | 23.6% |
| Mind2Web | Train split | 23,378 | 122 | 1.00 | 0.52% |
| Knowledge Graph | Train split | 2,501 | 324 | 6.04 | 13.0% |
| Operating System | Self-Instruct | 647 | 195 | 3.85 | 30.1% |
| Database (Self-Instruct) | Self-Instruct | 1,074 | 178 | 2.13 | 16.6% |
| Database (Task Deriv.) | Task Derivation | 5,302 | 360 | 2.03 | 6.79% |
| **AgentInstruct Total** | - | **35,341** | **1,866** | **5.24** | **5.28%** |

The diversity in both task domains and trajectory lengths ensures that the AgentInstruct dataset provides a comprehensive coverage of agent capabilities, from simple web interactions to complex household routines.

Sources: README.md, docs/index.html

## Quality Assurance Measures

Several quality assurance measures were implemented throughout the data collection process:

1. **Success-based Filtering**: Only trajectories that successfully complete the task are included.

2. **Reward-based Selection**: Trajectories are evaluated using reward metrics specific to each task.

3. **Data Leakage Prevention**: Rigorous checks ensure no test data from evaluation benchmarks is included in the training data.

4. **CoT Quality**: The dataset leverages the ReAct methodology to ensure detailed thought explanations accompany each action, providing rich learning signals.

5. **Diversity Assurance**: The inclusion of six diverse task domains ensures the dataset captures a wide range of agent capabilities.

```mermaid
flowchart LR
    subgraph "Quality Assurance Process"
        TR["Trajectory"]
        SC["Success Check"]
        RB["Reward-based Evaluation"]
        DL["Data Leakage Check"]
        CoT["CoT Quality Verification"]
        
        TR --> SC
        SC --> RB
        RB --> DL
        DL --> CoT
        CoT -->|"Pass"| FD["Final Dataset"]
        CoT -->|"Fail"| RJ["Rejected"]
    end
```

These quality assurance measures ensure that the AgentInstruct dataset contains only high-quality interaction trajectories that can effectively train LLMs to acquire generalized agent capabilities.

Sources: README.md, docs/index.html

## Integration with AgentTuning Framework

The AgentInstruct dataset produced through this data collection process is a critical component of the overall AgentTuning methodology, which enables generalized agent abilities for LLMs.

```mermaid
flowchart TD
    subgraph "AgentTuning Framework"
        direction LR
        AI["AgentInstruct Dataset\n1,866 high-quality trajectories"]
        SG["ShareGPT Dataset"]
        MT["Mixed Training"]
        LM["Llama-2 Base Models"]
        AL["AgentLM Models"]
        
        AI --> MT
        SG --> MT
        LM --> MT
        MT --> AL
    end
    
    subgraph "Evaluation Framework"
        direction LR
        HI["Held-in Tasks"]
        HO["Held-out Tasks"]
        GT["General Tasks"]
        
        AL --> HI
        AL --> HO
        AL --> GT
    end
```

The AgentInstruct dataset is combined with the ShareGPT dataset for training the AgentLM models, which are then evaluated on held-in tasks, held-out tasks, and general language tasks to assess both agent capabilities and general language understanding.

Sources: README.md, docs/index.html

---

# Page: AgentLM Models

# AgentLM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



## Purpose and Scope

This document describes the AgentLM models, which are instruction-tuned large language models (LLMs) specifically designed to enable generalized agent abilities while maintaining strong general language capabilities. AgentLM models are the product of the AgentTuning methodology applied to Llama-2 base models using the AgentInstruct dataset. For more information about the AgentTuning methodology and process, see [AgentTuning Overview](#1). For details on the AgentInstruct dataset, refer to [AgentInstruct Dataset](#2).

## Overview of AgentLM Models

AgentLM is a series of models produced by mixed training on the AgentInstruct dataset (containing agent interaction trajectories) and the ShareGPT dataset (containing general-domain instructions). Built on the Llama-2-chat series as base models, AgentLM follows the same conversation format but with enhanced agent capabilities.

```mermaid
graph TD
    subgraph "AgentLM Model Family"
        AL["AgentLM Models"]
        AL7["AgentLM-7B"]
        AL13["AgentLM-13B"]
        AL70["AgentLM-70B"]
        
        AL --> AL7
        AL --> AL13
        AL --> AL70
    end
    
    L2["Llama-2 Base Models"] --> AL
    
    subgraph "Training Data"
        AI["AgentInstruct Dataset"]
        SG["ShareGPT Dataset"]
    end
    
    AI --> AL
    SG --> AL
    
    subgraph "Capabilities"
        AC["Agent Capabilities"]
        GC["General Language Capabilities"]
    end
    
    AL --> AC
    AL --> GC
```

Sources: [README.md:29-41]()

## Model Variants and Specifications

AgentLM is available in three parameter sizes, each representing different computational requirements and capability levels:

| Model | Parameters | Hugging Face Repository | 
|-------|------------|-------------------------|
| AgentLM-7B | 7 billion | THUDM/agentlm-7b |
| AgentLM-13B | 13 billion | THUDM/agentlm-13b |
| AgentLM-70B | 70 billion | THUDM/agentlm-70b |

All models follow the conversation format of Llama-2-chat, with the system prompt fixed as:
```
You are a helpful, respectful and honest assistant.
```

Sources: [README.md:32-41]()

## Training Methodology

The AgentLM models are created using a hybrid instruction-tuning strategy that combines agent interaction trajectories with general domain instruction data:

```mermaid
flowchart LR
    subgraph "Base Model"
        L2["Llama-2-chat Series"]
    end
    
    subgraph "Training Data"
        AI["AgentInstruct
        1,866 high-quality
        agent interactions"]
        SG["ShareGPT Dataset
        General-domain
        instructions"]
    end
    
    subgraph "Mixed Training"
        MT["Instruction Tuning"]
    end
    
    subgraph "Output Models"
        AL7["AgentLM-7B"]
        AL13["AgentLM-13B"]
        AL70["AgentLM-70B"]
    end
    
    L2 --> MT
    AI --> MT
    SG --> MT
    
    MT --> AL7
    MT --> AL13
    MT --> AL70
```

The training approach involves:

1. Starting with pre-trained Llama-2-chat models (7B, 13B, and 70B versions)
2. Combining high-quality agent interaction trajectories from AgentInstruct (1,866 interactions across 6 diverse tasks)
3. Mixing these with general-domain instructions from the ShareGPT dataset
4. Fine-tuning using instruction tuning techniques to produce the final AgentLM models

This mixed training approach enables the models to develop enhanced agent capabilities without compromising their general language abilities.

Sources: [README.md:31-33]()

## Performance and Capabilities

AgentLM models demonstrate significant improvements over their Llama-2 base models on agent tasks while maintaining comparable performance on general language tasks.

### Agent Capabilities

The models were evaluated on two categories of agent tasks:

1. **Held-in Tasks** (tasks included in training data):
   - ALFWorld (household tasks)
   - WebShop (online shopping)
   - Mind2Web (web interaction)
   - Knowledge Graph (graph operations)
   - Operating System (OS commands)
   - Database (DB operations)

2. **Held-out Tasks** (tasks not seen during training):
   - SciWorld
   - MiniWoB++
   - WebArena
   - HotpotQA
   - ReWOO
   - Digital Card Game

```mermaid
graph TD
    subgraph "AgentLM Performance Domains"
        H["Agent Tasks"]
        G["General Tasks"]
        
        H --> HI["Held-in Tasks"]
        H --> HO["Held-out Tasks"]
        
        HI --> ALF["ALFWorld"]
        HI --> WS["WebShop"]
        HI --> MW["Mind2Web"]
        HI --> KG["Knowledge Graph"]
        HI --> OS["Operating System"]
        HI --> DB["Database"]
        
        HO --> SW["SciWorld"]
        HO --> MWP["MiniWoB++"]
        HO --> WA["WebArena"]
        HO --> HPQ["HotpotQA"]
        HO --> RW["ReWOO"]
        HO --> DCG["Digital Card Game"]
        
        G --> MMLU["MMLU"]
        G --> HE["HumanEval"]
        G --> GSM["GSM8K"]
        G --> MTB["MT-Bench"]
    end
```

Performance highlights:
- AgentLM-70B achieves comparable performance to GPT-3.5-turbo on held-out agent tasks
- Models demonstrate significant improvements over baseline Llama-2 models, with AgentLM-70B showing a 176% improvement on held-out tasks
- The enhanced agent capabilities come with minimal impact on general language abilities

Sources: [README.md:12-16](), [docs/index.html:459-716]()

### General Language Capabilities

AgentLM models maintain strong performance on general language tasks, including:
- MMLU (multiple-choice questions)
- HumanEval (code generation)
- GSM8K (mathematical reasoning)
- MT-Bench (multi-turn conversations)

The AgentLM-70B model shows a slight 1% improvement in overall general task performance compared to Llama-2-70B-chat, demonstrating that the agent capabilities are gained without compromising general language abilities.

Sources: [docs/index.html:659-716]()

## Deployment and Usage

AgentLM models can be deployed using Text-Generation-Inference (TGI), which accelerates the inference process.

```mermaid
graph TD
    subgraph "Docker Deployment"
        DC["Docker Compose"]
        TGI7["TGI Server for AgentLM-7B
        Port: 30007"]
        TGI13["TGI Server for AgentLM-13B
        Port: 30013"]
        TGI70["TGI Server for AgentLM-70B
        Port: 30070"]
    end
    
    subgraph "GPU Resources"
        GPU7["GPU for 7B
        Single device"]
        GPU13["GPU for 13B
        Single device"]
        GPU70["GPU for 70B
        Multiple devices"]
    end
    
    subgraph "Client Interface"
        API["HTTP API
        /generate endpoint"]
    end
    
    DC --> TGI7
    DC --> TGI13
    DC --> TGI70
    
    TGI7 --> GPU7
    TGI13 --> GPU13
    TGI70 --> GPU70
    
    TGI7 --> API
    TGI13 --> API
    TGI70 --> API
```

### Deployment Steps:

1. Navigate to the docker directory:
   ```bash
   cd docker
   ```

2. Start the desired model instance using Docker Compose:
   ```bash
   docker compose -f agentlm-70b.yml up
   ```

3. After successful startup, the model is accessible via HTTP API:
   ```bash
   curl 127.0.0.1:30070/generate \
       -X POST \
       -H 'Content-Type: application/json' \
       -d '{"inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nHello! [/INST]", "parameters":{"temperature": 1.0}}'
   ```

The deployment uses specific ports for each model size:
- AgentLM-7B: Port 30007
- AgentLM-13B: Port 30013
- AgentLM-70B: Port 30070

Sources: [README.md:43-63]()

## Using AgentLM in Evaluation

AgentLM models can be evaluated on various tasks using the provided evaluation scripts:

### For Held-in Tasks:
These tasks are evaluated using the AgentBench framework, with evaluation code located in the AgentBench.old directory.

### For Held-out Tasks:
Each held-out task has specific evaluation scripts located in the eval_heldout directory.

### For General Tasks:

1. **MMLU Evaluation**:
   ```bash
   python eval_general/evaluate_mmlu_hf.py -c THUDM/AgentLM-70b
   ```

2. **GSM8K Evaluation**:
   ```bash
   python eval_general/evaluate_gsm8k_tgi.py --port 30070
   ```

3. **MT-Bench Evaluation**:
   ```bash
   python eval_general/eval_mt_bench_tgi.py --host 127.0.0.1 --port 30070 --model-id agentlm-70b
   ```

Sources: [README.md:67-140]()

## Comparison with Other Models

```mermaid
graph LR
    subgraph "Model Families"
        L["Llama-2 Models"]
        AL["AgentLM Models"]
        GPT["OpenAI Models"]
    end
    
    subgraph "Agent Capabilities"
        HIT["Held-in Tasks"]
        HOT["Held-out Tasks"]
    end
    
    subgraph "General Capabilities"
        GT["General Tasks"]
    end
    
    L -.->|"Weak"| HIT
    L -.->|"Weak"| HOT
    L -->|"Strong"| GT
    
    AL -->|"Strong"| HIT
    AL -->|"Moderate to Strong"| HOT
    AL -->|"Strong"| GT
    
    GPT -->|"Strong"| HIT
    GPT -->|"Strong"| HOT
    GPT -->|"Strong"| GT
```

AgentLM models demonstrate significant advantages over the base Llama-2 models for agent tasks:

- On held-in tasks, AgentLM-70B (2.55 overall score) approaches GPT-4 (2.75) and significantly outperforms Llama-2-70B-chat (0.27)
- On held-out tasks, AgentLM-70B (1.40) approaches GPT-3.5-turbo (1.49) and greatly outperforms Llama-2-70B-chat (0.51)
- On general tasks, AgentLM-70B (0.96) slightly outperforms Llama-2-70B-chat (0.95), showing no degradation in general capabilities

The 70B variant demonstrates the strongest performance, but even the smaller 7B and 13B variants show substantial improvements in agent capabilities compared to their Llama-2 counterparts, making them efficient alternatives for resource-constrained environments.

Sources: [docs/index.html:459-716]()

## Key Achievements and Limitations

### Achievements:
- Successfully enables generalized agent abilities in open-source LLMs
- Demonstrates robust generalization to unseen agent tasks
- Maintains strong general language capabilities
- Provides an open alternative to commercial LLMs for agent tasks

### Limitations:
- Still a gap between AgentLM-70B and GPT-4 on complex agent tasks
- Requires significant computational resources for the 70B model variant
- The AgentInstruct dataset, while high-quality, is relatively small (1,866 interactions)

Sources: [README.md:10-16](), [docs/index.html:216-248]()

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



This page details the different AgentLM model variants available in the AgentTuning framework, their specific characteristics, performance profiles, and deployment considerations. For information about how these models were trained, see [Training Methodology](#3.2).

## Overview

The AgentLM family consists of three model variants with different parameter counts, all derived from Llama-2-chat models through instruction tuning with the AgentInstruct dataset and ShareGPT dataset. All models follow the same conversation format as Llama-2-chat with a consistent system prompt: "You are a helpful, respectful and honest assistant."

```mermaid
graph TD
    subgraph "AgentLM Model Family"
        AL7["AgentLM-7B"]
        AL13["AgentLM-13B"]
        AL70["AgentLM-70B"]
    end
    
    subgraph "Base Architecture"
        L2_7B["Llama-2-7B-Chat"]
        L2_13B["Llama-2-13B-Chat"]
        L2_70B["Llama-2-70B-Chat"]
    end
    
    L2_7B --> AL7
    L2_13B --> AL13
    L2_70B --> AL70
    
    subgraph "Hugging Face Models"
        HF7["THUDM/agentlm-7b"]
        HF13["THUDM/agentlm-13b"]
        HF70["THUDM/agentlm-70b"]
    end
    
    AL7 --> HF7
    AL13 --> HF13
    AL70 --> HF70
```

Sources: [README.md:30-41]()

## Parameter Sizes and Hardware Requirements

Each model variant has different memory requirements that determine the hardware needed for inference:

| Model | Parameters | Approx. Disk Size | Min GPU Memory | Recommended Hardware |
|-------|------------|-------------------|----------------|----------------------|
| AgentLM-7B | 7 billion | 13 GB | 14 GB | Single GPU with ≥16GB VRAM |
| AgentLM-13B | 13 billion | 26 GB | 26 GB | Single GPU with ≥32GB VRAM |
| AgentLM-70B | 70 billion | 135 GB | 140 GB | Multiple GPUs (e.g., 4× A100 40GB) |

```mermaid
flowchart LR
    subgraph "Hardware Configuration for Inference"
        subgraph "AgentLM-7B"
            AL7["THUDM/agentlm-7b"] --> G7["Single GPU<br>CUDA Device 0<br>Port 30007"]
        end
        
        subgraph "AgentLM-13B"
            AL13["THUDM/agentlm-13b"] --> G13["Single GPU<br>CUDA Device 0<br>Port 30013"]
        end
        
        subgraph "AgentLM-70B"
            AL70["THUDM/agentlm-70b"] --> G70["Multiple GPUs<br>CUDA Devices 0,1,2,3<br>Port 30070"]
        end
    end
```

Sources: [README.md:45-52](), [README.md:57-62]()

## Performance Characteristics

### Held-in Tasks Performance

Performance on the six tasks included in AgentInstruct (higher is better):

| Task | AgentLM-7B | AgentLM-13B | AgentLM-70B | Llama-2-70B-chat | GPT-3.5-turbo |
|------|------------|-------------|-------------|------------------|---------------|
| ALFWorld | 84.0 | 76.0 | **86.0** | 6.0 | 14.0 |
| WebShop | 63.6 | **70.8** | 64.9 | 1.5 | 67.2 |
| Mind2Web | 6.4 | 8.4 | **13.5** | 0.2 | 15.7 |
| Knowledge Graph | 18.1 | 26.8 | **47.0** | 0.0 | 27.2 |
| Operating System | 17.4 | 18.1 | **21.5** | 9.0 | 32.6 |
| Database | 30.6 | 33.7 | **37.7** | 9.3 | 15.0 |
| **Overall Score** | 1.96 | 2.11 | **2.55** | 0.27 | 1.59 |

Sources: [README.md:12-16](), [docs/index.html:497-574]()

### Held-out Tasks Performance

Performance on unseen tasks, demonstrating generalization ability (higher is better):

| Task | AgentLM-7B | AgentLM-13B | AgentLM-70B | Llama-2-70B-chat | GPT-3.5-turbo |
|------|------------|-------------|-------------|------------------|---------------|
| SciWorld | 13.7 | 18.0 | **20.8** | 7.9 | 21.2 |
| MiniWoB++ | 28.9 | 31.1 | **60.7** | 0.7 | 66.7 |
| WebArena | 0.74 | 1.60 | **3.81** | 0.62 | 4.56 |
| HotpotQA | 22.3 | 29.6 | **41.6** | 37.5 | 37.4 |
| ReWOO | 50.9 | 55.7 | **66.0** | 55.1 | 71.0 |
| Digital Card Game | 7.0 | 2.5 | **23.5** | 5.0 | 24.5 |
| **Overall Score** | 0.67 | 0.78 | **1.40** | 0.51 | 1.49 |
| **Improvement** | +76% | +57% | +176% | - | - |

Sources: [docs/index.html:575-658]()

### General Tasks Performance

Performance on standard language benchmarks (higher is better):

| Task | AgentLM-7B | AgentLM-13B | AgentLM-70B | Llama-2-70B-chat | GPT-3.5-turbo |
|------|------------|-------------|-------------|------------------|---------------|
| MMLU | 48.7 | 53.6 | 59.5 | **62.1** | 70.0 |
| HumanEval | 15.4 | 14.8 | 28.7 | **30.8** | 48.1 |
| GSM8K | 24.6 | 32.4 | **59.7** | 54.7 | 57.1 |
| MT-Bench | 6.11 | 6.57 | **7.26** | 6.85 | 7.94 |
| **Overall Score** | 0.62 | 0.69 | **0.96** | 0.95 | 1.15 |
| **Change** | -1% | -7% | +1% | - | - |

Sources: [docs/index.html:659-716]()

## Model Selection Guide

This graph illustrates performance tradeoffs between models to guide selection:

```mermaid
graph TD
    subgraph "Model Selection Considerations"
        P["Performance Needs"]
        H["Hardware Constraints"]
        L["Latency Requirements"]
    end
    
    P --> P1["Highest Performance"]
    P --> P2["Balanced Performance"]
    P --> P3["Minimal Resources"]
    
    H --> H1["Multiple GPUs Available"]
    H --> H2["Single High-End GPU"]
    H --> H3["Single Consumer GPU"]
    
    L --> L1["Response Time Not Critical"]
    L --> L2["Fast Responses Needed"]
    
    P1 --> AgentLM70["AgentLM-70B"]
    H1 --> AgentLM70
    L1 --> AgentLM70
    
    P2 --> AgentLM13["AgentLM-13B"]
    H2 --> AgentLM13
    
    P3 --> AgentLM7["AgentLM-7B"]
    H3 --> AgentLM7
    L2 --> AgentLM7
```

Sources: [README.md:30-41](), [docs/index.html:497-716]()

Key observations:
- AgentLM-70B provides the best performance, approaching GPT-3.5-turbo on held-out tasks
- AgentLM-13B offers a balance between performance and resource requirements
- AgentLM-7B is suitable for development, testing, or deployment in resource-constrained environments
- All models maintain general language capabilities while significantly improving agent abilities

## Deployment with Text Generation Inference

AgentLM models are designed to be deployed using Hugging Face's Text-Generation-Inference (TGI) service, which provides optimized inference for large language models.

```mermaid
flowchart TD
    subgraph "Docker-based Deployment"
        DC["Docker Compose Files"]
        DC --> DC7["agentlm-7b.yml"]
        DC --> DC13["agentlm-13b.yml"]
        DC --> DC70["agentlm-70b.yml"]
        
        DC7 --> TGI7["TGI Server<br>Port: 30007"]
        DC13 --> TGI13["TGI Server<br>Port: 30013"]
        DC70 --> TGI70["TGI Server<br>Port: 30070"]
        
        TGI7 --> API7["REST API Endpoint<br>/generate"]
        TGI13 --> API13["REST API Endpoint<br>/generate"]
        TGI70 --> API70["REST API Endpoint<br>/generate"]
        
        CLIENT["Client Application"] --> REQ["HTTP POST Request<br>with prompt and parameters"]
        REQ --> API7
        REQ --> API13
        REQ --> API70
    end
```

Sample request format:
```
curl 127.0.0.1:30070/generate \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{"inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nHello! [/INST]", "parameters":{"temperature": 1.0}}'
```

Sources: [README.md:43-63]()

## Common Error Types Across Model Variants

Based on error analysis of the models, different variants exhibit different error patterns:

| Error Type | AgentLM-7B | AgentLM-13B | AgentLM-70B | Llama-2-70B |
|------------|------------|-------------|-------------|-------------|
| Invalid Actions | Moderate | Low | Very Low | High |
| Repeated Generations | Low | Very Low | Very Low | High |
| Wrong Object References | Moderate | Low | Very Low | High |
| Hallucination | Moderate | Moderate | Low | High |

AgentLM-70B exhibits the fewest errors across all categories, particularly in eliminating basic errors like invalid actions and repetition, which are common in the base Llama-2 models.

Sources: [docs/index.html:722-752]()

## Model Availability

All three model variants are available on the Hugging Face model hub:

| Model | Hugging Face Repository |
|-------|-------------------------|
| AgentLM-7B | [THUDM/agentlm-7b](https://huggingface.co/THUDM/agentlm-7b) |
| AgentLM-13B | [THUDM/agentlm-13b](https://huggingface.co/THUDM/agentlm-13b) |
| AgentLM-70B | [THUDM/agentlm-70b](https://huggingface.co/THUDM/agentlm-70b) |

Sources: [README.md:36-41]()

---

# Page: Training Methodology

# Training Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



This document describes the fine-tuning methodology used to train the AgentLM models from the Llama-2 base models using the AgentInstruct dataset and ShareGPT dataset. It covers the data mixing strategy, training configuration, and optimization techniques employed to create models with enhanced agent capabilities while preserving general language abilities.

For information about the AgentInstruct dataset composition, see [AgentInstruct Dataset](#2) and [Dataset Composition](#2.1). For details about the specific model variants, see [Model Variants](#3.1).

## 1. Training Overview

AgentLM models are created by fine-tuning Llama-2-chat models on a mixture of agent interaction data (AgentInstruct) and general conversation data (ShareGPT). This hybrid instruction-tuning approach enables the models to develop agent capabilities without compromising their general language abilities.

```mermaid
flowchart LR
    subgraph "Data Sources"
        AI["AgentInstruct Dataset\n(1,866 high-quality\nagent interactions)"]
        SG["ShareGPT Dataset\n(general instructions)"]
    end
    
    subgraph "Base Model"
        L2["Llama-2-chat\n(7B/13B/70B)"]
    end
    
    subgraph "Training Process"
        MIX["Data Mixing Strategy"]
        FT["Instruction Fine-tuning"]
    end
    
    subgraph "Output Models"
        A7["AgentLM-7B"]
        A13["AgentLM-13B"]
        A70["AgentLM-70B"]
    end
    
    AI --> MIX
    SG --> MIX
    MIX --> FT
    L2 --> FT
    FT --> A7
    FT --> A13
    FT --> A70
```

Sources: [README.md:30-34]()

## 2. Data Mixing Strategy

The training methodology employs a deliberate mixture of agent-specific interactions from AgentInstruct and general instruction-following data from ShareGPT. This balanced approach ensures the models develop specialized agent capabilities while maintaining their general language performance.

```mermaid
graph TD
    subgraph "Agent Task Data"
        ALF["ALFWorld\n(336 trajectories)"]
        WS["WebShop\n(351 trajectories)"]
        MW["Mind2Web\n(122 trajectories)"]
        KG["Knowledge Graph\n(324 trajectories)"]
        OS["Operating System\n(195 trajectories)"]
        DB["Database\n(538 trajectories)"]
    end
    
    subgraph "AgentInstruct"
        AD["Agent Domain\n(1,866 trajectories)"]
    end
    
    subgraph "ShareGPT"
        GD["General Domain\n(chat instructions)"]
    end
    
    subgraph "Training Data"
        TD["Mixed Training Data"]
    end
    
    ALF --> AD
    WS --> AD
    MW --> AD
    KG --> AD
    OS --> AD
    DB --> AD
    
    AD --> TD
    GD --> TD
```

Sources: [README.md:18-27](), [docs/index.html:360-441]()

## 3. Model Architecture and Input Format

AgentLM models preserve the Llama-2-chat architecture while being fine-tuned on the mixed instruction dataset. The models maintain the same conversation format as Llama-2-chat, which ensures compatibility with existing Llama-2 applications.

### 3.1 Conversation Format

The models follow the Llama-2-chat conversation format with a fixed system prompt:

```
[INST] <<SYS>>
You are a helpful, respectful and honest assistant.
<</SYS>>

{user message} [/INST]

{model response}
```

This consistent format allows for seamless integration with existing Llama-2 conversation interfaces.

Sources: [README.md:33-34](), [README.md:56-62]()

## 4. Training Configuration

The training process involves fine-tuning the Llama-2-chat models on the mixed dataset of AgentInstruct and ShareGPT. This section describes the configuration used for training the models.

```mermaid
graph TD
    subgraph "Training Process"
        IT["Instruction Tuning"]
        L["Loss Function\n(next token prediction)"]
        O["Optimizer\n(AdamW)"]
    end
    
    subgraph "Base Models"
        L2_7B["Llama-2-chat-7B"]
        L2_13B["Llama-2-chat-13B"]
        L2_70B["Llama-2-chat-70B"]
    end
    
    subgraph "Mixed Dataset"
        AI["AgentInstruct\n(agent interactions)"]
        SG["ShareGPT\n(general instructions)"]
    end
    
    subgraph "Output Models"
        AL7["AgentLM-7B"]
        AL13["AgentLM-13B"]
        AL70["AgentLM-70B"]
    end
    
    AI --> IT
    SG --> IT
    
    L2_7B --> IT
    L2_13B --> IT
    L2_70B --> IT
    
    IT --- L
    IT --- O
    
    IT --> AL7
    IT --> AL13
    IT --> AL70
```

Sources: [README.md:30-41](), [docs/index.html:296-304]()

## 5. Training Outcomes and Performance

The AgentTuning methodology produces models that significantly outperform their base versions on agent tasks while maintaining comparable performance on general language tasks. The following table summarizes key improvements:

| Model Size | Improvement on Held-in Tasks | Improvement on Held-out Tasks | Impact on General Tasks |
|------------|------------------------------|-------------------------------|-------------------------|
| 7B         | Substantial improvement      | +76% overall                  | -1% overall            |
| 13B        | Substantial improvement      | +57% overall                  | -7% overall            |
| 70B        | Substantial improvement      | +176% overall                 | +1% overall            |

The AgentLM-70B model achieves performance comparable to GPT-3.5-turbo on unseen agent tasks, demonstrating generalized agent capabilities with minimal impact on general language performance.

Sources: [docs/index.html:462-716]()

## 6. Deployment for Training Evaluation

For evaluation during and after training, the models are deployed using Text-Generation-Inference (TGI) to accelerate the inference process. This allows for efficient assessment of the models' performance on various tasks.

```mermaid
graph TD
    subgraph "Deployment for Training Evaluation"
        TGI["Text-Generation-Inference"]
        DC["Docker Compose"]
    end
    
    subgraph "Model Variants"
        A7["AgentLM-7B\n(Port 30070)"]
        A13["AgentLM-13B\n(Port 30013)"]
        A70["AgentLM-70B\n(Port 30070)"]
    end
    
    subgraph "Evaluation Tasks"
        HI["Held-in Tasks\n(AgentBench)"]
        HO["Held-out Tasks\n(6 diverse tasks)"]
        GT["General Tasks\n(MMLU, GSM8k, MT-Bench)"]
    end
    
    DC --> TGI
    TGI --> A7
    TGI --> A13
    TGI --> A70
    
    A7 --> HI
    A7 --> HO
    A7 --> GT
    
    A13 --> HI
    A13 --> HO
    A13 --> GT
    
    A70 --> HI
    A70 --> HO
    A70 --> GT
```

Sources: [README.md:43-63](), [README.md:67-139]()

## 7. Key Training Insights

The training methodology employed in AgentTuning reveals several important insights:

1. The hybrid instruction-tuning approach effectively balances specialized agent capabilities and general language abilities.

2. Proper data filtering and quality control in AgentInstruct is crucial for successful fine-tuning, as evidenced by the strict filtering criteria applied to GPT-4 trajectories.

3. The largest model (70B) shows the most substantial improvement on held-out tasks (+176%), suggesting that larger models benefit more from agent-specific fine-tuning.

4. The training methodology reduces elementary mistakes (invalid actions, repetitions) that are common in the base Llama-2 models, as shown in error analysis.

Sources: [docs/index.html:722-752](), [docs/index.html:462-716]()

## 8. Conclusion

The AgentTuning training methodology successfully enhances Llama-2 models' agent capabilities through a balanced approach to instruction fine-tuning. By combining high-quality agent interaction data with general instruction data, the resulting AgentLM models demonstrate robust generalization to unseen agent tasks while maintaining their general language abilities. This methodology provides a blueprint for developing effective agent-capable language models without requiring extensive computational resources beyond those needed for standard fine-tuning.

Sources: [README.md:10-16](), [docs/index.html:215-249]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentBench.old/readme-zh.md](AgentBench.old/readme-zh.md)
- [AgentBench.old/readme.md](AgentBench.old/readme.md)
- [README.md](README.md)

</details>



The Evaluation Framework in AgentTuning provides a comprehensive system for assessing agent capabilities across multiple domains. This framework is designed to evaluate how well the AgentLM models perform on various tasks, both those seen during training and completely new ones, while also ensuring they maintain strong general language abilities.

For information on the models being evaluated, see [AgentLM Models](#3), and for deployment instructions, see [Deployment](#5).

## Framework Overview

The evaluation framework consists of three distinct categories of tasks:

```mermaid
graph TD
    subgraph "AgentTuning Evaluation Framework"
        EF["Evaluation Framework"]
        EF --> HI["Held-in Tasks<br>(AgentBench)"]
        EF --> HO["Held-out Tasks<br>(Generalization)"]
        EF --> GL["General Tasks<br>(Language Capabilities)"]
        
        subgraph "Held-in Tasks"
            HI --> ALF["ALFWorld"]
            HI --> WS["WebShop"]
            HI --> MW["Mind2Web"]
            HI --> KG["Knowledge Graph"]
            HI --> OS["OS Interaction"]
            HI --> DB["Database"]
        end
        
        subgraph "Held-out Tasks"
            HO --> SW["SciWorld"]
            HO --> MWP["MiniWoB++"]
            HO --> HPQ["HotpotQA"]
            HO --> RW["ReWOO"]
            HO --> WA["WebArena"]
            HO --> DCG["Digital Card Game"]
        end
        
        subgraph "General Tasks"
            GL --> MMLU["MMLU<br>(Knowledge)"]
            GL --> GSM["GSM8K<br>(Math)"]
            GL --> MTB["MT-Bench<br>(Conversation)"]
        end
    end
```

Sources: [README.md:68-117](). [AgentBench.old/readme.md:16-25]().

## Evaluation Components

The evaluation framework uses several components to facilitate testing across diverse environments:

```mermaid
flowchart TB
    subgraph "Evaluation System"
        ES["evaluate.py Script"]
        AG["Agent Configuration"]
        TC["Task Configuration"]
        WK["Workers"]
    end
    
    subgraph "Infrastructure"
        TGI["Text Generation Inference"]
        DC["Docker Containers"]
    end
    
    subgraph "Models"
        AL7["AgentLM-7B"]
        AL13["AgentLM-13B"]
        AL70["AgentLM-70B"]
    end
    
    AL7 --> TGI
    AL13 --> TGI
    AL70 --> TGI
    
    TGI --> AG
    
    AG --> ES
    TC --> ES
    WK --> ES
    
    ES --> DC
    ES --> RT["Results JSON"]
```

Sources: [README.md:43-65](). [AgentBench.old/readme.md:89-105]().

## Held-in Tasks

Held-in tasks are those that were included in the AgentInstruct dataset used for training the models. These tasks are sourced from AgentBench, an agent evaluation benchmark.

### Task Descriptions

| Task | Description | Environment |
|------|-------------|------------|
| ALFWorld | Text-based household tasks in simulated environments | Docker container |
| WebShop | E-commerce product search and purchasing | Docker container |
| Mind2Web | Web browsing and interaction tasks | Docker container |
| Knowledge Graph | Query and reasoning over Freebase knowledge graph | Virtuoso SPARQL endpoint |
| OS Interaction | File system and terminal operations | Custom Docker images |
| Database | SQL query and database management | MySQL container |

### Setup and Configuration

Each task requires specific setup steps:

1. **Docker-based tasks** (ALFWorld, WebShop, Mind2Web):
   ```bash
   docker pull learningrate/agentbench-alfworld
   docker pull learningrate/agentbench-webshop
   docker pull learningrate/agentbench-mind2web
   ```

2. **OS Interaction**:
   ```bash
   pip install -r src/tasks/os_interaction/requirements.txt
   python src/tasks/os_interaction/images.py build -c configs/tasks/os_interaction/std.yaml -r .
   ```

3. **Database**:
   ```bash
   pip install -r src/tasks/dbbench/requirements.txt
   ```

4. **Knowledge Graph**:
   ```bash
   pip install -r src/tasks/knowledgegraph/requirements.txt
   ```
   (Requires access to a Virtuoso SPARQL endpoint)

Sources: [README.md:70-82](). [AgentBench.old/readme.md:15-88]().

## Held-out Tasks

Held-out tasks are used to evaluate the model's ability to generalize to unseen agent scenarios. These tasks were not part of the training data.

### Task Descriptions

| Task | Description | Source |
|------|-------------|--------|
| SciWorld | Interactive science experiments | allenai/ScienceWorld |
| MiniWoB++ | Web-based micro-tasks | Farama-Foundation/miniwob-plusplus |
| HotpotQA | Multi-hop question answering | salesforce/BOLAA |
| ReWOO | Web search and operations | billxbf/ReWOO |
| WebArena | Web navigation and form completion | web-arena-x/webarena |
| Digital Card Game | Card game strategy | AgentBench (_Extend_ split) |

### Setup

For the Digital Card Game (part of the held-out tasks):
```bash
docker pull learningrate/agentbench-card_game
```

Other held-out tasks have specific setup instructions in their respective directories under `eval_heldout/`.

Sources: [README.md:76-86]().

## General Tasks

General tasks evaluate the model's fundamental language capabilities to ensure that agent specialization doesn't compromise general intelligence.

### Task Descriptions

| Task | Description | Capability Tested |
|------|-------------|-------------------|
| MMLU | Multi-task Language Understanding | Knowledge across 57 subjects |
| GSM8K | Grade School Math problems | Mathematical reasoning |
| MT-Bench | Multi-turn benchmarking | Conversational ability |

### Setup and Execution

1. **MMLU**:
   ```bash
   cd data
   wget https://people.eecs.berkeley.edu/~hendrycks/data.tar
   tar xf data.tar
   cd ..
   python eval_general/evaluate_mmlu_hf.py -c THUDM/AgentLM-70b
   ```

2. **GSM8K**:
   ```bash
   python eval_general/evaluate_gsm8k_tgi.py --port 30070
   ```

3. **MT-Bench**:
   ```bash
   git clone https://github.com/lm-sys/FastChat.git
   pip install -e FastChat
   python eval_general/eval_mt_bench_tgi.py --host 127.0.0.1 --port 30070 --model-id agentlm-70b
   cd FastChat/fastchat/llm_judge
   OPENAI_API_KEY=<your-api-key> python gen_judgment.py --model-list agentlm-70b --parallel <number-of-concurrent-requests>
   ```

Sources: [README.md:88-139]().

## Evaluation Workflow

The evaluation process follows this workflow:

```mermaid
sequenceDiagram
    participant Model as AgentLM Model
    participant TGI as Text Generation Inference
    participant Eval as evaluate.py
    participant Task as Task Environment
    participant Results as results.json

    Model->>TGI: Deploy model
    Note over TGI: Running on specified ports
    
    Eval->>TGI: Send prompts
    TGI->>Model: Forward prompts
    Model->>TGI: Generate responses
    TGI->>Eval: Return completions
    
    Eval->>Task: Execute agent actions
    Task->>Eval: Return environment feedback
    
    Note over Eval,Task: Repeat until task completion
    
    Eval->>Results: Store evaluation metrics
    Note over Results: Stored in outputs/AgentLM-{size}/{timestamp}/{task}/
```

Sources: [README.md:43-65](). [AgentBench.old/readme.md:94-104]().

## Running Evaluations

To evaluate any of the AgentLM models on all tasks, use the provided shell scripts:

```bash
bash eval/AgentLM-7b-eval-all.sh
bash eval/AgentLM-13b-eval-all.sh
bash eval/AgentLM-70b-eval-all.sh
```

These scripts automatically run evaluations across all tasks and store results in structured JSON format.

### TGI Configuration

For faster evaluation, you can configure additional TGI endpoints:

1. Add more ports in your Docker Compose setup
2. Update the configuration in `/configs/agents/tgi_clients/AgentLM-{7b,13b,70b}.yaml`

This allows parallel processing of evaluation requests.

Sources: [AgentBench.old/readme.md:89-105]().

## Results and Analysis

After running evaluations, results are stored in:
```
outputs/AgentLM-{7b,13b,70b}/{timestamp}/{task}/results.json
```

These JSON files contain detailed performance metrics for each task, which can be used to:

1. Compare performance across model sizes
2. Analyze generalization capabilities
3. Identify strengths and weaknesses in specific domains
4. Benchmark against other agent models

The overall evaluation results presented in the paper demonstrate that AgentLM models show strong performance on both held-in and held-out tasks, indicating effective generalization of agent capabilities.

Sources: [README.md:12-16](). [AgentBench.old/readme.md:104-105]().

---

# Page: Held-in Tasks

# Held-in Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentBench.old/readme-zh.md](AgentBench.old/readme-zh.md)
- [AgentBench.old/readme.md](AgentBench.old/readme.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the "Held-in Tasks" used in the AgentTuning framework for evaluating AgentLM models. Held-in Tasks are the six evaluation tasks that were included in the training data, which means the models have been exposed to similar examples during the training phase. These tasks establish a baseline for agent capabilities that should be mastered by the models.

For information about tasks that were not included in the training data, see [Held-out Tasks](#4.2). For general language understanding evaluations, see [General Tasks](#4.3).

## Introduction to Held-in Tasks

Held-in Tasks are an essential component of the AgentTuning evaluation framework, selected from the AgentBench benchmark. These tasks represent diverse real-world scenarios that require agent-like capabilities such as reasoning, planning, and interaction with environments.

The evaluation results on these tasks provide insights into how well the models have learned from the training data and their ability to apply these learned behaviors to structured evaluation scenarios.

```mermaid
graph TD
    subgraph "AgentTuning Evaluation Framework"
        EB["AgentBench Evaluation"]
        HI["Held-in Tasks"]
        HO["Held-out Tasks"]
        GT["General Tasks"]
        
        EB --> HI
        EB --> HO
        EB --> GT
    end
    
    subgraph "Held-in Tasks"
        HI --> ALF["ALFWorld"]
        HI --> WS["WebShop"]
        HI --> MW["Mind2Web"]
        HI --> OS["Operating System"]
        HI --> DB["Database"]
        HI --> KG["Knowledge Graph"]
    end
    
    subgraph "Models"
        ALM["AgentLM Models"]
        ALM --> ALM7["AgentLM-7B"]
        ALM --> ALM13["AgentLM-13B"]
        ALM --> ALM70["AgentLM-70B"]
    end
    
    ALM -->|"evaluated on"| HI
```

Sources: [README.md:69-73]()

## Overview of the Six Held-in Tasks

The Held-in Tasks encompass six diverse domains that test different aspects of agent capabilities:

| Task | Domain | Capabilities Tested | Average Turns | Implementation |
|------|--------|---------------------|---------------|----------------|
| ALFWorld | Household | Text-based navigation, object manipulation | 10-20 | Docker-based |
| WebShop | E-commerce | Product search, comparison, purchasing | 8-15 | Docker-based |
| Mind2Web | Web Navigation | Website interaction, form completion | 5-15 | Docker-based |
| Operating System | OS Commands | File management, system operations | 5-10 | Python + Docker |
| Database | SQL | Query construction, database operations | 5-8 | MySQL Docker |
| Knowledge Graph | Semantic Queries | SPARQL queries, knowledge retrieval | 5-8 | Virtuoso Server |

These tasks were selected to cover a wide range of agent capabilities and represent common real-world scenarios where language models can assist users.

Sources: [README.md:20-25](), [AgentBench.old/readme.md:15-86]()

## Task Environment Implementation

Each Held-in Task is implemented as an isolated environment for evaluation. The integration between the language models and task environments follows this pipeline:

```mermaid
sequenceDiagram
    participant LM as "AgentLM Model"
    participant EP as "Evaluation Pipeline"
    participant TE as "Task Environment"
    
    Note over EP: Python evaluation code
    Note over TE: Docker containers<br>or local services
    
    EP->>LM: Send task instructions
    LM->>EP: Generate action/response
    EP->>TE: Execute action in environment
    TE->>EP: Return observation/feedback
    EP->>LM: Provide observation
    
    loop Until task completion
        LM->>EP: Generate next action
        EP->>TE: Execute action
        TE->>EP: Return observation
        EP->>LM: Provide observation
    end
    
    EP->>EP: Compute evaluation metrics
```

Sources: [AgentBench.old/readme.md:9-13](), [README.md:44-54]()

## Detailed Task Descriptions

### 1. ALFWorld

ALFWorld is a text-based household environment where agents navigate and manipulate objects to complete everyday tasks.

**Capabilities Tested:**
- Household navigation
- Object manipulation
- Sequential planning
- Goal-oriented reasoning

**Implementation:**
- Docker-based environment using `learningrate/agentbench-alfworld` image
- Text-based interactions with simulated household environments

Sources: [AgentBench.old/readme.md:21]()

### 2. WebShop

WebShop is an e-commerce simulation where agents search for products, compare options, and make purchasing decisions based on user requirements.

**Capabilities Tested:**
- Information filtering
- Product comparison
- Decision making
- Multi-step reasoning

**Implementation:**
- Docker-based environment using `learningrate/agentbench-webshop` image
- Simulated web interface for online shopping

Sources: [AgentBench.old/readme.md:22]()

### 3. Mind2Web

Mind2Web involves navigating and interacting with web interfaces to complete common web-based tasks.

**Capabilities Tested:**
- Web interface navigation
- Form filling
- Web element interaction
- Understanding web structures

**Implementation:**
- Docker-based environment using `learningrate/agentbench-mind2web` image
- Simulated web browser environment

Sources: [AgentBench.old/readme.md:23]()

### 4. Operating System

The OS Interaction task tests the agent's ability to use command-line interfaces and perform file system operations.

**Capabilities Tested:**
- File management
- System operation understanding
- Command syntax understanding
- Sequential command execution

**Implementation:**
- Custom Docker images built using the provided script
- Simulated Linux environment for command execution

```mermaid
graph TD
    subgraph "OS Task Environment"
        OS["OS_Interaction Task"]
        IC["Image Creator<br>images.py"]
        DE["Docker Environments"]
        EV["Evaluation Script<br>evaluate.py"]
        
        OS --> IC
        IC -->|"builds"| DE
        OS --> EV
        EV -->|"interacts with"| DE
    end
    
    subgraph "Configuration"
        CF["Task Config<br>configs/tasks/os_interaction/std.yaml"]
        AG["Agent Config<br>configs/agents/tgi_clients/*.yaml"]
        
        CF -->|"defines task"| EV
        AG -->|"defines model"| EV
    end
```

Sources: [AgentBench.old/readme.md:36-52]()

### 5. Database

The Database task evaluates the agent's ability to construct SQL queries and interact with database systems.

**Capabilities Tested:**
- SQL query construction
- Database schema understanding
- Data retrieval and manipulation
- Problem-solving with structured data

**Implementation:**
- MySQL Docker container
- Python evaluation framework with database connections

Sources: [AgentBench.old/readme.md:54-69]()

### 6. Knowledge Graph

The Knowledge Graph task tests the agent's ability to construct SPARQL queries for semantic knowledge retrieval.

**Capabilities Tested:**
- SPARQL query construction
- Knowledge graph navigation
- Semantic understanding
- Information retrieval

**Implementation:**
- Virtuoso server with Freebase knowledge graph
- Query execution and result evaluation

Sources: [AgentBench.old/readme.md:71-86]()

## Evaluation Methodology

The evaluation process for Held-in Tasks follows a standardized procedure:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        Init["Initialize Environment"]
        Task["Load Task Configuration"]
        Agent["Load Agent Configuration"]
        Run["Run Evaluation with Workers"]
        Results["Collect Results"]
        
        Init --> Task
        Task --> Agent
        Agent --> Run
        Run --> Results
    end
    
    subgraph "Task Configuration"
        TC["Task YAML Files<br>configs/tasks/*/std.yaml"]
    end
    
    subgraph "Agent Configuration"
        AC["Agent YAML Files<br>configs/agents/tgi_clients/*.yaml"]
    end
    
    subgraph "Result Analysis"
        RA["Results JSON<br>outputs/AgentLM-*/timestamp/*/results.json"]
    end
    
    TC -->|"defines"| Task
    AC -->|"defines"| Agent
    Results -->|"generates"| RA
```

The evaluation uses a worker-based approach to parallelize the assessment across multiple task instances, with results collected and stored in JSON format for analysis.

Sources: [AgentBench.old/readme.md:47-52](), [AgentBench.old/readme.md:97-105]()

## Running Evaluations

To evaluate AgentLM models on Held-in Tasks, follow these steps:

1. Set up TGI (Text Generation Inference) services for the model you want to evaluate (see [Deployment](#5))
2. Configure the model endpoints in the agent configuration files
3. Run the evaluation bash scripts for the desired model size:

```bash
# For AgentLM-7B
bash eval/AgentLM-7b-eval-all.sh

# For AgentLM-13B
bash eval/AgentLM-13b-eval-all.sh

# For AgentLM-70B
bash eval/AgentLM-70b-eval-all.sh
```

The evaluation results are stored in the `outputs` directory with the following structure:
```
outputs/
└── AgentLM-{size}/
    └── {timestamp}/
        └── {task_name}/
            └── results.json
```

Sources: [AgentBench.old/readme.md:97-105]()

## Performance Metrics

Each Held-in Task has specific evaluation metrics that measure different aspects of agent performance. The aggregated results provide an overall score for model performance on Held-in Tasks, as visualized in Figure 1 of the AgentTuning paper.

Common metrics across tasks include:
- Task completion rate
- Number of steps to completion
- Accuracy of actions
- Goal alignment

These metrics are calculated automatically by the evaluation scripts and stored in the results JSON files.

Sources: [README.md:14-16]()

## Relationship to AgentInstruct Dataset

The Held-in Tasks directly correspond to the six domains covered in the AgentInstruct dataset, which contains 1,866 high-quality interactions used for training the AgentLM models. This alignment allows for direct evaluation of how well the models have learned from the training data.

The AgentInstruct dataset includes detailed trajectories with ReAct-style reasoning (Chain-of-Thought with action steps), allowing the models to learn not just what actions to take but also how to reason through complex, multi-step tasks.

Sources: [README.md:18-25]()

---

# Page: Held-out Tasks

# Held-out Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentBench.old/readme-zh.md](AgentBench.old/readme-zh.md)
- [AgentBench.old/readme.md](AgentBench.old/readme.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document details the held-out tasks used to evaluate the generalization capabilities of AgentLM models. These tasks were deliberately excluded from the training data to assess how well the models can adapt to unseen agent environments. For information about tasks that were included in training, see [Held-in Tasks](#4.1). For general language evaluation tasks, see [General Tasks](#4.3).

## Overview

Held-out tasks serve as a critical benchmark for measuring the true generalization capabilities of agent models. While held-in tasks assess performance on familiar environments, held-out tasks evaluate whether models can transfer their agent abilities to entirely new contexts.

```mermaid
flowchart LR
    subgraph "Evaluation Framework"
        HI["Held-in Tasks\n(AgentBench)"]
        HO["Held-out Tasks\n(6 diverse environments)"]
        GT["General Tasks\n(MMLU, GSM8k, MT-Bench)"]
    end
    
    subgraph "Models"
        M["AgentLM Models\n7B, 13B, 70B"]
    end
    
    M -->|"Evaluated on"| HI
    M -->|"Evaluated on"| HO
    M -->|"Evaluated on"| GT
    
    HO -->|"Tests"| G["Generalization Ability"]
```

Sources: [README.md:68-87](). [AgentBench.old/readme.md:24-26]().

## Task Composition

The held-out evaluation suite comprises six diverse tasks from different domains:

| Task | Domain | Original Framework | Description |
|------|--------|-------------------|-------------|
| SciWorld | Scientific Reasoning | AllenAI's ScienceWorld | Text-based science environment with physics experiments |
| MiniWoB++ | Web Navigation | MiniWoB++ | Miniature web-based tasks requiring mouse/keyboard interaction |
| HotpotQA | Multi-hop Reasoning | BOLAA | Complex question answering requiring information synthesis |
| ReWOO | Tool Use | ReWOO | Testing tool use with reasoning and observation |
| WebArena | Web Browsing | WebArena | Complex web-based tasks in realistic websites |
| Digital Card Game | Game Strategy | AgentBench (Extend Split) | Strategic decision-making in a card game environment |

Sources: [README.md:77-86]().

## Task Architecture

The held-out tasks are structured to evaluate different aspects of agent capabilities:

```mermaid
graph TD
    subgraph "Held-out Tasks Evaluation"
        HO["Held-out Tasks"]
    end
    
    HO --> SW["SciWorld\n(Scientific Reasoning)"]
    HO --> MWP["MiniWoB++\n(Web Navigation)"]
    HO --> HQ["HotpotQA\n(Multi-hop QA)"]
    HO --> RW["ReWOO\n(Tool Use)"]
    HO --> WA["WebArena\n(Web Browsing)"]
    HO --> DCG["Digital Card Game\n(Strategy)"]
    
    subgraph "Evaluation Dimensions"
        R["Reasoning\nCapability"]
        T["Tool Use\nProficiency"]
        W["Web\nNavigation"]
        S["Strategic\nPlanning"]
        M["Multi-step\nDecision Making"]
    end
    
    SW --> R
    SW --> M
    MWP --> W
    MWP --> T
    HQ --> R
    RW --> T
    RW --> R
    WA --> W
    WA --> T
    DCG --> S
    DCG --> M
```

Sources: [README.md:77-86]().

## Individual Task Details

### 1. SciWorld

SciWorld (ScienceWorld) is a text-based environment that tests models' scientific reasoning and knowledge application in simulated physics experiments.

**Setup and Evaluation:**
The task is located in the `eval_heldout/science-world/` directory and uses AllenAI's ScienceWorld framework to create interactive science tasks.

```mermaid
sequenceDiagram
    participant A as "Agent (AgentLM)"
    participant S as "SciWorld Environment"
    
    A->>S: Observe initial state
    loop Task Completion
        S->>A: Present environment state
        A->>A: Reason about scientific principles
        A->>S: Execute action (e.g., "mix chemicals")
        S->>A: Return observation & feedback
    end
    S->>A: Task completion status
```

Sources: [README.md:81]().

### 2. MiniWoB++

MiniWoB++ (Mini World of Bits++) provides miniaturized web-based tasks that require mouse and keyboard interactions, testing the model's ability to navigate web interfaces.

**Setup and Evaluation:**
The task is implemented in the `eval_heldout/miniwob++/` directory using the Farama Foundation's MiniWoB++ framework.

```mermaid
sequenceDiagram
    participant A as "Agent (AgentLM)"
    participant W as "MiniWoB++ Environment"
    
    A->>W: Observe webpage
    loop Task Completion
        W->>A: Present DOM & visual elements
        A->>A: Parse DOM & determine action
        A->>W: Execute web action (click, type, etc.)
        W->>A: Return updated state
    end
    W->>A: Task completion status
```

Sources: [README.md:82]().

### 3. HotpotQA

HotpotQA evaluates multi-hop reasoning capabilities by requiring the model to synthesize information from multiple sources to answer complex questions.

**Setup and Evaluation:**
The task is implemented in the `eval_heldout/hotpotQA/` directory and uses the BOLAA framework.

```mermaid
sequenceDiagram
    participant A as "Agent (AgentLM)"
    participant H as "HotpotQA System"
    
    H->>A: Present complex question
    loop Information Gathering
        A->>A: Formulate sub-questions
        A->>H: Request information
        H->>A: Provide relevant passages
        A->>A: Synthesize information
    end
    A->>H: Submit final answer
    H->>A: Evaluation score
```

Sources: [README.md:83]().

### 4. ReWOO

ReWOO (Reasoning with Observation) tests the model's ability to use tools effectively while incorporating reasoning and observation.

**Setup and Evaluation:**
The task is implemented in the `eval_heldout/rewoo/` directory based on the ReWOO framework.

```mermaid
sequenceDiagram
    participant A as "Agent (AgentLM)"
    participant T as "Tool Environment"
    
    T->>A: Present task description
    loop Tool Usage
        A->>A: Reason about approach
        A->>T: Choose & use tool
        T->>A: Return tool output
        A->>A: Incorporate observation
    end
    A->>T: Submit solution
    T->>A: Evaluation result
```

Sources: [README.md:84]().

### 5. WebArena

WebArena provides complex web-based tasks in realistic website environments, requiring advanced web navigation and interaction skills.

**Setup and Evaluation:**
The task is implemented in the `eval_heldout/webarena/` directory using the WebArena framework.

```mermaid
sequenceDiagram
    participant A as "Agent (AgentLM)"
    participant W as "WebArena Environment"
    
    W->>A: Present task in web environment
    loop Website Navigation
        W->>A: Provide webpage state
        A->>A: Parse web elements & plan
        A->>W: Execute web action
        W->>A: Return updated webpage
    end
    W->>A: Task completion status
```

Sources: [README.md:85]().

### 6. Digital Card Game

The Digital Card Game task tests strategic planning and decision-making in a competitive game environment.

**Setup and Evaluation:**
This task is part of the AgentBench framework as an "Extend" split, available in the `AgentBench.old` directory.

```mermaid
sequenceDiagram
    participant A as "Agent (AgentLM)"
    participant G as "Card Game Environment"
    
    G->>A: Present game state
    loop Game Turns
        A->>A: Analyze game state
        A->>A: Plan strategic move
        A->>G: Execute card play
        G->>A: Return updated game state
    end
    G->>A: Game outcome
```

Sources: [README.md:86](). [AgentBench.old/readme.md:24-26]().

## Evaluation Framework Integration

The held-out tasks are integrated into the overall evaluation pipeline, with specific configurations for different model sizes.

```mermaid
graph TD
    subgraph "Held-out Tasks Evaluation Pipeline"
        C["Configuration"]
        E["Evaluation Scripts"]
        T["TGI Server\n(Text Generation Inference)"]
        M["AgentLM Models\n(7B, 13B, 70B)"]
        R["Results"]
    end
    
    C -->|"Configure task"| E
    M -->|"Deployed via"| T
    T -->|"Provides inference"| E
    E -->|"Run evaluation"| HO["Held-out Tasks"]
    HO -->|"Generate"| R
    
    subgraph "Task Setup"
        HO --> SW["SciWorld\n(science-world)"]
        HO --> MWP["MiniWoB++\n(miniwob++)"]
        HO --> HQ["HotpotQA\n(hotpotQA)"]
        HO --> RW["ReWOO\n(rewoo)"]
        HO --> WA["WebArena\n(webarena)"]
        HO --> DCG["Digital Card Game\n(AgentBench.old)"]
    end
    
    R -->|"Stored in"| O["outputs/AgentLM-{size}/{timestamp}/{task}/results.json"]
```

Sources: [README.md:77-86](). [AgentBench.old/readme.md:94-104]().

## Running Held-out Task Evaluations

To evaluate AgentLM models on held-out tasks, you need to:

1. Set up the required task environments (see each task's directory)
2. Configure TGI (Text Generation Inference) servers for model inference
3. Run the evaluation scripts

For the Digital Card Game task (part of AgentBench):

```bash
# Pull the required Docker image
docker pull learningrate/agentbench-card_game

# Run evaluation
bash eval/AgentLM-7b-eval-all.sh
bash eval/AgentLM-13b-eval-all.sh
bash eval/AgentLM-70b-eval-all.sh
```

Results will be stored in `outputs/AgentLM-{7b,13b,70b}/{timestamp}/{task}/results.json`.

Sources: [README.md:44-63](). [README.md:77-86](). [AgentBench.old/readme.md:24-26](). [AgentBench.old/readme.md:94-104]().

## Performance Metrics

The held-out tasks evaluation uses task-specific metrics to measure performance:

| Task | Primary Metrics |
|------|----------------|
| SciWorld | Task completion rate, step efficiency |
| MiniWoB++ | Success rate, completion time |
| HotpotQA | Answer accuracy, reasoning path quality |
| ReWOO | Tool use correctness, solution accuracy |
| WebArena | Task completion rate, navigation efficiency |
| Digital Card Game | Win rate, strategic decision quality |

These metrics are aggregated to calculate an overall held-out tasks score, which provides a comprehensive measure of the model's generalization capability across diverse agent environments.

Sources: [README.md:14-16](). [README.md:77-86]().

---

# Page: General Tasks

# General Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentBench.old/readme-zh.md](AgentBench.old/readme-zh.md)
- [AgentBench.old/readme.md](AgentBench.old/readme.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the general language understanding tasks used to evaluate the AgentLM models in the AgentTuning framework. Unlike held-in tasks [Held-in Tasks](#4.1) or held-out tasks [Held-out Tasks](#4.2) that focus on agent capabilities, general tasks evaluate the models' fundamental language capabilities to ensure that agent specialization doesn't compromise baseline linguistic abilities.

## Overview of General Tasks Evaluation

The general tasks evaluation framework in AgentTuning consists of three standardized benchmarks:

1. **MMLU (Massive Multitask Language Understanding)** - Evaluates knowledge and reasoning across diverse domains
2. **GSM8k (Grade School Math)** - Tests mathematical reasoning abilities
3. **MT-Bench (Multi-Turn Benchmark)** - Assesses conversational abilities in multi-turn dialogues

These evaluations help verify that AgentLM models maintain strong general capabilities while acquiring specialized agent skills.

```mermaid
flowchart TD
    subgraph "AgentTuning Evaluation Framework"
        subgraph "Agent Capabilities"
            HI["Held-in Tasks<br>AgentBench"]
            HO["Held-out Tasks<br>Novel Environments"]
        end
        
        subgraph "General Language Capabilities"
            GT["General Tasks"]
            GT --> MMLU["MMLU<br>57 subjects"]
            GT --> GSM["GSM8k<br>Math problem solving"]
            GT --> MTB["MT-Bench<br>Multi-turn conversation"]
        end
    end
    
    AL["AgentLM Models"] --> HI
    AL --> HO
    AL --> GT
```

Sources: [README.md:88-139]()

## MMLU (Massive Multitask Language Understanding)

MMLU is a comprehensive benchmark that evaluates models across 57 subjects spanning STEM, humanities, social sciences, and more. It tests both world knowledge and problem-solving abilities through multiple-choice questions.

### Setup and Evaluation

The MMLU evaluation process involves:

1. Downloading the 14,000 multiple-choice questions dataset
2. Running the evaluation script against an AgentLM model
3. Analyzing the results across subject categories

```mermaid
sequenceDiagram
    participant User
    participant Script as "evaluate_mmlu_hf.py"
    participant Model as "AgentLM Model"
    participant Data as "MMLU Dataset"
    
    User->>Script: Execute with model path
    Script->>Data: Load 57 subject categories
    loop For each subject
        Script->>Model: Submit multiple-choice questions
        Model->>Script: Return predicted answers
        Script->>Script: Calculate accuracy
    end
    Script->>User: Report results
```

### Implementation Details

To evaluate a model on MMLU:

1. Download the dataset to `./data` directory
2. Run the evaluation script with the model identifier:

```bash
python eval_general/evaluate_mmlu_hf.py -c THUDM/AgentLM-70b
```

Sources: [README.md:90-105]()

## GSM8k (Grade School Math)

GSM8k is a dataset of grade school math word problems designed to test a model's mathematical reasoning capabilities. The problems require multi-step reasoning and arithmetic operations.

### Setup and Evaluation

The GSM8k evaluation involves:

1. Setting up a Text Generation Inference (TGI) server for the model
2. Running the evaluation script against the TGI endpoint
3. Calculating accuracy based on correct final answers

```mermaid
flowchart LR
    subgraph "GSM8k Evaluation Process"
        A["Start TGI Worker<br>Docker Container"] --> B["Run Evaluation Script"]
        B --> C["Load GSM8k Dataset"]
        C --> D["Submit Problems to Model"]
        D --> E["Extract Answers"]
        E --> F["Calculate Accuracy"]
    end
    
    subgraph "TGI Infrastructure"
        TGI["Text Generation<br>Inference Server"]
        TGI <--> D
    end
```

### Implementation Details

To evaluate a model on GSM8k:

1. Ensure a TGI server is running for the model
2. Execute the evaluation script:

```bash
python eval_general/evaluate_gsm8k_tgi.py --port 30070
```

The script supports loading a custom dataset via the `--sample-input-file` parameter or will default to the standard GSM8k dataset from Hugging Face.

Sources: [README.md:107-117]()

## MT-Bench (Multi-Turn Benchmark)

MT-Bench is a benchmark designed to evaluate the conversational abilities of language models across multi-turn dialogues. It tests various aspects including helpfulness, accuracy, and coherence through a series of diverse conversations.

### Setup and Evaluation

The MT-Bench evaluation consists of:

1. Installing FastChat as a dependency
2. Running a TGI server for the model
3. Executing the evaluation script to generate responses
4. Using GPT-4 to judge and score the model's responses

```mermaid
flowchart TD
    subgraph "MT-Bench Evaluation"
        A["Install FastChat"] --> B["Start TGI Server"]
        B --> C["Run Evaluation Script"]
        C --> D["Generate Responses<br>to MT-Bench Queries"]
        D --> E["Use GPT-4 to<br>Judge Responses"]
        E --> F["Calculate Final Score"]
    end
    
    subgraph "External Dependencies"
        FC["FastChat Library"]
        GPT["OpenAI GPT-4 API"]
        A -.-> FC
        E -.-> GPT
    end
```

### Implementation Details

To evaluate a model on MT-Bench:

1. Install FastChat:
```bash
git clone https://github.com/lm-sys/FastChat.git
pip install -e FastChat
```

2. Start a TGI worker for the model

3. Run the evaluation script:
```bash
python eval_general/eval_mt_bench_tgi.py --host 127.0.0.1 --port 30070 --model-id agentlm-70b
```

4. Use GPT-4 to judge the responses:
```bash
cd FastChat/fastchat/llm_judge
OPENAI_API_KEY=<your-api-key> python gen_judgment.py --model-list agentlm-70b --parallel <number-of-concurrent-requests>
```

Sources: [README.md:118-139]()

## Integration with Overall Evaluation Framework

The general tasks complement the agent-specific evaluations by ensuring that AgentLM models maintain their foundational language capabilities while gaining specialized agent skills. This comprehensive evaluation approach provides insight into the trade-offs and synergies between general language abilities and agent capabilities.

The table below compares the different evaluation components:

| Evaluation Type | Purpose | Examples | Focus Areas |
|-----------------|---------|----------|-------------|
| Held-in Tasks | Evaluate performance on tasks seen during training | ALFWorld, WebShop, Mind2Web | Task completion in familiar environments |
| Held-out Tasks | Test generalization to unseen tasks | SciWorld, MiniWoB++, WebArena | Adaptability to new environments |
| General Tasks | Ensure baseline language capabilities are maintained | MMLU, GSM8k, MT-Bench | Knowledge, reasoning, conversation |

```mermaid
graph TD
    subgraph "Evaluation Framework"
        direction TB
        
        subgraph "General Tasks" 
            MMLU["MMLU<br>Knowledge & Reasoning"]
            GSM["GSM8k<br>Mathematical Reasoning"]
            MTB["MT-Bench<br>Conversational Ability"]
        end
        
        subgraph "Agent Tasks"
            HI["Held-in Tasks<br>Familiar environments"]
            HO["Held-out Tasks<br>Novel environments"]
        end
        
        E["evaluate_mmlu_hf.py<br>evaluate_gsm8k_tgi.py<br>eval_mt_bench_tgi.py"] --> MMLU
        E --> GSM
        E --> MTB
        
        A["evaluate.py"] --> HI
        A --> HO
    end
    
    AG["AgentLM Models"] --> E
    AG --> A
    
    R["Comprehensive<br>Evaluation Results"] <-- "Compare trade-offs" --> AG
```

Sources: [README.md:69-139](), [AgentBench.old/readme.md:94-104]()

## Conclusion

The general tasks evaluation framework provides critical insights into how well AgentLM models preserve their foundational language capabilities while developing specialized agent skills. This comprehensive approach ensures that AgentTuning produces models that excel not only at agent tasks but remain strong general-purpose language models.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the deployment process for AgentLM models and provides detailed instructions for running these models using Docker containers and Text Generation Inference (TGI). For information about the models themselves, see [AgentLM Models](#3).

## Overview

AgentTuning uses [Text-Generation-Inference](https://github.com/huggingface/text-generation-inference) (TGI) to efficiently serve the AgentLM models. The deployment architecture relies on Docker containers to manage dependencies and provide a consistent environment across different hardware configurations. This document covers Docker setup, inference API usage, and instructions for running evaluations.

```mermaid
graph TD
    subgraph "Deployment Architecture"
        DC["Docker Compose Files"]
        TGI["Text Generation Inference"]
        HF["HuggingFace Models"]
        API["Inference API"]
        
        DC -->|configures| TGI
        TGI -->|loads| HF
        TGI -->|exposes| API
    end
    
    subgraph "AgentLM Models"
        M7B["AgentLM-7B"]
        M13B["AgentLM-13B"]
        M70B["AgentLM-70B"]
    end
    
    HF -->|serves| M7B
    HF -->|serves| M13B
    HF -->|serves| M70B
    
    subgraph "Client Applications"
        EV["Evaluation Scripts"]
        CL["API Clients"]
        
        EV -->|query| API
        CL -->|query| API
    end
```

Sources: [README.md:44-66]()

## Docker Setup

The repository provides Docker Compose files for quickly setting up and running the AgentLM models. Each model size (7B, 13B, and 70B) has its own configuration file to accommodate different hardware requirements.

### Hardware Requirements

The hardware requirements vary based on the model size:

| Model | Minimum GPU Memory | Recommended Setup |
|-------|-------------------|-------------------|
| AgentLM-7B | 8GB | Single GPU |
| AgentLM-13B | 16GB | Single GPU |
| AgentLM-70B | 80GB | Multiple GPUs (4×20GB or better) |

### Starting a Docker Container

To deploy a model, navigate to the Docker directory and use the appropriate Docker Compose file:

```bash
cd docker
docker compose -f agentlm-70b.yml up
```

This command starts a TGI server for the AgentLM-70B model. Upon successful execution, the server becomes available on a specific port (e.g., 30070 for the 70B model).

```mermaid
flowchart TD
    subgraph "Docker Container Startup"
        A["docker compose -f agentlm-70b.yml up"] -->|starts| B["TGI Server"]
        B -->|loads| C["THUDM/agentlm-70b model"]
        B -->|exposes| D["HTTP API on port 30070"]
    end
```

### Docker Compose Configuration

The Docker Compose files define the configuration for each model. They specify:

1. The model to be loaded (from Hugging Face)
2. The port to expose
3. GPU allocation
4. TGI configuration parameters

To deploy multiple instances of the same model or different models simultaneously, you can modify the Docker Compose files to use different port numbers and GPU devices.

Sources: [README.md:44-66]()

## Inference API

Once the Docker container is running, you can interact with the model through the HTTP API provided by Text Generation Inference.

### API Endpoints

The main endpoint for text generation is:

```
http://localhost:<PORT>/generate
```

Where `<PORT>` corresponds to the port specified in the Docker Compose file (e.g., 30070 for AgentLM-70B).

### Request Format

Requests should be sent as HTTP POST with a JSON payload containing:

1. `inputs`: The prompt text following the Llama-2-chat format
2. `parameters`: Generation parameters such as temperature, max_new_tokens, etc.

Example request:

```bash
curl 127.0.0.1:30070/generate \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{"inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nHello! [/INST]", "parameters":{"temperature": 1.0}}'
```

### Response Format

The API returns a JSON object containing the generated text:

```json
{"generated_text":"Hello! How can I help you today? "}
```

```mermaid
sequenceDiagram
    participant Client
    participant TGI as "TGI Server"
    participant Model as "AgentLM Model"
    
    Client->>TGI: POST /generate (prompt + parameters)
    TGI->>Model: Process input
    Model->>TGI: Generate response
    TGI->>Client: Return generated_text
```

### Input Format

AgentLM models follow the Llama-2-chat conversation format. The system prompt is typically fixed as:

```
You are a helpful, respectful and honest assistant.
```

The full prompt structure is:

```
[INST] <<SYS>>
You are a helpful, respectful and honest assistant.
<</SYS>>

Your user message here [/INST]
```

Sources: [README.md:32-33](), [README.md:57-62]()

## Running Evaluations

The AgentTuning repository includes scripts for evaluating the deployed models on various benchmarks, including held-in tasks, held-out tasks, and general language tasks.

### Evaluation Architecture

```mermaid
graph TD
    subgraph "Evaluation Framework"
        TGI["TGI Server"]
        ES["Evaluation Scripts"]
        
        ES -->|queries| TGI
        TGI -->|responses| ES
        ES -->|produces| Results["Evaluation Results"]
    end
    
    subgraph "Task Categories"
        HI["Held-in Tasks (AgentBench)"]
        HO["Held-out Tasks"]
        GT["General Tasks"]
        
        HI -->|evaluated via| ES
        HO -->|evaluated via| ES
        GT -->|evaluated via| ES
    end
```

### General Tasks Evaluation

The repository provides scripts for evaluating models on standard benchmarks:

#### MMLU Evaluation

1. Download the dataset:
   ```bash
   cd data
   wget https://people.eecs.berkeley.edu/~hendrycks/data.tar
   tar xf data.tar
   cd ..
   ```

2. Run the evaluation script:
   ```bash
   python eval_general/evaluate_mmlu_hf.py -c THUDM/AgentLM-70b
   ```

#### GSM8k Evaluation

1. Start the TGI worker
2. Run the evaluation script:
   ```bash
   python eval_general/evaluate_gsm8k_tgi.py --port 30070
   ```

#### MT-Bench Evaluation

1. Install FastChat:
   ```bash
   git clone https://github.com/lm-sys/FastChat.git
   pip install -e FastChat
   ```

2. Start the TGI worker
3. Run the evaluation script:
   ```bash
   python eval_general/eval_mt_bench_tgi.py --host 127.0.0.1 --port 30070 --model-id agentlm-70b
   ```

4. Evaluate results with GPT-4:
   ```bash
   cd FastChat/fastchat/llm_judge
   OPENAI_API_KEY=<your-api-key> python gen_judgment.py --model-list agentlm-70b --parallel <number-of-concurrent-requests>
   ```

### Held-out Tasks Evaluation

The repository includes evaluation scripts for six held-out tasks, each with its own setup in the `eval_heldout` directory:

1. SciWorld: `eval_heldout/science-world/`
2. MiniWoB++: `eval_heldout/miniwob++/`
3. HotpotQA: `eval_heldout/hotpotQA/`
4. ReWOO: `eval_heldout/rewoo/`
5. WebArena: `eval_heldout/webarena/`
6. Digital Card Game: Part of AgentBench.old (Extend Split)

### Held-in Tasks Evaluation

The six held-in tasks are selected from AgentBench. To run these evaluations, use the code in the `AgentBench.old` directory rather than the latest AgentBench branch to ensure consistency with the paper results.

```mermaid
flowchart LR
    TGI["TGI Server\nrunning AgentLM"] -->|"serves model"| API["HTTP API\n/generate endpoint"]
    
    subgraph "Evaluation Scripts"
        MMLU["evaluate_mmlu_hf.py"]
        GSM["evaluate_gsm8k_tgi.py"]
        MT["eval_mt_bench_tgi.py"]
        HeldOut["Held-out task scripts"]
        HeldIn["AgentBench.old scripts"]
    end
    
    API -->|"responses"| MMLU
    API -->|"responses"| GSM
    API -->|"responses"| MT
    API -->|"responses"| HeldOut
    API -->|"responses"| HeldIn
    
    MMLU -->|"writes"| Results["Evaluation Results"]
    GSM -->|"writes"| Results
    MT -->|"writes"| Results
    HeldOut -->|"writes"| Results
    HeldIn -->|"writes"| Results
```

Sources: [README.md:67-139]()

## Troubleshooting

### Common Issues

1. **GPU Memory Issues**: If you encounter out-of-memory errors, try:
   - Using a smaller model variant (7B instead of 13B or 70B)
   - Adjusting the batch size or sequence length in TGI configuration
   - Using multiple GPUs for larger models

2. **Docker Networking**: If unable to connect to the TGI server:
   - Verify the correct port mapping in the Docker Compose file
   - Check if the container is running with `docker ps`
   - Ensure no firewall is blocking the connections

3. **API Request Formatting**: Ensure that:
   - The prompt follows the correct Llama-2-chat format
   - Content-Type header is set to application/json
   - JSON payload is properly formatted

Sources: [README.md:44-66]()

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains how to deploy AgentLM models using Docker containers with Text Generation Inference (TGI). It covers container configuration, deployment commands, and making inference requests to the deployed models. For information about using the inference API after deployment, see [Inference API](#5.2). For details on running evaluations with the deployed models, see [Running Evaluations](#5.3).

## Overview

AgentLM models are deployed using [Text Generation Inference](https://github.com/huggingface/text-generation-inference) (TGI), which is an efficient and optimized server for serving language models. The deployment uses Docker containers to ensure consistent environments across different setups. The repository provides Docker Compose configurations for all model sizes (7B, 13B, and 70B).

```mermaid
graph TD
    subgraph "Docker Deployment Architecture"
        D["Docker Host"]
        DC["Docker Compose Files"]
        
        subgraph "TGI Containers"
            C7["AgentLM-7B Container<br>Port: 30007"]
            C13["AgentLM-13B Container<br>Port: 30013"]
            C70["AgentLM-70B Container<br>Port: 30070"]
        end
        
        subgraph "GPU Resources"
            G7["Single GPU<br>CUDA Device 0"]
            G13["Single GPU<br>CUDA Device 0"]
            G70["Multiple GPUs<br>CUDA Devices 0,1,2,3"]
        end
        
        D -->|contains| DC
        DC -->|creates| C7
        DC -->|creates| C13
        DC -->|creates| C70
        
        C7 -->|uses| G7
        C13 -->|uses| G13
        C70 -->|uses| G70
        
        C7 -->|loads model from| HF7["HuggingFace<br>THUDM/agentlm-7b"]
        C13 -->|loads model from| HF13["HuggingFace<br>THUDM/agentlm-13b"]
        C70 -->|loads model from| HF70["HuggingFace<br>THUDM/agentlm-70b"]
    end
```

Sources: [README.md:45-65]()

## Prerequisites

Before setting up the Docker containers, ensure you have:

1. Docker and Docker Compose installed on your system
2. NVIDIA Docker runtime configured (for GPU acceleration)
3. Sufficient GPU memory for the model size you want to deploy:
   - AgentLM-7B: ~14GB GPU memory
   - AgentLM-13B: ~26GB GPU memory
   - AgentLM-70B: ~140GB GPU memory (typically requires multiple GPUs)

## Docker Compose Configuration

The Docker Compose files for each model size are located in the `docker` directory of the repository. Each configuration specifies:

- The TGI image to use
- Model repository to load (from Hugging Face)
- GPU resources allocation
- Network port mapping

```mermaid
graph TD
    subgraph "Docker Directory Structure"
        DR["docker/"] --> YML70["agentlm-70b.yml"]
        DR --> YML13["agentlm-13b.yml"]
        DR --> YML7["agentlm-7b.yml"]
    end
    
    subgraph "Docker Compose File Contents"
        YML["Docker Compose File"] --> IMG["TGI Image"]
        YML --> MODEL["Model Path:<br>THUDM/agentlm-*"]
        YML --> RES["GPU Resources"]
        YML --> PORT["Port Mapping:<br>3007* -> 8080"]
    end
```

Sources: [README.md:45-65]()

## Deploying Models

### AgentLM-70B Deployment

To deploy the AgentLM-70B model:

```bash
cd docker
docker compose -f agentlm-70b.yml up
```

This will start a TGI server with the AgentLM-70B model, which will be accessible at `http://localhost:30070`.

### AgentLM-13B and AgentLM-7B Deployment

Similarly, to deploy the smaller models:

```bash
# For 13B model
cd docker
docker compose -f agentlm-13b.yml up

# For 7B model
cd docker
docker compose -f agentlm-7b.yml up
```

These will start TGI servers with the respective models, accessible at:
- AgentLM-13B: `http://localhost:30013`
- AgentLM-7B: `http://localhost:30007`

Sources: [README.md:45-65]()

## Making Inference Requests

Once the Docker container is running, you can make inference requests using HTTP. Here's an example of how to send a request to the AgentLM-70B model:

```bash
curl 127.0.0.1:30070/generate \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{"inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nHello! [/INST]", "parameters":{"temperature": 1.0}}'
```

The response will be in JSON format:

```json
{"generated_text":"Hello! How can I help you today? "}
```

The request structure follows the Llama-2-chat conversation format with:
- System prompt wrapped in `<<SYS>>` tags
- User input wrapped in `[INST]` tags
- Parameters for controlling generation (temperature, etc.)

Sources: [README.md:55-63]()

## Request-Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant TGI as "TGI Server (port 3007*)"
    participant Model as "AgentLM Model"
    
    Client->>+TGI: POST /generate with input text
    TGI->>+Model: Forward input to model
    Model->>-TGI: Return generated text
    TGI->>-Client: JSON response with generated text
```

Sources: [README.md:55-63]()

## Multi-GPU and Multi-Instance Setup

### GPU Resource Allocation

The different model sizes have different GPU memory requirements:

| Model | Approximate GPU Memory | Recommended Setup |
|-------|------------------------|-------------------|
| AgentLM-7B | 14GB | Single GPU (e.g., A10, 3090) |
| AgentLM-13B | 26GB | Single GPU (e.g., A100-40GB) |
| AgentLM-70B | 140GB | Multiple GPUs (e.g., 4x A100-40GB) |

### Running Multiple Instances

If you have multiple GPUs available, you can create multiple inference instances by replicating the services in the Docker Compose file:

```yaml
# Example of multiple instances for agentlm-7b
services:
  agentlm-7b-1:
    image: ghcr.io/huggingface/text-generation-inference:latest
    # ... configuration ...
    ports:
      - "30071:8080"
    environment:
      - CUDA_VISIBLE_DEVICES=0
  
  agentlm-7b-2:
    image: ghcr.io/huggingface/text-generation-inference:latest
    # ... configuration ...
    ports:
      - "30072:8080"
    environment:
      - CUDA_VISIBLE_DEVICES=1
```

This allows you to distribute inference loads across multiple GPUs or serve multiple model variants simultaneously.

Sources: [README.md:64-65]()

## Docker Compose File Structure

The Docker Compose files follow this general structure:

```yaml
services:
  agentlm-XXb:
    image: ghcr.io/huggingface/text-generation-inference:latest
    command:
      - --model-id=THUDM/agentlm-XXb
      - --num-shard=N
    ports:
      - "300XX:8080"
    environment:
      - CUDA_VISIBLE_DEVICES=0,1,2,3  # Depends on model size
    deploy:
      resources:
        reservations:
          devices:
            - capabilities: [gpu]
```

Where:
- `XX` is the model size (7, 13, or 70)
- `N` is the number of shards (typically 1 for smaller models, more for 70B)
- The CUDA_VISIBLE_DEVICES environment variable controls which GPUs are used

Sources: [README.md:45-65]()

## TGI Container Architecture

```mermaid
graph TD
    subgraph "TGI Container"
        TGI["Text Generation Inference Server"]
        HFM["HuggingFace Models Library"]
        TR["Tokenizer"]
        SC["Sharded Model"]
    end
    
    subgraph "External Resources"
        HF["HuggingFace Hub:<br>THUDM/agentlm-*"]
        GPU["GPU Resources"]
        APP["Client Applications"]
    end
    
    TGI -->|loads| HFM
    HFM -->|downloads from| HF
    TGI -->|uses| TR
    TGI -->|runs| SC
    SC -->|utilizes| GPU
    APP -->|HTTP requests to port 3007*| TGI
```

Sources: [README.md:45-65]()

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Container fails to start | Insufficient GPU memory | Use a machine with more GPU memory or switch to a smaller model |
| Container starts but model loading fails | Network connectivity to HuggingFace | Check internet connection, or pre-download models |
| High latency in responses | GPU throttling or insufficient compute | Check GPU utilization and temperature |
| "CUDA out of memory" errors | Model too large for GPU | Increase number of shards or use multiple GPUs |

### Checking Container Logs

To check logs if you encounter issues:

```bash
docker compose -f agentlm-70b.yml logs
```

This will show the output from the TGI container, which can help diagnose problems with model loading or inference.

---

# Page: Inference API

# Inference API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the HTTP API interface for interacting with AgentLM models after deployment. It covers the endpoints, request/response formats, parameters, and usage examples for querying the models via the Text Generation Inference (TGI) service. For information about setting up the Docker environment to run these models, see [Docker Setup](#5.1). For instructions on how to use this API for evaluation purposes, see [Running Evaluations](#5.3).

## Overview

The Inference API provides HTTP endpoints to interact with AgentLM models (7B, 13B, and 70B) through a Text Generation Inference (TGI) service running in Docker containers. Each model size runs on a separate port, allowing users to choose the appropriate model for their specific needs.

```mermaid
graph TD
    subgraph "API Endpoints"
        G["Generate API
        /generate"]
        H["Health Check
        /health"]
        I["Streaming API
        /generate_stream"]
        M["Metrics API
        /metrics"]
    end

    subgraph "TGI Service"
        T1["Text Generation Inference"]
    end

    subgraph "Model Layer"
        M1["AgentLM Models"]
        M1 -->|7B| M7["AgentLM-7B
        Port 30007"]
        M1 -->|13B| M13["AgentLM-13B
        Port 30013"]
        M1 -->|70B| M70["AgentLM-70B
        Port 30070"]
    end

    C["Client"] -->|HTTP Request| G
    C -->|HTTP Request| H
    C -->|HTTP Request| I
    C -->|HTTP Request| M
    
    G --> T1
    H --> T1
    I --> T1
    M --> T1
    
    T1 --> M7
    T1 --> M13
    T1 --> M70
```

Sources: [README.md:45-62]()

## API Endpoints

The TGI service exposes the following primary endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/generate` | POST | Generate text completion synchronously |
| `/generate_stream` | POST | Generate text completion with streaming response |
| `/health` | GET | Check service health |
| `/metrics` | GET | Get service metrics (for monitoring) |

### Port Configuration

Each model size runs on a separate port by default:

| Model | Port |
|-------|------|
| AgentLM-7B | 30007 |
| AgentLM-13B | 30013 |
| AgentLM-70B | 30070 |

Sources: [README.md:54-55]()

## Request Format

### Input Format

The input to the API follows Llama-2-chat's conversation format. Requests must be sent as JSON with the following structure:

```json
{
  "inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nYour message here [/INST]",
  "parameters": {
    "temperature": 1.0,
    "max_new_tokens": 512,
    "top_p": 0.9,
    "do_sample": true
  }
}
```

Key input components:

1. **System Prompt**: Enclosed in `<<SYS>>` and `<</SYS>>` tags
2. **User Message**: Placed between the system prompt and the `[/INST]` tag
3. **Instruction Tags**: The entire input is wrapped in `[INST]` and `[/INST]` tags

```mermaid
graph LR
    subgraph "Request JSON"
        I["inputs"]
        P["parameters"]
    end
    
    subgraph "Input Format Structure"
        IS["[INST]"] --> SYS["<<SYS>>"]
        SYS --> SP["System Prompt"]
        SP --> ESY["<</SYS>>"]
        ESY --> UM["User Message"]
        UM --> EI["[/INST]"]
    end
    
    subgraph "Generation Parameters"
        T["temperature"]
        MNT["max_new_tokens"]
        TP["top_p"]
        DS["do_sample"]
    end
    
    I --> IS
    P --> T
    P --> MNT
    P --> TP
    P --> DS
```

Sources: [README.md:33-34](), [README.md:56-62]()

### Generation Parameters

The API supports the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temperature` | float | 1.0 | Controls randomness (higher = more random) |
| `max_new_tokens` | integer | 512 | Maximum number of tokens to generate |
| `top_p` | float | 0.9 | Nucleus sampling parameter (1.0 = no filtering) |
| `top_k` | integer | 50 | Limits sampling to top K tokens |
| `do_sample` | boolean | true | Whether to use sampling or greedy decoding |
| `repetition_penalty` | float | 1.0 | Penalizes repeated tokens |
| `stopping_criteria` | array | [] | Custom stopping criteria |

Sources: [README.md:56-62]()

## Response Format

### Synchronous Response

For the `/generate` endpoint, the response is a JSON object with the following structure:

```json
{
  "generated_text": "Hello! How can I help you today? "
}
```

### Streaming Response

For the `/generate_stream` endpoint, the response is a stream of server-sent events (SSE), with each event containing a chunk of the generated text. The final event includes the complete generated text.

Example of a streaming response event:
```
data: {"token": {"id": 1, "text": " Hello", "logprob": -0.1, "special": false}}
```

Sources: [README.md:62]()

## Usage Examples

### Basic Query Example

```bash
curl 127.0.0.1:30070/generate \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{"inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nHello! [/INST]", "parameters":{"temperature": 1.0}}'
```

Expected response:
```json
{"generated_text":"Hello! How can I help you today? "}
```

### Streaming Example

```bash
curl 127.0.0.1:30070/generate_stream \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{"inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nWhat are three benefits of agent-based AI systems? [/INST]", "parameters":{"temperature": 0.7, "max_new_tokens": 1024}}'
```

### Multi-turn Conversation Example

For multi-turn conversations, you need to include the previous turns in the input following the Llama-2-chat format:

```bash
curl 127.0.0.1:30070/generate \
    -X POST \
    -H 'Content-Type: application/json' \
    -d '{
      "inputs": "[INST] <<SYS>>\nYou are a helpful, respectful and honest assistant.\n<</SYS>>\n\nWhat are agent-based AI systems? [/INST] Agent-based AI systems are AI systems that can interact with their environment, make decisions, and take actions to accomplish specific goals. They combine language capabilities with the ability to use tools, follow procedures, and adapt to changing situations. These systems are designed to autonomously perform tasks that typically require human intelligence and decision-making.\n\n[INST] Can you give me examples of tasks they can perform? [/INST]",
      "parameters":{
        "temperature": 0.8,
        "max_new_tokens": 512
      }
    }'
```

Sources: [README.md:56-62]()

## API Architecture Flow

The following diagram shows the complete flow of a request through the TGI service:

```mermaid
sequenceDiagram
    participant Client
    participant APIEndpoint as TGI API Endpoint
    participant TokenizerService as Tokenizer Service
    participant ModelInference as Model Inference Engine
    participant TextGenerator as Text Generation Pipeline
    
    Client->>APIEndpoint: HTTP POST /generate
    Note over Client, APIEndpoint: JSON Request with inputs and parameters
    
    APIEndpoint->>TokenizerService: Tokenize Input Text
    TokenizerService-->>APIEndpoint: Token IDs
    
    APIEndpoint->>ModelInference: Forward Token IDs
    
    loop Token Generation
        ModelInference->>ModelInference: Generate next token
        ModelInference->>TextGenerator: Apply sampling parameters
        TextGenerator-->>ModelInference: Selected token
    end
    
    ModelInference-->>APIEndpoint: Generated Token IDs
    APIEndpoint->>TokenizerService: Decode Token IDs
    TokenizerService-->>APIEndpoint: Generated Text
    
    APIEndpoint-->>Client: JSON Response with generated_text
```

Sources: [README.md:45-62]()

## Integration with Evaluation Frameworks

The Inference API is designed to work seamlessly with the evaluation frameworks included in the repository. The evaluation scripts communicate with the API to test model performance on various tasks.

```mermaid
graph TD
    subgraph "Evaluation Frameworks"
        HI["Held-in Tasks 
        (AgentBench)"]
        HO["Held-out Tasks"]
        GT["General Tasks"]
    end

    subgraph "Task Types"
        HO --> SW["SciWorld"]
        HO --> MW["MiniWoB++"]
        HO --> HQ["HotpotQA"]
        HO --> RW["ReWOO"]
        HO --> WA["WebArena"]
        HO --> DCG["Digital Card Game"]
        
        GT --> MMLU["MMLU"]
        GT --> GSM["GSM8k"]
        GT --> MTB["MT-Bench"]
    end

    subgraph "API Clients"
        ES["Evaluation Scripts"]
        EC["External Clients"]
    end

    subgraph "Inference API"
        API["TGI API
        /generate
        /generate_stream"]
    end

    subgraph "Models"
        M7["AgentLM-7B
        Port 30007"]
        M13["AgentLM-13B
        Port 30013"]
        M70["AgentLM-70B
        Port 30070"]
    end

    ES --> API
    EC --> API
    
    API --> M7
    API --> M13
    API --> M70
    
    HI --> ES
    HO --> ES
    GT --> ES
```

Sources: [README.md:67-139]()

## Common Issues and Troubleshooting

### Health Check

To verify if the API is running correctly:

```bash
curl 127.0.0.1:30070/health
```

A healthy service will return:
```json
{"status":"ok"}
```

### Memory Requirements

Different model sizes have different memory requirements:

| Model | Approximate GPU Memory Required |
|-------|--------------------------------|
| AgentLM-7B | 14GB |
| AgentLM-13B | 26GB |
| AgentLM-70B | 140GB (often requires multiple GPUs) |

If you encounter out-of-memory errors, consider:
1. Using a smaller model
2. Reducing batch size
3. Enabling model quantization
4. Distributing the model across multiple GPUs

Sources: [README.md:45-52]()

---

# Page: Running Evaluations

# Running Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgentBench.old/readme-zh.md](AgentBench.old/readme-zh.md)
- [AgentBench.old/readme.md](AgentBench.old/readme.md)
- [README.md](README.md)

</details>



This page provides detailed instructions for evaluating AgentLM models on various tasks in the AgentTuning framework. It covers evaluation procedures for held-in tasks (included in training data), held-out tasks (not seen during training), and general language tasks to assess model capabilities comprehensively. For information about deploying models, see [Docker Setup](#5.1) and [Inference API](#5.2).

## Evaluation Overview

The AgentTuning evaluation framework consists of three categories of tasks designed to measure different aspects of model performance:

```mermaid
flowchart TD
    subgraph "Evaluation Framework"
        EF["Evaluation Framework"]
        HI["Held-in Tasks"]
        HO["Held-out Tasks"]
        GT["General Tasks"]
        
        EF --> HI
        EF --> HO
        EF --> GT
        
        subgraph "Held-in Tasks (AgentBench)"
            ALF["ALFWorld"]
            WS["WebShop"]
            MW["Mind2Web"]
            KG["Knowledge Graph"]
            OS["Operating System"]
            DB["Database"]
        end
        
        subgraph "Held-out Tasks"
            SW["SciWorld"]
            MWB["MiniWoB++"]
            HPQ["HotpotQA"]
            RW["ReWOO"]
            WA["WebArena"]
            DCG["Digital Card Game"]
        end
        
        subgraph "General Tasks"
            MMLU["MMLU Benchmark"]
            GSM["GSM8K"]
            MTB["MT-Bench"]
        end
        
        HI --> ALF
        HI --> WS
        HI --> MW
        HI --> KG
        HI --> OS
        HI --> DB
        
        HO --> SW
        HO --> MWB
        HO --> HPQ
        HO --> RW
        HO --> WA
        HO --> DCG
        
        GT --> MMLU
        GT --> GSM
        GT --> MTB
    end
```

Sources: [README.md:68-89](). [AgentBench.old/readme.md:15-89]()

## Prerequisites

Before running evaluations, ensure you have:

1. Deployed AgentLM models using Text Generation Inference (TGI) as described in [Docker Setup](#5.1)
2. Docker installed and properly configured
3. Required dependencies for specific tasks
4. Sufficient GPU resources for model inference

The evaluation process follows this general workflow:

```mermaid
sequenceDiagram
    participant User
    participant Script as "Evaluation Script"
    participant TGI as "TGI Server"
    participant Model as "AgentLM Model"
    participant Task as "Task Environment"
    participant Storage as "Results Storage"
    
    User->>Script: Launch evaluation
    Script->>TGI: Send API requests
    TGI->>Model: Forward prompts
    Model->>TGI: Generate responses
    TGI->>Script: Return model outputs
    Script->>Task: Execute agent actions
    Task->>Script: Return environment feedback
    
    loop Until task completion
        Script->>TGI: Send updated context
        TGI->>Model: Process updated context
        Model->>TGI: Generate next action
        TGI->>Script: Return model response
        Script->>Task: Execute next action
        Task->>Script: Return updated environment state
    end
    
    Script->>Storage: Save evaluation results (results.json)
    Storage->>User: Make results available for review
```

Sources: [README.md:44-66](). [AgentBench.old/readme.md:95-104]()

## Evaluating Held-in Tasks

Held-in tasks are those that were included in the AgentInstruct training dataset. They are evaluated using the AgentBench.old framework.

### Docker Setup for Held-in Tasks

First, pull the required Docker images:

```bash
# For Held-in tasks
docker pull learningrate/agentbench-alfworld
docker pull learningrate/agentbench-webshop
docker pull learningrate/agentbench-mind2web
```

Sources: [AgentBench.old/readme.md:15-26]()

### Task-Specific Setup

#### OS Interaction Task

```bash
pip install -r src/tasks/os_interaction/requirements.txt
python src/tasks/os_interaction/images.py build -c configs/tasks/os_interaction/std.yaml -r .
```

#### Database Task

```bash
pip install -r src/tasks/dbbench/requirements.txt
```

#### Knowledge Graph Task

```bash
pip install -r src/tasks/knowledgegraph/requirements.txt
```

Sources: [AgentBench.old/readme.md:36-88]()

### Running Evaluations for Held-in Tasks

The AgentBench framework provides evaluation scripts for each AgentLM model variant:

```bash
bash eval/AgentLM-7b-eval-all.sh
bash eval/AgentLM-13b-eval-all.sh
bash eval/AgentLM-70b-eval-all.sh
```

These scripts run evaluations for all held-in tasks. Results are stored in:
```
outputs/AgentLM-{7b,13b,70b}/{timestamp}/{task}/results.json
```

Sources: [AgentBench.old/readme.md:95-104]()

## Evaluating Held-out Tasks

Held-out tasks test model generalization on tasks not seen during training. Each task has its own evaluation directory and procedure.

```mermaid
flowchart LR
    subgraph "Held-out Task Evaluation"
        ER["Evaluation Runner"]
        
        subgraph "Task Environments"
            SW["SciWorld\n(eval_heldout/science-world/)"]
            MW["MiniWoB++\n(eval_heldout/miniwob++/)"]
            HQ["HotpotQA\n(eval/held_out/hotpotQA/)"]
            RW["ReWOO\n(eval_heldout/rewoo/)"]
            WA["WebArena\n(eval_heldout/webarena/)"]
            DCG["Digital Card Game\n(AgentBench.old)"]
        end
        
        ER --> SW
        ER --> MW
        ER --> HQ
        ER --> RW
        ER --> WA
        ER --> DCG
    end
    
    subgraph "TGI Servers"
        TGI7["AgentLM-7B\n(Port 30007)"]
        TGI13["AgentLM-13B\n(Port 30013)"]
        TGI70["AgentLM-70B\n(Port 30070)"]
    end
    
    SW --> TGI7
    SW --> TGI13
    SW --> TGI70
    
    MW --> TGI7
    MW --> TGI13
    MW --> TGI70
    
    HQ --> TGI7
    HQ --> TGI13
    HQ --> TGI70
    
    RW --> TGI7
    RW --> TGI13
    RW --> TGI70
    
    WA --> TGI7
    WA --> TGI13
    WA --> TGI70
    
    DCG --> TGI7
    DCG --> TGI13
    DCG --> TGI70
```

Sources: [README.md:77-87]()

### Docker Setup for Held-out Tasks

For Digital Card Game (the held-out task included in AgentBench):

```bash
docker pull learningrate/agentbench-card_game
```

Sources: [AgentBench.old/readme.md:21-26]()

### Task-Specific Evaluation Procedures

Each held-out task has its own evaluation directory and procedure. Navigate to the respective directories to run evaluations:

| Task | Directory | Original Repository |
|------|-----------|---------------------|
| SciWorld | eval_heldout/science-world/ | allenai/ScienceWorld |
| MiniWoB++ | eval_heldout/miniwob++/ | Farama-Foundation/miniwob-plusplus |
| HotpotQA | eval_heldout/hotpotQA/ | salesforce/BOLAA |
| ReWOO | eval_heldout/rewoo/ | billxbf/ReWOO |
| WebArena | eval_heldout/webarena/ | web-arena-x/webarena |
| Digital Card Game | AgentBench.old (Extend Split) | THUDM/AgentBench |

Follow the README instructions in each task directory for specific evaluation procedures.

Sources: [README.md:76-87]()

## Evaluating General Language Tasks

General tasks ensure baseline language capabilities are maintained. They include MMLU, GSM8k, and MT-Bench.

### MMLU Evaluation

1. Download the dataset:
   ```bash
   cd data
   wget https://people.eecs.berkeley.edu/~hendrycks/data.tar
   tar xf data.tar
   cd ..
   ```

2. Run the evaluation:
   ```bash
   python eval_general/evaluate_mmlu_hf.py -c THUDM/AgentLM-70b
   ```

Sources: [README.md:89-105]()

### GSM8k Evaluation

1. Start the TGI worker(s) as described in [Docker Setup](#5.1)
2. Run the evaluation script:
   ```bash
   python eval_general/evaluate_gsm8k_tgi.py --port 30070
   ```

Use `--sample-input-file` to load a local dataset, or the script will load GSM8K from HuggingFace.

Sources: [README.md:107-116]()

### MT-Bench Evaluation

1. Install FastChat:
   ```bash
   git clone https://github.com/lm-sys/FastChat.git
   pip install -e FastChat
   ```

2. Start the TGI worker(s)

3. Run the evaluation script:
   ```bash
   python eval_general/eval_mt_bench_tgi.py --host 127.0.0.1 --port 30070 --model-id agentlm-70b
   ```

4. Evaluate answers with GPT-4:
   ```bash
   cd FastChat/fastchat/llm_judge
   OPENAI_API_KEY=<your-api-key> python gen_judgment.py --model-list agentlm-70b --parallel <number-of-concurrent-requests>
   ```

Sources: [README.md:118-140]()

## Optimizing Evaluation Speed

For faster evaluation, you can configure multiple TGI instances:

1. Add more ports in the Docker Compose files for each model
2. Update the corresponding port configurations in `/configs/agents/tgi_clients/AgentLM-{7b,13b,70b}.yaml`

This allows the evaluation scripts to distribute requests across multiple TGI instances, improving throughput.

Sources: [AgentBench.old/readme.md:89-92]()

## Results Collection and Analysis

After running evaluations, results are stored in JSON format. For AgentBench tasks, they can be found at:

```
outputs/AgentLM-{7b,13b,70b}/{timestamp}/{task}/results.json
```

For other tasks, check the respective output directories as specified in each task's evaluation script.

To analyze results across different models and tasks, you can use the metrics reported in these JSON files to calculate aggregate scores and comparisons similar to those shown in the paper.

Sources: [AgentBench.old/readme.md:103-104]()