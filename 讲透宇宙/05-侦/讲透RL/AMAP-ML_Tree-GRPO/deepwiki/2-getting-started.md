<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 2 Getting Started · fetched 2026-12-07 -->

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

