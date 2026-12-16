<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/atropos · page 4 Using Atropos · fetched 2026-11-13 -->

# Using Atropos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SLURM.md](SLURM.md)
- [atroposlib/api/README.md](atroposlib/api/README.md)
- [atroposlib/api/server.py](atroposlib/api/server.py)
- [atroposlib/envs/README.md](atroposlib/envs/README.md)
- [atroposlib/envs/base.py](atroposlib/envs/base.py)
- [atroposlib/envs/server_handling/MANAGED_SERVER.md](atroposlib/envs/server_handling/MANAGED_SERVER.md)
- [atroposlib/envs/server_handling/README.md](atroposlib/envs/server_handling/README.md)
- [atroposlib/envs/server_handling/managed_server.py](atroposlib/envs/server_handling/managed_server.py)
- [atroposlib/tests/test_api_compression.py](atroposlib/tests/test_api_compression.py)
- [atroposlib/utils/display.py](atroposlib/utils/display.py)
- [environments/gsm8k_server.py](environments/gsm8k_server.py)
- [example_trainer/README.md](example_trainer/README.md)
- [example_trainer/vllm_api_server.py](example_trainer/vllm_api_server.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides an overview of how to use Atropos for LLM reinforcement learning training. It covers the essential workflows, commands, and deployment patterns you need to know. For detailed information on specific topics, refer to the sub-pages listed in each section.

## Overview

Atropos operates as a distributed microservice architecture where:

1. **Environments** generate training data by running tasks and scoring responses
2. **API Server** buffers and batches the training data
3. **Trainers** consume batches and update model weights
4. **Inference Servers** provide LLM completions to environments

This decoupled architecture enables:
- Heterogeneous multi-task training (math, code, tool use, etc. simultaneously)
- Independent scaling of data generation and training
- Flexible deployment from single machines to SLURM clusters

```mermaid
graph TB
    subgraph "1. Environment Processes"
        EnvA["GSM8k Environment<br/>(environments/gsm8k_server.py)"]
        EnvB["Tool Calling Environment<br/>(environments/tool_calling_server.py)"]
        EnvC["Code Environment<br/>(environments/coding_server.py)"]
    end
    
    subgraph "2. Inference Layer"
        SM["ServerManager<br/>(server_manager.py)"]
        VLLM["vLLM Servers<br/>localhost:9000-9007"]
        OpenAI["OpenAI API<br/>api.openai.com"]
    end
    
    subgraph "3. Central API"
        API["FastAPI Server<br/>(atroposlib/api/server.py)<br/>localhost:8000"]
        RegisterEnv["/register-env"]
        ScoredData["/scored_data"]
        Batch["/batch"]
    end
    
    subgraph "4. Training Process"
        Trainer["GRPO Trainer<br/>(example_trainer/grpo.py)"]
        Register["/register"]
    end
    
    EnvA --> SM
    EnvB --> SM
    EnvC --> SM
    SM --> VLLM
    SM --> OpenAI
    
    EnvA --> ScoredData
    EnvB --> ScoredData
    EnvC --> ScoredData
    
    EnvA -.-> RegisterEnv
    EnvB -.-> RegisterEnv
    EnvC -.-> RegisterEnv
    
    Batch --> Trainer
    Trainer -.-> Register
    Trainer -.->|"checkpoint updates"| VLLM
```

**Atropos Architecture: Four Main Components**

Sources: [atroposlib/api/server.py:1-106](), [atroposlib/envs/base.py:209-263](), [atroposlib/envs/server_handling/server_manager.py:41-149](), [environments/gsm8k_server.py:1-370]()

The typical operational flow:

1. Start API server with `run-api` (see [Page 4.3](#))
2. Launch environment(s) with `python env.py serve` (see [Page 4.1](#))
3. Start trainer to consume batches (see [Page 4.2](#))
4. Monitor with debugging tools (see [Page 4.5](#))

## Core Commands and Tools

Atropos provides several CLI commands defined in [pyproject.toml:31-37](). The main commands are:

### Infrastructure Commands

| Command | Purpose | Detailed Guide |
|---------|---------|----------------|
| `run-api` | Launch central trajectory handler API | Page 4.3 - API Server Operations |
| `inference-node-wandb-watcher` | Monitor inference server health | Page 4.5 - Debugging and Monitoring |

### Environment Commands

Every environment script (inheriting from `BaseEnv`) provides three execution modes:

| Command | Purpose | Detailed Guide |
|---------|---------|----------------|
| `python env.py serve` | Online training mode - continuous data generation | Page 4.1 - Running Environments |
| `python env.py process` | Offline debugging - generate fixed number of samples | Page 4.5 - Debugging and Monitoring |
| `python env.py evaluate` | Evaluation mode - run environment's `evaluate()` method | Page 4.1 - Running Environments |

### Dataset Generation Commands

| Command | Purpose | Detailed Guide |
|---------|---------|----------------|
| `atropos-sft-gen` | Generate SFT datasets from rollouts | Page 4.5 - Debugging and Monitoring |
| `atropos-dpo-gen` | Generate DPO preference pairs from rollouts | Page 4.5 - Debugging and Monitoring |

### Visualization Commands

| Command | Purpose | Detailed Guide |
|---------|---------|----------------|
| `view-run` | Gradio UI for inspecting batches | Page 4.5 - Debugging and Monitoring |
| `view-run-multimodal` | Gradio UI for multimodal batches | Page 4.5 - Debugging and Monitoring |

Sources: [pyproject.toml:31-37](), [atroposlib/envs/base.py:1017-1080](), [README.md:262-320]()

### Configuration System

Configuration follows a three-tier precedence system:

```mermaid
graph TD
    CLI["CLI Arguments<br/>--env.group_size 8<br/>--openai.base_url"]
    YAML["YAML Config File<br/>--config config.yaml"]
    Default["config_init()<br/>Default values"]
    
    CLI -->|"Highest priority"| Final["Final Configuration<br/>BaseEnvConfig + APIServerConfig"]
    YAML -->|"Medium priority"| Final
    Default -->|"Lowest priority"| Final
    
    Final --> Serve["python env.py serve"]
    Final --> Process["python env.py process"]
```

**Configuration Precedence Hierarchy**

Example:
```bash
# Override config_init() defaults with YAML
python environments/gsm8k_server.py serve --config config.yaml

# Override both with CLI arguments (highest priority)
python environments/gsm8k_server.py serve \
    --config config.yaml \
    --env.group_size 16 \
    --openai.model_name "gpt-4"
```

Sources: [atroposlib/envs/base.py:313-319](), [environments/gsm8k_server.py:58-79](), [README.md:187-202]()

## Basic Workflows

### Workflow 1: Local Development

The simplest setup for developing and testing environments:

```mermaid
graph LR
    Start["Install Atropos<br/>pip install atroposlib"]
    API["Terminal 1:<br/>run-api"]
    Env["Terminal 2:<br/>python env.py serve<br/>--slurm false"]
    View["Terminal 3 (Optional):<br/>view-run"]
    
    Start --> API
    API --> Env
    Env --> View
```

**Local Development Workflow**

```bash
# Terminal 1: Start API server
run-api

# Terminal 2: Run environment with OpenAI/OpenRouter
python environments/gsm8k_server.py serve \
    --openai.base_url https://openrouter.ai/api/v1 \
    --openai.api_key $OPENROUTER_API_KEY \
    --openai.model_name "qwen/qwen-2.5-7b-instruct" \
    --slurm false

# Terminal 3: Monitor with Gradio UI
view-run
```

See [Page 4.1](#) for detailed environment setup and [Page 4.5](#) for debugging tools.

Sources: [README.md:175-202](), [README.md:262-290]()

### Workflow 2: Training Loop Integration

Full training setup with model updates:

```mermaid
graph TB
    InferServer["vLLM Server<br/>(example_trainer/vllm_api_server.py)<br/>Port 9001"]
    API["run-api<br/>Port 8000"]
    Env["Environment(s)<br/>python env.py serve"]
    Trainer["GRPO Trainer<br/>(example_trainer/grpo.py)"]
    
    Env -->|"Inference requests"| InferServer
    Env -->|"POST /scored_data"| API
    Trainer -->|"GET /batch"| API
    Trainer -.->|"Checkpoint updates"| InferServer
```

**Training Loop Architecture**

```bash
# Terminal 1: Start vLLM inference server
python example_trainer/vllm_api_server.py \
    --model NousResearch/DeepHermes-3-Llama-3-3B-Preview \
    --port 9001

# Terminal 2: Start API server
run-api

# Terminal 3: Start environment
python environments/gsm8k_server.py serve \
    --openai.base_url http://localhost:9001/v1 \
    --slurm false

# Terminal 4: Start training
python example_trainer/grpo.py
```

The trainer periodically saves checkpoints and restarts vLLM with updated weights. See [Page 4.2](#) for training integration details.

Sources: [README.md:175-202](), [example_trainer/README.md:55-80](), [example_trainer/vllm_api_server.py:1-50]()

### Workflow 3: Multi-Environment Training

Train on multiple tasks simultaneously with weighted sampling:

```mermaid
graph TB
    API["API Server<br/>/register-env<br/>/scored_data<br/>/batch"]
    
    GSM["GSM8k<br/>weight=1.0<br/>min_batch_allocation=0.2"]
    Tool["Tool Calling<br/>weight=2.0<br/>min_batch_allocation=0.3"]
    Arena["Arena Hard<br/>weight=0.5<br/>min_batch_allocation=None"]
    
    Trainer["Trainer<br/>batch_size=128"]
    
    GSM --> API
    Tool --> API
    Arena --> API
    
    API -->|"Heterogeneous batches<br/>Minimum allocations enforced"| Trainer
```

**Multi-Environment Weighted Sampling**

```bash
run-api &

# Math: guaranteed 20% of each batch
python environments/gsm8k_server.py serve \
    --env.min_batch_allocation 0.2 --slurm false &

# Tool calling: guaranteed 30% of each batch
python environments/tool_calling_server.py serve \
    --env.min_batch_allocation 0.3 --slurm false &

# Arena: competes for remaining 50% by weight
python environments/arena_hard_server.py serve \
    --env.inference_weight 0.5 --slurm false &
```

The API's `grab_batch_with_minimum_allocations()` function ensures minimum allocations are respected. See [Page 4.3](#) for API server details.

Sources: [atroposlib/api/server.py:345-390](), [atroposlib/api/utils.py:144-274]()

## Key Data Structures

Understanding these data structures is essential for working with Atropos:

```mermaid
graph TD
    Item["Item<br/>Dict[str, Any]<br/>Task specification"]
    ScoredDataGroup["ScoredDataGroup<br/>TypedDict<br/>tokens, masks, scores, advantages"]
    SequenceNode["SequenceNode<br/>BaseModel<br/>tokens, masked_tokens, logprobs"]
    Batch["Batch<br/>List[ScoredDataGroup]<br/>Training data batch"]
    
    Item -->|"get_next_item()"| CollectTraj["collect_trajectories()"]
    CollectTraj -->|"Uses"| ManagedServer["ManagedServer"]
    ManagedServer -->|"Produces"| SequenceNode
    SequenceNode -->|"Scored and grouped"| ScoredDataGroup
    ScoredDataGroup -->|"POST /scored_data"| API["API Server Queue"]
    API -->|"GET /batch"| Batch
```

**Data Flow Through Atropos Structures**

| Structure | Definition | Key Fields | Purpose |
|-----------|------------|-----------|---------|
| `Item` | `Dict[str, Any]` | Varies by environment | Task specification from `get_next_item()` |
| `SequenceNode` | [atroposlib/envs/server_handling/managed_server.py:26-43]() | `tokens`, `masked_tokens`, `logprobs`, `full_text` | Single completion with aligned tokens/logprobs |
| `ScoredDataGroup` | [atroposlib/envs/base.py:57-68]() | `tokens`, `masks`, `scores`, `advantages` | Group of n responses for GRPO/DPO |
| `ScoredDataItem` | [atroposlib/envs/base.py:71-80]() | Same as `ScoredDataGroup` but single item | Individual trajectory data |
| `Batch` | `List[ScoredDataGroup]` | List of scored groups | Collection returned by `GET /batch` for training |

**Masking Convention:**
- `masked_tokens`: `-100` for prompt tokens, actual token IDs for completion tokens
- `logprobs`: `1.0` for prompt tokens (masked), actual logprob values for completion tokens

See [Page 2.6](#) for detailed data structure documentation.

Sources: [atroposlib/envs/base.py:57-80](), [atroposlib/envs/server_handling/managed_server.py:26-43]()

## Practical Usage Scenarios

### Scenario 1: Environment Development and Testing

Rapid iteration on environment logic using `process` mode:

```bash
# Test environment locally without API server
python environments/gsm8k_server.py process \
    --env.data_path_to_save_groups test_output.jsonl \
    --env.total_steps 10 \
    --openai.base_url https://openrouter.ai/api/v1 \
    --openai.api_key $OPENROUTER_API_KEY \
    --openai.model_name "qwen/qwen-2.5-7b-instruct"
```

This generates:
- `test_output.jsonl` - Raw scored data groups
- `test_output.html` - Visualized rollouts via [atroposlib/frontend/jsonl2html.py:generate_html()]()

Sources: [README.md:241-290](), [atroposlib/envs/base.py:1017-1080]()

### Scenario 2: Online RL Training

End-to-end training pipeline with model updates:

```bash
# Terminal 1: Start vLLM inference server
python example_trainer/vllm_api_server.py \
    --model NousResearch/DeepHermes-3-Llama-3-3B-Preview \
    --port 9001

# Terminal 2: Start API server
run-api

# Terminal 3: Launch environment
python environments/gsm8k_server.py serve \
    --openai.base_url http://localhost:9001/v1 \
    --openai.model_name NousResearch/DeepHermes-3-Llama-3-3B-Preview \
    --slurm false

# Terminal 4: Start training
python example_trainer/grpo.py

# Terminal 5: Monitor with Gradio interface
view-run
```

The trainer periodically saves checkpoints and restarts vLLM with updated weights per [example_trainer/grpo.py]().

Sources: [README.md:175-202](), [example_trainer/README.md:1-55](), [example_trainer/vllm_api_server.py:1-240]()

### Scenario 3: Offline Dataset Generation

Generate SFT/DPO datasets from environment rollouts:

```bash
# Terminal 1: Infrastructure
run-api &
python environments/gsm8k_server.py serve --slurm false &

# Terminal 2: Generate SFT dataset (top-1 responses per group)
atropos-sft-gen sft_output.jsonl \
    --tokenizer NousResearch/DeepHermes-3-Llama-3-3B-Preview \
    --save-top-n-per-group 1 \
    --minimum-score-diff-max-min 0.1 \
    --allow-negative-scores false

# Terminal 3: Generate DPO dataset (preference pairs)
atropos-dpo-gen dpo_output.jsonl \
    --tokenizer NousResearch/DeepHermes-3-Llama-3-3B-Preview
```

Output format compatible with Hugging Face `datasets.load_dataset("json", ...)`.

Sources: [README.md:302-343](), [atroposlib/cli/sft.py](), [atroposlib/cli/dpo.py]()

### Scenario 4: Multi-Task Training with Weighted Sampling

Train on heterogeneous tasks with minimum allocation guarantees:

```bash
run-api &

# Math environment: 20% minimum allocation
python environments/gsm8k_server.py serve \
    --env.min_batch_allocation 0.2 \
    --env.inference_weight 1.0 \
    --slurm false &

# Tool calling: 30% minimum allocation  
python environments/tool_calling_server.py serve \
    --env.min_batch_allocation 0.3 \
    --env.inference_weight 2.0 \
    --slurm false &

# Judge-based evaluation: remaining 50% unallocated, competed for by weight
python environments/arena_hard_server.py serve \
    --env.min_batch_allocation 0.0 \
    --env.inference_weight 0.5 \
    --slurm false &

python trainer.py  # Pulls heterogeneous batches from all environments
```

The API's [atroposlib/api/utils.py:grab_batch_with_minimum_allocations()]() ensures minimum allocations are respected.

Sources: [atroposlib/api/server.py:345-390](), [atroposlib/api/utils.py:144-274]()

### Scenario 5: SLURM Distributed Deployment

Production training across multiple nodes:

```bash
#!/bin/bash
#SBATCH --nodes=10
#SBATCH --tasks-per-node=1
#SBATCH --gpus-per-node=8

export NUM_TRAINING_NODES=1
export INFER_TP=1  # Tensor parallelism for inference

# Launch vLLM on inference nodes (nodes 1-9)
srun --nodes=9 --ntasks=9 --gpus-per-task=8 \
    bash -c 'for i in {0..7}; do
        python example_trainer/vllm_api_server.py \
            --model DeepHermes-3-Llama-3-3B-Preview \
            --port $((9000 + i)) \
            --tensor-parallel-size 1 &
    done; wait' &

# Launch training on node 0
srun --nodes=1 --ntasks=1 --nodelist=$SLURM_JOB_NODELIST[0] \
    bash -c 'run-api & python example_trainer/grpo.py' &

# Launch environments on all nodes
srun --nodes=10 --ntasks=10 \
    python environments/gsm8k_server.py serve --slurm true
```

`ServerManager` automatically discovers inference servers via `SLURM_JOB_NODELIST`.

Sources: [SLURM.md:1-56](), [atroposlib/envs/server_handling/server_manager.py:81-149]()

## Configuration and Customization

Environment behavior is controlled through configuration classes and CLI arguments. The configuration system uses Pydantic models with CLI override capability.

```mermaid
graph TD
    ConfigInit["`config_init()`<br/>Default Settings"]
    CLIArgs["CLI Arguments<br/>--env.*, --openai.*"]
    EnvConfig["`BaseEnvConfig`<br/>Training Parameters"]
    ServerConfig["`APIServerConfig`<br/>Inference Settings"]
    
    ConfigInit --> EnvConfig
    ConfigInit --> ServerConfig
    CLIArgs --> EnvConfig  
    CLIArgs --> ServerConfig
    
    EnvConfig --> GroupSize["`group_size`<br/>Batch Grouping"]
    EnvConfig --> MaxWorkers["`max_num_workers`<br/>Concurrency"]
    EnvConfig --> WandB["`use_wandb`<br/>Logging"]
    
    ServerConfig --> ModelName["`model_name`<br/>LLM Identifier"]
    ServerConfig --> BaseURL["`base_url`<br/>API Endpoint"]
    ServerConfig --> MaxReq["`num_max_requests_at_once`<br/>Rate Limiting"]
```

**Configuration Flow and Key Parameters**

Sources: [atroposlib/envs/README.md:61](), [CONFIG.md](), [README.md:319-342]()

This completes the overview of using Atropos in practice. For specific details about installation, running environments, training integration, API usage, debugging tools, and distributed deployment, refer to the respective sub-pages.

---

