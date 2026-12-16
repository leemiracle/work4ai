<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 1 Overview · fetched 2026-12-07 -->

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

