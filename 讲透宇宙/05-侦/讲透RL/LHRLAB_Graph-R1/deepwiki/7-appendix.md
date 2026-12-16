<!-- source: DeepWiki mcp.deepwiki.com · repo LHRLAB/Graph-R1 · page 7 Appendix · fetched 2026-11-13 -->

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

