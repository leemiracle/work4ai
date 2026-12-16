<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentTuning · page 1 Overview · fetched 2026-11-13 -->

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

