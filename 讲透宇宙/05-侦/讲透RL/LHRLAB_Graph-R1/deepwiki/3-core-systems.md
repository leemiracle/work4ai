<!-- source: DeepWiki mcp.deepwiki.com · repo LHRLAB/Graph-R1 · page 3 Core Systems · fetched 2026-11-13 -->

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

