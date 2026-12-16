# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This guide provides complete instructions for setting up the Tree-GRPO development environment and preparing data for training. By following these steps, you will establish two isolated Python environments, download and process QA datasets, and launch retrieval services required for RL training.

**Scope**: This page covers initial setup through launching retrieval servers. For details on running actual training experiments, see [Training Workflows](#6). For understanding the algorithms being trained, see [Core Algorithms](#3).

**Child Pages**:
- [Environment Setup](#2.1) - Installing dependencies for both environments
- [Data Preparation](#2.2) - Downloading and processing datasets  
- [Launching Retrieval Services](#2.3) - Starting search backends

---

## Prerequisites

Before beginning, ensure you have:
- **Conda/Anaconda** installed for environment management
- **CUDA-compatible GPU** with sufficient VRAM (recommended: A100/H100 for training)
- **Disk space**: ~100GB for wiki corpus, processed datasets, and model checkpoints
- **Network access** to Hugging Face Hub for downloading datasets and models

**Sources**: [README.md:54-97]()

---

## Setup Overview

The complete setup process follows a sequential workflow with two parallel tracks: environment preparation and data preparation. These converge when launching training.

### Setup Workflow Sequence

```mermaid
flowchart TD
    START["Start Setup Process"]
    
    subgraph "Environment Track"
        ENV_RL["Create treegrpo environment<br/>(Python 3.12.9)"]
        INSTALL_RL["Install RL dependencies:<br/>torch, vllm, verl, flash-attn"]
        ENV_RET["Create retriever environment<br/>(Python 3.10.13)"]
        INSTALL_RET["Install retriever dependencies:<br/>transformers, faiss-gpu, fastapi"]
    end
    
    subgraph "Data Track"
        DOWNLOAD["Run scripts/download.py<br/>Download wiki corpus + E5 index"]
        DECOMPRESS["Concatenate index parts<br/>Decompress wiki-18.jsonl.gz"]
        PROCESS_MULTI["Run data_process_multihop.sh<br/>Process HotpotQA, 2Wiki, MuSiQue, Bamboogle"]
        PROCESS_SINGLE["Run data_process_single.sh<br/>Process NQ, TriviaQA, PopQA"]
    end
    
    subgraph "Service Launch"
        LAUNCH_LOCAL["Launch retrieval_launch.sh<br/>(for local QA tasks)"]
        LAUNCH_BING["Launch bing_search_launch.sh<br/>(for web-agent tasks)"]
    end
    
    READY["Ready for RL Training"]
    
    START --> ENV_RL
    START --> DOWNLOAD
    
    ENV_RL --> INSTALL_RL
    INSTALL_RL --> ENV_RET
    ENV_RET --> INSTALL_RET
    
    DOWNLOAD --> DECOMPRESS
    DECOMPRESS --> PROCESS_MULTI
    DECOMPRESS --> PROCESS_SINGLE
    
    INSTALL_RET --> LAUNCH_LOCAL
    INSTALL_RET --> LAUNCH_BING
    PROCESS_MULTI --> LAUNCH_LOCAL
    PROCESS_SINGLE --> LAUNCH_LOCAL
    
    INSTALL_RL --> READY
    LAUNCH_LOCAL --> READY
    LAUNCH_BING --> READY
```

**Explanation**: The setup process divides into two independent tracks that can proceed in parallel. The **Environment Track** creates two isolated conda environments with different Python versions to avoid dependency conflicts. The **Data Track** downloads the Wikipedia corpus and processes QA datasets into training-ready parquet format. These tracks converge when launching retrieval services, which require both the retriever environment and processed data. Only after all components are ready can RL training begin.

**Sources**: [README.md:54-124]()

---

## Dual Environment Architecture

Tree-GRPO uses two separate conda environments to isolate incompatible dependencies. This design prevents version conflicts while enabling specialized optimization for each layer.

### Environment Component Mapping

```mermaid
graph TB
    subgraph CONDA["Conda Environment Manager"]
        subgraph ENV_RL["treegrpo<br/>(Python 3.12.9)"]
            TORCH_RL["torch==2.6.0<br/>torchvision==0.21.0<br/>torchaudio==2.6.0"]
            VLLM["vllm==0.8.5.post1<br/>(Efficient LLM Inference)"]
            VERL["verl framework<br/>(pip install -e .)"]
            FLASH["flash-attn<br/>(Optimized Attention)"]
            SWANLAB["swanlab<br/>(Experiment Tracking)"]
        end
        
        subgraph ENV_RET["retriever<br/>(Python 3.10.13)"]
            TORCH_RET["torch==2.6.0<br/>torchvision==0.21.0<br/>torchaudio==2.6.0"]
            TRANSFORMERS["transformers<br/>(Model Loading)"]
            DATASETS["datasets<br/>(Data Pipeline)"]
            PYSERINI["pyserini<br/>(IR Backend)"]
            FAISS["faiss-gpu==1.7.3<br/>(Vector Search)"]
            FASTAPI["fastapi + uvicorn<br/>(REST API Server)"]
        end
    end
    
    subgraph SCRIPTS["Shell Scripts"]
        TRAIN_GRPO["train_multihopqa_grpo.sh"]
        TRAIN_TREE["train_multihopqa_tree_search.sh"]
        RET_LAUNCH["retrieval_launch.sh"]
        BING_LAUNCH["bing_search_launch.sh"]
    end
    
    subgraph DATA["Data Files"]
        INDEX["e5_Flat.index"]
        CORPUS["wiki-18.jsonl"]
        PARQUET["*.parquet<br/>(Processed QA Datasets)"]
    end
    
    TRAIN_GRPO -.requires.-> ENV_RL
    TRAIN_TREE -.requires.-> ENV_RL
    RET_LAUNCH -.requires.-> ENV_RET
    BING_LAUNCH -.requires.-> ENV_RET
    
    RET_LAUNCH -.loads.-> INDEX
    RET_LAUNCH -.loads.-> CORPUS
    TRAIN_GRPO -.loads.-> PARQUET
    TRAIN_TREE -.loads.-> PARQUET
    
    TRAIN_GRPO -.HTTP requests.-> RET_LAUNCH
    TRAIN_TREE -.HTTP requests.-> RET_LAUNCH
    TRAIN_GRPO -.HTTP requests.-> BING_LAUNCH
    TRAIN_TREE -.HTTP requests.-> BING_LAUNCH
```

**Explanation**: The `treegrpo` environment (Python 3.12.9) contains RL training components including the veRL framework, vLLM for efficient inference, and flash-attention for optimization. The `retriever` environment (Python 3.10.13) runs separate search services with FAISS for vector search and FastAPI for REST endpoints. Training scripts in the RL environment communicate with retrieval servers via HTTP, enabling complete isolation between training and retrieval dependencies.

**Sources**: [README.md:58-80](), [pyproject.toml:1-83](), [requirements.txt:1-13]()

---

## Key Setup Scripts

The following table summarizes the primary scripts and configuration files used during setup:

| Script/File | Environment | Purpose | Key Dependencies |
|------------|-------------|---------|------------------|
| `scripts/download.py` | retriever | Downloads wiki-18 corpus and E5 index from Hugging Face | `datasets`, `huggingface_hub` |
| `scripts/data_process/data_process_multihop.sh` | retriever | Processes HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle datasets | `transformers`, `datasets` |
| `scripts/data_process/data_process_single.sh` | retriever | Processes Natural Questions, TriviaQA, PopQA datasets | `transformers`, `datasets` |
| `retrieval_launch.sh` | retriever | Launches local E5-based retrieval server with FAISS | `faiss-gpu`, `fastapi`, `uvicorn` |
| `bing_search_launch.sh` | retriever | Launches Bing search API server with Redis caching | `fastapi`, `uvicorn`, `redis` |
| `train_multihopqa_grpo.sh` | treegrpo | Executes baseline GRPO training | `verl`, `vllm`, `torch` |
| `train_multihopqa_tree_search.sh` | treegrpo | Executes Tree-GRPO training | `verl`, `vllm`, `torch` |
| `pyproject.toml` | - | Defines veRL package metadata and dependencies | - |
| `requirements.txt` | - | Lists additional Python dependencies | - |

**Sources**: [README.md:86-124](), [pyproject.toml:20-48](), [requirements.txt:1-13]()

---

## Data Processing Pipeline

After environment setup, the data preparation workflow transforms raw datasets into training-ready format with ReAct-style prompts and reward signals.

### Data Flow from Download to Training

```mermaid
flowchart LR
    subgraph HF["Hugging Face Hub"]
        WIKI_INDEX["wiki-18-e5-index<br/>(E5 embeddings)"]
        WIKI_CORPUS["wiki-18-corpus<br/>(Text articles)"]
    end
    
    subgraph DOWNLOAD["Download Phase"]
        DL_SCRIPT["scripts/download.py<br/>--save_path /path/to/save"]
        CAT["cat part_* > e5_Flat.index"]
        GUNZIP["gzip -d wiki-18.jsonl.gz"]
    end
    
    subgraph PROCESS["Processing Phase"]
        MULTI_SH["data_process_multihop.sh<br/>(HotpotQA, 2Wiki, MuSiQue, Bamboogle)"]
        SINGLE_SH["data_process_single.sh<br/>(NQ, TriviaQA, PopQA)"]
    end
    
    subgraph OUTPUT["Processed Outputs"]
        INDEX_FILE["e5_Flat.index<br/>(Vector index)"]
        CORPUS_FILE["wiki-18.jsonl<br/>(Text corpus)"]
        TRAIN_PARQUET["*_train.parquet<br/>(Training data with prompts)"]
        TEST_PARQUET["*_test.parquet<br/>(Test data with prompts)"]
    end
    
    subgraph SERVICES["Retrieval Services"]
        LOCAL_SERVER["retrieval_launch.sh<br/>(FastAPI + FAISS)"]
    end
    
    subgraph TRAINING["RL Training"]
        TRAIN_SCRIPT["train_multihopqa_*.sh<br/>(veRL + vLLM)"]
    end
    
    WIKI_INDEX --> DL_SCRIPT
    WIKI_CORPUS --> DL_SCRIPT
    
    DL_SCRIPT --> CAT
    DL_SCRIPT --> GUNZIP
    
    CAT --> INDEX_FILE
    GUNZIP --> CORPUS_FILE
    
    MULTI_SH --> TRAIN_PARQUET
    MULTI_SH --> TEST_PARQUET
    SINGLE_SH --> TRAIN_PARQUET
    SINGLE_SH --> TEST_PARQUET
    
    INDEX_FILE --> LOCAL_SERVER
    CORPUS_FILE --> LOCAL_SERVER
    TRAIN_PARQUET --> TRAIN_SCRIPT
    TEST_PARQUET --> TRAIN_SCRIPT
    LOCAL_SERVER -.provides context.-> TRAIN_SCRIPT
```

**Explanation**: The data pipeline begins by downloading pre-built E5 embeddings and Wikipedia articles from Hugging Face using `scripts/download.py`. Downloaded index parts are concatenated into a single FAISS-compatible file, and the compressed corpus is decompressed. Processing scripts then transform raw QA datasets by adding ReAct-style prompts (with `<search>`, `<information>`, and `<answer>` tags) and computing reward signals. The resulting parquet files contain structured training examples, while the index and corpus power the local retrieval server that provides context during RL rollouts.

**Sources**: [README.md:83-98]()

---

## Environment Isolation Rationale

**Why two separate environments?**

The dual-environment design addresses critical dependency conflicts:

1. **Python Version Requirements**: 
   - `vllm==0.8.5.post1` requires Python 3.12+ for optimal performance
   - `faiss-gpu==1.7.3` has better compatibility with Python 3.10
   - Different versions prevent environment creation with all dependencies

2. **Package Conflicts**:
   - The veRL framework and vLLM use newer PyTorch features
   - Pyserini and some retrieval utilities have stricter version constraints
   - Isolating environments prevents cascading dependency resolution failures

3. **Service Separation**:
   - Retrieval servers run as independent HTTP services
   - RL training processes can restart without affecting retrieval caches
   - Enables deployment of retrieval services on separate machines if needed

4. **Development Workflow**:
   - Retrieval server remains stable while experimenting with RL configurations
   - Different teams can work on retrieval vs. training independently
   - Simplifies debugging by isolating component failures

**Communication**: The RL training environment communicates with retrieval services exclusively through HTTP REST APIs (typically on `localhost:8000` for local retrieval or configured ports for Bing search). This architectural boundary ensures complete dependency isolation while maintaining functional integration.

**Sources**: [README.md:58-80]()

---

## Quick Start Command Reference

For users who want immediate commands without detailed explanations:

### 1. Create Environments

```bash
# RL environment
conda create -n treegrpo python=3.12.9
conda activate treegrpo
pip install torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0  
pip install vllm==0.8.5.post1
pip install -e .
pip install flash-attn --no-build-isolation
pip install swanlab

# Retriever environment
conda create -n retriever python=3.10.13
conda activate retriever
pip install torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0  
pip install transformers datasets pyserini
pip install faiss-gpu==1.7.3
pip install uvicorn fastapi
```

### 2. Download and Process Data

```bash
# Download wiki data
save_path=/path/to/save
python scripts/download.py --save_path $save_path
cat $save_path/part_* > $save_path/e5_Flat.index
gzip -d $save_path/wiki-18.jsonl.gz

# Process QA datasets
bash scripts/data_process/data_process_multihop.sh
bash scripts/data_process/data_process_single.sh
```

### 3. Launch Services

```bash
# Local retrieval server
conda activate retriever
bash retrieval_launch.sh

# OR Bing search server (for web-agent tasks)
bash bing_search_launch.sh
```

### 4. Run Training

```bash
conda activate treegrpo

# Baseline GRPO
bash train_multihopqa_grpo.sh

# Tree-GRPO
bash train_multihopqa_tree_search.sh
```

**Sources**: [README.md:54-124]()

---

## Next Steps

After completing setup:

1. **Verify Installation**: Test that both environments are properly configured and retrieval services respond to requests. See [Launching Retrieval Services](#2.3) for verification steps.

2. **Understand Data Format**: Review the structure of processed parquet files to understand how prompts and rewards are organized. See [QA Dataset Processing](#4.2).

3. **Run Initial Training**: Start with a small-scale experiment to verify end-to-end functionality before launching full training runs. See [Training Workflows](#6).

4. **Monitor Experiments**: Use SwanLab or other tracking tools to observe training progress and compare Tree-GRPO vs. baseline GRPO performance. Training logs are available at the [SwanLab dashboard](https://swanlab.cn/@yux1ang/Tree-GRPO/overview).

For detailed explanations of each setup phase, consult the child pages:
- [Environment Setup](#2.1) - Comprehensive dependency installation guide
- [Data Preparation](#2.2) - Dataset download and processing details
- [Launching Retrieval Services](#2.3) - Service configuration and verification

**Sources**: [README.md:126-127]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the installation and configuration of dependencies required to run Tree-GRPO experiments. The system requires two isolated Python environments to prevent dependency conflicts between the RL training framework and the information retrieval services.

For guidance on downloading and processing datasets after environment setup, see [Data Preparation](#2.2). For instructions on launching the retrieval servers, see [Launching Retrieval Services](#2.3).

## Architecture Overview

Tree-GRPO employs a **dual-environment architecture** with two separate conda environments running different Python versions:

| Environment | Python Version | Primary Purpose | Key Dependencies |
|------------|----------------|-----------------|------------------|
| `treegrpo` | 3.12.9 | RL training with veRL framework | vLLM, PyTorch, flash-attn, swanlab |
| `retriever` | 3.10.13 | Information retrieval services | FAISS, pyserini, FastAPI, transformers |

This separation prevents dependency conflicts while enabling specialized optimization for each layer. The RL environment runs the core training loop and policy optimization, while the retriever environment provides REST API services for document search during rollout generation.

```mermaid
graph TB
    subgraph ENV_RL["treegrpo Environment (Python 3.12.9)"]
        TORCH_RL["PyTorch 2.6.0"]
        VLLM["vLLM 0.8.5.post1"]
        VERL["veRL Framework"]
        FLASH["flash-attn"]
        SWAN["swanlab"]
        
        VERL --> TORCH_RL
        VLLM --> TORCH_RL
        FLASH --> TORCH_RL
    end
    
    subgraph ENV_RET["retriever Environment (Python 3.10.13)"]
        TORCH_RET["PyTorch 2.6.0"]
        TRANSFORMERS["transformers"]
        DATASETS["datasets"]
        PYSERINI["pyserini"]
        FAISS["faiss-gpu 1.7.3"]
        FASTAPI["FastAPI + uvicorn"]
        
        PYSERINI --> TORCH_RET
        FAISS --> TORCH_RET
    end
    
    subgraph RUNTIME["Runtime Communication"]
        HTTP["HTTP REST API<br/>localhost:8000"]
    end
    
    ENV_RL -->|"Search Requests"| HTTP
    HTTP -->|"Search Results"| ENV_RET
    
    TRAINING["train_multihopqa_tree_search.sh<br/>train_multihopqa_grpo.sh"]
    SERVICES["retrieval_launch.sh<br/>bing_search_launch.sh"]
    
    TRAINING -.runs in.-> ENV_RL
    SERVICES -.runs in.-> ENV_RET
```

**Sources:** [README.md:55-80](), [Diagram 5: Component Dependency and Technology Stack]

## RL Environment Installation

The RL environment (`treegrpo`) hosts the core reinforcement learning training pipeline including the veRL framework, vLLM inference engine, and flash-attention optimizations.

### Create Conda Environment

First, create a new conda environment with Python 3.12.9:

```bash
conda create -n treegrpo python=3.12.9
conda activate treegrpo
```

### Install PyTorch

Install PyTorch 2.6.0 with CUDA support for GPU acceleration:

```bash
pip install torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0
```

**Sources:** [README.md:58-61]()

### Install vLLM

Install vLLM 0.8.5.post1 for efficient LLM inference during rollout generation:

```bash
pip install vllm==0.8.5.post1
```

The vLLM library provides optimized model serving for the actor rollout process, enabling high-throughput generation during tree search exploration. It is used by both `LLMGenerationManager` and `LLMGenerationTreeSearchManager` classes.

**Sources:** [README.md:62](), [Diagram 1: Overall System Architecture]

### Install veRL Framework

Install the veRL framework in editable mode from the repository root:

```bash
pip install -e .
```

This installs the `verl` package defined in [pyproject.toml:20-48]() with its core dependencies including:
- `accelerate` - Distributed training utilities
- `hydra-core` - Configuration management
- `tensordict` - Structured tensor operations
- `datasets` - Data loading pipeline
- `numpy` - Numerical computing

The editable installation allows modifications to the veRL codebase to take effect immediately without reinstallation.

**Sources:** [README.md:63-64](), [pyproject.toml:1-83]()

### Install Flash Attention

Install flash-attn for optimized attention computation:

```bash
pip install flash-attn --no-build-isolation
```

The `--no-build-isolation` flag is required to ensure the build process can access PyTorch headers installed in the previous step. Flash attention significantly accelerates transformer inference during policy rollouts.

**Sources:** [README.md:65-66]()

### Install SwanLab

Install SwanLab for experiment tracking and visualization:

```bash
pip install swanlab
```

SwanLab is used to track training metrics, reward curves, and model performance across experiments. Training logs can be viewed at the project's [SwanLab dashboard](https://swanlab.cn/@yux1ang/Tree-GRPO/overview).

**Sources:** [README.md:67](), [README.md:127]()

### Complete Dependency List

The full dependency list for the RL environment is defined in [requirements.txt:1-13]() and [pyproject.toml:38-48](). Key packages include:

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.6.0 | Deep learning framework |
| `vllm` | 0.8.5.post1 | Efficient LLM inference |
| `flash-attn` | latest | Optimized attention kernels |
| `swanlab` | latest | Experiment tracking |
| `accelerate` | latest | Distributed training |
| `hydra-core` | latest | Configuration management |
| `tensordict` | latest | Tensor data structures |
| `datasets` | latest | Dataset loading |
| `transformers` | latest | Model implementations |

**Sources:** [requirements.txt:1-13](), [pyproject.toml:38-48]()

## Retriever Environment Installation

The retriever environment (`retriever`) runs FastAPI-based REST services that provide document search capabilities to the RL training process via HTTP.

### Create Conda Environment

Create a separate conda environment with Python 3.10.13:

```bash
conda create -n retriever python=3.10.13
conda activate retriever
```

The older Python version (3.10.13 vs 3.12.9) is required for compatibility with the pyserini library and its underlying Anserini Java dependencies.

**Sources:** [README.md:71-72]()

### Install PyTorch

Install the same PyTorch 2.6.0 version for tensor operations:

```bash
pip install torch==2.6.0 torchvision==0.21.0 torchaudio==2.6.0
```

**Sources:** [README.md:73-74]()

### Install Retrieval Libraries

Install core retrieval and NLP libraries:

```bash
pip install transformers datasets pyserini
```

These packages provide:
- `transformers` - Loading E5 embedding models
- `datasets` - Loading wiki corpus data
- `pyserini` - BM25 and sparse retrieval backends

**Sources:** [README.md:75]()

### Install FAISS with GPU Support

Install the GPU-accelerated version of FAISS for efficient vector search:

```bash
pip install faiss-gpu==1.7.3
```

**Critical:** The GPU version (`faiss-gpu`) is required for efficient RL rollout performance. The CPU version (`faiss-cpu`) will cause severe bottlenecks during tree search generation, as each rollout requires multiple vector similarity queries. The E5 embedding index loaded by the local retrieval server performs nearest neighbor search using FAISS.

**Sources:** [README.md:76-77]()

### Install API Server Libraries

Install FastAPI and Uvicorn for REST API services:

```bash
pip install uvicorn fastapi
```

These libraries power the HTTP servers launched by `retrieval_launch.sh` and `bing_search_launch.sh`, which expose search endpoints consumed by the RL training process.

**Sources:** [README.md:78-79]()

## Environment Dependency Flow

```mermaid
graph LR
    subgraph INSTALL["Installation Order"]
        STEP1["1. Create Conda Env"]
        STEP2["2. Install PyTorch"]
        STEP3["3. Install Framework<br/>(veRL or Libraries)"]
        STEP4["4. Install Specialized<br/>(flash-attn or FAISS)"]
        STEP5["5. Install Utilities<br/>(swanlab or FastAPI)"]
        
        STEP1 --> STEP2
        STEP2 --> STEP3
        STEP3 --> STEP4
        STEP4 --> STEP5
    end
    
    subgraph RL_ENV["treegrpo Environment"]
        PY_RL["Python 3.12.9"]
        PT_RL["PyTorch 2.6.0"]
        VERL_PKG["verl package<br/>pyproject.toml"]
        FLASH_PKG["flash-attn"]
        SWAN_PKG["swanlab"]
        
        PY_RL --> PT_RL
        PT_RL --> VERL_PKG
        VERL_PKG --> FLASH_PKG
        FLASH_PKG --> SWAN_PKG
    end
    
    subgraph RET_ENV["retriever Environment"]
        PY_RET["Python 3.10.13"]
        PT_RET["PyTorch 2.6.0"]
        LIBS["transformers<br/>datasets<br/>pyserini"]
        FAISS_PKG["faiss-gpu 1.7.3"]
        API_PKG["fastapi<br/>uvicorn"]
        
        PY_RET --> PT_RET
        PT_RET --> LIBS
        LIBS --> FAISS_PKG
        FAISS_PKG --> API_PKG
    end
    
    INSTALL -.guides.-> RL_ENV
    INSTALL -.guides.-> RET_ENV
```

**Sources:** [README.md:55-80](), [Diagram 5: Component Dependency and Technology Stack]

## Verification Steps

After completing both environment installations, verify the setup:

### Verify RL Environment

Activate the `treegrpo` environment and check key imports:

```bash
conda activate treegrpo
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import vllm; print(f'vLLM: {vllm.__version__}')"
python -c "import verl; print('veRL imported successfully')"
python -c "import flash_attn; print('flash-attn imported successfully')"
python -c "import swanlab; print('swanlab imported successfully')"
```

Expected output should show:
- PyTorch version 2.6.0
- vLLM version 0.8.5.post1
- Successful imports for veRL, flash-attn, and swanlab

### Verify Retriever Environment

Activate the `retriever` environment and check retrieval libraries:

```bash
conda activate retriever
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import faiss; print(f'FAISS: {faiss.__version__}')"
python -c "import transformers; print('transformers imported successfully')"
python -c "import pyserini; print('pyserini imported successfully')"
python -c "import fastapi; print('fastapi imported successfully')"
```

Verify FAISS GPU support:

```bash
python -c "import faiss; print(f'GPU available: {faiss.get_num_gpus() > 0}')"
```

This should return `GPU available: True` if CUDA is properly configured.

**Sources:** [README.md:55-80]()

## Common Issues and Troubleshooting

### CUDA Compatibility

Both environments require compatible CUDA versions for PyTorch 2.6.0 and flash-attn. Ensure your system has:
- CUDA 11.8 or 12.1
- Compatible NVIDIA drivers (≥450.80.02 for CUDA 11.8)

Check CUDA availability:

```bash
python -c "import torch; print(torch.cuda.is_available())"
```

### Flash Attention Build Errors

If `pip install flash-attn --no-build-isolation` fails:
1. Ensure CUDA development toolkit is installed
2. Verify `nvcc` is in PATH: `nvcc --version`
3. Check that PyTorch CUDA version matches system CUDA: `python -c "import torch; print(torch.version.cuda)"`

### FAISS GPU Installation

If `faiss-gpu` installation fails or GPU is not detected:
1. Verify CUDA installation: `nvidia-smi`
2. Check compatibility between FAISS 1.7.3 and your CUDA version
3. Try installing from conda-forge: `conda install -c conda-forge faiss-gpu=1.7.3`

### Pyserini Java Dependencies

Pyserini requires Java 11 or higher. If imports fail:

```bash
java -version  # Should show Java 11+
```

Install Java if missing:

```bash
conda install -c conda-forge openjdk=11
```

**Sources:** [README.md:55-80]()

## Next Steps

With both environments installed and verified, proceed to:
1. **[Data Preparation](#2.2)** - Download wiki corpus and process QA datasets
2. **[Launching Retrieval Services](#2.3)** - Start local/Bing search servers
3. **[Tree-GRPO Training](#6.1)** - Execute RL training experiments

The environments must remain separate throughout all operations. Always activate the appropriate environment before running scripts:
- Use `conda activate treegrpo` for training scripts in `train_*.sh`
- Use `conda activate retriever` for retrieval servers in `*_launch.sh`

**Sources:** [README.md:83-124]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/data_process/data_process_multihop.sh](scripts/data_process/data_process_multihop.sh)
- [scripts/data_process/data_process_singlehop.sh](scripts/data_process/data_process_singlehop.sh)
- [scripts/download.py](scripts/download.py)
- [scripts/download.sh](scripts/download.sh)

</details>



## Purpose and Scope

This document covers the data preparation steps required before training Tree-GRPO models. Data preparation consists of two main tasks: downloading the Wikipedia corpus with pre-computed E5 embeddings, and processing raw QA datasets into training-ready parquet format.

For environment setup instructions, see [Environment Setup](#2.1). For launching the retrieval servers that use this prepared data, see [Launching Retrieval Services](#2.3). For detailed internals of the processing scripts, see [Data Processing](#4).

## Overview

Data preparation involves two independent workflows:

1. **Wikipedia Corpus Download**: Fetching pre-built FAISS index and wiki text corpus from Hugging Face
2. **QA Dataset Processing**: Converting raw QA datasets into ReAct-formatted parquet files with reward signals

The downloaded wiki corpus is used by the local retrieval server during training, while the processed parquet files contain the actual training prompts and test examples.

### Data Preparation Workflow

```mermaid
flowchart TB
    subgraph "Phase 1: Wiki Corpus Download"
        HF_INDEX["HuggingFace Dataset<br/>PeterJinGo/wiki-18-e5-index"]
        HF_CORPUS["HuggingFace Dataset<br/>PeterJinGo/wiki-18-corpus"]
        DOWNLOAD["scripts/download.py"]
        PARTS["part_aa, part_ab<br/>(split index files)"]
        GZ["wiki-18.jsonl.gz<br/>(compressed corpus)"]
        MERGE["cat part_* > e5_Flat.index"]
        DECOMPRESS["gzip -d wiki-18.jsonl.gz"]
        INDEX_FINAL["e5_Flat.index<br/>(FAISS vector index)"]
        CORPUS_FINAL["wiki-18.jsonl<br/>(text corpus)"]
    end
    
    subgraph "Phase 2: QA Dataset Processing"
        RAW_MULTI["Raw Multi-hop QA<br/>HotpotQA, 2WikiMultihopQA<br/>MuSiQue, Bamboogle"]
        RAW_SINGLE["Raw Single-hop QA<br/>Natural Questions<br/>TriviaQA, PopQA"]
        PROC_MULTI["scripts/data_process/<br/>data_process_multihop.sh"]
        PROC_SINGLE["scripts/data_process/<br/>data_process_singlehop.sh"]
        MERGE_SCRIPT["qa_search_train_merge.py<br/>qa_search_test_merge.py"]
        PARQUET_TRAIN["Training Parquet Files<br/>(with ReAct prompts)"]
        PARQUET_TEST["Testing Parquet Files<br/>(with ReAct prompts)"]
    end
    
    HF_INDEX --> DOWNLOAD
    HF_CORPUS --> DOWNLOAD
    DOWNLOAD --> PARTS
    DOWNLOAD --> GZ
    PARTS --> MERGE
    MERGE --> INDEX_FINAL
    GZ --> DECOMPRESS
    DECOMPRESS --> CORPUS_FINAL
    
    RAW_MULTI --> PROC_MULTI
    RAW_SINGLE --> PROC_SINGLE
    PROC_MULTI --> MERGE_SCRIPT
    PROC_SINGLE --> MERGE_SCRIPT
    MERGE_SCRIPT --> PARQUET_TRAIN
    MERGE_SCRIPT --> PARQUET_TEST
    
    INDEX_FINAL -.used by.-> RET_SERVER["Local Retrieval Server"]
    CORPUS_FINAL -.used by.-> RET_SERVER
    PARQUET_TRAIN -.fed into.-> TRAINING["RL Training Process"]
    PARQUET_TEST -.fed into.-> TRAINING
```

**Sources:** [README.md:83-98](), [scripts/download.py](), [scripts/data_process/data_process_multihop.sh](), [scripts/data_process/data_process_singlehop.sh]()

## Wikipedia Corpus Download

The system requires a pre-built Wikipedia corpus with E5 embeddings for retrieval during training. This data is hosted on Hugging Face and must be downloaded before launching retrieval services.

### Download Process

Execute the download script with a target save path:

```bash
save_path=/path/to/save/data
python scripts/download.py --save_path $save_path
```

The `download.py` script fetches three files from two Hugging Face repositories:

| Repository | Files | Purpose |
|------------|-------|---------|
| `PeterJinGo/wiki-18-e5-index` | `part_aa`, `part_ab` | Split FAISS index (reassembled locally) |
| `PeterJinGo/wiki-18-corpus` | `wiki-18.jsonl.gz` | Compressed Wikipedia text corpus |

**Sources:** [scripts/download.py:10-25](), [README.md:86-91]()

### Post-Download Processing

After download completes, two manual steps are required:

1. **Reassemble the FAISS index** from split parts:
```bash
cat $save_path/part_* > $save_path/e5_Flat.index
```

2. **Decompress the corpus**:
```bash
gzip -d $save_path/wiki-18.jsonl.gz
```

The resulting files are:
- `e5_Flat.index`: FAISS Flat index containing E5 embeddings for ~18M Wikipedia passages
- `wiki-18.jsonl`: Plaintext corpus with one passage per line in JSON format

These files are consumed by the local retrieval server (see [Local Retrieval Server](#5.1)).

**Sources:** [README.md:89-90](), [scripts/download.sh:6]()

### Download Script Implementation

```mermaid
flowchart LR
    SCRIPT["scripts/download.py"]
    ARG_REPO["--repo_id<br/>(default: wiki-18-e5-index)"]
    ARG_SAVE["--save_path<br/>(required)"]
    
    HF_FUNC["hf_hub_download()<br/>from huggingface_hub"]
    
    DOWNLOAD_INDEX["Download Index<br/>repo: wiki-18-e5-index<br/>files: part_aa, part_ab"]
    DOWNLOAD_CORPUS["Download Corpus<br/>repo: wiki-18-corpus<br/>file: wiki-18.jsonl.gz"]
    
    SCRIPT --> ARG_REPO
    SCRIPT --> ARG_SAVE
    SCRIPT --> HF_FUNC
    HF_FUNC --> DOWNLOAD_INDEX
    HF_FUNC --> DOWNLOAD_CORPUS
```

The script uses `hf_hub_download()` from the `huggingface_hub` library to fetch files from dataset repositories. Each file is downloaded to the specified `local_dir` parameter.

**Sources:** [scripts/download.py:1-25]()

## QA Dataset Processing

Raw QA datasets must be converted into a standardized parquet format with ReAct-style prompts before training. The system supports two categories of datasets:

### Multi-hop QA Processing

Multi-hop QA datasets require reasoning over multiple retrieval steps. Process these datasets using:

```bash
bash scripts/data_process/data_process_multihop.sh
```

The script processes the following datasets:

| Dataset | Training Set | Test Set | Description |
|---------|--------------|----------|-------------|
| HotpotQA | ✓ | ✓ | Multi-hop QA with explicit supporting facts |
| 2WikiMultihopQA | | ✓ | Wikipedia-based multi-hop reasoning |
| MuSiQue | | ✓ | Multi-hop questions with distractors |
| Bamboogle | | ✓ | Challenging multi-hop questions |

**Note:** Only HotpotQA is used for training; all four datasets are used for evaluation.

**Sources:** [scripts/data_process/data_process_multihop.sh](), [README.md:126-140]()

### Single-hop QA Processing

Single-hop QA datasets can be answered with a single retrieval step. Process these datasets using:

```bash
bash scripts/data_process/data_process_singlehop.sh
```

The script processes the following datasets:

| Dataset | Training Set | Test Set | Description |
|---------|--------------|----------|-------------|
| Natural Questions (NQ) | ✓ | ✓ | Google search queries with Wikipedia answers |
| TriviaQA | | ✓ | Trivia questions with evidence documents |
| PopQA | | ✓ | Entity popularity-based factoid questions |

**Note:** Only Natural Questions is used for training; all three datasets are used for evaluation.

**Sources:** [scripts/data_process/data_process_singlehop.sh](), [README.md:126-140]()

### Processing Script Structure

```mermaid
flowchart TB
    subgraph "Multi-hop Processing"
        MULTI_SHELL["data_process_multihop.sh"]
        MULTI_TRAIN["qa_search_train_merge.py<br/>--data_sources hotpotqa"]
        MULTI_TEST["qa_search_test_merge.py<br/>--data_sources hotpotqa,2wikimultihopqa,musique,bamboogle"]
        
        MULTI_SHELL --> MULTI_TRAIN
        MULTI_SHELL --> MULTI_TEST
    end
    
    subgraph "Single-hop Processing"
        SINGLE_SHELL["data_process_singlehop.sh"]
        SINGLE_TRAIN["qa_search_train_merge.py<br/>--data_sources nq"]
        SINGLE_TEST["qa_search_test_merge.py<br/>--data_sources nq,triviaqa,popqa"]
        
        SINGLE_SHELL --> SINGLE_TRAIN
        SINGLE_SHELL --> SINGLE_TEST
    end
    
    subgraph "Shared Scripts"
        MERGE_TRAIN["qa_search_train_merge.py"]
        MERGE_TEST["qa_search_test_merge.py"]
    end
    
    MULTI_TRAIN -.calls.-> MERGE_TRAIN
    MULTI_TEST -.calls.-> MERGE_TEST
    SINGLE_TRAIN -.calls.-> MERGE_TRAIN
    SINGLE_TEST -.calls.-> MERGE_TEST
    
    MERGE_TRAIN --> OUT_TRAIN["Training Parquet<br/>(ReAct format)"]
    MERGE_TEST --> OUT_TEST["Testing Parquet<br/>(ReAct format)"]
```

Both shell scripts invoke the same Python scripts (`qa_search_train_merge.py` and `qa_search_test_merge.py`) with different `--data_sources` arguments. These scripts:

1. Load raw QA datasets from disk or Hugging Face
2. Format questions into ReAct-style prompts with `<search>` and `<answer>` tags
3. Add reward signal configurations
4. Save as parquet files for efficient loading during training

For detailed processing logic, see [QA Dataset Processing](#4.2).

**Sources:** [scripts/data_process/data_process_multihop.sh:4-10](), [scripts/data_process/data_process_singlehop.sh:4-10]()

### Configuration Requirements

Both processing scripts require two configuration variables at the top of the shell scripts:

| Variable | Purpose | Example |
|----------|---------|---------|
| `WORK_DIR` | Path to the Tree-GRPO repository | `/home/user/TreeGRPO` |
| `LOCAL_DIR` | Directory for storing processed data | `/home/user/data` |

These must be updated before running the scripts:

```bash
WORK_DIR=directory-to-code/TreeGRPO  # Update this path
LOCAL_DIR=directory-to-data           # Update this path
```

**Sources:** [scripts/data_process/data_process_multihop.sh:1-2](), [scripts/data_process/data_process_singlehop.sh:1-2]()

## Output Data Format

After processing, the parquet files contain structured data ready for RL training. Each row represents a single training or testing example with the following conceptual structure:

| Field | Content |
|-------|---------|
| Question | Original QA question text |
| Prompt | ReAct-formatted prompt with system instructions |
| Ground Truth | Expected answer(s) for reward computation |
| Metadata | Dataset name, question ID, supporting facts (if applicable) |

The prompts follow the ReAct format with special tags:
- `<search>query</search>`: Triggers retrieval action
- `<information>results</information>`: System-injected search results
- `<answer>response</answer>`: Final answer output

These formatted prompts are consumed by the generation managers during rollout (see [Tree Search Manager](#3.1.1) and [Baseline GRPO Algorithm](#3.2)).

**Sources:** [README.md:93-98](), [scripts/data_process/data_process_multihop.sh](), [scripts/data_process/data_process_singlehop.sh]()

## Data Preparation Checklist

Before proceeding to training, ensure the following files exist:

### Wikipedia Corpus Files
- `$save_path/e5_Flat.index` (FAISS index, ~10GB)
- `$save_path/wiki-18.jsonl` (text corpus, ~5GB uncompressed)

### Processed QA Parquet Files
- Training parquet: Contains prompts from one primary dataset (HotpotQA or NQ)
- Testing parquet: Contains prompts from all evaluation datasets in the category

To verify successful processing, check that parquet files are non-empty and contain the expected number of examples. The exact file paths depend on the `LOCAL_DIR` configuration in the processing scripts.

**Sources:** [README.md:83-98]()

---

# Page: Launching Retrieval Services

# Launching Retrieval Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bing_search_launch.sh](bing_search_launch.sh)
- [local_retrieval_launch.sh](local_retrieval_launch.sh)

</details>



## Purpose and Scope

This page covers the setup and launch procedures for the retrieval services that provide information lookup capabilities to the LLM agent during reinforcement learning training. Tree-GRPO supports two retrieval backends: a local retrieval server for QA datasets and a web search server for web-agent scenarios.

For information about downloading and preparing the wiki corpus and index files required by the local retrieval server, see [Data Preparation](#2.2). For details on the retriever environment installation, see [Environment Setup](#2.1). For architecture details of the retrieval systems themselves, see [Retrieval Services](#5).

---

## Overview of Retrieval Services

Tree-GRPO provides two distinct retrieval backends to support different experimental scenarios:

| Service | Use Case | Corpus | Technology Stack |
|---------|----------|--------|------------------|
| **Local Retrieval Server** | Single-hop and multi-hop QA datasets (NQ, TriviaQA, PopQA, HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle) | Wikipedia dump (wiki-18) | E5 embeddings + FAISS |
| **Bing Search Server** | Web-agent QA with real-time web search | Live web content | Brightdata API + Redis cache |

Both services expose REST APIs that the LLM generation managers call during rollout to retrieve context for answering queries. The choice of retrieval backend is determined by the training scenario and specified in the training configuration files.

**Sources:** [README.md:102-113]()

---

## Prerequisites

Before launching retrieval services, ensure the following steps are completed:

1. **Retriever environment installed** - The `retriever` conda environment with Python 3.10.13 must be created and configured as described in [Environment Setup](#2.1)

2. **Data prepared** (for local retrieval only):
   - Wiki-18 corpus downloaded and decompressed at a known path
   - E5 FAISS index files downloaded and merged
   - See [Dataset Download](#4.1) for detailed procedures

3. **API credentials** (for Bing search only):
   - Valid Brightdata API key for Bing Search API access
   - Redis server accessible (optional but recommended for caching)

**Sources:** [README.md:70-80](), [README.md:84-91]()

---

## Local Retrieval Server

### Configuration Parameters

The local retrieval server is launched via the `local_retrieval_launch.sh` script, which requires configuration of four key file paths and retrieval parameters:

```bash
index_file=directory-to-index/e5_Flat.index
corpus_file=directory-to-wikicorpus/wiki-18-corpus/wiki-18.jsonl
retriever_name=e5
retriever_path=directory-to-model/e5-base-v2
```

| Parameter | Description | Required |
|-----------|-------------|----------|
| `index_path` | Path to the merged FAISS index file (`e5_Flat.index`) | Yes |
| `corpus_path` | Path to the decompressed wiki corpus (`wiki-18.jsonl`) | Yes |
| `topk` | Number of documents to retrieve per query (default: 3) | No |
| `retriever_name` | Name of the retriever model (must be `e5`) | Yes |
| `retriever_model` | Path to the E5 base model checkpoint | Yes |
| `faiss_gpu` | Flag to enable GPU-accelerated FAISS search | No |

**Important:** The `--faiss_gpu` flag is recommended for production use to ensure efficient retrieval during high-volume RL rollouts. Without GPU acceleration, retrieval latency may become a bottleneck.

**Sources:** [local_retrieval_launch.sh:1-18]()

### Launch Procedure

To launch the local retrieval server:

1. **Activate the retriever environment:**
   ```bash
   conda activate retriever
   ```

2. **Edit configuration paths** in `local_retrieval_launch.sh` to point to your actual file locations:
   - Update `index_file` to the merged FAISS index
   - Update `corpus_file` to the decompressed wiki-18 corpus
   - Update `retriever_path` to your E5 model directory

3. **Execute the launch script:**
   ```bash
   bash local_retrieval_launch.sh
   ```

The script will invoke `search_r1/search/retrieval_server.py` with the configured parameters and start a FastAPI server that listens for retrieval requests.

**Sources:** [README.md:102-106](), [local_retrieval_launch.sh:12-17]()

### Server Architecture

```mermaid
graph TB
    subgraph "Local Retrieval Server Process"
        FastAPI["FastAPI Server<br/>(retrieval_server.py)"]
        E5Model["E5 Base Encoder<br/>(retriever_model)"]
        FAISSIndex["FAISS GPU Index<br/>(e5_Flat.index)"]
        Corpus["Wiki-18 Corpus<br/>(wiki-18.jsonl)"]
    end
    
    subgraph "RL Training Process"
        GenMgr["LLMGenerationManager<br/>or TreeSearchManager"]
        SearchAction["<search> action parser"]
    end
    
    GenMgr --> SearchAction
    SearchAction -->|"HTTP POST /search"| FastAPI
    FastAPI --> E5Model
    E5Model -->|"query embedding"| FAISSIndex
    FAISSIndex -->|"document IDs"| Corpus
    Corpus -->|"document text"| FastAPI
    FastAPI -->|"<information> response"| SearchAction
    SearchAction --> GenMgr
```

**Diagram: Local Retrieval Server Request Flow**

The server encodes incoming search queries using the E5 model, performs approximate nearest neighbor search in the FAISS index, retrieves corresponding document texts from the corpus, and returns them as `<information>` tags to the LLM agent.

**Sources:** [local_retrieval_launch.sh:12-17]()

---

## Bing Search Server

### Configuration Parameters

The Bing search server is launched via the `bing_search_launch.sh` script and requires API credentials and cache configuration:

```bash
api_key=""  # Your Brightdata API key
cache_file="./search_cache.json"
```

| Parameter | Description | Required |
|-----------|-------------|----------|
| `api_key` | Brightdata API key for Bing Search API | Yes |
| `cache_file` | Path to JSON file for persistent cache storage | Yes |
| `warm_cache_on_start` | Flag to load cached results at startup | No |

The server uses a two-tier caching strategy:
- **Redis cache** - In-memory cache for fast lookup during training
- **File cache** - Persistent JSON storage that survives server restarts

**Sources:** [bing_search_launch.sh:1-12](), [README.md:108-113]()

### Launch Procedure

To launch the Bing search server:

1. **Activate the retriever environment:**
   ```bash
   conda activate retriever
   ```

2. **Configure API credentials** in `bing_search_launch.sh`:
   ```bash
   api_key="your-brightdata-api-key-here"
   cache_file="./search_cache.json"
   ```

3. **Ensure Redis is running** (optional but recommended):
   ```bash
   # Verify Redis is accessible
   redis-cli ping
   # Should return PONG
   ```

4. **Execute the launch script:**
   ```bash
   bash bing_search_launch.sh
   ```

The server will invoke `search_r1/search/bing_search_server_redis.py` and start accepting search requests. If `--warm_cache_on_start` is specified, it will preload cached results from the JSON file into Redis.

**Sources:** [README.md:108-113](), [bing_search_launch.sh:9-11]()

### Caching Behavior

The Bing search server implements automatic cache persistence to minimize API costs and improve reproducibility:

- **On query:** Check Redis cache first, then fall back to Brightdata API if cache miss
- **On cache hit:** Return cached results immediately without API call
- **On periodic interval:** Dump Redis cache to JSON file specified by `cache_file`
- **On server termination:** Final dump of all cache contents to JSON file

This caching strategy is critical for experiments that may require multiple training runs, as it prevents redundant API calls for identical queries.

**Sources:** [README.md:111-112](), [bing_search_launch.sh:9-11]()

---

## Service Integration with Training

### Dual Environment Architecture

```mermaid
graph LR
    subgraph "treegrpo Environment"
        Train["RL Training Script<br/>(train_*.sh)"]
        GenMgr["Generation Manager<br/>(generation.py/<br/>generation_ts.py)"]
    end
    
    subgraph "retriever Environment"
        LocalSrv["Local Retrieval<br/>(retrieval_server.py)"]
        BingSrv["Bing Search<br/>(bing_search_server_redis.py)"]
    end
    
    Train --> GenMgr
    GenMgr -->|"HTTP requests"| LocalSrv
    GenMgr -->|"HTTP requests"| BingSrv
    
    LocalSrv -.separate process.- GenMgr
    BingSrv -.separate process.- GenMgr
```

**Diagram: Cross-Environment Communication**

The retrieval services run in the `retriever` environment as separate processes, communicating with the RL training process (running in the `treegrpo` environment) via HTTP REST APIs. This isolation prevents dependency conflicts between the environments while enabling flexible service management.

**Sources:** [README.md:102-124]()

### Service Selection by Dataset

The choice of retrieval service is determined by the dataset configuration in training scripts:

| Dataset Type | Retrieval Service | Reason |
|-------------|-------------------|---------|
| Single-hop QA (NQ, TriviaQA, PopQA) | Local retrieval | Closed-domain over wiki-18 corpus |
| Multi-hop QA (HotpotQA, 2Wiki, MuSiQue, Bamboogle) | Local retrieval | Closed-domain over wiki-18 corpus |
| Web-agent QA | Bing search | Open-domain requiring real-time web search |

Training scripts like `train_multihopqa_tree_search.sh` automatically configure the generation manager to use the appropriate retrieval endpoint based on the dataset type.

**Sources:** [README.md:115-124]()

---

## Verifying Services

### Health Check Procedures

After launching a retrieval service, verify it is operational:

**For Local Retrieval Server:**

Check that the Python process is running in the retriever environment:
```bash
ps aux | grep retrieval_server.py
```

The server typically listens on `http://localhost:8501` by default (check script output for actual port).

**For Bing Search Server:**

Check that the Python process is running:
```bash
ps aux | grep bing_search_server_redis.py
```

Verify Redis cache is accessible (if using Redis):
```bash
redis-cli ping
```

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Wrong environment active | `ModuleNotFoundError` for FastAPI or FAISS | Ensure `retriever` environment is activated before launching |
| Missing data files | Server crashes on startup | Verify paths in launch scripts point to existing files |
| Port already in use | `Address already in use` error | Kill existing process or change port in server code |
| GPU FAISS not available | Warning about falling back to CPU | Install `faiss-gpu==1.7.3` in retriever environment |
| API key invalid | HTTP 401/403 errors | Verify Brightdata API key is valid and has credits |

**Sources:** [local_retrieval_launch.sh:1-18](), [bing_search_launch.sh:1-12]()

---

## Service Lifecycle Management

### Starting Services Before Training

The typical workflow for running RL training experiments:

1. **Launch retrieval service** in a dedicated terminal session:
   ```bash
   conda activate retriever
   bash local_retrieval_launch.sh  # or bing_search_launch.sh
   ```

2. **Verify service is ready** (wait for server startup logs)

3. **Launch RL training** in a separate terminal:
   ```bash
   conda activate treegrpo
   bash train_multihopqa_tree_search.sh
   ```

The retrieval service must remain running for the entire duration of the training job.

### Stopping Services

To gracefully shut down a retrieval service:

1. **Send interrupt signal** to the server process (Ctrl+C in the terminal)

2. **For Bing search server:** Wait for final cache dump to complete before terminating

3. **Verify cache was persisted** (check that `cache_file` JSON was updated)

**Sources:** [README.md:102-124]()

---

## Code Entity Reference

```mermaid
graph TB
    subgraph "Launch Scripts"
        LocalLaunch["local_retrieval_launch.sh"]
        BingLaunch["bing_search_launch.sh"]
    end
    
    subgraph "Server Implementations"
        LocalServer["search_r1/search/<br/>retrieval_server.py"]
        BingServer["search_r1/search/<br/>bing_search_server_redis.py"]
    end
    
    subgraph "External Dependencies"
        FAISS["faiss-gpu"]
        E5["intfloat/e5-base-v2"]
        Redis["redis-server"]
        Brightdata["Brightdata API"]
    end
    
    subgraph "Data Files"
        Index["e5_Flat.index"]
        Corpus["wiki-18.jsonl"]
        Cache["search_cache.json"]
    end
    
    LocalLaunch -->|"python"| LocalServer
    BingLaunch -->|"python"| BingServer
    
    LocalServer --> FAISS
    LocalServer --> E5
    LocalServer --> Index
    LocalServer --> Corpus
    
    BingServer --> Redis
    BingServer --> Brightdata
    BingServer --> Cache
```

**Diagram: Code Entities and Dependencies**

This diagram maps the launch scripts to their corresponding Python server implementations and external dependencies, providing a complete reference for understanding the retrieval service architecture.

**Sources:** [local_retrieval_launch.sh:1-18](), [bing_search_launch.sh:1-12]()

---

# Page: Core Algorithms

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)

</details>



This document provides a comprehensive overview of the two reinforcement learning algorithms implemented in this repository: the baseline chain-based GRPO and the novel tree-search based Tree-GRPO. It explains their architectural differences, exploration strategies, and how they approach the problem of training LLM agents for question-answering tasks.

For detailed implementation of Tree-GRPO components, see [Tree-GRPO Algorithm](#3.1). For baseline GRPO details, see [Baseline GRPO Algorithm](#3.2). For shared utilities used by both algorithms, see [LLM Agent Components](#3.3).

## Algorithm Overview

The codebase implements two distinct approaches for training LLM agents using reinforcement learning with the Group Relative Policy Optimization (GRPO) objective:

| Algorithm | Manager Class | File Location | Rollout Strategy |
|-----------|--------------|---------------|------------------|
| **Baseline GRPO** | `LLMGenerationManager` | [search_r1/llm_agent/generation.py]() | Independent chain-based trajectories |
| **Tree-GRPO** | `LLMGenerationTreeSearchManager` | [search_r1/llm_agent/generation_ts.py]() | Tree-structured exploration with shared nodes |

Both algorithms generate multi-step reasoning trajectories following the ReAct pattern (reason → search → observe → repeat), but differ fundamentally in how they explore the action space and compute supervision signals.

**Sources:** [README.md:42-51](), [search_r1/llm_agent/generation.py:27-46](), [search_r1/llm_agent/generation_ts.py:37-58]()

## Architectural Comparison

The following diagram illustrates the high-level architectural difference between the two approaches:

```mermaid
graph TB
    subgraph GRPO["Baseline GRPO (LLMGenerationManager)"]
        GRPO_INPUT["Input Batch<br/>(batch_size prompts)"]
        GRPO_GEN["run_llm_loop()<br/>Independent Chain Generation"]
        GRPO_CHAIN1["Chain 1"]
        GRPO_CHAIN2["Chain 2"]
        GRPO_CHAIN3["Chain 3"]
        GRPO_CHAIN4["Chain 4"]
        GRPO_REWARD["Leaf-level Rewards<br/>(reward_fn)"]
        
        GRPO_INPUT --> GRPO_GEN
        GRPO_GEN --> GRPO_CHAIN1
        GRPO_GEN --> GRPO_CHAIN2
        GRPO_GEN --> GRPO_CHAIN3
        GRPO_GEN --> GRPO_CHAIN4
        GRPO_CHAIN1 --> GRPO_REWARD
        GRPO_CHAIN2 --> GRPO_REWARD
        GRPO_CHAIN3 --> GRPO_REWARD
        GRPO_CHAIN4 --> GRPO_REWARD
    end
    
    subgraph TreeGRPO["Tree-GRPO (LLMGenerationTreeSearchManager)"]
        TREE_INPUT["Input Batch<br/>(batch_size prompts)"]
        TREE_ROOT["Root Nodes<br/>(TreeNode instances)"]
        TREE_EXPAND["run_llm_loop_tree_search()<br/>Tree Expansion"]
        TREE_STRUCT["Tree Structure<br/>Shared Intermediate Nodes"]
        TREE_LEAF1["Leaf 1"]
        TREE_LEAF2["Leaf 2"]
        TREE_LEAF3["Leaf 3"]
        TREE_LEAF4["Leaf 4"]
        TREE_REWARD["Tree-based Rewards<br/>calculate_final_score_from_root()"]
        
        TREE_INPUT --> TREE_ROOT
        TREE_ROOT --> TREE_EXPAND
        TREE_EXPAND --> TREE_STRUCT
        TREE_STRUCT --> TREE_LEAF1
        TREE_STRUCT --> TREE_LEAF2
        TREE_STRUCT --> TREE_LEAF3
        TREE_STRUCT --> TREE_LEAF4
        TREE_LEAF1 --> TREE_REWARD
        TREE_LEAF2 --> TREE_REWARD
        TREE_LEAF3 --> TREE_REWARD
        TREE_LEAF4 --> TREE_REWARD
    end
```

**Sources:** [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Chain-Based Rollout (GRPO Baseline)

The baseline GRPO algorithm is implemented in `LLMGenerationManager` and generates independent action chains for each training example.

### Generation Process

```mermaid
flowchart TD
    START["run_llm_loop()<br/>Entry Point"]
    INIT["Initialize State<br/>original_left_side, original_right_side<br/>active_mask, turns_stats"]
    LOOP_CHECK{"step < max_turns<br/>&& active_mask.sum() > 0"}
    
    GEN["_generate_with_gpu_padding()<br/>actor_rollout_wg.generate_sequences()"]
    POST["_postprocess_responses()<br/>Truncate at &lt;/search&gt; or &lt;/answer&gt;"]
    EXEC["execute_predictions()<br/>Parse action, call batch_search()"]
    UPDATE_ROLL["_update_rolling_state()<br/>Concatenate response + obs"]
    UPDATE_RIGHT["_update_right_side()<br/>Track full trajectory"]
    
    FINAL_GEN["Final Generation<br/>(if active_mask.sum() > 0)"]
    COMPOSE["_compose_final_output()<br/>Combine left_side + right_side"]
    OUTPUT["Return DataProto<br/>with input_ids, responses, meta_info"]
    
    START --> INIT
    INIT --> LOOP_CHECK
    LOOP_CHECK -->|Yes| GEN
    GEN --> POST
    POST --> EXEC
    EXEC --> UPDATE_ROLL
    UPDATE_ROLL --> UPDATE_RIGHT
    UPDATE_RIGHT --> LOOP_CHECK
    LOOP_CHECK -->|No| FINAL_GEN
    FINAL_GEN --> COMPOSE
    COMPOSE --> OUTPUT
```

### Key Characteristics

| Property | Implementation |
|----------|----------------|
| **Rollout Independence** | Each trajectory is generated independently with no shared computation |
| **Active Masking** | Sequences that produce `<answer>` are masked out via `active_mask` |
| **State Tracking** | `rollings` (DataProto) maintains left-padding for generation context |
| **Output Tracking** | `original_right_side` maintains right-padding for final trajectory |
| **Budget** | 4× computational cost compared to Tree-GRPO (as noted in README) |

The manager maintains two separate state representations:
- **Rolling State** (`rollings`): Left-padded input for next generation step, updated via [_update_rolling_state:95-120]()
- **Right Side** (`original_right_side`): Right-padded trajectory accumulation, updated via [_update_right_side:147-169]()

**Sources:** [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation.py:95-169]()

## Tree-Based Rollout (Tree-GRPO)

The Tree-GRPO algorithm is implemented in `LLMGenerationTreeSearchManager` and organizes exploration as a tree structure with the `TreeNode` class.

### Tree Construction Parameters

The tree-search process is controlled by configuration parameters defined in `GenerationTreeSearchConfig`:

| Parameter | Type | Purpose | Location |
|-----------|------|---------|----------|
| `m` | int | Number of initial trees per prompt | [generation_ts.py:30]() |
| `n` | int | Number of nodes to expand per iteration | [generation_ts.py:31]() |
| `l` | int | Number of expansion iterations | [generation_ts.py:32]() |
| `k` | int | Number of leaf samples per tree for final output | [generation_ts.py:33]() |
| `reward_mode` | str | Reward computation strategy (`'tree_diff'` or `'base'`) | [generation_ts.py:34]() |
| `expand_mode` | str | Node selection strategy for expansion | [generation_ts.py:35]() |

### Tree Exploration Process

```mermaid
flowchart TB
    START["run_llm_loop_tree_search()<br/>Entry Point"]
    
    subgraph INIT["Step 1: Initialize m Trees"]
        CREATE_ROOT["Create TreeNode roots<br/>(batch_size instances)"]
        GEN_INIT["gen_action_chain()<br/>(gen_batch, root_list, turns_stats)"]
    end
    
    subgraph EXPAND["Step 2: Iterate l Times"]
        SELECT["root.get_expand_node(n, mode)<br/>Select n promising nodes"]
        BUILD_BATCH["Build expand_gen_batch<br/>from selected nodes"]
        GEN_EXPAND["gen_action_chain()<br/>(expand_gen_batch, expansion_node_list)"]
    end
    
    subgraph SAMPLE["Step 3: Sample Trajectories"]
        SAMPLE_LEAF["root.sample_leaf(k)<br/>Sample k leaves per tree"]
        STACK["Pad and stack:<br/>responses, turns_mask"]
    end
    
    subgraph REWARD["Step 4: Compute Rewards"]
        ORIG_SCORE["reward_fn(final_output)<br/>Get original scores"]
        SET_LEAF["node.set_leaf_original_score()"]
        CALC_TREE["root.calculate_final_score_from_root()<br/>DFS propagation"]
        GET_TOKEN["node.get_token_level_score_from_leaf()<br/>Token-level scores"]
    end
    
    OUTPUT["Return DataProto with<br/>token_level_scores"]
    CLEANUP["Delete trees<br/>root.delete_tree_from_root()"]
    
    START --> CREATE_ROOT
    CREATE_ROOT --> GEN_INIT
    GEN_INIT --> SELECT
    SELECT --> BUILD_BATCH
    BUILD_BATCH --> GEN_EXPAND
    GEN_EXPAND -->|"iteration < l"| SELECT
    GEN_EXPAND -->|"iteration == l"| SAMPLE_LEAF
    SAMPLE_LEAF --> STACK
    STACK --> ORIG_SCORE
    ORIG_SCORE --> SET_LEAF
    SET_LEAF --> CALC_TREE
    CALC_TREE --> GET_TOKEN
    GET_TOKEN --> OUTPUT
    OUTPUT --> CLEANUP
```

### Action Chain Generation

The `gen_action_chain()` method is the core subroutine that extends the tree from a list of nodes:

```mermaid
sequenceDiagram
    participant Caller
    participant gen_action_chain
    participant TreeNode
    participant LLM as actor_rollout_wg
    participant Search as execute_predictions
    
    Caller->>gen_action_chain: gen_batch, node_list, turns_stats
    
    loop For each node in node_list
        gen_action_chain->>TreeNode: Get responses, turns_mask from parent
        gen_action_chain->>gen_action_chain: Initialize original_right_side
    end
    
    loop step < max_turns
        gen_action_chain->>gen_action_chain: Check need_act_mask (turns_stats < max_turns)
        gen_action_chain->>LLM: generate_sequences(rollings_active)
        LLM-->>gen_action_chain: responses, infer_log_probs
        gen_action_chain->>Search: execute_predictions(responses_str)
        Search-->>gen_action_chain: next_obs, dones, valid_action
        
        gen_action_chain->>gen_action_chain: _update_rolling_state()
        gen_action_chain->>gen_action_chain: _update_right_side()
        
        loop For each active example i
            gen_action_chain->>TreeNode: Create child node with new state
            gen_action_chain->>TreeNode: parent.add_child(new_node)
        end
    end
    
    gen_action_chain->>Caller: Updated tree structure
```

**Sources:** [search_r1/llm_agent/generation_ts.py:279-553](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Key Algorithmic Differences

### Computational Budget

The table below summarizes the computational efficiency difference:

| Metric | GRPO Baseline | Tree-GRPO | Ratio |
|--------|---------------|-----------|-------|
| Trajectories per prompt | 4 (typical) | 1 equivalent | 1:1 |
| Shared computation | None | Intermediate nodes shared across trajectories | High |
| Effective budget | 4× | 1× | **4:1** |

Tree-GRPO achieves comparable or better performance with 25% of the baseline computational cost by reusing intermediate reasoning steps across multiple trajectories.

**Sources:** [README.md:51]()

### Reward Computation

The two algorithms compute supervision signals differently:

| Algorithm | Reward Source | Granularity | Implementation |
|-----------|---------------|-------------|----------------|
| **GRPO** | Leaf scores only | Trajectory-level | Reward function applied to final output |
| **Tree-GRPO** | Differential tree scores | Token-level | Subtree score differences propagated via DFS |

Tree-GRPO's reward mechanism is implemented through:
1. Leaf scoring: [generation_ts.py:667-671]() calls `reward_fn(final_output)` to get original scores
2. Tree propagation: [generation_ts.py:674]() calls `root.calculate_final_score_from_root()` to compute subtree scores
3. Token-level extraction: [generation_ts.py:678]() calls `node.get_token_level_score_from_leaf()` to generate per-token supervision

**Sources:** [search_r1/llm_agent/generation_ts.py:664-681]()

### State Management

Both managers track generation state differently:

**GRPO Baseline:**
```python
# Left-padded rolling context for generation
rollings = DataProto.from_dict({
    'input_ids': new_input_ids[:, -max_len:],
    'position_ids': new_position_ids[:, -max_len:],
    'attention_mask': new_attention_mask[:, -max_len:]
})

# Right-padded trajectory for final output
original_right_side = {
    'responses': responses[:, :max_len], 
    'responses_with_info_mask': responses_with_info_mask[:, :max_len]
}
```

**Tree-GRPO:**
```python
# TreeNode maintains full state for each node in tree
TreeNode(
    tree_uid=tree_uid,
    node_uid=node_uid,
    prompts=prompts,
    input_ids=input_ids,
    responses=responses,
    responses_with_info_mask=responses_with_info_mask,
    turns_mask=turns_mask,
    parent_node=parent_node,
    depth=parent_node.depth+1,
    # ... other fields
)
```

**Sources:** [search_r1/llm_agent/generation.py:113-120](), [search_r1/llm_agent/generation.py:147-169](), [search_r1/llm_agent/generation_ts.py:426-445]()

## Shared Components

Both algorithms share several core components:

### TensorHelper Utility

Both managers use `TensorHelper` for tensor operations:

| Method | Purpose | Usage |
|--------|---------|-------|
| `concatenate_with_padding()` | Concatenate tensors with left-padding | Joining prompts, responses, observations |
| `create_attention_mask()` | Generate attention mask from input IDs | Creating masks for transformer inputs |
| `create_position_ids()` | Generate position IDs from attention mask | Creating positional embeddings |
| `cut_to_effective_len()` | Truncate to actual content length | Removing excess padding before generation |
| `pad_and_stack()` | Stack variable-length tensors with padding | Batching in tree-search |

**Sources:** [search_r1/llm_agent/generation.py:40-45](), [search_r1/llm_agent/generation_ts.py:52-57]()

### Action Execution Pipeline

Both algorithms use identical action parsing and execution:

```mermaid
flowchart LR
    RESP["LLM Responses<br/>(with tags)"]
    POST["postprocess_predictions()<br/>Parse &lt;search&gt; or &lt;answer&gt;"]
    BATCH["batch_search()<br/>(for search actions)"]
    FORMAT["_passages2string()<br/>Format retrieval results"]
    OBS["Observations<br/>(&lt;information&gt; tags)"]
    
    RESP --> POST
    POST --> BATCH
    BATCH --> FORMAT
    FORMAT --> OBS
```

The `execute_predictions()` method [generation.py:368-420]() and [generation_ts.py:742-798]() handles:
- Parsing `<search>query</search>` and `<answer>result</answer>` tags
- Batching search queries for efficiency
- Formatting retrieval results with `<information>` tags
- Tracking valid/invalid actions and search statistics

**Sources:** [search_r1/llm_agent/generation.py:368-490](), [search_r1/llm_agent/generation_ts.py:742-868]()

### Multi-GPU Padding

Both managers implement identical GPU padding logic in `_generate_with_gpu_padding()` to ensure batch sizes are divisible by the number of GPUs:

```python
# If batch_size % num_gpus != 0, pad with copies of first sequence
padding_size = num_gpus - (batch_size % num_gpus)
pad_sequence = v[0:1].repeat(padding_size, *[1] * (len(v.shape) - 1))
padded_batch[k] = torch.cat([v, pad_sequence], dim=0)

# After generation, trim padding from output
trimmed_batch = {k: v[:-padding_size] for k, v in padded_output.batch.items()}
```

**Sources:** [search_r1/llm_agent/generation.py:174-223](), [search_r1/llm_agent/generation_ts.py:222-271]()

## Configuration Classes

The two algorithms use different configuration dataclasses:

### GenerationConfig (GRPO)

```python
@dataclass
class GenerationConfig:
    max_turns: int                  # Maximum reasoning steps
    max_start_length: int           # Initial prompt context length
    max_prompt_length: int          # Total context window
    max_response_length: int        # Max tokens per LLM response
    max_obs_length: int             # Max tokens per observation
    num_gpus: int                   # GPU count for padding
    no_think_rl: bool = False       # Disable thinking (not used)
    search_url: str = None          # Retrieval server endpoint
    topk: int = 3                   # Top-k retrieval results
```

**Sources:** [search_r1/llm_agent/generation.py:15-25]()

### GenerationTreeSearchConfig (Tree-GRPO)

Extends `GenerationConfig` with tree-specific parameters:

```python
@dataclass
class GenerationTreeSearchConfig:
    # ... inherits all GenerationConfig fields ...
    m: int = 4                      # Initial trees per prompt
    n: int = 2                      # Nodes to expand per iteration
    l: int = 1                      # Expansion iterations
    k: int = 4                      # Leaf samples per tree
    reward_mode: str = 'tree_diff'  # Reward computation mode
    expand_mode: str = 'random'     # Node selection strategy
```

**Sources:** [search_r1/llm_agent/generation_ts.py:19-35]()

---

# Page: Tree-GRPO Algorithm

# Tree-GRPO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)
- [search_r1/llm_agent/tree_node.py](search_r1/llm_agent/tree_node.py)

</details>



This page provides a detailed explanation of the Tree-GRPO (Tree-based Group Relative Policy Optimization) algorithm, the core novel contribution of this codebase. Tree-GRPO replaces the independent chain-based rollout strategy used in standard GRPO with a tree-search based exploration approach that provides better sample efficiency and richer supervision signals.

For implementation details of the tree search manager, see [Tree Search Manager](#3.1.1). For the tree node data structure, see [Tree Node Structure](#3.1.2). For reward computation mechanisms, see [Reward Mechanisms](#3.1.3). For the baseline chain-based GRPO algorithm, see [Baseline GRPO Algorithm](#3.2).

---

## Algorithm Overview

Tree-GRPO organizes the exploration of LLM agent trajectories as a search tree rather than independent chains. Each node in the tree represents a ReAct step-level state, where the agent has executed a sequence of search or answer actions. This tree-based structure enables:

1. **Reduced Rollout Budget**: Tree-GRPO achieves superior performance using only 25% of the computational budget required by chain-based GRPO (1x vs 4x rollout budget)
2. **Tree-based Process Supervision**: By computing differential rewards across tree branches, the algorithm provides token-level supervision signals that guide the agent toward more promising exploration paths

The algorithm is implemented in the `LLMGenerationTreeSearchManager` class, which orchestrates tree construction, expansion, and reward computation.

**Key Differences from Baseline GRPO**:

| Aspect | Baseline GRPO | Tree-GRPO |
|--------|---------------|-----------|
| Exploration Strategy | Independent chains | Tree-based search |
| Rollout Budget | 4x computational cost | 1x computational cost |
| Supervision Signal | Terminal rewards only | Tree-based differential rewards |
| Sample Efficiency | Lower (isolated chains) | Higher (shared exploration) |
| Implementation | `LLMGenerationManager` | `LLMGenerationTreeSearchManager` |

Sources: [README.md:41-51](), [search_r1/llm_agent/generation_ts.py:37-50]()

---

## Algorithm Parameters

Tree-GRPO is controlled by several key parameters defined in `GenerationTreeSearchConfig`:

```mermaid
graph LR
    Config["GenerationTreeSearchConfig"]
    Config --> m["m: int<br/>Initial trees per prompt"]
    Config --> n["n: int<br/>Nodes to expand per iteration"]
    Config --> l["l: int<br/>Number of expansion iterations"]
    Config --> k["k: int<br/>Final samples per tree"]
    Config --> reward_mode["reward_mode: str<br/>Reward calculation mode"]
    Config --> expand_mode["expand_mode: str<br/>Node selection strategy"]
```

**Parameter Descriptions**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `m` | int | 4 | Number of initial trees to construct from each prompt |
| `n` | int | 2 | Number of nodes to expand in each iteration |
| `l` | int | 1 | Number of expansion iterations to perform |
| `k` | int | 4 | Number of leaf nodes to sample per tree for final output |
| `reward_mode` | str | `'tree_diff'` | Reward calculation mode: `'base'` or `'tree_diff'` |
| `expand_mode` | str | `'random'` | Node selection strategy for expansion: `'random'` |
| `max_turns` | int | - | Maximum number of ReAct steps per trajectory |
| `search_url` | str | - | URL endpoint for retrieval service |

**Computational Budget Analysis**:

For a batch size of B prompts:
- **Baseline GRPO**: Generates B × 4 independent chains = 4B trajectories
- **Tree-GRPO**: Generates B × m initial trees, expands B × m × n × l nodes, samples B × m × k final trajectories

With default settings (m=4, n=2, l=1, k=4), Tree-GRPO produces the same number of final samples (B × 4 × 4 = 16B) but uses far fewer LLM forward passes due to shared computation in the tree structure.

Sources: [search_r1/llm_agent/generation_ts.py:19-36](), [README.md:41-51]()

---

## Execution Flow

The Tree-GRPO algorithm follows a three-phase execution pattern: initialization, expansion, and sampling.

```mermaid
flowchart TD
    Start["Input: Batch of Prompts<br/>(batch_size B)"]
    
    subgraph Phase1["Phase 1: Initialization"]
        CreateRoots["Create B root nodes<br/>from prompts"]
        GenInitial["Generate m initial<br/>action chains per root"]
        InitialTrees["Result: B × m initial trees"]
    end
    
    subgraph Phase2["Phase 2: Expansion (l iterations)"]
        SelectNodes["Select n nodes<br/>from each tree"]
        ExpandNodes["Expand each selected<br/>node to max_turns depth"]
        UpdateTrees["Update tree structures<br/>with new nodes"]
    end
    
    subgraph Phase3["Phase 3: Sampling & Reward"]
        SampleLeaves["Sample k leaf nodes<br/>per tree"]
        CalcRewards["Calculate original<br/>rewards for leaves"]
        PropagateScores["DFS propagate scores<br/>through tree"]
        ComputeDiff["Compute differential<br/>token-level rewards"]
    end
    
    Output["Output: B × m × k trajectories<br/>with token-level scores"]
    
    Start --> CreateRoots
    CreateRoots --> GenInitial
    GenInitial --> InitialTrees
    InitialTrees --> SelectNodes
    SelectNodes --> ExpandNodes
    ExpandNodes --> UpdateTrees
    UpdateTrees --> Phase2Check{l iterations<br/>complete?}
    Phase2Check -->|No| SelectNodes
    Phase2Check -->|Yes| SampleLeaves
    SampleLeaves --> CalcRewards
    CalcRewards --> PropagateScores
    PropagateScores --> ComputeDiff
    ComputeDiff --> Output
```

**Detailed Phase Descriptions**:

### Phase 1: Initialization

For each prompt in the batch, the algorithm creates a root node and generates `m` initial action chains:

1. **Root Creation**: Instantiate a `TreeNode` with the tokenized prompt as `input_ids` ([generation_ts.py:568-590]())
2. **Chain Generation**: Call `gen_action_chain()` to generate complete trajectories up to `max_turns` depth ([generation_ts.py:592]())
3. **Tree Building**: Each action step creates a child node linked to its parent, forming tree structures ([generation_ts.py:406-448]())

The generation process parses LLM outputs for `<search>` and `<answer>` tags, executing searches via the retrieval service and creating nodes for each step.

### Phase 2: Expansion

The algorithm iteratively expands promising nodes to explore alternative paths:

1. **Node Selection**: For each tree, call `get_expand_node(n)` to select `n` nodes for expansion ([generation_ts.py:600]())
2. **Batch Assembly**: Collect all selected nodes across trees into a single batch ([generation_ts.py:606-616]())
3. **Chain Generation**: Generate action chains from each selected node's state ([generation_ts.py:619]())
4. **Tree Update**: New nodes are added as children of the expanded nodes, growing the tree

This process repeats for `l` iterations, creating a multi-level tree structure.

### Phase 3: Sampling & Reward Computation

After expansion, the algorithm samples final trajectories and computes rewards:

1. **Leaf Sampling**: For each tree, call `sample_leaf(k)` to randomly select `k` leaf nodes and prune unselected branches ([generation_ts.py:632]())
2. **Original Rewards**: Execute the reward function to get base scores for each sampled leaf ([generation_ts.py:667-670]())
3. **Score Propagation**: Perform depth-first search from the root to compute subtree scores ([generation_ts.py:674]())
4. **Token-level Rewards**: For each leaf, traverse back to root to assign differential rewards to individual tokens ([generation_ts.py:678-679]())

The final output contains `B × m × k` trajectories with token-level reward signals for policy optimization.

Sources: [search_r1/llm_agent/generation_ts.py:554-708](), [search_r1/llm_agent/tree_node.py:132-173]()

---

## Key Components and Data Flow

The Tree-GRPO algorithm is implemented through several key components that work together to manage tree search, node state, and reward computation:

```mermaid
graph TB
    Manager["LLMGenerationTreeSearchManager<br/>(generation_ts.py)"]
    Config["GenerationTreeSearchConfig<br/>(generation_ts.py:19-36)"]
    TreeNode["TreeNode<br/>(tree_node.py)"]
    TensorHelper["TensorHelper<br/>(tensor_helper.py)"]
    RewardFn["reward_fn<br/>(Callable)"]
    ActorRollout["actor_rollout_wg<br/>(vLLM Worker Group)"]
    SearchAPI["Search API<br/>(HTTP endpoint)"]
    
    Manager -->|"configured by"| Config
    Manager -->|"creates and manages"| TreeNode
    Manager -->|"uses for tensor ops"| TensorHelper
    Manager -->|"calls for rewards"| RewardFn
    Manager -->|"generates via"| ActorRollout
    Manager -->|"retrieves via"| SearchAPI
    
    TreeNode -->|"stores state tensors"| TensorData["input_ids, responses,<br/>attention_mask, position_ids"]
    TreeNode -->|"maintains links"| TreeStructure["parent_node,<br/>child_node list"]
    TreeNode -->|"computes scores via"| TensorHelper
    
    subgraph "Tree Structure"
        Root["Root Node<br/>(depth=0)"]
        Internal1["Internal Node<br/>(depth=1)"]
        Internal2["Internal Node<br/>(depth=2)"]
        Leaf1["Leaf Node<br/>(is_leaf=True)"]
        Leaf2["Leaf Node<br/>(is_leaf=True)"]
        
        Root --> Internal1
        Internal1 --> Internal2
        Internal1 --> Leaf1
        Internal2 --> Leaf2
    end
```

**Component Responsibilities**:

| Component | Primary Role | Key Methods |
|-----------|--------------|-------------|
| `LLMGenerationTreeSearchManager` | Orchestrates tree search algorithm | `run_llm_loop_tree_search()`, `gen_action_chain()` |
| `TreeNode` | Represents search tree state and hierarchy | `add_child()`, `get_expand_node()`, `sample_leaf()` |
| `TensorHelper` | Manages tensor padding, masking, concatenation | `concatenate_with_padding()`, `create_attention_mask()` |
| `GenerationTreeSearchConfig` | Stores algorithm parameters | Dataclass with m, n, l, k fields |

**Data Flow During Generation**:

1. **Input Preparation**: Prompts are tokenized and wrapped in `DataProto` objects with `input_ids`, `attention_mask`, `position_ids`
2. **Node Creation**: Each generation step creates a new `TreeNode` with updated state tensors ([generation_ts.py:426-448]())
3. **State Management**: The manager maintains both "rolling state" (left-side prompt context) and "right side" (accumulated responses) ([generation_ts.py:110-138](), [generation_ts.py:177-216]())
4. **Action Execution**: LLM responses are parsed for `<search>` or `<answer>` tags, triggering retrieval or termination ([generation_ts.py:742-798]())
5. **Observation Integration**: Search results are formatted as `<information>` blocks and appended to the rolling state ([generation_ts.py:391-404]())

For detailed implementation of the tree search manager, see [Tree Search Manager](#3.1.1). For tree node structure and methods, see [Tree Node Structure](#3.1.2).

Sources: [search_r1/llm_agent/generation_ts.py:37-58](), [search_r1/llm_agent/tree_node.py:21-81]()

---

## Algorithm Workflow Diagram

The following sequence diagram illustrates the complete Tree-GRPO workflow for a single batch:

```mermaid
sequenceDiagram
    participant Trainer as "RL Trainer"
    participant Manager as "LLMGenerationTreeSearchManager"
    participant TreeNode as "TreeNode Objects"
    participant Actor as "Actor Rollout WG<br/>(vLLM)"
    participant Search as "Search API"
    participant Reward as "Reward Function"
    
    Trainer->>Manager: run_llm_loop_tree_search(gen_batch)
    
    Note over Manager,TreeNode: Phase 1: Initialization (m trees)
    loop For each prompt in batch
        Manager->>TreeNode: Create root node
        Manager->>Manager: gen_action_chain(root, max_turns)
        loop max_turns steps
            Manager->>Actor: generate_sequences()
            Actor-->>Manager: response tokens
            Manager->>Manager: Parse <search> or <answer>
            alt Search Action
                Manager->>Search: batch_search(queries)
                Search-->>Manager: <information> results
            end
            Manager->>TreeNode: Create child node with state
        end
    end
    
    Note over Manager,TreeNode: Phase 2: Expansion (l iterations)
    loop l iterations
        loop For each tree
            Manager->>TreeNode: get_expand_node(n)
            TreeNode-->>Manager: n selected nodes
        end
        Manager->>Manager: Batch all selected nodes
        loop For each selected node
            Manager->>Manager: gen_action_chain(node, max_turns)
            Manager->>Actor: generate_sequences()
            Actor-->>Manager: response tokens
            Manager->>TreeNode: Add child nodes
        end
    end
    
    Note over Manager,Reward: Phase 3: Sampling & Reward
    loop For each tree
        Manager->>TreeNode: sample_leaf(k)
        TreeNode-->>Manager: k sampled leaves
    end
    Manager->>Reward: Calculate rewards for all leaves
    Reward-->>Manager: original_scores
    loop For each leaf
        Manager->>TreeNode: set_leaf_original_score(score)
    end
    loop For each tree
        Manager->>TreeNode: calculate_final_score_from_root()
        TreeNode->>TreeNode: DFS compute subtree scores
        TreeNode->>TreeNode: Compute differential rewards
    end
    loop For each leaf
        Manager->>TreeNode: get_token_level_score_from_leaf()
        TreeNode-->>Manager: token_level_scores
    end
    
    Manager-->>Trainer: DataProto with trajectories + token_level_scores
```

**Key Observations**:

- **Batched Operations**: All LLM generation calls are batched across multiple nodes to maximize GPU utilization
- **Shared Computation**: Nodes in the same tree share prompt context, avoiding redundant encoding
- **Iterative Refinement**: The expansion phase allows the algorithm to explore alternative paths from promising intermediate states
- **Hierarchical Rewards**: Reward computation traverses the tree structure both bottom-up (score aggregation) and top-down (token assignment)

Sources: [search_r1/llm_agent/generation_ts.py:554-708]()

---

## Configuration and Integration

The Tree-GRPO algorithm is configured through the `GenerationTreeSearchConfig` dataclass and integrates with the veRL training framework:

**Configuration Example**:

```python
config = GenerationTreeSearchConfig(
    max_turns=3,                    # Maximum ReAct steps per trajectory
    max_start_length=2048,          # Maximum prompt length
    max_prompt_length=4096,         # Maximum total context length
    max_response_length=500,        # Maximum response token length
    max_obs_length=500,             # Maximum observation length
    num_gpus=8,                     # Number of GPUs for generation
    search_url="http://127.0.0.1:8000/retrieve",  # Retrieval service endpoint
    topk=3,                         # Top-k documents per search
    m=4,                            # Initial trees per prompt
    n=2,                            # Nodes to expand per iteration
    l=1,                            # Expansion iterations
    k=4,                            # Final samples per tree
    reward_mode='tree_diff',        # Reward calculation mode
    expand_mode='random',           # Node selection strategy
)
```

**Integration with RL Training**:

The manager is instantiated within the RL training loop and called during the rollout phase:

1. Training batch is loaded with prompts and ground truth data
2. `run_llm_loop_tree_search()` is called to generate trajectories
3. Output `DataProto` contains `input_ids`, `responses`, `token_level_scores`
4. Policy network is updated using the token-level scores as advantages

The token-level scores are computed based on the `reward_mode`:
- **`'base'` mode**: Assigns the original reward only to the final token of each trajectory
- **`'tree_diff'` mode**: Computes differential rewards based on tree structure and assigns them to tokens at each decision point

For reward computation details, see [Reward Mechanisms](#3.1.3).

Sources: [search_r1/llm_agent/generation_ts.py:19-36](), [search_r1/llm_agent/tree_node.py:224-259]()

---

## Performance Characteristics

Tree-GRPO achieves significant improvements over baseline GRPO across multiple dimensions:

**Computational Efficiency**:

The tree-based approach reduces redundant computation through shared exploration:
- **Token Generation**: Intermediate tree nodes are generated once and shared across multiple final trajectories
- **Prompt Encoding**: The initial prompt encoding is reused for all nodes in a tree
- **Search Calls**: Retrieval results at shared nodes benefit multiple downstream paths

**Sample Quality**:

Based on results in [README.md:126-141](), Tree-GRPO consistently outperforms GRPO:

| Model | Setting | GRPO Avg | Tree-GRPO Avg | Improvement |
|-------|---------|----------|---------------|-------------|
| Qwen2.5-1.5b | Single-hop (NQ, Trivia, PopQA) | 43.4 | 47.5 | +4.1 |
| Qwen2.5-1.5b | Multi-hop (Hotpot, 2wiki, etc.) | 11.3 | 19.1 | +7.8 |
| Qwen2.5-3b | Single-hop | 48.1 | 50.0 | +1.9 |
| Qwen2.5-3b | Multi-hop | 31.8 | 36.8 | +5.0 |
| Llama3.2-3b-it | Multi-hop | 26.7 | 36.8 | +10.1 |

The improvements are particularly pronounced on multi-hop QA tasks, where the tree-based exploration helps the agent discover complex reasoning chains.

**Memory Management**:

Tree structures are explicitly cleaned up after use:
- `delete_tree_from_root()` clears all tensor references and node links ([tree_node.py:294-313]())
- Root list is reset after each batch to prevent memory leaks ([generation_ts.py:703-706]())

Sources: [README.md:41-141](), [search_r1/llm_agent/tree_node.py:294-313]()

---

# Page: Tree Search Manager

# Tree Search Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)
- [search_r1/llm_agent/tree_node.py](search_r1/llm_agent/tree_node.py)

</details>



## Purpose and Scope

The Tree Search Manager (`LLMGenerationTreeSearchManager`) is the core orchestration component of the Tree-GRPO algorithm. It manages tree-based exploration of LLM action chains for reinforcement learning-based question answering tasks. Unlike the baseline GRPO which generates independent chains, this manager builds and expands search trees to efficiently explore the action space.

For information about the underlying tree data structure, see [Tree Node Structure](#3.1.2). For details on how rewards are computed and propagated through the tree, see [Reward Mechanisms](#3.1.3). For the baseline chain-based approach, see [Baseline GRPO Algorithm](#3.2).

**Sources:** [search_r1/llm_agent/generation_ts.py:1-50]()

---

## Configuration

The manager is configured via the `GenerationTreeSearchConfig` dataclass, which defines both generation constraints and tree search parameters.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_turns` | int | - | Maximum number of action turns per chain |
| `max_start_length` | int | - | Maximum length of initial prompt |
| `max_prompt_length` | int | - | Maximum total prompt length including history |
| `max_response_length` | int | - | Maximum length of generated responses |
| `max_obs_length` | int | - | Maximum length of search observations |
| `num_gpus` | int | - | Number of GPUs for parallel generation |
| `no_think_rl` | bool | False | Whether to exclude thinking tokens from RL |
| `search_url` | str | None | URL for retrieval service endpoint |
| `topk` | int | 3 | Number of top search results to retrieve |
| `m` | int | 4 | Number of initial trees to construct |
| `n` | int | 2 | Number of nodes to expand per iteration |
| `l` | int | 1 | Number of expansion iterations |
| `k` | int | 4 | Number of final leaf samples per tree |
| `reward_mode` | str | 'tree_diff' | Reward computation mode ('base' or 'tree_diff') |
| `expand_mode` | str | 'random' | Node expansion selection strategy |

The tree search budget is determined by `m × (1 + n × l)` trees, which is significantly more efficient than the baseline GRPO's approach of generating `4m` independent chains.

**Sources:** [search_r1/llm_agent/generation_ts.py:19-36]()

---

## Core Components

### Class Architecture

```mermaid
graph TB
    Config["GenerationTreeSearchConfig<br/>(dataclass)"]
    Manager["LLMGenerationTreeSearchManager<br/>(class)"]
    Helper["TensorHelper<br/>(from tensor_helper.py)"]
    TreeNode["TreeNode<br/>(from tree_node.py)"]
    ActorWG["actor_rollout_wg<br/>(vLLM Worker Group)"]
    RewardFn["reward_fn<br/>(Reward Function)"]
    Tokenizer["tokenizer<br/>(HuggingFace Tokenizer)"]
    
    Config -->|"config parameter"| Manager
    Helper -->|"tensor_fn member"| Manager
    Manager -->|"creates and manages"| TreeNode
    ActorWG -->|"actor_rollout_wg member"| Manager
    RewardFn -->|"reward_fn member"| Manager
    Tokenizer -->|"tokenizer member"| Manager
    
    Manager -->|"calls generate_sequences()"| ActorWG
    Manager -->|"calls for final scoring"| RewardFn
    Manager -->|"batch_tokenize"| Tokenizer
```

### Manager Initialization

The manager is initialized with key dependencies:

- **tokenizer**: HuggingFace tokenizer for text/token conversion
- **actor_rollout_wg**: Worker group that wraps vLLM for efficient parallel generation
- **reward_fn**: Function to compute task-specific rewards from final outputs
- **config**: Configuration object defining search parameters
- **is_validation**: Flag indicating validation mode

The manager maintains a `root_list` that tracks the root nodes of all active search trees during generation.

**Sources:** [search_r1/llm_agent/generation_ts.py:37-60]()

---

## Tree Construction Workflow

The tree search process follows a three-phase workflow implemented in `run_llm_loop_tree_search()`:

```mermaid
flowchart TD
    Start["Input: gen_batch<br/>(BS prompts)"]
    
    Phase1["Phase 1: Initial Tree Construction"]
    CreateRoots["Create m root nodes per prompt<br/>(root_list)"]
    InitChains["Generate m initial action chains<br/>gen_action_chain()"]
    
    Phase2["Phase 2: Iterative Expansion"]
    IterStart["For iteration in range(l)"]
    SelectNodes["Select n nodes per tree<br/>root.get_expand_node(n)"]
    ExpandNodes["Expand selected nodes<br/>gen_action_chain()"]
    IterCheck{{"More iterations?"}}
    
    Phase3["Phase 3: Sampling and Scoring"]
    SampleLeaves["Sample k leaves per tree<br/>root.sample_leaf(k)"]
    CalcRewards["Calculate rewards<br/>reward_fn()"]
    PropagateScores["Propagate scores through tree<br/>calculate_final_score_from_root()"]
    TokenScores["Extract token-level scores<br/>get_token_level_score_from_leaf()"]
    
    Output["Output: DataProto with<br/>responses + token_level_scores"]
    
    Start --> Phase1
    Phase1 --> CreateRoots
    CreateRoots --> InitChains
    InitChains --> Phase2
    
    Phase2 --> IterStart
    IterStart --> SelectNodes
    SelectNodes --> ExpandNodes
    ExpandNodes --> IterCheck
    IterCheck -->|"Yes"| SelectNodes
    IterCheck -->|"No"| Phase3
    
    Phase3 --> SampleLeaves
    SampleLeaves --> CalcRewards
    CalcRewards --> PropagateScores
    PropagateScores --> TokenScores
    TokenScores --> Output
```

### Phase 1: Initial Tree Construction

For each prompt in the batch (size `BS`), the manager creates `m` root nodes, resulting in `BS × m` total trees. Each root is initialized with:

- Unique `tree_uid` and `node_uid`
- Original prompt tensors (`input_ids`, `attention_mask`, `position_ids`)
- Depth 0, marked as root and active

The manager then calls `gen_action_chain()` to generate the first action sequence from each root, creating the initial tree structure.

**Sources:** [search_r1/llm_agent/generation_ts.py:554-592]()

### Phase 2: Iterative Expansion

For `l` iterations, the manager:

1. Calls `get_expand_node(n, mode)` on each root to select `n` nodes for expansion
2. Prepares a batch of expansion nodes by padding their tensors to equal length
3. Calls `gen_action_chain()` on all selected nodes simultaneously

This creates `BS × m × n × l` additional tree branches beyond the initial trees.

**Sources:** [search_r1/llm_agent/generation_ts.py:594-619]()

### Phase 3: Sampling and Scoring

After expansion completes:

1. Each root samples `k` leaf nodes via `sample_leaf(k)`, pruning unselected branches
2. Final responses are extracted and formatted into a `DataProto` object
3. The reward function computes original scores for all `BS × m × k` leaves
4. Scores are propagated through the tree structure via `calculate_final_score_from_root()`
5. Token-level scores are extracted from each leaf's ancestry path
6. Trees are deleted to free memory

**Sources:** [search_r1/llm_agent/generation_ts.py:621-708]()

---

## Action Chain Generation

The `gen_action_chain()` method is the core generation primitive that extends action sequences from given nodes.

### Generation Loop Structure

```mermaid
flowchart LR
    Input["Input: gen_batch, node_list, turns_stats"]
    
    subgraph "Initialization"
        InitResp["Initialize responses from nodes<br/>(original_right_side)"]
        InitMask["active_mask = all True"]
    end
    
    subgraph "Main Loop (step in range(max_turns))"
        CheckTurns{{"turns_stats < max_turns?"}}
        GenStep["Generate responses<br/>actor_rollout_wg.generate_sequences()"]
        PostProc["Post-process responses<br/>_postprocess_responses()"]
        Execute["Execute actions<br/>execute_predictions()"]
        UpdateState["Update rolling state<br/>_update_rolling_state()"]
        CreateNode["Create TreeNode for each response"]
        UpdateMask["Update active_mask based on dones"]
    end
    
    subgraph "Final Generation"
        FinalGen["Final LLM rollout for active sequences"]
        FinalNode["Create final leaf nodes"]
    end
    
    Input --> InitResp
    InitResp --> InitMask
    InitMask --> CheckTurns
    CheckTurns -->|"Yes"| GenStep
    GenStep --> PostProc
    PostProc --> Execute
    Execute --> UpdateState
    UpdateState --> CreateNode
    CreateNode --> UpdateMask
    UpdateMask --> CheckTurns
    CheckTurns -->|"No"| FinalGen
    FinalGen --> FinalNode
```

### Key Generation Steps

1. **State Initialization**: Extract existing responses from parent nodes and initialize tensors ([generation_ts.py:296-326]())

2. **Turn-based Generation**: For each turn up to `max_turns`:
   - Filter active sequences based on `turns_stats` and `active_mask`
   - Call `_generate_with_gpu_padding()` to generate responses via vLLM
   - Extract log probabilities for potential future use
   - Post-process responses to extract `<search>` or `<answer>` actions
   - Execute actions and receive observations from search engine
   - Update rolling state by concatenating responses and observations
   - Create child `TreeNode` for each generated response
   - Update masks based on done signals

3. **Final Generation**: For remaining active sequences, generate one final response without performing search

Each generated node stores its full state (input_ids, responses, masks) and maintains parent-child relationships for later tree traversal.

**Sources:** [search_r1/llm_agent/generation_ts.py:279-553]()

---

## GPU Padding and Multi-GPU Support

### Multi-GPU Batch Padding

The `_generate_with_gpu_padding()` method ensures batch sizes are divisible by the number of GPUs:

```mermaid
flowchart TD
    Input["active_batch"]
    CheckGPU{{"num_gpus > 1?"}}
    CheckDiv{{"batch_size % num_gpus == 0?"}}
    
    NoPad["Return actor_rollout_wg.generate_sequences()"]
    
    CalcPad["padding_size = num_gpus - remainder"]
    CreatePad["Replicate first sequence<br/>to create padding"]
    Concat["Concatenate original + padding"]
    Generate["actor_rollout_wg.generate_sequences()"]
    Trim["Remove padding from output"]
    
    Output["Return trimmed output"]
    
    Input --> CheckGPU
    CheckGPU -->|"No"| NoPad
    CheckGPU -->|"Yes"| CheckDiv
    CheckDiv -->|"Yes"| NoPad
    CheckDiv -->|"No"| CalcPad
    CalcPad --> CreatePad
    CreatePad --> Concat
    Concat --> Generate
    Generate --> Trim
    Trim --> Output
```

This ensures efficient GPU utilization by padding the batch to the nearest multiple of `num_gpus` and removing padding sequences from the output.

**Sources:** [search_r1/llm_agent/generation_ts.py:222-271]()

---

## Response Processing

### Response Post-Processing

The `_postprocess_responses()` method extracts actions from LLM outputs:

1. Decode response tokens to strings
2. Truncate at the first `</search>` or `</answer>` tag
3. Re-tokenize the truncated strings

This ensures responses are properly formatted for action extraction and prevents the model from generating beyond action boundaries.

**Sources:** [search_r1/llm_agent/generation_ts.py:70-92]()

### Action Extraction

The `postprocess_predictions()` method parses text to identify actions:

```python
pattern = r'<(search|answer)>(.*?)</\1>'
```

- **search action**: Extract query between `<search>` and `</search>` tags
- **answer action**: Extract answer between `<answer>` and `</answer>` tags
- **invalid action**: No matching pattern found

**Sources:** [search_r1/llm_agent/generation_ts.py:800-829]()

---

## Environment Interaction

### Search Execution

The manager interacts with retrieval services through the `execute_predictions()` method:

| Action Type | Behavior | Observation | Done Signal |
|-------------|----------|-------------|-------------|
| `search` | Execute batch search via `batch_search()` | `<information>search_results</information>` | False |
| `answer` | Terminal action | Empty string | True |
| invalid | Provide error feedback | Error message prompting retry | False |

### Batch Search Flow

```mermaid
sequenceDiagram
    participant Manager as LLMGenerationTreeSearchManager
    participant BatchSearch as batch_search()
    participant HTTP as HTTP POST
    participant Server as Retrieval Server
    participant Format as _passages2string()
    
    Manager->>Manager: postprocess_predictions()<br/>Extract search queries
    Manager->>BatchSearch: queries list
    BatchSearch->>HTTP: POST to search_url<br/>payload: {queries, topk}
    HTTP->>Server: HTTP Request
    Server-->>HTTP: JSON response
    HTTP-->>BatchSearch: {'result': [...]}
    BatchSearch->>Format: For each result
    Format-->>BatchSearch: Formatted string
    BatchSearch-->>Manager: List of search results
    Manager->>Manager: Wrap in <information> tags
```

The search results are formatted with document titles and content, then inserted into the LLM's observation stream.

**Sources:** [search_r1/llm_agent/generation_ts.py:742-868]()

---

## State Management

### Rolling State Updates

The manager maintains two parallel state representations:

1. **Rolling State** (`rollings`): Left-side input for next generation
   - Updated via `_update_rolling_state()`
   - Concatenates: `input_ids + responses + observations`
   - Truncates to `max_prompt_length` from the right

2. **Right-Side State** (`original_right_side`): Response accumulation
   - Updated via `_update_right_side()`
   - Stores: `responses`, `responses_with_info_mask`, `turns_mask`
   - Information blocks are masked for gradient computation

### Tensor Helpers

The manager uses `TensorHelper` for common operations:

- `concatenate_with_padding()`: Join tensors with proper padding
- `create_attention_mask()`: Generate attention masks from input_ids
- `create_position_ids()`: Generate position IDs from attention masks
- `pad_and_stack()`: Stack variable-length tensors with padding
- `cut_to_effective_len()`: Trim tensors to actual content length

**Sources:** [search_r1/llm_agent/generation_ts.py:110-217]()

---

## Integration Points

### Upstream Dependencies

```mermaid
graph TB
    Trainer["RayPPOTrainer<br/>(training orchestration)"]
    Config["Hydra Config<br/>(YAML configuration)"]
    
    Manager["LLMGenerationTreeSearchManager"]
    
    ActorWG["actor_rollout_wg<br/>(vLLM Worker Group)"]
    RewardFn["reward_fn<br/>(RewardManager)"]
    Tokenizer["tokenizer<br/>(HuggingFace)"]
    SearchServer["Retrieval Server<br/>(HTTP endpoint)"]
    
    Trainer -->|"instantiates"| Manager
    Config -->|"provides GenerationTreeSearchConfig"| Manager
    
    Manager -->|"calls generate_sequences()"| ActorWG
    Manager -->|"calls for scoring"| RewardFn
    Manager -->|"batch_tokenize"| Tokenizer
    Manager -->|"HTTP POST /retrieve"| SearchServer
```

**Sources:** [search_r1/llm_agent/generation_ts.py:37-58]()

### Output Format

The manager returns a `DataProto` object with:

**Tensor Batch Keys:**
- `prompts`: Original prompt input_ids
- `responses`: Generated response tokens (right-side)
- `input_ids`: Concatenated prompts + responses
- `attention_mask`: Full sequence attention mask
- `info_mask`: Mask for information blocks (for gradient masking)
- `position_ids`: Position IDs for the full sequence
- `turns_mask`: Per-token turn indicators
- `token_level_scores`: Reward scores per token

**Non-Tensor Batch Keys:**
- `uid`: Unique identifiers for examples
- `data_source`: Dataset source (e.g., 'hotpotqa')
- `reward_model`: Ground truth information
- `tree_uid`: Tree identifier for grouping samples

**Meta Info:**
- `turns_stats`: Number of action turns per example
- `active_mask`: Whether final state was active
- `valid_action_stats`: Count of valid actions taken
- `valid_search_stats`: Count of search actions taken

This structured output is consumed by the GRPO training algorithm for policy optimization.

**Sources:** [search_r1/llm_agent/generation_ts.py:621-708]()

---

## Computational Efficiency

The tree-based approach achieves significant computational savings compared to baseline GRPO:

| Approach | Trees Generated | Computational Cost |
|----------|----------------|-------------------|
| Baseline GRPO | `4m` independent chains | 4× |
| Tree-GRPO | `m + (m × n × l)` shared exploration | 1× (with typical params) |

With default parameters (`m=4, n=2, l=1`), Tree-GRPO generates:
- Initial: 4 trees
- Expansion: 4 × 2 × 1 = 8 additional branches
- Total equivalent exploration with shared computation across branches

The tree structure enables:
- **Shared computation** across branches with common prefixes
- **Efficient exploration** by expanding promising nodes
- **Better supervision** through differential reward signals

**Sources:** Diagram 3 from high-level architecture

---

# Page: Tree Node Structure

# Tree Node Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/llm_agent/tree_node.py](search_r1/llm_agent/tree_node.py)

</details>



## Purpose and Scope

The `TreeNode` class ([search_r1/llm_agent/tree_node.py:21-314]()) is the fundamental data structure that maintains the search tree in Tree-GRPO's exploration process. Each node represents a state in the ReAct reasoning trajectory, storing both the LLM's generation state (prompts, responses, attention masks) and tree metadata (parent/child relationships, scores, depth). This structure enables the Tree-GRPO algorithm to organize multiple reasoning trajectories into a shared tree, compute differential rewards across branches, and efficiently sample training data.

For information about how these tree nodes are created and managed during the search process, see [Tree Search Manager](#3.1.1). For details on how rewards are calculated and propagated through the tree, see [Reward Mechanisms](#3.1.3).

---

## TreeNode Data Structure

The `TreeNode` class encapsulates three categories of information: **identifiers**, **tensor state**, and **tree metadata**.

### Node Identifiers

| Attribute | Type | Purpose |
|-----------|------|---------|
| `tree_uid` | `str` | Identifier for the root question/prompt that originated this tree |
| `node_uid` | `str` | Unique identifier for this specific node within the tree |

**Sources:** [search_r1/llm_agent/tree_node.py:24-25](), [search_r1/llm_agent/tree_node.py:48-49]()

### Tensor State Attributes

These tensors store the LLM's generation state at this node in the search tree:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `prompts` | `torch.Tensor` | Original input prompt (same across all nodes in a tree) |
| `input_ids` | `torch.Tensor` | Left-part input tokens during rollout at this node |
| `attention_mask` | `torch.Tensor` | Attention mask for the left-part input |
| `position_ids` | `torch.Tensor` | Position IDs for the left-part input |
| `responses` | `torch.Tensor` | Right-part generated tokens from this node |
| `responses_with_info_mask` | `torch.Tensor` | Response tokens with information masking applied |
| `turns_mask` | `torch.Tensor` | Mask indicating turn boundaries in multi-turn generation |

**Sources:** [search_r1/llm_agent/tree_node.py:26-32](), [search_r1/llm_agent/tree_node.py:51-57]()

### Tree Hierarchy Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `parent_node` | `TreeNode` or `None` | Reference to parent node (None for root) |
| `_child_node` | `list[TreeNode]` | List of child nodes |
| `is_root` | `bool` | Whether this is a root node |
| `is_leaf` | `bool` | Whether this is a leaf node (terminal state) |
| `depth` | `int` | Depth in the tree (0 for root) |
| `is_active` | `bool` | Whether this node is still actively being expanded |

**Sources:** [search_r1/llm_agent/tree_node.py:35-36](), [search_r1/llm_agent/tree_node.py:62-70]()

### Scoring and Reward Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `original_score` | `float` | Raw reward score for leaf nodes |
| `final_score` | `float` | Processed score after diff-based computation |
| `subtree_leaf_score` | `float` | Aggregated original scores of all leaves in subtree |
| `log_prob_node` | `float` | Log probability at this node |
| `log_prob_list` | `list[float]` | List of log probabilities along the path |
| `reward_mode` | `str` | Reward computation mode ('base' or 'tree_diff') |
| `margin` | `float` | Margin parameter for diff-based rewards |

**Sources:** [search_r1/llm_agent/tree_node.py:33-34](), [search_r1/llm_agent/tree_node.py:43-45](), [search_r1/llm_agent/tree_node.py:59-60](), [search_r1/llm_agent/tree_node.py:72-78]()

### Statistics Tracking

| Attribute | Type | Purpose |
|-----------|------|---------|
| `valid_action_stats` | `int` | Count of valid actions taken |
| `valid_search_stats` | `int` | Count of valid search operations performed |

**Sources:** [search_r1/llm_agent/tree_node.py:38-39](), [search_r1/llm_agent/tree_node.py:67-68]()

---

## TreeNode Class Architecture

```mermaid
classDiagram
    class TreeNode {
        +str tree_uid
        +str node_uid
        +Tensor prompts
        +Tensor input_ids
        +Tensor attention_mask
        +Tensor position_ids
        +Tensor responses
        +Tensor responses_with_info_mask
        +Tensor turns_mask
        +float log_prob_node
        +list log_prob_list
        +TreeNode parent_node
        -list _child_node
        +bool is_root
        +bool is_leaf
        +bool is_active
        +int depth
        +float original_score
        +float final_score
        +float subtree_leaf_score
        +str reward_mode
        +float margin
        
        +add_child(child_node)
        +get_subtree_nodes() list
        +get_subtree_leaves_num() int
        +get_expand_node(n, mode) list
        +sample_leaf(n) list
        +set_leaf_original_score(score)
        +dfs_subtree_leaf_score(node) float
        +calculate_final_score_from_root()
        +get_token_level_score_from_leaf() Tensor
        -_prune_subtree(candidate_uid_set) bool
        +delete_tree_from_root()
    }
    
    TreeNode "1" --> "0..*" TreeNode : child_node
    TreeNode "0..1" --> "1" TreeNode : parent_node
```

**Sources:** [search_r1/llm_agent/tree_node.py:21-314]()

---

## Tree Hierarchy Management

### Parent-Child Relationships

The tree structure is maintained through bidirectional parent-child links. Each node has exactly one parent (except the root) and zero or more children.

```mermaid
graph TD
    Root["TreeNode(root)
    is_root=true
    depth=0"]
    
    Child1["TreeNode(child1)
    parent_node=root
    depth=1"]
    
    Child2["TreeNode(child2)
    parent_node=root
    depth=1"]
    
    Grandchild1["TreeNode(grandchild1)
    parent_node=child1
    depth=2
    is_leaf=true"]
    
    Grandchild2["TreeNode(grandchild2)
    parent_node=child1
    depth=2
    is_leaf=true"]
    
    Root --> Child1
    Root --> Child2
    Child1 --> Grandchild1
    Child1 --> Grandchild2
```

**Sources:** [search_r1/llm_agent/tree_node.py:62-63]()

### Adding Children

The `add_child` method ([search_r1/llm_agent/tree_node.py:103-108]()) safely adds a child node with validation to prevent circular references:

```python
def add_child(self, child_node: 'TreeNode'):
    if child_node is self:
        raise ValueError("A node cannot be its own child")
    if child_node.node_uid == self.node_uid:
        raise ValueError("node_uid same!! A node cannot be its own child")
    self._child_node.append(child_node)
```

The `child_node` property includes a setter ([search_r1/llm_agent/tree_node.py:86-101]()) with debug warnings to track direct assignments, which can be problematic during tree manipulation.

**Sources:** [search_r1/llm_agent/tree_node.py:82-108]()

### Tree Traversal

The `get_subtree_nodes` method ([search_r1/llm_agent/tree_node.py:110-120]()) performs breadth-first traversal to collect all descendant nodes:

```python
def get_subtree_nodes(self):
    """
    Dynamically get all descendant nodes by traversing the tree
    """
    nodes = []
    nodes_to_visit = list(self.child_node)  # from child nodes
    while nodes_to_visit:
        current_node = nodes_to_visit.pop(0)
        nodes.append(current_node)
        nodes_to_visit.extend(current_node.child_node)
    return nodes
```

This enables iteration over the entire subtree for operations like reward computation and node selection.

**Sources:** [search_r1/llm_agent/tree_node.py:110-120]()

---

## Node Selection and Tree Pruning

### Expansion Node Selection

The `get_expand_node` method ([search_r1/llm_agent/tree_node.py:132-143]()) selects nodes for further expansion during tree search:

```mermaid
graph TB
    subgraph "Candidate Pool Construction"
        Root["Root Node"]
        AllSubtree["get_subtree_nodes()"]
        FilterNonLeaf["Filter: !is_leaf"]
        CandidateSet["candidate_set = [root] + non-leaf nodes"]
    end
    
    subgraph "Random Sampling"
        RandomChoice["random.choices(candidate_set, k=n)"]
        Result["Return n selected nodes"]
    end
    
    Root --> AllSubtree
    AllSubtree --> FilterNonLeaf
    FilterNonLeaf --> CandidateSet
    CandidateSet --> RandomChoice
    RandomChoice --> Result
```

The method currently uses random selection (`mode='random'`), but the structure allows for future implementation of alternative selection strategies.

**Sources:** [search_r1/llm_agent/tree_node.py:132-143]()

### Leaf Sampling and Pruning

The `sample_leaf` method ([search_r1/llm_agent/tree_node.py:145-173]()) implements a two-phase process:

1. **Sampling Phase:** Randomly select `n` leaf nodes from all available leaves
2. **Pruning Phase:** Remove all branches that don't lead to selected leaves

```mermaid
flowchart TD
    Start["sample_leaf(n)"] --> CollectLeaves["Collect all leaf node UIDs"]
    CollectLeaves --> Validate{"|leaves| >= n ?"}
    Validate -->|No| Error["AssertionError"]
    Validate -->|Yes| Shuffle["Shuffle leaf UIDs"]
    Shuffle --> SelectN["Select first n UIDs"]
    SelectN --> Prune["_prune_subtree(selected_uids)"]
    Prune --> Collect["Collect remaining leaf nodes"]
    Collect --> Return["Return leaf nodes"]
```

The pruning operation ([search_r1/llm_agent/tree_node.py:261-283]()) recursively traverses the tree bottom-up, keeping only nodes that either:
- Are in the selected leaf set, OR
- Have at least one surviving child

**Sources:** [search_r1/llm_agent/tree_node.py:145-173](), [search_r1/llm_agent/tree_node.py:261-283]()

---

## Reward Computation and Propagation

Tree-GRPO supports two reward modes: **base mode** (used in standard Tree-GRPO) and **tree_diff mode** (differential rewards).

### Setting Leaf Scores

Leaf nodes receive their original scores from the reward function via `set_leaf_original_score` ([search_r1/llm_agent/tree_node.py:175-179]()):

```python
def set_leaf_original_score(self, score: float):
    """
    Set the original score of the leaf
    """
    self.original_score = score
```

**Sources:** [search_r1/llm_agent/tree_node.py:175-179]()

### Subtree Score Aggregation (DFS)

The static method `dfs_subtree_leaf_score` ([search_r1/llm_agent/tree_node.py:182-190]()) performs depth-first traversal to aggregate leaf scores:

```mermaid
graph TB
    subgraph "DFS Traversal"
        Node["Current Node"] --> InitScore["subtree_score = node.original_score"]
        InitScore --> ForEachChild["For each child node"]
        ForEachChild --> RecursiveCall["subtree_score += dfs_subtree_leaf_score(child)"]
        RecursiveCall --> Store["node.subtree_leaf_score = subtree_score"]
        Store --> Return["Return subtree_score"]
    end
```

This bottom-up aggregation enables parent nodes to know the sum of all leaf scores in their subtree.

**Sources:** [search_r1/llm_agent/tree_node.py:182-190]()

### Differential Reward Calculation

The `calculate_final_score_from_root` method ([search_r1/llm_agent/tree_node.py:192-222]()) computes diff-based rewards using both global and local comparisons:

```mermaid
flowchart TD
    Start["calculate_final_score_from_root()"] --> DFS["Call dfs_subtree_leaf_score(root)"]
    DFS --> GlobalMean["global_mean = root.subtree_score / total_leaves"]
    GlobalMean --> Iterate["For each node in subtree"]
    
    Iterate --> CalcCurrMean["curr_mean = node.subtree_score / node_leaves"]
    CalcCurrMean --> GlobalScore["global_score = curr_mean - global_mean<br/>(set to 0 in code)"]
    GlobalScore --> ParentMean["parent_mean = parent.subtree_score / parent_leaves"]
    ParentMean --> LocalScore["local_score = curr_mean - parent_mean"]
    LocalScore --> DiffScore["diff_score = global_score + local_score"]
    DiffScore --> ApplyMargin["diff_score = max(diff_score - margin, 0)"]
    ApplyMargin --> Final["final_score = (diff_score + curr_mean) / sqrt(node_leaves)"]
    Final --> Store["node.final_score = final_score"]
```

**Key Formula:**
- `local_score = curr_mean - parent_mean` (compare to siblings)
- `global_score = curr_mean - global_mean` (currently set to 0 in [search_r1/llm_agent/tree_node.py:211]())
- `diff_score = max(global_score + local_score - margin, 0)`
- `final_score = (diff_score + curr_mean) / sqrt(curr_leaf_num)`

**Sources:** [search_r1/llm_agent/tree_node.py:192-222]()

### Token-Level Score Generation

The `get_token_level_score_from_leaf` method ([search_r1/llm_agent/tree_node.py:224-259]()) converts node-level scores into token-level rewards for RL training:

#### Base Mode (Tree-GRPO)

In base mode ([search_r1/llm_agent/tree_node.py:255-257]()), the entire trajectory receives a single reward at the final token:

```python
# Tree-GRPO uses base mode
valid_response_length = self.tensor_fn.create_attention_mask(self.responses).sum()
final_token_level_scores[valid_response_length-1] = self.original_score
```

#### Tree-Diff Mode

In tree_diff mode ([search_r1/llm_agent/tree_node.py:231-253]()), rewards are distributed across tokens based on which ancestor node they came from:

```mermaid
flowchart LR
    Leaf["Leaf Node"] --> TraverseUp["Traverse up to root"]
    TraverseUp --> CollectScores["Collect final_score from each ancestor"]
    CollectScores --> CollectLengths["Collect response lengths"]
    CollectLengths --> Reverse["Reverse lists (root → leaf)"]
    Reverse --> Assign["Assign scores to token ranges"]
    
    subgraph "Token Assignment"
        Range1["tokens[l1:r1] = score1"]
        Range2["tokens[l2:r2] = score2"]
        Range3["tokens[l3:r3] = score3"]
    end
    
    Assign --> Range1
    Assign --> Range2
    Assign --> Range3
```

This creates step-level supervision where each reasoning step (from parent to child) receives its differential reward.

**Sources:** [search_r1/llm_agent/tree_node.py:224-259]()

---

## Memory Management

### Tree Deletion

The `delete_tree_from_root` method ([search_r1/llm_agent/tree_node.py:294-314]()) cleans up all nodes in the tree to free memory:

```python
def delete_tree_from_root(self):
    """
    Delete the tree from root
    """
    all_nodes_list = self.get_subtree_nodes()
    all_nodes_list.append(self)

    for node in all_nodes_list:
        # Clear all tensor references
        node.prompts = None
        node.input_ids = None
        node.attention_mask = None
        node.position_ids = None
        node.responses = None
        node.responses_with_info_mask = None

        # Clear tree structure
        node._child_node.clear()
        node.parent_node = None

        # Clear log probability lists
        node.log_prob_list.clear()
```

This is critical for managing memory during training, as trees can grow large and hold significant GPU tensor memory.

**Sources:** [search_r1/llm_agent/tree_node.py:294-314]()

---

## Debug Utilities

### Debug Mode

The module supports a debug mode controlled by the `TREE_SEARCH_DEBUG` environment variable ([search_r1/llm_agent/tree_node.py:14-18]()):

```python
DEBUG: bool = os.environ.get('TREE_SEARCH_DEBUG', '').lower() == 'true'

def dprint(*args, **kwargs):
    if DEBUG:
        print(*args, **kwargs)
```

Debug prints are scattered throughout methods like `sample_leaf`, `_prune_subtree`, and `check_all_nodes_child` to trace tree operations.

### Validation Methods

The `check_all_nodes_child` method ([search_r1/llm_agent/tree_node.py:285-292]()) validates that no node is its own child, detecting circular reference bugs:

```python
def check_all_nodes_child(self):
    for node in self.get_subtree_nodes():
        node_child_list = node.child_node
        node_child_node_uid_list = []
        for node_child_node in node_child_list:
            node_child_node_uid_list.append(node_child_node.node_uid)
        if node.node_uid in node_child_node_uid_list:
            dprint(f'error!! node.uid in node_child_node_uid_list!!! ...')
```

**Sources:** [search_r1/llm_agent/tree_node.py:14-18](), [search_r1/llm_agent/tree_node.py:285-292]()

---

## Summary Table: TreeNode Methods

| Method | Purpose | Complexity |
|--------|---------|------------|
| `add_child` | Add child node with validation | O(1) |
| `get_subtree_nodes` | BFS traversal of all descendants | O(n) |
| `get_subtree_leaves_num` | Count leaves in subtree | O(n) |
| `get_expand_node` | Select nodes for expansion | O(n) |
| `sample_leaf` | Sample and prune to k leaves | O(n) |
| `set_leaf_original_score` | Set leaf reward | O(1) |
| `dfs_subtree_leaf_score` | Aggregate leaf scores (static) | O(n) |
| `calculate_final_score_from_root` | Compute diff-based rewards | O(n²) |
| `get_token_level_score_from_leaf` | Convert to token-level scores | O(depth) |
| `_prune_subtree` | Remove unselected branches | O(n) |
| `delete_tree_from_root` | Free memory | O(n) |

**Sources:** [search_r1/llm_agent/tree_node.py:103-314]()

---

# Page: Reward Mechanisms

# Reward Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)
- [search_r1/llm_agent/tree_node.py](search_r1/llm_agent/tree_node.py)

</details>



This page describes how rewards are computed and propagated through the tree structure in Tree-GRPO. The reward system operates at two levels: computing original scores for complete trajectories (leaf nodes), and deriving token-level training signals from the tree structure.

For information about how the tree structure itself is built, see [Tree Node Structure](#3.1.2). For the overall tree search algorithm, see [Tree Search Manager](#3.1.1).

---

## Overview

The reward mechanisms in Tree-GRPO follow a multi-stage pipeline:

1. **Leaf Scoring**: Complete trajectories (leaf nodes) receive original scores from a reward function
2. **Score Aggregation**: Subtree scores are computed via depth-first search
3. **Differential Calculation**: Node-level scores are derived from subtree comparisons (optional)
4. **Token-Level Assignment**: Final training signals are mapped to individual tokens

The system supports two reward modes configured via `reward_mode` parameter:
- `'base'`: Used by Tree-GRPO, assigns original score to trajectory final token
- `'tree_diff'`: Computes differential rewards based on tree structure comparisons

---

## Reward Computation Pipeline

```mermaid
flowchart TB
    subgraph "Stage 1: Leaf Scoring"
        GEN["Tree Generation Complete<br/>LLMGenerationTreeSearchManager"]
        LEAVES["Leaf Nodes<br/>final_node_list"]
        REWARD_FN["reward_fn()<br/>External Reward Function"]
        ORIGINAL["original_scores<br/>Tensor[batch_size]"]
    end
    
    subgraph "Stage 2: Score Assignment"
        SET_SCORE["TreeNode.set_leaf_original_score()<br/>tree_node.py:175-179"]
        LEAF_NODES["Leaf Nodes<br/>node.original_score = score"]
    end
    
    subgraph "Stage 3: Tree Aggregation"
        DFS["TreeNode.dfs_subtree_leaf_score()<br/>tree_node.py:182-190"]
        SUBTREE["Subtree Scores<br/>node.subtree_leaf_score"]
    end
    
    subgraph "Stage 4: Differential Computation"
        CALC_FINAL["TreeNode.calculate_final_score_from_root()<br/>tree_node.py:192-222"]
        FINAL_SCORES["Final Scores<br/>node.final_score"]
    end
    
    subgraph "Stage 5: Token-Level Extraction"
        TOKEN_LEVEL["TreeNode.get_token_level_score_from_leaf()<br/>tree_node.py:224-259"]
        TOKEN_SCORES["token_level_scores<br/>Tensor[seq_len]"]
    end
    
    GEN --> LEAVES
    LEAVES --> REWARD_FN
    REWARD_FN --> ORIGINAL
    ORIGINAL --> SET_SCORE
    SET_SCORE --> LEAF_NODES
    LEAF_NODES --> DFS
    DFS --> SUBTREE
    SUBTREE --> CALC_FINAL
    CALC_FINAL --> FINAL_SCORES
    FINAL_SCORES --> TOKEN_LEVEL
    TOKEN_LEVEL --> TOKEN_SCORES
```

**Sources:** [search_r1/llm_agent/generation_ts.py:664-680](), [search_r1/llm_agent/tree_node.py:175-259]()

---

## Stage 1: Leaf Scoring

After tree expansion completes, the `LLMGenerationTreeSearchManager` samples `k` leaf nodes per tree and computes their original scores using the provided reward function.

```mermaid
sequenceDiagram
    participant TSM as LLMGenerationTreeSearchManager
    participant Root as Root Nodes
    participant Leaves as Leaf Nodes
    participant RF as reward_fn
    
    TSM->>Root: sample_leaf(k)
    Root->>Leaves: Return k leaves per tree
    TSM->>TSM: Construct final_output DataProto
    TSM->>RF: reward_fn(final_output)
    RF-->>TSM: original_scores, _
    loop For each leaf node
        TSM->>Leaves: set_leaf_original_score(score)
    end
```

The sampling and scoring process occurs in `run_llm_loop_tree_search()`:

| Step | Code Location | Description |
|------|---------------|-------------|
| Sample leaves | [generation_ts.py:632]() | Call `root.sample_leaf(k)` for each root |
| Collect responses | [generation_ts.py:636-643]() | Extract `responses`, `responses_with_info_mask`, `turns_mask` |
| Build output | [generation_ts.py:645-662]() | Construct `final_output` DataProto with all tensors |
| Compute scores | [generation_ts.py:667]() | `original_scores, _ = self.reward_fn(final_output)` |
| Assign to leaves | [generation_ts.py:668-670]() | `node.set_leaf_original_score(original_scores[i])` |

**Sources:** [search_r1/llm_agent/generation_ts.py:622-671]()

---

## Stage 2: Score Assignment

Each leaf node stores its original score via `set_leaf_original_score()`. This score represents the quality of the complete trajectory from root to leaf.

```python
def set_leaf_original_score(self, score: float):
    """Set the original score of the leaf"""
    self.original_score = score
```

The `original_score` attribute persists on the node and serves as the basis for all subsequent score computations.

**Sources:** [search_r1/llm_agent/tree_node.py:175-179]()

---

## Stage 3: Subtree Score Aggregation

Before computing final scores, the system aggregates leaf scores throughout the tree using depth-first search. This provides each node with the sum of all leaf scores in its subtree.

```mermaid
graph TB
    ROOT["Root Node<br/>subtree_leaf_score = 8.5"]
    N1["Node A<br/>subtree_leaf_score = 5.0"]
    N2["Node B<br/>subtree_leaf_score = 3.5"]
    L1["Leaf 1<br/>original_score = 2.0<br/>subtree_leaf_score = 2.0"]
    L2["Leaf 2<br/>original_score = 3.0<br/>subtree_leaf_score = 3.0"]
    L3["Leaf 3<br/>original_score = 1.5<br/>subtree_leaf_score = 1.5"]
    L4["Leaf 4<br/>original_score = 2.0<br/>subtree_leaf_score = 2.0"]
    
    ROOT --> N1
    ROOT --> N2
    N1 --> L1
    N1 --> L2
    N2 --> L3
    N2 --> L4
```

The recursive DFS algorithm:

```python
@staticmethod
def dfs_subtree_leaf_score(tmp_node: 'TreeNode') -> float:
    """Do dfs and compute the subtree leaf original score"""
    subtree_leaf_score = tmp_node.original_score
    for node in tmp_node.child_node:
        subtree_leaf_score += TreeNode.dfs_subtree_leaf_score(node)
    tmp_node.subtree_leaf_score = subtree_leaf_score
    return subtree_leaf_score
```

This is invoked from `calculate_final_score_from_root()`:

```python
# First do dfs and compute the subtree leaf original score
TreeNode.dfs_subtree_leaf_score(self)
```

**Sources:** [search_r1/llm_agent/tree_node.py:182-198]()

---

## Stage 4: Differential Score Computation

The `tree_diff` reward mode computes differential scores by comparing each node's subtree performance against its siblings and the global tree. This provides process-level supervision signals.

### Algorithm

For each non-leaf node in the tree:

1. **Compute node mean score**: `curr_score_mean = node.subtree_leaf_score / curr_leaf_num`
2. **Compute global mean**: `global_score_mean = root.subtree_leaf_score / total_leaf_num`
3. **Compute parent mean**: `parent_score_mean = parent.subtree_leaf_score / parent_leaf_num`
4. **Calculate differential**:
   - Global component: `global_score = curr_score_mean - global_score_mean` (set to 0.0)
   - Local component: `local_score = curr_score_mean - parent_score_mean`
   - Diff score: `diff_score = max(global_score + local_score - margin, 0.0)`
5. **Final score**: `final_score = (diff_score + curr_score_mean) / sqrt(curr_leaf_num)`

```mermaid
flowchart LR
    subgraph "Node Metrics"
        CLS["curr_leaf_num<br/>Leaves in subtree"]
        CSS["curr_score_mean<br/>Average leaf score"]
    end
    
    subgraph "Comparison Baselines"
        GLS["global_score_mean<br/>Entire tree average"]
        PLS["parent_score_mean<br/>Parent subtree average"]
    end
    
    subgraph "Differential Components"
        GC["global_score = 0.0<br/>(disabled)"]
        LC["local_score =<br/>curr_mean - parent_mean"]
        DIFF["diff_score =<br/>max(local_score - margin, 0)"]
    end
    
    subgraph "Final Computation"
        FS["final_score =<br/>(diff_score + curr_mean) /<br/>sqrt(curr_leaf_num)"]
    end
    
    CLS --> CSS
    CSS --> LC
    PLS --> LC
    LC --> DIFF
    DIFF --> FS
    CSS --> FS
    CLS --> FS
```

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `reward_mode` | `'base'` | Mode selection: `'base'` or `'tree_diff'` |
| `margin` | `0.1` | Minimum improvement threshold for differential rewards |

**Sources:** [search_r1/llm_agent/tree_node.py:192-222](), [search_r1/llm_agent/generation_ts.py:34]()

---

## Stage 5: Token-Level Score Extraction

The final stage converts node-level scores into token-level training signals. The approach differs based on `reward_mode`:

### Base Mode (Tree-GRPO)

In `'base'` mode, only the final token of the complete trajectory receives the original score:

```python
else:  # base mode
    valid_response_length = self.tensor_fn.create_attention_mask(self.responses).sum()
    final_token_level_scores[valid_response_length-1] = self.original_score
```

This assigns the leaf's `original_score` to the last valid token position.

### Tree-Diff Mode

In `'tree_diff'` mode, the method walks up the tree from the leaf, assigning each ancestor's `final_score` to the token range it generated:

```python
if self.reward_mode == 'tree_diff':
    valid_response_length_list = []
    scores_list = []
    node = self.parent_node
    while node:
        if node.is_root:
            break
        valid_response_length = self.tensor_fn.create_attention_mask(node.responses).sum()
        valid_response_length_list.append(valid_response_length)
        scores_list.append(node.final_score)
        node = node.parent_node
```

Token ranges are assigned using cumulative response lengths:

```python
for i in range(1, len(valid_response_length_list)):
    score = scores_list[i]
    l = valid_response_length_list[i-1]
    r = valid_response_length_list[i] - 1
    if l < r:
        final_token_level_scores[l:r] = score
```

```mermaid
graph TB
    subgraph "Token-Level Assignment Example"
        T0_10["Tokens 0-10<br/>score = 0.0<br/>(from root)"]
        T11_25["Tokens 11-25<br/>score = 0.5<br/>(from node A)"]
        T26_40["Tokens 26-40<br/>score = 0.8<br/>(from node B)"]
        T41["Token 41<br/>score = 2.0<br/>(leaf original)"]
    end
    
    ROOT["Root Node"]
    NA["Node A<br/>final_score = 0.5"]
    NB["Node B<br/>final_score = 0.8"]
    LEAF["Leaf<br/>original_score = 2.0"]
    
    ROOT --> NA
    NA --> NB
    NB --> LEAF
    
    ROOT -.generates.-> T0_10
    NA -.generates.-> T11_25
    NB -.generates.-> T26_40
    LEAF -.generates.-> T41
```

**Sources:** [search_r1/llm_agent/tree_node.py:224-259]()

---

## Integration with Training Pipeline

The token-level scores are returned as part of the `final_output` DataProto and used directly for policy optimization:

```python
# In run_llm_loop_tree_search()
final_token_level_scores_list = []
for node in final_node_list:
    final_token_level_scores_list.append(node.get_token_level_score_from_leaf())
final_token_level_scores = self.tensor_fn.pad_and_stack(
    final_token_level_scores_list, pad_to_left=False, pad_value=0.0
)
final_output.batch['token_level_scores'] = final_token_level_scores
```

The resulting tensor has shape `[batch_size, seq_len]` where each position contains the reward signal for that token.

### Batch Structure

The final output is organized as `BS x M x K` where:
- `BS`: Original batch size
- `M`: Number of initial trees (`config.m`)
- `K`: Number of sampled leaves per tree (`config.k`)

All `M x K` trajectories for a given prompt share the same `tree_uid` to enable tree-level comparisons.

**Sources:** [search_r1/llm_agent/generation_ts.py:676-681](), [search_r1/llm_agent/generation_ts.py:701]()

---

## Reward Mode Comparison

| Aspect | Base Mode | Tree-Diff Mode |
|--------|-----------|----------------|
| **Usage** | Tree-GRPO training | Experimental differential rewards |
| **Score Assignment** | Only final token | All tokens from ancestors |
| **Requires Tree Structure** | No | Yes (uses `calculate_final_score_from_root()`) |
| **Supervision Signal** | Trajectory-level | Process-level (step-by-step) |
| **Implementation** | [tree_node.py:256-257]() | [tree_node.py:231-253]() |
| **Configuration** | `reward_mode='base'` | `reward_mode='tree_diff'` |

The base mode is simpler and aligns with standard GRPO-style reward assignment, while tree-diff mode attempts to provide finer-grained supervision by rewarding good intermediate steps.

**Sources:** [search_r1/llm_agent/tree_node.py:224-259](), [search_r1/llm_agent/generation_ts.py:34]()

---

## Key Classes and Methods

### LLMGenerationTreeSearchManager

| Method | Location | Purpose |
|--------|----------|---------|
| `run_llm_loop_tree_search()` | [generation_ts.py:554-708]() | Main orchestration of tree search and reward computation |
| Leaf sampling | [generation_ts.py:632]() | Calls `root.sample_leaf(k)` |
| Reward computation | [generation_ts.py:667]() | Invokes external `reward_fn` |
| Score assignment | [generation_ts.py:668-671]() | Sets `original_score` on leaves |
| Tree-based scoring | [generation_ts.py:673-674]() | Calls `calculate_final_score_from_root()` |
| Token-level extraction | [generation_ts.py:676-679]() | Calls `get_token_level_score_from_leaf()` |

### TreeNode

| Method | Location | Purpose |
|--------|----------|---------|
| `set_leaf_original_score()` | [tree_node.py:175-179]() | Store reward function output |
| `dfs_subtree_leaf_score()` | [tree_node.py:182-190]() | Aggregate scores via DFS |
| `calculate_final_score_from_root()` | [tree_node.py:192-222]() | Compute differential rewards |
| `get_token_level_score_from_leaf()` | [tree_node.py:224-259]() | Extract training signals |

**Sources:** [search_r1/llm_agent/generation_ts.py:554-708](), [search_r1/llm_agent/tree_node.py:175-259]()

---

## Configuration

Reward-related configuration in `GenerationTreeSearchConfig`:

```python
@dataclass
class GenerationTreeSearchConfig:
    k: int = 4  # Number of final selected samples per tree
    reward_mode: str = 'tree_diff'  # 'base' or 'tree_diff'
    # ... other fields
```

The `TreeNode` also accepts configuration:

```python
def __init__(
    self,
    # ... other parameters
    reward_mode: str = 'base',
    margin: float = 0.1,  # For tree_diff mode
    # ...
):
```

**Sources:** [search_r1/llm_agent/generation_ts.py:19-36](), [search_r1/llm_agent/tree_node.py:22-46]()

---

# Page: Baseline GRPO Algorithm

# Baseline GRPO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)

</details>



## Purpose and Scope

This document describes the **baseline GRPO (Group Relative Policy Optimization) algorithm** implemented in the Tree-GRPO codebase. The baseline uses a **chain-based rollout strategy** where each trajectory is explored independently during reinforcement learning training. This serves as the comparison baseline for the novel Tree-GRPO approach.

For the tree-search based reinforcement learning approach that improves upon this baseline, see [Tree-GRPO Algorithm](#3.1). For shared utilities used by both algorithms, see [LLM Agent Components](#3.3).

**Key Characteristics:**
- Independent chain-based trajectory rollouts
- Each sequence is explored separately without shared computation
- Uses 4x computational budget compared to Tree-GRPO
- Simpler implementation but less sample-efficient
- Implemented in `LLMGenerationManager` class

**Sources:** [README.md:42-51](), [search_r1/llm_agent/generation.py:1-664]()

---

## Algorithm Overview

The baseline GRPO algorithm generates trajectories through a **multi-turn conversational loop** where the LLM agent interacts with a retrieval environment. Each trajectory is an independent chain of reasoning steps and search actions.

```mermaid
graph TB
    Input["Training Batch<br/>(prompts)"]
    Init["Initialize Rolling State<br/>LLMGenerationManager"]
    Loop["Generation Loop<br/>(max_turns iterations)"]
    Generate["Generate Response<br/>actor_rollout_wg.generate_sequences()"]
    Parse["Parse Actions<br/>postprocess_predictions()"]
    Execute["Execute in Environment<br/>execute_predictions()"]
    UpdateState["Update Rolling State<br/>_update_rolling_state()"]
    CheckDone{"All trajectories<br/>done?"}
    FinalGen["Final Generation<br/>(if active)"]
    Compose["Compose Output<br/>_compose_final_output()"]
    Output["Final Trajectories<br/>(with responses)"]
    
    Input --> Init
    Init --> Loop
    Loop --> Generate
    Generate --> Parse
    Parse --> Execute
    Execute --> UpdateState
    UpdateState --> CheckDone
    CheckDone -->|"No"| Loop
    CheckDone -->|"Yes"| FinalGen
    FinalGen --> Compose
    Compose --> Output
    
    Execute -.->|"<search> action"| Search["batch_search()"]
    Search -.->|"<information>"| UpdateState
```

**Baseline vs Tree-GRPO Rollout Strategy:**

| Aspect | Baseline GRPO | Tree-GRPO |
|--------|---------------|-----------|
| Rollout Structure | Independent chains | Shared tree structure |
| Computational Budget | 4x (typical) | 1x (baseline) |
| Node Sharing | None | ReAct step-level nodes shared |
| Supervision Signal | Chain-level rewards | Differential tree rewards |
| Implementation | `LLMGenerationManager` | `LLMGenerationTreeSearchManager` |

**Sources:** [README.md:42-51](), [search_r1/llm_agent/generation.py:225-334]()

---

## Core Components

### LLMGenerationManager Class

The `LLMGenerationManager` class orchestrates chain-based trajectory generation for baseline GRPO training.

```mermaid
classDiagram
    class LLMGenerationManager {
        +tokenizer
        +actor_rollout_wg
        +config: GenerationConfig
        +is_validation: bool
        +tensor_fn: TensorHelper
        
        +run_llm_loop(gen_batch, initial_input_ids)
        +execute_predictions(predictions, pad_token, active_mask)
        +postprocess_predictions(predictions)
        +batch_search(queries)
        -_generate_with_gpu_padding(active_batch)
        -_postprocess_responses(responses)
        -_process_next_obs(next_obs)
        -_update_rolling_state(rollings, cur_responses, next_obs_ids)
        -_update_right_side(right_side, cur_responses, next_obs_ids)
        -_compose_final_output(left_side, right_side, meta_info)
    }
    
    class GenerationConfig {
        +max_turns: int
        +max_start_length: int
        +max_prompt_length: int
        +max_response_length: int
        +max_obs_length: int
        +num_gpus: int
        +no_think_rl: bool
        +search_url: str
        +topk: int
    }
    
    class TensorHelper {
        +config: TensorConfig
        +concatenate_with_padding(tensors)
        +create_attention_mask(input_ids)
        +create_position_ids(attention_mask)
        +cut_to_effective_len(batch, keys)
    }
    
    class ActorRolloutWG {
        +generate_sequences(batch)
    }
    
    LLMGenerationManager --> GenerationConfig
    LLMGenerationManager --> TensorHelper
    LLMGenerationManager --> ActorRolloutWG
```

**Component Responsibilities:**

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `LLMGenerationManager` | Main orchestrator for chain-based rollouts | `run_llm_loop`, `execute_predictions` |
| `GenerationConfig` | Configuration parameters | N/A (dataclass) |
| `TensorHelper` | Tensor manipulation utilities | `concatenate_with_padding`, `create_attention_mask` |
| `actor_rollout_wg` | vLLM-based inference backend | `generate_sequences` |

**Sources:** [search_r1/llm_agent/generation.py:15-45](), [search_r1/llm_agent/generation.py:27-46]()

---

## Generation Loop Flow

The `run_llm_loop` method implements the core multi-turn generation algorithm. It maintains a rolling conversation state and executes actions until all trajectories complete or reach `max_turns`.

### Sequence Diagram

```mermaid
sequenceDiagram
    participant Batch as "Training Batch"
    participant Manager as "LLMGenerationManager"
    participant Actor as "actor_rollout_wg"
    participant Parser as "postprocess_predictions()"
    participant Env as "execute_predictions()"
    participant Search as "batch_search()"
    
    Batch->>Manager: Initial prompts
    Manager->>Manager: Initialize rolling state
    
    loop For each turn (max_turns)
        Manager->>Manager: Check active_mask
        alt Has active trajectories
            Manager->>Actor: generate_sequences(rollings)
            Actor-->>Manager: Response tokens
            Manager->>Parser: Parse responses
            Parser-->>Manager: actions, contents
            Manager->>Env: Execute actions
            
            alt Action is "search"
                Env->>Search: Query search engine
                Search-->>Env: Information results
                Env-->>Manager: <information> observation
            else Action is "answer"
                Env-->>Manager: Empty observation, done=True
            else Invalid action
                Env-->>Manager: Error message, done=False
            end
            
            Manager->>Manager: Update rolling state
            Manager->>Manager: Update active_mask
        end
    end
    
    Manager->>Manager: Final generation (if needed)
    Manager->>Manager: Compose final output
    Manager-->>Batch: Complete trajectories
```

### State Management

The generation loop maintains three key state objects:

**Rolling State (Left-to-Right):**
```python
# Maintained in rollings: DataProto
{
    'input_ids': tensor,      # Full conversation history
    'attention_mask': tensor,  # Valid token positions
    'position_ids': tensor     # Position encoding
}
```

**Original Left Side (Prompt):**
```python
# Maintained in original_left_side: Dict
{
    'input_ids': initial_input_ids[:, -max_start_length:]
}
```

**Original Right Side (Responses):**
```python
# Maintained in original_right_side: Dict
{
    'responses': tensor,              # All generated tokens
    'responses_with_info_mask': tensor # With info regions masked
}
```

**Sources:** [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation.py:228-237]()

---

## Action Parsing and Execution

### Response Postprocessing

The `_postprocess_responses` method extracts structured actions from LLM outputs by searching for `<search>`, `</search>`, `<answer>`, and `</answer>` tags.

```mermaid
graph LR
    RawResp["Raw LLM Response"]
    Decode["Decode to String<br/>batch_decode()"]
    Split{"Contains<br/>tag?"}
    SearchSplit["Split at </search>"]
    AnswerSplit["Split at </answer>"]
    NoSplit["Keep full response"]
    Tokenize["Re-tokenize<br/>_batch_tokenize()"]
    Output["Processed Tokens"]
    
    RawResp --> Decode
    Decode --> Split
    Split -->|"</search>"| SearchSplit
    Split -->|"</answer>"| AnswerSplit
    Split -->|"Neither"| NoSplit
    SearchSplit --> Tokenize
    AnswerSplit --> Tokenize
    NoSplit --> Tokenize
    Tokenize --> Output
```

**Code Implementation:**
```python
# From search_r1/llm_agent/generation.py:56-77
responses_str = [resp.split('</search>')[0] + '</search>'
         if '</search>' in resp 
         else resp.split('</answer>')[0] + '</answer>'
         if '</answer>' in resp 
         else resp
         for resp in responses_str]
```

**Sources:** [search_r1/llm_agent/generation.py:56-77]()

### Action Extraction Pattern

The `postprocess_predictions` method uses regex to extract action type and content:

```python
# Pattern from search_r1/llm_agent/generation.py:437
pattern = r'<(search|answer)>(.*?)</\1>'
```

**Action Types:**

| Action | Trigger Pattern | Result |
|--------|----------------|--------|
| `search` | `<search>query</search>` | Call `batch_search()`, get `<information>` |
| `answer` | `<answer>text</answer>` | Mark trajectory as done |
| `None` | No valid tags | Return error observation |

**Sources:** [search_r1/llm_agent/generation.py:422-451]()

---

## Environment Step Function

The `execute_predictions` method serves as the **environment step function**, translating LLM actions into observations.

```mermaid
graph TB
    Predictions["List of Predictions"]
    Parse["postprocess_predictions()<br/>Extract actions & contents"]
    CollectQueries["Collect search queries"]
    BatchSearch["batch_search()<br/>Call retrieval API"]
    Results["Search results list"]
    
    IterateActions["Iterate over actions"]
    CheckActive{"Active<br/>trajectory?"}
    CheckAction{"Action<br/>type?"}
    
    SearchObs["Observation:<br/><information>results</information><br/>done=False"]
    AnswerObs["Observation: empty<br/>done=True"]
    InvalidObs["Observation: error message<br/>done=False"]
    InactiveObs["Observation: empty<br/>done=True"]
    
    Predictions --> Parse
    Parse --> CollectQueries
    CollectQueries --> BatchSearch
    BatchSearch --> Results
    
    Parse --> IterateActions
    IterateActions --> CheckActive
    
    CheckActive -->|"No"| InactiveObs
    CheckActive -->|"Yes"| CheckAction
    
    CheckAction -->|"search"| SearchObs
    CheckAction -->|"answer"| AnswerObs
    CheckAction -->|"None"| InvalidObs
    
    SearchObs --> Output["next_obs, dones,<br/>valid_action, is_search"]
    AnswerObs --> Output
    InvalidObs --> Output
    InactiveObs --> Output
```

**Observation Format Examples:**

```python
# Search action (valid)
next_obs = '\n\n<information>Doc 1(Title: ...) ...\n</information>\n\n'
done = False
valid_action = 1
is_search = 1

# Answer action (valid)
next_obs = ''
done = True
valid_action = 1
is_search = 0

# Invalid action
next_obs = '\nMy previous action is invalid. ...\n'
done = False
valid_action = 0
is_search = 0
```

**Sources:** [search_r1/llm_agent/generation.py:368-420]()

---

## Batch Search Integration

The baseline GRPO algorithm integrates with retrieval services through a batch search mechanism.

### Search Flow

```mermaid
sequenceDiagram
    participant Manager as "LLMGenerationManager"
    participant BatchSearch as "batch_search()"
    participant API as "_batch_search()"
    participant Server as "Search Server<br/>(search_url)"
    participant Format as "_passages2string()"
    
    Manager->>BatchSearch: List of queries
    BatchSearch->>API: queries, topk
    API->>Server: POST /retrieve
    Note over API,Server: Payload: {queries, topk, return_scores}
    Server-->>API: JSON response with results
    API-->>BatchSearch: results['result']
    
    loop For each result
        BatchSearch->>Format: retrieval_result
        Format-->>BatchSearch: Formatted string
    end
    
    BatchSearch-->>Manager: List of formatted passages
```

### Passage Formatting

The `_passages2string` method converts retrieval results into a readable format:

```python
# From search_r1/llm_agent/generation.py:475-490
format_reference = ''
for idx, doc_item in enumerate(retrieval_result):
    content = doc_item['document']['contents']
    title = content.split("\n")[0]
    text = "\n".join(content.split("\n")[1:])
    format_reference += f"Doc {idx+1}(Title: {title}) {text}\n"
```

**Output Format:**
```
Doc 1(Title: Article Title) Article content...
Doc 2(Title: Another Title) More content...
Doc 3(Title: Third Title) Additional info...
```

**Sources:** [search_r1/llm_agent/generation.py:453-490]()

---

## Configuration Parameters

The `GenerationConfig` dataclass controls all aspects of the generation process.

### Configuration Table

| Parameter | Type | Purpose | Typical Value |
|-----------|------|---------|---------------|
| `max_turns` | `int` | Maximum reasoning-action loops | 4-6 |
| `max_start_length` | `int` | Initial prompt length to keep | 2048 |
| `max_prompt_length` | `int` | Maximum total context length | 4096 |
| `max_response_length` | `int` | Maximum tokens per generation | 500 |
| `max_obs_length` | `int` | Maximum observation/info length | 500 |
| `num_gpus` | `int` | Number of GPUs for padding | 2-8 |
| `no_think_rl` | `bool` | Disable thinking phase | False |
| `search_url` | `str` | Retrieval server endpoint | `"http://127.0.0.1:8000/retrieve"` |
| `topk` | `int` | Number of search results | 3 |

### Multi-GPU Padding

The `_generate_with_gpu_padding` method ensures batch sizes are divisible by `num_gpus` for efficient distributed inference:

```mermaid
graph TB
    ActiveBatch["Active Batch<br/>(size B)"]
    CheckDivisible{"B % num_gpus<br/>== 0?"}
    DirectGen["Direct Generation<br/>generate_sequences()"]
    CalcPadding["Calculate padding_size<br/>= num_gpus - (B % num_gpus)"]
    AddPadding["Replicate first sequence<br/>padding_size times"]
    PaddedGen["Generate with<br/>padded batch"]
    RemovePadding["Remove padding<br/>from output"]
    Output["Generation Output"]
    
    ActiveBatch --> CheckDivisible
    CheckDivisible -->|"Yes"| DirectGen
    CheckDivisible -->|"No"| CalcPadding
    CalcPadding --> AddPadding
    AddPadding --> PaddedGen
    PaddedGen --> RemovePadding
    DirectGen --> Output
    RemovePadding --> Output
```

**Sources:** [search_r1/llm_agent/generation.py:15-25](), [search_r1/llm_agent/generation.py:174-223]()

---

## Tensor State Updates

### Rolling State Update

The `_update_rolling_state` method maintains the conversation context by concatenating new responses and observations:

```mermaid
graph LR
    subgraph "Input Tensors"
        Old["rollings.batch<br/>['input_ids']"]
        Resp["cur_responses"]
        Obs["next_obs_ids"]
    end
    
    subgraph "TensorHelper Operations"
        Concat["concatenate_with_padding()"]
        AttMask["create_attention_mask()"]
        PosMask["create_position_ids()"]
        Cut["Cut to max_prompt_length"]
    end
    
    subgraph "Output"
        NewRollings["new_rollings<br/>DataProto"]
    end
    
    Old --> Concat
    Resp --> Concat
    Obs --> Concat
    Concat --> AttMask
    AttMask --> PosMask
    PosMask --> Cut
    Cut --> NewRollings
```

**Implementation:**
```python
# From search_r1/llm_agent/generation.py:95-120
new_input_ids = self.tensor_fn.concatenate_with_padding([
    rollings.batch['input_ids'],
    cur_responses,
    next_obs_ids
])

new_attention_mask = self.tensor_fn.create_attention_mask(new_input_ids)
new_position_ids = self.tensor_fn.create_position_ids(new_attention_mask)

effective_len = new_attention_mask.sum(dim=1).max()
max_len = min(self.config.max_prompt_length, effective_len)

new_rollings = DataProto.from_dict({
    'input_ids': new_input_ids[:, -max_len:],
    'position_ids': new_position_ids[:, -max_len:],
    'attention_mask': new_attention_mask[:, -max_len:]
})
```

**Sources:** [search_r1/llm_agent/generation.py:95-120]()

### Information Masking

The `_info_masked_concatenate_with_padding` method creates two versions of the response sequence: one normal and one with information regions masked for reward computation.

```python
# From search_r1/llm_agent/generation.py:122-145
if info is not None:
    tensors.append(info)
    info_mask = torch.full(info.size(), pad_id, dtype=info.dtype, device=info.device)
    tensors_with_mask.append(info_mask)

concatenated = torch.cat(tensors, dim=1)
concatenated_with_info = torch.cat(tensors_with_mask, dim=1)
```

This enables the reward function to ignore retrieved information when scoring agent-generated reasoning.

**Sources:** [search_r1/llm_agent/generation.py:122-145]()

---

## Final Output Composition

The `_compose_final_output` method assembles the complete trajectory for reward computation and RL training.

### Output Structure

```mermaid
graph TB
    subgraph "Input Components"
        LeftSide["left_side<br/>['input_ids']<br/>(original prompt)"]
        RightSide["right_side<br/>['responses']<br/>(all generations)"]
        RightMask["right_side<br/>['responses_with_info_mask']"]
        Meta["meta_info<br/>(statistics)"]
    end
    
    subgraph "Composition"
        CatPromptResp["Concatenate<br/>prompts + responses"]
        CreateAttMask["create_attention_mask()<br/>for both versions"]
        CreatePosIds["create_position_ids()"]
    end
    
    subgraph "Final Output (DataProto)"
        Prompts["prompts"]
        InputIds["input_ids"]
        Responses["responses"]
        RespInfo["responses_with_info_mask"]
        AttMask["attention_mask"]
        InfoMask["info_mask"]
        PosIds["position_ids"]
        MetaOut["meta_info"]
    end
    
    LeftSide --> Prompts
    LeftSide --> CatPromptResp
    RightSide --> CatPromptResp
    RightSide --> Responses
    RightMask --> RespInfo
    
    CatPromptResp --> InputIds
    InputIds --> CreateAttMask
    CreateAttMask --> AttMask
    CreateAttMask --> InfoMask
    AttMask --> CreatePosIds
    CreatePosIds --> PosIds
    
    Meta --> MetaOut
```

**Metadata Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `turns_stats` | `List[int]` | Number of turns per trajectory |
| `active_mask` | `List[bool]` | Final active status |
| `valid_action_stats` | `List[int]` | Count of valid actions |
| `valid_search_stats` | `List[int]` | Count of search actions |

**Sources:** [search_r1/llm_agent/generation.py:336-366]()

---

## Computational Cost Analysis

The baseline GRPO algorithm's computational cost scales linearly with the number of independent chains.

### Cost Comparison

For a training batch with target rollout budget `B`:

**Baseline GRPO:**
- Generate `B` independent chains
- Each chain: `max_turns` generations
- Total generations: `B × max_turns`
- No computation sharing across chains

**Tree-GRPO (for comparison):**
- Generate `m` initial trees
- Expand `n` nodes × `l` iterations
- Total generations: `m × max_turns + n × l × max_turns`
- Shared computation across tree branches
- Typically: `m × max_turns + n × l × max_turns ≈ B/4 × max_turns`

**Example with 4 rollouts per question:**

| Method | Rollout Budget | Trajectories | Computation |
|--------|----------------|--------------|-------------|
| Baseline GRPO | 4x | 4 independent chains | `4 × max_turns` |
| Tree-GRPO | 1x | 1 tree (4 leaves) | `~1 × max_turns` |

**Sources:** [README.md:42-51]()

---

## Usage Example

Training configuration from the codebase:

```bash
# From train_multihopqa_grpo.sh (referenced in README)
conda activate treegrpo
bash train_multihopqa_grpo.sh
```

**Typical Configuration:**
```python
gen_config = GenerationConfig(
    max_turns=4,                # Multi-turn reasoning
    max_start_length=2048,      # Initial prompt
    max_prompt_length=4096,     # Rolling context window
    max_response_length=500,    # Per-turn generation
    max_obs_length=500,         # Search results
    num_gpus=2,                 # Distributed inference
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,                     # Top-3 search results
)
```

**Sources:** [README.md:115-119](), [search_r1/llm_agent/generation.py:558-568]()

---

## Summary

The baseline GRPO algorithm provides a straightforward chain-based rollout strategy for LLM agent reinforcement learning:

**Key Components:**
- `LLMGenerationManager`: Main orchestration class
- `run_llm_loop`: Multi-turn generation loop
- `execute_predictions`: Environment step function
- `batch_search`: Retrieval integration

**Advantages:**
- Simple implementation
- Proven RL training approach
- Straightforward debugging

**Limitations:**
- No computation sharing between chains
- 4x higher computational cost than Tree-GRPO
- Independent chain supervision only

The baseline serves as both a functional training method and a comparison point for evaluating the improvements offered by the tree-search approach described in [Tree-GRPO Algorithm](#3.1).

**Sources:** [search_r1/llm_agent/generation.py:1-664](), [README.md:115-144]()

---

# Page: LLM Agent Components

# LLM Agent Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)
- [search_r1/llm_agent/tensor_helper.py](search_r1/llm_agent/tensor_helper.py)

</details>



This document describes the shared utility components and helper classes used by both the baseline GRPO algorithm ([3.2](#3.2)) and the Tree-GRPO algorithm ([3.1](#3.1)). These components provide common functionality for tensor manipulation, action parsing, search integration, and multi-GPU generation support.

For the specific generation managers that orchestrate these components, see [Tree Search Manager](#3.1.1) for tree-based generation and [Baseline GRPO Algorithm](#3.2) for chain-based generation. For the tree data structure used exclusively in Tree-GRPO, see [Tree Node Structure](#3.1.2).

---

## Overview

The LLM agent components form a foundational layer that both training algorithms rely on. They abstract away low-level operations related to:

- **Tensor operations**: Padding, concatenation, attention mask creation, and position ID generation
- **Action execution**: Parsing LLM outputs into structured actions (`<search>` or `<answer>`)
- **Search integration**: Batched retrieval from external search engines
- **Multi-GPU support**: Handling batch padding requirements for distributed generation

All components are designed to work with the veRL framework's `DataProto` structure and support both chain-based and tree-based generation patterns.

---

## Component Architecture

The following diagram illustrates how shared components are used by both generation managers:

```mermaid
graph TB
    subgraph "Generation Managers"
        LGM["LLMGenerationManager<br/>(generation.py)"]
        LGTSM["LLMGenerationTreeSearchManager<br/>(generation_ts.py)"]
    end
    
    subgraph "Shared Components"
        TH["TensorHelper<br/>(tensor_helper.py)"]
        TC["TensorConfig<br/>(tensor_helper.py)"]
        
        subgraph "Action Processing Methods"
            PP["postprocess_predictions()"]
            EP["execute_predictions()"]
        end
        
        subgraph "Response Processing Methods"
            PR["_postprocess_responses()"]
            PO["_process_next_obs()"]
        end
        
        subgraph "Search Integration Methods"
            BS["batch_search()"]
            PBS["_batch_search()"]
            P2S["_passages2string()"]
        end
        
        subgraph "Multi-GPU Support"
            GWP["_generate_with_gpu_padding()"]
        end
    end
    
    subgraph "External Dependencies"
        TOKENIZER["Tokenizer<br/>(HuggingFace)"]
        ACTOR["actor_rollout_wg<br/>(vLLM Worker)"]
        SEARCH_API["Search Server<br/>(HTTP REST API)"]
    end
    
    LGM --> TH
    LGTSM --> TH
    
    TH --> TC
    
    LGM --> PP
    LGM --> EP
    LGM --> PR
    LGM --> PO
    LGM --> BS
    LGM --> GWP
    
    LGTSM --> PP
    LGTSM --> EP
    LGTSM --> PR
    LGTSM --> PO
    LGTSM --> BS
    LGTSM --> GWP
    
    PP --> TOKENIZER
    PR --> TOKENIZER
    PO --> TOKENIZER
    
    BS --> PBS
    PBS --> SEARCH_API
    PBS --> P2S
    
    GWP --> ACTOR
    
    style TH fill:#ffdddd,stroke:#333,stroke-width:2px
    style TC fill:#ffeeee,stroke:#333,stroke-width:1px
```

**Sources**: [search_r1/llm_agent/generation.py:1-664](), [search_r1/llm_agent/generation_ts.py:1-1024](), [search_r1/llm_agent/tensor_helper.py:1-121]()

---

## TensorHelper and TensorConfig

### TensorConfig

The `TensorConfig` dataclass defines length constraints for various tensor operations:

| Field | Purpose |
|-------|---------|
| `pad_token_id` | Token ID used for padding sequences |
| `max_prompt_length` | Maximum length for combined prompt + response |
| `max_obs_length` | Maximum length for search observations |
| `max_start_length` | Maximum length for initial prompt |

**Sources**: [search_r1/llm_agent/tensor_helper.py:5-10]()

### TensorHelper

The `TensorHelper` class provides utility methods for tensor manipulation operations common to both generation strategies:

```mermaid
graph LR
    subgraph "TensorHelper Methods"
        CAM["create_attention_mask()"]
        CPI["create_position_ids()"]
        CWP["concatenate_with_padding()"]
        PAS["pad_and_stack()"]
        CEL["cut_to_effective_len()"]
        ELP["_example_level_pad()"]
        ELPT["_example_level_pad_tensor()"]
    end
    
    INPUT_IDS["input_ids<br/>(token IDs)"]
    ATT_MASK["attention_mask<br/>(0/1 mask)"]
    POS_IDS["position_ids<br/>(position indices)"]
    
    INPUT_IDS --> CAM
    CAM --> ATT_MASK
    ATT_MASK --> CPI
    CPI --> POS_IDS
    
    TENSORS["List[Tensor]"] --> CWP
    CWP --> PADDED["Padded Tensor"]
    
    TENSOR_LIST["List[Tensor]<br/>(varied lengths)"] --> PAS
    PAS --> STACKED["Stacked Tensor<br/>(uniform shape)"]
```

**Sources**: [search_r1/llm_agent/tensor_helper.py:12-121]()

#### Core Tensor Operations

| Method | Function | Usage |
|--------|----------|-------|
| `create_attention_mask()` | Creates attention mask from input IDs | Masks out padding tokens |
| `create_position_ids()` | Generates position IDs from attention mask | Assigns sequential positions to non-padded tokens |
| `concatenate_with_padding()` | Concatenates tensors with padding handling | Combines prompt, response, and observation tensors |
| `pad_and_stack()` | Pads list of variable-length tensors and stacks | Batches tensors with different lengths |
| `cut_to_effective_len()` | Truncates tensors to actual content length | Removes unnecessary padding before generation |
| `_example_level_pad()` | Pads inactive examples in batch | Maintains batch structure when some sequences finish early |

**Sources**: [search_r1/llm_agent/tensor_helper.py:16-86]()

#### Tensor Flow in Generation Loop

The following diagram shows how tensors flow through typical operations during a single generation step:

```mermaid
sequenceDiagram
    participant GM as Generation Manager
    participant TH as TensorHelper
    participant LLM as Actor (vLLM)
    
    Note over GM: Initial State
    GM->>TH: cut_to_effective_len(input_ids, attention_mask)
    TH-->>GM: Trimmed tensors
    
    GM->>LLM: generate_sequences(batch)
    LLM-->>GM: responses (token IDs)
    
    Note over GM: Process responses
    GM->>GM: _postprocess_responses(responses)
    GM->>GM: execute_predictions(responses_str)
    Note over GM: Get observations from search
    
    GM->>TH: concatenate_with_padding([input_ids, responses, obs])
    TH-->>GM: new_input_ids (left-padded)
    
    GM->>TH: create_attention_mask(new_input_ids)
    TH-->>GM: attention_mask
    
    GM->>TH: create_position_ids(attention_mask)
    TH-->>GM: position_ids
    
    Note over GM: Ready for next step
```

**Sources**: [search_r1/llm_agent/generation.py:95-120](), [search_r1/llm_agent/generation_ts.py:110-138]()

---

## Action Parsing and Execution

The LLM agent uses a ReAct-style framework where the model outputs structured actions using XML-like tags. Two action types are supported:

- **Search action**: `<search>query</search>` - triggers retrieval
- **Answer action**: `<answer>final answer</answer>` - terminates trajectory

### Response Postprocessing

The `_postprocess_responses()` method truncates LLM outputs at the first complete action tag:

```mermaid
graph LR
    RAW["Raw LLM Output<br/>Multiple tokens"]
    DECODE["Tokenizer.batch_decode()"]
    TRUNCATE["Truncate at<br/>&lt;/search&gt; or &lt;/answer&gt;"]
    RETOKENIZE["Tokenizer()"]
    FINAL["Cleaned Token IDs"]
    
    RAW --> DECODE
    DECODE --> TRUNCATE
    TRUNCATE --> RETOKENIZE
    RETOKENIZE --> FINAL
```

**Sources**: [search_r1/llm_agent/generation.py:56-77](), [search_r1/llm_agent/generation_ts.py:70-92]()

### Action Parsing

The `postprocess_predictions()` method extracts action type and content using regex:

| Pattern | Action Type | Content |
|---------|-------------|---------|
| `<search>...</search>` | `'search'` | Query string |
| `<answer>...</answer>` | `'answer'` | Final answer |
| No match | `None` | Empty string |

```python
# Pattern: r'<(search|answer)>(.*?)</\1>'
# Returns: (action_type, content)
```

**Sources**: [search_r1/llm_agent/generation.py:422-451](), [search_r1/llm_agent/generation_ts.py:800-829]()

### Action Execution

The `execute_predictions()` method implements the environment step function:

```mermaid
graph TB
    START["Parse predictions<br/>postprocess_predictions()"]
    
    CHECK{"Action type?"}
    
    SEARCH["action='search'"]
    ANSWER["action='answer'"]
    INVALID["action=None"]
    
    SEARCH_EXEC["batch_search(queries)"]
    SEARCH_OBS["observation:<br/>&lt;information&gt;...&lt;/information&gt;"]
    SEARCH_DONE["done=False"]
    
    ANSWER_OBS["observation: ''"]
    ANSWER_DONE["done=True"]
    
    INVALID_OBS["observation:<br/>'My previous action is invalid...'"]
    INVALID_DONE["done=False"]
    
    START --> CHECK
    CHECK -->|search| SEARCH
    CHECK -->|answer| ANSWER
    CHECK -->|invalid| INVALID
    
    SEARCH --> SEARCH_EXEC
    SEARCH_EXEC --> SEARCH_OBS
    SEARCH_OBS --> SEARCH_DONE
    
    ANSWER --> ANSWER_OBS
    ANSWER_OBS --> ANSWER_DONE
    
    INVALID --> INVALID_OBS
    INVALID_OBS --> INVALID_DONE
```

**Sources**: [search_r1/llm_agent/generation.py:368-420](), [search_r1/llm_agent/generation_ts.py:742-798]()

#### Execution Return Values

Each call to `execute_predictions()` returns four lists:

| Return Value | Type | Description |
|--------------|------|-------------|
| `next_obs` | `List[str]` | Observation strings to append to context |
| `dones` | `List[int]` | 1 if trajectory terminated, 0 otherwise |
| `valid_action` | `List[int]` | 1 if action was valid (search or answer), 0 if malformed |
| `is_search` | `List[int]` | 1 if search action, 0 otherwise |

**Sources**: [search_r1/llm_agent/generation.py:368-420](), [search_r1/llm_agent/generation_ts.py:742-798]()

---

## Search Integration

### Batch Search Pipeline

The search integration supports batched retrieval to minimize HTTP overhead:

```mermaid
sequenceDiagram
    participant EM as execute_predictions()
    participant BS as batch_search()
    participant PBS as _batch_search()
    participant API as Search Server<br/>(HTTP REST)
    participant P2S as _passages2string()
    
    EM->>EM: Extract search queries from actions
    EM->>BS: batch_search(queries)
    
    BS->>PBS: _batch_search(queries)
    PBS->>API: POST /retrieve<br/>{queries, topk, return_scores}
    API-->>PBS: JSON response with results
    PBS-->>BS: results['result']
    
    loop For each result
        BS->>P2S: _passages2string(result)
        P2S-->>BS: Formatted string
    end
    
    BS-->>EM: List of formatted passages
    EM->>EM: Wrap in &lt;information&gt; tags
```

**Sources**: [search_r1/llm_agent/generation.py:453-490](), [search_r1/llm_agent/generation_ts.py:831-868]()

### Search Request Format

The `_batch_search()` method constructs HTTP POST requests:

```python
payload = {
    "queries": queries,           # List[str]
    "topk": self.config.topk,     # Number of documents per query (default: 3)
    "return_scores": True          # Include relevance scores
}
response = requests.post(self.config.search_url, json=payload)
```

**Sources**: [search_r1/llm_agent/generation.py:465-473](), [search_r1/llm_agent/generation_ts.py:843-851]()

### Passage Formatting

The `_passages2string()` method formats retrieved documents:

| Input Format | Output Format |
|--------------|---------------|
| List of dicts with `document.contents` | `Doc 1(Title: {title}) {text}\nDoc 2...` |
| Extracts title from first line | Documents numbered sequentially |

Example output:
```
Doc 1(Title: Black Sabbath) Black Sabbath were an English rock band...
Doc 2(Title: Heavy Metal Music) Heavy metal is a genre of rock music...
Doc 3(Title: The Sabbath Stones) The Sabbath Stones is a compilation album...
```

**Sources**: [search_r1/llm_agent/generation.py:475-490](), [search_r1/llm_agent/generation_ts.py:853-868]()

---

## Multi-GPU Generation Support

### GPU Padding Wrapper

The `_generate_with_gpu_padding()` method ensures batch sizes are divisible by the number of GPUs:

```mermaid
graph TB
    START["Input batch<br/>(size B)"]
    
    CHECK{"B % num_gpus<br/>== 0?"}
    
    DIRECT["generate_sequences()<br/>(no padding)"]
    
    PAD_CALC["padding_size =<br/>num_gpus - remainder"]
    PAD_ADD["Repeat first sequence<br/>padding_size times"]
    PAD_CAT["Concatenate to batch"]
    
    GEN["generate_sequences()<br/>(padded batch)"]
    
    TRIM["Remove padding_size<br/>sequences from output"]
    
    FINAL["Output batch<br/>(original size B)"]
    
    START --> CHECK
    CHECK -->|Yes| DIRECT
    CHECK -->|No| PAD_CALC
    
    PAD_CALC --> PAD_ADD
    PAD_ADD --> PAD_CAT
    PAD_CAT --> GEN
    
    GEN --> TRIM
    TRIM --> FINAL
    DIRECT --> FINAL
```

**Sources**: [search_r1/llm_agent/generation.py:174-223](), [search_r1/llm_agent/generation_ts.py:222-271]()

### Padding Strategy

When batch size is not divisible by `num_gpus`, the method:

1. **Calculates padding**: `padding_size = num_gpus - (batch_size % num_gpus)`
2. **Duplicates first sequence**: Uses `batch[0]` as padding template
3. **Generates with padded batch**: Sends to vLLM actor worker
4. **Trims output**: Removes last `padding_size` sequences
5. **Preserves metadata**: Also trims `meta_info` tensors

This ensures distributed generation works correctly without hanging when batch sizes don't align with GPU counts.

**Sources**: [search_r1/llm_agent/generation.py:174-223](), [search_r1/llm_agent/generation_ts.py:222-271]()

---

## Configuration Dataclasses

### GenerationConfig

Used by `LLMGenerationManager` for chain-based generation:

| Field | Type | Description |
|-------|------|-------------|
| `max_turns` | `int` | Maximum ReAct turns per trajectory |
| `max_start_length` | `int` | Maximum prompt length to keep |
| `max_prompt_length` | `int` | Maximum total context length |
| `max_response_length` | `int` | Maximum tokens per LLM response |
| `max_obs_length` | `int` | Maximum observation length |
| `num_gpus` | `int` | Number of GPUs for distributed generation |
| `no_think_rl` | `bool` | Disable thinking tokens (experimental) |
| `search_url` | `str` | HTTP endpoint for search server |
| `topk` | `int` | Number of documents to retrieve |

**Sources**: [search_r1/llm_agent/generation.py:15-25]()

### GenerationTreeSearchConfig

Extends base configuration with tree search parameters:

| Additional Field | Type | Description |
|------------------|------|-------------|
| `m` | `int` | Number of initial trees per prompt |
| `n` | `int` | Number of nodes to expand per iteration |
| `l` | `int` | Number of expansion iterations |
| `k` | `int` | Number of leaf samples per tree |
| `reward_mode` | `str` | Reward calculation mode (`'tree_diff'`, `'base'`) |
| `expand_mode` | `str` | Node selection strategy (`'random'`, etc.) |

**Sources**: [search_r1/llm_agent/generation_ts.py:19-35]()

---

## Data Flow Through Shared Components

The following diagram illustrates how data flows through shared components during a typical generation step:

```mermaid
graph TB
    subgraph "Input Preparation"
        BATCH["DataProto batch<br/>input_ids, attention_mask, position_ids"]
        CUT["TensorHelper.cut_to_effective_len()"]
        BATCH --> CUT
    end
    
    subgraph "Generation"
        PADDING["_generate_with_gpu_padding()"]
        VLLM["actor_rollout_wg.generate_sequences()"]
        CUT --> PADDING
        PADDING --> VLLM
    end
    
    subgraph "Response Processing"
        DECODE["Tokenizer.batch_decode()"]
        POSTPROC["_postprocess_responses()<br/>Truncate at action tags"]
        RETOK["Tokenizer()<br/>Re-tokenize cleaned text"]
        
        VLLM --> DECODE
        DECODE --> POSTPROC
        POSTPROC --> RETOK
    end
    
    subgraph "Action Execution"
        PARSE["postprocess_predictions()<br/>Regex: &lt;search&gt;|&lt;answer&gt;"]
        EXEC["execute_predictions()"]
        SEARCH["batch_search()<br/>HTTP POST to search server"]
        FORMAT["_passages2string()"]
        
        RETOK --> PARSE
        PARSE --> EXEC
        EXEC --> SEARCH
        SEARCH --> FORMAT
    end
    
    subgraph "State Update"
        OBSTOKEN["Tokenizer(observations)"]
        CONCAT["TensorHelper.concatenate_with_padding()"]
        MASK["TensorHelper.create_attention_mask()"]
        POS["TensorHelper.create_position_ids()"]
        
        FORMAT --> OBSTOKEN
        RETOK --> CONCAT
        OBSTOKEN --> CONCAT
        CONCAT --> MASK
        MASK --> POS
    end
    
    NEXT["Next generation step"]
    POS --> NEXT
    
    style BATCH fill:#e6f3ff
    style NEXT fill:#e6f3ff
```

**Sources**: [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation_ts.py:279-548]()

---

## Usage Patterns

### Initialization

Both generation managers initialize shared components in their constructors:

```python
# Common pattern in both LLMGenerationManager and LLMGenerationTreeSearchManager
self.tokenizer = tokenizer
self.actor_rollout_wg = actor_rollout_wg
self.config = config

self.tensor_fn = TensorHelper(TensorConfig(
    pad_token_id=tokenizer.pad_token_id,
    max_prompt_length=config.max_prompt_length,
    max_obs_length=config.max_obs_length,
    max_start_length=config.max_start_length
))
```

**Sources**: [search_r1/llm_agent/generation.py:27-45](), [search_r1/llm_agent/generation_ts.py:37-57]()

### Common Method Signatures

The following methods have identical signatures in both managers:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `_batch_tokenize()` | `(responses: List[str]) -> torch.Tensor` | Tokenize response strings |
| `_postprocess_responses()` | `(responses: torch.Tensor) -> Tuple[torch.Tensor, List[str]]` | Clean and re-tokenize |
| `_process_next_obs()` | `(next_obs: List[str]) -> torch.Tensor` | Tokenize observations |
| `postprocess_predictions()` | `(predictions: List[str]) -> Tuple[List, List]` | Parse actions |
| `execute_predictions()` | `(predictions, pad_token, active_mask, do_search) -> Tuple` | Execute in environment |
| `batch_search()` | `(queries: List[str]) -> List[str]` | Retrieve documents |
| `_generate_with_gpu_padding()` | `(active_batch: DataProto) -> DataProto` | Handle multi-GPU |

**Sources**: [search_r1/llm_agent/generation.py:47-223](), [search_r1/llm_agent/generation_ts.py:61-271]()

---

## Summary

The LLM agent components provide a unified foundation for both chain-based and tree-based generation:

- **TensorHelper** abstracts tensor manipulation for padding, masking, and concatenation
- **Action parsing** implements the ReAct framework with `<search>` and `<answer>` tags
- **Search integration** provides batched retrieval with automatic formatting
- **Multi-GPU support** ensures correct distributed generation without manual batch alignment

These components are stateless and reusable, allowing both generation managers to share implementation while maintaining different exploration strategies. The tree-based manager adds tree structure on top of these primitives, while the chain-based manager uses them directly for independent trajectory rollouts.

**Sources**: [search_r1/llm_agent/generation.py:1-664](), [search_r1/llm_agent/generation_ts.py:1-1024](), [search_r1/llm_agent/tensor_helper.py:1-121]()

---

# Page: Data Processing

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data_process/data_process_multihop.sh](scripts/data_process/data_process_multihop.sh)
- [scripts/data_process/data_process_singlehop.sh](scripts/data_process/data_process_singlehop.sh)
- [scripts/data_process/qa_search_test_merge.py](scripts/data_process/qa_search_test_merge.py)
- [scripts/data_process/qa_search_train_merge.py](scripts/data_process/qa_search_train_merge.py)

</details>



## Purpose and Scope

This document describes how raw question-answering (QA) datasets are transformed into the training format required by Tree-GRPO. The processing pipeline converts datasets from standard QA format into ReAct-style prompts with structured tags that enable the LLM agent to perform multi-step reasoning with external retrieval.

For information about downloading the wiki corpus and E5 index, see [Dataset Download](#4.1). For details on processing individual dataset types, see [QA Dataset Processing](#4.2).

## Overview

The data processing system transforms multiple QA datasets into a unified parquet format with ReAct-style prompts. The pipeline handles both single-hop datasets (where answers can be found in a single retrieval step) and multi-hop datasets (requiring multiple reasoning and retrieval steps). The processing preserves ground truth answers for reward calculation during reinforcement learning training.

```mermaid
graph TB
    subgraph "Input Sources"
        FlashRAG["FlashRAG_Dataset<br/>/mnt/workspace/common/datas/FlashRAG_Dataset"]
        SingleHop["Single-hop Datasets<br/>nq, triviaqa, popqa"]
        MultiHop["Multi-hop Datasets<br/>hotpotqa, 2wikimultihopqa<br/>musique, bamboogle"]
    end
    
    subgraph "Processing Scripts"
        TrainScript["qa_search_train_merge.py"]
        TestScript["qa_search_test_merge.py"]
        SingleShell["data_process_singlehop.sh"]
        MultiShell["data_process_multihop.sh"]
    end
    
    subgraph "Core Functions"
        MakePrefix["make_prefix()<br/>Creates ReAct template"]
        MakeMapFn["make_map_fn()<br/>Transforms dataset examples"]
    end
    
    subgraph "Output Files"
        TrainParquet["train.parquet<br/>Training dataset"]
        TestParquet["test.parquet<br/>Test dataset"]
    end
    
    FlashRAG --> SingleHop
    FlashRAG --> MultiHop
    
    SingleHop --> SingleShell
    MultiHop --> MultiShell
    
    SingleShell --> TrainScript
    SingleShell --> TestScript
    MultiShell --> TrainScript
    MultiShell --> TestScript
    
    TrainScript --> MakePrefix
    TrainScript --> MakeMapFn
    TestScript --> MakePrefix
    TestScript --> MakeMapFn
    
    MakePrefix --> TrainParquet
    MakePrefix --> TestParquet
    MakeMapFn --> TrainParquet
    MakeMapFn --> TestParquet
```

**Sources:** [scripts/data_process/data_process_singlehop.sh:1-11](), [scripts/data_process/data_process_multihop.sh:1-11](), [scripts/data_process/qa_search_train_merge.py:1-106](), [scripts/data_process/qa_search_test_merge.py:1-116]()

## Dataset Categories

The processing pipeline supports two categories of QA datasets, distinguished by their reasoning complexity:

| Category | Datasets | Processing Script | Description |
|----------|----------|-------------------|-------------|
| **Single-hop** | Natural Questions (nq)<br/>TriviaQA (triviaqa)<br/>PopQA (popqa) | `data_process_singlehop.sh` | Questions answerable with a single retrieval and reasoning step |
| **Multi-hop** | HotpotQA (hotpotqa)<br/>2WikiMultihopQA (2wikimultihopqa)<br/>MuSiQue (musique)<br/>Bamboogle (bamboogle) | `data_process_multihop.sh` | Questions requiring multiple retrieval and reasoning steps |

**Sources:** [scripts/data_process/data_process_singlehop.sh:5-10](), [scripts/data_process/data_process_multihop.sh:5-10]()

## ReAct Prompt Template

The core transformation applied by the processing pipeline is the conversion of raw questions into ReAct-style prompts. The `make_prefix` function generates a structured prompt that instructs the LLM agent on how to use specific XML-style tags for reasoning and information retrieval.

### Template Structure

```mermaid
graph LR
    Question["Raw Question"] --> MakePrefix["make_prefix()"]
    
    subgraph "Template Components"
        Instruction["Instruction:<br/>Answer the given question"]
        Think["Reasoning Tag:<br/>&lt;think&gt; ... &lt;/think&gt;"]
        Search["Search Tag:<br/>&lt;search&gt; query &lt;/search&gt;"]
        Info["Information Tag:<br/>&lt;information&gt; ... &lt;/information&gt;"]
        Answer["Answer Tag:<br/>&lt;answer&gt; ... &lt;/answer&gt;"]
    end
    
    MakePrefix --> Instruction
    MakePrefix --> Think
    MakePrefix --> Search
    MakePrefix --> Info
    MakePrefix --> Answer
    
    Instruction --> FormattedPrompt["Formatted Prompt"]
    Think --> FormattedPrompt
    Search --> FormattedPrompt
    Info --> FormattedPrompt
    Answer --> FormattedPrompt
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:26-39](), [scripts/data_process/qa_search_test_merge.py:26-39]()

### Template Content

The template generated by `make_prefix` with `template_type='base'` includes:

1. **Task instruction**: "Answer the given question."
2. **Reasoning requirement**: Agent must use `` tags for reasoning after receiving new information
3. **Search capability**: Agent can call search engine using `<search>` query `</search>` tags
4. **Information delivery**: Search results are returned between `<information>` and `</information>` tags
5. **Answer format**: Final answer must be wrapped in `<answer>` and `</answer>` tags with minimal explanation

**Example prompt format:**
```
Answer the given question. You must conduct reasoning inside  first every time you get new information. After reasoning, if you find you lack some knowledge, you can call a search engine by <search> query </search> and it will return the top searched results between <information> and </information>. You can search as many times as your want. If you find no further external knowledge needed, you can directly provide the answer inside <answer> and </answer>, without detailed illustrations. For example, <answer> Beijing </answer>. Question: What is the capital of China?
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:30-36](), [scripts/data_process/qa_search_test_merge.py:32-36]()

## Data Transformation Pipeline

The transformation process converts raw dataset examples into a structured format suitable for reinforcement learning training. Both `qa_search_train_merge.py` and `qa_search_test_merge.py` follow the same transformation logic.

```mermaid
flowchart TD
    LoadDataset["Load Dataset<br/>datasets.load_dataset()"]
    
    SelectSplit["Select Split<br/>train/test/dev"]
    
    ProcessFn["process_fn()<br/>Transform each example"]
    
    subgraph "Transformation Steps"
        NormalizeQ["Normalize Question<br/>Strip whitespace<br/>Add '?' if missing"]
        CreatePrompt["Create Prompt<br/>make_prefix()"]
        ExtractGT["Extract Ground Truth<br/>golden_answers"]
        BuildData["Build Data Structure"]
    end
    
    MapDataset["Map Dataset<br/>dataset.map()"]
    
    ConcatDatasets["Concatenate Datasets<br/>datasets.concatenate_datasets()"]
    
    SaveParquet["Save to Parquet<br/>to_parquet()"]
    
    LoadDataset --> SelectSplit
    SelectSplit --> MapDataset
    MapDataset --> ProcessFn
    ProcessFn --> NormalizeQ
    NormalizeQ --> CreatePrompt
    CreatePrompt --> ExtractGT
    ExtractGT --> BuildData
    BuildData --> ConcatDatasets
    ConcatDatasets --> SaveParquet
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:57-105](), [scripts/data_process/qa_search_test_merge.py:57-115]()

### Processing Function Implementation

The `make_map_fn` function creates a closure that captures the dataset split name and returns a processing function applied to each dataset example:

**Key transformation steps** ([scripts/data_process/qa_search_train_merge.py:64-89]()):

1. **Question normalization** (lines 65-67): Strip whitespace and ensure question ends with '?'
2. **Prompt generation** (line 68): Apply `make_prefix` to create ReAct-style prompt
3. **Solution extraction** (lines 69-71): Extract `golden_answers` as ground truth
4. **Data structure creation** (lines 73-88): Build dictionary with standardized fields

**Sources:** [scripts/data_process/qa_search_train_merge.py:62-91](), [scripts/data_process/qa_search_test_merge.py:72-101]()

## Output Data Format

The processed parquet files contain datasets with a standardized schema designed for the veRL reinforcement learning framework. Each example in the output parquet file is a dictionary with the following structure:

### Schema Definition

| Field | Type | Description |
|-------|------|-------------|
| `data_source` | string | Source dataset name (e.g., "nq", "hotpotqa") |
| `prompt` | list[dict] | Chat-formatted prompt with role and content |
| `ability` | string | Task category, set to "fact-reasoning" |
| `reward_model` | dict | Reward configuration with style and ground truth |
| `extra_info` | dict | Metadata including split and index |

### Detailed Field Structures

**`prompt` field structure** ([scripts/data_process/qa_search_train_merge.py:75-78]()):
```python
[{
    "role": "user",
    "content": "<ReAct-formatted question with instructions>"
}]
```

**`reward_model` field structure** ([scripts/data_process/qa_search_train_merge.py:80-83]()):
```python
{
    "style": "rule",  # Indicates rule-based reward function
    "ground_truth": {
        "target": ["answer1", "answer2", ...]  # List of acceptable answers
    }
}
```

**`extra_info` field structure** ([scripts/data_process/qa_search_train_merge.py:84-87]()):
```python
{
    "split": "train",  # or "test", "dev"
    "index": 42        # Example index in original dataset
}
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

## Processing Workflow Execution

The shell scripts orchestrate the processing of multiple datasets through the Python scripts. Each script processes datasets for its category (single-hop or multi-hop) for both training and testing splits.

### Single-hop Processing Workflow

```mermaid
sequenceDiagram
    participant Shell as data_process_singlehop.sh
    participant TrainPy as qa_search_train_merge.py
    participant TestPy as qa_search_test_merge.py
    participant FlashRAG as FlashRAG_Dataset
    participant Output as Parquet Files
    
    Shell->>TrainPy: Execute with DATA=nq
    TrainPy->>FlashRAG: Load nq dataset
    FlashRAG-->>TrainPy: Return train split
    TrainPy->>TrainPy: Transform examples
    TrainPy->>Output: Write train.parquet
    
    Shell->>TestPy: Execute with DATA=nq,triviaqa,popqa
    TestPy->>FlashRAG: Load nq dataset
    FlashRAG-->>TestPy: Return test/dev split
    TestPy->>FlashRAG: Load triviaqa dataset
    FlashRAG-->>TestPy: Return test/dev split
    TestPy->>FlashRAG: Load popqa dataset
    FlashRAG-->>TestPy: Return test/dev split
    TestPy->>TestPy: Concatenate datasets
    TestPy->>Output: Write test.parquet
```

**Sources:** [scripts/data_process/data_process_singlehop.sh:4-10]()

### Multi-hop Processing Workflow

The multi-hop processing follows the same pattern but with different dataset selections:

- **Training data**: HotpotQA only ([scripts/data_process/data_process_multihop.sh:5-6]())
- **Test data**: HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle ([scripts/data_process/data_process_multihop.sh:9-10]())

**Sources:** [scripts/data_process/data_process_multihop.sh:4-10]()

## Dataset Split Selection

The processing scripts intelligently select the appropriate split from each source dataset based on availability:

```mermaid
graph TD
    LoadDS["Load Dataset"]
    
    CheckTest{"'test' split<br/>exists?"}
    CheckDev{"'dev' split<br/>exists?"}
    
    UseTest["Use test split"]
    UseDev["Use dev split"]
    UseTrain["Use train split"]
    
    LoadDS --> CheckTest
    CheckTest -->|Yes| UseTest
    CheckTest -->|No| CheckDev
    CheckDev -->|Yes| UseDev
    CheckDev -->|No| UseTrain
```

This fallback mechanism ensures compatibility with datasets that use different split naming conventions ([scripts/data_process/qa_search_test_merge.py:61-69]()).

**Sources:** [scripts/data_process/qa_search_test_merge.py:61-69]()

## File Output and Storage

The processing scripts write parquet files to local directories and optionally copy them to HDFS for distributed storage:

**Local output** ([scripts/data_process/qa_search_train_merge.py:96-100]()):
- Training data: `{local_dir}/train.parquet`
- Test data: `{local_dir}/test.parquet`

**Optional HDFS copy** ([scripts/data_process/qa_search_train_merge.py:102-105]()):
- If `--hdfs_dir` is provided, creates directory and copies local files to HDFS using `verl.utils.hdfs_io` utilities

**Sources:** [scripts/data_process/qa_search_train_merge.py:96-105](), [scripts/data_process/qa_search_test_merge.py:106-115]()

## Configuration and Usage

### Command-line Arguments

Both processing scripts accept the following arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--local_dir` | `./data/nq_search` | Local directory for output parquet files |
| `--hdfs_dir` | `None` | Optional HDFS directory for distributed storage |
| `--template_type` | `base` | ReAct template type (currently only 'base' supported) |
| `--data_sources` | `nq` | Comma-separated list of dataset names |

**Sources:** [scripts/data_process/qa_search_train_merge.py:43-48](), [scripts/data_process/qa_search_test_merge.py:43-48]()

### Example Invocation

**Single-hop training data:**
```bash
python scripts/data_process/qa_search_train_merge.py \
    --local_dir /path/to/data \
    --data_sources nq
```

**Multi-hop test data:**
```bash
python scripts/data_process/qa_search_test_merge.py \
    --local_dir /path/to/data \
    --data_sources hotpotqa,2wikimultihopqa,musique,bamboogle
```

**Sources:** [scripts/data_process/data_process_singlehop.sh:1-11](), [scripts/data_process/data_process_multihop.sh:1-11]()

## Integration with Training Pipeline

The processed parquet files serve as input to the Tree-GRPO and baseline GRPO training workflows. The standardized format enables:

1. **Prompt delivery**: The `prompt` field provides the ReAct-formatted question to the LLM agent
2. **Reward calculation**: The `reward_model.ground_truth` field enables automatic answer verification
3. **Dataset tracking**: The `data_source` and `extra_info` fields support analysis and debugging
4. **Batch processing**: Parquet format enables efficient data loading in the veRL framework

For details on how this data is consumed during training, see [Training Workflows](#6).

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

---

# Page: Dataset Download

# Dataset Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/download.py](scripts/download.py)
- [scripts/download.sh](scripts/download.sh)

</details>



## Purpose and Scope

This document describes the process of downloading the Wikipedia corpus and E5 embedding index from Hugging Face, which form the foundation for the local retrieval system. These downloaded files provide the knowledge base that enables the LLM agent to perform information retrieval during reinforcement learning training.

For information about how these downloaded files are used by the retrieval system, see [Local Retrieval Server](#5.1). For processing QA datasets that use this corpus for training, see [QA Dataset Processing](#4.2).

---

## Overview

The dataset download system retrieves two critical components from Hugging Face repositories:

| Component | Repository | Purpose | Output File(s) |
|-----------|-----------|---------|----------------|
| **E5 Embedding Index** | `PeterJinGo/wiki-18-e5-index` | Pre-computed FAISS vector index for semantic search | `e5_Flat.index` |
| **Wikipedia Corpus** | `PeterJinGo/wiki-18-corpus` | Full text content of Wikipedia articles | `wiki-18.jsonl.gz` |

The E5 index is a dense vector representation of Wikipedia passages using the E5 embedding model, stored in FAISS flat index format. The corpus contains the raw text that corresponds to these embeddings, enabling the retrieval server to return actual document content after vector similarity search.

*Sources: [scripts/download.py:10-25]()*

---

## Download Architecture

The download system consists of two scripts that work together:

```mermaid
graph TB
    subgraph "Hugging Face Hub"
        REPO1["PeterJinGo/wiki-18-e5-index"]
        REPO2["PeterJinGo/wiki-18-corpus"]
    end
    
    subgraph "download.py Script"
        HF_DOWNLOAD["hf_hub_download()"]
        ARG_PARSER["argparse: --repo_id, --save_path"]
    end
    
    subgraph "download.sh Script"
        PYTHON_CALL["python download.py"]
        CAT_CMD["cat part_* > e5_Flat.index"]
    end
    
    subgraph "Local Filesystem"
        PART_AA["part_aa"]
        PART_AB["part_ab"]
        CORPUS_GZ["wiki-18.jsonl.gz"]
        INDEX["e5_Flat.index"]
    end
    
    REPO1 --> HF_DOWNLOAD
    REPO2 --> HF_DOWNLOAD
    ARG_PARSER --> HF_DOWNLOAD
    
    HF_DOWNLOAD --> PART_AA
    HF_DOWNLOAD --> PART_AB
    HF_DOWNLOAD --> CORPUS_GZ
    
    PYTHON_CALL --> HF_DOWNLOAD
    CAT_CMD --> PART_AA
    CAT_CMD --> PART_AB
    CAT_CMD --> INDEX
```
**Figure 1: Download Process Flow**

*Sources: [scripts/download.py:1-26](), [scripts/download.sh:1-7]()*

---

## Download Script Implementation

### Python Download Script

The `download.py` script uses the Hugging Face Hub library to fetch files:

```mermaid
graph LR
    subgraph "Command Line Arguments"
        ARG_REPO["--repo_id<br/>(default: PeterJinGo/wiki-18-e5-index)"]
        ARG_SAVE["--save_path<br/>(required)"]
    end
    
    subgraph "Download Loop 1"
        LOOP1["for file in [part_aa, part_ab]"]
        DOWNLOAD1["hf_hub_download()<br/>repo_type=dataset"]
    end
    
    subgraph "Download Step 2"
        DOWNLOAD2["hf_hub_download()<br/>wiki-18.jsonl.gz"]
    end
    
    ARG_SAVE --> DOWNLOAD1
    ARG_SAVE --> DOWNLOAD2
    
    LOOP1 --> DOWNLOAD1
    DOWNLOAD2
```
**Figure 2: Script Logic Flow**

The script performs the following operations:

1. **Parse Arguments**: Accepts `--repo_id` (default: `PeterJinGo/wiki-18-e5-index`) and `--save_path` (required) parameters
2. **Download Index Parts**: Iterates through `["part_aa", "part_ab"]` and downloads each from the E5 index repository
3. **Download Corpus**: Fetches `wiki-18.jsonl.gz` from the corpus repository

Note that the `--repo_id` argument defined at [scripts/download.py:5]() is not actually used in the implementation; the script hard-codes the repository IDs at lines 10 and 19.

*Sources: [scripts/download.py:1-26]()*

### Shell Wrapper Script

The `download.sh` wrapper script orchestrates the download and post-processing:

| Line | Operation | Purpose |
|------|-----------|---------|
| 2 | `save_path=/home/peterjin/debug_cache` | Define output directory |
| 4 | `python download.py --savepath $savepath` | Execute Python download script |
| 6 | `cat $save_path/part_* > e5_Flat.index` | Concatenate index parts into final FAISS file |

The concatenation step is necessary because the FAISS index file is split into multiple parts in the repository (likely due to file size limitations on Hugging Face). The `cat` command merges `part_aa` and `part_ab` into a single `e5_Flat.index` file.

**Note**: There is a typo at [scripts/download.sh:4]() where `--savepath` should be `--save_path` to match the Python script's argument parser.

*Sources: [scripts/download.sh:1-7]()*

---

## Downloaded File Structure

After successful download and processing, the following files are available:

```mermaid
graph TB
    subgraph "Download Output Directory"
        FILES["Output Files"]
    end
    
    subgraph "Index Components"
        PART_AA["part_aa<br/>(intermediate)"]
        PART_AB["part_ab<br/>(intermediate)"]
        INDEX["e5_Flat.index<br/>(final FAISS index)"]
    end
    
    subgraph "Corpus Component"
        CORPUS["wiki-18.jsonl.gz<br/>(compressed text corpus)"]
    end
    
    subgraph "Consumed By"
        RETRIEVAL["Local Retrieval Server<br/>retriever/retriever.py"]
        FAISS_LOAD["faiss.read_index()"]
        CORPUS_LOAD["gzip + jsonl parsing"]
    end
    
    FILES --> PART_AA
    FILES --> PART_AB
    FILES --> CORPUS
    
    PART_AA --> INDEX
    PART_AB --> INDEX
    
    INDEX --> FAISS_LOAD
    CORPUS --> CORPUS_LOAD
    
    FAISS_LOAD --> RETRIEVAL
    CORPUS_LOAD --> RETRIEVAL
```
**Figure 3: File Structure and Consumption**

### File Specifications

**e5_Flat.index**
- Format: FAISS flat index (uncompressed vector storage)
- Purpose: Stores dense embeddings for Wikipedia passages
- Size: Large (split into parts for download)
- Usage: Loaded by FAISS for nearest neighbor search

**wiki-18.jsonl.gz**
- Format: Gzipped JSONL (JSON Lines)
- Purpose: Contains the actual text content of Wikipedia articles
- Structure: One JSON object per line, each representing a document
- Usage: Loaded to retrieve passage text after vector search identifies relevant documents

*Sources: [scripts/download.py:6-25](), [scripts/download.sh:6]()*

---

## Integration with Retrieval System

The downloaded files serve as the data foundation for the local retrieval server:

```mermaid
sequenceDiagram
    participant DL as download.sh
    participant FS as Filesystem
    participant RET as retriever.py
    participant FAISS as FAISS Engine
    participant CORPUS as Corpus Data
    
    DL->>FS: Download part_aa, part_ab
    DL->>FS: Concatenate to e5_Flat.index
    DL->>FS: Download wiki-18.jsonl.gz
    
    Note over RET: Server initialization
    RET->>FS: Read e5_Flat.index
    FS-->>FAISS: Load index
    RET->>FS: Read wiki-18.jsonl.gz
    FS-->>CORPUS: Parse corpus
    
    Note over RET: Ready to serve requests
    RET->>FAISS: Query with embedding vector
    FAISS-->>RET: Return document IDs
    RET->>CORPUS: Lookup document text
    CORPUS-->>RET: Return passage content
```
**Figure 4: File Lifecycle from Download to Retrieval**

The local retrieval server (documented in [Local Retrieval Server](#5.1)) loads these files at startup:
- The FAISS index enables efficient similarity search over embeddings
- The corpus provides the actual text content to return to the LLM agent
- Together, they form a complete semantic search system

*Sources: [scripts/download.py:10-25]()*

---

## Usage Instructions

To download the required datasets:

1. **Set the output directory** in `download.sh` by modifying the `save_path` variable
2. **Run the shell script**:
   ```bash
   cd scripts
   bash download.sh
   ```

Alternatively, run the Python script directly:
```bash
python scripts/download.py --save_path /path/to/output
```

The download process will:
- Fetch approximately 2-3 files totaling several gigabytes
- Automatically merge index parts into a single FAISS file
- Store all files in the specified directory

These files must be downloaded before starting the local retrieval server or processing QA datasets.

*Sources: [scripts/download.sh:1-7](), [scripts/download.py:1-26]()*

---

# Page: QA Dataset Processing

# QA Dataset Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data_process/data_process_multihop.sh](scripts/data_process/data_process_multihop.sh)
- [scripts/data_process/data_process_singlehop.sh](scripts/data_process/data_process_singlehop.sh)
- [scripts/data_process/qa_search_test_merge.py](scripts/data_process/qa_search_test_merge.py)
- [scripts/data_process/qa_search_train_merge.py](scripts/data_process/qa_search_train_merge.py)

</details>



## Purpose and Scope

This document describes the QA dataset processing pipeline that transforms raw question-answering datasets into training-ready parquet files with ReAct-style prompts and reward model specifications. The processing system handles both single-hop and multi-hop QA datasets, converting them into a unified format suitable for Tree-GRPO and baseline GRPO training.

For specific details on multi-hop dataset processing (HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle), see [Multi-hop QA Processing](#4.2.1). For single-hop dataset processing (Natural Questions, TriviaQA, PopQA), see [Single-hop QA Processing](#4.2.2). For information about downloading the underlying wiki corpus and E5 index, see [Dataset Download](#4.1).

## System Overview

The QA dataset processing system consists of two primary shell scripts that orchestrate the transformation of raw datasets from the FlashRAG_Dataset collection into structured parquet files. Each script invokes Python processing modules that handle training and test data separately.

```mermaid
graph TB
    subgraph "Input Sources"
        FLASH["FlashRAG_Dataset<br/>(Hugging Face)"]
    end
    
    subgraph "Processing Scripts"
        SINGLE_SH["data_process_singlehop.sh"]
        MULTI_SH["data_process_multihop.sh"]
    end
    
    subgraph "Python Processors"
        TRAIN_PY["qa_search_train_merge.py"]
        TEST_PY["qa_search_test_merge.py"]
    end
    
    subgraph "Output Files"
        TRAIN_PARQUET["train.parquet"]
        TEST_PARQUET["test.parquet"]
    end
    
    FLASH --> SINGLE_SH
    FLASH --> MULTI_SH
    
    SINGLE_SH --> TRAIN_PY
    SINGLE_SH --> TEST_PY
    MULTI_SH --> TRAIN_PY
    MULTI_SH --> TEST_PY
    
    TRAIN_PY --> TRAIN_PARQUET
    TEST_PY --> TEST_PARQUET
```

**Sources:** [scripts/data_process/data_process_singlehop.sh](), [scripts/data_process/data_process_multihop.sh](), [scripts/data_process/qa_search_train_merge.py](), [scripts/data_process/qa_search_test_merge.py]()

## Supported Datasets

The processing system handles two categories of QA datasets with different reasoning complexity:

| Category | Datasets | Training Script | Test Script |
|----------|----------|----------------|-------------|
| Single-hop | NQ (training), NQ, TriviaQA, PopQA (testing) | [data_process_singlehop.sh:5-6]() | [data_process_singlehop.sh:9-10]() |
| Multi-hop | HotpotQA (training), HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle (testing) | [data_process_multihop.sh:5-6]() | [data_process_multihop.sh:9-10]() |

**Note:** Training typically uses a single primary dataset (NQ or HotpotQA), while testing evaluates across multiple datasets to measure generalization.

**Sources:** [scripts/data_process/data_process_singlehop.sh:5-10](), [scripts/data_process/data_process_multihop.sh:5-10]()

## Processing Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Configuration"
        WORK_DIR["WORK_DIR<br/>directory-to-code/TreeGRPO"]
        LOCAL_DIR["LOCAL_DIR<br/>directory-to-data"]
        DATA_SOURCES["DATA variable<br/>comma-separated list"]
    end
    
    subgraph "Dataset Loading"
        LOAD["datasets.load_dataset()<br/>FlashRAG_Dataset"]
        SPLIT_SELECT["Split Selection<br/>test/dev/train"]
    end
    
    subgraph "Transformation"
        QUESTION_NORM["Question Normalization<br/>strip() + ensure '?'"]
        MAKE_PREFIX["make_prefix()<br/>ReAct template generation"]
        STRUCTURE["Data Structuring<br/>prompt + reward_model + extra_info"]
    end
    
    subgraph "Aggregation"
        MAP["dataset.map()<br/>with_indices=True"]
        CONCAT["datasets.concatenate_datasets()"]
        SAVE["to_parquet()"]
    end
    
    WORK_DIR --> MAP
    LOCAL_DIR --> SAVE
    DATA_SOURCES --> LOAD
    
    LOAD --> SPLIT_SELECT
    SPLIT_SELECT --> QUESTION_NORM
    QUESTION_NORM --> MAKE_PREFIX
    MAKE_PREFIX --> STRUCTURE
    STRUCTURE --> MAP
    MAP --> CONCAT
    CONCAT --> SAVE
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:42-105](), [scripts/data_process/qa_search_test_merge.py:42-116]()

## Prompt Template System

The `make_prefix()` function generates ReAct-style prompts that instruct the LLM agent on how to interact with search tools. The function is identical in both processing scripts and uses a template type system for extensibility.

### Template Structure

```mermaid
graph LR
    QUESTION["Question Input"] --> TEMPLATE["Template Type<br/>'base'"]
    TEMPLATE --> INSTRUCTION["System Instructions<br/>think/search/answer tags"]
    INSTRUCTION --> FORMATTED["Formatted Prompt"]
```

The `base` template type ([qa_search_train_merge.py:30-36](), [qa_search_test_merge.py:30-36]()) produces prompts with the following components:

| Component | Tag Syntax | Purpose |
|-----------|-----------|---------|
| Task instruction | Plain text | "Answer the given question" |
| Reasoning requirement | `` | Mandatory reasoning before actions |
| Search action | `<search>` `</search>` | Trigger retrieval system |
| Information context | `<information>` `</information>` | Wrapper for search results |
| Answer action | `<answer>` `</answer>` | Terminal action with final answer |

### Example Prompt Generation

For a question "What is the capital of France?", the `make_prefix()` function generates:

```
Answer the given question. You must conduct reasoning inside  first every time you get new information. After reasoning, if you find you lack some knowledge, you can call a search engine by <search> query </search> and it will return the top searched results between <information> and </information>. You can search as many times as your want. If you find no further external knowledge needed, you can directly provide the answer inside <answer> and </answer>, without detailed illustrations. For example, <answer> Beijing </answer>. Question: What is the capital of France?
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:26-39](), [scripts/data_process/qa_search_test_merge.py:26-39]()

## Data Transformation Process

Both `qa_search_train_merge.py` and `qa_search_test_merge.py` implement similar transformation logic with slight differences in split handling.

```mermaid
sequenceDiagram
    participant Script as "Processing Script"
    participant Datasets as "HF Datasets Library"
    participant MapFn as "make_map_fn(split)"
    participant ProcessFn as "process_fn(example, idx)"
    
    Script->>Datasets: load_dataset(FlashRAG_Dataset, data_source)
    Datasets-->>Script: dataset object
    Script->>Script: Select split (train/test/dev)
    Script->>MapFn: Create closure with split name
    MapFn-->>Script: process_fn function
    Script->>Datasets: dataset.map(process_fn, with_indices=True)
    
    loop For each example
        Datasets->>ProcessFn: example dict + index
        ProcessFn->>ProcessFn: Normalize question (strip, add '?')
        ProcessFn->>ProcessFn: make_prefix() → ReAct prompt
        ProcessFn->>ProcessFn: Structure data dict
        ProcessFn-->>Datasets: Transformed example
    end
    
    Datasets-->>Script: Mapped dataset
    Script->>Script: concatenate_datasets(all_dataset)
    Script->>Script: to_parquet(output_path)
```

### Normalization Logic

The question normalization step ([qa_search_train_merge.py:65-67](), [qa_search_test_merge.py:75-77]()) ensures consistency:

1. **Whitespace removal:** `example['question'].strip()`
2. **Question mark enforcement:** Appends `?` if missing

**Sources:** [scripts/data_process/qa_search_train_merge.py:62-91](), [scripts/data_process/qa_search_test_merge.py:72-101]()

## Output Data Structure

Each processed example is transformed into a standardized dictionary structure suitable for RL training.

### Schema Definition

```mermaid
classDiagram
    class ProcessedExample {
        +str data_source
        +list~dict~ prompt
        +str ability
        +dict reward_model
        +dict extra_info
    }
    
    class PromptItem {
        +str role
        +str content
    }
    
    class RewardModel {
        +str style
        +dict ground_truth
    }
    
    class GroundTruth {
        +list target
    }
    
    class ExtraInfo {
        +str split
        +int index
    }
    
    ProcessedExample *-- PromptItem : "prompt[0]"
    ProcessedExample *-- RewardModel : reward_model
    ProcessedExample *-- ExtraInfo : extra_info
    RewardModel *-- GroundTruth : ground_truth
```

### Field Descriptions

| Field | Type | Example Value | Purpose |
|-------|------|---------------|---------|
| `data_source` | string | `"nq"`, `"hotpotqa"` | Dataset identifier for tracking |
| `prompt` | list of dicts | `[{"role": "user", "content": "..."}]` | Chat-formatted input with ReAct instructions |
| `ability` | string | `"fact-reasoning"` | Task category label |
| `reward_model.style` | string | `"rule"` | Reward computation method (rule-based) |
| `reward_model.ground_truth.target` | list | `["Paris", "Paris, France"]` | Acceptable answer variants |
| `extra_info.split` | string | `"train"`, `"test"` | Data split identifier |
| `extra_info.index` | integer | `42` | Original dataset index for traceability |

The complete structure is assembled at [qa_search_train_merge.py:73-88]() and [qa_search_test_merge.py:83-98]().

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

## Script Execution Flow

### Training Data Processing

The `qa_search_train_merge.py` script processes training splits:

```mermaid
graph TD
    START["Script Start"] --> PARSE["argparse: local_dir, data_sources"]
    PARSE --> SPLIT["Split data_sources by comma"]
    SPLIT --> LOOP_START{"For each<br/>data_source"}
    
    LOOP_START -->|Yes| LOAD["datasets.load_dataset(<br/>FlashRAG_Dataset, data_source)"]
    LOAD --> SELECT["Select dataset['train']"]
    SELECT --> MAP["Map make_map_fn('train')"]
    MAP --> APPEND["Append to all_dataset list"]
    APPEND --> LOOP_START
    
    LOOP_START -->|No| CONCAT["concatenate_datasets(all_dataset)"]
    CONCAT --> SAVE["to_parquet(local_dir/train.parquet)"]
    SAVE --> CHECK_HDFS{"hdfs_dir<br/>specified?"}
    CHECK_HDFS -->|Yes| COPY["copy to HDFS"]
    CHECK_HDFS -->|No| END["End"]
    COPY --> END
```

**Key difference:** Always uses `dataset['train']` split ([qa_search_train_merge.py:59]()).

**Sources:** [scripts/data_process/qa_search_train_merge.py:42-105]()

### Test Data Processing

The `qa_search_test_merge.py` script handles test/dev splits with fallback logic:

```mermaid
graph TD
    START["Script Start"] --> PARSE["argparse: local_dir, data_sources"]
    PARSE --> SPLIT["Split data_sources by comma"]
    SPLIT --> LOOP_START{"For each<br/>data_source"}
    
    LOOP_START -->|Yes| LOAD["datasets.load_dataset()"]
    LOAD --> CHECK_TEST{"'test' in<br/>dataset?"}
    CHECK_TEST -->|Yes| USE_TEST["Use dataset['test']"]
    CHECK_TEST -->|No| CHECK_DEV{"'dev' in<br/>dataset?"}
    CHECK_DEV -->|Yes| USE_DEV["Use dataset['dev']"]
    CHECK_DEV -->|No| USE_TRAIN["Use dataset['train']"]
    
    USE_TEST --> MAP["Map make_map_fn('test')"]
    USE_DEV --> MAP
    USE_TRAIN --> MAP
    MAP --> APPEND["Append to all_dataset list"]
    APPEND --> LOOP_START
    
    LOOP_START -->|No| CONCAT["concatenate_datasets(all_dataset)"]
    CONCAT --> SAVE["to_parquet(local_dir/test.parquet)"]
    SAVE --> CHECK_HDFS{"hdfs_dir<br/>specified?"}
    CHECK_HDFS -->|Yes| COPY["copy to HDFS"]
    CHECK_HDFS -->|No| END["End"]
    COPY --> END
```

**Key difference:** Implements split selection priority: `test` > `dev` > `train` ([qa_search_test_merge.py:61-69]()).

**Sources:** [scripts/data_process/qa_search_test_merge.py:42-116]()

## Usage Examples

### Processing Single-hop Training Data

```bash
WORK_DIR=directory-to-code/TreeGRPO
LOCAL_DIR=directory-to-data

DATA=nq
python $WORK_DIR/scripts/data_process/qa_search_train_merge.py \
    --local_dir $LOCAL_DIR \
    --data_sources $DATA
```

Output: `$LOCAL_DIR/train.parquet` containing processed NQ training examples.

**Sources:** [scripts/data_process/data_process_singlehop.sh:4-6]()

### Processing Multi-hop Test Data

```bash
WORK_DIR=directory-to-code/TreeGRPO
LOCAL_DIR=directory-to-data

DATA=hotpotqa,2wikimultihopqa,musique,bamboogle
python $WORK_DIR/scripts/data_process/qa_search_test_merge.py \
    --local_dir $LOCAL_DIR \
    --data_sources $DATA
```

Output: `$LOCAL_DIR/test.parquet` containing combined test examples from all four multi-hop datasets.

**Sources:** [scripts/data_process/data_process_multihop.sh:8-10]()

## Command-line Arguments

Both processing scripts accept the following arguments:

| Argument | Default | Description | Reference |
|----------|---------|-------------|-----------|
| `--local_dir` | `./data/nq_search` | Output directory for parquet files | [qa_search_train_merge.py:44]() |
| `--hdfs_dir` | `None` | Optional HDFS path for remote storage | [qa_search_train_merge.py:45]() |
| `--template_type` | `base` | Prompt template identifier | [qa_search_train_merge.py:46]() |
| `--data_sources` | `nq` | Comma-separated dataset names | [qa_search_train_merge.py:47]() |

**Sources:** [scripts/data_process/qa_search_train_merge.py:43-48](), [scripts/data_process/qa_search_test_merge.py:43-48]()

## Integration with Training Pipeline

The processed parquet files are consumed by the RL training workflows:

```mermaid
graph LR
    TRAIN_PARQUET["train.parquet"] --> RL_LOADER["RL Training Data Loader"]
    TEST_PARQUET["test.parquet"] --> EVAL_LOADER["Evaluation Data Loader"]
    
    RL_LOADER --> TREEGRPO["Tree-GRPO Training"]
    RL_LOADER --> GRPO["Baseline GRPO Training"]
    
    EVAL_LOADER --> TREEGRPO
    EVAL_LOADER --> GRPO
    
    TREEGRPO --> METRICS["Performance Metrics"]
    GRPO --> METRICS
```

The structured format with `prompt`, `reward_model`, and `extra_info` fields enables:

- **Prompt field:** Direct input to the LLM generation manager
- **reward_model field:** Rule-based reward computation during RL rollouts
- **extra_info field:** Tracking and debugging during training

For more details on how these files are used in training, see [Tree-GRPO Training](#6.1) and [Baseline GRPO Training](#6.2).

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

---

# Page: Multi-hop QA Processing

# Multi-hop QA Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data_process/data_process_multihop.sh](scripts/data_process/data_process_multihop.sh)
- [scripts/data_process/qa_search_test_merge.py](scripts/data_process/qa_search_test_merge.py)
- [scripts/data_process/qa_search_train_merge.py](scripts/data_process/qa_search_train_merge.py)

</details>



## Purpose and Scope

This document describes the processing pipeline for multi-hop question answering datasets used in Tree-GRPO training. Multi-hop QA tasks require reasoning across multiple pieces of information retrieved from different sources, making them more complex than single-hop queries. The processing scripts transform raw multi-hop QA datasets into ReAct-formatted training data stored as parquet files.

For single-hop QA processing (Natural Questions, TriviaQA, PopQA), see [Single-hop QA Processing](#4.2.2). For the overall data preparation workflow, see [Data Preparation](#2.2).

---

## Supported Datasets

The multi-hop processing pipeline supports four datasets from the FlashRAG benchmark:

| Dataset | Source | Description |
|---------|--------|-------------|
| **HotpotQA** | FlashRAG_Dataset | Multi-hop questions requiring reasoning over Wikipedia paragraphs |
| **2WikiMultihopQA** | FlashRAG_Dataset | Questions requiring bridge reasoning across two Wikipedia entities |
| **MuSiQue** | FlashRAG_Dataset | Multi-hop questions with compositional reasoning |
| **Bamboogle** | FlashRAG_Dataset | Adversarial multi-hop questions designed to be challenging |

All datasets are accessed through the FlashRAG unified interface located at `/mnt/workspace/common/datas/FlashRAG_Dataset`.

**Sources:** [scripts/data_process/data_process_multihop.sh:1-11]()

---

## Processing Workflow

The multi-hop QA processing consists of two main stages executed via `data_process_multihop.sh`:

```mermaid
graph LR
    Raw["FlashRAG_Dataset<br/>Repository"] --> TrainScript["qa_search_train_merge.py"]
    Raw --> TestScript["qa_search_test_merge.py"]
    
    TrainScript --> TrainParquet["train.parquet<br/>(HotpotQA only)"]
    TestScript --> TestParquet["test.parquet<br/>(All 4 datasets)"]
    
    TrainParquet --> Training["Tree-GRPO<br/>Training"]
    TestParquet --> Eval["Model<br/>Evaluation"]
```

**Stage 1: Training Data Processing**
- Processes only **HotpotQA** training split
- Executed via `qa_search_train_merge.py`
- Outputs: `train.parquet`

**Stage 2: Test Data Processing**
- Processes all four datasets: HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle
- Executed via `qa_search_test_merge.py`
- Outputs: `test.parquet`

**Sources:** [scripts/data_process/data_process_multihop.sh:4-10]()

---

## Script Components

### Main Processing Scripts

```mermaid
graph TB
    subgraph "qa_search_train_merge.py"
        TrainMain["Main Entry Point"] --> TrainLoad["datasets.load_dataset()"]
        TrainLoad --> TrainMap["train_dataset.map()"]
        TrainMap --> TrainMakeFn["make_map_fn('train')"]
        TrainMakeFn --> TrainProcess["process_fn()"]
        TrainProcess --> TrainPrefix["make_prefix()"]
        TrainPrefix --> TrainOutput["Output Structure"]
        TrainMap --> TrainConcat["datasets.concatenate_datasets()"]
        TrainConcat --> TrainParquet["to_parquet('train.parquet')"]
    end
    
    subgraph "qa_search_test_merge.py"
        TestMain["Main Entry Point"] --> TestLoad["datasets.load_dataset()"]
        TestLoad --> TestSplit["Select test/dev/train split"]
        TestSplit --> TestMap["test_dataset.map()"]
        TestMap --> TestMakeFn["make_map_fn('test')"]
        TestMakeFn --> TestProcess["process_fn()"]
        TestProcess --> TestPrefix["make_prefix()"]
        TestPrefix --> TestOutput["Output Structure"]
        TestMap --> TestConcat["datasets.concatenate_datasets()"]
        TestConcat --> TestParquet["to_parquet('test.parquet')"]
    end
```

Both scripts follow identical processing logic with different dataset selections.

**Sources:** [scripts/data_process/qa_search_train_merge.py:42-105](), [scripts/data_process/qa_search_test_merge.py:42-116]()

---

## Data Transformation Pipeline

### Input Format

Raw FlashRAG datasets contain question-answer pairs with the following fields:

| Field | Description |
|-------|-------------|
| `question` | The multi-hop question text |
| `golden_answers` | List of acceptable answer strings |
| Additional metadata | Dataset-specific fields (ignored) |

### Prompt Template Generation

The `make_prefix()` function converts raw questions into ReAct-formatted prompts using the `'base'` template type:

```mermaid
flowchart LR
    Question["Raw Question"] --> Normalize["Normalize Text<br/>(strip, add '?')"]
    Normalize --> Template["Apply ReAct Template"]
    Template --> Prompt["Full Prompt with<br/>Instructions"]
    
    Template -.contains.-> ThinkTag["<br/>Reasoning"]
    Template -.contains.-> SearchTag["<search> </search><br/>Queries"]
    Template -.contains.-> InfoTag["<information> </information><br/>Results"]
    Template -.contains.-> AnswerTag["<answer> </answer><br/>Final Answer"]
```

The template instructs the model to:
1. **Reason** inside `<think>` tags after receiving new information
2. **Search** by generating queries inside `<search>` tags
3. **Receive** search results inside `<information>` tags (populated by retrieval server)
4. **Answer** by providing the final answer inside `<answer>` tags

**Sources:** [scripts/data_process/qa_search_train_merge.py:26-39](), [scripts/data_process/qa_search_test_merge.py:26-39]()

---

## Output Data Structure

### Parquet Schema

Each processed example contains the following fields:

```mermaid
graph TB
    Example["Processed Example"] --> DataSource["data_source<br/>(str)"]
    Example --> Prompt["prompt<br/>(list)"]
    Example --> Ability["ability<br/>(str)"]
    Example --> Reward["reward_model<br/>(dict)"]
    Example --> Extra["extra_info<br/>(dict)"]
    
    Prompt --> Role["role: 'user'"]
    Prompt --> Content["content: full ReAct prompt"]
    
    Reward --> Style["style: 'rule'"]
    Reward --> GroundTruth["ground_truth<br/>(dict)"]
    
    GroundTruth --> Target["target: golden_answers"]
    
    Extra --> Split["split: 'train'/'test'"]
    Extra --> Index["index: int"]
```

**Complete Field Specification:**

| Field Path | Type | Description | Example |
|------------|------|-------------|---------|
| `data_source` | str | Dataset identifier | `"hotpotqa"` |
| `prompt` | list[dict] | User message with ReAct instructions | `[{"role": "user", "content": "..."}]` |
| `ability` | str | Task category | `"fact-reasoning"` |
| `reward_model.style` | str | Reward computation method | `"rule"` |
| `reward_model.ground_truth.target` | list[str] | Acceptable answer strings | `["Beijing", "beijing"]` |
| `extra_info.split` | str | Dataset split | `"train"` or `"test"` |
| `extra_info.index` | int | Example index within split | `0, 1, 2, ...` |

**Sources:** [scripts/data_process/qa_search_train_merge.py:64-89](), [scripts/data_process/qa_search_test_merge.py:74-99]()

---

## Processing Implementation Details

### Question Normalization

Both scripts normalize questions before template application:

1. **Strip whitespace:** `example['question'].strip()`
2. **Ensure question mark:** Add `'?'` if not present at end

This ensures consistent formatting for the language model.

**Sources:** [scripts/data_process/qa_search_train_merge.py:65-67](), [scripts/data_process/qa_search_test_merge.py:75-77]()

### Dataset Split Selection (Test Processing)

The test processing script (`qa_search_test_merge.py`) implements fallback logic for split selection:

```mermaid
graph TD
    LoadDataset["Load Dataset from FlashRAG"] --> CheckTest{"'test' split<br/>exists?"}
    CheckTest -->|Yes| UseTest["Use 'test' split"]
    CheckTest -->|No| CheckDev{"'dev' split<br/>exists?"}
    CheckDev -->|Yes| UseDev["Use 'dev' split"]
    CheckDev -->|No| UseTrain["Use 'train' split"]
    
    UseTest --> Process["Process Examples"]
    UseDev --> Process
    UseTrain --> Process
```

This accommodates varying split naming conventions across datasets.

**Sources:** [scripts/data_process/qa_search_test_merge.py:61-69]()

---

## Execution via Shell Script

### data_process_multihop.sh

The orchestration script defines environment variables and executes both processing stages:

```bash
WORK_DIR=directory-to-code/TreeGRPO
LOCAL_DIR=directory-to-data

# Stage 1: Training data (HotpotQA only)
DATA=hotpotqa
python $WORK_DIR/scripts/data_process/qa_search_train_merge.py \
    --local_dir $LOCAL_DIR \
    --data_sources $DATA

# Stage 2: Test data (All multi-hop datasets)
DATA=hotpotqa,2wikimultihopqa,musique,bamboogle
python $WORK_DIR/scripts/data_process/qa_search_test_merge.py \
    --local_dir $LOCAL_DIR \
    --data_sources $DATA
```

### Command-line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--local_dir` | `./data/nq_search` | Output directory for parquet files |
| `--hdfs_dir` | `None` | Optional HDFS destination for distributed storage |
| `--template_type` | `'base'` | ReAct prompt template variant |
| `--data_sources` | `'nq'` | Comma-separated dataset names |

**Sources:** [scripts/data_process/data_process_multihop.sh:1-11](), [scripts/data_process/qa_search_train_merge.py:43-48]()

---

## Code Entity Reference

### Function Mapping

```mermaid
graph LR
    makePrefix["make_prefix(dp, template_type)"] --> genPrompt["Returns ReAct-formatted prompt string"]
    
    makeMapFn["make_map_fn(split)"] --> processFn["Returns process_fn closure"]
    
    processFn --> normalizeQ["Normalize question text"]
    processFn --> callPrefix["Call make_prefix()"]
    processFn --> buildStruct["Build output dict structure"]
    
    buildStruct --> dataSource["data_source field"]
    buildStruct --> promptField["prompt field"]
    buildStruct --> abilityField["ability field"]
    buildStruct --> rewardField["reward_model field"]
    buildStruct --> extraField["extra_info field"]
```

### Key Code Locations

| Component | Train Script | Test Script |
|-----------|-------------|-------------|
| Prefix generation | [qa_search_train_merge.py:26-39]() | [qa_search_test_merge.py:26-39]() |
| Process function factory | [qa_search_train_merge.py:62-91]() | [qa_search_test_merge.py:72-101]() |
| Dataset loading | [qa_search_train_merge.py:57]() | [qa_search_test_merge.py:57-69]() |
| Mapping application | [qa_search_train_merge.py:93]() | [qa_search_test_merge.py:103]() |
| Concatenation | [qa_search_train_merge.py:99]() | [qa_search_test_merge.py:109]() |
| Parquet export | [qa_search_train_merge.py:100]() | [qa_search_test_merge.py:110]() |

**Sources:** [scripts/data_process/qa_search_train_merge.py:1-106](), [scripts/data_process/qa_search_test_merge.py:1-116]()

---

## Integration with Training Pipeline

The generated parquet files integrate with the Tree-GRPO training system as follows:

```mermaid
graph TB
    TrainParquet["train.parquet<br/>(HotpotQA)"] --> TrainLoader["Training DataLoader"]
    TestParquet["test.parquet<br/>(4 datasets)"] --> EvalLoader["Evaluation DataLoader"]
    
    TrainLoader --> TreeGRPO["Tree-GRPO Algorithm"]
    EvalLoader --> Metrics["Evaluation Metrics"]
    
    TreeGRPO --> TreeSearch["LLMGenerationTreeSearchManager"]
    TreeSearch --> SearchServer["Retrieval Server<br/>(Local E5 or Bing)"]
    
    SearchServer --> InfoTag["Populates <information> tags"]
    InfoTag --> Model["Language Model<br/>generates <think>, <search>, <answer>"]
    
    Model --> RewardCalc["Reward Calculation"]
    RewardCalc --> GroundTruth["Uses ground_truth.target<br/>from parquet"]
    
    Metrics --> GroundTruth
```

The `reward_model.ground_truth.target` field provides the reference answers for computing rewards during Tree-GRPO training (see [Reward Mechanisms](#3.1.3)) and evaluation metrics.

**Sources:** [scripts/data_process/qa_search_train_merge.py:69-82](), [scripts/data_process/qa_search_test_merge.py:79-92]()

---

# Page: Single-hop QA Processing

# Single-hop QA Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/data_process/data_process_singlehop.sh](scripts/data_process/data_process_singlehop.sh)
- [scripts/data_process/qa_search_test_merge.py](scripts/data_process/qa_search_test_merge.py)
- [scripts/data_process/qa_search_train_merge.py](scripts/data_process/qa_search_train_merge.py)

</details>



## Purpose and Scope

This document describes the processing pipeline for single-hop question answering datasets used in Tree-GRPO training. Single-hop QA tasks require retrieving information from a single source to answer a question, in contrast to multi-hop QA which requires reasoning across multiple information sources.

The three datasets processed here are:
- **Natural Questions (NQ)** - Questions from Google search queries with Wikipedia-based answers
- **TriviaQA** - Trivia questions with multiple supporting documents
- **PopQA** - Popular entity-focused questions

For multi-hop QA processing (HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle), see [Multi-hop QA Processing](#4.2.1).

**Sources:** [scripts/data_process/data_process_singlehop.sh:1-11]()

---

## Overview

The single-hop QA processing pipeline transforms raw question-answer pairs from Hugging Face datasets into structured parquet files with ReAct-style prompts. The system wraps each question in a template that instructs the LLM agent to use `<search>`, ` first every time you get new information. \
After reasoning, if you find you lack some knowledge, you can call a search engine by <search> query </search> and it will return the top searched results between <information> and </information>. \
You can search as many times as your want. \
If you find no further external knowledge needed, you can directly provide the answer inside <answer> and </answer>, without detailed illustrations. For example, <answer> Beijing </answer>. Question: {question}\n
```

### Action Tags

| Tag Pair | Purpose | Example |
|----------|---------|---------|
| `` | Internal reasoning after receiving information | `` |
| `<search>...</search>` | Trigger retrieval server query | `<search>What is the capital of France?</search>` |
| `<information>...</information>` | Search engine response (auto-inserted) | `<information>Paris is the capital...</information>` |
| `<answer>...</answer>` | Final answer to question | `<answer>Paris</answer>` |

**Sources:** [scripts/data_process/qa_search_train_merge.py:26-39](), [scripts/data_process/qa_search_test_merge.py:26-39]()

### Template Types

The system supports different template types via the `--template_type` argument:

- **`base`**: Works with any base model (default)
- Other types raise `NotImplementedError`

The template is noted to require coordination with reward computation in `reward_score/countdown.py` (see comment at [scripts/data_process/qa_search_train_merge.py:29]()).

**Sources:** [scripts/data_process/qa_search_train_merge.py:30-38]()

---

## Output Data Schema

### Parquet File Structure

Both training and test processors produce parquet files with the following schema:

```mermaid
classDiagram
    class ParquetRecord {
        +string data_source
        +list~dict~ prompt
        +string ability
        +dict reward_model
        +dict extra_info
    }
    
    class PromptMessage {
        +string role
        +string content
    }
    
    class RewardModel {
        +string style
        +dict ground_truth
    }
    
    class GroundTruth {
        +list~string~ target
    }
    
    class ExtraInfo {
        +string split
        +int index
    }
    
    ParquetRecord *-- PromptMessage : contains
    ParquetRecord *-- RewardModel : contains
    ParquetRecord *-- ExtraInfo : contains
    RewardModel *-- GroundTruth : contains
```

### Field Descriptions

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `data_source` | string | Dataset identifier | `"nq"`, `"triviaqa"`, `"popqa"` |
| `prompt` | list[dict] | Chat-style message with role and content | `[{"role": "user", "content": "..."}]` |
| `ability` | string | Task category | `"fact-reasoning"` |
| `reward_model.style` | string | Reward computation method | `"rule"` |
| `reward_model.ground_truth.target` | list[string] | Acceptable answers | `["Paris", "paris"]` |
| `extra_info.split` | string | Dataset split | `"train"`, `"test"` |
| `extra_info.index` | int | Example index in original dataset | `0`, `1`, `2`, ... |

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-88](), [scripts/data_process/qa_search_test_merge.py:83-98]()

### Example Record

Here's what a processed example looks like in the parquet file:

```python
{
    "data_source": "nq",
    "prompt": [
        {
            "role": "user",
            "content": "Answer the given question. You must conduct reasoning inside  first every time you get new information. After reasoning, if you find you lack some knowledge, you can call a search engine by <search> query </search> and it will return the top searched results between <information> and </information>. You can search as many times as your want. If you find no further external knowledge needed, you can directly provide the answer inside <answer> and </answer>, without detailed illustrations. For example, <answer> Beijing </answer>. Question: What is the capital of France?\n"
        }
    ],
    "ability": "fact-reasoning",
    "reward_model": {
        "style": "rule",
        "ground_truth": {
            "target": ["Paris", "paris"]
        }
    },
    "extra_info": {
        "split": "train",
        "index": 0
    }
}
```

**Sources:** [scripts/data_process/qa_search_train_merge.py:73-98]()

---

## Command-Line Interface

### Script Arguments

Both processing scripts accept the same command-line arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--local_dir` | string | `./data/nq_search` | Local directory for output parquet files |
| `--hdfs_dir` | string | `None` | Optional HDFS directory for remote storage |
| `--template_type` | string | `base` | Prompt template style |
| `--data_sources` | string | `nq` | Comma-separated dataset identifiers |

**Sources:** [scripts/data_process/qa_search_train_merge.py:43-48](), [scripts/data_process/qa_search_test_merge.py:43-48]()

### Usage Examples

**Training Data Processing:**
```bash
python qa_search_train_merge.py \
    --local_dir /path/to/output \
    --data_sources nq
```

**Test Data Processing:**
```bash
python qa_search_test_merge.py \
    --local_dir /path/to/output \
    --data_sources nq,triviaqa,popqa
```

**With HDFS Upload:**
```bash
python qa_search_train_merge.py \
    --local_dir /path/to/output \
    --hdfs_dir hdfs://path/to/remote \
    --data_sources nq
```

The HDFS functionality (lines 102-105 in both scripts) automatically copies processed files to a distributed filesystem if specified.

**Sources:** [scripts/data_process/data_process_singlehop.sh:4-10](), [scripts/data_process/qa_search_train_merge.py:102-105](), [scripts/data_process/qa_search_test_merge.py:112-115]()

---

## Dataset Concatenation

### Multi-Dataset Merging

For test data, the script processes multiple datasets and concatenates them:

```mermaid
graph TD
    subgraph "Per-Dataset Processing"
        NQ_DATA["NQ Dataset"] --> NQ_MAP["Apply process_fn"]
        TRIVIA_DATA["TriviaQA Dataset"] --> TRIVIA_MAP["Apply process_fn"]
        POP_DATA["PopQA Dataset"] --> POP_MAP["Apply process_fn"]
    end
    
    subgraph "Accumulation"
        NQ_MAP --> LIST["all_dataset list"]
        TRIVIA_MAP --> LIST
        POP_MAP --> LIST
    end
    
    subgraph "Concatenation"
        LIST --> CONCAT["datasets.concatenate_datasets()"]
    end
    
    subgraph "Output"
        CONCAT --> PARQUET["test.parquet"]
    end
```

The concatenation logic iterates through comma-separated data sources:

1. Parse `--data_sources` argument by splitting on commas ([scripts/data_process/qa_search_test_merge.py:51]())
2. Load each dataset from FlashRAG_Dataset ([scripts/data_process/qa_search_test_merge.py:54-69]())
3. Apply `process_fn` mapping with indices ([scripts/data_process/qa_search_test_merge.py:103]())
4. Append to `all_dataset` list ([scripts/data_process/qa_search_test_merge.py:104]())
5. Concatenate all datasets ([scripts/data_process/qa_search_test_merge.py:109]())
6. Write to parquet ([scripts/data_process/qa_search_test_merge.py:110]())

**Sources:** [scripts/data_process/qa_search_test_merge.py:51-110](), [scripts/data_process/qa_search_train_merge.py:52-100]()

---

## Integration with Training Pipeline

### Downstream Consumption

The processed parquet files are consumed by the RL training workflows described in section [6](#6). The data flows as follows:

```mermaid
flowchart LR
    subgraph "This Module Output"
        TRAIN_P["train.parquet<br/>(NQ)"]
        TEST_P["test.parquet<br/>(NQ+TriviaQA+PopQA)"]
    end
    
    subgraph "RL Training"
        LOADER["Data Loader"]
        TREEGRPO["Tree-GRPO Training"]
        GRPO["Baseline GRPO"]
    end
    
    subgraph "Evaluation"
        EVAL["Test Evaluation"]
    end
    
    TRAIN_P --> LOADER
    TEST_P --> LOADER
    
    LOADER --> TREEGRPO
    LOADER --> GRPO
    LOADER --> EVAL
```

The reward model configuration (`"style": "rule"`) indicates rule-based reward computation, which is implemented in the reward scoring modules referenced by the comment at [scripts/data_process/qa_search_train_merge.py:29]().

**Sources:** [scripts/data_process/qa_search_train_merge.py:80-82](), [scripts/data_process/qa_search_test_merge.py:90-92]()

---

## Key Implementation Details

### Function Closures for Dataset Mapping

Both scripts use a closure pattern to create dataset mapping functions:

```python
def make_map_fn(split):
    def process_fn(example, idx):
        # Transformation logic
        return data
    return process_fn

train_dataset = train_dataset.map(function=make_map_fn('train'), with_indices=True)
```

This pattern allows the inner `process_fn` to capture the `split` variable while receiving `example` and `idx` from the Hugging Face datasets `map()` method.

**Sources:** [scripts/data_process/qa_search_train_merge.py:62-93](), [scripts/data_process/qa_search_test_merge.py:72-103]()

### Index Tracking

Each example is assigned a unique identifier through the `extra_info` field, combining:
- **split**: The dataset split name (`"train"`, `"test"`, `"dev"`)
- **index**: The example's position in the original dataset (via `with_indices=True`)

This enables tracking individual examples through the training pipeline for debugging and analysis.

**Sources:** [scripts/data_process/qa_search_train_merge.py:84-87](), [scripts/data_process/qa_search_test_merge.py:94-97]()

### HDFS Integration

The scripts support optional HDFS upload for distributed storage:

```python
if hdfs_dir is not None:
    makedirs(hdfs_dir)
    copy(src=local_dir, dst=hdfs_dir)
```

This uses the `verl.utils.hdfs_io` module for filesystem operations compatible with Hadoop Distributed File System.

**Sources:** [scripts/data_process/qa_search_train_merge.py:102-105](), [scripts/data_process/qa_search_test_merge.py:112-115]()

---

# Page: Retrieval Services

# Retrieval Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [local_retrieval_launch.sh](local_retrieval_launch.sh)
- [search_r1/search/bing_search_server.py](search_r1/search/bing_search_server.py)
- [search_r1/search/bing_search_server_redis.py](search_r1/search/bing_search_server_redis.py)

</details>



## Purpose and Scope

This page documents the information retrieval backends that provide external knowledge to the LLM agent during Tree-GRPO training. The retrieval services enable the agent to execute search actions in response to `<search>` tags and receive contextualized information via `<information>` tags.

Two independent retrieval services are provided:
- **Local Retrieval Server**: Dense retrieval over a Wikipedia corpus using E5 embeddings and FAISS indexing
- **Bing Search Server**: Web search via Brightdata API with sophisticated caching strategies

For information about how these services are initialized and used during training, see [Getting Started](#2). For details on how the generation managers interact with retrieval services, see [Tree Search Manager](#3.1.1) and [LLM Agent Components](#3.3).

---

## System Architecture

The retrieval services operate as independent HTTP servers that are accessed by the RL training processes during trajectory generation. Each service exposes a REST API endpoint that accepts batches of search queries and returns formatted results.

### Service Design Principles

| Principle | Rationale |
|-----------|-----------|
| **Process Isolation** | Retrieval servers run in separate Python environment (3.10.13) to avoid dependency conflicts with RL training environment (3.12.9) |
| **HTTP Communication** | REST API enables language-agnostic communication and horizontal scaling |
| **Batch Processing** | Services accept multiple queries simultaneously to amortize network overhead |
| **Aggressive Caching** | Both local and web search results are cached to minimize latency and API costs |

Sources: System architecture diagrams, [local_retrieval_launch.sh:1-18](), [search_r1/search/bing_search_server.py:1-552]()

---

### Service Communication Flow

```mermaid
sequenceDiagram
    participant LLM as "LLMGenerationTreeSearchManager"
    participant HTTP as "HTTP Client"
    participant API as "FastAPI Server<br/>(Local or Bing)"
    participant Cache as "Cache Layer"
    participant Backend as "Search Backend<br/>(FAISS or Brightdata)"
    
    LLM->>HTTP: "POST /retrieve<br/>{queries: [query1, query2, ...]}"
    HTTP->>API: "SearchRequest"
    API->>Cache: "Check cache for each query"
    
    alt "Cache Hit"
        Cache-->>API: "Cached results"
    else "Cache Miss"
        API->>Backend: "Execute search"
        Backend-->>API: "Raw results"
        API->>Cache: "Store results"
    end
    
    API->>API: "Format results"
    API-->>HTTP: "{result: [result1, result2, ...]}"
    HTTP-->>LLM: "Formatted search results"
```

**Diagram: HTTP-based Communication Between Generation Manager and Retrieval Services**

Both retrieval services implement the same REST API contract, making them interchangeable from the training code's perspective. The generation managers simply make HTTP POST requests to `http://<host>:<port>/retrieve` without needing to know implementation details.

Sources: [search_r1/search/bing_search_server.py:542-545](), [search_r1/search/bing_search_server_redis.py:371-374]()

---

## Common API Interface

Both retrieval services expose identical FastAPI endpoints to ensure compatibility with the training pipeline.

### Request Format

```python
class SearchRequest(BaseModel):
    queries: List[str]
```

The request body contains a list of search query strings. Queries are processed concurrently using thread pools.

**Example Request:**
```json
{
  "queries": [
    "What is the capital of France?",
    "When was the Eiffel Tower built?"
  ]
}
```

### Response Format

```python
{
  "result": List[str]
}
```

The response contains a list of formatted search results, with one entry per query. Each result is a formatted string containing multiple search snippets.

**Example Response:**
```json
{
  "result": [
    "Page 1: Paris is the capital and most populous city of France...\nPage 2: The city is located on the Seine River...",
    "Page 1: The Eiffel Tower was built from 1887 to 1889...\nPage 2: It was designed by engineer Gustave Eiffel..."
  ]
}
```

Sources: [search_r1/search/bing_search_server.py:525-545](), [search_r1/search/bing_search_server_redis.py:297-374]()

---

## Local Retrieval Server

The local retrieval server provides dense retrieval over a pre-built Wikipedia corpus using E5 embeddings and FAISS vector indexing. This service is optimized for single-hop and multi-hop question answering tasks.

### Launch Configuration

The server is launched via shell script with the following configuration parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `index_path` | Path to FAISS index file | `directory-to-index/e5_Flat.index` |
| `corpus_path` | Path to Wikipedia corpus JSONL | `directory-to-wikicorpus/wiki-18.jsonl` |
| `topk` | Number of documents to retrieve per query | `3` |
| `retriever_name` | Embedding model identifier | `e5` |
| `retriever_model` | Path to E5 model checkpoint | `directory-to-model/e5-base-v2` |
| `faiss_gpu` | Enable GPU acceleration for FAISS | Flag (boolean) |

**Launch Command:**
```bash
python search_r1/search/retrieval_server.py \
    --index_path $index_file \
    --corpus_path $corpus_file \
    --topk 3 \
    --retriever_name $retriever_name \
    --retriever_model $retriever_path \
    --faiss_gpu
```

Sources: [local_retrieval_launch.sh:1-18]()

### Architecture Components

```mermaid
graph TB
    REQ["POST /retrieve<br/>SearchRequest"]
    ENCODE["Query Encoding<br/>(E5 Model)"]
    FAISS["FAISS Index<br/>(e5_Flat.index)"]
    CORPUS["Wikipedia Corpus<br/>(wiki-18.jsonl)"]
    FORMAT["Result Formatting"]
    RESP["Response<br/>{result: [...]}"]
    
    REQ --> ENCODE
    ENCODE --> FAISS
    FAISS --> CORPUS
    CORPUS --> FORMAT
    FORMAT --> RESP
    
    FAISS -.."topk=3".-> CORPUS
```

**Diagram: Local Retrieval Server Processing Pipeline**

The local server operates by:
1. Encoding incoming queries using the E5 embedding model
2. Performing approximate nearest neighbor search in the FAISS index
3. Retrieving the top-k most relevant document IDs
4. Fetching full document content from the corpus JSONL file
5. Formatting documents into readable text snippets

### Data Requirements

The local retrieval server requires two pre-built artifacts:

1. **FAISS Index** (`e5_Flat.index`): Contains dense vector embeddings for all Wikipedia passages
2. **Corpus File** (`wiki-18.jsonl`): Contains the full text of Wikipedia articles in JSONL format

These files are downloaded during the data preparation phase. See [Dataset Download](#4.1) for details on obtaining these artifacts.

Sources: [local_retrieval_launch.sh:7-10]()

---

## Bing Search Server

The Bing search server provides web search capabilities via the Brightdata API. Two implementations are provided with different caching strategies: file-based and Redis-based.

### Core Search Engine

Both implementations use the `OnlineSearchEngine` class to handle API communication and result formatting.

#### Configuration Parameters

```python
OnlineSearchEngine(
    api_key: str,              # Brightdata API key
    zone: str = "serp_api1",   # Brightdata zone name
    max_results: int = 10,     # Number of results to return
    result_length: int = 1000, # Max snippet length
    location: str = "cn",      # Country code for localization
    tool_retry_count: int = 3, # Retry attempts on failure
)
```

Sources: [search_r1/search/bing_search_server.py:46-70]()

### Search Execution Flow

```mermaid
flowchart LR
    QUERY["Query String"]
    CLEAN["Clean Query<br/>(remove quotes)"]
    LANG["Language Detection<br/>(langid)"]
    PARAMS["URL Parameters<br/>(mkt, setLang)"]
    API["Brightdata API<br/>(POST request)"]
    PARSE["Parse JSON Response"]
    EXTRACT["Extract Organic Results"]
    FORMAT["Format Results<br/>(Page 1: ..., Page 2: ...)"]
    RETURN["Return String"]
    
    QUERY --> CLEAN
    CLEAN --> LANG
    LANG --> PARAMS
    PARAMS --> API
    API --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> FORMAT
    FORMAT --> RETURN
```

**Diagram: Bing Search Query Processing Pipeline**

Sources: [search_r1/search/bing_search_server.py:353-495]()

### Language Detection and Localization

The search engine automatically detects query language using `langid` and adjusts search parameters accordingly:

```python
lang_code, lang_confidence = langid.classify(query)
if lang_code == 'zh':
    mkt, setLang = "zh-CN", "zh"
else:
    mkt, setLang = "en-US", "en"
```

This ensures that Chinese queries return Chinese results and English queries return English results.

Sources: [search_r1/search/bing_search_server.py:365-369]()

### Retry Mechanism

The `execute_with_retry` method provides fault tolerance by retrying failed searches up to `tool_retry_count` times:

```mermaid
stateDiagram-v2
    [*] --> Attempt
    Attempt --> CheckResult: "execute()"
    CheckResult --> Success: "result exists"
    CheckResult --> Retry: "empty/error"
    Retry --> Attempt: "retry < tool_retry_count"
    Retry --> Failure: "retry >= tool_retry_count"
    Success --> [*]
    Failure --> [*]
```

**Diagram: Search Retry State Machine**

Sources: [search_r1/search/bing_search_server.py:497-513]()

### Batch Processing

The `batch_search` method processes multiple queries concurrently using `ThreadPoolExecutor`:

```python
def batch_search(self, queries: List[str]):
    results = []
    with ThreadPoolExecutor() as executor:
        for result in executor.map(self.execute_with_retry, queries):
            results.append(result)
    return results
```

This parallelization significantly reduces total processing time when handling multiple queries from a training batch.

Sources: [search_r1/search/bing_search_server.py:514-519]()

---

## Cache Implementations

To minimize API costs and improve latency, the Bing search server implements two caching strategies.

### File-Based Caching

The file-based implementation ([bing_search_server.py]()) stores cache in a JSON file with thread-safe and process-safe access controls.

#### Cache Structure

```mermaid
graph TB
    MEM["In-Memory Cache<br/>(dict)"]
    LOCK["Threading Lock<br/>(cache_lock)"]
    QUEUE["Write Queue<br/>(async mode)"]
    WORKER["Background Writer Thread"]
    FLOCK["File Lock<br/>(fcntl)"]
    JSON["JSON Cache File<br/>(.verl_cache/bing_search_cache.json)"]
    
    MEM --- LOCK
    LOCK --> QUEUE
    QUEUE --> WORKER
    WORKER --> FLOCK
    FLOCK --> JSON
    
    MEM -.."sync mode".-> FLOCK
```

**Diagram: File-Based Cache Architecture**

Sources: [search_r1/search/bing_search_server.py:79-96]()

#### Synchronization Mechanisms

The file-based cache uses multiple synchronization layers:

| Layer | Mechanism | Purpose |
|-------|-----------|---------|
| **Thread Safety** | `threading.Lock` | Protects in-memory cache from concurrent access within process |
| **Process Safety** | File locks (`fcntl.flock`) | Prevents race conditions when multiple processes access cache file |
| **Atomicity** | Temporary file + replace | Ensures cache file is never corrupted by partial writes |
| **Freshness Check** | Modification time tracking | Detects when other processes update the cache file |

Sources: [search_r1/search/bing_search_server.py:150-318]()

#### Asynchronous Write Mode

When `async_cache_write=True`, cache updates are queued and written by a background thread:

```python
def _cache_writer_thread(self) -> None:
    while not self._stop_writer.is_set():
        try:
            _ = self._write_queue.get(timeout=1.0)
            self._save_cache_sync()
            self._write_queue.task_done()
        except queue.Empty:
            continue
```

This decouples search execution from disk I/O, improving request throughput.

Sources: [search_r1/search/bing_search_server.py:136-148]()

#### Cache Refresh Strategy

The file-based cache periodically checks if the cache file has been modified by other processes:

```python
def _check_cache_update(self) -> bool:
    now = time.time()
    if now - self._last_cache_check < self._cache_refresh_interval:
        return False
    
    current_mod_time = os.path.getmtime(self._cache_file)
    if current_mod_time > self._cache_mod_time:
        print(f"Cache file update detected, reloading")
        self._load_cache()
        return True
```

This enables cache sharing across distributed training processes without requiring a separate cache server.

Sources: [search_r1/search/bing_search_server.py:240-266]()

---

### Redis-Based Caching

The Redis implementation ([bing_search_server_redis.py]()) uses Redis as a high-performance shared cache with periodic JSON persistence.

#### Architecture Overview

```mermaid
graph TB
    API["OnlineSearchEngine"]
    REDIS["Redis Server<br/>(in-memory)"]
    MGR["RedisCacheManager"]
    SYNC["Periodic Sync Thread"]
    JSON["JSON Persistence File"]
    
    API -->|"get/set"| REDIS
    MGR -->|"manages"| REDIS
    MGR --> SYNC
    SYNC -->|"every sync_interval"| JSON
    JSON -.."on startup".-> REDIS
```

**Diagram: Redis-Based Cache Architecture**

Sources: [search_r1/search/bing_search_server_redis.py:28-129]()

#### RedisCacheManager Class

The `RedisCacheManager` handles persistence of Redis cache to JSON files:

```python
class RedisCacheManager:
    def __init__(
        self,
        redis_client: redis.Redis,
        cache_file: str,
        sync_interval_seconds: float = 3600.0,
    ):
        # Start background sync thread
        self._sync_thread = threading.Thread(
            target=self._periodic_sync,
            daemon=True,
            name="BingSearchCacheWriter"
        )
        self._sync_thread.start()
        atexit.register(self.stop_and_sync)
```

Sources: [search_r1/search/bing_search_server_redis.py:34-51]()

#### Redis Connection with Retry

The Redis implementation includes robust connection handling:

```python
def connect_to_redis_with_retry(host, port, retries=20, delay=3):
    for i in range(retries):
        try:
            redis_client = redis.Redis(host=host, port=port, decode_responses=True)
            redis_client.ping()
            return redis_client
        except redis.exceptions.BusyLoadingError:
            print(f"Redis is loading data. Retrying...")
            time.sleep(delay)
        except redis.exceptions.ConnectionError:
            print(f"Could not connect to Redis. Retrying...")
            time.sleep(delay)
```

This handles cases where Redis is still loading data from disk on startup.

Sources: [search_r1/search/bing_search_server_redis.py:300-320]()

#### Cache Warming

The Redis implementation supports cache warming on startup:

```python
def load_from_json(self):
    with open(self.cache_file, "r") as f:
        cache_data = json.load(f)
    
    pipeline = self.redis_client.pipeline()
    for key, value in cache_data.items():
        pipeline.set(key, value)
    pipeline.execute()
```

This pre-populates Redis with previously cached results, ensuring cache hits from the first query.

Sources: [search_r1/search/bing_search_server_redis.py:93-114]()

#### Periodic Synchronization

The manager runs a background thread that periodically dumps Redis to JSON:

```python
def _periodic_sync(self):
    while not self._stop_event.wait(self.sync_interval):
        print("Performing periodic Redis to JSON sync...")
        self.sync_to_json()
```

This provides durability while maintaining the performance of in-memory caching.

Sources: [search_r1/search/bing_search_server_redis.py:54-58]()

---

### Cache Strategy Comparison

| Feature | File-Based Cache | Redis-Based Cache |
|---------|------------------|-------------------|
| **Performance** | Moderate (disk I/O on cache miss) | High (in-memory access) |
| **Concurrency** | Limited (file locks) | Excellent (Redis handles concurrency) |
| **Setup Complexity** | Low (no external dependencies) | Moderate (requires Redis server) |
| **Scalability** | Single machine | Multi-machine via Redis clustering |
| **Durability** | Immediate (writes to disk) | Periodic (configurable sync interval) |
| **Memory Usage** | Low (only in-memory during writes) | High (full cache in Redis) |

**Recommendation:** Use file-based caching for single-node experiments and Redis-based caching for distributed training across multiple nodes.

Sources: [search_r1/search/bing_search_server.py:34-96](), [search_r1/search/bing_search_server_redis.py:28-129]()

---

## Service Integration

Both retrieval services are designed to be launched independently before starting RL training. The training scripts communicate with these services via HTTP endpoints.

### Typical Deployment Pattern

```mermaid
graph LR
    subgraph "Node 1"
        LOCAL["Local Retrieval Server<br/>:8001"]
    end
    
    subgraph "Node 2"
        BING["Bing Search Server<br/>:8000"]
        REDIS["Redis Server<br/>:6397"]
        BING -.-> REDIS
    end
    
    subgraph "Node 3-N"
        TRAIN["RL Training Processes"]
    end
    
    TRAIN -->|"HTTP"| LOCAL
    TRAIN -->|"HTTP"| BING
```

**Diagram: Multi-Node Deployment Architecture**

The retrieval services can run on separate nodes from the training processes, allowing for resource optimization and horizontal scaling.

Sources: [local_retrieval_launch.sh:1-18](), [search_r1/search/bing_search_server_redis.py:323-384]()

---

# Page: Local Retrieval Server

# Local Retrieval Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [local_retrieval_launch.sh](local_retrieval_launch.sh)

</details>



## Purpose and Scope

The Local Retrieval Server provides semantic search capabilities over a local Wikipedia corpus using E5 embeddings and FAISS vector search. This server enables the LLM agent to retrieve relevant contextual information during the ReAct reasoning process for single-hop and multi-hop question answering tasks.

This document covers the local retrieval backend. For web-based search capabilities, see [Bing Search Server](#5.2).

---

## Architecture Overview

The Local Retrieval Server implements a dense retrieval system that maps natural language queries to relevant Wikipedia passages through semantic similarity search.

```mermaid
graph TB
    subgraph "Server Components"
        API["FastAPI Server<br/>retrieval_server.py"]
        E5["E5 Embedding Model<br/>e5-base-v2"]
        FAISS["FAISS Vector Index<br/>e5_Flat.index"]
        CORPUS["Wikipedia Corpus<br/>wiki-18.jsonl"]
    end
    
    subgraph "Client (Training Process)"
        TREEGEN["LLMGenerationTreeSearchManager"]
        GRPOGEN["LLMGenerationManager"]
    end
    
    subgraph "Data Flow"
        QUERY["Query String"]
        EMBED["Query Embedding<br/>768-dim vector"]
        NEIGHBORS["Top-K Document IDs"]
        DOCS["Retrieved Documents"]
    end
    
    TREEGEN -->|HTTP Request| API
    GRPOGEN -->|HTTP Request| API
    
    API --> QUERY
    QUERY --> E5
    E5 --> EMBED
    EMBED --> FAISS
    FAISS --> NEIGHBORS
    NEIGHBORS --> CORPUS
    CORPUS --> DOCS
    DOCS -->|HTTP Response| API
    
    API -->|JSON Response| TREEGEN
    API -->|JSON Response| GRPOGEN
```

**System Architecture**: The server receives query strings via HTTP, encodes them using the E5 model, performs approximate nearest neighbor search in the FAISS index, and retrieves corresponding documents from the corpus.

Sources: [local_retrieval_launch.sh:12-17](), Diagram 1 (Retrieval Services Layer), Diagram 5 (Component Dependency)

---

## Core Components

### E5 Embedding Model

The server uses the E5 (EmbEddings from bidirEctional Encoder rEpresentations) model for generating dense vector representations of queries and documents.

| Property | Value |
|----------|-------|
| Model Name | `e5-base-v2` |
| Embedding Dimension | 768 |
| Max Sequence Length | 512 tokens |
| Purpose | Semantic similarity matching |

The E5 model is loaded from a local directory specified by the `retriever_path` parameter and is used to encode incoming search queries into dense vectors that can be compared against pre-computed document embeddings.

Sources: [local_retrieval_launch.sh:9-10]()

### FAISS Vector Index

FAISS (Facebook AI Similarity Search) provides efficient approximate nearest neighbor search over the Wikipedia document embeddings.

```mermaid
graph LR
    INDEX["e5_Flat.index"]
    GPU["FAISS GPU Support<br/>--faiss_gpu flag"]
    SEARCH["Vector Search<br/>L2 Distance"]
    TOPK["Top-K Results<br/>Default: 3"]
    
    INDEX --> GPU
    GPU --> SEARCH
    SEARCH --> TOPK
```

**Index Structure**: The `e5_Flat.index` file contains pre-computed E5 embeddings for all Wikipedia passages. The Flat index type performs exact search (as opposed to approximate methods like IVF) for maximum accuracy.

| Configuration | Value |
|---------------|-------|
| Index File | `e5_Flat.index` |
| Index Type | Flat (exact search) |
| GPU Acceleration | Enabled via `--faiss_gpu` |
| Default Top-K | 3 documents |

Sources: [local_retrieval_launch.sh:7](), [local_retrieval_launch.sh:17](), Diagram 5 (FAISS-GPU 1.7.3)

### Wikipedia Corpus

The corpus contains the actual text content of Wikipedia articles in JSON Lines format.

| Property | Value |
|----------|-------|
| File Format | JSON Lines (.jsonl) |
| Corpus Name | wiki-18 |
| File Location | `wiki-18.jsonl` |

Each line in the corpus file represents a Wikipedia passage with its associated metadata. The FAISS index returns document IDs that are used to look up the corresponding text from this corpus file.

Sources: [local_retrieval_launch.sh:8](), Diagram 1 (Wiki Corpus Download), Diagram 2 (wiki-18.jsonl)

---

## Server Implementation

### Launch Script

The server is launched using the `local_retrieval_launch.sh` script, which sets up all required paths and parameters.

```mermaid
flowchart TB
    START["local_retrieval_launch.sh"]
    VERIFY["Verify Python Environment<br/>which python"]
    CONFIG["Set Configuration Variables<br/>index_file, corpus_file, etc."]
    EXECUTE["Execute retrieval_server.py<br/>with parameters"]
    
    START --> VERIFY
    VERIFY --> CONFIG
    CONFIG --> EXECUTE
    
    subgraph "Configuration Variables"
        INDEX_PATH["index_file=<br/>directory-to-index/e5_Flat.index"]
        CORPUS_PATH["corpus_file=<br/>directory-to-wikicorpus/wiki-18.jsonl"]
        RETRIEVER_NAME["retriever_name=e5"]
        RETRIEVER_PATH["retriever_path=<br/>directory-to-model/e5-base-v2"]
    end
    
    CONFIG --> INDEX_PATH
    CONFIG --> CORPUS_PATH
    CONFIG --> RETRIEVER_NAME
    CONFIG --> RETRIEVER_PATH
```

**Launch Process**: The script first verifies the Python interpreter (should be from the retriever environment), then defines paths to the index, corpus, and E5 model before launching the retrieval server.

Sources: [local_retrieval_launch.sh:1-18]()

### Command-Line Parameters

The `retrieval_server.py` script accepts the following parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--index_path` | Path to FAISS index file | `directory-to-index/e5_Flat.index` |
| `--corpus_path` | Path to Wikipedia corpus | `directory-to-wikicorpus/wiki-18.jsonl` |
| `--topk` | Number of documents to retrieve | `3` |
| `--retriever_name` | Name of the retriever model | `e5` |
| `--retriever_model` | Path to retriever model weights | `directory-to-model/e5-base-v2` |
| `--faiss_gpu` | Enable GPU acceleration (flag) | Enabled when present |

Sources: [local_retrieval_launch.sh:12-17]()

### API Server Structure

The retrieval server implements a REST API using FastAPI and Uvicorn for handling search requests from the training process.

```mermaid
sequenceDiagram
    participant Client as "Generation Manager"
    participant API as "FastAPI Server<br/>retrieval_server.py"
    participant E5 as "E5 Model"
    participant FAISS as "FAISS Index"
    participant Corpus as "wiki-18.jsonl"
    
    Client->>API: POST /search<br/>{"query": "Who invented..."}
    API->>E5: encode_query(text)
    E5-->>API: query_embedding[768]
    API->>FAISS: search(embedding, k=3)
    FAISS-->>API: [doc_id_1, doc_id_2, doc_id_3]
    API->>Corpus: lookup_documents(doc_ids)
    Corpus-->>API: [doc_text_1, doc_text_2, doc_text_3]
    API-->>Client: {"results": [...]}
```

**Request-Response Flow**: The server receives a query, encodes it with E5, searches the FAISS index for nearest neighbors, retrieves the corresponding documents from the corpus, and returns them as JSON.

Sources: [local_retrieval_launch.sh:12](), Diagram 5 (FastAPI + Uvicorn)

---

## Integration with Tree-GRPO Training

The Local Retrieval Server is called during the rollout phase when the LLM agent generates `<search>` actions.

```mermaid
graph TB
    subgraph "Training Process (treegrpo env)"
        TREE["LLMGenerationTreeSearchManager<br/>generation_ts.py"]
        GRPO["LLMGenerationManager<br/>generation.py"]
    end
    
    subgraph "Retrieval Server (retriever env)"
        SERVER["retrieval_server.py<br/>Port: Default"]
        HANDLER["Search Handler<br/>Process Query"]
        RESPONSE["Format Response<br/>information tag"]
    end
    
    subgraph "LLM Output Parsing"
        PARSE["Parse LLM Output"]
        SEARCH_TAG["Detect search tag<br/>search query/search"]
        ANSWER_TAG["Detect answer tag<br/>answer text/answer"]
    end
    
    TREE --> PARSE
    GRPO --> PARSE
    PARSE --> SEARCH_TAG
    PARSE --> ANSWER_TAG
    
    SEARCH_TAG -->|HTTP POST| SERVER
    SERVER --> HANDLER
    HANDLER --> RESPONSE
    RESPONSE -->|information results/information| TREE
    RESPONSE -->|information results/information| GRPO
```

**Integration Flow**: When the generation manager parses a `<search>` tag from LLM output, it extracts the query and sends an HTTP request to the retrieval server. The server returns results wrapped in `<information>` tags that are fed back to the LLM.

Sources: Diagram 4 (Tree-Search Generation Flow), Diagram 1 (Local Retrieval Server connections)

---

## Environment Requirements

The Local Retrieval Server runs in a separate Python environment from the training process to avoid dependency conflicts.

### Python Environment: `retriever`

| Requirement | Version |
|-------------|---------|
| Python | 3.10.13 |
| transformers | Latest compatible |
| datasets | Latest compatible |
| pyserini | Latest compatible |
| faiss-gpu | 1.7.3 |
| fastapi | Latest compatible |
| uvicorn | Latest compatible |

The server must be launched from the `retriever` conda environment, while the training process runs in the `treegrpo` environment (Python 3.12.9).

Sources: Diagram 5 (Python Environment: retriever), [local_retrieval_launch.sh:3-4]()

---

## Deployment Guide

### Prerequisites

Before launching the server, ensure the following files are available:

1. **FAISS Index**: `e5_Flat.index` (downloaded via [Dataset Download](#4.1))
2. **Wikipedia Corpus**: `wiki-18.jsonl` (downloaded via [Dataset Download](#4.1))
3. **E5 Model**: `e5-base-v2` weights from Hugging Face

### Configuration Steps

1. **Update File Paths**: Edit `local_retrieval_launch.sh` to set correct paths:
   - `index_file`: Absolute path to `e5_Flat.index`
   - `corpus_file`: Absolute path to `wiki-18.jsonl`
   - `retriever_path`: Absolute path to E5 model directory

2. **Activate Environment**: 
   ```bash
   conda activate retriever
   ```

3. **Verify Python**: The script checks which Python interpreter is being used

4. **Launch Server**:
   ```bash
   bash local_retrieval_launch.sh
   ```

Sources: [local_retrieval_launch.sh:7-17]()

### Server Configuration

The server supports the following runtime configurations:

| Setting | Purpose | Default |
|---------|---------|---------|
| `topk` | Number of passages per query | 3 |
| `faiss_gpu` | Use GPU acceleration | Enabled |
| Port | HTTP server port | Framework default |

To modify the number of retrieved documents, change the `--topk` parameter in the launch script.

Sources: [local_retrieval_launch.sh:14](), [local_retrieval_launch.sh:17]()

---

## Usage in Training Workflows

The Local Retrieval Server is used by both Tree-GRPO and baseline GRPO training workflows when processing Wikipedia-based QA datasets.

### Supported Datasets

The local retriever is specifically designed for these datasets:

**Multi-hop QA** (see [Multi-hop QA Processing](#4.2.1)):
- HotpotQA
- 2WikiMultihopQA
- MuSiQue
- Bamboogle

**Single-hop QA** (see [Single-hop QA Processing](#4.2.2)):
- Natural Questions
- TriviaQA
- PopQA

For web-based search tasks, use the [Bing Search Server](#5.2) instead.

Sources: Diagram 2 (Data Processing Pipeline), Diagram 1 (Local Retrieval Server usage)

---

## Performance Considerations

### GPU Acceleration

The `--faiss_gpu` flag enables CUDA-accelerated vector search, significantly improving throughput during training:

- **CPU Search**: ~50-100 queries/second
- **GPU Search**: ~500-1000 queries/second

GPU acceleration is essential for Tree-GRPO training where multiple search actions are performed across tree nodes.

### Index Size

The Flat index type provides exact search but requires all embeddings to be loaded in memory:

- **Index Size**: ~2-4 GB (depending on corpus size)
- **Memory Required**: 8GB+ GPU recommended
- **Trade-off**: Exact results vs. memory usage

Sources: [local_retrieval_launch.sh:17](), Diagram 5 (FAISS-GPU 1.7.3)

---

## Troubleshooting

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| Server fails to start | Wrong Python environment | Verify `which python` points to retriever env |
| FAISS GPU error | CUDA not available | Check GPU availability or remove `--faiss_gpu` flag |
| Index not found | Incorrect path | Update `index_file` path in launch script |
| Corpus not found | Incorrect path | Update `corpus_file` path in launch script |
| Slow performance | CPU-only search | Enable `--faiss_gpu` flag |

### Verification

To verify the server is running correctly:

1. Check console output for startup messages
2. Verify the retriever environment is active
3. Test with a sample query (via HTTP client)
4. Monitor GPU memory usage (if using GPU)

Sources: [local_retrieval_launch.sh:3-4](), [local_retrieval_launch.sh:17]()

---

# Page: Bing Search Server

# Bing Search Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bing_search_launch.sh](bing_search_launch.sh)
- [search_r1/search/bing_search_server.py](search_r1/search/bing_search_server.py)
- [search_r1/search/bing_search_server_redis.py](search_r1/search/bing_search_server_redis.py)

</details>



The Bing Search Server provides web search capabilities to the LLM agent during Tree-GRPO training by integrating with the Brightdata API. This server acts as a proxy between the training process and the Bing search engine, implementing sophisticated caching mechanisms to minimize API costs and improve response times. Unlike the Local Retrieval Server (see [5.1](#5.1)) which uses a pre-indexed wiki corpus, this server performs live web searches and caches results for reuse.

For details on the specific caching implementations (file-based and Redis-based), see [5.2.1](#5.2.1).

## System Overview

The Bing Search Server operates as a standalone FastAPI service that processes batch search requests from the LLM generation managers during RL training. It maintains query-result pairs in a cache to avoid redundant API calls, which is critical given that Tree-GRPO may explore similar queries across different tree branches.

```mermaid
graph TB
    subgraph "RL Training Environment"
        GEN["LLMGenerationManager<br/>(generation.py)"]
        TREE["LLMGenerationTreeSearchManager<br/>(generation_ts.py)"]
    end
    
    subgraph "Bing Search Server Process"
        FASTAPI["FastAPI Server<br/>uvicorn on port 8000"]
        ENGINE["OnlineSearchEngine"]
        
        subgraph "Cache Layer"
            FILE_IMPL["File-based Cache<br/>(bing_search_server.py)"]
            REDIS_IMPL["Redis Cache<br/>(bing_search_server_redis.py)"]
        end
    end
    
    subgraph "External Services"
        BRIGHTDATA["Brightdata API<br/>api.brightdata.com"]
        BING["Bing Search<br/>www.bing.com"]
        REDIS_DB["Redis Database<br/>localhost:6397"]
    end
    
    GEN -->|"POST /retrieve<br/>{queries: List[str]}"| FASTAPI
    TREE -->|"POST /retrieve<br/>{queries: List[str]}"| FASTAPI
    
    FASTAPI --> ENGINE
    ENGINE --> FILE_IMPL
    ENGINE --> REDIS_IMPL
    
    FILE_IMPL -.cache miss.-> BRIGHTDATA
    REDIS_IMPL -.cache miss.-> BRIGHTDATA
    REDIS_IMPL <--> REDIS_DB
    
    BRIGHTDATA --> BING
    BING -.results.-> BRIGHTDATA
    BRIGHTDATA -.results.-> ENGINE
    
    ENGINE -->|"List[str] results"| FASTAPI
    FASTAPI -->|"{result: List[str]}"| GEN
    FASTAPI -->|"{result: List[str]}"| TREE
```

**Sources:** [search_r1/search/bing_search_server.py:1-552](), [search_r1/search/bing_search_server_redis.py:1-384](), [bing_search_launch.sh:1-12]()

## Architecture and Components

### Server Implementations

The codebase provides two server implementations with different caching backends:

| Implementation | File | Primary Cache | Persistence | Use Case |
|----------------|------|---------------|-------------|----------|
| File-based | `bing_search_server.py` | In-memory dict with file locks | JSON file (atomic writes) | Single-instance deployments |
| Redis-based | `bing_search_server_redis.py` | Redis key-value store | Periodic JSON dumps | Multi-instance deployments |

Both implementations share the same API interface and core search logic but differ in how they handle concurrent access and persistence.

**Sources:** [search_r1/search/bing_search_server.py:34-520](), [search_r1/search/bing_search_server_redis.py:133-292]()

### OnlineSearchEngine Class Structure

The `OnlineSearchEngine` class encapsulates all search functionality:

```mermaid
classDiagram
    class OnlineSearchEngine {
        -_api_key: str
        -_zone: str
        -_max_results: int
        -_result_length: int
        -_location: str
        -_tool_retry_count: int
        +execute(query, timeout) str
        +execute_with_retry(query) str
        +batch_search(queries) List[str]
        -_make_request(query, timeout) Response
        -_extract_and_format_results(data) str
        -_format_results(results) str
    }
    
    class FileBased {
        -_cache: Dict
        -_cache_lock: threading.Lock
        -_write_queue: queue.Queue
        -_cache_file: Path
        -_lock_file: str
        -_load_cache() None
        -_save_cache() None
        -_acquire_file_lock() Any
        -_release_file_lock() bool
        -_check_cache_update() bool
    }
    
    class RedisBased {
        -redis_client: redis.Redis
    }
    
    OnlineSearchEngine <|-- FileBased
    OnlineSearchEngine <|-- RedisBased
```

**Sources:** [search_r1/search/bing_search_server.py:34-520](), [search_r1/search/bing_search_server_redis.py:133-292]()

## Request Processing Flow

### Search Execution Sequence

The following diagram illustrates how a search request flows through the system:

```mermaid
sequenceDiagram
    participant Client as "RL Training Process"
    participant API as "FastAPI /retrieve Endpoint"
    participant Engine as "OnlineSearchEngine"
    participant Cache as "Cache Layer<br/>(File/Redis)"
    participant Brightdata as "Brightdata API"
    
    Client->>API: POST /retrieve<br/>{queries: ["query1", "query2"]}
    API->>Engine: batch_search(queries)
    
    loop For each query (ThreadPoolExecutor)
        Engine->>Engine: execute_with_retry(query)
        
        loop Retry up to tool_retry_count
            Engine->>Cache: Check cache for query
            
            alt Cache hit
                Cache-->>Engine: Cached result
            else Cache miss
                Engine->>Engine: _make_request(query, timeout)
                Engine->>Brightdata: POST with zone, url, format
                Note over Engine,Brightdata: URL: bing.com/search?q=query&mkt=...
                Brightdata->>Brightdata: Execute Bing search
                Brightdata-->>Engine: JSON response with organic results
                Engine->>Engine: _extract_and_format_results(data)
                Engine->>Cache: Store result
            end
            
            alt Result valid
                break Exit retry loop
            else Empty result
                Note over Engine: Retry (attempt N/tool_retry_count)
            end
        end
    end
    
    Engine-->>API: List[str] results
    API-->>Client: {result: List[str]}
```

**Sources:** [search_r1/search/bing_search_server.py:398-519](), [search_r1/search/bing_search_server_redis.py:193-291]()

### Language-Aware Request Construction

The search engine automatically detects query language using `langid` and adjusts the Bing API parameters:

```mermaid
flowchart LR
    QUERY["Input Query"]
    DETECT["langid.classify(query)"]
    CHINESE["lang_code == 'zh'"]
    PARAMS_CN["mkt = 'zh-CN'<br/>setLang = 'zh'"]
    PARAMS_EN["mkt = 'en-US'<br/>setLang = 'en'"]
    URL["Construct target_url:<br/>bing.com/search?q=...&mkt=..."]
    PAYLOAD["Brightdata payload:<br/>{zone, url, format}"]
    API["POST api.brightdata.com/request"]
    
    QUERY --> DETECT
    DETECT --> CHINESE
    CHINESE -->|Yes| PARAMS_CN
    CHINESE -->|No| PARAMS_EN
    PARAMS_CN --> URL
    PARAMS_EN --> URL
    URL --> PAYLOAD
    PAYLOAD --> API
```

**Sources:** [search_r1/search/bing_search_server.py:353-396](), [search_r1/search/bing_search_server_redis.py:180-191]()

## API Interface

### FastAPI Endpoint Specification

The server exposes a single primary endpoint for batch search:

**Endpoint:** `POST /retrieve`

**Request Schema:**
```python
{
    "queries": ["search query 1", "search query 2", ...]
}
```

**Response Schema:**
```python
{
    "result": [
        "Page 1: snippet1\nPage 2: snippet2\n...",  # Result for query 1
        "Page 1: snippet1\nPage 2: snippet2\n...",  # Result for query 2
        ...
    ]
}
```

The endpoint definition and request model:

| Component | Location | Description |
|-----------|----------|-------------|
| `app` | [bing_search_server.py:523]() | FastAPI application instance |
| `SearchRequest` | [bing_search_server.py:525-526]() | Pydantic model for request validation |
| `search_endpoint` | [bing_search_server.py:542-545]() | Route handler that calls `engine.batch_search()` |

**Sources:** [search_r1/search/bing_search_server.py:522-551](), [search_r1/search/bing_search_server_redis.py:294-384]()

### Redis-Specific Endpoint

The Redis implementation includes an additional endpoint for manual cache synchronization:

**Endpoint:** `POST /sync_cache`

This triggers an immediate dump of the Redis cache to the JSON persistence file, bypassing the periodic sync interval.

**Sources:** [search_r1/search/bing_search_server_redis.py:377-380]()

## Caching Mechanisms

### File-Based Caching Architecture

The file-based implementation uses a multi-layered synchronization approach:

```mermaid
graph TB
    subgraph "In-Memory Cache"
        DICT["_cache: Dict[str, str]"]
        LOCK["_cache_lock: threading.Lock"]
    end
    
    subgraph "Async Write System"
        QUEUE["_write_queue: queue.Queue"]
        WRITER["_cache_writer_thread<br/>(Background Thread)"]
    end
    
    subgraph "File System"
        CACHE_FILE["cache_file.json"]
        LOCK_FILE["cache_file.json.lock"]
        TEMP_FILE["cache_file.tmp"]
    end
    
    subgraph "File Locking"
        FLOCK["fcntl.flock()<br/>LOCK_EX | LOCK_NB"]
    end
    
    DICT -.protected by.-> LOCK
    DICT -->|"async_cache_write=True"| QUEUE
    QUEUE --> WRITER
    WRITER --> FLOCK
    FLOCK --> TEMP_FILE
    TEMP_FILE -.atomic replace.-> CACHE_FILE
    
    FLOCK -.controls access to.-> LOCK_FILE
```

**Key Features:**
- **Thread-safety**: `threading.Lock` protects in-memory cache
- **Process-safety**: `fcntl.flock()` prevents concurrent file access
- **Atomic writes**: Write to `.tmp` file, then replace original
- **Cache merging**: Reads existing file and merges with new entries before saving
- **Periodic refresh**: Checks file modification time to reload cache from other processes

**Sources:** [search_r1/search/bing_search_server.py:79-341]()

### Redis Caching Architecture

The Redis implementation leverages a high-performance key-value store:

```mermaid
graph TB
    subgraph "Search Engine"
        ENGINE["OnlineSearchEngine"]
    end
    
    subgraph "Redis Client"
        CLIENT["redis.Redis<br/>decode_responses=True"]
        GET["get(query)"]
        SET["set(query, result, ex=30days)"]
    end
    
    subgraph "RedisCacheManager"
        MANAGER["Periodic Sync Thread"]
        SCAN["scan_iter('*')"]
        MGET["mget(all_keys)"]
        DUMP["Dump to JSON"]
    end
    
    subgraph "Persistence"
        JSON["cache_file.json"]
        TEMP["cache_file.tmp"]
    end
    
    ENGINE -->|execute()| GET
    GET -.cache hit.-> ENGINE
    ENGINE -->|new result| SET
    
    MANAGER -->|every sync_interval| SCAN
    SCAN --> MGET
    MGET --> DUMP
    DUMP --> TEMP
    TEMP -.atomic replace.-> JSON
    
    JSON -.warm_cache_on_start.-> CLIENT
```

**Key Features:**
- **High-performance**: Redis provides O(1) lookups
- **TTL support**: Cache entries expire after 30 days
- **Periodic persistence**: Background thread syncs to JSON at configurable intervals
- **Cache warming**: Can pre-load cache from JSON on startup
- **Safe iteration**: Uses `scan_iter()` instead of `keys()` to avoid blocking

**Sources:** [search_r1/search/bing_search_server_redis.py:28-129](), [search_r1/search/bing_search_server_redis.py:133-292]()

## Result Formatting

### Response Structure

The search engine formats Brightdata API responses into a standardized text format:

```mermaid
flowchart TD
    RAW["Brightdata JSON Response"]
    ORGANIC["Extract 'organic' field"]
    CHECK{organic exists?}
    EMPTY["chunk_content = []"]
    
    EXTRACT["Extract descriptions<br/>from organic results"]
    DEDUP["Deduplicate snippets<br/>(seen_snippets set)"]
    CHUNKS["chunk_content list"]
    
    FORMAT["_format_results()"]
    LIMIT["Limit to max_results"]
    TRUNCATE["Truncate each to result_length"]
    OUTPUT["Page 1: snippet1<br/>Page 2: snippet2<br/>..."]
    
    RAW --> ORGANIC
    ORGANIC --> CHECK
    CHECK -->|No| EMPTY
    CHECK -->|Yes| EXTRACT
    EXTRACT --> DEDUP
    DEDUP --> CHUNKS
    
    EMPTY --> FORMAT
    CHUNKS --> FORMAT
    FORMAT --> LIMIT
    LIMIT --> TRUNCATE
    TRUNCATE --> OUTPUT
```

The formatting parameters control output verbosity:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_results` | 10 | Number of search results to include |
| `result_length` | 1000 | Maximum character length per snippet |

**Sources:** [search_r1/search/bing_search_server.py:450-495](), [search_r1/search/bing_search_server_redis.py:245-270]()

## Configuration and Deployment

### Launch Script Configuration

The `bing_search_launch.sh` script provides a simple deployment mechanism:

```bash
#!/bin/bash
echo "retriever use python:"
which python

api_key=""
cache_file="./search_cache.json"

python search_r1/search/bing_search_server_redis.py --api_key=$api_key \
                                            --cache_file=$cache_file \
                                            --warm_cache_on_start
```

**Sources:** [bing_search_launch.sh:1-12]()

### Command-Line Arguments

#### File-Based Server Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--api_key` | str | **required** | Brightdata API key |
| `--zone` | str | "serp_api1" | Brightdata zone name |
| `--max_results` | int | 10 | Results per query |
| `--result_length` | int | 1000 | Max snippet length |
| `--location` | str | "cn" | Country code for localization |
| `--cache_file` | str | `~/.verl_cache/bing_search_cache.json` | Cache file path |
| `--async_cache_write` | bool | True | Use background thread for writes |
| `--cache_refresh_interval` | float | 15.0 | Seconds between cache file checks |
| `--tool_retry_count` | int | 3 | Retries for failed searches |

**Sources:** [search_r1/search/bing_search_server.py:19-31]()

#### Redis-Based Server Arguments

Additional arguments for Redis implementation:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--redis_host` | str | "localhost" | Redis server hostname |
| `--redis_port` | int | 6397 | Redis server port |
| `--cache_sync_interval` | float | 1800.0 | Seconds between Redis-to-JSON syncs |
| `--warm_cache_on_start` | flag | False | Load cache from JSON on startup |

**Sources:** [search_r1/search/bing_search_server_redis.py:324-339]()

### Server Initialization Flow

```mermaid
sequenceDiagram
    participant Script as "Launch Script"
    participant Main as "__main__"
    participant Redis as "Redis Client"
    participant Manager as "RedisCacheManager"
    participant Engine as "OnlineSearchEngine"
    participant FastAPI as "uvicorn.run()"
    
    Script->>Main: Execute with arguments
    Main->>Redis: connect_to_redis_with_retry()
    
    loop Retry up to 20 times
        Redis->>Redis: redis.Redis(host, port)
        Redis->>Redis: ping()
        alt Connection successful
            Redis-->>Main: Connected client
        else BusyLoadingError or ConnectionError
            Note over Redis: Wait 3 seconds, retry
        end
    end
    
    Main->>Manager: RedisCacheManager(redis_client, cache_file)
    Manager->>Manager: Start _periodic_sync thread
    Manager->>Manager: Register atexit handler
    
    alt --warm_cache_on_start flag set
        Main->>Manager: load_from_json()
        Manager->>Redis: Pipeline bulk insert
    end
    
    Main->>Engine: OnlineSearchEngine(api_key, redis_client, ...)
    Main->>FastAPI: uvicorn.run(app, host="0.0.0.0", port=8000)
    Note over FastAPI: Server ready for requests
```

**Sources:** [search_r1/search/bing_search_server_redis.py:323-384]()

## Thread Safety and Concurrency

### Batch Processing with ThreadPoolExecutor

Both implementations use `ThreadPoolExecutor` for concurrent query processing:

```mermaid
graph TB
    BATCH["batch_search(queries: List[str])"]
    EXECUTOR["ThreadPoolExecutor()"]
    
    subgraph "Concurrent Execution"
        Q1["execute_with_retry(query1)"]
        Q2["execute_with_retry(query2)"]
        QN["execute_with_retry(queryN)"]
    end
    
    RESULTS["List[str] results"]
    
    BATCH --> EXECUTOR
    EXECUTOR -->|map()| Q1
    EXECUTOR -->|map()| Q2
    EXECUTOR -->|map()| QN
    
    Q1 --> RESULTS
    Q2 --> RESULTS
    QN --> RESULTS
```

This design allows multiple queries from a batch request to be processed in parallel, each with independent retry logic.

**Sources:** [search_r1/search/bing_search_server.py:514-519](), [search_r1/search/bing_search_server_redis.py:287-291]()

### File Lock Acquisition

The file-based implementation uses `fcntl.flock()` for process-level synchronization:

| Lock Type | Flag | Behavior |
|-----------|------|----------|
| Exclusive | `LOCK_EX` | Prevents other processes from reading/writing |
| Non-blocking | `LOCK_NB` | Returns immediately if lock unavailable |
| Release | `LOCK_UN` | Releases the lock |

The `_acquire_file_lock()` method implements a timeout-based retry mechanism [bing_search_server.py:150-183]() that attempts lock acquisition every 0.1 seconds for up to 10 seconds.

**Sources:** [search_r1/search/bing_search_server.py:150-203]()

## Error Handling and Retry Logic

### Retry Strategy

The `execute_with_retry()` method implements a simple retry strategy:

```mermaid
flowchart TD
    START["execute_with_retry(query)"]
    COUNTER["retry_count = 0"]
    CHECK{retry_count < tool_retry_count?}
    
    EXECUTE["execute(query)"]
    RESULT{result not empty?}
    SUCCESS["Return result"]
    
    INCREMENT["retry_count++"]
    LOG["Log: 'Retrying N/M'"]
    WAIT["time.sleep(1)"]
    
    FAIL["Return 'Search failed for query'"]
    
    START --> COUNTER
    COUNTER --> CHECK
    CHECK -->|Yes| EXECUTE
    EXECUTE --> RESULT
    RESULT -->|Yes| SUCCESS
    RESULT -->|No| LOG
    LOG --> INCREMENT
    INCREMENT --> WAIT
    WAIT --> CHECK
    CHECK -->|No| FAIL
```

**Sources:** [search_r1/search/bing_search_server.py:497-513](), [search_r1/search/bing_search_server_redis.py:272-285]()

### Connection Resilience

The Redis implementation includes a robust connection retry mechanism in `connect_to_redis_with_retry()` [bing_search_server_redis.py:300-320]():

- **Retries**: 20 attempts with 3-second delays
- **Handles**: `BusyLoadingError` (Redis loading data) and `ConnectionError`
- **Fatal**: Exits with code 1 after exhausting retries

**Sources:** [search_r1/search/bing_search_server_redis.py:300-320]()

---

# Page: Cache Implementations

# Cache Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/search/bing_search_server.py](search_r1/search/bing_search_server.py)
- [search_r1/search/bing_search_server_redis.py](search_r1/search/bing_search_server_redis.py)
- [search_r1/search/merge_cache.py](search_r1/search/merge_cache.py)

</details>



This page documents the two caching strategies used by the Bing Search Server to minimize redundant API calls to the Brightdata API. Both implementations maintain a persistent cache of search query results, but use different storage backends and synchronization mechanisms.

For information about the overall Bing Search Server architecture and API endpoints, see [Bing Search Server](#5.2).

## Overview

The Bing Search Server provides two cache implementation options:

1. **File-Based Cache** ([search_r1/search/bing_search_server.py]()) - Uses JSON files with file locking for process-safety
2. **Redis-Based Cache** ([search_r1/search/bing_search_server_redis.py]()) - Uses Redis for high-performance in-memory caching with periodic JSON persistence

Both implementations share the same external API interface but differ in their internal storage and synchronization mechanisms.

```mermaid
graph TB
    subgraph "Cache Selection"
        USE_CASE["Use Case Requirements"]
        
        USE_CASE -->|"Single process<br/>Simple deployment"| FILE_CACHE["File-Based Cache<br/>bing_search_server.py"]
        USE_CASE -->|"Multiple processes<br/>High concurrency"| REDIS_CACHE["Redis-Based Cache<br/>bing_search_server_redis.py"]
    end
    
    subgraph "File-Based Implementation"
        FILE_CACHE --> FILE_STORAGE["JSON File Storage<br/>~/.verl_cache/bing_search_cache.json"]
        FILE_CACHE --> FILE_LOCK["File Locks<br/>fcntl.flock()"]
        FILE_CACHE --> THREAD_LOCK["Thread Lock<br/>threading.Lock()"]
        FILE_CACHE --> ASYNC_WRITER["Optional Async Writer<br/>_cache_writer_thread"]
    end
    
    subgraph "Redis-Based Implementation"
        REDIS_CACHE --> REDIS_MEM["Redis In-Memory Storage"]
        REDIS_CACHE --> REDIS_MGR["RedisCacheManager<br/>Periodic Sync"]
        REDIS_CACHE --> JSON_PERSIST["JSON Persistence<br/>search_cache_redis.json"]
    end
    
    FILE_STORAGE -.backup/restore.-> MERGE_UTIL["merge_cache.py<br/>Cache Merge Utility"]
    JSON_PERSIST -.backup/restore.-> MERGE_UTIL
```

Sources: [search_r1/search/bing_search_server.py:1-551](), [search_r1/search/bing_search_server_redis.py:1-384](), [search_r1/search/merge_cache.py:1-62]()

## File-Based Cache Implementation

### Architecture

The file-based implementation is provided by the `OnlineSearchEngine` class in [search_r1/search/bing_search_server.py](). It maintains an in-memory cache (`_cache` dictionary) that is synchronized to a JSON file on disk.

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `_cache` | `Dict[str, str]` | In-memory cache mapping queries to results |
| `_cache_lock` | `threading.Lock` | Thread-safety for cache access |
| `_cache_file` | `pathlib.Path` | Path to JSON cache file |
| `_lock_file` | `str` | Path to file lock for process-safety |
| `_write_queue` | `queue.Queue` | Queue for async write requests |
| `_writer_thread` | `threading.Thread` | Background thread for async writes |

```mermaid
sequenceDiagram
    participant Client
    participant OnlineSearchEngine
    participant InMemoryCache
    participant FileLock
    participant JSONFile
    participant AsyncWriter

    Client->>OnlineSearchEngine: "execute(query)"
    OnlineSearchEngine->>OnlineSearchEngine: "_check_cache_update()"
    OnlineSearchEngine->>JSONFile: "Check modification time"
    
    alt "File modified by another process"
        OnlineSearchEngine->>FileLock: "_acquire_file_lock()"
        FileLock-->>OnlineSearchEngine: "lock_fd"
        OnlineSearchEngine->>JSONFile: "Load updated cache"
        OnlineSearchEngine->>InMemoryCache: "Update _cache"
        OnlineSearchEngine->>FileLock: "_release_file_lock(lock_fd)"
    end
    
    OnlineSearchEngine->>InMemoryCache: "Check if query in _cache"
    
    alt "Cache hit"
        InMemoryCache-->>OnlineSearchEngine: "Cached result"
        OnlineSearchEngine-->>Client: "Return cached result"
    else "Cache miss"
        OnlineSearchEngine->>OnlineSearchEngine: "_make_request(query)"
        OnlineSearchEngine->>InMemoryCache: "Store result in _cache"
        
        alt "Async write enabled"
            OnlineSearchEngine->>AsyncWriter: "Queue write request"
            AsyncWriter->>FileLock: "_acquire_file_lock()"
            AsyncWriter->>JSONFile: "_save_cache_sync()"
            AsyncWriter->>FileLock: "_release_file_lock()"
        else "Sync write"
            OnlineSearchEngine->>FileLock: "_acquire_file_lock()"
            OnlineSearchEngine->>JSONFile: "_save_cache_sync()"
            OnlineSearchEngine->>FileLock: "_release_file_lock()"
        end
        
        OnlineSearchEngine-->>Client: "Return new result"
    end
```

Sources: [search_r1/search/bing_search_server.py:34-149](), [search_r1/search/bing_search_server.py:398-448]()

### Thread-Safety Mechanism

The file-based cache uses `threading.Lock` to ensure thread-safe access to the in-memory `_cache` dictionary. All cache reads and writes acquire this lock:

**Lock Usage Pattern:**

```python
# Example from execute() method
with self._cache_lock:
    if query in self._cache:
        return self._cache[query]
```

The lock is acquired in:
- [search_r1/search/bing_search_server.py:416-419]() - Cache lookup
- [search_r1/search/bing_search_server.py:437-438]() - Cache update
- [search_r1/search/bing_search_server.py:225-226]() - Cache loading
- [search_r1/search/bing_search_server.py:294-295]() - Cache save preparation

Sources: [search_r1/search/bing_search_server.py:79-83](), [search_r1/search/bing_search_server.py:414-442]()

### Process-Safety with File Locks

To prevent cache corruption when multiple processes access the same cache file, the implementation uses `fcntl.flock()` for file-level locking. This ensures atomic read-modify-write operations across processes.

```mermaid
graph LR
    subgraph "Process-Safety Flow"
        ACQUIRE["_acquire_file_lock()<br/>fcntl.LOCK_EX"]
        OPERATION["Read/Write Cache File<br/>Merge with existing data"]
        RELEASE["_release_file_lock()<br/>fcntl.LOCK_UN"]
        
        ACQUIRE --> OPERATION
        OPERATION --> RELEASE
    end
    
    subgraph "Lock Acquisition Details"
        OPEN["open(lock_file, 'w+')"]
        TRY_LOCK["fcntl.flock(LOCK_EX | LOCK_NB)"]
        RETRY["Sleep 0.1s and retry"]
        TIMEOUT["Timeout after 10s"]
        
        OPEN --> TRY_LOCK
        TRY_LOCK -->|"EWOULDBLOCK"| RETRY
        RETRY --> TRY_LOCK
        TRY_LOCK -->|"Success"| ACQUIRE
        TRY_LOCK -->|"Timeout"| TIMEOUT
    end
```

**Key Methods:**

- `_acquire_file_lock(timeout=10)` [search_r1/search/bing_search_server.py:150-183]() - Acquires exclusive lock with timeout
- `_release_file_lock(lock_fd)` [search_r1/search/bing_search_server.py:185-203]() - Releases lock and closes file descriptor

The lock file path is created as `{cache_file}.lock` [search_r1/search/bing_search_server.py:114]().

Sources: [search_r1/search/bing_search_server.py:150-203]()

### Asynchronous Cache Writing

The file-based implementation supports asynchronous cache writing to minimize latency on cache updates. When enabled, cache writes are queued and processed by a background thread.

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `async_cache_write` | `True` | Enable/disable async writing |
| `cache_refresh_interval` | `15.0` | Seconds between cache file modification checks |

```mermaid
graph TB
    subgraph "Async Writer Thread"
        THREAD_START["_cache_writer_thread starts<br/>Daemon thread"]
        WAIT_QUEUE["Wait for write request<br/>_write_queue.get(timeout=1.0)"]
        SAVE["_save_cache_sync()<br/>Acquire lock and write"]
        TASK_DONE["_write_queue.task_done()"]
        LOOP_CHECK["Check _stop_writer event"]
        
        THREAD_START --> WAIT_QUEUE
        WAIT_QUEUE -->|"Request received"| SAVE
        SAVE --> TASK_DONE
        TASK_DONE --> LOOP_CHECK
        WAIT_QUEUE -->|"Timeout"| LOOP_CHECK
        LOOP_CHECK -->|"Not stopped"| WAIT_QUEUE
        LOOP_CHECK -->|"Stopped"| EXIT["Thread exits"]
    end
    
    subgraph "Main Thread"
        UPDATE_CACHE["Update _cache with new result"]
        QUEUE_WRITE["_write_queue.put(True, block=False)"]
        
        UPDATE_CACHE --> QUEUE_WRITE
    end
    
    subgraph "Cleanup on Exit"
        ATEXIT["atexit.register(_cleanup)"]
        STOP_EVENT["Set _stop_writer event"]
        FINAL_SYNC["Perform final _save_cache_sync()"]
        JOIN["Join writer thread (timeout=5.0s)"]
        
        ATEXIT --> STOP_EVENT
        STOP_EVENT --> FINAL_SYNC
        FINAL_SYNC --> JOIN
    end
```

**Implementation Details:**

- Writer thread initialization: [search_r1/search/bing_search_server.py:116-125]()
- Writer thread main loop: [search_r1/search/bing_search_server.py:136-148]()
- Queue write request: [search_r1/search/bing_search_server.py:268-278]()
- Cleanup on exit: [search_r1/search/bing_search_server.py:127-134]()

Sources: [search_r1/search/bing_search_server.py:116-148](), [search_r1/search/bing_search_server.py:268-278]()

### Cache File Merging Strategy

When saving the cache, the implementation merges the in-memory cache with any existing cache file content to preserve updates from other processes:

```mermaid
sequenceDiagram
    participant Thread as "Writer Thread"
    participant InMemory as "In-Memory Cache"
    participant TempFile as "Temp File (.tmp)"
    participant DiskCache as "Cache File (.json)"
    
    Thread->>InMemory: "Create cache_copy = dict(_cache)"
    Thread->>DiskCache: "Check if cache file exists"
    
    alt "Cache file exists"
        Thread->>DiskCache: "Read existing_cache"
        Thread->>Thread: "existing_cache.update(cache_copy)"
        Thread->>Thread: "merged_cache = existing_cache"
    else "Cache file doesn't exist"
        Thread->>Thread: "merged_cache = cache_copy"
    end
    
    Thread->>TempFile: "json.dump(merged_cache)"
    Thread->>TempFile: "temp_file.replace(cache_file)"
    Note over TempFile,DiskCache: "Atomic rename operation"
    Thread->>InMemory: "Update _cache = merged_cache"
```

The merge logic is implemented in `_merge_with_existing_cache()` [search_r1/search/bing_search_server.py:320-341]() and called during `_save_cache_sync()` [search_r1/search/bing_search_server.py:280-318]().

Sources: [search_r1/search/bing_search_server.py:280-341]()

### Cache Refresh and Multi-Process Synchronization

The file-based cache periodically checks if the cache file has been modified by another process and reloads it if necessary. This enables multiple processes to share the same cache file.

**Refresh Logic:**

1. Check is rate-limited to `cache_refresh_interval` seconds [search_r1/search/bing_search_server.py:249-250]()
2. Compare current modification time with recorded `_cache_mod_time` [search_r1/search/bing_search_server.py:258-259]()
3. If file is newer, reload cache via `_load_cache()` [search_r1/search/bing_search_server.py:260-261]()

This check is performed at the beginning of every `execute()` call [search_r1/search/bing_search_server.py:413]().

Sources: [search_r1/search/bing_search_server.py:240-266](), [search_r1/search/bing_search_server.py:398-448]()

## Redis-Based Cache Implementation

### Architecture

The Redis-based implementation in [search_r1/search/bing_search_server_redis.py]() uses Redis as the primary cache storage, with periodic persistence to JSON files for durability.

**Key Components:**

| Component | Class/Type | Purpose |
|-----------|------------|---------|
| `OnlineSearchEngine` | Class | Main search engine with Redis client |
| `RedisCacheManager` | Class | Manages Redis-to-JSON synchronization |
| `redis_client` | `redis.Redis` | Redis connection with `decode_responses=True` |
| `_sync_thread` | `threading.Thread` | Background thread for periodic sync |

```mermaid
graph TB
    subgraph "OnlineSearchEngine"
        EXECUTE["execute(query)"]
        REDIS_GET["redis_client.get(query)"]
        REDIS_SET["redis_client.set(query, result, ex=30d)"]
        API_CALL["_make_request(query)"]
        
        EXECUTE --> REDIS_GET
        REDIS_GET -->|"Cache hit"| RETURN_CACHED["Return cached result"]
        REDIS_GET -->|"Cache miss"| API_CALL
        API_CALL --> REDIS_SET
        REDIS_SET --> RETURN_NEW["Return new result"]
    end
    
    subgraph "RedisCacheManager"
        INIT["__init__(redis_client, cache_file, sync_interval)"]
        PERIODIC_SYNC["_periodic_sync()<br/>Background thread"]
        SYNC_TO_JSON["sync_to_json()<br/>Dump Redis to JSON"]
        LOAD_FROM_JSON["load_from_json()<br/>Warm cache from JSON"]
        
        INIT --> PERIODIC_SYNC
        PERIODIC_SYNC -->|"Every sync_interval"| SYNC_TO_JSON
        INIT -.optional.-> LOAD_FROM_JSON
    end
    
    subgraph "Storage"
        REDIS_MEM[("Redis In-Memory<br/>Primary Cache")]
        JSON_FILE[("JSON File<br/>Backup/Persistence")]
    end
    
    REDIS_GET --> REDIS_MEM
    REDIS_SET --> REDIS_MEM
    SYNC_TO_JSON --> REDIS_MEM
    SYNC_TO_JSON --> JSON_FILE
    LOAD_FROM_JSON --> JSON_FILE
    LOAD_FROM_JSON --> REDIS_MEM
```

Sources: [search_r1/search/bing_search_server_redis.py:28-129](), [search_r1/search/bing_search_server_redis.py:133-292]()

### Redis Client Integration

The Redis-based implementation uses a dedicated Redis client with connection retry logic to handle initialization delays.

**Connection Setup:**

```python
# From bing_search_server_redis.py
redis_client = connect_to_redis_with_retry(args.redis_host, args.redis_port)
```

The `connect_to_redis_with_retry()` function [search_r1/search/bing_search_server_redis.py:300-320]() handles:
- `redis.exceptions.BusyLoadingError` - Redis is loading data from disk
- `redis.exceptions.ConnectionError` - Connection failures
- Retry logic: 20 attempts with 3-second delays

**Default Configuration:**

| Parameter | Default Value |
|-----------|---------------|
| `redis_host` | `'localhost'` |
| `redis_port` | `6397` |
| `decode_responses` | `True` |

Sources: [search_r1/search/bing_search_server_redis.py:300-345]()

### Cache Lookup Flow

The Redis cache lookup in `execute()` method is straightforward:

```mermaid
sequenceDiagram
    participant Client
    participant Engine as "OnlineSearchEngine"
    participant Redis
    participant BrightdataAPI
    
    Client->>Engine: "execute(query)"
    Engine->>Engine: "Clean query (strip quotes)"
    
    Engine->>Redis: "get(query)"
    
    alt "Cache hit (cached_result exists)"
        Redis-->>Engine: "Cached result string"
        Engine-->>Client: "Return cached result"
    else "Cache miss (None returned)"
        Engine->>BrightdataAPI: "_make_request(query)"
        BrightdataAPI-->>Engine: "API response"
        Engine->>Engine: "_extract_and_format_results()"
        Engine->>Redis: "set(query, result, ex=2592000)"
        Note over Engine,Redis: "TTL = 30 days"
        Engine-->>Client: "Return new result"
    end
```

**Key Implementation Points:**

- Cache lookup: [search_r1/search/bing_search_server_redis.py:210-213]()
- Cache storage: [search_r1/search/bing_search_server_redis.py:229-233]()
- TTL (Time To Live): 30 days = `30*24*60*60` seconds [search_r1/search/bing_search_server_redis.py:231]()
- Connection error handling: [search_r1/search/bing_search_server_redis.py:214-217](), [search_r1/search/bing_search_server_redis.py:232-233]()

Sources: [search_r1/search/bing_search_server_redis.py:193-243]()

### RedisCacheManager: Periodic Persistence

The `RedisCacheManager` class provides automatic backup of Redis cache to JSON files. This ensures cache durability across Redis restarts.

```mermaid
stateDiagram-v2
    [*] --> Initialized: "__init__(redis_client, cache_file, sync_interval)"
    
    Initialized --> Running: "Start _sync_thread (daemon)"
    
    state Running {
        [*] --> Waiting
        Waiting --> Syncing: "After sync_interval seconds"
        Syncing --> Waiting: "sync_to_json() complete"
        
        state Syncing {
            [*] --> ScanKeys: "redis_client.scan_iter('*')"
            ScanKeys --> BatchGet: "redis_client.mget(all_keys)"
            BatchGet --> WriteTemp: "Write to {cache_file}.tmp"
            WriteTemp --> AtomicReplace: "temp_file.replace(cache_file)"
            AtomicReplace --> [*]
        }
    }
    
    Running --> FinalSync: "atexit / stop_and_sync()"
    FinalSync --> [*]: "Thread joins, program exits"
```

**Core Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `__init__()` | Initialize manager, start sync thread | [search_r1/search/bing_search_server_redis.py:34-52]() |
| `_periodic_sync()` | Background worker loop | [search_r1/search/bing_search_server_redis.py:54-58]() |
| `sync_to_json()` | Dump Redis to JSON atomically | [search_r1/search/bing_search_server_redis.py:60-91]() |
| `load_from_json()` | Warm cache from JSON on startup | [search_r1/search/bing_search_server_redis.py:93-119]() |
| `stop_and_sync()` | Cleanup on exit | [search_r1/search/bing_search_server_redis.py:121-128]() |

**Atomic Write Strategy:**

To prevent corruption, the sync operation writes to a temporary file first:

```python
# From sync_to_json()
temp_file = self.cache_file.with_suffix('.tmp')
with open(temp_file, "w", encoding="utf-8") as f:
    json.dump(cache_data, f, ensure_ascii=False, indent=2)
temp_file.replace(self.cache_file)  # Atomic rename
```

Sources: [search_r1/search/bing_search_server_redis.py:28-129]()

### Cache Warming on Startup

The Redis implementation supports cache warming - loading the JSON cache into Redis on startup. This is useful after Redis restarts or when deploying new instances.

**Usage:**

```bash
python bing_search_server_redis.py \
    --api_key YOUR_KEY \
    --cache_file search_cache_redis.json \
    --warm_cache_on_start
```

**Implementation Flow:**

1. Check if cache file exists [search_r1/search/bing_search_server_redis.py:97-99]()
2. Load JSON data [search_r1/search/bing_search_server_redis.py:104-105]()
3. Use Redis pipeline for bulk insertion [search_r1/search/bing_search_server_redis.py:107-111]()
4. Execute pipeline atomically [search_r1/search/bing_search_server_redis.py:111]()

The pipeline approach minimizes round-trip time by batching all SET operations into a single network call.

Sources: [search_r1/search/bing_search_server_redis.py:93-119](), [search_r1/search/bing_search_server_redis.py:356-357]()

## Cache Merge Utility

The `merge_cache.py` script provides a command-line utility to merge two JSON cache files. This is useful for combining caches from different servers or backup files.

**Usage:**

```bash
python search_r1/search/merge_cache.py file1.json file2.json output.json
```

**Merge Strategy:**

The utility performs a dictionary merge where file2 values overwrite file1 values for duplicate keys:

```python
merged_cache = data1.copy()
merged_cache.update(data2)  # file2 overwrites file1
```

```mermaid
graph LR
    FILE1["File 1<br/>{query1: result1, query2: result2}"]
    FILE2["File 2<br/>{query2: result2_new, query3: result3}"]
    MERGED["Merged Output<br/>{query1: result1, query2: result2_new, query3: result3}"]
    
    FILE1 --> MERGE["merge_json_files()"]
    FILE2 --> MERGE
    MERGE --> MERGED
```

**Error Handling:**

- `FileNotFoundError` - Input file doesn't exist [search_r1/search/merge_cache.py:15-17](), [search_r1/search/merge_cache.py:29-31]()
- `json.JSONDecodeError` - Invalid JSON format [search_r1/search/merge_cache.py:18-20](), [search_r1/search/merge_cache.py:32-34]()
- Type validation - Ensures both files contain JSON objects (dictionaries) [search_r1/search/merge_cache.py:12-14](), [search_r1/search/merge_cache.py:26-28]()
- `IOError` - Cannot write output file [search_r1/search/merge_cache.py:47-49]()

Sources: [search_r1/search/merge_cache.py:1-62]()

## Comparison and Selection Guide

### Performance Characteristics

| Aspect | File-Based Cache | Redis-Based Cache |
|--------|------------------|-------------------|
| **Lookup Speed** | O(1) in-memory, periodic file I/O for sync | O(1) in-memory (Redis) |
| **Write Latency** | Low (async mode) to Medium (sync mode) | Very Low (in-memory only) |
| **Multi-Process** | Supported via file locks (slower) | Native support (fast) |
| **Persistence** | Immediate or async to disk | Periodic background sync |
| **Memory Usage** | Duplicate (in-process + file) | Shared (Redis process) |
| **Dependencies** | None (stdlib only) | Redis server required |

### Configuration Comparison

**File-Based Cache Arguments:**

```bash
python bing_search_server.py \
    --api_key YOUR_KEY \
    --cache_file ~/.verl_cache/bing_search_cache.json \
    --async_cache_write True \
    --cache_refresh_interval 15.0
```

**Redis-Based Cache Arguments:**

```bash
python bing_search_server_redis.py \
    --api_key YOUR_KEY \
    --redis_host localhost \
    --redis_port 6397 \
    --cache_file search_cache_redis.json \
    --cache_sync_interval 1800.0 \
    --warm_cache_on_start
```

### Use Case Recommendations

```mermaid
graph TD
    START["Cache Implementation Selection"]
    
    START --> Q1{"Multiple processes<br/>or containers?"}
    
    Q1 -->|"No (single process)"| Q2{"Need guaranteed<br/>persistence?"}
    Q1 -->|"Yes"| REDIS["Use Redis-Based Cache<br/>bing_search_server_redis.py"]
    
    Q2 -->|"Yes (every write)"| FILE_SYNC["Use File-Based Cache<br/>async_cache_write=False"]
    Q2 -->|"No (periodic OK)"| FILE_ASYNC["Use File-Based Cache<br/>async_cache_write=True"]
    
    REDIS --> REDIS_BENEFITS["Benefits:<br/>- Shared cache across processes<br/>- Fast concurrent access<br/>- Native TTL support"]
    
    FILE_SYNC --> FILE_SYNC_BENEFITS["Benefits:<br/>- No external dependencies<br/>- Immediate durability<br/>- Simple deployment"]
    
    FILE_ASYNC --> FILE_ASYNC_BENEFITS["Benefits:<br/>- No external dependencies<br/>- Low write latency<br/>- Simple deployment"]
```

Sources: [search_r1/search/bing_search_server.py:19-30](), [search_r1/search/bing_search_server_redis.py:324-340]()

### Manual Cache Management Endpoints

The Redis-based implementation provides an additional endpoint for manual cache synchronization:

```python
@app.post("/sync_cache")
def sync_cache_endpoint():
    cache_manager.sync_to_json()
    return {"message": "Cache sync from Redis to JSON initiated."}
```

This endpoint allows administrators to trigger immediate cache backup before server shutdown or maintenance.

Sources: [search_r1/search/bing_search_server_redis.py:377-380]()

---

# Page: Training Workflows

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)

</details>



## Purpose and Scope

This page describes the end-to-end training workflows for both Tree-GRPO and baseline GRPO reinforcement learning approaches. It covers the execution flow, configuration parameters, and the integration of generation managers, retrieval services, and the veRL framework. 

For details about the underlying algorithms and tree structures, see [Core Algorithms](#3). For data preparation before training, see [Data Processing](#4). For retrieval service setup required before training, see [Retrieval Services](#5).

## Training Architecture Overview

The training workflow integrates three major components: the veRL framework for distributed RL training, generation managers for rollout execution, and retrieval services for providing external information to the agent.

```mermaid
graph TB
    subgraph "Input Layer"
        DATA["Processed Parquet Files<br/>data/*.parquet"]
        CONFIG["Training Configuration<br/>YAML files"]
    end
    
    subgraph "veRL Framework"
        TRAINER["RayPPOTrainer<br/>verl.trainer.ppo.ray_trainer"]
        ACTOR["ActorRolloutRefWorker<br/>verl.workers.fsdp_workers"]
        REWARD["RewardManager<br/>verl.trainer.main_ppo_format"]
    end
    
    subgraph "Generation Managers"
        GRPO_GEN["LLMGenerationManager<br/>generation.py"]
        TREE_GEN["LLMGenerationTreeSearchManager<br/>generation_ts.py"]
    end
    
    subgraph "Retrieval Layer"
        SEARCH["Retrieval Server<br/>HTTP endpoint"]
    end
    
    subgraph "Output Layer"
        CKPT["Model Checkpoints<br/>veRL format"]
        LOGS["Training Logs<br/>SwanLab"]
    end
    
    DATA --> TRAINER
    CONFIG --> TRAINER
    TRAINER --> ACTOR
    TRAINER --> REWARD
    
    ACTOR --> GRPO_GEN
    ACTOR --> TREE_GEN
    
    GRPO_GEN --> SEARCH
    TREE_GEN --> SEARCH
    
    REWARD --> TRAINER
    GRPO_GEN --> REWARD
    TREE_GEN --> REWARD
    
    TRAINER --> CKPT
    TRAINER --> LOGS
```

**Sources:** [README.md:100-124](), [search_r1/llm_agent/generation.py:1-491](), [search_r1/llm_agent/generation_ts.py:1-869]()

## Training Execution Flow

Both training approaches follow a similar high-level loop but differ in how they generate rollout trajectories. The workflow proceeds through data loading, rollout generation, reward computation, and policy optimization.

```mermaid
sequenceDiagram
    participant Script as "Training Script<br/>train_*.sh"
    participant Trainer as "RayPPOTrainer"
    participant GenMgr as "Generation Manager<br/>(GRPO or Tree-GRPO)"
    participant Actor as "ActorRolloutRefWorker"
    participant Search as "Retrieval Server"
    participant Reward as "RewardManager"
    
    Script->>Trainer: Initialize with config
    Trainer->>Actor: init_model()
    Trainer->>GenMgr: Create manager instance
    
    loop Training Epochs
        Trainer->>GenMgr: Generate rollouts(batch)
        GenMgr->>Actor: generate_sequences()
        Actor-->>GenMgr: Response tokens
        GenMgr->>Search: batch_search(queries)
        Search-->>GenMgr: Retrieved documents
        GenMgr-->>Trainer: DataProto with trajectories
        
        Trainer->>Reward: Compute rewards(trajectories)
        Reward-->>Trainer: Token-level scores
        
        Trainer->>Actor: update_policy(gradients)
        Trainer->>Script: Log metrics to SwanLab
    end
    
    Trainer->>Script: Save checkpoint
```

**Sources:** [README.md:115-124](), [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Shared Configuration Parameters

Both training approaches share common configuration parameters while Tree-GRPO introduces additional tree-search specific settings.

| Parameter | Type | GRPO | Tree-GRPO | Description |
|-----------|------|------|-----------|-------------|
| `max_turns` | int | ✓ | ✓ | Maximum action turns per trajectory |
| `max_start_length` | int | ✓ | ✓ | Maximum length of initial prompt |
| `max_prompt_length` | int | ✓ | ✓ | Maximum total prompt length during rollout |
| `max_response_length` | int | ✓ | ✓ | Maximum tokens per LLM response |
| `max_obs_length` | int | ✓ | ✓ | Maximum length of search observations |
| `num_gpus` | int | ✓ | ✓ | Number of GPUs for generation |
| `search_url` | str | ✓ | ✓ | HTTP endpoint for retrieval service |
| `topk` | int | ✓ | ✓ | Number of documents to retrieve |
| `m` | int | - | ✓ | Number of initial trees per prompt |
| `n` | int | - | ✓ | Number of nodes to expand per iteration |
| `l` | int | - | ✓ | Number of expansion iterations |
| `k` | int | - | ✓ | Number of final samples per tree |
| `reward_mode` | str | - | ✓ | Reward computation mode (`'base'` or `'tree_diff'`) |
| `expand_mode` | str | - | ✓ | Node expansion strategy (`'random'` or other) |

**Sources:** [search_r1/llm_agent/generation.py:16-25](), [search_r1/llm_agent/generation_ts.py:19-36]()

## 6.1 Tree-GRPO Training

Tree-GRPO training uses the `LLMGenerationTreeSearchManager` to explore action spaces through tree-structured rollouts with shared computation across related trajectories.

### Execution Command

```bash
conda activate treegrpo
bash train_multihopqa_tree_search.sh
```

**Sources:** [README.md:121-124]()

### Tree-GRPO Generation Workflow

The tree-search generation process consists of three phases: initial tree construction, iterative expansion, and final trajectory sampling.

```mermaid
graph TB
    subgraph "Phase 1: Initial Trees"
        BATCH["Input Batch<br/>BS prompts"]
        ROOT["Create Root Nodes<br/>TreeNode (m per prompt)"]
        INIT_GEN["gen_action_chain()<br/>Generate m chains"]
        INIT_TREES["m Trees Constructed"]
        
        BATCH --> ROOT
        ROOT --> INIT_GEN
        INIT_GEN --> INIT_TREES
    end
    
    subgraph "Phase 2: Expansion (l iterations)"
        SELECT["get_expand_node(n)<br/>Select n nodes per tree"]
        EXPAND_GEN["gen_action_chain()<br/>Expand from n nodes"]
        UPDATE_TREE["Update TreeNode children"]
        
        INIT_TREES --> SELECT
        SELECT --> EXPAND_GEN
        EXPAND_GEN --> UPDATE_TREE
        UPDATE_TREE -.iterate.-> SELECT
    end
    
    subgraph "Phase 3: Sampling & Scoring"
        SAMPLE["sample_leaf(k)<br/>Sample k leaves per tree"]
        REWARD["reward_fn()<br/>Compute original scores"]
        PROPAGATE["calculate_final_score_from_root()<br/>DFS score propagation"]
        TOKEN_SCORES["get_token_level_score_from_leaf()<br/>Token-level rewards"]
        
        UPDATE_TREE --> SAMPLE
        SAMPLE --> REWARD
        REWARD --> PROPAGATE
        PROPAGATE --> TOKEN_SCORES
    end
    
    OUTPUT["DataProto with<br/>token_level_scores"]
    TOKEN_SCORES --> OUTPUT
```

**Sources:** [search_r1/llm_agent/generation_ts.py:554-708]()

### Tree-GRPO Key Methods

The `LLMGenerationTreeSearchManager` class in [search_r1/llm_agent/generation_ts.py:37-869]() implements tree-search rollout logic:

- **`run_llm_loop_tree_search()`** [554-708](): Main entry point that orchestrates the three-phase tree construction and sampling process
- **`gen_action_chain()`** [279-553](): Generates action sequences from specified nodes, creating child nodes in the tree structure
- **`_generate_with_gpu_padding()`** [222-271](): Handles multi-GPU generation with proper batch padding
- **`execute_predictions()`** [742-798](): Processes LLM responses to extract search/answer actions and queries retrieval service
- **`batch_search()`** [831-841](): Batches search queries to the retrieval HTTP endpoint

The tree structure is maintained through `TreeNode` objects (see [Tree Node Structure](#3.1.2)) which track parent-child relationships, accumulated states, and reward scores.

**Sources:** [search_r1/llm_agent/generation_ts.py:37-869]()

### Tree-GRPO Configuration Example

```python
GenerationTreeSearchConfig(
    max_turns=3,              # Max action turns per trajectory
    max_start_length=2048,    # Initial prompt length
    max_prompt_length=4096,   # Total context length
    max_response_length=500,  # LLM response tokens
    max_obs_length=500,       # Search result tokens
    num_gpus=2,               # GPUs for generation
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,                   # Documents per search
    m=4,                      # Initial trees
    n=2,                      # Nodes to expand
    l=1,                      # Expansion iterations
    k=4,                      # Samples per tree
    reward_mode='tree_diff',  # Differential rewards
    expand_mode='random',     # Expansion strategy
)
```

**Sources:** [search_r1/llm_agent/generation_ts.py:19-36]()

### Computational Budget

Tree-GRPO's computational advantage comes from shared exploration. Given configuration `(m, n, l, k)`:

- **Total trajectories generated**: `m + (m × n × l)` expansion chains
- **Final training samples**: `m × k` trajectories (if `m` prompts)
- **Effective batch size**: Same as baseline GRPO with 4× rollout budget when `k=4` and `m × (1 + n × l) ≈ 1/4 × baseline_rollouts`

For example, with `m=4, n=2, l=1, k=4`:
- Generates: 4 initial + (4 × 2 × 1) = 12 chains
- Produces: 4 × 4 = 16 final samples
- Equivalent to baseline GRPO with 16 independent chains but using only 12 generation calls

**Sources:** [README.md:42-51]()

## 6.2 Baseline GRPO Training

Baseline GRPO training uses the `LLMGenerationManager` to generate independent chain-based trajectories without tree structure.

### Execution Command

```bash
conda activate treegrpo
bash train_multihopqa_grpo.sh
```

**Sources:** [README.md:115-119]()

### GRPO Generation Workflow

The chain-based generation process executes a sequential loop of LLM generation and environment interaction for each trajectory independently.

```mermaid
graph TB
    subgraph "Sequential Generation Loop"
        BATCH["Input Batch<br/>BS × group_size prompts"]
        INIT["Initialize rolling state<br/>DataProto"]
        
        LOOP_START{"step < max_turns<br/>AND active_mask.sum() > 0"}
        
        GEN["actor_rollout_wg.generate_sequences()<br/>Get LLM responses"]
        PARSE["_postprocess_responses()<br/>Extract search/answer actions"]
        SEARCH["batch_search()<br/>Query retrieval service"]
        UPDATE["_update_rolling_state()<br/>Append response + observation"]
        
        FINAL["Final generation<br/>(if active trajectories remain)"]
        COMPOSE["_compose_final_output()<br/>Create DataProto"]
    end
    
    BATCH --> INIT
    INIT --> LOOP_START
    LOOP_START -->|Yes| GEN
    GEN --> PARSE
    PARSE --> SEARCH
    SEARCH --> UPDATE
    UPDATE --> LOOP_START
    LOOP_START -->|No| FINAL
    FINAL --> COMPOSE
    
    OUTPUT["DataProto with<br/>responses, attention_mask,<br/>position_ids"]
    COMPOSE --> OUTPUT
```

**Sources:** [search_r1/llm_agent/generation.py:225-334]()

### GRPO Key Methods

The `LLMGenerationManager` class in [search_r1/llm_agent/generation.py:27-491]() implements chain-based rollout logic:

- **`run_llm_loop()`** [225-334](): Main generation loop that iteratively generates responses and updates states
- **`_update_rolling_state()`** [95-120](): Concatenates new responses and observations to maintain conversation context
- **`_update_right_side()`** [147-169](): Tracks response sequences separately with information masking
- **`execute_predictions()`** [368-420](): Interprets LLM outputs and executes search actions
- **`batch_search()`** [453-463](): Sends batched search queries to retrieval service

Unlike Tree-GRPO, each trajectory is independent with no shared computation between rollouts.

**Sources:** [search_r1/llm_agent/generation.py:27-491]()

### GRPO Configuration Example

```python
GenerationConfig(
    max_turns=4,              # Max action turns per trajectory
    max_start_length=2048,    # Initial prompt length
    max_prompt_length=4096,   # Total context length
    max_response_length=500,  # LLM response tokens
    max_obs_length=500,       # Search result tokens
    num_gpus=2,               # GPUs for generation
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,                   # Documents per search
    no_think_rl=False,        # Include reasoning tokens
)
```

**Sources:** [search_r1/llm_agent/generation.py:16-25]()

### Computational Characteristics

For baseline GRPO:
- Each trajectory is generated independently
- Total generation calls = batch_size × group_size
- No computation sharing between trajectories
- Typically requires group_size=4 for robust policy gradients

**Sources:** [README.md:42-51](), [search_r1/llm_agent/generation.py:225-334]()

## Training Data Flow

Both approaches process training data through the same pipeline, differing only in rollout generation strategy.

```mermaid
graph LR
    subgraph "Data Loading"
        PARQUET["Parquet Files<br/>with prompts & ground_truth"]
        BATCH["DataProto Batch<br/>input_ids, attention_mask,<br/>position_ids"]
    end
    
    subgraph "Rollout Generation"
        GRPO["LLMGenerationManager<br/>Independent chains"]
        TREE["LLMGenerationTreeSearchManager<br/>Tree exploration"]
    end
    
    subgraph "Reward Computation"
        REWARD_FN["RewardManager<br/>verl.trainer.main_ppo_format"]
        SCORES["Token-level Scores<br/>Tensor"]
    end
    
    subgraph "Policy Update"
        POLICY["ActorRolloutRefWorker<br/>update_policy()"]
    end
    
    PARQUET --> BATCH
    BATCH --> GRPO
    BATCH --> TREE
    
    GRPO --> REWARD_FN
    TREE --> REWARD_FN
    
    REWARD_FN --> SCORES
    SCORES --> POLICY
```

**Sources:** [search_r1/llm_agent/generation.py:225-334](), [search_r1/llm_agent/generation_ts.py:554-708]()

## Training Output

Both training approaches produce:

1. **Model Checkpoints**: Saved in veRL format at specified intervals, can be converted to Hugging Face format (see [Checkpoint Conversion](#7.1))
2. **Training Logs**: Tracked in SwanLab dashboard showing metrics like reward mean/max/min, turns statistics, valid action ratios
3. **Evaluation Metrics**: Computed on test sets for NQ, TriviaQA, PopQA (single-hop) and HotpotQA, 2WikiMultihopQA, MuSiQue, Bamboogle (multi-hop)

Performance results show Tree-GRPO consistently outperforms baseline GRPO while using only 25% of the computational budget:

| Method | Avg3 (single-hop) | Avg4 (multi-hop) | Relative Compute |
|--------|-------------------|------------------|------------------|
| GRPO (Qwen2.5-3b) | 48.1 | 31.8 | 100% (4× rollouts) |
| Tree-GRPO (Qwen2.5-3b) | 50.0 | 36.8 | 25% (1× rollouts) |

**Sources:** [README.md:126-141]()

---

# Page: Tree-GRPO Training

# Tree-GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)

</details>



## Purpose and Scope

This page describes how to execute Tree-GRPO training, which implements tree-search based reinforcement learning for LLM agents. Tree-GRPO explores the action space using a hierarchical tree structure of ReAct steps rather than independent chains, enabling more efficient exploration with less computational budget.

For information about the Tree-GRPO algorithm itself and its core mechanisms, see [Tree-GRPO Algorithm](#3.1). For baseline chain-based GRPO training, see [Baseline GRPO Training](#6.2). For setting up retrieval services required before training, see [Launching Retrieval Services](#2.3).

**Sources:** [README.md:100-124]()

---

## Training Configuration

Tree-GRPO training is configured through the `GenerationTreeSearchConfig` dataclass, which controls both the generation process and tree search parameters.

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_turns` | int | - | Maximum ReAct action turns per trajectory |
| `max_prompt_length` | int | - | Maximum token length for prompts |
| `max_response_length` | int | - | Maximum token length for LLM responses |
| `max_obs_length` | int | - | Maximum token length for search observations |
| `max_start_length` | int | - | Maximum initial prompt length |
| `num_gpus` | int | - | Number of GPUs for distributed generation |
| `search_url` | str | None | URL of the retrieval service endpoint |
| `topk` | int | 3 | Number of top documents to retrieve per search |

### Tree Search Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `m` | int | 4 | Number of initial trees to generate |
| `n` | int | 2 | Number of nodes to expand per iteration |
| `l` | int | 1 | Number of expansion iterations |
| `k` | int | 4 | Number of leaf samples per tree for training |
| `reward_mode` | str | 'tree_diff' | Reward calculation mode: 'tree_diff', 'base', etc. |
| `expand_mode` | str | 'random' | Node selection strategy: 'random', 'ucb', etc. |
| `no_think_rl` | bool | False | Whether to exclude thinking steps from RL signal |

The tree search budget is determined by `m × (1 + n × l)` initial rollouts, which is significantly less than chain-based GRPO's requirement of `m × k` independent rollouts when `1 + n × l < k`.

**Sources:** [search_r1/llm_agent/generation_ts.py:19-35]()

---

## Training Execution Flow

```mermaid
flowchart TB
    subgraph "Prerequisites"
        RET["Retrieval Service Running<br/>(local or Bing)"]
        DATA["Processed Training Data<br/>(parquet format)"]
        ENV["treegrpo conda environment<br/>(Python 3.12.9)"]
    end
    
    subgraph "Training Script Launch"
        SCRIPT["train_multihopqa_tree_search.sh"]
        CONFIG["veRL Configuration<br/>(Hydra YAML)"]
    end
    
    subgraph "Trainer Initialization"
        TOKENIZER["Load Tokenizer<br/>(from model_path)"]
        REWARD["RewardManager<br/>(reward_fn)"]
        GENCONFIG["GenerationTreeSearchConfig<br/>(m, n, l, k params)"]
        MANAGER["LLMGenerationTreeSearchManager"]
        WORKERS["Actor Rollout Workers<br/>(vLLM or FSDP)"]
    end
    
    subgraph "Training Loop"
        BATCH["Load Training Batch<br/>(prompts + metadata)"]
        TREESEARCH["run_llm_loop_tree_search()<br/>Tree exploration"]
        REWARD_CALC["Calculate Rewards<br/>(tree_diff mode)"]
        UPDATE["Policy Update<br/>(PPO/GRPO)"]
        CKPT["Save Checkpoint<br/>(veRL format)"]
    end
    
    subgraph "Monitoring"
        SWANLAB["SwanLab Tracking<br/>(metrics, logs)"]
        LOGS["Console Logs<br/>(turn stats, rewards)"]
    end
    
    RET --> SCRIPT
    DATA --> SCRIPT
    ENV --> SCRIPT
    
    SCRIPT --> CONFIG
    CONFIG --> TOKENIZER
    CONFIG --> REWARD
    CONFIG --> GENCONFIG
    
    TOKENIZER --> MANAGER
    REWARD --> MANAGER
    GENCONFIG --> MANAGER
    WORKERS --> MANAGER
    
    MANAGER --> BATCH
    BATCH --> TREESEARCH
    TREESEARCH --> REWARD_CALC
    REWARD_CALC --> UPDATE
    UPDATE --> CKPT
    UPDATE --> BATCH
    
    TREESEARCH --> SWANLAB
    REWARD_CALC --> SWANLAB
    UPDATE --> SWANLAB
    TREESEARCH --> LOGS
```

**Tree-GRPO Training Execution Pipeline**

The training process follows these stages:

1. **Environment Setup**: Activate the `treegrpo` conda environment and ensure retrieval services are running
2. **Launch Training**: Execute the training script (e.g., `train_multihopqa_tree_search.sh`)
3. **Initialize Components**: Load tokenizer, reward function, generation manager, and distributed workers
4. **Training Loop**: Iteratively perform tree search rollouts, compute tree-based rewards, and update policy
5. **Monitoring**: Track metrics through SwanLab and console logs

**Sources:** [README.md:100-124](), [search_r1/llm_agent/generation_ts.py:37-58]()

---

## Tree Search Generation Process

The `LLMGenerationTreeSearchManager` implements the core tree search algorithm through the `run_llm_loop_tree_search` method, which orchestrates the three-phase process.

```mermaid
graph TB
    subgraph "Phase 1: Initialize m Trees"
        INPUT["Input Batch<br/>(batch_size prompts)"]
        ROOTS["Create Root Nodes<br/>(TreeNode objects)"]
        INITIAL["gen_action_chain()<br/>Generate m initial chains"]
        TREES["m Complete Trees<br/>(each with depth up to max_turns)"]
    end
    
    subgraph "Phase 2: Expand n Nodes (l iterations)"
        SELECT["Select n Expansion Nodes<br/>(per tree, per iteration)"]
        EXPAND_BATCH["Prepare Expansion Batch<br/>(n × m nodes)"]
        GEN_EXPAND["gen_action_chain()<br/>Continue from selected nodes"]
        UPDATE_TREES["Update Tree Structure<br/>(add child nodes)"]
    end
    
    subgraph "Phase 3: Sample and Score"
        SAMPLE["Sample k Leaf Nodes<br/>(per tree)"]
        ORIGINAL["Calculate Original Scores<br/>(reward_fn)"]
        PROPAGATE["Propagate Scores Through Tree<br/>(calculate_final_score_from_root)"]
        TOKEN_SCORES["Extract Token-Level Scores<br/>(get_token_level_score_from_leaf)"]
        OUTPUT["Final Output<br/>(batch_size × m × k trajectories)"]
    end
    
    INPUT --> ROOTS
    ROOTS --> INITIAL
    INITIAL --> TREES
    
    TREES --> SELECT
    SELECT --> EXPAND_BATCH
    EXPAND_BATCH --> GEN_EXPAND
    GEN_EXPAND --> UPDATE_TREES
    UPDATE_TREES --> SELECT
    
    UPDATE_TREES --> SAMPLE
    SAMPLE --> ORIGINAL
    ORIGINAL --> PROPAGATE
    PROPAGATE --> TOKEN_SCORES
    TOKEN_SCORES --> OUTPUT
```

**Tree Search Three-Phase Process**

### Phase 1: Initialize m Trees

The process begins by creating `m` independent search trees, one for each initial rollout:

1. **Root Node Creation** [search_r1/llm_agent/generation_ts.py:565-590](): For each prompt in the batch, create a `TreeNode` object with:
   - Unique `tree_uid` and `node_uid`
   - Initial `prompts`, `input_ids`, `attention_mask`, `position_ids`
   - Root properties: `is_root=True`, `depth=0`

2. **Initial Chain Generation** [search_r1/llm_agent/generation_ts.py:592](): Call `gen_action_chain` with the root nodes to generate complete action trajectories up to `max_turns` depth

3. **Tree Structure Building**: Each LLM response creates a new child node, forming a chain structure within each tree

### Phase 2: Expand n Nodes for l Iterations

After initial trees are built, the algorithm performs `l` iterations of expansion:

1. **Node Selection** [search_r1/llm_agent/generation_ts.py:595-603](): For each tree, select `n` nodes to expand using `get_expand_node(n, mode=expand_mode)`. The `expand_mode` determines selection strategy (e.g., 'random', 'ucb')

2. **Batch Preparation** [search_r1/llm_agent/generation_ts.py:605-616](): Collect all selected nodes (`n × m` total) into a single batch for efficient parallel generation

3. **Continue Generation** [search_r1/llm_agent/generation_ts.py:619](): Call `gen_action_chain` again, starting from each selected node's state and continuing the trajectory

4. **Tree Update**: New child nodes are added to the selected nodes, expanding the tree structure

This expansion creates branching points in the tree, allowing exploration of alternative action sequences from promising intermediate states.

### Phase 3: Sample and Compute Rewards

The final phase samples trajectories and computes tree-based rewards:

1. **Leaf Sampling** [search_r1/llm_agent/generation_ts.py:632](): Sample `k` leaf nodes from each tree using `sample_leaf(k)`

2. **Original Scoring** [search_r1/llm_agent/generation_ts.py:667-670](): Compute reward scores for all sampled leaves using the `reward_fn`

3. **Tree-based Score Propagation** [search_r1/llm_agent/generation_ts.py:673-674](): Starting from root, propagate scores through the tree structure using `calculate_final_score_from_root()`. This computes differential rewards based on sibling comparisons.

4. **Token-level Score Extraction** [search_r1/llm_agent/generation_ts.py:676-680](): For each leaf, extract token-level reward signals using `get_token_level_score_from_leaf()`

The output contains `batch_size × m × k` trajectories with associated token-level scores for policy optimization.

**Sources:** [search_r1/llm_agent/generation_ts.py:554-708]()

---

## Action Chain Generation

The `gen_action_chain` method is the workhorse that generates action sequences from a given starting state.

```mermaid
sequenceDiagram
    participant GEN as gen_action_chain
    participant NODE as TreeNode List
    participant VLLM as vLLM Actor
    participant SEARCH as Search Service
    participant TREE as Tree Structure
    
    GEN->>NODE: Initialize from parent nodes<br/>(responses, turns_mask)
    
    loop Until max_turns or all done
        GEN->>GEN: Check need_act_mask<br/>(turns < max_turns)
        
        GEN->>VLLM: generate_sequences(active_batch)<br/>with GPU padding
        VLLM-->>GEN: responses + log_probs
        
        GEN->>GEN: _postprocess_responses<br/>(extract search/answer tags)
        
        alt Action = search
            GEN->>SEARCH: batch_search(queries)
            SEARCH-->>GEN: information results
            GEN->>GEN: Create observation text<br/>(information tags)
        else Action = answer
            GEN->>GEN: Mark as done<br/>(terminal state)
        else Invalid action
            GEN->>GEN: Create error message<br/>(penalty for invalid)
        end
        
        GEN->>GEN: Update rolling state<br/>(concat response + obs)
        GEN->>GEN: Update right_side<br/>(track trajectory)
        
        GEN->>TREE: Create child TreeNode<br/>(current state)
        TREE->>NODE: Add to parent.children
    end
    
    GEN->>VLLM: Final generation<br/>(for active nodes)
    VLLM-->>GEN: Final responses
    GEN->>TREE: Create leaf TreeNode<br/>(is_leaf=True)
```

**Action Chain Generation Sequence**

### Key Steps in gen_action_chain

1. **State Initialization** [search_r1/llm_agent/generation_ts.py:296-320](): 
   - Initialize `original_right_side` from parent node's `responses`, `responses_with_info_mask`, and `turns_mask`
   - These track the complete trajectory being built

2. **Generation Loop** [search_r1/llm_agent/generation_ts.py:339-404]():
   - Check which examples need to act (turns < max_turns and not done)
   - Generate responses using `_generate_with_gpu_padding` which handles multi-GPU distribution
   - Parse responses for `<search>` or `<answer>` tags using `_postprocess_responses`

3. **Environment Interaction** [search_r1/llm_agent/generation_ts.py:379-390]():
   - Execute predictions in the environment via `execute_predictions`
   - For search actions: call `batch_search` and format results as `<information>` blocks
   - For answer actions: mark trajectory as done
   - For invalid actions: provide corrective feedback

4. **State Updates** [search_r1/llm_agent/generation_ts.py:391-404]():
   - Update `rollings` (rolling window of recent tokens for next generation)
   - Update `original_right_side` (complete trajectory for scoring)
   - Create new `TreeNode` child with current state

5. **Tree Node Creation** [search_r1/llm_agent/generation_ts.py:406-448]():
   - Each action creates a new `TreeNode` with:
     - Current `input_ids`, `position_ids`, `attention_mask`
     - Complete `responses` and `turns_mask`
     - Parent-child relationship
     - Metadata: `depth`, `is_active`, `is_leaf`, `valid_action_stats`

6. **Final Generation** [search_r1/llm_agent/generation_ts.py:451-502]():
   - For still-active nodes, perform one final generation
   - Create terminal leaf nodes with `is_leaf=True`

**Sources:** [search_r1/llm_agent/generation_ts.py:279-553]()

---

## Tensor Management and Masking

The `LLMGenerationTreeSearchManager` uses sophisticated tensor operations to handle variable-length sequences and mask information blocks.

### Information Masking System

A key innovation is the `info_mask` mechanism [search_r1/llm_agent/generation_ts.py:140-174](), which separates three types of content:

```mermaid
graph LR
    subgraph "Token Sequence"
        PROMPT["Prompt Tokens<br/>(user input)"]
        RESPONSE["Response Tokens<br/>(LLM output)"]
        INFO["Information Tokens<br/>(search results)"]
    end
    
    subgraph "Masks"
        ATTN["attention_mask<br/>(all non-pad tokens)"]
        INFO_MASK["info_mask<br/>(marks information blocks)"]
        TURNS_MASK["turns_mask<br/>(assigns to turn number)"]
    end
    
    PROMPT --> ATTN
    RESPONSE --> ATTN
    INFO --> ATTN
    
    PROMPT -.not masked.-> INFO_MASK
    RESPONSE -.not masked.-> INFO_MASK
    INFO -.masked as pad_token_id.-> INFO_MASK
    
    PROMPT -.initial turn=0.-> TURNS_MASK
    RESPONSE -.turn=N.-> TURNS_MASK
    INFO -.masked as pad_token_id.-> TURNS_MASK
```

**Three-Mask System for Token Attribution**

| Mask Type | Purpose | Applied To | Value |
|-----------|---------|------------|-------|
| `attention_mask` | Standard attention masking | All non-padding tokens | 1 (attend), 0 (pad) |
| `info_mask` | Exclude information from rewards | Search results (`<information>` blocks) | `pad_token_id` |
| `turns_mask` | Assign tokens to action turns | Each response | Turn number (0, 1, 2, ...) |

The `_info_masked_concatenate_with_padding` method [search_r1/llm_agent/generation_ts.py:140-174]() handles this:

1. Concatenates prompt, response, and optional information tensors
2. Creates `info_mask` by replacing information tokens with `pad_token_id`
3. Creates `turns_mask` by assigning turn numbers to response tokens
4. Performs stable sorting to move padding to correct side

This allows the policy to learn from LLM-generated responses while excluding retrieved information from gradient computation.

### GPU Padding for Distributed Generation

The `_generate_with_gpu_padding` method [search_r1/llm_agent/generation_ts.py:222-271]() ensures batch sizes are divisible by the number of GPUs:

1. Check if `batch_size % num_gpus == 0`
2. If not, pad with copies of the first sequence
3. Generate with padded batch
4. Remove padding from output

This prevents errors in distributed vLLM generation while maintaining correct outputs.

**Sources:** [search_r1/llm_agent/generation_ts.py:140-174](), [search_r1/llm_agent/generation_ts.py:222-271]()

---

## Component Integration

```mermaid
graph TB
    subgraph "LLMGenerationTreeSearchManager"
        CONFIG["GenerationTreeSearchConfig<br/>(m, n, l, k parameters)"]
        TOKENIZER["HuggingFace Tokenizer<br/>(encode/decode)"]
        TENSOR_FN["TensorHelper<br/>(padding, masking utilities)"]
    end
    
    subgraph "External Services"
        ACTOR["actor_rollout_wg<br/>(vLLM or FSDP workers)"]
        REWARD["reward_fn<br/>(RewardManager)"]
        SEARCH_API["Search Service<br/>(HTTP endpoint)"]
    end
    
    subgraph "Data Structures"
        DATAPROTO["DataProto<br/>(veRL data container)"]
        TREENODE["TreeNode<br/>(tree structure)"]
    end
    
    subgraph "Key Methods"
        RUN_LOOP["run_llm_loop_tree_search<br/>(main orchestrator)"]
        GEN_CHAIN["gen_action_chain<br/>(generate trajectories)"]
        EXECUTE["execute_predictions<br/>(env step function)"]
        BATCH_SEARCH["batch_search<br/>(retrieval wrapper)"]
    end
    
    CONFIG --> RUN_LOOP
    TOKENIZER --> RUN_LOOP
    TOKENIZER --> GEN_CHAIN
    TENSOR_FN --> GEN_CHAIN
    
    RUN_LOOP --> GEN_CHAIN
    GEN_CHAIN --> EXECUTE
    EXECUTE --> BATCH_SEARCH
    
    ACTOR --> GEN_CHAIN
    REWARD --> RUN_LOOP
    SEARCH_API --> BATCH_SEARCH
    
    GEN_CHAIN --> TREENODE
    RUN_LOOP --> DATAPROTO
```

**Component Dependencies in Tree-GRPO Training**

### Core Components

1. **LLMGenerationTreeSearchManager** [search_r1/llm_agent/generation_ts.py:37-869]()
   - Main orchestrator for tree-search generation
   - Initialized with tokenizer, actor workers, reward function, and config
   - Manages tree structure through `root_list`

2. **TensorHelper** [search_r1/llm_agent/generation_ts.py:52-57]()
   - Provides utilities for tensor padding, concatenation, and masking
   - Created with `TensorConfig` specifying length limits
   - Used throughout generation for consistent tensor operations

3. **Actor Rollout Workers** [search_r1/llm_agent/generation_ts.py:41]()
   - Distributed vLLM or FSDP workers for LLM inference
   - Called via `generate_sequences(DataProto)` 
   - Returns responses with `infer_log_probs` for tree search

4. **RewardManager** [search_r1/llm_agent/generation_ts.py:50]()
   - Computes original scores for leaf nodes
   - Takes `DataProto` with responses and metadata
   - Returns scores used for tree-based reward computation

5. **Search Service** [search_r1/llm_agent/generation_ts.py:843-851]()
   - HTTP endpoint for batch retrieval
   - Accepts queries, returns top-k documents
   - Either local (E5+FAISS) or Bing search

**Sources:** [search_r1/llm_agent/generation_ts.py:37-58](), [search_r1/llm_agent/generation_ts.py:831-868]()

---

## Monitoring and Output

### Training Metrics

The training process produces rich metadata for monitoring [search_r1/llm_agent/generation_ts.py:682-699]():

| Metric | Description | Source |
|--------|-------------|--------|
| `turns_stats` | Number of action turns per trajectory | TreeNode.depth |
| `active_mask` | Whether trajectory ended before max_turns | TreeNode.is_active |
| `valid_action_stats` | Count of valid actions (search/answer) | TreeNode.valid_action_stats |
| `valid_search_stats` | Count of search actions performed | TreeNode.valid_search_stats |
| `token_level_scores` | Token-wise reward signals | TreeNode.get_token_level_score_from_leaf() |
| `tree_uid` | Identifier linking trajectories to source tree | TreeNode.tree_uid |

### SwanLab Integration

Training experiments are tracked in SwanLab [README.md:127](). Key logged metrics include:

- Reward distributions across trees
- Average trajectory lengths
- Search action frequency
- Policy loss and gradient norms
- Checkpoint metrics

### Debug Mode

When `DEBUG=True` [search_r1/llm_agent/generation_ts.py:16](), additional logging includes:

- Rollout token counts [search_r1/llm_agent/generation_ts.py:372-373]()
- Tree structure validation [search_r1/llm_agent/generation_ts.py:630]()
- Node creation/deletion traces [search_r1/llm_agent/generation_ts.py:543-546]()

**Sources:** [search_r1/llm_agent/generation_ts.py:682-699](), [README.md:127]()

---

## Training Script Execution

### Launch Command

```bash
conda activate treegrpo
bash train_multihopqa_tree_search.sh
```

The training script should:
1. Load configuration from Hydra YAML
2. Initialize veRL trainer with Tree-GRPO manager
3. Start training loop with specified number of epochs
4. Save checkpoints periodically
5. Log metrics to SwanLab

### Prerequisites Checklist

Before launching training:

- [ ] Retrieval service is running (see [Launching Retrieval Services](#2.3))
- [ ] Training data is processed into parquet format (see [QA Dataset Processing](#4.2))
- [ ] `treegrpo` conda environment is activated
- [ ] Model path is correctly configured
- [ ] SwanLab API key is set (if using cloud tracking)
- [ ] Sufficient GPU memory available (depends on model size and batch size)

### Resource Requirements

Tree-GRPO training resource usage scales with:

- **Model Size**: Larger models require more GPU memory
- **Batch Size**: Determines parallel tree generation
- **Tree Parameters**: `m × (1 + n × l)` determines rollout parallelism
- **Sequence Lengths**: `max_prompt_length` and `max_response_length` affect memory

Compared to baseline GRPO with equivalent rollout budget, Tree-GRPO uses:
- **75% less computation** (when configured with m=4, n=2, l=1, k=4 vs GRPO k=16)
- **Similar peak memory** (same number of parallel generations)
- **More complex bookkeeping** (tree structure maintenance)

**Sources:** [README.md:115-124]()

---

# Page: Baseline GRPO Training

# Baseline GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)

</details>



## Purpose and Scope

This page documents the baseline GRPO (Group Relative Policy Optimization) training workflow, which uses independent chain-based rollouts for reinforcement learning of LLM agents. This serves as the comparison baseline for the novel Tree-GRPO algorithm.

The baseline GRPO approach generates multiple independent trajectories per prompt, where each trajectory explores a complete action chain from start to finish without sharing intermediate computation. For the tree-based exploration approach that provides more efficient rollout sampling, see [Tree-GRPO Training](#6.1).

For details on the reward mechanisms used by both baseline GRPO and Tree-GRPO, see [Reward Mechanisms](#3.1.3). For shared utility components, see [LLM Agent Components](#3.3).

---

## Overview

Baseline GRPO training implements a standard reinforcement learning approach where the LLM agent interacts with the environment through a ReAct-style loop: the model generates actions (search queries or final answers), receives observations from the retrieval system, and continues until reaching a terminal state. Multiple independent trajectories are sampled per training example to provide diverse rollout data for policy optimization.

The key difference from Tree-GRPO is the rollout strategy: baseline GRPO explores each trajectory independently without sharing computation across related action sequences, requiring approximately 4× the computational budget to achieve comparable exploration diversity.

**Sources:** [README.md:115-119](), [README.md:42-51]()

---

## Core Components

### LLMGenerationManager

The `LLMGenerationManager` class orchestrates the entire chain-based rollout process, managing LLM generation, environment interaction, and state updates.

```mermaid
graph TB
    subgraph "LLMGenerationManager"
        CONFIG["GenerationConfig<br/>max_turns, max_prompt_length<br/>search_url, topk"]
        TOKENIZER["Tokenizer<br/>HuggingFace tokenizer"]
        ACTOR["actor_rollout_wg<br/>vLLM-based inference"]
        TENSOR_HELPER["TensorHelper<br/>Tensor manipulation utilities"]
        
        RUN_LOOP["run_llm_loop()<br/>Main generation loop"]
        EXECUTE["execute_predictions()<br/>Environment step function"]
        SEARCH["batch_search()<br/>Retrieval API call"]
        
        POSTPROCESS["_postprocess_responses()<br/>Parse action tags"]
        UPDATE_ROLLING["_update_rolling_state()<br/>State concatenation"]
        UPDATE_RIGHT["_update_right_side()<br/>Response tracking"]
        COMPOSE["_compose_final_output()<br/>Final tensor assembly"]
    end
    
    CONFIG --> RUN_LOOP
    TOKENIZER --> RUN_LOOP
    ACTOR --> RUN_LOOP
    TENSOR_HELPER --> UPDATE_ROLLING
    
    RUN_LOOP --> POSTPROCESS
    RUN_LOOP --> EXECUTE
    RUN_LOOP --> UPDATE_ROLLING
    RUN_LOOP --> UPDATE_RIGHT
    RUN_LOOP --> COMPOSE
    
    EXECUTE --> SEARCH
```

**Key responsibilities:**
- **State Management**: Maintains rolling state with concatenated prompts, responses, and observations
- **Generation Control**: Calls vLLM-based actor rollout with appropriate batching and GPU padding
- **Environment Interaction**: Executes actions through `execute_predictions()` and processes observations
- **Output Composition**: Assembles final trajectories with proper attention masks and position IDs

**Sources:** [search_r1/llm_agent/generation.py:27-46](), [search_r1/llm_agent/generation.py:225-335]()

---

### GenerationConfig

The `GenerationConfig` dataclass specifies all parameters controlling the rollout process:

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_turns` | int | Maximum ReAct steps before forced termination |
| `max_start_length` | int | Maximum length of initial prompt to preserve |
| `max_prompt_length` | int | Maximum total context length (prompt + responses) |
| `max_response_length` | int | Maximum tokens per LLM generation call |
| `max_obs_length` | int | Maximum tokens per observation from retrieval |
| `num_gpus` | int | Number of GPUs for vLLM inference (affects batching) |
| `no_think_rl` | bool | Whether to exclude thinking tokens from RL (deprecated) |
| `search_url` | str | URL endpoint for retrieval API |
| `topk` | int | Number of documents to retrieve per search |

**Sources:** [search_r1/llm_agent/generation.py:15-25]()

---

## Chain-Based Rollout Process

### Rollout Loop Architecture

The baseline GRPO rollout follows a sequential loop where each trajectory proceeds independently:

```mermaid
sequenceDiagram
    participant Batch as "Training Batch"
    participant Manager as "LLMGenerationManager"
    participant Actor as "actor_rollout_wg<br/>(vLLM)"
    participant Env as "Environment<br/>(execute_predictions)"
    participant Retrieval as "Retrieval Server"
    
    Batch->>Manager: Initial prompts (batch_size)
    Manager->>Manager: Initialize rolling state
    Manager->>Manager: Initialize active_mask (all True)
    
    loop max_turns iterations
        Manager->>Manager: Filter active trajectories
        Manager->>Actor: generate_sequences(active_batch)
        Actor-->>Manager: Generated response tokens
        
        Manager->>Manager: _postprocess_responses()<br/>Parse &lt;search&gt; or &lt;answer&gt; tags
        
        Manager->>Env: execute_predictions(responses)
        
        alt Action is &lt;search&gt;
            Env->>Retrieval: batch_search(queries)
            Retrieval-->>Env: Retrieved documents
            Env-->>Manager: Observation with &lt;information&gt; tags
            Manager->>Manager: active_mask remains True
        else Action is &lt;answer&gt;
            Env-->>Manager: Empty observation
            Manager->>Manager: Set active_mask to False (done)
        else Invalid action
            Env-->>Manager: Error message
            Manager->>Manager: active_mask remains True
        end
        
        Manager->>Manager: _update_rolling_state()<br/>Concatenate response + observation
        Manager->>Manager: _update_right_side()<br/>Track full trajectory
        
        Manager->>Manager: Update statistics:<br/>turns_stats, valid_action_stats
        
        break No active trajectories
            Manager->>Manager: Exit loop early
        end
    end
    
    alt Final generation (active trajectories remain)
        Manager->>Actor: Final generate_sequences()
        Actor-->>Manager: Final responses
        Manager->>Manager: Process without search
    end
    
    Manager->>Manager: _compose_final_output()
    Manager-->>Batch: Complete trajectories with metadata
```

**Sources:** [search_r1/llm_agent/generation.py:225-335]()

---

### State Management

The rollout maintains two primary state representations:

**Rolling State** (`rollings` DataProto):
- Used as input to the LLM for next generation
- Contains: `input_ids`, `attention_mask`, `position_ids`
- Continuously updated by concatenating: previous state + new response + new observation
- Truncated to `max_prompt_length` from the right to fit context window

**Right Side State** (`original_right_side` dict):
- Stores the complete trajectory output
- Contains: `responses`, `responses_with_info_mask`
- The `responses_with_info_mask` version masks observation tokens for reward computation
- Never truncated, accumulates entire rollout

```mermaid
graph LR
    subgraph "State Update Flow"
        PREV["Previous State<br/>(input_ids)"]
        RESP["New Response<br/>(LLM output)"]
        OBS["Observation<br/>(retrieval results)"]
        
        CONCAT["concatenate_with_padding()"]
        MASK["create_attention_mask()"]
        POS["create_position_ids()"]
        
        TRUNC["Truncate to max_prompt_length"]
        
        NEW_ROLL["Updated Rolling State"]
        NEW_RIGHT["Updated Right Side"]
    end
    
    PREV --> CONCAT
    RESP --> CONCAT
    OBS --> CONCAT
    
    CONCAT --> MASK
    MASK --> POS
    POS --> TRUNC
    TRUNC --> NEW_ROLL
    
    RESP --> NEW_RIGHT
    OBS --> NEW_RIGHT
```

**Sources:** [search_r1/llm_agent/generation.py:95-120](), [search_r1/llm_agent/generation.py:147-169]()

---

### Action Parsing and Execution

The system parses LLM outputs for structured actions using regex patterns:

**Action Format:**
- Search: `<search>query text</search>`
- Answer: `<answer>final answer</answer>`

**Parsing Logic:**
```
Pattern: r'<(search|answer)>(.*?)</\1>'
- Extracts action type (search or answer)
- Extracts content between tags
- Invalid format results in penalty observation
```

**Environment Step Function** (`execute_predictions`):

| Action Type | Observation Returned | Done Flag | Search Executed |
|-------------|---------------------|-----------|-----------------|
| `search` | `\n\n<information>{results}</information>\n\n` | False | Yes |
| `answer` | Empty string | True | No |
| Invalid | Error message prompting correction | False | No |
| Inactive (already done) | Empty string | True | No |

**Sources:** [search_r1/llm_agent/generation.py:368-420](), [search_r1/llm_agent/generation.py:422-451]()

---

### Batch Search Integration

Retrieval is performed through HTTP API calls to the retrieval server:

```mermaid
graph TB
    subgraph "Batch Search Flow"
        QUERIES["Search Queries<br/>(extracted from actions)"]
        PAYLOAD["Payload<br/>{queries, topk, return_scores}"]
        API["POST to search_url"]
        
        SERVER["Retrieval Server<br/>(Local or Bing)"]
        
        RESULTS["Search Results<br/>(list of documents)"]
        FORMAT["_passages2string()<br/>Format as numbered docs"]
        OBS["Observation String<br/>Doc 1(Title: ...) text..."]
    end
    
    QUERIES --> PAYLOAD
    PAYLOAD --> API
    API --> SERVER
    SERVER --> RESULTS
    RESULTS --> FORMAT
    FORMAT --> OBS
```

**Document Formatting:**
```
Doc 1(Title: {title}) {text}
Doc 2(Title: {title}) {text}
...
```

**Sources:** [search_r1/llm_agent/generation.py:453-490]()

---

## Training Workflow

### Training Script Execution

The baseline GRPO training is launched via the `train_multihopqa_grpo.sh` script:

```bash
conda activate treegrpo
bash train_multihopqa_grpo.sh
```

This script:
1. Activates the `treegrpo` conda environment
2. Configures model path (e.g., Qwen2.5-3b)
3. Sets data paths for multi-hop QA datasets
4. Specifies rollout parameters via Hydra configuration
5. Launches distributed training using the veRL framework

**Sources:** [README.md:115-119]()

---

### Rollout Budget Comparison

A critical difference between baseline GRPO and Tree-GRPO is computational cost:

| Method | Trajectories per Example | Rollout Budget | Exploration Strategy |
|--------|-------------------------|----------------|---------------------|
| Baseline GRPO | 4 independent chains | 4× | Each chain explored independently |
| Tree-GRPO | 1 tree (m initial + n×l expansions) | 1× | Shared computation via tree structure |

**Baseline GRPO Approach:**
- Generate 4 complete trajectories independently
- Each trajectory: full context processing from scratch
- Total tokens processed ≈ 4 × (avg trajectory length)
- Provides diversity through independent sampling

**Tree-GRPO Advantage:**
- Generates 1 tree with shared prefixes
- Nodes share parent context computation
- Total tokens processed ≈ 1 × (tree total tokens)
- Provides diversity through tree branching

**Sources:** [README.md:42-51]()

---

## Output Structure

### Final DataProto Format

The `_compose_final_output()` method assembles the complete rollout output:

```mermaid
graph TB
    subgraph "Final Output Composition"
        LEFT["Left Side<br/>(original prompt)"]
        RIGHT["Right Side<br/>(full responses + obs)"]
        
        INPUT_IDS["input_ids<br/>= concat(prompt, responses)"]
        ATT_MASK["attention_mask<br/>= create_attention_mask(input_ids)"]
        INFO_MASK["info_mask<br/>= mask for observations"]
        POS_IDS["position_ids<br/>= create_position_ids(attention_mask)"]
        
        META["meta_info<br/>{turns_stats, active_mask,<br/>valid_action_stats, valid_search_stats}"]
        
        OUTPUT["DataProto Output<br/>Ready for reward computation"]
    end
    
    LEFT --> INPUT_IDS
    RIGHT --> INPUT_IDS
    INPUT_IDS --> ATT_MASK
    ATT_MASK --> POS_IDS
    RIGHT --> INFO_MASK
    
    INPUT_IDS --> OUTPUT
    ATT_MASK --> OUTPUT
    INFO_MASK --> OUTPUT
    POS_IDS --> OUTPUT
    META --> OUTPUT
```

**Key Tensors:**

| Tensor | Shape | Description |
|--------|-------|-------------|
| `prompts` | `[batch_size, prompt_len]` | Original input prompts |
| `responses` | `[batch_size, response_len]` | Full trajectory without observations |
| `responses_with_info_mask` | `[batch_size, response_len]` | Trajectory with observations masked as padding |
| `input_ids` | `[batch_size, total_len]` | Concatenated prompt + responses |
| `attention_mask` | `[batch_size, total_len]` | Attention mask (1 for real tokens, 0 for padding) |
| `info_mask` | `[batch_size, total_len]` | Mask with observations set to padding |
| `position_ids` | `[batch_size, total_len]` | Position indices for attention |

**Metadata Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `turns_stats` | List[int] | Number of turns per trajectory |
| `active_mask` | List[bool] | Whether trajectory completed successfully |
| `valid_action_stats` | List[int] | Count of valid actions per trajectory |
| `valid_search_stats` | List[int] | Count of search actions per trajectory |

**Sources:** [search_r1/llm_agent/generation.py:336-366]()

---

## GPU Batching Optimization

### Multi-GPU Padding

The `_generate_with_gpu_padding()` method handles distributed inference requirements:

```mermaid
graph TB
    subgraph "GPU Padding Logic"
        INPUT["Input Batch<br/>(batch_size)"]
        
        CHECK{"batch_size % num_gpus == 0?"}
        
        DIRECT["Direct Generation<br/>No padding needed"]
        
        PAD_CALC["Calculate padding_size<br/>= num_gpus - remainder"]
        PAD_ADD["Add first sequence × padding_size"]
        
        GEN["actor_rollout_wg.generate_sequences()"]
        
        TRIM["Remove padding from output"]
        
        OUTPUT["Trimmed Output<br/>(original batch_size)"]
    end
    
    INPUT --> CHECK
    CHECK -->|Yes| DIRECT
    CHECK -->|No| PAD_CALC
    PAD_CALC --> PAD_ADD
    PAD_ADD --> GEN
    DIRECT --> GEN
    GEN --> TRIM
    TRIM --> OUTPUT
```

**Rationale:** vLLM requires batch sizes divisible by the number of GPUs for efficient parallel processing. Padding ensures uniform distribution across devices.

**Sources:** [search_r1/llm_agent/generation.py:174-223]()

---

## Integration with veRL Framework

The baseline GRPO training integrates with the veRL (Volcano Engine Reinforcement Learning) framework:

```mermaid
graph TB
    subgraph "veRL Integration"
        DATA["Training Data<br/>(parquet files)"]
        
        MANAGER["LLMGenerationManager<br/>(this module)"]
        
        ACTOR["ActorRolloutRefWorker<br/>vLLM inference backend"]
        CRITIC["CriticWorker<br/>Value estimation"]
        
        REWARD["RewardManager<br/>Score computation"]
        
        TRAINER["RayPPOTrainer<br/>Policy optimization"]
        
        CKPT["Checkpoints<br/>(FSDP/Megatron format)"]
    end
    
    DATA --> TRAINER
    TRAINER --> MANAGER
    MANAGER --> ACTOR
    ACTOR --> MANAGER
    MANAGER --> REWARD
    REWARD --> TRAINER
    TRAINER --> CRITIC
    TRAINER --> CKPT
```

**Key Components:**
- **ActorRolloutRefWorker**: Wraps vLLM for efficient LLM inference
- **RewardManager**: Computes rewards based on answer correctness and format
- **RayPPOTrainer**: Orchestrates distributed RL training with Ray
- **DataProto**: veRL's unified data structure for batch processing

**Sources:** [search_r1/llm_agent/generation.py:493-663]()

---

## Comparison with Tree-GRPO

### Architectural Differences

```mermaid
graph TB
    subgraph "Baseline GRPO"
        GRPO_DATA["Training Example"]
        
        GRPO_C1["Chain 1<br/>(independent)"]
        GRPO_C2["Chain 2<br/>(independent)"]
        GRPO_C3["Chain 3<br/>(independent)"]
        GRPO_C4["Chain 4<br/>(independent)"]
        
        GRPO_OUT["4 Complete Trajectories"]
    end
    
    subgraph "Tree-GRPO"
        TREE_DATA["Training Example"]
        
        TREE_ROOT["Root Node"]
        TREE_L1A["Node 1.1"]
        TREE_L1B["Node 1.2"]
        TREE_L2A["Node 2.1"]
        TREE_L2B["Node 2.2"]
        TREE_L2C["Node 2.3"]
        
        TREE_OUT["Tree Structure<br/>with shared prefixes"]
    end
    
    GRPO_DATA --> GRPO_C1
    GRPO_DATA --> GRPO_C2
    GRPO_DATA --> GRPO_C3
    GRPO_DATA --> GRPO_C4
    
    GRPO_C1 --> GRPO_OUT
    GRPO_C2 --> GRPO_OUT
    GRPO_C3 --> GRPO_OUT
    GRPO_C4 --> GRPO_OUT
    
    TREE_DATA --> TREE_ROOT
    TREE_ROOT --> TREE_L1A
    TREE_ROOT --> TREE_L1B
    TREE_L1A --> TREE_L2A
    TREE_L1A --> TREE_L2B
    TREE_L1B --> TREE_L2C
    
    TREE_L2A --> TREE_OUT
    TREE_L2B --> TREE_OUT
    TREE_L2C --> TREE_OUT
```

### Performance Characteristics

| Aspect | Baseline GRPO | Tree-GRPO |
|--------|---------------|-----------|
| **Rollout Strategy** | Independent chains | Tree-based expansion |
| **Computation Sharing** | None (4× budget) | Shared prefixes (1× budget) |
| **Exploration** | Random diverse sampling | Systematic tree search |
| **Reward Signal** | Chain-level rewards | Differential tree-based rewards |
| **Code Location** | `generation.py` | `generation_ts.py` |
| **Manager Class** | `LLMGenerationManager` | `LLMGenerationTreeSearchManager` |

**When to Use Baseline GRPO:**
- Simpler implementation and debugging
- Baseline for comparison experiments
- Scenarios where compute budget is not constrained

**When to Use Tree-GRPO:**
- Production deployments with limited compute
- Research on process supervision signals
- Scenarios requiring efficient exploration

**Sources:** [README.md:42-51](), [README.md:127-140]()

---

## Configuration Example

Typical configuration for baseline GRPO training on multi-hop QA:

```python
GenerationConfig(
    max_turns=4,              # Up to 4 search operations
    max_start_length=2048,    # Preserve 2K tokens from prompt
    max_prompt_length=4096,   # Total context window
    max_response_length=500,  # Max tokens per LLM call
    max_obs_length=500,       # Max tokens per observation
    num_gpus=2,               # vLLM distributed across 2 GPUs
    no_think_rl=False,        # Include thinking tokens
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,                   # Retrieve top-3 documents
)
```

**Sources:** [search_r1/llm_agent/generation.py:558-568]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh](scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh)
- [scripts/merge_ckpt/model_merger.py](scripts/merge_ckpt/model_merger.py)

</details>



## Purpose and Scope

The Model Management system handles conversion of distributed training checkpoints from the veRL framework into standard Hugging Face format. After training with Tree-GRPO or baseline GRPO (see [Core Algorithms](#3)), models are saved as distributed checkpoints using either FSDP or Megatron backends. This module provides utilities to merge these sharded checkpoints into a single deployable Hugging Face model.

For information about the training workflows that generate these checkpoints, see [Training Workflows](#6). For details on the specific training backends, see [Backend Support](#7.2).

**Sources:** [scripts/merge_ckpt/model_merger.py:15-37]()

---

## System Overview

The checkpoint conversion pipeline transforms distributed training checkpoints into production-ready Hugging Face models through three main stages:

1. **Shard Loading**: Load checkpoint files from multiple training ranks
2. **Tensor Merging**: Reconstruct full tensors from sharded/replicated pieces based on placement strategy
3. **Format Conversion**: Map parameter names from backend-specific conventions to Hugging Face naming

The system supports two distributed training backends (FSDP and Megatron) with different sharding strategies, but both produce standard Hugging Face outputs compatible with the Transformers library.

**Sources:** [scripts/merge_ckpt/model_merger.py:1-661]()

---

## Checkpoint Conversion Pipeline

```mermaid
flowchart TB
    subgraph Input["Distributed Checkpoints"]
        FSDP_SHARDS["FSDP Shards<br/>model_world_size_N_rank_M.pt"]
        MEG_SHARDS["Megatron Shards<br/>mp_rank_TP_PP/model.pt"]
    end
    
    subgraph Merger["Model Merger CLI"]
        CONFIG["ModelMergerConfig<br/>--backend, --local_dir, --target_dir"]
        BASE["BaseModelMerger<br/>Abstract base class"]
        FSDP_MERGER["FSDPModelMerger<br/>Handle FSDP DTensor format"]
        MEG_MERGER["MegatronModelMerger<br/>Handle Megatron TP/PP format"]
    end
    
    subgraph Loading["Shard Loading Phase"]
        FSDP_LOAD["ThreadPoolExecutor<br/>Load all rank files in parallel"]
        MEG_LOAD["ThreadPoolExecutor<br/>Load TP × PP shards"]
    end
    
    subgraph Merging["Tensor Merging Phase"]
        DTENSOR["DTensor Placement Analysis<br/>Shard/Replicate/Partial"]
        TP_MERGE["TP Merge Logic<br/>QKV split, gate_up split"]
        PP_MERGE["PP Merge Logic<br/>Layer number adjustment"]
    end
    
    subgraph Conversion["Name Conversion Phase"]
        PARAMS_MAP["params_mapping dict<br/>Megatron → HF names"]
        STATE_DICT["Merged state_dict<br/>HF parameter names"]
    end
    
    subgraph Output["Hugging Face Model"]
        MODEL_SAVE["save_pretrained()<br/>model.safetensors"]
        TOK_SAVE["save_pretrained()<br/>tokenizer files"]
        PROC_SAVE["save_pretrained()<br/>processor files"]
        HF_UPLOAD["Optional: upload_folder()<br/>to Hugging Face Hub"]
    end
    
    FSDP_SHARDS --> CONFIG
    MEG_SHARDS --> CONFIG
    CONFIG --> BASE
    BASE --> FSDP_MERGER
    BASE --> MEG_MERGER
    
    FSDP_MERGER --> FSDP_LOAD
    MEG_MERGER --> MEG_LOAD
    
    FSDP_LOAD --> DTENSOR
    MEG_LOAD --> TP_MERGE
    
    DTENSOR --> STATE_DICT
    TP_MERGE --> PP_MERGE
    PP_MERGE --> PARAMS_MAP
    PARAMS_MAP --> STATE_DICT
    
    STATE_DICT --> MODEL_SAVE
    STATE_DICT --> TOK_SAVE
    STATE_DICT --> PROC_SAVE
    
    MODEL_SAVE --> HF_UPLOAD
    TOK_SAVE --> HF_UPLOAD
    PROC_SAVE --> HF_UPLOAD
```

**Sources:** [scripts/merge_ckpt/model_merger.py:74-163](), [scripts/merge_ckpt/model_merger.py:284-305](), [scripts/merge_ckpt/model_merger.py:543-563]()

---

## Configuration and Base Classes

### ModelMergerConfig

The `ModelMergerConfig` dataclass defines all parameters for checkpoint conversion:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `operation` | str | Yes | Either `"merge"` or `"test"` |
| `backend` | str | Yes | Either `"fsdp"` or `"megatron"` |
| `local_dir` | str | Yes | Path to distributed checkpoint directory |
| `hf_model_config_path` | str | Yes | Path to original HF model config |
| `target_dir` | str | No | Output directory for merged model (default: `"tmp"`) |
| `hf_upload_path` | str | No | Hugging Face Hub repository ID for upload |
| `private` | bool | No | Whether to create private HF repository |
| `test_hf_dir` | str | No | Reference HF model directory for testing |
| `tie_word_embedding` | bool | No | Whether to tie embedding weights (Megatron only) |
| `is_value_model` | bool | No | Whether model is a value model (Megatron only) |

The config automatically determines `hf_upload` flag based on whether `hf_upload_path` is provided during a merge operation.

**Sources:** [scripts/merge_ckpt/model_merger.py:74-95]()

### BaseModelMerger

The `BaseModelMerger` abstract class provides shared functionality for both FSDP and Megatron backends:

```mermaid
classDiagram
    class BaseModelMerger {
        <<abstract>>
        +ModelMergerConfig config
        +str hf_model_config_path
        +PretrainedConfig model_config
        +__init__(config)
        +get_transformers_auto_model_class()
        +patch_model_generation_config(model)
        +save_hf_model_and_tokenizer(state_dict)
        +upload_to_huggingface()
        +merge_and_save()* 
    }
    
    class FSDPModelMerger {
        +_get_world_size() int
        +_load_rank_zero_state_dict(world_size) dict
        +_extract_device_mesh_info(state_dict, world_size) tuple
        +_calculate_shard_configuration(mesh, mesh_dim_names) tuple
        +_merge_by_placement(tensors, placement) Tensor
        +_load_and_merge_state_dicts(...) dict
        +merge_and_save()
        +_test_state_dict(state_dict)
    }
    
    class MegatronModelMerger {
        +dict params_mapping
        +_get_tp_pp_rank_from_sharded_dir(sharded_dir) tuple
        +_check_megatron_checkpoint_path(model_path) tuple
        +_merge_across_tp(key, tp_data, config, tp_size, is_value_model) Tensor
        +_load_state_dicts(model_ckpt_path, sharded_dirs, tp_size, pp_size) list
        +_check_megatron_state_key(key) bool
        +_merge_state_dicts(...) dict
        +_replace_name(megatron_name, name_mapping) str
        +merge_and_save()
        +_test_state_dict(state_dict)
    }
    
    BaseModelMerger <|-- FSDPModelMerger
    BaseModelMerger <|-- MegatronModelMerger
```

The base class handles:
- Loading model configuration from checkpoint directory
- Determining the correct AutoModel class (CausalLM, TokenClassification, Vision2Seq)
- Patching generation config to match pretrained model
- Saving merged state_dict as HF model with tokenizer/processor
- Optional upload to Hugging Face Hub

**Sources:** [scripts/merge_ckpt/model_merger.py:97-163]()

---

## FSDP Checkpoint Conversion

### FSDP Checkpoint Structure

FSDP checkpoints consist of multiple files named `model_world_size_N_rank_M.pt` where:
- `N` is the total number of training ranks (world size)
- `M` is the specific rank ID (0 to N-1)

Each checkpoint file contains a state dictionary where tensors may be stored as `DTensor` objects encoding sharding information through:
- `device_mesh`: The multi-dimensional device mesh (e.g., `[8]` for FSDP-only, `[2, 4]` for DDP+FSDP)
- `mesh_dim_names`: Names for each mesh dimension (e.g., `("fsdp",)` or `("ddp", "fsdp")`)
- `placements`: Tuple of placement strategies per dimension (Shard/Replicate/Partial)

**Sources:** [scripts/merge_ckpt/model_merger.py:165-196]()

### FSDP Merging Algorithm

The FSDP merger follows this sequence:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Merger as FSDPModelMerger
    participant Loader as ThreadPoolExecutor
    participant Analyzer as DTensor Analyzer
    participant Builder as State Dict Builder
    participant Saver as HF Saver
    
    CLI->>Merger: Initialize with config
    Merger->>Merger: _get_world_size()
    Note over Merger: Parse "model_world_size_8_rank_0.pt"<br/>to extract world_size=8
    
    Merger->>Merger: _load_rank_zero_state_dict(8)
    Note over Merger: Load rank 0 to inspect structure
    
    Merger->>Analyzer: _extract_device_mesh_info(state_dict, 8)
    Analyzer-->>Merger: mesh=[8], mesh_dim_names=("fsdp",)
    
    Merger->>Merger: _calculate_shard_configuration(mesh, names)
    Note over Merger: total_shards=8, mesh_shape=(8,)
    
    Merger->>Loader: _load_and_merge_state_dicts(8, 8, (8,), ("fsdp",))
    
    loop For each rank 0..7
        Loader->>Loader: process_one_shard(rank)
        Note over Loader: Load model_world_size_8_rank_M.pt
    end
    
    Loader->>Builder: Merge tensors by placement
    
    loop For each parameter key
        alt DTensor with Shard placement
            Builder->>Builder: torch.cat along shard dim
        else DTensor with Replicate placement
            Builder->>Builder: Take first replica
        else Non-DTensor
            Builder->>Builder: torch.cat along dim 0
        end
    end
    
    Builder-->>Merger: merged_state_dict
    
    Merger->>Saver: save_hf_model_and_tokenizer(state_dict)
    Saver->>Saver: AutoModelForCausalLM.save_pretrained()
    Saver->>Saver: tokenizer.save_pretrained()
```

**Key Methods:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `_get_world_size()` | Parse world size from checkpoint filenames | [166-173]() |
| `_extract_device_mesh_info()` | Extract sharding info from DTensor | [178-196]() |
| `_calculate_shard_configuration()` | Compute total shards and mesh shape | [198-210]() |
| `_merge_by_placement()` | Merge tensors based on placement type | [212-221]() |
| `_load_and_merge_state_dicts()` | Parallel load and merge all shards | [223-282]() |

The merging logic at [scripts/merge_ckpt/model_merger.py:264-281]() handles three placement types:
- **Shard**: Concatenate along the shard dimension
- **Replicate**: Use only the first copy
- **Partial**: Not yet implemented

**Sources:** [scripts/merge_ckpt/model_merger.py:165-335]()

---

## Megatron Checkpoint Conversion

### Megatron Checkpoint Structure

Megatron checkpoints use a directory-based structure:
```
checkpoint_dir/
├── mp_rank_00_000/model.pt    # TP rank 0, PP rank 0
├── mp_rank_01_000/model.pt    # TP rank 1, PP rank 0
├── mp_rank_00_001/model.pt    # TP rank 0, PP rank 1
└── mp_rank_01_001/model.pt    # TP rank 1, PP rank 1
```

The directory naming pattern is `mp_rank_TP_PP` where:
- `TP` is the tensor parallel rank (2 digits)
- `PP` is the pipeline parallel rank (3 digits)

Each `model.pt` contains a list of state dictionaries (one per virtual pipeline parallel stage).

**Sources:** [scripts/merge_ckpt/model_merger.py:381-408]()

### Parameter Name Mapping

Megatron uses different naming conventions than Hugging Face. The `MegatronModelMerger` maintains a `params_mapping` dictionary to convert names:

| Megatron Name | Hugging Face Name | Component |
|---------------|-------------------|-----------|
| `embedding.word_embeddings` | `model.embed_tokens` | Word embeddings |
| `self_attention.linear_qkv` | `self_attn.qkv_proj` | Attention QKV projection |
| `self_attention.linear_proj` | `self_attn.o_proj` | Attention output projection |
| `self_attention.q_layernorm` | `self_attn.q_norm` | Query layer norm |
| `self_attention.k_layernorm` | `self_attn.k_norm` | Key layer norm |
| `mlp.linear_fc1` | `mlp.gate_up_proj` | MLP gate+up projection |
| `mlp.linear_fc2` | `mlp.down_proj` | MLP down projection |
| `final_layernorm` | `norm` | Final layer norm |
| `output_layer` | `lm_head` | Language model head |

The mapper also handles MoE-specific parameters like `mlp.router` → `mlp.gate` and MLA (Multi-head Latent Attention) projections.

**Sources:** [scripts/merge_ckpt/model_merger.py:344-379]()

### Tensor Parallel Merging

The `_merge_across_tp()` method at [scripts/merge_ckpt/model_merger.py:410-457]() implements special logic for different parameter types:

**QKV Projection Handling:**
```mermaid
graph LR
    subgraph TP0["TP Rank 0"]
        QKV0["QKV tensor"]
        Q0["Q groups 0-1"]
        K0["K groups 0-1"]
        V0["V groups 0-1"]
    end
    
    subgraph TP1["TP Rank 1"]
        QKV1["QKV tensor"]
        Q1["Q groups 2-3"]
        K1["K groups 2-3"]
        V1["V groups 2-3"]
    end
    
    subgraph Merged["Merged Output"]
        Q_ALL["Q: [Q0, Q1]"]
        K_ALL["K: [K0, K1]"]
        V_ALL["V: [V0, V1]"]
    end
    
    QKV0 --> Q0
    QKV0 --> K0
    QKV0 --> V0
    QKV1 --> Q1
    QKV1 --> K1
    QKV1 --> V1
    
    Q0 --> Q_ALL
    Q1 --> Q_ALL
    K0 --> K_ALL
    K1 --> K_ALL
    V0 --> V_ALL
    V1 --> V_ALL
```

For GQA (Grouped Query Attention), the QKV tensor is chunked per query group, then split into Q/K/V components before concatenation.

**Gate-Up Projection Handling:**
```mermaid
graph LR
    subgraph TP_Ranks["TP Ranks"]
        GATE_UP0["gate_up rank 0<br/>[gate0, up0]"]
        GATE_UP1["gate_up rank 1<br/>[gate1, up1]"]
    end
    
    subgraph Split["Split Each"]
        GATE0["gate0"]
        UP0["up0"]
        GATE1["gate1"]
        UP1["up1"]
    end
    
    subgraph Concat["Concatenate"]
        GATE_MERGED["gate = cat([gate0, gate1])"]
        UP_MERGED["up = cat([up0, up1])"]
    end
    
    GATE_UP0 --> GATE0
    GATE_UP0 --> UP0
    GATE_UP1 --> GATE1
    GATE_UP1 --> UP1
    
    GATE0 --> GATE_MERGED
    GATE1 --> GATE_MERGED
    UP0 --> UP_MERGED
    UP1 --> UP_MERGED
```

**General Tensor Handling:**
- **Column-parallel** (e.g., `linear_fc1`, `linear_qkv`): Concatenate along dim 0 (output dimension)
- **Row-parallel** (e.g., `linear_fc2`, `linear_proj`): Concatenate along dim 1 (input dimension)
- **Replicated** (e.g., layer norms, router, value model output): Take from rank 0 only

**Sources:** [scripts/merge_ckpt/model_merger.py:410-457]()

### Pipeline Parallel Merging

Pipeline parallelism splits model layers across ranks. The `_merge_state_dicts()` method at [scripts/merge_ckpt/model_merger.py:495-541]() handles layer number adjustment:

```python
# Pseudo-code from the implementation
layers_cum = 0  # Cumulative layer count
for vpp_rank in range(vpp_size):
    for pp_rank in range(pp_size):
        layers_handled = 0
        for key in state_dict_keys:
            if "model.layers." in hf_name:
                local_layer_no = extract_layer_number(hf_name)
                global_layer_no = local_layer_no + layers_cum
                hf_name = replace_layer_number(hf_name, global_layer_no)
                layers_handled = max(local_layer_no, layers_handled)
        layers_cum += layers_handled + 1
```

This ensures layers from different PP ranks get sequential global layer numbers in the merged model.

**Sources:** [scripts/merge_ckpt/model_merger.py:495-541]()

---

## Command-Line Interface

The model merger provides a comprehensive CLI with two subcommands:

### Merge Operation

Convert and save distributed checkpoints to Hugging Face format:

**FSDP Example:**
```bash
python scripts/merge_ckpt/model_merger.py merge \
    --backend fsdp \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --target_dir /path/to/output_hf_model
```

**Megatron Example:**
```bash
python scripts/merge_ckpt/model_merger.py merge \
    --backend megatron \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --target_dir /path/to/output_hf_model \
    --tie-word-embedding
```

**With Hugging Face Hub Upload:**
```bash
python scripts/merge_ckpt/model_merger.py merge \
    --backend fsdp \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --target_dir /path/to/output_hf_model \
    --hf_upload_path username/model-name \
    --private
```

### Test Operation

Validate merged checkpoints against a reference Hugging Face model:

```bash
python scripts/merge_ckpt/model_merger.py test \
    --backend fsdp \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --test_hf_dir /path/to/reference_hf_model
```

The test operation loads the reference model and performs:
- Key presence validation (no missing or extra keys)
- Shape matching for all parameters
- Dtype consistency checks
- Numerical closeness assertion (atol=1e-6, rtol=1e-6 for FSDP; atol=1e-2, rtol=5e-2 for Megatron)

**Sources:** [scripts/merge_ckpt/model_merger.py:598-661](), [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh:1-5]()

### CLI Arguments Reference

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `operation` | Yes | - | `merge` or `test` |
| `--backend` | Yes | - | `fsdp` or `megatron` |
| `--local_dir` | Yes | - | Path to distributed checkpoint |
| `--target_dir` | Merge only | `"tmp"` | Output directory for merged model |
| `--hf_upload_path` | No | None | HF Hub repository ID |
| `--private` | No | False | Create private HF repository |
| `--test_hf_dir` | Test only | - | Reference HF model for validation |
| `--tie-word-embedding` | No | False | Tie embedding weights (Megatron) |
| `--is-value-model` | No | False | Model is value model (Megatron) |
| `--hf_model_path` | No | None | Deprecated; config auto-loaded from checkpoint |

**Sources:** [scripts/merge_ckpt/model_merger.py:598-648]()

---

## Checkpoint Directory Structure

The veRL framework saves checkpoints with the following structure:

```
experiment_name/
└── actor/
    └── global_step_N/
        ├── config.json                          # HF model config
        ├── tokenizer_config.json                # Tokenizer config
        ├── tokenizer.json                       # Tokenizer vocabulary
        ├── model_world_size_8_rank_0.pt         # FSDP shard 0 (if FSDP)
        ├── model_world_size_8_rank_1.pt         # FSDP shard 1
        ├── ...
        └── model_world_size_8_rank_7.pt         # FSDP shard 7
        
        OR
        
        ├── model/                               # Megatron checkpoints (if Megatron)
        │   ├── mp_rank_00_000/
        │   │   └── model.pt
        │   ├── mp_rank_01_000/
        │   │   └── model.pt
        │   └── ...
        └── hf_config/                           # HF config directory
            ├── config.json
            └── tokenizer files
```

The merger automatically detects the backend based on directory structure:
- Presence of `model_world_size_*_rank_*.pt` files → FSDP backend
- Presence of `model/mp_rank_*/model.pt` files → Megatron backend

Configuration files (model config, tokenizer) are saved alongside checkpoints, eliminating the need for `--hf_model_path` in most cases.

**Sources:** [scripts/merge_ckpt/model_merger.py:102-105](), [scripts/merge_ckpt/model_merger.py:337-342]()

---

## Performance Optimizations

### Parallel Shard Loading

Both FSDP and Megatron mergers use `ThreadPoolExecutor` for parallel checkpoint loading:

```python
with ThreadPoolExecutor(max_workers=min(32, os.cpu_count())) as executor:
    futures = [executor.submit(process_one_shard, rank, ...) for rank in range(total_shards)]
    for future in tqdm(futures, desc=f"Loading {total_shards} shards", total=total_shards):
        future.result()
```

This parallelizes I/O operations across up to 32 worker threads, significantly reducing loading time for large checkpoints.

**Sources:** [scripts/merge_ckpt/model_merger.py:232-235](), [scripts/merge_ckpt/model_merger.py:468-471]()

### Memory Management

The merger implements several memory optimization strategies:

1. **In-place state dict deletion**: After merging tensors from each rank, the original rank state dict is deleted with `.pop(key)` to free memory immediately ([scripts/merge_ckpt/model_merger.py:245]())

2. **List deletion after merging**: The full `model_state_dict_lst` is deleted after tensor merging completes ([scripts/merge_ckpt/model_merger.py:261](), [scripts/merge_ckpt/model_merger.py:552]())

3. **Empty weights initialization**: Uses `accelerate.init_empty_weights()` context to create model structure without allocating memory, then loads merged weights ([scripts/merge_ckpt/model_merger.py:134-136]())

4. **BFloat16 conversion during load**: Tensors are converted to `bfloat16` during loading rather than after merging to reduce peak memory usage ([scripts/merge_ckpt/model_merger.py:247](), [scripts/merge_ckpt/model_merger.py:259]())

**Sources:** [scripts/merge_ckpt/model_merger.py:132-142](), [scripts/merge_ckpt/model_merger.py:223-282]()

---

## Error Handling and Validation

### FSDP Validation

The FSDP merger performs several validation checks:

1. **World size detection**: Fails if no `model_world_size_*_rank_0.pt` file exists ([scripts/merge_ckpt/model_merger.py:172-173]())

2. **Mesh dimension support**: Asserts that `mesh_dim_names` is either `("fsdp",)` or `("ddp", "fsdp")` ([scripts/merge_ckpt/model_merger.py:200]())

3. **Placement type support**: Raises `NotImplementedError` for partial placements and FSDP+TP combinations ([scripts/merge_ckpt/model_merger.py:217](), [scripts/merge_ckpt/model_merger.py:278]())

**Sources:** [scripts/merge_ckpt/model_merger.py:165-335]()

### Megatron Validation

The Megatron merger validates:

1. **Checkpoint structure**: Verifies `model.pt` exists in each sharded directory ([scripts/merge_ckpt/model_merger.py:404]())

2. **Key naming conventions**: Ensures keys start with `decoder/embedding/output_layer` rather than `model.` ([scripts/merge_ckpt/model_merger.py:482-493]())

3. **Name mapping completeness**: Asserts that all parameter names can be converted to HF format ([scripts/merge_ckpt/model_merger.py:513]())

4. **Test reference matching**: During test operation, validates that merged model exactly matches reference model structure and values ([scripts/merge_ckpt/model_merger.py:565-584]())

**Sources:** [scripts/merge_ckpt/model_merger.py:395-408](), [scripts/merge_ckpt/model_merger.py:475-493](), [scripts/merge_ckpt/model_merger.py:565-584]()

---

## Integration with Training Workflows

The model merger integrates with the overall Tree-GRPO training pipeline at the checkpoint export stage:

```mermaid
graph TB
    subgraph Training["RL Training (veRL)"]
        CONFIG["Training Config<br/>fsdp or megatron backend"]
        TRAIN["Tree-GRPO Training Loop"]
        SAVE["Checkpoint Save<br/>FSDPCheckpointManager or<br/>MegatronCheckpointManager"]
    end
    
    subgraph Checkpoints["Distributed Checkpoints"]
        ACTOR["actor/global_step_N/<br/>sharded model files"]
        CRITIC["critic/global_step_N/<br/>sharded model files"]
    end
    
    subgraph Conversion["Model Merger"]
        MERGE_SCRIPT["convert_checkpoint_from_verl_to_hf.sh"]
        MERGER["model_merger.py merge"]
    end
    
    subgraph Output["HF Models"]
        ACTOR_HF["actor_hf/<br/>pytorch_model.bin<br/>config.json<br/>tokenizer files"]
        UPLOAD["Optional: HF Hub Upload"]
    end
    
    subgraph Deployment["Model Deployment"]
        INFERENCE["Inference with<br/>transformers.AutoModelForCausalLM"]
        EVAL["Evaluation Scripts"]
    end
    
    CONFIG --> TRAIN
    TRAIN --> SAVE
    SAVE --> ACTOR
    SAVE --> CRITIC
    
    ACTOR --> MERGE_SCRIPT
    MERGE_SCRIPT --> MERGER
    MERGER --> ACTOR_HF
    ACTOR_HF --> UPLOAD
    ACTOR_HF --> INFERENCE
    ACTOR_HF --> EVAL
```

After training completes (see [Tree-GRPO Training](#6.1) or [Baseline GRPO Training](#6.2)), checkpoints are saved in distributed format. The merger converts these to standard HF format for:
- Inference with standard Transformers pipelines
- Evaluation on downstream tasks
- Sharing via Hugging Face Hub
- Further fine-tuning with other frameworks

**Sources:** [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh:1-5](), [scripts/merge_ckpt/model_merger.py:1-661]()

---

# Page: Checkpoint Conversion

# Checkpoint Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh](scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh)
- [scripts/merge_ckpt/model_merger.py](scripts/merge_ckpt/model_merger.py)

</details>



## Purpose and Scope

This document describes the checkpoint conversion system for transforming veRL distributed training checkpoints into standard Hugging Face format. After training with Tree-GRPO or baseline GRPO (see [Tree-GRPO Training](#6.1) and [Baseline GRPO Training](#6.2)), the resulting model weights are stored in distributed formats (FSDP or Megatron) that are not directly compatible with standard Hugging Face inference pipelines. This conversion process merges sharded checkpoints and converts naming conventions to produce deployment-ready models.

For information about the underlying distributed training backends and checkpoint structure, see [Backend Support](#7.2).

**Sources:** [scripts/merge_ckpt/model_merger.py:1-37]()

## System Architecture

The checkpoint conversion system consists of two main components: a command-line wrapper script and a Python module implementing backend-specific merge logic.

```mermaid
graph TB
    subgraph "User Interface"
        SHELL["convert_checkpoint_from_verl_to_hf.sh"]
    end
    
    subgraph "Core Conversion Module"
        MERGER["model_merger.py"]
        CONFIG["ModelMergerConfig"]
        BASE["BaseModelMerger"]
    end
    
    subgraph "Backend Implementations"
        FSDP["FSDPModelMerger"]
        MEGATRON["MegatronModelMerger"]
    end
    
    subgraph "Input Checkpoints"
        FSDP_CKPT["FSDP Shards<br/>model_world_size_N_rank_M.pt"]
        MEG_CKPT["Megatron Shards<br/>mp_rank_XX/model.pt"]
    end
    
    subgraph "Output"
        HF_MODEL["Hugging Face Model<br/>pytorch_model.bin<br/>config.json<br/>tokenizer files"]
        HF_HUB["Hugging Face Hub<br/>(optional upload)"]
    end
    
    SHELL --> MERGER
    MERGER --> CONFIG
    CONFIG --> BASE
    BASE --> FSDP
    BASE --> MEGATRON
    
    FSDP_CKPT --> FSDP
    MEG_CKPT --> MEGATRON
    
    FSDP --> HF_MODEL
    MEGATRON --> HF_MODEL
    
    HF_MODEL --> HF_HUB
```

**Sources:** [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh:1-5](), [scripts/merge_ckpt/model_merger.py:74-95](), [scripts/merge_ckpt/model_merger.py:97-116]()

## Conversion Process Flow

The checkpoint conversion operates in distinct phases depending on the distributed training backend used during RL training.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "model_merger.py CLI"
    participant Config as "ModelMergerConfig"
    participant Merger as "Backend Merger"
    participant Loader as "Checkpoint Loader"
    participant Combiner as "Tensor Combiner"
    participant HF as "HF Model Saver"
    
    User->>CLI: python model_merger.py merge --backend [fsdp|megatron]
    CLI->>Config: Parse arguments
    Config->>Merger: Initialize FSDPModelMerger or MegatronModelMerger
    
    Merger->>Loader: Determine world_size/tp_size/pp_size
    Loader-->>Merger: Sharding configuration
    
    Merger->>Loader: Load all checkpoint shards in parallel
    Loader-->>Merger: List of state_dicts
    
    Merger->>Combiner: Merge tensors based on placement
    Combiner->>Combiner: Concatenate sharded dimensions
    Combiner-->>Merger: Unified state_dict
    
    Merger->>Merger: Convert parameter names to HF format
    
    Merger->>HF: save_hf_model_and_tokenizer()
    HF->>HF: Create empty model from config
    HF->>HF: Load merged state_dict
    HF->>HF: Save model, tokenizer, processor
    HF-->>User: Saved to target_dir
    
    opt Upload to Hub
        User->>Merger: --hf_upload_path specified
        Merger->>HF: upload_to_huggingface()
        HF-->>User: Uploaded to HF Hub
    end
```

**Sources:** [scripts/merge_ckpt/model_merger.py:160-162](), [scripts/merge_ckpt/model_merger.py:284-305](), [scripts/merge_ckpt/model_merger.py:543-563]()

## Command-Line Interface

The `model_merger.py` script provides two operations: `merge` (conversion) and `test` (validation).

### Merge Operation Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--backend` | Yes | Training backend: `fsdp` or `megatron` |
| `--local_dir` | Yes | Path to veRL checkpoint directory (e.g., `global_step_160/actor`) |
| `--hf_model_path` | No | **Deprecated.** Path to original HF model for config reference |
| `--target_dir` | No | Output directory for merged model (default: `tmp`) |
| `--hf_upload_path` | No | Hugging Face repository ID for automatic upload |
| `--private` | No | Flag to make uploaded repository private |
| `--tie-word-embedding` | No | Tie embedding and lm_head weights (Megatron only) |
| `--is-value-model` | No | Special handling for value model architecture (Megatron only) |

### Test Operation Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--backend` | Yes | Training backend: `fsdp` or `megatron` |
| `--local_dir` | Yes | Path to veRL checkpoint directory |
| `--test_hf_dir` | Yes | Reference HF model directory for validation |
| `--tie-word-embedding` | No | Tie embedding and lm_head weights (Megatron only) |

**Sources:** [scripts/merge_ckpt/model_merger.py:598-648]()

### Example Usage

```bash
# Convert FSDP checkpoint
python ./model_merger.py merge \
    --backend fsdp \
    --local_dir /path/to/checkpoints/global_step_160/actor \
    --target_dir /path/to/output/hf_model

# Convert Megatron checkpoint with tied embeddings
python ./model_merger.py merge \
    --backend megatron \
    --tie-word-embedding \
    --local_dir /path/to/checkpoints/global_step_160/actor \
    --target_dir /path/to/output/hf_model

# Convert and upload to Hugging Face Hub
python ./model_merger.py merge \
    --backend fsdp \
    --local_dir /path/to/checkpoints/global_step_160/actor \
    --target_dir ./merged_model \
    --hf_upload_path username/model-name \
    --private
```

**Sources:** [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh:1-5](), [scripts/merge_ckpt/model_merger.py:18-36]()

## FSDP Checkpoint Conversion

The `FSDPModelMerger` class handles Fully Sharded Data Parallel checkpoints produced by veRL's FSDP backend.

### FSDP Checkpoint Structure Detection

```mermaid
graph LR
    subgraph "Checkpoint Directory"
        R0["model_world_size_8_rank_0.pt"]
        R1["model_world_size_8_rank_1.pt"]
        R2["model_world_size_8_rank_2.pt"]
        RN["model_world_size_8_rank_N.pt"]
    end
    
    subgraph "FSDPModelMerger"
        DETECT["_get_world_size()"]
        MESH["_extract_device_mesh_info()"]
        CONFIG["_calculate_shard_configuration()"]
    end
    
    subgraph "Extracted Info"
        WS["world_size = 8"]
        DMESH["device_mesh shape"]
        NAMES["mesh_dim_names = ('fsdp',) or ('ddp', 'fsdp')"]
        SHARDS["total_shards, mesh_shape"]
    end
    
    R0 --> DETECT
    DETECT --> WS
    
    R0 --> MESH
    MESH --> DMESH
    MESH --> NAMES
    
    DMESH --> CONFIG
    NAMES --> CONFIG
    CONFIG --> SHARDS
```

The merger extracts the world size from checkpoint filenames using the pattern `model_world_size_(\d+)_rank_0.pt`, then examines `DTensor` objects to determine the device mesh configuration.

**Sources:** [scripts/merge_ckpt/model_merger.py:166-196](), [scripts/merge_ckpt/model_merger.py:198-210]()

### FSDP Tensor Merging Logic

The core merging process handles different `DTensor` placement types:

| Placement Type | Merge Strategy | Implementation |
|----------------|----------------|----------------|
| `Replicate()` | Take first replica | Return `tensors[0]` |
| `Shard(dim)` | Concatenate along `dim` | `torch.cat(tensors, dim=placement.dim)` |
| `Partial()` | Not supported | Raises `NotImplementedError` |

For 2D sharding (FSDP + TP), the merger first processes tensor parallelism, then handles FSDP sharding. The DDP/data parallel dimension is ignored since replicated tensors are identical.

**Sources:** [scripts/merge_ckpt/model_merger.py:212-221](), [scripts/merge_ckpt/model_merger.py:223-282]()

### FSDP Parallel Loading

FSDP checkpoints are loaded in parallel using a thread pool to minimize I/O time:

```python
# Conceptual flow from model_merger.py:226-235
with ThreadPoolExecutor(max_workers=min(32, os.cpu_count())) as executor:
    futures = [executor.submit(process_one_shard, rank, model_state_dict_lst) 
               for rank in range(total_shards)]
    for future in tqdm(futures, desc=f"Loading {total_shards} FSDP shards"):
        future.result()
```

Each shard's `DTensor._local_tensor` is extracted and converted to `bfloat16`, then concatenated according to its placement specification.

**Sources:** [scripts/merge_ckpt/model_merger.py:223-282]()

## Megatron Checkpoint Conversion

The `MegatronModelMerger` class handles checkpoints from Megatron-LM style tensor and pipeline parallelism.

### Megatron Checkpoint Directory Structure

```mermaid
graph TB
    subgraph "Checkpoint Directory"
        ROOT["local_dir/"]
        MODEL["model/"]
        
        subgraph "Tensor Parallel Ranks"
            TP0["mp_rank_00/"]
            TP1["mp_rank_01/"]
            TP0M["model.pt"]
            TP1M["model.pt"]
        end
        
        subgraph "Pipeline Parallel"
            PP0["mp_rank_00_000/"]
            PP1["mp_rank_00_001/"]
            PP0M["model.pt"]
            PP1M["model.pt"]
        end
    end
    
    ROOT --> MODEL
    MODEL --> TP0
    MODEL --> TP1
    MODEL --> PP0
    MODEL --> PP1
    
    TP0 --> TP0M
    TP1 --> TP1M
    PP0 --> PP0M
    PP1 --> PP1M
```

The directory naming pattern `mp_rank_XX` (TP only) or `mp_rank_XX_YYY` (TP + PP) encodes tensor parallel and pipeline parallel ranks. The merger extracts these using regex patterns.

**Sources:** [scripts/merge_ckpt/model_merger.py:381-408]()

### Megatron Parameter Name Mapping

Megatron-Core uses different naming conventions than Hugging Face. The `MegatronModelMerger` maintains a comprehensive mapping:

```mermaid
graph LR
    subgraph "Megatron-Core Names"
        M1["embedding.word_embeddings"]
        M2["self_attention.linear_qkv"]
        M3["mlp.linear_fc1"]
        M4["mlp.linear_fc2"]
        M5["final_layernorm"]
        M6["output_layer"]
    end
    
    subgraph "Hugging Face Names"
        H1["model.embed_tokens"]
        H2["self_attn.qkv_proj"]
        H3["mlp.gate_up_proj"]
        H4["mlp.down_proj"]
        H5["norm"]
        H6["lm_head"]
    end
    
    M1 -.-> H1
    M2 -.-> H2
    M3 -.-> H3
    M4 -.-> H4
    M5 -.-> H5
    M6 -.-> H6
```

The full mapping includes specialized handling for MLA (Multi-head Latent Attention), MoE (Mixture of Experts), and layer normalization variants.

**Sources:** [scripts/merge_ckpt/model_merger.py:344-379](), [scripts/merge_ckpt/model_merger.py:586-595]()

### Megatron Tensor Parallelism Merging

Tensor-parallel weights require special merging logic depending on the parameter type:

| Parameter Pattern | Merge Operation |
|-------------------|-----------------|
| `linear_fc1.weight` (gate_up) | Split each shard into gate/up, concatenate separately on dim 0 |
| `linear_qkv` | Split each shard into Q/K/V groups, concatenate by head on dim 0 |
| `linear_fc2.weight` | Concatenate on dim 1 (column parallel) |
| `linear_proj` | Concatenate on dim 1 (column parallel) |
| `layer_norm`, `router` | Replicated - take rank 0 only |
| Other weights | Concatenate on dim 0 (row parallel) |

For QKV merging with Grouped Query Attention, the process accounts for `num_q_per_kv` ratio and splits each TP shard into query groups before concatenation.

**Sources:** [scripts/merge_ckpt/model_merger.py:410-457]()

### Megatron Pipeline Parallelism Handling

When pipeline parallelism is used, different transformer layers are distributed across PP ranks. The merger tracks cumulative layer counts across PP stages:

```python
# Conceptual flow from model_merger.py:495-540
layers_cum = 0
for vpp_rank in range(vpp_size):
    for pp_rank in range(pp_size):
        layers_handled = 0
        # Process each layer, extract local layer number
        # Compute global layer number: local_layer_no + layers_cum
        # Update hf_name with global layer number
        layers_cum += layers_handled + 1
```

Virtual pipeline parallelism (VPP) is also supported through nested iteration over VPP stages.

**Sources:** [scripts/merge_ckpt/model_merger.py:495-541]()

## Configuration and Model Detection

The `BaseModelMerger` class provides common functionality for all backends.

### Automatic Model Architecture Detection

The merger automatically determines the model architecture class from the Hugging Face config:

```python
# Logic from model_merger.py:108-116
if "ForTokenClassification" in model_config.architectures[0]:
    return AutoModelForTokenClassification
elif "ForCausalLM" in model_config.architectures[0]:
    return AutoModelForCausalLM
elif "ForConditionalGeneration" in model_config.architectures[0]:
    return AutoModelForVision2Seq
```

This enables support for diverse model types including reward models (token classification), language models, and vision-language models.

**Sources:** [scripts/merge_ckpt/model_merger.py:108-116]()

### Model Configuration Loading

veRL checkpoints now include Hugging Face configuration files, eliminating the need for the deprecated `--hf_model_path` argument:

```python
# From model_merger.py:102-106
if config.hf_model_path:
    print("Warning: --hf_model_path is deprecated...")
    self.hf_model_config_path = config.hf_model_path

self.model_config = AutoConfig.from_pretrained(self.hf_model_config_path)
```

For Megatron checkpoints, the configuration path is automatically resolved using `get_hf_config_and_tokenizer_checkpoint_path()`.

**Sources:** [scripts/merge_ckpt/model_merger.py:98-106](), [scripts/merge_ckpt/model_merger.py:338-342]()

## Saving and Uploading

### Local Model Saving

The merged state dictionary is saved as a complete Hugging Face model using empty weight initialization:

```python
# Conceptual flow from model_merger.py:132-151
with init_empty_weights():
    model = auto_model_class.from_config(self.model_config, torch_dtype=torch.bfloat16)
model.to_empty(device="cpu")
model.save_pretrained(target_dir, state_dict=state_dict)

# Also save tokenizer and processor
if processor is not None:
    processor.save_pretrained(target_dir)
if tokenizer is not None:
    tokenizer.save_pretrained(target_dir)
```

This approach minimizes memory usage by avoiding full model instantiation before saving.

**Sources:** [scripts/merge_ckpt/model_merger.py:132-151]()

### Generation Config Patching

The merger patches the model's `generation_config` to match the pretrained model's configuration, preventing generation errors:

```python
# From model_merger.py:118-130
if model.can_generate():
    try:
        model.generation_config = GenerationConfig.from_pretrained(hf_model_config_path)
    except OSError:
        print("Warning: Generation config file not found...")
```

**Sources:** [scripts/merge_ckpt/model_merger.py:118-130]()

### Hugging Face Hub Upload

When `--hf_upload_path` is provided, the merged model is automatically uploaded:

```python
# From model_merger.py:153-158
api = HfApi()
api.create_repo(repo_id=hf_upload_path, private=private, exist_ok=True)
api.upload_folder(folder_path=target_dir, repo_id=hf_upload_path, repo_type="model")
```

The `--private` flag controls repository visibility.

**Sources:** [scripts/merge_ckpt/model_merger.py:153-158]()

## Checkpoint Validation (Test Operation)

The `test` operation validates merged checkpoints against reference Hugging Face models without saving.

### FSDP Validation

FSDP checkpoint validation performs comprehensive checks:

```python
# Validation checks from model_merger.py:307-334
# 1. Key completeness
missing_keys = hf_model_keys - collected_keys
extra_keys = collected_keys - hf_model_keys

# 2. Shape matching
assert hf_shape == collected_shape

# 3. Dtype matching
assert hf_dtype == collected_dtype

# 4. Numerical accuracy
torch.testing.assert_close(hf_state_dict[key], state_dict[key], atol=1e-6, rtol=1e-6)
```

**Sources:** [scripts/merge_ckpt/model_merger.py:296-334]()

### Megatron Validation

Megatron validation loads reference safetensors and compares after name mapping:

```python
# From model_merger.py:565-584
ref_state_dict = load_file(Path(test_hf_dir) / "model.safetensors")
for name, loaded_weight in state_dict.items():
    # Skip bias terms not in reference, rotary_emb.inv_freq, tied lm_head
    param = ref_state_dict[name]
    assert loaded_weight.dtype == param.dtype
    torch.testing.assert_close(loaded_weight, param, atol=1e-2, rtol=5e-2)
```

Note the relaxed tolerances (`1e-2`, `5e-2`) compared to FSDP, accounting for numerical differences in Megatron's implementation.

**Sources:** [scripts/merge_ckpt/model_merger.py:565-584]()

### Example Test Usage

```bash
# Test FSDP checkpoint against reference
python ./model_merger.py test \
    --backend fsdp \
    --local_dir /path/to/checkpoints/global_step_160/actor \
    --test_hf_dir /path/to/reference/hf_model

# Test Megatron checkpoint
python ./model_merger.py test \
    --backend megatron \
    --local_dir /path/to/checkpoints/global_step_160/actor \
    --test_hf_dir /path/to/reference/hf_model \
    --tie-word-embedding
```

**Sources:** [scripts/merge_ckpt/model_merger.py:614-615](), [scripts/merge_ckpt/model_merger.py:638-646]()

## Integration with Training Workflow

The checkpoint conversion typically occurs after RL training completes:

```mermaid
graph LR
    subgraph "Training Phase"
        TRAIN["Tree-GRPO or GRPO Training"]
        CKPT["veRL Checkpoint Saved<br/>FSDP or Megatron format"]
    end
    
    subgraph "Conversion Phase"
        MERGE["model_merger.py merge"]
        HF["Hugging Face Model"]
    end
    
    subgraph "Deployment Phase"
        INFER["Inference with<br/>transformers library"]
        EVAL["Evaluation Scripts"]
        DEPLOY["Production Serving"]
    end
    
    TRAIN --> CKPT
    CKPT --> MERGE
    MERGE --> HF
    HF --> INFER
    HF --> EVAL
    HF --> DEPLOY
```

The converted model is compatible with standard `transformers` pipelines, evaluation frameworks, and serving infrastructure.

**Sources:** [scripts/merge_ckpt/model_merger.py:1-37]()

---

# Page: Backend Support

# Backend Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/merge_ckpt/model_merger.py](scripts/merge_ckpt/model_merger.py)

</details>



This document describes the distributed training backend support for checkpoint merging in Tree-GRPO. The system supports two distributed training backends: **FSDP** (Fully Sharded Data Parallel) and **Megatron-LM**, each with distinct checkpoint formats and sharding strategies. This page focuses on the internal mechanisms for loading and merging sharded checkpoints from these backends.

For information about the overall checkpoint conversion workflow and CLI usage, see [Checkpoint Conversion](#7.1).

## Overview

The checkpoint merger supports two backend implementations through a common `BaseModelMerger` interface:

| Backend | Parallelism Strategy | Checkpoint Format | Use Case |
|---------|---------------------|-------------------|----------|
| FSDP | Data parallelism with optional tensor parallelism | DTensor-based shards | Standard distributed training with PyTorch |
| Megatron | Tensor parallelism + Pipeline parallelism + Virtual pipeline | Native Megatron format | Large-scale training with Megatron-LM framework |

Sources: [scripts/merge_ckpt/model_merger.py:1-661]()

## Backend Architecture

```mermaid
classDiagram
    class BaseModelMerger {
        <<abstract>>
        +ModelMergerConfig config
        +PretrainedConfig model_config
        +hf_model_config_path: str
        +__init__(config)
        +get_transformers_auto_model_class()
        +patch_model_generation_config(model)
        +save_hf_model_and_tokenizer(state_dict)
        +upload_to_huggingface()
        +merge_and_save()* abstract
    }
    
    class FSDPModelMerger {
        -_get_world_size() int
        -_load_rank_zero_state_dict(world_size) dict
        -_extract_device_mesh_info(state_dict, world_size)
        -_calculate_shard_configuration(mesh, mesh_dim_names)
        -_merge_by_placement(tensors, placement) Tensor
        -_load_and_merge_state_dicts(...) dict
        -_test_state_dict(state_dict)
        +merge_and_save()
    }
    
    class MegatronModelMerger {
        +params_mapping: dict
        -_get_tp_pp_rank_from_sharded_dir(sharded_dir)
        -_check_megatron_checkpoint_path(model_path)
        -_merge_across_tp(key, tp_data, config, tp_size)
        -_load_state_dicts(model_ckpt_path, sharded_dirs, tp_size, pp_size)
        -_check_megatron_state_key(key)
        -_merge_state_dicts(model_state_dict_lst, tp_size, pp_size)
        -_test_state_dict(state_dict)
        -_replace_name(megatron_name, name_mapping)
        +merge_and_save()
    }
    
    class ModelMergerConfig {
        +operation: str
        +backend: str
        +local_dir: str
        +hf_model_config_path: str
        +target_dir: Optional~str~
        +hf_upload_path: Optional~str~
        +private: bool
        +test_hf_dir: Optional~str~
        +tie_word_embedding: bool
        +is_value_model: bool
        +hf_upload: bool
    }
    
    BaseModelMerger <|-- FSDPModelMerger
    BaseModelMerger <|-- MegatronModelMerger
    BaseModelMerger --> ModelMergerConfig
```

**BaseModelMerger Architecture**

The abstract base class provides common functionality for both backends including model configuration loading, Hugging Face model class resolution, generation config patching, and checkpoint saving. Concrete implementations (`FSDPModelMerger` and `MegatronModelMerger`) implement backend-specific merge logic.

Sources: [scripts/merge_ckpt/model_merger.py:97-163]()

## FSDP Backend

### Checkpoint Structure

FSDP checkpoints are stored as multiple `model_world_size_{N}_rank_{R}.pt` files, where `N` is the world size and `R` is the rank identifier. Each file contains a PyTorch state dict with parameters stored as `DTensor` objects that encode sharding information.

```mermaid
graph TB
    subgraph "FSDP Checkpoint Directory"
        CKPT0["model_world_size_8_rank_0.pt"]
        CKPT1["model_world_size_8_rank_1.pt"]
        CKPT7["model_world_size_8_rank_7.pt"]
        DOTS["..."]
    end
    
    subgraph "DTensor Structure"
        DTENSOR["DTensor Object"]
        LOCAL["_local_tensor<br/>(actual parameter shard)"]
        MESH["device_mesh<br/>(mesh topology)"]
        PLACE["placements<br/>(Shard/Replicate info)"]
    end
    
    subgraph "Device Mesh Information"
        MESH_ARR["mesh: np.ndarray<br/>[8] for FSDP<br/>or [2, 4] for DDP+FSDP"]
        MESH_NAMES["mesh_dim_names<br/>('fsdp',) or ('ddp', 'fsdp')"]
    end
    
    CKPT0 --> DTENSOR
    CKPT1 --> DTENSOR
    CKPT7 --> DTENSOR
    CKPT0 -..- DOTS
    DOTS -..- CKPT7
    
    DTENSOR --> LOCAL
    DTENSOR --> MESH
    DTENSOR --> PLACE
    
    MESH --> MESH_ARR
    MESH --> MESH_NAMES
```

**FSDP Checkpoint File Structure**

Each checkpoint file contains DTensor objects with embedded sharding metadata. The device mesh describes the topology of distributed processes, and placements specify how each parameter is sharded or replicated across the mesh.

Sources: [scripts/merge_ckpt/model_merger.py:166-196]()

### Sharding Configuration

The FSDP merger extracts sharding configuration from the device mesh structure:

| Mesh Dimension Names | Interpretation | Total Shards Calculation |
|---------------------|----------------|--------------------------|
| `("fsdp",)` | Pure FSDP sharding | `mesh.shape[-1]` |
| `("ddp", "fsdp")` | DDP + FSDP hybrid | `mesh.shape[-1]` (DDP dimension is replicated) |
| `("ddp", "fsdp", "tp")` | Not yet supported | Would be `mesh.shape[-1] * mesh.shape[-2]` |

The `_calculate_shard_configuration` method determines the total number of shards and mesh shape for merging:

Sources: [scripts/merge_ckpt/model_merger.py:198-210]()

### FSDP Merge Process

```mermaid
sequenceDiagram
    participant Client
    participant FSDPMerger as FSDPModelMerger
    participant Loader as ThreadPoolExecutor
    participant Files as "Checkpoint Files"
    participant Merger as "_merge_by_placement"
    
    Client->>FSDPMerger: merge_and_save()
    FSDPMerger->>Files: _get_world_size()
    Files-->>FSDPMerger: world_size=8
    
    FSDPMerger->>Files: _load_rank_zero_state_dict(8)
    Files-->>FSDPMerger: rank_0_state_dict
    
    FSDPMerger->>FSDPMerger: _extract_device_mesh_info()
    FSDPMerger->>FSDPMerger: mesh=[8], mesh_dim_names=('fsdp',)
    
    FSDPMerger->>FSDPMerger: _calculate_shard_configuration()
    FSDPMerger->>FSDPMerger: total_shards=8, mesh_shape=(8,)
    
    FSDPMerger->>Loader: _load_and_merge_state_dicts()
    loop For each rank in [0..7]
        Loader->>Files: torch.load(rank_{i}.pt)
        Files-->>Loader: state_dict_i
    end
    
    loop For each parameter key
        Loader->>Loader: Extract DTensor._local_tensor
        Loader->>Loader: Extract placements
        Loader->>Merger: _merge_by_placement(tensors, placement)
        alt placement.is_replicate()
            Merger-->>Loader: tensors[0]
        else placement.is_shard()
            Merger-->>Loader: torch.cat(tensors, dim=placement.dim)
        end
    end
    
    Loader-->>FSDPMerger: merged_state_dict
    FSDPMerger->>FSDPMerger: save_hf_model_and_tokenizer()
```

**FSDP Merge Workflow**

The merger loads all checkpoint shards concurrently, extracts local tensors from DTensor objects, and merges them according to their placement information. Replicated parameters use only the first shard, while sharded parameters are concatenated along the shard dimension.

Sources: [scripts/merge_ckpt/model_merger.py:212-235](), [scripts/merge_ckpt/model_merger.py:237-282](), [scripts/merge_ckpt/model_merger.py:284-305]()

### DTensor Placement Merging

The `_merge_by_placement` method handles different DTensor placement strategies:

```python
# Pseudocode for placement-based merging
if placement.is_replicate():
    # All shards contain identical copies
    return tensors[0]
elif placement.is_shard():
    # Concatenate along the shard dimension
    return torch.cat(tensors, dim=placement.dim)
elif placement.is_partial():
    # Not yet implemented
    raise NotImplementedError
```

Sources: [scripts/merge_ckpt/model_merger.py:212-221]()

## Megatron Backend

### Checkpoint Structure

Megatron checkpoints are organized into subdirectories for each TP (Tensor Parallel) and PP (Pipeline Parallel) rank:

```
checkpoints/actor/
├── mp_rank_00/
│   └── model.pt
├── mp_rank_01/
│   └── model.pt
├── mp_rank_00_000/  (for TP+PP)
│   └── model.pt
├── mp_rank_00_001/
│   └── model.pt
└── ...
```

Each `model.pt` file contains a list of state dictionaries (one per virtual pipeline stage):

```
model.pt: [
    vpp_0_state_dict,  # Virtual pipeline stage 0
    vpp_1_state_dict,  # Virtual pipeline stage 1
    ...
]
```

Sources: [scripts/merge_ckpt/model_merger.py:381-408]()

### Parallelism Dimensions

The Megatron backend supports three parallelism dimensions:

| Parallelism Type | Abbreviation | Purpose | Rank Encoding |
|-----------------|--------------|---------|---------------|
| Tensor Parallel | TP | Splits model layers across devices | First number in `mp_rank_XX_YYY` |
| Pipeline Parallel | PP | Splits model depth across devices | Second number in `mp_rank_XX_YYY` |
| Virtual Pipeline | VPP | Interleaves pipeline stages | Index in state_dict list |

The directory name format is parsed by `_get_tp_pp_rank_from_sharded_dir`:

```python
# Examples:
# "mp_rank_00_001" -> tp_rank=0, pp_rank=1
# "mp_rank_02" -> tp_rank=2, pp_rank=0
```

Sources: [scripts/merge_ckpt/model_merger.py:381-393](), [scripts/merge_ckpt/model_merger.py:395-408]()

### Parameter Name Mapping

Megatron uses different naming conventions than Hugging Face. The `params_mapping` dictionary defines the conversion rules:

| Megatron Name Pattern | Hugging Face Name Pattern | Notes |
|-----------------------|---------------------------|-------|
| `embedding.word_embeddings` | `model.embed_tokens` | Word embeddings |
| `self_attention.linear_qkv` | `self_attn.qkv_proj` | QKV projection (merged) |
| `self_attention.linear_proj` | `self_attn.o_proj` | Attention output |
| `mlp.linear_fc1` | `mlp.gate_up_proj` | MLP gate and up (merged) |
| `mlp.linear_fc2` | `mlp.down_proj` | MLP down projection |
| `final_layernorm` | `norm` | Final layer norm |
| `output_layer` | `lm_head` | Language model head |

The mapping also handles specialized attention mechanisms like MLA (Multi-head Latent Attention) used in some Qwen models.

Sources: [scripts/merge_ckpt/model_merger.py:344-379]()

### Tensor Parallel Merging

Different parameter types require different TP merge strategies:

```mermaid
graph TB
    subgraph "TP Merge Strategies"
        QKV["QKV Projection<br/>(self_attention.linear_qkv)"]
        GATE_UP["Gate-Up Projection<br/>(mlp.linear_fc1)"]
        DOWN["Down Projection<br/>(mlp.linear_fc2)"]
        NORM["Layer Norm<br/>(layernorm weights)"]
    end
    
    subgraph "Merge Operations"
        QKV_OP["Split each TP shard into Q,K,V<br/>Concatenate Q,K,V separately<br/>Return [q_tensor, k_tensor, v_tensor]"]
        GATE_OP["Split each TP shard into gate, up<br/>Concatenate gate, up separately<br/>Return [gate_tensor, up_tensor]"]
        DOWN_OP["Concatenate along dim=1<br/>(column-wise merge)<br/>Return single tensor"]
        NORM_OP["Use rank 0 shard only<br/>(replicated across TP)<br/>Return single tensor"]
    end
    
    QKV --> QKV_OP
    GATE_UP --> GATE_OP
    DOWN --> DOWN_OP
    NORM --> NORM_OP
```

**Tensor Parallel Merge Strategies**

The `_merge_across_tp` method implements specialized logic for each parameter type. QKV and gate-up projections are split and merged separately, while down projections are concatenated column-wise. Layer norm parameters are replicated across TP ranks.

Sources: [scripts/merge_ckpt/model_merger.py:410-457]()

### QKV Merge Logic

For QKV projections with Grouped Query Attention (GQA), the merge process handles different numbers of query and key-value heads:

```python
# Each TP shard contains: [q_heads, k_heads, v_heads]
# With GQA: num_attention_heads % num_key_value_heads == 0
num_q_per_kv = num_attention_heads // num_key_value_heads  # e.g., 4

# Each TP shard is chunked by query groups
num_query_groups_per_partition = num_key_value_heads // tp_size

# For each chunk, split into q, k, v and concatenate
for chunk in tp_shard.chunk(num_query_groups_per_partition):
    q, k, v = chunk.split([q_size, k_size, v_size])
    q_list.append(q)
    k_list.append(k)
    v_list.append(v)
```

This ensures that query heads are properly grouped with their corresponding key-value heads after merging.

Sources: [scripts/merge_ckpt/model_merger.py:422-450]()

### Megatron Merge Process

```mermaid
sequenceDiagram
    participant Client
    participant MegatronMerger as MegatronModelMerger
    participant Loader as ThreadPoolExecutor
    participant Files as "Checkpoint Dirs"
    participant NameMapper as "_replace_name"
    
    Client->>MegatronMerger: merge_and_save()
    MegatronMerger->>Files: _check_megatron_checkpoint_path()
    Files-->>MegatronMerger: sharded_dirs, tp_size=4, pp_size=2
    
    MegatronMerger->>Loader: _load_state_dicts()
    loop For each shard directory
        Loader->>Files: torch.load(mp_rank_XX_YYY/model.pt)
        Files-->>Loader: [vpp_0_dict, vpp_1_dict, ...]
    end
    Loader-->>MegatronMerger: model_state_dict_lst[pp][tp][vpp]
    
    MegatronMerger->>MegatronMerger: _merge_state_dicts()
    loop For each VPP stage
        loop For each PP stage
            loop For each parameter key
                MegatronMerger->>MegatronMerger: _check_megatron_state_key()
                MegatronMerger->>NameMapper: _replace_name(megatron_key)
                NameMapper-->>MegatronMerger: hf_key
                MegatronMerger->>MegatronMerger: Gather tp_data[tp_rank]
                MegatronMerger->>MegatronMerger: _merge_across_tp(key, tp_data)
                alt Returns list (QKV or gate-up)
                    MegatronMerger->>MegatronMerger: Split into separate keys
                else Returns single tensor
                    MegatronMerger->>MegatronMerger: Add to state_dict
                end
                MegatronMerger->>MegatronMerger: Adjust layer numbers for PP
            end
        end
    end
    
    MegatronMerger-->>Client: merged_state_dict
```

**Megatron Merge Workflow**

The Megatron merger loads all shards, iterates through VPP/PP/TP dimensions, converts parameter names from Megatron to Hugging Face format, merges tensors across TP dimension, and adjusts layer indices to account for pipeline parallelism.

Sources: [scripts/merge_ckpt/model_merger.py:459-473](), [scripts/merge_ckpt/model_merger.py:495-541](), [scripts/merge_ckpt/model_merger.py:543-563]()

### Layer Number Adjustment

Pipeline parallelism splits the model vertically, so each PP stage contains a subset of layers. The merger adjusts layer numbers to create a unified sequential model:

```python
layers_cum = 0  # Cumulative layer count

for vpp_rank in range(vpp_size):
    for pp_rank in range(pp_size):
        local_layer_no = extract_from_key(key)  # e.g., layer 5 in this PP stage
        global_layer_no = local_layer_no + layers_cum
        # Update key: "model.layers.5.xxx" -> "model.layers.17.xxx"
        
        layers_cum += max_local_layer_no + 1  # Increment for next stage
```

This ensures that all layers are numbered sequentially from 0 to `total_layers - 1` in the merged model.

Sources: [scripts/merge_ckpt/model_merger.py:514-539]()

## Common Functionality

### Model Saving

Both backends use the shared `save_hf_model_and_tokenizer` method from `BaseModelMerger`:

1. **Initialize empty model**: Creates a model instance with `init_empty_weights()` to avoid memory overhead
2. **Load state dict**: Populates the empty model with the merged state dictionary
3. **Patch generation config**: Applies the original generation configuration if available
4. **Save model**: Writes model weights in Hugging Face safetensors format
5. **Save tokenizer/processor**: Copies tokenizer and processor files to target directory

Sources: [scripts/merge_ckpt/model_merger.py:132-151]()

### Testing State Dicts

Both backends implement `_test_state_dict` methods that validate merged checkpoints against reference models:

**FSDP Testing**:
- Loads reference Hugging Face model
- Compares all parameter keys (checks for missing/extra keys)
- Validates tensor shapes and dtypes
- Performs element-wise comparison with tolerances (`atol=1e-6, rtol=1e-6`)

**Megatron Testing**:
- Loads reference from safetensors file
- Maps Megatron names to Hugging Face names
- Compares with relaxed tolerances (`atol=1e-2, rtol=5e-2`) due to potential numerical differences
- Skips bias terms not present in reference model
- Handles tied embeddings if specified

Sources: [scripts/merge_ckpt/model_merger.py:307-334](), [scripts/merge_ckpt/model_merger.py:565-584]()

### Hugging Face Upload

The `upload_to_huggingface` method enables direct upload of merged models:

```python
from huggingface_hub import HfApi

api = HfApi()
api.create_repo(repo_id=hf_upload_path, private=private, exist_ok=True)
api.upload_folder(folder_path=target_dir, repo_id=hf_upload_path)
```

This functionality is controlled by the `--hf_upload_path` CLI argument and requires Hugging Face authentication.

Sources: [scripts/merge_ckpt/model_merger.py:153-158]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document describes the Tree-GRPO project's build configuration, dependency management, and licensing structure. It covers the contents of [pyproject.toml:1-83](), [requirements.txt:1-13](), and [LICENSE:1-202](), explaining how the project is packaged, what external libraries it depends on, and the legal terms governing its use.

For information about setting up the actual development environments and installing these dependencies, see [Environment Setup](#2.1). For details about the package organization and module structure, see [Package Architecture](#9).

---

## Licensing

The Tree-GRPO project is distributed under the **Apache License, Version 2.0** as specified in [LICENSE:1-202](). This is a permissive open-source license that allows:

- **Commercial use**: The software can be used for commercial purposes
- **Modification**: Users can modify the source code
- **Distribution**: Users can distribute original or modified versions
- **Patent grant**: Contributors provide an express grant of patent rights
- **Private use**: Users can use and modify the software privately

### Key License Requirements

| Requirement | Description |
|-------------|-------------|
| License inclusion | Must include a copy of the license with distributions |
| State changes | Modified files must carry prominent notices |
| Notice preservation | Copyright, patent, trademark notices must be retained |
| No trademark rights | License does not grant permission to use trade names/trademarks |

### Warranty Disclaimer

The license provides the software "AS IS" without warranties of any kind [LICENSE:143-151](). Contributors are not liable for damages arising from use of the software [LICENSE:153-163]().

**Sources:** [LICENSE:1-202]()

---

## Build System Configuration

The project uses **PEP 621** compliant packaging configuration via [pyproject.toml:1-83](), enabling modern Python packaging workflows.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Build Configuration"
        PYPROJECT["pyproject.toml"]
        VERSION_FILE["verl/version/version"]
        YAML_CONFIGS["verl/trainer/config/*.yaml"]
    end
    
    subgraph "Build Backend"
        SETUPTOOLS["setuptools >= 61.0"]
        WHEEL["wheel"]
    end
    
    subgraph "Build Process"
        READ_META["Read project metadata"]
        READ_VERSION["Read version from file"]
        COLLECT_DATA["Collect package data"]
        BUILD_DIST["Build distribution"]
    end
    
    subgraph "Outputs"
        SOURCE_DIST["Source distribution (.tar.gz)"]
        WHEEL_DIST["Wheel distribution (.whl)"]
    end
    
    PYPROJECT --> READ_META
    VERSION_FILE --> READ_VERSION
    YAML_CONFIGS --> COLLECT_DATA
    
    SETUPTOOLS --> READ_META
    SETUPTOOLS --> READ_VERSION
    SETUPTOOLS --> COLLECT_DATA
    WHEEL --> BUILD_DIST
    
    READ_META --> BUILD_DIST
    READ_VERSION --> BUILD_DIST
    COLLECT_DATA --> BUILD_DIST
    
    BUILD_DIST --> SOURCE_DIST
    BUILD_DIST --> WHEEL_DIST
```

**Sources:** [pyproject.toml:4-9](), [pyproject.toml:63-83]()

### Build System Specification

The build system is defined in [pyproject.toml:4-9]():

```toml
[build-system]
requires = [
    "setuptools>=61.0",
    "wheel"
]
build-backend = "setuptools.build_meta"
```

This configuration specifies that:
- **setuptools** version 61.0 or higher is required (for PEP 621 support)
- **wheel** is needed for building wheel distributions
- The build backend is `setuptools.build_meta` (modern setuptools interface)

**Sources:** [pyproject.toml:4-9]()

---

## Project Metadata

### Core Project Information

The project metadata is defined in [pyproject.toml:20-48]():

| Field | Value |
|-------|-------|
| Name | `verl` |
| Description | "veRL: Volcano Engine Reinforcement Learning for LLM" |
| License | Apache-2.0 (file reference) |
| README | README.md (Markdown format) |
| Python requirement | >= 3.8 |
| Version source | Dynamic (from `verl/version/version` file) |

### Authors

The project lists two author entities from Bytedance's Seed MLSys team [pyproject.toml:32-35]():
- zhangchi.usc1992@bytedance.com
- gmsheng@connect.hku.hk

### Package Index Configuration

The project uses a custom PyPI mirror for package installation [pyproject.toml:14-18]():

```toml
[[tool.uv.index]]
name = "private-pypi"
url = "https://mirrors.aliyun.com/pypi/simple/"
default = true
```

This configures the Aliyun mirror as the default package source for faster downloads in certain geographic regions.

**Sources:** [pyproject.toml:20-48](), [pyproject.toml:14-18]()

---

## Dependency Management

The Tree-GRPO project uses a **dual-environment architecture** with different Python versions and dependency sets for different components.

### Dual Environment Architecture

```mermaid
graph TB
    subgraph "treegrpo Environment (Python 3.12.9)"
        TREEGRPO_DEPS["Core Dependencies"]
        VERL["verl (RL framework)"]
        VLLM["vllm 0.8.5.post1"]
        TORCH["torch 2.6.0"]
        FLASH["flash-attn"]
        SWANLAB["swanlab"]
        ACCEL["accelerate"]
        HYDRA["hydra-core"]
        TENSORDICT["tensordict"]
    end
    
    subgraph "retriever Environment (Python 3.10.13)"
        RETRIEVER_DEPS["Retrieval Dependencies"]
        TRANSFORMERS["transformers"]
        DATASETS["datasets"]
        PYSERINI["pyserini"]
        FAISS["faiss-gpu 1.7.3"]
        FASTAPI["fastapi"]
        UVICORN["uvicorn"]
    end
    
    subgraph "Shared Dependencies"
        NUMPY["numpy"]
        PANDAS["pandas"]
        DILL["dill"]
        PYBIND["pybind11"]
    end
    
    TREEGRPO_DEPS --> VERL
    TREEGRPO_DEPS --> VLLM
    TREEGRPO_DEPS --> TORCH
    TREEGRPO_DEPS --> FLASH
    TREEGRPO_DEPS --> SWANLAB
    TREEGRPO_DEPS --> ACCEL
    TREEGRPO_DEPS --> HYDRA
    TREEGRPO_DEPS --> TENSORDICT
    
    RETRIEVER_DEPS --> TRANSFORMERS
    RETRIEVER_DEPS --> DATASETS
    RETRIEVER_DEPS --> PYSERINI
    RETRIEVER_DEPS --> FAISS
    RETRIEVER_DEPS --> FASTAPI
    RETRIEVER_DEPS --> UVICORN
    
    TREEGRPO_DEPS --> NUMPY
    TREEGRPO_DEPS --> PANDAS
    RETRIEVER_DEPS --> NUMPY
    RETRIEVER_DEPS --> PANDAS
    
    VERL --> DILL
    VERL --> PYBIND
```

**Sources:** [pyproject.toml:38-48](), [requirements.txt:1-13]()

### Core Dependencies (pyproject.toml)

The `verl` package declares core dependencies in [pyproject.toml:38-48]():

| Package | Purpose |
|---------|---------|
| `accelerate` | Distributed training utilities |
| `codetiming` | Performance timing utilities |
| `datasets` | Hugging Face datasets library |
| `dill` | Enhanced pickling for Python objects |
| `hydra-core` | Configuration management framework |
| `numpy` | Numerical computing |
| `pybind11` | C++/Python binding generation |
| `ray` | Distributed computing framework |
| `tensordict` | Structured tensor containers |

These dependencies are installed automatically when installing the `verl` package via `pip install -e .`.

**Sources:** [pyproject.toml:38-48]()

### Extended Dependencies (requirements.txt)

The [requirements.txt:1-13]() file lists additional dependencies for the complete system:

```mermaid
graph LR
    subgraph "Deep Learning Stack"
        TRANS["transformers"]
        FLASH_ATTN["flash-attn"]
    end
    
    subgraph "Data Processing"
        PANDAS["pandas"]
        NUMPY["numpy"]
        DATASETS["datasets"]
    end
    
    subgraph "Configuration & Utils"
        HYDRA["hydra-core"]
        DILL["dill"]
        PYBIND["pybind11"]
        CODETIMING["codetiming"]
    end
    
    subgraph "Acceleration"
        ACCEL["accelerate"]
        TENSORDICT["tensordict"]
    end
    
    subgraph "Development Tools"
        IPYTHON["IPython"]
        MATPLOTLIB["matplotlib"]
    end
```

### Dependency Categories

#### Reinforcement Learning Framework
- **accelerate**: Simplifies distributed training across multiple GPUs/nodes
- **tensordict**: Provides structured tensor containers used by veRL for managing RL data
- **ray**: Powers distributed rollout generation and parallel training workers

#### LLM Inference
- **transformers**: Hugging Face library for loading pre-trained models
- **flash-attn**: Optimized attention implementation for faster inference
- **vllm**: High-throughput LLM inference engine (specified in environment, not in these files)

#### Configuration Management
- **hydra-core**: Manages complex configuration hierarchies for training experiments
- Allows overriding configuration via command-line arguments
- Used in training scripts for parameter management

#### Data Handling
- **datasets**: Loads and processes QA datasets from Hugging Face Hub
- **pandas**: Data manipulation and parquet file I/O
- **numpy**: Array operations and numerical computing
- **dill**: Serialization support for complex Python objects

#### Development & Debugging
- **IPython**: Interactive Python shell for debugging
- **matplotlib**: Visualization of training metrics and results
- **codetiming**: Performance profiling of code sections

**Sources:** [requirements.txt:1-13](), [pyproject.toml:38-48]()

---

## Optional Dependencies

The project defines optional test dependencies in [pyproject.toml:51-54]():

```toml
[project.optional-dependencies]
test = [
  "pytest", "yapf"
]
```

These can be installed via:
```bash
pip install -e .[test]
```

| Package | Purpose |
|---------|---------|
| `pytest` | Testing framework for running unit and integration tests |
| `yapf` | Python code formatter for maintaining code style consistency |

**Sources:** [pyproject.toml:51-54]()

---

## Package Data and Distribution

### Package Structure Configuration

The setuptools configuration specifies how package data is collected and included in distributions.

```mermaid
graph TB
    subgraph "Source Structure"
        ROOT["Project Root (.)"]
        VERL_PKG["verl/"]
        VERSION_DIR["verl/version/"]
        VERSION_FILE["verl/version/version"]
        CONFIG_DIR["verl/trainer/config/"]
        YAML_FILES["*.yaml files"]
    end
    
    subgraph "Package Data Specification"
        PKG_DATA["[tool.setuptools.package-data]"]
        VERSION_PATTERN["version/*"]
        YAML_PATTERN["trainer/config/*.yaml"]
    end
    
    subgraph "Build Output"
        DIST["Distribution Package"]
        INCLUDED_VERSION["Included: version data"]
        INCLUDED_YAML["Included: YAML configs"]
        INCLUDED_CODE["Included: Python modules"]
    end
    
    ROOT --> VERL_PKG
    VERL_PKG --> VERSION_DIR
    VERL_PKG --> CONFIG_DIR
    VERSION_DIR --> VERSION_FILE
    CONFIG_DIR --> YAML_FILES
    
    PKG_DATA --> VERSION_PATTERN
    PKG_DATA --> YAML_PATTERN
    
    VERSION_FILE -.matched by.-> VERSION_PATTERN
    YAML_FILES -.matched by.-> YAML_PATTERN
    
    VERSION_PATTERN --> INCLUDED_VERSION
    YAML_PATTERN --> INCLUDED_YAML
    VERL_PKG --> INCLUDED_CODE
    
    INCLUDED_VERSION --> DIST
    INCLUDED_YAML --> DIST
    INCLUDED_CODE --> DIST
```

**Sources:** [pyproject.toml:63-83]()

### Package Data Inclusion

The configuration in [pyproject.toml:78-82]() specifies non-Python files to include:

```toml
[tool.setuptools.package-data]
verl = [
  "version/*",
  "trainer/config/*.yaml"
]
```

This ensures that:
- **Version metadata** in `verl/version/` is included in the distribution
- **YAML configuration files** in `verl/trainer/config/` are bundled with the package

The `include-package-data = true` directive [pyproject.toml:66]() tells setuptools to automatically include relevant package data files.

### Dynamic Version Resolution

The version is read dynamically from a file rather than being hardcoded:

```toml
[tool.setuptools.dynamic]
version = {file = "verl/version/version"}
```

This approach allows version updates without modifying `pyproject.toml`, simplifying release automation.

**Sources:** [pyproject.toml:66-82]()

---

## Configuration File Relationship

```mermaid
graph TB
    subgraph "Configuration Sources"
        PYPROJECT["pyproject.toml"]
        REQUIREMENTS["requirements.txt"]
        LICENSE["LICENSE"]
        VERSION["verl/version/version"]
    end
    
    subgraph "Build Process"
        SETUP["setuptools.build_meta"]
        VERSION_READ["Read version dynamically"]
        DEPS_RESOLVE["Resolve dependencies"]
        COLLECT["Collect package data"]
    end
    
    subgraph "Installation Methods"
        PIP_EDITABLE["pip install -e ."]
        PIP_NORMAL["pip install verl"]
        PIP_REQUIREMENTS["pip install -r requirements.txt"]
    end
    
    subgraph "Installed Components"
        VERL_PKG["verl package"]
        CORE_DEPS["Core dependencies"]
        EXTENDED_DEPS["Extended dependencies"]
        PKG_DATA["Package data (version, YAML)"]
    end
    
    PYPROJECT --> SETUP
    VERSION --> VERSION_READ
    REQUIREMENTS --> PIP_REQUIREMENTS
    LICENSE --> VERL_PKG
    
    VERSION_READ --> SETUP
    SETUP --> DEPS_RESOLVE
    SETUP --> COLLECT
    
    PYPROJECT --> PIP_EDITABLE
    PYPROJECT --> PIP_NORMAL
    
    PIP_EDITABLE --> VERL_PKG
    PIP_NORMAL --> VERL_PKG
    PIP_REQUIREMENTS --> EXTENDED_DEPS
    
    DEPS_RESOLVE --> CORE_DEPS
    COLLECT --> PKG_DATA
    
    CORE_DEPS --> VERL_PKG
    PKG_DATA --> VERL_PKG
```

**Sources:** [pyproject.toml:1-83](), [requirements.txt:1-13]()

---

## Environment-Specific Dependencies

While [pyproject.toml:1-83]() and [requirements.txt:1-13]() define core dependencies, the Tree-GRPO system uses different dependency sets for different components:

### treegrpo Environment (Python 3.12.9)

**Primary purpose:** RL training and tree-search generation

| Dependency | Version | Purpose |
|------------|---------|---------|
| vllm | 0.8.5.post1 | High-performance LLM inference for rollout generation |
| torch | 2.6.0 | Deep learning framework |
| flash-attn | (latest) | Optimized attention kernels |
| swanlab | (latest) | Experiment tracking and visualization |

### retriever Environment (Python 3.10.13)

**Primary purpose:** Search service backends

| Dependency | Version | Purpose |
|------------|---------|---------|
| faiss-gpu | 1.7.3 | GPU-accelerated vector similarity search |
| pyserini | (latest) | Information retrieval toolkit |
| fastapi | (latest) | REST API framework for search servers |
| uvicorn | (latest) | ASGI server for FastAPI applications |

The dual-environment setup prevents dependency conflicts between vLLM (requires newer Python) and FAISS/Pyserini (requires older Python).

**Sources:** Based on environment setup described in the high-level diagrams and environment requirements

---

## Summary

The Tree-GRPO project configuration provides:

1. **Open-source licensing** under Apache 2.0 with clear usage terms
2. **Modern build system** using PEP 621 and setuptools >= 61.0
3. **Dual-environment architecture** separating RL training from retrieval services
4. **Comprehensive dependency management** covering deep learning, RL, and information retrieval
5. **Dynamic version resolution** from external version file
6. **Package data inclusion** for configuration files and metadata

This configuration structure enables reproducible installations across different deployment scenarios while maintaining separation between components with conflicting requirements.

**Sources:** [pyproject.toml:1-83](), [requirements.txt:1-13](), [LICENSE:1-202]()

---

# Page: Package Architecture

# Package Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [search_r1/__init__.py](search_r1/__init__.py)
- [search_r1/llm_agent/__init__.py](search_r1/llm_agent/__init__.py)
- [search_r1/llm_agent/generation.py](search_r1/llm_agent/generation.py)
- [search_r1/llm_agent/generation_ts.py](search_r1/llm_agent/generation_ts.py)

</details>



This page documents the organization of the `search_r1` Python package, including its module structure, core components, and how different subsystems are organized within the package hierarchy. This focuses on the physical code organization rather than algorithmic details.

For information about the Tree-GRPO and GRPO algorithms themselves, see [Core Algorithms](#3). For data processing workflows, see [Data Processing](#4). For retrieval service implementations, see [Retrieval Services](#5).

---

## Package Overview

The `search_r1` package is the main Python namespace containing all core RL training components, LLM agent logic, and supporting utilities for the Tree-GRPO system. The package is organized into several functional subpackages and modules.

### Top-Level Structure

```mermaid
graph TB
    search_r1["search_r1/"]
    
    llm_agent["llm_agent/"]
    data["data_processing/"]
    retrieval["retrieval_services/"]
    
    search_r1 --> llm_agent
    search_r1 --> data
    search_r1 --> retrieval
    
    gen["generation.py<br/>LLMGenerationManager"]
    gen_ts["generation_ts.py<br/>LLMGenerationTreeSearchManager"]
    tensor["tensor_helper.py<br/>TensorHelper"]
    tree["tree_node.py<br/>TreeNode"]
    
    llm_agent --> gen
    llm_agent --> gen_ts
    llm_agent --> tensor
    llm_agent --> tree
    
    qa_merge["qa_search_train_merge.py<br/>qa_search_test_merge.py"]
    download["download.py"]
    
    data --> qa_merge
    data --> download
    
    local_search["local_search_server.py<br/>FastAPI + E5 + FAISS"]
    bing_search["bing_search_server.py<br/>FastAPI + Brightdata"]
    cache["cache.py<br/>FileCache/RedisCache"]
    
    retrieval --> local_search
    retrieval --> bing_search
    retrieval --> cache
```

**Sources:** [search_r1/__init__.py:1-1](), [search_r1/llm_agent/__init__.py:1-1](), [search_r1/llm_agent/generation.py:1-13](), [search_r1/llm_agent/generation_ts.py:1-16]()

---

## Core Module: `llm_agent`

The `llm_agent` subpackage contains the primary RL training components that implement both baseline GRPO and Tree-GRPO algorithms. This module bridges the veRL framework with custom tree-search logic.

### Component Hierarchy

```mermaid
graph LR
    subgraph "search_r1.llm_agent"
        LLMGenerationManager["LLMGenerationManager<br/>(generation.py)"]
        LLMGenerationTreeSearchManager["LLMGenerationTreeSearchManager<br/>(generation_ts.py)"]
        TensorHelper["TensorHelper<br/>(tensor_helper.py)"]
        TreeNode["TreeNode<br/>(tree_node.py)"]
        GenerationConfig["GenerationConfig<br/>(generation.py:15-25)"]
        GenerationTreeSearchConfig["GenerationTreeSearchConfig<br/>(generation_ts.py:19-35)"]
    end
    
    subgraph "External Dependencies"
        verl_DataProto["verl.DataProto"]
        actor_rollout_wg["actor_rollout_wg<br/>(vLLM inference)"]
        tokenizer["tokenizer<br/>(HuggingFace)"]
    end
    
    LLMGenerationManager --> TensorHelper
    LLMGenerationManager --> GenerationConfig
    LLMGenerationManager --> actor_rollout_wg
    LLMGenerationManager --> tokenizer
    LLMGenerationManager --> verl_DataProto
    
    LLMGenerationTreeSearchManager --> TensorHelper
    LLMGenerationTreeSearchManager --> TreeNode
    LLMGenerationTreeSearchManager --> GenerationTreeSearchConfig
    LLMGenerationTreeSearchManager --> actor_rollout_wg
    LLMGenerationTreeSearchManager --> tokenizer
    LLMGenerationTreeSearchManager --> verl_DataProto
```

**Sources:** [search_r1/llm_agent/generation.py:1-491](), [search_r1/llm_agent/generation_ts.py:1-869]()

### Key Classes and Their Roles

| Class | File | Purpose | Key Methods |
|-------|------|---------|-------------|
| `LLMGenerationManager` | generation.py:27-491 | Chain-based GRPO rollout manager | `run_llm_loop()`, `execute_predictions()`, `batch_search()` |
| `LLMGenerationTreeSearchManager` | generation_ts.py:37-869 | Tree-search based Tree-GRPO rollout manager | `run_llm_loop_tree_search()`, `gen_action_chain()` |
| `GenerationConfig` | generation.py:15-25 | Configuration for chain-based generation | Dataclass with max_turns, max_prompt_length, etc. |
| `GenerationTreeSearchConfig` | generation_ts.py:19-35 | Configuration for tree-search generation | Extends GenerationConfig with m, n, l, k parameters |
| `TensorHelper` | tensor_helper.py | Tensor manipulation utilities | `concatenate_with_padding()`, `create_attention_mask()` |
| `TreeNode` | tree_node.py | Tree structure for Tree-GRPO | `add_child()`, `sample_leaf()`, `calculate_final_score_from_root()` |

**Sources:** [search_r1/llm_agent/generation.py:15-491](), [search_r1/llm_agent/generation_ts.py:19-869]()

---

## Generation Managers: Detailed Architecture

The two generation managers implement different rollout strategies but share common infrastructure.

### Shared Components and Differences

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        TensorHelper_shared["TensorHelper<br/>tensor manipulation"]
        tokenizer_shared["tokenizer<br/>text ↔ tokens"]
        actor_rollout_shared["actor_rollout_wg<br/>vLLM inference"]
        search_api["search API<br/>HTTP requests"]
    end
    
    subgraph "LLMGenerationManager (Baseline)"
        config_grpo["GenerationConfig<br/>max_turns, max_prompt_length"]
        run_llm_loop["run_llm_loop()<br/>lines 225-334"]
        update_rolling["_update_rolling_state()<br/>lines 95-120"]
        postprocess["_postprocess_responses()<br/>lines 56-77"]
        execute["execute_predictions()<br/>lines 368-420"]
    end
    
    subgraph "LLMGenerationTreeSearchManager (Tree-GRPO)"
        config_ts["GenerationTreeSearchConfig<br/>m, n, l, k params"]
        run_tree_search["run_llm_loop_tree_search()<br/>lines 554-708"]
        gen_action_chain["gen_action_chain()<br/>lines 279-553"]
        TreeNode_component["TreeNode<br/>tree structure"]
        reward_fn["reward_fn<br/>score calculation"]
    end
    
    TensorHelper_shared --> run_llm_loop
    TensorHelper_shared --> run_tree_search
    tokenizer_shared --> run_llm_loop
    tokenizer_shared --> run_tree_search
    actor_rollout_shared --> run_llm_loop
    actor_rollout_shared --> run_tree_search
    search_api --> execute
    search_api --> run_tree_search
    
    config_grpo --> run_llm_loop
    run_llm_loop --> update_rolling
    run_llm_loop --> postprocess
    run_llm_loop --> execute
    
    config_ts --> run_tree_search
    run_tree_search --> gen_action_chain
    gen_action_chain --> TreeNode_component
    run_tree_search --> reward_fn
```

**Sources:** [search_r1/llm_agent/generation.py:27-491](), [search_r1/llm_agent/generation_ts.py:37-869]()

### Method Mapping: LLMGenerationManager

| Method Name | Lines | Purpose | Returns |
|-------------|-------|---------|---------|
| `__init__()` | 28-45 | Initialize manager with tokenizer, actor, and config | None |
| `run_llm_loop()` | 225-334 | Main generation loop for chain-based rollout | DataProto with responses |
| `_batch_tokenize()` | 47-54 | Tokenize list of strings | torch.Tensor |
| `_postprocess_responses()` | 56-77 | Stop at `</search>` or `</answer>` tags | Tuple[torch.Tensor, List[str]] |
| `_process_next_obs()` | 79-93 | Tokenize and truncate observations | torch.Tensor |
| `_update_rolling_state()` | 95-120 | Concatenate prompt + response + obs | DataProto |
| `_update_right_side()` | 147-169 | Update response state with info mask | Dict |
| `_generate_with_gpu_padding()` | 174-223 | Handle multi-GPU padding requirements | DataProto |
| `execute_predictions()` | 368-420 | Execute search/answer actions | Tuple[List, List, List, List] |
| `postprocess_predictions()` | 422-451 | Parse `<search>` and `<answer>` tags | Tuple[List, List] |
| `batch_search()` | 453-463 | Batch search API calls | List[str] |

**Sources:** [search_r1/llm_agent/generation.py:27-491]()

### Method Mapping: LLMGenerationTreeSearchManager

| Method Name | Lines | Purpose | Returns |
|-------------|-------|---------|---------|
| `__init__()` | 38-59 | Initialize with reward_fn in addition to base params | None |
| `run_llm_loop_tree_search()` | 554-708 | Main tree-search loop with m trees, l iterations | DataProto with token_level_scores |
| `gen_action_chain()` | 279-553 | Generate action chain from node_list | None (updates TreeNodes) |
| `_get_action_log_probs()` | 273-277 | Average log probabilities across tokens | torch.Tensor |
| `_update_right_side()` | 177-216 | Update response with turns_mask tracking | Dict with turns_mask |
| `_info_masked_concatenate_with_padding()` | 140-174 | Concatenate with info mask and turns mask | Tuple[torch.Tensor, torch.Tensor, torch.Tensor] |

**Sources:** [search_r1/llm_agent/generation_ts.py:37-869]()

---

## Configuration Dataclasses

Both generation managers use dataclass-based configuration objects to manage hyperparameters.

### Configuration Parameters

```mermaid
graph LR
    subgraph "GenerationConfig"
        max_turns_g["max_turns: int<br/>Max action steps"]
        max_start_length_g["max_start_length: int<br/>Initial prompt length"]
        max_prompt_length_g["max_prompt_length: int<br/>Total context limit"]
        max_response_length_g["max_response_length: int<br/>LLM generation limit"]
        max_obs_length_g["max_obs_length: int<br/>Search result limit"]
        num_gpus_g["num_gpus: int<br/>GPU count for padding"]
        search_url_g["search_url: str<br/>Search API endpoint"]
        topk_g["topk: int<br/>Top-k search results"]
    end
    
    subgraph "GenerationTreeSearchConfig (extends GenerationConfig)"
        m["m: int<br/>Number of initial trees"]
        n["n: int<br/>Nodes to expand per iteration"]
        l["l: int<br/>Number of expansion iterations"]
        k["k: int<br/>Final samples per tree"]
        reward_mode["reward_mode: str<br/>'tree_diff' or 'base'"]
        expand_mode["expand_mode: str<br/>'random' or other"]
    end
    
    GenerationConfig --> GenerationTreeSearchConfig
```

**Sources:** [search_r1/llm_agent/generation.py:15-25](), [search_r1/llm_agent/generation_ts.py:19-35]()

### Configuration Usage Example

The configuration objects are instantiated and passed to generation managers:

| Parameter | Baseline GRPO | Tree-GRPO | Purpose |
|-----------|---------------|-----------|---------|
| `max_turns` | 4 | 3 | Maximum ReAct action steps |
| `max_prompt_length` | 4096 | 4096 | Context window limit |
| `num_gpus` | 2-8 | 2-8 | GPU count for batch padding |
| `search_url` | http://127.0.0.1:8000/retrieve | http://127.0.0.1:8000/retrieve | Retrieval API endpoint |
| `topk` | 3 | 3 | Number of search results |
| `m` | N/A | 2-4 | Initial tree count |
| `n` | N/A | 2 | Expansion nodes per iteration |
| `l` | N/A | 1 | Expansion iterations |
| `k` | N/A | 3-4 | Samples per tree |

**Sources:** [search_r1/llm_agent/generation.py:558-568](), [search_r1/llm_agent/generation_ts.py:936-952]()

---

## Data Flow: Generation Managers

The following diagram shows how data flows through the generation managers during rollout.

### LLMGenerationManager Data Flow

```mermaid
sequenceDiagram
    participant Trainer as "veRL Trainer"
    participant Manager as "LLMGenerationManager"
    participant TensorHelper as "TensorHelper"
    participant ActorRollout as "actor_rollout_wg"
    participant SearchAPI as "Search API"
    
    Trainer->>Manager: gen_batch (DataProto)
    Manager->>Manager: initialize rollings, active_mask
    
    loop max_turns iterations
        Manager->>TensorHelper: cut_to_effective_len(rollings)
        TensorHelper-->>Manager: trimmed rollings
        
        Manager->>ActorRollout: generate_sequences(rollings)
        ActorRollout-->>Manager: gen_output with responses
        
        Manager->>Manager: _postprocess_responses()
        Manager->>Manager: execute_predictions()
        Manager->>SearchAPI: batch_search(queries)
        SearchAPI-->>Manager: search_results
        
        Manager->>TensorHelper: concatenate_with_padding()
        TensorHelper-->>Manager: new_input_ids
        
        Manager->>Manager: update active_mask
    end
    
    Manager->>Manager: _compose_final_output()
    Manager-->>Trainer: final_output (DataProto)
```

**Sources:** [search_r1/llm_agent/generation.py:225-366]()

### LLMGenerationTreeSearchManager Data Flow

```mermaid
sequenceDiagram
    participant Trainer as "veRL Trainer"
    participant Manager as "LLMGenerationTreeSearchManager"
    participant TreeNode as "TreeNode instances"
    participant ActorRollout as "actor_rollout_wg"
    participant RewardFn as "reward_fn"
    
    Trainer->>Manager: gen_batch (DataProto)
    Manager->>Manager: create m root TreeNodes
    Manager->>Manager: gen_action_chain(root_list)
    
    loop l expansion iterations
        Manager->>TreeNode: get_expand_node(n)
        TreeNode-->>Manager: expansion_node_list
        
        Manager->>Manager: prepare expand_gen_batch
        Manager->>Manager: gen_action_chain(expansion_node_list)
        
        loop Action chain generation
            Manager->>ActorRollout: generate_sequences()
            ActorRollout-->>Manager: responses with log_probs
            Manager->>Manager: execute_predictions()
            Manager->>TreeNode: create child nodes
        end
    end
    
    Manager->>TreeNode: sample_leaf(k) for each tree
    TreeNode-->>Manager: final_node_list
    
    Manager->>RewardFn: compute rewards
    RewardFn-->>Manager: original_scores
    
    Manager->>TreeNode: set_leaf_original_score()
    Manager->>TreeNode: calculate_final_score_from_root()
    Manager->>TreeNode: get_token_level_score_from_leaf()
    
    Manager->>Manager: compose final_output
    Manager-->>Trainer: final_output with token_level_scores
```

**Sources:** [search_r1/llm_agent/generation_ts.py:554-708]()

---

## Helper Modules

The `llm_agent` subpackage includes two critical helper modules that are shared by both generation managers.

### TensorHelper

The `TensorHelper` class provides tensor manipulation utilities for handling variable-length sequences, padding, and masking operations.

**Key Responsibilities:**
- Concatenate tensors with padding alignment
- Create attention masks from input_ids
- Generate position_ids from attention masks
- Truncate sequences to effective length
- Handle left-padding vs right-padding

**Common Methods (Inferred from Usage):**
- `concatenate_with_padding(tensors: List[torch.Tensor]) -> torch.Tensor` - lines 99-103, 114-118
- `create_attention_mask(input_ids: torch.Tensor) -> torch.Tensor` - lines 106, 121
- `create_position_ids(attention_mask: torch.Tensor) -> torch.Tensor` - lines 107, 122
- `cut_to_effective_len(batch: Dict, keys: List[str]) -> Dict` - lines 243-246
- `pad_and_stack(tensors: List[torch.Tensor], pad_to_left: bool) -> torch.Tensor` - lines 313-315
- `_example_level_pad(tensor, strings, mask) -> Tuple` - lines 256, 302

**Sources:** [search_r1/llm_agent/generation.py:40-45](), [search_r1/llm_agent/generation_ts.py:52-57]()

### TreeNode

The `TreeNode` class implements the tree data structure for Tree-GRPO's hierarchical exploration strategy.

**Key Responsibilities:**
- Maintain parent-child relationships
- Store rollout state (input_ids, responses, masks)
- Track search tree metadata (depth, is_leaf, is_active)
- Implement tree traversal (DFS, leaf sampling)
- Calculate differential rewards across subtrees

**Core Attributes (Inferred from Usage):**
- `tree_uid: str` - Unique identifier for tree
- `node_uid: str` - Unique identifier for node
- `prompts: torch.Tensor` - Initial prompt
- `input_ids: torch.Tensor` - Full sequence
- `responses: torch.Tensor` - Response tokens
- `responses_with_info_mask: torch.Tensor` - Response with info masked
- `turns_mask: torch.Tensor` - Turn-level masking
- `parent_node: TreeNode` - Parent reference
- `children: List[TreeNode]` - Child nodes
- `is_root: bool` - Root node flag
- `is_leaf: bool` - Leaf node flag
- `depth: int` - Distance from root
- `reward_mode: str` - Reward calculation mode

**Core Methods (Inferred from Usage):**
- `add_child(child: TreeNode)` - line 447, 546
- `get_expand_node(n: int, mode: str) -> List[TreeNode]` - line 600
- `sample_leaf(k: int) -> List[TreeNode]` - line 632
- `set_leaf_original_score(score: float)` - line 670
- `calculate_final_score_from_root()` - line 674
- `get_token_level_score_from_leaf() -> torch.Tensor` - line 678
- `check_all_nodes_child()` - line 630
- `delete_tree_from_root()` - line 705

**Sources:** [search_r1/llm_agent/generation_ts.py:426-547](), [search_r1/llm_agent/generation.py:13]()

---

## Integration Points

The generation managers integrate with external components through well-defined interfaces.

### External Dependencies

```mermaid
graph TB
    subgraph "search_r1.llm_agent"
        LLMGen["LLMGenerationManager<br/>LLMGenerationTreeSearchManager"]
    end
    
    subgraph "veRL Framework"
        DataProto["DataProto<br/>Data container"]
        ActorRollout["actor_rollout_wg<br/>vLLM worker group"]
        Trainer["RayPPOTrainer<br/>RL training loop"]
    end
    
    subgraph "HuggingFace"
        Tokenizer["tokenizer<br/>AutoTokenizer"]
    end
    
    subgraph "Retrieval Services"
        SearchAPI["HTTP API<br/>POST /retrieve"]
    end
    
    subgraph "Reward Functions"
        RewardManager["RewardManager<br/>Score computation"]
    end
    
    Trainer -->|"gen_batch"| LLMGen
    LLMGen -->|"final_output"| Trainer
    
    LLMGen -->|"generate_sequences()"| ActorRollout
    ActorRollout -->|"responses, log_probs"| LLMGen
    
    LLMGen -->|"tokenize()"| Tokenizer
    Tokenizer -->|"input_ids"| LLMGen
    
    LLMGen -->|"POST queries"| SearchAPI
    SearchAPI -->|"search_results"| LLMGen
    
    LLMGen -->|"final_output"| RewardManager
    RewardManager -->|"scores"| LLMGen
```

**Sources:** [search_r1/llm_agent/generation.py:1-491](), [search_r1/llm_agent/generation_ts.py:1-869]()

### DataProto Interface

The `verl.DataProto` class is the primary data container used throughout the system. Generation managers consume and produce DataProto objects.

**DataProto Structure:**
```python
# Input to generation managers
gen_batch = DataProto.from_dict(
    tensors={
        'prompts': torch.Tensor,          # Initial prompts
        'input_ids': torch.Tensor,        # Tokenized prompts
        'attention_mask': torch.Tensor,   # Attention mask
        'position_ids': torch.Tensor,     # Position IDs
    },
    non_tensors={
        'uid': np.array,                  # Example IDs
        'data_source': np.array,          # Dataset source
        'reward_model': np.array,         # Ground truth data
    }
)

# Output from generation managers
final_output = DataProto(
    batch={
        'prompts': torch.Tensor,
        'responses': torch.Tensor,        # Generated responses
        'input_ids': torch.Tensor,        # Full sequences
        'attention_mask': torch.Tensor,
        'info_mask': torch.Tensor,        # Information masking
        'position_ids': torch.Tensor,
        'token_level_scores': torch.Tensor,  # Tree-GRPO only
        'turns_mask': torch.Tensor,       # Tree-GRPO only
    },
    non_tensor_batch={
        'uid': np.array,
        'data_source': np.array,
        'reward_model': np.array,
        'tree_uid': np.array,             # Tree-GRPO only
    },
    meta_info={
        'turns_stats': List[int],         # Action counts
        'active_mask': List[bool],        # Active flags
        'valid_action_stats': List[int],  # Valid actions
        'valid_search_stats': List[int],  # Search actions
    }
)
```

**Sources:** [search_r1/llm_agent/generation.py:225-366](), [search_r1/llm_agent/generation_ts.py:554-708]()

---

## Package Organization Summary

### File-to-Component Mapping

| File Path | Primary Classes | Lines | Purpose |
|-----------|----------------|-------|---------|
| `search_r1/__init__.py` | - | 1 | Package marker |
| `search_r1/llm_agent/__init__.py` | - | 1 | Subpackage marker |
| `search_r1/llm_agent/generation.py` | `LLMGenerationManager`, `GenerationConfig` | 491 | Chain-based GRPO rollout |
| `search_r1/llm_agent/generation_ts.py` | `LLMGenerationTreeSearchManager`, `GenerationTreeSearchConfig` | 1024 | Tree-search based Tree-GRPO rollout |
| `search_r1/llm_agent/tensor_helper.py` | `TensorHelper`, `TensorConfig` | Unknown | Tensor manipulation utilities |
| `search_r1/llm_agent/tree_node.py` | `TreeNode` | Unknown | Tree data structure |

### Import Dependencies

The package maintains clear separation of concerns through its import structure:

```python
# generation.py imports
from .tensor_helper import TensorHelper, TensorConfig
from .tree_node import TreeNode, DEBUG, dprint
from verl import DataProto
from verl.utils.tracking import Tracking

# generation_ts.py imports  
from .tensor_helper import TensorHelper, TensorConfig
from .tree_node import TreeNode, DEBUG, dprint
from verl import DataProto
from verl.utils.tracking import Tracking
```

**Sources:** [search_r1/llm_agent/generation.py:1-13](), [search_r1/llm_agent/generation_ts.py:1-16]()

---

## Usage Patterns

The generation managers are typically instantiated and used within the veRL training framework as follows:

### Baseline GRPO Usage

```python
# Initialization (generation.py:558-573)
gen_config = GenerationConfig(
    max_turns=4,
    max_start_length=2048,
    max_prompt_length=4096,
    max_response_length=500,
    max_obs_length=500,
    num_gpus=2,
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,
)
generation_manager = LLMGenerationManager(
    tokenizer=tokenizer,
    actor_rollout_wg=actor_rollout_wg,
    config=gen_config
)

# Execution (generation.py:633)
final_output = generation_manager.run_llm_loop(gen_batch, initial_input_ids)
```

### Tree-GRPO Usage

```python
# Initialization (generation_ts.py:936-958)
gen_config = GenerationTreeSearchConfig(
    max_turns=3,
    max_start_length=2048,
    max_prompt_length=4096,
    max_response_length=500,
    max_obs_length=500,
    num_gpus=2,
    search_url="http://127.0.0.1:8000/retrieve",
    topk=3,
    m=2,  # Number of trees
    n=2,  # Expansion nodes
    l=1,  # Expansion iterations
    k=3,  # Samples per tree
    reward_mode='tree_diff',
    expand_mode='random',
)
generation_manager = LLMGenerationTreeSearchManager(
    tokenizer=tokenizer,
    actor_rollout_wg=actor_rollout_wg,
    reward_fn=reward_fn,
    config=gen_config
)

# Execution (generation_ts.py:1018)
final_output = generation_manager.run_llm_loop_tree_search(gen_batch, initial_input_ids)
```

**Sources:** [search_r1/llm_agent/generation.py:558-633](), [search_r1/llm_agent/generation_ts.py:936-1018]()