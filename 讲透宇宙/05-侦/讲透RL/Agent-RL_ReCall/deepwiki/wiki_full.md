# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



ReCall is a comprehensive reinforcement learning framework that trains Large Language Models (LLMs) to **Re**ason with Tool **Call** capabilities via reinforcement learning—without requiring any supervised data on tool use trajectories or reasoning steps. The system empowers LLMs to agentically use and combine arbitrary tools, enabling sophisticated multi-step reasoning across diverse environments.

## Purpose and Scope

ReCall addresses a fundamental challenge in building general-purpose AI agents: how to train LLMs to effectively use tools for complex reasoning tasks. The framework provides:

1. **Reinforcement Learning Training**: PPO-based training framework using `verl` with distributed computing support via Megatron integration
2. **Tool-Agnostic Architecture**: Service-oriented design supporting arbitrary user-defined tools through sandbox execution
3. **Synthetic Data Generation**: Novel approach to generate training data with diverse environments and complex multi-step tasks
4. **Comprehensive Evaluation**: LLM judge-based evaluation system with parallel execution and benchmarking infrastructure

This overview introduces the major system layers and their interactions. For detailed information about specific subsystems, please refer to:
- System Architecture: [System Architecture](#2)
- Training Framework: [Training Framework](#4)  
- Evaluation System: [Evaluation System](#6)
- Developer Guide: [Developer Guide](#7)

## System Architecture

ReCall implements a five-layer architecture designed for scalable tool-augmented LLM training and inference:

### Overall ReCall System Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        D1["SynTool Dataset"]
        D2["MuSiQue Dataset"] 
        D3["HotpotQA/2WikiMultiHopQA<br/>Bamboogle Datasets"]
        D4["data/prepare_musique_recall.py<br/>Data Preparation Pipeline"]
    end
    
    subgraph "Core Services"
        S1["Sandbox Service<br/>scripts/serving/sandbox.py"]
        S2["Retriever Service<br/>scripts/serving/retriever_serving.py"]
        S3["Model Serving<br/>SGLang Server"]
    end
    
    subgraph "Training Framework (verl)"
        T1["PPO Training Engine<br/>src/verl/trainer/"]
        T2["Megatron Integration<br/>Distributed Training"]
        T3["Model Parallelism<br/>TP/PP/DP Support"]
    end
    
    subgraph "Inference System"
        I1["ReCall Wrapper Class<br/>src/re_call/inference/re_call.py"]
        I2["Pipeline Implementations<br/>ReCallPipeline, etc."]
    end
    
    subgraph "Evaluation Framework"
        E1["FlashRAG Evaluation<br/>scripts/evaluation/run_eval.py"]
        E2["LLM Judge System<br/>scripts/evaluation/llm_judge.py"]
        E3["Multi-hop QA Benchmarks"]
    end
    
    D1 --> T1
    D2 --> T1
    D4 --> T1
    
    S1 <--> T1
    S2 <--> T1
    S1 <--> I1
    S2 <--> I1
    S3 <--> I1
    
    T1 --> S3
    T2 --> T1
    T3 --> T2
    
    I1 --> I2
    S3 --> E1
    S1 --> E1
    S2 --> E1
    E2 --> E1
    D3 --> E1
```

Sources: [README.md:1-178](), [data/prepare_musique_recall.py](), [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py](), [src/re_call/inference/re_call.py](), [scripts/evaluation/run_eval.py](), [scripts/evaluation/llm_judge.py]()

## Key Components

### 1. Core Services

ReCall implements a microservices architecture with three primary services that handle tool execution, information retrieval, and model serving:

#### Service Architecture and Communication Patterns

```mermaid
graph TB
    subgraph "Client Applications"
        C1["scripts/train/train.sh<br/>Training Scripts"]
        C2["src/re_call/inference/re_call.py<br/>Inference Applications"] 
        C3["scripts/evaluation/run_eval.py<br/>Evaluation Scripts"]
    end
    
    subgraph "Service Layer (FastAPI)"
        subgraph "Sandbox Service"
            SS1["scripts/serving/sandbox.py<br/>FastAPI Server"]
            SS2["Python Code Executor"]
            SS3["Security Isolation"]
        end
        
        subgraph "Retriever Service"
            RS1["scripts/serving/retriever_serving.py<br/>FastAPI Server"]
            RS2["FlashRAG Integration"]
            RS3["Wikipedia Index"]
            RS4["ThreadPool Management"]
        end
        
        subgraph "Model Service"
            MS1["SGLang Server"]
            MS2["Model Parallelism"]
            MS3["Efficient Inference"]
        end
    end
    
    subgraph "Configuration"
        CM1["scripts/serving/retriever_config.yaml"]
        CM2["scripts/evaluation/eval_config.yaml"]
    end
    
    C1 -->|"HTTP"| SS1
    C1 -->|"HTTP"| RS1
    C2 -->|"HTTP"| SS1
    C2 -->|"HTTP"| RS1
    C2 -->|"HTTP"| MS1
    C3 -->|"HTTP"| SS1
    C3 -->|"HTTP"| RS1
    C3 -->|"HTTP"| MS1
    
    SS1 --> SS2
    SS2 --> SS3
    RS1 --> RS2
    RS2 --> RS3
    RS1 --> RS4
    MS1 --> MS2
    MS2 --> MS3
    
    CM1 --> RS1
    CM2 --> C3
```

**Service Details:**

| Service | Implementation | Purpose | Key Features |
|---------|---------------|---------|--------------|
| Sandbox | `scripts/serving/sandbox.py` | Secure Python code execution | FastAPI server, isolated environment |
| Retriever | `scripts/serving/retriever_serving.py` | Wikipedia search via FlashRAG | Parallel processing, configurable models |
| Model Serving | SGLang integration | LLM inference | Tensor parallelism, efficient serving |

Sources: [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py](), [scripts/serving/retriever_config.yaml](), [README.md:57-77]()

### 2. Training Framework

The training system uses reinforcement learning with PPO (Proximal Policy Optimization) implemented through the `verl` framework with Megatron integration for distributed training:

#### Training Pipeline Architecture

```mermaid
sequenceDiagram
    participant Data as "SynTool + MuSiQue<br/>Training Data"
    participant Trainer as "src/verl/trainer/<br/>PPO Engine"
    participant Sandbox as "sandbox.py<br/>Tool Execution"
    participant Retriever as "retriever_serving.py<br/>Wikipedia Search"
    participant WandB as "WandB Tracking"
    participant Model as "Trained Model<br/>Checkpoints"
    
    Note over Data,Model: Training Phase
    Data->>Trainer: "Load preprocessed datasets"
    Trainer->>Sandbox: "Execute tool calls for RL"
    Trainer->>Retriever: "Perform Wikipedia searches"
    Sandbox-->>Trainer: "Tool execution results"
    Retriever-->>Trainer: "Search results"
    Trainer->>Trainer: "PPO policy updates"
    Trainer->>WandB: "Log training metrics"
    Trainer->>Model: "Save checkpoints"
```

**Training Features:**
- PPO reinforcement learning without supervised trajectories
- Distributed training with tensor, data, and pipeline parallelism
- Tool schema embedding and environment code injection
- Integration with WandB for experiment tracking

Sources: [scripts/train/train.sh](), [README.md:79-110](), [src/verl/trainer/]()

### 3. Inference System

The inference system provides a unified interface for tool-augmented reasoning through the `ReCall` wrapper class:

#### Inference Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        I1["Raw Questions"] --> I2["Tool Schema Embedding"]
        I2 --> I3["Environment Code Injection"]
        I3 --> I4["Structured Input"]
    end
    
    subgraph "ReCall Class (src/re_call/inference/re_call.py)"
        R1["ReCall.run()"] --> R2["Model Generation"]
        R2 --> R3["Tool Call Parsing"]
        R3 --> R4["Service Orchestration"]
    end
    
    subgraph "Tool Interaction"
        T1["Wikipedia Search Tool<br/>via retriever_serving.py"]
        T2["Python Code Execution<br/>via sandbox.py"]
        T3["Multi-step Reasoning"]
    end
    
    subgraph "Output Generation"
        O1["Tool-Augmented Responses"]
        O2["Reasoning Traces"]
        O3["Final Answers"]
    end
    
    I4 --> R1
    R4 --> T1
    R4 --> T2
    T1 --> T3
    T2 --> T3
    T3 --> O1
    O1 --> O2
    O2 --> O3
```

**Inference Features:**
- Unified `ReCall` class for tool orchestration
- Support for arbitrary user-defined tools
- Multi-step reasoning with tool combinations
- Integration with SGLang for efficient model serving

Sources: [src/re_call/inference/re_call.py](), [scripts/inference/re_call_use_case.py](), [README.md:112-129]()

### 4. Evaluation Framework

The evaluation system combines FlashRAG benchmarking with LLM judge evaluation for comprehensive assessment:

#### Evaluation System Architecture

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        direction TB
        A["scripts/evaluation/run_eval.py"] --> B["FlashRAG Integration"]
        
        A --> C["Dataset Loading<br/>(bamboogle, hotpotqa, etc.)"]
        C --> D["Model Inference<br/>with Tool Execution"]
        D --> E["Answer Generation"]
        
        E --> F["scripts/evaluation/llm_judge.py"]
        F --> G["OpenAI API<br/>LLM Judge"]
        G --> H["Parallel Evaluation<br/>ThreadPoolExecutor"]
        H --> I["Metrics Calculation<br/>cal_llm_judge_metric()"]
    end
    
    J["eval_config.yaml"] --> A
    E --> K["intermediate_data.json"]
    I --> L["llm_judge_metric.txt"]
    F --> M["llm_judge.jsonl"]
```

**Evaluation Features:**
- Integration with FlashRAG evaluation framework
- LLM judge system using OpenAI API with parallel execution
- Support for multi-hop QA benchmarks (HotpotQA, 2WikiMultiHopQA, MuSiQue, Bamboogle)
- Comprehensive metrics and structured output

Sources: [scripts/evaluation/run_eval.py](), [scripts/evaluation/llm_judge.py](), [scripts/evaluation/eval_config.yaml](), [data/download_dataset.sh]()

## Integration Workflow

ReCall implements an end-to-end pipeline from data preparation through training to evaluation:

### Complete System Workflow

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A1["SynTool Dataset<br/>(Synthetic)"]
        A2["MuSiQue Dataset<br/>(Real QA)"]
        A3["data/prepare_musique_recall.py<br/>Data Processing"]
    end
    
    subgraph "Service Deployment"
        B1["scripts/serving/sandbox.py<br/>--port {port}"]
        B2["scripts/serving/retriever_serving.py<br/>--config retriever_config.yaml"]
        B3["SGLang Server<br/>Model Serving"]
    end
    
    subgraph "Training Phase"
        C1["scripts/train/train.sh<br/>PPO Training"]
        C2["Tool Interaction<br/>via HTTP APIs"]
        C3["Model Checkpoints<br/>+ WandB Logging"]
    end
    
    subgraph "Inference Phase"
        D1["src/re_call/inference/re_call.py<br/>ReCall.run()"]
        D2["Tool-Augmented<br/>Answer Generation"]
    end
    
    subgraph "Evaluation Phase"
        E1["scripts/evaluation/run_eval.py<br/>FlashRAG Evaluation"]
        E2["scripts/evaluation/llm_judge.py<br/>LLM Judge Assessment"]
        E3["Performance Metrics<br/>+ Structured Output"]
    end
    
    A1 --> C1
    A2 --> C1
    A3 --> C1
    
    B1 --> C1
    B2 --> C1
    B1 --> D1
    B2 --> D1
    B3 --> D1
    
    C1 --> C2
    C2 --> C3
    C3 --> D1
    
    D1 --> D2
    D2 --> E1
    E1 --> E2
    E2 --> E3
```

### Key Workflow Steps

| Phase | Primary Scripts | Purpose | Key Outputs |
|-------|----------------|---------|-------------|
| **Data Prep** | `data/prepare_musique_recall.py` | Transform QA datasets with tool schemas | Training-ready parquet files |
| **Service Setup** | `scripts/serving/sandbox.py`, `retriever_serving.py` | Deploy tool execution and retrieval services | HTTP API endpoints |
| **Training** | `scripts/train/train.sh` | PPO training with tool interaction | Model checkpoints, training metrics |
| **Inference** | `src/re_call/inference/re_call.py` | Tool-augmented answer generation | Structured responses with reasoning traces |
| **Evaluation** | `scripts/evaluation/run_eval.py`, `llm_judge.py` | Comprehensive performance assessment | Metrics files, evaluation reports |

### Tool Integration Pattern

The system follows a consistent pattern for tool integration across all phases:

1. **Tool Schema Embedding**: Tools are defined with schemas and embedded into training data
2. **Environment Code Injection**: Tool execution environments are prepared and injected
3. **HTTP Service Communication**: All tool interactions happen via HTTP APIs for scalability
4. **Security Isolation**: Tool execution occurs in sandboxed environments
5. **Multi-step Reasoning**: Tools can be chained and combined for complex reasoning tasks

Sources: [README.md:30-160](), [data/prepare_musique_recall.py](), [scripts/train/train.sh](), [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py](), [src/re_call/inference/re_call.py](), [scripts/evaluation/run_eval.py]()

## Key File Structure

```
ReCall/
├── data/
│   └── download_dataset.sh       # Dataset downloading script
├── scripts/
│   └── evaluation/
│       ├── llm_judge.py          # LLM judge implementation
│       └── utils.py              # Evaluation utilities
└── src/
    └── verl/
        └── models/
            └── README.md         # Model adaptation guidelines
```

This overview provides a foundation for understanding the ReCall repository. For more detailed information about each component, please refer to their respective wiki pages.

---

# Page: System Architecture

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

# Page: Core Services

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/serving/retriever_serving.py](scripts/serving/retriever_serving.py)

</details>



## Purpose and Scope

This document covers the three core services that form the foundation of the ReCall system: the Sandbox Service for secure tool execution, the Retriever Service for Wikipedia search capabilities, and the Model Serving infrastructure for LLM inference. These services operate as independent HTTP-based microservices that can be deployed remotely and accessed by the training pipeline, inference system, and evaluation framework.

For information about the training pipeline that orchestrates these services, see [Training Pipeline](#2.2). For details about inference implementations that consume these services, see [Inference Pipeline](#2.3).

## Service Architecture Overview

The ReCall system implements a service-oriented architecture with three primary services that handle different aspects of tool-augmented reasoning:

### Core Services Architecture

```mermaid
graph TB
    subgraph "Client_Applications" ["Client Applications"]
        TrainingScripts["Training Scripts<br/>(train.sh)"]
        InferenceApps["Inference Applications<br/>(ReCall class)"]
        EvalScripts["Evaluation Scripts<br/>(run_eval.py)"]
    end
    
    subgraph "Sandbox_Service" ["Sandbox Service"]
        SandboxServer["sandbox.py<br/>FastAPI Server"]
        PythonExecutor["Python Code Executor"]
        SecurityLayer["Security Isolation"]
    end
    
    subgraph "Retriever_Service" ["Retriever Service"]
        RetrieverServer["retriever_serving.py<br/>FastAPI Server"]
        FlashRAGIntegration["FlashRAG Integration<br/>get_retriever()"]
        WikipediaIndex["Wikipedia Index<br/>Pre-indexed Corpus"]
        ThreadPoolMgmt["ThreadPoolExecutor<br/>Async Management"]
    end
    
    subgraph "Model_Service" ["Model Service"]
        SGLangServer["SGLang Server<br/>sglang.launch_server"]
        ModelParallelism["Model Parallelism<br/>TP Support"]
        EfficientInference["Efficient Inference<br/>Context Management"]
    end
    
    subgraph "Configuration" ["Configuration"]
        RetrieverConfig["retriever_config.yaml"]
        EvalConfig["eval_config.yaml"]
    end
    
    TrainingScripts -->|"HTTP"| SandboxServer
    TrainingScripts -->|"HTTP"| RetrieverServer
    InferenceApps -->|"HTTP"| SandboxServer
    InferenceApps -->|"HTTP"| RetrieverServer
    InferenceApps -->|"HTTP"| SGLangServer
    EvalScripts -->|"HTTP"| SandboxServer
    EvalScripts -->|"HTTP"| RetrieverServer
    EvalScripts -->|"HTTP"| SGLangServer
    
    SandboxServer --> PythonExecutor
    PythonExecutor --> SecurityLayer
    RetrieverServer --> FlashRAGIntegration
    FlashRAGIntegration --> WikipediaIndex
    RetrieverServer --> ThreadPoolMgmt
    SGLangServer --> ModelParallelism
    ModelParallelism --> EfficientInference
    
    RetrieverConfig --> RetrieverServer
    EvalConfig --> EvalScripts
```

Sources: [README.md:57-77](), [scripts/serving/retriever_serving.py:1-133]()

## Sandbox Service

The Sandbox Service provides secure execution of Python code for tool operations. It isolates potentially unsafe code execution from the main system while enabling dynamic tool functionality.

### Implementation Details

The sandbox service is implemented as a standalone FastAPI server that accepts Python code for execution. The service is launched using the `sandbox.py` script:

```bash
python sandbox.py --port {port}
```

### Security Considerations

The current implementation provides basic sandboxing capabilities. The system is designed to be hosted on remote servers to isolate potential security risks from local machines. The README explicitly recommends against local hosting for security reasons.

Key security features:
- Remote server deployment recommended
- Process isolation for code execution
- Controlled execution environment

### Service Interface

The sandbox service exposes HTTP endpoints for code execution, though the specific API details are implemented in the `sandbox.py` file which is referenced but not fully detailed in the available sources.

Sources: [README.md:57-64]()

## Retriever Service

The Retriever Service implements Wikipedia search capabilities using FlashRAG and provides both single and batch query processing through a FastAPI interface.

### API Endpoints and Data Models

The service defines several Pydantic models for request/response handling:

```mermaid
graph TB
    subgraph "Request_Models" ["Request Models"]
        QueryRequest["QueryRequest<br/>- query: str<br/>- top_n: int<br/>- return_score: bool"]
        BatchQueryRequest["BatchQueryRequest<br/>- query: List[str]<br/>- top_n: int<br/>- return_score: bool"]
    end
    
    subgraph "Response_Models" ["Response Models"]
        Document["Document<br/>- id: str<br/>- contents: str"]
    end
    
    subgraph "API_Endpoints" ["API Endpoints"]
        HealthEndpoint["/health<br/>GET health_check()"]
        SearchEndpoint["/search<br/>POST search()"]
        BatchSearchEndpoint["/batch_search<br/>POST batch_search()"]
    end
    
    QueryRequest --> SearchEndpoint
    BatchQueryRequest --> BatchSearchEndpoint
    SearchEndpoint --> Document
    BatchSearchEndpoint --> Document
```

Sources: [scripts/serving/retriever_serving.py:42-55](), [scripts/serving/retriever_serving.py:56-88](), [scripts/serving/retriever_serving.py:93-118]()

### Concurrency Management

The retriever service implements sophisticated concurrency control using multiple mechanisms:

| Component | Type | Purpose |
|-----------|------|---------|
| `retriever_list` | List | Pool of FlashRAG retriever instances |
| `available_retrievers` | Deque | Queue of available retriever indices |
| `retriever_semaphore` | AsyncIO Semaphore | Limits concurrent retriever usage |
| `retriever_lock` | AsyncIO Lock | Thread-safe access to retriever pool |
| `ThreadPoolExecutor` | Executor | Async wrapper for synchronous retrieval |

The service initializes multiple retriever instances based on the `num_retriever` parameter and manages their availability through a deque-based queue system.

### FlashRAG Integration

The service integrates with FlashRAG through the `get_retriever()` function and uses a YAML configuration file for setup:

```mermaid
graph LR
    ConfigFile["retriever_config.yaml<br/>- retrieval_model_path<br/>- index_path<br/>- corpus_path<br/>- gpu_ids"]
    ConfigClass["Config(args.config)"]
    GetRetriever["get_retriever(config)"]
    RetrieverInstance["FlashRAG Retriever<br/>Instance"]
    
    ConfigFile --> ConfigClass
    ConfigClass --> GetRetriever
    GetRetriever --> RetrieverInstance
```

Sources: [scripts/serving/retriever_serving.py:19-30](), [scripts/serving/retriever_serving.py:9-11](), [README.md:67-77]()

### Service Initialization and Health Monitoring

The service provides health check capabilities that report both total and available retriever counts:

```json
{
  "status": "healthy",
  "retrievers": {
    "total": len(retriever_list),
    "available": len(available_retrievers)
  }
}
```

Sources: [scripts/serving/retriever_serving.py:32-40]()

## Model Serving Service

The Model Serving Service uses SGLang for efficient LLM inference with support for model parallelism and optimized context management.

### SGLang Integration

The model service is launched using SGLang's server module with specific configuration for ReCall models:

```bash
python3 -m sglang.launch_server \
    --served-model-name {trained/model/name} \
    --model-path {trained/model/path} \
    --tp 2 \
    --context-length 8192 \
    --enable-metrics \
    --dtype bfloat16 \
    --host 0.0.0.0 \
    --port 80 \
    --trust-remote-code \
    --disable-overlap \
    --disable-radix-cache
```

### Key Configuration Parameters

| Parameter | Purpose |
|-----------|---------|
| `--tp 2` | Tensor parallelism across 2 GPUs |
| `--context-length 8192` | Maximum context window |
| `--dtype bfloat16` | Mixed precision for efficiency |
| `--disable-overlap` | Disable computation overlap |
| `--disable-radix-cache` | Disable radix attention cache |
| `--trust-remote-code` | Allow custom model code execution |

Sources: [README.md:115-129]()

## Service Communication Patterns

The services communicate through HTTP APIs and are designed for remote deployment. The system uses URL-based configuration to specify service endpoints:

### Service URL Configuration

```mermaid
graph TB
    subgraph "Training_Config" ["Training Configuration"]
        SandboxURL["--sandbox_url<br/>{your-hosted-sandbox-url}"]
        SearchURL["--search_url<br/>{your-hosted-retriever-url}"]
    end
    
    subgraph "Inference_Config" ["Inference Configuration"]
        ModelURL["Model URL<br/>SGLang Server Endpoint"]
        SandboxInfURL["Sandbox URL<br/>Tool Execution Service"]
    end
    
    subgraph "Eval_Config" ["Evaluation Configuration"]
        SGLRemoteURL["--sgl_remote_url<br/>{your-launched-sgl-url}"]
        RemoteRetrieverURL["--remote_retriever_url<br/>{your-hosted-retriever-url}"]
        EvalSandboxURL["--sandbox_url<br/>{your-hosted-sandbox-url}"]
    end
    
    subgraph "Services" ["Core Services"]
        SandboxSvc["Sandbox Service<br/>sandbox.py"]
        RetrieverSvc["Retriever Service<br/>retriever_serving.py"]
        ModelSvc["Model Service<br/>SGLang Server"]
    end
    
    SandboxURL --> SandboxSvc
    SandboxInfURL --> SandboxSvc
    EvalSandboxURL --> SandboxSvc
    
    SearchURL --> RetrieverSvc
    RemoteRetrieverURL --> RetrieverSvc
    
    ModelURL --> ModelSvc
    SGLRemoteURL --> ModelSvc
```

### Service Dependencies

The services operate independently but are orchestrated by client applications. Each service can be deployed on separate servers and scaled independently based on workload requirements.

Sources: [README.md:86-106](), [README.md:113-155]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/flashrag/pipeline/active_pipeline.py](src/flashrag/pipeline/active_pipeline.py)

</details>



This document describes the reinforcement learning training pipeline used in ReCall to train large language models for tool-augmented reasoning. The training pipeline orchestrates PPO-based reinforcement learning with distributed computing capabilities through the verl framework.

For information about the trained model architectures and components, see [Model Implementation](#5). For details about the inference system that uses trained models, see [Inference Pipeline](#2.3).

## Overview

The ReCall training pipeline implements a reinforcement learning approach using Proximal Policy Optimization (PPO) to train language models for tool-enhanced reasoning without requiring supervised trajectories. The pipeline integrates with external services for tool execution and information retrieval, enabling the model to learn complex multi-step reasoning patterns through environmental interaction.

```mermaid
graph TB
    subgraph "Training Data Sources"
        SynTool["SynTool Dataset"]
        MuSiQue["MuSiQue Dataset"]
        PrepScript["data/prepare_musique_recall.py"]
    end
    
    subgraph "Training Framework Core"
        VerlEngine["verl PPO Training Engine"]
        MegatronIntegration["Megatron Distributed Training"]
        ModelParallelism["TP/PP/DP Support"]
    end
    
    subgraph "Service Integration"
        SandboxService["Sandbox Service<br/>scripts/serving/sandbox.py"]
        RetrieverService["Retriever Service<br/>scripts/serving/retriever_serving.py"]
        ModelServing["SGLang Model Server"]
    end
    
    subgraph "Training Infrastructure"
        WandBLogging["WandB Tracking"]
        CheckpointMgmt["Checkpoint Management"]
        ConfigMgmt["Configuration Management"]
    end
    
    SynTool --> VerlEngine
    MuSiQue --> VerlEngine
    PrepScript --> VerlEngine
    
    VerlEngine --> MegatronIntegration
    MegatronIntegration --> ModelParallelism
    
    VerlEngine <--> SandboxService
    VerlEngine <--> RetrieverService
    VerlEngine --> ModelServing
    
    VerlEngine --> WandBLogging
    VerlEngine --> CheckpointMgmt
    VerlEngine --> ConfigMgmt
```

The training pipeline follows a service-oriented architecture where the PPO training engine coordinates with external services to enable tool interaction during policy learning. This design allows for distributed training while maintaining clean separation between model training and tool execution environments.

Sources: [README.md:79-111](), [src/flashrag/pipeline/active_pipeline.py:60-78]()

## Training Framework Architecture

The training framework builds on the verl library, which provides distributed reinforcement learning capabilities for large language models. The framework has been customized to support tool-augmented training scenarios with multi-service integration.

```mermaid
graph TB
    subgraph "verl Core Components"
        PPOEngine["PPO Training Engine<br/>src/verl/"]
        ActorModel["Actor Model<br/>(Policy Network)"]
        CriticModel["Critic Model<br/>(Value Network)"]
        RewardModel["Reward Computation"]
    end
    
    subgraph "Megatron Integration"
        TensorParallel["Tensor Parallelism<br/>TP Support"]
        PipelineParallel["Pipeline Parallelism<br/>PP Support"] 
        DataParallel["Data Parallelism<br/>DP Support"]
        ModelRegistry["Model Registry<br/>Weight Management"]
    end
    
    subgraph "Training Configuration"
        TrainScript["scripts/train/train.sh"]
        MultiNodeScript["scripts/train/train_multi_node.sh"]
        ConfigParams["Training Parameters<br/>Batch Size, Learning Rate"]
    end
    
    PPOEngine --> ActorModel
    PPOEngine --> CriticModel
    PPOEngine --> RewardModel
    
    ActorModel --> TensorParallel
    CriticModel --> TensorParallel
    TensorParallel --> PipelineParallel
    PipelineParallel --> DataParallel
    DataParallel --> ModelRegistry
    
    TrainScript --> PPOEngine
    MultiNodeScript --> PPOEngine
    ConfigParams --> PPOEngine
```

The framework supports three levels of parallelism: tensor parallelism for distributing model layers across GPUs, pipeline parallelism for distributing model stages, and data parallelism for distributing training batches. This enables efficient training on large-scale distributed systems.

Sources: [README.md:81-111](), [README.md:23]()

## Service Integration During Training

During training, the PPO engine interacts with external services to enable tool execution and information retrieval. This interaction is essential for the reinforcement learning process, as the model learns from the outcomes of tool calls.

```mermaid
sequenceDiagram
    participant PPO as "PPO Training Engine"
    participant Actor as "Actor Model"
    participant Sandbox as "Sandbox Service<br/>sandbox.py"
    participant Retriever as "Retriever Service<br/>retriever_serving.py"
    participant Reward as "Reward Computation"
    
    Note over PPO,Reward: Training Step Execution
    PPO->>Actor: Generate action sequence
    Actor->>PPO: Tool call predictions
    PPO->>Sandbox: Execute Python code
    PPO->>Retriever: Search Wikipedia
    Sandbox-->>PPO: Tool execution results
    Retriever-->>PPO: Retrieved documents
    PPO->>Reward: Compute reward signal
    Reward-->>PPO: Reward scores
    PPO->>Actor: Policy gradient update
    
    Note over PPO,Reward: Batch Processing
    loop For each training batch
        PPO->>PPO: Collect experience trajectories
        PPO->>PPO: Compute advantages
        PPO->>Actor: Update policy parameters
    end
```

The training process involves generating action sequences through the actor model, executing tool calls via the sandbox service, retrieving information through the retriever service, and computing reward signals based on task outcomes. This creates a feedback loop that enables the model to learn effective tool usage patterns.

Sources: [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py](), [README.md:57-77]()

## Training Data Integration

The training pipeline processes structured datasets that embed tool schemas and environment code directly into the training examples. This approach enables the model to learn tool usage without requiring pre-existing tool trajectories.

```mermaid
graph LR
    subgraph "Data Preparation"
        RawData["Raw QA Datasets<br/>SynTool, MuSiQue"]
        ToolSchemas["Tool Schemas<br/>JSON Function Definitions"]
        EnvCode["Environment Code<br/>Python Tool Implementation"]
        PrepScript["prepare_musique_recall.py"]
    end
    
    subgraph "Structured Training Data"
        EmbeddedSchemas["Tool Schema Embedding"]
        CodeInjection["Environment Code Injection"]
        TrainingFormat["Structured Training Format"]
    end
    
    subgraph "Training Pipeline Input"
        PPOInput["PPO Training Input"]
        BatchProcessing["Batch Processing"]
        ParallelLoading["Parallel Data Loading"]
    end
    
    RawData --> PrepScript
    ToolSchemas --> PrepScript
    EnvCode --> PrepScript
    PrepScript --> EmbeddedSchemas
    
    EmbeddedSchemas --> CodeInjection
    CodeInjection --> TrainingFormat
    
    TrainingFormat --> PPOInput
    PPOInput --> BatchProcessing
    BatchProcessing --> ParallelLoading
```

The data preparation process embeds tool schemas and environment code into training examples, creating structured formats that enable the PPO training engine to learn tool-augmented reasoning patterns. The `prepare_musique_recall.py` script demonstrates this process for Wikipedia search integration.

Sources: [README.md:53-55](), [data/prepare_musique_recall.py](), [src/flashrag/pipeline/active_pipeline.py:18-58]()

## Training Configuration and Execution

The training pipeline supports both single-node and multi-node distributed training configurations. Training parameters are configurable through command-line arguments and environment variables.

### Single-Node Training Configuration

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `train_batch_size` | Training batch size | 8 |
| `ppo_mini_batch_size` | PPO mini-batch size | 4 |
| `use_re_call` | Enable ReCall training | True |
| `prompt_template_name` | Prompt template | `re_call_template_sys` |
| `actor_model_path` | Path to base model | `qwen2.5-7b-instruct` |
| `search_url` | Retriever service URL | `http://localhost:8000` |
| `sandbox_url` | Sandbox service URL | `http://localhost:8001` |
| `total_epochs` | Training epochs | 2 |
| `save_freq` | Checkpoint save frequency | 5 |

### Multi-Node Training Configuration

The training pipeline supports distributed training across multiple nodes using the verl framework's distributed capabilities:

```mermaid
graph TB
    subgraph "Multi-Node Training Architecture"
        MasterNode["Master Node<br/>Coordination & Logging"]
        WorkerNode1["Worker Node 1<br/>Model Sharding"]
        WorkerNode2["Worker Node 2<br/>Model Sharding"]
        WorkerNodeN["Worker Node N<br/>Model Sharding"]
    end
    
    subgraph "Shared Services"
        SharedSandbox["Shared Sandbox Service"]
        SharedRetriever["Shared Retriever Service"]
        SharedStorage["Shared Model Storage"]
    end
    
    MasterNode --> WorkerNode1
    MasterNode --> WorkerNode2
    MasterNode --> WorkerNodeN
    
    WorkerNode1 --> SharedSandbox
    WorkerNode2 --> SharedSandbox
    WorkerNodeN --> SharedSandbox
    
    WorkerNode1 --> SharedRetriever
    WorkerNode2 --> SharedRetriever
    WorkerNodeN --> SharedRetriever
    
    MasterNode --> SharedStorage
    WorkerNode1 --> SharedStorage
    WorkerNode2 --> SharedStorage
    WorkerNodeN --> SharedStorage
```

Multi-node training distributes model parameters across nodes while maintaining shared access to external services. The `train_multi_node.sh` script provides configuration for large-scale distributed training scenarios.

Sources: [README.md:84-106](), [README.md:108-111](), [scripts/train/train.sh](), [scripts/train/train_multi_node.sh]()

## Pipeline Implementation Details

The training pipeline integrates with the broader FlashRAG evaluation framework through the `ReCallPipeline` class, which provides a standardized interface for training and evaluation workflows.

```mermaid
graph TB
    subgraph "Pipeline Components"
        ReCallPipeline["ReCallPipeline<br/>active_pipeline.py:60-116"]
        PromptTemplate["Prompt Template<br/>re_call_template_sys"]
        TokenizerIntegration["AutoTokenizer Integration"]
        ReCallWrapper["ReCall Wrapper<br/>re_call.py"]
    end
    
    subgraph "Service Connections"
        ModelURL["Model URL<br/>SGLang Server"]
        ExecutorURL["Executor URL<br/>Sandbox Service"]
        RetrieverURL["Retriever URL<br/>Search Service"]
    end
    
    subgraph "Training Integration"
        ThreadPoolExecutor["ThreadPool Execution<br/>Parallel Processing"]
        ResponseExtraction["Response Extraction<br/>extract_last_assistant_response"]
        AnswerProcessing["Answer Processing<br/>remove_boxed, last_boxed_only_string"]
    end
    
    ReCallPipeline --> PromptTemplate
    ReCallPipeline --> TokenizerIntegration
    ReCallPipeline --> ReCallWrapper
    
    ReCallWrapper --> ModelURL
    ReCallWrapper --> ExecutorURL
    ReCallWrapper --> RetrieverURL
    
    ReCallPipeline --> ThreadPoolExecutor
    ThreadPoolExecutor --> ResponseExtraction
    ResponseExtraction --> AnswerProcessing
```

The `ReCallPipeline` class manages the integration between training data, model serving, and external services. It uses the `ReCall` wrapper class to orchestrate tool execution and handles response processing for training feedback.

Sources: [src/flashrag/pipeline/active_pipeline.py:60-116](), [src/flashrag/pipeline/active_pipeline.py:14-16](), [src/flashrag/pipeline/active_pipeline.py:108-115]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/flashrag/pipeline/active_pipeline.py](src/flashrag/pipeline/active_pipeline.py)

</details>



The inference pipeline system provides the execution framework for applying trained ReCall models to new tasks with tool-augmented reasoning capabilities. This document covers the inference orchestration layer, pipeline implementations for different reasoning strategies, and integration with core services.

For information about the training pipeline, see [Training Pipeline](#2.2). For details about core services that support inference, see [Core Services](#2.1).

## Purpose and Architecture

The inference pipeline serves as the orchestration layer between trained models and external tools, enabling sophisticated multi-step reasoning workflows. The system is built around the `ReCall` wrapper class which coordinates model generation with tool execution, and multiple specialized pipeline implementations that provide different reasoning strategies.

### Core Components

The inference system consists of three main architectural layers:

```mermaid
graph TB
    subgraph "Application Layer"
        UC["scripts/inference/re_call_use_case.py"]
        EV["scripts/evaluation/run_eval.py"]
    end
    
    subgraph "Pipeline Layer"
        RC["ReCallPipeline"]
        IT["IterativePipeline"] 
        SR["SelfRAGPipeline"]
        FL["FLAREPipeline"]
        SA["SelfAskPipeline"]
        IR["IRCOTPipeline"]
        RQ["RQRAGPipeline"]
    end
    
    subgraph "Orchestration Layer"
        RCW["ReCall wrapper class"]
        PT["prompt_template_dict"]
        ENV["wikipedia_search_env"]
        SCH["wikipedia_search_schemas"]
    end
    
    subgraph "Service Layer"
        SGLServ["SGLang Server"]
        SandServ["Sandbox Service"]
        RetServ["Retriever Service"]
    end
    
    UC --> RC
    EV --> RC
    EV --> IT
    EV --> SR
    
    RC --> RCW
    IT --> RetServ
    IT --> SGLServ
    SR --> RetServ
    SR --> SGLServ
    
    RCW --> ENV
    RCW --> SCH
    RCW --> SGLServ
    RCW --> SandServ
    
    style RCW fill:#e1f5fe
    style RC fill:#e8f5e8
```

**ReCall Wrapper Orchestration**

Sources: [README.md:112-129](), [src/flashrag/pipeline/active_pipeline.py:16](), [src/flashrag/pipeline/active_pipeline.py:70-76]()

## ReCall Wrapper Class

The `ReCall` wrapper class provides the core orchestration functionality for tool-augmented inference. It manages the interaction between the language model, tool execution environment, and retrieval services.

### Architecture and Integration

```mermaid
graph LR
    subgraph "ReCall Class Integration"
        Input["question + env + func_schemas"]
        RCW["ReCall wrapper"]
        Output["final_response"]
    end
    
    subgraph "External Services"
        SGL["SGLang model_url"]
        EXEC["Sandbox executor_url"]
    end
    
    subgraph "Tool Environment"
        WENV["wikipedia_search_env"]
        WSCH["wikipedia_search_schemas"] 
    end
    
    Input --> RCW
    RCW --> SGL
    RCW --> EXEC
    RCW --> Output
    
    WENV --> RCW
    WSCH --> RCW
    
    SGL --> RCW
    EXEC --> RCW
```

**ReCall Wrapper Service Integration**

The wrapper requires two service endpoints:
- **Model URL**: SGLang server endpoint for LLM inference
- **Executor URL**: Sandbox service endpoint for secure Python code execution

Sources: [src/flashrag/pipeline/active_pipeline.py:73-76]()

### Tool Schema and Environment

The system embeds tool definitions directly into the inference context using predefined schemas and environment code:

| Component | Purpose | Location |
|-----------|---------|----------|
| `wikipedia_search_env` | Python environment code for Wikipedia search | [src/flashrag/pipeline/active_pipeline.py:18-33]() |
| `wikipedia_search_schemas` | JSON schema definitions for tool functions | [src/flashrag/pipeline/active_pipeline.py:35-58]() |
| `prompt_template_dict` | Template system for model prompts | [src/flashrag/pipeline/active_pipeline.py:70]() |

Sources: [src/flashrag/pipeline/active_pipeline.py:18-58](), [src/flashrag/pipeline/active_pipeline.py:70]()

## Pipeline Implementations

The system provides multiple pipeline implementations, each optimizing for different reasoning strategies and use cases.

### ReCallPipeline

The primary pipeline implementation that leverages the `ReCall` wrapper for tool-augmented reasoning:

```mermaid
graph TD
    subgraph "ReCallPipeline Flow"
        Q["item.question"]
        ENV["wikipedia_search_env"]
        SCHEMA["wikipedia_search_schemas"]
        RC["ReCall.run()"]
        RESP["final_response"]
        EXTRACT["extract_last_assistant_response()"]
        BOXED["remove_boxed + last_boxed_only_string"]
        PRED["item.pred"]
    end
    
    Q --> RC
    ENV --> RC
    SCHEMA --> RC
    RC --> RESP
    RESP --> EXTRACT
    EXTRACT --> BOXED
    BOXED --> PRED
    
    style RC fill:#e1f5fe
```

**ReCallPipeline Execution Flow**

Key methods:
- `run_item()`: Processes individual questions [src/flashrag/pipeline/active_pipeline.py:94-106]()
- `extract_last_assistant_response()`: Parses model responses [src/flashrag/pipeline/active_pipeline.py:79-92]()
- `run()`: Orchestrates parallel execution using `ThreadPoolExecutor` [src/flashrag/pipeline/active_pipeline.py:108-115]()

Sources: [src/flashrag/pipeline/active_pipeline.py:60-116]()

### Alternative Pipeline Strategies

The system includes multiple specialized pipeline implementations:

| Pipeline | Strategy | Key Features |
|----------|----------|--------------|
| `IterativePipeline` | Multi-round retrieval-generation | Iterative query refinement, configurable iterations |
| `SelfRAGPipeline` | Self-reflective reasoning | Special tokens for retrieval decisions, beam search |
| `FLAREPipeline` | Forward-looking active retrieval | Confidence-based retrieval triggering |
| `SelfAskPipeline` | Follow-up question generation | Multi-hop decomposition with intermediate answers |
| `IRCOTPipeline` | Chain-of-thought reasoning | Batch processing with thought progression |
| `RQRAGPipeline` | Tree-of-thoughts exploration | Multi-path reasoning with confidence scoring |

Sources: [src/flashrag/pipeline/active_pipeline.py:117-1383]()

## Service Integration Architecture

The inference pipeline integrates with three core services through HTTP APIs:

```mermaid
graph TB
    subgraph "Pipeline Execution"
        RCP["ReCallPipeline"]
        ITP["IterativePipeline"]
        SRP["SelfRAGPipeline"]
    end
    
    subgraph "Service Endpoints"
        subgraph "Model Service"
            SGL["sgl_remote_url"]
            SGLG["SGLang Generator"]
        end
        
        subgraph "Retrieval Service" 
            RET["remote_retriever_url"]
            RETG["FlashRAG Retriever"]
        end
        
        subgraph "Execution Service"
            SAND["sandbox_url"]
            EXEC["Python Executor"]
        end
    end
    
    RCP --> SGL
    RCP --> SAND
    ITP --> SGL
    ITP --> RET
    SRP --> SGL  
    SRP --> RET
    
    SGL --> SGLG
    RET --> RETG
    SAND --> EXEC
```

**Service Integration Pattern**

### Configuration Management

Pipeline configuration is managed through YAML files and runtime parameters:

- **Evaluation Config**: `scripts/evaluation/eval_config.yaml` for evaluation pipeline settings
- **Retriever Config**: `scripts/serving/retriever_config.yaml` for retrieval service configuration
- **Runtime Parameters**: Model paths, service URLs, and execution parameters passed at runtime

Sources: [README.md:140-156](), [README.md:70-77]()

## Execution Flow and Parallelization

The inference system is designed for high-throughput parallel execution:

### Parallel Execution Pattern

```mermaid
sequenceDiagram
    participant Dataset as "Dataset Items"
    participant Pipeline as "Pipeline.run()"
    participant ThreadPool as "ThreadPoolExecutor"
    participant ReCall as "ReCall.run_item()"
    participant Services as "External Services"
    
    Dataset->>Pipeline: Batch of items
    Pipeline->>ThreadPool: Submit tasks (max_workers=30)
    
    loop For each item
        ThreadPool->>ReCall: run_item(item)
        ReCall->>Services: Model + Tool calls
        Services-->>ReCall: Results
        ReCall-->>ThreadPool: Updated item
    end
    
    ThreadPool-->>Pipeline: All completed
    Pipeline->>Pipeline: evaluate(dataset)
    Pipeline-->>Dataset: Final results
```

**Parallel Inference Execution Flow**

Key parallelization features:
- **ThreadPoolExecutor**: Concurrent processing with configurable worker limits [src/flashrag/pipeline/active_pipeline.py:109]()
- **Batch Operations**: Efficient batch processing for retrieval and generation [src/flashrag/pipeline/active_pipeline.py:153-160]()
- **Service Concurrency**: Independent service calls enable parallel tool execution

Sources: [src/flashrag/pipeline/active_pipeline.py:108-115](), [src/flashrag/pipeline/active_pipeline.py:153-160]()

### Response Processing

The pipeline includes sophisticated response processing for different output formats:

```mermaid
graph LR
    subgraph "Response Processing Chain"
        RAW["Raw LLM Response"]
        EXTRACT["extract_last_assistant_response()"]
        CLEAN["Remove <think> tags"]
        PARSE["remove_boxed()"]
        BOXED["last_boxed_only_string()"]
        FINAL["Final Answer"]
    end
    
    RAW --> EXTRACT
    EXTRACT --> CLEAN
    CLEAN --> PARSE
    PARSE --> BOXED
    BOXED --> FINAL
```

**Response Processing Pipeline**

Processing steps:
1. **Response Extraction**: Parse assistant responses from chat format [src/flashrag/pipeline/active_pipeline.py:79-92]()
2. **Content Cleaning**: Remove reasoning tokens and formatting [src/flashrag/pipeline/active_pipeline.py:88-90]()
3. **Answer Parsing**: Extract final answers using specialized parsers [src/flashrag/pipeline/active_pipeline.py:100-105]()

Sources: [src/flashrag/pipeline/active_pipeline.py:79-106]()

## Usage and Configuration

### Basic Usage Pattern

The inference pipeline follows a standard instantiation and execution pattern:

```python
# Pipeline instantiation
pipeline = ReCallPipeline(config, retriever, generator)

# Execution with evaluation
dataset = pipeline.run(dataset, do_eval=True)
```

### Configuration Requirements

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `sgl_remote_url` | SGLang model serving endpoint | Runtime config |
| `sandbox_url` | Sandbox execution service URL | Runtime config |
| `remote_retriever_url` | Wikipedia retrieval service URL | Runtime config |
| `generator_model_path` | Local model path for tokenizer | Runtime config |
| `save_dir` | Output directory for results | Runtime config |

Sources: [src/flashrag/pipeline/active_pipeline.py:61-77](), [README.md:140-156]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/download_dataset.sh](data/download_dataset.sh)
- [data/prepare_musique_recall.py](data/prepare_musique_recall.py)

</details>



## Purpose and Scope

This document provides an overview of data management in the ReCall system, covering how raw question-answering datasets are transformed into the structured format required for reinforcement learning training with tool augmentation. The data management system handles dataset acquisition, preprocessing, tool schema embedding, and format standardization.

For detailed information about specific dataset preparation scripts, see [Dataset Preparation](#3.1). For the technical specification of training data formats and schema structures, see [Training Data Format](#3.2).

## Overview

The ReCall data management system transforms traditional multi-hop question-answering datasets into a format suitable for training language models with tool reasoning capabilities. The system embeds tool schemas and execution environments directly into training data, enabling models to learn tool usage through reinforcement learning without requiring supervised tool-calling trajectories.

## Data Flow Architecture

```mermaid
graph TB
    subgraph "Raw Datasets"
        RD1["hotpotqa/train.jsonl<br/>hotpotqa/dev.jsonl"]
        RD2["2wikimultihopqa/train.jsonl<br/>2wikimultihopqa/dev.jsonl"]  
        RD3["musique/train.jsonl<br/>musique/dev.jsonl"]
        RD4["bamboogle/test.jsonl"]
    end
    
    subgraph "Data Preparation Pipeline"
        DP1["download_dataset.sh<br/>Dataset Acquisition"]
        DP2["prepare_musique_recall.py<br/>Data Transformation"]
        DP3["Tool Schema Embedding"]
        DP4["Environment Code Injection"]
    end
    
    subgraph "Processed Training Data"
        PTD1["train.parquet<br/>Structured Training Data"]
        PTD2["test.parquet<br/>Structured Validation Data"]
    end
    
    subgraph "Training System Integration"
        TSI1["VERL Training Pipeline"]
        TSI2["PPO Reinforcement Learning"]
    end
    
    RD1 --> DP1
    RD2 --> DP1  
    RD3 --> DP1
    RD4 --> DP1
    
    DP1 --> DP2
    DP2 --> DP3
    DP3 --> DP4
    
    DP4 --> PTD1
    DP4 --> PTD2
    
    PTD1 --> TSI1
    PTD2 --> TSI1
    TSI1 --> TSI2
```

**Data Transformation Pipeline**

The data flow demonstrates how raw QA datasets from various sources are systematically transformed through embedding tool schemas and environment code to create training data suitable for reinforcement learning.

*Sources: data/download_dataset.sh, data/prepare_musique_recall.py*

## Dataset Sources

The ReCall system utilizes several multi-hop question-answering datasets, all sourced from the FlashRAG datasets repository:

| Dataset | Purpose | Files |
|---------|---------|-------|
| **HotpotQA** | Multi-hop reasoning evaluation | `train.jsonl`, `dev.jsonl` |
| **2WikiMultiHopQA** | Wikipedia-based multi-hop QA | `train.jsonl`, `dev.jsonl` |
| **MuSiQue** | Primary training dataset | `train.jsonl`, `dev.jsonl` |
| **Bamboogle** | Evaluation benchmark | `test.jsonl` |

These datasets are downloaded using the automated script at [data/download_dataset.sh:1-18]() which retrieves data from the Hugging Face FlashRAG datasets repository.

*Sources: data/download_dataset.sh*

## Tool Schema Integration

```mermaid
graph LR
    subgraph "Raw Question Data"
        RQD1["question: 'What is the population of...'"]
        RQD2["golden_answers: ['answer1', 'answer2']"]
        RQD3["id: 'unique_identifier'"]
    end
    
    subgraph "Tool Schema Embedding"
        TSE1["wikipedia_search_schemas<br/>Function Definition"]
        TSE2["wikipedia_search_env<br/>Environment Code"]
        TSE3["Tool Parameters<br/>query, top_n"]
    end
    
    subgraph "Structured Training Record"
        STR1["data_source: 'musique_re_call'"]
        STR2["question: original_question"]
        STR3["ability: 're_call'"]
        STR4["reward_model: rule-based"]
        STR5["extra_info: embedded schemas"]
    end
    
    RQD1 --> STR2
    RQD2 --> STR4
    RQD3 --> STR5
    
    TSE1 --> STR5
    TSE2 --> STR5
    TSE3 --> STR5
```

**Schema Embedding Process**

The transformation process embeds Wikipedia search tool capabilities directly into each training example, including function schemas and execution environment code.

*Sources: data/prepare_musique_recall.py*

## Training Data Structure

Each processed training example follows a standardized structure that integrates tool capabilities with the original question-answer pairs:

```json
{
    "data_source": "musique_re_call",
    "question": "original question text",
    "ability": "re_call", 
    "reward_model": {
        "style": "rule",
        "ground_truth": ["answer1", "answer2"]
    },
    "extra_info": {
        "id": "unique_identifier",
        "env": "wikipedia_search_env code",
        "func_schemas": "tool_function_schemas"
    }
}
```

The `wikipedia_search_env` contains executable Python code for the search tool [data/prepare_musique_recall.py:9-24](), while `func_schemas` contains the JSON schema definition for the tool's interface [data/prepare_musique_recall.py:26-49]().

## Data Processing Implementation

The main data preparation logic in `prepare_musique_recall.py` performs several key transformations:

1. **Data Loading**: Reads JSONL files using the `jsonlines` library [data/prepare_musique_recall.py:66-68]()
2. **Schema Embedding**: Injects Wikipedia search tool definitions into each example [data/prepare_musique_recall.py:79-83]()
3. **Format Standardization**: Converts to the unified training format [data/prepare_musique_recall.py:71-84]()
4. **Dataset Splitting**: Creates train/test splits with sampling [data/prepare_musique_recall.py:92-107]()
5. **Output Generation**: Saves processed data as Parquet files [data/prepare_musique_recall.py:112-113]()

The system ensures reproducibility by setting a fixed random seed [data/prepare_musique_recall.py:7]() and maintains data provenance through consistent naming conventions.

## Integration with Training Pipeline

The processed training data integrates seamlessly with the VERL training framework through the standardized format. The embedded tool schemas enable the model to understand available capabilities, while the environment code provides the execution context needed for tool interaction during reinforcement learning.

The reward model configuration supports rule-based evaluation using ground truth answers, enabling automated assessment of model performance without requiring human annotation of tool usage trajectories.

*Sources: data/prepare_musique_recall.py, data/download_dataset.sh*

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/download_dataset.sh](data/download_dataset.sh)
- [data/prepare_musique_recall.py](data/prepare_musique_recall.py)

</details>



This document covers the dataset download and preparation pipeline that transforms raw multi-hop question-answering datasets into the structured format required for tool-augmented reinforcement learning training in ReCall. The preparation process embeds tool schemas and environment code directly into training examples, enabling the model to learn tool usage through RL without requiring supervised tool-calling trajectories.

For information about the training data format specifications, see [Training Data Format](#3.2). For details about the training pipeline that consumes this prepared data, see [Training Pipeline](#2.2).

## Dataset Sources and Download

The ReCall system uses several multi-hop question-answering datasets sourced from the FlashRAG benchmark collection. The download process is automated through a shell script that retrieves datasets from HuggingFace.

### Supported Datasets

| Dataset | Train Split | Dev Split | Test Split | Purpose |
|---------|-------------|-----------|------------|---------|
| MuSiQue | ✓ | ✓ | - | Primary training dataset for tool-augmented reasoning |
| HotpotQA | ✓ | ✓ | - | Multi-hop QA with Wikipedia paragraphs |
| 2WikiMultiHopQA | ✓ | ✓ | - | Wikipedia-based multi-hop reasoning |
| Bamboogle | - | - | ✓ | Evaluation benchmark for complex reasoning |

The download script `data/download_dataset.sh` creates directory structures and retrieves JSONL files from the FlashRAG_datasets repository:

```mermaid
flowchart TD
    DS[download_dataset.sh] --> HQ["hotpotqa/"]
    DS --> WM["2wikimultihopqa/"]
    DS --> MQ["musique/"]
    DS --> BG["bamboogle/"]
    
    HQ --> HQT["train.jsonl"]
    HQ --> HQD["dev.jsonl"]
    
    WM --> WMT["train.jsonl"]
    WM --> WMD["dev.jsonl"]
    
    MQ --> MQT["train.jsonl"]
    MQ --> MQD["dev.jsonl"]
    
    BG --> BGT["test.jsonl"]
```

**Dataset Download Architecture**

Sources: [data/download_dataset.sh:1-18]()

## Data Transformation Pipeline

The core transformation process is implemented in `prepare_musique_recall.py`, which converts raw MuSiQue data into the ReCall training format. This process embeds Wikipedia search capabilities directly into each training example.

### Tool Schema Embedding

The preparation script embeds two critical components into each training example:

1. **Environment Code**: Python function definition for `wikipedia_search`
2. **Function Schema**: OpenAI-compatible function calling schema

```mermaid
flowchart LR
    subgraph "Raw Data"
        RJ["Raw JSONL<br/>question + golden_answers"]
    end
    
    subgraph "Tool Components"
        ENV["wikipedia_search_env<br/>Python function code"]
        SCHEMA["wikipedia_search_schemas<br/>OpenAI function schema"]
    end
    
    subgraph "Structured Output"
        SO["Structured Training Data<br/>data_source, question, ability<br/>reward_model, extra_info"]
    end
    
    RJ --> SO
    ENV --> SO
    SCHEMA --> SO
    
    SO --> PT["train.parquet"]
    SO --> PD["test.parquet"]
```

**Data Transformation Flow**

The `wikipedia_search_env` variable contains the complete Python function implementation that will be available during training and inference [data/prepare_musique_recall.py:9-24](). The function makes HTTP requests to a retriever service placeholder URL.

The `wikipedia_search_schemas` variable defines the OpenAI function calling format, specifying parameters, types, and descriptions [data/prepare_musique_recall.py:26-49]().

Sources: [data/prepare_musique_recall.py:9-49]()

### Data Structure Transformation

The transformation process converts simple question-answer pairs into structured training examples with embedded tool capabilities:

```mermaid
graph TD
    subgraph "Input Format"
        IF1["question: string"]
        IF2["golden_answers: list"]
        IF3["id: string"]
    end
    
    subgraph "prepare_musique_recall.py"
        PMR["Data Transformation Logic"]
    end
    
    subgraph "Output Format"
        OF1["data_source: 'musique_re_call'"]
        OF2["question: string"]
        OF3["ability: 're_call'"]
        OF4["reward_model: {style: 'rule', ground_truth: [...]}"]
        OF5["extra_info: {id, env, func_schemas}"]
    end
    
    IF1 --> PMR
    IF2 --> PMR
    IF3 --> PMR
    
    PMR --> OF1
    PMR --> OF2
    PMR --> OF3
    PMR --> OF4
    PMR --> OF5
```

**Structured Data Transformation**

The transformation logic processes both training and development sets, with the development set limited to 100 randomly selected examples [data/prepare_musique_recall.py:92-93](). Each output record includes:

- `data_source`: Identifies the dataset origin
- `ability`: Specifies the reasoning capability ("re_call")
- `reward_model`: Defines evaluation criteria using ground truth answers
- `extra_info`: Contains embedded tool environment and schemas

Sources: [data/prepare_musique_recall.py:70-84](), [data/prepare_musique_recall.py:94-107]()

## Output Format and Integration

The preparation pipeline outputs training data in Parquet format, optimized for efficient loading during distributed training. The output structure integrates directly with the VERL training framework.

### File Organization

```
output_dir/
├── train.parquet    # Full training dataset
└── test.parquet     # 100 sampled dev examples
```

The conversion to Parquet format uses the HuggingFace `datasets` library [data/prepare_musique_recall.py:109-113]():

```python
train_dataset = datasets.Dataset.from_list(train_data)
test_dataset = datasets.Dataset.from_list(dev_data)
```

### Command Line Interface

The preparation script accepts input and output directory parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--input_dir` | Directory containing raw JSONL files | `./musique/` |
| `--output_dir` | Output directory for Parquet files | `./processed_data/` |

The script expects the input directory to contain `train.jsonl` and `dev.jsonl` files in the format downloaded by `download_dataset.sh`.

Sources: [data/prepare_musique_recall.py:52-62](), [data/prepare_musique_recall.py:64-65](), [data/prepare_musique_recall.py:86-87]()

## Tool Integration Architecture

The dataset preparation system embeds tool capabilities that integrate with the broader ReCall service architecture during training and inference.

```mermaid
sequenceDiagram
    participant PP as "prepare_musique_recall.py"
    participant TD as "Training Data"
    participant TS as "Training System"
    participant RS as "Retriever Service"
    
    PP->>TD: "Embed wikipedia_search_env code"
    PP->>TD: "Embed function schemas"
    TD->>TS: "Load structured training data"
    TS->>RS: "Execute embedded wikipedia_search calls"
    RS-->>TS: "Return search results"
    TS->>TS: "RL policy updates based on tool results"
```

**Tool Integration During Training**

The embedded `wikipedia_search` function contains a placeholder URL that gets resolved to the actual retriever service during training [data/prepare_musique_recall.py:12](). This allows the training system to make real HTTP requests to the retriever service while executing the embedded tool code.

The function schema follows OpenAI's function calling specification, enabling the model to learn proper tool invocation syntax through the training process [data/prepare_musique_recall.py:26-48]().

Sources: [data/prepare_musique_recall.py:9-24](), [data/prepare_musique_recall.py:26-48]()

---

# Page: Training Data Format

# Training Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/prepare_musique_recall.py](data/prepare_musique_recall.py)

</details>



## Purpose and Scope

This page documents the structured data format used for training ReCall models, including how tool schemas and environment code are embedded into training examples. The format transforms raw question-answering datasets into tool-augmented training data that enables reinforcement learning with tool interaction capabilities.

For information about dataset preparation and download procedures, see [Dataset Preparation](#3.1). For details about the actual training pipeline that consumes this data format, see [Training Pipeline](#2.2).

## Training Data Structure

The ReCall training data format uses a standardized structure that embeds tool capabilities directly into each training example. Each record contains the question, metadata for reward computation, and embedded tool execution environment.

### Core Data Schema

```mermaid
graph TB
    subgraph "TrainingRecord"
        A["data_source"]
        B["question"] 
        C["ability"]
        D["reward_model"]
        E["extra_info"]
    end
    
    subgraph "reward_model"
        D1["style"]
        D2["ground_truth"]
    end
    
    subgraph "extra_info"
        E1["id"]
        E2["env"]
        E3["func_schemas"]
    end
    
    D --> D1
    D --> D2
    E --> E1
    E --> E2
    E --> E3
    
    E2 -.-> F["wikipedia_search_env<br/>Python Code"]
    E3 -.-> G["wikipedia_search_schemas<br/>JSON Schema"]
```

**Training Record Structure**

| Field | Type | Description |
|-------|------|-------------|
| `data_source` | String | Identifier for the dataset source (e.g., "musique_re_call") |
| `question` | String | The input question for the model to answer |
| `ability` | String | The capability being trained (e.g., "re_call") |
| `reward_model` | Object | Configuration for reward computation during RL training |
| `extra_info` | Object | Additional metadata including tool environment and schemas |

**Sources:** [data/prepare_musique_recall.py:71-84]()

## Tool Schema Embedding

The training data format embeds tool schemas directly into each training example through the `func_schemas` field. This enables the model to learn tool usage patterns during training without requiring separate schema loading.

```mermaid
graph LR
    subgraph "wikipedia_search_schemas"
        A["JSON Schema Definition"]
        B["Function Name:<br/>wikipedia_search"]
        C["Parameters:<br/>query, top_n"]
        D["Description:<br/>Search Wikipedia"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E["Tool Call Generation<br/>During Training"]
    C --> E
    D --> E
```

**Wikipedia Search Tool Schema**

The `wikipedia_search_schemas` variable defines the tool interface using OpenAI function calling format:

- **Function name**: `wikipedia_search`
- **Required parameters**: `query` (string)
- **Optional parameters**: `top_n` (integer, default 5)
- **Description**: Enables Wikipedia search functionality

**Sources:** [data/prepare_musique_recall.py:26-49]()

## Environment Code Injection

Each training example includes executable Python code in the `env` field that defines the tool implementation. This code is injected into the execution environment during training and inference.

```mermaid
sequenceDiagram
    participant T as "Training Example"
    participant E as "Execution Environment"
    participant S as "Sandbox Service"
    participant W as "Wikipedia API"
    
    T->>E: "Inject wikipedia_search_env code"
    E->>E: "Define wikipedia_search function"
    E->>S: "Execute tool call"
    S->>W: "HTTP request with query"
    W-->>S: "Search results"
    S-->>E: "Formatted response"
    E-->>T: "Tool execution result"
```

**Environment Code Structure**

The `wikipedia_search_env` contains:
- Import statements for required libraries (`requests`)
- Function definition with proper signature
- HTTP request logic to communicate with retriever service
- Response formatting and error handling

**Sources:** [data/prepare_musique_recall.py:9-24]()

## Data Transformation Process

The data preparation pipeline transforms raw dataset files into the ReCall training format through a systematic conversion process.

```mermaid
graph TB
    subgraph "Input_Data"
        I1["train.jsonl<br/>Raw MuSiQue"]
        I2["dev.jsonl<br/>Raw MuSiQue"]
    end
    
    subgraph "prepare_musique_recall.py"
        P1["Load JSONL files"]
        P2["Extract question + answers"]
        P3["Embed tool schemas"]
        P4["Inject environment code"]
        P5["Structure training records"]
    end
    
    subgraph "Output_Data"
        O1["train.parquet<br/>ReCall Format"]
        O2["test.parquet<br/>ReCall Format"]
    end
    
    I1 --> P1
    I2 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> O1
    P5 --> O2
```

**Transformation Steps**

1. **Data Loading**: Raw JSONL files are loaded using the `jsonlines` library
2. **Field Mapping**: Original fields (`question`, `golden_answers`, `id`) are mapped to ReCall format
3. **Tool Integration**: Tool schemas and environment code are embedded into each record
4. **Format Conversion**: Data is converted to Parquet format for efficient training consumption
5. **Dataset Splitting**: Development set is randomly sampled (100 examples) for validation

**Reward Model Configuration**

The transformation sets up rule-based reward computation:
- **Style**: "rule" - indicates rule-based evaluation
- **Ground Truth**: Original `golden_answers` from the source dataset

**Sources:** [data/prepare_musique_recall.py:64-113]()

## File Output Format

The processed data is saved in Parquet format for efficient loading during training. The output directory structure contains:

- `train.parquet`: Full training dataset with embedded tool capabilities
- `test.parquet`: Validation subset (100 examples) for development evaluation

This format enables the training pipeline to efficiently load tool-augmented examples while maintaining compatibility with the distributed training framework.

**Sources:** [data/prepare_musique_recall.py:112-113]()

---

# Page: Training Framework

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/README.md](src/verl/models/README.md)
- [src/verl/models/__init__.py](src/verl/models/__init__.py)

</details>



The training framework provides the core infrastructure for reinforcement learning-based training of tool-augmented language models. This document covers the overall training architecture, model adaptation pipeline, and integration with distributed training systems. The framework is built around the VERL (Versatile Reinforcement Learning) system and integrates with Megatron for scalable distributed training.

For detailed information about the VERL framework architecture and model integration requirements, see [VERL Overview](#4.1). For specifics on distributed training strategies, see [Model Parallelization](#4.2). For checkpoint conversion and management utilities, see [Checkpoint Management](#4.3).

## Framework Architecture

The training framework combines VERL's reinforcement learning capabilities with Megatron's distributed training infrastructure to enable scalable training of large language models with tool reasoning capabilities.

### VERL-Megatron Integration Architecture

```mermaid
graph TB
    subgraph "Training Orchestration"
        PPO["PPO Training Engine"]
        ENV["RL Environment Controller"]
        EXP["Experience Collection"]
    end
    
    subgraph "Model Adaptation Layer"
        ADAPT["HF Model Adapter"]
        PACK["Packed Input Processor"]
        FLASH["Flash Attention Integration"]
    end
    
    subgraph "Distributed Training (Megatron)"
        TP["Tensor Parallel Groups"]
        DP["Data Parallel Groups (FSDP2)"]
        PP["Pipeline Parallel Groups"]
    end
    
    subgraph "External Services"
        SANDBOX["Sandbox Service"]
        RETRIEVER["Retriever Service"]
        WANDB["WandB Logging"]
    end
    
    PPO --> ENV
    ENV --> EXP
    EXP --> ADAPT
    
    ADAPT --> PACK
    PACK --> FLASH
    
    FLASH --> TP
    FLASH --> DP
    FLASH --> PP
    
    ENV --> SANDBOX
    ENV --> RETRIEVER
    PPO --> WANDB
    
    TP --> ENV
    DP --> ENV
    PP --> ENV
```

The framework orchestrates reinforcement learning training through a multi-layered architecture. The PPO training engine manages policy updates while the RL environment controller coordinates with external services for tool execution and information retrieval. The model adaptation layer transforms standard HuggingFace models for efficient distributed training with packed inputs and flash attention.

Sources: [src/verl/models/README.md:1-36]()

## Model Adaptation Pipeline

The framework includes a systematic pipeline for adapting HuggingFace transformer models to work with the distributed training infrastructure and packed input format required for efficient training.

### HuggingFace Model Adaptation Flow

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant HF as "HuggingFace Model"
    participant VERL as "verl/models/hf"
    participant ADAPT as "Model Adapter"
    participant TEST as "Test Suite"
    participant PARALLEL as "Parallelism Layer"
    
    DEV->>HF: "Copy model file"
    HF->>VERL: "model implementation"
    
    DEV->>VERL: "Modify for packed inputs"
    Note over VERL: Remove inference code<br/>Add cu_seqlens support<br/>Integrate flash attention
    
    VERL->>TEST: "Compatibility validation"
    TEST->>TEST: "Compare with HF version"
    
    VERL->>ADAPT: "Apply tensor parallelism"
    Note over ADAPT: PyTorch native TP<br/>Parameter resharding<br/>Input/output hooks
    
    ADAPT->>PARALLEL: "Apply data parallelism"
    Note over PARALLEL: FSDP2 integration<br/>Gradient synchronization
    
    ADAPT->>PARALLEL: "Apply pipeline parallelism"
    Note over PARALLEL: Model stage partitioning<br/>Inter-stage communication
```

The adaptation process follows a structured approach defined in the models directory. Models are first copied from HuggingFace and modified to support packed inputs with flash attention. The framework then applies various parallelism strategies using PyTorch native APIs.

Sources: [src/verl/models/README.md:3-35]()

## Training Components

### Model Input Format

The training framework uses a specialized input format optimized for packed sequence processing:

| Input Component | Shape | Description |
|----------------|-------|-------------|
| `input_ids` | `(total_nnz,)` | Flattened token sequences from all samples |
| `cu_seqlens` | `(total_nnz + 1,)` | Cumulative sequence lengths for packed format |
| `max_seqlen_in_batch` | `int` | Maximum sequence length in the current batch |

This format enables efficient processing of variable-length sequences with flash attention and reduces memory overhead during distributed training.

Sources: [src/verl/models/README.md:10-14]()

### Parallelism Integration

The framework implements a multi-dimensional parallelism strategy:

**Tensor Parallelism**: Uses PyTorch native distributed tensor APIs for parameter sharding across devices. The implementation follows PyTorch's distributed tensor parallel approach with explicit resharding configurations for model parameters and activations.

**Data Parallelism**: Integrates FSDP2 APIs for gradient synchronization and parameter sharding. This provides memory-efficient training by distributing model parameters across the data parallel group.

**Pipeline Parallelism**: Supports model stage partitioning for large models that cannot fit on single devices. This feature uses PyTorch 2.4+ pipeline parallel APIs.

Sources: [src/verl/models/README.md:20-34]()

## Service Integration

The training framework maintains active connections with external services throughout the training process:

```mermaid
graph LR
    subgraph "Training Loop"
        POLICY["Policy Network"]
        CRITIC["Critic Network"] 
        UPDATE["Parameter Updates"]
    end
    
    subgraph "Experience Generation"
        TOOL_EXEC["Tool Execution"]
        INFO_RET["Information Retrieval"]
        REWARD["Reward Calculation"]
    end
    
    subgraph "External APIs"
        SANDBOX_API["sandbox.py Server"]
        RETRIEVER_API["retriever_serving.py"]
    end
    
    POLICY --> TOOL_EXEC
    TOOL_EXEC --> SANDBOX_API
    SANDBOX_API --> REWARD
    
    POLICY --> INFO_RET
    INFO_RET --> RETRIEVER_API
    RETRIEVER_API --> REWARD
    
    REWARD --> CRITIC
    CRITIC --> UPDATE
    UPDATE --> POLICY
```

The training process integrates with the sandbox service for secure Python code execution and the retriever service for Wikipedia search capabilities. These interactions provide the environmental feedback necessary for reinforcement learning training.

Sources: [src/verl/models/README.md:1-36]()

## Framework Requirements

### Model Integration Requirements

To integrate a new model with the training framework, the following modifications are required:

1. **Packed Input Support**: Models must be adapted to process flattened token sequences with cumulative sequence length indicators
2. **Flash Attention**: Integration with flash attention for efficient attention computation with causal masking
3. **Inference Code Removal**: Elimination of KV cache and other inference-specific optimizations that conflict with training
4. **Parallelism Compatibility**: Implementation of tensor, data, and pipeline parallelism hooks using PyTorch native APIs

### Testing Infrastructure

The framework includes comprehensive testing requirements for model adaptations:

- Compatibility validation against original HuggingFace implementations
- Test cases in `tests/models/hf` directory structure
- Performance benchmarking for parallelized versions

Sources: [src/verl/models/README.md:16-18]()

The training framework provides a robust foundation for scaling reinforcement learning training of tool-augmented language models while maintaining compatibility with standard transformer architectures and enabling efficient distributed computation.

---

# Page: VERL Overview

# VERL Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/README.md](src/verl/models/README.md)
- [src/verl/models/__init__.py](src/verl/models/__init__.py)

</details>



## Purpose and Scope

This document explains the VERL (Versatile Efficient Reinforcement Learning) framework architecture, its approach to model adaptation for distributed training, and the requirements for integrating new models into the ReCall system. VERL serves as the core training engine that enables reinforcement learning with tool-augmented language models using PPO (Proximal Policy Optimization) and distributed computing capabilities.

For information about the broader training pipeline orchestration, see [Training Pipeline](#2.2). For details about specific model implementations, see [Llama Megatron Models](#5.1). For checkpoint management utilities, see [Checkpoint Management](#4.3).

## VERL Framework Architecture

VERL is designed as a distributed training framework that adapts Hugging Face transformer models for efficient training with packed inputs and native PyTorch parallelism. The framework follows a modular architecture that separates model adaptation, parallelization strategies, and training orchestration.

```mermaid
graph TB
    subgraph "VERL Core Framework"
        VF1["verl.models Package"]
        VF2["Model Registry System"]
        VF3["Parallelization APIs"]
        VF4["Packed Input Processing"]
    end
    
    subgraph "Model Adaptation Layer"
        MA1["HuggingFace Model Import"]
        MA2["Inference Code Removal"]
        MA3["Flash Attention Integration"]
        MA4["Input Format Conversion"]
    end
    
    subgraph "Parallelization Layer"
        PL1["Tensor Parallelism (TP)"]
        PL2["Data Parallelism (FSDP2)"]
        PL3["Pipeline Parallelism (PP)"]
        PL4["PyTorch Native APIs"]
    end
    
    subgraph "Training Integration"
        TI1["PPO Training Engine"]
        TI2["Megatron Integration"]
        TI3["Tool Service Communication"]
        TI4["Checkpoint Management"]
    end
    
    MA1 --> VF1
    MA2 --> VF4
    MA3 --> VF4
    MA4 --> VF4
    
    VF1 --> VF2
    VF2 --> VF3
    VF3 --> PL1
    VF3 --> PL2
    VF3 --> PL3
    PL4 --> PL1
    PL4 --> PL2
    PL4 --> PL3
    
    VF1 --> TI1
    VF3 --> TI2
    TI1 --> TI3
    TI2 --> TI4
```

**Sources:** [src/verl/models/README.md:1-36]()

## Model Adaptation Approach

VERL implements a systematic approach to adapting Hugging Face transformer models for distributed training with packed inputs. This approach addresses the limitations of common model zoos when using PyTorch native model parallelism.

### Core Adaptation Principles

The framework follows these key design principles:

1. **Packed Input Processing**: Models are modified to handle packed sequences with `input_ids`, `cu_seqlens`, and `max_seqlen_in_batch` parameters
2. **Inference Code Removal**: All inference-specific code (including KV cache management) is stripped away
3. **Flash Attention Integration**: Causal masking is handled through flash attention mechanisms
4. **Parallelization-Ready**: Models are structured to support tensor, data, and pipeline parallelism

```mermaid
graph LR
    subgraph "Input Format Transformation"
        IF1["Standard HF Inputs"]
        IF2["input_ids: (batch, seq_len)"]
        IF3["attention_mask: (batch, seq_len)"]
    end
    
    subgraph "VERL Packed Format"
        PF1["Packed Inputs"]
        PF2["input_ids: (total_nnz,)"]
        PF3["cu_seqlens: (total_nnz + 1,)"]
        PF4["max_seqlen_in_batch: int"]
    end
    
    subgraph "Processing Pipeline"
        PP1["Remove Inference Code"]
        PP2["Add Flash Attention"]
        PP3["Integrate Parallelism Hooks"]
    end
    
    IF1 --> PF1
    IF2 --> PF2
    IF3 --> PF3
    IF3 --> PF4
    
    PF1 --> PP1
    PP1 --> PP2
    PP2 --> PP3
```

**Sources:** [src/verl/models/README.md:8-14]()

## Integration Requirements for New Models

VERL defines a structured process for integrating new Hugging Face models into the framework. This process ensures consistency and maintains the performance benefits of the packed input approach.

### Step-by-Step Integration Process

| Step | Component | Requirements | Validation |
|------|-----------|-------------|------------|
| 1 | Model Import | Copy model file from HF to `verl/models/hf` | File structure compliance |
| 2 | Input Modification | Convert to packed input format | Functional equivalence test |
| 2.5 | Testing | Add comparison tests in `tests/models/hf` | HF vs VERL output validation |
| 3 | Tensor Parallelism | Implement TP using PyTorch native APIs | Distributed training test |
| 4 | Data Parallelism | Integrate FSDP2 APIs | Memory efficiency validation |
| 5 | Pipeline Parallelism | Add PP support (PyTorch 2.4+) | Multi-node training test |

### Model Modification Requirements

The integration process requires specific modifications to ensure compatibility:

```mermaid
graph TB
    subgraph "Original HuggingFace Model"
        HF1["model.py with full inference"]
        HF2["KV Cache Management"] 
        HF3["Standard Attention"]
        HF4["Batch Processing"]
    end
    
    subgraph "VERL Adapted Model"
        VA1["verl/models/hf/model.py"]
        VA2["Packed Input Processing"]
        VA3["Flash Attention with Causal Mask"]
        VA4["Parallelism Hooks"]
    end
    
    subgraph "Required Modifications"
        RM1["Remove inference code"]
        RM2["Convert input format"]
        RM3["Add flash attention"]
        RM4["Register TP configs"]
        RM5["Add FSDP2 integration"]
        RM6["Implement PP stages"]
    end
    
    HF1 --> RM1
    HF2 --> RM1
    HF3 --> RM3
    HF4 --> RM2
    
    RM1 --> VA1
    RM2 --> VA2
    RM3 --> VA3
    RM4 --> VA4
    RM5 --> VA4
    RM6 --> VA4
```

**Sources:** [src/verl/models/README.md:3-35]()

## Parallelization Strategies

VERL leverages PyTorch's native parallelism capabilities rather than implementing auto-parallelism. This approach provides explicit control over parameter and input/output resharding through configuration-based hooks.

### Tensor Parallelism Implementation

Tensor Parallelism in VERL follows PyTorch's native approach where model parameters and input/output resharding are specified using configurations registered as hooks:

- **Configuration-Based**: Uses PyTorch Distributed Tensor Parallel APIs
- **Manual Specification**: Requires explicit definition of resharding strategies
- **Hook Registration**: Performs input/output resharding before/after model forward passes

### Data Parallelism with FSDP2

The framework integrates with PyTorch's FSDP2 (Fully Sharded Data Parallel) APIs for efficient data parallelism:

- **Memory Optimization**: Reduces memory footprint through parameter sharding
- **Gradient Synchronization**: Handles distributed gradient computation
- **Checkpoint Compatibility**: Maintains compatibility with standard checkpointing

### Pipeline Parallelism Support

Pipeline Parallelism support is implemented using PyTorch 2.4+ APIs:

- **Stage Definition**: Models are divided into pipeline stages
- **Communication Optimization**: Minimizes inter-stage communication overhead
- **Alpha Feature**: Currently available in PyTorch nightly builds

**Sources:** [src/verl/models/README.md:20-35]()

## Integration with ReCall System

VERL serves as the central training engine within the ReCall system architecture, coordinating with multiple services and components to enable reinforcement learning with tool-augmented language models.

```mermaid
graph TB
    subgraph "VERL Training Engine"
        VTE1["PPO Implementation"]
        VTE2["Model Parallelization"]
        VTE3["Distributed Training Coordination"]
        VTE4["Checkpoint Management"]
    end
    
    subgraph "Service Integration"
        SI1["Sandbox Service Communication"]
        SI2["Retriever Service Integration"]
        SI3["Model Serving Interaction"]
        SI4["WandB Logging"]
    end
    
    subgraph "Data Pipeline"
        DP1["SynTool Dataset Processing"]
        DP2["MuSiQue Dataset Integration"]
        DP3["Tool Schema Embedding"]
        DP4["Environment Code Injection"]
    end
    
    subgraph "Training Orchestration"
        TO1["Multi-Node Coordination"]
        TO2["Service Health Monitoring"]
        TO3["Training State Management"]
        TO4["Performance Metrics Collection"]
    end
    
    VTE1 --> SI1
    VTE1 --> SI2
    VTE2 --> SI3
    VTE3 --> TO1
    VTE4 --> TO3
    
    DP1 --> VTE1
    DP2 --> VTE1
    DP3 --> VTE1
    DP4 --> VTE1
    
    SI1 --> TO2
    SI2 --> TO2
    SI3 --> TO2
    SI4 --> TO4
```

The VERL framework enables the ReCall system to train language models that can effectively use tools for multi-hop reasoning tasks, while maintaining high performance through distributed computing and efficient memory management.

**Sources:** [src/verl/models/README.md:1-36]()

---

# Page: Model Parallelization

# Model Parallelization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/README.md](src/verl/models/README.md)
- [src/verl/models/llama/megatron/modeling_llama_megatron.py](src/verl/models/llama/megatron/modeling_llama_megatron.py)

</details>



This document covers the distributed training parallelization strategies implemented in the ReCall framework. It explains how tensor parallelism, data parallelism, pipeline parallelism, and sequence parallelism are integrated with the Megatron framework to enable large-scale distributed training of LLMs with tool reasoning capabilities.

For information about the overall training framework architecture, see [VERL Overview](#4.1). For details about checkpoint management in distributed settings, see [Checkpoint Management](#4.3).

## Parallelization Strategy Overview

The ReCall system implements a comprehensive multi-dimensional parallelization approach that combines four key strategies to scale training across multiple GPUs and nodes:

```mermaid
graph TB
    subgraph "Model Parallelization Strategies"
        TP["Tensor Parallelism (TP)<br/>Split model parameters across GPUs"]
        DP["Data Parallelism (DP)<br/>FSDP2 for parameter sharding"]
        PP["Pipeline Parallelism (PP)<br/>Split layers across pipeline stages"]
        SP["Sequence Parallelism (SP)<br/>Split sequence dimension"]
    end
    
    subgraph "Model Implementations"
        Standard["ParallelLlamaModel<br/>Basic parallel implementation"]
        RmPad["ParallelLlamaModelRmPad<br/>Optimized with padding removal"]
        Pipeline["ParallelLlamaModelRmPadPP<br/>Pipeline parallel support"]
    end
    
    subgraph "Megatron Integration"
        Config["ModelParallelConfig<br/>Configuration management"]
        TPUtils["tensor_parallel utilities"]
        SPUtils["sequence_parallel utilities"]
    end
    
    TP --> Standard
    TP --> RmPad  
    TP --> Pipeline
    DP --> Standard
    SP --> RmPad
    SP --> Pipeline
    PP --> Pipeline
    
    Config --> Standard
    Config --> RmPad
    Config --> Pipeline
    
    TPUtils --> TP
    SPUtils --> SP
```

**Model Parallelization Architecture**

The system provides three main model implementations that support different combinations of parallelization strategies, all integrated with Megatron's parallel computing framework.

Sources: [src/verl/models/README.md:20-35](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:75-98]()

## Tensor Parallelism Implementation

Tensor parallelism distributes model parameters across multiple GPUs by splitting weight matrices along specific dimensions. The implementation uses PyTorch's native tensor parallelism APIs integrated with Megatron's framework.

### Core Tensor Parallel Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `VocabParallelEmbedding` | Splits vocabulary embeddings | [modeling_llama_megatron.py:92-94]() |
| `ColumnParallelLinear` | Column-wise weight splitting | [modeling_llama_megatron.py:172-177]() |
| `tensor_parallel utilities` | Configuration and weight management | [modeling_llama_megatron.py:36]() |

```mermaid
graph LR
    subgraph "Tensor Parallel Flow"
        Input["input_ids<br/>(batch, seq_len)"]
        Embed["VocabParallelEmbedding<br/>vocab_size // tp_size"]
        Layers["ParallelLlamaDecoderLayer<br/>Multiple TP layers"]
        Head["ColumnParallelLinear<br/>lm_head split"]
        Gather["gather_from_tensor_model_parallel_region<br/>Collect outputs"]
        Output["logits<br/>(batch, seq_len, vocab_size)"]
    end
    
    Input --> Embed
    Embed --> Layers
    Layers --> Head
    Head --> Gather
    Gather --> Output
```

**Tensor Parallelism Data Flow**

### TP Configuration Management

The tensor parallelism configuration is managed through utility functions that integrate with Megatron's `ModelParallelConfig`:

```python
# From modeling_llama_megatron.py:88-94
embedding_kwargs = tp_utils.get_default_kwargs_for_parallel_embedding()
if megatron_config is not None:
    tp_utils.update_kwargs_with_config(embedding_kwargs, self.megatron_config)
self.embed_tokens = tensor_parallel.VocabParallelEmbedding(
    num_embeddings=config.vocab_size,
    embedding_dim=config.hidden_size,
    **embedding_kwargs)
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:88-94](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:167-177](), [src/verl/models/README.md:20-26]()

## Data Parallelism with FSDP2

Data parallelism is implemented using PyTorch's FSDP2 (Fully Sharded Data Parallel) APIs, which provide parameter sharding and gradient synchronization across data parallel groups.

### FSDP2 Integration Strategy

The framework follows the approach outlined in the models README, which specifies using FSDP2 APIs for data parallelism:

```mermaid
graph TB
    subgraph "FSDP2 Data Parallelism"
        Model["Model Parameters<br/>Sharded across DP ranks"]
        Gradients["Gradient Computation<br/>Local backward pass"]
        AllReduce["All-Reduce Communication<br/>Aggregate gradients"]
        Update["Parameter Update<br/>Synchronized across ranks"]
    end
    
    Model --> Gradients
    Gradients --> AllReduce
    AllReduce --> Update
    Update --> Model
```

**FSDP2 Data Parallel Training Cycle**

The implementation delegates FSDP2 configuration to the VERL training framework, which handles the integration between the parallelized models and the FSDP2 sharding strategy.

Sources: [src/verl/models/README.md:27-29]()

## Pipeline Parallelism Support

Pipeline parallelism splits the model layers across different pipeline stages, enabling training of models that don't fit on a single GPU. The implementation provides specialized pipeline parallel model classes.

### Pipeline Parallel Model Architecture

```mermaid
graph TB
    subgraph "Pipeline Stage 0 (pre_process=True)"
        PP0_Embed["embed_tokens<br/>VocabParallelEmbedding"]
        PP0_Layers["layers[0:n//pp_size]<br/>First layer chunk"]
    end
    
    subgraph "Pipeline Stage 1 (middle)"
        PP1_Layers["layers[n//pp_size:2n//pp_size]<br/>Middle layer chunk"]
    end
    
    subgraph "Pipeline Stage N (post_process=True)"
        PPN_Layers["layers[(N-1)*n//pp_size:n]<br/>Last layer chunk"]
        PPN_Norm["norm<br/>ParallelLlamaRMSNorm"]
        PPN_Head["lm_head<br/>ColumnParallelLinear"]
    end
    
    PP0_Embed --> PP0_Layers
    PP0_Layers --> PP1_Layers
    PP1_Layers --> PPN_Layers
    PPN_Layers --> PPN_Norm
    PPN_Norm --> PPN_Head
```

**Pipeline Parallel Model Distribution**

### Virtual Pipeline Parallelism

The pipeline parallel implementation also supports virtual pipeline parallelism (VPP) for improved load balancing:

| Component | Configuration | Implementation |
|-----------|---------------|----------------|
| `pp_rank` | Pipeline stage rank | [modeling_llama_megatron.py:435]() |
| `pp_size` | Total pipeline stages | [modeling_llama_megatron.py:436]() |
| `vpp_rank` | Virtual pipeline rank | [modeling_llama_megatron.py:439]() |
| `vpp_size` | Virtual pipeline stages per rank | [modeling_llama_megatron.py:438]() |

The layer distribution logic handles both regular and virtual pipeline parallelism:

```python
# From modeling_llama_megatron.py:441-450
if vpp_size is not None:
    self.num_layer_vpp_chunk = self.num_layer_per_pp // vpp_size
    self.num_layer_this_model = self.num_layer_vpp_chunk
    offset = vpp_rank * (config.num_hidden_layers // vpp_size) + \
             (pp_rank * self.num_layer_vpp_chunk)
else:
    self.num_layer_this_model = self.num_layer_per_pp
    offset = pp_rank * self.num_layer_per_pp
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:406-461](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:519-635]()

## Sequence Parallelism Optimization

Sequence parallelism splits the sequence dimension across multiple GPUs to reduce memory usage and improve throughput, particularly effective when combined with padding removal optimization.

### Sequence Parallel Implementation

```mermaid
graph TB
    subgraph "Sequence Parallel Processing"
        Input["input_ids<br/>(1, total_nnz)"]
        Scatter["scatter_to_sequence_parallel_region<br/>Split sequence dimension"]
        Process["Layer Processing<br/>(total_nnz // sp_size, hidden_size)"]
        Gather["gather_from_sequence_parallel_region<br/>Collect outputs"]
        Output["output<br/>(total_nnz, hidden_size)"]
    end
    
    Input --> Scatter
    Scatter --> Process
    Process --> Gather
    Gather --> Output
```

**Sequence Parallel Data Flow**

### Integration with Padding Removal

The sequence parallelism implementation is optimized for use with padding removal (`RmPad` variants), which eliminates computational overhead from padding tokens:

```python
# From modeling_llama_megatron.py:264-267
inputs_embeds = inputs_embeds.transpose(0, 1)
if self.megatron_config.sequence_parallel:
    inputs_embeds = tensor_parallel.scatter_to_sequence_parallel_region(inputs_embeds)
```

The system also handles sequence parallel padding to ensure proper alignment across ranks:

```python
# From modeling_llama_megatron.py:337-338
if self.megatron_config.sequence_parallel:
    input_ids = sp_utils.pad_to_sequence_parallel(input_ids)
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:264-267](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:337-338](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:494-496]()

## Model Variants and Use Cases

The ReCall framework provides three main model variants optimized for different parallelization scenarios and performance requirements.

### Model Variant Comparison

| Model Class | Parallelism Support | Optimization | Use Case |
|-------------|-------------------|--------------|----------|
| `ParallelLlamaModel` | TP + DP | Standard | Basic parallel training |
| `ParallelLlamaModelRmPad` | TP + DP + SP | Padding removal | Memory-efficient training |
| `ParallelLlamaModelRmPadPP` | TP + DP + SP + PP | Pipeline support | Large model scaling |

### Specialized Value Models

The framework also includes value model variants for reinforcement learning training:

```mermaid
graph LR
    subgraph "Value Model Variants"
        Base["ParallelLlamaForCausalLMRmPad<br/>Base causal LM model"]
        Value["ParallelLlamaForValueRmPad<br/>Value head (output_size=1)"]
        ValuePP["ParallelLlamaForValueRmPadPP<br/>Pipeline parallel value model"]
    end
    
    Base --> Value
    Value --> ValuePP
```

**Value Model Inheritance Hierarchy**

The value models replace the language modeling head with a single-output value head for RL training:

```python
# From modeling_llama_megatron.py:379
self.lm_head = nn.Linear(in_features=config.hidden_size, out_features=1, bias=False)
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:75-157](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:220-283](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:372-399]()

## Megatron Framework Integration

The parallelization strategies are deeply integrated with the Megatron framework through configuration management and utility functions that handle the complexity of distributed training setup.

### Configuration Management

```mermaid
graph TB
    subgraph "Configuration Flow"
        HFConfig["LlamaConfig<br/>Hugging Face configuration"]
        MegatronConfig["ModelParallelConfig<br/>Megatron parallel config"]
        TransformerConfig["TransformerConfig<br/>Converted configuration"]
        
        TPUtils["tp_utils<br/>Tensor parallel utilities"]
        SPUtils["sp_utils<br/>Sequence parallel utilities"]
    end
    
    HFConfig --> TransformerConfig
    MegatronConfig --> TransformerConfig
    TransformerConfig --> TPUtils
    TransformerConfig --> SPUtils
```

**Configuration Integration Architecture**

The `convert_config` function bridges Hugging Face model configurations with Megatron's parallel computing requirements:

```python
# From modeling_llama_megatron.py:85
self.config: TransformerConfig = convert_config(config, megatron_config)
```

### Utility Integration

The framework provides utility functions that abstract the complexity of configuring parallel operations:

| Utility Function | Purpose | Usage |
|------------------|---------|-------|
| `get_default_kwargs_for_parallel_embedding` | TP embedding setup | [modeling_llama_megatron.py:88]() |
| `get_default_kwargs_for_column_parallel_linear` | TP linear layer setup | [modeling_llama_megatron.py:167]() |
| `update_kwargs_with_config` | Apply Megatron config | [modeling_llama_megatron.py:91]() |
| `mark_parameter_as_sequence_parallel` | SP parameter marking | [modeling_llama_megatron.py:381]() |

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:83-98](), [src/verl/utils/megatron_utils.py](), [src/verl/utils/megatron/tensor_parallel.py](), [src/verl/utils/megatron/sequence_parallel.py]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/llama/megatron/checkpoint_utils/llama_loader.py](src/verl/models/llama/megatron/checkpoint_utils/llama_loader.py)
- [src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py](src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py)

</details>



This document covers the checkpoint loading and saving utilities that handle conversion between standard model checkpoints and Megatron distributed checkpoints. The system enables loading pretrained models into distributed training configurations and saving distributed model states back to standard formats.

For information about the broader training framework architecture, see [Training Framework](#4). For details on model parallelization strategies, see [Model Parallelization](#4.2).

## Purpose and Scope

The checkpoint management system provides bidirectional conversion between:
- **Standard checkpoints**: Unified state dictionaries (e.g., HuggingFace format) containing complete model parameters
- **Megatron distributed checkpoints**: Parameters sharded across tensor parallel (TP), pipeline parallel (PP), and data parallel (DP) ranks

The system handles the complex tensor redistribution required for distributed training while maintaining compatibility with standard model formats.

## Checkpoint Conversion Workflow

The checkpoint management system operates through two primary conversion paths:

```mermaid
flowchart TD
    subgraph "Standard Format"
        A["HuggingFace Checkpoint<br/>state_dict with unified tensors"]
    end
    
    subgraph "Megatron Distributed Format"
        B["Sharded Model Parameters<br/>across TP/PP/DP ranks"]
    end
    
    subgraph "Loading Path"
        C["load_state_dict_to_megatron_llama()"]
        D["_fetch_tensor()"]
        E["_fetch_tp_shard_tensor()"]
        F["_fetch_tp_shard_tensor_qkv()"]
        G["_fetch_tp_shard_tensor_gate_up()"]
    end
    
    subgraph "Saving Path"
        H["merge_megatron_ckpt_llama()"]
        I["_broadcast_tensor()"]
        J["_broadcast_tp_shard_tensor()"]
        K["_broadcast_tp_shard_tensor_qkv()"]
        L["_broadcast_tp_shard_tensor_gate_up()"]
    end
    
    A --> C
    C --> D
    C --> E
    C --> F
    C --> G
    D --> B
    E --> B
    F --> B
    G --> B
    
    B --> H
    H --> I
    H --> J
    H --> K
    H --> L
    I --> A
    J --> A
    K --> A
    L --> A
```

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_loader.py:54-315](), [src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py:68-442]()

## Distributed Checkpoint Loading

The loading system takes unified checkpoints and distributes parameters across Megatron's parallel ranks:

### Core Loading Function

The `load_state_dict_to_megatron_llama` function orchestrates the loading process:

```mermaid
flowchart TB
    subgraph "Input Processing"
        A["state_dict<br/>(unified checkpoint)"]
        B["wrapped_models<br/>(distributed model instances)"]
        C["config<br/>(model configuration)"]
    end
    
    subgraph "Parallel Coordination"
        D["_megatron_calc_layer_map()"]
        E["Calculate TP/PP/DP ranks"]
        F["Determine layer ownership"]
    end
    
    subgraph "Tensor Distribution"
        G["_fetch_tensor()<br/>(layer norms, bias)"]
        H["_fetch_tp_shard_tensor()<br/>(linear projections)"]
        I["_fetch_tp_shard_tensor_qkv()<br/>(attention weights)"]
        J["_fetch_tp_shard_tensor_gate_up()<br/>(MLP weights)"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
    G --> J
```

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_loader.py:54-95]()

### Layer Mapping System

The `_megatron_calc_layer_map` function calculates how transformer layers are distributed across pipeline parallel ranks:

| Component | Calculation | Purpose |
|-----------|-------------|---------|
| `num_layers_per_model` | `config.num_hidden_layers // pp_size // virtual_pp_size` | Layers per pipeline stage |
| `layer_offset` | `virtual_pp_rank * layers_per_vpp + pp_rank * layers_per_model` | Starting layer index |
| `layer_map[global_idx]` | `(pp_rank, virtual_pp_rank, local_layer_idx)` | Global to local mapping |

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_loader.py:23-51]()

### Tensor Fetching Strategies

The loading system uses specialized functions for different tensor types:

```mermaid
flowchart LR
    subgraph "Tensor Types"
        A["Layer Norms<br/>(replicated)"]
        B["Linear Projections<br/>(TP sharded)"]
        C["QKV Attention<br/>(complex sharding)"]
        D["Gate/Up MLP<br/>(interleaved sharding)"]
    end
    
    subgraph "Fetch Functions"
        E["_fetch_tensor()"]
        F["_fetch_tp_shard_tensor()"]
        G["_fetch_tp_shard_tensor_qkv()"]
        H["_fetch_tp_shard_tensor_gate_up()"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
```

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_loader.py:104-285]()

## Distributed Checkpoint Saving

The saving system collects distributed parameters and merges them into unified checkpoints:

### Core Merging Function

The `merge_megatron_ckpt_llama` function coordinates parameter collection:

```mermaid
flowchart TB
    subgraph "Distributed Parameters"
        A["Model Parameters<br/>across TP/PP/DP ranks"]
    end
    
    subgraph "Collection Process"
        B["_broadcast_tensor()<br/>(collect replicated tensors)"]
        C["_broadcast_tp_shard_tensor()<br/>(gather TP-sharded tensors)"]
        D["_broadcast_tp_shard_tensor_qkv()<br/>(reconstruct QKV weights)"]
        E["_broadcast_tp_shard_tensor_gate_up()<br/>(separate gate/up weights)"]
    end
    
    subgraph "Output"
        F["Unified state_dict<br/>(on rank 0)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    B --> F
    C --> F
    D --> F
    E --> F
```

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py:68-114]()

### Global Rank Calculation

The `_megatron_calc_global_rank` function maps parallel coordinates to global ranks:

```python
# Rank calculation: (pp_rank * dp_size + dp_rank) * tp_size + tp_rank
global_rank = (pp_rank * dp_size + dp_rank) * tp_size + tp_rank
```

This enables precise identification of source ranks for parameter broadcasting.

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py:27-36]()

## Tensor Redistribution Strategies

The system handles different tensor sharding patterns based on the layer type:

### Attention Weight Reconstruction

QKV weights require complex reconstruction due to grouped query attention:

```mermaid
flowchart TB
    subgraph "TP-Sharded QKV Tensors"
        A["qkv_proj.weight<br/>(per TP rank)"]
    end
    
    subgraph "Reconstruction Logic"
        B["Calculate q_size_tp, kv_size_tp"]
        C["Handle num_key_value_heads >= tp_size"]
        D["Handle num_key_value_heads < tp_size"]
    end
    
    subgraph "Separated Weights"
        E["q_proj.weight<br/>(query projection)"]
        F["k_proj.weight<br/>(key projection)"]
        G["v_proj.weight<br/>(value projection)"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    C --> F
    C --> G
    D --> E
    D --> F
    D --> G
```

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py:259-332]()

### MLP Weight Separation

Gate and up projections are stored interleaved in Megatron but separated in standard format:

| Megatron Format | Standard Format |
|-----------------|-----------------|
| `gate_up_proj.weight` (interleaved) | `gate_proj.weight` + `up_proj.weight` (separate) |
| Shape: `(2 * intermediate_size_tp, hidden_size)` | Shapes: `(intermediate_size, hidden_size)` each |

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py:206-257]()

## Value Model Support

The checkpoint system supports both standard language models and value models used in reinforcement learning:

### Value Model Loading
- Checks for `lm_head.weight` or `reward_head.weight` with shape `[1, hidden_size]`
- Falls back gracefully if value head weights are not found

### Value Model Saving
- Saves both `lm_head.weight` and `reward_head.weight` when available
- Handles single-output value heads for reward modeling

**Sources:** [src/verl/models/llama/megatron/checkpoint_utils/llama_loader.py:299-311](), [src/verl/models/llama/megatron/checkpoint_utils/llama_saver.py:411-421]()

---

# Page: Model Implementation

# Model Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/llama/megatron/modeling_llama_megatron.py](src/verl/models/llama/megatron/modeling_llama_megatron.py)
- [src/verl/models/registry.py](src/verl/models/registry.py)

</details>



## Purpose and Scope

The Model Implementation in ReCall provides detailed documentation of the parallelized language model classes, their architectures, and component interfaces. This document focuses on the concrete implementations of LLaMA models with Megatron-style parallelization, including standard, RmPad, and pipeline parallel variants.

For information about the training framework that uses these models, see [Training Framework](#4).

## Model Architecture Overview

The ReCall model implementation provides parallelized LLaMA models built on Megatron-LM infrastructure. The architecture consists of multiple model variants optimized for different use cases including packed input processing, pipeline parallelism, and value function estimation.

**Core Model Architecture with Concrete Classes**

```mermaid
graph TD
    subgraph "Model Registry System"
        MR["ModelRegistry"] --> LMC["load_model_cls()"]
        MODELS["_MODELS dict"] --> MR
    end
    
    subgraph "Base Model Classes"
        PLM["ParallelLlamaModel"] --> PLCL["ParallelLlamaForCausalLM"]
        PLM --> Embed["VocabParallelEmbedding"]
        PLM --> Layers["ParallelLlamaDecoderLayer[]"]
        PLM --> Norm["ParallelLlamaRMSNorm"]
    end
    
    subgraph "RmPad Variants (Packed Inputs)"
        PLMRP["ParallelLlamaModelRmPad"] --> PLCLRP["ParallelLlamaForCausalLMRmPad"]
        PLMRP --> PLVRP["ParallelLlamaForValueRmPad"]
        PLMRP --> LayersRP["ParallelLlamaDecoderLayerRmPad[]"]
    end
    
    subgraph "Pipeline Parallel Variants"
        PLMRPPP["ParallelLlamaModelRmPadPP"] --> PLCLRPPP["ParallelLlamaForCausalLMRmPadPP"]
        PLMRPPP --> PLVRPPP["ParallelLlamaForValueRmPadPP"]
    end
    
    LMC --> PLCLRPPP
    LMC --> PLVRPPP
    LMC --> PLCLRP
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:75-668](), [src/verl/models/registry.py:22-54]()

## Core Model Classes

### ParallelLlamaModel

The base transformer model implementation that serves as the foundation for causal language modeling.

**Key Components:**
- `embed_tokens`: `VocabParallelEmbedding` for token embeddings with tensor parallelism
- `layers`: List of `ParallelLlamaDecoderLayer` instances
- `norm`: `ParallelLlamaRMSNorm` for final layer normalization

```mermaid
graph TD
    subgraph "ParallelLlamaModel Structure"
        Input["input_ids: torch.LongTensor"] --> Embed["embed_tokens<br/>VocabParallelEmbedding"]
        Embed --> Layers["layers: nn.ModuleList<br/>ParallelLlamaDecoderLayer[]"]
        Layers --> Norm["norm<br/>ParallelLlamaRMSNorm"]
        Norm --> Output["hidden_states: torch.Tensor"]
    end
    
    subgraph "Forward Flow Details"
        Embed --> AM["_prepare_decoder_attention_mask()"]
        AM --> Loop["for decoder_layer in layers"]
        Loop --> Norm
    end
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:75-157]()

### ParallelLlamaForCausalLM

Extends `ParallelLlamaModel` with a language modeling head for text generation.

**Key Methods:**
- `forward()`: Processes input through model and applies `lm_head`
- `lm_head`: `ColumnParallelLinear` layer for vocabulary prediction

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:159-215]()

## Model Variants

### RmPad Models (Packed Input Processing)

RmPad variants optimize inference by removing padding tokens and using packed input format with Flash Attention.

**ParallelLlamaModelRmPad**

Specialized for handling variable-length sequences without padding:

**Key Features:**
- Processes packed inputs with `unpad_input()` and `pad_input()` from Flash Attention
- Uses `sequence_parallel` for distributed processing
- Supports `cu_seqlens` (cumulative sequence lengths) format

**Forward Signature:**
```python
forward(input_ids, position_ids, sequence_length, indices, cu_seqlens, max_seqlen_in_batch)
```

**ParallelLlamaForValueRmPad**

Extends RmPad functionality for value function estimation in RL training:

**Key Differences:**
- `lm_head`: Standard `nn.Linear` with output size 1 instead of vocab size
- Marks parameters for sequence parallelism with `mark_parameter_as_sequence_parallel()`
- Returns scalar values for each token position

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:220-399]()

### Pipeline Parallel Models

Pipeline parallel variants distribute model layers across multiple devices for very large models.

**ParallelLlamaModelRmPadPP**

**Key Components:**
- `pre_process` and `post_process` flags determine layer responsibilities
- `num_layer_per_pp`: Layers per pipeline stage
- `set_input_tensor()`: Handles inter-stage communication

**Layer Distribution Logic:**
```python
pp_rank = mpu.get_pipeline_model_parallel_rank()
vpp_rank = mpu.get_virtual_pipeline_model_parallel_rank()
offset = vpp_rank * (config.num_hidden_layers // vpp_size) + (pp_rank * num_layer_vpp_chunk)
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:406-668]()

## Model Registry System

The `ModelRegistry` provides dynamic loading of model classes based on architecture strings.

**Supported Model Mappings:**

| Architecture | Module | Classes |
|--------------|--------|---------|
| `LlamaForCausalLM` | `llama` | `ParallelLlamaForCausalLMRmPadPP`, `ParallelLlamaForValueRmPadPP`, `ParallelLlamaForCausalLMRmPad` |
| `Qwen2ForCausalLM` | `qwen2` | `ParallelQwen2ForCausalLMRmPadPP`, `ParallelQwen2ForValueRmPadPP`, `ParallelQwen2ForCausalLMRmPad` |
| `MistralForCausalLM` | `mistral` | `ParallelMistralForCausalLMRmPadPP`, `ParallelMistralForValueRmPadPP`, `ParallelMistralForCausalLMRmPad` |

**Usage Pattern:**
```python
model_cls = ModelRegistry.load_model_cls("LlamaForCausalLM", value=False)  # Returns actor/ref class
value_cls = ModelRegistry.load_model_cls("LlamaForCausalLM", value=True)   # Returns critic/rm class
```

Sources: [src/verl/models/registry.py:22-54]()

## Layer Implementation Details

The model implementations rely on specialized layer classes imported from the `layers` module.

**Core Layer Components:**

```mermaid
graph TD
    subgraph "Layer Architecture"
        Input["Input Tensors"] --> DL["ParallelLlamaDecoderLayer"]
        DL --> DLRP["ParallelLlamaDecoderLayerRmPad"]
        
        subgraph "Layer Components (Referenced)"
            Norm["ParallelLlamaRMSNorm"]
            Attn["ParallelLlamaAttention"] 
            MLP["ParallelLlamaMLP"]
        end
        
        DL --> Norm
        DL --> Attn
        DL --> MLP
    end
    
    subgraph "Tensor Parallel Operations"
        VPE["VocabParallelEmbedding"] --> CPL["ColumnParallelLinear"]
        CPL --> GATHER["gather_from_tensor_model_parallel_region()"]
    end
```

**Key Tensor Parallel Operations:**
- `VocabParallelEmbedding`: Distributed token embeddings
- `ColumnParallelLinear`: Column-wise distributed linear layers
- `gather_from_tensor_model_parallel_region()`: Collects distributed outputs

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:38](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:92-94](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:205]()

## Component Interfaces

### Model Configuration Integration

All model classes integrate with Megatron's configuration system through the `TransformerConfig`:

```python
self.config: TransformerConfig = convert_config(config, megatron_config)
```

**Configuration Flow:**
- `LlamaConfig` (Hugging Face) → `convert_config()` → `TransformerConfig` (Megatron)
- `ModelParallelConfig` provides parallelization settings

### Tensor Parallel Parameter Management

Models use utility functions for configuring parallel operations:

**Embedding Layer Setup:**
```python
embedding_kwargs = tp_utils.get_default_kwargs_for_parallel_embedding()
tp_utils.update_kwargs_with_config(embedding_kwargs, self.megatron_config)
```

**Linear Layer Setup:**
```python
column_kwargs = tp_utils.get_default_kwargs_for_column_parallel_linear()
tp_utils.update_kwargs_with_config(column_kwargs, self.megatron_config)
```

### Sequence Parallel Integration

RmPad models integrate sequence parallelism for efficient processing:

**Input Processing:**
```python
if self.megatron_config.sequence_parallel:
    inputs_embeds = tensor_parallel.scatter_to_sequence_parallel_region(inputs_embeds)
```

**Output Gathering:**
```python
if self.megatron_config.sequence_parallel:
    logits = tensor_parallel.gather_from_sequence_parallel_region(logits)
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:85-94](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:266-267](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:386-388]()

## Input/Output Specifications

### Standard Model Interface

**Input Format:**
- `input_ids`: `torch.LongTensor` of shape `(batch_size, sequence_length)`
- `attention_mask`: `torch.Tensor` of shape `(batch_size, sequence_length)` (optional)
- `position_ids`: `torch.LongTensor` of shape `(batch_size, sequence_length)` (optional)

**Output Format:**
- `CausalLMOutputWithPast` with `logits` of shape `(batch_size, sequence_length, vocab_size)`

### RmPad Model Interface

**Input Format (Packed):**
- `input_ids`: `torch.Tensor` of shape `(1, total_nnz)` where `total_nnz` is sum of all sequence lengths
- `indices`: Token position indices from `unpad_input()`
- `cu_seqlens`: Cumulative sequence lengths
- `max_seqlen_in_batch`: Maximum sequence length in batch

**Processing Flow:**
```python
input_ids, indices, cu_seqlens, max_seqlen_in_batch = unpad_input(input_ids, attention_mask)
# Process through model...
logits = pad_input(logits, indices, batch_size, seqlen=sequence_length)
```

### Pipeline Parallel Interface

**Additional Methods:**
- `set_input_tensor(input_tensor)`: Receives activations from previous pipeline stage
- Input tensor handling varies by `pre_process` and `post_process` flags

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:121-135](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:246-262](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:331-347](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:542-551]()

## Key Implementation Files

| Component | File Path | Key Classes |
|-----------|-----------|-------------|
| Main Model Implementation | `src/verl/models/llama/megatron/modeling_llama_megatron.py` | `ParallelLlamaModel`, `ParallelLlamaForCausalLM`, `ParallelLlamaModelRmPad`, `ParallelLlamaForCausalLMRmPad`, `ParallelLlamaModelRmPadPP` |
| Model Registry | `src/verl/models/registry.py` | `ModelRegistry`, `_MODELS` |
| Layer Implementations | `src/verl/models/llama/megatron/layers.py` | `ParallelLlamaDecoderLayer`, `ParallelLlamaRMSNorm` (referenced) |

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py](), [src/verl/models/registry.py]()

## Summary

The Model Infrastructure in ReCall provides a robust framework for adapting and parallelizing large language models, with a particular focus on Llama models. The VERL model framework enables efficient parallel processing through a structured adaptation process and support for multiple types of parallelism (Tensor, Data, and Pipeline). This infrastructure forms the foundation for model training, inference, and evaluation capabilities in the repository.

For details on how these models are evaluated, see [Evaluation System](#2), and for information on the available datasets, see [Data Management](#4).

---

# Page: Llama Megatron Models

# Llama Megatron Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/llama/megatron/__init__.py](src/verl/models/llama/megatron/__init__.py)
- [src/verl/models/llama/megatron/modeling_llama_megatron.py](src/verl/models/llama/megatron/modeling_llama_megatron.py)

</details>



This document covers the parallelized Llama model implementations that integrate Megatron-style distributed training capabilities with the Llama architecture. These models enable efficient training and inference on large-scale distributed systems through tensor, pipeline, and sequence parallelism strategies.

For information about the underlying layer implementations and components, see [Model Layers and Components](#5.2). For details about the training framework integration, see [VERL Overview](#4.1).

## Model Architecture Overview

The Llama Megatron models extend the standard Llama architecture with Megatron's parallelization capabilities. The implementation provides multiple model variants optimized for different use cases and parallelization strategies.

### Core Model Hierarchy

```mermaid
classDiagram
    class ParallelLlamaModel {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList[ParallelLlamaDecoderLayer]
        +norm: ParallelLlamaRMSNorm
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaForCausalLM {
        +model: ParallelLlamaModel
        +lm_head: ColumnParallelLinear
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaModelRmPad {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList[ParallelLlamaDecoderLayerRmPad]
        +norm: ParallelLlamaRMSNorm
        +forward(input_ids, position_ids, sequence_length, indices, cu_seqlens, max_seqlen_in_batch)
    }
    
    class ParallelLlamaForCausalLMRmPad {
        +model: ParallelLlamaModelRmPad
        +lm_head: ColumnParallelLinear
        +_forward_head(hidden_states)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaForValueRmPad {
        +lm_head: Linear
        +_forward_head(hidden_states)
    }
    
    class ParallelLlamaModelRmPadPP {
        +embed_tokens: VocabParallelEmbedding
        +layers: ModuleList[ParallelLlamaDecoderLayerRmPad]
        +norm: ParallelLlamaRMSNorm
        +set_input_tensor(input_tensor)
        +forward(input_ids, position_ids, sequence_length, indices, cu_seqlens, max_seqlen_in_batch)
    }
    
    class ParallelLlamaForCausalLMRmPadPP {
        +model: ParallelLlamaModelRmPadPP
        +lm_head: ColumnParallelLinear
        +set_input_tensor(input_tensor)
        +forward(input_ids, attention_mask, position_ids)
    }
    
    class ParallelLlamaForValueRmPadPP {
        +lm_head: Linear
        +_forward_head(hidden_states)
    }
    
    ParallelLlamaForCausalLM --> ParallelLlamaModel
    ParallelLlamaForCausalLMRmPad --> ParallelLlamaModelRmPad
    ParallelLlamaForValueRmPad --|> ParallelLlamaForCausalLMRmPad
    ParallelLlamaForCausalLMRmPadPP --> ParallelLlamaModelRmPadPP
    ParallelLlamaForValueRmPadPP --|> ParallelLlamaForCausalLMRmPadPP
```

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:1-668](), [src/verl/models/llama/megatron/__init__.py:15-24]()

## Model Variants

The implementation provides six primary model variants, each optimized for specific parallelization strategies and use cases.

### Standard Parallel Models

| Model Class | Purpose | Key Features |
|-------------|---------|-------------|
| `ParallelLlamaModel` | Base transformer model | Tensor parallelism, causal attention masks |
| `ParallelLlamaForCausalLM` | Causal language modeling | Language modeling head with tensor parallelism |

### RmPad Optimized Models

| Model Class | Purpose | Key Features |
|-------------|---------|-------------|
| `ParallelLlamaForCausalLMRmPad` | Efficient variable-length sequences | Flash attention, padding removal optimization |
| `ParallelLlamaForValueRmPad` | Value function approximation | Single output head for RL value estimation |

### Pipeline Parallel Models

| Model Class | Purpose | Key Features |
|-------------|---------|-------------|
| `ParallelLlamaForCausalLMRmPadPP` | Large-scale distributed training | Pipeline parallelism + RmPad optimization |
| `ParallelLlamaForValueRmPadPP` | Distributed value function | Pipeline parallelism for value networks |

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:75-668]()

## Parallelization Strategies

### Tensor Parallelism Integration

The models integrate Megatron's tensor parallelism through specialized parallel components:

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["input_ids"] --> B["VocabParallelEmbedding"]
        B --> C["embed_tokens (sharded across TP ranks)"]
    end
    
    subgraph "Layer Processing"
        C --> D["ParallelLlamaDecoderLayer"]
        D --> E["ColumnParallelLinear (MLP)"]
        D --> F["RowParallelLinear (MLP)"]
        D --> G["ParallelLlamaAttention"]
    end
    
    subgraph "Output Processing"
        H["hidden_states"] --> I["ColumnParallelLinear (lm_head)"]
        I --> J["gather_from_tensor_model_parallel_region"]
        J --> K["logits (full vocabulary)"]
    end
    
    D --> H
    
    style B fill:#e1f5fe
    style I fill:#e1f5fe
    style J fill:#fff3e0
```

The tensor parallelism implementation uses Megatron's utilities at [src/verl/models/llama/megatron/modeling_llama_megatron.py:88-94]() and [src/verl/models/llama/megatron/modeling_llama_megatron.py:167-177]().

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:88-94](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:167-177](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:202-205]()

### RmPad Optimization

The RmPad variants optimize memory usage by removing padding tokens from variable-length sequences:

```mermaid
flowchart LR
    subgraph "Input Transformation"
        A["input_ids (batch_size, seq_len)"] --> B["unpad_input()"]
        A1["attention_mask"] --> B
        B --> C["input_ids_rmpad (total_nnz, 1)"]
        B --> D["indices, cu_seqlens, max_seqlen_in_batch"]
    end
    
    subgraph "Sequence Parallel Adaptation"
        C --> E["pad_to_sequence_parallel()"]
        E --> F["input_ids (1, total_nnz_padded)"]
    end
    
    subgraph "Model Processing"
        F --> G["VocabParallelEmbedding"]
        G --> H["scatter_to_sequence_parallel_region()"]
        H --> I["ParallelLlamaDecoderLayerRmPad"]
    end
    
    subgraph "Output Reconstruction"
        J["logits_rmpad"] --> K["pad_input()"]
        D --> K
        K --> L["logits (batch_size, seq_len, vocab_size)"]
    end
    
    I --> J
    
    style B fill:#e8f5e8
    style E fill:#fff3e0
    style H fill:#fff3e0
    style K fill:#e8f5e8
```

The RmPad implementation uses flash attention utilities and handles sequence parallelism at [src/verl/models/llama/megatron/modeling_llama_megatron.py:332-338]() and [src/verl/models/llama/megatron/modeling_llama_megatron.py:354-361]().

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:332-338](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:354-361](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:264-267]()

### Pipeline Parallelism Support

The pipeline parallel models distribute layers across multiple pipeline stages:

```mermaid
flowchart TB
    subgraph "Pipeline Stage Configuration"
        A["pp_rank = get_pipeline_model_parallel_rank()"] 
        B["pp_size = pipeline_model_parallel_size"]
        C["num_layer_per_pp = num_hidden_layers // pp_size"]
        D["vpp_rank = get_virtual_pipeline_model_parallel_rank()"]
    end
    
    subgraph "Layer Distribution"
        E["offset = pp_rank * num_layer_per_pp"]
        F["layers = ModuleList()"]
        G["for i in range(num_layer_this_model)"]
        H["ParallelLlamaDecoderLayerRmPad(layer_idx=offset+i)"]
    end
    
    subgraph "Stage Processing"
        I["pre_process: embed_tokens"]
        J["intermediate: decoder_layers"]
        K["post_process: norm + lm_head"]
    end
    
    A --> E
    B --> E
    C --> E
    E --> G
    G --> H
    H --> F
    
    F --> I
    F --> J
    F --> K
    
    style I fill:#e1f5fe
    style J fill:#e8f5e8
    style K fill:#fff3e0
```

Pipeline parallelism configuration is handled at [src/verl/models/llama/megatron/modeling_llama_megatron.py:435-450]() with layer distribution logic.

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:435-450](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:452-455](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:462-470]()

## Implementation Details

### Configuration Conversion

Models use the `convert_config` utility to transform Hugging Face `LlamaConfig` to Megatron's `TransformerConfig`:

```python
# At modeling_llama_megatron.py:85
self.config: TransformerConfig = convert_config(config, megatron_config)
```

This conversion enables compatibility between Hugging Face and Megatron configuration systems at [src/verl/models/llama/megatron/modeling_llama_megatron.py:85]().

### Value Function Specialization

The value models (`ParallelLlamaForValueRmPad`, `ParallelLlamaForValueRmPadPP`) specialize the language modeling head for reinforcement learning:

- Replace vocabulary-sized output with single value output
- Use sequence parallel weight marking for distributed training
- Implement custom `_forward_head` method for value computation

The value head initialization is implemented at [src/verl/models/llama/megatron/modeling_llama_megatron.py:374-381]().

### Memory Optimization Features

| Feature | Implementation | Benefit |
|---------|---------------|---------|
| Flash Attention | `ParallelLlamaDecoderLayerRmPad` | Reduced memory usage for attention |
| Padding Removal | `unpad_input` / `pad_input` | Variable-length sequence efficiency |
| Sequence Parallelism | `scatter_to_sequence_parallel_region` | Distributed sequence processing |
| Gradient Communication | `gather_from_tensor_model_parallel_region` | Efficient gradient synchronization |

Sources: [src/verl/models/llama/megatron/modeling_llama_megatron.py:217](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:332-338](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:264-267](), [src/verl/models/llama/megatron/modeling_llama_megatron.py:202-205]()

---

# Page: Model Layers and Components

# Model Layers and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/llama/megatron/layers/__init__.py](src/verl/models/llama/megatron/layers/__init__.py)
- [src/verl/models/llama/megatron/layers/parallel_attention.py](src/verl/models/llama/megatron/layers/parallel_attention.py)
- [src/verl/models/llama/megatron/layers/parallel_decoder.py](src/verl/models/llama/megatron/layers/parallel_decoder.py)

</details>



## Purpose and Scope

This document details the individual layer implementations that serve as building blocks for the Llama models in ReCall's distributed training framework. These components implement tensor parallelism, sequence parallelism, and optimization techniques like Flash Attention for efficient training at scale.

For information about the complete model architectures that use these layers, see [Llama Megatron Models](#5.1). For details about model registration and weight management, see [Model Registry and Weight Management](#5.3). For Hugging Face transformers integration, see [Transformers Integration](#5.4).

## Layer Architecture Overview

The model layers follow a hierarchical structure where decoder layers compose attention and MLP components, with specialized variants supporting remove-padding optimizations.

```mermaid
graph TB
    subgraph "Decoder Layer Components"
        DL1["ParallelLlamaDecoderLayer"]
        DL2["ParallelLlamaDecoderLayerRmPad"]
    end
    
    subgraph "Attention Components"
        ATT1["ParallelLlamaAttention"]
        ATT2["ParallelLlamaAttentionRmPad"]
        QKV["QKVParallelLinear"]
    end
    
    subgraph "Position Embedding Components"
        ROPE1["LlamaRotaryEmbedding"]
        ROPE2["LlamaLinearScalingRotaryEmbedding"] 
        ROPE3["LlamaDynamicNTKScalingRotaryEmbedding"]
        ROPE4["LlamaLlama3ScalingRotaryEmbedding"]
    end
    
    subgraph "Other Layer Components"
        MLP["ParallelLlamaMLP"]
        NORM["ParallelLlamaRMSNorm"]
    end
    
    subgraph "Parallel Linear Layers"
        COL["ColumnParallelLinear"]
        ROW["RowParallelLinear"]
    end
    
    DL1 --> ATT1
    DL1 --> MLP
    DL1 --> NORM
    DL2 --> ATT2
    DL2 --> MLP
    DL2 --> NORM
    
    ATT1 --> QKV
    ATT1 --> ROPE1
    ATT2 --> QKV
    ATT2 --> ROPE1
    
    ROPE1 --> ROPE2
    ROPE1 --> ROPE3
    ROPE1 --> ROPE4
    
    QKV --> COL
    MLP --> COL
    MLP --> ROW
    ATT1 --> ROW
    ATT2 --> ROW
```

**Sources**: [src/verl/models/llama/megatron/layers/__init__.py:15-18](), [src/verl/models/llama/megatron/layers/parallel_decoder.py:35-46](), [src/verl/models/llama/megatron/layers/parallel_attention.py:175-233]()

## Attention Layer Implementation

The attention layers implement multi-head attention with tensor parallelism support and various optimization strategies.

### ParallelLlamaAttention

The standard attention implementation supports distributed training through tensor parallelism and includes comprehensive RoPE position encoding support.

| Component | Description | Tensor Parallel Support |
|-----------|-------------|-------------------------|
| `qkv_proj` | Combined QKV projection using `QKVParallelLinear` | Column parallel |
| `o_proj` | Output projection | Row parallel |
| `rotary_emb` | Position embeddings (RoPE variants) | N/A |

Key features:
- **Head Parallelism**: Distributes attention heads across tensor parallel ranks
- **GQA Support**: Grouped Query Attention with configurable key-value heads
- **Multiple RoPE Types**: Standard, linear scaling, dynamic NTK, and Llama3 scaling

```mermaid
sequenceDiagram
    participant HS as "hidden_states"
    participant QKV as "qkv_proj"
    participant ROPE as "rotary_emb" 
    participant ATTN as "attention_computation"
    participant OPROJ as "o_proj"
    participant OUT as "output"
    
    HS->>QKV: "Forward pass"
    QKV->>QKV: "Split to Q, K, V"
    QKV->>ROPE: "Apply position encoding"
    ROPE->>ATTN: "Compute attention weights"
    ATTN->>ATTN: "Apply causal mask"
    ATTN->>OPROJ: "Project output"
    OPROJ->>OUT: "Return result"
```

**Sources**: [src/verl/models/llama/megatron/layers/parallel_attention.py:175-321]()

### ParallelLlamaAttentionRmPad

The remove-padding variant uses Flash Attention 2 for memory-efficient training with variable sequence lengths.

Key optimizations:
- **Flash Attention 2**: Uses `flash_attn_varlen_func` for efficient attention computation
- **Remove Padding**: Processes packed sequences without padding tokens
- **Sequence Parallel**: Compatible with sequence parallelism optimizations

The forward pass handles variable-length sequences using cumulative sequence lengths (`cu_seqlens`) and maximum sequence length tracking.

**Sources**: [src/verl/models/llama/megatron/layers/parallel_attention.py:378-458]()

## Decoder Layer Implementation

Decoder layers compose attention, MLP, and normalization components following the standard transformer architecture.

### ParallelLlamaDecoderLayer

The standard decoder layer implements the typical transformer block with pre-normalization:

```mermaid
graph LR
    INPUT["hidden_states"] --> NORM1["input_layernorm"]
    NORM1 --> ATTN["self_attn"]
    ATTN --> ADD1["+"]
    INPUT --> ADD1
    ADD1 --> NORM2["post_attention_layernorm"] 
    NORM2 --> MLP["mlp"]
    MLP --> ADD2["+"]
    ADD1 --> ADD2
    ADD2 --> OUTPUT["output"]
```

The layer handles tensor parallel operations through the component layers, with sequence parallel reduce-scatter and all-gather operations performed within the parallel linear layers.

**Sources**: [src/verl/models/llama/megatron/layers/parallel_decoder.py:35-101]()

### ParallelLlamaDecoderLayerRmPad

The remove-padding variant uses `ParallelLlamaAttentionRmPad` and supports additional forward pass parameters for packed sequence processing:

- `sequence_length`: Maximum sequence length in the batch
- `indices`: Unpadding indices for reconstruction
- `cu_seqlens`: Cumulative sequence lengths
- `max_seqlen_in_batch`: Maximum sequence length

**Sources**: [src/verl/models/llama/megatron/layers/parallel_decoder.py:103-151]()

## Rotary Position Embeddings

The implementation provides multiple RoPE variants to support different scaling strategies for extended context lengths.

### RoPE Variant Classes

| Class | Purpose | Key Parameters |
|-------|---------|----------------|
| `LlamaRotaryEmbedding` | Standard RoPE implementation | `dim`, `max_position_embeddings`, `base` |
| `LlamaLinearScalingRotaryEmbedding` | Linear scaling for longer contexts | `scaling_factor` |
| `LlamaDynamicNTKScalingRotaryEmbedding` | Dynamic NTK scaling | `scaling_factor` |
| `LlamaLlama3ScalingRotaryEmbedding` | Llama 3 specific scaling | `high_freq_factor`, `low_freq_factor` |

### Position Encoding Application

The system provides two application methods:

1. **Standard Application**: `apply_rotary_pos_emb()` for regular attention
2. **Remove-Padding Application**: `apply_rotary_pos_emb_rmpad_flash()` using Flash Attention's optimized rotary embedding

**Sources**: [src/verl/models/llama/megatron/layers/parallel_attention.py:35-376]()

## Remove Padding Support

Remove padding optimizations eliminate memory waste from padding tokens during training, particularly beneficial for variable-length sequence batches.

### Key Components

- **Flash Attention Integration**: Uses `flash_attn_varlen_func` for variable-length attention
- **Sequence Packing**: Processes multiple sequences concatenated without padding
- **Index Management**: Maintains unpadding indices for reconstruction

### Memory Layout

```mermaid
graph TB
    subgraph "Standard Padded Sequences"
        SEQ1["Seq1: [tok1, tok2, tok3, PAD, PAD]"]
        SEQ2["Seq2: [tok1, tok2, PAD, PAD, PAD]"]  
        SEQ3["Seq3: [tok1, tok2, tok3, tok4, PAD]"]
    end
    
    subgraph "Remove Padding Layout"
        PACKED["Packed: [tok1, tok2, tok3, tok1, tok2, tok1, tok2, tok3, tok4]"]
        CUSEQ["cu_seqlens: [0, 3, 5, 9]"]
        INDICES["indices: [0,1,2,5,6,7,8,9,10]"]
    end
    
    SEQ1 --> PACKED
    SEQ2 --> PACKED  
    SEQ3 --> PACKED
    SEQ1 --> CUSEQ
    SEQ2 --> CUSEQ
    SEQ3 --> CUSEQ
```

### Sequence Parallel Coordination

When sequence parallelism is enabled, the remove-padding layers coordinate padding restoration across tensor parallel ranks to maintain correct communication patterns.

**Sources**: [src/verl/models/llama/megatron/layers/parallel_attention.py:329-458](), [src/verl/models/llama/megatron/layers/parallel_decoder.py:103-151]()

---

# Page: Model Registry and Weight Management

# Model Registry and Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/registry.py](src/verl/models/registry.py)
- [src/verl/models/weight_loader_registry.py](src/verl/models/weight_loader_registry.py)

</details>



This document covers the model registry system and weight management utilities in the VERL framework. The model registry provides centralized management of supported model architectures and their variants, while the weight management system handles loading and saving of model weights between different checkpoint formats.

For information about the actual model implementations, see [Llama Megatron Models](#5.1). For details about checkpoint management at the training level, see [Checkpoint Management](#4.3).

## Model Registry Architecture

The VERL framework uses a centralized registry system to manage different model architectures and their parallelized variants. The `ModelRegistry` class provides static methods to dynamically load model classes based on architecture names and usage patterns.

```mermaid
graph TB
    subgraph "Model Registry System"
        MR["ModelRegistry"]
        MD["_MODELS Dictionary"]
        LMC["load_model_cls()"]
        GSA["get_supported_archs()"]
    end
    
    subgraph "Supported Architectures"
        LLAMA["LlamaForCausalLM"]
        QWEN["Qwen2ForCausalLM"] 
        MISTRAL["MistralForCausalLM"]
    end
    
    subgraph "Model Variants"
        subgraph "Pipeline Parallel"
            PP1["ParallelLlamaForCausalLMRmPadPP"]
            PP2["ParallelQwen2ForCausalLMRmPadPP"]
            PP3["ParallelMistralForCausalLMRmPadPP"]
        end
        
        subgraph "Value Models"
            VM1["ParallelLlamaForValueRmPadPP"]
            VM2["ParallelQwen2ForValueRmPadPP"]
            VM3["ParallelMistralForValueRmPadPP"]
        end
        
        subgraph "Standard Models"
            SM1["ParallelLlamaForCausalLMRmPad"]
            SM2["ParallelQwen2ForCausalLMRmPad"]
            SM3["ParallelMistralForCausalLMRmPad"]
        end
    end
    
    MD --> MR
    LMC --> MR
    GSA --> MR
    
    MR --> LLAMA
    MR --> QWEN
    MR --> MISTRAL
    
    LLAMA --> PP1
    LLAMA --> VM1
    LLAMA --> SM1
    
    QWEN --> PP2
    QWEN --> VM2
    QWEN --> SM2
    
    MISTRAL --> PP3
    MISTRAL --> VM3
    MISTRAL --> SM3
```

The registry maps each architecture to a tuple containing the module name and three class variants. The `load_model_cls()` method selects the appropriate variant based on whether the model is intended for value estimation (critic/reward model) or standard use (actor/reference).

**Sources:** [src/verl/models/registry.py:1-54]()

## Model Class Loading Process

The model loading process involves dynamic module importation and class retrieval based on architecture specifications.

```mermaid
sequenceDiagram
    participant Client as "Training/Inference Code"
    participant MR as "ModelRegistry"
    participant MD as "_MODELS Dictionary"
    participant IM as "importlib"
    participant Module as "Model Module"
    
    Client->>MR: "load_model_cls('LlamaForCausalLM', value=False)"
    MR->>MD: "Lookup architecture"
    MD-->>MR: "('llama', (PP_cls, Value_cls, Standard_cls))"
    MR->>MR: "Select class based on value parameter"
    MR->>IM: "import_module('verl.models.llama.megatron.modeling_llama_megatron')"
    IM-->>MR: "Module reference"
    MR->>Module: "getattr(module, 'ParallelLlamaForCausalLMRmPadPP')"
    Module-->>MR: "Model class"
    MR-->>Client: "Model class ready for instantiation"
```

The loading process follows this pattern:
1. Architecture lookup in the `_MODELS` dictionary
2. Class variant selection based on the `value` parameter
3. Dynamic module import using the pattern `verl.models.{module_name}.megatron.modeling_{module_name}_megatron`
4. Class retrieval using `getattr()`

**Sources:** [src/verl/models/registry.py:36-49]()

## Weight Loading System

The weight loading system provides architecture-specific loaders for converting standard model checkpoints to Megatron format. The system uses a registry pattern to map architectures to their corresponding loader functions.

| Architecture | Loader Function | Module |
|--------------|----------------|---------|
| `LlamaForCausalLM` | `load_state_dict_to_megatron_gptmodel` | `verl.models.mcore.loader` |
| `Qwen2ForCausalLM` | `load_state_dict_to_megatron_gptmodel` | `verl.models.mcore.loader` |

```mermaid
graph LR
    subgraph "Weight Loading Registry"
        GWL["get_weight_loader()"]
        LREG["_MODEL_WEIGHT_MEGATRON_LOADER_REGISTRY"]
    end
    
    subgraph "Loader Functions"
        MCORE["load_state_dict_to_megatron_gptmodel"]
        LLAMA_SPECIFIC["load_state_dict_to_megatron_llama"] 
        QWEN_SPECIFIC["load_state_dict_to_megatron_qwen2"]
    end
    
    subgraph "Input"
        ARCH["Architecture String"]
    end
    
    subgraph "Output" 
        LOADER["Loader Function"]
    end
    
    ARCH --> GWL
    GWL --> LREG
    LREG --> MCORE
    LREG --> LLAMA_SPECIFIC
    LREG --> QWEN_SPECIFIC
    MCORE --> LOADER
    LLAMA_SPECIFIC --> LOADER
    QWEN_SPECIFIC --> LOADER
```

The `get_weight_loader()` function dynamically imports the required loader modules and returns the appropriate loader function based on the model architecture. Most architectures currently use the generic `load_state_dict_to_megatron_gptmodel` function from the mcore module.

**Sources:** [src/verl/models/weight_loader_registry.py:16-28]()

## Weight Saving System

The weight saving system provides the inverse functionality, converting Megatron format checkpoints back to standard format for compatibility and deployment.

| Architecture | Saver Function | Module |
|--------------|----------------|---------|
| `LlamaForCausalLM` | `merge_megatron_ckpt_gptmodel` | `verl.models.mcore.saver` |
| `Qwen2ForCausalLM` | `merge_megatron_ckpt_gptmodel` | `verl.models.mcore.saver` |

```mermaid
graph LR
    subgraph "Weight Saving Registry"
        GWS["get_weight_saver()"]
        SREG["_MODEL_WEIGHT_MEGATRON_SAVER_REGISTRY"]
    end
    
    subgraph "Saver Functions"
        MCORE_SAVER["merge_megatron_ckpt_gptmodel"]
        LLAMA_SAVER["merge_megatron_ckpt_llama"]
        QWEN_SAVER["merge_megatron_ckpt_qwen2"]
    end
    
    subgraph "Input"
        ARCH_SAVE["Architecture String"]
    end
    
    subgraph "Output"
        SAVER["Saver Function"]
    end
    
    ARCH_SAVE --> GWS
    GWS --> SREG
    SREG --> MCORE_SAVER
    SREG --> LLAMA_SAVER
    SREG --> QWEN_SAVER
    MCORE_SAVER --> SAVER
    LLAMA_SAVER --> SAVER
    QWEN_SAVER --> SAVER
```

The `get_weight_saver()` function follows the same pattern as the loader, providing architecture-specific checkpoint merging functionality. The saver functions handle the conversion from distributed Megatron checkpoints back to unified checkpoint format.

**Sources:** [src/verl/models/weight_loader_registry.py:31-42]()

## Registry Integration

The model registry and weight management systems work together to provide a complete model lifecycle management solution. The registry handles model class instantiation while the weight management handles checkpoint format conversion.

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `ModelRegistry` | Model class management | `load_model_cls()`, `get_supported_archs()` |
| Weight Loader Registry | Checkpoint loading | `get_weight_loader()` |
| Weight Saver Registry | Checkpoint saving | `get_weight_saver()` |

The system supports three model variants for each architecture:
- **Pipeline Parallel** (PP): Models with pipeline parallelism support
- **Value Models**: Models configured for critic/reward model usage in RL training
- **Standard Models**: Basic parallelized models without pipeline parallelism

This architecture enables flexible model deployment across different training configurations while maintaining consistent checkpoint management capabilities.

**Sources:** [src/verl/models/registry.py:22-29](), [src/verl/models/weight_loader_registry.py:20-23](), [src/verl/models/weight_loader_registry.py:35-38]()

---

# Page: Transformers Integration

# Transformers Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/models/transformers/llama.py](src/verl/models/transformers/llama.py)
- [src/verl/models/transformers/monkey_patch.py](src/verl/models/transformers/monkey_patch.py)
- [src/verl/models/transformers/qwen2.py](src/verl/models/transformers/qwen2.py)

</details>



## Purpose and Scope

This document covers the integration layer between the ReCall system and the Hugging Face Transformers library, specifically focusing on the monkey-patching mechanism that enables Ulysses sequence parallelism for transformer models. The integration provides custom attention implementations that replace standard transformers attention mechanisms to support distributed sequence processing.

For information about the underlying Ulysses sequence parallelism utilities, see [Model Parallelization](#4.2). For details about the distributed training framework, see [VERL Overview](#4.1).

## Architecture Overview

The transformers integration follows a monkey-patching approach to seamlessly replace attention mechanisms in pre-trained Hugging Face models with Ulysses-enabled implementations:

```mermaid
graph TB
    subgraph "Hugging Face Transformers"
        HF_Model["PreTrainedModel"]
        HF_Attention["_flash_attention_forward"]
        HF_LLaMA["LlamaFlashAttention2"]
        HF_Qwen["Qwen2FlashAttention2"]
    end
    
    subgraph "ReCall Transformers Integration"
        MonkeyPatch["apply_monkey_patch()"]
        UlyssesAttention["_ulysses_flash_attention_forward"]
        LlamaForward["llama_flash_attn_forward"]
        QwenForward["qwen2_flash_attn_forward"]
    end
    
    subgraph "Ulysses Utilities"
        GatherScatter["gather_seq_scatter_heads()"]
        ScatterGather["gather_heads_scatter_seq()"]
        SPGroup["get_ulysses_sequence_parallel_world_size()"]
    end
    
    HF_Model --> MonkeyPatch
    MonkeyPatch --> HF_Attention
    HF_Attention -.->|replaces| UlyssesAttention
    
    MonkeyPatch --> HF_LLaMA
    HF_LLaMA -.->|replaces| LlamaForward
    
    MonkeyPatch --> HF_Qwen
    HF_Qwen -.->|replaces| QwenForward
    
    UlyssesAttention --> GatherScatter
    UlyssesAttention --> ScatterGather
    LlamaForward --> GatherScatter
    LlamaForward --> ScatterGather
    QwenForward --> GatherScatter
    QwenForward --> ScatterGather
    
    UlyssesAttention --> SPGroup
    LlamaForward --> SPGroup
    QwenForward --> SPGroup
```

**Sources**: [src/verl/models/transformers/monkey_patch.py:110-141](), [src/verl/models/transformers/llama.py:32-154](), [src/verl/models/transformers/qwen2.py:29-145]()

## Monkey Patching Mechanism

The core integration mechanism uses dynamic monkey patching to replace attention functions at runtime based on the model type and transformers version:

### Main Patching Function

The `apply_monkey_patch` function serves as the entry point for all transformers modifications:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `PreTrainedModel` | The Hugging Face model to patch |
| `ulysses_sp_size` | `int` | Sequence parallelism world size |

The function performs validation checks to ensure compatibility with the sequence parallelism configuration:

```mermaid
graph TD
    Start["apply_monkey_patch(model, ulysses_sp_size)"]
    CheckHeads["Validate num_attention_heads % ulysses_sp_size == 0"]
    CheckKVHeads["Validate KV heads divisibility"]
    CheckModelType{"model.config.model_type"}
    
    PatchVLM["Patch Qwen2VL models"]
    CheckTransformers{"hasattr(module, '_flash_attention_forward')"}
    PatchOld["Patch transformers <= 4.47.1"]
    PatchNew["Patch transformers >= 4.48.0"]
    
    Start --> CheckHeads
    CheckHeads --> CheckKVHeads
    CheckKVHeads --> CheckModelType
    
    CheckModelType -->|"qwen2_vl/qwen2_5_vl"| PatchVLM
    CheckModelType -->|"other"| CheckTransformers
    
    CheckTransformers -->|"true"| PatchOld
    CheckTransformers -->|"false"| PatchNew
```

**Sources**: [src/verl/models/transformers/monkey_patch.py:110-141]()

### Version Compatibility Handling

The system handles different transformers versions through conditional patching:

- **Transformers ≤ 4.47.1**: Patches `module._flash_attention_forward` directly
- **Transformers ≥ 4.48.0**: Patches `flash_attention._flash_attention_forward` from transformers.integrations
- **Special VLM Models**: Uses dedicated forward functions for Qwen2VL models

**Sources**: [src/verl/models/transformers/monkey_patch.py:132-141](), [src/verl/models/transformers/monkey_patch.py:148-157]()

## Ulysses Flash Attention Implementation

The core Ulysses implementation replaces the standard flash attention with sequence parallelism-aware processing:

### Key Components

The `_ulysses_flash_attention_forward` function implements the all-to-all communication pattern:

| Stage | Operation | Purpose |
|-------|-----------|---------|
| Pre-processing | `gather_seq_scatter_heads` | Convert from sequence-parallel to head-parallel layout |
| Attention | `_flash_attention_forward` | Standard flash attention computation |
| Post-processing | `gather_heads_scatter_seq` | Convert back to sequence-parallel layout |

### KV Head Repetition Strategy

For models with grouped-query attention (GQA), the system implements intelligent KV head repetition:

```mermaid
graph LR
    Input["KV States (bsz, seq_len/n, nheads_k, head_dim)"]
    Repeat["repeat_kv(repeats = max(sp_size // nheads_k, 1))"]
    GatherScatter["gather_seq_scatter_heads()"]
    Attention["_flash_attention_forward()"]
    ScatterGather["gather_heads_scatter_seq()"]
    Output["Output (bsz, seq_len/n, nheads, head_dim)"]
    
    Input --> Repeat
    Repeat --> GatherScatter
    GatherScatter --> Attention
    Attention --> ScatterGather
    ScatterGather --> Output
```

**Sources**: [src/verl/models/transformers/monkey_patch.py:44-107](), [src/verl/models/transformers/monkey_patch.py:32-41]()

## Model-Specific Implementations

### Llama Model Integration

The Llama integration provides two forward functions for different transformers versions:

#### Legacy Implementation (4.45.0 - 4.47.1)

The `llama_flash_attn_forward` function handles:
- RoPE position embeddings with backward compatibility warnings
- All-to-all communication for sequence parallelism
- Flash attention execution with proper tensor layouts

**Sources**: [src/verl/models/transformers/llama.py:32-154]()

#### Modern Implementation (4.48.0+)

The `llama_attn_forward` function provides:
- Cleaner position embeddings interface
- Support for multiple attention implementations (eager, SDPA, flash)
- Dynamic attention interface selection

**Sources**: [src/verl/models/transformers/llama.py:157-226]()

### Qwen2 Model Integration

The Qwen2 integration mirrors the Llama approach but includes additional features:

#### Sliding Window Attention

```mermaid
graph TD
    CheckSliding{"config.use_sliding_window && layer_idx >= max_window_layers"}
    SetWindow["sliding_window = config.sliding_window"]
    NoWindow["sliding_window = None"]
    FlashAttention["_flash_attention_forward(..., sliding_window=sliding_window)"]
    
    CheckSliding -->|"true"| SetWindow
    CheckSliding -->|"false"| NoWindow
    SetWindow --> FlashAttention
    NoWindow --> FlashAttention
```

**Sources**: [src/verl/models/transformers/qwen2.py:115-120](), [src/verl/models/transformers/qwen2.py:191-194]()

#### Version-Specific Implementations

| Function | Transformers Version | Key Features |
|----------|---------------------|--------------|
| `qwen2_flash_attn_forward` | 4.45.0 - 4.47.1 | Legacy position embeddings, sliding window |
| `qwen2_attn_forward` | 4.48.0+ | Modern interface, attention function selection |

**Sources**: [src/verl/models/transformers/qwen2.py:29-145](), [src/verl/models/transformers/qwen2.py:148-226]()

## Integration Flow

The complete integration process follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MP as "apply_monkey_patch()"
    participant Model as "HF Model"
    participant Ulysses as "Ulysses Attention"
    participant Comm as "All-to-All Comm"
    
    App->>MP: apply_monkey_patch(model, sp_size)
    MP->>Model: Validate head configuration
    MP->>Model: Replace attention functions
    
    Note over Model: Training/Inference begins
    
    Model->>Ulysses: Forward pass with hidden_states
    Ulysses->>Comm: gather_seq_scatter_heads()
    Comm-->>Ulysses: Redistributed tensors
    Ulysses->>Ulysses: _flash_attention_forward()
    Ulysses->>Comm: gather_heads_scatter_seq()
    Comm-->>Ulysses: Final output
    Ulysses-->>Model: Attention output
```

**Sources**: [src/verl/models/transformers/monkey_patch.py:110-141](), [src/verl/models/transformers/monkey_patch.py:44-107]()

## Configuration Requirements

The integration requires specific configuration alignment:

| Requirement | Validation | Error Condition |
|-------------|------------|-----------------|
| Attention heads divisibility | `num_attention_heads % ulysses_sp_size == 0` | AssertionError |
| KV heads compatibility | `num_key_value_heads % ulysses_sp_size == 0 OR ulysses_sp_size % num_key_value_heads == 0` | AssertionError |
| Position IDs presence | `position_ids is not None` when `ulysses_sp_size > 1` | AssertionError |

**Sources**: [src/verl/models/transformers/monkey_patch.py:114-120](), [src/verl/models/transformers/monkey_patch.py:68]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/evaluation/llm_judge.py](scripts/evaluation/llm_judge.py)
- [scripts/evaluation/utils.py](scripts/evaluation/utils.py)

</details>



The evaluation system provides automated assessment capabilities for ReCall's tool-augmented language model outputs. It implements an LLM-based judging framework that evaluates the correctness of generated answers through parallel execution and integrates with the FlashRAG benchmarking infrastructure.

For information about the specific evaluation pipeline implementations, see [Evaluation Pipelines](#6.2). For details about the training framework that produces the models being evaluated, see [Training Framework](#4).

## System Overview

The evaluation system operates as a post-processing layer that takes model predictions and assesses their correctness against ground truth answers. The core architecture centers around an LLM judge that uses external language models to evaluate semantic correctness rather than exact string matching.

```mermaid
graph TB
    subgraph "Input Data"
        ID1[intermediate_data.json]
        ID2["question"]
        ID3["golden_answers"]  
        ID4["output.pred"]
    end
    
    subgraph "LLM Judge System"
        LJS1[llm_judge.py]
        LJS2[llm_judge_prompt]
        LJS3[OpenAI.chat.completions.create]
        LJS4[run_judge]
    end
    
    subgraph "Parallel Execution"
        PE1[utils.execute]
        PE2[ThreadPoolExecutor]
        PE3[retry]
        PE4[max_workers]
    end
    
    subgraph "Output Generation"
        OG1[llm_judge.jsonl]
        OG2[llm_judge_metric.txt]
        OG3[cal_llm_judge_metric]
    end
    
    ID1 --> LJS1
    ID2 --> LJS2
    ID3 --> LJS2
    ID4 --> LJS2
    
    LJS1 --> LJS4
    LJS2 --> LJS3
    LJS3 --> LJS4
    
    LJS4 --> PE1
    PE1 --> PE2
    PE1 --> PE3
    PE2 --> PE4
    
    PE1 --> OG1
    OG1 --> OG3
    OG3 --> OG2
```

**Sources:** [scripts/evaluation/llm_judge.py:1-142](), [scripts/evaluation/utils.py:1-54]()

## LLM Judge Implementation

The LLM judge system uses external language models to evaluate answer correctness through structured prompting. The implementation in `llm_judge.py` provides a robust framework for semantic evaluation that goes beyond exact string matching.

### Judge Prompt Structure

The evaluation uses a carefully crafted prompt template that instructs the judge model to assess semantic equivalence between predicted and ground truth answers:

```mermaid
graph LR
    subgraph "Prompt Components"
        PC1["llm_judge_prompt"]
        PC2["question"]
        PC3["gt_answer"]
        PC4["pred_answer"]
    end
    
    subgraph "Evaluation Criteria"
        EC1["Semantic Equivalence"]
        EC2["Multiple Ground Truth Support"]
        EC3["Rationale Generation"]
    end
    
    subgraph "Output Format"
        OF1["JSON Response"]
        OF2["rationale"]
        OF3["judgement"]
    end
    
    PC1 --> EC1
    PC2 --> PC1
    PC3 --> PC1
    PC4 --> PC1
    
    EC1 --> OF1
    EC2 --> OF1
    EC3 --> OF2
    
    OF1 --> OF2
    OF1 --> OF3
```

The prompt template at [scripts/evaluation/llm_judge.py:12-32]() defines specific criteria for evaluation:
- Semantic equivalence rather than exact matching
- Support for multiple ground truth answers
- Requirement for rationale explanation
- Structured JSON output format

### Judge Execution Pipeline

The `run_judge` function implements the core evaluation logic with robust error handling and retry mechanisms:

| Component | Function | Purpose |
|-----------|----------|---------|
| `run_judge` | [scripts/evaluation/llm_judge.py:64-90]() | Main evaluation function with prompt formatting |
| `@retry` decorator | [scripts/evaluation/utils.py:28-42]() | Fault tolerance with configurable retry logic |
| `client.chat.completions.create` | [scripts/evaluation/llm_judge.py:71-79]() | OpenAI API integration for judge model |
| Response validation | [scripts/evaluation/llm_judge.py:81-87]() | JSON parsing and structure validation |

**Sources:** [scripts/evaluation/llm_judge.py:53-95]()

## Parallel Execution Framework

The evaluation system implements efficient parallel processing to handle large-scale evaluation tasks. The `execute` function in `utils.py` provides a thread-based parallelization framework with progress tracking and error handling.

```mermaid
graph TB
    subgraph "Execution Control"
        EC1[execute]
        EC2[input_list_or_num_samples]
        EC3[max_workers]
        EC4[output_path]
    end
    
    subgraph "Thread Management"
        TM1[ThreadPoolExecutor]
        TM2[executor.submit]
        TM3[as_completed]
        TM4[tqdm]
    end
    
    subgraph "Error Handling"
        EH1[try_except]
        EH2[logger.info]
        EH3[continue]
    end
    
    subgraph "Output Processing"
        OP1[future.result]
        OP2[json.dumps]
        OP3[out.write]
        OP4[out.flush]
    end
    
    EC1 --> TM1
    EC2 --> TM2
    EC3 --> TM1
    EC4 --> OP3
    
    TM1 --> TM2
    TM2 --> TM3
    TM3 --> TM4
    
    TM3 --> EH1
    EH1 --> EH2
    EH2 --> EH3
    
    TM3 --> OP1
    OP1 --> OP2
    OP2 --> OP3
    OP3 --> OP4
```

The parallel execution framework supports both list-based and count-based task distribution, as implemented in [scripts/evaluation/utils.py:10-26](). Key features include:

- **Thread Pool Management**: Configurable worker threads via `max_workers` parameter
- **Progress Tracking**: Integration with `tqdm` for real-time progress monitoring  
- **Fault Tolerance**: Exception handling that logs errors but continues processing
- **Streaming Output**: Results written immediately with buffer flushing for real-time monitoring

**Sources:** [scripts/evaluation/utils.py:10-26]()

## Data Flow and Output Formats

The evaluation system processes structured data through a well-defined pipeline that transforms model predictions into evaluation metrics.

### Input Data Structure

The system expects input data in the format produced by FlashRAG evaluation runs:

| Field | Source | Purpose |
|-------|--------|---------|
| `question` | Dataset query | Question to be answered |
| `golden_answers` | Ground truth labels | List of acceptable answers |
| `output.pred` | Model prediction | Generated answer to evaluate |

### Output Data Structure

The evaluation produces two primary outputs:

**Detailed Results** (`llm_judge.jsonl`):
- Original input data plus `llm_judge` field containing rationale and judgement
- Line-by-line JSON format for streaming processing
- Preserves all input context for analysis

**Aggregate Metrics** (`llm_judge_metric.txt`):
- Calculated by `cal_llm_judge_metric` function at [scripts/evaluation/llm_judge.py:39-51]()
- Simple accuracy score: `num_correct / num_total`
- Human-readable text format for monitoring

```mermaid
graph LR
    subgraph "Input Processing"
        IP1[read_lines]
        IP2[intermediate_data.json]
        IP3[json.load]
    end
    
    subgraph "Evaluation Processing"  
        EP1[run_judge]
        EP2[execute]
        EP3[ThreadPoolExecutor]
    end
    
    subgraph "Output Generation"
        OG1[llm_judge.jsonl]
        OG2[cal_llm_judge_metric]
        OG3[llm_judge_metric.txt]
    end
    
    IP2 --> IP1
    IP1 --> IP3
    IP3 --> EP1
    
    EP1 --> EP2
    EP2 --> EP3
    EP3 --> OG1
    
    OG1 --> OG2
    OG2 --> OG3
```

**Sources:** [scripts/evaluation/llm_judge.py:34-37](), [scripts/evaluation/llm_judge.py:39-51](), [scripts/evaluation/llm_judge.py:134-136]()

## Configuration and Deployment

The evaluation system provides flexible configuration through command-line arguments that support different deployment scenarios:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--model_name` | `gpt-4o-mini` | Judge model specification |
| `--base_url` | `base-url-of-judge-llm` | API endpoint configuration |
| `--api_key` | `api-key-of-judge-llm` | Authentication credential |
| `--max_workers` | `10` | Parallelization control |
| `--log_path` | `llm_judge.log` | Logging configuration |

The system integrates with external LLM providers through the OpenAI API interface, enabling the use of various judge models including GPT-4, Claude, or locally hosted models that implement OpenAI-compatible APIs.

**Sources:** [scripts/evaluation/llm_judge.py:96-142]()

---

# Page: LLM Judge

# LLM Judge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/evaluation/llm_judge.py](scripts/evaluation/llm_judge.py)
- [scripts/evaluation/utils.py](scripts/evaluation/utils.py)

</details>



## Purpose and Scope

The LLM Judge system provides automated evaluation of question-answering model outputs using large language models as evaluators. It takes model predictions and compares them against ground truth answers, providing structured judgements about correctness. This system is integrated into the broader ReCall evaluation framework to assess the quality of tool-augmented reasoning capabilities.

For information about the complete evaluation pipeline integration, see [Evaluation Pipelines](#6.2).

## System Overview

The LLM Judge operates as a post-processing evaluation system that consumes FlashRAG evaluation outputs and produces structured correctness assessments. It uses external LLM APIs (OpenAI-compatible) to perform semantic evaluation of predicted answers against ground truth answers, rather than relying on exact string matching.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Judge Prompt | Standardized evaluation criteria | `llm_judge_prompt` template |
| Parallel Executor | Concurrent evaluation processing | `execute()` function with ThreadPoolExecutor |
| Retry Logic | Robust API call handling | `@retry` decorator |
| Metric Calculator | Final score computation | `cal_llm_judge_metric()` function |

Sources: [scripts/evaluation/llm_judge.py:1-142](), [scripts/evaluation/utils.py:1-54]()

## LLM Judge Workflow

```mermaid
graph TB
    Input["FlashRAG Output<br/>intermediate_data.json"] --> Reader["read_lines()"]
    Reader --> Lines["Question/Answer Pairs"]
    
    Lines --> Executor["ThreadPoolExecutor<br/>max_workers threads"]
    
    subgraph "Per Item Processing"
        Judge["run_judge()"] --> Prompt["Format llm_judge_prompt"]
        Prompt --> API["OpenAI API Call<br/>client.chat.completions.create()"]
        API --> Parse["JSON Response Parsing"]
        Parse --> Validate["Assert judgement & rationale"]
    end
    
    Executor --> Judge
    Judge --> Retry["@retry decorator<br/>max=5 attempts"]
    Retry --> API
    
    Validate --> Output["llm_judge.jsonl<br/>Structured Results"]
    Output --> Metrics["cal_llm_judge_metric()<br/>Correctness Score"]
    Metrics --> Final["llm_judge_metric.txt"]
    
    Error["API/Parse Errors"] --> Logger["Logging System"]
    Retry -.-> Error
```

**LLM Judge Processing Flow**

Sources: [scripts/evaluation/llm_judge.py:53-94](), [scripts/evaluation/utils.py:10-26]()

## Evaluation Architecture

```mermaid
graph LR
    subgraph "Input Layer"
        FlashRAG["FlashRAG Evaluation<br/>intermediate_data.json"]
        Question["question field"]
        GoldenAnswers["golden_answers field"]
        PredAnswer["output.pred field"]
    end
    
    subgraph "Judge Processing"
        PromptTemplate["llm_judge_prompt template"]
        OpenAIClient["OpenAI API Client<br/>base_url + api_key"]
        RetryLogic["@retry(max=5, sleep=1)"]
        JSONParsing["json.loads() + validation"]
    end
    
    subgraph "Output Layer"
        JudgeOutput["llm_judge.jsonl<br/>{rationale, judgement}"]
        MetricFile["llm_judge_metric.txt<br/>final score"]
        LogFile["llm_judge.log<br/>error tracking"]
    end
    
    FlashRAG --> Question
    FlashRAG --> GoldenAnswers
    FlashRAG --> PredAnswer
    
    Question --> PromptTemplate
    GoldenAnswers --> PromptTemplate
    PredAnswer --> PromptTemplate
    
    PromptTemplate --> OpenAIClient
    OpenAIClient --> RetryLogic
    RetryLogic --> JSONParsing
    
    JSONParsing --> JudgeOutput
    JudgeOutput --> MetricFile
    RetryLogic --> LogFile
```

**LLM Judge System Architecture**

Sources: [scripts/evaluation/llm_judge.py:34-94](), [scripts/evaluation/llm_judge.py:96-142]()

## Prompt Engineering and Evaluation Criteria

The LLM Judge uses a carefully designed prompt that establishes clear evaluation criteria for semantic correctness assessment.

### Evaluation Prompt Structure

The `llm_judge_prompt` template defines structured evaluation criteria:

1. **Semantic Equivalence**: Answers don't need exact string matching but must be semantically equivalent
2. **Multiple Ground Truth Support**: Any answer in the ground truth list can be considered correct
3. **Structured Output**: Requires both rationale and binary judgement in JSON format

### Prompt Template

```
question: {question}
ground truth answers: {gt_answer}
pred_answer: {pred_answer}

The output should in the following json format:
{
    "rationale": "your rationale for the judgement, as a text",
    "judgement": "your judgement result, can only be 'correct' or 'incorrect'"
}
```

Sources: [scripts/evaluation/llm_judge.py:12-32]()

## Parallel Execution and Error Handling

### Concurrent Processing

The system uses `ThreadPoolExecutor` for parallel evaluation processing:

```mermaid
graph TB
    InputList["List of QA Pairs"] --> ThreadPool["ThreadPoolExecutor<br/>max_workers threads"]
    
    subgraph "Worker Threads"
        T1["Thread 1<br/>run_judge()"]
        T2["Thread 2<br/>run_judge()"]
        T3["Thread N<br/>run_judge()"]
    end
    
    ThreadPool --> T1
    ThreadPool --> T2
    ThreadPool --> T3
    
    T1 --> Results["as_completed()<br/>future.result()"]
    T2 --> Results
    T3 --> Results
    
    Results --> OutputFile["llm_judge.jsonl<br/>Append Mode"]
    
    Exception["Exception Handling"] --> Logger["logger.info()"]
    Results -.-> Exception
```

**Parallel Execution Architecture**

### Retry Logic

The `@retry` decorator provides robust error handling for API calls:

- **Maximum Attempts**: 5 retries by default
- **Sleep Interval**: 1 second between retries
- **Exception Propagation**: Raises final exception after max attempts
- **Logging**: Records retry attempts for debugging

Sources: [scripts/evaluation/utils.py:10-42](), [scripts/evaluation/llm_judge.py:63-90]()

## Output Format and Metrics

### Structured Output

Each evaluation produces a JSON record with the original data plus LLM judge results:

```json
{
  "question": "original question",
  "golden_answers": ["ground truth answers"],
  "output": {"pred": "model prediction"},
  "llm_judge": {
    "rationale": "explanation of judgement",
    "judgement": "correct" | "incorrect"
  }
}
```

### Metric Calculation

The `cal_llm_judge_metric()` function computes the final accuracy score:

- **Input**: `llm_judge.jsonl` file with all judgements
- **Calculation**: `num_correct / num_total`
- **Output**: `llm_judge_metric.txt` with final score

Sources: [scripts/evaluation/llm_judge.py:39-51](), [scripts/evaluation/llm_judge.py:89-94]()

## Configuration and Usage

### Command Line Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `--input_dir` | Required | FlashRAG evaluation output directory |
| `--model_name` | `gpt-4o-mini` | Judge LLM model identifier |
| `--base_url` | `base-url-of-judge-llm` | OpenAI-compatible API endpoint |
| `--api_key` | `api-key-of-judge-llm` | API authentication key |
| `--max_workers` | `10` | Parallel execution thread count |
| `--log_path` | `llm_judge.log` | Error logging file path |

### File Dependencies

- **Input**: `{input_dir}/intermediate_data.json` (FlashRAG output)
- **Output**: `{input_dir}/llm_judge.jsonl` (detailed judgements)
- **Metrics**: `{input_dir}/llm_judge_metric.txt` (final score)
- **Logs**: Configurable log file for error tracking

Sources: [scripts/evaluation/llm_judge.py:96-142]()

---

# Page: Evaluation Pipelines

# Evaluation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/evaluation/llm_judge.py](scripts/evaluation/llm_judge.py)
- [scripts/evaluation/utils.py](scripts/evaluation/utils.py)
- [src/flashrag/pipeline/active_pipeline.py](src/flashrag/pipeline/active_pipeline.py)

</details>



The evaluation pipeline system provides comprehensive benchmarking and assessment capabilities for tool-augmented language models in ReCall. This system encompasses multiple reasoning pipeline implementations, automated LLM-based evaluation, and integration with the FlashRAG evaluation framework for multi-hop question answering tasks.

For information about the LLM judge component specifically, see [LLM Judge](#6.1). For broader system architecture context, see [System Architecture](#2).

## LLM Judge Integration

The evaluation system integrates with the LLM judge component to provide automated correctness assessment. The `llm_judge.py` script processes evaluation outputs and generates judgments using external language models.

**LLM Judge Evaluation Flow**

```mermaid
sequenceDiagram
    participant E as "Evaluation Script"
    participant LJ as "llm_judge.py"
    participant API as "OpenAI API"
    participant F as "intermediate_data.json"
    participant O as "llm_judge.jsonl"
    
    E->>F: "Write evaluation results"
    LJ->>F: "Read evaluation data"
    LJ->>API: "Send judgment prompts"
    API-->>LJ: "Return judgments"
    LJ->>O: "Write judgment results"
    LJ->>LJ: "Calculate accuracy metrics"
```

The LLM judge system reads intermediate evaluation data from FlashRAG pipeline outputs and generates structured judgments comparing predicted answers against ground truth answers. The judgment process uses a standardized prompt template that evaluates semantic equivalence rather than exact string matching.

Sources: [scripts/evaluation/llm_judge.py:34-94]()

## Evaluation Utilities

The evaluation system provides robust infrastructure for parallel execution and error handling through the `utils.py` module.

**Core Utility Functions**

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `execute` | Parallel execution with ThreadPoolExecutor | `max_workers`, `input_list_or_num_samples` |
| `retry` | Retry decorator with exponential backoff | `max` attempts, `sleep` interval |
| `init_logger` | Structured logging configuration | `log_path`, `log_name` |

The `execute` function supports both list-based and count-based parallel execution patterns, automatically handling result aggregation and error logging. Results are written in JSONL format with automatic flushing for real-time monitoring.

Sources: [scripts/evaluation/utils.py:10-54]()

## Pipeline Implementations

The evaluation system supports multiple reasoning pipeline implementations, each implementing different approaches to multi-hop question answering and tool usage.

**Pipeline Architecture Overview**

```mermaid
graph TB
    subgraph "Pipeline Implementations"
        BP["BasicPipeline<br/>(flashrag.pipeline)"]
        RCP["ReCallPipeline"]
        IP["IterativePipeline"] 
        SRP["SelfRAGPipeline"]
        FP["FLAREPipeline"]
        SAP["SelfAskPipeline"]
        ICP["IRCOTPipeline"]
        RQP["RQRAGPipeline"]
    end
    
    subgraph "Tool Integration"
        RC["ReCall<br/>(re_call)"]
        WS["wikipedia_search"]
        SE["Sandbox Executor"]
    end
    
    subgraph "Model Services"
        G["Generator<br/>(get_generator)"]
        R["Retriever<br/>(get_retriever)"]
        T["ThreadPoolExecutor"]
    end
    
    BP --> RCP
    BP --> IP
    BP --> SRP
    BP --> FP
    BP --> SAP
    BP --> ICP
    BP --> RQP
    
    RCP --> RC
    RCP --> WS
    RCP --> SE
    
    IP --> G
    IP --> R
    IP --> T
    
    SRP --> G
    SRP --> R
    
    FP --> G
    FP --> R
    
    SAP --> G
    SAP --> R
    
    ICP --> G
    ICP --> R
    ICP --> T
    
    RQP --> G
    RQP --> R
```

Sources: [src/flashrag/pipeline/active_pipeline.py:60-1384]()

### ReCall Pipeline

The `ReCallPipeline` class implements tool-augmented reasoning using the ReCall system with Wikipedia search capabilities.

**ReCall Pipeline Components**

```mermaid
graph LR
    Q["Question Input"] --> RC["ReCall.run()"]
    RC --> WE["wikipedia_search_env"]
    RC --> WS["wikipedia_search_schemas"]
    RC --> SE["Sandbox Executor"]
    SE --> ER["Execution Results"]
    ER --> LAR["extract_last_assistant_response()"]
    LAR --> RB["remove_boxed()"]
    RB --> P["Final Prediction"]
```

The pipeline configures Wikipedia search tools dynamically by replacing URL placeholders in the environment code and uses the ReCall wrapper to orchestrate tool execution. Response extraction handles both boxed mathematical answers and general text responses.

Key implementation details:
- Uses `re_call_template_sys` prompt template from VERL
- Executes with 30 parallel workers via `ThreadPoolExecutor`
- Extracts final answers using `last_boxed_only_string` for mathematical content

Sources: [src/flashrag/pipeline/active_pipeline.py:60-116]()

### Multi-Step Reasoning Pipelines

Several pipeline implementations support iterative or multi-step reasoning approaches:

**IterativePipeline**: Performs multiple rounds of retrieval and generation, using previous generation results to inform subsequent queries. Supports configurable iteration counts and batch processing.

**SelfRAGPipeline**: Implements self-reflective retrieval with special control tokens for relevance, grounding, and utility assessment. Uses beam search with configurable depth and width parameters.

**IRCOTPipeline**: Combines iterative retrieval with chain-of-thought reasoning, maintaining document scores across iterations and supporting batch processing for efficiency.

**RQRAGPipeline**: Implements recursive query refinement with tree-of-thoughts expansion, supporting multiple reasoning paths with confidence-based selection.

Sources: [src/flashrag/pipeline/active_pipeline.py:117-1383]()

## Integration with FlashRAG Framework

The evaluation pipelines integrate with the FlashRAG benchmarking framework, inheriting from `BasicPipeline` and supporting standardized evaluation protocols.

**FlashRAG Integration Components**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Dataset compatibility | Supports FlashRAG dataset formats | Inherits `BasicPipeline.evaluate()` |
| Retrieval integration | Uses `get_retriever()` factory | Configurable retriever backends |
| Generation integration | Uses `get_generator()` factory | Supports VLLM and other backends |
| Batch processing | Optimized batch execution | `get_batch_dataset()`, `merge_batch_dataset()` |

The pipelines support both single-item and batch evaluation modes, with automatic result aggregation and metric calculation. Integration with the broader FlashRAG ecosystem enables standardized benchmarking across different multi-hop QA datasets.

Sources: [src/flashrag/pipeline/active_pipeline.py:8-11]()

## Pipeline Execution Patterns

The evaluation system supports multiple execution patterns optimized for different pipeline requirements:

**Parallel Execution Pattern** (used by ReCallPipeline, IterativePipeline):
- Uses `ThreadPoolExecutor` with configurable worker counts
- Supports both CPU-bound and I/O-bound operations
- Automatic result aggregation with progress tracking

**Batch Processing Pattern** (used by SelfRAGPipeline, IRCOTPipeline):
- Processes multiple items simultaneously
- Optimizes model inference through batching
- Reduces overall evaluation time for large datasets

**Sequential Processing Pattern** (used by FLAREPipeline, SelfAskPipeline):
- Processes items individually for complex reasoning
- Supports stateful multi-turn interactions
- Provides detailed intermediate result tracking

Each pattern is optimized for the specific computational requirements and reasoning complexity of its associated pipeline implementation.

Sources: [src/flashrag/pipeline/active_pipeline.py:109-115](), [src/flashrag/pipeline/active_pipeline.py:1104-1111](), [src/flashrag/pipeline/active_pipeline.py:914-918]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This guide provides practical instructions for developers working with the ReCall framework. It covers installation, configuration, service deployment, and system integration for training LLMs with tool reasoning capabilities. For detailed component documentation, see [System Architecture](#2), [Training Framework](#4), and [Evaluation System](#6).

## System Architecture Overview

ReCall is a comprehensive RL framework for training LLMs with tool reasoning capabilities. The system consists of distributed services, training infrastructure, and evaluation components.

### High-Level Architecture
```mermaid
graph TB
    subgraph "Core Services"
        sandbox["sandbox.py<br/>Tool Execution"]
        retriever["retriever_serving.py<br/>Wikipedia Search"]
        sglang["SGLang Server<br/>Model Serving"]
    end
    
    subgraph "Training Infrastructure"
        verl["verl Training Engine<br/>PPO + Megatron"]
        data_prep["prepare_musique_recall.py<br/>Data Preparation"]
        wandb["WandB Logging"]
    end
    
    subgraph "Inference System"
        recall_class["ReCall Class<br/>Tool Orchestration"]
        pipelines["Pipeline Implementations"]
    end
    
    subgraph "Evaluation Framework"
        flashrag["FlashRAG Integration"]
        llm_judge["llm_judge.py<br/>Automated Evaluation"]
    end
    
    data_prep --> verl
    sandbox <--> verl
    retriever <--> verl
    sglang <--> verl
    verl --> wandb
    
    sglang --> recall_class
    sandbox <--> recall_class
    retriever <--> recall_class
    recall_class --> pipelines
    
    pipelines --> flashrag
    flashrag --> llm_judge
```

### Service Communication Architecture
```mermaid
graph LR
    subgraph "Client Applications"
        train_script["train.sh"]
        inference_script["re_call_use_case.py"]
        eval_script["run_eval.py"]
    end
    
    subgraph "Service Layer"
        sandbox_service["sandbox.py<br/>:port"]
        retriever_service["retriever_serving.py<br/>:port"]
        sglang_service["sglang.launch_server<br/>:port"]
    end
    
    train_script -->|"HTTP API"| sandbox_service
    train_script -->|"HTTP API"| retriever_service
    inference_script -->|"HTTP API"| sglang_service
    inference_script -->|"HTTP API"| sandbox_service
    inference_script -->|"HTTP API"| retriever_service
    eval_script -->|"HTTP API"| sglang_service
    eval_script -->|"HTTP API"| sandbox_service
    eval_script -->|"HTTP API"| retriever_service
```

Sources: [README.md:57-77](), [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py](), [scripts/train/train.sh](), [scripts/inference/re_call_use_case.py]()

## Installation and Environment Setup

### Prerequisites and Dependencies

ReCall requires Python 3.10 and specific versions of distributed training frameworks. The system integrates with multiple external services and libraries.

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.10 | Base runtime environment |
| verl | 0.3.0 | Reinforcement learning framework |
| vllm | 0.8.4 | Model serving backend |
| SGLang | Latest | Efficient model inference |
| FlashRAG | Latest | Retrieval and evaluation |
| faiss-gpu | 1.8.0 | Vector similarity search |

### Installation Steps

1. **Environment Creation**
```bash
conda create -n re-call python==3.10
conda activate re-call
```

2. **Core Dependencies**
```bash
git clone https://github.com/Agent-RL/ReCall.git
cd ReCall
pip3 install -e .
pip3 install flash-attn --no-build-isolation
```

3. **Vector Search Support**
```bash
conda install -c pytorch -c nvidia faiss-gpu=1.8.0
```

### Data Preparation Workflow

The data preparation component processes raw datasets into training-ready formats with embedded tool schemas.

```mermaid
flowchart TB
    download["download_dataset.sh<br/>Dataset Fetching"]
    prepare["prepare_musique_recall.py<br/>Tool Schema Embedding"]
    
    subgraph "Raw Datasets"
        hotpot["hotpotqa"]
        wiki2["2wikimultihopqa"]
        musique["musique"]
        bamboogle["bamboogle"]
    end
    
    subgraph "Processed Data"
        train_data["train.parquet<br/>Tool-Augmented QA"]
        test_data["test.parquet<br/>Evaluation Data"]
    end
    
    download --> hotpot
    download --> wiki2
    download --> musique
    download --> bamboogle
    
    hotpot --> prepare
    wiki2 --> prepare
    musique --> prepare
    bamboogle --> prepare
    
    prepare --> train_data
    prepare --> test_data
```

Sources: [README.md:30-47](), [data/download_dataset.sh](), [data/prepare_musique_recall.py]()

## Service Configuration and Deployment

### Core Service Architecture

ReCall operates as a distributed system with three main services that must be configured and deployed before training or inference.

```mermaid
graph TB
    subgraph "Service Configuration"
        config_sandbox["sandbox.py<br/>--port {port}"]
        config_retriever["retriever_serving.py<br/>--config retriever_config.yaml<br/>--port {port}"]
        config_sglang["sglang.launch_server<br/>--model-path {path}<br/>--port {port}"]
    end
    
    subgraph "Service Dependencies"
        retriever_deps["retriever_config.yaml<br/>- retrieval_model_path<br/>- index_path<br/>- corpus_path<br/>- gpu_id"]
        sglang_deps["Model Checkpoints<br/>- Trained ReCall models<br/>- Base Qwen2.5 models"]
    end
    
    config_retriever --> retriever_deps
    config_sglang --> sglang_deps
```

### Sandbox Service Configuration

The sandbox service executes Python tool code in an isolated environment.

```bash
cd scripts/serving
python sandbox.py --port 8001
```

**Security Considerations**: The current implementation provides basic sandboxing. For production deployment, use a remote server to isolate potential security risks.

### Retriever Service Configuration

The retriever service provides Wikipedia search capabilities through FlashRAG integration.

1. **Configure Service Parameters**
```yaml
# scripts/serving/retriever_config.yaml
retrieval_model_path: "/path/to/retrieval/model"
index_path: "/path/to/wikipedia/index"
corpus_path: "/path/to/wikipedia/corpus"
gpu_id: [0, 1, 2, 3]
```

2. **Launch Retriever Service**
```bash
cd scripts/serving
python retriever_serving.py \
    --config retriever_config.yaml \
    --num_retriever 4 \
    --port 8002
```

### Model Serving Configuration

Model serving uses SGLang for efficient inference with the trained ReCall models.

```bash
python3 -m sglang.launch_server \
    --served-model-name recall-qwen-7b \
    --model-path /path/to/trained/model \
    --tp 2 \
    --context-length 8192 \
    --enable-metrics \
    --dtype bfloat16 \
    --host 0.0.0.0 \
    --port 8003 \
    --trust-remote-code \
    --disable-overlap \
    --disable-radix-cache
```

Sources: [README.md:57-77](), [README.md:115-129](), [scripts/serving/retriever_config.yaml]()

## Training Workflow

### Training Architecture and Components

ReCall training uses the verl framework with PPO reinforcement learning, integrating tool services for online interaction during training.

```mermaid
graph TB
    subgraph "Training Configuration"
        train_sh["train.sh<br/>Training Script"]
        train_config["Training Parameters<br/>--train_batch_size<br/>--ppo_mini_batch_size<br/>--actor_model_path<br/>--search_url<br/>--sandbox_url"]
    end
    
    subgraph "verl Training Engine"
        ppo_engine["PPO Algorithm<br/>Policy Updates"]
        megatron["Megatron Integration<br/>Distributed Training"]
        model_parallel["Model Parallelism<br/>TP/PP/DP"]
    end
    
    subgraph "Tool Services"
        sandbox_train["Sandbox Service<br/>Tool Execution"]
        retriever_train["Retriever Service<br/>Wikipedia Search"]
    end
    
    subgraph "Monitoring"
        wandb_log["WandB Logging<br/>Metrics Tracking"]
        checkpoints["Model Checkpoints<br/>Periodic Saving"]
    end
    
    train_sh --> train_config
    train_config --> ppo_engine
    ppo_engine --> megatron
    megatron --> model_parallel
    
    ppo_engine <--> sandbox_train
    ppo_engine <--> retriever_train
    
    ppo_engine --> wandb_log
    ppo_engine --> checkpoints
```

### Single-Node Training Setup

For development and testing, ReCall supports single-node training with reduced batch sizes.

```bash
cd scripts/train
bash train.sh \
    --train_batch_size 8 \
    --ppo_mini_batch_size 4 \
    --use_re_call True \
    --prompt_template_name re_call_template_sys \
    --actor_model_path /path/to/qwen2.5-7b-instruct \
    --search_url http://localhost:8002 \
    --sandbox_url http://localhost:8001 \
    --project_name recall-dev \
    --experiment_name single-node-test \
    --nnodes 1 \
    --n_gpus_per_node 4 \
    --save_freq 5 \
    --test_freq 5 \
    --total_epochs 2 \
    --wandb_api_key your-api-key \
    --save_path /path/to/checkpoints \
    --train_files "['train1.parquet', 'train2.parquet']" \
    --test_files "['test1.parquet', 'test2.parquet']"
```

### Multi-Node Training Configuration

For production training, ReCall supports distributed multi-node training with advanced parallelism strategies.

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `--nnodes` | Number of compute nodes | 4-8 |
| `--n_gpus_per_node` | GPUs per node | 8 |
| `--train_batch_size` | Global batch size | 256 |
| `--ppo_mini_batch_size` | Mini-batch for PPO | 32 |
| `--tensor_parallel_size` | Tensor parallelism degree | 2-4 |
| `--pipeline_parallel_size` | Pipeline parallelism degree | 2-4 |

Sources: [README.md:79-111](), [scripts/train/train.sh](), [scripts/train/train_multi_node.sh]()

## Inference Workflow

### ReCall Inference Architecture

The ReCall inference system orchestrates tool execution through a unified wrapper class that manages model generation and tool interaction.

```mermaid
graph TB
    subgraph "Inference Components"
        recall_wrapper["ReCall Class<br/>src/re_call/inference/re_call.py"]
        pipeline_impl["Pipeline Implementations<br/>ReCallPipeline"]
    end
    
    subgraph "Service Integration"
        sglang_infer["SGLang Server<br/>Model Generation"]
        sandbox_infer["Sandbox Service<br/>Tool Execution"]
        retriever_infer["Retriever Service<br/>Wikipedia Search"]
    end
    
    subgraph "Tool Orchestration"
        tool_call["Tool Call Generation"]
        tool_exec["Tool Execution"]
        response_gen["Response Generation"]
    end
    
    recall_wrapper --> pipeline_impl
    recall_wrapper --> sglang_infer
    recall_wrapper --> sandbox_infer
    recall_wrapper --> retriever_infer
    
    sglang_infer --> tool_call
    tool_call --> tool_exec
    tool_exec --> sandbox_infer
    tool_exec --> retriever_infer
    tool_exec --> response_gen
    response_gen --> sglang_infer
```

### Using the ReCall Class

The `ReCall` class provides a simple interface for tool-augmented inference.

```python
from re_call.inference.re_call import ReCall

# Initialize ReCall instance
recall = ReCall(
    model_url="http://localhost:8003",
    sandbox_url="http://localhost:8001",
    search_url="http://localhost:8002"
)

# Run inference
result = recall.run(
    question="What is the capital of the country where the Eiffel Tower is located?",
    max_turns=5
)
```

### Inference Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_url` | SGLang server endpoint | Required |
| `sandbox_url` | Sandbox service endpoint | Required |
| `search_url` | Retriever service endpoint | Optional |
| `max_turns` | Maximum reasoning steps | 10 |
| `temperature` | Generation temperature | 0.7 |
| `max_tokens` | Maximum tokens per generation | 2048 |

Sources: [README.md:112-113](), [src/re_call/inference/re_call.py](), [scripts/inference/re_call_use_case.py]()

## Evaluation Workflow

### Evaluation System Architecture

The evaluation system integrates FlashRAG benchmarking with LLM judge assessment for comprehensive model evaluation.

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        run_eval["run_eval.py<br/>Evaluation Script"]
        eval_config["eval_config.yaml<br/>Configuration"]
        flashrag_eval["FlashRAG Integration<br/>Multi-hop QA Benchmarks"]
    end
    
    subgraph "LLM Judge System"
        llm_judge["llm_judge.py<br/>Automated Assessment"]
        judge_utils["utils.py<br/>Parallel Execution"]
        retry_logic["retry() Decorator<br/>Error Handling"]
    end
    
    subgraph "Evaluation Data"
        datasets["Evaluation Datasets<br/>hotpotqa, 2wikimultihopqa<br/>musique, bamboogle"]
        intermediate["intermediate_data.json<br/>Model Predictions"]
    end
    
    subgraph "Results"
        judge_results["llm_judge.jsonl<br/>Detailed Judgments"]
        metrics["llm_judge_metric.txt<br/>Summary Statistics"]
    end
    
    run_eval --> eval_config
    run_eval --> flashrag_eval
    flashrag_eval --> datasets
    flashrag_eval --> intermediate
    
    intermediate --> llm_judge
    llm_judge --> judge_utils
    judge_utils --> retry_logic
    
    llm_judge --> judge_results
    judge_results --> metrics
```

### Running Multi-hop QA Evaluation

The evaluation system supports multiple benchmark datasets through the FlashRAG framework.

```bash
cd scripts/evaluation
python run_eval.py \
    --config_path eval_config.yaml \
    --method_name re-call \
    --data_dir /path/to/evaluation/data \
    --dataset_name bamboogle \
    --split test \
    --save_dir /path/to/results \
    --save_note re-call_qwen7b_ins \
    --sgl_remote_url http://localhost:8003 \
    --remote_retriever_url http://localhost:8002 \
    --generator_model /path/to/model \
    --sandbox_url http://localhost:8001
```

### LLM Judge Configuration

The LLM judge system provides automated evaluation using external language models.

```mermaid
graph LR
    subgraph "Input Processing"
        input_data["intermediate_data.json<br/>Model Predictions"]
        read_lines["read_lines()<br/>Data Loading"]
    end
    
    subgraph "Judge Execution"
        run_judge["run_judge()<br/>Evaluation Logic"]
        retry_wrapper["@retry(max=5)<br/>Fault Tolerance"]
        openai_api["OpenAI API<br/>Judge Model"]
    end
    
    subgraph "Parallel Processing"
        thread_pool["ThreadPoolExecutor<br/>Concurrent Evaluation"]
        execute_func["execute()<br/>Batch Processing"]
    end
    
    subgraph "Output Generation"
        judge_output["llm_judge.jsonl<br/>Detailed Results"]
        metric_calc["cal_llm_judge_metric()<br/>Statistics"]
        final_metrics["llm_judge_metric.txt<br/>Final Scores"]
    end
    
    input_data --> read_lines
    read_lines --> run_judge
    run_judge --> retry_wrapper
    retry_wrapper --> openai_api
    
    run_judge --> thread_pool
    thread_pool --> execute_func
    execute_func --> judge_output
    judge_output --> metric_calc
    metric_calc --> final_metrics
```

### Evaluation Configuration Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--model_name` | LLM judge model | gpt-4o-mini |
| `--base_url` | Judge model API endpoint | https://api.openai.com/v1 |
| `--api_key` | Authentication key | your-api-key |
| `--max_workers` | Parallel evaluation threads | 10 |
| `--dataset_name` | Benchmark dataset | bamboogle |
| `--method_name` | Evaluation method | re-call |

Sources: [README.md:132-156](), [scripts/evaluation/run_eval.py](), [scripts/evaluation/llm_judge.py:34-94](), [scripts/evaluation/utils.py:10-26]()

## Troubleshooting and Best Practices

### Common Configuration Issues

#### Service Connectivity Problems

**Symptom**: Training or inference fails with connection errors to services.

**Diagnosis**: Check service status and network connectivity.

```bash
# Check service status
curl http://localhost:8001/health  # Sandbox service
curl http://localhost:8002/health  # Retriever service
curl http://localhost:8003/health  # SGLang service
```

**Solution**: Verify service URLs in configuration files and ensure services are running on correct ports.

#### Memory and Resource Management

**Symptom**: Out of memory errors during training or inference.

**Diagnosis**: Monitor GPU memory usage and adjust parallelism settings.

| Issue | Solution | Configuration |
|-------|----------|---------------|
| GPU OOM during training | Reduce batch size | `--train_batch_size 4` |
| Model loading fails | Increase tensor parallelism | `--tensor_parallel_size 4` |
| Slow inference | Optimize context length | `--context-length 4096` |

#### Data Format Issues

**Symptom**: Training fails with data parsing errors.

**Diagnosis**: Verify data format matches expected schema.

```python
# Expected training data format
{
    "question": "string",
    "golden_answers": ["string"],
    "environment": "string",  # Tool definitions
    "trajectory": "string"    # Expected reasoning trace
}
```

### Performance Optimization

#### Distributed Training Configuration

```mermaid
graph TB
    subgraph "Optimization Strategies"
        tp["Tensor Parallelism<br/>--tensor_parallel_size 2-4"]
        pp["Pipeline Parallelism<br/>--pipeline_parallel_size 2-4"]
        dp["Data Parallelism<br/>--data_parallel_size nodes"]
    end
    
    subgraph "Resource Allocation"
        gpu_mem["GPU Memory<br/>Monitor usage"]
        network["Network Bandwidth<br/>Inter-node communication"]
        storage["Storage I/O<br/>Checkpoint saving"]
    end
    
    subgraph "Performance Metrics"
        throughput["Training Throughput<br/>samples/second"]
        convergence["Model Convergence<br/>Loss curves"]
        efficiency["Resource Efficiency<br/>GPU utilization"]
    end
    
    tp --> gpu_mem
    pp --> network
    dp --> storage
    
    gpu_mem --> throughput
    network --> convergence
    storage --> efficiency
```

#### Service Deployment Best Practices

1. **Sandbox Security**: Deploy sandbox service on isolated machines
2. **Retriever Scaling**: Use multiple retriever instances for high throughput
3. **Model Serving**: Configure appropriate tensor parallelism for model size
4. **Monitoring**: Enable metrics collection and monitoring dashboards

### Development Workflow

#### Recommended Development Cycle

1. **Local Setup**: Start with single-node training for development
2. **Service Testing**: Verify all services are working with small examples
3. **Data Validation**: Test data preparation pipeline with sample datasets
4. **Gradual Scaling**: Incrementally increase batch sizes and parallelism
5. **Performance Tuning**: Optimize configurations based on resource constraints

#### Debugging Tools

| Tool | Purpose | Usage |
|------|---------|-------|
| WandB | Training monitoring | `--wandb_api_key` in training |
| Service logs | Error diagnosis | Check service output logs |
| Resource monitors | Performance analysis | `nvidia-smi`, `htop` |
| Data inspection | Format validation | Verify parquet file contents |

Sources: [src/verl/models/README.md:20-34](), [scripts/train/train.sh](), [scripts/serving/sandbox.py](), [scripts/serving/retriever_serving.py]()

## Integration Utilities

The system provides several utilities that facilitate smooth integration between components:

### Parallel Execution

The `execute()` function in `utils.py` enables parallel processing of tasks, integrating threading with error handling:

```python
# Integration pattern for parallel execution
execute(run_judge, lines, args.output_path, args.max_workers, logger)
```

This function creates a thread pool, manages the execution of functions across multiple workers, and handles result collection and error reporting.

Sources: [scripts/evaluation/utils.py:10-26](), [scripts/evaluation/llm_judge.py:92]()

### Error Handling and Retries

The `retry()` decorator integrates robust error handling into the workflow:

```python
@retry(max=5, sleep=1, logger=logger)
def run_judge(line):
    # Function implementation
```

This decorator automatically retries failed operations, helping maintain system resilience during integration points that might be prone to failure (like API calls).

Sources: [scripts/evaluation/utils.py:28-42](), [scripts/evaluation/llm_judge.py:63]()

### Logging Integration

The logger initialization function (`init_logger()`) integrates consistent logging across components:

```python
logger = init_logger(args.log_path, LOG_NAME)
```

This ensures that all components can log events in a uniform format, facilitating debugging and monitoring of the integrated system.

Sources: [scripts/evaluation/utils.py:44-54](), [scripts/evaluation/llm_judge.py:138]()

## Integration Configuration

Integration between components is typically configured through command-line arguments to the `llm_judge.py` script:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| --input_dir | Directory with model output | Required |
| --model_name | LLM judge model identifier | gpt-4o-mini |
| --base_url | Base URL for OpenAI API | base-url-of-judge-llm |
| --api_key | API key for authentication | api-key-of-judge-llm |
| --log_path | Log file location | llm_judge.log |
| --max_workers | Thread pool size | 10 |

The script automatically derives output paths from the input directory:
- `args.output_path = os.path.join(args.input_dir, 'llm_judge.jsonl')`
- `args.metric_path = os.path.join(args.input_dir, 'llm_judge_metric.txt')`

Sources: [scripts/evaluation/llm_judge.py:97-136]()

## Integration Best Practices

When integrating ReCall components, follow these best practices:

1. **Standardized Data Formats**: Ensure question-answer formats conform to expected structure
2. **Parallel Processing Control**: Adjust thread count based on available resources and API rate limits
3. **Error Handling**: Implement appropriate retry logic for external API calls
4. **Model Parallelism Strategy**: Choose appropriate parallelism techniques based on hardware and performance requirements
5. **Consistent Logging**: Use the provided logging infrastructure for debugging integration issues

By following these integration patterns, you can effectively combine data management, model infrastructure, and evaluation systems into a cohesive workflow.

Sources: [scripts/evaluation/llm_judge.py](), [scripts/evaluation/utils.py](), [src/verl/models/README.md]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing and setting up the ReCall system, including environment configuration, dependency management, and service deployment. This covers the initial setup required before training models or running inference.

For information about configuration and deployment in production environments, see [Configuration and Deployment](#7.2). For details about the training framework setup, see [Training Framework](#4).

## Prerequisites and System Requirements

ReCall requires a Linux-based system with CUDA support for GPU acceleration. The system architecture consists of multiple services that can be deployed across different machines for scalability and security.

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU | 1x NVIDIA GPU with 8GB VRAM | 4x NVIDIA GPUs with 24GB+ VRAM |
| RAM | 32GB | 64GB+ |
| Storage | 100GB | 500GB+ |
| Network | 1Gbps | 10Gbps for multi-node training |

### Software Dependencies

- Python 3.10
- CUDA 11.8+ or 12.0+
- conda or miniconda
- Git

Sources: [README.md:32-48]()

## Environment Setup

### Installation Workflow

```mermaid
graph TB
    subgraph "Environment Setup"
        A["conda create -n re-call python==3.10"] --> B["conda activate re-call"]
        B --> C["git clone ReCall repository"]
        C --> D["pip3 install -e ."]
    end
    
    subgraph "Core Dependencies"
        D --> E["pip3 install flash-attn --no-build-isolation"]
        E --> F{"Need Wikipedia RAG?"}
        F -->|Yes| G["conda install faiss-gpu=1.8.0"]
        F -->|No| H["Installation Complete"]
        G --> H
    end
    
    subgraph "Service Setup"
        H --> I["Configure sandbox service"]
        I --> J["Configure retriever service"]  
        J --> K["Configure model serving"]
        K --> L["System Ready"]
    end
```

**Installation Workflow Overview**

Sources: [README.md:32-48]()

### Step 1: Create Conda Environment

Create and activate a dedicated conda environment for ReCall:

```bash
conda create -n re-call python==3.10
conda activate re-call
```

The Python 3.10 requirement ensures compatibility with the verl framework and associated dependencies.

### Step 2: Install Core Dependencies

Clone the repository and install the main package in editable mode:

```bash
git clone https://github.com/Agent-RL/ReCall.git
cd ReCall
pip3 install -e .
```

The editable installation allows for development and modification of the source code under `src/` while maintaining package functionality.

### Step 3: Install Flash Attention

Install Flash Attention for efficient transformer computations:

```bash
pip3 install flash-attn --no-build-isolation
```

The `--no-build-isolation` flag is required to ensure proper compilation with CUDA support.

### Step 4: Install FAISS (Optional)

For Wikipedia retrieval functionality, install faiss-gpu using conda to avoid compatibility issues:

```bash
conda install -c pytorch -c nvidia faiss-gpu=1.8.0
```

This is only required if you plan to use the Wikipedia retriever service for training or evaluation.

Sources: [README.md:32-48]()

## Service Deployment Architecture

ReCall operates through a distributed service architecture where different components can be deployed on separate machines for scalability and security.

```mermaid
graph TB
    subgraph "Service Deployment"
        subgraph "Sandbox Service"
            SB1["scripts/serving/sandbox.py"]
            SB2["--port {sandbox_port}"]
            SB1 --> SB2
        end
        
        subgraph "Retriever Service" 
            RS1["scripts/serving/retriever_serving.py"]
            RS2["scripts/serving/retriever_config.yaml"]
            RS3["--config retriever_config.yaml"]
            RS4["--port {retriever_port}"]
            RS1 --> RS3
            RS2 --> RS3
            RS3 --> RS4
        end
        
        subgraph "Model Serving"
            MS1["sglang.launch_server"]
            MS2["--model-path {model_path}"]
            MS3["--port {model_port}"]
            MS1 --> MS2
            MS2 --> MS3
        end
    end
    
    subgraph "Client Applications"
        CA1["Training Scripts"]
        CA2["Inference Applications"]
        CA3["Evaluation Scripts"]
    end
    
    SB2 --> CA1
    SB2 --> CA2
    SB2 --> CA3
    RS4 --> CA1
    RS4 --> CA2
    RS4 --> CA3
    MS3 --> CA2
    MS3 --> CA3
```

**Service Deployment Architecture**

Sources: [README.md:57-78](), [README.md:115-129]()

### Sandbox Service Setup

The sandbox service provides secure Python code execution for tool operations. Deploy it on a dedicated machine for security:

```bash
cd scripts/serving
python sandbox.py --port {port}
```

**Security Note**: The current implementation provides basic sandboxing. For production use, deploy on an isolated server to prevent potential security risks to your main system.

Key characteristics:
- Executes arbitrary Python code submitted by training/inference processes
- Provides API endpoints for code execution requests
- Should be deployed on a separate machine in production environments

### Retriever Service Setup

The retriever service provides Wikipedia search capabilities using FlashRAG. Before deployment, download required resources:

1. **Pre-indexed Wikipedia data** from FlashRAG repository
2. **Wikipedia corpus and retriever models** as specified in FlashRAG documentation

Configuration steps:

1. Edit `scripts/serving/retriever_config.yaml` with correct paths:
   - Retrieval model path
   - Index file path  
   - Corpus file path
   - Available GPU IDs

2. Launch the service:
```bash
cd scripts/serving
python retriever_serving.py \
    --config retriever_config.yaml \
    --num_retriever {num_retriever} \
    --port {port}
```

The `num_retriever` parameter controls the number of parallel retriever workers for handling concurrent requests.

### Model Serving Setup

For inference and evaluation, deploy models using SGLang:

```bash
python3 -m sglang.launch_server \
    --served-model-name {trained/model/name} \
    --model-path {trained/model/path} \
    --tp 2 \
    --context-length 8192 \
    --enable-metrics \
    --dtype bfloat16 \
    --host 0.0.0.0 \
    --port 80 \
    --trust-remote-code \
    --disable-overlap \
    --disable-radix-cache
```

Key parameters:
- `--tp`: Tensor parallelism degree
- `--context-length`: Maximum sequence length
- `--dtype`: Model precision (bfloat16 recommended)

Sources: [README.md:57-78](), [README.md:115-129]()

## Configuration Files

### Retriever Configuration

The `scripts/serving/retriever_config.yaml` file contains essential configuration for the Wikipedia retriever service:

```yaml
# Example configuration structure
retrieval_model_path: "/path/to/retrieval/model"
index_path: "/path/to/wikipedia/index" 
corpus_path: "/path/to/wikipedia/corpus"
gpu_ids: [0, 1, 2, 3]
```

### Evaluation Configuration  

The `scripts/evaluation/eval_config.yaml` file configures evaluation parameters:

```yaml
# Evaluation framework settings
batch_size: 16
max_tokens: 2048
temperature: 0.0
# Additional FlashRAG configuration parameters
```

Sources: [README.md:70-77](), [README.md:156]()

## Verification and Testing

### Service Health Checks

After deployment, verify each service is accessible:

1. **Sandbox Service**: Test code execution endpoint
2. **Retriever Service**: Test Wikipedia search functionality  
3. **Model Service**: Test model inference endpoint

### Environment Validation

Verify the installation by checking key package imports:

```python
# Test core dependencies
import torch
import flash_attn
import verl  # Custom verl implementation
import re_call  # ReCall package from src/
```

### Connection Testing

Test service connectivity using the URLs configured during deployment:
- `{sandbox_url}`: Sandbox service endpoint
- `{retriever_url}`: Retriever service endpoint  
- `{model_url}`: Model serving endpoint

These URLs will be used in training scripts via parameters like `--sandbox_url` and `--search_url`.

Sources: [README.md:88-105]()

## Next Steps

After completing installation and setup:

1. **Data Preparation**: Download and prepare training datasets as described in [Dataset Preparation](#3.1)
2. **Training Configuration**: Configure distributed training parameters as covered in [Configuration and Deployment](#7.2)  
3. **Service Integration**: Integrate services into training and inference workflows as documented in [Training Pipeline](#2.2) and [Inference Pipeline](#2.3)

The installation provides the foundation for the complete ReCall system, enabling reinforcement learning training of tool-augmented language models.

Sources: [README.md:30-163]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document covers the configuration management and deployment strategies for the ReCall system. It includes environment setup, service configuration, distributed training deployment, and production considerations for running ReCall at scale.

For installation and setup instructions, see [Installation and Setup](#7.1). For training framework details, see [Training Framework](#4).

## Environment Configuration

### Conda Environment Setup

The ReCall system requires a carefully managed Python environment with specific dependency versions to ensure compatibility between the training framework, model serving, and evaluation components.

```bash
conda create -n re-call python==3.10
conda activate re-call
```

The system has specific version requirements that are managed through the main installation process defined in `setup.py`. The environment must support:

- CUDA-enabled PyTorch for GPU acceleration
- Flash Attention for efficient training
- FAISS GPU for vector similarity search
- Distributed training libraries (verl, Megatron)

### Dependency Management

Critical dependencies are installed through a two-stage process:

1. **Core Dependencies**: Installed via `pip install -e .` which processes [setup.py:1-50]()
2. **Specialized Components**: 
   - Flash Attention: `pip install flash-attn --no-build-isolation`
   - FAISS GPU: `conda install -c pytorch -c nvidia faiss-gpu=1.8.0`

The FAISS GPU installation requires conda due to pip compatibility issues with GPU-accelerated vector search operations.

**Configuration Hierarchy Diagram**

```mermaid
graph TB
    subgraph "Environment Layer"
        E1["conda environment"] --> E2["Python 3.10"]
        E2 --> E3["CUDA Runtime"]
    end
    
    subgraph "Core Dependencies"
        D1["setup.py"] --> D2["verl framework"]
        D1 --> D3["PyTorch"]
        D1 --> D4["transformers"]
    end
    
    subgraph "Specialized Dependencies"
        S1["flash-attn"] --> S2["Attention Acceleration"]
        S3["faiss-gpu"] --> S4["Vector Search"]
        S5["flashrag"] --> S6["RAG Framework"]
    end
    
    subgraph "Service Dependencies"
        SD1["FastAPI"] --> SD2["HTTP Services"]
        SD3["SGLang"] --> SD4["Model Serving"]
        SD5["WandB"] --> SD6["Experiment Tracking"]
    end
    
    E3 --> D1
    E3 --> S1
    E3 --> S3
    D1 --> SD1
    D2 --> SD3
```

Sources: [README.md:32-47](), [setup.py:1-50]()

## Service Configuration and Deployment

### Service Architecture Overview

The ReCall system implements a microservices architecture with three core services that can be deployed independently across different machines for scalability and fault tolerance.

**Service Deployment Architecture**

```mermaid
graph TB
    subgraph "Client Layer"
        C1["Training Scripts"] --> C2["train.sh"]
        C3["Inference Scripts"] --> C4["re_call_use_case.py"]
        C5["Evaluation Scripts"] --> C6["run_eval.py"]
    end
    
    subgraph "Service Layer"
        subgraph "Sandbox Service"
            SS1["sandbox.py"] --> SS2["--port {port}"]
            SS1 --> SS3["Python Code Executor"]
        end
        
        subgraph "Retriever Service"
            RS1["retriever_serving.py"] --> RS2["retriever_config.yaml"]
            RS1 --> RS3["--num_retriever {num}"]
            RS1 --> RS4["--port {port}"]
        end
        
        subgraph "Model Service"
            MS1["sglang.launch_server"] --> MS2["--served-model-name"]
            MS1 --> MS3["--model-path"]
            MS1 --> MS4["--tp {tensor_parallel}"]
        end
    end
    
    C2 --> SS1
    C2 --> RS1
    C4 --> SS1
    C4 --> MS1
    C6 --> SS1
    C6 --> RS1
    C6 --> MS1
```

Sources: [README.md:57-77](), [README.md:115-129]()

### Sandbox Service Configuration

The sandbox service provides secure Python code execution for tool operations. It runs as a standalone FastAPI server that isolates tool execution from the main training process.

**Deployment Command**:
```bash
cd scripts/serving
python sandbox.py --port {port}
```

**Configuration Parameters**:
- `--port`: HTTP port for service communication
- Default security isolation for Python code execution
- Remote deployment recommended for security

The sandbox service is designed to be stateless and can be horizontally scaled by deploying multiple instances behind a load balancer.

Sources: [README.md:57-64]()

### Retriever Service Configuration

The retriever service implements Wikipedia search functionality using FlashRAG and requires extensive configuration for corpus and model management.

**Configuration File Structure** (`retriever_config.yaml`):

| Configuration Section | Purpose | Required Components |
|----------------------|---------|-------------------|
| `retrieval_model` | Path to retrieval model | BGE, Contriever, or similar |
| `index_path` | Pre-built FAISS index | Wikipedia index file |
| `corpus_path` | Wikipedia corpus | Text corpus for retrieval |
| `gpu_ids` | Available GPU devices | List of GPU IDs |

**Deployment Command**:
```bash
cd scripts/serving
python retriever_serving.py \
    --config retriever_config.yaml \
    --num_retriever {num_retriever} \
    --port {port}
```

**Configuration Parameters**:
- `--config`: Path to YAML configuration file
- `--num_retriever`: Number of parallel retriever instances
- `--port`: HTTP service port

Sources: [README.md:66-77]()

### Model Serving Configuration

Model serving uses SGLang for efficient LLM inference with support for tensor parallelism and advanced optimization features.

**SGLang Deployment Configuration**:

```bash
python3 -m sglang.launch_server \
    --served-model-name {trained/model/name} \
    --model-path {trained/model/path} \
    --tp 2 \
    --context-length 8192 \
    --enable-metrics \
    --dtype bfloat16 \
    --host 0.0.0.0 \
    --port 80 \
    --trust-remote-code \
    --disable-overlap \
    --disable-radix-cache
```

**Key Configuration Options**:

| Parameter | Purpose | Recommended Values |
|-----------|---------|-------------------|
| `--tp` | Tensor parallelism degree | 2, 4, 8 based on model size |
| `--context-length` | Maximum sequence length | 8192, 16384, 32768 |
| `--dtype` | Inference precision | bfloat16 for efficiency |
| `--disable-radix-cache` | Memory optimization | Required for ReCall models |

Sources: [README.md:115-129]()

## Training Configuration

### Single-Node Training Setup

Single-node training is designed for development and small-scale experiments. The configuration balances resource utilization with training stability.

**Training Configuration Parameters**:

```bash
bash train.sh \
    --train_batch_size 8 \
    --ppo_mini_batch_size 4 \
    --use_re_call True \
    --prompt_template_name re_call_template_sys \
    --actor_model_path {model/path/to/qwen2.5-7b-instruct} \
    --search_url {your-hosted-retriever-url} \
    --sandbox_url {your-hosted-sandbox-url} \
    --project_name {wandb-project-name} \
    --experiment_name {wandb-experiment-name} \
    --nnodes 1 \
    --n_gpus_per_node 4 \
    --save_freq 5 \
    --test_freq 5 \
    --total_epochs 2
```

**Configuration Categories**:

| Category | Parameters | Purpose |
|----------|------------|---------|
| **Batch Configuration** | `train_batch_size`, `ppo_mini_batch_size` | Memory and convergence control |
| **Model Configuration** | `actor_model_path`, `prompt_template_name` | Base model and prompt engineering |
| **Service URLs** | `search_url`, `sandbox_url` | External service endpoints |
| **Resource Allocation** | `nnodes`, `n_gpus_per_node` | Hardware resource specification |
| **Checkpointing** | `save_freq`, `test_freq` | Model persistence and evaluation |

Sources: [README.md:83-106]()

### Multi-Node Training Configuration

Multi-node training enables full-scale ReCall reproduction with distributed computing across multiple machines.

**Multi-Node Training Topology**

```mermaid
graph TB
    subgraph "Master Node"
        M1["train_multi_node.sh"] --> M2["Distributed Coordinator"]
        M2 --> M3["Model Sharding"]
        M2 --> M4["Gradient Synchronization"]
    end
    
    subgraph "Worker Nodes"
        W1["Node 1"] --> W2["Local GPU Pool"]
        W3["Node 2"] --> W4["Local GPU Pool"]
        W5["Node N"] --> W6["Local GPU Pool"]
    end
    
    subgraph "Shared Services"
        S1["Sandbox Service"] --> S2["Tool Execution"]
        S3["Retriever Service"] --> S4["Wikipedia Search"]
        S5["Model Registry"] --> S6["Checkpoint Storage"]
    end
    
    M2 --> W1
    M2 --> W3
    M2 --> W5
    
    W2 --> S1
    W4 --> S1
    W6 --> S1
    
    W2 --> S3
    W4 --> S3
    W6 --> S3
    
    M3 --> S5
```

The multi-node configuration script is located at `scripts/train/train_multi_node.sh` and handles:
- Inter-node communication setup
- Distributed data loading
- Model parameter synchronization
- Fault tolerance and recovery

Sources: [README.md:108-111]()

## Distributed Deployment

### Training Data Configuration

Training data configuration supports multiple data sources and formats for flexible dataset composition.

**Data Configuration Structure**:
- `--train_files`: List of training data files in parquet format
- `--test_files`: List of evaluation data files
- Data sources: SynTool synthetic dataset and MuSiQue training set

**Example Configuration**:
```bash
--train_files "['train1.parquet', 'train2.parquet']" \
--test_files "['test1.parquet', 'test2.parquet']"
```

The data preparation pipeline is implemented in [data/prepare_musique_recall.py:1-100]() and handles:
- Tool schema embedding
- Environment code injection
- Format standardization for training

Sources: [README.md:53-55](), [README.md:104-105]()

### Service Orchestration

Service orchestration requires careful coordination between multiple independent services that must be available before training or inference can begin.

**Service Dependency Chain**:

```mermaid
graph LR
    subgraph "Prerequisites"
        P1["Wikipedia Index"] --> P2["FlashRAG Setup"]
        P3["Model Weights"] --> P4["SGLang Ready"]
        P5["Security Isolation"] --> P6["Sandbox Ready"]
    end
    
    subgraph "Service Startup"
        S1["retriever_serving.py"] --> S2["Retriever Service"]
        S3["sandbox.py"] --> S4["Sandbox Service"]
        S5["sglang.launch_server"] --> S6["Model Service"]
    end
    
    subgraph "Client Operations"
        C1["Training Scripts"] --> C2["PPO Training"]
        C3["Inference Scripts"] --> C4["ReCall Inference"]
        C5["Evaluation Scripts"] --> C6["Benchmark Evaluation"]
    end
    
    P2 --> S1
    P6 --> S3
    P4 --> S5
    
    S2 --> C1
    S4 --> C1
    S2 --> C3
    S4 --> C3
    S6 --> C3
    S2 --> C5
    S4 --> C5
    S6 --> C5
```

Each service must be independently verified as operational before client operations can begin. Service health checks should verify:
- HTTP endpoint availability
- Model loading completion
- Index availability
- Security sandbox functionality

Sources: [README.md:57-77](), [README.md:115-129]()

## Monitoring and Logging Configuration

### Experiment Tracking

The system integrates with Weights & Biases (WandB) for comprehensive experiment tracking and monitoring.

**WandB Configuration**:
- `--wandb_api_key`: Authentication for WandB service
- `--project_name`: WandB project organization
- `--experiment_name`: Individual experiment identification

**Logging Components**:
- Training metrics and loss curves
- Tool execution success rates
- Model checkpoint versioning
- Resource utilization metrics

### Evaluation Configuration

Evaluation configuration is managed through dedicated configuration files that specify benchmark datasets, evaluation methods, and output formats.

**Evaluation Configuration File** (`eval_config.yaml`):

```bash
python run_eval.py \
    --config_path eval_config.yaml \
    --method_name re-call \
    --data_dir {root/path/to/evaluation/data} \
    --dataset_name bamboogle \
    --split test \
    --save_dir {your-save-dir} \
    --save_note re-call_qwen7b_ins \
    --sgl_remote_url {your-launched-sgl-url} \
    --remote_retriever_url {your-hosted-retriever-url} \
    --generator_model {your-local-model-path} \
    --sandbox_url {your-hosted-sandbox-url}
```

The evaluation system supports multiple benchmark datasets including:
- Bamboogle
- HotpotQA
- 2WikiMultiHopQA
- MuSiQue

Sources: [README.md:95-96](), [README.md:140-156]()

## Security and Production Considerations

### Sandbox Security

The sandbox service implements basic security isolation for Python code execution, but requires careful deployment consideration for production environments.

**Security Recommendations**:
- Deploy sandbox service on isolated machines
- Implement network-level access controls
- Monitor resource usage and execution time limits
- Regular security updates for the execution environment

**Production Deployment Best Practices**:
- Use containerization for service isolation
- Implement proper logging and monitoring
- Set up health checks and automatic restarts
- Configure load balancing for high availability

### Resource Management

The distributed training system requires careful resource allocation and monitoring to ensure optimal performance across multiple nodes and services.

**Resource Allocation Guidelines**:
- Reserve GPU memory for model parallelism
- Allocate sufficient network bandwidth for distributed operations
- Monitor CPU usage for data preprocessing
- Plan storage requirements for model checkpoints

Sources: [README.md:60-64]()

---

# Page: Utilities and Logging

# Utilities and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl/utils/logger/__init__.py](src/verl/utils/logger/__init__.py)
- [src/verl/utils/logger/aggregate_logger.py](src/verl/utils/logger/aggregate_logger.py)

</details>



This document covers the utility modules and logging infrastructure within the ReCall system. The logging framework is designed to support distributed training environments where multiple processes need to aggregate and report metrics, with integration for external tracking services like Weights & Biases (WandB).

For information about the broader training framework that utilizes this logging infrastructure, see [Training Framework](#4). For details about the evaluation system that generates metrics logged by these utilities, see [Evaluation System](#6).

## Core Logging Components

The ReCall system implements a centralized logging architecture built around the VERL framework's logging utilities. The primary logging components are designed to handle metrics aggregation across distributed training processes.

### LocalLogger Class

The `LocalLogger` class serves as the primary interface for logging within the system. It provides a simple API for recording training metrics and can optionally output to console for debugging purposes.

```mermaid
graph TB
    subgraph "Logging Architecture"
        LL["LocalLogger"]
        CDS["concat_dict_to_str()"]
        WB["WandB Integration"]
        RC["Remote Logger"]
    end
    
    subgraph "Training Components"
        PPO["PPO Training Engine"]
        ME["Megatron Engine"]
        TP["Training Pipeline"]
    end
    
    subgraph "Output Destinations"
        CON["Console Output"]
        WBD["WandB Dashboard"]
        LOG["Log Files"]
    end
    
    PPO --> LL
    ME --> LL
    TP --> LL
    
    LL --> CDS
    LL --> WB
    LL --> RC
    
    CDS --> CON
    WB --> WBD
    RC --> LOG
```

**Distributed Logging Flow**

Sources: [src/verl/utils/logger/aggregate_logger.py:30-42]()

The `LocalLogger` constructor accepts parameters for remote logging capabilities and WandB integration:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `remote_logger` | Optional | Enables distributed logging across processes |
| `enable_wandb` | bool | Activates Weights & Biases tracking |
| `print_to_console` | bool | Enables console output for debugging |

### Metric Formatting Utilities

The system includes utility functions for formatting metrics data into human-readable strings. The `concat_dict_to_str` function handles the conversion of metric dictionaries into formatted log entries.

```mermaid
graph LR
    subgraph "Metric Processing Pipeline"
        MD["Metrics Dict"]
        CDS["concat_dict_to_str()"]
        FS["Formatted String"]
    end
    
    subgraph "Input Validation"
        NK["Number Check"]
        FT["Float Formatting"]
    end
    
    subgraph "Output Format"
        ST["step:X"]
        KV["key:value.3f"]
        JS["Join with ' - '"]
    end
    
    MD --> CDS
    CDS --> NK
    NK --> FT
    FT --> ST
    ST --> KV
    KV --> JS
    JS --> FS
```

**Metric Formatting Process**

Sources: [src/verl/utils/logger/aggregate_logger.py:21-27]()

The formatting function processes metrics dictionaries by:
1. Adding a step identifier as the first element
2. Filtering for numeric values using `isinstance(v, numbers.Number)`
3. Formatting floats to 3 decimal places with `f'{k}:{v:.3f}'`
4. Joining all components with `' - '` separator

## Distributed Training Integration

The logging system is specifically designed to support the distributed training architecture used in ReCall's reinforcement learning pipeline. The system handles metrics collection from multiple training processes and provides centralized aggregation.

### Ray-based Logging Architecture

The system implements a Ray-based distributed logging pattern where a central logger process receives metrics from multiple training workers. This architecture supports the multi-process nature of the PPO training pipeline.

```mermaid
graph TB
    subgraph "Training Processes"
        TP1["Training Process 1"]
        TP2["Training Process 2"]
        TP3["Training Process N"]
    end
    
    subgraph "Central Logging System"
        AL["Aggregate Logger"]
        LL1["LocalLogger Instance 1"]
        LL2["LocalLogger Instance 2"]
        LL3["LocalLogger Instance N"]
    end
    
    subgraph "External Services"
        WB["WandB Service"]
        FS["File System"]
    end
    
    TP1 --> LL1
    TP2 --> LL2
    TP3 --> LL3
    
    LL1 --> AL
    LL2 --> AL
    LL3 --> AL
    
    AL --> WB
    AL --> FS
```

**Multi-Process Logging Architecture**

Sources: [src/verl/utils/logger/aggregate_logger.py:14-16]()

### Logging API Interface

The logging interface provides a simple two-method API for metric recording:

| Method | Parameters | Purpose |
|--------|------------|---------|
| `log()` | `data: Dict, step: int` | Record metrics for a specific training step |
| `flush()` | None | Ensure all pending log entries are written |

The `log` method accepts a dictionary of metrics and an integer step counter, while `flush` ensures all buffered log data is written to configured destinations.

## Integration with Training Pipeline

The logging utilities integrate seamlessly with the broader ReCall training infrastructure, providing metrics tracking for various components of the reinforcement learning pipeline.

### WandB Integration

The system provides built-in support for Weights & Biases tracking, enabling comprehensive experiment monitoring and visualization. The WandB integration is controlled through the `enable_wandb` parameter during logger initialization.

### Deprecation Notices

The current `LocalLogger` implementation includes deprecation warnings for console printing functionality, indicating that the constructor API is subject to change in future versions.

Sources: [src/verl/utils/logger/aggregate_logger.py:35]()

## Utility Functions

The logging module provides several utility functions for common logging operations:

### String Concatenation Utilities

The `concat_dict_to_str` function serves as the primary utility for converting metric dictionaries into formatted log strings. It handles numeric value formatting and creates consistent log output across the system.

### Error Handling and Validation

The logging utilities include basic type checking to ensure only numeric values are formatted as metrics, using the `numbers.Number` type check to validate input data.

Sources: [src/verl/utils/logger/aggregate_logger.py:17-27]()