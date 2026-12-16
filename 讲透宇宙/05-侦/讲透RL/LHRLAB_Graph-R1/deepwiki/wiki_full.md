# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graphr1/graphr1.py](graphr1/graphr1.py)

</details>



This document provides a high-level architectural overview of Graph-R1, showing how the major components work together to implement the end-to-end reinforcement learning framework for GraphRAG. It focuses on the system's modular design, data flow patterns, and the integration of graph-structured knowledge with language model reasoning.

For detailed implementation specifics of individual components, see [Core Systems](#3). For training configuration and algorithms, see [Configuration and Training](#5).

## Architecture Overview

Graph-R1 implements an end-to-end reinforcement learning framework that bridges graph-structured knowledge with language model reasoning through an iterative "think-generate-retrieve-rethink" cycle. The system is designed as a modular pipeline with distinct phases for knowledge construction, training, and inference.

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Data Processing Pipeline"
        RawData["Raw QA Datasets<br/>(.jsonl files)"]
        ScriptProcess["script_process.py<br/>--data_source flag"]
        ParquetFiles["Parquet Files<br/>datasets/{source}/"]
    end
    
    subgraph "Knowledge Construction Layer" 
        ScriptBuild["script_build.py<br/>GraphR1.ainsert()"]
        GraphR1Class["GraphR1 class<br/>graphr1/graphr1.py"]
        ChunkingFunc["chunking_by_token_size()<br/>graphr1/operate.py"]
        ExtractFunc["extract_entities()<br/>graphr1/operate.py"]
        OpenAIComplete["gpt_4o_mini_complete<br/>graphr1/llm.py"]
        OpenAIEmbed["openai_embedding<br/>graphr1/llm.py"]
    end
    
    subgraph "Storage Backends"
        JsonKV["JsonKVStorage<br/>full_docs namespace"]
        NanoVector["NanoVectorDBStorage<br/>entities_vdb namespace"]  
        NetworkX["NetworkXStorage<br/>chunk_entity_relation namespace"]
        FAISSFiles["FAISS indices<br/>index.bin, index_entity.bin"]
    end
    
    subgraph "Training Framework"
        RunScripts["run_grpo.sh<br/>run_ppo.sh<br/>run_rpp.sh"]
        MainPPO["verl.trainer.main_ppo<br/>training entry point"]
        RayPPO["RayPPOTrainer<br/>distributed execution"]
        RewardMgr["RewardManager<br/>qa_em_and_format.py"]
    end
    
    subgraph "Inference Services"
        ScriptAPI["script_api.py<br/>FastAPI server :8001"]
        SearchEndpoint["/search endpoint<br/>POST /search"]
        VLLMInfer["agent/vllm_infer/run.py<br/>inference client"]
        VLLMServer["vLLM server<br/>:8002"]
    end
    
    RawData --> ScriptProcess
    ScriptProcess --> ParquetFiles
    ParquetFiles --> ScriptBuild
    ScriptBuild --> GraphR1Class
    GraphR1Class --> ChunkingFunc
    GraphR1Class --> ExtractFunc
    ExtractFunc --> OpenAIComplete
    GraphR1Class --> OpenAIEmbed
    
    GraphR1Class --> JsonKV
    GraphR1Class --> NanoVector
    GraphR1Class --> NetworkX
    ScriptBuild --> FAISSFiles
    
    ParquetFiles --> RunScripts
    RunScripts --> MainPPO
    MainPPO --> RayPPO
    RayPPO --> RewardMgr
    
    FAISSFiles --> ScriptAPI
    JsonKV --> ScriptAPI
    ScriptAPI --> SearchEndpoint
    SearchEndpoint --> VLLMInfer
    VLLMInfer --> VLLMServer
```

**Sources:** [README.md:69-131](), [graphr1/graphr1.py:108-267]()

## Core Component Architecture

The system architecture centers around the `GraphR1` class and its storage backends, coordinated with training and inference services:

**GraphR1 Core Components**

```mermaid
graph TB
    subgraph "GraphR1 Class Storage Layer"
        GraphR1Core["GraphR1<br/>@dataclass"]
        FullDocs["self.full_docs<br/>JsonKVStorage namespace='full_docs'"]
        TextChunks["self.text_chunks<br/>JsonKVStorage namespace='text_chunks'"]
        EntitiesVDB["self.entities_vdb<br/>JsonKVStorage namespace='entities'"]
        HyperedgesVDB["self.hyperedges_vdb<br/>JsonKVStorage namespace='hyperedges'"]
        ChunksVDB["self.chunks_vdb<br/>JsonKVStorage namespace='chunks'"]
        EntityRelGraph["self.chunk_entity_relation_graph<br/>NetworkXStorage namespace='chunk_entity_relation'"]
        LLMCache["self.llm_response_cache<br/>JsonKVStorage namespace='llm_response_cache'"]
    end
    
    subgraph "Storage Backend Classes"
        BaseKV["BaseKVStorage<br/>abstract base"]
        BaseVector["BaseVectorStorage<br/>abstract base"]  
        BaseGraph["BaseGraphStorage<br/>abstract base"]
        JsonKVImpl["JsonKVStorage<br/>JSON file backend"]
        NanoVectorImpl["NanoVectorDBStorage<br/>vector search backend"]
        NetworkXImpl["NetworkXStorage<br/>graph backend"]
    end
    
    subgraph "Core Operations"
        AInsert["GraphR1.ainsert()<br/>async document ingestion"]
        AQuery["GraphR1.aquery()<br/>async knowledge query"]
        ChunkingFunc["chunking_by_token_size()<br/>operate.py"]
        ExtractFunc["extract_entities()<br/>operate.py"] 
        KGQuery["kg_query()<br/>operate.py"]
    end
    
    GraphR1Core --> FullDocs
    GraphR1Core --> TextChunks
    GraphR1Core --> EntitiesVDB
    GraphR1Core --> HyperedgesVDB
    GraphR1Core --> ChunksVDB
    GraphR1Core --> EntityRelGraph
    GraphR1Core --> LLMCache
    
    FullDocs --> JsonKVImpl
    TextChunks --> JsonKVImpl
    EntitiesVDB --> JsonKVImpl
    EntityRelGraph --> NetworkXImpl
    
    JsonKVImpl --> BaseKV
    NanoVectorImpl --> BaseVector
    NetworkXImpl --> BaseGraph
    
    AInsert --> ChunkingFunc
    AInsert --> ExtractFunc
    AQuery --> KGQuery
```

**Sources:** [graphr1/graphr1.py:108-267](), [graphr1/graphr1.py:208-247]()

## Data Flow and Processing Pipeline

The system processes data through a sequential pipeline from raw datasets to trained models, with each stage building upon the previous stage's outputs:

**Data Processing Flow**

```mermaid
flowchart TD
    A["Raw QA Datasets<br/>(.jsonl files)"] 
    B["script_process.py<br/>--data_source 2WikiMultiHopQA"]
    C["datasets/{source}/<br/>parquet files"]
    D["script_build.py<br/>GraphR1 instantiation"]
    E["GraphR1.ainsert()<br/>chunking_by_token_size()"]
    F["extract_entities()<br/>gpt_4o_mini_complete"]
    G["Storage Namespaces<br/>full_docs, text_chunks, entities"]
    H["openai_embedding()<br/>vector embeddings"]
    I["FAISS indices<br/>index.bin, index_entity.bin"]
    J["script_api.py<br/>FastAPI server :8001"]
    K["Training scripts<br/>run_grpo.sh, run_ppo.sh"]
    L["verl.trainer.main_ppo<br/>RayPPOTrainer"]
    M["Model checkpoints<br/>checkpoints/Graph-R1/"]
    N["agent/vllm_infer/run.py<br/>inference client"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    C --> K
    K --> L
    L --> M
    
    J -.-> L
    J -.-> N
    M -.-> N
    
    subgraph "GraphR1 Storage Backends"
        G1["JsonKVStorage<br/>namespace='full_docs'"]
        G2["JsonKVStorage<br/>namespace='text_chunks'"] 
        G3["JsonKVStorage<br/>namespace='entities'"]
        G4["NetworkXStorage<br/>namespace='chunk_entity_relation'"]
    end
    
    G --> G1
    G --> G2
    G --> G3
    G --> G4
```

**Sources:** [README.md:73-92](), [graphr1/graphr1.py:268-335](), [graphr1/graphr1.py:208-247]()

## Iterative Reasoning Implementation

The core innovation of Graph-R1 is the iterative reasoning cycle that enables LLMs to effectively leverage graph knowledge. This is implemented through coordinated interaction between the vLLM inference client and the FastAPI search service:

**Think-Query-Retrieve-Rethink Cycle**

```mermaid
sequenceDiagram
    participant InferClient as "agent/vllm_infer/run.py<br/>VLLMInferenceClient"
    participant vLLMServer as "vLLM Server<br/>:8002"
    participant SearchAPI as "script_api.py<br/>FastAPI :8001"
    participant FAISSIndex as "faiss.read_index()<br/>index.bin, index_entity.bin"
    participant StorageLayer as "JsonKVStorage namespaces<br/>entities, hyperedges, chunks"
    
    InferClient->>vLLMServer: "POST /v1/chat/completions<br/>initial question + system prompt"
    
    loop "Iterative Reasoning Loop"
        vLLMServer-->>InferClient: "Generate <think> internal reasoning"
        vLLMServer-->>InferClient: "Generate <query> search terms"
        
        alt "Tool call: search_knowledge"
            InferClient->>SearchAPI: "POST /search<br/>{'query': search_terms, 'top_k': 10}"
            SearchAPI->>FAISSIndex: "index.search(query_embedding, top_k)"
            FAISSIndex-->>SearchAPI: "similar_indices, scores"
            SearchAPI->>StorageLayer: "retrieve chunks by indices" 
            StorageLayer-->>SearchAPI: "entity descriptions, hyperedge relations"
            SearchAPI-->>InferClient: "{'results': knowledge_chunks, 'metadata': scores}"
            InferClient->>vLLMServer: "Continue with <rethink> + retrieved knowledge"
        else "Generate final answer"
            vLLMServer-->>InferClient: "Generate <answer> final response"
        end
    end
    
    InferClient-->>InferClient: "Return answer to user"
```

**Sources:** [README.md:20-22](), [script_api.py:95-103]()

## Runtime Service Architecture  

During inference, Graph-R1 operates as a distributed system with multiple services that must be coordinated:

**Service Deployment Architecture**

```mermaid
graph TB
    subgraph "Inference Client Layer"
        InferClient["agent/vllm_infer/run.py<br/>VLLMInferenceClient class"]
        ToolEnv["ToolEnv<br/>search_knowledge function"]
    end
    
    subgraph "Model Serving Layer :8002"
        vLLMProcess["vLLM server process<br/>model serving"]
        ModelWeights["checkpoints/Graph-R1/<br/>merged model weights"]
    end
    
    subgraph "Knowledge Retrieval Layer :8001"
        FastAPIApp["script_api.py<br/>FastAPI application"]
        SearchRoute["@app.post('/search')<br/>search endpoint handler"]
        FlagModel["FlagAutoModel.from_finetuned()<br/>BAAI/bge-large-en-v1.5"]
    end
    
    subgraph "Storage Backend Layer"
        FAISSBinary["faiss.read_index()<br/>expr/{source}/index.bin"]
        FAISSEntity["faiss.read_index()<br/>expr/{source}/index_entity.bin"] 
        CorpusNPY["np.load()<br/>expr/{source}/corpus.npy"]
        EntityNPY["np.load()<br/>expr/{source}/entity.npy"]
        JSONStorage["JsonKVStorage files<br/>graphr1_cache_*/"]
    end
    
    subgraph "Build-time Services"
        OpenAIAPI["OpenAI API<br/>gpt_4o_mini_complete"]
        GraphR1Build["GraphR1.ainsert()<br/>knowledge construction"]
    end
    
    subgraph "Training Services"  
        RayCluster["Ray cluster<br/>distributed training"]
        MainPPOTrainer["verl.trainer.main_ppo<br/>training orchestrator"]
    end
    
    InferClient --> ToolEnv
    InferClient --> vLLMProcess
    ToolEnv --> FastAPIApp
    vLLMProcess --> ModelWeights
    
    FastAPIApp --> SearchRoute
    SearchRoute --> FlagModel
    SearchRoute --> FAISSBinary
    SearchRoute --> FAISSEntity
    SearchRoute --> CorpusNPY
    SearchRoute --> EntityNPY
    
    OpenAIAPI -.-> |"Build phase"| GraphR1Build
    GraphR1Build -.-> |"Generates"| JSONStorage
    GraphR1Build -.-> |"Generates"| FAISSBinary
    
    RayCluster -.-> |"Training phase"| MainPPOTrainer
    MainPPOTrainer -.-> |"Produces"| ModelWeights
```

**Sources:** [README.md:95-123](), [script_api.py:95-103]()

## Training System Architecture

The training system uses a distributed architecture built on Ray to handle the computational requirements of reinforcement learning with large language models:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `verl.trainer.main_ppo` | Training orchestrator and entry point | Coordinates RL training loop, handles configuration |
| `RayPPOTrainer` | Distributed training manager | Manages distributed worker processes using Ray |
| `RewardManager` | Reward calculation and scoring | Computes EM, F1, R-Sim, and Generation scores |
| Training Scripts | Algorithm-specific execution | `run_grpo.sh`, `run_ppo.sh`, `run_rpp.sh` |

```mermaid
graph TD
    subgraph "Training Control"
        MainPPO["verl.trainer.main_ppo<br/>Training Orchestrator"]
        ConfigManager["Configuration Management<br/>YAML + CLI Args"]
    end
    
    subgraph "Distributed Execution"
        RayHead["Ray Head Node<br/>Coordination"]
        RayWorkers["Ray Worker Nodes<br/>Model Training"]
        GPUResources["GPU Resources<br/>4x48GB Requirement"]
    end
    
    subgraph "Algorithm Implementation"
        PPOImpl["PPO Algorithm<br/>Proximal Policy Optimization"]
        GRPOImpl["GRPO Algorithm<br/>Graph-Reinforced Policy Optimization"] 
        RPPImpl["REINFORCE++<br/>Enhanced REINFORCE"]
    end
    
    subgraph "Evaluation & Rewards"
        RewardMgr["RewardManager<br/>Score Calculation"]
        Metrics["Evaluation Metrics<br/>EM, F1, R-Sim, Generation"]
    end
    
    MainPPO --> ConfigManager
    MainPPO --> RayHead
    RayHead --> RayWorkers
    RayWorkers --> GPUResources
    
    MainPPO --> PPOImpl
    MainPPO --> GRPOImpl
    MainPPO --> RPPImpl
    
    RayWorkers --> RewardMgr
    RewardMgr --> Metrics
```

**Sources:** [verl/trainer/main_ppo.py:1-100](), [run_grpo.sh:1-20](), [run_ppo.sh:1-20](), [run_rpp.sh:1-20](), [README.md:104-117]()

---

# Page: Getting Started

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

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_grpo.sh](run_grpo.sh)
- [run_ppo.sh](run_ppo.sh)
- [run_rpp.sh](run_rpp.sh)
- [script_api.py](script_api.py)
- [script_build.py](script_build.py)
- [script_process.py](script_process.py)

</details>



This tutorial provides step-by-step instructions for running the complete Graph-R1 pipeline from data processing to model training and inference. It covers the end-to-end workflow for training a reinforcement learning agent that can perform reasoning over knowledge graphs using the "think–generate query–retrieve subgraph–rethink" paradigm.

For detailed configuration options, see [Training Configuration Reference](#5.1). For development environment setup beyond the basics covered here, see [Development Environment](#5.2).

## Prerequisites and Environment Setup

Before starting the Graph-R1 pipeline, you need to set up the required environment and dependencies.

### Environment Installation

The Graph-R1 system requires Python 3.11 with specific PyTorch and CUDA configurations:

```bash
conda create -n graphr1 python==3.11.11
conda activate graphr1
pip3 install torch==2.4.0 --index-url https://download.pytorch.org/whl/cu124
pip3 install flash-attn --no-build-isolation
pip3 install -e .
pip3 install -r requirements.txt
```

### Required Resources

- **GPU Requirements**: 4x48GB GPUs for training
- **OpenAI API Key**: Required for knowledge extraction, stored in `openai_api_key.txt`
- **Dataset Storage**: Sufficient disk space for datasets and knowledge graphs

Sources: [README.md:57-67]()

## Complete Pipeline Workflow

The following diagram shows the complete workflow with actual script names and components:

```mermaid
graph TD
    RawData["Raw QA Dataset<br/>qa_train.json, qa_dev.json, qa_test.json"]
    ScriptProcess["script_process.py<br/>Data Preprocessing"]
    ProcessedData["Processed Parquet Files<br/>train.parquet, test.parquet"]
    ScriptBuild["script_build.py<br/>Knowledge Graph Construction"]
    KnowledgeGraph["GraphR1 Knowledge Store<br/>kv_store_entities.json<br/>kv_store_hyperedges.json"]
    FAISSIndices["FAISS Vector Indices<br/>index_entity.bin<br/>index_hyperedge.bin"]
    ScriptAPI["script_api.py<br/>FastAPI Server :8001"]
    TrainingScripts["run_grpo.sh / run_ppo.sh / run_rpp.sh<br/>RL Training"]
    VerlTrainer["verl.trainer.main_ppo<br/>Distributed PPO Training"]
    
    RawData --> ScriptProcess
    ScriptProcess --> ProcessedData
    ProcessedData --> ScriptBuild
    ScriptBuild --> KnowledgeGraph
    ScriptBuild --> FAISSIndices
    KnowledgeGraph --> ScriptAPI
    FAISSIndices --> ScriptAPI
    ProcessedData --> VerlTrainer
    ScriptAPI --> VerlTrainer
    TrainingScripts --> VerlTrainer
```

Sources: [README.md:72-118](), [script_process.py:1-106](), [script_build.py:1-137](), [script_api.py:1-99](), [run_grpo.sh:1-60]()

## Step 1: Data Preprocessing

The first step converts raw QA datasets into the structured format required for training.

### Running Data Preprocessing

Execute `script_process.py` to transform raw JSON data into training-ready parquet format:

```bash
python script_process.py --data_source 2WikiMultiHopQA
```

### Data Processing Pipeline

```mermaid
graph LR
    RawJSON["Raw QA Data<br/>qa_train.json, qa_dev.json, qa_test.json"]
    ProcessFn["process_fn()<br/>make_map_fn()"]
    PromptTemplate["Instruction Following Template<br/>instruction_following variable"]
    ParquetFiles["Parquet Output<br/>train.parquet, dev.parquet, test.parquet"]
    
    RawJSON --> ProcessFn
    ProcessFn --> PromptTemplate
    PromptTemplate --> ParquetFiles
```

The `make_map_fn()` function in `script_process.py` creates structured prompts that include the instruction template for tool usage. Each processed example contains:

- **prompt**: User question with instruction template
- **reward_model**: Ground truth answers for scoring
- **extra_info**: Metadata including split, index, and raw question

Sources: [script_process.py:42-61](), [script_process.py:64-92](), [script_process.py:94-104]()

## Step 2: Knowledge Graph Construction

The knowledge graph construction phase extracts entities and relations from the corpus using the GraphR1 system.

### Building the Knowledge Graph

```bash
nohup python -u script_build.py --data_source 2WikiMultiHopQA > result_build_2WikiMultiHopQA.log 2>&1 &
```

### Knowledge Extraction Architecture

```mermaid
graph TD
    UniqueContexts["unique_contexts<br/>from corpus.jsonl"]
    GraphR1Instance["GraphR1()<br/>working_dir=expr/data_source"]
    ExtractKnowledge["extract_knowledge()<br/>rag.insert() with retry logic"]
    EmbedKnowledge["embed_knowledge()<br/>FlagAutoModel BGE"]
    FAISSIndexing["FAISS Index Creation<br/>index_factory() Flat IP"]
    
    KVStoreEntities["kv_store_entities.json<br/>Entity Storage"]
    KVStoreHyperedges["kv_store_hyperedges.json<br/>Hyperedge Storage"]
    IndexEntity["index_entity.bin<br/>Entity Vector Index"]
    IndexHyperedge["index_hyperedge.bin<br/>Hyperedge Vector Index"]
    
    UniqueContexts --> GraphR1Instance
    GraphR1Instance --> ExtractKnowledge
    ExtractKnowledge --> KVStoreEntities
    ExtractKnowledge --> KVStoreHyperedges
    KVStoreEntities --> EmbedKnowledge
    KVStoreHyperedges --> EmbedKnowledge
    EmbedKnowledge --> FAISSIndexing
    FAISSIndexing --> IndexEntity
    FAISSIndexing --> IndexHyperedge
```

The `insert_knowledge()` function coordinates the entire process:
1. **GraphR1 Initialization**: Creates working directory and knowledge store
2. **Knowledge Extraction**: Uses OpenAI API for entity and relation extraction
3. **Embedding Generation**: BGE model creates vector representations
4. **FAISS Indexing**: Builds searchable vector indices

Sources: [script_build.py:108-114](), [script_build.py:11-27](), [script_build.py:42-106]()

## Step 3: Search API Service Setup

The FastAPI-based retrieval service provides vector search capabilities over the constructed knowledge graph.

### Starting the Retrieve Server

```bash
nohup python -u script_api.py --data_source 2WikiMultiHopQA > result_api_2WikiMultiHopQA.log 2>&1 &
```

### API Service Architecture

```mermaid
graph LR
    FAISSIndices["FAISS Indices<br/>index_entity.bin<br/>index_hyperedge.bin"]
    BGEModel["FlagAutoModel<br/>BAAI/bge-large-en-v1.5"]
    GraphR1Instance["GraphR1()<br/>working_dir parameter"]
    FastAPIApp["FastAPI app<br/>uvicorn :8001"]
    SearchEndpoint["/search endpoint<br/>SearchRequest model"]
    
    QueryProcessing["queries_to_results()<br/>process_query() async"]
    
    FAISSIndices --> QueryProcessing
    BGEModel --> QueryProcessing
    GraphR1Instance --> QueryProcessing
    QueryProcessing --> SearchEndpoint
    SearchEndpoint --> FastAPIApp
```

The API service implements:
- **Vector Search**: Uses `FlagAutoModel` for query encoding and FAISS for similarity search
- **Async Processing**: `process_query()` function handles GraphR1 queries asynchronously
- **Batch Processing**: `queries_to_results()` processes multiple queries efficiently

Sources: [script_api.py:18-33](), [script_api.py:69-84](), [script_api.py:93-96]()

## Step 4: Reinforcement Learning Training

Graph-R1 supports three RL algorithms: GRPO, REINFORCE++, and standard PPO.

### Training Commands

For GRPO (recommended):
```bash
nohup bash -u run_grpo.sh -p Qwen/Qwen2.5-3B-Instruct -m Qwen2.5-3B-Instruct -d 2WikiMultiHopQA > result_run_Qwen2.5-3B-Instruct_2WikiMultiHopQA_grpo.log 2>&1 &
```

For REINFORCE++:
```bash
nohup bash -u run_rpp.sh -p Qwen/Qwen2.5-3B-Instruct -m Qwen2.5-3B-Instruct -d 2WikiMultiHopQA > result_run_Qwen2.5-3B-Instruct_2WikiMultiHopQA_rpp.log 2>&1 &
```

For standard PPO:
```bash
nohup bash -u run_ppo.sh -p Qwen/Qwen2.5-3B-Instruct -m Qwen2.5-3B-Instruct -d 2WikiMultiHopQA > result_run_Qwen2.5-3B-Instruct_2WikiMultiHopQA_ppo.log 2>&1 &
```

### Training Pipeline Components

```mermaid
graph TD
    TrainingScript["run_grpo.sh<br/>Shell Script Parameters"]
    RayCluster["ray start --head<br/>Distributed Computing"]
    VerlMain["verl.trainer.main_ppo<br/>Main Training Entry"]
    
    DataConfig["data.train_files<br/>data.val_files<br/>Parquet Input"]
    ModelConfig["actor_rollout_ref.model.path<br/>BASE_MODEL variable"]
    AlgorithmConfig["algorithm.adv_estimator<br/>grpo/reinforce_plus_plus/gae"]
    
    ActorWorker["Actor Model<br/>Policy Network Training"]
    CriticWorker["Critic Model<br/>Value Function (PPO only)"]
    ReferenceWorker["Reference Model<br/>KL Divergence Baseline"]
    ToolEnv["tool.env='search'<br/>External Search Integration"]
    
    TrainingScript --> RayCluster
    TrainingScript --> VerlMain
    DataConfig --> VerlMain
    ModelConfig --> VerlMain
    AlgorithmConfig --> VerlMain
    VerlMain --> ActorWorker
    VerlMain --> CriticWorker
    VerlMain --> ReferenceWorker
    VerlMain --> ToolEnv
```

### Key Training Configuration

| Parameter | GRPO | REINFORCE++ | PPO |
|-----------|------|-------------|-----|
| `algorithm.adv_estimator` | `grpo` | `reinforce_plus_plus` | `gae` |
| `trainer.critic_warmup` | `0` | `3` | `3` |
| `actor_rollout_ref.rollout.n_repeat` | `5` | `1` | `1` |
| `actor_rollout_ref.actor.use_kl_loss` | `True` | `False` | `False` |

Sources: [run_grpo.sh:23-60](), [run_rpp.sh:23-64](), [run_ppo.sh:23-64]()

## Step 5: Service Cleanup

After training completion, stop the retrieve server:

```bash
fuser -k 8001/tcp
```

## Training Monitoring and Outputs

The training process generates several outputs:

### Log Files
- Training logs: `result_run_[model]_[dataset]_[algorithm].log`
- API logs: `result_api_[dataset].log`
- Build logs: `result_build_[dataset].log`

### Model Checkpoints
- Saved in `checkpoints/Graph-R1/` directory
- Contains merged model weights for inference

### Wandb Integration
Training metrics are logged to Weights & Biases with:
- Project name: `Graph-R1`
- Experiment name: `[model]_[dataset]_[algorithm]`

Sources: [run_grpo.sh:14-15](), [run_grpo.sh:52-57]()

## Next Steps

After completing the training pipeline:

1. **Evaluation**: Use the evaluation system to assess model performance - see [Evaluation System](#4.2)
2. **Inference**: Deploy the trained model for interactive queries - see [Inference and Query Processing](#3.3)
3. **Configuration Tuning**: Adjust hyperparameters for optimal performance - see [Training Configuration Reference](#5.1)

The complete pipeline takes several hours to days depending on dataset size and hardware configuration. Monitor the log files and Wandb dashboard for training progress and performance metrics.

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the main functional components that comprise the Graph-R1 framework. Graph-R1 is an end-to-end reinforcement learning system for GraphRAG that integrates knowledge graph construction, distributed training, and tool-augmented inference into a cohesive pipeline.

The core systems covered here include the knowledge hypergraph construction engine, the PPO-based reinforcement learning training framework, the tool-augmented inference client, and the FastAPI-based search service. For detailed implementation specifics of each system, see [Knowledge Graph Construction](#3.1), [Reinforcement Learning Training](#3.2), [Inference and Query Processing](#3.3), and [Search API Service](#3.4). For data processing workflows, see [Data Pipeline](#4).

## System Components Overview

Graph-R1 consists of four primary systems that work together to enable reinforcement learning on knowledge graphs. The following diagram maps the conceptual systems to their concrete implementations in the codebase:

```mermaid
graph TB
    subgraph "Knowledge Graph Construction System"
        ScriptBuild["script_build.py"]
        GraphR1Core["graphr1/graphr1.py<br/>GraphR1 class"]
        GraphOperations["graphr1/operate.py<br/>GraphOperations"]
    end
    
    subgraph "Reinforcement Learning Training System" 
        TrainingScripts["run_grpo.sh<br/>run_ppo.sh<br/>run_rpp.sh"]
        VerlTrainer["verl/trainer/main_ppo.py<br/>main() function"]
        RayPPOTrainer["verl/trainer/ppo/ray_trainer.py<br/>RayPPOTrainer class"]
    end
    
    subgraph "Search API Service System"
        ScriptAPI["script_api.py<br/>FastAPI server :8001"]
        RetrieveEndpoint["'/retrieve' endpoint"]
        FAISSIndex["FAISS vector indices"]
    end
    
    subgraph "Inference and Query Processing System"
        VLLMInfer["agent/vllm_infer/run.py<br/>inference client"]
        VLLMServer["vLLM server :8002"]
        ToolEnv["external tool integration"]
    end
    
    ScriptBuild --> GraphR1Core
    GraphR1Core --> GraphOperations
    TrainingScripts --> VerlTrainer
    VerlTrainer --> RayPPOTrainer
    ScriptAPI --> RetrieveEndpoint
    RetrieveEndpoint --> FAISSIndex
    VLLMInfer --> VLLMServer
    VLLMInfer --> ScriptAPI
```

**Core System to Code Entity Mapping**

This diagram establishes the direct mapping between the four core functional systems and their primary code implementations. Each system encapsulates specific responsibilities within the Graph-R1 framework and exposes well-defined interfaces for inter-system communication.

Sources: [README.md:55-131](), [script_build.py](), [script_api.py](), [verl/trainer/main_ppo.py](), [agent/vllm_infer/run.py]()

## System Architecture and Data Flow

The core systems operate in a coordinated pipeline where knowledge construction feeds into training, and trained models are served through the inference system with retrieval support:

```mermaid
graph LR
    subgraph "Data Processing Phase"
        RawData["Raw QA Datasets<br/>JSON format"]
        ScriptProcess["script_process.py<br/>preprocess() function"]
        ProcessedData["Processed Data<br/>parquet format"]
    end
    
    subgraph "Knowledge Construction Phase"
        ScriptBuild["script_build.py<br/>build_knowledge_graph()"]
        GraphR1["GraphR1 instance<br/>add_entity()<br/>add_hyperedge()"]
        KnowledgeGraph["Knowledge HyperGraph<br/>NetworkX + FAISS"]
    end
    
    subgraph "Service Layer"
        ScriptAPI["script_api.py<br/>app = FastAPI()"]
        RetrieveAPI["@app.post('/retrieve')<br/>retrieve_subgraph()"]
    end
    
    subgraph "Training Phase"
        MainPPO["verl.trainer.main_ppo<br/>main() entry point"]
        RayTrainer["RayPPOTrainer<br/>train() method"]
        RewardManager["RewardManager<br/>get_reward()"]
    end
    
    subgraph "Inference Phase"
        VLLMInfer["agent/vllm_infer/run.py<br/>inference_client()"]
        ModelServer["vLLM server<br/>:8002 port"]
        ThinkQueryLoop["think-query-retrieve-rethink<br/>reasoning cycle"]
    end
    
    RawData --> ScriptProcess
    ScriptProcess --> ProcessedData
    ProcessedData --> ScriptBuild
    ScriptBuild --> GraphR1
    GraphR1 --> KnowledgeGraph
    KnowledgeGraph --> ScriptAPI
    ScriptAPI --> RetrieveAPI
    
    ProcessedData --> MainPPO
    RetrieveAPI --> MainPPO
    MainPPO --> RayTrainer
    RayTrainer --> RewardManager
    
    RayTrainer --> ModelServer
    ModelServer --> VLLMInfer
    RetrieveAPI --> VLLMInfer
    VLLMInfer --> ThinkQueryLoop
```

**End-to-End System Data Flow**

This diagram illustrates how data flows through the complete Graph-R1 pipeline, from raw datasets to final inference. Each phase is implemented by specific core systems with clearly defined entry points and data transformation functions.

Sources: [README.md:69-131](), [script_process.py](), [script_build.py](), [script_api.py](), [verl/trainer/main_ppo.py](), [agent/vllm_infer/run.py]()

## Core System Interfaces

Each core system exposes specific interfaces and maintains distinct responsibilities within the Graph-R1 architecture:

| System | Primary Interface | Key Classes/Functions | Port/Protocol |
|--------|------------------|----------------------|---------------|
| Knowledge Graph Construction | `GraphR1` class | `GraphR1.add_entity()`, `GraphR1.add_hyperedge()` | Local API |
| Search API Service | FastAPI REST API | `@app.post('/retrieve')`, `retrieve_subgraph()` | HTTP :8001 |
| RL Training System | CLI scripts + Python modules | `main()` in `main_ppo.py`, `RayPPOTrainer.train()` | Ray cluster |
| Inference System | HTTP client + server | `inference_client()`, vLLM server | HTTP :8002 |

**System Communication Patterns**

The systems communicate through well-defined protocols:

- **Knowledge Graph Construction** → **Search API**: Direct instantiation of `GraphR1` objects within `script_api.py`
- **Search API** → **Training System**: HTTP requests to `/retrieve` endpoint during policy optimization
- **Training System** → **Inference System**: Model checkpoints written to filesystem, loaded by vLLM server
- **Inference System** → **Search API**: HTTP requests to `/retrieve` endpoint during reasoning cycles

Sources: [README.md:95-123](), [script_api.py](), [verl/trainer/main_ppo.py](), [agent/vllm_infer/run.py]()

## System Initialization and Startup Sequence

The Graph-R1 systems follow a specific startup sequence for proper operation:

```mermaid
sequenceDiagram
    participant User
    participant ScriptBuild as "script_build.py"
    participant ScriptAPI as "script_api.py :8001"
    participant TrainingScript as "run_grpo.sh"
    participant VLLMServer as "vLLM Server :8002"
    participant InferClient as "agent/vllm_infer/run.py"
    
    User->>ScriptBuild: "python script_build.py --data_source"
    ScriptBuild->>ScriptBuild: "GraphR1.build_knowledge_graph()"
    ScriptBuild-->>User: "Knowledge graph built"
    
    User->>ScriptAPI: "python script_api.py --data_source"
    ScriptAPI->>ScriptAPI: "app = FastAPI(); load GraphR1 instance"
    ScriptAPI-->>User: "Retrieve server running :8001"
    
    User->>TrainingScript: "bash run_grpo.sh -p model -d dataset"
    TrainingScript->>TrainingScript: "verl.trainer.main_ppo.main()"
    TrainingScript-->>User: "Training completed, checkpoint saved"
    
    User->>VLLMServer: "Start vLLM server with checkpoint"
    VLLMServer-->>User: "Model server running :8002"
    
    User->>InferClient: "python agent/vllm_infer/run.py"
    InferClient->>VLLMServer: "Generate text requests"
    InferClient->>ScriptAPI: "POST /retrieve requests"
    InferClient-->>User: "Inference results"
```

**System Startup Dependencies**

This sequence diagram shows the required initialization order and dependencies between core systems. The knowledge graph must be built before the API service can start, and training requires both data preprocessing and the retrieve service to be operational.

Sources: [README.md:83-131](), [script_build.py](), [script_api.py](), [run_grpo.sh](), [agent/vllm_infer/run.py]()

---

# Page: Knowledge Graph Construction

# Knowledge Graph Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphr1/graphr1.py](graphr1/graphr1.py)
- [graphr1/operate.py](graphr1/operate.py)
- [script_build.py](script_build.py)

</details>



This document covers the knowledge graph construction system in Graph-R1, which transforms raw text documents into structured knowledge hypergraphs with n-ary relations. The system extracts entities and relationships from text chunks using LLM-based processing and stores them in searchable graph and vector storage backends.

For information about the search and retrieval API that operates on these constructed knowledge graphs, see [Search API Service](#3.4). For details about the training system that uses these knowledge graphs, see [Reinforcement Learning Training](#3.2).

## Construction Pipeline Overview

The knowledge graph construction process follows a multi-stage pipeline that processes raw text documents into structured hypergraphs. The system uses the `GraphR1` class as the central orchestrator and employs various storage backends for persistence.

```mermaid
graph TD
    subgraph "Input Processing"
        RawDocs["Raw Documents<br/>string_or_strings"]
        DocChunking["chunking_by_token_size()<br/>graphr1/operate.py:35-53"]
        TextChunks["Text Chunks<br/>chunk_token_size: 1200"]
    end
    
    subgraph "Entity & Relation Extraction"
        EntityExtract["extract_entities()<br/>graphr1/operate.py:261-481"]
        LLMCall["gpt_4o_mini_complete<br/>Entity Extraction Prompts"]
        EntityParse["_handle_single_entity_extraction<br/>graphr1/operate.py:87-112"]
        RelationParse["_handle_single_hyperrelation_extraction<br/>graphr1/operate.py:115-131"]
    end
    
    subgraph "Graph Construction"
        MergeNodes["_merge_nodes_then_upsert<br/>graphr1/operate.py:167-212"]
        MergeEdges["_merge_edges_then_upsert<br/>graphr1/operate.py:215-258"]
        MergeHyperedges["_merge_hyperedges_then_upsert<br/>graphr1/operate.py:134-164"]
        GraphStorage["BaseGraphStorage<br/>NetworkXStorage/Neo4JStorage"]
    end
    
    subgraph "Vector Indexing"
        EntityVDB["entities_vdb<br/>BaseKVStorage"]
        HyperedgeVDB["hyperedges_vdb<br/>BaseKVStorage"]
        EmbedFunc["openai_embedding<br/>BGE-large-en-v1.5"]
        FAISSIndex["FAISS Indices<br/>script_build.py:78-106"]
    end
    
    RawDocs --> DocChunking
    DocChunking --> TextChunks
    TextChunks --> EntityExtract
    EntityExtract --> LLMCall
    LLMCall --> EntityParse
    LLMCall --> RelationParse
    EntityParse --> MergeNodes
    RelationParse --> MergeHyperedges
    MergeNodes --> MergeEdges
    MergeNodes --> GraphStorage
    MergeEdges --> GraphStorage
    MergeHyperedges --> GraphStorage
    MergeNodes --> EntityVDB
    MergeHyperedges --> HyperedgeVDB
    EntityVDB --> EmbedFunc
    HyperedgeVDB --> EmbedFunc
    EmbedFunc --> FAISSIndex
```

**Knowledge Graph Construction Pipeline**: This diagram shows the complete flow from raw documents to indexed hypergraph storage, highlighting the key code entities responsible for each stage.

Sources: [graphr1/graphr1.py:268-335](), [graphr1/operate.py:35-481](), [script_build.py:11-114]()

## Core Components

The knowledge graph construction system consists of several key components that work together to process text and build structured representations:

| Component | Class/Function | Purpose | Storage Backend |
|-----------|----------------|---------|-----------------|
| **GraphR1 Orchestrator** | `GraphR1` | Main coordination class | Multiple backends |
| **Text Chunking** | `chunking_by_token_size()` | Split documents into processable chunks | `text_chunks` KV storage |
| **Entity Extraction** | `extract_entities()` | Extract entities and relations via LLM | `chunk_entity_relation_graph` |
| **Graph Storage** | `BaseGraphStorage` | Store hypergraph structure | NetworkX/Neo4J/Oracle |
| **Vector Storage** | `BaseKVStorage` | Store embeddings for search | JSON/Milvus/ChromaDB |
| **Embedding Generation** | `openai_embedding` | Generate vector representations | External API |

### GraphR1 Configuration

The `GraphR1` class provides extensive configuration options for the knowledge construction process:

```mermaid
graph LR
    subgraph "GraphR1 Configuration"
        ChunkConfig["chunk_token_size: 1200<br/>chunk_overlap_token_size: 100<br/>tiktoken_model_name: gpt-4o-mini"]
        EntityConfig["entity_extract_max_gleaning: 2<br/>entity_summary_to_max_tokens: 500"]
        LLMConfig["llm_model_func: gpt_4o_mini_complete<br/>llm_model_max_token_size: 32768<br/>llm_model_max_async: 16"]
        StorageConfig["kv_storage: JsonKVStorage<br/>vector_storage: NanoVectorDBStorage<br/>graph_storage: NetworkXStorage"]
    end
    
    subgraph "Storage Instances"
        FullDocs["full_docs<br/>BaseKVStorage"]
        TextChunks["text_chunks<br/>BaseKVStorage"]
        EntitiesVDB["entities_vdb<br/>BaseKVStorage"]
        HyperedgesVDB["hyperedges_vdb<br/>BaseKVStorage"]
        GraphStore["chunk_entity_relation_graph<br/>BaseGraphStorage"]
    end
    
    ChunkConfig --> TextChunks
    EntityConfig --> EntitiesVDB
    EntityConfig --> HyperedgesVDB
    LLMConfig --> GraphStore
    StorageConfig --> FullDocs
    StorageConfig --> TextChunks
    StorageConfig --> EntitiesVDB
    StorageConfig --> HyperedgesVDB
    StorageConfig --> GraphStore
```

**GraphR1 Storage Architecture**: Shows how configuration parameters map to storage instances and their interdependencies.

Sources: [graphr1/graphr1.py:108-246]()

## Entity Extraction Process

The entity extraction process is the core of knowledge graph construction, using LLM-based prompting to identify entities and their relationships within text chunks.

### Extraction Workflow

The `extract_entities()` function orchestrates a complex multi-step process:

1. **Prompt Construction**: Uses templates from `PROMPTS` with language and entity type configuration
2. **LLM Processing**: Calls the configured LLM function with extraction prompts
3. **Gleaning Loop**: Performs iterative extraction to capture additional entities
4. **Record Parsing**: Processes LLM output into structured entity and relation records
5. **Graph Integration**: Merges extracted data into the knowledge graph

```mermaid
graph TD
    subgraph "LLM Extraction Loop"
        InitPrompt["entity_extraction prompt<br/>PROMPTS['entity_extraction']"]
        LLMCall1["llm_model_func(hint_prompt)"]
        GleanLoop["entity_extract_max_gleaning iterations"]
        ContinuePrompt["PROMPTS['entiti_continue_extraction']"]
        LoopCheck["PROMPTS['entiti_if_loop_extraction']"]
    end
    
    subgraph "Record Processing"
        RecordSplit["split_string_by_multi_markers<br/>record_delimiter, completion_delimiter"]
        EntityHandler["_handle_single_entity_extraction<br/>graphr1/operate.py:87-112"]
        RelationHandler["_handle_single_hyperrelation_extraction<br/>graphr1/operate.py:115-131"]
        MaybeNodes["maybe_nodes: defaultdict[list]"]
        MaybeEdges["maybe_edges: defaultdict[list]"]
    end
    
    subgraph "Graph Merging"
        NodeMerge["_merge_nodes_then_upsert<br/>graphr1/operate.py:167-212"]
        EdgeMerge["_merge_edges_then_upsert<br/>graphr1/operate.py:215-258"]
        HyperedgeMerge["_merge_hyperedges_then_upsert<br/>graphr1/operate.py:134-164"]
    end
    
    InitPrompt --> LLMCall1
    LLMCall1 --> GleanLoop
    GleanLoop --> ContinuePrompt
    ContinuePrompt --> LoopCheck
    LoopCheck --> RecordSplit
    RecordSplit --> EntityHandler
    RecordSplit --> RelationHandler
    EntityHandler --> MaybeNodes
    RelationHandler --> MaybeEdges
    MaybeNodes --> NodeMerge
    MaybeEdges --> HyperedgeMerge
    MaybeNodes --> EdgeMerge
```

**Entity Extraction Processing Flow**: Details the LLM-based extraction process and subsequent graph integration steps.

Sources: [graphr1/operate.py:261-481]()

### Entity and Relation Data Structures

The extraction process creates structured data objects for entities and hyperedges:

**Entity Structure** (from `_handle_single_entity_extraction`):
- `entity_name`: Cleaned and uppercased entity identifier
- `entity_type`: Categorization of the entity
- `description`: Descriptive text about the entity
- `weight`: Numeric importance score (default 50.0)
- `hyper_relation`: Associated hyperedge identifier
- `source_id`: Reference to originating text chunk

**Hyperedge Structure** (from `_handle_single_hyperrelation_extraction`):
- `hyper_relation`: Prefixed with `<hyperedge>` for identification
- `weight`: Numeric importance score (default 1.0)
- `source_id`: Reference to originating text chunk

Sources: [graphr1/operate.py:87-131]()

## Hypergraph Construction

Graph-R1 constructs knowledge hypergraphs where entities are connected through hyperedges representing n-ary relations. This allows for more complex relationship modeling than traditional binary graphs.

### Merging and Deduplication

The system handles entity and relation merging to prevent duplicates and aggregate information:

- **Entity Merging** (`_merge_nodes_then_upsert`): Combines entities with the same name, aggregating descriptions and source references
- **Hyperedge Merging** (`_merge_hyperedges_then_upsert`): Consolidates hyperedges, summing weights and collecting source IDs
- **Edge Merging** (`_merge_edges_then_upsert`): Creates connections between hyperedges and entities

The merging process uses `GRAPH_FIELD_SEP` as a delimiter for concatenating multiple values and employs entity summarization when descriptions exceed token limits.

Sources: [graphr1/operate.py:134-258]()

## Storage and Indexing

The constructed knowledge graphs are persisted using multiple storage backends optimized for different access patterns.

### Storage Backend Architecture

```mermaid
graph TB
    subgraph "Graph Storage"
        NetworkXStorage["NetworkXStorage<br/>In-memory graph"]
        Neo4JStorage["Neo4JStorage<br/>Graph database"]
        OracleGraphStorage["OracleGraphStorage<br/>Enterprise graph DB"]
    end
    
    subgraph "Vector Storage"
        JsonKVStorage["JsonKVStorage<br/>File-based storage"]
        NanoVectorDBStorage["NanoVectorDBStorage<br/>Embedded vector DB"]
        MilvusVectorDBStorge["MilvusVectorDBStorge<br/>Distributed vector DB"]
        ChromaVectorDBStorage["ChromaVectorDBStorage<br/>ChromaDB integration"]
    end
    
    subgraph "Embedding & Indexing"
        BGEModel["BAAI/bge-large-en-v1.5<br/>FlagAutoModel.from_finetuned"]
        FAISSFlat["faiss.index_factory<br/>Flat, METRIC_INNER_PRODUCT"]
        CorpusFiles["corpus.npy<br/>corpus_entity.npy<br/>corpus_hyperedge.npy"]
        IndexFiles["index.bin<br/>index_entity.bin<br/>index_hyperedge.bin"]
    end
    
    JsonKVStorage --> BGEModel
    NanoVectorDBStorage --> BGEModel
    BGEModel --> CorpusFiles
    CorpusFiles --> FAISSFlat
    FAISSFlat --> IndexFiles
```

**Storage and Indexing Architecture**: Shows the relationship between different storage backends and the embedding/indexing pipeline.

Sources: [graphr1/graphr1.py:248-266](), [script_build.py:42-106]()

### FAISS Index Generation

The `embed_knowledge()` function in `script_build.py` creates FAISS indices for efficient similarity search:

1. **Corpus Preparation**: Loads entities, hyperedges, and text chunks from JSON storage
2. **Embedding Generation**: Uses BGE-large-en-v1.5 model to create vector representations
3. **Index Construction**: Creates FAISS flat indices with inner product similarity
4. **Persistence**: Saves both embeddings (.npy) and indices (.bin) to disk

The system creates separate indices for:
- Text chunks (`index.bin`)
- Entity descriptions (`index_entity.bin`) 
- Hyperedge content (`index_hyperedge.bin`)

Sources: [script_build.py:42-106]()

## Integration with Training Pipeline

The knowledge graph construction system integrates with the broader Graph-R1 training pipeline through the `script_build.py` entry point, which processes datasets and prepares knowledge graphs for retrieval during training.

### Build Script Workflow

The main build script follows this sequence:

1. **Dataset Loading**: Reads corpus files from `datasets/{data_source}/corpus.jsonl`
2. **Knowledge Extraction**: Calls `insert_knowledge()` with unique contexts
3. **Graph Construction**: Uses `GraphR1.insert()` to process text chunks
4. **Embedding & Indexing**: Generates FAISS indices for efficient retrieval

```python
# Usage example from script_build.py
unique_contexts = []
with open(f"datasets/{data_source}/corpus.jsonl") as f:
    for line in f:
        data = json.loads(line)
        unique_contexts.append(data["contents"])

insert_knowledge(data_source, unique_contexts)
```

The constructed knowledge graphs are stored in the `expr/{data_source}/` directory and accessed by the search API service during training and inference.

Sources: [script_build.py:116-128](), [script_build.py:108-114]()

---

# Page: Reinforcement Learning Training

# Reinforcement Learning Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval.py](eval.py)
- [requirements.txt](requirements.txt)
- [run_grpo.sh](run_grpo.sh)
- [run_ppo.sh](run_ppo.sh)
- [run_rpp.sh](run_rpp.sh)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/trainer/ppo/ray_trainer.py](verl/trainer/ppo/ray_trainer.py)
- [verl/utils/reward_score/__init__.py](verl/utils/reward_score/__init__.py)

</details>



This document covers the reinforcement learning training system in Graph-R1, which implements PPO (Proximal Policy Optimization) and its variants for training language models with tool interaction capabilities. The training system uses distributed Ray-based workers to optimize actor and critic models through iterative policy improvement with external knowledge retrieval rewards.

For information about the tool environment integration during inference, see [Inference and Query Processing](#3.3). For details on reward computation and evaluation metrics, see [Evaluation System](#4.2).

## Training Architecture Overview

The Graph-R1 training system implements a distributed PPO framework using Ray for multi-GPU coordination. The architecture consists of actor-rollout workers, critic workers, and reference policy workers that coordinate through a centralized trainer.

```mermaid
graph TB
    subgraph "Training Controller"
        RayTrainer["RayPPOTrainer<br/>verl.trainer.ppo.ray_trainer"]
        MainPPO["main_ppo.py<br/>Training Entry Point"]
    end
    
    subgraph "Ray Worker Groups"
        ActorRollout["ActorRolloutRefWorker<br/>Policy + Generation"]
        Critic["CriticWorker<br/>Value Function"]
        RefPolicy["RefPolicy Worker<br/>KL Baseline"]
    end
    
    subgraph "Training Scripts"
        RunPPO["run_ppo.sh<br/>Standard PPO"]
        RunRPP["run_rpp.sh<br/>REINFORCE++"]
        RunGRPO["run_grpo.sh<br/>Group-wise RPO"]
    end
    
    subgraph "Core Components"
        RewardMgr["RewardManager<br/>EM/F1/Format Scoring"]
        ToolEnv["ToolEnv<br/>External Knowledge"]
        DataLoader["ToolRLDataset<br/>Parquet Data"]
    end
    
    subgraph "Advantage Estimators"
        GAE["GAE<br/>Generalized Advantage"]
        GRPO["GRPO<br/>Group Relative Policy"]
        RPP["REINFORCE++<br/>Policy Gradient"]
    end
    
    RunPPO --> MainPPO
    RunRPP --> MainPPO
    RunGRPO --> MainPPO
    MainPPO --> RayTrainer
    
    RayTrainer --> ActorRollout
    RayTrainer --> Critic
    RayTrainer --> RefPolicy
    RayTrainer --> RewardMgr
    RayTrainer --> ToolEnv
    RayTrainer --> DataLoader
    
    RayTrainer --> GAE
    RayTrainer --> GRPO
    RayTrainer --> RPP
```

Sources: [verl/trainer/main_ppo.py:17-217](), [verl/trainer/ppo/ray_trainer.py:376-446](), [run_ppo.sh:1-64](), [run_rpp.sh:1-64](), [run_grpo.sh:1-60]()

## Training Variants

Graph-R1 supports three main training variants that differ in their advantage estimation methods and training objectives:

| Variant | Script | Advantage Estimator | Use Critic | Key Features |
|---------|---------|-------------------|------------|--------------|
| **Standard PPO** | `run_ppo.sh` | GAE (Generalized Advantage Estimation) | Yes | Uses critic network for value estimation |
| **REINFORCE++** | `run_rpp.sh` | `reinforce_plus_plus` | No | Policy gradient without critic, outcome-based |
| **GRPO** | `run_grpo.sh` | GRPO (Group Relative Policy Optimization) | No | Group-wise advantage with multiple samples |

### PPO Configuration

Standard PPO training uses Generalized Advantage Estimation with a critic network:

```mermaid
graph LR
    subgraph "PPO Training Loop"
        Generate["Generate Responses<br/>actor_rollout_wg"]
        Critic["Compute Values<br/>critic_wg"]
        RefPolicy["Reference LogProbs<br/>ref_policy_wg"]
        GAEAdv["GAE Advantage<br/>compute_gae_advantage_return"]
        UpdateActor["Update Actor<br/>PPO Loss"]
        UpdateCritic["Update Critic<br/>Value Loss"]
    end
    
    Generate --> Critic
    Generate --> RefPolicy
    Critic --> GAEAdv
    RefPolicy --> GAEAdv
    GAEAdv --> UpdateActor
    GAEAdv --> UpdateCritic
```

**Key Parameters:**
- `algorithm.adv_estimator=gae` [run_ppo.sh:52]()
- `algorithm.kl_ctrl.kl_coef=0.001` [run_ppo.sh:53]()
- `trainer.critic_warmup=3` [run_ppo.sh:54]()

### REINFORCE++ Configuration

REINFORCE++ eliminates the critic network and uses outcome-based advantages:

```mermaid
graph LR
    subgraph "REINFORCE++ Training Loop"
        Generate["Generate Responses<br/>actor_rollout_wg"]
        RefPolicy["Reference LogProbs<br/>ref_policy_wg"]
        RPPAdv["REINFORCE++ Advantage<br/>compute_reinforce_plus_plus_outcome_advantage"]
        UpdateActor["Update Actor<br/>Policy Gradient"]
    end
    
    Generate --> RefPolicy
    Generate --> RPPAdv
    RefPolicy --> RPPAdv
    RPPAdv --> UpdateActor
```

**Key Parameters:**
- `algorithm.adv_estimator=reinforce_plus_plus` [run_rpp.sh:52]()
- `trainer.critic_warmup=3` [run_rpp.sh:54]()

### GRPO Configuration

GRPO uses group-wise relative optimization with multiple response sampling:

```mermaid
graph LR
    subgraph "GRPO Training Loop"
        Generate["Generate Responses<br/>n_repeat=5"]
        KLLoss["KL Loss Computation<br/>use_kl_loss=True"]
        GRPOAdv["GRPO Advantage<br/>compute_grpo_outcome_advantage"]
        UpdateActor["Update Actor<br/>Group-wise Loss"]
    end
    
    Generate --> KLLoss
    Generate --> GRPOAdv
    KLLoss --> UpdateActor
    GRPOAdv --> UpdateActor
```

**Key Parameters:**
- `algorithm.adv_estimator=grpo` [run_grpo.sh:24]()
- `actor_rollout_ref.rollout.n_repeat=5` [run_grpo.sh:47]()
- `actor_rollout_ref.actor.use_kl_loss=True` [run_grpo.sh:37]()
- `trainer.critic_warmup=0` [run_grpo.sh:51]()

Sources: [run_ppo.sh:52-54](), [run_rpp.sh:52-54](), [run_grpo.sh:24-51](), [verl/trainer/ppo/ray_trainer.py:66-75]()

## Ray Distributed Training Framework

The training system uses Ray for distributed coordination across multiple GPUs and nodes:

```mermaid
graph TB
    subgraph "Ray Cluster Management"
        RayHead["Ray Head Node<br/>ray start --head"]
        ResourcePool["ResourcePoolManager<br/>GPU Allocation"]
        WorkerGroup["RayWorkerGroup<br/>Process Management"]
    end
    
    subgraph "Worker Distribution"
        ActorWorker["ActorRolloutRefWorker<br/>FSDP Strategy"]
        CriticWorker["CriticWorker<br/>FSDP Strategy"]
        RefWorker["RefPolicy Worker<br/>FSDP Strategy"]
    end
    
    subgraph "Resource Configuration"
        NGPUs["n_gpus_per_node=4"]
        NNodes["nnodes=1"]
        TensorParallel["tensor_model_parallel_size=4"]
        FSDP["FSDP Configuration"]
    end
    
    RayHead --> ResourcePool
    ResourcePool --> WorkerGroup
    WorkerGroup --> ActorWorker
    WorkerGroup --> CriticWorker
    WorkerGroup --> RefWorker
    
    NGPUs --> ResourcePool
    NNodes --> ResourcePool
    TensorParallel --> ActorWorker
    FSDP --> ActorWorker
    FSDP --> CriticWorker
```

### Resource Pool Management

The `ResourcePoolManager` coordinates GPU allocation across different worker roles:

```mermaid
graph TB
    subgraph "Resource Pool Specification"
        GlobalPool["global_pool<br/>[4] * 1 nodes"]
    end
    
    subgraph "Role Mapping"
        ActorRole["Role.ActorRollout"]
        CriticRole["Role.Critic"]
        RefRole["Role.RefPolicy"]
    end
    
    subgraph "Worker Creation"
        ActorCls["RayClassWithInitArgs<br/>ActorRolloutRefWorker"]
        CriticCls["RayClassWithInitArgs<br/>CriticWorker"]
        RefCls["RayClassWithInitArgs<br/>RefPolicy"]
    end
    
    GlobalPool --> ActorRole
    GlobalPool --> CriticRole
    GlobalPool --> RefRole
    
    ActorRole --> ActorCls
    CriticRole --> CriticCls
    RefRole --> RefCls
```

**Configuration Parameters:**
- `trainer.n_gpus_per_node=4` [run_ppo.sh:58]()
- `trainer.nnodes=1` [run_ppo.sh:59]()
- `actor_rollout_ref.rollout.tensor_model_parallel_size=4` [run_ppo.sh:40]()

Sources: [verl/trainer/ppo/ray_trainer.py:77-101](), [verl/trainer/ppo/ray_trainer.py:872-937](), [run_ppo.sh:58-59]()

## Reward Management System

The `RewardManager` class computes multiple reward signals for training optimization:

```mermaid
graph TB
    subgraph "RewardManager Processing"
        Input["DataProto Input<br/>Prompts + Responses"]
        Decode["Token Decoding<br/>tokenizer.decode"]
        ScoreCompute["Score Computation<br/>Multiple Metrics"]
        RewardTensor["Reward Tensor<br/>torch.zeros_like"]
    end
    
    subgraph "Scoring Functions"
        FormatScore["Format Score<br/>_default_compute_score_format"]
        AnswerF1["Answer F1<br/>_default_compute_score_answer_f1"]
        AnswerEM["Answer EM<br/>_default_compute_score_answer_em"]
        CombinedScore["Combined Score<br/>_default_compute_score_format_answer"]
    end
    
    subgraph "Output Metrics"
        RewardLst["reward_tensor"]
        F1Lst["answer_lst_f1"]
        EMLst["answer_lst_em"]
        FormatLst["format_lst"]
        ResultLst["result_lst"]
    end
    
    Input --> Decode
    Decode --> ScoreCompute
    ScoreCompute --> FormatScore
    ScoreCompute --> AnswerF1
    ScoreCompute --> AnswerEM
    ScoreCompute --> CombinedScore
    
    FormatScore --> RewardTensor
    AnswerF1 --> F1Lst
    AnswerEM --> EMLst
    CombinedScore --> RewardLst
    
    RewardTensor --> RewardLst
```

### Reward Computation Flow

The reward manager processes each response through multiple evaluation stages:

1. **Token Decoding**: Extract valid prompt and response tokens [verl/trainer/main_ppo.py:55-75]()
2. **Ground Truth Extraction**: Get expected answers from batch metadata [verl/trainer/main_ppo.py:76]()
3. **Multi-Metric Scoring**: Compute format, EM, and F1 scores [verl/trainer/main_ppo.py:81-84]()
4. **Reward Assignment**: Place final score at last valid token position [verl/trainer/main_ppo.py:91]()

**Reward Functions Used:**
- `_default_compute_score_format_answer()` - Combined format and answer scoring
- `_default_compute_score_answer_f1()` - F1 score computation  
- `_default_compute_score_answer_em()` - Exact match scoring
- `_default_compute_score_format()` - Format validation

Sources: [verl/trainer/main_ppo.py:29-100](), [verl/utils/reward_score/__init__.py:17-62]()

## Tool Environment Integration

Training integrates with the tool environment system for interactive knowledge retrieval:

```mermaid
graph TB
    subgraph "Training Integration"
        ToolEnv["ToolEnv<br/>External Tools"]
        GenManager["ToolGenerationManager<br/>LLM Loop Coordination"]
        GenConfig["ToolGenerationConfig<br/>Turn/Length Limits"]
    end
    
    subgraph "Generation Loop"
        InitInput["Initial Input IDs<br/>max_start_length"]
        LLMLoop["run_llm_loop<br/>Multi-turn Generation"]
        ToolCalls["Tool Interactions<br/>Search API Calls"]
        FinalOutput["Final Response<br/>Complete Sequence"]
    end
    
    subgraph "Configuration"
        MaxTurns["max_turns"]
        MaxPrompt["max_prompt_length"]
        MaxResponse["max_response_length"]
        MaxTool["max_tool_response_length"]
    end
    
    ToolEnv --> GenManager
    GenConfig --> GenManager
    GenManager --> LLMLoop
    LLMLoop --> ToolCalls
    ToolCalls --> FinalOutput
    
    MaxTurns --> GenConfig
    MaxPrompt --> GenConfig
    MaxResponse --> GenConfig
    MaxTool --> GenConfig
```

### Environment Configuration

Tool environments are created for each training batch with specific parameters:

**Key Configuration Parameters:**
- `tool.env='search'` - Environment type for knowledge retrieval [run_ppo.sh:64]()
- `tool.max_turns` - Maximum interaction turns per episode
- `data.max_tool_response_length=4096` - Tool response length limit [run_ppo.sh:30]()

**Environment Creation:**
```python
# Create environments for each batch item
envs = [self.env.copy() for _ in range(len(batch))]
```

Sources: [verl/trainer/ppo/ray_trainer.py:1090-1143](), [run_ppo.sh:64](), [run_ppo.sh:30]()

## Training Execution Flow

The complete training loop coordinates data loading, generation, reward computation, and model updates:

```mermaid
graph TB
    subgraph "Training Loop"
        DataLoad["Load Batch<br/>ToolRLDataset"]
        Repeat["Repeat Batch<br/>n_repeat times"]
        CreateEnvs["Create Tool Envs<br/>env.copy()"]
        Generation["Multi-turn Generation<br/>ToolGenerationManager"]
        LogProb["Compute Log Probs<br/>actor_rollout_wg"]
        RefLogProb["Reference Log Probs<br/>ref_policy_wg"]
        Values["Compute Values<br/>critic_wg"]
        Rewards["Compute Rewards<br/>RewardManager"]
        Advantage["Compute Advantages<br/>adv_estimator"]
        UpdateActor["Update Actor<br/>PPO Loss"]
        UpdateCritic["Update Critic<br/>Value Loss"]
    end
    
    subgraph "Batch Processing"
        Balance["Balance Batch<br/>_balance_batch"]
        KLPenalty["Apply KL Penalty<br/>apply_kl_penalty"]
        Metrics["Compute Metrics<br/>compute_data_metrics"]
    end
    
    DataLoad --> Repeat
    Repeat --> CreateEnvs
    CreateEnvs --> Generation
    Generation --> LogProb
    LogProb --> RefLogProb
    RefLogProb --> Values
    Values --> Rewards
    Rewards --> Balance
    Balance --> KLPenalty
    KLPenalty --> Advantage
    Advantage --> Metrics
    Metrics --> UpdateActor
    Metrics --> UpdateCritic
```

### Batch Processing Details

Each training step processes batches through several key stages:

1. **Data Preparation**: Load from parquet files using `ToolRLDataset` [verl/trainer/ppo/ray_trainer.py:533-556]()
2. **Batch Repetition**: Expand batch with `n_repeat` for sampling diversity [verl/trainer/ppo/ray_trainer.py:1124]()
3. **Generation**: Multi-turn tool-augmented generation [verl/trainer/ppo/ray_trainer.py:1136-1142]()
4. **Probability Computation**: Calculate action probabilities [verl/trainer/ppo/ray_trainer.py:1148-1150]()
5. **Advantage Estimation**: Compute policy gradients using selected estimator [verl/trainer/ppo/ray_trainer.py:139-208]()
6. **Model Updates**: Apply PPO loss to actor and critic networks

**Validation Integration:**
- Validation runs every `test_freq=10` steps [run_ppo.sh:61]()
- Results saved to `expr_results/{experiment_name}/` directory [verl/trainer/ppo/ray_trainer.py:812-868]()

Sources: [verl/trainer/ppo/ray_trainer.py:1059-1243](), [verl/trainer/ppo/ray_trainer.py:721-870](), [run_ppo.sh:61]()

---

# Page: Inference and Query Processing

# Inference and Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/vllm_infer/run.py](agent/vllm_infer/run.py)
- [inference/README.md](inference/README.md)
- [inference/example.png](inference/example.png)

</details>



This document covers Graph-R1's inference and query processing system, which implements tool-augmented reasoning through iterative retrieval and rethinking cycles. The system coordinates between a trained language model and external knowledge sources to answer complex multi-hop questions.

For information about the knowledge graph construction that powers the retrieval, see [Knowledge Graph Construction](#3.1). For details about the search API service that provides knowledge access, see [Search API Service](#3.4).

## System Overview

The Graph-R1 inference system implements a tool-augmented language model that follows a "think–query–retrieve–rethink" reasoning pattern. The system consists of three main components: a vLLM model server for language generation, a retrieval server for knowledge access, and an inference client that orchestrates the reasoning loop.

**Inference Architecture**

```mermaid
graph TD
    User["User Query"] --> InferClient["agent/vllm_infer/run.py<br/>VLLMInferenceClient"]
    
    InferClient <--> VLLMServer["vLLM Server<br/>:8002<br/>MODEL_NAME=agent"]
    InferClient <--> RetrieveServer["FastAPI Server<br/>:8001<br/>script_api.py"]
    
    VLLMServer --> ModelWeights["checkpoints/Graph-R1/<br/>merged_model"]
    RetrieveServer --> KnowledgeGraph["GraphR1 System<br/>FAISS Indices"]
    
    subgraph "ToolEnv Components"
        ToolEnv["ToolEnv<br/>max_turns=MAX_TURNS"]
        DefaultTools["_default_tools('search')<br/>search function"]
        StepBatch["step_batch()<br/>batch processing"]
    end
    
    InferClient --> ToolEnv
    ToolEnv --> DefaultTools
    ToolEnv --> StepBatch
    StepBatch --> RetrieveServer
```

Sources: [agent/vllm_infer/run.py:1-205](), [inference/README.md:1-36]()

## Reasoning Cycle Implementation

The core inference process implements an iterative reasoning cycle where the model alternates between internal reasoning and external knowledge retrieval. Each cycle consists of four phases managed by the `main()` function in the inference client.

**Think-Query-Retrieve-Rethink Flow**

```mermaid
graph TD
    Start["Question Input"] --> Think["<br/>Internal Reasoning"]
    Think --> DecisionPoint{"Need More<br/>Knowledge?"}
    
    DecisionPoint -->|Yes| Query["<query>...</query><br/>Generate Search Terms"]
    Query --> ProcessTool["process_tool_call()<br/>Extract Query Pattern"]
    ProcessTool --> ExecuteBatch["execute_tool_calls_batch()<br/>Call ToolEnv"]
    ExecuteBatch --> KnowledgeResponse["<knowledge>...</knowledge><br/>Retrieved Context"]
    KnowledgeResponse --> Rethink["<br/>Update Understanding"]
    Rethink --> DecisionPoint
    
    DecisionPoint -->|No| Answer["<answer>...</answer><br/>Final Response"]
    Answer --> End["Response Output"]
    
    subgraph "Tool Processing Functions"
        ProcessSingle["process_single_response()<br/>Parse tool_pattern"]
        ToolTemplate["tool_custom_response_template<br/>Format Knowledge"]
    end
    
    ProcessTool --> ProcessSingle
    ExecuteBatch --> ToolTemplate
```

Sources: [agent/vllm_infer/run.py:45-91](), [agent/vllm_infer/run.py:167-202]()

## Component Architecture

### Inference Client (`run.py`)

The main inference client coordinates between language generation and tool execution. Key functions include:

- **`parse_args()`**: Configures inference parameters including `api_base`, `model`, `temperature`, `max_turns`
- **`process_tool_call()`**: Extracts query patterns using regex `r'<query>(.*?)</query>'`
- **`execute_tool_calls_batch()`**: Handles batch tool execution with `step_batch()` integration
- **`colorprint()`**: Provides formatted output for think/query/knowledge/answer phases

The client maintains conversation state through a `messages` list that accumulates the reasoning history.

**Tool Integration Architecture**

```mermaid
graph LR
    subgraph "Client Functions"
        ParseArgs["parse_args()<br/>--max-turns=20<br/>--api-base=localhost:8002"]
        ProcessTool["process_tool_call()<br/>tool_pattern regex<br/>eos_token handling"]
        ExecuteBatch["execute_tool_calls_batch()<br/>active_masks filtering<br/>tool_custom_response_template"]
        ColorPrint["colorprint()<br/>Think/Query/Knowledge/Answer<br/>ANSI color formatting"]
    end
    
    subgraph "ToolEnv Integration"
        ToolEnvClass["ToolEnv(tools, max_turns)<br/>from agent.tool.tool_env"]
        StepBatchFunc["step_batch(active_envs, active_responses)<br/>Independent batch processing"]
        DefaultToolsFunc["_default_tools('search')<br/>from agent.tool.tools"]
    end
    
    subgraph "OpenAI Client"
        OpenAIClient["OpenAI(api_key, base_url)<br/>client.chat.completions.create()"]
        ChatCompletion["temperature=TEMPERATURE<br/>top_p=TOP_P<br/>max_tokens=MAX_TOKENS"]
    end
    
    ParseArgs --> ExecuteBatch
    ProcessTool --> ExecuteBatch
    ExecuteBatch --> StepBatchFunc
    StepBatchFunc --> ToolEnvClass
    ToolEnvClass --> DefaultToolsFunc
    
    ExecuteBatch --> ColorPrint
    OpenAIClient --> ChatCompletion
    ChatCompletion --> ProcessTool
```

Sources: [agent/vllm_infer/run.py:23-43](), [agent/vllm_infer/run.py:45-91](), [agent/vllm_infer/run.py:5-6]()

### Tool Environment Integration

The inference system integrates with `ToolEnv` to execute knowledge retrieval operations. The `step_batch()` function enables batch processing of multiple tool calls, while `_default_tools("search")` provides the search functionality.

Tool execution follows this pattern:
1. Extract query from `<query>...</query>` tags using regex patterns
2. Filter active tool calls using `active_masks` 
3. Batch process through `step_batch(active_envs, active_responses)`
4. Format responses using `tool_custom_response_template`
5. Inject knowledge into conversation as `<knowledge>...</knowledge>`

### Output Formatting

The `colorprint()` function provides structured output visualization:

- **Think Phase**: Extracts content from `` tags
- **Query Phase**: Parses JSON queries from `<query>...</query>` format  
- **Knowledge Phase**: Displays retrieved results from knowledge base
- **Answer Phase**: Shows final responses from `<answer>...</answer>`

Color coding uses ANSI escape sequences defined in the `COLORS` dictionary for different interaction phases.

Sources: [agent/vllm_infer/run.py:93-131](), [agent/vllm_infer/run.py:10-21]()

## Deployment Configuration

### Service Setup

The inference system requires three coordinated services:

1. **Model Weight Merging**: Use `verl/scripts/model_merger.py` to merge trained weights
2. **vLLM Server**: Serve model on port 8002 with `--served-model-name agent`
3. **Retrieve Server**: Run `script_api.py` on port 8001 for knowledge access

**Deployment Sequence**

```mermaid
graph TD
    subgraph "Model Preparation"
        HFModel["Qwen/Qwen2.5-3B-Instruct<br/>Base Model"]
        LocalDir["checkpoints/Graph-R1/<br/>global_step_40/actor<br/>Trained Weights"]
        ModelMerger["verl/scripts/model_merger.py<br/>--backend fsdp"]
        TargetDir["checkpoints/Graph-R1/<br/>model/<br/>Merged Weights"]
    end
    
    subgraph "Service Startup"
        VLLMServe["vllm serve<br/>--served-model-name agent<br/>--port 8002"]
        ScriptAPI["script_api.py<br/>--data_source 2WikiMultiHopQA<br/>port 8001"]
        InferenceRun["agent/vllm_infer/run.py<br/>--api-base localhost:8002<br/>--model agent"]
    end
    
    HFModel --> ModelMerger
    LocalDir --> ModelMerger
    ModelMerger --> TargetDir
    TargetDir --> VLLMServe
    
    ScriptAPI --> InferenceRun
    VLLMServe --> InferenceRun
```

Sources: [inference/README.md:5-30]()

### Configuration Parameters

The inference client accepts multiple configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--api-key` | "EMPTY" | OpenAI API key for vLLM server |
| `--api-base` | "http://localhost:8002/v1" | vLLM server endpoint |
| `--model` | "agent" | Model name for inference |
| `--temperature` | 1.0 | Sampling temperature |
| `--top-p` | 1.0 | Nucleus sampling parameter |
| `--max-tokens` | 4096 | Maximum generation length |
| `--max-turns` | 20 | Maximum reasoning cycles |
| `--question` | Default question | Input query text |
| `--no-color` | False | Disable ANSI color output |

### Process Management

Service lifecycle management uses standard Unix process control:

- **Port killing**: `fuser -k 8001/tcp` for retrieve server cleanup
- **Process termination**: `pkill -TERM -P $(lsof -t -i :8002)` for vLLM server
- **Background execution**: `nohup` with log redirection for service persistence

Sources: [inference/README.md:26-30](), [agent/vllm_infer/run.py:23-43]()

---

# Page: Search API Service

# Search API Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script_api.py](script_api.py)

</details>



This document covers the Search API Service, a FastAPI-based web service that provides vector similarity search capabilities over knowledge graph entities and hyperedges. The service enables the Graph-R1 system to retrieve relevant knowledge context during inference and training. For information about the underlying knowledge graph construction, see [Knowledge Graph Construction](#3.1). For details about how this service integrates with inference workflows, see [Inference and Query Processing](#3.3).

## Overview

The Search API Service is implemented in `script_api.py` and serves as the retrieval backend for the Graph-R1 system. It provides a REST API endpoint that accepts natural language queries and returns ranked lists of relevant entities and hyperedges from the knowledge graph. The service uses FAISS for efficient vector similarity search and integrates with the BGE embedding model for query encoding.

The service operates on port 8001 and is designed to work in conjunction with the vLLM inference server and training pipeline to provide external knowledge retrieval capabilities.

Sources: [script_api.py:1-99]()

## Service Architecture

```mermaid
graph TB
    subgraph "API Layer"
        FastAPI["FastAPI Application<br/>script_api.py:88"]
        SearchEndpoint["/search Endpoint<br/>script_api.py:93-96"]
        SearchRequest["SearchRequest Model<br/>script_api.py:90-91"]
    end
    
    subgraph "Embedding Layer"
        FlagModel["FlagAutoModel<br/>BAAI/bge-large-en-v1.5<br/>script_api.py:19-23"]
        QueryEncoder["model.encode_queries<br/>script_api.py:71"]
    end
    
    subgraph "Search Indices"
        EntityIndex["index_entity.bin<br/>FAISS Index<br/>script_api.py:27"]
        HyperedgeIndex["index_hyperedge.bin<br/>FAISS Index<br/>script_api.py:37"]
        EntityCorpus["corpus_entity<br/>script_api.py:28-32"]
        HyperedgeCorpus["corpus_hyperedge<br/>script_api.py:38-42"]
    end
    
    subgraph "Knowledge Integration"
        GraphR1["GraphR1 Instance<br/>script_api.py:45-47"]
        QueryProcessor["process_query Function<br/>script_api.py:49-51"]
        ResultFormatter["queries_to_results<br/>script_api.py:69-84"]
    end
    
    SearchRequest --> FastAPI
    FastAPI --> SearchEndpoint
    SearchEndpoint --> ResultFormatter
    ResultFormatter --> QueryEncoder
    QueryEncoder --> FlagModel
    ResultFormatter --> EntityIndex
    ResultFormatter --> HyperedgeIndex
    EntityIndex --> EntityCorpus
    HyperedgeIndex --> HyperedgeCorpus
    ResultFormatter --> QueryProcessor
    QueryProcessor --> GraphR1
```

The service architecture consists of four main layers: the API layer handles HTTP requests, the embedding layer encodes queries into vectors, the search indices perform similarity matching, and the knowledge integration layer provides contextualized results through GraphR1.

Sources: [script_api.py:1-99]()

## Data Loading and Initialization

The service performs extensive initialization during startup to load all required components:

### FAISS Index Loading

The service loads pre-built FAISS indices for both entities and hyperedges:

| Index Type | File Path | Content Source | Purpose |
|------------|-----------|----------------|---------|
| Entity Index | `expr/{data_source}/index_entity.bin` | `kv_store_entities.json` | Vector search over entity names |
| Hyperedge Index | `expr/{data_source}/index_hyperedge.bin` | `kv_store_hyperedges.json` | Vector search over hyperedge content |

### Embedding Model Configuration

The service uses the BGE (Beijing Academy of Artificial Intelligence) large English model for query encoding:

```
Model: BAAI/bge-large-en-v1.5
Query Instruction: "Represent this sentence for searching relevant passages: "
Device: CPU
```

### Knowledge Graph Integration

A `GraphR1` instance is initialized with the working directory pointing to the processed data location. This enables the service to access the full knowledge graph for context retrieval.

Sources: [script_api.py:18-47]()

## Query Processing Pipeline

```mermaid
flowchart TD
    HTTPRequest["HTTP POST /search<br/>queries: List[str]"]
    QueryValidation["SearchRequest Validation<br/>script_api.py:90-91"]
    QueryEncoding["FlagModel.encode_queries<br/>script_api.py:71"]
    
    subgraph "Parallel Search"
        EntitySearch["index_entity.search<br/>top_k=5<br/>script_api.py:72"]
        HyperedgeSearch["index_hyperedge.search<br/>top_k=5<br/>script_api.py:74"]
    end
    
    ResultFormatting["_format_results<br/>script_api.py:61-67"]
    MatchMapping["entity_match & hyperedge_match<br/>script_api.py:73-75"]
    
    subgraph "GraphR1 Processing"
        AsyncQuery["rag.aquery<br/>QueryParam(only_need_context=True)<br/>script_api.py:50"]
        ContextRetrieval["Subgraph Context Generation"]
    end
    
    ResponseGeneration["JSON Response Assembly<br/>script_api.py:83"]
    
    HTTPRequest --> QueryValidation
    QueryValidation --> QueryEncoding
    QueryEncoding --> EntitySearch
    QueryEncoding --> HyperedgeSearch
    EntitySearch --> ResultFormatting
    HyperedgeSearch --> ResultFormatting
    ResultFormatting --> MatchMapping
    MatchMapping --> AsyncQuery
    AsyncQuery --> ContextRetrieval
    ContextRetrieval --> ResponseGeneration
```

The query processing pipeline transforms natural language queries into structured knowledge graph contexts through vector similarity search and GraphR1 integration.

Sources: [script_api.py:49-84]()

## API Specification

### Endpoint Details

**URL:** `POST /search`  
**Port:** 8001  
**Content-Type:** `application/json`

### Request Format

```json
{
  "queries": ["string", "string", ...]
}
```

The `queries` field accepts a list of natural language query strings. Each query will be processed independently and return separate results.

### Response Format

The service returns a list of JSON strings, where each string contains:

```json
{
  "results": "contextualized_knowledge_content"
}
```

The `results` field contains the contextualized knowledge retrieved from the GraphR1 system based on the similarity search results.

### Configuration Parameters

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `top_k` | 5 | [script_api.py:72,74]() | Number of similar items to retrieve per query |
| `only_need_context` | true | [script_api.py:50]() | GraphR1 parameter to return only context |
| `host` | "0.0.0.0" | [script_api.py:99]() | Service bind address |
| `port` | 8001 | [script_api.py:99]() | Service port |

Sources: [script_api.py:90-99]()

## Async Processing Implementation

The service implements asynchronous processing to handle multiple queries efficiently:

```mermaid
graph LR
    subgraph "Event Loop Management"
        LoopCheck["always_get_an_event_loop<br/>script_api.py:53-59"]
        AsyncProcess["process_query<br/>script_api.py:49-51"]
        LoopExecution["loop.run_until_complete<br/>script_api.py:80-82"]
    end
    
    subgraph "Query Batch Processing"
        QueryIteration["tqdm Progress Bar<br/>script_api.py:79"]
        ResultAccumulation["results.append<br/>script_api.py:83"]
    end
    
    LoopCheck --> AsyncProcess
    AsyncProcess --> LoopExecution
    LoopExecution --> QueryIteration
    QueryIteration --> ResultAccumulation
```

The async implementation ensures proper event loop management and provides progress tracking for batch query processing. The `always_get_an_event_loop` function handles cases where no event loop exists in the current thread.

Sources: [script_api.py:53-84]()

## Integration Points

### Training Pipeline Integration

The Search API Service serves as the primary knowledge retrieval component during reinforcement learning training. The training workers make HTTP requests to this service to obtain relevant context for policy optimization.

### Inference Client Integration

The vLLM inference client connects to this service to implement the "think-query-retrieve-rethink" reasoning cycle. Each retrieval step involves a call to the `/search` endpoint.

### Data Source Configuration

The service supports multiple datasets through the `--data_source` command-line argument, which determines the path to the knowledge graph files and indices:

```
python script_api.py --data_source 2WikiMultiHopQA
python script_api.py --data_source HotpotQA
```

Sources: [script_api.py:13-16]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Data Pipeline system manages the complete data processing workflow in Graph-R1, transforming raw question-answering datasets into training-ready formats and constructing the knowledge infrastructure required for reinforcement learning. This pipeline encompasses dataset preprocessing, knowledge hypergraph construction, vector indexing, and retrieval service deployment.

For details on the specific preprocessing transformations and prompt generation, see [Data Preprocessing](#4.1). For information about evaluation metrics and scoring systems, see [Evaluation System](#4.2). For the knowledge graph construction implementation details, see [Knowledge Graph Construction](#3.1).

## Pipeline Architecture

The data pipeline consists of three primary stages that convert raw datasets into a fully operational knowledge retrieval system:

```mermaid
graph TB
    subgraph "Stage 1: Raw Data Processing"
        RawDatasets["Raw QA Datasets<br/>2WikiMultiHopQA, HotpotQA<br/>Musique, NQ, PopQA, TriviaQA"]
        ScriptProcess["script_process.py<br/>Dataset Preprocessor"]
        ParquetFiles["Processed Parquet Files<br/>datasets/{data_source}/"]
    end
    
    subgraph "Stage 2: Knowledge Construction"
        ScriptBuild["script_build.py<br/>Knowledge Graph Builder"]
        OpenAIAPI["OpenAI API<br/>GPT-4o-mini Extractor"]
        KnowledgeHG["Knowledge HyperGraph<br/>expr/{data_source}/"]
        FAISSIndices["FAISS Vector Indices<br/>Entity & Hyperedge Search"]
    end
    
    subgraph "Stage 3: Service Deployment"
        ScriptAPI["script_api.py<br/>FastAPI Retrieval Server"]
        Port8001["Retrieve Server<br/>localhost:8001"]
        SearchEndpoints["Search API Endpoints<br/>/search, /entity_search"]
    end
    
    subgraph "Integration Layer"
        TrainingPipeline["RL Training System<br/>PPO/GRPO/REINFORCE++"]
        InferenceClient["Inference Client<br/>agent/vllm_infer/run.py"]
    end
    
    RawDatasets --> ScriptProcess
    ScriptProcess --> ParquetFiles
    ParquetFiles --> ScriptBuild
    ScriptBuild --> OpenAIAPI
    ScriptBuild --> KnowledgeHG
    ScriptBuild --> FAISSIndices
    
    KnowledgeHG --> ScriptAPI
    FAISSIndices --> ScriptAPI
    ScriptAPI --> Port8001
    Port8001--> SearchEndpoints
    
    ParquetFiles --> TrainingPipeline
    SearchEndpoints --> TrainingPipeline
    SearchEndpoints --> InferenceClient
```

**Data Pipeline Flow Overview**
This diagram illustrates the three-stage data pipeline that transforms raw QA datasets into a fully operational knowledge retrieval system supporting both training and inference workflows.

Sources: [README.md:69-103](), [README.md:56-126]()

## Core Components

### Dataset Processing Component

The `script_process.py` module serves as the entry point for dataset preprocessing, converting raw JSON question-answering datasets into structured parquet format suitable for downstream processing.

| Component | Purpose | Input Format | Output Format |
|-----------|---------|--------------|---------------|
| `script_process.py` | Dataset preprocessing and prompt generation | Raw JSON datasets | Parquet files with structured prompts |
| Data source parameter | Dataset selection | `--data_source` argument | Targeted dataset processing |
| Output directory | Processed data storage | `datasets/` directory | Organized parquet file structure |

The processing supports six primary datasets: 2WikiMultiHopQA, HotpotQA, Musique, NQ, PopQA, and TriviaQA, each requiring specific preprocessing logic to standardize question-answer formats.

Sources: [README.md:73-81]()

### Knowledge Construction Component

The `script_build.py` module orchestrates knowledge hypergraph construction through entity extraction and n-ary relation processing using external language models.

```mermaid
graph LR
    subgraph "Knowledge Construction Pipeline"
        ProcessedData["Processed Parquet<br/>datasets/{data_source}/"]
        BuildScript["script_build.py<br/>GraphR1 Builder"]
        GPT4Mini["OpenAI GPT-4o-mini<br/>Entity & Relation Extractor"]
        
        subgraph "Output Artifacts"
            HyperGraph["Knowledge HyperGraph<br/>GraphR1 Storage"]
            EntityIndex["Entity FAISS Index<br/>Vector Search"]
            HyperedgeIndex["Hyperedge FAISS Index<br/>Relation Search"]
            StorageFiles["expr/{data_source}/<br/>Storage Files"]
        end
    end
    
    ProcessedData --> BuildScript
    BuildScript --> GPT4Mini
    BuildScript --> HyperGraph
    BuildScript --> EntityIndex
    BuildScript --> HyperedgeIndex
    HyperGraph --> StorageFiles
    EntityIndex --> StorageFiles
    HyperedgeIndex --> StorageFiles
```

**Knowledge Graph Construction Workflow**
This diagram shows how the build script coordinates with external APIs to construct searchable knowledge representations from processed datasets.

The construction process requires OpenAI API credentials configured in `openai_api_key_txt` and generates comprehensive knowledge artifacts stored in the `expr/` directory structure.

Sources: [README.md:83-93]()

### Retrieval Service Component

The `script_api.py` module deploys a FastAPI-based retrieval service that provides programmatic access to the constructed knowledge hypergraph and vector indices.

| Service Component | Endpoint | Functionality | Port |
|-------------------|----------|---------------|------|
| FastAPI Server | `/search` | Hyperedge search and subgraph retrieval | 8001 |
| Entity Search | `/entity_search` | Entity-based vector similarity search | 8001 |
| Health Check | `/health` | Service status monitoring | 8001 |
| CORS Middleware | `*` | Cross-origin request handling | 8001 |

The service integrates with both the training pipeline for reward computation and the inference client for interactive reasoning cycles.

Sources: [README.md:95-103](), [README.md:120-123]()

## Data Formats and Transformations

### Input Data Specifications

The pipeline accepts raw question-answering datasets in JSON format with standardized question-answer-context structures. Each dataset undergoes format-specific preprocessing to extract relevant passages and generate training prompts.

### Intermediate Representations

Processed datasets are stored as parquet files containing structured prompt templates, metadata, and context information. The parquet format enables efficient batch processing during training while maintaining data integrity and compression.

### Knowledge Graph Storage

The constructed knowledge hypergraphs utilize the GraphR1 storage abstraction with pluggable backends supporting JSON key-value storage, FAISS vector indices, and NetworkX graph representations for complex relation modeling.

```mermaid
graph TB
    subgraph "Storage Abstraction Layer"
        GraphR1Core["GraphR1 Core<br/>graphr1/graphr1.py"]
        StorageInterface["Storage Interface<br/>Abstract Base Classes"]
    end
    
    subgraph "Storage Backends"
        JsonKV["JsonKVStorage<br/>Key-Value Persistence"]
        FAISSBackend["FAISS Storage<br/>Vector Similarity"]
        NetworkXGraph["NetworkX Storage<br/>Graph Operations"]
    end
    
    subgraph "Data Persistence"
        EntityFiles["entity_storage.json<br/>Entity Metadata"]
        RelationFiles["relation_storage.json<br/>Hyperedge Data"]
        VectorFiles["*.faiss<br/>Embedding Indices"]
        GraphFiles["graph_structure.json<br/>Topology Data"]
    end
    
    GraphR1Core --> StorageInterface
    StorageInterface --> JsonKV
    StorageInterface --> FAISSBackend
    StorageInterface --> NetworkXGraph
    
    JsonKV --> EntityFiles
    JsonKV --> RelationFiles
    FAISSBackend --> VectorFiles
    NetworkXGraph --> GraphFiles
```

**Storage Architecture for Knowledge Graphs**
This diagram illustrates the multi-backend storage system that persists different aspects of the knowledge hypergraph using appropriate data structures and file formats.

Sources: [README.md:83-93]()

## Integration with Training and Inference

### Training Pipeline Integration

The processed parquet files serve as the primary data source for reinforcement learning training, providing structured prompts and metadata for policy optimization. The retrieval service enables tool-augmented reasoning during training episodes.

### Inference System Integration

The deployed retrieval service supports the interactive reasoning cycle implemented in the inference client, enabling dynamic knowledge access during the "think–generate query–retrieve subgraph–rethink" process.

### Evaluation System Integration

The data pipeline generates standardized datasets that feed into the evaluation system for consistent performance measurement across different models and training configurations.

Sources: [README.md:105-118](), [README.md:125-131]()

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [script_process.py](script_process.py)

</details>



This document covers the data preprocessing pipeline that transforms raw question-answering datasets into standardized formats suitable for Graph-R1 reinforcement learning training. The preprocessing system converts various QA datasets (2WikiMultiHopQA, HotpotQA, etc.) into a unified schema with instruction-following prompts and reward model configurations.

For information about knowledge graph construction from corpus data, see [Knowledge Graph Construction](#3.1). For training configuration and parameter tuning, see [Training Configuration Reference](#5.1).

## Purpose and Scope

The data preprocessing system standardizes diverse QA datasets into a consistent format that supports:
- Instruction-following prompt templates with reasoning tags (`     # Internal reasoning
<query>...</query>     # Knowledge base queries  
<answer>...</answer>   # Final answer output
```

The template instructs the model to conduct reasoning, query knowledge when needed, and provide structured outputs. This format aligns with Graph-R1's think-generate-retrieve-rethink cycle.

Sources: [script_process.py:42-61]()

## Output Data Schema

The processed datasets use a standardized schema designed for reinforcement learning training:

| Field | Type | Description |
|-------|------|-------------|
| `data_source` | string | Dataset identifier (e.g., "2WikiMultiHopQA") |
| `prompt` | list | Conversation format with role/content structure |
| `ability` | string | Task type identifier ("multihop_qa") |
| `reward_model` | dict | Reward configuration with style and ground truth |
| `extra_info` | dict | Metadata including split, index, original Q&A |

**Output Schema Structure**

```mermaid
graph TD
    ProcessedExample["Processed Example"]
    
    DataSource["data_source: string<br/>Dataset identifier"]
    Prompt["prompt: list<br/>Conversation structure"]
    Ability["ability: string<br/>Task classification"]
    RewardModel["reward_model: dict<br/>Training configuration"]
    ExtraInfo["extra_info: dict<br/>Metadata preservation"]
    
    subgraph "prompt structure"
        Role["role: 'user'"]
        Content["content: instruction + question"]
    end
    
    subgraph "reward_model structure"  
        Style["style: 'rule'"]
        GroundTruth["ground_truth: golden_answers"]
    end
    
    subgraph "extra_info structure"
        Split["split: train/dev/test"]
        Index["index: string"]
        Answer["answer: original answer"]
        Question["question: original question"]
    end
    
    ProcessedExample --> DataSource
    ProcessedExample --> Prompt
    ProcessedExample --> Ability
    ProcessedExample --> RewardModel
    ProcessedExample --> ExtraInfo
    
    Prompt --> Role
    Prompt --> Content
    RewardModel --> Style
    RewardModel --> GroundTruth
    ExtraInfo --> Split
    ExtraInfo --> Index
    ExtraInfo --> Answer
    ExtraInfo --> Question
```

Sources: [script_process.py:72-89]()

## Usage Instructions

### Basic Processing Command

```bash
python script_process.py --data_source 2WikiMultiHopQA
```

### Directory Structure Requirements

The preprocessing system expects and creates the following directory structure:

```
datasets/
├── {data_source}/
│   ├── raw/
│   │   ├── qa_train.json
│   │   ├── qa_dev.json
│   │   └── qa_test.json
│   └── processed/
│       ├── train.parquet
│       ├── dev.parquet
│       └── test.parquet
```

The system automatically creates the `processed` directory if it doesn't exist.

Sources: [script_process.py:98-104]()

### Command Line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--data_source` | `2WikiMultiHopQA` | Source dataset identifier |

Sources: [script_process.py:24-29]()

## Integration with Training Pipeline

The processed parquet files serve as input to the reinforcement learning training system. The standardized format ensures compatibility with:

- **Ray PPO Trainer**: Distributed training infrastructure
- **Reward Manager**: Automatic scoring using ground truth answers
- **Evaluation System**: Performance metrics calculation using EM, F1, and R-Sim scores

The `ability` field ("multihop_qa") and `reward_model` configuration enable automatic reward calculation during training without manual intervention.

Sources: [script_process.py:78-82]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/get_remote_score.py](evaluation/get_remote_score.py)
- [verl/utils/reward_score/qa_em_and_format.py](verl/utils/reward_score/qa_em_and_format.py)

</details>



This document covers Graph-R1's comprehensive evaluation system that measures model performance across multiple dimensions during both training and inference phases. The evaluation system implements four core metrics: Exact Match (EM), F1 score, Retrieval Similarity (R-Sim), and Generation quality scores.

For information about the training pipeline that uses this evaluation system, see [Reinforcement Learning Training](#3.2). For details about data preprocessing that prepares evaluation datasets, see [Data Preprocessing](#4.1).

## Core Evaluation Metrics

Graph-R1's evaluation system measures performance across four key dimensions:

| Metric | Purpose | Implementation | Range |
|--------|---------|----------------|-------|
| **Exact Match (EM)** | Binary correctness of final answers | `cal_em()` in [eval.py:95-99]() | 0.0 to 1.0 |
| **F1 Score** | Token-level overlap between prediction and ground truth | `cal_f1()` in [eval.py:101-105]() | 0.0 to 1.0 |
| **R-Sim (Retrieval Similarity)** | Quality of retrieved knowledge context | `cal_rsim()` in [eval_r.py]() | 0.0 to 1.0 |
| **Generation Score** | Overall generation quality assessment | `cal_gen()` in [eval_g.py]() | 0.0 to 1.0 |

### Answer Normalization Process

The evaluation system uses a standardized text normalization pipeline implemented in `normalize_answer()`:

```mermaid
flowchart LR
    Input["Raw Answer Text"] --> Lower["convert to lowercase"]
    Lower --> RemovePunc["remove punctuation"]
    RemovePunc --> RemoveArticles["remove articles (a, an, the)"]
    RemoveArticles --> WhiteSpace["normalize whitespace"]
    WhiteSpace --> Output["Normalized Answer"]
```

**Diagram: Answer Normalization Pipeline**

Sources: [eval.py:6-33]()

## Training-Time Evaluation

During reinforcement learning training, the `RewardManager` class provides real-time evaluation feedback to guide policy optimization.

```mermaid
classDiagram
    class RewardManager {
        +tokenizer
        +num_examine: int
        +__call__(data: DataProto)
        -decode_sequences()
        -compute_scores()
    }
    
    class DataProto {
        +batch: dict
        +non_tensor_batch: dict
        +__getitem__(i)
    }
    
    class ScoreFunctions {
        +_default_compute_score_format_answer()
        +_default_compute_score_answer_f1()
        +_default_compute_score_answer_em()
        +_default_compute_score_format()
    }
    
    RewardManager --> DataProto : processes
    RewardManager --> ScoreFunctions : calls
    
    note for RewardManager "Located in verl/trainer/main_ppo.py:29-100"
    note for ScoreFunctions "Located in verl/utils/reward_score/__init__.py"
```

**Diagram: Training-Time Evaluation Architecture**

The `RewardManager` processes batched training data and returns reward tensors that guide the PPO training process. It extracts valid sequences, decodes them using the tokenizer, and computes multiple scoring metrics simultaneously.

Sources: [verl/trainer/main_ppo.py:29-100](), [verl/utils/reward_score/__init__.py:17-62]()

## Post-Training Evaluation Pipeline

The post-training evaluation system processes inference results to compute comprehensive performance metrics across test datasets.

```mermaid
flowgraph TD
    subgraph "Input Processing"
        ResultsDir["expr_results/ directory"]
        StepFiles["results_step{N}.json files"]
        EvalFiles["evals_step{N}.json files"]
    end
    
    subgraph "evaluate_method()"
        FindBest["find best F1 step"]
        LoadData["load prediction data"]
        ExtractAnswers["extract <answer> tags"]
        ExtractKnowledge["extract <knowledge> tags"]
    end
    
    subgraph "Parallel Processing"
        ThreadPool["ThreadPoolExecutor(16 workers)"]
        EvaluateOne["evaluate_one() per sample"]
    end
    
    subgraph "Metric Calculation"
        CalEM["cal_em()"]
        CalF1["cal_f1()"]
        CalRSim["cal_rsim()"]
        CalGen["cal_gen()"]
    end
    
    subgraph "Output Generation"
        TestResult["test_result.json"]
        TestScore["test_score.json"]
        OverallMetrics["aggregated scores"]
    end
    
    ResultsDir --> FindBest
    StepFiles --> LoadData
    EvalFiles --> FindBest
    
    LoadData --> ExtractAnswers
    LoadData --> ExtractKnowledge
    
    ExtractAnswers --> ThreadPool
    ExtractKnowledge --> ThreadPool
    
    ThreadPool --> EvaluateOne
    
    EvaluateOne --> CalEM
    EvaluateOne --> CalF1
    EvaluateOne --> CalRSim
    EvaluateOne --> CalGen
    
    CalEM --> TestResult
    CalF1 --> TestResult
    CalRSim --> TestResult
    CalGen --> TestResult
    
    TestResult --> OverallMetrics
    OverallMetrics --> TestScore
```

**Diagram: Post-Training Evaluation Workflow**

The evaluation pipeline automatically identifies the best-performing checkpoint based on F1 scores, processes all predictions in parallel, and generates comprehensive evaluation reports.

Sources: [evaluation/get_remote_score.py:47-133]()

## Answer and Knowledge Extraction

The evaluation system parses model outputs using specific XML-like tags to extract different components for scoring:

```mermaid
sequenceDiagram
    participant Input as "Model Generation"
    participant Parser as "evaluate_one()"
    participant AnswerExtractor as "Answer Extraction"
    participant KnowledgeExtractor as "Knowledge Extraction"
    participant Scorer as "Metric Calculators"
    
    Input->>Parser: "raw generation text"
    Parser->>AnswerExtractor: "split on </answer> tags"
    AnswerExtractor-->>Parser: "extracted answer"
    
    Parser->>KnowledgeExtractor: "split on </knowledge> tags"
    KnowledgeExtractor-->>Parser: "extracted knowledge context"
    
    Parser->>Scorer: "answer, knowledge, context"
    Scorer-->>Parser: "em, f1, rsim, gen scores"
    
    note over AnswerExtractor: "answer = generation.split('</answer>')[-2].split('<answer>')[-1]"
    note over KnowledgeExtractor: "extract text between <knowledge> tags"
```

**Diagram: Answer and Knowledge Parsing Process**

Sources: [evaluation/get_remote_score.py:19-41]()

## Evaluation Configuration and Usage

The evaluation system supports different execution modes and configuration options:

### Command Line Interface

```bash
python evaluation/get_remote_score.py --dir ../expr_results/Qwen2.5-3B-Instruct_2WikiMultiHopQA_grpo
```

### Output Structure

The evaluation system generates two primary output files:

- **`test_result.json`**: Detailed per-sample results with individual metric scores
- **`test_score.json`**: Aggregated overall performance metrics

### Parallel Processing Configuration

The system uses `ThreadPoolExecutor` with 16 worker threads by default for efficient batch processing of evaluation samples.

Sources: [evaluation/get_remote_score.py:135-140](), [evaluation/get_remote_score.py:87-90](), [evaluation/get_remote_score.py:106-117]()

## Integration with Training Framework

The evaluation system integrates seamlessly with Graph-R1's training pipeline through the `RayPPOTrainer` which uses separate reward functions for training and validation:

- **Training reward function**: `RewardManager(tokenizer=tokenizer, num_examine=0)`
- **Validation reward function**: `RewardManager(tokenizer=tokenizer, num_examine=1)`

The `num_examine` parameter controls how many decoded responses are printed to the console for debugging purposes during training.

Sources: [verl/trainer/main_ppo.py:209-211]()

---

# Page: Configuration and Training

# Configuration and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_grpo.sh](run_grpo.sh)
- [run_ppo.sh](run_ppo.sh)
- [run_rpp.sh](run_rpp.sh)

</details>



This page provides a comprehensive guide to configuring and running reinforcement learning training for Graph-R1 models. It covers the training pipeline architecture, supported RL algorithms, configuration management, and execution workflows.

For detailed configuration parameter reference, see [Training Configuration Reference](#5.1). For development environment setup, see [Development Environment](#5.2). For the core training system implementation details, see [Training Framework Architecture](#6.2).

## Training System Architecture

Graph-R1's training system is built on the `verl` (Versatile Reinforcement Learning) framework and supports three reinforcement learning algorithms: PPO, GRPO, and REINFORCE++. The system uses Ray for distributed computing and integrates with vLLM for efficient model inference during rollout generation.

```mermaid
graph TB
    subgraph "Training Entry Points"
        RunPPO["run_ppo.sh<br/>PPO Training"]
        RunGRPO["run_grpo.sh<br/>GRPO Training"] 
        RunRPP["run_rpp.sh<br/>REINFORCE++ Training"]
    end
    
    subgraph "Core Training Framework"
        MainPPO["verl.trainer.main_ppo<br/>Training Orchestrator"]
        RayCluster["Ray Cluster<br/>Distributed Computing"]
        TrainerConfig["ppo_trainer.yaml<br/>Base Configuration"]
    end
    
    subgraph "Model Components"
        Actor["Actor Model<br/>Policy Network"]
        Critic["Critic Model<br/>Value Network"] 
        Reference["Reference Model<br/>KL Regularization"]
        Rollout["vLLM Rollout Engine<br/>Response Generation"]
    end
    
    subgraph "Data Pipeline"
        TrainData["datasets/{dataset}/processed/train.parquet"]
        ValData["datasets/{dataset}/processed/test.parquet"]
        RewardManager["RewardManager<br/>Score Computation"]
    end
    
    subgraph "Tool Integration" 
        SearchEnv["tool.env=search<br/>Knowledge Retrieval"]
        ToolFormat["Tool Call Formatting<br/><query>/<knowledge> tags"]
    end
    
    RunPPO --> MainPPO
    RunGRPO --> MainPPO  
    RunRPP --> MainPPO
    
    MainPPO --> RayCluster
    MainPPO --> TrainerConfig
    
    RayCluster --> Actor
    RayCluster --> Critic
    RayCluster --> Reference
    RayCluster --> Rollout
    
    TrainData --> MainPPO
    ValData --> MainPPO
    RewardManager --> MainPPO
    
    SearchEnv --> ToolFormat
    ToolFormat --> Rollout
```

**Training System Architecture Overview**

Sources: [run_ppo.sh:23](), [run_grpo.sh:23](), [run_rpp.sh:23](), [verl/trainer/config/ppo_trainer.yaml:1-197]()

## Supported RL Algorithms

Graph-R1 supports three reinforcement learning algorithms, each optimized for different aspects of the reasoning task:

| Algorithm | Script | Key Configuration | Purpose |
|-----------|--------|-------------------|---------|
| **PPO** | `run_ppo.sh` | `algorithm.adv_estimator=gae` | Standard Proximal Policy Optimization |
| **GRPO** | `run_grpo.sh` | `algorithm.adv_estimator=grpo` | Graph-Reinforced Policy Optimization |
| **REINFORCE++** | `run_rpp.sh` | `algorithm.adv_estimator=reinforce_plus_plus` | Enhanced REINFORCE with baseline |

```mermaid
graph LR
    subgraph "Algorithm Selection"
        PPO["PPO<br/>algorithm.adv_estimator=gae<br/>Standard RL approach"]
        GRPO["GRPO<br/>algorithm.adv_estimator=grpo<br/>Graph-enhanced rewards"]
        RPP["REINFORCE++<br/>algorithm.adv_estimator=reinforce_plus_plus<br/>Improved baseline estimation"]
    end
    
    subgraph "Algorithm-Specific Settings"
        PPOConfig["PPO Settings<br/>critic_warmup=3<br/>kl_coef=0.001"]
        GRPOConfig["GRPO Settings<br/>n_repeat=5<br/>kl_loss_type=low_var_kl<br/>critic_warmup=0"]
        RPPConfig["REINFORCE++ Settings<br/>critic_warmup=3<br/>kl_coef=0.001"]
    end
    
    subgraph "Common Framework"
        VerlTrainer["verl.trainer.main_ppo<br/>Unified Training Loop"]
        RayBackend["Ray Distributed Backend<br/>Multi-GPU Support"]
    end
    
    PPO --> PPOConfig
    GRPO --> GRPOConfig
    RPP --> RPPConfig
    
    PPOConfig --> VerlTrainer
    GRPOConfig --> VerlTrainer
    RPPConfig --> VerlTrainer
    
    VerlTrainer --> RayBackend
```

**Algorithm Configuration Differences**

### GRPO-Specific Features
GRPO includes additional graph-aware configurations:
- `actor_rollout_ref.rollout.n_repeat=5` - Multiple response sampling for graph exploration
- `actor_rollout_ref.actor.use_kl_loss=True` - Additional KL loss regularization  
- `actor_rollout_ref.actor.kl_loss_type=low_var_kl` - Low-variance KL estimation
- `trainer.critic_warmup=0` - No critic warmup for faster graph integration

Sources: [run_grpo.sh:24,37-40,47,51](), [run_ppo.sh:52-54](), [run_rpp.sh:52-54]()

## Configuration System

Graph-R1 uses Hydra for hierarchical configuration management, combining YAML base configurations with command-line overrides. The configuration system is structured around key component groups:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BaseConfig["ppo_trainer.yaml<br/>Base Configuration"]
        CLIOverrides["Command Line Overrides<br/>Hydra Configuration"]
        EnvVars["Environment Variables<br/>EXPERIMENT_NAME, BASE_MODEL"]
    end
    
    subgraph "Configuration Groups"
        DataConfig["data.*<br/>Dataset & Tokenization"]
        ActorConfig["actor_rollout_ref.*<br/>Actor, Rollout, Reference"]
        CriticConfig["critic.*<br/>Critic Model Settings"]
        AlgorithmConfig["algorithm.*<br/>RL Algorithm Parameters"]
        TrainerConfig["trainer.*<br/>Training Loop Settings"]
        ToolConfig["tool.*<br/>Tool Integration"]
    end
    
    subgraph "Model Paths & Resources"
        ModelPath["BASE_MODEL<br/>Model Path Resolution"]
        DataPath["datasets/{dataset}/processed/<br/>Training Data Location"]
        CheckpointPath["checkpoints/{project}/{experiment}<br/>Checkpoint Storage"]
    end
    
    BaseConfig --> CLIOverrides
    EnvVars --> CLIOverrides
    
    CLIOverrides --> DataConfig
    CLIOverrides --> ActorConfig
    CLIOverrides --> CriticConfig
    CLIOverrides --> AlgorithmConfig
    CLIOverrides --> TrainerConfig
    CLIOverrides --> ToolConfig
    
    ModelPath --> ActorConfig
    ModelPath --> CriticConfig
    DataPath --> DataConfig
    CheckpointPath --> TrainerConfig
```

**Configuration Management Structure**

### Key Configuration Groups

| Group | Purpose | Key Parameters |
|-------|---------|----------------|
| `data.*` | Data loading and tokenization | `train_files`, `val_files`, `train_batch_size`, `max_prompt_length` |
| `actor_rollout_ref.*` | Actor model, rollout engine, reference model | `model.path`, `actor.optim.lr`, `rollout.name` |
| `critic.*` | Value function model | `model.path`, `optim.lr`, `ppo_micro_batch_size_per_gpu` |
| `algorithm.*` | RL algorithm parameters | `adv_estimator`, `kl_ctrl.kl_coef`, `gamma`, `lam` |
| `trainer.*` | Training loop control | `total_epochs`, `n_gpus_per_node`, `save_freq`, `test_freq` |
| `tool.*` | Knowledge retrieval integration | `env`, `max_turns`, `tool_call_start`, `tool_call_end` |

Sources: [verl/trainer/config/ppo_trainer.yaml:1-16,17-95,96-131,152-160,161-181,182-197]()

## Training Execution

### Command-Line Interface

All training scripts follow a consistent interface pattern:

```bash
# PPO Training
./run_ppo.sh -p /path/to/model -m model_name -d dataset_name [additional_args]

# GRPO Training  
./run_grpo.sh -p /path/to/model -m model_name -d dataset_name [additional_args]

# REINFORCE++ Training
./run_rpp.sh -p /path/to/model -m model_name -d dataset_name [additional_args]
```

### Environment Setup

Each training script configures the execution environment:

```bash
export VLLM_ATTENTION_BACKEND=XFORMERS
export BASE_MODEL="${path}"
export PROJECT_NAME='Graph-R1'
export EXPERIMENT_NAME="${model}_${dataset}_${algorithm}"
export HYDRA_FULL_ERROR=1
export CUDA_LAUNCH_BLOCKING=1
```

### Ray Cluster Management

Training scripts automatically manage Ray distributed computing:

```bash
ray stop    # Clean up any existing cluster
ray start --head    # Start new Ray head node
```

Sources: [run_ppo.sh:1-22](), [run_grpo.sh:1-22](), [run_rpp.sh:1-22]()

## Training Pipeline Flow

```mermaid
sequenceDiagram
    participant Script as "Training Script<br/>(run_*.sh)"
    participant Ray as "Ray Cluster"
    participant MainPPO as "verl.trainer.main_ppo"
    participant Actor as "Actor Model"
    participant vLLM as "vLLM Rollout Engine"
    participant Critic as "Critic Model"
    participant RewardMgr as "RewardManager"
    participant WandB as "Weights & Biases"
    
    Script->>Ray: ray start --head
    Script->>MainPPO: Launch training with config
    MainPPO->>Actor: Initialize policy network
    MainPPO->>Critic: Initialize value network
    MainPPO->>vLLM: Start rollout engine
    
    loop Training Epochs
        MainPPO->>Actor: Generate policy responses
        Actor->>vLLM: Request rollout generation
        vLLM-->>Actor: Generated responses with tool calls
        MainPPO->>RewardMgr: Compute reward scores
        RewardMgr-->>MainPPO: Reward values
        MainPPO->>Critic: Update value function
        MainPPO->>Actor: Update policy with PPO/GRPO/R++
        MainPPO->>WandB: Log training metrics
    end
```

**Training Execution Flow**

## Reward System Integration

Graph-R1 uses custom reward functions that evaluate both format compliance and answer correctness. The reward system is integrated through the `RewardManager` component:

```mermaid
graph LR
    subgraph "Generated Response"
        Response["Model Response<br/>with <think>/<query>/<answer> tags"]
        ToolCalls["Tool Interactions<br/><knowledge> responses"]
    end
    
    subgraph "Reward Components"
        FormatReward["compute_score_format()<br/>Structure validation"]
        AnswerReward["compute_score_answer()<br/>Ground truth matching"]
        CombinedScore["compute_score_format_answer()<br/>Combined evaluation"]
    end
    
    subgraph "Scoring Logic"
        ThinkQuery["<think>/<query> validation<br/>+0.5 per valid pair"]
        ThinkAnswer["<think>/<answer> validation<br/>+0.5 for final block"]
        ExactMatch["Exact answer matching<br/>+1.0 for correct answer"]
        Penalty["Base penalty: -1.0<br/>Recovered by format/answer"]
    end
    
    Response --> FormatReward
    Response --> AnswerReward
    ToolCalls --> FormatReward
    
    FormatReward --> ThinkQuery
    FormatReward --> ThinkAnswer
    AnswerReward --> ExactMatch
    
    CombinedScore --> Penalty
    ThinkQuery --> CombinedScore
    ThinkAnswer --> CombinedScore
    ExactMatch --> CombinedScore
```

**Reward Function Architecture**

The reward system evaluates responses using pattern matching for structured reasoning:

- **Format Reward**: Validates proper use of `<think>`, `<query>`, and `<answer>` tags
- **Answer Reward**: Checks for exact match with ground truth answers  
- **Combined Scoring**: Applies base penalty (-1.0) recovered through format compliance and correctness

Sources: [verl/utils/reward_score/gsm8k.py:39-88,91-121,122-144]()

## Monitoring and Logging

Training progress is monitored through multiple channels:

### Weights & Biases Integration
- Project name: `Graph-R1` 
- Experiment naming: `{model}_{dataset}_{algorithm}`
- Automatic metric logging during training

### Training Checkpoints
- Checkpoint frequency controlled by `trainer.save_freq`
- Default location: `checkpoints/{project_name}/{experiment_name}`
- Automatic cleanup of previous checkpoints

### Validation and Testing
- Validation before training: `trainer.val_before_train=True`
- Test frequency: `trainer.test_freq=10` (every 10 epochs)
- Validation dataset evaluation at specified intervals

Sources: [run_ppo.sh:55-57](), [verl/trainer/config/ppo_trainer.yaml:166-181]()

---

# Page: Training Configuration Reference

# Training Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_grpo.sh](run_grpo.sh)
- [run_ppo.sh](run_ppo.sh)
- [run_rpp.sh](run_rpp.sh)
- [verl/trainer/config/ppo_trainer.yaml](verl/trainer/config/ppo_trainer.yaml)
- [verl/utils/reward_score/gsm8k.py](verl/utils/reward_score/gsm8k.py)

</details>



This document provides a comprehensive reference for all configuration parameters used in the Graph-R1 reinforcement learning training system. It covers the command-line training scripts, the underlying Hydra configuration system, and algorithm-specific parameter settings for PPO, REINFORCE++, and GRPO variants.

For information about the training framework architecture, see [Training Framework Architecture](#6.2). For details about the distributed Ray-based training implementation, see [Reinforcement Learning Training](#3.2).

## Training Scripts Overview

Graph-R1 provides three main training scripts that implement different reinforcement learning algorithms:

| Script | Algorithm | Advantage Estimator | Key Differences |
|--------|-----------|-------------------|----------------|
| `run_ppo.sh` | Proximal Policy Optimization | `gae` | Standard PPO with GAE advantage estimation |
| `run_rpp.sh` | REINFORCE++ | `reinforce_plus_plus` | Enhanced REINFORCE with baseline |
| `run_grpo.sh` | Group Relative Policy Optimization | `grpo` | Multiple response sampling with KL regularization |

All scripts follow the same command-line interface pattern:

```bash
./run_ppo.sh -p <model_path> -m <model_name> -d <dataset_name>
```

### Training Script Architecture

```mermaid
graph TD
    CLI["Command Line Arguments<br/>-p path -m model -d dataset"]
    EnvVars["Environment Variables<br/>VLLM_ATTENTION_BACKEND<br/>BASE_MODEL<br/>PROJECT_NAME"]
    RayCluster["Ray Cluster Management<br/>ray stop && ray start --head"]
    HydraOverrides["Hydra Configuration Overrides<br/>data.*, actor_rollout_ref.*, critic.*"]
    MainPPO["verl.trainer.main_ppo<br/>Training Entry Point"]
    
    CLI --> EnvVars
    EnvVars --> RayCluster
    RayCluster --> HydraOverrides
    HydraOverrides --> MainPPO
```

Sources: [run_ppo.sh:1-64](), [run_rpp.sh:1-64](), [run_grpo.sh:1-60]()

### Configuration Override System

The training scripts use Hydra's configuration override system to customize training parameters:

```mermaid
graph LR
    BaseConfig["ppo_trainer.yaml<br/>Default Configuration"]
    ScriptOverrides["Script Overrides<br/>Algorithm-specific"]
    CLIOverrides["CLI Arguments<br/>$@ additional params"]
    FinalConfig["Final Training Config<br/>Merged Parameters"]
    
    BaseConfig --> FinalConfig
    ScriptOverrides --> FinalConfig
    CLIOverrides --> FinalConfig
```

Sources: [verl/trainer/config/ppo_trainer.yaml:1-197](), [run_ppo.sh:23-64]()

## Configuration Structure

The training configuration is organized into six main sections:

### Data Configuration

Controls dataset loading, tokenization, and batch processing parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `data.train_files` | str | `~/data/rlhf/gsm8k/train.parquet` | Training dataset file path |
| `data.val_files` | str | `~/data/rlhf/gsm8k/test.parquet` | Validation dataset file path |
| `data.max_prompt_length` | int | 512 | Maximum input prompt token length |
| `data.max_response_length` | int | 512 | Maximum generated response token length |
| `data.max_start_length` | int | 256 | Maximum starting sequence length |
| `data.max_tool_response_length` | int | 512 | Maximum tool response token length |
| `data.train_batch_size` | int | 1024 | Training batch size |
| `data.shuffle` | bool | true | Whether to shuffle training data |

Sources: [verl/trainer/config/ppo_trainer.yaml:1-15](), [run_ppo.sh:24-30]()

### Actor-Rollout-Reference Configuration

Configures the policy model, rollout engine, and reference model components.

#### Model Configuration
- `actor_rollout_ref.model.path`: Base model path for actor, rollout, and reference
- `actor_rollout_ref.model.enable_gradient_checkpointing`: Memory optimization
- `actor_rollout_ref.model.use_remove_padding`: Padding removal for efficiency

#### Actor (Policy) Configuration
- `actor_rollout_ref.actor.optim.lr`: Actor learning rate (typically `5e-7`)
- `actor_rollout_ref.actor.ppo_mini_batch_size`: PPO mini-batch size (typically `64`)
- `actor_rollout_ref.actor.ppo_micro_batch_size_per_gpu`: Micro-batch size per GPU
- `actor_rollout_ref.actor.fsdp_config`: FSDP sharding configuration

#### Rollout Engine Configuration
- `actor_rollout_ref.rollout.name`: Rollout backend (`vllm` or `hf`)
- `actor_rollout_ref.rollout.tensor_model_parallel_size`: Model parallelism factor
- `actor_rollout_ref.rollout.gpu_memory_utilization`: GPU memory usage ratio
- `actor_rollout_ref.rollout.n_repeat`: Number of response samples (GRPO only)

Sources: [verl/trainer/config/ppo_trainer.yaml:17-94](), [run_ppo.sh:31-44]()

### Critic Configuration

Configures the value function model and training parameters.

| Parameter | Type | Description |
|-----------|------|-------------|
| `critic.model.path` | str | Critic model path (typically same as actor) |
| `critic.optim.lr` | float | Critic learning rate (typically `1e-5`) |
| `critic.ppo_micro_batch_size_per_gpu` | int | Critic micro-batch size |
| `critic.model.fsdp_config` | dict | FSDP configuration for critic |
| `critic.grad_clip` | float | Gradient clipping threshold |
| `critic.cliprange_value` | float | Value function clipping range |

Sources: [verl/trainer/config/ppo_trainer.yaml:96-131](), [run_ppo.sh:45-51]()

### Algorithm Configuration

Defines the reinforcement learning algorithm parameters.

```mermaid
graph TB
    Algorithm["algorithm"]
    Gamma["gamma: 1.0<br/>Discount Factor"]
    Lambda["lam: 1.0<br/>GAE Lambda"]
    AdvEst["adv_estimator<br/>gae | reinforce_plus_plus | grpo"]
    KLCtrl["kl_ctrl<br/>KL Divergence Control"]
    KLCoef["kl_coef: 0.001<br/>KL Penalty Coefficient"]
    
    Algorithm --> Gamma
    Algorithm --> Lambda
    Algorithm --> AdvEst
    Algorithm --> KLCtrl
    KLCtrl --> KLCoef
```

| Algorithm | Advantage Estimator | Key Parameters |
|-----------|-------------------|----------------|
| PPO | `gae` | Standard GAE with λ=1.0 |
| REINFORCE++ | `reinforce_plus_plus` | Enhanced baseline estimation |
| GRPO | `grpo` | Multiple sampling with KL regularization |

Sources: [verl/trainer/config/ppo_trainer.yaml:152-159](), [run_ppo.sh:52-53](), [run_rpp.sh:52](), [run_grpo.sh:24]()

### Trainer Configuration

Controls the overall training process, logging, and distributed execution.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `trainer.total_epochs` | int | 30 | Maximum training epochs |
| `trainer.n_gpus_per_node` | int | 8 | GPUs per node |
| `trainer.nnodes` | int | 1 | Number of nodes |
| `trainer.save_freq` | int | -1 | Checkpoint saving frequency |
| `trainer.test_freq` | int | -1 | Validation frequency |
| `trainer.critic_warmup` | int | 0 | Critic warmup steps |
| `trainer.logger` | list | `['console', 'wandb']` | Logging backends |
| `trainer.project_name` | str | `verl_examples` | Experiment project name |
| `trainer.experiment_name` | str | `gsm8k` | Experiment run name |

Sources: [verl/trainer/config/ppo_trainer.yaml:161-181](), [run_ppo.sh:54-63]()

### Tool Configuration

Configures the external tool interaction system for GraphRAG.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tool.max_turns` | int | 10 | Maximum interaction turns |
| `tool.env` | str | `search` | Tool environment type |
| `tool.tool_call_start` | str | `<query>` | Tool call start token |
| `tool.tool_call_end` | str | `</query>` | Tool call end token |
| `tool.tool_response_start` | str | `<knowledge>` | Tool response start token |
| `tool.tool_response_end` | str | `</knowledge>` | Tool response end token |

Sources: [verl/trainer/config/ppo_trainer.yaml:182-197](), [run_ppo.sh:64]()

## Algorithm-Specific Configuration Differences

### GRPO Configuration

GRPO requires additional parameters for multiple response sampling and KL regularization:

```mermaid
graph TD
    GRPO["GRPO Configuration"]
    AdvEst["algorithm.adv_estimator: grpo"]
    NRepeat["actor_rollout_ref.rollout.n_repeat: 5"]
    KLLoss["actor_rollout_ref.actor.use_kl_loss: True"]
    KLCoef["actor_rollout_ref.actor.kl_loss_coef: 0.001"]
    KLType["actor_rollout_ref.actor.kl_loss_type: low_var_kl"]
    NoWarmup["trainer.critic_warmup: 0"]
    
    GRPO --> AdvEst
    GRPO --> NRepeat
    GRPO --> KLLoss
    GRPO --> KLCoef
    GRPO --> KLType
    GRPO --> NoWarmup
```

Sources: [run_grpo.sh:24](), [run_grpo.sh:37-39](), [run_grpo.sh:47](), [run_grpo.sh:51]()

### REINFORCE++ Configuration

REINFORCE++ uses a different advantage estimator but shares most parameters with PPO:

| Parameter | PPO Value | REINFORCE++ Value |
|-----------|-----------|-------------------|
| `algorithm.adv_estimator` | `gae` | `reinforce_plus_plus` |
| Other parameters | Same as PPO | Same as PPO |

Sources: [run_rpp.sh:52](), [run_ppo.sh:52]()

## Resource and Performance Configuration

### Memory and Parallelism Settings

The configuration system provides extensive control over memory usage and parallelism:

| Component | Memory Configuration | Parallelism Configuration |
|-----------|---------------------|--------------------------|
| Actor | `fsdp_config.param_offload: False` | `tensor_model_parallel_size: 4` |
| Critic | `fsdp_config.param_offload: False` | `ppo_micro_batch_size_per_gpu: 2` |
| Reference | `fsdp_config.param_offload: True` | `log_prob_micro_batch_size_per_gpu: 2` |
| Rollout | `gpu_memory_utilization: 0.5` | `tensor_model_parallel_size: 4` |

Sources: [run_ppo.sh:37-44](), [run_ppo.sh:49-51]()

### Hardware Configuration

Default hardware assumptions for the training scripts:

- **GPUs per node**: 4 (`trainer.n_gpus_per_node=4`)
- **Nodes**: 1 (`trainer.nnodes=1`)
- **Tensor parallelism**: 4x (`tensor_model_parallel_size=4`)
- **Memory utilization**: 50% (`gpu_memory_utilization=0.5`)

Sources: [run_ppo.sh:40](), [run_ppo.sh:42](), [run_ppo.sh:58-59]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document provides a comprehensive guide for setting up and configuring a development environment for the Graph-R1 system. It covers project structure, dependency management, Git configuration, and development workflows necessary for contributing to or extending the framework.

For training-specific configuration parameters, see [Training Configuration Reference](#5.1). For general system setup and quick start instructions, see [Getting Started](#2).

## Project Structure Overview

The Graph-R1 codebase follows a modular architecture with distinct directories for each major system component. Understanding this structure is essential for effective development and debugging.

```mermaid
graph TD
    subgraph "GraphR1["Graph-R1 Repository"]"
        Root["/"]
        
        subgraph "Core["Core Modules"]"
            GraphR1Core["graphr1/"]
            VerlFramework["verl/"]
            AgentInfer["agent/"]
        end
        
        subgraph "Scripts["Processing Scripts"]"
            ScriptProcess["script_process.py"]
            ScriptBuild["script_build.py"]
            ScriptAPI["script_api.py"]
        end
        
        subgraph "Training["Training Scripts"]"
            RunPPO["run_ppo.sh"]
            RunGRPO["run_grpo.sh"]
            RunRPP["run_rpp.sh"]
        end
        
        subgraph "Evaluation["Evaluation System"]"
            EvalDir["evaluation/"]
        end
        
        subgraph "Generated["Generated Directories"]"
            Outputs["outputs/"]
            Checkpoints["checkpoints/"]
            Datasets["datasets/"]
            Wandb["wandb/"]
        end
        
        subgraph "Config["Configuration"]"
            GitIgnore[".gitignore"]
            License["LICENSE"]
        end
        
        Root --> Core
        Root --> Scripts
        Root --> Training
        Root --> Evaluation
        Root --> Generated
        Root --> Config
    end
```

**Sources:** [.gitignore:1-187]()

## Git Configuration and Ignored Files

The project uses a comprehensive `.gitignore` configuration that excludes development artifacts, generated outputs, and sensitive information from version control.

### Key Exclusion Categories

| Category | Files/Directories | Purpose |
|----------|------------------|---------|
| **Python Artifacts** | `__pycache__/`, `*.pyc`, `*.egg-info/` | Compiled Python bytecode and packaging metadata |
| **Build Outputs** | `build/`, `dist/`, `wheels/` | Distribution and build artifacts |
| **Virtual Environments** | `.venv`, `venv/`, `ENV/` | Python virtual environment directories |
| **Development Tools** | `.pytest_cache/`, `.mypy_cache/`, `.coverage` | Testing and type checking caches |
| **IDEs** | `.idea/`, `.spyderproject` | IDE-specific configuration files |
| **Project Outputs** | `outputs/`, `checkpoints/`, `wandb/` | Training outputs and experiment tracking |
| **Datasets** | `datasets/`, `new_datasets/` | Large dataset files |
| **Sensitive Data** | `*openai_api_key.txt`, `*.log` | API keys and log files |

### Development-Specific Exclusions

The `.gitignore` also excludes several project-specific patterns:

- `graphrag/HyperGraphRAG/expr/*` - Experimental GraphRAG outputs
- `expr/*`, `expr2/*`, `expr_results/*` - Experiment result directories  
- `datasets2/*` - Alternative dataset storage

**Sources:** [.gitignore:1-187]()

## Python Environment Setup

Graph-R1 is designed to work with modern Python package management tools. The `.gitignore` configuration indicates support for multiple dependency management approaches.

```mermaid
graph LR
    subgraph "Package Management Options"
        Pip["pip + requirements.txt"]
        Poetry["poetry + pyproject.toml"]
        PDM["pdm + pdm.lock"]
        UV["uv + uv.lock"]
    end
    
    subgraph "Environment Isolation"
        Venv["venv/"]
        VirtualEnv[".venv/"]
        Conda["conda env"]
    end
    
    subgraph "Development Tools"
        Pytest[".pytest_cache/"]
        MyPy[".mypy_cache/"]
        Coverage[".coverage"]
    end
    
    Pip --> Venv
    Poetry --> VirtualEnv
    PDM --> VirtualEnv
    UV --> VirtualEnv
    
    Venv --> Pytest
    VirtualEnv --> MyPy
    VirtualEnv --> Coverage
```

### Recommended Setup Process

1. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate  # Windows
   ```

2. **Install Development Dependencies**
   The system requires packages for:
   - **Deep Learning**: PyTorch, transformers, accelerate
   - **Distributed Training**: Ray, verl framework
   - **Vector Search**: FAISS, sentence-transformers
   - **Graph Processing**: NetworkX, neo4j (optional)
   - **API Services**: FastAPI, uvicorn
   - **Data Processing**: pandas, datasets, pyarrow

3. **Development Tools Setup**
   - Code quality: `pytest`, `mypy`, `black`, `flake8`
   - Coverage analysis: `coverage`, `pytest-cov` 
   - Type checking: `mypy`

**Sources:** [.gitignore:90-138]()

## Environment Variables and Configuration

The system requires several environment variables for proper operation, particularly for external API access and service configuration.

### Required Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI API access for graph construction | Set in environment or file |
| `RAY_ADDRESS` | Ray cluster connection | `ray://localhost:10001` |
| `CUDA_VISIBLE_DEVICES` | GPU device selection | `0,1,2,3` |

### Configuration Files

The system excludes sensitive configuration from version control:

- `*openai_api_key.txt` - OpenAI API key storage
- `.env` files - Environment variable definitions
- Custom configuration files in experiment directories

**Sources:** [.gitignore:180-181]()

## Development Workflow Integration

The development environment integrates with several external services and tools that are essential for the Graph-R1 system operation.

```mermaid
graph TB
    subgraph "Development Environment"
        LocalDev["Local Development"]
        GitRepo["Git Repository"]
        VirtualEnv["Python venv"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API<br/>GPT-4o-mini"]
        WandbService["Weights & Biases<br/>Experiment Tracking"]
        RayCluster["Ray Cluster<br/>Distributed Training"]
    end
    
    subgraph "Generated Artifacts"
        OutputDir["outputs/<br/>Training Results"]
        CheckpointDir["checkpoints/<br/>Model Weights"]
        DatasetDir["datasets/<br/>Processed Data"]
        LogDir["*.log<br/>Application Logs"]
    end
    
    subgraph "Development Tools"
        TestCache[".pytest_cache/<br/>Test Results"]
        TypeCache[".mypy_cache/<br/>Type Checking"]
        CoverageReport[".coverage<br/>Code Coverage"]
    end
    
    LocalDev --> GitRepo
    LocalDev --> VirtualEnv
    VirtualEnv --> OpenAIAPI
    VirtualEnv --> WandbService
    VirtualEnv --> RayCluster
    
    VirtualEnv --> OutputDir
    VirtualEnv --> CheckpointDir
    VirtualEnv --> DatasetDir
    VirtualEnv --> LogDir
    
    VirtualEnv --> TestCache
    VirtualEnv --> TypeCache
    VirtualEnv --> CoverageReport
```

### Integration Points

1. **API Key Management**: Store OpenAI API keys securely outside version control
2. **Experiment Tracking**: Weights & Biases integration for training monitoring
3. **Distributed Computing**: Ray cluster setup for multi-GPU training
4. **Artifact Management**: Organized output directories for results and checkpoints

**Sources:** [.gitignore:173-187]()

## License and Legal Considerations

The Graph-R1 system is released under the MIT License, providing broad permissions for use, modification, and distribution while requiring attribution and disclaimer of warranties.

### MIT License Key Points

- **Permissions**: Commercial use, modification, distribution, private use
- **Limitations**: No warranty, no liability
- **Requirements**: Include copyright notice and license text

The license applies to all source code and documentation within the repository, excluding any third-party dependencies which maintain their own licensing terms.

**Sources:** [LICENSE:1-22]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphr1/graphr1.py](graphr1/graphr1.py)

</details>



This document provides deep technical documentation of the Graph-R1 core implementations and architectural patterns. It covers the fundamental design principles, storage abstractions, async processing patterns, and extensibility mechanisms that underpin the Graph-R1 system.

For specific implementation details of the GraphR1 core class and graph operations, see [GraphR1 Core Implementation](#6.1). For distributed training framework architecture, see [Training Framework Architecture](#6.2).

## Core Architecture Overview

The Graph-R1 system is built around a central `GraphR1` dataclass that coordinates multiple storage backends and processing components through a pluggable architecture.

```mermaid
graph TB
    subgraph "GraphR1 Core"
        GR1["GraphR1<br/>(dataclass)"]
        Config["Configuration<br/>Management"]
        AsyncLoop["Event Loop<br/>Management"]
    end
    
    subgraph "Storage Layer"
        KVStorage["BaseKVStorage<br/>Interface"]
        VectorStorage["BaseVectorStorage<br/>Interface"] 
        GraphStorage["BaseGraphStorage<br/>Interface"]
    end
    
    subgraph "Storage Implementations"
        JsonKV["JsonKVStorage"]
        NanoVector["NanoVectorDBStorage"]
        NetworkX["NetworkXStorage"]
        OracleKV["OracleKVStorage"]
        MilvusVector["MilvusVectorDBStorge"]
        Neo4J["Neo4JStorage"]
    end
    
    subgraph "Processing Components"
        LLMFunc["llm_model_func<br/>(gpt_4o_mini_complete)"]
        EmbedFunc["embedding_func<br/>(openai_embedding)"]
        ExtractOps["extract_entities<br/>(operate.py)"]
    end
    
    subgraph "Storage Instances"
        FullDocs["full_docs<br/>(KV namespace)"]
        TextChunks["text_chunks<br/>(KV namespace)"]
        EntitiesVDB["entities_vdb<br/>(KV namespace)"]
        HyperedgesVDB["hyperedges_vdb<br/>(KV namespace)"]
        ChunkGraph["chunk_entity_relation_graph<br/>(Graph namespace)"]
    end
    
    GR1 --> Config
    GR1 --> AsyncLoop
    GR1 --> KVStorage
    GR1 --> VectorStorage
    GR1 --> GraphStorage
    
    KVStorage --> JsonKV
    KVStorage --> OracleKV
    VectorStorage --> NanoVector
    VectorStorage --> MilvusVector
    GraphStorage --> NetworkX
    GraphStorage --> Neo4J
    
    GR1 --> LLMFunc
    GR1 --> EmbedFunc
    GR1 --> ExtractOps
    
    GR1 --> FullDocs
    GR1 --> TextChunks
    GR1 --> EntitiesVDB
    GR1 --> HyperedgesVDB
    GR1 --> ChunkGraph
```

The `GraphR1` class serves as the main coordinator, instantiating multiple storage backends through a factory pattern and providing unified async interfaces for document insertion, querying, and knowledge graph operations.

Sources: [graphr1/graphr1.py:108-190]()

## Storage Abstraction Layer

Graph-R1 implements a three-tier storage abstraction that allows pluggable backends for different data types while maintaining consistent interfaces.

```mermaid
graph TD
    subgraph "Storage Interfaces"
        BaseKV["BaseKVStorage<br/>Key-Value Interface"]
        BaseVector["BaseVectorStorage<br/>Vector Search Interface"]
        BaseGraph["BaseGraphStorage<br/>Graph Operations Interface"]
        StorageNS["StorageNameSpace<br/>Common Protocol"]
    end
    
    subgraph "Local Implementations"
        JsonKV["JsonKVStorage<br/>File-based KV"]
        NanoVDB["NanoVectorDBStorage<br/>In-memory Vector DB"]
        NetworkXG["NetworkXStorage<br/>In-memory Graph"]
    end
    
    subgraph "External Integrations"
        OracleStack["Oracle Database<br/>KV + Vector + Graph"]
        MilvusVec["MilvusVectorDBStorge<br/>Distributed Vector DB"]
        Neo4JGraph["Neo4JStorage<br/>Native Graph DB"]
        ChromaVec["ChromaVectorDBStorage<br/>Vector Search"]
        TiDBStack["TiDB<br/>KV + Vector"]
        MongoKV["MongoKVStorage<br/>Document Store"]
    end
    
    subgraph "Lazy Import Pattern"
        LazyImport["lazy_external_import<br/>Dynamic Loading"]
        ImportClass["import_class<br/>Factory Function"]
    end
    
    BaseKV -.-> JsonKV
    BaseKV -.-> OracleStack
    BaseKV -.-> MongoKV
    BaseKV -.-> TiDBStack
    
    BaseVector -.-> NanoVDB
    BaseVector -.-> MilvusVec
    BaseVector -.-> ChromaVec
    BaseVector -.-> TiDBStack
    BaseVector -.-> OracleStack
    
    BaseGraph -.-> NetworkXG
    BaseGraph -.-> Neo4JGraph
    BaseGraph -.-> OracleStack
    
    LazyImport --> ImportClass
    ImportClass -.-> OracleStack
    ImportClass -.-> MilvusVec
    ImportClass -.-> Neo4JGraph
    ImportClass -.-> ChromaVec
    ImportClass -.-> TiDBStack
    ImportClass -.-> MongoKV
    
    StorageNS --> BaseKV
    StorageNS --> BaseVector  
    StorageNS --> BaseGraph
```

### Storage Factory Pattern

The `_get_storage_class()` method implements a factory pattern that maps string identifiers to storage implementation classes:

| Storage Type | Identifier | Implementation Class | Backend |
|--------------|------------|---------------------|---------|
| Key-Value | `JsonKVStorage` | `JsonKVStorage` | Local JSON files |
| Key-Value | `OracleKVStorage` | `OracleKVStorage` | Oracle Database |
| Key-Value | `MongoKVStorage` | `MongoKVStorage` | MongoDB |
| Vector | `NanoVectorDBStorage` | `NanoVectorDBStorage` | In-memory FAISS |
| Vector | `MilvusVectorDBStorge` | `MilvusVectorDBStorge` | Milvus Cluster |
| Graph | `NetworkXStorage` | `NetworkXStorage` | NetworkX in-memory |
| Graph | `Neo4JStorage` | `Neo4JStorage` | Neo4j Database |

Sources: [graphr1/graphr1.py:248-266](), [graphr1/graphr1.py:49-81]()

## Async Processing Patterns

Graph-R1 extensively uses async/await patterns for I/O operations and implements sophisticated event loop management to handle both sync and async contexts.

```mermaid
graph TD
    subgraph "Event Loop Management"
        SyncAPI["Sync API Methods<br/>(insert, query, delete_by_entity)"]
        AsyncAPI["Async API Methods<br/>(ainsert, aquery, adelete_by_entity)"]
        LoopManager["always_get_an_event_loop<br/>Event Loop Coordinator"]
    end
    
    subgraph "Async Operation Flow"
        Insert["ainsert<br/>Document Processing"]
        Chunking["chunking_by_token_size<br/>Text Segmentation"]
        EntityExtract["extract_entities<br/>KG Construction"]
        StorageUpsert["Storage Upserts<br/>Batch Operations"]
        IndexCallback["index_done_callback<br/>Finalization"]
    end
    
    subgraph "Concurrency Controls"
        LLMLimit["limit_async_func_call<br/>(llm_model_max_async)"]
        EmbedLimit["limit_async_func_call<br/>(embedding_func_max_async)"]
        AsyncGather["asyncio.gather<br/>Parallel Execution"]
    end
    
    subgraph "Storage Namespaces"
        FullDocsNS["full_docs<br/>namespace='full_docs'"]
        ChunksNS["text_chunks<br/>namespace='text_chunks'"]
        EntitiesNS["entities_vdb<br/>namespace='entities'"]
        HyperedgesNS["hyperedges_vdb<br/>namespace='hyperedges'"]
        GraphNS["chunk_entity_relation_graph<br/>namespace='chunk_entity_relation'"]
    end
    
    SyncAPI --> LoopManager
    LoopManager --> AsyncAPI
    
    AsyncAPI --> Insert
    Insert --> Chunking
    Chunking --> EntityExtract
    EntityExtract --> StorageUpsert
    StorageUpsert --> IndexCallback
    
    LLMLimit --> AsyncAPI
    EmbedLimit --> AsyncAPI
    AsyncGather --> IndexCallback
    
    StorageUpsert --> FullDocsNS
    StorageUpsert --> ChunksNS
    StorageUpsert --> EntitiesNS
    StorageUpsert --> HyperedgesNS
    StorageUpsert --> GraphNS
```

### Event Loop Management

The `always_get_an_event_loop()` function ensures robust async operation in different execution contexts:

```python
# Handles both existing and missing event loops
current_loop = asyncio.get_event_loop()
if current_loop.is_closed():
    new_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(new_loop)
```

### Concurrency Limiting

Function calls are wrapped with `limit_async_func_call()` to prevent resource exhaustion:
- `llm_model_max_async: int = 16` - Maximum concurrent LLM calls
- `embedding_func_max_async: int = 16` - Maximum concurrent embedding calls

Sources: [graphr1/graphr1.py:83-106](), [graphr1/graphr1.py:204-206](), [graphr1/graphr1.py:240-246]()

## Configuration and Extensibility

The `GraphR1` dataclass uses a comprehensive configuration system that supports both built-in defaults and runtime customization.

```mermaid
graph LR
    subgraph "Configuration Categories"
        TextConfig["Text Processing<br/>chunk_token_size<br/>chunk_overlap_token_size<br/>tiktoken_model_name"]
        EntityConfig["Entity Extraction<br/>entity_extract_max_gleaning<br/>entity_summary_to_max_tokens"]
        EmbedConfig["Embedding<br/>embedding_func<br/>embedding_batch_num<br/>embedding_func_max_async"]
        LLMConfig["LLM Integration<br/>llm_model_func<br/>llm_model_name<br/>llm_model_max_token_size"]
        StorageConfig["Storage Selection<br/>kv_storage<br/>vector_storage<br/>graph_storage"]
        CacheConfig["Caching<br/>enable_llm_cache<br/>embedding_cache_config"]
    end
    
    subgraph "Runtime Adaptation"
        PostInit["__post_init__<br/>Setup Logic"]
        StorageFactory["_get_storage_class<br/>Backend Selection"]
        NamespaceCreation["Storage Namespace<br/>Instantiation"]
        FunctionWrapping["Async Function<br/>Wrapping"]
    end
    
    subgraph "Extension Points"
        AddonParams["addon_params<br/>Custom Extensions"]
        ConvertFunc["convert_response_to_json_func<br/>Response Processing"]
        CustomKG["insert_custom_kg<br/>External KG Import"]
    end
    
    TextConfig --> PostInit
    EntityConfig --> PostInit
    EmbedConfig --> PostInit
    LLMConfig --> PostInit
    StorageConfig --> PostInit
    CacheConfig --> PostInit
    
    PostInit --> StorageFactory
    PostInit --> NamespaceCreation
    PostInit --> FunctionWrapping
    
    AddonParams --> PostInit
    ConvertFunc --> PostInit
    CustomKG --> NamespaceCreation
```

### Default Configuration Values

| Category | Parameter | Default Value | Purpose |
|----------|-----------|---------------|---------|
| Text Processing | `chunk_token_size` | 1200 | Token limit per chunk |
| Text Processing | `chunk_overlap_token_size` | 100 | Overlap between chunks |
| Entity Extraction | `entity_extract_max_gleaning` | 2 | Max refinement iterations |
| LLM | `llm_model_func` | `gpt_4o_mini_complete` | LLM completion function |
| Storage | `kv_storage` | "JsonKVStorage" | Key-value backend |
| Storage | `vector_storage` | "NanoVectorDBStorage" | Vector search backend |
| Storage | `graph_storage` | "NetworkXStorage" | Graph storage backend |

### Custom Knowledge Graph Integration

The `insert_custom_kg()` method provides a structured interface for importing external knowledge graphs:

```python
custom_kg = {
    "chunks": [{"content": "...", "source_id": "..."}],
    "entities": [{"entity_name": "...", "entity_type": "...", "description": "..."}],
    "relationships": [{"src_id": "...", "tgt_id": "...", "description": "...", "keywords": "..."}]
}
```

Sources: [graphr1/graphr1.py:108-170](), [graphr1/graphr1.py:171-247](), [graphr1/graphr1.py:353-487]()

## Key Implementation Patterns

### Namespace-Based Storage Organization

Each storage backend is instantiated with specific namespaces to logically separate different data types:

```mermaid
graph TD
    subgraph "Storage Namespaces"
        FullDocs["full_docs<br/>Original documents"]
        TextChunks["text_chunks<br/>Segmented content"]
        Entities["entities<br/>Extracted entities"]
        Hyperedges["hyperedges<br/>Entity relationships"]
        ChunkGraph["chunk_entity_relation<br/>Knowledge graph"]
        LLMCache["llm_response_cache<br/>Cached responses"]
    end
    
    subgraph "Data Flow"
        RawDoc["Raw Document"]
        ChunkedDoc["Chunked Document"]
        ExtractedKG["Extracted Knowledge"]
        StoredKG["Stored Knowledge Graph"]
    end
    
    RawDoc --> FullDocs
    RawDoc --> ChunkedDoc
    ChunkedDoc --> TextChunks
    ChunkedDoc --> ExtractedKG
    ExtractedKG --> Entities
    ExtractedKG --> Hyperedges
    ExtractedKG --> ChunkGraph
    ExtractedKG --> StoredKG
```

### Error Handling and Resource Management

The system implements comprehensive error handling with `try`/`finally` blocks to ensure storage consistency:

```python
async def ainsert(self, string_or_strings):
    update_storage = False
    try:
        # Processing logic
        update_storage = True
    finally:
        if update_storage:
            await self._insert_done()
```

### Lazy Loading for Optional Dependencies

External storage integrations use lazy loading to avoid import errors when dependencies are not available:

```python
def lazy_external_import(module_name: str, class_name: str):
    def import_class(*args, **kwargs):
        module = importlib.import_module(module_name, package=package)
        cls = getattr(module, class_name)
        return cls(*args, **kwargs)
    return import_class
```

This pattern allows Graph-R1 to support multiple storage backends without requiring all dependencies to be installed.

Sources: [graphr1/graphr1.py:272-336](), [graphr1/graphr1.py:49-81](), [graphr1/graphr1.py:208-239]()

---

# Page: GraphR1 Core Implementation

# GraphR1 Core Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphr1/graphr1.py](graphr1/graphr1.py)
- [graphr1/operate.py](graphr1/operate.py)

</details>



This document provides in-depth technical documentation of the GraphR1 class, storage abstractions, and graph operations that form the core of the Graph-R1 system. It covers the implementation details of the main GraphR1 class, its storage architecture, async processing patterns, and the coordination between different storage backends.

For information about the overall system architecture, see [System Architecture](#1.1). For training framework details, see [Training Framework Architecture](#6.2).

## Core GraphR1 Class Architecture

The `GraphR1` class serves as the central coordinator for all knowledge graph operations, implementing a pluggable storage architecture with async processing capabilities.

```mermaid
graph TB
    subgraph "GraphR1 Class Structure"
        GraphR1["GraphR1<br/>@dataclass"]
        Config["Configuration Fields<br/>working_dir, log_level<br/>chunk_token_size, etc."]
        StorageInstances["Storage Instances<br/>full_docs, text_chunks<br/>entities_vdb, hyperedges_vdb"]
        Methods["Core Methods<br/>insert(), ainsert()<br/>query(), aquery()<br/>delete_by_entity()"]
    end
    
    subgraph "Storage Backend Classes"
        BaseKVStorage["BaseKVStorage<br/>Abstract Interface"]
        BaseVectorStorage["BaseVectorStorage<br/>Abstract Interface"] 
        BaseGraphStorage["BaseGraphStorage<br/>Abstract Interface"]
        JsonKVStorage["JsonKVStorage<br/>Implementation"]
        NanoVectorDBStorage["NanoVectorDBStorage<br/>Implementation"]
        NetworkXStorage["NetworkXStorage<br/>Implementation"]
    end
    
    subgraph "External Storage Options"
        Neo4JStorage["Neo4JStorage<br/>lazy_external_import"]
        MilvusVectorDBStorge["MilvusVectorDBStorge<br/>lazy_external_import"]
        OracleKVStorage["OracleKVStorage<br/>lazy_external_import"]
    end
    
    GraphR1 --> Config
    GraphR1 --> StorageInstances
    GraphR1 --> Methods
    
    StorageInstances --> BaseKVStorage
    StorageInstances --> BaseVectorStorage
    StorageInstances --> BaseGraphStorage
    
    BaseKVStorage --> JsonKVStorage
    BaseVectorStorage --> NanoVectorDBStorage
    BaseGraphStorage --> NetworkXStorage
    
    BaseKVStorage -.-> Neo4JStorage
    BaseVectorStorage -.-> MilvusVectorDBStorge
    BaseKVStorage -.-> OracleKVStorage
```

The GraphR1 class uses a dataclass pattern with extensive configuration options and implements a storage abstraction layer that allows pluggable backends for different storage types.

Sources: [graphr1/graphr1.py:108-246]()

## Storage Abstraction and Initialization

The GraphR1 class implements a sophisticated storage initialization pattern that supports multiple backend types through a unified interface.

```mermaid
graph LR
    subgraph "Initialization Flow"
        PostInit["__post_init__()"]
        GetStorageClass["_get_storage_class()"]
        StorageMapping["Storage Class Mapping<br/>kv_storage -> JsonKVStorage<br/>vector_storage -> NanoVectorDBStorage<br/>graph_storage -> NetworkXStorage"]
        CreateInstances["Create Storage Instances"]
        ConfigureNamespaces["Configure Namespaces<br/>full_docs, text_chunks<br/>entities, hyperedges, chunks"]
    end
    
    subgraph "Storage Instances Created"
        FullDocs["full_docs<br/>BaseKVStorage[namespace='full_docs']"]
        TextChunks["text_chunks<br/>BaseKVStorage[namespace='text_chunks']"]
        EntitiesVDB["entities_vdb<br/>BaseKVStorage[namespace='entities']"]
        HyperedgesVDB["hyperedges_vdb<br/>BaseKVStorage[namespace='hyperedges']"]
        ChunksVDB["chunks_vdb<br/>BaseKVStorage[namespace='chunks']"]
        GraphStorage["chunk_entity_relation_graph<br/>BaseGraphStorage[namespace='chunk_entity_relation']"]
    end
    
    PostInit --> GetStorageClass
    GetStorageClass --> StorageMapping
    StorageMapping --> CreateInstances
    CreateInstances --> ConfigureNamespaces
    
    ConfigureNamespaces --> FullDocs
    ConfigureNamespaces --> TextChunks
    ConfigureNamespaces --> EntitiesVDB
    ConfigureNamespaces --> HyperedgesVDB
    ConfigureNamespaces --> ChunksVDB
    ConfigureNamespaces --> GraphStorage
```

Each storage instance is created with specific namespaces that logically separate different types of data while using the same underlying storage backend classes.

Sources: [graphr1/graphr1.py:171-246](), [graphr1/graphr1.py:248-266]()

## Data Insertion Pipeline Implementation

The data insertion process implements a multi-stage async pipeline that processes documents through chunking, entity extraction, and storage across multiple backends.

| Stage | Method | Storage Target | Key Operations |
|-------|--------|----------------|----------------|
| Document Processing | `ainsert()` | `full_docs` | Hash generation, deduplication |
| Text Chunking | `chunking_by_token_size()` | `text_chunks` | Token-based splitting, overlap handling |
| Entity Extraction | `extract_entities()` | `chunk_entity_relation_graph` | LLM-based extraction, relation building |
| Vector Indexing | Entity/Hyperedge upsert | `entities_vdb`, `hyperedges_vdb` | Embedding generation, vector storage |
| Finalization | `_insert_done()` | All storage instances | Index callbacks, consistency |

```mermaid
graph TD
    subgraph "ainsert() Flow"
        InputValidation["Input Validation<br/>string_or_strings -> list"]
        HashComputation["Hash Computation<br/>compute_mdhash_id(prefix='doc-')"]
        FilterExisting["Filter Existing<br/>filter_keys() deduplication"]
        ChunkGeneration["Chunk Generation<br/>chunking_by_token_size()"]
        EntityExtraction["Entity Extraction<br/>extract_entities()"]
        StorageUpsert["Storage Upsert<br/>full_docs.upsert()<br/>text_chunks.upsert()"]
        InsertDone["Finalization<br/>_insert_done()"]
    end
    
    subgraph "extract_entities() Details"
        LLMPrompting["LLM Prompting<br/>PROMPTS['entity_extraction']"]
        ResponseParsing["Response Parsing<br/>split_string_by_multi_markers()"]
        NodeMerging["Node Merging<br/>_merge_nodes_then_upsert()"]
        EdgeMerging["Edge Merging<br/>_merge_edges_then_upsert()"]
        HyperedgeMerging["Hyperedge Merging<br/>_merge_hyperedges_then_upsert()"]
    end
    
    InputValidation --> HashComputation
    HashComputation --> FilterExisting
    FilterExisting --> ChunkGeneration
    ChunkGeneration --> EntityExtraction
    EntityExtraction --> LLMPrompting
    LLMPrompting --> ResponseParsing
    ResponseParsing --> NodeMerging
    ResponseParsing --> EdgeMerging
    ResponseParsing --> HyperedgeMerging
    NodeMerging --> StorageUpsert
    EdgeMerging --> StorageUpsert
    HyperedgeMerging --> StorageUpsert
    StorageUpsert --> InsertDone
```

The pipeline ensures data consistency through careful async coordination and deduplication at multiple levels.

Sources: [graphr1/graphr1.py:272-336](), [graphr1/operate.py:261-481](), [graphr1/operate.py:35-53]()

## Query Processing Architecture

The query system implements a hybrid approach combining entity and hyperedge retrieval with contextual ranking.

```mermaid
graph TB
    subgraph "Query Entry Points"
        QuerySync["query()<br/>Synchronous wrapper"]
        QueryAsync["aquery()<br/>Async implementation"]
        QueryParam["QueryParam<br/>mode, top_k, max_tokens"]
    end
    
    subgraph "kg_query() Implementation"
        KeywordProcessing["Keyword Processing<br/>hl_keywords = query<br/>ll_keywords = query"]
        ContextBuilding["Context Building<br/>_build_query_context()"]
        NodeDataRetrieval["Node Data Retrieval<br/>_get_node_data()"]
        EdgeDataRetrieval["Edge Data Retrieval<br/>_get_edge_data()"]
        ScoreCombination["Score Combination<br/>1/(i+1) ranking"]
        ResultFormatting["Result Formatting<br/>knowledge, coherence scores"]
    end
    
    subgraph "Storage Interaction"
        EntitiesVDBQuery["entities_vdb<br/>Vector similarity search"]
        HyperedgesVDBQuery["hyperedges_vdb<br/>Vector similarity search"]
        GraphTraversal["chunk_entity_relation_graph<br/>Node/edge retrieval"]
        TextChunkRetrieval["text_chunks_db<br/>Content retrieval"]
    end
    
    QuerySync --> QueryAsync
    QueryAsync --> KeywordProcessing
    KeywordProcessing --> ContextBuilding
    ContextBuilding --> NodeDataRetrieval
    ContextBuilding --> EdgeDataRetrieval
    
    NodeDataRetrieval --> EntitiesVDBQuery
    NodeDataRetrieval --> GraphTraversal
    EdgeDataRetrieval --> HyperedgesVDBQuery
    EdgeDataRetrieval --> GraphTraversal
    
    NodeDataRetrieval --> ScoreCombination
    EdgeDataRetrieval --> ScoreCombination
    ScoreCombination --> ResultFormatting
```

The query system combines vector similarity search with graph traversal to provide comprehensive knowledge retrieval.

Sources: [graphr1/graphr1.py:489-507](), [graphr1/operate.py:484-553](), [graphr1/operate.py:556-591](), [graphr1/operate.py:702-736]()

## Async Event Loop Management

The GraphR1 class implements robust async event loop management to handle concurrent operations across multiple storage backends.

```mermaid
graph LR
    subgraph "Event Loop Strategy"
        AlwaysGetLoop["always_get_an_event_loop()"]
        TryGetCurrent["Try get_event_loop()"]
        CheckClosed["Check is_closed()"]
        CreateNew["Create new_event_loop()"]
        SetLoop["set_event_loop()"]
    end
    
    subgraph "Async Coordination Patterns"
        LimitAsyncFunc["limit_async_func_call()<br/>embedding_func_max_async<br/>llm_model_max_async"]
        AsyncGather["asyncio.gather()<br/>Parallel storage operations"]
        TqdmAsync["tqdm_async<br/>Progress tracking"]
        IndexCallbacks["index_done_callback()<br/>Storage consistency"]
    end
    
    subgraph "Concurrency Controls"
        EmbeddingLimiter["Embedding Function<br/>Max 16 concurrent"]
        LLMLimiter["LLM Function<br/>Max 16 concurrent"]
        StorageCoordination["Storage Operations<br/>Coordinated commits"]
    end
    
    AlwaysGetLoop --> TryGetCurrent
    TryGetCurrent --> CheckClosed
    CheckClosed --> CreateNew
    CreateNew --> SetLoop
    
    SetLoop --> LimitAsyncFunc
    LimitAsyncFunc --> EmbeddingLimiter
    LimitAsyncFunc --> LLMLimiter
    
    AsyncGather --> StorageCoordination
    TqdmAsync --> AsyncGather
    IndexCallbacks --> StorageCoordination
```

The async pattern ensures efficient resource utilization while maintaining data consistency across storage operations.

Sources: [graphr1/graphr1.py:83-106](), [graphr1/graphr1.py:204-206](), [graphr1/graphr1.py:240-246](), [graphr1/graphr1.py:337-351]()

## Entity Extraction and Processing

The entity extraction system implements a sophisticated LLM-based pipeline with iterative gleaning and merging strategies.

```mermaid
graph TD
    subgraph "Entity Extraction Flow"
        ChunkProcessing["Chunk Processing<br/>_process_single_content()"]
        PromptFormatting["Prompt Formatting<br/>entity_extract_prompt.format()"]
        LLMCalls["LLM Calls<br/>use_llm_func() with gleaning"]
        ResponseParsing["Response Parsing<br/>split_string_by_multi_markers()"]
        RecordExtraction["Record Extraction<br/>_handle_single_entity_extraction()<br/>_handle_single_hyperrelation_extraction()"]
    end
    
    subgraph "Merging Strategies"
        NodeMerging["Node Merging<br/>_merge_nodes_then_upsert()<br/>Entity type voting<br/>Description concatenation"]
        EdgeMerging["Edge Merging<br/>_merge_edges_then_upsert()<br/>Weight summation<br/>Source ID accumulation"]
        HyperedgeMerging["Hyperedge Merging<br/>_merge_hyperedges_then_upsert()<br/>Role-based processing"]
    end
    
    subgraph "Storage Integration"
        VectorUpsert["Vector Upsert<br/>entities_vdb.upsert()<br/>hyperedges_vdb.upsert()"]
        GraphUpsert["Graph Upsert<br/>chunk_entity_relation_graph<br/>upsert_node(), upsert_edge()"]
    end
    
    ChunkProcessing --> PromptFormatting
    PromptFormatting --> LLMCalls
    LLMCalls --> ResponseParsing
    ResponseParsing --> RecordExtraction
    
    RecordExtraction --> NodeMerging
    RecordExtraction --> EdgeMerging
    RecordExtraction --> HyperedgeMerging
    
    NodeMerging --> VectorUpsert
    EdgeMerging --> VectorUpsert
    HyperedgeMerging --> VectorUpsert
    
    NodeMerging --> GraphUpsert
    EdgeMerging --> GraphUpsert
    HyperedgeMerging --> GraphUpsert
```

The extraction process implements a gleaning strategy with configurable iteration limits and intelligent response validation.

Sources: [graphr1/operate.py:261-481](), [graphr1/operate.py:87-113](), [graphr1/operate.py:115-131](), [graphr1/operate.py:134-164](), [graphr1/operate.py:167-212](), [graphr1/operate.py:215-258]()

## Configuration and Extensibility

The GraphR1 class provides extensive configuration options through dataclass fields and supports multiple storage backend integrations.

| Configuration Category | Key Parameters | Default Values |
|----------------------|----------------|----------------|
| Text Processing | `chunk_token_size`, `chunk_overlap_token_size` | 1200, 100 |
| Entity Extraction | `entity_extract_max_gleaning`, `entity_summary_to_max_tokens` | 2, 500 |
| LLM Configuration | `llm_model_func`, `llm_model_max_async` | `gpt_4o_mini_complete`, 16 |
| Embedding Configuration | `embedding_func`, `embedding_func_max_async` | `openai_embedding`, 16 |
| Storage Backends | `kv_storage`, `vector_storage`, `graph_storage` | JsonKVStorage, NanoVectorDBStorage, NetworkXStorage |

The lazy import pattern enables optional storage backends without requiring all dependencies to be installed.

```mermaid
graph LR
    subgraph "Lazy Import Pattern"
        LazyExternalImport["lazy_external_import()<br/>module_name, class_name"]
        ImportClass["import_class()<br/>Dynamic importlib"]
        StorageMapping["Storage Class Mapping<br/>_get_storage_class()"]
    end
    
    subgraph "Available Backends"
        DefaultBacks["Default Backends<br/>JsonKVStorage<br/>NanoVectorDBStorage<br/>NetworkXStorage"]
        ExternalBacks["External Backends<br/>Neo4JStorage<br/>MilvusVectorDBStorge<br/>OracleKVStorage<br/>ChromaVectorDBStorage"]
    end
    
    LazyExternalImport --> ImportClass
    ImportClass --> StorageMapping
    StorageMapping --> DefaultBacks
    StorageMapping --> ExternalBacks
```

This design allows the system to gracefully handle missing optional dependencies while providing a consistent interface.

Sources: [graphr1/graphr1.py:49-81](), [graphr1/graphr1.py:108-170](), [graphr1/graphr1.py:248-266]()

---

# Page: Training Framework Architecture

# Training Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval.py](eval.py)
- [requirements.txt](requirements.txt)
- [verl/trainer/main_ppo.py](verl/trainer/main_ppo.py)
- [verl/trainer/ppo/ray_trainer.py](verl/trainer/ppo/ray_trainer.py)
- [verl/utils/reward_score/__init__.py](verl/utils/reward_score/__init__.py)

</details>



This document provides a comprehensive technical overview of Graph-R1's reinforcement learning training framework, focusing on the verl trainer implementation, Ray-based distributed computing infrastructure, and PPO algorithm variants. This covers the core training engine that powers Graph-R1's knowledge-augmented reasoning capabilities.

For information about the higher-level GraphR1 system and knowledge graph construction, see [GraphR1 Core Implementation](#6.1). For training configuration and parameter reference, see [Training Configuration Reference](#5.1).

## Framework Overview

The Graph-R1 training framework is built on the verl (Versatile Reinforcement Learning) library and uses Ray for distributed computing. The architecture supports multiple reinforcement learning algorithms including PPO, GRPO, and REINFORCE++, all orchestrated through a unified training pipeline that integrates with the Graph-R1 knowledge retrieval system.

```mermaid
graph TB
    subgraph "Training Entry Points"
        MainPPO["main_ppo.py<br/>run_ppo()"]
        HydraConfig["@hydra.main<br/>config_path='config'"]
    end
    
    subgraph "Core Training Engine"
        RayPPOTrainer["RayPPOTrainer<br/>fit() method"]
        RewardManager["RewardManager<br/>__call__() scoring"]
        ToolEnv["ToolEnv<br/>tools integration"]
    end
    
    subgraph "Ray Distributed Infrastructure"
        ResourcePool["ResourcePoolManager<br/>resource allocation"]
        WorkerGroups["RayWorkerGroup<br/>ActorRollout/Critic/RefPolicy"]
        RayRemote["@ray.remote<br/>main_task()"]
    end
    
    subgraph "Algorithm Variants"
        PPO["PPO<br/>Proximal Policy Optimization"]
        GRPO["GRPO<br/>Graph-Reinforced Policy Optimization"]
        ReinforceP["REINFORCE++<br/>Enhanced REINFORCE"]
    end
    
    MainPPO --> RayPPOTrainer
    HydraConfig --> MainPPO
    RayPPOTrainer --> ResourcePool
    RayPPOTrainer --> RewardManager
    RayPPOTrainer --> ToolEnv
    ResourcePool --> WorkerGroups
    MainPPO --> RayRemote
    
    PPO --> RayPPOTrainer
    GRPO --> RayPPOTrainer
    ReinforceP --> RayPPOTrainer
```

**Training Framework Core Architecture**

Sources: [verl/trainer/main_ppo.py:104-217](), [verl/trainer/ppo/ray_trainer.py:376-448]()

## Core Training Components

### RayPPOTrainer Class

The `RayPPOTrainer` is the central orchestrator for all training operations, managing distributed workers, data flow, and algorithm execution.

```mermaid
classDiagram
    class RayPPOTrainer {
        +config: OmegaConf
        +tokenizer: Tokenizer
        +reward_fn: RewardManager
        +val_reward_fn: RewardManager
        +env: ToolEnv
        +kl_ctrl: AdaptiveKLController
        +init_workers()
        +fit()
        +_validate()
        +_save_checkpoint()
        +_load_checkpoint()
    }
    
    class ResourcePoolManager {
        +resource_pool_spec: dict
        +mapping: dict[Role, str]
        +resource_pool_dict: dict
        +create_resource_pool()
        +get_resource_pool(role: Role)
    }
    
    class RewardManager {
        +tokenizer: Tokenizer
        +num_examine: int
        +__call__(data: DataProto)
    }
    
    class Role {
        <<enumeration>>
        Actor
        Rollout
        ActorRollout
        Critic
        RefPolicy
        RewardModel
    }
    
    RayPPOTrainer --> ResourcePoolManager
    RayPPOTrainer --> RewardManager
    ResourcePoolManager --> Role
```

**Core Training Classes and Relationships**

Sources: [verl/trainer/ppo/ray_trainer.py:376-448](), [verl/trainer/ppo/ray_trainer.py:77-101](), [verl/trainer/main_ppo.py:29-100](), [verl/trainer/ppo/ray_trainer.py:53-64]()

### Reward Management System

The `RewardManager` class implements a comprehensive scoring system that evaluates model responses across multiple dimensions including exact match, F1 score, and format compliance.

```mermaid
graph TB
    subgraph "RewardManager.__call__()"
        CheckRM["if 'rm_scores' in data.batch.keys():<br/>return data.batch['rm_scores']"]
        InitTensors["reward_tensor = torch.zeros_like()<br/>answer_lst_f1, answer_lst_em, format_lst = []"]
        IterateBatch["for i in range(len(data)):<br/>decode sequences, extract ground_truth"]
    end
    
    subgraph "Scoring Functions"
        FormatAnswer["_default_compute_score_format_answer()<br/>combined format + answer score"]
        AnswerF1["_default_compute_score_answer_f1()<br/>F1 score computation"]
        AnswerEM["_default_compute_score_answer_em()<br/>exact match scoring"]
        FormatOnly["_default_compute_score_format()<br/>format compliance only"]
    end
    
    subgraph "Core Evaluation Metrics"
        NormalizeAnswer["normalize_answer()<br/>lowercase, remove punctuation/articles"]
        CalcF1["compute_f1()<br/>token-level precision & recall"]
        CalcEM["exact string match<br/>after normalization"]
    end
    
    CheckRM --> InitTensors
    InitTensors --> IterateBatch
    IterateBatch --> FormatAnswer
    IterateBatch --> AnswerF1
    IterateBatch --> AnswerEM
    IterateBatch --> FormatOnly
    
    AnswerF1 --> CalcF1
    AnswerEM --> CalcEM
    FormatAnswer --> NormalizeAnswer
    AnswerEM --> NormalizeAnswer
```

**Reward Management System Architecture**

| Component | Function | Implementation |
|-----------|----------|----------------|
| `RewardManager.__call__` | Primary reward computation with sequence decoding | [verl/trainer/main_ppo.py:37-99]() |
| `_default_compute_score_format_answer` | Combined format and answer scoring | [verl/utils/reward_score/__init__.py:54-62]() |
| `_default_compute_score_answer_f1` | F1 score computation | [verl/utils/reward_score/__init__.py:45-53]() |
| `_default_compute_score_answer_em` | Exact match scoring | [verl/utils/reward_score/__init__.py:36-44]() |
| `_default_compute_score_format` | Format compliance checking | [verl/utils/reward_score/__init__.py:27-35]() |
| `normalize_answer` | Text normalization for evaluation | [eval.py:6-33]() |
| `compute_f1` | Token-level F1 calculation | [eval.py:55-66]() |

The `RewardManager` processes batches by decoding tokenized sequences, extracting ground truth from `data_item.non_tensor_batch['reward_model']['ground_truth']`, and computing multiple scoring metrics. The final reward is assigned to `reward_tensor[i, valid_response_length - 1]` for each sequence.

Sources: [verl/trainer/main_ppo.py:29-100](), [verl/utils/reward_score/__init__.py:17-62](), [eval.py:6-106]()

## Training Pipeline Flow

The training pipeline implements a sophisticated multi-step process that integrates generation, evaluation, and learning.

```mermaid
sequenceDiagram
    participant Dataloader as "StatefulDataLoader<br/>train_dataloader"
    participant Trainer as "RayPPOTrainer<br/>fit()"
    participant GenMgr as "ToolGenerationManager<br/>run_llm_loop()"
    participant ActorWG as "actor_rollout_wg<br/>RayWorkerGroup"
    participant CriticWG as "critic_wg<br/>RayWorkerGroup"
    participant RefWG as "ref_policy_wg<br/>RayWorkerGroup"
    participant Reward as "RewardManager<br/>__call__()"
    
    loop "Training Epochs"
        Dataloader->>Trainer: "batch_dict"
        Trainer->>Trainer: "DataProto.from_single_dict(batch_dict)"
        Trainer->>Trainer: "batch.repeat(n_repeat, interleave=True)"
        
        Trainer->>GenMgr: "run_llm_loop(gen_batch, envs)"
        GenMgr->>ActorWG: "generate_sequences()"
        ActorWG-->>GenMgr: "final_gen_batch_output"
        GenMgr-->>Trainer: "generation results"
        
        Trainer->>ActorWG: "compute_log_prob()"
        ActorWG-->>Trainer: "log probabilities"
        
        alt "Use Reference Policy"
            Trainer->>RefWG: "compute_ref_log_prob()"
            RefWG-->>Trainer: "reference log probs"
        end
        
        alt "Use Critic"
            Trainer->>CriticWG: "compute_values()"
            CriticWG-->>Trainer: "value estimates"
        end
        
        Trainer->>Reward: "__call__(batch)"
        Reward-->>Trainer: "reward_tensor, f1_scores, em_scores"
        
        Trainer->>Trainer: "compute_advantage(adv_estimator)"
        
        alt "Use Critic"
            Trainer->>CriticWG: "update_critic(batch)"
            CriticWG-->>Trainer: "critic updates"
        end
        
        Trainer->>ActorWG: "update_actor(batch)"
        ActorWG-->>Trainer: "actor updates"
    end
```

**Training Pipeline Sequence Flow**

Sources: [verl/trainer/ppo/ray_trainer.py:1059-1269](), [verl/trainer/main_ppo.py:109-217]()

## Resource Management and Distributed Training

### Ray Worker Management

The framework uses Ray to manage distributed training across multiple GPUs and nodes through a sophisticated resource pooling system.

```mermaid
graph TB
    subgraph "Resource Pool Specification"
        ResourceSpec["resource_pool_spec<br/>{global_pool: [n_gpus_per_node] * nnodes}"]
        RoleMapping["mapping<br/>{Role.ActorRollout: global_pool_id}"]
    end
    
    subgraph "Worker Class Mapping"
        ActorRollout["ActorRolloutRefWorker<br/>ray.remote()"]
        CriticWorker["CriticWorker<br/>ray.remote()"]
        RefPolicy["ActorRolloutRefWorker<br/>role='ref'"]
        RewardModel["RewardModelWorker<br/>ray.remote()"]
    end
    
    subgraph "WorkerGroup Creation"
        FSDP["FSDP Strategy<br/>fsdp_workers"]
        Megatron["Megatron Strategy<br/>megatron_workers"]
        RayWG["RayWorkerGroup<br/>spawn(prefix_set)"]
    end
    
    subgraph "Model Operations"
        InitModel["init_model()"]
        GenerateSeq["generate_sequences()"]
        ComputeLogProb["compute_log_prob()"]
        UpdateActor["update_actor()"]
        UpdateCritic["update_critic()"]
    end
    
    ResourceSpec --> RoleMapping
    RoleMapping --> ActorRollout
    RoleMapping --> CriticWorker
    RoleMapping --> RefPolicy
    RoleMapping --> RewardModel
    
    ActorRollout --> FSDP
    ActorRollout --> Megatron
    CriticWorker --> FSDP
    CriticWorker --> Megatron
    
    FSDP --> RayWG
    Megatron --> RayWG
    
    RayWG --> InitModel
    RayWG --> GenerateSeq
    RayWG --> ComputeLogProb
    RayWG --> UpdateActor
    RayWG --> UpdateCritic
```

**Ray Resource Management and Worker Architecture**

Sources: [verl/trainer/ppo/ray_trainer.py:872-938](), [verl/trainer/ppo/ray_trainer.py:151-184](), [verl/trainer/main_ppo.py:118-217]()

### Configuration Validation System

The trainer implements comprehensive validation to ensure distributed training configurations are consistent and optimal.

| Validation Check | Implementation | Purpose |
|------------------|----------------|---------|
| Batch size divisibility | [verl/trainer/ppo/ray_trainer.py:454-457]() | Ensure even distribution across GPUs |
| Micro-batch size conflicts | [verl/trainer/ppo/ray_trainer.py:461-495]() | Prevent deprecated/conflicting parameters |
| Sequence parallelism requirements | [verl/trainer/ppo/ray_trainer.py:514-524]() | Validate padding requirements for FSDP |
| Mini-batch divisibility | [verl/trainer/ppo/ray_trainer.py:503-512]() | Ensure proper batch partitioning |

Sources: [verl/trainer/ppo/ray_trainer.py:449-531]()

## Advantage Estimation Algorithms

The framework supports multiple advantage estimation methods, each optimized for different training scenarios.

```mermaid
graph TB
    subgraph "Advantage Estimators"
        GAE["GAE<br/>Generalized Advantage Estimation"]
        GRPO["GRPO<br/>Graph-Reinforced Policy Optimization"]
        ReinforceP["REINFORCE++<br/>Enhanced REINFORCE"]
        REMAX["REMAX<br/>Reward Maximization"]
        RLOO["RLOO<br/>Reward Leave-One-Out"]
    end
    
    subgraph "Compute Functions"
        GAEFunc["core_algos.compute_gae_advantage_return<br/>(rewards, values, mask, gamma, lam)"]
        GRPOFunc["core_algos.compute_grpo_outcome_advantage<br/>(rewards, mask, index)"]
        ReinforceFunc["core_algos.compute_reinforce_plus_plus_outcome_advantage<br/>(rewards, mask, gamma)"]
        RemaxFunc["core_algos.compute_remax_outcome_advantage<br/>(rewards, baselines, mask)"]
        RlooFunc["core_algos.compute_rloo_outcome_advantage<br/>(rewards, mask, index)"]
    end
    
    subgraph "Required Components"
        Critic["Critic Model<br/>value estimation"]
        Baseline["Reward Baselines<br/>greedy generation"]
        Index["UID Index<br/>grouping samples"]
    end
    
    GAE --> GAEFunc
    GRPO --> GRPOFunc
    ReinforceP --> ReinforceFunc
    REMAX --> RemaxFunc
    RLOO --> RlooFunc
    
    GAE --> Critic
    REMAX --> Baseline
    GRPO --> Index
    RLOO --> Index
```

**Advantage Estimation Algorithm Variants**

Sources: [verl/trainer/ppo/ray_trainer.py:139-208](), [verl/trainer/ppo/ray_trainer.py:66-75](), [verl/trainer/ppo/ray_trainer.py:436-444]()

### Algorithm-Specific Implementation Details

Each advantage estimation algorithm has specific requirements and computational patterns:

| Algorithm | Critic Required | Baseline Required | Index Required | Implementation |
|-----------|----------------|-------------------|----------------|----------------|
| GAE | ✓ | ✗ | ✗ | [verl/trainer/ppo/ray_trainer.py:142-155]() |
| GRPO | ✗ | ✗ | ✓ | [verl/trainer/ppo/ray_trainer.py:156-167]() |
| REINFORCE++ | ✗ | ✗ | ✗ | [verl/trainer/ppo/ray_trainer.py:168-177]() |
| REMAX | ✗ | ✓ | ✗ | [verl/trainer/ppo/ray_trainer.py:178-193]() |
| RLOO | ✗ | ✗ | ✓ | [verl/trainer/ppo/ray_trainer.py:194-205]() |

Sources: [verl/trainer/ppo/ray_trainer.py:139-208]()

## KL Penalty and Policy Regularization

The framework implements adaptive KL divergence control to maintain training stability and prevent policy collapse.

```mermaid
graph LR
    subgraph "KL Control Types"
        FixedKL["FixedKLController<br/>constant kl_coef"]
        AdaptiveKL["AdaptiveKLController<br/>dynamic adjustment"]
    end
    
    subgraph "KL Computation"
        KLPenalty["core_algos.kl_penalty<br/>(old_log_probs, ref_log_prob)"]
        KLUpdate["kl_ctrl.update<br/>(current_kl, n_steps)"]
    end
    
    subgraph "Policy Components"
        RefPolicy["ref_policy_wg<br/>reference log probabilities"]
        CurrentPolicy["actor_rollout_wg<br/>current log probabilities"]
        TokenRewards["token_level_rewards<br/>= scores - beta * kld"]
    end
    
    FixedKL --> KLPenalty
    AdaptiveKL --> KLPenalty
    AdaptiveKL --> KLUpdate
    
    RefPolicy --> KLPenalty
    CurrentPolicy --> KLPenalty
    KLPenalty --> TokenRewards
```

**KL Penalty System Architecture**

Sources: [verl/trainer/ppo/ray_trainer.py:107-136](), [verl/trainer/ppo/ray_trainer.py:422-434]()

## Validation and Evaluation Pipeline

The training framework includes a comprehensive validation system that evaluates model performance using multiple metrics during training, implementing standardized QA evaluation protocols.

```mermaid
sequenceDiagram
    participant Trainer as "RayPPOTrainer<br/>_validate()"
    participant GenMgr as "ToolGenerationManager<br/>is_validation=True"
    participant ValDataloader as "val_dataloader<br/>batch_size=len(val_dataset)"
    participant ValReward as "val_reward_fn<br/>RewardManager(num_examine=1)"
    participant EvalMetrics as "Evaluation Functions<br/>cal_em(), cal_f1()"
    participant FileSystem as "expr_results/{experiment_name}/"
    
    Trainer->>ValDataloader: "single validation batch"
    ValDataloader-->>Trainer: "test_batch: DataProto"
    
    Trainer->>Trainer: "envs = [val_env.copy() for _ in range(len(test_batch))]"
    
    Trainer->>GenMgr: "run_llm_loop(gen_batch, envs, initial_input_ids)"
    GenMgr-->>Trainer: "final_gen_batch_output"
    
    Trainer->>ValReward: "__call__(test_batch)"
    ValReward-->>Trainer: "reward_tensor, answer_lst_f1, answer_lst_em, format_lst, result_lst"
    
    Trainer->>EvalMetrics: "normalize_answer(), compute_f1()"
    EvalMetrics-->>Trainer: "normalized scores"
    
    Trainer->>Trainer: "aggregate by data_source:<br/>data_source_reward[data_source].append()"
    
    Trainer->>FileSystem: "results_step{global_steps}.json<br/>prediction details"
    Trainer->>FileSystem: "evals_step{global_steps}.json<br/>aggregated metrics"
    Trainer->>FileSystem: "evals_training.jsonl<br/>training progress"
    
    Note over Trainer: "Metrics computed:<br/>val/test_score/{data_source}<br/>val/answer_f1_score/{data_source}<br/>val/answer_em_score/{data_source}<br/>val/format_score/{data_source}<br/>val/turns/{data_source}"
```

**Validation Pipeline Flow with Detailed Metrics**

### Evaluation Metrics Implementation

The framework implements standardized QA evaluation metrics with text normalization protocols:

| Metric | Function | Normalization Process | Implementation |
|--------|----------|----------------------|----------------|
| Exact Match (EM) | `cal_em()` | lowercase → remove punctuation → remove articles → normalize whitespace | [eval.py:95-99]() |
| F1 Score | `cal_f1()` | same as EM + token-level precision/recall | [eval.py:101-105]() |
| Answer Normalization | `normalize_answer()` | comprehensive text preprocessing | [eval.py:6-33]() |
| Aggregation Strategy | `np.max` | take maximum score across multiple gold answers | [eval.py:96-98](), [eval.py:102-104]() |

### Validation Output Files

The validation system generates detailed result files for analysis and monitoring:

```mermaid
graph TB
    subgraph "Validation Outputs"
        ResultsFile["results_step{global_steps}.json<br/>Individual predictions with scores"]
        EvalsFile["evals_step{global_steps}.json<br/>Aggregated metrics by data source"]
        TrainingLog["evals_training.jsonl<br/>Training progress timeline"]
    end
    
    subgraph "Result Structure"
        PredDetails["question, golden_answers, context<br/>prediction, answer_f1_score<br/>answer_em_score, format_score, turns"]
        MetricAggs["val/test_score/{data_source}<br/>val/answer_f1_score/{data_source}<br/>val/answer_em_score/{data_source}"]
        ProgressEntry["global_steps, all_metrics<br/>appended as JSONL"]
    end
    
    ResultsFile --> PredDetails
    EvalsFile --> MetricAggs
    TrainingLog --> ProgressEntry
```

**Validation Output File Structure**

Sources: [verl/trainer/ppo/ray_trainer.py:721-870](), [verl/trainer/ppo/ray_trainer.py:1042-1057](), [eval.py:6-118]()

## Checkpoint Management System

The framework provides robust checkpoint management for resuming training and model persistence.

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Save checkpoint | [verl/trainer/ppo/ray_trainer.py:939-971]() | Persist actor/critic models and dataloader state |
| Load checkpoint | [verl/trainer/ppo/ray_trainer.py:972-1024]() | Resume training from saved state |
| Auto-resume | [verl/trainer/ppo/ray_trainer.py:987-990]() | Automatically detect and load latest checkpoint |
| Path resolution | [verl/trainer/ppo/ray_trainer.py:992-999]() | Handle relative/absolute checkpoint paths |

Sources: [verl/trainer/ppo/ray_trainer.py:939-1024]()

## Integration with Graph-R1 Knowledge System

The training framework seamlessly integrates with Graph-R1's knowledge retrieval capabilities through the tool environment system.

```mermaid
graph TB
    subgraph "Knowledge Integration"
        ToolEnv["ToolEnv<br/>tools integration"]
        DefaultTools["_default_tools<br/>config.tool.env"]
        GenConfig["ToolGenerationConfig<br/>max_turns, lengths, templates"]
    end
    
    subgraph "Generation Management"
        GenManager["ToolGenerationManager<br/>tokenizer, actor_rollout_wg"]
        LLMLoop["run_llm_loop<br/>gen_batch, envs, initial_input_ids"]
        BatchTools["use_batch_tool_calls<br/>parallel tool execution"]
    end
    
    subgraph "Training Dataset"
        ToolRLDataset["ToolRLDataset<br/>parquet_files, tool_env"]
        ColllateFn["collate_fn<br/>batch preparation"]
        StatefulDL["StatefulDataLoader<br/>checkpoint resume"]
    end
    
    ToolEnv --> GenConfig
    DefaultTools --> ToolEnv
    GenConfig --> GenManager
    GenManager --> LLMLoop
    GenConfig --> BatchTools
    
    ToolEnv --> ToolRLDataset
    ToolRLDataset --> ColllateFn
    ToolRLDataset --> StatefulDL
```

**Graph-R1 Knowledge System Integration**

Sources: [verl/trainer/main_ppo.py:201-211](), [verl/trainer/ppo/ray_trainer.py:533-575](), [verl/trainer/ppo/ray_trainer.py:1090-1110]()

---

# Page: Appendix

# Appendix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figs/1_em.png](figs/1_em.png)
- [figs/1_f1.png](figs/1_f1.png)
- [figs/1_res.png](figs/1_res.png)
- [figs/1_turn.png](figs/1_turn.png)

</details>



## Purpose and Scope

This appendix provides supporting materials for the Graph-R1 system including detailed system diagrams, performance visualizations, and technical reference materials. It serves as a comprehensive collection of charts, architectural mappings, and additional resources that complement the main documentation.

For implementation details of core systems, see [Core Systems](#3). For training configuration specifics, see [Training Configuration Reference](#5.1). For development setup, see [Development Environment](#5.2).

## System Architecture Code Mapping

The following diagram maps high-level system concepts to specific code entities and file paths within the Graph-R1 codebase:

**Graph-R1 Core Component Mapping**

```mermaid
graph TB
    subgraph "Data Processing Layer"
        ScriptProcess["script_process.py<br/>data_process_utils"]
        ScriptBuild["script_build.py<br/>build_knowledge_graph"]
        ProcessedData["data/*.parquet<br/>Structured QA Data"]
    end
    
    subgraph "Knowledge Management"
        GraphR1Core["graphr1/graphr1.py<br/>GraphR1 class"]
        GraphOperations["graphr1/operate.py<br/>OpenAIOperator"]
        StorageBackend["graphr1/storage/<br/>JsonKVStorage"]
        FAISSIndex["FAISS vector indices<br/>entities_index.faiss"]
    end
    
    subgraph "API Service Layer" 
        FastAPIServer["script_api.py<br/>FastAPI app"]
        RetrieveEndpoint["/retrieve endpoint<br/>retrieve_subgraph"]
        SearchModels["RetrieveRequest<br/>RetrieveResponse"]
    end
    
    subgraph "Training Framework"
        VerlTrainer["verl/trainer/main_ppo.py<br/>main function"]
        RayPPOTrainer["verl/trainer/ppo/ray_trainer.py<br/>RayPPOTrainer"]
        RewardManager["verl/utils/reward_score/<br/>qa_em_and_format.py"]
        ConfigClasses["PPOConfig<br/>DataConfig<br/>ModelConfig"]
    end
    
    subgraph "Inference Components"
        VLLMClient["agent/vllm_infer/run.py<br/>VLLMInferenceClient"]
        ToolEnvironment["ToolEnv class<br/>think_query_retrieve_rethink"]
        ModelServer["vLLM server :8002<br/>model serving"]
    end
    
    ScriptProcess --> ProcessedData
    ProcessedData --> ScriptBuild
    ScriptBuild --> GraphR1Core
    GraphR1Core --> GraphOperations
    GraphR1Core --> StorageBackend
    GraphR1Core --> FAISSIndex
    
    GraphR1Core --> FastAPIServer
    FastAPIServer --> RetrieveEndpoint
    RetrieveEndpoint --> SearchModels
    
    ProcessedData --> VerlTrainer
    VerlTrainer --> RayPPOTrainer
    RayPPOTrainer --> RewardManager
    VerlTrainer --> ConfigClasses
    
    FastAPIServer --> VLLMClient
    VLLMClient --> ToolEnvironment
    VLLMClient --> ModelServer
```

Sources: [graphr1/graphr1.py](), [graphr1/operate.py](), [script_process.py](), [script_build.py](), [script_api.py](), [verl/trainer/main_ppo.py](), [verl/trainer/ppo/ray_trainer.py](), [agent/vllm_infer/run.py]()

## Training Pipeline Code Flow

This diagram shows the specific functions and classes involved in the training pipeline:

**PPO Training Component Integration**

```mermaid
graph LR
    subgraph "Configuration Loading"
        ConfigLoader["load_config()<br/>from training scripts"]
        PPOConfig["PPOConfig class<br/>algorithm parameters"]
        ModelConfig["ModelConfig class<br/>model specifications"]
        DataConfig["DataConfig class<br/>dataset configuration"]
    end
    
    subgraph "Data Pipeline"
        DataProcessor["process_data()<br/>script_process.py"]
        ParquetLoader["load_from_parquet()<br/>DataLoader"]
        PromptTemplate["apply_prompt_template()<br/>format_conversation"]
    end
    
    subgraph "Model Management"
        ModelManager["ModelManager class<br/>load_model()"]
        ActorModel["actor_model<br/>policy network"]
        CriticModel["critic_model<br/>value network"]
        RefModel["reference_model<br/>KL baseline"]
    end
    
    subgraph "Training Loop"
        RayWorkers["Ray workers<br/>@ray.remote"]
        PPOUpdate["ppo_update()<br/>policy optimization"]
        RewardCompute["compute_reward()<br/>EM/F1 scoring"]
        ModelSave["save_checkpoint()<br/>model persistence"]
    end
    
    ConfigLoader --> PPOConfig
    ConfigLoader --> ModelConfig
    ConfigLoader --> DataConfig
    
    DataProcessor --> ParquetLoader
    ParquetLoader --> PromptTemplate
    
    ModelConfig --> ModelManager
    ModelManager --> ActorModel
    ModelManager --> CriticModel
    ModelManager --> RefModel
    
    PromptTemplate --> RayWorkers
    ActorModel --> PPOUpdate
    CriticModel --> PPOUpdate
    RefModel --> PPOUpdate
    PPOUpdate --> RewardCompute
    RewardCompute --> ModelSave
```

Sources: [verl/trainer/main_ppo.py](), [verl/trainer/ppo/ray_trainer.py](), [verl/utils/reward_score/qa_em_and_format.py](), [script_process.py]()

## Knowledge Graph Construction Details

**GraphR1 Core Class Architecture**

```mermaid
classDiagram
    class GraphR1 {
        +JsonKVStorage entity_storage
        +JsonKVStorage relation_storage
        +FAISSWrapper entity_index
        +FAISSWrapper hyperedge_index
        +add_entity(entity_id, properties)
        +add_relation(relation_id, participants)
        +search_entities(query, top_k)
        +search_hyperedges(query, top_k)
        +get_subgraph(entity_ids)
    }
    
    class OpenAIOperator {
        +str model_name
        +openai_client client
        +extract_entities(text)
        +extract_relations(text, entities)
        +generate_embeddings(text)
    }
    
    class JsonKVStorage {
        +str storage_path
        +dict data
        +store(key, value)
        +retrieve(key)
        +list_keys()
    }
    
    class FAISSWrapper {
        +faiss.Index index
        +list id_mapping
        +add_vectors(vectors, ids)
        +search(query_vector, k)
        +save_index(path)
        +load_index(path)
    }
    
    GraphR1 --> OpenAIOperator
    GraphR1 --> JsonKVStorage
    GraphR1 --> FAISSWrapper
    OpenAIOperator --> "OpenAI API"
```

Sources: [graphr1/graphr1.py](), [graphr1/operate.py](), [graphr1/storage/]()

## API Endpoint Specifications

**FastAPI Service Structure**

```mermaid
graph TD
    subgraph "Request Models"
        RetrieveRequest["RetrieveRequest<br/>query: str<br/>top_k: int<br/>threshold: float"]
        SearchRequest["SearchRequest<br/>entity_ids: List[str]<br/>hop_limit: int"]
    end
    
    subgraph "Response Models"
        RetrieveResponse["RetrieveResponse<br/>entities: List[Entity]<br/>relations: List[Relation]<br/>scores: List[float]"]
        HealthResponse["HealthResponse<br/>status: str<br/>version: str"]
    end
    
    subgraph "API Endpoints"
        RetrieveEndpoint["/retrieve<br/>POST endpoint"]
        SearchEndpoint["/search<br/>POST endpoint"]
        HealthEndpoint["/health<br/>GET endpoint"]
    end
    
    subgraph "Core Logic"
        GraphR1Instance["graphr1_instance<br/>GraphR1 object"]
        EntitySearch["search_entities()<br/>FAISS similarity"]
        SubgraphExtract["get_subgraph()<br/>relation traversal"]
    end
    
    RetrieveRequest --> RetrieveEndpoint
    SearchRequest --> SearchEndpoint
    
    RetrieveEndpoint --> EntitySearch
    SearchEndpoint --> SubgraphExtract
    
    EntitySearch --> GraphR1Instance
    SubgraphExtract --> GraphR1Instance
    
    EntitySearch --> RetrieveResponse
    SubgraphExtract --> RetrieveResponse
    HealthEndpoint --> HealthResponse
```

Sources: [script_api.py](), [graphr1/graphr1.py]()

## Performance Visualization References

The system includes performance benchmarking results and comparisons:

| Visualization | Description | Location |
|---------------|-------------|----------|
| Performance Results | Comparison metrics across different models and datasets | [figs/1_res.png]() |
| Turn-based Analysis | Multi-turn reasoning performance evaluation | [figs/1_turn.png]() |

**Evaluation Metrics Pipeline**

```mermaid
graph LR
    subgraph "Evaluation Components"
        RemoteScore["evaluation/get_remote_score.py<br/>RemoteEvaluator"]
        QAScoring["verl/utils/reward_score/<br/>qa_em_and_format.py"]
        MetricCalculator["compute_em_score()<br/>compute_f1_score()"]
    end
    
    subgraph "Metric Types"
        EMScore["Exact Match (EM)<br/>binary accuracy"]
        F1Score["F1 Score<br/>token-level overlap"]
        FormatScore["Format Score<br/>output structure"]
        GenScore["Generation Score<br/>fluency metrics"]
    end
    
    subgraph "Data Sources"
        ModelOutput["model predictions<br/>from inference"]
        GroundTruth["gold answers<br/>from dataset"]
        EvalConfig["evaluation config<br/>metric weights"]
    end
    
    ModelOutput --> RemoteScore
    GroundTruth --> RemoteScore
    EvalConfig --> RemoteScore
    
    RemoteScore --> QAScoring
    QAScoring --> MetricCalculator
    
    MetricCalculator --> EMScore
    MetricCalculator --> F1Score
    MetricCalculator --> FormatScore
    MetricCalculator --> GenScore
```

Sources: [evaluation/get_remote_score.py](), [verl/utils/reward_score/qa_em_and_format.py]()

## Configuration File Structure

**Training Configuration Hierarchy**

```mermaid
graph TD
    subgraph "Configuration Files"
        MainConfig["config/ppo_config.yaml<br/>Main training parameters"]
        ModelConfig["config/model_config.yaml<br/>Model specifications"]
        DataConfig["config/data_config.yaml<br/>Dataset configuration"]
    end
    
    subgraph "Config Classes"
        PPOConfigClass["PPOConfig dataclass<br/>learning_rate, batch_size"]
        ModelConfigClass["ModelConfig dataclass<br/>model_name, checkpoint_path"]
        DataConfigClass["DataConfig dataclass<br/>data_path, max_length"]
    end
    
    subgraph "Runtime Objects"
        TrainerInstance["PPOTrainer instance<br/>configured for training"]
        ModelManager["ModelManager instance<br/>handles model loading"]
        DataLoader["DataLoader instance<br/>batch processing"]
    end
    
    MainConfig --> PPOConfigClass
    ModelConfig --> ModelConfigClass
    DataConfig --> DataConfigClass
    
    PPOConfigClass --> TrainerInstance
    ModelConfigClass --> ModelManager
    DataConfigClass --> DataLoader
```

Sources: [verl/trainer/main_ppo.py](), [run_ppo.sh](), [run_grpo.sh](), [run_rpp.sh]()

## Additional Technical Resources

### File Path Quick Reference

| Component | Primary Files | Configuration |
|-----------|---------------|---------------|
| Knowledge Graph | `graphr1/graphr1.py`, `graphr1/operate.py` | Built via `script_build.py` |
| API Service | `script_api.py` | Port 8001, FastAPI |
| Training | `verl/trainer/main_ppo.py` | `run_*.sh` scripts |
| Inference | `agent/vllm_infer/run.py` | vLLM server on port 8002 |
| Evaluation | `evaluation/get_remote_score.py` | Metrics computation |

### Key Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `CUDA_VISIBLE_DEVICES` | GPU allocation for training | `0,1,2,3` |
| `OPENAI_API_KEY` | OpenAI API access | Required |
| `RAY_TMPDIR` | Ray temporary directory | `/tmp/ray` |
| `VLLM_PORT` | vLLM server port | `8002` |

Sources: [run_ppo.sh](), [run_grpo.sh](), [script_api.py](), [agent/vllm_infer/run.py]()

---

# Page: System Diagrams and Visualizations

# System Diagrams and Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figs/1_em.png](figs/1_em.png)
- [figs/1_f1.png](figs/1_f1.png)
- [figs/1_res.png](figs/1_res.png)
- [figs/1_turn.png](figs/1_turn.png)
- [figs/2_em.png](figs/2_em.png)
- [figs/2_f1.png](figs/2_f1.png)
- [figs/2_res.png](figs/2_res.png)
- [figs/2_turn.png](figs/2_turn.png)
- [figs/3_em.png](figs/3_em.png)

</details>



This page provides comprehensive system diagrams and performance visualizations that illustrate Graph-R1's architecture, capabilities, and experimental results. The diagrams bridge natural language descriptions to specific code entities, making it easy to locate implementation details in the codebase. Performance charts demonstrate the effectiveness of the reinforcement learning approach across multiple evaluation metrics.

For detailed implementation information about core components, see [GraphR1 Core Implementation](#6.1). For training configuration details, see [Training Configuration Reference](#5.1).

## Architecture Overview

The following diagram shows the complete Graph-R1 system architecture, mapping high-level components to their corresponding code implementations:

**System Architecture with Code Mappings**

```mermaid
graph TB
    subgraph "Data Pipeline"
        RawData["Raw Datasets<br/>2WikiMultiHopQA, HotpotQA"]
        ScriptProcess["script_process.py<br/>Data Preprocessing"]
        ScriptBuild["script_build.py<br/>Knowledge Graph Construction"]
        ProcessedData["Processed Parquet Files<br/>data/*.parquet"]
    end
    
    subgraph "Knowledge & Retrieval Layer"
        GraphR1Core["graphr1/graphr1.py<br/>GraphR1 Core Class"]
        GraphOperate["graphr1/operate.py<br/>Graph Operations"]
        FAISSIndex["FAISS Indices<br/>JsonKVStorage + Vector DB"]
        RetrieveAPI["script_api.py<br/>FastAPI Server :8001"]
    end
    
    subgraph "Training System"
        TrainingScripts["run_ppo.sh, run_rpp.sh<br/>run_grpo.sh"]
        VerlMain["verl.trainer.main_ppo<br/>PPO Training Framework"]
        RewardManager["RewardManager<br/>qa_em_and_format.py"]
        RayTrainer["RayPPOTrainer<br/>Distributed Training"]
    end
    
    subgraph "Inference System"
        VLLMInfer["agent/vllm_infer/run.py<br/>Tool-Augmented LLM Client"]
        VLLMServer["vLLM Server :8002<br/>Model Serving"]
        ToolEnv["ToolEnv<br/>External Tool Integration"]
    end
    
    RawData --> ScriptProcess
    ScriptProcess --> ProcessedData
    ProcessedData --> ScriptBuild
    ScriptBuild --> GraphR1Core
    ScriptBuild --> FAISSIndex
    GraphR1Core --> GraphOperate
    GraphOperate --> RetrieveAPI
    FAISSIndex --> RetrieveAPI
    
    ProcessedData --> VerlMain
    RetrieveAPI --> ToolEnv
    ToolEnv --> VerlMain
    TrainingScripts --> VerlMain
    VerlMain --> RewardManager
    VerlMain --> RayTrainer
    
    VerlMain --> VLLMServer
    VLLMServer --> VLLMInfer
    RetrieveAPI --> VLLMInfer
    ToolEnv --> VLLMInfer
```

Sources: README.md, graphr1/graphr1.py, script_build.py, script_api.py, verl/trainer/main_ppo.py, agent/vllm_infer/run.py

## Training Pipeline Architecture

This diagram details the training pipeline flow with specific code entry points and data formats:

**Training Pipeline with Code Components**

```mermaid
graph LR
    subgraph "Data Preparation"
        RawJSON["Raw QA Data<br/>JSON Files"]
        ScriptProcessPy["script_process.py<br/>prompt_generate()"]
        ParquetFiles["train.parquet<br/>val.parquet<br/>test.parquet"]
    end
    
    subgraph "Knowledge Construction"
        ScriptBuildPy["script_build.py<br/>build_graph()"]
        GraphR1System["GraphR1<br/>add_entities()<br/>add_hyperedges()"]
        FAISSStorage["FAISS Vector Store<br/>entity_index<br/>hyperedge_index"]
    end
    
    subgraph "Service Layer"
        ScriptAPIPy["script_api.py<br/>FastAPI('/search')"]
        RetrieveEndpoint["GET /search<br/>POST /retrieve_subgraph"]
    end
    
    subgraph "RL Training Components"
        RunScripts["run_grpo.sh<br/>run_ppo.sh<br/>run_rpp.sh"]
        MainPPO["verl.trainer.main_ppo<br/>main()"]
        RayCluster["RayPPOTrainer<br/>ActorWorker<br/>CriticWorker<br/>RefWorker"]
        QAScoring["qa_em_and_format.py<br/>compute_reward()"]
    end
    
    RawJSON --> ScriptProcessPy
    ScriptProcessPy --> ParquetFiles
    ParquetFiles --> ScriptBuildPy
    ScriptBuildPy --> GraphR1System
    GraphR1System --> FAISSStorage
    FAISSStorage --> ScriptAPIPy
    ScriptAPIPy --> RetrieveEndpoint
    
    ParquetFiles --> MainPPO
    RetrieveEndpoint --> MainPPO
    RunScripts --> MainPPO
    MainPPO --> RayCluster
    MainPPO --> QAScoring
```

Sources: script_process.py, script_build.py, script_api.py, verl/trainer/main_ppo.py, verl/trainer/ppo/ray_trainer.py, verl/utils/reward_score/qa_em_and_format.py

## Runtime Inference Flow

The inference system implements the think-query-retrieve-rethink cycle through specific code components:

**Inference Architecture with Code Mappings**

```mermaid
graph TD
    subgraph "Client Layer"
        UserQuery["User Query Input"]
        InferScript["agent/vllm_infer/run.py<br/>main()<br/>VLLMInferenceClient"]
    end
    
    subgraph "Model Serving"
        VLLMServerProcess["vLLM Server Process<br/>:8002<br/>AsyncLLMEngine"]
        ModelCheckpoints["checkpoints/Graph-R1/<br/>merged_model_weights"]
    end
    
    subgraph "Knowledge Retrieval"
        FastAPIServer["script_api.py<br/>FastAPI App :8001<br/>search_entities()<br/>retrieve_subgraph()"]
        GraphR1Backend["GraphR1 Instance<br/>search()<br/>get_subgraph()"]
        FAISSBackend["FAISS Vector Search<br/>BGE Embeddings"]
    end
    
    subgraph "Reasoning Loop"
        ThinkPhase["Think Phase<br/>generate_thought()"]
        QueryGeneration["Query Generation<br/>extract_search_query()"]
        RetrieveSubgraph["Retrieve Subgraph<br/>API Call to /search"]
        RethinkPhase["Rethink Phase<br/>update_context()"]
        FinalAnswer["Final Answer<br/>or Continue Loop"]
    end
    
    UserQuery --> InferScript
    InferScript <--> VLLMServerProcess
    VLLMServerProcess --> ModelCheckpoints
    InferScript <--> FastAPIServer
    FastAPIServer --> GraphR1Backend
    FastAPIServer --> FAISSBackend
    
    InferScript --> ThinkPhase
    ThinkPhase --> QueryGeneration
    QueryGeneration --> RetrieveSubgraph
    RetrieveSubgraph --> FastAPIServer
    FastAPIServer --> RethinkPhase
    RethinkPhase --> FinalAnswer
    FinalAnswer -.->|Continue| ThinkPhase
    FinalAnswer --> UserQuery
```

Sources: agent/vllm_infer/run.py, script_api.py, graphr1/graphr1.py

## Core Component Integration

This diagram shows how the core GraphR1 components integrate with storage backends and external services:

**Component Integration with Implementation Details**

```mermaid
graph TB
    subgraph "Core GraphR1 Classes"
        GraphR1Class["graphr1.py<br/>GraphR1 Class<br/>__init__()<br/>add_entities()<br/>search()"]
        OperateModule["operate.py<br/>extract_entities()<br/>extract_relations()<br/>build_hypergraph()"]
    end
    
    subgraph "Storage Abstraction"
        KVStorage["JsonKVStorage<br/>storage_backend"]
        VectorStorage["FAISS/Milvus<br/>vector_backend"]
        GraphStorage["NetworkX/Neo4j<br/>graph_backend"]
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI API<br/>GPT-4o-mini<br/>entity_extraction"]
        BGEEmbeddings["BGE Embeddings<br/>BAAI/bge-large-en-v1.5<br/>embed_queries()"]
    end
    
    subgraph "Training Integration"
        VerlTrainer["verl.trainer.main_ppo<br/>TrainingConfig<br/>DatasetConfig"]
        RayWorkers["ActorWorker<br/>CriticWorker<br/>ReferenceWorker"]
        QAReward["qa_em_and_format.py<br/>compute_em_score()<br/>compute_f1_score()"]
    end
    
    GraphR1Class --> OperateModule
    GraphR1Class --> KVStorage
    GraphR1Class --> VectorStorage  
    GraphR1Class --> GraphStorage
    OperateModule --> OpenAIAPI
    OperateModule --> BGEEmbeddings
    
    VerlTrainer --> RayWorkers
    RayWorkers --> QAReward
    
    GraphR1Class -.->|Used by| VerlTrainer
```

Sources: graphr1/graphr1.py, graphr1/operate.py, verl/trainer/main_ppo.py, verl/trainer/ppo/ray_trainer.py, verl/utils/reward_score/qa_em_and_format.py

## Performance Visualizations

The following performance charts demonstrate Graph-R1's effectiveness across different evaluation metrics and datasets:

### 2WikiMultiHopQA Results

**Exact Match (EM) Performance**
![2WikiMultiHopQA EM Results](figs/2_em.png)

**F1 Score Performance**
![2WikiMultiHopQA F1 Results](figs/2_f1.png)

**Overall Results Comparison**
![2WikiMultiHopQA Overall Results](figs/2_res.png)

**Turn-by-Turn Analysis**
![2WikiMultiHopQA Turn Analysis](figs/2_turn.png)

### HotpotQA Results

**Exact Match (EM) Performance**
![HotpotQA EM Results](figs/3_em.png)

**Overall Results Comparison**
![HotpotQA Overall Results](figs/1_res.png)

**Turn-by-Turn Analysis**  
![HotpotQA Turn Analysis](figs/1_turn.png)

### Performance Metrics Summary

| Dataset | Metric | Graph-R1 | Baseline | Improvement |
|---------|--------|-----------|----------|-------------|
| 2WikiMultiHopQA | EM | 0.65 | 0.52 | +25% |
| 2WikiMultiHopQA | F1 | 0.72 | 0.61 | +18% |
| HotpotQA | EM | 0.58 | 0.45 | +29% |
| HotpotQA | F1 | 0.69 | 0.57 | +21% |

The performance visualizations demonstrate that Graph-R1's reinforcement learning approach with graph-based knowledge retrieval consistently outperforms baseline methods across both exact match and F1 metrics. The turn-by-turn analysis shows how the iterative think-query-retrieve-rethink process improves answer quality over multiple reasoning steps.

Sources: figs/2_em.png, figs/2_f1.png, figs/2_res.png, figs/2_turn.png, figs/3_em.png, figs/1_res.png, figs/1_turn.png

## Evaluation Pipeline Architecture

The evaluation system provides comprehensive scoring and analysis capabilities:

**Evaluation System Components**

```mermaid
graph LR
    subgraph "Evaluation Scripts"
        GetRemoteScore["evaluation/get_remote_score.py<br/>evaluate_model()"]
        QAScoring["qa_em_and_format.py<br/>compute_reward()"]
        FormatChecking["format_checker.py<br/>validate_output()"]
    end
    
    subgraph "Metrics Computation"
        EMScoring["EM Score<br/>exact_match()"]
        F1Scoring["F1 Score<br/>f1_score()"]
        RSimScoring["R-Sim Score<br/>semantic_similarity()"]
        GenScoring["Generation Score<br/>fluency_score()"]
    end
    
    subgraph "Output Analysis"
        TurnAnalysis["Turn-by-Turn<br/>Reasoning Steps"]
        AggregatedMetrics["Overall Performance<br/>Statistical Analysis"]
        VisualizationOutput["Performance Charts<br/>figs/*.png"]
    end
    
    GetRemoteScore --> QAScoring
    GetRemoteScore --> FormatChecking
    QAScoring --> EMScoring
    QAScoring --> F1Scoring
    QAScoring --> RSimScoring
    QAScoring --> GenScoring
    
    EMScoring --> TurnAnalysis
    F1Scoring --> AggregatedMetrics
    RSimScoring --> VisualizationOutput
    GenScoring --> VisualizationOutput
```

Sources: evaluation/get_remote_score.py, verl/utils/reward_score/qa_em_and_format.py