<!-- source: DeepWiki mcp.deepwiki.com · repo LHRLAB/Graph-R1 · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the Graph-R1 system, an end-to-end reinforcement learning framework for GraphRAG that enables large language models to perform iterative reasoning over knowledge hypergraphs. This page covers the system's core purpose, architecture, and key components. For detailed implementation guides, see [Getting Started](#2). For specific component documentation, see [Core Systems](#3).

## Purpose and Capabilities

Graph-R1 addresses the fundamental challenge of bridging graph-structured knowledge with language model reasoning through reinforcement learning. The system constructs knowledge hypergraphs using n-ary relation extraction and employs explicit reward mechanisms to train LLMs to execute a "think–generate query–retrieve subgraph–rethink" reasoning cycle.

**Core Capabilities:**
- **Knowledge Hypergraph Construction**: Extracts n-ary relations from text to build structured knowledge representations
- **RL-based Training**: Uses PPO variants (GRPO, REINFORCE++, standard PPO) to optimize reasoning-on-graph capabilities  
- **Tool-Augmented Inference**: Enables LLMs to iteratively query and reason over graph knowledge
- **Multi-Dataset Support**: Handles complex QA datasets including 2WikiMultiHopQA, HotpotQA, Musique, NQ, PopQA, and TriviaQA
- **Distributed Training**: Supports multi-GPU training with Ray framework integration

**Key Innovation**: Unlike traditional GraphRAG approaches that use static retrieval, Graph-R1 trains models to dynamically interact with graph knowledge through reinforcement learning, resulting in more effective reasoning capabilities.

Sources: [README.md:1-23]()

## System Architecture

Graph-R1 implements a multi-stage pipeline that transforms raw datasets into trained models capable of graph-augmented reasoning. The architecture consists of four primary subsystems that work together to enable end-to-end learning.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Data Processing Layer"
        script_process["script_process.py<br/>Dataset Preprocessing"]
        script_build["script_build.py<br/>GraphR1 Construction"]
        parquet_data["Processed Parquet Files<br/>datasets/"]
        hypergraph["Knowledge HyperGraph<br/>expr/{dataset}/"]
    end
    
    subgraph "Knowledge Retrieval Layer"
        script_api["script_api.py<br/>FastAPI Server :8001"]
        faiss_indices["FAISS Vector Indices<br/>Entity & Hyperedge Search"]
        graphr1_core["GraphR1 Core<br/>graphr1/graphr1.py"]
    end
    
    subgraph "Training Infrastructure"
        run_grpo["run_grpo.sh<br/>GRPO Training Script"]
        run_ppo["run_ppo.sh<br/>PPO Training Script"] 
        run_rpp["run_rpp.sh<br/>REINFORCE++ Script"]
        verl_trainer["verl.trainer.main_ppo<br/>Distributed PPO Framework"]
        ray_cluster["Ray Distributed Training<br/>Multi-GPU Coordination"]
    end
    
    subgraph "Inference System"
        vllm_server["vLLM Server :8002<br/>Model Serving"]
        vllm_infer["agent/vllm_infer/run.py<br/>Inference Client"]
        checkpoints["Trained Model Weights<br/>checkpoints/Graph-R1/"]
    end
    
    script_process --> parquet_data
    parquet_data --> script_build
    script_build --> hypergraph
    hypergraph --> script_api
    script_api --> faiss_indices
    script_api --> graphr1_core
    
    parquet_data --> verl_trainer
    script_api --> verl_trainer
    run_grpo --> verl_trainer
    run_ppo --> verl_trainer
    run_rpp --> verl_trainer
    verl_trainer --> ray_cluster
    verl_trainer --> checkpoints
    
    checkpoints --> vllm_server
    vllm_server --> vllm_infer
    script_api --> vllm_infer
```

Sources: [README.md:55-131](), [script_process.py](), [script_build.py](), [script_api.py](), [run_grpo.sh](), [verl/trainer/main_ppo.py]()

### Training and Inference Data Flow

```mermaid
graph LR
    subgraph "Raw Data Input"
        qa_datasets["QA Datasets<br/>2WikiMultiHopQA, HotpotQA"]
        openai_api["OpenAI API<br/>GPT-4o-mini Extractor"]
    end
    
    subgraph "Knowledge Construction"
        GraphR1["GraphR1.py<br/>Knowledge HyperGraph Builder"]
        JsonKVStorage["JsonKVStorage<br/>Persistent Graph Storage"]
        FaissIndex["FAISS Indices<br/>Vector Search Backend"]
    end
    
    subgraph "RL Training Loop"
        RayPPOTrainer["RayPPOTrainer<br/>Distributed PPO Implementation"]
        RewardManager["RewardManager<br/>qa_em_and_format.py Scoring"]
        ToolEnv["ToolEnv<br/>External Tool Integration"]
        ActorModel["Actor Network<br/>Policy Model"]
        CriticModel["Critic Network<br/>Value Model"]
    end
    
    subgraph "Inference Pipeline"
        think_phase["Think Phase<br/>Internal Reasoning"]
        query_generation["Query Generation<br/>Search Term Creation"]
        subgraph_retrieval["Subgraph Retrieval<br/>script_api.py Endpoint"]
        rethink_phase["Rethink Phase<br/>Context Integration"]
    end
    
    qa_datasets --> GraphR1
    openai_api --> GraphR1
    GraphR1 --> JsonKVStorage
    GraphR1 --> FaissIndex
    
    JsonKVStorage --> RayPPOTrainer
    FaissIndex --> ToolEnv
    ToolEnv --> RayPPOTrainer
    RayPPOTrainer --> RewardManager
    RayPPOTrainer --> ActorModel
    RayPPOTrainer --> CriticModel
    
    ActorModel --> think_phase
    think_phase --> query_generation
    query_generation --> subgraph_retrieval
    subgraph_retrieval --> rethink_phase
    rethink_phase -.->|"Iterate"| think_phase
```

Sources: [graphr1/graphr1.py](), [verl/trainer/ppo/ray_trainer.py](), [verl/utils/reward_score/qa_em_and_format.py](), [agent/vllm_infer/run.py]()

## Key Training Components

Graph-R1's training system implements several reinforcement learning algorithms optimized for graph reasoning tasks:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| **GRPO Training** | `run_grpo.sh` | Group Relative Policy Optimization for stable training |
| **PPO Training** | `run_ppo.sh` | Standard Proximal Policy Optimization implementation |
| **REINFORCE++** | `run_rpp.sh` | Enhanced REINFORCE algorithm with variance reduction |
| **Reward Scoring** | `verl/utils/reward_score/qa_em_and_format.py` | EM, F1, and format-based reward computation |
| **Distributed Training** | `verl/trainer/main_ppo.py` | Ray-based multi-GPU coordination |

**Hardware Requirements**: The training system requires 4x48GB GPUs for optimal performance with 3B parameter models like Qwen2.5-3B-Instruct.

Sources: [README.md:105-118](), [run_grpo.sh](), [run_ppo.sh](), [run_rpp.sh]()

## Runtime Reasoning Cycle

The trained models implement an iterative reasoning process that dynamically interacts with the knowledge hypergraph:

1. **Think Phase**: Model performs internal reasoning about the question
2. **Query Generation**: Creates specific search terms for knowledge retrieval  
3. **Subgraph Retrieval**: Retrieves relevant graph context via `script_api.py` endpoints
4. **Rethink Phase**: Integrates retrieved knowledge to update understanding
5. **Decision**: Either provides final answer or continues the cycle

This cycle enables the model to gather relevant knowledge incrementally rather than relying on static context, leading to improved performance on complex multi-hop reasoning tasks.

Sources: [README.md:14-22](), [agent/vllm_infer/run.py]()

## Evaluation and Performance

Graph-R1 demonstrates superior performance across multiple datasets and model scales. The system uses comprehensive evaluation metrics including:

- **Exact Match (EM)**: Precise answer accuracy
- **F1 Score**: Token-level overlap measurement  
- **Response Similarity (R-Sim)**: Semantic similarity assessment
- **Generation Quality**: Format and coherence scoring

**Performance Highlights**: The system shows consistent improvements over baseline GraphRAG approaches across different RL algorithms, datasets, and model parameter scales, with particularly strong performance on multi-hop reasoning tasks.

Sources: [README.md:24-53](), [evaluation/get_remote_score.py]()

---

