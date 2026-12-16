<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentTuning · page 4 Evaluation Framework · fetched 2026-11-13 -->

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

