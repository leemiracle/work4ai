<!-- source: DeepWiki mcp.deepwiki.com · repo LHRLAB/Graph-R1 · page 4 Data Pipeline · fetched 2026-11-13 -->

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

