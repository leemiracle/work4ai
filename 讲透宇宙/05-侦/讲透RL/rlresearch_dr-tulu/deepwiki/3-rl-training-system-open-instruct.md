<!-- source: DeepWiki mcp.deepwiki.com · repo rlresearch/dr-tulu · page 3 RL Training System (open-instruct) · fetched 2026-11-13 -->

# RL Training System (open-instruct)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/open-instruct/README.md](rl/open-instruct/README.md)
- [rl/open-instruct/convert_rar_data.py](rl/open-instruct/convert_rar_data.py)
- [rl/open-instruct/train_dr_tulu.sh](rl/open-instruct/train_dr_tulu.sh)
- [rl/open-instruct/train_dr_tulu_mini_base.sh](rl/open-instruct/train_dr_tulu_mini_base.sh)

</details>



## Purpose and Scope

The RL Training System is responsible for training deep research models using reinforcement learning. Located in the `rl/open-instruct/` directory, this system is built on top of the [Open-Instruct](https://github.com/allenai/open-instruct) codebase (commit [d075e4b](https://github.com/allenai/open-instruct/commit/d075e4bdcfc71b7713e789d2921016e0d84ee1fa)) and implements Group Relative Policy Optimization (GRPO) with tool-augmented training capabilities.

The training system enables:
- **Tool-augmented RL**: Models can call external tools (search, browse) during training rollouts via the MCP backend
- **Adaptive rubric rewards**: Dynamic evaluation criteria that evolve during training
- **Distributed training**: Ray-orchestrated multi-node training with DeepSpeed ZeRO-3
- **High-throughput inference**: vLLM engines for efficient rollout generation

This page provides an overview of the training system architecture, its core components, and how they work together. For specific implementation details, see:
- Environment setup and dependencies: [Page 3.1 - Environment Setup and Configuration](#3.1)
- GRPO training pipeline details: [Page 3.2 - Training Pipeline and GRPO Algorithm](#3.2)
- Reward calculation systems: [Page 3.3 - Reward Systems](#3.3)
- Tool usage during training: [Page 3.4 - Tool Integration in Training](#3.4)
- Distributed training setup: [Page 3.5 - Distributed Training Architecture](#3.5)

For information about using trained models with the agent library, see [Page 2 - Agent Library](#2).

**Sources:** [rl/open-instruct/README.md:1-9](), [rl/open-instruct/train_dr_tulu.sh:1-84]()

---

## System Architecture

The RL Training System uses a distributed architecture orchestrated by Ray, with separate processes for policy training and rollout generation. The system integrates MCP tools for web search and browsing during training rollouts.

### High-Level System Architecture

```mermaid
graph TB
    subgraph EntryPoint["Entry Points"]
        TrainScript["train_dr_tulu.sh"]
        MiniScript["train_dr_tulu_mini_base.sh"]
    end
    
    subgraph RayCluster["Ray Cluster"]
        HeadNode["Ray Head Node<br/>ray start --head"]
        WorkerNode["Ray Worker Node(s)<br/>ray start --address"]
    end
    
    subgraph TrainingCore["Training Core (grpo_fast.py)"]
        MainLoop["Main Training Loop"]
        GenThread["Generation Thread"]
        DataThread["Data Preparation Thread"]
        TrainThread["Training Thread"]
    end
    
    subgraph InferenceLayer["Inference Layer"]
        VLLM1["vLLM Engine 1"]
        VLLM2["vLLM Engine 2"]
        VLLM3["vLLM Engine 3"]
        VLLM4["vLLM Engine 4"]
        VLLMMore["..."]
    end
    
    subgraph TrainingLayer["Training Layer"]
        Learner1["PolicyTrainerRayProcess 1<br/>DeepSpeed ZeRO-3"]
        Learner2["PolicyTrainerRayProcess 2<br/>DeepSpeed ZeRO-3"]
        Learner3["PolicyTrainerRayProcess 3<br/>DeepSpeed ZeRO-3"]
        Learner4["PolicyTrainerRayProcess 4<br/>DeepSpeed ZeRO-3"]
    end
    
    subgraph ToolLayer["Tool Layer"]
        MCPServer["MCP Server<br/>dr_agent.mcp_backend.main"]
        ToolActor["ToolActor<br/>Tool Call Executor"]
        SearchTool["snippet_search"]
        GoogleTool["google_search"]
        BrowseTool["browse_webpage"]
    end
    
    subgraph RewardSys["Reward System"]
        AdaptiveRubric["Adaptive Rubric Reward"]
        VerifiableReward["Verifiable Reward"]
        FormatReward["Format Reward"]
        RubricBuffer["Rubric Buffer"]
        JudgeAPI["GPT-4.1-mini Judge"]
    end
    
    subgraph DataSources["Data Sources"]
        TrainDataset["rl-research/dr-tulu-rl-data"]
        RaRMed["RaR-Medicine-20k-converted"]
        RaRSci["RaR-Science-20k-converted"]
    end
    
    TrainScript --> HeadNode
    MiniScript --> HeadNode
    HeadNode --> WorkerNode
    HeadNode --> MainLoop
    
    MainLoop --> GenThread
    MainLoop --> DataThread
    MainLoop --> TrainThread
    
    GenThread --> VLLM1
    GenThread --> VLLM2
    GenThread --> VLLM3
    GenThread --> VLLM4
    GenThread --> VLLMMore
    
    VLLM1 --> ToolActor
    VLLM2 --> ToolActor
    VLLM3 --> ToolActor
    VLLM4 --> ToolActor
    
    ToolActor --> MCPServer
    MCPServer --> SearchTool
    MCPServer --> GoogleTool
    MCPServer --> BrowseTool
    
    DataThread --> AdaptiveRubric
    DataThread --> VerifiableReward
    DataThread --> FormatReward
    
    AdaptiveRubric --> RubricBuffer
    AdaptiveRubric --> JudgeAPI
    
    TrainThread --> Learner1
    TrainThread --> Learner2
    TrainThread --> Learner3
    TrainThread --> Learner4
    
    Learner1 -.->|"Weight Broadcast"| VLLM1
    Learner2 -.->|"Weight Broadcast"| VLLM2
    Learner3 -.->|"Weight Broadcast"| VLLM3
    Learner4 -.->|"Weight Broadcast"| VLLM4
    
    TrainDataset --> MainLoop
    RaRMed --> MainLoop
    RaRSci --> MainLoop
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-84](), [rl/open-instruct/README.md:46-60]()

---

## Core Components

### Training Entry Points

The system provides two main training scripts:

| Script | Purpose | Configuration |
|--------|---------|---------------|
| `train_dr_tulu.sh` | Full-scale training | 2 nodes, 8 GPUs/node, 4 learners + 4 vLLM engines per node |
| `train_dr_tulu_mini_base.sh` | Test training | 1 GPU, 1 learner + 1 vLLM engine, Qwen3-0.6B model |

Both scripts invoke `open_instruct/grpo_fast.py` with different configurations. The mini script is useful for testing your setup before running full distributed training.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:1-84](), [rl/open-instruct/train_dr_tulu_mini_base.sh:1-67](), [rl/open-instruct/README.md:69-74]()

### Ray Cluster Orchestration

Training uses Ray for distributed orchestration across multiple nodes:

```mermaid
graph TB
    subgraph Node1["Node 1 (Head)"]
        RayHead["ray start --head --port=8888"]
        Learner1_1["PolicyTrainerRayProcess 1"]
        Learner1_2["PolicyTrainerRayProcess 2"]
        Learner1_3["PolicyTrainerRayProcess 3"]
        Learner1_4["PolicyTrainerRayProcess 4"]
        VLLM1_1["vLLM Engine 1"]
        VLLM1_2["vLLM Engine 2"]
        VLLM1_3["vLLM Engine 3"]
        VLLM1_4["vLLM Engine 4"]
    end
    
    subgraph Node2["Node 2 (Worker)"]
        RayWorker["ray start --address=HEAD_IP:8888"]
        Learner2_1["PolicyTrainerRayProcess 5"]
        Learner2_2["PolicyTrainerRayProcess 6"]
        Learner2_3["PolicyTrainerRayProcess 7"]
        Learner2_4["PolicyTrainerRayProcess 8"]
        VLLM2_1["vLLM Engine 5"]
        VLLM2_2["vLLM Engine 6"]
        VLLM2_3["vLLM Engine 7"]
        VLLM2_4["vLLM Engine 8"]
    end
    
    RayHead --> Learner1_1
    RayHead --> Learner1_2
    RayHead --> Learner1_3
    RayHead --> Learner1_4
    RayHead --> VLLM1_1
    RayHead --> VLLM1_2
    RayHead --> VLLM1_3
    RayHead --> VLLM1_4
    
    RayWorker --> Learner2_1
    RayWorker --> Learner2_2
    RayWorker --> Learner2_3
    RayWorker --> Learner2_4
    RayWorker --> VLLM2_1
    RayWorker --> VLLM2_2
    RayWorker --> VLLM2_3
    RayWorker --> VLLM2_4
    
    RayHead -.->|"Cluster Coordination"| RayWorker
```

**Ray Setup Commands:**
```bash
# On head node
ray start --head --port=8888 --dashboard-host=0.0.0.0

# On worker node(s)
ray start --address="{HEAD_IP}:8888" --block --dashboard-host=0.0.0.0
```

**Sources:** [rl/open-instruct/README.md:49-59]()

### GRPO Training Algorithm

The system implements GRPO (Group Relative Policy Optimization) in `open_instruct/grpo_fast.py`. Key algorithm characteristics:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `num_samples_per_prompt_rollout` | 8 | Samples generated per prompt for advantage estimation |
| `num_unique_prompts_rollout` | 32 | Number of unique prompts per rollout |
| `beta` | 0.001 | KL divergence penalty coefficient |
| `learning_rate` | 5e-7 | Learning rate for policy updates |
| `kl_estimator` | kl3 | KL divergence estimation method |

The algorithm uses group-based advantage estimation, where advantages are computed relative to other responses for the same prompt. This enables learning without a value function baseline.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:31-84](), [rl/open-instruct/train_dr_tulu_mini_base.sh:15-67]()

### Training and Inference Separation

The system separates policy training from rollout generation for efficiency:

```mermaid
graph TB
    subgraph Generation["Generation Process"]
        PromptSample["Sample Prompts<br/>from Dataset Mixer"]
        VLLMGen["vLLM Engines<br/>Generate Responses<br/>with Tool Calls"]
        ToolExec["ToolActor<br/>Execute MCP Tools"]
        ResponseQueue["Response Queue"]
    end
    
    subgraph Training["Training Process"]
        RewardCalc["Calculate Rewards"]
        AdvCalc["Compute Advantages"]
        PolicyUpdate["PolicyTrainerRayProcess<br/>DeepSpeed ZeRO-3 Update"]
        WeightBroadcast["Broadcast Weights<br/>to vLLM"]
    end
    
    PromptSample --> VLLMGen
    VLLMGen --> ToolExec
    ToolExec -.->|"Tool Results"| VLLMGen
    VLLMGen --> ResponseQueue
    
    ResponseQueue --> RewardCalc
    RewardCalc --> AdvCalc
    AdvCalc --> PolicyUpdate
    PolicyUpdate --> WeightBroadcast
    WeightBroadcast -.->|"Updated Weights"| VLLMGen
```

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `PolicyTrainerRayProcess` | DeepSpeed ZeRO-3 | Distributed policy training across multiple GPUs |
| vLLM Engines | vLLM ≥0.8.5.post1 | High-throughput parallel inference for rollouts |
| `ToolActor` | Ray actor | Execute MCP tool calls during generation |
| Weight Broadcasting | Ray remote | Synchronize trained weights to inference engines |
| Reference Policy | Separate vLLM instance | Stable reference for KL divergence calculation |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:63-67](), [rl/open-instruct/README.md:76-89]()

### Dataset Configuration

Training data is configured via the `--dataset_mixer_list` parameter:

```bash
--dataset_mixer_list rl-research/dr-tulu-rl-data 1.0 \
                      rl-rag/RaR-Medicine-20k-o3-mini-converted 3000 \
                      rl-rag/RaR-Science-20k-o3-mini-converted 1000
```

Format: `<dataset_name> <weight_or_count>`
- If weight is a float (0.0-1.0), it represents sampling probability
- If weight is an integer >1, it represents number of examples to sample

The `convert_rar_data.py` script converts RaR datasets to the required format with rubrics and ground truth fields.

**Sources:** [rl/open-instruct/train_dr_tulu.sh:2-5, 43-44](), [rl/open-instruct/convert_rar_data.py:1-53]()

### External Services and APIs

The training system integrates with several external services:

| Service | Environment Variable | Purpose |
|---------|---------------------|---------|
| SERPER API | `SERPER_API_KEY` | Google search via `google_search` tool |
| Semantic Scholar | `S2_API_KEY` | Academic paper search via `snippet_search` |
| JINA API | `JINA_API_KEY` | Optional web page browsing |
| OpenAI API | `OPENAI_API_KEY` | GPT-4.1-mini as rubric judge |
| Weights & Biases | `WANDB_API_KEY` | Training metrics tracking |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:7-15](), [rl/open-instruct/README.md:29-38]()

---

## Training Workflow

### Asynchronous Training Pipeline

The training system uses an asynchronous pipeline architecture with three concurrent threads:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Gen as Generation Thread
    participant Data as Data Prep Thread
    participant Train as Training Thread
    participant VLLM as vLLM Engines
    participant Tools as MCP Tools
    participant Learner as PolicyTrainerRayProcess
    
    Main->>Gen: Start generation for step N
    Main->>Data: Start data prep for step N-1
    Main->>Train: Start training for step N-2
    
    Gen->>VLLM: Sample 32 prompts
    loop 8 samples per prompt
        VLLM->>VLLM: Generate tokens
        alt Tool call detected
            VLLM->>Tools: Execute tool (search/browse)
            Tools-->>VLLM: Tool results
            VLLM->>VLLM: Continue generation
        end
    end
    VLLM-->>Gen: 256 responses with tool traces
    
    Data->>Data: Calculate adaptive rubric rewards
    Data->>Data: Calculate verifiable rewards
    Data->>Data: Calculate format rewards
    Data->>Data: Compute advantages
    Data-->>Train: Training batch ready
    
    Train->>Learner: Forward pass
    Train->>Learner: Backward pass
    Train->>Learner: Optimizer step
    Learner-->>VLLM: Broadcast updated weights
    
    Main->>Main: Continue to step N+1
```

**Pipeline Stages:**

1. **Generation Thread**: Produces rollouts using vLLM engines with tool calls
   - Samples `num_unique_prompts_rollout` prompts (default: 32)
   - Generates `num_samples_per_prompt_rollout` responses per prompt (default: 8)
   - Executes up to `max_tool_calls` tool calls per response (default: 10)

2. **Data Preparation Thread**: Computes rewards and advantages
   - Adaptive rubric rewards (GPT-4.1-mini judge)
   - Verifiable rewards (ground truth comparison)
   - Format rewards (structural correctness)
   - Group-based advantage estimation

3. **Training Thread**: Updates policy parameters
   - DeepSpeed ZeRO-3 distributed training
   - Broadcasts updated weights to vLLM engines
   - Updates reference policy for KL divergence

**Sources:** [rl/open-instruct/train_dr_tulu.sh:31-84]()

### Training Configuration

Key training parameters from `train_dr_tulu.sh`:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--model_name_or_path` | `rl-research/DR-Tulu-SFT-8B` | Initial model checkpoint |
| `--num_samples_per_prompt_rollout` | 8 | Responses per prompt |
| `--num_unique_prompts_rollout` | 32 | Prompts per rollout |
| `--learning_rate` | 5e-7 | Policy update learning rate |
| `--beta` | 0.001 | KL divergence penalty |
| `--temperature` | 1.0 | Sampling temperature |
| `--max_token_length` | 10240 | Maximum completion tokens |
| `--response_length` | 16384 | vLLM max response length |
| `--deepspeed_stage` | 3 | DeepSpeed ZeRO stage |
| `--num_learners_per_node` | 4 | Policy trainers per node |
| `--vllm_num_engines` | 4 | vLLM engines per node |
| `--max_tool_calls` | 10 | Maximum tool calls per response |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:31-84]()

### Tool Call Workflow During Training

```mermaid
graph TB
    subgraph Prompt["Prompt Processing"]
        UserQuery["User Query<br/>from Dataset"]
        SystemPrompt["System Prompt<br/>unified_tool_calling_v20250907.yaml"]
    end
    
    subgraph Generation["vLLM Generation"]
        TokenGen["Token Generation"]
        ToolDetect["Tool Call Detection<br/>mcp_parser_name: v20250824"]
        ToolMask["Tool Call Masking<br/>Don't train on tool outputs"]
    end
    
    subgraph Execution["Tool Execution"]
        ToolActor["ToolActor"]
        MCPServer["MCP Server<br/>:8003/mcp"]
        SnippetSearch["snippet_search"]
        GoogleSearch["google_search"]
        BrowseWeb["browse_webpage"]
    end
    
    subgraph Response["Response Processing"]
        FinalResp["Final Response<br/>with Citations"]
        ToolTrace["Tool Call Trace<br/>for Reward Calculation"]
    end
    
    UserQuery --> TokenGen
    SystemPrompt --> TokenGen
    TokenGen --> ToolDetect
    
    ToolDetect -->|"Tool call detected"| ToolActor
    ToolActor --> MCPServer
    MCPServer --> SnippetSearch
    MCPServer --> GoogleSearch
    MCPServer --> BrowseWeb
    
    SnippetSearch -.->|"Results"| TokenGen
    GoogleSearch -.->|"Results"| TokenGen
    BrowseWeb -.->|"Results"| TokenGen
    
    ToolDetect --> ToolMask
    TokenGen --> FinalResp
    TokenGen --> ToolTrace
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:75-83](), [rl/open-instruct/README.md:76-89]()

---

## Environment Configuration

### Required Environment Variables

The training system requires several environment variables to be set:

```bash
# API Keys (store in .env file)
export WANDB_API_KEY=xxx          # Weights & Biases for tracking
export OPENAI_API_KEY=xxx         # GPT-4.1-mini for rubric judging
export SERPER_API_KEY=xxx         # Google search API
export S2_API_KEY=xxx             # Semantic Scholar API
export JINA_API_KEY=xxx           # Optional: JINA browser API

# Training Configuration
export CRAWL4AI_BLOCKLIST_PATH=/path/to/blocklist.txt
export MCP_MAX_CONCURRENT_CALLS=512
export VLLM_ALLOW_LONG_MAX_MODEL_LEN=1
export RUBRIC_JUDGE_MODEL=gpt-4.1-mini
export MCP_CACHE_DIR=.cache-${RANDOM}
export MCP_TRANSPORT_PORT=8003
```

**Sources:** [rl/open-instruct/train_dr_tulu.sh:7-24](), [rl/open-instruct/README.md:29-36]()

### Dependency Management

The system uses `uv` for dependency management:

```bash
# Install all dependencies
uv sync

# Run training with extra compile dependencies
uv run --extra compile python open_instruct/grpo_fast.py ...
```

**Key Dependencies:**

| Package | Purpose |
|---------|---------|
| `deepspeed==0.15.4` | Distributed training with ZeRO-3 optimization |
| `ray[default]>=2.44.1` | Multi-node orchestration |
| `vllm>=0.8.5.post1` | High-throughput LLM inference |
| `transformers>=4.52.4` | Model loading and tokenization |
| `wandb==0.18.1` | Experiment tracking |
| `litellm` | Unified LLM API for rubric judge |
| `dr-agent>=0.1.0` | MCP tool integration |

**Sources:** [rl/open-instruct/README.md:24-27]()

---

## Resource Requirements

### Full-Scale Training Configuration

The default `train_dr_tulu.sh` configuration requires:

| Resource | Specification |
|----------|--------------|
| Nodes | 2 (1 head + 1 worker) |
| GPUs per Node | 8 (e.g., 8× H100 80GB or A100 80GB) |
| GPUs Total | 16 |
| Learners | 8 (4 per node) |
| vLLM Engines | 8 (4 per node) |
| DeepSpeed Stage | ZeRO-3 |
| Network | InfiniBand or high-speed interconnect |

**Sources:** [rl/open-instruct/train_dr_tulu.sh:63-67]()

### Mini Test Configuration

The `train_dr_tulu_mini_base.sh` script enables testing on a single GPU:

| Resource | Specification |
|----------|--------------|
| Nodes | 1 |
| GPUs | 1 |
| Learners | 1 |
| vLLM Engines | 1 |
| Model | Qwen/Qwen3-0.6B |
| GPU Memory Utilization | 0.3 (30%) |
| Special Flags | `--single_gpu_mode True`, `--vllm_sync_backend gloo` |

This configuration is useful for validating your setup before attempting distributed training.

**Sources:** [rl/open-instruct/train_dr_tulu_mini_base.sh:1-67](), [rl/open-instruct/README.md:69-74]()

### Software Requirements

- Python 3.10 or 3.11 (Python 3.12 not supported)
- CUDA-compatible GPU drivers
- Ray cluster with head and worker nodes
- Docker (optional but recommended)

**Sources:** [rl/open-instruct/README.md:40-43]()

---

## Getting Started

To begin training:

1. **Install dependencies**: See [Environment Setup](#3.1)
2. **Set up Ray cluster**: Initialize head and worker nodes
3. **Configure training**: Set environment variables in `train_dr_tulu.sh`
4. **Launch training**: Execute `python open_instruct/grpo_fast.py` with appropriate arguments
5. **Monitor progress**: Track metrics in WandB or TensorBoard

For detailed setup instructions, see [Setting Up Training](#4.3).

**Sources:** [rl/open-instruct/README.md:12-48]()

---

