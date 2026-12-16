<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentTuning · page 5 Deployment · fetched 2026-11-13 -->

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

