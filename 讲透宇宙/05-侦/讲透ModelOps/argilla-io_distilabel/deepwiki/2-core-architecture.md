<!-- source: DeepWiki mcp.deepwiki.com · repo argilla-io/distilabel · page 2 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/scripts/gen_ref_pages.py](docs/scripts/gen_ref_pages.py)
- [docs/sections/community/index.md](docs/sections/community/index.md)
- [docs/sections/how_to_guides/basic/llm/index.md](docs/sections/how_to_guides/basic/llm/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)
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



This document explains the fundamental architectural components of distilabel: **Pipelines**, **Steps**, **Tasks**, and **LLMs**. It describes how these components compose to form the framework and their core responsibilities. For detailed information about specific implementations, see [Pipelines](#3), [Steps](#4), [Tasks](#5), and [LLM Integration](#6).

## Architectural Overview

Distilabel is structured around four primary abstractions that compose to enable scalable synthetic data generation and AI feedback workflows:

```mermaid
graph TB
    subgraph "Core Abstractions"
        Pipeline["Pipeline<br/>(BasePipeline)"]
        Step["Step<br/>(_Step, Step, GeneratorStep, GlobalStep)"]
        Task["Task<br/>(Task, GeneratorTask, GlobalTask)"]
        LLM["LLM<br/>(LLM, AsyncLLM)"]
    end
    
    subgraph "Composition"
        Pipeline -->|"orchestrates"| Step
        Step -->|"specializes to"| Task
        Task -->|"integrates with"| LLM
    end
    
    subgraph "Data Structures"
        DAG["DAG<br/>(networkx.DiGraph)"]
        BatchManager["_BatchManager<br/>(manages batches)"]
        Distiset["Distiset<br/>(output dataset)"]
    end
    
    Pipeline -->|"uses"| DAG
    Pipeline -->|"uses"| BatchManager
    Pipeline -->|"produces"| Distiset
    
    style Pipeline fill:#e1f5ff
    style Step fill:#fff4e1
    style Task fill:#ffe1f5
    style LLM fill:#e8f5e9
```

**Sources:** [src/distilabel/pipeline/base.py:137-246](), [src/distilabel/steps/base.py:139-232](), [src/distilabel/steps/tasks/__init__.py:1-113]()

### Component Responsibilities

| Component | Primary Responsibility | Key Classes | Location |
|-----------|----------------------|-------------|----------|
| **Pipeline** | Orchestration and execution management | `BasePipeline`, `Pipeline`, `RayPipeline` | [src/distilabel/pipeline/base.py]() |
| **Step** | Data processing unit | `_Step`, `Step`, `GeneratorStep`, `GlobalStep` | [src/distilabel/steps/base.py]() |
| **Task** | LLM-integrated processing | `Task`, `GeneratorTask`, `GlobalTask` | [src/distilabel/steps/tasks/base.py]() |
| **LLM** | Model abstraction | `LLM`, `AsyncLLM` | [src/distilabel/models/llms/]() |

**Sources:** [src/distilabel/__init__.py:1-62](), [pyproject.toml:1-129]()

## Component Composition Model

The framework follows a hierarchical composition pattern where each component builds upon the previous layer:

```mermaid
graph LR
    subgraph "Layer 1: Orchestration"
        P["BasePipeline"]
    end
    
    subgraph "Layer 2: Processing Units"
        S["_Step (abstract)"]
        S1["Step"]
        S2["GeneratorStep"]
        S3["GlobalStep"]
    end
    
    subgraph "Layer 3: LLM Integration"
        T["Task"]
        T2["GeneratorTask"]
        T3["GlobalTask"]
    end
    
    subgraph "Layer 4: Model Abstraction"
        L["LLM / AsyncLLM"]
    end
    
    P -->|"contains 1..n"| S
    S -->|"specializes to"| S1
    S -->|"specializes to"| S2
    S -->|"specializes to"| S3
    
    S1 -->|"extends to"| T
    S2 -->|"extends to"| T2
    S3 -->|"extends to"| T3
    
    T -->|"has 0..1"| L
    T2 -->|"has 0..1"| L
    T3 -->|"has 0..1"| L
```

**Sources:** [src/distilabel/steps/base.py:139-416](), [src/distilabel/steps/tasks/base.py:1-113]()

### Initialization and Context Management

Distilabel uses a context manager pattern for pipeline construction. The `_GlobalPipelineManager` singleton tracks the active pipeline context, allowing steps to automatically register themselves:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "Pipeline (Context Manager)"
    participant Manager as "_GlobalPipelineManager"
    participant Step as "_Step"
    participant DAG
    
    User->>Pipeline: with Pipeline() as pipeline:
    Pipeline->>Manager: set_pipeline(self)
    
    User->>Step: step = DummyStep()
    Step->>Manager: get_pipeline()
    Manager-->>Step: pipeline instance
    Step->>Pipeline: _add_step(self)
    Pipeline->>DAG: add_step(step)
    
    User->>Step: step1 >> step2
    Step->>Pipeline: _add_edge(step1, step2)
    Pipeline->>DAG: add_edge(step1, step2)
    
    Pipeline->>Manager: set_pipeline(None)
```

**Sources:** [src/distilabel/pipeline/base.py:101-128](), [src/distilabel/pipeline/base.py:237-246](), [src/distilabel/steps/base.py:212-236]()

## Pipelines: Orchestration Layer

The `BasePipeline` class provides the core orchestration logic, managing step execution, data flow, and result collection. It uses a directed acyclic graph (DAG) to represent step dependencies and validate the pipeline structure.

### Pipeline Structure

```mermaid
graph TB
    subgraph "BasePipeline Components"
        DAG["dag: DAG<br/>(networkx.DiGraph)"]
        BM["_batch_manager: _BatchManager"]
        WB["_write_buffer: _WriteBuffer"]
        FS["_fs: fsspec.AbstractFileSystem"]
        Cache["_cache_location: dict"]
    end
    
    subgraph "Execution Backends"
        Local["Pipeline<br/>(multiprocessing.Pool)"]
        Ray["RayPipeline<br/>(Ray Cluster)"]
    end
    
    BasePipeline["BasePipeline (ABC)"]
    
    BasePipeline -->|"has"| DAG
    BasePipeline -->|"has"| BM
    BasePipeline -->|"has"| WB
    BasePipeline -->|"has"| FS
    BasePipeline -->|"has"| Cache
    
    BasePipeline -->|"implemented by"| Local
    BasePipeline -->|"implemented by"| Ray
```

**Key Attributes:**
- `dag`: Instance of `DAG` class wrapping `networkx.DiGraph` for step dependency management
- `_batch_manager`: Manages batch creation, routing, and sequencing between steps
- `_write_buffer`: Accumulates output from leaf steps to create the final `Distiset`
- `_fs` and `_storage_base_path`: File system abstraction for passing large batches between steps
- `_cache_dir`: Location for pipeline state persistence and resumption

**Sources:** [src/distilabel/pipeline/base.py:137-234](), [src/distilabel/pipeline/local.py:111-266](), [src/distilabel/pipeline/ray.py:39-184]()

### Pipeline Signature and Caching

Each pipeline has a unique signature computed from its structure, enabling deterministic caching:

```python
# Pipeline signature generation
pipeline_dump = self.dump()["pipeline"]
steps_names = list(self.dag)
connections_info = [f"{c['from']}-{'-'.join(c['to'])}" for c in pipeline_dump["connections"]]
routing_batch_functions_info = [...]

signature = hashlib.sha1(",".join(steps_names + connections_info + routing_batch_functions_info).encode()).hexdigest()
```

The signature determines the cache directory structure: `{cache_dir}/{pipeline_signature}/`

**Sources:** [src/distilabel/pipeline/base.py:252-283]()

## Steps: Processing Units

Steps are the fundamental processing units in distilabel. The `_Step` abstract base class defines the interface that all steps must implement.

### Step Type Hierarchy

```mermaid
graph TD
    _Step["_Step (ABC)<br/>RuntimeParametersMixin<br/>RequirementsMixin<br/>SignatureMixin<br/>_Serializable"]
    
    Step["Step<br/>input_batch_size: int"]
    GeneratorStep["GeneratorStep<br/>batch_size: int"]
    GlobalStep["GlobalStep<br/>Processes all data at once"]
    
    _Step -->|"extends"| Step
    _Step -->|"extends"| GeneratorStep
    _Step -->|"extends"| GlobalStep
    
    Step -->|"property"| StepInputs["inputs: List[str]"]
    Step -->|"property"| StepOutputs["outputs: List[str]"]
    Step -->|"method"| StepProcess["process(inputs: StepInput)<br/>→ StepOutput"]
    
    GeneratorStep -->|"no inputs"| GenInputs["inputs: [] (empty)"]
    GeneratorStep -->|"yields batches"| GenProcess["process(offset: int)<br/>→ GeneratorStepOutput"]
    
    GlobalStep -->|"accumulates all"| GlobalProcess["process(inputs: StepInput)<br/>→ StepOutput"]
```

**Sources:** [src/distilabel/steps/base.py:139-416](), [src/distilabel/steps/__init__.py:15-98]()

### Step Interface

Every step must implement three key properties and one method:

| Member | Type | Description |
|--------|------|-------------|
| `inputs` | `List[str]` or `Dict[str, bool]` | Column names required as input (empty for `GeneratorStep`) |
| `outputs` | `List[str]` or `Dict[str, bool]` | Column names produced as output |
| `process` | Method | Processing logic, receives `StepInput` and yields `StepOutput` |

The `process` method signature varies by step type:
- **Step**: `process(self, inputs: StepInput) -> StepOutput`
- **GeneratorStep**: `process(self, offset: int = 0) -> GeneratorStepOutput`
- **GlobalStep**: `process(self, inputs: StepInput) -> StepOutput` (receives all accumulated data)

**Sources:** [src/distilabel/steps/base.py:356-416](), [src/distilabel/steps/base.py:617-796]()

### Step Resources

Steps can specify resource requirements via the `StepResources` class:

```python
class StepResources(RuntimeParametersMixin, BaseModel):
    replicas: RuntimeParameter[PositiveInt] = Field(default=1)
    cpus: Optional[RuntimeParameter[PositiveInt]] = None
    gpus: Optional[RuntimeParameter[PositiveInt]] = None
    memory: Optional[RuntimeParameter[PositiveInt]] = None
    resources: Optional[RuntimeParameter[Dict[str, int]]] = None
```

**Sources:** [src/distilabel/steps/base.py:108-137]()

## Tasks: LLM-Integrated Steps

Tasks are specialized steps that integrate with LLMs to perform generative operations. They inherit from the step hierarchy and add LLM-specific functionality.

### Task Hierarchy

```mermaid
graph TD
    Step["Step"]
    GeneratorStep["GeneratorStep"]
    GlobalStep["GlobalStep"]
    
    Task["_Task (ABC)<br/>+ llm: LLM<br/>+ format_input()<br/>+ format_output()"]
    
    TaskConcrete["Task"]
    GeneratorTask["GeneratorTask"]
    GlobalTask["GlobalTask"]
    
    Step -->|"+ LLM integration"| Task
    Task -->|"extends"| TaskConcrete
    
    GeneratorStep -->|"+ LLM integration"| GeneratorTask
    GlobalStep -->|"+ LLM integration"| GlobalTask
    
    TaskConcrete -->|"examples"| TextGen["TextGeneration"]
    TaskConcrete -->|"examples"| ChatGen["ChatGeneration"]
    TaskConcrete -->|"examples"| EvolInstruct["EvolInstruct"]
    TaskConcrete -->|"examples"| UltraFeedback["UltraFeedback"]
```

**Sources:** [src/distilabel/steps/tasks/base.py:1-113](), [src/distilabel/steps/tasks/__init__.py:15-112]()

### Task Processing Pattern

Tasks follow a three-phase processing pattern:

```mermaid
sequenceDiagram
    participant Pipeline
    participant Task
    participant LLM
    
    Note over Task: Phase 1: Format Input
    Pipeline->>Task: process(inputs)
    Task->>Task: format_input(input)<br/>Jinja2 template
    Task->>Task: _format_inputs(inputs)<br/>Batch preparation
    
    Note over Task,LLM: Phase 2: Generate
    Task->>LLM: generate_outputs(formatted_inputs)
    LLM-->>Task: GenerateOutput<br/>{generations, statistics}
    
    Note over Task: Phase 3: Format Output
    Task->>Task: format_output(output)<br/>Parse LLM response
    Task->>Task: _create_metadata()<br/>Add statistics
    Task-->>Pipeline: StepOutput
```

**Key Methods:**
- `format_input(input: Dict[str, Any]) -> ChatType`: Formats a single input using Jinja2 templates
- `_format_inputs(inputs: StepInput) -> List[ChatType]`: Batches formatted inputs
- `format_output(output: Any, input: Dict[str, Any]) -> Dict[str, Any]`: Parses and structures LLM output
- `_create_metadata(generations: List[str], statistics: Dict[str, Any]) -> Dict[str, Any]`: Enriches output with metadata

**Sources:** [src/distilabel/steps/tasks/base.py:1-600]()

## LLMs: Model Abstraction Layer

The LLM abstraction provides a unified interface for interacting with various language models, both local and remote.

### LLM Base Classes

```mermaid
graph TD
    LLMBase["LLM (ABC)<br/>+ load()<br/>+ unload()<br/>+ generate()<br/>Synchronous"]
    
    AsyncLLMBase["AsyncLLM (ABC)<br/>+ agenerate()<br/>Asynchronous"]
    
    subgraph "Mixins"
        Cuda["CudaDevicePlacementMixin"]
        Magpie["MagpieChatTemplateMixin"]
        Struct["StructuredOutputMixin"]
    end
    
    LLMBase -->|"can use"| Cuda
    LLMBase -->|"can use"| Magpie
    LLMBase -->|"can use"| Struct
    
    AsyncLLMBase -->|"can use"| Struct
    
    subgraph "Implementations"
        OpenAI["OpenAILLM"]
        vLLM["vLLM"]
        Transformers["TransformersLLM"]
        Anthropic["AnthropicLLM"]
    end
    
    AsyncLLMBase -->|"implements"| OpenAI
    LLMBase -->|"implements"| vLLM
    LLMBase -->|"implements"| Transformers
    AsyncLLMBase -->|"implements"| Anthropic
```

**Sources:** [src/distilabel/models/llms/](), [tests/unit/test_imports.py:18-37]()

### LLM Generation Interface

All LLMs must implement the `generate` method (or `agenerate` for async):

```python
# Synchronous LLM
class LLM(ABC):
    def generate(
        self, 
        inputs: List[ChatType],
        num_generations: int = 1,
        **kwargs: Any
    ) -> List[GenerateOutput]:
        ...

# Asynchronous LLM
class AsyncLLM(ABC):
    async def agenerate(
        self,
        input: ChatType,
        num_generations: int = 1,
        **kwargs: Any
    ) -> GenerateOutput:
        ...
```

**Output Structure:**
```python
class GenerateOutput(TypedDict):
    generations: List[str]           # Generated text outputs
    statistics: Dict[str, Any]       # Token counts, timing, etc.
```

**Sources:** [src/distilabel/models/llms/]()

### Structured Output Support

LLMs can enforce structured output through two mechanisms:
- **outlines**: JSON schema or regex-based generation (for local models)
- **instructor**: Pydantic model-based generation (for API models)

Both are configured via the `structured_output` parameter in task definitions.

**Sources:** [README.md:101-104](), [docs/sections/how_to_guides/basic/llm/index.md:49-69]()

## Data Flow Architecture

Data flows through the pipeline via batches, managed by the `_BatchManager` and routed according to the DAG structure:

```mermaid
graph LR
    subgraph "Input"
        DS["Data Source<br/>GeneratorStep"]
    end
    
    subgraph "Batch Management"
        BM["_BatchManager"]
        Batch["_Batch<br/>{seq_no, step_name,<br/>data[], last_batch}"]
    end
    
    subgraph "Processing"
        Queue["Input Queue<br/>(Queue or ray.util.queue)"]
        Wrapper["_StepWrapper"]
        Step["Step.process()"]
    end
    
    subgraph "Output"
        OutQueue["Output Queue"]
        WB["_WriteBuffer"]
        Distiset["Distiset"]
    end
    
    DS -->|"yields rows"| BM
    BM -->|"creates"| Batch
    Batch -->|"routed by DAG"| Queue
    Queue -->|"consumed by"| Wrapper
    Wrapper -->|"executes"| Step
    Step -->|"yields"| OutQueue
    OutQueue -->|"accumulates"| WB
    WB -->|"creates"| Distiset
```

**Key Data Structures:**

**`_Batch`**: Container for data flowing between steps
- `seq_no`: Sequence number for ordering
- `step_name`: Source step name
- `data`: List of dictionaries (rows)
- `last_batch`: Flag indicating end of stream
- `data_path`: Optional path when using filesystem for large batches

**`_BatchManager`**: Orchestrates batch flow
- Creates batches from generator steps
- Routes batches to downstream steps based on DAG
- Tracks completion and convergence conditions
- Persists state for pipeline resumption

**`_WriteBuffer`**: Accumulates final outputs
- Collects batches from leaf steps (steps with no successors)
- Organizes data by leaf step name
- Writes to disk incrementally
- Creates `Distiset` at pipeline completion

**Sources:** [src/distilabel/pipeline/batch.py](), [src/distilabel/pipeline/batch_manager.py](), [src/distilabel/pipeline/write_buffer.py]()

### Step Execution Wrapper

Steps execute within a wrapper that manages lifecycle and communication:

```mermaid
graph TB
    subgraph "_StepWrapper Lifecycle"
        Init["__init__<br/>(step, queues, replica)"]
        Run["run()"]
        Load["step.load()"]
        SendLoad["Send load status"]
        Loop["Processing Loop"]
        Receive["Receive from input_queue"]
        Process["step.process()"]
        Send["Send to output_queue"]
        Unload["step.unload()"]
        Done["Exit"]
    end
    
    Init --> Run
    Run --> Load
    Load --> SendLoad
    SendLoad --> Loop
    Loop --> Receive
    Receive -->|"batch received"| Process
    Receive -->|"None (stop signal)"| Unload
    Process --> Send
    Send --> Loop
    Unload --> Done
```

The `_StepWrapper` class encapsulates:
- Step lifecycle management (`load`/`unload`)
- Input queue consumption
- Batch processing invocation
- Output queue production
- Error handling and reporting

**Sources:** [src/distilabel/pipeline/step_wrapper.py](), [src/distilabel/pipeline/local.py:277-299]()

## Pipeline Execution Model

The pipeline orchestrates step execution through stages determined by the DAG and optional load groups:

```mermaid
graph TD
    subgraph "Pipeline.run() Lifecycle"
        Init["Initialization"]
        Validate["DAG Validation"]
        Cache["Load/Create Cache"]
        Stages["Determine Load Stages"]
        Stage1["Execute Stage 1"]
        Stage2["Execute Stage 2"]
        StageN["Execute Stage N"]
        Output["Create Distiset"]
    end
    
    Init --> Validate
    Validate --> Cache
    Cache --> Stages
    Stages --> Stage1
    Stage1 -->|"all steps complete"| Stage2
    Stage2 --> StageN
    StageN --> Output
    
    subgraph "Stage Execution"
        LoadSteps["Load Steps"]
        RunSteps["Run Steps in Parallel"]
        WaitComplete["Wait for Completion"]
    end
    
    Stage1 --> LoadSteps
    LoadSteps --> RunSteps
    RunSteps --> WaitComplete
```

**Execution Stages**: Steps are grouped into stages based on:
1. **Global Steps**: Each `GlobalStep` forms its own stage (requires all upstream data)
2. **Load Groups**: User-defined groups of steps to load together
3. **Default**: All remaining steps form a single stage

**Sources:** [src/distilabel/pipeline/base.py:284-410](), [src/distilabel/pipeline/_dag.py:294-368]()

## Serialization and Type System

All core components inherit from `_Serializable`, enabling persistence and reconstruction:

```python
class _Serializable(BaseModel):
    def dump(self, **kwargs) -> Dict[str, Any]:
        """Serializes to dictionary with TYPE_INFO_KEY metadata"""
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Self:
        """Reconstructs from dictionary using TYPE_INFO_KEY"""
```

The `TYPE_INFO_KEY` embeds module and class information, allowing version-safe deserialization:

```python
{
    TYPE_INFO_KEY: {
        "module": "distilabel.steps.tasks.text_generation",
        "name": "TextGeneration"
    },
    # ... other attributes
}
```

**Sources:** [src/distilabel/utils/serialization.py](), [src/distilabel/steps/base.py:139-199]()

---

