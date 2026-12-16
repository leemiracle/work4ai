<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/atropos · page 1 Overview · fetched 2026-11-13 -->

# Overview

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



Atropos is a distributed reinforcement learning framework designed for training language models across diverse, heterogeneous tasks. Named after the Greek Fate who cut the thread of life, Atropos guides language models toward their optimal potential through reinforcement learning.

## What is Atropos?

Atropos is an **environment microservice framework** for asynchronous RL with LLMs. It decouples three critical components of the RL training loop:

1. **Data Generation** (Environments): Multiple independent environments generate training trajectories
2. **Data Aggregation** (API Server): A central server buffers and batches heterogeneous experience data
3. **Policy Optimization** (Trainers): Training systems consume batches and update model weights

This architecture enables:
- **Heterogeneous multi-task training**: Different environments (math, code, tool use, games) contribute to the same model
- **Asynchronous operation**: Environments generate data at different speeds without blocking each other
- **Horizontal scalability**: Add more environment instances or inference servers as needed
- **Flexible RL algorithms**: Support for GRPO, DPO, PPO, and custom training methods

**Key Documentation Pages**:
- Installation and usage: [Installation and Quick Start](#1.1)
- Core concepts: [Key Concepts and Terminology](#1.2)
- Environment implementation: [BaseEnv Framework](#2.1)
- API server details: [API Server and Trajectory Management](#2.2)
- Server/inference: [Server Management and Inference](#2.3)

**Sources**: [README.md:1-41](), [atroposlib/envs/base.py:1-1020]()

---

## System Architecture

Atropos implements a distributed architecture with three primary layers and asynchronous communication between components.

### Complete System Architecture

```mermaid
graph TB
    subgraph "Central Coordination Layer"
        API["APIServer<br/>FastAPI Application<br/>Port 8000"]
        Queue["In-Memory Queue<br/>ScoredData Buffer"]
        Registry["Environment Registry<br/>& Status Tracking"]
    end
    
    subgraph "Environment Layer (Data Producers)"
        BaseEnv["BaseEnv<br/>Abstract Base Class"]
        
        Math["Math Environments<br/>GSM8k, InfiniteMath"]
        Code["Code Environments<br/>Coding, SWE"]
        Tool["Tool Use Environments<br/>Tool Calling, Interleaved"]
        Eval["Evaluation Environments<br/>Verifiers, Arena, RefusalBench"]
        Community["Community Environments<br/>Lean, Router, Punchline, etc."]
        
        BaseEnv -.->|inherits| Math
        BaseEnv -.->|inherits| Code
        BaseEnv -.->|inherits| Tool
        BaseEnv -.->|inherits| Eval
        BaseEnv -.->|inherits| Community
    end
    
    subgraph "Inference Layer (Model Serving)"
        SM["ServerManager<br/>Orchestrator"]
        MS["ManagedServer<br/>Token/Logprob Tracking"]
        
        VLLM["vLLM Servers<br/>Distributed"]
        SGLang["SGLang Servers<br/>Distributed"]
        OpenAI["OpenAI API<br/>External"]
        TRL["TRL vLLM<br/>Specialized"]
        
        SM --> MS
        MS --> VLLM
        MS --> SGLang
        MS --> OpenAI
        MS --> TRL
    end
    
    subgraph "Training Layer (Data Consumers)"
        GRPO["GRPO Trainer<br/>example_trainer/grpo.py"]
        Axolotl["Axolotl Integration<br/>External Framework"]
        Custom["Custom Trainers<br/>User-Defined"]
    end
    
    subgraph "Monitoring & Logging"
        WandB["Weights & Biases<br/>Metrics & Visualization"]
        Watcher["inference-node-wandb-watcher<br/>Health Monitoring"]
    end
    
    Math -->|"POST /scored_data<br/>ScoredDataGroup"| API
    Code -->|"POST /scored_data"| API
    Tool -->|"POST /scored_data"| API
    Eval -->|"POST /scored_data"| API
    Community -->|"POST /scored_data"| API
    
    Math -.->|"inference requests"| SM
    Code -.->|"inference requests"| SM
    Tool -.->|"inference requests"| SM
    Eval -.->|"inference requests"| SM
    Community -.->|"inference requests"| SM
    
    API --> Queue
    API --> Registry
    
    Queue -->|"GET /batch"| GRPO
    Queue -->|"GET /batch"| Axolotl
    Queue -->|"GET /batch"| Custom
    
    GRPO -->|"POST /register"| API
    Axolotl -->|"POST /register"| API
    Custom -->|"POST /register"| API
    
    Math -.->|metrics| WandB
    Code -.->|metrics| WandB
    Tool -.->|metrics| WandB
    GRPO -.->|"training metrics"| WandB
    Axolotl -.->|"training metrics"| WandB
    
    Watcher -->|monitor| VLLM
    Watcher -->|monitor| SGLang
    Watcher -.->|"health metrics"| WandB
```

**Architecture Highlights**:

1. **Central Coordination** (`APIServer`): Acts as trajectory handler, buffering `ScoredDataGroup` objects from environments and serving batches to trainers
2. **Environment Layer**: Multiple independent environments generate experience data by solving tasks and scoring results
3. **Inference Layer**: `ServerManager` orchestrates multiple inference backends, with `ManagedServer` providing automatic token/logprob tracking
4. **Training Layer**: Trainers consume heterogeneous batches and update model weights

The architecture is **asynchronous and decoupled** - environments run at different speeds on different machines, with the `APIServer` handling synchronization. This enables heterogeneous, multi-modal training where diverse tasks contribute to unified training.

**Sources**: [README.md:27-37](), [atroposlib/envs/base.py:209-262](), [atroposlib/api/server.py:1-581](), [atroposlib/envs/server_handling/server_manager.py:41-364]()

---

## Core Components

### Environment Microservices

Environments are independent Python processes that inherit from `BaseEnv` and implement specific RL tasks. Each environment:

| Component | File/Class | Responsibility |
|-----------|-----------|----------------|
| Base Class | `atroposlib/envs/base.py::BaseEnv` | Abstract interface defining lifecycle methods |
| Task Setup | `async def setup()` | Load datasets, initialize state |
| Data Generation | `async def collect_trajectories()` | Generate multiple rollouts per prompt |
| Scoring | `async def score()` | Evaluate responses and assign rewards |
| Evaluation | `async def evaluate()` | Periodic testing on held-out sets |

Environments register with the API server via `POST /register-env` and continuously send `ScoredDataGroup` objects containing tokenized trajectories with rewards.

**Sources**: [atroposlib/envs/README.md:1-20](), [atroposlib/envs/base.py]()

## Environment Hierarchy

Environments inherit from `BaseEnv` and implement five core abstract methods. The framework provides 50+ environment implementations across multiple categories:

### Environment Categories and Implementation

```mermaid
graph TD
    BaseEnv["BaseEnv<br/>atroposlib/envs/base.py<br/>Abstract Interface"]
    
    subgraph "Core Abstract Methods"
        Setup["setup: Load datasets"]
        GetNext["get_next_item: Retrieve tasks"]
        Collect["collect_trajectory: Generate responses"]
        Score["score: Evaluate & reward"]
        Evaluate["evaluate: Periodic testing"]
    end
    
    BaseEnv --> Setup
    BaseEnv --> GetNext
    BaseEnv --> Collect
    BaseEnv --> Score
    BaseEnv --> Evaluate
    
    subgraph "Mathematical Reasoning"
        GSM8k["GSM8kEnv<br/>Grade school math"]
        Math["MathEnv<br/>Multi-mode: normal/judge/self-correct"]
        InfiniteMath["InfiniteMathEnv<br/>Curriculum-based generation"]
    end
    
    subgraph "Code Generation"
        Coding["CodingEnv<br/>Function & stdio problems"]
        SWE["SWERLEnv<br/>Software engineering patches"]
    end
    
    subgraph "Tool & Agent Tasks"
        ToolCall["SingleToolCallingEnv<br/>Single tool invocation"]
        Interleaved["InterleavedInlineEnv<br/>Multi-turn tool use"]
        InstructionFollow["InstructionFollowingEnv<br/>Adaptive curriculum"]
    end
    
    subgraph "RLAIF & Alignment"
        RLAIF["RLAIFEnv<br/>AI feedback preferences"]
        Philosophical["PhilosophicalRLAIFEnv<br/>Philosophy preferences"]
        Refusal["RefusalBenchEnv<br/>Refusal behavior"]
    end
    
    subgraph "Evaluation Benchmarks"
        Verifiers["VerifiersEval<br/>Multiple reward functions"]
        Arena["ArenaHardEnv<br/>LLM-as-judge"]
        Pairwise["PairwiseJudgementEnv<br/>Choice & ties mode"]
    end
    
    subgraph "Community Contributions"
        Lean["Lean Proof Env"]
        Router["Router Env"]
        Playwright["Playwright Agent"]
        Pokemon["Pokemon Showdown"]
        Others["50+ more environments"]
    end
    
    BaseEnv -.->|inherits| GSM8k
    BaseEnv -.->|inherits| Math
    BaseEnv -.->|inherits| InfiniteMath
    BaseEnv -.->|inherits| Coding
    BaseEnv -.->|inherits| SWE
    BaseEnv -.->|inherits| ToolCall
    BaseEnv -.->|inherits| Interleaved
    BaseEnv -.->|inherits| InstructionFollow
    BaseEnv -.->|inherits| RLAIF
    BaseEnv -.->|inherits| Philosophical
    BaseEnv -.->|inherits| Refusal
    BaseEnv -.->|inherits| Verifiers
    BaseEnv -.->|inherits| Arena
    BaseEnv -.->|inherits| Pairwise
    BaseEnv -.->|inherits| Lean
    BaseEnv -.->|inherits| Router
    BaseEnv -.->|inherits| Playwright
    BaseEnv -.->|inherits| Pokemon
    BaseEnv -.->|inherits| Others
```

**Environment Responsibilities**:
- **Mathematical Reasoning**: Focus on mathematical problem-solving with curriculum learning and multi-mode training
- **Code Generation**: Execute and verify generated code with sandboxed execution
- **Tool & Agent Tasks**: Enable models to use external tools and follow complex instructions
- **RLAIF & Alignment**: Train models using AI feedback and alignment criteria
- **Evaluation Benchmarks**: Standardized testing on established benchmarks
- **Community**: 50+ diverse environments contributed by the community

The `BaseEnv` interface enforces consistency while allowing domain-specific customization through the five core abstract methods.

**Sources**: [atroposlib/envs/base.py:209-462](), [environments/gsm8k_server.py:39-370](), [environments/]()

---

## Inference Infrastructure

The server handling system provides sophisticated load-balanced access to LLM inference endpoints with automatic token tracking:

### Server Infrastructure and Request Flow

```mermaid
graph TB
    subgraph "Configuration Layer"
        EnvConfig["BaseEnvConfig<br/>group_size, max_workers, etc."]
        ServerConfig["APIServerConfig<br/>model, base_url, api_key"]
        ReasoningConfig["ReasoningConfig<br/>thinking_mode, effort, max_tokens"]
    end
    
    subgraph "Server Management"
        SM["ServerManager<br/>Multi-server orchestration"]
        
        MS1["ManagedServer Instance 1<br/>Token tracking enabled"]
        MS2["ManagedServer Instance 2<br/>Token tracking enabled"]
        MSN["ManagedServer Instance N<br/>Token tracking enabled"]
        
        SM -->|manages| MS1
        SM -->|manages| MS2
        SM -->|manages| MSN
    end
    
    subgraph "Server Implementations"
        APIServerBase["APIServer<br/>Abstract base class"]
        
        OpenAIServer["OpenAIServer<br/>Standard OpenAI API"]
        VLLMServer["VLLMServer<br/>Native /generate endpoint"]
        SGLangServer["SGLangServer<br/>SGLang native API"]
        TRLServer["TrlVllmServer<br/>TRL wrapper"]
        
        APIServerBase -.->|implements| OpenAIServer
        APIServerBase -.->|implements| VLLMServer
        APIServerBase -.->|implements| SGLangServer
        APIServerBase -.->|implements| TRLServer
    end
    
    subgraph "Request Processing"
        ReqRouter["Request Router<br/>wait_for_sem"]
        LoadBalance["Load Balancer<br/>Select most available"]
        Semaphore["AsyncSemWithAdaptiveWeight<br/>Concurrency control"]
        
        ReqRouter --> LoadBalance
        LoadBalance --> Semaphore
    end
    
    subgraph "External Endpoints"
        VLLM1["vLLM Server 1<br/>Port 9000"]
        VLLM2["vLLM Server 2<br/>Port 9001"]
        SGLang1["SGLang Server<br/>Port 9002"]
        OpenAI["OpenAI API<br/>api.openai.com"]
    end
    
    EnvConfig --> SM
    ServerConfig --> SM
    ReasoningConfig --> SM
    
    MS1 -.->|wraps| OpenAIServer
    MS2 -.->|wraps| VLLMServer
    MSN -.->|wraps| SGLangServer
    
    SM --> ReqRouter
    
    Semaphore -->|"HTTP request"| VLLM1
    Semaphore -->|"HTTP request"| VLLM2
    Semaphore -->|"HTTP request"| SGLang1
    Semaphore -->|"HTTP request"| OpenAI
    
    OpenAIServer -.->|"connects to"| OpenAI
    VLLMServer -.->|"connects to"| VLLM1
    VLLMServer -.->|"connects to"| VLLM2
    SGLangServer -.->|"connects to"| SGLang1
    
    subgraph "Response Processing"
        Tokenize["Tokenization"]
        Alignment["Token/Logprob Alignment"]
        SeqNode["SequenceNode Creation<br/>tokens, masked_tokens, logprobs"]
        
        VLLM1 --> Tokenize
        VLLM2 --> Tokenize
        SGLang1 --> Tokenize
        OpenAI --> Tokenize
        
        Tokenize --> Alignment
        Alignment --> SeqNode
    end
    
    SeqNode -.->|"returns to"| MS1
    SeqNode -.->|"returns to"| MS2
    SeqNode -.->|"returns to"| MSN
```

**Key Features**:

1. **Configuration Layer**: Three-tier configuration (environment, server, reasoning) provides fine-grained control
2. **Server Management**: `ServerManager` orchestrates multiple `ManagedServer` instances, each wrapping a specific server type
3. **Request Processing**: Adaptive semaphores control concurrency, load balancer selects the most available server
4. **Response Processing**: `ManagedServer` automatically handles tokenization and alignment, producing `SequenceNode` objects with properly masked tokens and logprobs

The system is **inference agnostic** - environments use the same interface regardless of backend (vLLM, SGLang, OpenAI), and `ManagedServer` handles the complexities of token tracking across different API formats.

**Key Classes**:
- `ServerManager`: [atroposlib/envs/server_handling/server_manager.py:41-364]()
- `ManagedServer`: [atroposlib/envs/server_handling/managed_server.py:45-519]()
- `APIServer`: [atroposlib/envs/server_handling/server_baseline.py:131-439]()
- `VLLMServer`: [atroposlib/envs/server_handling/vllm_server.py:18-217]()
- `SGLangServer`: [atroposlib/envs/server_handling/sglang_server.py:15-230]()
- `SequenceNode`: [atroposlib/envs/server_handling/managed_server.py:26-43]()

**Sources**: [atroposlib/envs/server_handling/server_manager.py:41-364](), [atroposlib/envs/server_handling/managed_server.py:45-519](), [atroposlib/envs/README.md:20-110]()

---

## Training Data Flow

The complete pipeline from task selection through policy optimization:

### Training Data Flow - From Generation to Optimization

```mermaid
flowchart TB
    subgraph "1. Task Selection"
        Dataset[("Dataset<br/>GSM8k, APPS, etc.")]
        Curriculum["Curriculum System<br/>Difficulty tracking"]
        Blacklist["Blacklist<br/>Solved problems"]
        
        Dataset --> GetNext["get_next_item"]
        Curriculum --> GetNext
        Blacklist -.->|filter| GetNext
        GetNext --> Item["Item<br/>problem + metadata"]
    end
    
    subgraph "2. Generation Phase"
        Item --> Prompt["Format Prompt<br/>system + user + few-shot"]
        Prompt --> MSContext["ManagedServer Context"]
        
        MSContext --> GenReq["Generate Completions<br/>n=group_size"]
        GenReq --> LLM["LLM Inference"]
        LLM --> Responses["n Responses"]
        
        Responses --> Extract["Extract Content<br/>parse think tags, tool calls, etc."]
    end
    
    subgraph "3. Execution & Verification"
        Extract --> CheckType{Task Type?}
        
        CheckType -->|Math| MathVerify["Math Verification<br/>latex2sympy, math_verify"]
        CheckType -->|Code| CodeExec["Code Execution<br/>Modal sandbox"]
        CheckType -->|Tool Use| ToolExec["Tool Execution<br/>calculator, python_interpreter"]
        CheckType -->|RLAIF| Judge["Judge LLM<br/>Preference evaluation"]
        
        MathVerify --> Results["Execution Results"]
        CodeExec --> Results
        ToolExec --> Results
        Judge --> Results
    end
    
    subgraph "4. Scoring & Rewards"
        Results --> BaseReward["Base Reward<br/>1.0 correct, -1.0 incorrect"]
        BaseReward --> Bonuses["Apply Bonuses<br/>think_block, boxed_answer, tool_usage"]
        Bonuses --> Advantages["Calculate Advantages<br/>GRPO normalization"]
        
        Advantages --> SDG["ScoredDataGroup<br/>tokens, masks, scores, advantages"]
    end
    
    subgraph "5. Aggregation & Batching"
        SDG --> APIQueue["API Server Queue"]
        APIQueue --> Allocation["Batch Formation<br/>grab_batch_with_minimum_allocations"]
        
        Allocation --> Batch["Training Batch<br/>Mixed from multiple envs"]
    end
    
    subgraph "6. Policy Optimization"
        Batch --> Trainer["GRPO Trainer"]
        Trainer --> Loss["Compute Loss<br/>Group-relative advantages"]
        Loss --> Backward["Backpropagation"]
        Backward --> UpdateModel["Update Model Weights"]
        
        UpdateModel --> Checkpoint["Save Checkpoint"]
        Checkpoint -.->|"restart with new weights"| LLM
    end
    
    subgraph "7. Metrics & Monitoring"
        SDG -.->|log| WandB["WandB Logging"]
        UpdateModel -.->|log| WandB
        Trainer -.->|log| WandB
        
        WandB --> Dashboard["WandB Dashboard<br/>Rollouts, metrics, curves"]
    end
```

**Pipeline Stages**:

1. **Task Selection**: Curriculum and blacklist systems ensure appropriate difficulty and avoid repetition
2. **Generation**: `ManagedServer` handles inference with automatic token tracking
3. **Execution**: Task-specific verification (math proofs, code execution, tool calls, judge evaluation)
4. **Scoring**: Base rewards with bonuses for good practices (reasoning, formatting, tool usage)
5. **Aggregation**: `APIServer` batches data from multiple environments with fair allocation
6. **Optimization**: GRPO trainer uses group-relative advantages for policy updates
7. **Monitoring**: Comprehensive logging to WandB for experiment tracking

The system supports **multiple RL algorithms** (GRPO, DPO, RLHF) and **heterogeneous environments** contributing to the same training process.

**Sources**: [environments/gsm8k_server.py:123-226](), [atroposlib/api/server.py:345-390](), [example_trainer/grpo.py]()

---

## Central API Server

The API server (`atroposlib/api/server.py`) coordinates between environments and trainers:

**Core Endpoints**:

| Endpoint | Method | Purpose | Implementation |
|----------|--------|---------|----------------|
| `/register` | POST | Register trainer, initialize server state | [server.py:248-272]() |
| `/register-env` | POST | Register environment with weight/group_size | [server.py:274-315]() |
| `/scored_data` | POST | Submit single `ScoredDataGroup` | [server.py:410-412]() |
| `/scored_data_list` | POST | Submit list of `ScoredDataGroup` | [server.py:415-438]() |
| `/batch` | GET | Retrieve training batch | [server.py:345-390]() |
| `/status` | GET | Get current step and queue size | [server.py:441-450]() |
| `/status-env` | GET | Get environment-specific status | [server.py:452-562]() |

**Queue Management**: The server maintains an in-memory trajectory queue using:
- `grab_batch_with_minimum_allocations()`: Ensures minimum batch allocation for registered environments
- `grab_exact_from_heterogeneous_queue()`: Forms batches respecting environment weights
- `find_groups_summing_to_target()`: Handles mixed-size group buffering

**Sources**: [atroposlib/api/server.py:1-581](), [atroposlib/api/utils.py]()

---

## Deployment Topology

Atropos scales across distributed infrastructure, with automatic server discovery on SLURM clusters:

### Deployment Topology - SLURM Cluster Integration

```mermaid
graph TB
    subgraph "SLURM Cluster"
        subgraph "Training Node (Node 0)"
            APIServer["API Server<br/>run-api :8000"]
            Trainer["GRPO Trainer<br/>Rank 0"]
            DistRanks["Distributed Ranks<br/>1...N"]
        end
        
        subgraph "Inference Nodes (Nodes 1-M)"
            VLLM1["vLLM Server<br/>Node 1, GPU 0-7<br/>Ports 9000-9007"]
            VLLM2["vLLM Server<br/>Node 2, GPU 0-7<br/>Ports 9000-9007"]
            VLLMN["vLLM Server<br/>Node M, GPU 0-7<br/>Ports 9000-9007"]
            
            Watcher1["wandb-watcher<br/>Node 1"]
            Watcher2["wandb-watcher<br/>Node 2"]
            WatcherN["wandb-watcher<br/>Node M"]
        end
        
        subgraph "Environment Nodes (Nodes M+1...N)"
            EnvNode1["Environment Cluster 1<br/>8 workers"]
            EnvNode2["Environment Cluster 2<br/>8 workers"]
            EnvNodeK["Environment Cluster K<br/>8 workers"]
        end
    end
    
    subgraph "Environment Discovery"
        SlurmEnv["SLURM Environment Variables<br/>SLURM_JOB_NODELIST<br/>NUM_TRAINING_NODES<br/>INFER_TP"]
        
        SlurmEnv --> Discover["ServerManager Discovery<br/>slurm=True"]
        Discover --> NodeParse["Parse Node List<br/>scontrol show hostnames"]
        NodeParse --> URLGen["Generate URLs<br/>Skip training nodes<br/>8 // INFER_TP servers per node"]
    end
    
    subgraph "External Services"
        WandB["Weights & Biases<br/>Cloud logging"]
        Modal["Modal<br/>Code execution"]
    end
    
    URLGen -.->|configures| EnvNode1
    URLGen -.->|configures| EnvNode2
    URLGen -.->|configures| EnvNodeK
    
    EnvNode1 -->|inference| VLLM1
    EnvNode1 -->|inference| VLLM2
    EnvNode2 -->|inference| VLLM2
    EnvNode2 -->|inference| VLLMN
    EnvNodeK -->|inference| VLLMN
    
    EnvNode1 -->|"POST /scored_data"| APIServer
    EnvNode2 -->|"POST /scored_data"| APIServer
    EnvNodeK -->|"POST /scored_data"| APIServer
    
    APIServer -->|"GET /batch"| Trainer
    Trainer --> DistRanks
    
    Trainer -.->|"checkpoint updates"| VLLM1
    Trainer -.->|"checkpoint updates"| VLLM2
    Trainer -.->|"checkpoint updates"| VLLMN
    
    Watcher1 -.->|"/health_generate"| VLLM1
    Watcher2 -.->|"/health_generate"| VLLM2
    WatcherN -.->|"/health_generate"| VLLMN
    
    EnvNode1 -.->|metrics| WandB
    EnvNode2 -.->|metrics| WandB
    EnvNodeK -.->|metrics| WandB
    Trainer -.->|"training metrics"| WandB
    Watcher1 -.->|"health metrics"| WandB
    Watcher2 -.->|"health metrics"| WandB
    WatcherN -.->|"health metrics"| WandB
    
    EnvNode1 -.->|"code execution"| Modal
    EnvNode2 -.->|"code execution"| Modal
```

**Deployment Features**:

1. **Node Allocation**: Training (1 node), inference (M nodes with 8 GPUs each), environments (K nodes)
2. **Automatic Discovery**: `ServerManager` uses SLURM environment variables to discover inference servers without manual configuration
3. **GPU Utilization**: Each inference node runs 8 servers (or `8 // INFER_TP` when using tensor parallelism)
4. **Health Monitoring**: Dedicated watchers on each inference node log server health to WandB
5. **Distributed Training**: Trainer uses distributed ranks for multi-GPU training while maintaining centralized coordination

The architecture **separates concerns** (training, inference, data generation) enabling independent scaling and resource optimization. Environment nodes can be added/removed dynamically without affecting training.

**Sources**: [SLURM.md:1-176](), [atroposlib/envs/server_handling/server_manager.py:82-149]()

---

## Core Data Structures

Atropos uses several key data structures to represent trajectories and training data:

| Class | Location | Purpose | Key Fields |
|-------|----------|---------|------------|
| `Item` | [atroposlib/type_definitions.py]() | Task specification | Flexible typing for environment-specific data |
| `SequenceNode` | [managed_server.py:26-43]() | Tracked text sequence | `full_text`, `tokens`, `masked_tokens`, `logprobs`, `metadata` |
| `ScoredDataGroup` | [base.py:57-69]() | Training batch unit | `tokens`, `masks`, `scores`, `advantages`, `inference_logprobs`, `messages` |
| `ScoredDataItem` | [base.py:71-81]() | Single trajectory | Same as `ScoredDataGroup` but singular |

**Masking Convention**:
- `tokens`: Full unmasked token sequences (prompt + completion)
- `masked_tokens`: Training format with `-100` for prompt positions, actual token IDs for completion
- `logprobs`: Training format with `1.0` for masked positions, actual logprob values for completion
- **Why 1.0?** It represents an "obviously bad" probability (`e^1.0 ≈ 2.718 > 1.0`, invalid), making masked positions easy to identify during training

**Sources**: [atroposlib/envs/base.py:57-81](), [atroposlib/envs/server_handling/managed_server.py:26-43]()

---

## Package Structure

Atropos is distributed as the `atroposlib` PyPI package:

```mermaid
graph TD
    PKG["atroposlib<br/>pyproject.toml"]
    
    CLI["CLI Entry Points<br/>[project.scripts]"]
    ENVS["atroposlib/envs/<br/>Base environment framework"]
    API["atroposlib/api/<br/>FastAPI server"]
    UTILS["atroposlib/utils/<br/>Helper functions"]
    TESTS["atroposlib/tests/<br/>pytest test suite"]
    
    PKG --> CLI
    PKG --> ENVS
    PKG --> API
    PKG --> UTILS
    PKG --> TESTS
    
    CLI --> RUNAPI["run-api<br/>atroposlib.cli.run_api:main"]
    CLI --> VIEW["view-run<br/>atroposlib.cli.view_run:main"]
    CLI --> SFTGEN["atropos-sft-gen<br/>atroposlib.cli.sft:main"]
    CLI --> DPOGEN["atropos-dpo-gen<br/>atroposlib.cli.dpo:main"]
    CLI --> WATCHER["inference-node-wandb-watcher<br/>atroposlib.cli.inference_node_wandb_watcher:main"]
    
    ENVS --> BASE["base.py<br/>BaseEnv, BaseEnvConfig"]
    ENVS --> SERVHAND["server_handling/<br/>ServerManager, ManagedServer"]
```

**Installation**:
```bash
pip install atroposlib                # Core package
pip install atroposlib[dev]           # With development tools
pip install atroposlib[examples]      # With example dependencies
```

**Sources**: [pyproject.toml:1-68](), [README.md:140-161]()

---

## Deployment Modes

Atropos supports multiple deployment configurations for different use cases:

### Serve Mode (Production)

Standard deployment where environments run as persistent microservices:

```bash
# Terminal 1: Start API server
run-api

# Terminal 2: Start environment
python environments/gsm8k_server.py serve --slurm false
```

Environments continuously generate data and send to API until trainer completes or `total_steps` is reached. Suitable for long-running training jobs.

### Process Mode (Development/Testing)

Single-run mode for local testing and offline data generation:

```bash
python environments/gsm8k_server.py process \
  --env.data_path_to_save_groups output.jsonl \
  --openai.model_name Qwen/Qwen2.5-1.5B-Instruct
```

- Generates `total_steps` rollouts
- Scores and saves to JSONL
- Creates HTML visualization (`output.html`)
- Does not require API server
- Useful for debugging and dataset generation

### Evaluate Mode (Benchmarking)

Run environment's `evaluate()` method for benchmarking:

```bash
python environments/gsm8k_server.py evaluate \
  --openai.base_url https://openrouter.ai/api/v1 \
  --openai.api_key $OPENROUTER_API_KEY \
  --openai.model_name qwen/qwen3-14b
```

Runs the environment's evaluation suite and logs results to WandB and/or JSON files.

### SLURM Integration (Cluster Deployment)

Automatic distributed deployment across SLURM cluster nodes:

```bash
python environments/math_server.py serve --slurm true
```

`ServerManager` automatically:
1. Reads `SLURM_JOB_NODELIST` environment variable
2. Parses allocated nodes using `scontrol show hostnames`
3. Skips first `NUM_TRAINING_NODES` nodes (reserved for trainer)
4. Discovers inference servers on ports `9000` to `9000 + (8 // INFER_TP) - 1`
5. Load-balances requests across all discovered servers

**Sources**: [README.md:179-331](), [SLURM.md:1-176](), [atroposlib/envs/server_handling/server_manager.py:82-149]()

---

## Utility Systems

Atropos provides supporting utilities for common tasks:

**Tokenization & Formatting**:
- `tokenize_for_trainer()`: Convert chat messages to tokens with masking strategies [atroposlib/utils/tokenize_for_trainer.py]()
- Prefix masking vs role-based masking support

**Tool & Agent Utilities**:
- `parse_tool_call()`: Extract JSON tool calls from tags [atroposlib/utils/tool_utils.py]()
- Tool validation against available tools

**RL Algorithms & Metrics**:
- `compute_grpo_process_supervision_advantages()`: Normalized advantages for GRPO [atroposlib/utils/compute_advantages.py]()
- `compute_discounted_returns()`: Gamma-based returns calculation

**Reward Functions**:
- `CosineScaledReward`: Semantic similarity rewards [atroposlib/utils/reward_functions.py]()
- Pluggable reward registry pattern

**Evaluation Utilities**:
- `select_best_index()`: Outcome-based selection for best-of-N
- `display_metrics_table()`: Markdown formatting [atroposlib/utils/display.py:6-58]()
- `evaluate_log()`: lighteval-compatible JSON output

**Batching & Queue**:
- `grab_batch_with_minimum_allocations()`: Fair batch allocation [atroposlib/api/utils.py]()
- `find_groups_summing_to_target()`: Mixed-size group handling

**Monitoring**:
- `inference-node-wandb-watcher`: Health monitoring CLI tool [atroposlib/cli/inference_node_wandb_watcher.py]()
- Server health checks and WandB integration

**Sources**: [atroposlib/utils/](), [atroposlib/cli/](), [atroposlib/api/utils.py]()

---

## Key Design Principles

1. **Async-First**: All I/O operations use `asyncio` for efficient concurrent execution
2. **Microservice Architecture**: Environments are independent processes that can scale horizontally
3. **Heterogeneous Batching**: Trainers receive data from multiple diverse tasks in each batch
4. **Automatic Token Management**: `ManagedServer` eliminates manual tokenization and alignment errors
5. **Flexible Rewards**: Supports per-token rewards, group-based rewards, and custom advantage computation

**Sources**: [README.md:1-372](), [atroposlib/envs/README.md:1-201]()

---

