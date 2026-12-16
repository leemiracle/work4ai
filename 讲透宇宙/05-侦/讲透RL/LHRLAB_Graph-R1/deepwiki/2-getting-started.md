<!-- source: DeepWiki mcp.deepwiki.com · repo LHRLAB/Graph-R1 · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides the complete setup and initial configuration guide for Graph-R1, an end-to-end reinforcement learning framework for GraphRAG. It covers environment installation, dependencies, and basic system verification to get you ready to build knowledge hypergraphs and train models.

For a step-by-step walkthrough of the complete pipeline from data processing to inference, see [Quick Start Tutorial](#2.1). For detailed information about individual components, see [Core Systems](#3). For advanced configuration options, see [Configuration and Training](#5).

## Prerequisites

Before installing Graph-R1, ensure you have the following requirements:

### System Requirements
- **GPU Memory**: Minimum 4 x 48GB GPUs for training with models like Qwen2.5-3B-Instruct
- **CUDA**: CUDA 12.4 compatible GPU drivers
- **Python**: Python 3.11.11 (specifically tested version)
- **Operating System**: Linux (recommended for Ray distributed training)

### External Services
- **OpenAI API Key**: Required for n-ary relation extraction using GPT-4o-mini
- **Network Access**: For downloading models from Hugging Face and accessing external APIs

### Supported Datasets
Graph-R1 supports six QA datasets out of the box:
- 2WikiMultiHopQA
- HotpotQA  
- Musique
- NQ (Natural Questions)
- PopQA
- TriviaQA

Sources: [README.md:56-79]()

## Environment Installation

### Step 1: Create Conda Environment

```bash
conda create -n graphr1 python==3.11.11
conda activate graphr1
```

### Step 2: Install Core Dependencies

Install PyTorch with CUDA support:
```bash
pip3 install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu124
```

Install Flash Attention for efficient transformer operations:
```bash
pip3 install flash-attn --no-build-isolation
```

### Step 3: Install Graph-R1 Package

Install the Graph-R1 package in editable mode:
```bash
pip3 install -e .
pip3 install -r requirements.txt
```

### Step 4: Optional Development Tools

For debugging and development:
```bash
pip install debugpy==1.8.0
pip install "ray[default]" debugpy
```

Sources: [README.md:56-66]()

## Project Structure Overview

Understanding the Graph-R1 directory structure helps navigate the system effectively:

**Graph-R1 Code Organization and File Structure**
```mermaid
graph TD
    subgraph "Data Processing Pipeline"
        script_process["script_process.py<br/>--data_source argument"]
        datasets_dir["datasets/<br/>2WikiMultiHopQA, HotpotQA, etc"]
        parquet_files["*.parquet files<br/>processed format"]
    end
    
    subgraph "Knowledge Graph Construction"
        script_build["script_build.py<br/>--data_source argument"]
        openai_key["openai_api_key.txt<br/>GPT-4o-mini access"]
        expr_dir["expr/<br/>knowledge hypergraphs"]
        graphr1_core["graphr1/ module<br/>GraphR1 class"]
    end
    
    subgraph "Retrieval Service"
        script_api["script_api.py<br/>FastAPI server :8001"]
        faiss_indices["FAISS indices<br/>entities & hyperedges"]
    end
    
    subgraph "Training Infrastructure"
        run_grpo["run_grpo.sh<br/>-p -m -d parameters"]
        run_ppo["run_ppo.sh<br/>standard PPO"]
        run_rpp["run_rpp.sh<br/>REINFORCE++"]
        verl_trainer["verl.trainer.main_ppo<br/>distributed training"]
    end
    
    subgraph "Output Management"
        checkpoints_dir["checkpoints/<br/>model weights"]
        outputs_dir["outputs/<br/>training artifacts"]
        wandb_dir["wandb/<br/>experiment tracking"]
        log_files["*.log files<br/>result_*.log"]
    end
    
    datasets_dir --> script_process
    script_process --> parquet_files
    parquet_files --> script_build
    openai_key --> script_build
    script_build --> expr_dir
    script_build --> graphr1_core
    expr_dir --> script_api
    script_api --> faiss_indices
    
    parquet_files --> verl_trainer
    script_api --> verl_trainer
    run_grpo --> verl_trainer
    run_ppo --> verl_trainer
    run_rpp --> verl_trainer
    
    verl_trainer --> checkpoints_dir
    verl_trainer --> outputs_dir
    verl_trainer --> wandb_dir
    verl_trainer --> log_files
```

Sources: [.gitignore:173-187](), [README.md:69-92](), [README.md:72-117]()

## Initial Configuration

### Step 1: Set Up Data Directory

Create the required directory structure:
```bash
mkdir -p datasets/
mkdir -p expr/
mkdir -p outputs/
mkdir -p checkpoints/
```

The `datasets/` directory will contain your raw QA datasets, while `expr/` stores the processed knowledge hypergraphs.

### Step 2: Configure OpenAI API Access

Create your OpenAI API key file:
```bash
echo "your-openai-api-key-here" > openai_api_key.txt
```

This key is used by `script_build.py` for n-ary relation extraction with GPT-4o-mini.

### Step 3: Download Datasets

Download the supported datasets from the provided TeraBox link and place them in the `datasets/` directory. Each dataset should have its own subdirectory:

```
datasets/
├── 2WikiMultiHopQA/
├── HotpotQA/
├── Musique/
├── NQ/
├── PopQA/
└── TriviaQA/
```

Sources: [README.md:69-92](), [.gitignore:177-187]()

## System Components Verification

### Core Pipeline Verification Workflow

```mermaid
sequenceDiagram
    participant User
    participant script_process as "script_process.py"
    participant script_build as "script_build.py"
    participant GraphR1 as "GraphR1 System"
    participant script_api as "script_api.py"
    participant Training as "run_*.sh Scripts"
    
    User->>script_process: "python script_process.py --data_source 2WikiMultiHopQA"
    script_process-->>User: "Parquet files generated"
    
    User->>script_build: "python script_build.py --data_source 2WikiMultiHopQA"
    script_build->>GraphR1: "Extract n-ary relations"
    GraphR1-->>script_build: "Knowledge hypergraph"
    script_build-->>User: "expr/ directory populated"
    
    User->>script_api: "python script_api.py --data_source 2WikiMultiHopQA"
    script_api-->>User: "Retrieve server on port 8001"
    
    User->>Training: "bash run_grpo.sh -p model -m model -d dataset"
    Training-->>User: "Model training initiated"
```

### Step 1: Verify Data Processing

Test the data preprocessing pipeline:
```bash
python script_process.py --data_source 2WikiMultiHopQA
```

This should create processed parquet files in the dataset directory. Check for successful completion without errors.

### Step 2: Verify Knowledge Graph Construction

Test the hypergraph building process:
```bash
python script_build.py --data_source 2WikiMultiHopQA
```

This process will:
- Extract n-ary relations using GPT-4o-mini
- Build knowledge hypergraph structures
- Create FAISS indices for vector search
- Populate the `expr/2WikiMultiHopQA/` directory

### Step 3: Verify Retrieve Server

Start the knowledge retrieval API:
```bash
python script_api.py --data_source 2WikiMultiHopQA
```

The server should start on port 8001. You can verify it's running by checking the process:
```bash
lsof -i :8001
```

### Step 4: Verify Training Environment

Test that the training environment is properly configured:
```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import ray; print('Ray import successful')"
```

Sources: [README.md:72-122]()

## Port Management

Graph-R1 uses specific ports for different services:

| Service | Port | Script | Purpose |
|---------|------|--------|---------|
| Retrieve Server | 8001 | `script_api.py` | Knowledge retrieval API |
| vLLM Server | 8002 | Inference scripts | Model serving |

To check which ports are in use:
```bash
lsof -i :8001
lsof -i :8002
```

To terminate services on these ports:
```bash
fuser -k 8001/tcp
fuser -k 8002/tcp
```

Sources: [README.md:94-122]()

## Next Steps

Once you have completed the installation and verification:

1. **For a complete walkthrough**: Follow the [Quick Start Tutorial](#2.1) to run the full pipeline on 2WikiMultiHopQA
2. **For understanding components**: Read [Core Systems](#3) to learn about knowledge graph construction, training, and inference
3. **For training configuration**: See [Configuration and Training](#5) to understand RL algorithms and parameters
4. **For development setup**: Check [Development Environment](#5.2) for advanced development workflows

## Troubleshooting

### Common Issues

**CUDA Out of Memory**: Ensure you have sufficient GPU memory (4 x 48GB for training)
**Port Already in Use**: Use `fuser -k PORT/tcp` to free up ports
**OpenAI API Issues**: Verify your API key is correctly set in `openai_api_key.txt`
**Missing Dependencies**: Re-run `pip3 install -r requirements.txt`

### Log Files

Graph-R1 generates log files for major operations:
- `result_build_*.log`: Knowledge graph construction logs
- `result_api_*.log`: Retrieve server logs  
- `result_run_*.log`: Training logs

Check these files for detailed error information if issues occur.

Sources: [README.md:85-91](), [README.md:96-102](), [README.md:107-117]()

---

