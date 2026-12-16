<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentTuning · page 3 AgentLM Models · fetched 2026-11-13 -->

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

