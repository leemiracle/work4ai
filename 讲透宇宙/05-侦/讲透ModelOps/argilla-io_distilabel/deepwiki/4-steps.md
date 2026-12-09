<!-- source: DeepWiki mcp.deepwiki.com · repo argilla-io/distilabel · page 4 Steps · fetched 2026-11-28 -->

# Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)

</details>



Steps are the fundamental processing units in distilabel that define individual data transformation operations within a pipeline. This document covers the step abstraction, step types, and the step ecosystem including data loading, column operations, and task-based processing.

For information about LLM-powered tasks specifically, see [Tasks](#5). For pipeline orchestration and step execution, see [Pipelines](#3).

## Step Architecture

The step system is built around three core abstractions that inherit from a common base class `_Step`. Each step type serves different purposes in data processing pipelines.

### Step Type Hierarchy

```mermaid
graph TB
    BaseStep["_Step<br/>(Abstract Base)"] --> Step["Step<br/>(Batch Processing)"]
    BaseStep --> GeneratorStep["GeneratorStep<br/>(Data Generation)"]
    BaseStep --> GlobalStep["GlobalStep<br/>(Global Processing)"]
    
    Step --> ConcreteSteps["Concrete Steps<br/>• GroupColumns<br/>• KeepColumns<br/>• ConversationTemplate"]
    GeneratorStep --> Generators["Generator Steps<br/>• LoadDataFromHub<br/>• LoadDataFromDicts<br/>• DataSampler"]
    GlobalStep --> Globals["Global Steps<br/>• PushToHub<br/>• ArgillaBase"]
    
    BaseStep --> StepResources["StepResources<br/>• replicas<br/>• cpus/gpus<br/>• memory"]
    BaseStep --> StepInput["StepInput<br/>Annotated[List[Dict[str, Any]]]"]
```

Sources: [src/distilabel/steps/base.py:139-831](), [src/distilabel/steps/__init__.py:17-23]()

### Core Step Components

Each step contains several key components that define its behavior and resource requirements:

| Component | Purpose | Default |
|-----------|---------|---------|
| `inputs` | Required input column names | `[]` |
| `outputs` | Generated output column names | `[]` |
| `input_mappings` | Rename input columns | `{}` |
| `output_mappings` | Rename output columns | `{}` |
| `resources` | CPU/GPU/memory allocation | `StepResources()` |
| `input_batch_size` | Rows per processing batch | `50` |

Sources: [src/distilabel/steps/base.py:201-206](), [src/distilabel/steps/base.py:108-137]()

## Step Types

### Step (Batch Processing)

The base `Step` class processes data in batches and is the most common step type. It receives input batches and yields output batches through its `process` method.

```mermaid
graph LR
    InputBatch["Input Batch<br/>[Dict[str, Any]]"] --> ProcessMethod["process(*inputs: StepInput)"]
    ProcessMethod --> OutputBatch["Output Batch<br/>[Dict[str, Any]]"]
    
    ProcessMethod --> InputMappings["input_mappings<br/>Column Renaming"]
    ProcessMethod --> OutputMappings["output_mappings<br/>Column Renaming"]
```

The `process` method signature requires a parameter annotated with `StepInput`:

- Single input: `process(self, inputs: StepInput) -> StepOutput`
- Multiple inputs: `process(self, *inputs: StepInput) -> StepOutput`

Sources: [src/distilabel/steps/base.py:616-646](), [src/distilabel/steps/base.py:634-645]()

### GeneratorStep (Data Generation)

`GeneratorStep` creates data without requiring input from previous steps. It generates batches with a specified `batch_size` and indicates when generation is complete.

```mermaid
graph LR
    Offset["offset: int"] --> GeneratorProcess["process(offset=0)"]
    GeneratorProcess --> OutputTuple["(output_rows, last_batch)<br/>GeneratorStepOutput"]
    
    BatchSize["batch_size<br/>RuntimeParameter"] --> GeneratorProcess
```

Generator steps yield tuples of `(output_rows, last_batch)` where `last_batch` is a boolean indicating if this is the final batch.

Sources: [src/distilabel/steps/base.py:754-785](), [src/distilabel/steps/base.py:773-784]()

### GlobalStep (Global Processing)

`GlobalStep` receives all data from previous steps at once rather than processing in batches. This is useful for operations that need to see the entire dataset, such as training models or global aggregations.

```mermaid
graph LR
    AllData["All Previous Data<br/>Combined"] --> GlobalProcess["process(*inputs: StepInput)"]
    GlobalProcess --> GlobalOutput["Global Result<br/>StepOutput"]
    
    NoInputs["inputs = []<br/>Dynamic"] --> GlobalProcess
    NoOutputs["outputs = []<br/>Dynamic"] --> GlobalProcess
```

Sources: [src/distilabel/steps/base.py:817-831](), [src/distilabel/steps/base.py:824-830]()

## Step Processing Flow

### Processing Lifecycle

```mermaid
graph TD
    StepCreation["Step Creation<br/>• __init__<br/>• model_post_init"] --> StepLoad["load()<br/>• Initialize resources<br/>• Setup connections"]
    
    StepLoad --> BatchReceived["Batch Received<br/>• Input validation<br/>• Apply input_mappings"]
    
    BatchReceived --> ProcessExecution["process() Execution<br/>• Core step logic<br/>• Generate outputs"]
    
    ProcessExecution --> OutputProcessing["Output Processing<br/>• Apply output_mappings<br/>• Restore overridden values"]
    
    OutputProcessing --> NextStep["Send to Next Steps<br/>• Routing logic<br/>• Queue management"]
    
    NextStep --> StepUnload["unload()<br/>• Cleanup resources<br/>• Close connections"]
```

Sources: [src/distilabel/steps/base.py:356-366](), [src/distilabel/steps/base.py:647-684]()

### Input/Output Mapping System

Steps support column renaming through input and output mappings, allowing flexible data transformations:

```mermaid
graph LR
    OriginalInput["{'prompt': 'Hello'}<br/>Original Column"] --> InputMapping["input_mappings<br/>{'instruction': 'prompt'}"]
    
    InputMapping --> ProcessStep["process(inputs)<br/>Uses 'instruction'"]
    
    ProcessStep --> OutputMapping["output_mappings<br/>{'response': 'generation'}"]
    
    OutputMapping --> FinalOutput["{'prompt': 'Hello',<br/>'generation': 'Hi there'}<br/>Mapped Output"]
```

Sources: [src/distilabel/steps/base.py:686-720](), [src/distilabel/steps/base.py:722-751]()

## Step Categories

### Column Operations

Column manipulation steps handle data restructuring and combining operations:

| Step | Purpose | Input Columns | Output Columns |
|------|---------|---------------|----------------|
| `GroupColumns` | Combine columns from multiple inputs | Dynamic | `grouped_{column}` |
| `KeepColumns` | Filter to specific columns | Dynamic | Specified columns |
| `MergeColumns` | Merge multiple columns into one | Dynamic | Merged column |
| `ExpandColumns` | Split columns into multiple | Dynamic | Expanded columns |

Sources: [src/distilabel/steps/__init__.py:27-31](), [src/distilabel/steps/columns/group.py:26-127]()

### Data Loading Steps

Generator steps that load data from various sources:

```mermaid
graph TB
    DataSources["Data Sources"] --> LoadFromHub["LoadDataFromHub<br/>• HuggingFace datasets<br/>• Public/private repos"]
    DataSources --> LoadFromDisk["LoadDataFromDisk<br/>• Local files<br/>• Parquet/JSONL"]
    DataSources --> LoadFromDicts["LoadDataFromDicts<br/>• In-memory data<br/>• Python dictionaries"]
    DataSources --> LoadFromFS["LoadDataFromFileSystem<br/>• File system paths<br/>• Cloud storage"]
    
    LoadFromHub --> Pipeline["Pipeline Processing"]
    LoadFromDisk --> Pipeline
    LoadFromDicts --> Pipeline
    LoadFromFS --> Pipeline
```

Sources: [src/distilabel/steps/__init__.py:47-54](), [src/distilabel/steps/generators/huggingface.py]()

### Formatting and Filtering Steps

Steps for data preparation and quality control:

| Category | Steps | Purpose |
|----------|-------|---------|
| Formatting | `ConversationTemplate`, `FormatChatGenerationSFT` | Format data for training |
| Filtering | `DeitaFiltering`, `EmbeddingDedup` | Remove duplicates and low-quality data |
| Embedding | `EmbeddingGeneration`, `FaissNearestNeighbour` | Generate and search embeddings |

Sources: [src/distilabel/steps/__init__.py:38-46](), [src/distilabel/steps/__init__.py:34-37]()

## Step Connection and Routing

### Connection Syntax

Steps are connected using the `>>` operator, which creates edges in the pipeline DAG:

```python
step1 >> step2                    # Single connection
step1 >> [step2, step3]          # Multiple connections  
[step1, step2] >> step3          # Multiple inputs
```

```mermaid
graph LR
    Step1["step1"] --> Step2["step2"]
    Step1 --> Step3["step3"]
    Step4["step4"] --> Step3
    
    Step1 --> RoutingFunction["RoutingBatchFunction<br/>• Custom routing logic<br/>• Dynamic step selection"]
    RoutingFunction --> Step2
    RoutingFunction --> Step3
```

Sources: [src/distilabel/steps/base.py:289-332](), [src/distilabel/steps/base.py:334-354]()

### Routing and Batch Functions

Steps can use custom routing functions to control how batches are distributed to downstream steps:

```mermaid
graph TD
    BatchGeneration["Batch Generated<br/>from Step"] --> RoutingCheck{"RoutingBatchFunction<br/>Defined?"}
    
    RoutingCheck -->|Yes| CustomRouting["routing_batch_function(<br/>downstream_steps)<br/>Returns: List[str]"]
    RoutingCheck -->|No| DefaultRouting["Route to All<br/>Connected Steps"]
    
    CustomRouting --> SelectedSteps["Send to Selected<br/>Downstream Steps"]
    DefaultRouting --> AllSteps["Send to All<br/>Connected Steps"]
```

Sources: [src/distilabel/steps/base.py:262-276](), [src/distilabel/pipeline/routing_batch_function.py]()

## Step Implementation Details

### Step Registration and Naming

Steps are automatically registered with the pipeline and receive default names based on their class names:

```mermaid
graph LR
    StepClass["GroupColumns"] --> NameInference["_infer_step_name()<br/>PATTERN_PASCAL_NAME"]
    NameInference --> DefaultName["group_columns_0"]
    
    PipelineCheck["Pipeline Context"] --> NameCollision["Check for Name<br/>Collisions"]
    NameCollision --> IncrementedName["group_columns_1<br/>group_columns_2<br/>..."]
```

Sources: [src/distilabel/steps/base.py:74-105](), [src/distilabel/steps/base.py:228-236]()

### Resource Management and Artifacts

Steps can specify resource requirements and save artifacts during processing:

```mermaid
graph TB
    StepResources["StepResources<br/>• replicas: 1<br/>• cpus: None<br/>• gpus: None<br/>• memory: None"] --> ResourceAllocation["Resource Allocation<br/>• Pipeline scheduling<br/>• Distributed execution"]
    
    ArtifactSaving["save_artifact()<br/>• write_function<br/>• metadata"] --> ArtifactDirectory["_pipeline_artifacts_path/<br/>step_name/artifact_name/"]
    
    ArtifactDirectory --> MetadataFile["metadata.json<br/>• Artifact metadata<br/>• Generation info"]
```

Sources: [src/distilabel/steps/base.py:108-137](), [src/distilabel/steps/base.py:559-594]()

### Serialization and Caching

Steps support serialization for pipeline persistence and caching:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Serialization | `dump()` / `from_dict()` | Pipeline persistence |
| Signature | SHA1 hash of step config | Cache invalidation |
| Runtime Parameters | `RuntimeParametersMixin` | Dynamic configuration |

Sources: [src/distilabel/steps/base.py:610-613](), [tests/unit/steps/test_base.py:406-465]()

---

