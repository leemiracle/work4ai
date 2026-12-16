<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides a comprehensive overview of the ReCall system architecture, covering the service-oriented design, distributed training infrastructure, and component interaction patterns. ReCall is a reinforcement learning framework for training Large Language Models (LLMs) to reason with tool calls, built on a microservices architecture that supports distributed training and evaluation.

For detailed information about individual services, see [Core Services](#2.1). For training-specific architecture details, see [Training Pipeline](#2.2). For inference system implementation, see [Inference Pipeline](#2.3).

## Design Principles

ReCall follows several key architectural principles that enable scalable tool-augmented LLM training:

### Service-Oriented Architecture
The system separates concerns into independent services that communicate via HTTP APIs. This enables distributed deployment, independent scaling, and service isolation for security and reliability.

### Distributed-First Design
Built on the `verl` framework with Megatron integration, the system supports tensor parallelism, pipeline parallelism, and data parallelism across multiple nodes and GPUs from the ground up.

### Tool-Agnostic Framework
Unlike traditional RAG systems, ReCall embeds arbitrary tool definitions directly into training data and supports execution of user-defined Python tools through a sandboxed execution environment.

### Reinforcement Learning-Driven Training
Uses PPO (Proximal Policy Optimization) to train models on tool use without requiring supervised trajectories, enabling the system to learn optimal tool usage patterns through interaction.

Sources: [README.md:9-12](), [README.md:81]()

## Service Architecture

ReCall implements a microservices architecture with three core services that handle tool execution, information retrieval, and model serving. Each service is independently deployable and communicates through well-defined HTTP APIs.

### Core Service Components

```mermaid
graph TB
    subgraph "Client Layer"
        TC["Training Controller"]
        IC["Inference Client"] 
        EC["Evaluation Client"]
    end
    
    subgraph "Service Layer"
        subgraph "Sandbox Service"
            SS["sandbox.py<br/>FastAPI Server"]
            PE["Python Executor"]
            SI["Security Isolation"]
        end
        
        subgraph "Retriever Service"
            RS["retriever_serving.py<br/>FastAPI Server"]
            FI["FlashRAG Integration"]
            WI["Wikipedia Index"]
            TP["ThreadPool Manager"]
        end
        
        subgraph "Model Service"
            MS["SGLang Server"]
            MP["Model Parallelism"]
            EI["Efficient Inference"]
        end
    end
    
    subgraph "Configuration"
        RC["retriever_config.yaml"]
        EC_CONFIG["eval_config.yaml"]
    end
    
    TC -->|"HTTP/POST"| SS
    TC -->|"HTTP/POST"| RS
    IC -->|"HTTP/POST"| SS
    IC -->|"HTTP/POST"| RS
    IC -->|"HTTP/POST"| MS
    EC -->|"HTTP/POST"| SS
    EC -->|"HTTP/POST"| RS
    EC -->|"HTTP/POST"| MS
    
    SS --> PE
    PE --> SI
    RS --> FI
    RS --> TP
    FI --> WI
    MS --> MP
    MP --> EI
    
    RC --> RS
    EC_CONFIG --> EC
```

### Service Endpoints and Communication

| Service | Endpoint Type | Purpose | Configuration |
|---------|---------------|---------|---------------|
| Sandbox | `POST /execute` | Execute Python code in isolated environment | Port-based configuration |
| Retriever | `POST /search` | Wikipedia search via FlashRAG | `retriever_config.yaml` |
| Model | OpenAI-compatible API | LLM inference with tool calling | SGLang server configuration |

The sandbox service provides secure Python code execution for tools, the retriever service enables Wikipedia search capabilities, and the model service handles LLM inference with support for distributed serving.

Sources: [README.md:57-77](), [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py]()

## Distributed Training Architecture

The training architecture leverages the `verl` framework with Megatron integration to support large-scale distributed training across multiple nodes and GPUs.

### Training System Components

```mermaid
graph TB
    subgraph "Training Orchestration"
        TO["train.sh<br/>Training Script"]
        TC["Training Controller"]
        WB["WandB Integration"]
    end
    
    subgraph "VERL Framework"
        subgraph "PPO Engine"
            PPO["PPO Trainer"]
            RM["Reward Model"]
            AC["Actor Model"]
            CR["Critic Model"]
        end
        
        subgraph "Megatron Integration"
            TP["Tensor Parallel"]
            PP["Pipeline Parallel"] 
            DP["Data Parallel"]
            CM["Checkpoint Manager"]
        end
    end
    
    subgraph "Model Serving"
        AS["Actor Server"]
        CS["Critic Server"]
        RS_SERVE["Reference Server"]
    end
    
    subgraph "External Services"
        SANDBOX["Sandbox Service"]
        RETRIEVER["Retriever Service"]
    end
    
    TO --> TC
    TC --> PPO
    TC --> WB
    
    PPO --> AC
    PPO --> CR
    PPO --> RM
    
    AC --> TP
    CR --> TP
    TP --> PP
    PP --> DP
    DP --> CM
    
    PPO --> AS
    PPO --> CS
    PPO --> RS_SERVE
    
    PPO -->|"Tool Execution"| SANDBOX
    PPO -->|"Information Retrieval"| RETRIEVER
```

### Parallelization Strategy

The system implements a three-tier parallelization approach:

- **Tensor Parallelism (TP)**: Distributes model parameters across GPUs within a node
- **Pipeline Parallelism (PP)**: Splits model layers across different GPU groups  
- **Data Parallelism (DP)**: Replicates the model across multiple nodes for batch processing

The `verl` framework coordinates these parallelization strategies while maintaining the PPO training loop with tool interaction capabilities.

Sources: [README.md:81-110](), [scripts/train/train.sh](), [src/verl/]()

## Data Flow and Component Interaction

The system processes data through multiple stages, from raw datasets to trained models capable of tool-augmented reasoning.

### End-to-End Data Pipeline

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RD["Raw Datasets<br/>SynTool, MuSiQue"]
        DP["prepare_musique_recall.py<br/>Data Processor"]
        TD["Training Data<br/>Parquet Files"]
    end
    
    subgraph "Training Loop"
        TL["PPO Training Loop"]
        TE["Tool Execution<br/>via Sandbox"]
        IR["Information Retrieval<br/>via Wikipedia"]
        RM_CALC["Reward Calculation"]
        MU["Model Update"]
    end
    
    subgraph "Model Serving"
        CP["Model Checkpoints"]
        SGL["SGLang Server"]
        INF["Inference Pipeline"]
    end
    
    subgraph "Evaluation"
        EB["Evaluation Benchmarks<br/>Bamboogle, HotpotQA"]
        LJ["LLM Judge"]
        ER["Evaluation Results"]
    end
    
    RD --> DP
    DP --> TD
    TD --> TL
    
    TL --> TE
    TL --> IR
    TE --> RM_CALC
    IR --> RM_CALC
    RM_CALC --> MU
    MU --> TL
    
    MU --> CP
    CP --> SGL
    SGL --> INF
    INF --> EB
    EB --> LJ
    LJ --> ER
```

### Training Data Integration

The system transforms raw question-answering datasets into tool-augmented training data through several key steps:

1. **Tool Schema Embedding**: Tool definitions are embedded directly into training examples
2. **Environment Code Injection**: Python execution environment setup is injected into prompts
3. **Multi-step Reasoning Structure**: Training data is structured to support complex reasoning chains

This approach enables the PPO training loop to learn optimal tool usage patterns without requiring supervised trajectories.

Sources: [README.md:53-55](), [data/prepare_musique_recall.py]()

## Component Integration Patterns

### Service Discovery and Configuration

The system uses configuration-driven service discovery where each component maintains URLs to dependent services:

- Training scripts accept `--sandbox_url` and `--search_url` parameters
- Evaluation scripts use `eval_config.yaml` for service endpoint configuration  
- The `ReCall` inference class requires model and sandbox URLs for initialization

### Error Handling and Resilience

Each service implements independent error handling:
- Sandbox service provides execution isolation and timeout management
- Retriever service uses thread pools for concurrent request handling
- Model serving implements request batching and memory management

### Monitoring and Observability

The system integrates monitoring at multiple levels:
- WandB integration for training metrics and experiment tracking
- FastAPI automatic metrics for service performance monitoring
- SGLang server built-in metrics for model serving statistics

Sources: [README.md:113-129](), [scripts/evaluation/eval_config.yaml](), [src/re_call/inference/re_call.py]()

---

