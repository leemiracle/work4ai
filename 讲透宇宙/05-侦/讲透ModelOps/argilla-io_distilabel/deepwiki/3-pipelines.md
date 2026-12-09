<!-- source: DeepWiki mcp.deepwiki.com · repo argilla-io/distilabel · page 3 Pipelines · fetched 2026-11-28 -->

# Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/step/generator_step.md](docs/api/step/generator_step.md)
- [docs/assets/images/sections/how_to_guides/basic/pipeline.png](docs/assets/images/sections/how_to_guides/basic/pipeline.png)
- [docs/sections/getting_started/quickstart.md](docs/sections/getting_started/quickstart.md)
- [docs/sections/how_to_guides/advanced/fs_to_pass_data.md](docs/sections/how_to_guides/advanced/fs_to_pass_data.md)
- [docs/sections/how_to_guides/basic/pipeline/index.md](docs/sections/how_to_guides/basic/pipeline/index.md)
- [src/distilabel/pipeline/__init__.py](src/distilabel/pipeline/__init__.py)
- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/pipeline/templates/__init__.py](src/distilabel/pipeline/templates/__init__.py)
- [src/distilabel/pipeline/templates/instruction.py](src/distilabel/pipeline/templates/instruction.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)

</details>



This document covers the pipeline orchestration system in distilabel, which provides the core framework for defining, executing, and managing data processing workflows. Pipelines coordinate the execution of multiple processing steps, handle data flow between them, and manage distributed computation across different execution environments.

For information about individual processing steps, see [Steps](#4). For details about LLM integration within pipelines, see [LLM Integration](#6). For data management and output handling, see [Data Management](#7).

## Core Pipeline Architecture

The pipeline system is built around a hierarchical class structure with `BasePipeline` as the abstract foundation and concrete implementations for different execution environments.

### Pipeline Class Hierarchy

```mermaid
classDiagram
    class BasePipeline {
        +name: str
        +description: str
        +dag: DAG
        +run()
        +dry_run()
        +get_runtime_parameters_info()
    }
    
    class Pipeline {
        +run()
        +ray()
        +QueueClass: Callable
        -_run_step()
        -_teardown()
    }
    
    class RayPipeline {
        +run()
        +QueueClass: Callable
        -_run_step()
        -_create_vllm_placement_group()
    }
    
    class DAG {
        +G: nx.DiGraph
        +add_step()
        +add_edge()
        +validate()
        +get_steps_load_stages()
    }
    
    class _GlobalPipelineManager {
        +set_pipeline()
        +get_pipeline()
        -_context_global_pipeline
    }

    BasePipeline <|-- Pipeline
    BasePipeline <|-- RayPipeline
    BasePipeline *-- DAG
    BasePipeline -- _GlobalPipelineManager
```

**Sources:** [src/distilabel/pipeline/base.py:137-167](), [src/distilabel/pipeline/local.py:111-112](), [src/distilabel/pipeline/ray.py:39-40](), [src/distilabel/pipeline/_dag.py:57-66](), [src/distilabel/pipeline/base.py:101-128]()

### Context Manager and Global State

Pipelines use a context manager pattern that automatically manages global pipeline state through `_GlobalPipelineManager`. This enables steps to access the current pipeline during construction:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant GlobalManager
    participant Step
    
    User->>Pipeline: with Pipeline() as pipeline:
    Pipeline->>GlobalManager: set_pipeline(self)
    User->>Step: create step instances
    Step->>GlobalManager: get_pipeline()
    GlobalManager-->>Step: current pipeline
    User->>Pipeline: setup step connections
    Pipeline->>GlobalManager: set_pipeline(None)
```

**Sources:** [src/distilabel/pipeline/base.py:237-245](), [src/distilabel/pipeline/base.py:101-128]()

## Pipeline Types and Implementations

### Local Pipeline (`Pipeline`)

The default implementation uses Python's `multiprocessing` module for local execution across multiple CPU cores:

- **Process Management**: Custom `_NoDaemonPool` to allow child processes to spawn their own subprocesses
- **Queue System**: Uses `mp.Manager().Queue()` for inter-process communication
- **Step Execution**: Each step runs in a separate process via `_StepWrapper`

**Sources:** [src/distilabel/pipeline/local.py:111-266](), [src/distilabel/pipeline/local.py:77-109]()

### Ray Pipeline (`RayPipeline`)

Distributed implementation using Ray for cluster-based execution:

- **Actor Model**: Each step runs as a Ray actor with configurable resources
- **GPU Placement**: Special handling for vLLM models with placement groups
- **Scalability**: Supports multi-node execution and resource scheduling

**Sources:** [src/distilabel/pipeline/ray.py:39-184](), [src/distilabel/pipeline/ray.py:336-406]()

## Pipeline Execution Model

### Execution Lifecycle

```mermaid
flowchart TD
    A["Pipeline.run()"] --> B["Set Runtime Parameters"]
    B --> C["Validate DAG"]
    C --> D["Load Batch Manager"]
    D --> E["Setup Storage"]
    E --> F["Initialize Step Loading"]
    F --> G["Create Input Queues"]
    G --> H["Run Execution Stages"]
    H --> I["Process Output Queue"]
    I --> J["Create Distiset"]
    
    H --> H1["Stage 1: Load Steps"]
    H --> H2["Stage 2: Process Batches"]
    H --> H3["Stage N: Global Steps"]
    
    H1 --> K["Monitor Load Status"]
    H2 --> L["Handle Batch Flow"]
    H3 --> M["Aggregate Results"]
```

**Sources:** [src/distilabel/pipeline/base.py:284-409](), [src/distilabel/pipeline/base.py:527-533]()

### Load Stages and Step Orchestration

The pipeline manages step execution through load stages, which determine when steps are loaded and executed:

- **Automatic Staging**: Global steps create natural stage boundaries
- **Load Groups**: User-defined groups of steps that load together
- **Sequential Execution**: Optional mode where each step runs in isolation

**Sources:** [src/distilabel/pipeline/_dag.py:294-368](), [src/distilabel/pipeline/base.py:510-525]()

## Data Flow and Batch Management

### Batch Processing Architecture

```mermaid
flowchart LR
    subgraph "Batch Manager"
        BM["_BatchManager"]
        BMS1["_BatchManagerStep"]
        BMS2["_BatchManagerStep"]
        BMS3["_BatchManagerStep"]
    end
    
    subgraph "Step Execution"
        SW1["_StepWrapper"]
        SW2["_StepWrapper"]
        SW3["_StepWrapper"]
    end
    
    subgraph "Data Storage"
        WB["_WriteBuffer"]
        FS["FileSystem"]
    end
    
    BM --> BMS1
    BM --> BMS2
    BM --> BMS3
    
    BMS1 --> SW1
    BMS2 --> SW2
    BMS3 --> SW3
    
    SW1 --> WB
    SW2 --> WB
    SW3 --> WB
    
    WB --> FS
    
    SW1 -.->|"GlobalStep"| FS
    SW2 -.->|"GlobalStep"| FS
    SW3 -.->|"GlobalStep"| FS
```

**Sources:** [src/distilabel/pipeline/batch_manager.py:40-100](), [src/distilabel/pipeline/step_wrapper.py:28-68](), [src/distilabel/pipeline/write_buffer.py]()

### Queue-Based Communication

The pipeline uses different queue types for coordination:

- **Input Queues**: Per-step queues managed by `QueueClass` property
- **Output Queue**: Single queue collecting results from all steps  
- **Load Queue**: Status updates for step loading/unloading

**Sources:** [src/distilabel/pipeline/local.py:268-276](), [src/distilabel/pipeline/ray.py:238-242]()

## Configuration and Runtime Parameters

### Pipeline Configuration

```mermaid
graph TB
    subgraph "Pipeline Parameters"
        P1["parameters: Dict[str, Dict[str, Any]]"]
        P2["load_groups: LoadGroups"]
        P3["use_cache: bool"]
        P4["storage_parameters: Dict[str, Any]"]
        P5["use_fs_to_pass_data: bool"]
    end
    
    subgraph "Step Runtime Parameters"
        S1["Step.set_runtime_parameters()"]
        S2["Step.get_runtime_parameters_info()"]
    end
    
    subgraph "Storage Configuration"
        ST1["fsspec filesystem"]
        ST2["Batch data paths"]
        ST3["Cache directories"]
    end
    
    P1 --> S1
    P2 --> LoadStages["Load Stage Calculation"]
    P3 --> CacheSystem["Cache System"]
    P4 --> ST1
    P5 --> ST2
    
    S2 --> ParameterValidation["Parameter Validation"]
```

**Sources:** [src/distilabel/pipeline/base.py:284-336](), [src/distilabel/pipeline/base.py:726-742](), [src/distilabel/pipeline/base.py:639-672]()

### Dry Run Mode

Pipelines support dry run execution for testing:

- Sets all generator step batch sizes to a small value
- Processes only one batch through the entire pipeline
- Bypasses caching mechanisms
- Useful for pipeline validation and debugging

**Sources:** [src/distilabel/pipeline/base.py:412-449]()

## Caching and Persistence

### Cache Structure

```mermaid
graph TD
    subgraph "Cache Directory"
        CD["`cache_dir/`"]
        
        subgraph "Pipeline Cache"
            PN["`pipeline_name/`"]
            PS["`signature/`"]
            
            subgraph "Execution Cache"
                EC["`executions/`"]
                ASS["`aggregated_steps_signature/`"]
                
                subgraph "Cache Files"
                    PY["pipeline.yaml"]
                    BM["batch_manager.json"]
                    LF["pipeline.log"]
                    SF["stages.json"]
                    
                    subgraph "Data"
                        DD["`data/`"]
                        BID["`batch_input_data/`"]
                    end
                end
            end
        end
        
        subgraph "Steps Data"
            SD["`steps_data/`"]
        end
    end
    
    CD --> PN
    PN --> PS
    PS --> EC
    EC --> ASS
    ASS --> PY
    ASS --> BM
    ASS --> LF
    ASS --> SF
    ASS --> DD
    ASS --> BID
    
    CD --> SD
```

**Sources:** [src/distilabel/pipeline/base.py:826-844](), [src/distilabel/pipeline/base.py:846-858](), [src/distilabel/pipeline/base.py:860-878]()

### Pipeline Signatures

The caching system uses two types of signatures:

- **Pipeline Signature**: Hash of step names, connections, and routing functions
- **Aggregated Steps Signature**: Hash of individual step signatures for batch manager caching

**Sources:** [src/distilabel/pipeline/base.py:252-282](), [src/distilabel/pipeline/base.py:846-858]()

---

