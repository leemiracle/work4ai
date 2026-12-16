<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resources/logo.png](resources/logo.png)
- [resources/main.jpg](resources/main.jpg)

</details>



This document provides an introduction to the Tree-GRPO system, a tree-search based reinforcement learning framework for training Large Language Model (LLM) agents on question-answering tasks. This page covers the core concepts, architectural overview, and key innovations that differentiate Tree-GRPO from standard chain-based GRPO approaches.

For detailed algorithm specifications, see [Core Algorithms](#3). For instructions on setting up the environment and running experiments, see [Getting Started](#2). For information on the underlying data processing and retrieval infrastructure, see [Data Processing](#4) and [Retrieval Services](#5).

---

## What is Tree-GRPO

Tree-GRPO is a reinforcement learning training system that teaches LLM agents to answer questions using external information retrieval. The system extends the Group Relative Policy Optimization (GRPO) algorithm by organizing rollout exploration as a **search tree** rather than independent trajectory chains.

The agent operates using the ReAct (Reasoning and Acting) framework, where it alternates between:
- **Search actions**: Query external retrieval systems (local wiki corpus or web search)
- **Answer actions**: Provide final answers based on gathered information

The core training pipeline consists of:

```mermaid
graph LR
    A["Training Data<br/>(Parquet Files)"] --> B["LLMGenerationTreeSearchManager"]
    B --> C["Actor Rollout<br/>(vLLM)"]
    C --> D["Tree Expansion<br/>(TreeNode)"]
    D --> E["Retrieval Services<br/>(Local/Bing)"]
    E --> D
    D --> F["Reward Calculation"]
    F --> G["Policy Optimization<br/>(veRL)"]
    G --> H["Updated Model<br/>(Checkpoints)"]
```

**Sources:** [README.md:1-155](), [Diagram 1: Overall System Architecture]

---

## Key Innovation: Tree-Based Rollout Strategy

The primary innovation of Tree-GRPO is replacing independent chain-based rollouts with a **tree-search rollout strategy** organized around ReAct step-level nodes. This architectural change delivers two major advantages:

### 1. Reduced Rollout Budget

Traditional GRPO generates multiple independent trajectories for each training sample. Tree-GRPO shares computation across related exploration paths by organizing them into a tree structure. This results in **75% reduction in computational cost** while achieving superior performance.

| Approach | Rollout Budget | Computational Cost |
|----------|----------------|-------------------|
| Baseline GRPO | 4x per sample | 100% |
| Tree-GRPO | 1x per sample | 25% |

### 2. Tree-Based Process Supervision Signal

Instead of treating entire trajectories as atomic units, Tree-GRPO provides token-level supervision signals derived from differential rewards across tree branches. The system computes rewards by:
1. Sampling `k` leaf nodes per tree
2. Calculating original reward scores for each leaf
3. Propagating scores through the tree using depth-first search (DFS)
4. Computing differential rewards between parent-child node pairs

This creates richer supervision that guides the model toward productive exploration strategies at each ReAct step.

**Sources:** [README.md:42-51](), [Diagram 3: Tree-GRPO vs GRPO Training Architecture]

---

## System Architecture

Tree-GRPO is organized into distinct layers with clear separation of concerns:

```mermaid
graph TB
    subgraph "Training Environment (Python 3.12.9)"
        VERL["veRL Framework"]
        VLLM["vLLM 0.8.5.post1<br/>Inference Engine"]
        MANAGER_TS["LLMGenerationTreeSearchManager<br/>(generation_ts.py)"]
        MANAGER["LLMGenerationManager<br/>(generation.py)"]
        TREENODE["TreeNode<br/>(tree_node.py)"]
        TENSOR["TensorHelper<br/>(tensor_helper.py)"]
    end
    
    subgraph "Retrieval Environment (Python 3.10.13)"
        FAISS["FAISS-GPU 1.7.3<br/>Vector Index"]
        E5["E5 Embeddings<br/>Wiki Corpus"]
        FASTAPI["FastAPI Server<br/>REST Endpoints"]
        REDIS["Redis Cache"]
    end
    
    subgraph "Data Layer"
        PARQUET["Parquet Training Data<br/>(ReAct Prompts)"]
        WIKI["wiki-18.jsonl<br/>Text Corpus"]
        INDEX["e5_Flat.index<br/>Vector Index"]
    end
    
    VERL --> VLLM
    MANAGER_TS --> VLLM
    MANAGER_TS --> TREENODE
    MANAGER_TS --> TENSOR
    MANAGER --> VLLM
    MANAGER --> TENSOR
    
    MANAGER_TS --> FASTAPI
    MANAGER --> FASTAPI
    
    FASTAPI --> FAISS
    FAISS --> INDEX
    E5 --> WIKI
    FASTAPI --> E5
    
    PARQUET --> MANAGER_TS
    PARQUET --> MANAGER
```

### Environment Isolation

The system uses **two isolated Python environments** to prevent dependency conflicts:

- **`treegrpo` (Python 3.12.9)**: Contains the RL training components including the veRL framework, vLLM for efficient LLM inference, PyTorch 2.6.0, and flash-attention for optimized attention mechanisms. This environment runs the core training loops and policy optimization.

- **`retriever` (Python 3.10.13)**: Hosts the retrieval services with FAISS-GPU for vector search, Pyserini for information retrieval, and FastAPI for REST API endpoints. This environment provides search functionality to the RL training process via HTTP communication.

**Sources:** [README.md:55-80](), [Diagram 5: Component Dependency and Technology Stack]

---

## Core Components Mapping

The following table maps high-level system concepts to concrete code entities:

| System Concept | Code Entity | File Path | Purpose |
|----------------|-------------|-----------|---------|
| Tree-based rollout manager | `LLMGenerationTreeSearchManager` | `search_r1/generation_ts.py` | Orchestrates tree search exploration |
| Chain-based rollout manager | `LLMGenerationManager` | `search_r1/generation.py` | Baseline independent chain sampling |
| Tree data structure | `TreeNode` | `search_r1/tree_node.py` | Maintains tree state and computes rewards |
| Tensor utilities | `TensorHelper` | `search_r1/tensor_helper.py` | Handles tensor manipulations for rollouts |
| Local retrieval | REST endpoint | `search_func/local_search_server.py` | E5 + FAISS based wiki search |
| Web retrieval | REST endpoint | `search_func/bing_search_server.py` | Bing API with Redis caching |
| RL framework | `veRL` | External dependency | Policy optimization and distributed training |
| Inference engine | `vLLM` | External dependency | Efficient batched LLM generation |

---

## Tree-GRPO vs Baseline GRPO

The following diagram illustrates the architectural differences between the two approaches:

```mermaid
graph TB
    subgraph "Baseline GRPO (Chain-Based)"
        B_DATA["Training Sample"] --> B_GEN["LLMGenerationManager.generate_sequences()"]
        B_GEN --> B_C1["Chain 1<br/>(Independent)"]
        B_GEN --> B_C2["Chain 2<br/>(Independent)"]
        B_GEN --> B_C3["Chain 3<br/>(Independent)"]
        B_GEN --> B_C4["Chain 4<br/>(Independent)"]
        B_C1 --> B_REWARD["Trajectory-Level<br/>Rewards"]
        B_C2 --> B_REWARD
        B_C3 --> B_REWARD
        B_C4 --> B_REWARD
        B_REWARD --> B_OPT["Policy Update"]
    end
    
    subgraph "Tree-GRPO (Tree-Based)"
        T_DATA["Training Sample"] --> T_GEN["LLMGenerationTreeSearchManager.generate_sequences()"]
        T_GEN --> T_INIT["Initialize m Trees<br/>(TreeNode roots)"]
        T_INIT --> T_EXPAND["Expand n Nodes<br/>(l iterations)"]
        T_EXPAND --> T_TREE["Tree Structure<br/>(Shared Computation)"]
        T_TREE --> T_SAMPLE["Sample k Leaves<br/>per Tree"]
        T_SAMPLE --> T_DFS["DFS Score<br/>Propagation"]
        T_DFS --> T_DIFF["Differential<br/>Token-Level Rewards"]
        T_DIFF --> T_OPT["Policy Update"]
    end
```

### Computational Efficiency

Tree-GRPO parameters (`m`, `n`, `l`) control the exploration budget:
- **`m`**: Number of initial trees (typically 1)
- **`n`**: Number of nodes to expand per iteration
- **`l`**: Number of expansion iterations
- **`k`**: Number of leaf samples per tree for reward computation

For equivalent exploration coverage, Tree-GRPO requires significantly fewer LLM forward passes because tree branches share prefixes. For example, when `m=1, n=3, l=2`, the system explores multiple paths while only generating unique continuations from divergence points.

### Supervision Signal Quality

| Aspect | Baseline GRPO | Tree-GRPO |
|--------|---------------|-----------|
| **Granularity** | Trajectory-level | Token-level (via tree structure) |
| **Signal source** | Final reward only | Differential rewards across branches |
| **Coverage** | Independent samples | Systematically explored tree paths |
| **Efficiency** | 4 independent chains | 1 tree with shared computation |

**Sources:** [README.md:42-51](), [Diagram 3: Tree-GRPO vs GRPO Training Architecture], [Diagram 4: Tree-Search Generation Detailed Flow]

---

## Performance Results

Based on experiments with Qwen2.5 and Llama3.2 models across multiple question-answering datasets:

### Single-Hop QA Results (Qwen2.5-3b)

| Method | NQ | TriviaQA | PopQA | Average |
|--------|-----|----------|-------|---------|
| GRPO | 44.4 | 58.0 | 42.0 | 48.1 |
| Tree-GRPO | 46.8 | 59.7 | 43.6 | **50.0** |

### Multi-Hop QA Results (Qwen2.5-3b)

| Method | HotpotQA | 2WikiMultihopQA | MuSiQue | Bamboogle | Average |
|--------|----------|-----------------|---------|-----------|---------|
| GRPO | 39.0 | 36.3 | 15.2 | 36.8 | 31.8 |
| Tree-GRPO | 42.4 | 43.7 | 17.8 | 43.2 | **36.8** |

Tree-GRPO demonstrates **consistent improvements** across model sizes (1.5B to 14B parameters) and architectures (Qwen2.5, Llama3.2), with particularly strong gains on multi-hop reasoning tasks that require multiple retrieval steps.

Full training logs are available on [SwanLab](https://swanlab.cn/@yux1ang/Tree-GRPO/overview).

**Sources:** [README.md:126-141]()

---

## Technology Stack Summary

```mermaid
graph TB
    subgraph "Deep Learning Stack"
        TORCH["PyTorch 2.6.0"]
        FLASH["flash-attn"]
        VLLM["vLLM 0.8.5.post1"]
    end
    
    subgraph "RL Framework"
        VERL["veRL<br/>(volcengine/verl)"]
        HYDRA["Hydra Configuration"]
        TENSORDICT["TensorDict"]
    end
    
    subgraph "Retrieval Stack"
        FAISS["FAISS-GPU 1.7.3"]
        PYSERINI["Pyserini"]
        TRANSFORMERS["Transformers"]
        HF["Hugging Face Hub"]
    end
    
    subgraph "Infrastructure"
        FASTAPI["FastAPI + Uvicorn"]
        REDIS["Redis"]
        SWANLAB["SwanLab<br/>(Experiment Tracking)"]
    end
    
    VERL --> TORCH
    VLLM --> TORCH
    FLASH --> TORCH
    FAISS --> TRANSFORMERS
    PYSERINI --> TRANSFORMERS
```

### Key Dependencies

- **veRL Framework**: Provides distributed RL training infrastructure with FSDP and Megatron-LM backend support
- **vLLM**: High-throughput LLM inference engine with PagedAttention for efficient memory management
- **FAISS-GPU**: Enables rapid similarity search over E5 embeddings for local retrieval
- **FastAPI**: Exposes retrieval services as REST endpoints for cross-environment communication

**Sources:** [README.md:55-80](), [Diagram 5: Component Dependency and Technology Stack]

---

## Data Flow Overview

The complete training pipeline follows this flow:

```mermaid
graph LR
    A["Raw QA Datasets"] --> B["Processing Scripts<br/>(data_process_*.sh)"]
    B --> C["Parquet Files<br/>(ReAct Prompts)"]
    
    D["Wiki Corpus<br/>(HuggingFace)"] --> E["E5 Index +<br/>JSONL Corpus"]
    E --> F["Retrieval Server<br/>(FastAPI)"]
    
    C --> G["TreeSearchManager"]
    F --> G
    G --> H["vLLM Actor<br/>Rollout"]
    H --> I["TreeNode<br/>Structure"]
    I --> J["Reward<br/>Computation"]
    J --> K["veRL Policy<br/>Optimization"]
    K --> L["Model<br/>Checkpoints"]
```

1. **Data Preparation**: Raw QA datasets (HotpotQA, NQ, TriviaQA, etc.) are processed into parquet format with ReAct-style prompts containing `<search>` and `<answer>` tags
2. **Retrieval Setup**: Wiki-18 corpus with E5 embeddings is downloaded and served via FAISS-backed REST API
3. **RL Training**: `LLMGenerationTreeSearchManager` orchestrates tree-based exploration using vLLM for generation
4. **Reward & Optimization**: `TreeNode` structures compute differential rewards, which veRL uses for policy gradient updates
5. **Model Checkpointing**: Trained models are saved and can be converted to Hugging Face format for deployment

**Sources:** [README.md:83-124](), [Diagram 2: Data Processing Pipeline Flow]

---

## Repository Structure

The codebase is organized as follows:

- **`search_r1/`**: Core Python package containing generation managers, tree structures, and tensor utilities
- **`search_func/`**: Retrieval service implementations (local and web search servers)
- **`scripts/`**: Shell scripts for data download, processing, and training workflows
- **`examples/`**: Training configuration files and launch scripts for different experimental settings

For detailed package architecture, see [Package Architecture](#9).

**Sources:** Repository file structure analysis

---

