# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [README.md](README.md)
- [docs/api/step/generator_step.md](docs/api/step/generator_step.md)
- [docs/assets/images/sections/how_to_guides/basic/pipeline.png](docs/assets/images/sections/how_to_guides/basic/pipeline.png)
- [docs/index.md](docs/index.md)
- [docs/scripts/gen_ref_pages.py](docs/scripts/gen_ref_pages.py)
- [docs/sections/community/index.md](docs/sections/community/index.md)
- [docs/sections/getting_started/quickstart.md](docs/sections/getting_started/quickstart.md)
- [docs/sections/how_to_guides/advanced/fs_to_pass_data.md](docs/sections/how_to_guides/advanced/fs_to_pass_data.md)
- [docs/sections/how_to_guides/basic/llm/index.md](docs/sections/how_to_guides/basic/llm/index.md)
- [docs/sections/how_to_guides/basic/pipeline/index.md](docs/sections/how_to_guides/basic/pipeline/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [src/distilabel/pipeline/__init__.py](src/distilabel/pipeline/__init__.py)
- [src/distilabel/pipeline/templates/__init__.py](src/distilabel/pipeline/templates/__init__.py)
- [src/distilabel/pipeline/templates/instruction.py](src/distilabel/pipeline/templates/instruction.py)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to **distilabel**, an AI Feedback (AIF) framework for building datasets with and for Large Language Models (LLMs). It explains the framework's core purpose, fundamental architecture, and primary use cases. For detailed information about specific components, see the following pages:

- For pipeline orchestration details, see [Pipelines](#3)
- For data processing units, see [Steps](#4) and [Tasks](#5)  
- For LLM integration specifics, see [LLM Integration](#6)
- For data persistence, see [Data Management](#7)

## What is Distilabel?

Distilabel is a Python framework designed for **synthetic data generation** and **AI feedback collection** at scale. It enables engineers to build reproducible, scalable pipelines for creating high-quality datasets using LLMs, based on verified research methodologies.

The framework addresses three key challenges in AI development:

1. **Data Quality**: Provides tools to synthesize and evaluate data systematically, improving both model performance and cost-efficiency
2. **Data Ownership**: Enables teams to create proprietary datasets for fine-tuning their own LLMs using any LLM provider
3. **Research Implementation**: Implements latest research papers (EvolInstruct, UltraFeedback, Magpie, etc.) with flexibility and fault tolerance

**Sources**: [pyproject.toml:6-7](), [README.md:34-53](), [docs/index.md:39-76]()

## Core Architecture

Distilabel's architecture consists of four fundamental components that work together to process data:

```mermaid
graph TB
    subgraph "Core Components"
        Pipeline["Pipeline<br/>(distilabel.pipeline.Pipeline)"]
        Step["Step<br/>(distilabel.steps.base.Step)"]
        Task["Task<br/>(distilabel.steps.tasks.Task)"]
        LLM["LLM<br/>(distilabel.models.llms.LLM)"]
        Distiset["Distiset<br/>(distilabel.distiset.Distiset)"]
    end
    
    subgraph "Step Hierarchy"
        GeneratorStep["GeneratorStep<br/>Data Creation"]
        RegularStep["Step<br/>Transformation"]
        GlobalStep["GlobalStep<br/>Aggregation"]
    end
    
    subgraph "Execution Backends"
        LocalPipeline["Pipeline<br/>multiprocessing"]
        RayPipeline["RayPipeline<br/>Ray cluster"]
    end
    
    Pipeline --> Step
    Pipeline --> Task
    Task --> LLM
    Step --> Distiset
    Task --> Distiset
    
    Step -.implements.-> GeneratorStep
    Step -.implements.-> RegularStep
    Step -.implements.-> GlobalStep
    
    Pipeline -.extends.-> LocalPipeline
    Pipeline -.extends.-> RayPipeline
    
    style Pipeline fill:#e1f5ff
    style Task fill:#fff4e1
    style LLM fill:#ffe1f5
    style Distiset fill:#e8f5e9
```

### Component Overview

| Component | Class | Purpose |
|-----------|-------|---------|
| **Pipeline** | `distilabel.pipeline.Pipeline` | Orchestrates step execution as a directed acyclic graph (DAG) |
| **Step** | `distilabel.steps.base.Step` | Base unit for data processing; processes batches of data |
| **GeneratorStep** | `distilabel.steps.base.GeneratorStep` | Creates initial data from sources (Hub, disk, databases) |
| **GlobalStep** | `distilabel.steps.base.GlobalStep` | Aggregates all data for pipeline-wide operations |
| **Task** | `distilabel.steps.tasks.Task` | Step subclass that integrates with LLMs for generative operations |
| **LLM** | `distilabel.models.llms.LLM` | Unified interface to 13+ LLM providers and local engines |
| **Distiset** | `distilabel.distiset.Distiset` | Output container storing multi-configuration datasets |

**Sources**: [src/distilabel/pipeline/__init__.py:15-31](), [docs/sections/getting_started/quickstart.md:13-18]()

## Data Flow Architecture

The following diagram illustrates how data flows through a typical distilabel pipeline, mapping high-level concepts to actual code classes:

```mermaid
graph LR
    subgraph "Input Layer"
        LoadDataFromHub["LoadDataFromHub<br/>(GeneratorStep)"]
        LoadDataFromDicts["LoadDataFromDicts<br/>(GeneratorStep)"]
    end
    
    subgraph "Processing Layer"
        TextGeneration["TextGeneration<br/>(Task)"]
        EvolInstruct["EvolInstruct<br/>(Task)"]
        KeepColumns["KeepColumns<br/>(Step)"]
        GroupColumns["GroupColumns<br/>(Step)"]
    end
    
    subgraph "LLM Layer"
        OpenAILLM["OpenAILLM"]
        vLLM["vLLM"]
        InferenceEndpointsLLM["InferenceEndpointsLLM"]
    end
    
    subgraph "Aggregation Layer"
        PushToHub["PushToHub<br/>(GlobalStep)"]
    end
    
    subgraph "Output Layer"
        Distiset["Distiset<br/>(Dictionary of Datasets)"]
        HFHub["Hugging Face Hub"]
    end
    
    LoadDataFromHub --> TextGeneration
    LoadDataFromDicts --> EvolInstruct
    
    TextGeneration --> OpenAILLM
    EvolInstruct --> vLLM
    
    TextGeneration --> GroupColumns
    EvolInstruct --> GroupColumns
    GroupColumns --> KeepColumns
    
    KeepColumns --> PushToHub
    PushToHub --> Distiset
    Distiset --> HFHub
```

### Execution Flow

1. **Data Loading**: `GeneratorStep` instances (e.g., `LoadDataFromHub`, `LoadDataFromDicts`) create initial batches
2. **Processing**: Batches flow through `Step` and `Task` instances based on the DAG topology
3. **LLM Invocation**: `Task` instances use `LLM` implementations to generate/evaluate text
4. **Aggregation**: `GlobalStep` instances (e.g., `PushToHub`) perform pipeline-wide operations
5. **Output**: Results are collected in a `Distiset` and optionally pushed to Hugging Face Hub

**Sources**: [docs/sections/getting_started/quickstart.md:21-22](), [docs/sections/how_to_guides/basic/pipeline/index.md:18-30]()

## Key Features

### Scalability

Distilabel supports two execution modes:

- **Local Execution**: Uses Python's `multiprocessing.Pool` for parallel processing on a single machine via `distilabel.pipeline.Pipeline`
- **Distributed Execution**: Leverages Ray clusters for horizontal scaling via `distilabel.pipeline.RayPipeline`

Both modes share the same pipeline definition, allowing seamless switching between local development and distributed production.

### LLM Provider Support

Unified interface to 13+ LLM providers and inference engines:

- **Cloud APIs**: OpenAI, Anthropic, Cohere, Mistral AI, Groq, Google Vertex AI
- **Hugging Face**: Inference Endpoints, Transformers (local)
- **Local Engines**: vLLM, llama.cpp, Ollama, MLX (Apple Silicon)

### Advanced LLM Features

- **Structured Output**: Enforce JSON schemas or regex patterns using `outlines` or `instructor`
- **Offline Batch Generation**: Submit async jobs to providers (e.g., OpenAI Batch API) for cost-effective generation
- **Magpie**: Zero-shot instruction generation using pre-query template injection

### Pipeline Management

- **Caching**: Automatic state persistence using pipeline/step signatures for resumption after interruption
- **Serialization**: Export pipelines to YAML/JSON for sharing and reproducibility
- **Visualization**: Generate Mermaid diagrams of pipeline structure
- **CLI Tools**: Explore and re-run existing pipelines from the command line

**Sources**: [pyproject.toml:76-112](), [README.md:84-112](), [src/distilabel/pipeline/__init__.py:15-31]()

## Installation

Install distilabel with optional extras for specific LLM providers or features:

```bash
# Basic installation
pip install distilabel --upgrade

# With specific LLM provider
pip install "distilabel[openai]" --upgrade

# With multiple extras
pip install "distilabel[openai,anthropic,vllm]" --upgrade

# With Ray for distributed execution
pip install "distilabel[ray]" --upgrade
```

### Available Extras

| Extra | Purpose |
|-------|---------|
| `openai` | OpenAI API and compatible providers |
| `anthropic` | Anthropic Claude models |
| `vllm` | High-performance local inference with vLLM |
| `hf-inference-endpoints` | Hugging Face Inference Endpoints |
| `hf-transformers` | Local Hugging Face transformers |
| `ray` | Distributed execution on Ray clusters |
| `outlines` | Structured output with outlines |
| `instructor` | Structured output with instructor |

**Sources**: [README.md:73-112](), [pyproject.toml:76-112](), [docs/sections/getting_started/quickstart.md:23-29]()

## Simple Example

Here's a minimal example that generates text completions using Hugging Face Inference Endpoints:

```python
from datasets import load_dataset
from distilabel.models import InferenceEndpointsLLM
from distilabel.pipeline import Pipeline
from distilabel.steps.tasks import TextGeneration

# Define pipeline structure
with Pipeline() as pipeline:
    TextGeneration(
        llm=InferenceEndpointsLLM(
            model_id="meta-llama/Meta-Llama-3.1-8B-Instruct",
            generation_kwargs={"temperature": 0.7, "max_new_tokens": 512},
        ),
    )

# Execute pipeline
if __name__ == "__main__":
    dataset = load_dataset("distilabel-internal-testing/instructions", split="test")
    distiset = pipeline.run(dataset=dataset)
    distiset.push_to_hub(repo_id="distilabel-example")
```

This example demonstrates:

1. **Pipeline Definition**: Using the `Pipeline` context manager at [docs/sections/getting_started/quickstart.md:60-66]()
2. **Task Configuration**: Creating a `TextGeneration` task with an LLM
3. **LLM Integration**: Configuring `InferenceEndpointsLLM` with model and generation parameters
4. **Execution**: Running the pipeline with a dataset
5. **Output**: Pushing results to Hugging Face Hub as a `Distiset`

**Sources**: [README.md:123-142](), [docs/sections/getting_started/quickstart.md:53-77]()

## Component Interaction Diagram

The following diagram shows how the core classes interact during pipeline execution:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant BatchManager
    participant StepWrapper
    participant Task
    participant LLM
    participant WriteBuffer
    participant Distiset

    User->>Pipeline: run(dataset)
    Pipeline->>Pipeline: _create_dag()
    Pipeline->>BatchManager: create
    
    loop For each batch
        Pipeline->>StepWrapper: process(batch)
        StepWrapper->>Task: process(inputs)
        Task->>Task: format_input()
        Task->>LLM: generate_outputs()
        LLM-->>Task: GenerateOutput
        Task->>Task: format_output()
        Task-->>StepWrapper: StepOutput
        StepWrapper->>BatchManager: add_batch()
    end
    
    Pipeline->>WriteBuffer: accumulate outputs
    WriteBuffer->>Distiset: create from outputs
    Distiset-->>User: return
```

**Execution Steps**:

1. User calls `Pipeline.run()` with input dataset
2. Pipeline creates DAG from step connections and initializes `BatchManager`
3. For each batch: Pipeline spawns worker processes via `_StepWrapper` to execute steps
4. Tasks format inputs using Jinja2 templates, invoke LLMs, and format outputs
5. `_WriteBuffer` accumulates outputs from leaf steps
6. Results are packaged into a `Distiset` containing datasets for each leaf step

**Sources**: [src/distilabel/pipeline/__init__.py:15-31](), [docs/sections/how_to_guides/basic/pipeline/index.md:266-306]()

## Use Cases

Distilabel is designed for a wide range of data generation and evaluation tasks:

### Data Generation
- **Instruction Following**: Generate instruction-response pairs for supervised fine-tuning (SFT)
- **Preference Data**: Create comparison datasets for Direct Preference Optimization (DPO)
- **Conversation Data**: Generate multi-turn dialogues
- **Classification Data**: Synthesize labeled examples for classification tasks

### Data Enhancement
- **Instruction Evolution**: Improve existing instructions using EvolInstruct methodology
- **Quality Filtering**: Score and filter datasets based on quality metrics
- **Data Augmentation**: Expand datasets with variations and rewrites

### Model Evaluation
- **AI Feedback**: Evaluate model outputs using judge LLMs (e.g., UltraFeedback)
- **Benchmarking**: Generate test cases and evaluate model performance
- **Reward Modeling**: Create datasets for training reward models

### Research Implementation
- Papers implemented: DeepSeek Prover, DEITA, Instruction Backtranslation, Prometheus 2, UltraFeedback, APIGen, CLAIR, Math Shepherd

**Sources**: [README.md:39-53](), [docs/index.md:61-76](), [README.md:69-71]()

## Next Steps

To dive deeper into distilabel:

- **Quick Start**: Follow the [Quickstart](#) guide to build your first pipeline
- **Core Concepts**: Learn about [Pipelines](#3), [Steps](#4), and [Tasks](#5)
- **LLM Integration**: Explore [LLM providers and features](#6)
- **Examples**: See [Tutorials](#) for complete working examples
- **API Reference**: Browse detailed API documentation for all components

**Sources**: [docs/index.md:41-58](), [mkdocs.yml:171-270]()

---

# Page: Core Architecture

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

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/scripts/gen_ref_pages.py](docs/scripts/gen_ref_pages.py)
- [docs/sections/community/index.md](docs/sections/community/index.md)
- [docs/sections/how_to_guides/advanced/scaling_with_ray.md](docs/sections/how_to_guides/advanced/scaling_with_ray.md)
- [docs/sections/how_to_guides/basic/llm/index.md](docs/sections/how_to_guides/basic/llm/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/install_dependencies.sh](scripts/install_dependencies.sh)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_ray_pipeline.py](tests/integration/test_ray_pipeline.py)
- [tests/unit/pipeline/test_ray.py](tests/unit/pipeline/test_ray.py)

</details>



This page covers the installation process, dependency management, and development setup for distilabel. The framework uses a modular dependency system where core functionality is always available, and optional features are enabled through extras. For the overall system architecture that these dependencies support, see [Core Architecture](#2).

## Basic Installation

Distilabel requires **Python 3.9 or higher** and is built using `hatchling` as the build backend. Install the latest release from PyPI:

```bash
pip install distilabel --upgrade
```

For development or latest features, install from the source repository:

```bash
pip install "distilabel @ git+https://github.com/argilla-io/distilabel.git@develop" --upgrade
```

The CLI entry point `distilabel` is automatically available after installation via the `distilabel.cli.app:app` module.

Sources: [README.md:75-76](), [pyproject.toml:1-3](), [pyproject.toml:45-46]()

## Core Dependencies

Distilabel has the following core dependencies that are automatically installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| datasets | >= 2.16.0 | Loading and handling datasets |
| httpx | >= 0.25.2 | HTTP client for API calls |
| Jinja2 | >= 3.1.2 | Template rendering |
| multiprocess | >= 0.70 | Multiprocessing utilities |
| nest-asyncio | >= 1.6.0 | Async functionality |
| networkx | >= 3.0 | DAG handling for pipeline steps |
| pydantic | >= 2.0 | Data validation and settings management |
| rich | >= 13.5.0 | Rich text and formatting in terminal |
| typer | >= 0.9.0 | CLI interface |
| tblib | >= 3.0.0 | Traceback handling for multiprocessing |
| orjson | >= 3.10.0 | Fast JSON parsing |
| universal_pathlib | >= 0.2.2 | Path handling across different storage systems |
| portalocker | >= 2.8.2 | File locking utilities |

Sources: [pyproject.toml:23-42]()

## Dependency Architecture

The dependency system maps directly to distilabel's modular architecture. Core dependencies support the pipeline execution framework, while optional extras enable specific integrations:

```mermaid
graph TD
    subgraph "Core Dependencies"
        datasets["datasets>=2.16.0"]
        networkx["networkx>=3.0"]
        pydantic["pydantic>=2.0"]
        multiprocess["multiprocess>=0.70"]
        httpx["httpx>=0.25.2"]
    end

    subgraph "Framework Components"
        BasePipeline["distilabel.pipeline.base.BasePipeline"]
        Step["distilabel.steps.base.Step"]
        Task["distilabel.steps.tasks.Task"]
        LLM["distilabel.models.llms.LLM"]
        Distiset["distilabel.distiset.Distiset"]
    end

    subgraph "Optional Integrations"
        RayPipeline["distilabel.pipeline.ray.RayPipeline"]
        vLLMClass["distilabel.models.llms.vllm.vLLM"]
        OpenAILLM["distilabel.models.llms.openai.OpenAILLM"]
        OutlinesLLM["distilabel.models.llms.outlines.OutlinesLLM"]
    end

    datasets --> Distiset
    networkx --> BasePipeline
    pydantic --> Step
    multiprocess --> BasePipeline
    httpx --> LLM
    
    BasePipeline --> Step
    Step --> Task
    Task --> LLM
    BasePipeline --> Distiset
```

Sources: [pyproject.toml:23-42](), [pyproject.toml:77-105]()

## Optional Extensions

Distilabel offers numerous optional extensions through extras. These are grouped into three main categories:

### LLM Provider Integrations

Optional extras enable specific LLM implementations that extend the base `distilabel.models.llms.LLM` class:

```mermaid
graph TD
    BaseLLM["distilabel.models.llms.LLM"]
    
    subgraph "API Providers"
        OpenAILLM["OpenAILLM"]
        AnthropicLLM["AnthropicLLM"] 
        MistralAILLM["MistralAILLM"]
        CohereLLM["CohereLLM"]
        GroqLLM["GroqLLM"]
        InferenceEndpointsLLM["InferenceEndpointsLLM"]
        VertexAILLM["VertexAILLM"]
    end
    
    subgraph "Local Inference"
        TransformersLLM["TransformersLLM"]
        LlamaCppLLM["LlamaCppLLM"]
        vLLMClass["vLLM"]
        OllamaLLM["OllamaLLM"]
        MlxLLM["MlxLLM"]
    end
    
    subgraph "Dependencies"
        openai_dep["openai>=1.0.0"]
        anthropic_dep["anthropic>=0.20.0"]
        vllm_dep["vllm>=0.5.3"]
        transformers_dep["transformers>=4.34.1"]
    end
    
    BaseLLM --> OpenAILLM
    BaseLLM --> AnthropicLLM
    BaseLLM --> MistralAILLM
    BaseLLM --> CohereLLM
    BaseLLM --> GroqLLM
    BaseLLM --> InferenceEndpointsLLM
    BaseLLM --> VertexAILLM
    BaseLLM --> TransformersLLM
    BaseLLM --> LlamaCppLLM
    BaseLLM --> vLLMClass
    BaseLLM --> OllamaLLM
    BaseLLM --> MlxLLM
    
    openai_dep --> OpenAILLM
    anthropic_dep --> AnthropicLLM
    vllm_dep --> vLLMClass
    transformers_dep --> TransformersLLM
```

Sources: [pyproject.toml:77-104](), [README.md:83-99]()

To install an LLM provider, use the following syntax:

```bash
pip install "distilabel[provider-name]"
```

For example, to install OpenAI support:

```bash
pip install "distilabel[openai]"
```

Sources: [docs/sections/getting_started/installation.md:30-61]()

### Data Processing and Pipeline Extensions

Data processing extras enable advanced pipeline capabilities and specialized step implementations:

```mermaid
flowchart TD
    subgraph "Pipeline Execution"
        LocalPipeline["distilabel.pipeline.local.Pipeline"]
        RayPipeline["distilabel.pipeline.ray.RayPipeline"]
        ray_dep["ray[default]>=2.31.0"]
    end

    subgraph "Embedding Steps"
        SentenceTransformersStep["SentenceTransformerEmbeddings"]
        FaissStep["FaissNearestNeighbour"]
        sentence_transformers_dep["sentence-transformers>=3.0.0"]
        faiss_cpu_dep["faiss-cpu>=1.8.0"]
        faiss_gpu_dep["faiss-gpu>=1.7.2"]
    end

    subgraph "Text Processing Steps"
        TextClusteringStep["TextClusteringStep"]
        MinHashStep["MinHashNearDuplicates"]
        text_clustering_deps["umap-learn>=0.5.6<br/>scikit-learn>=1.4.1"]
        minhash_deps["datasketch>=1.6.5<br/>nltk>3.8.1"]
    end

    subgraph "Export Integration"
        ArgillaPusher["PushToArgilla"]
        argilla_dep["argilla>=2.0.0"]
    end

    ray_dep --> RayPipeline
    sentence_transformers_dep --> SentenceTransformersStep
    faiss_cpu_dep --> FaissStep
    faiss_gpu_dep --> FaissStep
    text_clustering_deps --> TextClusteringStep
    minhash_deps --> MinHashStep
    argilla_dep --> ArgillaPusher
```

Sources: [pyproject.toml:90-108](), [README.md:107-111]()

### Structured Generation

Structured generation extras enable constrained LLM output using different backends:

| Extra | Dependencies | Implementation Class | Use Case |
|-------|-------------|---------------------|----------|
| `outlines` | `outlines>=0.0.40`, `numba>=0.54.0` | `OutlinesLLM` wrapper | JSON schema, regex patterns |
| `instructor` | `instructor>=1.2.3` | `InstructorLLM` wrapper | Pydantic models with API LLMs |

Installation examples:
```bash
pip install "distilabel[outlines]"    # Local models with structured output
pip install "distilabel[instructor]"  # API models with Pydantic schemas
```

These enable the `StructuredGeneration` tasks in `distilabel.steps.tasks.structured_outputs`.

Sources: [pyproject.toml:83-84](), [pyproject.toml:89-90]()

## Multiple Extras Installation

You can install multiple extras at once by combining them with commas:

```bash
pip install "distilabel[openai,ray,outlines]"
```

This installs OpenAI integration, Ray for distributed execution, and outlines for structured generation.

Sources: [README.md:112-116]()

## Common Installation Scenarios

### Basic Text Generation with OpenAI

```bash
pip install "distilabel[openai]"
```

### Local LLM with Llama.cpp

```bash
pip install "distilabel[llama-cpp]"
```

Note: Installation of llama-cpp-python may vary depending on your OS. See [the llama-cpp-python repository](https://github.com/abetlen/llama-cpp-python) for detailed installation instructions.

### Distributed Processing with Ray

```bash
pip install "distilabel[ray]"
```

### High-Performance Serving with vLLM

```bash
pip install "distilabel[vllm]"
```

For GPU acceleration with transformers or vLLM, it's recommended to install flash-attention separately:

```bash
pip install flash-attn --no-build-isolation
```

Sources: [docs/sections/getting_started/installation.md:78-88]()

## Python Version Compatibility

The framework supports Python 3.9+ with specific limitations for certain features:

| Python Version | Core Support | Ray Pipeline | Notes |
|----------------|-------------|--------------|-------|
| 3.9 | ✅ | ✅ | Full compatibility |
| 3.10 | ✅ | ✅ | Full compatibility |
| 3.11 | ✅ | ✅ | Full compatibility |
| 3.12 | ✅ | ❌ | `RayPipeline` not supported |

The limitation is enforced in the CI installation script where Ray is excluded for Python 3.12:

```bash
if [ "${python_version}" != "(3, 12)" ]; then
    uv pip install --system -e .[ray]
fi
```

Test classes use the `@pytest.mark.skip_python_versions(["3.12"])` decorator to skip Ray-related tests on Python 3.12.

Sources: [pyproject.toml:16-19](), [scripts/install_dependencies.sh:11-13](), [tests/unit/pipeline/test_ray.py:49](), [tests/integration/test_ray_pipeline.py:151]()

## Development Setup

### Development Dependencies

Development extras provide tooling for code quality and testing:

| Extra | Purpose | Dependencies |
|-------|---------|-------------|
| `dev` | Code formatting and linting | `ruff==0.8.1`, `pre-commit>=3.5.0` |
| `tests` | Testing framework | `pytest>=7.4.0`, `pytest-asyncio`, `pytest-timeout` |
| `docs` | Documentation generation | `mkdocs-material>=9.5.17`, `mkdocstrings[python]>=0.24.0` |

### Installation for Development

```bash
# Install in editable mode with development tools
pip install -e ".[dev,tests]"

# Or install comprehensive development environment (as done in CI)
./scripts/install_dependencies.sh
```

The CI installation script installs most optional extras for comprehensive testing, using `uv` for faster dependency resolution.

### Build System

The project uses `hatchling` as the build backend with version management through `src/distilabel/__init__.py`:

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.version]
path = "src/distilabel/__init__.py"
```

### Code Quality Tools

- **Linting**: `ruff` with configuration in `pyproject.toml`
- **Testing**: `pytest` with configuration for test discovery
- **Pre-commit**: Automated code quality checks

Sources: [pyproject.toml:1-3](), [pyproject.toml:52-74](), [pyproject.toml:115-116](), [scripts/install_dependencies.sh:7-17]()

## Troubleshooting

### Dependency Conflicts

If you encounter dependency conflicts, try installing dependencies in a specific order or use a virtual environment:

```bash
python -m venv distilabel-env
source distilabel-env/bin/activate  # On Windows: distilabel-env\Scripts\activate
pip install distilabel[extras]
```

### GPU Support

For GPU-accelerated LLMs, ensure you have the appropriate CUDA drivers installed. The required version depends on the specific LLM implementation used.

### Llama.cpp Installation Issues

The llama-cpp-python package may require specific compilation flags for optimal performance. See the `llama-cpp` extra documentation for details.

Sources: [docs/sections/getting_started/installation.md:87-88]()

---

# Page: Pipelines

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

# Page: Pipeline Types

# Pipeline Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/sections/how_to_guides/advanced/scaling_with_ray.md](docs/sections/how_to_guides/advanced/scaling_with_ray.md)
- [scripts/install_dependencies.sh](scripts/install_dependencies.sh)
- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/integration/test_ray_pipeline.py](tests/integration/test_ray_pipeline.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/pipeline/test_ray.py](tests/unit/pipeline/test_ray.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)

</details>



This document explains the different pipeline implementation types available in distilabel and their characteristics. It covers the local multiprocessing pipeline and the Ray-based distributed pipeline, both of which inherit from the same base architecture.

For information about pipeline execution mechanics and batch processing, see [Pipeline Execution](#3.2). For details about Ray scaling strategies and HPC integration, see [Ray Scaling](#3.4).

## Pipeline Architecture Overview

Distilabel provides two concrete pipeline implementations that inherit from the abstract `BasePipeline` class. Both implementations share the same core functionality for DAG management, step orchestration, and data flow, but differ in their execution strategies.

```mermaid
classDiagram
    class BasePipeline {
        <<abstract>>
        +name: str
        +dag: DAG
        +run()
        +_batch_manager: _BatchManager
        +_write_buffer: _WriteBuffer
        +QueueClass()*
        +_run_step()*
        +_teardown()*
    }
    
    class Pipeline {
        +QueueClass() Queue
        +_run_step() multiprocessing
        +ray() RayPipeline
        +_pool: _NoDaemonPool
        +_manager: Manager
    }
    
    class RayPipeline {
        +QueueClass() ray.Queue
        +_run_step() Ray Actor
        +_ray_node_ids: Dict
        +_create_vllm_placement_group()
    }
    
    BasePipeline <|-- Pipeline
    BasePipeline <|-- RayPipeline
    
    Pipeline --> RayPipeline : "ray() method"
```

**Sources:** [src/distilabel/pipeline/base.py:137-167](), [src/distilabel/pipeline/local.py:111-112](), [src/distilabel/pipeline/ray.py:39-40]()

## Local Pipeline Implementation

The `Pipeline` class in `local.py` implements multiprocessing-based execution using Python's `multiprocessing` module. This is the default pipeline type optimized for single-machine execution.

### Key Characteristics

| Feature | Implementation | Details |
|---------|---------------|---------|
| **Process Management** | `_NoDaemonPool` | Custom non-daemon process pool allowing child processes |
| **Queue System** | `multiprocessing.Manager.Queue` | Inter-process communication via managed queues |
| **Step Execution** | `_StepWrapper` in separate processes | Each step replica runs in its own process |
| **Resource Isolation** | Process boundaries | Steps are isolated by OS process boundaries |

### Execution Model

```mermaid
graph TB
    subgraph "Main Process"
        PM["Pipeline Manager"]
        BM["_BatchManager"]
        WB["_WriteBuffer"]
        OQ["Output Queue"]
        LQ["Load Queue"]
    end
    
    subgraph "_NoDaemonPool"
        subgraph "Process 1"
            SW1["_StepWrapper"]
            S1["Step Instance"]
            IQ1["Input Queue"]
        end
        
        subgraph "Process 2"
            SW2["_StepWrapper"]
            S2["Step Instance"]
            IQ2["Input Queue"]
        end
        
        subgraph "Process N"
            SWN["_StepWrapper"]
            SN["Step Instance"]
            IQN["Input Queue"]
        end
    end
    
    PM --> BM
    PM --> WB
    BM --> IQ1
    BM --> IQ2
    BM --> IQN
    
    SW1 --> OQ
    SW2 --> OQ
    SWN --> OQ
    
    SW1 --> LQ
    SW2 --> LQ
    SWN --> LQ
```

**Sources:** [src/distilabel/pipeline/local.py:77-109](), [src/distilabel/pipeline/local.py:224-241](), [src/distilabel/pipeline/local.py:277-298]()

### Non-Daemon Process Pool

The local pipeline uses a custom `_NoDaemonProcess` and `_NoDaemonPool` to allow child processes to create their own subprocesses. This is essential for LLMs like vLLM that require `tensor_parallel_size` configurations.

```mermaid
graph LR
    subgraph "Standard Pool Limitation"
        MP["Main Process"] --> DP["Daemon Process"]
        DP -.-> X["❌ Cannot spawn children"]
    end
    
    subgraph "_NoDaemonPool Solution"
        MP2["Main Process"] --> NDP["Non-Daemon Process"]
        NDP --> CP1["Child Process 1"]
        NDP --> CP2["Child Process 2"]
        NDP --> CPN["Child Process N"]
    end
```

**Sources:** [src/distilabel/pipeline/local.py:80-108]()

## Ray Pipeline Implementation

The `RayPipeline` class provides distributed execution capabilities using Ray actors. It's designed for multi-node execution and advanced resource management.

### Key Characteristics

| Feature | Implementation | Details |
|---------|---------------|---------|
| **Actor System** | Ray Actors | Each step replica runs as a Ray actor |
| **Queue System** | `ray.util.queue.Queue` | Ray's distributed queue system |
| **Resource Management** | Ray placement groups | Advanced GPU/CPU allocation strategies |
| **Scaling** | Multi-node clusters | Can distribute across multiple machines |

### Ray Actor Execution Model

```mermaid
graph TB
    subgraph "Driver Process"
        RP["RayPipeline"]
        BM["_BatchManager"]
        WB["_WriteBuffer"]
        OQ["Ray Output Queue"]
        LQ["Ray Load Queue"]
    end
    
    subgraph "Ray Cluster"
        subgraph "Node 1"
            RA1["_StepWrapperRay Actor"]
            SW1["_StepWrapper"]
            S1["Step Instance"]
            IQ1["Ray Input Queue"]
        end
        
        subgraph "Node 2"
            RA2["_StepWrapperRay Actor"]
            SW2["_StepWrapper"]
            S2["Step Instance"]
            IQ2["Ray Input Queue"]
        end
        
        subgraph "Node N"
            RAN["_StepWrapperRay Actor"]
            SWN["_StepWrapper"]
            SN["Step Instance"]
            IQN["Ray Input Queue"]
        end
    end
    
    RP --> BM
    RP --> WB
    BM --> IQ1
    BM --> IQ2
    BM --> IQN
    
    RA1 --> OQ
    RA2 --> OQ
    RAN --> OQ
    
    RA1 --> LQ
    RA2 --> LQ
    RAN --> LQ
```

**Sources:** [src/distilabel/pipeline/ray.py:259-334](), [src/distilabel/pipeline/ray.py:269-288]()

### vLLM Placement Groups

Ray pipeline provides specialized support for vLLM through placement groups that ensure proper GPU allocation across nodes.

```mermaid
graph TB
    subgraph "vLLM Placement Strategy"
        PG["PlacementGroup"]
        
        subgraph "GPU Bundles"
            GB1["GPU Bundle 1"]
            GB2["GPU Bundle 2"]
            GBN["GPU Bundle N"]
        end
        
        subgraph "CPU Bundle"
            CB["CPU Bundle"]
        end
        
        PG --> GB1
        PG --> GB2
        PG --> GBN
        PG --> CB
    end
    
    subgraph "Ray Cluster Nodes"
        N1["Node 1: 2 GPUs"]
        N2["Node 2: 4 GPUs"]
        N3["Node 3: 2 GPUs"]
    end
    
    GB1 --> N1
    GB2 --> N1
    GBN --> N2
    CB --> N2
```

**Sources:** [src/distilabel/pipeline/ray.py:336-406](), [src/distilabel/pipeline/ray.py:354-375]()

## Pipeline Selection and Conversion

### Local to Ray Conversion

The local `Pipeline` class provides a `ray()` method that creates a `RayPipeline` instance with the same configuration and DAG structure.

```mermaid
graph LR
    subgraph "Pipeline Conversion"
        LP["Pipeline (Local)"]
        RP["RayPipeline"]
        
        LP --> |"ray() method"| RP
    end
    
    subgraph "Shared Properties"
        N["name"]
        D["description"]
        CD["cache_dir"]
        EM["enable_metadata"]
        R["requirements"]
        DAG["dag"]
    end
    
    LP -.-> N
    LP -.-> D
    LP -.-> CD
    LP -.-> EM
    LP -.-> R
    LP -.-> DAG
    
    RP -.-> N
    RP -.-> D
    RP -.-> CD
    RP -.-> EM
    RP -.-> R
    RP -.-> DAG
```

**Sources:** [src/distilabel/pipeline/local.py:114-145]()

### Automatic Ray Detection

When running in a Ray cluster environment, the local pipeline automatically switches to Ray execution.

```mermaid
flowchart TD
    Start["pipeline.run()"]
    Check{"script_executed_in_ray_cluster()"}
    Local["Execute with multiprocessing"]
    Ray["Create RayPipeline and execute"]
    
    Start --> Check
    Check -->|false| Local
    Check -->|true| Ray
```

**Sources:** [src/distilabel/pipeline/local.py:199-208]()

## Implementation Comparison

### Resource Management

| Aspect | Local Pipeline | Ray Pipeline |
|--------|----------------|--------------|
| **CPU Allocation** | Process-based, OS managed | Ray actor resources |
| **GPU Allocation** | Limited to single node | Multi-node placement groups |
| **Memory Management** | Process memory limits | Ray object store + actor memory |
| **Fault Tolerance** | Process restart only | Ray actor supervision |

### Queue Systems

| Feature | Local (`multiprocessing.Queue`) | Ray (`ray.util.queue.Queue`) |
|---------|--------------------------------|------------------------------|
| **Scope** | Single machine | Distributed cluster |
| **Persistence** | Memory only | Ray object store |
| **Scalability** | Limited by single machine | Scales with cluster |
| **Network** | Shared memory/pipes | Network transparent |

### Use Case Guidelines

**Choose Local Pipeline when:**
- Running on a single machine
- Simple development and testing
- Limited resource requirements
- No need for distributed execution

**Choose Ray Pipeline when:**
- Multi-node execution required
- Large-scale data processing
- Complex GPU allocation needs (vLLM with multiple GPUs)
- Advanced fault tolerance requirements

**Sources:** [src/distilabel/pipeline/local.py:147-265](), [src/distilabel/pipeline/ray.py:79-184](), [src/distilabel/pipeline/ray.py:186-199]()

---

# Page: Pipeline Execution and DAG

# Pipeline Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/batch_manager.py](src/distilabel/pipeline/batch_manager.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/pipeline/step_wrapper.py](src/distilabel/pipeline/step_wrapper.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/steps/reward_model.py](src/distilabel/steps/reward_model.py)
- [src/distilabel/utils/huggingface.py](src/distilabel/utils/huggingface.py)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/unit/models/image_generation/huggingface/test_inference_endpoints.py](tests/unit/models/image_generation/huggingface/test_inference_endpoints.py)
- [tests/unit/models/llms/huggingface/test_inference_endpoints.py](tests/unit/models/llms/huggingface/test_inference_endpoints.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_batch_manager.py](tests/unit/pipeline/test_batch_manager.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)

</details>



This page covers the execution mechanics of distilabel pipelines, detailing how pipelines orchestrate step execution, manage data flow, and coordinate distributed processing. For information about pipeline types and their characteristics, see [Pipeline Types](#3.1). For pipeline construction and DAG management, see [Core Architecture](#2).

## Execution Architecture Overview

Pipeline execution in distilabel follows a multi-process orchestration pattern where the main process coordinates step execution while worker processes handle the actual data processing. The execution is managed through several key components that work together to ensure reliable, scalable processing.

### Core Execution Components

```mermaid
graph TB
    subgraph "Main Process"
        Pipeline["BasePipeline<br/>• run()<br/>• _validate()<br/>• _setup_*()"]
        BatchManager["_BatchManager<br/>• get_batches_to_send()<br/>• register_batch()<br/>• can_generate()"]
        WriteBuffer["_WriteBuffer<br/>• add_batch()<br/>• close()"]
        OutputQueue["output_queue<br/>Queue[_Batch]"]
        LoadQueue["load_queue<br/>Queue[StepLoadStatus]"]
    end
    
    subgraph "Worker Processes"
        StepWrapper1["_StepWrapper<br/>• run()<br/>• _generator_step_process_loop()<br/>• _non_generator_process_loop()"]
        StepWrapper2["_StepWrapper<br/>• run()<br/>• _generator_step_process_loop()<br/>• _non_generator_process_loop()"]
        StepWrapperN["_StepWrapper<br/>..."]
    end
    
    subgraph "Data Flow"
        InputQueues["Step Input Queues<br/>Queue[_Batch]"]
        Batches["_Batch<br/>• seq_no<br/>• step_name<br/>• data<br/>• last_batch"]
    end
    
    Pipeline --> BatchManager
    Pipeline --> WriteBuffer
    Pipeline --> OutputQueue
    Pipeline --> LoadQueue
    Pipeline --> InputQueues
    
    BatchManager --> InputQueues
    InputQueues --> StepWrapper1
    InputQueues --> StepWrapper2
    InputQueues --> StepWrapperN
    
    StepWrapper1 --> OutputQueue
    StepWrapper2 --> OutputQueue
    StepWrapperN --> OutputQueue
    
    StepWrapper1 --> LoadQueue
    StepWrapper2 --> LoadQueue
    StepWrapperN --> LoadQueue
    
    OutputQueue --> WriteBuffer
    
    style Pipeline fill:#e1f5fe
    style BatchManager fill:#fff3e0
    style StepWrapper1 fill:#f3e5f5
```

**Sources:** [src/distilabel/pipeline/base.py:137-167](), [src/distilabel/pipeline/step_wrapper.py:28-68](), [src/distilabel/pipeline/batch_manager.py:1-38]()

### Execution Lifecycle States

The pipeline execution follows a well-defined lifecycle with distinct phases and state transitions:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    
    Initialization --> Setup: "parameters set, DAG validated"
    Setup --> StepLoading: "filesystem, queues, batch manager ready"
    StepLoading --> Processing: "all steps loaded successfully"
    StepLoading --> Error: "step loading failed"
    
    Processing --> StageTransition: "current stage complete"
    StageTransition --> Processing: "next stage loaded"
    StageTransition --> Cleanup: "all stages complete"
    Processing --> Cleanup: "stop signal or error"
    Processing --> OfflineBatchWait: "offline batch generation"
    OfflineBatchWait --> Processing: "batch generation complete"
    OfflineBatchWait --> Cleanup: "user intervention"
    
    Cleanup --> Complete: "resources released"
    Error --> Cleanup: "error handled"
    Complete --> [*]
    Error --> [*]
```

**Sources:** [src/distilabel/pipeline/base.py:284-411](), [src/distilabel/pipeline/local.py:147-265]()

## Pipeline Execution Process

### Initialization and Setup Phase

The execution begins with the `run()` method which performs essential setup before starting step execution:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "BasePipeline"
    participant DAG
    participant BatchManager as "_BatchManager"
    participant FileSystem as "fsspec"
    
    User->>Pipeline: run(parameters)
    Pipeline->>Pipeline: _set_runtime_parameters()
    Pipeline->>Pipeline: _refresh_pipeline_from_cache()
    Pipeline->>DAG: validate()
    Pipeline->>Pipeline: _load_batch_manager(use_cache)
    Pipeline->>FileSystem: _setup_fsspec()
    Pipeline->>Pipeline: _setup_write_buffer()
    Pipeline->>Pipeline: _initialize_pipeline_execution()
    Note over Pipeline: Ready for step execution
```

The setup phase includes several critical validations and initializations handled by methods in `BasePipeline`:

- **Parameter Validation**: [src/distilabel/pipeline/base.py:726-742]() sets runtime parameters for each step
- **DAG Validation**: [src/distilabel/pipeline/_dag.py:370-421]() ensures step connectivity and input/output compatibility  
- **Batch Manager Setup**: [src/distilabel/pipeline/base.py:377-378]() initializes data flow coordination
- **Filesystem Configuration**: [src/distilabel/pipeline/base.py:639-672]() sets up storage for inter-step data passing

**Sources:** [src/distilabel/pipeline/base.py:284-411](), [src/distilabel/pipeline/_dag.py:370-421]()

### Step Loading and Execution Stages

Pipeline execution is organized into stages, where steps with load group constraints or global characteristics are loaded separately to manage resource usage and dependencies:

```mermaid
graph LR
    subgraph "Stage 0"
        Generator["GeneratorStep"]
        Step1["Step1"]
        Step2["Step2"]
    end
    
    subgraph "Stage 1"
        GlobalStep["GlobalStep<br/>(accumulates all data)"]
    end
    
    subgraph "Stage 2"
        FinalStep["FinalStep"]
    end
    
    Generator --> Step1
    Generator --> Step2
    Step1 --> GlobalStep
    Step2 --> GlobalStep
    GlobalStep --> FinalStep
    
    Generator -.-> |"load_status: loaded"| LoadQueue
    Step1 -.-> |"load_status: loaded"| LoadQueue
    Step2 -.-> |"load_status: loaded"| LoadQueue
    GlobalStep -.-> |"load_status: loaded"| LoadQueue
    FinalStep -.-> |"load_status: loaded"| LoadQueue
```

The staging mechanism is implemented through [src/distilabel/pipeline/_dag.py:294-368]() which determines load stages based on step dependencies and global step characteristics.

**Sources:** [src/distilabel/pipeline/_dag.py:294-368](), [src/distilabel/pipeline/base.py:891-892]()

## Step Execution Models

### Generator Step Execution

Generator steps produce data and follow a different execution pattern than regular processing steps:

```mermaid
sequenceDiagram
    participant BatchManager as "_BatchManager"
    participant InputQueue as "input_queue"
    participant StepWrapper as "_StepWrapper"
    participant GeneratorStep as "GeneratorStep"
    participant OutputQueue as "output_queue"
    
    BatchManager->>InputQueue: empty _Batch (trigger)
    InputQueue->>StepWrapper: batch = input_queue.get()
    StepWrapper->>GeneratorStep: process(offset=batch.seq_no * batch_size)
    GeneratorStep->>GeneratorStep: yield (data, last_batch)
    GeneratorStep->>StepWrapper: return data, last_batch
    StepWrapper->>StepWrapper: batch.set_data([data])
    StepWrapper->>StepWrapper: batch.last_batch = last_batch
    StepWrapper->>OutputQueue: output_queue.put(batch)
    
    alt last_batch == False
        StepWrapper->>InputQueue: wait for next trigger
        Note over StepWrapper: Loop continues
    else last_batch == True
        Note over StepWrapper: Generator complete
    end
```

The generator execution loop is implemented in [src/distilabel/pipeline/step_wrapper.py:156-201](), where the `_generator_step_process_loop()` method handles the iterative data generation process.

**Sources:** [src/distilabel/pipeline/step_wrapper.py:156-201]()

### Non-Generator Step Execution

Regular processing steps consume batches from input queues and produce output batches:

```mermaid
sequenceDiagram
    participant InputQueue as "input_queue"
    participant StepWrapper as "_StepWrapper"
    participant Step
    participant OutputQueue as "output_queue"
    
    loop Until last_batch or stop signal
        InputQueue->>StepWrapper: batch = input_queue.get()
        
        alt batch.data_path exists
            StepWrapper->>StepWrapper: batch.read_batch_data_from_fs()
        end
        
        StepWrapper->>Step: process(batch.data)
        Step->>StepWrapper: processed_data
        StepWrapper->>StepWrapper: batch.set_data([processed_data])
        
        alt step.is_global and error occurs
            StepWrapper->>StepWrapper: raise _StepWrapperException
        else regular step and error occurs
            StepWrapper->>StepWrapper: impute_step_outputs()
            Note over StepWrapper: Continue with None values
        end
        
        StepWrapper->>OutputQueue: output_queue.put(batch)
    end
```

The non-generator execution loop is implemented in [src/distilabel/pipeline/step_wrapper.py:203-275](), with error handling that differs based on step characteristics.

**Sources:** [src/distilabel/pipeline/step_wrapper.py:203-275]()

## Batch Management and Data Flow

### Batch Lifecycle Management

The `_BatchManager` coordinates data flow between steps by managing batch creation, routing, and consumption:

```mermaid
graph TB
    subgraph "Batch Creation"
        StepData["_BatchManagerStep.data<br/>Dict[str, List[_Batch]]"]
        BatchBuilder["get_batch()<br/>• _ready_to_create_batch()<br/>• _get_data()<br/>• _update_offset()"]
        NewBatch["_Batch<br/>• seq_no<br/>• step_name<br/>• data<br/>• created_from"]
    end
    
    subgraph "Batch Routing"
        BatchManager["_BatchManager<br/>• get_batches_to_send()<br/>• set_last_batch_sent()"]
        InputQueues["Step Input Queues"]
        RoutingFunction["RoutingBatchFunction<br/>(optional)"]
    end
    
    subgraph "Batch Processing"
        StepWrapper["_StepWrapper"]
        ProcessedBatch["Processed _Batch"]
        OutputCollection["_WriteBuffer"]
    end
    
    StepData --> BatchBuilder
    BatchBuilder --> NewBatch
    NewBatch --> BatchManager
    BatchManager --> RoutingFunction
    RoutingFunction --> InputQueues
    BatchManager --> InputQueues
    InputQueues --> StepWrapper
    StepWrapper --> ProcessedBatch
    ProcessedBatch --> OutputCollection
    
    style BatchManager fill:#fff3e0
    style StepWrapper fill:#f3e5f5
```

**Sources:** [src/distilabel/pipeline/batch_manager.py:123-161](), [src/distilabel/pipeline/batch_manager.py:452-519]()

### Data Persistence and Filesystem Usage

For steps that require filesystem-based data passing (Global steps or when `use_fs_to_pass_data=True`), batches are serialized to storage:

```mermaid
sequenceDiagram
    participant Pipeline
    participant Batch as "_Batch"
    participant FileSystem as "fsspec"
    participant Storage as "Storage Backend"
    
    Pipeline->>Pipeline: _setup_fsspec(storage_parameters)
    Pipeline->>Batch: write_batch_data_to_fs(fs, path)
    Batch->>FileSystem: fs.makedirs(path.parent)
    Batch->>Storage: write batch.data to path/batch_{seq_no}.json
    Batch->>Batch: set data_path = path
    Note over Batch: Data replaced with file reference
    
    later Processing Step
    Batch->>Batch: read_batch_data_from_fs()
    Batch->>Storage: read from data_path
    Batch->>Batch: restore batch.data
```

The filesystem persistence is implemented in [src/distilabel/pipeline/batch.py]() (referenced but not provided) and configured through [src/distilabel/pipeline/base.py:639-672]().

**Sources:** [src/distilabel/pipeline/base.py:639-672](), [src/distilabel/pipeline/base.py:383-385]()

## Error Handling and Recovery

### Step Error Handling Strategy

The pipeline implements different error handling strategies based on step characteristics:

```mermaid
flowchart TD
    Error["Step Error Occurs"]
    
    Error --> StepType{Step Type?}
    
    StepType -->|Generator| GeneratorError["Log Error<br/>Stop Pipeline<br/>Raise Exception"]
    StepType -->|Global Step| GlobalError{Has Successors?}
    StepType -->|Regular Step| RegularError["Impute None Values<br/>Log Warning<br/>Continue Processing"]
    
    GlobalError -->|Yes| GlobalFail["Log Error<br/>Stop Pipeline<br/>Raise Exception"]
    GlobalError -->|No + Not Last Trophic| GlobalIgnore["Log Error<br/>Ignore Error<br/>Continue Pipeline"]
    
    GlobalFail --> PipelineStop["Pipeline Termination"]
    GeneratorError --> PipelineStop
    GlobalIgnore --> Continue["Pipeline Continues"]
    RegularError --> Continue
```

The error handling logic is implemented in [src/distilabel/pipeline/local.py:300-358]() and [src/distilabel/pipeline/step_wrapper.py:244-258]().

**Sources:** [src/distilabel/pipeline/local.py:300-358](), [src/distilabel/pipeline/step_wrapper.py:244-258]()

### Offline Batch Generation Recovery

For LLMs using offline batch generation, the pipeline supports pause-and-resume functionality:

```mermaid
sequenceDiagram
    participant Step
    participant StepWrapper as "_StepWrapper" 
    participant Pipeline
    participant Cache
    
    Step->>Step: LLM offline batch generation
    Step->>StepWrapper: DistilabelOfflineBatchGenerationNotFinishedException
    StepWrapper->>Pipeline: _StepWrapperException(data=batch_data)
    Pipeline->>Pipeline: _set_step_for_recovering_offline_batch_generation()
    Pipeline->>Cache: save recovery state
    Pipeline->>Pipeline: stop execution
    
    Note over Pipeline: User reruns pipeline later
    
    Pipeline->>Cache: load recovery state
    Pipeline->>Step: continue from saved state
```

**Sources:** [src/distilabel/pipeline/local.py:340-352](), [src/distilabel/pipeline/base.py:215-220]()

## Implementation Variants

### Local Pipeline (`Pipeline`)

The local implementation uses Python's `multiprocessing` module with a custom non-daemon process pool to allow nested process creation:

```mermaid
graph TB
    subgraph "Main Process"
        LocalPipeline["Pipeline"]
        Manager["mp.Manager()"]
        Pool["_NoDaemonPool"]
    end
    
    subgraph "Worker Processes"
        Process1["Process 1<br/>_StepWrapper.run()"]
        Process2["Process 2<br/>_StepWrapper.run()"]
        ProcessN["Process N<br/>_StepWrapper.run()"]
    end
    
    subgraph "Shared Resources"
        SharedQueues["Shared Queues<br/>manager.Queue()"]
        LogQueue["Log Queue<br/>mp.Queue()"]
    end
    
    LocalPipeline --> Manager
    LocalPipeline --> Pool
    Manager --> SharedQueues
    
    Pool --> Process1
    Pool --> Process2
    Pool --> ProcessN
    
    Process1 --> SharedQueues
    Process2 --> SharedQueues
    ProcessN --> SharedQueues
    
    Process1 --> LogQueue
    Process2 --> LogQueue
    ProcessN --> LogQueue
```

**Sources:** [src/distilabel/pipeline/local.py:77-109](), [src/distilabel/pipeline/local.py:224-241]()

### Ray Pipeline (`RayPipeline`)

The Ray implementation distributes step execution across a Ray cluster:

```mermaid
graph TB
    subgraph "Ray Head Node"
        RayPipeline["RayPipeline"]
        RayQueues["Ray Queue Actors"]
    end
    
    subgraph "Ray Worker Nodes"
        RayActor1["_StepWrapperRay Actor 1<br/>Resources: {cpus, gpus, memory}"]
        RayActor2["_StepWrapperRay Actor 2<br/>Resources: {cpus, gpus, memory}"]
        RayActorN["_StepWrapperRay Actor N<br/>Resources: {cpus, gpus, memory}"]
    end
    
    subgraph "Special Cases"
        PlacementGroup["vLLM Placement Group<br/>GPU bundle allocation"]
    end
    
    RayPipeline --> RayQueues
    RayPipeline --> RayActor1
    RayPipeline --> RayActor2
    RayPipeline --> RayActorN
    
    RayActor1 --> RayQueues
    RayActor2 --> RayQueues
    RayActorN --> RayQueues
    
    RayPipeline --> PlacementGroup
    PlacementGroup --> RayActor1
```

The Ray implementation creates remote actors for each step replica and uses Ray's resource management for GPU allocation, with special handling for vLLM steps that require placement groups.

**Sources:** [src/distilabel/pipeline/ray.py:259-334](), [src/distilabel/pipeline/ray.py:336-378]()

---

# Page: Batch Management

# Batch Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/batch_manager.py](src/distilabel/pipeline/batch_manager.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/pipeline/step_wrapper.py](src/distilabel/pipeline/step_wrapper.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/steps/reward_model.py](src/distilabel/steps/reward_model.py)
- [src/distilabel/utils/huggingface.py](src/distilabel/utils/huggingface.py)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/unit/models/image_generation/huggingface/test_inference_endpoints.py](tests/unit/models/image_generation/huggingface/test_inference_endpoints.py)
- [tests/unit/models/llms/huggingface/test_inference_endpoints.py](tests/unit/models/llms/huggingface/test_inference_endpoints.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_batch_manager.py](tests/unit/pipeline/test_batch_manager.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)

</details>



## Purpose and Scope

The Batch Management system controls data flow between steps in a distilabel pipeline. It accumulates outputs from predecessor steps, creates appropriately-sized batches for downstream steps, and ensures correct batch ordering and synchronization across the pipeline execution graph. This document covers the `_BatchManager` and `_BatchManagerStep` classes that implement these mechanisms.

For information about the overall pipeline execution model, see [Pipeline Execution and DAG](#3.2). For details on step-to-step data passing at the process level, see [Pipeline Types](#3.1).

## System Architecture

The batch management system operates at two levels: a global `_BatchManager` coordinates all batch operations across the pipeline, while individual `_BatchManagerStep` instances manage batch accumulation and creation for each step.

### Component Relationships

```mermaid
graph TB
    subgraph "Pipeline Layer"
        Pipeline["BasePipeline"]
        DAG["DAG"]
    end
    
    subgraph "Batch Management Layer"
        BatchManager["_BatchManager<br/>- _steps: Dict[str, _BatchManagerStep]<br/>- last_batch_received/sent<br/>- can_generate()"]
        
        BMS1["_BatchManagerStep<br/>step1<br/>- data: Dict[str, List[_Batch]]<br/>- input_batch_size<br/>- seq_no"]
        BMS2["_BatchManagerStep<br/>step2<br/>- accumulate: bool<br/>- convergence_step"]
        BMS3["_BatchManagerStep<br/>step3"]
    end
    
    subgraph "Data Layer"
        Batch1["_Batch<br/>seq_no=0<br/>step_name=step1<br/>data"]
        Batch2["_Batch<br/>seq_no=1<br/>step_name=step2"]
        Batch3["_Batch<br/>seq_no=0<br/>step_name=step3"]
    end
    
    Pipeline --> BatchManager
    DAG --> BatchManager
    
    BatchManager --> BMS1
    BatchManager --> BMS2
    BatchManager --> BMS3
    
    BMS1 -.manages.-> Batch1
    BMS2 -.manages.-> Batch2
    BMS3 -.manages.-> Batch3
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:40-100](), [src/distilabel/pipeline/batch_manager.py:131-200](), [src/distilabel/pipeline/base.py:146-148]()

## _Batch Data Structure

The `_Batch` class represents a unit of data flowing between steps. Each batch contains the actual data rows, metadata about its origin, and sequencing information.

| Attribute | Type | Purpose |
|-----------|------|---------|
| `seq_no` | `int` | Sequence number for ordering batches |
| `step_name` | `str` | Name of the step that produced this batch |
| `last_batch` | `bool` | Flag indicating this is the final batch from the step |
| `data` | `List[List[Dict[str, Any]]]` | Nested list of data rows (outer list = inputs from predecessors) |
| `size` | `int` | Number of rows in the batch |
| `accumulated` | `bool` | Whether this batch contains all accumulated data |
| `created_from` | `Dict[str, List[Tuple[int, int]]]` | Tracking info for convergence steps |
| `batch_routed_to` | `List[str]` | Steps this batch was routed to (for routing batch functions) |
| `data_path` | `str` | Optional filesystem path for large batches |

**Sources**: [src/distilabel/pipeline/batch.py:1-100]()

## _BatchManagerStep: Per-Step Batch Accumulation

Each step in the pipeline has a corresponding `_BatchManagerStep` instance that manages batch creation for that step. It accumulates incoming data from predecessor steps and creates batches according to the step's `input_batch_size` configuration.

### Key Attributes

```mermaid
classDiagram
    class _BatchManagerStep {
        +str step_name
        +bool accumulate
        +int input_batch_size
        +Dict[str, List[_Batch]] data
        +List[_Batch] built_batches
        +int seq_no
        +List[str] last_batch_received
        +bool convergence_step
        +add_batch(batch, prepend)
        +get_batch() _Batch
        +_get_seq_no() int
        +_is_convergence_step_batch_ready() bool
    }
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:40-100]()

### Batch Accumulation Logic

The `add_batch()` method accumulates data from predecessor steps:

1. **Data Storage**: Batches are stored in `data[predecessor_step_name]` and sorted by `seq_no` to maintain ordering
2. **Last Batch Tracking**: When a batch arrives with `last_batch=True`, the predecessor is added to `last_batch_received`
3. **Prepend Mode**: Batches can be prepended to `built_batches` for recovery scenarios where a batch was already created but not processed

**Sources**: [src/distilabel/pipeline/batch_manager.py:101-122]()

### Batch Creation Process

The `get_batch()` method creates new batches when sufficient data is available:

```mermaid
flowchart TD
    Start["get_batch() called"] --> CheckBuilt{"built_batches<br/>not empty?"}
    
    CheckBuilt -->|Yes| ReturnBuilt["Return first<br/>built_batch"]
    CheckBuilt -->|No| CheckData{"Check data<br/>availability"}
    
    CheckData --> CheckSeqNo{"All predecessors<br/>have expected<br/>seq_no?"}
    CheckSeqNo -->|No| ReturnNone["Return None"]
    
    CheckSeqNo -->|Yes| CheckConvergence{"convergence_step?"}
    CheckConvergence -->|Yes| CheckConvReady{"Convergence<br/>batch ready?"}
    CheckConvReady -->|No| ReturnNone
    CheckConvReady -->|Yes| CreateBatch
    
    CheckConvergence -->|No| CheckAccumulate{"accumulate?"}
    CheckAccumulate -->|Yes| CheckAllLast{"All last batches<br/>received?"}
    CheckAllLast -->|No| ReturnNone
    CheckAllLast -->|Yes| CreateAccumulated["Create batch with<br/>all accumulated data"]
    
    CheckAccumulate -->|No| CheckSize{"Enough rows for<br/>input_batch_size?"}
    CheckSize -->|No| CheckFinal{"All last batches<br/>received?"}
    CheckFinal -->|No| ReturnNone
    CheckFinal -->|Yes| CreateFinal["Create final batch<br/>with remaining data"]
    
    CheckSize -->|Yes| CreateBatch["Create batch of<br/>input_batch_size"]
    
    CreateBatch --> IncrementSeq["Increment seq_no"]
    CreateAccumulated --> IncrementSeq
    CreateFinal --> IncrementSeq
    IncrementSeq --> Return["Return new _Batch"]
    
    ReturnBuilt --> End
    Return --> End
    ReturnNone --> End
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:123-250]()

### Normal Step Batch Creation

For standard steps (non-accumulating, non-convergence):

1. Check if all predecessors have batches with the expected `seq_no`
2. Collect rows from each predecessor until reaching `input_batch_size`
3. Track the offset into each predecessor's batch (row index) via `step_offset`
4. When a predecessor batch is fully consumed, remove it from `data`
5. Create a `_Batch` with nested data structure: `[[rows_from_pred1], [rows_from_pred2], ...]`

**Sources**: [src/distilabel/pipeline/batch_manager.py:252-350]()

### Global Step Accumulation

Global steps (where `accumulate=True`) receive all data from predecessors before processing:

1. Wait until `last_batch_received` contains all predecessor step names
2. Collect all remaining data from all predecessors
3. Create a single batch with `accumulated=True` flag
4. Mark batch as `last_batch=True`

**Sources**: [src/distilabel/pipeline/batch_manager.py:350-400]()

## _BatchManager: Global Coordination

The `_BatchManager` orchestrates batch flow across all steps in the pipeline. It maintains a `_BatchManagerStep` for each step and provides the interface for the pipeline to register and retrieve batches.

### Core Data Structures

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_steps` | `Dict[str, _BatchManagerStep]` | Mapping of step names to their batch managers |
| `last_batch_received` | `Dict[str, Union[_Batch, None]]` | Last batch received by each step |
| `last_batch_sent` | `Dict[str, Union[_Batch, None]]` | Last batch sent to each step |
| `last_batch_flag_sent_to` | `List[str]` | Steps that have received the "last batch" sentinel |
| `received_batch_seq_nos` | `Dict[str, List[int]]` | Tracks received sequence numbers per step |

**Sources**: [src/distilabel/pipeline/batch_manager.py:131-180]()

### Initialization from DAG

The `_BatchManager` is constructed from the pipeline's DAG:

```python
# From src/distilabel/pipeline/batch_manager.py:430-500
@classmethod
def from_dag(cls, dag: DAG, ...) -> "_BatchManager":
    steps = {}
    for step_name in dag:
        step = dag.get_step(step_name)[STEP_ATTR_NAME]
        
        # Determine if step should accumulate (GlobalStep)
        accumulate = step.is_global
        
        # Get input_batch_size or batch_size
        input_batch_size = (
            step.input_batch_size if step.is_normal 
            else step.batch_size if step.is_generator
            else None
        )
        
        # Create data dict for each predecessor
        data = {pred: [] for pred in dag.get_step_predecessors(step_name)}
        
        # Check if convergence step
        convergence_step = dag.is_convergence_step(step_name)
        
        steps[step_name] = _BatchManagerStep(
            step_name=step_name,
            accumulate=accumulate,
            input_batch_size=input_batch_size,
            data=data,
            convergence_step=convergence_step,
            ...
        )
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:430-550]()

### Batch Registration Flow

When a step produces output, the pipeline calls `register_batch()`:

```mermaid
sequenceDiagram
    participant Step
    participant OutputQueue
    participant Pipeline
    participant BatchManager
    participant SuccessorBMS as _BatchManagerStep<br/>(successor)
    
    Step->>OutputQueue: Put batch
    OutputQueue->>Pipeline: Receive batch
    Pipeline->>BatchManager: register_batch(batch)
    
    BatchManager->>BatchManager: Update last_batch_received[step]
    
    loop For each successor
        BatchManager->>SuccessorBMS: add_batch(batch)
        SuccessorBMS->>SuccessorBMS: Accumulate in data[step_name]
    end
    
    Pipeline->>BatchManager: get_next_batches()
    
    loop For each step
        BatchManager->>SuccessorBMS: get_batch()
        alt Batch ready
            SuccessorBMS-->>BatchManager: Return _Batch
            BatchManager-->>Pipeline: Yield (step_name, batch)
        else Not ready
            SuccessorBMS-->>BatchManager: Return None
        end
    end
    
    Pipeline->>Step: Send batch to input_queue
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:550-620](), [src/distilabel/pipeline/base.py:1100-1200]()

### Batch Retrieval: get_next_batches()

The pipeline continuously calls `get_next_batches()` to get batches ready for processing:

```python
# Returns iterator of (step_name, batch) tuples
def get_next_batches(self) -> Iterable[Tuple[str, _Batch]]:
    """Get the next batches to be processed by the steps."""
    for step_name, batch_manager_step in self._steps.items():
        # Skip if step already received last batch flag
        if step_name in self.last_batch_flag_sent_to:
            continue
            
        # Try to get a batch
        if batch := batch_manager_step.get_batch():
            yield step_name, batch
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:620-650]()

### Can Generate Check

The `can_generate()` method determines if the batch manager can still produce batches:

```python
def can_generate(self) -> bool:
    """Check if there are still batches to be generated."""
    # True if any step hasn't received its last batch yet
    # OR if any step still has data/built_batches waiting
    for step_name, step in self._steps.items():
        if step_name not in self.last_batch_flag_sent_to:
            return True
        if step.data or step.built_batches:
            return True
    return False
```

This is used by the pipeline to determine when execution is complete.

**Sources**: [src/distilabel/pipeline/batch_manager.py:180-220]()

## Convergence Steps and Routed Batches

Convergence steps are steps that receive batches from multiple predecessors where those predecessors are receiving routed batches (from a routing batch function). This introduces special synchronization requirements.

### Convergence Step Mechanics

```mermaid
graph LR
    A["Step A<br/>seq_no=0"] --> RBF["routing_batch_function<br/>sample_n_steps(2)"]
    
    RBF --> B["Step B<br/>receives batch<br/>created_from={'A': [(0,5)]}"]
    RBF --> C["Step C<br/>receives batch<br/>created_from={'A': [(0,5)]}"]
    
    B --> D["Step D<br/>(convergence_step)"]
    C --> D
    
    D -.waits until.-> Sync["Both B and C batches<br/>from same A batch<br/>are available"]
```

**Key Properties**:
- `convergence_step=True` flag set by DAG validation
- Each batch tracks its origin via `created_from` attribute
- The `convergence_step_batches_consumed` dict tracks which original batches have been fully processed
- Batches must be processed in order of the original `created_from` sequence numbers

**Example from tests**:
```python
# Step D is a convergence step receiving from B and C,
# which both receive routed batches from A
batch_from_B = _Batch(
    seq_no=0,
    step_name="B",
    created_from={"A": [(0, 5)]}  # From A's batch 0, rows 0-5
)
batch_from_C = _Batch(
    seq_no=0, 
    step_name="C",
    created_from={"A": [(0, 5)]}  # From same A batch
)

# D's BatchManagerStep will only create a batch when both are available
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:400-450](), [tests/unit/pipeline/test_batch_manager.py:500-600]()

### Convergence Batch Creation Logic

```python
def _is_convergence_step_batch_ready(self) -> bool:
    """Check if a batch for a convergence step is ready."""
    # Get the created_from info from all predecessor batches
    created_from_info = self._get_created_from_for_batches()
    
    # Check if all predecessors have batches from the same original seq_no
    if not created_from_info:
        return False
        
    # Get the original step name (before routing)
    original_step = next(iter(created_from_info.values()))[0]
    
    # Get the seq_no from the original batch
    original_seq_no = ...
    
    # Check if this is the next expected seq_no
    if original_seq_no != self.next_expected_created_from_batch_seq_no:
        return False
        
    # All checks passed
    return True
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:450-500]()

## Batch Sequencing and Ordering

The batch manager maintains strict ordering through sequence numbers and offset tracking.

### Sequence Number Management

Each `_BatchManagerStep` maintains:
- `seq_no`: The sequence number for the next batch to be created (incremented after each `get_batch()`)
- `next_expected_seq_no`: Dict mapping each predecessor to `(expected_seq_no, current_seq_no)` tuples

**Sequence Number Flow**:
1. Generator steps start with `seq_no=0`
2. Each batch created increments the step's `seq_no`
3. Successor steps expect batches in sequence from each predecessor
4. If a predecessor's batch with `seq_no=5` arrives, but we're expecting `seq_no=4`, the batch is queued but not processed yet

**Sources**: [src/distilabel/pipeline/batch_manager.py:100-130]()

### Offset Tracking for Partial Batch Consumption

When a step's `input_batch_size` doesn't evenly divide the predecessor's batch sizes, the `step_offset` dict tracks partial consumption:

| Step | Batch Seq No | Offset | Meaning |
|------|-------------|---------|---------|
| step1 | 0 | 0 | No rows consumed from batch 0 yet |
| step1 | 0 | 3 | First 3 rows consumed, next read starts at row 3 |
| step1 | 1 | 0 | Batch 0 fully consumed, now reading from batch 1 |

**Example**:
```python
# step1 produces batches of 10 rows
# step2 has input_batch_size=7

# First get_batch() for step2:
# - Consumes rows 0-6 from step1's batch 0
# - step_offset["step1"] = (0, 7)  # batch 0, offset 7

# Second get_batch() for step2:
# - Consumes rows 7-9 from step1's batch 0 (3 rows)
# - Consumes rows 0-3 from step1's batch 1 (4 rows)
# - step_offset["step1"] = (1, 4)  # batch 1, offset 4
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:252-350]()

## Caching and Recovery

The batch manager supports caching to enable pipeline resumption after interruption.

### Cache Structure

The batch manager state is cached to `batch_manager.json`:

```json
{
  "steps": {
    "step_name": {
      "step_name": "step_name",
      "seq_no": 5,
      "last_batch_received": ["pred_step"],
      "step_offset": {"pred_step": [2, 10]},
      "data": { ... },
      "built_batches": [ ... ]
    }
  },
  "last_batch_received": { ... },
  "last_batch_sent": { ... }
}
```

Individual batch data for steps is cached separately to `steps_data/<step_name>/<seq_no>.json` files.

**Sources**: [src/distilabel/pipeline/batch_manager.py:650-750](), [src/distilabel/pipeline/base.py:860-879]()

### Loading from Cache

```python
@classmethod
def load_from_cache(
    cls, 
    dag: DAG,
    batch_manager_path: Path,
    steps_data_path: Path
) -> "_BatchManager":
    """Load the batch manager from cache."""
    # Read batch_manager.json
    data = read_json(batch_manager_path)
    
    # Reconstruct _BatchManagerStep instances
    for step_name, step_data in data["steps"].items():
        # Load cached batch data from files
        for batch_file in list_files_in_dir(steps_data_path / step_name):
            batch_data = read_json(batch_file)
            batch = _Batch.from_dict(batch_data)
            step.data[batch.step_name].append(batch)
```

**Sources**: [src/distilabel/pipeline/batch_manager.py:750-850]()

### Cache Invalidation

The caching system uses step signatures to detect when steps have changed:

```python
# If step signature changed, cache is invalid for that step
if batch_manager_step.step_signature != step.signature:
    # Clear cached data for this step
    batch_manager_step.data = {pred: [] for pred in predecessors}
    batch_manager_step.seq_no = 0
    batch_manager_step.step_offset = {}
```

This ensures that if a step's implementation changes, its cached data is discarded.

**Sources**: [src/distilabel/pipeline/batch_manager.py:850-900]()

## Integration with Pipeline Execution

### Pipeline Initialization

```python
# From BasePipeline.run()
def run(self, ...):
    # Load or create batch manager
    self._load_batch_manager(use_cache)
    
    # Setup write buffer
    self._setup_write_buffer(use_cache)
    
    # Request initial batches from generator steps
    self._request_initial_batches()
    
    # Run output queue loop
    self._run_output_queue_loop_in_thread()
```

**Sources**: [src/distilabel/pipeline/base.py:284-410]()

### Output Queue Processing Loop

```python
def _run_output_queue_loop(self):
    """Main loop that processes batches from steps."""
    while self._should_continue_processing():
        # Get batch from output queue
        batch = self._output_queue.get()
        
        # Register batch with batch manager
        self._register_batch(batch)
        
        # Get next batches ready to be processed
        for step_name, batch in self._batch_manager.get_next_batches():
            self._send_batch_to_step(batch)
            
        # Check if we should load next stage
        self._update_stage()
```

**Sources**: [src/distilabel/pipeline/base.py:1000-1100]()

### Batch Sending to Steps

```python
def _send_batch_to_step(self, batch: _Batch) -> None:
    """Send a batch to a step's input queue."""
    # Mark batch as sent
    self._batch_manager.set_last_batch_sent(batch)
    
    # Write to filesystem if needed (for GlobalStep or use_fs_to_pass_data)
    if step.is_global or self._use_fs_to_pass_data:
        batch.write_batch_data_to_fs(self._fs, self._storage_base_path)
    
    # Send to step via _send_to_step
    self._send_to_step(batch.step_name, batch)
```

**Sources**: [src/distilabel/pipeline/base.py:1200-1250]()

## Summary

The Batch Management system provides:

1. **Per-Step Accumulation**: `_BatchManagerStep` instances accumulate data from predecessors and create appropriately-sized batches
2. **Global Coordination**: `_BatchManager` orchestrates batch flow across all pipeline steps
3. **Ordering Guarantees**: Sequence numbers and offset tracking ensure batches are processed in the correct order
4. **Special Step Support**: Handles global steps (accumulation), convergence steps (synchronization), and routed batches
5. **Caching and Recovery**: Persists batch manager state to enable pipeline resumption
6. **Flow Control**: Determines when batches are ready and when pipeline execution is complete

The batch manager sits at the core of distilabel's pipeline execution, bridging the DAG's static structure with the dynamic flow of data through worker processes.

**Sources**: [src/distilabel/pipeline/batch_manager.py:1-900](), [src/distilabel/pipeline/base.py:146-148](), [src/distilabel/pipeline/base.py:860-1250]()

---

# Page: Caching and Recovery

# Caching and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [src/distilabel/utils/serialization.py](src/distilabel/utils/serialization.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)

</details>



This document explains distilabel's caching and recovery system, which enables pipelines to persist their execution state and resume from interruptions without reprocessing completed work. This is critical for long-running data generation pipelines that may be interrupted by system failures, resource constraints, or manual stops.

For information about pipeline execution itself, see [Pipeline Execution and DAG](#3.2). For batch processing mechanics, see [Batch Management](#3.3).

## Purpose and Scope

The caching system serves two primary functions:

1. **State Persistence**: Automatically saves pipeline configuration, batch manager state, and partial results during execution
2. **Resumption**: Enables pipelines to continue from their last successful state when re-run with `use_cache=True`

The system uses a two-level signature scheme: the **pipeline signature** (based on DAG structure) determines the cache directory, while the **aggregated steps signature** (based on step implementations) determines the execution subdirectory. This allows the same pipeline structure to have multiple cached executions with different step configurations.

## Cache Directory Structure

The cache is organized hierarchically to support multiple pipeline configurations and executions.

```mermaid
graph TD
    CacheDir["Cache Directory<br/>(DISTILABEL_CACHE_DIR or cache_dir param)"]
    PipelineName["Pipeline Name Directory<br/>e.g., 'my_pipeline'"]
    PipelineSig["Pipeline Signature Directory<br/>(hash of DAG structure)"]
    ExecDir["executions/"]
    StepsSig["Aggregated Steps Signature Directory<br/>(hash of step implementations)"]
    
    PipelineYAML["pipeline.yaml<br/>(Pipeline configuration)"]
    BatchManagerJSON["batch_manager.json<br/>(Batch processing state)"]
    DataDir["data/<br/>(Output datasets)"]
    BatchInputDir["batch_input_data/<br/>(Batch data when using fsspec)"]
    LogFile["pipeline.log<br/>(Execution logs)"]
    StagesFile["stages.json<br/>(Load stages status)"]
    StepsDataDir["steps_data/<br/>(Step-specific cached data)"]
    
    CacheDir --> PipelineName
    PipelineName --> PipelineSig
    PipelineSig --> ExecDir
    PipelineSig --> StepsDataDir
    ExecDir --> StepsSig
    StepsSig --> PipelineYAML
    StepsSig --> BatchManagerJSON
    StepsSig --> DataDir
    StepsSig --> BatchInputDir
    StepsSig --> LogFile
    StepsSig --> StagesFile
    
    style CacheDir fill:#e1f5ff
    style PipelineSig fill:#fff4e1
    style StepsSig fill:#ffe1f5
    style PipelineYAML fill:#e8f5e9
    style BatchManagerJSON fill:#e8f5e9
```

**Cache Directory Hierarchy**

Sources: [src/distilabel/pipeline/base.py:826-844]()

The `_cache_location` property in `BasePipeline` returns a `_CacheLocation` TypedDict containing paths to all cached artifacts:

| Cache Key | Path Pattern | Content |
|-----------|--------------|---------|
| `pipeline` | `{cache_dir}/{name}/{signature}/executions/{agg_sig}/pipeline.yaml` | Serialized pipeline configuration |
| `batch_manager` | `{cache_dir}/{name}/{signature}/executions/{agg_sig}/batch_manager.json` | Batch manager state for resumption |
| `steps_data` | `{cache_dir}/{name}/steps_data` | Step-specific cached data (shared across executions) |
| `data` | `{cache_dir}/{name}/{signature}/executions/{agg_sig}/data` | Output datasets from leaf steps |
| `batch_input_data` | `{cache_dir}/{name}/{signature}/executions/{agg_sig}/batch_input_data` | Batch data when using fsspec |
| `log_file` | `{cache_dir}/{name}/{signature}/executions/{agg_sig}/pipeline.log` | Execution logs |
| `stages_file` | `{cache_dir}/{name}/{signature}/executions/{agg_sig}/stages.json` | Load stages execution status |

Sources: [src/distilabel/pipeline/base.py:79-96](), [src/distilabel/pipeline/base.py:826-844]()

## Signature System

Distilabel uses a two-level signature system to determine cache validity.

```mermaid
graph LR
    subgraph "Pipeline Signature (Structure)"
        StepNames["Step Names<br/>['load_data', 'process', 'generate']"]
        Connections["Connections<br/>['load_data->process', 'process->generate']"]
        RoutingFuncs["Routing Batch Functions<br/>(type info if present)"]
        
        StepNames --> Hash1["SHA1 Hash"]
        Connections --> Hash1
        RoutingFuncs --> Hash1
        Hash1 --> PipelineSig["Pipeline Signature<br/>e.g., '3f2a9b4c...'"]
    end
    
    subgraph "Aggregated Steps Signature (Implementation)"
        Step1Sig["Step 1 Signature<br/>(step.signature)"]
        Step2Sig["Step 2 Signature<br/>(step.signature)"]
        Step3Sig["Step 3 Signature<br/>(step.signature)"]
        
        Step1Sig --> Hash2["SHA1 Hash"]
        Step2Sig --> Hash2
        Step3Sig --> Hash2
        Hash2 --> AggSig["Aggregated Steps Signature<br/>e.g., 'c9d8e7f6...'"]
    end
    
    PipelineSig --> CacheFolder["Cache Folder Path<br/>cache_dir/name/{pipeline_sig}/"]
    AggSig --> ExecFolder["Execution Folder Path<br/>cache_dir/name/{pipeline_sig}/executions/{agg_sig}/"]
```

**Signature Computation Flow**

Sources: [src/distilabel/pipeline/base.py:252-282](), [src/distilabel/pipeline/base.py:846-858]()

### Pipeline Signature

The **pipeline signature** is computed from the DAG structure and determines the main cache directory. It remains stable as long as the pipeline topology doesn't change.

**Computed from:**
- List of step names in the DAG
- Connection information (format: `"{from_step}-{to_step1}-{to_step2}-..."`)
- Routing batch function type information (if present)

**Implementation:** [src/distilabel/pipeline/base.py:252-282]()

```python
def signature(self) -> str:
    pipeline_dump = self.dump()["pipeline"]
    steps_names = list(self.dag)
    connections_info = [
        f"{c['from']}-{'-'.join(c['to'])}" for c in pipeline_dump["connections"]
    ]
    
    routing_batch_functions_info = []
    for function in pipeline_dump["routing_batch_functions"]:
        step = function["step"]
        routing_batch_function = self.dag.get_step(step)[
            constants.ROUTING_BATCH_FUNCTION_ATTR_NAME
        ]
        if type_info := routing_batch_function._get_type_info():
            step += f"-{type_info}"
        routing_batch_functions_info.append(step)
    
    return hashlib.sha1(
        ",".join(
            steps_names + connections_info + routing_batch_functions_info
        ).encode()
    ).hexdigest()
```

### Aggregated Steps Signature

The **aggregated steps signature** is computed from individual step signatures (which include step attributes and runtime parameters) and determines the execution subdirectory.

**Computed from:**
- Individual `signature` property of each step (includes step class and all attributes)
- Concatenated in DAG order

**Implementation:** [src/distilabel/pipeline/base.py:846-858]()

```python
def aggregated_steps_signature(self) -> str:
    signatures = []
    for step_name in self.dag:
        step: "_Step" = self.dag.get_step(step_name)[constants.STEP_ATTR_NAME]
        signatures.append(step.signature)
    return hashlib.sha1("".join(signatures).encode()).hexdigest()
```

Sources: [src/distilabel/pipeline/base.py:252-282](), [src/distilabel/pipeline/base.py:846-858](), [src/distilabel/mixins/signature.py]()

## Cache Persistence

The pipeline automatically saves state at strategic points during execution.

```mermaid
sequenceDiagram
    participant Pipeline
    participant Cache["_cache()"]
    participant FS["File System"]
    
    Note over Pipeline: Pipeline.run() called
    Pipeline->>Pipeline: _set_runtime_parameters()
    Pipeline->>Pipeline: _refresh_pipeline_from_cache()
    
    Note over Pipeline: During execution...
    Pipeline->>Cache: Save pipeline state
    Cache->>FS: pipeline.yaml
    Cache->>FS: batch_manager.json
    Cache->>FS: stages.json
    
    Note over Pipeline: After each batch processed
    Pipeline->>Cache: _cache()
    Cache->>FS: Updated batch_manager.json
    
    Note over Pipeline: On completion or stop
    Pipeline->>Cache: Final _cache()
    Cache->>FS: Final states
    Pipeline->>FS: data/ (Distiset outputs)
```

**Cache Persistence Points**

Sources: [src/distilabel/pipeline/base.py:860-878](), [src/distilabel/pipeline/base.py:880-889]()

### What Gets Cached

The `_cache()` method persists three types of state:

| Artifact | Format | Content | When Updated |
|----------|--------|---------|--------------|
| `pipeline.yaml` | YAML | Complete pipeline configuration with type info | Once at start, updated periodically |
| `batch_manager.json` | JSON | Batch processing state, sequences, queues | After each batch processed |
| `stages.json` | JSON | Current stage index, last batches per stage | When stages change |

**Implementation:** [src/distilabel/pipeline/base.py:860-878]()

The `_cache()` method is called:
- During `_refresh_pipeline_from_cache()` before execution starts [src/distilabel/pipeline/base.py:948-971]()
- Periodically during batch processing via `_handle_batch()` [src/distilabel/pipeline/base.py:1452-1480]()
- After batches are added back to the batch manager on stop [src/distilabel/pipeline/base.py:1328-1351]()

### Dry Run Mode

When `_dry_run=True`, caching is disabled [src/distilabel/pipeline/base.py:862-863](). This is used by the `dry_run()` method to test pipelines without persisting state.

Sources: [src/distilabel/pipeline/base.py:860-878](), [src/distilabel/pipeline/base.py:880-889](), [src/distilabel/pipeline/base.py:412-449]()

## Cache Loading and Recovery

When a pipeline runs with `use_cache=True` (the default), it attempts to load cached state.

```mermaid
graph TD
    Start["Pipeline.run(use_cache=True)"]
    SetParams["_set_runtime_parameters()<br/>Sets step runtime params"]
    RefreshCache["_refresh_pipeline_from_cache()<br/>Check for existing cache"]
    
    CheckCache{"Cache exists?"}
    LoadCache["Load cached pipeline<br/>from pipeline.yaml"]
    VerifyCache{"Pipeline<br/>signatures match?"}
    UseCache["Use cached pipeline"]
    BuildNew["Build new pipeline state"]
    
    LoadBatchMgr["_load_batch_manager(use_cache)"]
    CheckBMCache{"use_cache=True<br/>and cache exists?"}
    LoadBM["_BatchManager.load_from_cache()"]
    CreateBM["_BatchManager.from_dag()"]
    
    CheckCanGenerate{"batch_manager<br/>can_generate()?"}
    ReturnDistiset["Return Distiset from cache<br/>(execution already complete)"]
    ContinueExec["Continue execution<br/>from cached state"]
    
    Start --> SetParams
    SetParams --> RefreshCache
    RefreshCache --> CheckCache
    CheckCache -->|Yes| LoadCache
    CheckCache -->|No| BuildNew
    LoadCache --> VerifyCache
    VerifyCache -->|Match| UseCache
    VerifyCache -->|No match| BuildNew
    
    UseCache --> LoadBatchMgr
    BuildNew --> LoadBatchMgr
    
    LoadBatchMgr --> CheckBMCache
    CheckBMCache -->|Yes| LoadBM
    CheckBMCache -->|No| CreateBM
    
    LoadBM --> CheckCanGenerate
    CreateBM --> CheckCanGenerate
    
    CheckCanGenerate -->|No batches left| ReturnDistiset
    CheckCanGenerate -->|Batches remaining| ContinueExec
    
    style CheckCache fill:#fff4e1
    style CheckBMCache fill:#fff4e1
    style CheckCanGenerate fill:#ffe1f5
    style ReturnDistiset fill:#e8f5e9
```

**Cache Loading Decision Flow**

Sources: [src/distilabel/pipeline/base.py:284-410](), [src/distilabel/pipeline/base.py:905-935](), [src/distilabel/pipeline/base.py:937-983]()

### Pipeline Refresh from Cache

The `_refresh_pipeline_from_cache()` method checks if a cached pipeline exists and validates it [src/distilabel/pipeline/base.py:937-983]():

**Process:**
1. Computes current pipeline signature
2. Checks if `pipeline.yaml` exists at expected cache location
3. If found, loads the cached pipeline configuration
4. Compares the loaded pipeline's signature with current signature
5. If signatures match, the runtime parameters are already set from cache
6. Calls `_cache()` to ensure cache directory exists for new execution

**Key validation:** The pipeline must have the same `signature` property value to be considered compatible [src/distilabel/pipeline/base.py:964-966]().

### Batch Manager Loading

The `_load_batch_manager()` method handles resuming batch processing state [src/distilabel/pipeline/base.py:905-935]():

**When `use_cache=True`:**
- Calls `_BatchManager.load_from_cache()` [src/distilabel/pipeline/base.py:917-921]()
- Loads `batch_manager.json` and reconstructs:
  - Step batch sequences and queues
  - Last batch received/sent tracking
  - Built batches that were being processed
  - Received batch sequence numbers

**When `use_cache=False`:**
- Calls `_BatchManager.from_dag()` to create fresh state [src/distilabel/pipeline/base.py:923-927]()

### Early Return for Complete Executions

If the loaded batch manager cannot generate any batches (`can_generate()` returns `False`), the pipeline recognizes that execution was already completed [src/distilabel/pipeline/base.py:390-406]():

```python
if not self._batch_manager.can_generate():
    self._logger.info(
        "💾 Loaded batch manager from cache doesn't contain any remaining data."
        " Returning `Distiset` from cache data..."
    )
    distiset = create_distiset(
        data_dir=self._cache_location["data"],
        pipeline_path=self._cache_location["pipeline"],
        log_filename_path=self._cache_location["log_file"],
        enable_metadata=self._enable_metadata,
        dag=self.dag,
    )
    stop_logging()
    return distiset
```

This returns the cached `Distiset` without re-executing any steps.

### Load Stages Recovery

The `_load_stages_status()` method restores stage execution tracking [src/distilabel/pipeline/base.py:894-903]():

**Loads from `stages.json`:**
- `current_stage`: Which stage (load group) is currently executing
- `stages_last_batch`: List of last batches sent per stage for completion tracking

This enables the pipeline to resume at the correct stage when using load groups or sequential execution.

Sources: [src/distilabel/pipeline/base.py:284-410](), [src/distilabel/pipeline/base.py:894-935](), [src/distilabel/pipeline/base.py:937-983]()

## Special Recovery Cases

### Offline Batch Generation Recovery

Pipelines using LLMs with `use_offline_batch_generation=True` require special recovery handling because they submit jobs to external services and must wait for completion.

```mermaid
sequenceDiagram
    participant Pipeline
    participant Step["Task with LLM"]
    participant LLM["LLM (offline batch)"]
    participant Provider["External Provider"]
    
    Note over Pipeline: First run
    Pipeline->>Step: process(inputs)
    Step->>LLM: generate_outputs()
    LLM->>Provider: Submit batch jobs
    Provider-->>LLM: job_ids
    LLM-->>Step: Raise NotFinishedException
    Step-->>Pipeline: Propagate exception
    Pipeline->>Pipeline: _set_step_for_recovering_offline_batch_generation()
    Pipeline->>Pipeline: _cache() (save state)
    Pipeline->>Pipeline: _stop()
    Note over Pipeline: Pipeline exits
    
    Note over Pipeline: Later, second run with use_cache=True
    Pipeline->>Pipeline: Check _recover_offline_batch_generate_for_step
    Pipeline->>Step: Restore inputs for recovery
    Step->>LLM: Poll job status
    LLM->>Provider: Check jobs
    Provider-->>LLM: Results ready
    LLM-->>Step: Return generations
    Step-->>Pipeline: Continue processing
```

**Offline Batch Generation Recovery Flow**

Sources: [src/distilabel/pipeline/base.py:218-220](), [src/distilabel/pipeline/base.py:340-348](), [src/distilabel/pipeline/local.py:340-352]()

**Key components:**

1. **Exception Detection**: When a step raises `DistilabelOfflineBatchGenerationNotFinishedException`, the pipeline catches it in `_error_callback()` [src/distilabel/pipeline/local.py:340-352]()

2. **Recovery State Storage**: The pipeline stores the step name and input data in `_recover_offline_batch_generate_for_step` [src/distilabel/pipeline/base.py:218-220](), [src/distilabel/pipeline/base.py:1375-1390]()

3. **Resumption**: On the next run, `_handle_batch_on_recovery()` checks for this state and re-sends the inputs to the step [src/distilabel/pipeline/base.py:1392-1420]()

**Implementation:** [src/distilabel/pipeline/base.py:1375-1390]()

```python
def _set_step_for_recovering_offline_batch_generation(
    self, step: "_Step", data: List[List[Dict[str, Any]]]
) -> None:
    """Stores the step name and the data that was being processed so they can be
    restored when the pipeline is resumed..."""
    self._recover_offline_batch_generate_for_step = (step.name, data)
```

**Note:** Offline batch generation is not supported in `RayPipeline` and will raise a `DistilabelUserError` [src/distilabel/pipeline/ray.py:186-199]().

Sources: [src/distilabel/pipeline/base.py:218-220](), [src/distilabel/pipeline/base.py:1375-1420](), [src/distilabel/pipeline/local.py:340-352](), [src/distilabel/pipeline/ray.py:186-199]()

### Step-Level Caching

Individual steps can cache their own data in the `steps_data` directory, which is shared across all executions of the same pipeline structure [src/distilabel/pipeline/base.py:839]().

**Usage:** Steps pass `steps_data_path` to methods that need to cache step-specific data:
- `_BatchManager.cache()` [src/distilabel/pipeline/base.py:871-874]()
- `_BatchManager.register_batch()` [src/distilabel/pipeline/base.py:1651-1654]()

This allows steps to cache expensive computations (like embeddings or model outputs) that can be reused across different pipeline executions.

Sources: [src/distilabel/pipeline/base.py:826-844](), [src/distilabel/pipeline/base.py:860-878]()

## Cache Configuration

### Setting Cache Directory

The cache directory can be configured in three ways (in order of precedence):

1. **`cache_dir` parameter** when creating the pipeline:
   ```python
   Pipeline(name="my_pipeline", cache_dir="/path/to/cache")
   ```
   [src/distilabel/pipeline/base.py:198-199]()

2. **`DISTILABEL_CACHE_DIR` environment variable**:
   ```bash
   export DISTILABEL_CACHE_DIR=/path/to/cache
   ```
   [src/distilabel/pipeline/base.py:200-201]()

3. **Default location**: `constants.PIPELINES_CACHE_DIR` (typically `~/.cache/distilabel/pipelines`)
   [src/distilabel/pipeline/base.py:203]()

### Controlling Cache Usage

The `run()` method accepts a `use_cache` parameter:

```python
# Use cache (default)
pipeline.run(use_cache=True)

# Ignore cache and start fresh
pipeline.run(use_cache=False)
```

**When `use_cache=True`:**
- Loads pipeline configuration from cache if available
- Loads batch manager state to resume processing
- Returns early if execution was already complete
- New batches processed are cached incrementally

**When `use_cache=False`:**
- Ignores any existing cache
- Creates fresh pipeline state
- Still writes cache for the current execution (for future resumption)

Sources: [src/distilabel/pipeline/base.py:171-232](), [src/distilabel/pipeline/base.py:284-410]()

### Dry Run Mode

The `dry_run()` method disables caching entirely to allow testing pipeline logic without persisting state:

```python
pipeline.dry_run(batch_size=1)
```

This sets `_dry_run=True`, which causes `_cache()` to return early without saving [src/distilabel/pipeline/base.py:862-863]().

Sources: [src/distilabel/pipeline/base.py:412-449](), [src/distilabel/pipeline/base.py:860-878]()

## Testing Cache Behavior

The test suite includes comprehensive coverage of caching behavior:

| Test | Purpose | Source |
|------|---------|--------|
| `test_load_batch_manager` | Verifies batch manager loading with `use_cache` parameter | [tests/unit/pipeline/test_base.py:208-238]() |
| `test_pipeline_cached` | Validates pipeline can resume from cache | [tests/integration/test_pipe_simple.py:172-176]() |
| `test_set_step_for_recovering_offline_batch_generation` | Tests offline batch generation recovery state | [tests/unit/pipeline/test_base.py:340-347]() |
| `test_aggregated_steps_signature` | Ensures step signatures are deterministic | [tests/unit/pipeline/test_base.py:164-184]() |

Sources: [tests/unit/pipeline/test_base.py:208-347](), [tests/integration/test_pipe_simple.py:172-176]()

---

# Page: Ray Scaling

# Ray Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/sections/how_to_guides/advanced/scaling_with_ray.md](docs/sections/how_to_guides/advanced/scaling_with_ray.md)
- [scripts/install_dependencies.sh](scripts/install_dependencies.sh)
- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/integration/test_ray_pipeline.py](tests/integration/test_ray_pipeline.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/pipeline/test_ray.py](tests/unit/pipeline/test_ray.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)

</details>



This document covers distributed execution capabilities in distilabel using Ray for scaling pipelines across multiple machines and GPUs. The `RayPipeline` class extends the base `Pipeline` functionality to distribute steps as Ray Actors across a cluster, enabling transparent scaling from single-machine to multi-node execution.

For information about local pipeline execution, see [Pipeline Execution and DAG](#3.2). For caching and recovery mechanisms, see [Caching and Recovery](#3.4).

## RayPipeline Architecture

The `RayPipeline` class in [src/distilabel/pipeline/ray.py:39-40]() extends `BasePipeline` to distribute steps as Ray Actors across a cluster. Each step and its replicas become independent Ray Actors that communicate via `ray.util.queue.Queue` instances.

### Pipeline Conversion: Local to Ray

Title: Pipeline to RayPipeline Conversion

```mermaid
graph TB
    subgraph "Pipeline Class"
        Pipeline["Pipeline<br/>(src/distilabel/pipeline/local.py)"]
        RayMethod["ray() method<br/>line 114-145"]
        ConversionParams["ray_head_node_url<br/>ray_init_kwargs"]
    end
    
    subgraph "RayPipeline Class"
        RayPipeline["RayPipeline<br/>(src/distilabel/pipeline/ray.py)"]
        InitRay["_init_ray()<br/>line 201-220"]
        RayNodeIds["_ray_node_ids<br/>GPU tracking dict"]
    end
    
    subgraph "Shared State"
        DAG["dag: DAG<br/>Step connections"]
        CacheDir["cache_dir: Path"]
        Requirements["requirements: List[str]"]
    end
    
    Pipeline --> RayMethod
    RayMethod --> ConversionParams
    ConversionParams --> RayPipeline
    
    RayPipeline --> InitRay
    InitRay --> RayNodeIds
    
    DAG --> Pipeline
    DAG --> RayPipeline
    CacheDir --> Pipeline
    CacheDir --> RayPipeline
    Requirements --> Pipeline
    Requirements --> RayPipeline
```

**Sources**: [src/distilabel/pipeline/local.py:114-145](), [src/distilabel/pipeline/ray.py:39-73](), [src/distilabel/pipeline/ray.py:201-220]()

### Step Wrapping as Ray Actors

Title: _run_step Method and Ray Actor Creation

```mermaid
graph TB
    subgraph "_run_step Method"
        RunStep["_run_step(step, input_queue, replica)<br/>line 259-327"]
        CreateActor["@ray.remote decorator<br/>line 269"]
        StepWrapperRay["_StepWrapperRay class<br/>line 270-288"]
    end
    
    subgraph "Actor Configuration"
        ActorOptions["actor_options dict<br/>line 290-308"]
        ResourceAlloc["num_cpus, num_gpus<br/>memory, resources"]
        VLLMCheck["isinstance(step.llm, vLLM)<br/>line 294"]
        PlacementGroup["_create_vllm_placement_group<br/>line 295"]
    end
    
    subgraph "Ray Actor State"
        StepWrapper["_StepWrapper instance<br/>line 316-324"]
        LogQueue["log_queue: Queue[Any]"]
        IOQueues["input_queue, output_queue<br/>load_queue"]
    end
    
    RunStep --> CreateActor
    CreateActor --> StepWrapperRay
    StepWrapperRay --> ActorOptions
    
    ActorOptions --> ResourceAlloc
    ActorOptions --> VLLMCheck
    VLLMCheck --> PlacementGroup
    
    StepWrapperRay --> StepWrapper
    StepWrapper --> LogQueue
    StepWrapper --> IOQueues
```

**Sources**: [src/distilabel/pipeline/ray.py:259-327](), [src/distilabel/pipeline/local.py:277-298]()

### Ray Queue System

The `RayPipeline` uses `ray.util.queue.Queue` instead of `multiprocessing.Queue` for inter-actor communication:

| Component | Local Pipeline | RayPipeline |
|-----------|----------------|-------------|
| Queue Class | `multiprocessing.Manager.Queue` | `ray.util.queue.Queue` |
| Queue Creation | `QueueClass` property line 268-275 | `QueueClass` property line 238-242 |
| Input Queue | Per-step, managed by manager | Per-step, Ray actor line 244-257 |
| Output Queue | Shared across processes | Shared across actors line 153-154 |
| Load Queue | Tracks step load status | Tracks step load status line 156-157 |

**Sources**: [src/distilabel/pipeline/local.py:268-275](), [src/distilabel/pipeline/ray.py:238-257]()

## Resource Allocation and GPU Management

The `RayPipeline` tracks GPU availability per node and allocates resources according to step requirements defined in `StepResources`.

### GPU Tracking via _get_ray_gpus_per_node

Title: GPU Per Node Tracking

```mermaid
graph TB
    subgraph "_get_ray_gpus_per_node Method"
        Method["_get_ray_gpus_per_node()<br/>line 222-236"]
        RayNodes["ray.nodes()<br/>Cluster node list"]
        NodeIteration["for node in ray.nodes()"]
    end
    
    subgraph "Node Information"
        NodeID["node['NodeID']"]
        NodeResources["node['Resources']"]
        GPUCount["int(node['Resources'].get('GPU', 0))"]
    end
    
    subgraph "GPU Tracking Dict"
        RayNodeIds["_ray_node_ids: Dict[str, int]<br/>{node_id: num_gpus}"]
        Example["Example:<br/>{node1: 8, node2: 8, node3: 8, node4: 8}"]
    end
    
    Method --> RayNodes
    RayNodes --> NodeIteration
    NodeIteration --> NodeID
    NodeIteration --> NodeResources
    NodeResources --> GPUCount
    
    NodeID --> RayNodeIds
    GPUCount --> RayNodeIds
    RayNodeIds --> Example
```

**Sources**: [src/distilabel/pipeline/ray.py:222-236](), [tests/unit/pipeline/test_ray.py:73-76]()

### Resource Assignment in _run_step

When creating Ray actors for steps, resources are assigned based on `step.resources`:

```mermaid
graph LR
    subgraph "StepResources"
        Replicas["resources.replicas<br/>Number of actors"]
        CPUs["resources.cpus<br/>CPUs per actor"]
        GPUs["resources.gpus<br/>GPUs per actor"]
        Memory["resources.memory<br/>Memory per actor"]
        Custom["resources.resources<br/>Custom resources"]
    end
    
    subgraph "Actor Configuration"
        ActorOptions["actor_options = {<br/>'name': ...,<br/>'num_cpus': ...,<br/>'num_gpus': ...,<br/>'memory': ...,<br/>'resources': ...}"]
    end
    
    subgraph "Ray Actor Creation"
        RemoteDecorator["@ray.remote"]
        ActorClass["_StepWrapperRay class"]
        OptionsMethod[".options(**actor_options)"]
    end
    
    CPUs --> ActorOptions
    GPUs --> ActorOptions
    Memory --> ActorOptions
    Custom --> ActorOptions
    
    ActorOptions --> RemoteDecorator
    RemoteDecorator --> ActorClass
    ActorClass --> OptionsMethod
```

**Sources**: [src/distilabel/pipeline/ray.py:290-309](), [src/distilabel/steps/base.py:108-137]()

## vLLM Placement Groups

For steps using `vLLM` with multi-GPU requirements (`tensor_parallel_size` > 1), the `_create_vllm_placement_group` method creates Ray placement groups to reserve GPUs across nodes.

### Placement Group Creation Logic

Title: _create_vllm_placement_group Implementation

```mermaid
graph TB
    subgraph "Method Entry"
        Method["_create_vllm_placement_group(step)<br/>line 329-426"]
        VLLMCheck["isinstance(step.llm, vLLM)"]
        ExtraKwargs["step.llm.extra_kwargs"]
    end
    
    subgraph "Parallelism Parameters"
        TensorParallel["tensor_parallel_size<br/>GPUs per instance"]
        PipelineParallel["pipeline_parallel_size<br/>Pipeline stages"]
        TotalGPUs["total_num_gpus =<br/>tensor * pipeline"]
    end
    
    subgraph "GPU Allocation"
        AvailableGPUs["sum(_ray_node_ids.values())<br/>Total available GPUs"]
        Validation["if total_num_gpus > available:<br/>raise ValueError"]
        NodeSelection["Find node with enough GPUs"]
    end
    
    subgraph "Placement Group"
        BundleCreation["bundles = [{'GPU': tensor_parallel_size}]"]
        PlacementGroupCreate["ray.util.placement_group(bundles)<br/>strategy='STRICT_PACK'"]
        SchedulingStrategy["PlacementGroupSchedulingStrategy"]
    end
    
    subgraph "GPU Tracking Update"
        DecrementGPUs["_ray_node_ids[node_id] -= total_num_gpus"]
    end
    
    Method --> VLLMCheck
    VLLMCheck --> ExtraKwargs
    ExtraKwargs --> TensorParallel
    ExtraKwargs --> PipelineParallel
    TensorParallel --> TotalGPUs
    PipelineParallel --> TotalGPUs
    
    TotalGPUs --> AvailableGPUs
    AvailableGPUs --> Validation
    Validation --> NodeSelection
    
    NodeSelection --> BundleCreation
    BundleCreation --> PlacementGroupCreate
    PlacementGroupCreate --> SchedulingStrategy
    
    SchedulingStrategy --> DecrementGPUs
```

**Sources**: [src/distilabel/pipeline/ray.py:329-426](), [tests/unit/pipeline/test_ray.py:78-146]()

### vLLM Configuration Requirements

| Parameter | Location | Purpose |
|-----------|----------|---------|
| `tensor_parallel_size` | `vLLM.extra_kwargs` | Number of GPUs for tensor parallelism |
| `pipeline_parallel_size` | `vLLM.extra_kwargs` | Number of pipeline stages |
| `distributed_executor_backend` | Set automatically to `"ray"` | Uses Ray for distributed execution |
| `PlacementGroupSchedulingStrategy` | Created in placement group | Ensures co-location of vLLM actors |

**Sources**: [src/distilabel/pipeline/ray.py:329-426](), [docs/sections/how_to_guides/advanced/scaling_with_ray.md:227-248]()

## Installation and Python Version Compatibility

Ray scaling requires the `ray` extra dependency. Python 3.12 is not supported due to Ray compatibility constraints.

```bash
# Install distilabel with Ray support (Python 3.11 or earlier)
pip install distilabel[ray]
```

The test suite automatically skips Ray tests on Python 3.12:

| File | Mechanism | Implementation |
|------|-----------|----------------|
| `tests/conftest.py` | `pytest_collection_modifyitems` | Skips tests marked with `skip_python_versions` |
| `scripts/install_dependencies.sh` | Conditional installation | Lines 11-13: skips Ray on Python 3.12 |
| Test markers | `@pytest.mark.skip_python_versions(["3.12"])` | Applied to Ray test classes |

**Sources**: [scripts/install_dependencies.sh:11-13](), [tests/conftest.py:25-40](), [tests/unit/pipeline/test_ray.py:49-50]()

## Offline Batch Generation Validation

The `RayPipeline` prevents use of LLMs with `use_offline_batch_generation=True` because offline batch generation relies on filesystem-based state management incompatible with distributed execution.

### Validation in _check_no_llms_using_offline_batch_generation

Title: Offline Batch Generation Check

```mermaid
graph TB
    subgraph "Validation Method"
        Method["_check_no_llms_using_offline_batch_generation()<br/>line 186-199"]
        StepIteration["for step_name in self.dag"]
        GetStep["dag.get_step(step_name)[STEP_ATTR_NAME]"]
    end
    
    subgraph "LLM Check"
        HasLLM["hasattr(step, 'llm')"]
        UseOffline["step.llm.use_offline_batch_generation"]
        RaiseError["raise DistilabelUserError"]
    end
    
    subgraph "Error Information"
        ErrorMsg["'Step uses an LLM with<br/>offline batch generation'"]
        ErrorPage["page='sections/how_to_guides/<br/>advanced/offline-batch-generation'"]
    end
    
    Method --> StepIteration
    StepIteration --> GetStep
    GetStep --> HasLLM
    HasLLM --> UseOffline
    UseOffline --> RaiseError
    
    RaiseError --> ErrorMsg
    RaiseError --> ErrorPage
```

**Sources**: [src/distilabel/pipeline/ray.py:186-199](), [tests/unit/pipeline/test_ray.py:61-71]()

## Slurm and HPC Integration

Distilabel pipelines can run on HPC clusters managed by Slurm. The Slurm script starts a Ray cluster across allocated nodes, then submits the pipeline job.

### Slurm Script Structure

Title: Slurm-based Ray Cluster Setup

```mermaid
graph TB
    subgraph "SBATCH Directives"
        JobName["#SBATCH --job-name"]
        NodeCount["#SBATCH --nodes=2"]
        GPUsPerNode["#SBATCH --gpus-per-node=1"]
        Exclusive["#SBATCH --exclusive"]
        TimeLimit["#SBATCH --time=0:30:00"]
    end
    
    subgraph "Node Configuration"
        GetNodes["nodes=$(scontrol show hostnames)"]
        HeadNodeIP["head_node_ip=$(hostname --ip-address)"]
        Port["port=6379"]
        IPHead["ip_head=$head_node_ip:$port"]
    end
    
    subgraph "Ray Cluster Initialization"
        StartHead["srun ray start --head<br/>--node-ip-address=$head_node_ip<br/>--port=$port"]
        StartWorkers["for worker_node:<br/>srun ray start --address $ip_head"]
    end
    
    subgraph "Job Submission"
        RayJobSubmit["ray job submit<br/>--address http://localhost:8265<br/>--working-dir ray-pipeline"]
        PipelineExec["python pipeline.py"]
    end
    
    JobName --> NodeCount
    NodeCount --> GPUsPerNode
    GPUsPerNode --> Exclusive
    Exclusive --> TimeLimit
    
    TimeLimit --> GetNodes
    GetNodes --> HeadNodeIP
    HeadNodeIP --> Port
    Port --> IPHead
    
    IPHead --> StartHead
    StartHead --> StartWorkers
    
    StartWorkers --> RayJobSubmit
    RayJobSubmit --> PipelineExec
```

**Sources**: [docs/sections/how_to_guides/advanced/scaling_with_ray.md:145-224]()

### Key Slurm Configuration Parameters

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `--nodes` | Number of compute nodes | `--nodes=2` |
| `--gpus-per-node` | GPUs per node | `--gpus-per-node=1` |
| `--exclusive` | Exclusive node access | Required for Ray |
| `OUTLINES_CACHE_DIR` | Isolate cache per job | `/tmp/.outlines` |
| Ray temp dir | Per-job Ray temp directory | `/tmp/ray_tmp_${SLURM_JOB_ID}` |

**Sources**: [docs/sections/how_to_guides/advanced/scaling_with_ray.md:150-224]()

## Shared File System Requirements

`GlobalStep`s and pipelines with `use_fs_to_pass_data=True` require a shared filesystem accessible from all Ray cluster nodes. This is configured via the `storage_parameters` argument to `RayPipeline.run()`.

### File System Configuration

Title: Shared Storage Setup

```mermaid
graph TB
    subgraph "RayPipeline.run() Arguments"
        RunMethod["run(parameters, storage_parameters)<br/>line 79-184"]
        StorageParams["storage_parameters = {<br/>'path': 'file:///mnt/data'<br/>}"]
        UseFSFlag["use_fs_to_pass_data = True"]
    end
    
    subgraph "BasePipeline._setup_fsspec"
        SetupMethod["_setup_fsspec(storage_parameters)<br/>BasePipeline line 639-672"]
        FSCreation["self._fs = fsspec.filesystem(protocol)"]
        BasePath["self._storage_base_path = path"]
    end
    
    subgraph "Batch Data Transfer"
        WriteBatch["_Batch.write_batch_data_to_fs()"]
        FSSpec["fsspec AbstractFileSystem"]
        SharedPath["Shared path accessible<br/>to all nodes"]
    end
    
    RunMethod --> StorageParams
    RunMethod --> UseFSFlag
    StorageParams --> SetupMethod
    
    SetupMethod --> FSCreation
    SetupMethod --> BasePath
    
    FSCreation --> WriteBatch
    BasePath --> WriteBatch
    WriteBatch --> FSSpec
    FSSpec --> SharedPath
```

**Sources**: [src/distilabel/pipeline/ray.py:79-143](), [src/distilabel/pipeline/base.py:639-672](), [docs/sections/how_to_guides/advanced/scaling_with_ray.md:130-143]()

## Ray Jobs API and Pipeline Submission

The recommended execution method for Ray clusters is the Ray Jobs API, which handles code packaging, dependency installation, and job management.

### Job Submission Components

Title: Ray Job Submission Workflow

```mermaid
graph TB
    subgraph "Local Development"
        WorkingDir["Working Directory<br/>ray-pipeline/"]
        PipelineScript["pipeline.py<br/>Contains Pipeline code"]
        RuntimeEnv["runtime_env.yaml<br/>Dependencies and env vars"]
    end
    
    subgraph "ray job submit Command"
        JobSubmit["ray job submit"]
        AddressArg["--address http://localhost:8265"]
        WorkingDirArg["--working-dir ray-pipeline"]
        RuntimeEnvArg["--runtime-env runtime_env.yaml"]
        Command["-- python pipeline.py"]
    end
    
    subgraph "Ray Cluster Execution"
        HeadNode["Head Node"]
        CodeUpload["Upload working directory"]
        DepInstall["Install dependencies<br/>from runtime_env.yaml"]
        RunPipeline["Execute pipeline.py"]
    end
    
    subgraph "Pipeline Execution"
        PipelineInit["Pipeline or RayPipeline<br/>initialization"]
        RunMethod["pipeline.run(parameters)"]
        ActorCreation["Create Ray Actors<br/>for steps"]
        DataProcessing["Process batches"]
        DistisetCreation["Create Distiset"]
    end
    
    WorkingDir --> PipelineScript
    WorkingDir --> RuntimeEnv
    
    PipelineScript --> JobSubmit
    RuntimeEnv --> JobSubmit
    JobSubmit --> AddressArg
    JobSubmit --> WorkingDirArg
    JobSubmit --> RuntimeEnvArg
    JobSubmit --> Command
    
    Command --> HeadNode
    HeadNode --> CodeUpload
    CodeUpload --> DepInstall
    DepInstall --> RunPipeline
    
    RunPipeline --> PipelineInit
    PipelineInit --> RunMethod
    RunMethod --> ActorCreation
    ActorCreation --> DataProcessing
    DataProcessing --> DistisetCreation
```

**Sources**: [docs/sections/how_to_guides/advanced/scaling_with_ray.md:90-128]()

### runtime_env.yaml Structure

The `runtime_env.yaml` file specifies dependencies and environment variables:

```yaml
pip:
  - distilabel[ray,vllm] >= 1.3.0
env_vars:
  HF_TOKEN: <YOUR_HF_TOKEN>
```

**Sources**: [docs/sections/how_to_guides/advanced/scaling_with_ray.md:111-116]()

## Testing and Validation

The Ray scaling implementation includes comprehensive testing infrastructure:

### Test Infrastructure

| Test Type | Purpose | Key Components |
|-----------|---------|----------------|
| Unit Tests | Core functionality validation | `RayPipeline` class testing |
| Integration Tests | End-to-end pipeline execution | Multi-step pipeline validation |
| Cluster Tests | Ray cluster setup and teardown | Mock cluster with multiple nodes |
| Resource Tests | GPU allocation and placement groups | vLLM placement group validation |

**Sources**: [tests/unit/pipeline/test_ray.py:28-47](), [tests/integration/test_ray_pipeline.py:152-181]()

### Offline Batch Generation Validation

The system includes validation to prevent incompatible LLM configurations:

```mermaid
graph LR
    StepValidation["Step Validation"]
    LLMCheck["LLM Configuration<br/>Check"]
    OfflineBatch["use_offline_batch_generation<br/>Detection"]
    ErrorRaise["DistilabelUserError<br/>Exception"]
    
    StepValidation --> LLMCheck
    LLMCheck --> OfflineBatch
    OfflineBatch --> ErrorRaise
```

**Sources**: [tests/unit/pipeline/test_ray.py:61-71]()

---

# Page: Pipeline Templates

# Pipeline Templates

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



Pipeline templates provide pre-configured, high-level abstractions for common AI feedback and synthetic data generation workflows. They offer simplified interfaces for users who want to quickly get started with standard tasks without manually configuring individual pipeline components.

For information about the core pipeline architecture and custom pipeline creation, see [Pipeline Types](#3.1) and [Pipeline Execution](#3.2).

## Overview

Pipeline templates are factory classes that encapsulate common pipeline patterns and configurations. They abstract away the complexity of manually connecting steps, tasks, and LLMs by providing purpose-built interfaces for specific use cases. Templates handle the pipeline construction internally while exposing only the essential parameters users need to customize.

The template system bridges the gap between the flexible but complex core pipeline API and the need for quick, standardized workflows. Users can instantiate a template with minimal configuration and immediately start generating data.

```mermaid
graph TB
    subgraph "User Interface"
        UT["User Code"]
        TP["Template Parameters"]
    end
    
    subgraph "Template Layer"
        IRP["InstructionResponsePipeline"]
        FT["Future Templates"]
    end
    
    subgraph "Core Pipeline System"
        P["Pipeline"]
        MG["MagpieGenerator"]
        LLM["LLM"]
    end
    
    subgraph "Output"
        DS["Distiset"]
    end
    
    UT --> TP
    TP --> IRP
    IRP --> P
    IRP --> MG
    IRP --> LLM
    P --> DS
    MG --> DS
```

**Template Architecture Overview**

Sources: [src/distilabel/pipeline/templates/instruction.py:25-129](), [src/distilabel/pipeline/__init__.py:21-23]()

## Available Templates

### InstructionResponsePipeline

The `InstructionResponsePipeline` is currently the primary template available in distilabel. It generates instruction-response pairs for supervised fine-tuning tasks using the Magpie approach.

#### Key Features

- **Automated Pipeline Construction**: Internally creates a `Pipeline` with `MagpieGenerator`
- **LLM Integration**: Configurable LLM with sensible defaults (`meta-llama/Meta-Llama-3.1-8B-Instruct`)
- **Conversation Support**: Supports single-turn and multi-turn conversations
- **Customizable System Prompts**: Allows domain-specific instruction generation

#### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `llm` | `LLM` | `InferenceEndpointsLLM` | Language model for generation |
| `system_prompt` | `str` | `"You are a creative AI Assistant writer."` | System prompt for instruction generation |
| `hf_token` | `str` | `None` | HuggingFace API token |
| `n_turns` | `int` | `1` | Number of conversation turns |
| `num_rows` | `int` | `10` | Number of instruction-response pairs to generate |
| `batch_size` | `int` | `1` | Batch size for processing |

```mermaid
graph LR
    subgraph "InstructionResponsePipeline"
        Init["__init__()"]
        Build["_get_magpie_pipeline()"]
        Run["run()"]
    end
    
    subgraph "Internal Components"
        Pipe["Pipeline(name='sft')"]
        Magpie["MagpieGenerator"]
        IELLM["InferenceEndpointsLLM"]
    end
    
    Init --> Build
    Build --> Pipe
    Build --> Magpie
    Init --> IELLM
    Run --> Pipe
    Pipe --> Distiset["Distiset"]
```

**InstructionResponsePipeline Internal Structure**

Sources: [src/distilabel/pipeline/templates/instruction.py:67-121]()

## Usage Patterns

### Basic Usage

The simplest way to use a pipeline template is with default parameters:

```python
from distilabel.pipeline import InstructionResponsePipeline

pipeline = InstructionResponsePipeline()
dataset = pipeline.run()
```

This creates a pipeline using the default LLM and generates 10 instruction-response pairs with a generic system prompt.

### Advanced Configuration

Templates support extensive customization through their constructor parameters:

```python
from distilabel.pipeline import InstructionResponsePipeline
from distilabel.models import InferenceEndpointsLLM

pipeline = InstructionResponsePipeline(
    system_prompt="You are a creative AI Assistant for writing science fiction.",
    llm=InferenceEndpointsLLM(
        model_id="meta-llama/Meta-Llama-3.2-3B-Instruct",
        tokenizer_id="meta-llama/Meta-Llama-3.2-3B-Instruct",
        generation_kwargs={"max_new_tokens": 512, "temperature": 0.7},
    ),
    num_rows=500,
    batch_size=2,
    n_turns=2,
)
```

Sources: [docs/sections/getting_started/quickstart.md:36-42](), [src/distilabel/pipeline/templates/instruction.py:48-64]()

### Output Structure

Templates return `Distiset` objects containing the generated data. The output columns depend on the configuration:

- **Single-turn conversations** (`n_turns=1`): `["instruction", "response", "model_name"]`
- **Multi-turn conversations** (`n_turns>1`): `["instruction", "conversation", "model_name"]`

Sources: [src/distilabel/pipeline/templates/instruction.py:123-128]()

## Implementation Architecture

### Template Base Pattern

Pipeline templates follow a consistent architectural pattern:

```mermaid
classDiagram
    class InstructionResponsePipeline {
        -LLM llm
        -Pipeline pipeline
        +__init__(llm, system_prompt, hf_token, n_turns, num_rows, batch_size)
        +run(**kwargs) Distiset
        -_get_magpie_pipeline(system_prompt, n_turns, num_rows, batch_size) Pipeline
        -_get_output_columns(n_turns) list
    }
    
    class Pipeline {
        +run(**kwargs) Distiset
    }
    
    class MagpieGenerator {
        +llm: LLM
        +n_turns: int
        +num_rows: int
        +batch_size: int
        +system_prompt: str
    }
    
    class InferenceEndpointsLLM {
        +model_id: str
        +tokenizer_id: str
        +generation_kwargs: dict
    }
    
    InstructionResponsePipeline --> Pipeline
    InstructionResponsePipeline --> InferenceEndpointsLLM
    Pipeline --> MagpieGenerator
    MagpieGenerator --> InferenceEndpointsLLM
```

**Template Class Relationships**

### Internal Pipeline Construction

The template constructs its internal pipeline using the context manager pattern:

```python
def _get_magpie_pipeline(self, system_prompt: str, n_turns: int, 
                        num_rows: int, batch_size: int) -> Pipeline:
    with Pipeline(name="sft") as pipeline:
        MagpieGenerator(
            llm=self.llm,
            n_turns=n_turns,
            num_rows=num_rows,
            batch_size=batch_size,
            system_prompt=system_prompt,
        )
    return pipeline
```

This approach leverages the same pipeline construction mechanisms used for custom pipelines, ensuring consistency with the core system.

Sources: [src/distilabel/pipeline/templates/instruction.py:108-121]()

## Integration with Core Pipeline System

Templates are designed to be compatible with the broader distilabel ecosystem:

### Export and Import

Templates maintain compatibility with pipeline serialization:

```mermaid
graph LR
    subgraph "Template Usage"
        T["InstructionResponsePipeline"]
        R["run()"]
    end
    
    subgraph "Core Pipeline Methods"
        IP["Internal Pipeline"]
        S["save()"]
        L["load()"]
    end
    
    subgraph "Ecosystem Integration"
        DS["Distiset"]
        HF["push_to_hub()"]
        Cache["Cache System"]
    end
    
    T --> R
    R --> IP
    IP --> S
    IP --> L
    R --> DS
    DS --> HF
    IP --> Cache
```

**Template Integration with Pipeline Ecosystem**

### Extensibility

The template system is designed for easy extension. New templates can be added by:

1. Creating a new class in `src/distilabel/pipeline/templates/`
2. Implementing the template pattern with `__init__()` and `run()` methods
3. Adding the template to `src/distilabel/pipeline/templates/__init__.py`
4. Exporting through `src/distilabel/pipeline/__init__.py`

Sources: [src/distilabel/pipeline/templates/__init__.py:15](), [src/distilabel/pipeline/__init__.py:21-23]()

## Relationship to Manual Pipeline Creation

Pipeline templates complement rather than replace manual pipeline creation. They serve different use cases:

| Approach | Use Case | Flexibility | Setup Time |
|----------|----------|-------------|------------|
| **Templates** | Standard workflows, quick prototyping | Limited to template parameters | Minimal |
| **Manual Pipelines** | Custom workflows, complex logic | Full control over pipeline graph | More involved |

Users often start with templates for rapid prototyping and migrate to manual pipeline creation when they need greater customization or non-standard workflow patterns.

Sources: [docs/sections/getting_started/quickstart.md:31-46](), [docs/sections/how_to_guides/basic/pipeline/index.md:8-13]()

---

# Page: Steps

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

# Page: Step Types

# Step Types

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



This document covers the different types of steps available in the distilabel framework and their specific characteristics and use cases. Steps are the fundamental processing units that define the logic executed within pipelines. For information about the base step architecture and common functionality, see [Steps](#4). For details about data loading generator steps, see [Data Loading Steps](#4.2).

## Step Type Hierarchy

The distilabel framework provides several specialized step types, each designed for specific data processing patterns. All steps inherit from a common base but differ in their execution behavior, input requirements, and intended use cases.

```mermaid
graph TB
    _Step["_Step<br/>(Abstract Base)"]
    
    Step["Step<br/>(Regular Processing)"]
    GeneratorStep["GeneratorStep<br/>(Data Generation)"]
    GlobalStep["GlobalStep<br/>(Global Processing)"]
    
    Task["Task<br/>(LLM Processing)"]
    GeneratorTask["GeneratorTask<br/>(LLM Generation)"]
    ImageTask["ImageTask<br/>(Image Processing)"]
    
    _Step --> Step
    _Step --> GeneratorStep
    Step --> GlobalStep
    Step --> Task
    GeneratorStep --> GeneratorTask
    Task --> ImageTask
    
    subgraph "Regular Steps"
        Step
        GlobalStep
    end
    
    subgraph "Generator Steps"
        GeneratorStep
        GeneratorTask
    end
    
    subgraph "LLM-Powered Steps"
        Task
        GeneratorTask
        ImageTask
    end
```

Sources: [src/distilabel/steps/base.py:139-831](), [src/distilabel/steps/tasks/__init__.py:19]()

## Regular Steps

Regular steps are the most common type of processing unit in distilabel pipelines. They receive input data from previous steps, process it, and produce output data for subsequent steps.

### Step Class

The `Step` class defines the standard processing pattern where:
- Input data arrives in batches from upstream steps
- The `process` method transforms the data
- Output is yielded for downstream steps

```mermaid
graph LR
    Input["Input Batch<br/>List[Dict[str, Any]]"]
    Process["process()<br/>method"]
    Output["Output Batch<br/>List[Dict[str, Any]]"]
    
    Input --> Process
    Process --> Output
```

**Key Characteristics:**
- Requires `inputs` property defining expected input columns
- Requires `outputs` property defining produced output columns  
- `input_batch_size` controls batch size for processing
- Supports input/output column mappings

**Example Step Types:**
- Column manipulation steps (`KeepColumns`, `GroupColumns`, `MergeColumns`)
- Filtering steps (`DeitaFiltering`, `EmbeddingDedup`)
- Formatting steps (`ConversationTemplate`, `FormatChatGenerationSFT`)

Sources: [src/distilabel/steps/base.py:616-752](), [src/distilabel/steps/__init__.py:27-31]()

### GlobalStep Class

Global steps process all available data at once rather than in batches. They are useful for operations that require access to the complete dataset.

```mermaid
graph LR
    AllData["All Dataset Data<br/>List[Dict[str, Any]]"]
    GlobalProcess["process()<br/>(all data)"]
    GlobalOutput["Global Output<br/>List[Dict[str, Any]]"]
    
    AllData --> GlobalProcess
    GlobalProcess --> GlobalOutput
```

**Key Characteristics:**
- Inherits from `Step` but processes all data simultaneously
- No `input_batch_size` limitation
- Useful for aggregations, model training, global statistics

**Example Use Cases:**
- Dataset-wide statistics calculation
- Model training that requires full dataset
- Global deduplication operations

Sources: [src/distilabel/steps/base.py:817-831]()

## Generator Steps

Generator steps create new data without requiring input from previous steps. They serve as data sources for pipelines.

### GeneratorStep Class

The `GeneratorStep` class implements the data generation pattern:

```mermaid
graph LR
    Generator["GeneratorStep"]
    Batch1["Batch 1<br/>(batch_size rows)"]
    Batch2["Batch 2<br/>(batch_size rows)"]
    BatchN["Batch N<br/>(final batch)"]
    
    Generator --> Batch1
    Generator --> Batch2
    Generator --> BatchN
```

**Key Characteristics:**
- No input requirements (`inputs` returns empty list)
- `batch_size` controls generated batch size
- `process(offset)` method generates data with offset tracking
- Returns tuple of `(data, last_batch)` indicating completion

**Generator Execution Pattern:**
The framework calls `process()` with incrementing offsets until `last_batch=True`:

```mermaid
sequenceDiagram
    participant Pipeline
    participant Generator as "GeneratorStep"
    
    Pipeline->>Generator: process(offset=0)
    Generator-->>Pipeline: (batch_data, False)
    
    Pipeline->>Generator: process(offset=50)  
    Generator-->>Pipeline: (batch_data, False)
    
    Pipeline->>Generator: process(offset=100)
    Generator-->>Pipeline: (batch_data, True)
```

Sources: [src/distilabel/steps/base.py:754-815]()

## LLM-Powered Steps

LLM-powered steps integrate language models for advanced text processing tasks. These steps are defined in the tasks module and extend the base step functionality with LLM capabilities.

### Task Class

The `Task` class provides LLM integration for processing steps:

**Key Characteristics:**
- Inherits from `Step` with added LLM functionality
- Integrates with various LLM providers (OpenAI, Anthropic, HuggingFace, etc.)
- Supports structured output generation
- Handles prompt templating and response processing

### GeneratorTask Class  

The `GeneratorTask` class combines data generation with LLM capabilities:

**Key Characteristics:**
- Inherits from `GeneratorStep` with LLM integration
- Generates synthetic data using language models
- Common for instruction generation, conversation creation

### ImageTask Class

The `ImageTask` class handles image-related processing:

**Key Characteristics:**
- Specialized for image input/output operations
- Integrates with vision-language models
- Supports image generation and analysis tasks

Sources: [src/distilabel/steps/tasks/__init__.py:19]()

## Step Execution Patterns

Different step types follow distinct execution patterns within pipelines:

```mermaid
graph TD
    Start["Pipeline Start"]
    
    GenCheck{"Generator Step?"}
    GlobalCheck{"Global Step?"}
    TaskCheck{"Task Step?"}
    
    GenExec["Execute with offset tracking<br/>GeneratorStep.process(offset)"]
    GlobalExec["Execute with all data<br/>GlobalStep.process(all_data)"]
    TaskExec["Execute with LLM<br/>Task.process(batch)"]
    RegularExec["Execute with batch<br/>Step.process(batch)"]
    
    Start --> GenCheck
    GenCheck -->|Yes| GenExec
    GenCheck -->|No| GlobalCheck
    GlobalCheck -->|Yes| GlobalExec
    GlobalCheck -->|No| TaskCheck
    TaskCheck -->|Yes| TaskExec
    TaskCheck -->|No| RegularExec
```

**Batch Processing Flow:**
- **Regular Steps**: Process `input_batch_size` rows at a time
- **Generator Steps**: Generate `batch_size` rows per iteration  
- **Global Steps**: Process entire dataset in single operation
- **Tasks**: Process batches with LLM integration and possible retries

Sources: [src/distilabel/steps/base.py:369-394]()

## Step Type Detection

The framework provides built-in methods to identify step types at runtime:

| Property | Returns | Description |
|----------|---------|-------------|
| `is_generator` | `bool` | `True` if step is a `GeneratorStep` |
| `is_global` | `bool` | `True` if step is a `GlobalStep` |  
| `is_normal` | `bool` | `True` if step is regular (not generator/global) |

```mermaid
graph LR
    StepInstance["Step Instance"]
    
    IsGen["is_generator"]
    IsGlobal["is_global"] 
    IsNormal["is_normal"]
    
    StepInstance --> IsGen
    StepInstance --> IsGlobal
    StepInstance --> IsNormal
    
    IsGen --> GenResult["isinstance(self, GeneratorStep)"]
    IsGlobal --> GlobalResult["isinstance(self, GlobalStep)"]
    IsNormal --> NormalResult["not generator and not global"]
```

This type detection enables the pipeline execution engine to route steps through appropriate processing paths and apply correct execution patterns.

Sources: [src/distilabel/steps/base.py:369-394]()

---

# Page: Data Loading Steps

# Data Loading Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/generators/huggingface.py](src/distilabel/steps/generators/huggingface.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/unit/cli/test_pipeline.yaml](tests/unit/cli/test_pipeline.yaml)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/generators/sample_functions.jsonl](tests/unit/steps/generators/sample_functions.jsonl)
- [tests/unit/steps/generators/test_data.py](tests/unit/steps/generators/test_data.py)
- [tests/unit/steps/generators/test_huggingface.py](tests/unit/steps/generators/test_huggingface.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)

</details>



Data loading steps are specialized `GeneratorStep` implementations that serve as the entry points for distilabel pipelines. They are responsible for loading data from various sources and feeding it into the pipeline processing workflow. This document covers the available data loading implementations and their configuration options.

For information about the broader step ecosystem and step types, see [Step Types](#4.1). For details about task-specific data processing, see [Tasks](#5).

## Overview

Data loading steps in distilabel inherit from the `GeneratorStep` base class and provide the initial data source for pipeline execution. These steps implement the generator pattern, yielding batches of data that flow through the pipeline DAG to subsequent processing steps.

```mermaid
graph TB
    GeneratorStep["GeneratorStep<br/>(Base Class)"]
    
    LoadDataFromHub["LoadDataFromHub<br/>• HuggingFace Hub datasets<br/>• Remote repositories<br/>• Streaming support"]
    
    LoadDataFromFileSystem["LoadDataFromFileSystem<br/>• Local/cloud file systems<br/>• Multiple file formats<br/>• Glob patterns"]
    
    LoadDataFromDisk["LoadDataFromDisk<br/>• Previously saved datasets<br/>• Distiset support<br/>• Local/cloud storage"]
    
    LoadDataFromDicts["LoadDataFromDicts<br/>• In-memory data<br/>• Python dictionaries<br/>• Direct data injection"]
    
    GeneratorStep --> LoadDataFromHub
    LoadDataFromHub --> LoadDataFromFileSystem
    LoadDataFromHub --> LoadDataFromDisk
    GeneratorStep --> LoadDataFromDicts
    
    subgraph "Data Sources"
        HFHub["Hugging Face Hub"]
        FileSystem["File Systems<br/>Local, S3, GCS"]
        SavedDatasets["Saved Datasets<br/>HF Format, Distiset"]
        Memory["In-Memory Data<br/>Python Objects"]
    end
    
    LoadDataFromHub --> HFHub
    LoadDataFromFileSystem --> FileSystem
    LoadDataFromDisk --> SavedDatasets
    LoadDataFromDicts --> Memory
```

**Sources:** [src/distilabel/steps/generators/huggingface.py:60-615](), [tests/unit/steps/generators/test_huggingface.py:25-29](), [tests/unit/steps/generators/test_data.py:17]()

## Class Hierarchy and Inheritance

The data loading steps follow a hierarchical inheritance pattern that promotes code reuse while enabling specialized functionality for different data sources.

```mermaid
classDiagram
    class GeneratorStep {
        <<abstract>>
        +load() void
        +process(offset: int) GeneratorStepOutput
        +outputs: List[str]
        +batch_size: int
    }
    
    class LoadDataFromHub {
        +repo_id: str
        +split: str
        +config: Optional[str]
        +streaming: bool
        +num_examples: Optional[int]
        +_dataset: Union[Dataset, IterableDataset]
        +load() void
        +process(offset: int) GeneratorStepOutput
        +_transform_batch(batch: Dict) List[Dict]
        +_get_dataset_num_examples() int
        +_get_dataset_columns() List[str]
    }
    
    class LoadDataFromFileSystem {
        +data_files: Union[str, Path]
        +filetype: Optional[str]
        +storage_options: Optional[Dict]
        +load() void
        +_prepare_data_files(data_path: UPath) Tuple
    }
    
    class LoadDataFromDisk {
        +dataset_path: Union[str, Path]
        +is_distiset: bool
        +config: Optional[str]
        +keep_in_memory: Optional[bool]
        +load() void
    }
    
    GeneratorStep <|-- LoadDataFromHub
    LoadDataFromHub <|-- LoadDataFromFileSystem
    LoadDataFromHub <|-- LoadDataFromDisk
```

**Sources:** [src/distilabel/steps/generators/huggingface.py:60-65](), [src/distilabel/steps/generators/huggingface.py:262-267](), [src/distilabel/steps/generators/huggingface.py:458-463]()

## LoadDataFromHub

The `LoadDataFromHub` class loads datasets directly from the Hugging Face Hub using the `datasets` library. It supports both streaming and non-streaming modes, dataset configurations, and various runtime parameters.

### Core Implementation

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `repo_id` | `str` | Hugging Face Hub repository ID | Required |
| `split` | `str` | Dataset split to load | `"train"` |
| `config` | `Optional[str]` | Dataset configuration name | `None` |
| `streaming` | `bool` | Enable streaming mode | `False` |
| `num_examples` | `Optional[int]` | Number of examples to load | `None` (all) |
| `revision` | `Optional[str]` | Dataset revision/version | `None` (latest) |

### Data Loading Process

```mermaid
flowchart TD
    Start["LoadDataFromHub.load()"]
    
    CheckDataset{"_dataset exists?"}
    Start --> CheckDataset
    CheckDataset -->|Yes| Return["Return (cached)"]
    
    CheckDataset -->|No| LoadDataset["load_dataset(repo_id, config, split, revision, streaming)"]
    LoadDataset --> GetNumExamples["_get_dataset_num_examples()"]
    GetNumExamples --> SetNumExamples["Set num_examples = min(requested, available)"]
    
    SetNumExamples --> StreamingCheck{"streaming mode?"}
    StreamingCheck -->|No| SelectRange["_dataset.select(range(num_examples))"]
    StreamingCheck -->|Yes| Ready["Dataset ready"]
    SelectRange --> Ready
    
    subgraph "Process Method"
        ProcessStart["process(offset)"]
        IterBatches["_dataset.iter(batch_size)"]
        TransformBatch["_transform_batch(batch)"]
        YieldBatch["yield (batch, is_last)"]
        
        ProcessStart --> IterBatches
        IterBatches --> TransformBatch
        TransformBatch --> YieldBatch
    end
    
    Ready --> ProcessStart
```

**Sources:** [src/distilabel/steps/generators/huggingface.py:145-167](), [src/distilabel/steps/generators/huggingface.py:168-188](), [src/distilabel/steps/generators/huggingface.py:200-213]()

## LoadDataFromFileSystem

The `LoadDataFromFileSystem` class extends `LoadDataFromHub` to load datasets from local or cloud file systems. It supports multiple file formats, glob patterns, and automatic filetype detection.

### File Type Support

The implementation supports various file formats through the Hugging Face `datasets` library:

| Format | Extension | Notes |
|--------|-----------|-------|
| JSON | `.json`, `.jsonl` | Automatically converts `.jsonl` to `json` |
| CSV | `.csv` | Standard CSV format |
| Parquet | `.parquet` | Columnar format |
| Text | `.txt` | Plain text files |

### File Discovery Logic

```mermaid
flowchart TD
    DataPath["UPath(data_files, storage_options)"]
    
    CheckType{"Path type?"}
    DataPath --> CheckType
    
    CheckType -->|File| SingleFile["Single file<br/>filetype = get_filetype(path)<br/>data_files = str(path)"]
    CheckType -->|Glob Pattern| GlobMatch["Glob pattern match<br/>filetype = get_filetype(first_match)<br/>data_files = str(path)"]
    CheckType -->|Directory| DirScan["Directory scan"]
    
    DirScan --> ScanFiles["Iterate directory contents"]
    ScanFiles --> FileCheck{"Item type?"}
    FileCheck -->|File| AddToSequence["Add to file_sequence"]
    FileCheck -->|Directory| AddToMap["Add to file_map[dir_name]"]
    
    AddToSequence --> GetFiletype["filetype = get_filetype(first_file)"]
    AddToMap --> GetFiletype
    GetFiletype --> ReturnResult["Return (data_files, filetype)"]
    
    SingleFile --> ReturnResult
    GlobMatch --> ReturnResult
```

**Sources:** [src/distilabel/steps/generators/huggingface.py:369-398](), [src/distilabel/steps/generators/huggingface.py:399-441]()

## LoadDataFromDisk

The `LoadDataFromDisk` class loads previously saved datasets, supporting both standard Hugging Face Dataset format and distilabel's `Distiset` format with multiple configurations.

### Configuration Management

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `dataset_path` | `Union[str, Path]` | Path to saved dataset | Required |
| `is_distiset` | `bool` | Whether dataset is a Distiset | `False` |
| `config` | `Optional[str]` | Configuration to load from Distiset | `"default"` |
| `split` | `Optional[str]` | Specific split to load | `None` (all) |
| `keep_in_memory` | `Optional[bool]` | Load dataset in memory | `None` |

### Loading Process

```mermaid
flowchart TD
    LoadStart["LoadDataFromDisk.load()"]
    
    DistisetCheck{"is_distiset?"}
    LoadStart --> DistisetCheck
    
    DistisetCheck -->|Yes| LoadDistiset["Distiset.load_from_disk(dataset_path, keep_in_memory, storage_options)"]
    DistisetCheck -->|No| LoadDataset["load_from_disk(dataset_path, keep_in_memory, storage_options)"]
    
    LoadDistiset --> ConfigCheck{"config in ds.keys()?"}
    ConfigCheck -->|No| RaiseError["DistilabelUserError:<br/>Configuration not found"]
    ConfigCheck -->|Yes| SelectConfig["ds = ds[config]"]
    
    LoadDataset --> SplitCheck{"split specified?"}
    SelectConfig --> SplitCheck
    
    SplitCheck -->|Yes| SelectSplit["ds = ds[split]"]
    SplitCheck -->|No| SetDataset["self._dataset = ds"]
    SelectSplit --> SetDataset
    
    SetDataset --> ExampleCheck{"num_examples specified?"}
    ExampleCheck -->|Yes| SelectExamples["_dataset.select(range(num_examples))"]
    ExampleCheck -->|No| SetNumExamples["num_examples = len(_dataset)"]
    
    SelectExamples --> Complete["Loading complete"]
    SetNumExamples --> Complete
```

**Sources:** [src/distilabel/steps/generators/huggingface.py:567-600](), [src/distilabel/steps/generators/huggingface.py:570-583]()

## Runtime Parameters and Configuration

All data loading steps support runtime parameters that can be set during pipeline execution rather than at initialization time. This enables dynamic configuration and parameterization of data loading behavior.

### Common Runtime Parameters

| Parameter | Available In | Type | Description |
|-----------|-------------|------|-------------|
| `batch_size` | All | `int` | Number of examples per batch |
| `num_examples` | All | `Optional[int]` | Limit on examples to load |
| `storage_options` | File/Disk loaders | `Optional[Dict]` | Cloud storage configuration |

### Hub-Specific Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `repo_id` | `str` | Hugging Face Hub repository identifier |
| `split` | `str` | Dataset split (train/test/validation) |
| `config` | `Optional[str]` | Dataset configuration name |
| `revision` | `Optional[str]` | Git revision/branch/tag |
| `streaming` | `bool` | Enable streaming mode for large datasets |

### File System Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_files` | `Union[str, Path]` | File path or glob pattern |
| `filetype` | `Optional[str]` | Override automatic filetype detection |

**Sources:** [src/distilabel/steps/generators/huggingface.py:113-141](), [src/distilabel/steps/generators/huggingface.py:359-366](), [src/distilabel/steps/generators/huggingface.py:541-564]()

## Usage Patterns and Integration

Data loading steps integrate seamlessly with distilabel pipelines through the standard step connection mechanism. They serve as the root nodes in the pipeline DAG, providing the initial data flow.

### Basic Pipeline Integration

```python
# Example from test configuration
with Pipeline() as pipeline:
    loader = LoadDataFromHub(
        name="load_hub_dataset",
        repo_id="distilabel-internal-testing/instruction-dataset-mini",
        split="test",
        batch_size=100
    )
    
    # Connect to processing steps
    loader >> text_generation_step
```

### Cloud Storage Integration

Data loading steps support cloud storage through the `storage_options` parameter, enabling integration with AWS S3, Google Cloud Storage, and Azure Blob Storage:

```python
# Cloud storage example from documentation
loader = LoadDataFromFileSystem(
    data_files="gcs://path/to/dataset",
    storage_options={"project": "experiments-0001"}
)
```

**Sources:** [tests/unit/cli/test_pipeline.yaml:8-31](), [src/distilabel/steps/generators/huggingface.py:324-338](), [src/distilabel/steps/generators/huggingface.py:524-538]()

---

# Page: Data Manipulation Steps

# Data Manipulation Steps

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



## Overview

Data manipulation steps are specialized `Step` implementations that transform the structure and content of data flowing through a pipeline without involving LLM calls. These steps handle common data preparation and post-processing operations such as grouping outputs from parallel steps, merging columns, filtering columns, and formatting datasets for specific training objectives (DPO, SFT).

Data manipulation steps fall into two main categories:

1. **Column Manipulation Steps**: Transform the structure of data by grouping, merging, filtering, or expanding columns ([GroupColumns](#43), [MergeColumns](#43), [KeepColumns](#43), [ExpandColumns](#43), [CombineOutputs](#43))
2. **Formatting Steps**: Convert dataset structures into formats suitable for training specific model types ([ConversationTemplate](#43), DPO/SFT formatters)

For information about data loading steps that create initial data, see [Data Loading Steps](#4.2). For LLM-based processing, see [Tasks](#5).

**Sources**: [src/distilabel/steps/__init__.py:27-31](), [src/distilabel/steps/__init__.py:38-46]()

---

## Step Type Hierarchy

```mermaid
graph TD
    Step["Step<br/>(Base Class)"] --> ColumnSteps["Column Manipulation"]
    Step --> FormatSteps["Formatting Steps"]
    
    ColumnSteps --> GroupColumns["GroupColumns<br/>Combine parallel outputs"]
    ColumnSteps --> MergeColumns["MergeColumns<br/>Merge columns in rows"]
    ColumnSteps --> KeepColumns["KeepColumns<br/>Filter columns"]
    ColumnSteps --> ExpandColumns["ExpandColumns<br/>Expand nested data"]
    ColumnSteps --> CombineOutputs["CombineOutputs<br/>Combine step outputs"]
    
    FormatSteps --> ConvTemplate["ConversationTemplate<br/>Chat format conversion"]
    FormatSteps --> DPOFormat["DPO Formatters<br/>Direct Preference Optimization"]
    FormatSteps --> SFTFormat["SFT Formatters<br/>Supervised Fine-Tuning"]
    
    DPOFormat --> FormatTextGenDPO["FormatTextGenerationDPO"]
    DPOFormat --> FormatChatGenDPO["FormatChatGenerationDPO"]
    
    SFTFormat --> FormatTextGenSFT["FormatTextGenerationSFT"]
    SFTFormat --> FormatChatGenSFT["FormatChatGenerationSFT"]
    
    style ColumnSteps fill:#e1f5ff
    style FormatSteps fill:#fff4e1
```

**Data Manipulation Step Type Hierarchy**: Shows the organization of data manipulation steps into column manipulation and formatting categories, with concrete implementations for each category.

**Sources**: [src/distilabel/steps/__init__.py:24-46](), [Diagram 2 from high-level architecture]()

---

## Column Manipulation Steps

Column manipulation steps transform the structure of data rows by grouping, merging, filtering, or expanding columns. These steps are essential for combining outputs from parallel processing paths and preparing data for downstream steps.

### GroupColumns

`GroupColumns` combines outputs from multiple parallel steps into a single unified output by grouping specified columns across inputs. This is the primary mechanism for convergence points in branching pipelines.

```mermaid
sequenceDiagram
    participant StepA as Step A<br/>(generates col_x)
    participant StepB as Step B<br/>(generates col_y)
    participant Group as GroupColumns<br/>(columns=[col_x, col_y])
    participant Output as Grouped Output
    
    Note over StepA,StepB: Parallel Processing
    StepA->>Group: [{"col_x": "value_a1"}]
    StepB->>Group: [{"col_y": "value_b1"}]
    
    Note over Group: Combine by index
    Group->>Group: Merge col_x and col_y<br/>into grouped_col_x and grouped_col_y
    
    Group->>Output: [{"grouped_col_x": ["value_a1"],<br/> "grouped_col_y": ["value_b1"]}]
```

**GroupColumns Processing Flow**: Demonstrates how GroupColumns combines outputs from parallel steps by grouping specified columns into lists.

**Key Attributes**:
- `columns`: List of column names to group from parallel inputs
- `output_columns`: Optional list specifying names for the grouped columns (defaults to `grouped_{column_name}`)

**Inputs**: Dynamic, determined by the `columns` attribute  
**Outputs**: Dynamic, determined by `columns` and `output_columns` attributes

The `process` method calls the `group_columns` utility function at [src/distilabel/steps/columns/utils.py:65-122](), which iterates over inputs using `zip` to align rows by index and combines values for specified columns into lists.

**Example Usage**:

```python
from distilabel.pipeline import Pipeline
from distilabel.steps import GroupColumns

with Pipeline(name="grouping-example") as pipeline:
    # Two parallel steps generating different columns
    step_a >> group
    step_b >> group
    
    group = GroupColumns(
        columns=["generation", "model_name"],
        output_columns=["generations", "models"]
    )
```

**Sources**: [src/distilabel/steps/columns/group.py:26-127](), [src/distilabel/steps/columns/utils.py:65-122](), [tests/unit/steps/columns/test_group.py:40-58]()

### MergeColumns

`MergeColumns` combines multiple columns within each row into a single new column. Unlike `GroupColumns` which operates across parallel inputs, `MergeColumns` operates within individual rows.

The `merge_columns` function at [src/distilabel/steps/columns/utils.py:125-146]() extracts values from specified columns, combines them into a list, and creates a new column while removing the original columns.

**Key Attributes**:
- `columns`: List of column names to merge
- `new_column`: Name of the new column containing merged values (default: `"combined_key"`)

**Usage Pattern**:
```python
# Before: {"col_a": "val1", "col_b": "val2", "col_c": "val3"}
# After:  {"new_column": ["val1", "val2", "val3"]}
```

**Sources**: [src/distilabel/steps/columns/utils.py:125-146](), [src/distilabel/steps/__init__.py:31]()

### KeepColumns

`KeepColumns` filters the dataset to retain only specified columns, removing all others. This is useful for reducing dataset size and focusing on relevant features before downstream processing or export.

**Typical Use Cases**:
- Removing intermediate processing columns before final output
- Selecting specific columns for training data preparation
- Reducing memory footprint by discarding unused columns

**Sources**: [src/distilabel/steps/__init__.py:30]()

### ExpandColumns

`ExpandColumns` expands nested data structures (lists or dictionaries) within columns into separate rows or columns. This is the inverse operation of grouping, useful when you need to "unfold" aggregated data.

**Typical Use Cases**:
- Expanding grouped generations into individual rows
- Flattening nested dictionary structures
- Converting list-valued columns into multiple rows

**Sources**: [src/distilabel/steps/__init__.py:28]()

### CombineOutputs

`CombineOutputs` merges outputs from multiple upstream steps, preserving all columns from all inputs. Unlike `GroupColumns` which creates lists for specified columns, `CombineOutputs` maintains the original column structure while combining rows.

**Usage Pattern**:
```python
# Combines all outputs from multiple steps into a single dataset
step_a >> combine
step_b >> combine
step_c >> combine
```

**Sources**: [src/distilabel/steps/__init__.py:27]()

---

## Column Manipulation Pipeline Pattern

```mermaid
graph LR
    Gen["LoadDataFromDicts<br/>Initial Data"]
    
    subgraph "Parallel Processing"
        StepA["Step A<br/>Process with Model A"]
        StepB["Step B<br/>Process with Model B"]
    end
    
    Group["GroupColumns<br/>columns=[response, model_name]<br/>output_columns=[responses, models]"]
    
    Keep["KeepColumns<br/>keep=[instruction, responses, models]"]
    
    Export["Output Dataset"]
    
    Gen --> StepA
    Gen --> StepB
    StepA --> Group
    StepB --> Group
    Group --> Keep
    Keep --> Export
    
    style Gen fill:#e8f5e9
    style Group fill:#e1f5ff
    style Keep fill:#e1f5ff
```

**Typical Column Manipulation Pipeline**: Demonstrates a common pattern where data is processed in parallel, outputs are grouped, and then filtered to retain only relevant columns.

**Sources**: [tests/integration/test_branching_missalignment.py:36-51]()

---

## Formatting Steps

Formatting steps convert datasets into structures required by specific training frameworks or model types. These steps transform raw data (instructions, responses, preferences) into standardized formats for Direct Preference Optimization (DPO), Supervised Fine-Tuning (SFT), or conversation-based training.

### Formatting Step Categories

| Category | Purpose | Steps |
|----------|---------|-------|
| **DPO Formatting** | Prepare preference pairs for Direct Preference Optimization training | `FormatTextGenerationDPO`, `FormatChatGenerationDPO` |
| **SFT Formatting** | Format instruction-response pairs for Supervised Fine-Tuning | `FormatTextGenerationSFT`, `FormatChatGenerationSFT` |
| **Conversation** | Convert between different conversation/chat formats | `ConversationTemplate` |

**Sources**: [src/distilabel/steps/__init__.py:38-46]()

### DPO Formatting

DPO (Direct Preference Optimization) formatters transform data containing chosen and rejected responses into the format expected by DPO training frameworks. The formatting differs based on whether the data is text-based or chat-based:

- **`FormatTextGenerationDPO`**: Formats text completion data with prompt, chosen, and rejected fields
- **`FormatChatGenerationDPO`**: Formats conversational data with message histories for chosen and rejected paths

**Typical Input Structure**:
```python
{
    "instruction": "Explain quantum computing",
    "chosen_response": "High-quality explanation...",
    "rejected_response": "Low-quality explanation..."
}
```

**Typical Output Structure** (simplified):
```python
{
    "prompt": "Explain quantum computing",
    "chosen": "High-quality explanation...",
    "rejected": "Low-quality explanation..."
}
```

**Sources**: [src/distilabel/steps/__init__.py:39-42]()

### SFT Formatting

SFT (Supervised Fine-Tuning) formatters prepare instruction-response pairs for standard supervised learning. Like DPO formatters, they have text and chat variants:

- **`FormatTextGenerationSFT`**: Formats text completion data into prompt-completion pairs
- **`FormatChatGenerationSFT`**: Formats conversational data with message histories

**Typical Use Case**: Converting a dataset with custom column names (`instruction`, `response`) into standardized training format (`prompt`, `completion` or `messages`).

**Sources**: [src/distilabel/steps/__init__.py:43-46]()

### ConversationTemplate

`ConversationTemplate` applies chat templates to convert between different conversation formats. This is essential when working with different model families that expect different conversation structures (e.g., ChatML, Llama chat format, Vicuna format).

**Common Operations**:
- Converting flat instruction-response pairs into conversational format
- Applying model-specific chat templates
- Reformatting existing conversations to match target model expectations

**Sources**: [src/distilabel/steps/__init__.py:38]()

---

## Metadata Handling in Column Manipulation

Column manipulation steps preserve and merge distilabel metadata through the `merge_distilabel_metadata` function at [src/distilabel/steps/columns/utils.py:24-62](). This ensures that internal pipeline metadata (model names, generation parameters, raw outputs) is correctly propagated through transformations.

```mermaid
graph TD
    Input1["Input 1<br/>distilabel_metadata:<br/>{model: 'gpt-4'}"]
    Input2["Input 2<br/>distilabel_metadata:<br/>{model: 'claude-3'}"]
    
    Merge["merge_distilabel_metadata()"]
    
    Output["Output<br/>distilabel_metadata:<br/>{model: ['gpt-4', 'claude-3']}"]
    
    Input1 --> Merge
    Input2 --> Merge
    Merge --> Output
```

**Metadata Merging Process**: When combining outputs from multiple steps, distilabel metadata is merged into lists to preserve provenance information.

The function handles two metadata formats:
1. **Dictionary metadata**: Keys are merged into lists (or single values if only one source)
2. **List metadata**: Lists are concatenated (used when `group_generations=True` in tasks)

**Sources**: [src/distilabel/steps/columns/utils.py:24-62](), [tests/unit/steps/columns/test_utils.py:19-53]()

---

## Internal Implementation Details

### GroupColumns Processing Algorithm

The `group_columns` function at [src/distilabel/steps/columns/utils.py:65-122]() implements the core grouping logic:

1. **Validation**: Verify `output_group_columns` length matches `group_columns` if provided
2. **Zip Alignment**: Use `zip(*inputs)` to align rows at the same index across all inputs
3. **Column Grouping**: For each aligned set of rows:
   - Extract and merge distilabel metadata
   - For columns in `group_columns`: append values to lists in the combined dictionary
   - For other columns: copy value directly (assuming they're identical across inputs)
4. **Result Construction**: Build list of combined dictionaries with grouped columns

**Key Implementation**:
```python
# From src/distilabel/steps/columns/utils.py:95
for dicts_at_index in zip(*inputs):
    combined_dict = {}
    for d in dicts_at_index:
        for key, value in d.items():
            if key in group_columns_dict.keys():
                combined_dict.setdefault(group_columns_dict[key], []).append(value)
            else:
                combined_dict[key] = value
```

**Sources**: [src/distilabel/steps/columns/utils.py:65-122]()

### Error Handling in Branching Pipelines

When steps in parallel branches fail during processing, column manipulation steps handle the situation gracefully by including `None` values for failed outputs. The integration test at [tests/integration/test_branching_missalignment.py:36-51]() demonstrates this behavior:

```python
# If Step A fails and Step B succeeds:
# GroupColumns output: {"grouped_response": [None, "This step always succeeds"]}
```

This ensures that pipeline execution can continue even when some parallel branches encounter errors, allowing partial results to be collected and analyzed.

**Sources**: [tests/integration/test_branching_missalignment.py:36-51]()

---

## Common Usage Patterns

### Pattern 1: Multi-Model Response Collection

```mermaid
graph LR
    Load["LoadDataFromHub<br/>instruction dataset"]
    
    subgraph "Parallel Generation"
        GPT["TextGeneration<br/>llm: OpenAI GPT-4"]
        Claude["TextGeneration<br/>llm: Anthropic Claude"]
        Llama["TextGeneration<br/>llm: vLLM Llama"]
    end
    
    Group["GroupColumns<br/>columns=[generation, model_name]<br/>output_columns=[generations, models]"]
    
    Format["FormatTextGenerationDPO<br/>or evaluation step"]
    
    Load --> GPT
    Load --> Claude
    Load --> Llama
    GPT --> Group
    Claude --> Group
    Llama --> Group
    Group --> Format
```

**Multi-Model Response Collection Pattern**: Generate responses from multiple models in parallel and group them for comparison, evaluation, or preference optimization.

**Sources**: [src/distilabel/steps/columns/group.py:48-92]()

### Pattern 2: Column Pruning Before Export

```mermaid
graph LR
    Process["Complex Processing<br/>Creates many intermediate columns"]
    Keep["KeepColumns<br/>keep=[instruction, response, score]"]
    Export["PushToHub<br/>Clean dataset export"]
    
    Process --> Keep
    Keep --> Export
```

**Column Pruning Pattern**: Remove intermediate processing columns before exporting to keep the final dataset clean and focused.

**Sources**: [src/distilabel/steps/__init__.py:30]()

### Pattern 3: Preference Data Preparation

After collecting multiple generations from different models or with different parameters, format the data for DPO training by selecting preferred and rejected responses:

1. Generate multiple responses using `GroupColumns`
2. Score or evaluate responses
3. Use formatting step to create `chosen`/`rejected` pairs
4. Apply `FormatChatGenerationDPO` or `FormatTextGenerationDPO`

**Sources**: [src/distilabel/steps/__init__.py:39-42]()

---

# Page: Tasks

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/steps/tasks/base.py](src/distilabel/steps/tasks/base.py)
- [src/distilabel/steps/tasks/text_generation.py](src/distilabel/steps/tasks/text_generation.py)
- [src/distilabel/utils/chat.py](src/distilabel/utils/chat.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/integration/test_offline_batch_generation.py](tests/integration/test_offline_batch_generation.py)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/tasks/evol_instruct/test_base.py](tests/unit/steps/tasks/evol_instruct/test_base.py)
- [tests/unit/steps/tasks/evol_instruct/test_generator.py](tests/unit/steps/tasks/evol_instruct/test_generator.py)
- [tests/unit/steps/tasks/evol_quality/test_base.py](tests/unit/steps/tasks/evol_quality/test_base.py)
- [tests/unit/steps/tasks/test_base.py](tests/unit/steps/tasks/test_base.py)
- [tests/unit/steps/tasks/test_improving_text_embeddings.py](tests/unit/steps/tasks/test_improving_text_embeddings.py)
- [tests/unit/steps/tasks/test_instruction_backtranslation.py](tests/unit/steps/tasks/test_instruction_backtranslation.py)
- [tests/unit/steps/tasks/test_structured_generation.py](tests/unit/steps/tasks/test_structured_generation.py)
- [tests/unit/steps/tasks/test_text_generation.py](tests/unit/steps/tasks/test_text_generation.py)
- [tests/unit/steps/tasks/test_ultrafeedback.py](tests/unit/steps/tasks/test_ultrafeedback.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)
- [tests/unit/utils/test_chat.py](tests/unit/utils/test_chat.py)

</details>



Tasks are LLM-powered operations that form the core computational units in distilabel pipelines. They handle the orchestration of Large Language Model (LLM) interactions, including input formatting, output parsing, and metadata management. Tasks extend the Step abstraction to provide specialized functionality for AI-driven data processing and generation.

For information about the broader step ecosystem, see [Steps](#4). For details about LLM integration patterns, see [LLM Integration](#6).

## Task Architecture Overview

Tasks implement a three-phase processing model: input formatting, LLM generation, and output formatting. This architecture enables consistent handling of LLM interactions across different use cases while maintaining flexibility for specialized implementations.

```mermaid
graph TB
    subgraph "Task Execution Flow"
        Input["Input Data"] --> FormatInput["format_input()"]
        FormatInput --> LLMCall["LLM.generate()"]
        LLMCall --> FormatOutput["format_output()"]
        FormatOutput --> Output["Output Data"]
        
        subgraph "Metadata Management"
            RawInput["Raw Input Storage"]
            RawOutput["Raw Output Storage"]
            Statistics["Token Statistics"]
        end
        
        FormatInput --> RawInput
        LLMCall --> RawOutput
        LLMCall --> Statistics
    end
```

Sources: [src/distilabel/steps/tasks/base.py:147-159](), [src/distilabel/steps/tasks/base.py:437-473]()

## Core Task Classes

The task system is built around a hierarchy of abstract and concrete classes that provide different execution patterns and capabilities.

```mermaid
classDiagram
    class _Task {
        <<abstract>>
        +LLM llm
        +bool group_generations
        +bool add_raw_output
        +bool add_raw_input
        +int num_generations
        +format_output()* 
        +_format_outputs()
        +load()
        +unload()
    }
    
    class Task {
        +format_input()*
        +process()
    }
    
    class GeneratorTask {
        +format_input()*
        +process()
    }
    
    class GlobalTask {
        +format_input()*
        +process()
    }
    
    class ImageTask {
        +ImageGenerationModel image_generation_model
        +format_input()*
        +process()
    }
    
    _Task <|-- Task
    _Task <|-- GeneratorTask  
    _Task <|-- GlobalTask
    _Task <|-- ImageTask
    
    Step <|-- Task
    GeneratorStep <|-- GeneratorTask
    GlobalStep <|-- GlobalTask
```

Sources: [src/distilabel/steps/tasks/base.py:46-158](), [src/distilabel/steps/tasks/base.py:408-474](), [src/distilabel/steps/tasks/base.py:476-487](), [src/distilabel/steps/tasks/base.py:490-496](), [src/distilabel/steps/tasks/base.py:499-593]()

### Base Task Functionality

The `_Task` class provides core functionality shared across all task types:

| Feature | Description | Implementation |
|---------|-------------|----------------|
| LLM Management | Loads, configures, and unloads LLM instances | `load()`, `unload()` methods |
| Output Formatting | Converts raw LLM outputs to structured data | `format_output()` abstract method |
| Metadata Handling | Manages raw inputs/outputs and statistics | `_create_metadata()` method |
| Generation Control | Configures number of generations per input | `num_generations` parameter |
| Error Handling | Gracefully handles LLM failures | `_output_on_failure()` method |

Sources: [src/distilabel/steps/tasks/base.py:61-96](), [src/distilabel/steps/tasks/base.py:113-124](), [src/distilabel/steps/tasks/base.py:225-262]()

## Task Types and Execution Patterns

Different task classes provide specialized execution patterns for various use cases:

### Standard Tasks (`Task`)
Regular processing tasks that transform input batches through LLM interactions:

```python
# Example: Text generation task
def format_input(self, input: Dict[str, Any]) -> ChatType:
    return [{"role": "user", "content": input["instruction"]}]

def format_output(self, output: str, input: Dict[str, Any]) -> Dict[str, Any]:
    return {"response": output}
```

### Generator Tasks (`GeneratorTask`)
Tasks that generate data without requiring input data:

```mermaid
graph LR
    GeneratorTask --> Batch1["Batch 1"]
    GeneratorTask --> Batch2["Batch 2"] 
    GeneratorTask --> BatchN["Batch N"]
    
    Batch1 --> LLM1["LLM Generate"]
    Batch2 --> LLM2["LLM Generate"]
    BatchN --> LLMN["LLM Generate"]
```

### Global Tasks (`GlobalTask`)
Tasks that require access to the entire dataset for processing:

```mermaid
graph TB
    AllInputs["All Input Data"] --> GlobalTask
    GlobalTask --> LLM["LLM Processing"]
    LLM --> AllOutputs["All Output Data"]
```

Sources: [src/distilabel/steps/tasks/base.py:408-474](), [src/distilabel/steps/tasks/base.py:476-487](), [src/distilabel/steps/tasks/base.py:490-496]()

## LLM Integration and Configuration

Tasks integrate tightly with the LLM abstraction layer to provide consistent interfaces across different LLM providers and configurations.

### Structured Output Support

Tasks can automatically configure structured output generation based on LLM capabilities:

```mermaid
graph TB
    Task --> HasStructuredOutput{"has structured output?"}
    HasStructuredOutput -->|Yes| SetStructuredOutput["set LLM structured_output"]
    HasStructuredOutput -->|No| DirectGeneration["direct generation"]
    
    SetStructuredOutput --> LLMType{"LLM Type?"}
    LLMType -->|AsyncLLM| InstructorFormat["Instructor format"]
    LLMType -->|InferenceEndpointsLLM| OutlinesFormat["Outlines format"]
    LLMType -->|Other| DefaultFormat["Default format"]
    
    InstructorFormat --> Generate["LLM.generate()"]
    OutlinesFormat --> Generate
    DefaultFormat --> Generate
    DirectGeneration --> Generate
```

Sources: [src/distilabel/steps/tasks/base.py:273-318]()

### Offline Batch Generation

Tasks support offline batch generation for compatible LLMs, automatically switching to global execution mode:

| Property | Standard Mode | Offline Batch Mode |
|----------|---------------|-------------------|
| Execution Pattern | Per-batch processing | Global processing |
| `is_global` | `False` | `True` |
| Input Handling | Streaming batches | All inputs at once |
| Compatibility | All LLMs | Selected LLMs only |

Sources: [src/distilabel/steps/tasks/base.py:98-111](), [src/distilabel/steps/tasks/base.py:86-94]()

## Input/Output Processing Pipeline

Tasks implement a standardized pipeline for processing data through LLM interactions:

```mermaid
sequenceDiagram
    participant Input as "Input Data"
    participant Task as "Task"
    participant LLM as "LLM"
    participant Output as "Output Data"
    
    Input->>Task: Raw input batch
    Task->>Task: format_input()
    Task->>LLM: Formatted prompts
    LLM->>Task: Generated responses
    Task->>Task: format_output()
    Task->>Task: _create_metadata()
    Task->>Output: Structured output
    
    Note over Task,LLM: num_generations controls<br/>response quantity
    Note over Task,Output: Raw inputs/outputs<br/>stored in metadata
```

### Metadata Management

Tasks automatically enrich outputs with comprehensive metadata:

```python
{
    "distilabel_metadata": {
        f"raw_input_{task_name}": formatted_input,
        f"raw_output_{task_name}": raw_llm_output,
        f"statistics_{task_name}": {
            "input_tokens": token_counts,
            "output_tokens": token_counts
        }
    }
}
```

Sources: [src/distilabel/steps/tasks/base.py:225-262](), [src/distilabel/steps/tasks/base.py:160-205]()

## Specific Task Categories

The distilabel framework includes several categories of specialized tasks for different AI workflows:

### Conversation Generation Tasks

**Magpie Tasks** generate conversations using the autoregressive capabilities of instruct-tuned LLMs:

```mermaid
graph TB
    subgraph "Magpie Execution"
        EmptyPrompt["Empty/System Prompt"] --> PreQuery["Pre-query Template"]
        PreQuery --> UserGen["Generate User Message"]
        UserGen --> AssistantGen["Generate Assistant Response"]
        AssistantGen --> TurnCheck{"More turns?"}
        TurnCheck -->|Yes| UserGen
        TurnCheck -->|No| Conversation["Complete Conversation"]
    end
```

Sources: [src/distilabel/steps/tasks/magpie/base.py:365-604](), [src/distilabel/steps/tasks/magpie/generator.py:30-320]()

### Instruction Evolution Tasks

**EvolInstruct** and **EvolQuality** tasks evolve existing instructions and responses to increase complexity:

```mermaid
graph LR
    OriginalInstruction --> MutationTemplate["Mutation Template"]
    MutationTemplate --> LLM["LLM Generation"]
    LLM --> EvolvedInstruction
    
    subgraph "Mutation Types"
        Constraints["Add Constraints"]
        Deepening["Increase Depth"]
        Concretizing["Add Specificity"] 
        Reasoning["Multi-step Reasoning"]
    end
```

Sources: [tests/unit/steps/tasks/evol_instruct/test_base.py:60-106](), [tests/unit/steps/tasks/evol_quality/test_base.py:50-71]()

### Evaluation Tasks

**UltraFeedback** tasks provide structured evaluation of generated content:

| Aspect | Output Fields | Description |
|--------|---------------|-------------|
| Simple (instruction-following) | `ratings`, `rationales` | Basic rating and reasoning |
| Complex (truthfulness, helpfulness) | `types`, `rationales`, `ratings`, `rationales-for-ratings` | Multi-dimensional evaluation |

Sources: [tests/unit/steps/tasks/test_ultrafeedback.py:52-110]()

### Embedding and Retrieval Tasks

Tasks for generating training data for embedding models:

- `GenerateTextRetrievalData` - Creates query/document pairs
- `GenerateTextClassificationData` - Generates classification examples  
- `BitextRetrievalGenerator` - Cross-lingual retrieval pairs
- `MonolingualTripletGenerator` - Monolingual similarity triplets

Sources: [tests/unit/steps/tasks/test_improving_text_embeddings.py:58-522]()

### Structured Generation Tasks

**StructuredGeneration** tasks enable controlled output generation with schemas:

```python
# Input with structured output specification
{
    "instruction": "Generate a person's profile",
    "structured_output": {
        "format": "json",
        "schema": {
            "type": "object", 
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            }
        }
    }
}
```

Sources: [tests/unit/steps/tasks/test_structured_generation.py:53-138]()

---

# Page: Task Architecture

# Task Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/steps/tasks/base.py](src/distilabel/steps/tasks/base.py)
- [src/distilabel/steps/tasks/text_generation.py](src/distilabel/steps/tasks/text_generation.py)
- [src/distilabel/utils/chat.py](src/distilabel/utils/chat.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/integration/test_offline_batch_generation.py](tests/integration/test_offline_batch_generation.py)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/tasks/evol_instruct/test_base.py](tests/unit/steps/tasks/evol_instruct/test_base.py)
- [tests/unit/steps/tasks/evol_instruct/test_generator.py](tests/unit/steps/tasks/evol_instruct/test_generator.py)
- [tests/unit/steps/tasks/evol_quality/test_base.py](tests/unit/steps/tasks/evol_quality/test_base.py)
- [tests/unit/steps/tasks/test_base.py](tests/unit/steps/tasks/test_base.py)
- [tests/unit/steps/tasks/test_improving_text_embeddings.py](tests/unit/steps/tasks/test_improving_text_embeddings.py)
- [tests/unit/steps/tasks/test_instruction_backtranslation.py](tests/unit/steps/tasks/test_instruction_backtranslation.py)
- [tests/unit/steps/tasks/test_structured_generation.py](tests/unit/steps/tasks/test_structured_generation.py)
- [tests/unit/steps/tasks/test_text_generation.py](tests/unit/steps/tasks/test_text_generation.py)
- [tests/unit/steps/tasks/test_ultrafeedback.py](tests/unit/steps/tasks/test_ultrafeedback.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)
- [tests/unit/utils/test_chat.py](tests/unit/utils/test_chat.py)

</details>



## Purpose and Scope

This document details the Task architecture in distilabel, which provides specialized Step classes for LLM-based operations. Tasks extend the base Step interface ([4.1](#4.1)) with standardized patterns for prompt formatting, LLM interaction, and response parsing. This architecture enables consistent integration of various LLM providers ([6](#6)) into data processing pipelines ([3](#3)).

For information about general step processing patterns, see [Steps](#4). For LLM provider integrations, see [LLM Integration](#6). For specific task implementations like TextGeneration or UltraFeedback, see [Text Generation Tasks](#5.2) and [Feedback and Scoring Tasks](#5.4).

## Core Task Classes

The Task system is built on an abstract base class `_Task` that defines the interface for LLM-based processing, with three concrete implementations that inherit from different step types.

### Class Hierarchy

```mermaid
graph TD
    _Step["_Step<br/>(base step abstraction)"]
    Step["Step<br/>(batch processing)"]
    GeneratorStep["GeneratorStep<br/>(data creation)"]
    GlobalStep["GlobalStep<br/>(full dataset)"]
    
    _Task["_Task<br/>(abstract task base)"]
    Task["Task<br/>(batch LLM processing)"]
    GeneratorTask["GeneratorTask<br/>(LLM-based generation)"]
    GlobalTask["GlobalTask<br/>(offline batch LLM)"]
    ImageTask["ImageTask<br/>(image generation)"]
    
    _Step --> Step
    _Step --> GeneratorStep
    _Step --> GlobalStep
    
    _Task --> Task
    _Task --> GeneratorTask
    _Task --> GlobalTask
    _Task --> ImageTask
    
    Step -.inherits.-> Task
    GeneratorStep -.inherits.-> GeneratorTask
    GlobalStep -.inherits.-> GlobalTask
    Step -.inherits.-> ImageTask
    
    TextGeneration["TextGeneration"]
    ChatGeneration["ChatGeneration"]
    EvolInstruct["EvolInstruct"]
    UltraFeedback["UltraFeedback"]
    MagpieGenerator["MagpieGenerator"]
    
    Task --> TextGeneration
    Task --> ChatGeneration
    Task --> EvolInstruct
    Task --> UltraFeedback
    GeneratorTask --> MagpieGenerator
```

**Sources:** [src/distilabel/steps/tasks/base.py:46-497](), [src/distilabel/steps/base.py:27-33]()

### _Task Base Class

The `_Task` class provides core functionality shared by all task types:

| Attribute | Type | Description |
|-----------|------|-------------|
| `llm` | `LLM` | The language model used for generation |
| `group_generations` | `bool` | Whether to group multiple generations per input |
| `add_raw_output` | `RuntimeParameter[bool]` | Include raw LLM output in metadata |
| `add_raw_input` | `RuntimeParameter[bool]` | Include formatted input in metadata |
| `num_generations` | `RuntimeParameter[int]` | Number of generations per input |
| `use_default_structured_output` | `bool` | Enable automatic structured output configuration |

**Key methods:**
- `format_input()`: Abstract method to convert input dict to LLM format
- `format_output()`: Abstract method to parse LLM response
- `load()`: Loads the LLM and configures structured output
- `unload()`: Unloads the LLM
- `get_structured_output()`: Returns JSON schema for output validation

**Sources:** [src/distilabel/steps/tasks/base.py:46-406]()

### Task (Batch Processing)

The `Task` class combines `_Task` with `Step` for standard batch processing:

```python
class Task(_Task, Step):
    """Task is a class that implements the `_Task` abstract class and adds the `Step`
    interface to be used as a step in the pipeline.
    """
    
    @abstractmethod
    def format_input(self, input: Dict[str, Any]) -> "FormattedInput":
        """Format inputs as ChatType (OpenAI-like format)"""
        pass
    
    def process(self, inputs: StepInput) -> "StepOutput":
        """Processes inputs using LLM and yields formatted outputs"""
        pass
```

The `process()` method implements the standard task workflow:
1. Format inputs via `_format_inputs()`
2. Call `llm.generate_outputs()`
3. Parse outputs via `_format_outputs()`
4. Add metadata and model name
5. Group generations if `group_generations=True`

**Sources:** [src/distilabel/steps/tasks/base.py:408-474]()

### GeneratorTask

The `GeneratorTask` combines `_Task` with `GeneratorStep` for tasks that create data from scratch without input batches. Used for instruction generation tasks like `MagpieGenerator` and `EvolInstructGenerator`.

**Sources:** [src/distilabel/steps/tasks/base.py:476-488]()

### GlobalTask

The `GlobalTask` combines `_Task` with `GlobalStep` for tasks requiring the full dataset at once. Primarily used with offline batch generation where all inputs are submitted as a single job.

**Sources:** [src/distilabel/steps/tasks/base.py:490-496]()

### ImageTask

The `ImageTask` extends `Task` for image generation models instead of text LLMs. Uses an `ImageGenerationModel` that is internally aliased to the `llm` attribute.

**Sources:** [src/distilabel/steps/tasks/base.py:499-593]()

## The format_input/format_output Pattern

Tasks implement a two-phase pattern for interacting with LLMs: `format_input()` converts structured data into LLM prompts, and `format_output()` parses LLM responses back into structured data.

### Input Formatting Flow

```mermaid
graph LR
    Input["Input Dict<br/>{instruction: 'test'}"]
    FormatInput["format_input()"]
    ChatFormat["ChatType<br/>[{role: 'user', content: '...'}]"]
    Template["Jinja2 Template<br/>(optional)"]
    SystemPrompt["System Prompt<br/>(optional)"]
    LLM["LLM.generate_outputs()"]
    
    Input --> FormatInput
    Template -.used by.-> FormatInput
    SystemPrompt -.added by.-> FormatInput
    FormatInput --> ChatFormat
    ChatFormat --> LLM
```

**Sources:** [src/distilabel/steps/tasks/base.py:419-435](), [src/distilabel/steps/tasks/text_generation.py:236-269]()

The `format_input()` method signature:
```python
def format_input(self, input: Dict[str, Any]) -> "FormattedInput":
    """Abstract method to format the inputs of the task. It needs to receive an input
    as a Python dictionary, and generates an OpenAI chat-like list of dicts."""
    pass
```

### Output Parsing Flow

```mermaid
graph LR
    LLMOutput["LLM Output<br/>(string or None)"]
    FormatOutput["format_output()"]
    ParsedDict["Parsed Dict<br/>{field: value}"]
    Metadata["_create_metadata()"]
    FinalOutput["Final Output<br/>+ metadata + model_name"]
    
    LLMOutput --> FormatOutput
    FormatOutput --> ParsedDict
    ParsedDict --> Metadata
    Metadata --> FinalOutput
```

**Sources:** [src/distilabel/steps/tasks/base.py:147-205](), [src/distilabel/steps/tasks/base.py:225-262]()

The `format_output()` method signature:
```python
def format_output(
    self,
    output: Union[str, None],
    input: Union[Dict[str, Any], None] = None,
) -> Dict[str, Any]:
    """Abstract method to format the outputs of the task. It needs to receive an output
    as a string, and generates a Python dictionary with the outputs of the task. In
    addition the `input` used to generate the output is also received just in case it's
    needed to be able to parse the output correctly.
    """
    pass
```

### Example: TextGeneration

The `TextGeneration` task demonstrates this pattern:

```python
# format_input: Apply Jinja2 template and add system prompt
def format_input(self, input: Dict[str, Any]) -> "ChatType":
    fields = {column: input[column] for column in self.columns}
    messages = [{"role": "user", "content": self._template.render(**fields)}]
    
    if self.system_prompt:
        messages.insert(0, {"role": "system", "content": self.system_prompt})
    
    return messages

# format_output: Extract generation from LLM response
def format_output(
    self, output: Union[str, None], input: Union[Dict[str, Any], None] = None
) -> Dict[str, Any]:
    return {"generation": output}
```

**Sources:** [src/distilabel/steps/tasks/text_generation.py:241-281]()

## LLM Integration

Tasks integrate with the LLM abstraction layer to handle generation uniformly across providers.

### Generation Lifecycle

```mermaid
sequenceDiagram
    participant Task
    participant LLM
    participant Provider as "LLM Provider"
    
    Task->>Task: load()
    Task->>Task: _set_default_structured_output()
    Task->>LLM: load()
    
    Note over Task,LLM: Processing Phase
    
    Task->>Task: format_input(input)
    Task->>LLM: generate_outputs(formatted_inputs)
    
    alt Offline Batch Generation
        LLM->>Provider: Submit batch jobs
        Provider-->>LLM: job_ids
        LLM-->>Task: Raise NotFinishedException
        Note over Task: Pipeline saves state
    else Standard Generation
        LLM->>Provider: API calls
        Provider-->>LLM: Generations + statistics
    end
    
    LLM-->>Task: GenerateOutput
    Task->>Task: format_output(output)
    Task->>Task: _create_metadata()
    Task-->>Task: Return with metadata
    
    Note over Task,LLM: Cleanup Phase
    
    Task->>Task: unload()
    Task->>LLM: unload()
```

**Sources:** [src/distilabel/steps/tasks/base.py:113-123](), [src/distilabel/steps/tasks/base.py:437-473]()

### Structured Output Configuration

Tasks can enforce JSON schemas or regex patterns on LLM outputs using the structured output system:

```python
def _set_default_structured_output(self) -> None:
    """Prepares the structured output to be set in the selected `LLM`."""
    schema = self.get_structured_output()
    if not schema:
        return
    
    if self.use_default_structured_output and not self.llm.structured_output:
        # Determine format based on LLM type
        if isinstance(self.llm, AsyncLLM):
            dependency = "instructor"
            structured_output = {"format": "json", "schema": schema}
        else:
            dependency = "outlines"
            structured_output = {"schema": schema}
        
        self.llm.structured_output = structured_output
```

**Sources:** [src/distilabel/steps/tasks/base.py:273-311]()

### Offline Batch Generation Support

Tasks can be marked for offline batch generation compatibility:

```python
class _Task(_Step, ABC):
    _can_be_used_with_offline_batch_generation: bool = PrivateAttr(False)
    
    def model_post_init(self, __context: Any) -> None:
        if (
            self.llm.use_offline_batch_generation
            and not self._can_be_used_with_offline_batch_generation
        ):
            raise DistilabelUserError(
                f"`{self.__class__.__name__}` task cannot be used with offline batch generation"
            )
```

Tasks using offline batch generation appear as global steps to the BatchManager:

```python
@property
def is_global(self) -> bool:
    """Returns `True` if the task is using offline batch generation."""
    if self.llm.use_offline_batch_generation:
        return True
    return super().is_global
```

**Sources:** [src/distilabel/steps/tasks/base.py:85-111]()

## Metadata System

Tasks enrich outputs with metadata stored in the `distilabel_metadata` field, including raw I/O, statistics, and extra LLM data.

### Metadata Structure

| Metadata Field | Description | When Added |
|----------------|-------------|------------|
| `raw_output_<task_name>` | Unparsed LLM response string | If `add_raw_output=True` |
| `raw_input_<task_name>` | Formatted input (ChatType) | If `add_raw_input=True` |
| `statistics_<task_name>` | Token counts and timing info | Always (if available) |
| `llm_<task_name>_*` | Extra LLM-specific data | If LLM provides extra fields |

### Metadata Creation Flow

```mermaid
graph TD
    FormatOutput["format_output()<br/>Parse LLM response"]
    CreateMeta["_create_metadata()<br/>Add raw I/O and stats"]
    CreateExtra["_create_extra()<br/>Add LLM extra fields"]
    NormalizeStats["normalize_statistics()<br/>Align stats with generations"]
    GroupGen["group_dicts()<br/>(if group_generations=True)"]
    
    FormatOutput --> NormalizeStats
    NormalizeStats --> CreateMeta
    CreateMeta --> CreateExtra
    CreateExtra --> GroupGen
    
    RawOutput["raw_output"] -.-> CreateMeta
    RawInput["raw_input"] -.-> CreateMeta
    Statistics["statistics"] -.-> CreateMeta
    ExtraFields["extra fields"] -.-> CreateExtra
```

**Sources:** [src/distilabel/steps/tasks/base.py:186-198](), [src/distilabel/steps/tasks/base.py:225-271]()

### _create_metadata Implementation

```python
def _create_metadata(
    self,
    output: Dict[str, Any],
    raw_output: Union[str, None],
    input: Union[Dict[str, Any], None] = None,
    add_raw_output: bool = True,
    add_raw_input: bool = True,
    statistics: Optional["LLMStatistics"] = None,
) -> Dict[str, Any]:
    """Adds the raw output and/or formatted input to the output dictionary."""
    meta = output.get(DISTILABEL_METADATA_KEY, {})
    
    if add_raw_output:
        meta[f"raw_output_{self.name}"] = raw_output
    
    if add_raw_input:
        meta[f"raw_input_{self.name}"] = self.format_input(input) if input else None
    
    if statistics:
        meta[f"statistics_{self.name}"] = statistics
    
    if meta:
        output[DISTILABEL_METADATA_KEY] = meta
    
    return output
```

**Sources:** [src/distilabel/steps/tasks/base.py:225-262]()

### Statistics Normalization

When `num_generations > 1`, the `normalize_statistics()` function ensures statistics arrays match generation counts:

```python
def normalize_statistics(output: "GenerateOutput") -> "GenerateOutput":
    """Transforms the GenerateOutput statistics to have the same length as generations.
    
    Example:
        Input:  {"generations": ["a", "b", "c"], "statistics": {"tokens": [1]}}
        Output: {"generations": ["a", "b", "c"], "statistics": {"tokens": [1, 1, 1]}}
    """
    statistics = output.get("statistics")
    if not statistics:
        return output
    
    gen_length = len(output["generations"])
    
    for stat_key, stat_values in output["statistics"].items():
        current_length = len(stat_values)
        if current_length > 0 and current_length < gen_length:
            repeats = gen_length // current_length
            remainder = gen_length % current_length
            new_values = stat_values * repeats + stat_values[:remainder]
            output["statistics"][stat_key] = new_values
    
    return output
```

**Sources:** [src/distilabel/steps/tasks/base.py:595-636]()

## Generation Handling

Tasks support generating multiple outputs per input and can organize them in two ways: ungrouped (one row per generation) or grouped (multiple generations in a single row).

### Ungrouped Generations (group_generations=False)

Default behavior creates one output row per generation:

```mermaid
graph LR
    Input["Input<br/>{instruction: 'test'}"]
    Task["Task<br/>num_generations=3<br/>group_generations=False"]
    Out1["Output Row 1<br/>{instruction, generation, metadata}"]
    Out2["Output Row 2<br/>{instruction, generation, metadata}"]
    Out3["Output Row 3<br/>{instruction, generation, metadata}"]
    
    Input --> Task
    Task --> Out1
    Task --> Out2
    Task --> Out3
```

**Example output:**
```python
[
    {
        "instruction": "test",
        "generation": "output 1",
        "model_name": "test",
        "distilabel_metadata": {"raw_output_task": "output 1", ...}
    },
    {
        "instruction": "test",
        "generation": "output 2",
        "model_name": "test",
        "distilabel_metadata": {"raw_output_task": "output 2", ...}
    },
    {
        "instruction": "test",
        "generation": "output 3",
        "model_name": "test",
        "distilabel_metadata": {"raw_output_task": "output 3", ...}
    }
]
```

**Sources:** [tests/unit/steps/tasks/test_base.py:89-212]()

### Grouped Generations (group_generations=True)

With grouping enabled, all generations for an input are collected into lists:

```mermaid
graph LR
    Input["Input<br/>{instruction: 'test'}"]
    Task["Task<br/>num_generations=3<br/>group_generations=True"]
    GroupDicts["group_dicts()<br/>Merge outputs"]
    Output["Output Row<br/>{instruction, generation: [...], metadata: [...]}"]
    
    Input --> Task
    Task --> GroupDicts
    GroupDicts --> Output
```

**Example output:**
```python
[
    {
        "instruction": "test",
        "generation": ["output 1", "output 2", "output 3"],
        "model_name": "test",
        "distilabel_metadata": [
            {"raw_output_task": "output 1", ...},
            {"raw_output_task": "output 2", ...},
            {"raw_output_task": "output 3", ...}
        ]
    }
]
```

**Implementation:**
```python
def process(self, inputs: StepInput) -> "StepOutput":
    formatted_inputs = self._format_inputs(inputs)
    outputs = self.llm.generate_outputs(
        inputs=formatted_inputs,
        num_generations=self.num_generations,
    )
    
    task_outputs = []
    for input, input_outputs in zip(inputs, outputs):
        formatted_outputs = self._format_outputs(input_outputs, input)
        
        if self.group_generations:
            combined = group_dicts(*formatted_outputs)
            task_outputs.append({**input, **combined, "model_name": self.llm.model_name})
        else:
            for formatted_output in formatted_outputs:
                task_outputs.append({**input, **formatted_output, "model_name": self.llm.model_name})
    
    yield task_outputs
```

**Sources:** [src/distilabel/steps/tasks/base.py:437-473](), [tests/unit/steps/tasks/test_base.py:214-361]()

### The group_dicts Helper

The `group_dicts()` utility (used via `GroupColumns` step) merges multiple dictionaries by collecting values into lists:

```python
def group_dicts(*dicts) -> Dict[str, List[Any]]:
    """Groups multiple dictionaries by collecting values into lists."""
    result = {}
    for d in dicts:
        for key, value in d.items():
            if key == DISTILABEL_METADATA_KEY:
                continue
            result.setdefault(key, []).append(value)
    return result
```

**Sources:** [src/distilabel/utils/dicts.py](), [src/distilabel/steps/columns/group.py:26-127]()

## Task Variants in Practice

### Example: TextGeneration Task

Demonstrates template-based prompt construction:

```python
class TextGeneration(Task):
    system_prompt: Union[str, None] = None
    template: str = Field(default="{{ instruction }}")
    columns: Union[str, List[str]] = Field(default="instruction")
    
    def format_input(self, input: Dict[str, Any]) -> "ChatType":
        # Render template with input columns
        fields = {column: input[column] for column in self.columns}
        messages = [{"role": "user", "content": self._template.render(**fields)}]
        
        # Add system prompt if provided
        if self.system_prompt:
            messages.insert(0, {"role": "system", "content": self.system_prompt})
        
        return messages
    
    def format_output(self, output: Union[str, None], input=None) -> Dict[str, Any]:
        return {"generation": output}
```

**Sources:** [src/distilabel/steps/tasks/text_generation.py:29-282]()

### Example: UltraFeedback Task

Demonstrates structured output parsing:

```python
class UltraFeedback(Task):
    aspect: str  # e.g., "instruction-following", "truthfulness"
    
    def format_output(self, output: Union[str, None], input=None) -> Dict[str, Any]:
        # Parse LLM response for ratings and rationales
        if self.aspect in SIMPLE_ASPECTS:
            return {
                "ratings": [...],  # Extracted from output
                "rationales": [...]
            }
        else:
            return {
                "types": [...],
                "rationales": [...],
                "ratings": [...],
                "rationales-for-ratings": [...]
            }
```

**Sources:** [tests/unit/steps/tasks/test_ultrafeedback.py:52-173]()

### Example: EvolInstruct Task

Demonstrates iterative generation with state:

```python
class EvolInstruct(Task):
    num_evolutions: int
    store_evolutions: bool = False
    mutation_templates: Dict[str, str] = MUTATION_TEMPLATES
    
    def process(self, inputs: StepInput) -> "StepOutput":
        for input in inputs:
            instruction = input["instruction"]
            
            # Evolve instruction multiple times
            for _ in range(self.num_evolutions):
                mutation = self._apply_random_mutation(instruction)
                instruction = self._generate_evolved_instruction(mutation)
            
            output = {"evolved_instruction": instruction}
            if self.store_evolutions:
                output["evolved_instructions"] = evolutions_list
            
            yield {**input, **output}
```

**Sources:** [tests/unit/steps/tasks/evol_instruct/test_base.py:28-273]()

## Summary

The Task architecture provides:

1. **Standardized LLM Interface**: `format_input()` and `format_output()` pattern separates prompt construction from response parsing
2. **Multiple Inheritance Strategy**: `Task`, `GeneratorTask`, `GlobalTask` combine `_Task` with appropriate step types
3. **Rich Metadata**: Automatic tracking of raw I/O, statistics, and extra LLM data in `distilabel_metadata`
4. **Flexible Generation**: Support for multiple generations per input with grouped or ungrouped output formats
5. **Structured Output**: Optional JSON schema enforcement via outlines/instructor integration
6. **Offline Batch Support**: Compatibility with asynchronous batch generation APIs

**Key Classes:**
- `_Task` [src/distilabel/steps/tasks/base.py:46-406]()
- `Task` [src/distilabel/steps/tasks/base.py:408-474]()
- `GeneratorTask` [src/distilabel/steps/tasks/base.py:476-488]()
- `GlobalTask` [src/distilabel/steps/tasks/base.py:490-496]()
- `ImageTask` [src/distilabel/steps/tasks/base.py:499-593]()

**Key Utilities:**
- `normalize_statistics()` [src/distilabel/steps/tasks/base.py:595-636]()
- `iterate_generations_with_stats()` [src/distilabel/steps/tasks/base.py:639-663]()
- `group_dicts()` [src/distilabel/utils/dicts.py:group_dicts]()

---

# Page: Text Generation Tasks

# Text Generation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/steps/tasks/base.py](src/distilabel/steps/tasks/base.py)
- [src/distilabel/steps/tasks/text_generation.py](src/distilabel/steps/tasks/text_generation.py)
- [src/distilabel/utils/chat.py](src/distilabel/utils/chat.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/integration/test_offline_batch_generation.py](tests/integration/test_offline_batch_generation.py)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/tasks/evol_instruct/test_base.py](tests/unit/steps/tasks/evol_instruct/test_base.py)
- [tests/unit/steps/tasks/evol_instruct/test_generator.py](tests/unit/steps/tasks/evol_instruct/test_generator.py)
- [tests/unit/steps/tasks/evol_quality/test_base.py](tests/unit/steps/tasks/evol_quality/test_base.py)
- [tests/unit/steps/tasks/test_base.py](tests/unit/steps/tasks/test_base.py)
- [tests/unit/steps/tasks/test_improving_text_embeddings.py](tests/unit/steps/tasks/test_improving_text_embeddings.py)
- [tests/unit/steps/tasks/test_instruction_backtranslation.py](tests/unit/steps/tasks/test_instruction_backtranslation.py)
- [tests/unit/steps/tasks/test_structured_generation.py](tests/unit/steps/tasks/test_structured_generation.py)
- [tests/unit/steps/tasks/test_text_generation.py](tests/unit/steps/tasks/test_text_generation.py)
- [tests/unit/steps/tasks/test_ultrafeedback.py](tests/unit/steps/tasks/test_ultrafeedback.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)
- [tests/unit/utils/test_chat.py](tests/unit/utils/test_chat.py)

</details>



This document covers the text generation tasks available in distilabel, specifically the `TextGeneration` and `ChatGeneration` task implementations. These tasks provide foundational capabilities for generating text using Large Language Models (LLMs) within the distilabel pipeline framework.

For information about other types of tasks such as feedback and evaluation tasks, see [Feedback Tasks](#5.2). For structured output generation capabilities, see [Structured Output Tasks](#5.3).

## Overview

Text generation tasks form the core of LLM-powered text synthesis in distilabel. The framework provides two primary task implementations that handle different input formats and use cases:

- **`TextGeneration`**: Template-based text generation using customizable Jinja2 templates
- **`ChatGeneration`**: Conversation-based text generation using OpenAI chat format

Both tasks inherit from the base `Task` class and integrate seamlessly with the LLM abstraction layer to provide consistent text generation capabilities across different LLM providers.

## Task Architecture

```mermaid
graph TB
    subgraph "Text Generation Tasks"
        TG["TextGeneration"]
        CG["ChatGeneration"]
        TaskBase["Task (base class)"]
    end
    
    subgraph "Input Processing"
        Template["Jinja2 Template Engine"]
        ChatFormat["OpenAI Chat Format Validation"]
        InputValidation["Input Validation"]
    end
    
    subgraph "LLM Integration"
        LLMBase["LLM Abstract Base"]
        LLMImpls["LLM Implementations"]
    end
    
    subgraph "Output Processing"
        Generation["generation"]
        ModelName["model_name"]
        Metadata["distilabel_metadata"]
    end
    
    TaskBase --> TG
    TaskBase --> CG
    
    TG --> Template
    TG --> InputValidation
    CG --> ChatFormat
    CG --> InputValidation
    
    TG --> LLMBase
    CG --> LLMBase
    LLMBase --> LLMImpls
    
    LLMImpls --> Generation
    LLMImpls --> ModelName
    LLMImpls --> Metadata
    
    style TG fill:#e1f5fe
    style CG fill:#e1f5fe
    style TaskBase fill:#f3e5f5
```

**Sources:** [src/distilabel/steps/tasks/text_generation.py:29-378](), [src/distilabel/steps/tasks/base.py]()

## TextGeneration Task

The `TextGeneration` task provides flexible template-based text generation with support for custom prompts, system prompts, and multi-column inputs.

### Core Functionality

```mermaid
flowchart TD
    Input["Input Row"] --> Validation{"Input Validation"}
    Validation -->|Valid| TemplateRender["Template Rendering"]
    Validation -->|Invalid| Error["DistilabelUserError"]
    
    TemplateRender --> MessagePrep["Message Preparation"]
    MessagePrep --> SystemPrompt{"System Prompt?"}
    
    SystemPrompt -->|Row-level| RowSystem["Add Row System Prompt"]
    SystemPrompt -->|Class-level| ClassSystem["Add Class System Prompt"]
    SystemPrompt -->|None| UserMessage["User Message Only"]
    
    RowSystem --> ChatFormat["ChatType Format"]
    ClassSystem --> ChatFormat
    UserMessage --> ChatFormat
    
    ChatFormat --> LLMCall["LLM Generation"]
    LLMCall --> OutputFormat["Format Output"]
    OutputFormat --> Result["Final Result"]
    
    style Input fill:#e8f5e8
    style Result fill:#e8f5e8
    style TemplateRender fill:#fff3e0
    style LLMCall fill:#f3e5f5
```

**Sources:** [src/distilabel/steps/tasks/text_generation.py:236-269](), [tests/unit/steps/tasks/test_text_generation.py:26-109]()

### Key Attributes and Configuration

| Attribute | Type | Description | Default |
|-----------|------|-------------|---------|
| `system_prompt` | `str \| None` | Global system prompt for all generations | `None` |
| `template` | `str` | Jinja2 template for formatting inputs | `"{{ instruction }}"` |
| `columns` | `str \| List[str]` | Input columns expected by the template | `"instruction"` |
| `use_system_prompt` | `bool` | Deprecated parameter for system prompt usage | `True` |

**Sources:** [src/distilabel/steps/tasks/text_generation.py:191-208]()

### Template System

The `TextGeneration` task uses Jinja2 templates for flexible prompt construction. Templates can reference multiple input columns and support complex formatting logic.

#### Default Template Behavior
- Default template: `"{{ instruction }}"` 
- Default column: `"instruction"`
- Automatic validation ensures template variables match specified columns

#### Custom Template Examples
```python
# Multi-column template
template = """Document:
{{ document }}

Question: {{ question }}

Please provide a clear and concise answer:"""

columns = ["document", "question"]
```

**Sources:** [src/distilabel/steps/tasks/text_generation.py:217-223](), [tests/unit/steps/tasks/test_text_generation.py:111-149]()

### System Prompt Handling

The task supports both class-level and row-level system prompts with a clear precedence hierarchy:

1. **Row-level system prompt** (highest priority): Uses `system_prompt` column from input data
2. **Class-level system prompt**: Uses the `system_prompt` attribute
3. **No system prompt**: Falls back to user message only

**Sources:** [src/distilabel/steps/tasks/text_generation.py:262-267](), [tests/unit/steps/tasks/test_text_generation.py:35-70]()

### Input and Output Schema

#### Input Columns
- **Dynamic columns** (determined by `columns` attribute): Input data for template rendering
- **`system_prompt`** (optional): Row-level system prompt override

#### Output Columns
- **`generation`**: The generated text from the LLM
- **`model_name`**: Identifier of the LLM used for generation

**Sources:** [src/distilabel/steps/tasks/text_generation.py:230-234](), [src/distilabel/steps/tasks/text_generation.py:272-274]()

## ChatGeneration Task

The `ChatGeneration` task handles conversation-based text generation using the OpenAI chat message format.

### Message Format Requirements

```mermaid
graph LR
    subgraph "Valid Chat Format"
        Messages["messages"]
        Role["role: system|user|assistant"]
        Content["content: string|array"]
    end
    
    subgraph "Validation Rules"
        OpenAIFormat["OpenAI Format Check"]
        LastUser["Last Message = user"]
        RoleContent["Required: role + content"]
    end
    
    subgraph "Processing Flow"
        Input["Input Messages"]
        Validate["format_input()"]
        LLM["LLM Processing"]
        Output["Generated Response"]
    end
    
    Messages --> Role
    Messages --> Content
    
    OpenAIFormat --> Validate
    LastUser --> Validate
    RoleContent --> Validate
    
    Input --> Validate
    Validate --> LLM
    LLM --> Output
    
    style Messages fill:#e1f5fe
    style Validate fill:#fff3e0
    style Output fill:#e8f5e8
```

**Sources:** [src/distilabel/steps/tasks/text_generation.py:348-366](), [tests/unit/steps/tasks/test_text_generation.py:179-210]()

### Validation Logic

The `ChatGeneration` task enforces strict validation on input messages:

1. **OpenAI Format Check**: Uses `is_openai_format()` utility to validate message structure
2. **Role Validation**: Ensures each message has valid `role` and `content` fields  
3. **Conversation State**: Requires the last message to be from the user role

**Sources:** [src/distilabel/steps/tasks/text_generation.py:352-364](), [src/distilabel/utils/chat.py:18-39]()

### Input and Output Schema

#### Input Columns
- **`messages`**: List of dictionaries in OpenAI chat format

#### Output Columns  
- **`generation`**: The assistant's response to the conversation
- **`model_name`**: Identifier of the LLM used for generation

**Sources:** [src/distilabel/steps/tasks/text_generation.py:344-346](), [src/distilabel/steps/tasks/text_generation.py:369-371]()

## Task Integration and Execution

### Pipeline Integration

Both text generation tasks integrate seamlessly with the distilabel pipeline system:

```mermaid
graph TD
    subgraph "Pipeline Execution"
        LoadData["LoadDataFromDicts"]
        TextGen["TextGeneration/ChatGeneration"]
        Output["Distiset Output"]
    end
    
    subgraph "Task Processing"
        InputBatch["Input Batch"]
        FormatInput["format_input()"]
        LLMGenerate["LLM.generate_outputs()"]
        FormatOutput["format_output()"]
        OutputBatch["Output Batch"]
    end
    
    subgraph "Metadata Handling"
        RawInput["raw_input_*"]
        RawOutput["raw_output_*"]
        Statistics["statistics_*"]
    end
    
    LoadData --> TextGen
    TextGen --> Output
    
    InputBatch --> FormatInput
    FormatInput --> LLMGenerate
    LLMGenerate --> FormatOutput
    FormatOutput --> OutputBatch
    
    LLMGenerate --> RawInput
    LLMGenerate --> RawOutput
    LLMGenerate --> Statistics
    
    style TextGen fill:#e1f5fe
    style LLMGenerate fill:#f3e5f5
    style OutputBatch fill:#e8f5e8
```

**Sources:** [tests/unit/steps/tasks/test_text_generation.py:91-109](), [tests/unit/steps/tasks/test_text_generation.py:212-239]()

### Offline Batch Generation Support

Both tasks support offline batch generation for compatible LLM providers:

- **Batch Processing**: Tasks can be used with `use_offline_batch_generation=True`
- **Job Management**: Handles asynchronous job submission and result retrieval
- **Pipeline Caching**: Integrates with pipeline caching for resumed execution

**Sources:** [tests/integration/test_offline_batch_generation.py:64-84](), [src/distilabel/steps/tasks/text_generation.py:210]()

### Runtime Configuration

Tasks support runtime parameter configuration through the pipeline execution system:

- **LLM Parameters**: Generation parameters can be passed via `parameters` argument
- **Dynamic Configuration**: Allows per-execution customization without code changes
- **Parameter Validation**: Automatic validation and type coercion for LLM parameters

**Sources:** [docs/sections/how_to_guides/basic/llm/index.md:143-173]()

## Error Handling and Validation

### Input Validation Errors

The text generation tasks implement comprehensive input validation with specific error messages:

| Error Type | Condition | Task |
|------------|-----------|------|
| `DistilabelUserError` | OpenAI format in `instruction` field | `TextGeneration` |
| `DistilabelUserError` | Non-string `instruction` value | `TextGeneration` |
| `DistilabelUserError` | Invalid `messages` format | `ChatGeneration` |
| `DistilabelUserError` | Last message not from user | `ChatGeneration` |
| `DistilabelUserError` | Template-column mismatch | `TextGeneration` |

**Sources:** [tests/unit/steps/tasks/test_text_generation.py:72-89](), [tests/unit/steps/tasks/test_text_generation.py:197-210](), [tests/unit/steps/tasks/test_text_generation.py:161-176]()

### Template Validation

The `TextGeneration` task validates template-column consistency during the `load()` phase:

- **Column Presence**: Ensures all specified columns appear in the template
- **Template Syntax**: Validates Jinja2 template syntax
- **Runtime Checks**: Prevents template rendering errors during execution

**Sources:** [src/distilabel/steps/tasks/text_generation.py:220-222](), [src/distilabel/utils/template.py]()

---

# Page: Evolution Tasks

# Evolution Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/images/sections/how_to_guides/tasks/task_print.png](docs/assets/images/sections/how_to_guides/tasks/task_print.png)
- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/steps/tasks/complexity_scorer.py](src/distilabel/steps/tasks/complexity_scorer.py)
- [src/distilabel/steps/tasks/evol_instruct/base.py](src/distilabel/steps/tasks/evol_instruct/base.py)
- [src/distilabel/steps/tasks/evol_instruct/generator.py](src/distilabel/steps/tasks/evol_instruct/generator.py)
- [src/distilabel/steps/tasks/evol_quality/base.py](src/distilabel/steps/tasks/evol_quality/base.py)
- [src/distilabel/steps/tasks/improving_text_embeddings.py](src/distilabel/steps/tasks/improving_text_embeddings.py)
- [src/distilabel/steps/tasks/magpie/base.py](src/distilabel/steps/tasks/magpie/base.py)
- [src/distilabel/steps/tasks/magpie/generator.py](src/distilabel/steps/tasks/magpie/generator.py)
- [src/distilabel/steps/tasks/quality_scorer.py](src/distilabel/steps/tasks/quality_scorer.py)
- [src/distilabel/steps/tasks/ultrafeedback.py](src/distilabel/steps/tasks/ultrafeedback.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/tasks/magpie/test_base.py](tests/unit/steps/tasks/magpie/test_base.py)
- [tests/unit/steps/tasks/magpie/test_generator.py](tests/unit/steps/tasks/magpie/test_generator.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)

</details>



Evolution Tasks are specialized Task implementations that iteratively improve instructions, responses, or conversations using LLMs through mutation-based prompting. These tasks implement methods from the WizardLM, DEITA, and Magpie papers to generate higher-quality training data through progressive refinement.

For basic text generation without evolution, see [Text Generation Tasks](#5.2). For evaluating outputs without evolution, see [Feedback and Scoring Tasks](#5.4).

## Overview

Evolution tasks apply iterative transformation to text data through two primary approaches:

1. **Mutation-based Evolution**: Use predefined prompt templates to instruct an LLM to modify existing instructions or responses (EvolInstruct, EvolQuality, EvolComplexity)
2. **Pre-query Template Generation**: Leverage LLM chat templates to generate instructions from scratch without seed data (Magpie)

All evolution tasks inherit from either `Task` (for batch processing existing data) or `GeneratorTask` (for creating data from scratch).

**Sources**: [src/distilabel/steps/tasks/__init__.py:23-29](), [src/distilabel/steps/tasks/evol_instruct/base.py:33-165](), [src/distilabel/steps/tasks/magpie/base.py:44-62]()

## Evolution Task Architecture

```mermaid
graph TB
    subgraph "Base Classes"
        Task["Task<br/>(Batch Processing)"]
        GeneratorTask["GeneratorTask<br/>(Data Generation)"]
    end
    
    subgraph "Instruction Evolution"
        EvolInstruct["EvolInstruct<br/>mutation_templates<br/>num_evolutions<br/>store_evolutions"]
        EvolInstructGen["EvolInstructGenerator<br/>num_instructions<br/>generate_answers<br/>_seed_texts"]
    end
    
    subgraph "Response Evolution"
        EvolQuality["EvolQuality<br/>mutation_templates<br/>num_evolutions<br/>include_original_response"]
    end
    
    subgraph "Complexity Evolution"
        EvolComplexity["EvolComplexity<br/>(Instruction Complexity)"]
        EvolComplexityGen["EvolComplexityGenerator<br/>(Generate Complex Instructions)"]
    end
    
    subgraph "Pre-Query Template Method"
        MagpieBase["MagpieBase<br/>n_turns<br/>system_prompt<br/>only_instruction"]
        Magpie["Magpie<br/>(Process Batches)"]
        MagpieGenerator["MagpieGenerator<br/>num_rows<br/>(Generate from Scratch)"]
    end
    
    Task --> EvolInstruct
    GeneratorTask --> EvolInstructGen
    Task --> EvolQuality
    Task --> EvolComplexity
    GeneratorTask --> EvolComplexityGen
    
    MagpieBase --> Magpie
    MagpieBase --> MagpieGenerator
    Task --> Magpie
    GeneratorTask --> MagpieGenerator
    
    style EvolInstruct fill:#e1f5ff
    style EvolQuality fill:#fff4e1
    style Magpie fill:#e8f5e9
```

**Sources**: [src/distilabel/steps/tasks/__init__.py:23-29](), [src/distilabel/steps/tasks/evol_instruct/base.py:33](), [src/distilabel/steps/tasks/evol_quality/base.py:32](), [src/distilabel/steps/tasks/magpie/base.py:44-365]()

## Mutation Templates System

Evolution tasks use mutation templates—Jinja2-style prompts with placeholders—to guide LLMs in transforming text. Templates are applied randomly across iterations to create diversity.

### Template Structure

Mutation templates follow a consistent pattern:

```python
MUTATION_TEMPLATES = {
    "FRESH_START": "Write one question or request containing...",
    "ADD_CONSTRAINTS": "Please add a constraint to #The Given Prompt#...",
    "DEEPEN": "Please make #The Given Prompt# more depth...",
    "CONCRETIZE": "Please make #The Given Prompt# more concrete...",
    # ... additional mutations
}
```

Templates contain:
- **Placeholder markers**: `<PROMPT>`, `<RESPONSE>`, `#The Given Prompt#`
- **Mutation instructions**: Specific directives for transformation type
- **Output formatting**: Instructions for how to return the evolved text

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:171-257](), [src/distilabel/steps/tasks/evol_quality/base.py:122]()

### Mutation Application Flow

```mermaid
sequenceDiagram
    participant Input as Input Batch
    participant Task as EvolInstruct/EvolQuality
    participant Random as numpy.random
    participant Template as mutation_templates
    participant LLM as LLM
    
    Input->>Task: process(inputs)
    Task->>Task: _evolve_instructions(inputs)
    
    loop For each evolution (num_evolutions)
        loop For each input
            Task->>Random: Pick random mutation
            Random-->>Task: mutation_key
            Task->>Template: Get template[mutation_key]
            Template-->>Task: mutation_prompt
            Task->>Task: Replace <PROMPT> with current text
            Task->>LLM: generate(formatted_prompts)
            LLM-->>Task: evolved_text
            Task->>Task: Append to evolutions list
        end
    end
    
    Task->>Task: format_output(evolutions)
    Task-->>Input: Updated inputs with evolved fields
```

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:246-308](), [src/distilabel/steps/tasks/evol_quality/base.py:187-257]()

## EvolInstruct: Instruction Evolution

`EvolInstruct` takes existing instructions and iteratively evolves them to increase complexity, depth, or specificity. The task implements the WizardLM evolution methodology.

### Class Definition and Configuration

Defined in [src/distilabel/steps/tasks/evol_instruct/base.py:33-364]():

```python
class EvolInstruct(Task):
    num_evolutions: int              # Number of evolution iterations
    store_evolutions: bool = False   # Keep all iterations vs. just last
    generate_answers: bool = False   # Generate answers to evolved instructions
    include_original_instruction: bool = False
    mutation_templates: Dict[str, str] = MUTATION_TEMPLATES
    seed: RuntimeParameter[int] = 42
```

**Key Parameters**:
- `num_evolutions`: Controls evolution depth (typically 1-5)
- `store_evolutions`: If `True`, outputs all intermediate evolutions in `evolved_instructions` list
- `generate_answers`: If `True`, generates LLM responses to final evolved instruction
- `mutation_templates`: Custom mutation prompts can override defaults

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:33-176]()

### Input/Output Columns

| Direction | Column | Type | Description |
|-----------|--------|------|-------------|
| Input | `instruction` | `str` | Original instruction to evolve |
| Output | `evolved_instruction` | `str` | Final evolved instruction (if `store_evolutions=False`) |
| Output | `evolved_instructions` | `List[str]` | All evolution steps (if `store_evolutions=True`) |
| Output | `answer` | `str` | Generated answer (if `generate_answers=True`, `store_evolutions=False`) |
| Output | `answers` | `List[str]` | Answers to all evolutions (if `generate_answers=True`, `store_evolutions=True`) |
| Output | `model_name` | `str` | LLM model identifier |

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:178-206]()

### Evolution Process

The `_evolve_instructions` method at [src/distilabel/steps/tasks/evol_instruct/base.py:259-308]() implements the core evolution loop:

1. **Initialize**: Start with original instructions
2. **Iterate**: For each evolution round:
   - Apply random mutation template to each instruction
   - Format as LLM prompts
   - Generate evolved instructions
   - Store results
3. **Answer Generation** (optional): Generate responses to evolved instructions
4. **Format Output**: Return evolved instructions according to `store_evolutions` setting

```mermaid
graph TD
    Start["inputs: List[Dict]<br/>instruction"] --> Init["instructions = [[input['instruction']]]"]
    Init --> LoopStart{"iter < num_evolutions?"}
    
    LoopStart -->|Yes| ApplyMutation["_apply_random_mutation(instruction[-1])<br/>np.random.choice(mutation_templates_names)"]
    ApplyMutation --> FormatPrompts["format_input(prompt)<br/>[{'role': 'user', 'content': ...}]"]
    FormatPrompts --> Generate["llm.generate(formatted_prompts)"]
    Generate --> StoreCheck{"store_evolutions?"}
    
    StoreCheck -->|True| AppendAll["instructions[i].append(evolved)"]
    StoreCheck -->|False| ReplaceOnly["instructions[i] = [evolved]"]
    
    AppendAll --> LoopStart
    ReplaceOnly --> LoopStart
    
    LoopStart -->|No| GenAnswers{"generate_answers?"}
    GenAnswers -->|True| GenAnswersStep["_generate_answers(instructions)"]
    GenAnswersStep --> FormatOut
    GenAnswers -->|No| FormatOut["format_output(instructions, answers)"]
    
    FormatOut --> Output["evolved_instruction(s)<br/>answer(s)<br/>model_name"]
```

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:259-308]()

## EvolInstructGenerator: Instruction Generation from Scratch

`EvolInstructGenerator` creates entirely new instructions without seed data by using English nouns combined with the `FRESH_START` mutation template. This implements the WizardLM data generation approach.

### Class Definition and Seed Text Generation

Defined in [src/distilabel/steps/tasks/evol_instruct/generator.py:39-376]():

```python
class EvolInstructGenerator(GeneratorTask):
    num_instructions: int                # Total instructions to generate
    generate_answers: bool = False       # Generate answers to instructions
    mutation_templates: Dict[str, str] = GENERATION_MUTATION_TEMPLATES
    min_length: RuntimeParameter[int] = 512   # Min instruction length (bytes)
    max_length: RuntimeParameter[int] = 1024  # Max instruction length (bytes)
    seed: RuntimeParameter[int] = 42
    
    _seed_texts: Optional[List[str]]     # Generated seed prompts
    _prompts: Optional[List[str]]        # Current working prompts
```

**Seed Text Generation**: The `_generate_seed_texts` method at [src/distilabel/steps/tasks/evol_instruct/generator.py:135-159]() creates starting prompts:

```python
def _generate_seed_texts(self) -> List[str]:
    seed_texts = []
    for _ in range(self.num_instructions * 10):  # Oversample for filtering
        num_words = np.random.choice([1, 2, 3, 4])
        seed_texts.append(
            self.mutation_templates["FRESH_START"].replace(
                "<PROMPT>",
                ", ".join([
                    np.random.choice(self._english_nouns).strip()
                    for _ in range(num_words)
                ])
            )
        )
    return seed_texts
```

The method:
1. Oversamples by 10x to account for length filtering
2. Randomly selects 1-4 English nouns
3. Injects nouns into `FRESH_START` template
4. Returns list of seed prompts

**English Nouns Source**: Loaded from [distilabel/steps/tasks/evol_instruct/english_nouns.txt]() as a pre-curated list.

**Sources**: [src/distilabel/steps/tasks/evol_instruct/generator.py:39-188]()

### Generation Process with Length Filtering

The `process` method at [src/distilabel/steps/tasks/evol_instruct/generator.py:291-376]() implements generation with validation:

```mermaid
graph TD
    Start["process(offset=0)"] --> Init["instructions = []<br/>mutation_no = 0<br/>iter_no = 0"]
    Init --> CheckCount{"len(instructions)<br/>< num_instructions?"}
    
    CheckCount -->|Yes| ApplyMut["_apply_random_mutation(iter_no)<br/>Use FRESH_START if iter_no==0"]
    ApplyMut --> GenPrompts["llm.generate(prompts)"]
    GenPrompts --> Extract["Extract generated_prompts<br/>Remove 'Prompt#:' prefix"]
    
    Extract --> LoopInst["For each generated_prompt"]
    LoopInst --> LenCheck{"min_length <=<br/>len(prompt) <=<br/>max_length?"}
    
    LenCheck -->|Valid| AddInst["instructions.append(prompt)<br/>Reset _prompts[idx] to new seed"]
    LenCheck -->|Invalid| KeepPrompt["_prompts[idx] = generated_prompt<br/>(retry evolution)"]
    
    AddInst --> CheckCount
    KeepPrompt --> CheckCount
    
    CheckCount -->|No| GenAns{"generate_answers?"}
    GenAns -->|True| GenAnsStep["_generate_answers(instructions)"]
    GenAnsStep --> FormatOut
    GenAns -->|No| FormatOut["format_output(instruction, answer)"]
    
    FormatOut --> YieldResults["yield (task_outputs, is_last)"]
    YieldResults --> End
```

**Length Filtering Logic**: At [src/distilabel/steps/tasks/evol_instruct/generator.py:320-327]():
- Valid prompts (within length bounds) are added to `instructions` list
- Invalid prompts are kept in `_prompts` for re-evolution in next iteration
- Ensures all generated instructions meet quality criteria

**Sources**: [src/distilabel/steps/tasks/evol_instruct/generator.py:291-376]()

## EvolQuality: Response Evolution

`EvolQuality` evolves the quality of LLM responses to instructions by applying mutation templates that improve clarity, completeness, and accuracy. This implements the DEITA quality evolution approach.

### Class Definition and Response Evolution

Defined in [src/distilabel/steps/tasks/evol_quality/base.py:32-289]():

```python
class EvolQuality(Task):
    num_evolutions: int                      # Number of evolution rounds
    store_evolutions: bool = False           # Keep all evolved responses
    include_original_response: bool = False  # Include original in output
    mutation_templates: Dict[str, str] = MUTATION_TEMPLATES  # Quality mutations
    seed: RuntimeParameter[int] = 42
```

**Key Differences from EvolInstruct**:
- Operates on **instruction-response pairs** instead of instructions alone
- Mutation templates focus on **response quality** (clarity, depth, accuracy)
- `include_original_response` controls whether to include the initial response

**Sources**: [src/distilabel/steps/tasks/evol_quality/base.py:32-127]()

### Input/Output Columns

| Direction | Column | Type | Description |
|-----------|--------|------|-------------|
| Input | `instruction` | `str` | The instruction that produced the response |
| Input | `response` | `str` | Original response to evolve |
| Output | `evolved_response` | `str` | Final evolved response (if `store_evolutions=False`) |
| Output | `evolved_responses` | `List[str]` | All evolution steps (if `store_evolutions=True`) |
| Output | `model_name` | `str` | LLM model identifier |

**Sources**: [src/distilabel/steps/tasks/evol_quality/base.py:137-158]()

### Response Evolution Process

The `_evolve_reponses` method at [src/distilabel/steps/tasks/evol_quality/base.py:204-257]() implements response evolution:

```python
def _evolve_reponses(self, inputs: StepInput) -> Tuple[List[List[str]], Dict[str, Any]]:
    np.random.seed(self.seed)
    instructions: List[List[str]] = [[input["instruction"]] for input in inputs]
    responses: List[List[str]] = [[input["response"]] for input in inputs]
    statistics: Dict[str, Any] = defaultdict(list)
    
    for iter_no in range(self.num_evolutions):
        formatted_prompts = []
        for instruction, response in zip(instructions, responses):
            formatted_prompts.append(
                self._apply_random_mutation(instruction[-1], response[-1])
            )
        
        # Generate evolved responses
        generated_responses = self.llm.generate(formatted_prompts, ...)
        
        # Update responses based on store_evolutions setting
        if self.store_evolutions:
            responses = [
                response + [evolved["generations"][0]]
                for response, evolved in zip(responses, generated_responses)
            ]
        else:
            responses = [[evolved["generations"][0]] for evolved in generated_responses]
    
    return responses, dict(statistics)
```

**Mutation Application**: The `_apply_random_mutation` method at [src/distilabel/steps/tasks/evol_quality/base.py:187-202]() injects both instruction and response into templates:

```python
mutation = np.random.choice(self.mutation_templates_names)
return (
    self.mutation_templates[mutation]
    .replace("<PROMPT>", instruction)
    .replace("<RESPONSE>", response)
)
```

**Sources**: [src/distilabel/steps/tasks/evol_quality/base.py:187-257]()

## EvolComplexity: Complexity-Focused Evolution

`EvolComplexity` and `EvolComplexityGenerator` are specialized variants that focus specifically on increasing instruction complexity. These classes are defined in:
- [distilabel/steps/tasks/evol_instruct/evol_complexity/base.py]() 
- [distilabel/steps/tasks/evol_instruct/evol_complexity/generator.py]()

While these files are not provided in the current context, they follow the same architectural patterns as `EvolInstruct` and `EvolInstructGenerator` but use mutation templates specifically designed to add constraints, increase depth, and enhance reasoning requirements.

**Sources**: [src/distilabel/steps/tasks/__init__.py:24-27]()

## Magpie: Pre-Query Template Method

`Magpie` implements a novel instruction generation approach that exploits the autoregressive nature of instruction-tuned LLMs. Instead of using mutation templates, it sends only the pre-query tokens (e.g., `<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\n`) to the LLM, causing it to generate an instruction as if it were the user.

### MagpieBase: Shared Logic

`MagpieBase` at [src/distilabel/steps/tasks/magpie/base.py:44-363]() provides the core generation logic:

```python
class MagpieBase(RuntimeParametersMixin):
    llm: LLM  # Must use MagpieChatTemplateMixin
    
    n_turns: RuntimeParameter[PositiveInt] = 1  # Conversation turns
    end_with_user: RuntimeParameter[bool] = False
    include_system_prompt: RuntimeParameter[bool] = False
    only_instruction: RuntimeParameter[bool] = False
    
    system_prompt: Optional[RuntimeParameter[...]] = None  # Can be str, List[str], or Dict
```

**Key Constraint**: The LLM must use `MagpieChatTemplateMixin` to support `magpie_pre_query_template`. Validation occurs in `model_post_init` at [src/distilabel/steps/tasks/magpie/base.py:547-559]():

```python
def model_post_init(self, __context: Any) -> None:
    if not isinstance(self.llm, MagpieChatTemplateMixin):
        raise DistilabelUserError(
            f"`Magpie` task can only be used with an `LLM` that uses the `MagpieChatTemplateMixin`."
            f"`{self.llm.__class__.__name__}` doesn't use the aforementioned mixin.",
            page="components-gallery/tasks/magpie/",
        )
    
    self.llm.use_magpie_template = True
```

**Sources**: [src/distilabel/steps/tasks/magpie/base.py:44-117](), [src/distilabel/steps/tasks/magpie/base.py:547-559]()

### Magpie Conversation Generation Flow

```mermaid
graph TB
    Start["_generate_with_pre_query_template(inputs)"] --> PrepInputs["_prepare_inputs_for_instruction_generation<br/>Add system_prompt if provided"]
    
    PrepInputs --> OnlyInstr{"only_instruction?"}
    
    OnlyInstr -->|True| GenInstr["_generate_instruction<br/>llm.generate(prepared_inputs)"]
    GenInstr --> FormatInstr["Return: {instruction, model_name}"]
    
    OnlyInstr -->|False| GenMulti["_generate_multi_turn_conversation<br/>n_turns iterations"]
    
    GenMulti --> TurnLoop["For each turn (1 to n_turns):"]
    TurnLoop --> GenUser["_generate_conversation_turn<br/>role='user'<br/>LLM generates user message"]
    
    GenUser --> EndCheck{"last turn &&<br/>end_with_user?"}
    EndCheck -->|Yes| PrepOutput
    EndCheck -->|No| GenAssist["_generate_conversation_turn<br/>role='assistant'<br/>LLM generates assistant response"]
    
    GenAssist --> TurnLoop
    
    GenAssist --> PrepOutput["_prepare_conversation_outputs<br/>Remove system prompt if needed<br/>Format as instruction/response or conversation"]
    PrepOutput --> FormatConv["Return: {conversation/instruction/response, model_name}"]
    
    FormatInstr --> End
    FormatConv --> End
```

**Sources**: [src/distilabel/steps/tasks/magpie/base.py:336-363](), [src/distilabel/steps/tasks/magpie/base.py:185-214](), [src/distilabel/steps/tasks/magpie/base.py:287-334]()

### Multi-Turn Conversation Generation

The `_generate_multi_turn_conversation` method at [src/distilabel/steps/tasks/magpie/base.py:287-334]() builds conversations turn-by-turn:

```python
def _generate_multi_turn_conversation(self, inputs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    conversations, system_prompt_keys = self._prepare_inputs_for_instruction_generation(inputs)
    active_indices = list(range(len(conversations)))  # Track valid conversations
    stats = []
    
    for i in range(self.n_turns):
        if not active_indices:
            break
        
        # Generate user message
        conversations, active_indices, statistics_user = self._generate_conversation_turn(
            role="user",
            conversations=conversations,
            active_indices=active_indices,
        )
        
        if i == self.n_turns - 1 and self.end_with_user:
            statistics = merge_dicts(*[statistics_user])
            stats.append(statistics)
            break
        
        # Generate assistant message
        conversations, active_indices, statistics_assistant = self._generate_conversation_turn(
            role="assistant",
            conversations=conversations,
            active_indices=active_indices,
        )
        
        statistics = merge_dicts(*[statistics_user, statistics_assistant])
        stats.append(statistics)
    
    return self._prepare_conversation_outputs(conversations, system_prompt_keys), stats
```

**Active Indices Tracking**: The method maintains `active_indices` to handle cases where LLM generation fails for some conversations (returns `None`). Only active conversations participate in subsequent turns.

**Sources**: [src/distilabel/steps/tasks/magpie/base.py:287-334]()

### System Prompt Configuration

Magpie supports flexible system prompt configuration at [src/distilabel/steps/tasks/magpie/base.py:83-116]():

| Type | Example | Behavior |
|------|---------|----------|
| `None` | `system_prompt=None` | Uses default multi-turn prompt or none |
| `str` | `system_prompt="You are an expert."` | Fixed system prompt for all inputs |
| `List[str]` | `system_prompt=["Prompt A", "Prompt B"]` | Random selection per batch |
| `Dict[str, str]` | `system_prompt={"key1": "Prompt 1", ...}` | Random selection, adds `system_prompt_key` column |
| `Dict[str, Tuple[str, float]]` | `system_prompt={"key1": ("Prompt 1", 0.7), ...}` | Weighted random selection |

**Default Multi-Turn Prompt**: At [src/distilabel/steps/tasks/magpie/base.py:36-41]():
```python
MAGPIE_MULTI_TURN_SYSTEM_PROMPT = (
    "You are a helpful Al assistant. The user will engage in a multi-round conversation"
    " with you, asking initial questions and following up with additional related questions."
    " Your goal is to provide thorough, relevant and insightful responses to help the user"
    " with their queries."
)
```

**Sources**: [src/distilabel/steps/tasks/magpie/base.py:36-41](), [src/distilabel/steps/tasks/magpie/base.py:83-116](), [src/distilabel/steps/tasks/magpie/base.py:118-165]()

## Magpie vs MagpieGenerator

Both classes share `MagpieBase` logic but differ in their Step type inheritance:

### Magpie (Task)

Defined in [src/distilabel/steps/tasks/magpie/base.py:365-605]():

```python
class Magpie(Task, MagpieBase):
    """Generates conversations using an instruct fine-tuned LLM."""
    
    @property
    def inputs(self) -> StepColumns:
        return {"system_prompt": False}  # Optional input
    
    def process(self, inputs: StepInput) -> StepOutput:
        yield self._generate_with_pre_query_template(inputs)
```

- **Use Case**: Process batches of inputs, optionally with per-row `system_prompt`
- **Input Columns**: `system_prompt` (optional)
- **Process Method**: Takes `StepInput`, yields `StepOutput`

### MagpieGenerator (GeneratorTask)

Defined in [src/distilabel/steps/tasks/magpie/generator.py:30-320]():

```python
class MagpieGenerator(GeneratorTask, MagpieBase):
    """Generator task that generates instructions or conversations using Magpie."""
    
    num_rows: RuntimeParameter[int] = None  # Total rows to generate
    
    def process(self, offset: int = 0) -> GeneratorStepOutput:
        generated = offset
        while generated <= self.num_rows:
            rows_to_generate = min(self.num_rows, self.batch_size)
            conversations = self._generate_with_pre_query_template(
                inputs=[{} for _ in range(rows_to_generate)]
            )
            generated += rows_to_generate
            yield (conversations, generated == self.num_rows)
```

- **Use Case**: Generate data from scratch without seed inputs
- **Configuration**: `num_rows` specifies total generation count
- **Process Method**: Takes `offset`, yields `(data, is_last)` tuples

**Sources**: [src/distilabel/steps/tasks/magpie/base.py:365-605](), [src/distilabel/steps/tasks/magpie/generator.py:30-320]()

## Output Format Variations

Evolution tasks produce different output structures based on configuration:

### EvolInstruct/EvolQuality Output Formats

```mermaid
graph LR
    subgraph "store_evolutions=False"
        A1["Input<br/>{instruction: 'X'}"] --> B1["EvolInstruct<br/>num_evolutions=3"]
        B1 --> C1["Output<br/>{evolved_instruction: 'Z'<br/>model_name: 'llm'}"]
    end
    
    subgraph "store_evolutions=True"
        A2["Input<br/>{instruction: 'X'}"] --> B2["EvolInstruct<br/>num_evolutions=3"]
        B2 --> C2["Output<br/>{evolved_instructions: ['X1', 'X2', 'Z']<br/>model_name: 'llm'}"]
    end
    
    subgraph "generate_answers=True"
        A3["Input<br/>{instruction: 'X'}"] --> B3["EvolInstruct<br/>generate_answers=True"]
        B3 --> C3["Output<br/>{evolved_instruction: 'Z'<br/>answer: 'A'<br/>model_name: 'llm'}"]
    end
```

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:208-239](), [src/distilabel/steps/tasks/evol_quality/base.py:160-180]()

### Magpie Output Formats

| Configuration | Output Columns | Structure |
|---------------|----------------|-----------|
| `only_instruction=True` | `instruction`, `model_name` | Single instruction string |
| `n_turns=1` | `instruction`, `response`, `model_name` | Single turn pair |
| `n_turns>1` | `conversation`, `model_name` | ChatType list of messages |
| `system_prompt=Dict` | Adds `system_prompt_key` | String key indicating which prompt was used |

**ChatType Structure**: At [src/distilabel/steps/tasks/magpie/base.py:216-255]():
```python
{
    "conversation": [
        {"role": "system", "content": "..."},  # Optional
        {"role": "user", "content": "..."},
        {"role": "assistant", "content": "..."},
        # ... additional turns
    ],
    "model_name": "meta-llama/Meta-Llama-3-8B-Instruct"
}
```

**Sources**: [src/distilabel/steps/tasks/magpie/base.py:568-585](), [src/distilabel/steps/tasks/magpie/base.py:216-255]()

## Usage Patterns and Best Practices

### Pattern 1: Instruction Evolution Pipeline

```python
from distilabel.pipeline import Pipeline
from distilabel.steps import LoadDataFromHub
from distilabel.steps.tasks import EvolInstruct
from distilabel.models import InferenceEndpointsLLM

with Pipeline("instruction-evolution") as pipeline:
    load = LoadDataFromHub(name="load", repo_id="seed-instructions")
    
    evolve = EvolInstruct(
        name="evolve",
        llm=InferenceEndpointsLLM(model_id="meta-llama/Meta-Llama-3-70B-Instruct"),
        num_evolutions=3,
        store_evolutions=True,  # Keep evolution history
        generate_answers=True,  # Generate responses
    )
    
    load >> evolve
```

**Configuration Trade-offs**:
- `num_evolutions`: Higher values (3-5) increase complexity but cost more
- `store_evolutions=True`: Useful for ablation studies, increases data size
- `generate_answers=True`: Convenient for SFT dataset creation

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:74-151]()

### Pattern 2: Zero-Shot Instruction Generation

```python
from distilabel.steps.tasks import MagpieGenerator
from distilabel.models import vLLM

with Pipeline("magpie-generation") as pipeline:
    generator = MagpieGenerator(
        name="generator",
        llm=vLLM(
            model="meta-llama/Meta-Llama-3-8B-Instruct",
            magpie_pre_query_template="llama3",
        ),
        n_turns=2,
        num_rows=10000,
        system_prompt={
            "math": ("You're a math tutor.", 0.4),
            "coding": ("You're a coding assistant.", 0.4),
            "general": ("You're a helpful assistant.", 0.2),
        },
    )
```

**Magpie-Specific Considerations**:
- Requires LLM with `MagpieChatTemplateMixin` (vLLM, TransformersLLM, LlamaCppLLM)
- `magpie_pre_query_template` must match model's chat template format
- System prompt diversity creates topically varied datasets

**Sources**: [src/distilabel/steps/tasks/magpie/generator.py:96-235]()

### Pattern 3: Response Quality Improvement

```python
from distilabel.steps.tasks import EvolQuality

with Pipeline("response-evolution") as pipeline:
    load = LoadDataFromHub(repo_id="instruction-response-pairs")
    
    improve = EvolQuality(
        name="improve",
        llm=InferenceEndpointsLLM(model_id="mistralai/Mixtral-8x7B-Instruct-v0.1"),
        num_evolutions=2,
        store_evolutions=False,  # Only keep final version
        include_original_response=False,
    )
    
    load >> improve
```

**Quality Evolution Strategy**:
- Lower `num_evolutions` (1-2) often sufficient for response improvement
- Use stronger LLMs for evolution than for initial generation
- Combine with quality scoring (see [Feedback and Scoring Tasks](#5.4)) to filter results

**Sources**: [src/distilabel/steps/tasks/evol_quality/base.py:70-103]()

### Pattern 4: Parallel Evolution with Grouping

```python
from distilabel.steps import GroupColumns
from distilabel.steps.tasks import EvolInstruct, EvolQuality

with Pipeline("parallel-evolution") as pipeline:
    load = LoadDataFromHub(repo_id="seed-data")
    
    # Evolve instructions and responses in parallel
    evolve_inst = EvolInstruct(name="evolve_inst", llm=llm1, num_evolutions=2)
    evolve_resp = EvolQuality(name="evolve_resp", llm=llm2, num_evolutions=1)
    
    # Combine evolved versions
    group = GroupColumns(
        name="group",
        columns=["evolved_instruction", "evolved_response"],
        output_columns=["instructions", "responses"],
    )
    
    load >> [evolve_inst, evolve_resp] >> group
```

**Parallel Processing Benefits**:
- Independent evolution of instructions and responses
- Different LLMs/parameters for different evolution aspects
- `GroupColumns` merges parallel branches (see [Data Manipulation Steps](#4.3))

**Sources**: [tests/integration/test_branching_missaligmnent.py:36-51](), [src/distilabel/steps/columns/group.py:26-127]()

## Statistics and Metadata

All evolution tasks add `distilabel_metadata` with generation statistics:

```python
{
    "instruction": "Explain quantum computing",
    "evolved_instruction": "Provide a comprehensive analysis...",
    "model_name": "meta-llama/Meta-Llama-3-70B-Instruct",
    "distilabel_metadata": {
        "statistics_evolve_0": {
            "input_tokens": [45, 67, 89],    # Per evolution
            "output_tokens": [123, 156, 201]
        }
    }
}
```

**Metadata Structure**:
- Key format: `statistics_{task_name}_{replica_id}`
- Lists contain per-evolution statistics
- Useful for cost analysis and quality correlation studies

**Sources**: [src/distilabel/steps/tasks/evol_instruct/base.py:310-328](), [src/distilabel/steps/tasks/evol_quality/base.py:204-257]()

## Key Implementation Files

| File | Primary Classes | Purpose |
|------|----------------|---------|
| [src/distilabel/steps/tasks/evol_instruct/base.py]() | `EvolInstruct` | Instruction evolution via mutation templates |
| [src/distilabel/steps/tasks/evol_instruct/generator.py]() | `EvolInstructGenerator` | Instruction generation from seed texts |
| [src/distilabel/steps/tasks/evol_quality/base.py]() | `EvolQuality` | Response quality evolution |
| [src/distilabel/steps/tasks/magpie/base.py]() | `MagpieBase`, `Magpie` | Pre-query template instruction generation |
| [src/distilabel/steps/tasks/magpie/generator.py]() | `MagpieGenerator` | Magpie generation without seed data |
| [src/distilabel/steps/tasks/evol_instruct/utils.py]() | `MUTATION_TEMPLATES` | Mutation prompt templates |
| [src/distilabel/steps/tasks/evol_quality/utils.py]() | `MUTATION_TEMPLATES` | Quality mutation templates |

**Sources**: [src/distilabel/steps/tasks/__init__.py:15-62]()

---

# Page: Feedback and Scoring Tasks

# Feedback Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/images/sections/how_to_guides/tasks/task_print.png](docs/assets/images/sections/how_to_guides/tasks/task_print.png)
- [src/distilabel/pipeline/batch_manager.py](src/distilabel/pipeline/batch_manager.py)
- [src/distilabel/pipeline/step_wrapper.py](src/distilabel/pipeline/step_wrapper.py)
- [src/distilabel/steps/reward_model.py](src/distilabel/steps/reward_model.py)
- [src/distilabel/steps/tasks/complexity_scorer.py](src/distilabel/steps/tasks/complexity_scorer.py)
- [src/distilabel/steps/tasks/evol_instruct/base.py](src/distilabel/steps/tasks/evol_instruct/base.py)
- [src/distilabel/steps/tasks/evol_instruct/generator.py](src/distilabel/steps/tasks/evol_instruct/generator.py)
- [src/distilabel/steps/tasks/evol_quality/base.py](src/distilabel/steps/tasks/evol_quality/base.py)
- [src/distilabel/steps/tasks/improving_text_embeddings.py](src/distilabel/steps/tasks/improving_text_embeddings.py)
- [src/distilabel/steps/tasks/quality_scorer.py](src/distilabel/steps/tasks/quality_scorer.py)
- [src/distilabel/steps/tasks/ultrafeedback.py](src/distilabel/steps/tasks/ultrafeedback.py)
- [src/distilabel/utils/huggingface.py](src/distilabel/utils/huggingface.py)
- [tests/unit/models/image_generation/huggingface/test_inference_endpoints.py](tests/unit/models/image_generation/huggingface/test_inference_endpoints.py)
- [tests/unit/models/llms/huggingface/test_inference_endpoints.py](tests/unit/models/llms/huggingface/test_inference_endpoints.py)
- [tests/unit/pipeline/test_batch_manager.py](tests/unit/pipeline/test_batch_manager.py)

</details>



This document covers the feedback task ecosystem within distilabel, which provides LLM-powered evaluation, scoring, and assessment capabilities for text outputs. Feedback tasks enable automated quality assessment, preference ranking, and iterative improvement of generated content.

For information about text generation tasks, see [Text Generation Tasks](#5.1). For structured output generation, see [Structured Output Tasks](#5.3).

## Overview

Feedback tasks in distilabel are specialized `Task` implementations that use LLMs to evaluate, score, or provide feedback on text content. These tasks are essential for creating evaluation datasets, implementing preference learning pipelines, and performing automated quality assessment.

## Feedback Task Architecture

The feedback task system is built around the base `Task` class with specialized implementations for different types of evaluation:

```mermaid
graph TB
    Task["Task<br/>(Base Class)"]
    
    UltraFeedback["UltraFeedback<br/>Preference ranking with aspects"]
    ComplexityScorer["ComplexityScorer<br/>Instruction complexity scoring"] 
    QualityScorer["QualityScorer<br/>Response quality scoring"]
    EvolQuality["EvolQuality<br/>Quality-based response evolution"]
    
    Task --> UltraFeedback
    Task --> ComplexityScorer
    Task --> QualityScorer
    Task --> EvolQuality
    
    UltraFeedback --> |"aspects: helpfulness, honesty,<br/>instruction-following, truthfulness,<br/>overall-rating"| Aspects["Evaluation Aspects"]
    
    ComplexityScorer --> |"scores: List[float]"| ComplexityOutput["Complexity Scores"]
    QualityScorer --> |"scores: List[float]"| QualityOutput["Quality Scores"] 
    EvolQuality --> |"evolved_response/s"| EvolvedOutput["Evolved Content"]
```

**Sources:** [src/distilabel/steps/tasks/ultrafeedback.py:29-188](), [src/distilabel/steps/tasks/complexity_scorer.py:39-127](), [src/distilabel/steps/tasks/quality_scorer.py:36-147](), [src/distilabel/steps/tasks/evol_quality/base.py:32-117]()

## Core Feedback Task Types

### UltraFeedback: Multi-Aspect Preference Ranking

The `UltraFeedback` task implements the UltraFeedback evaluation framework for ranking text generations across multiple quality dimensions.

| Aspect | Description | Output Columns |
|--------|-------------|----------------|
| `helpfulness` | Evaluates practical utility | `types`, `rationales`, `ratings`, `rationales-for-ratings` |
| `honesty` | Assesses truthfulness and certainty | `ratings`, `rationales` |
| `instruction-following` | Measures adherence to instructions | `ratings`, `rationales` |
| `truthfulness` | Evaluates factual accuracy | `types`, `rationales`, `ratings`, `rationales-for-ratings` |
| `overall-rating` | Provides holistic assessment | `ratings`, `rationales` |

```mermaid
graph LR
    Input["Input:<br/>instruction + generations"]
    
    UltraFeedback["UltraFeedback"]
    
    Template["Jinja2 Template<br/>(aspect-specific)"]
    
    LLM["LLM Evaluation"]
    
    Parser["Output Parser<br/>(structured/regex)"]
    
    Output["Output:<br/>ratings + rationales"]
    
    Input --> UltraFeedback
    UltraFeedback --> Template
    Template --> LLM
    LLM --> Parser
    Parser --> Output
    
    UltraFeedback --> |"self.aspect"| AspectSelection["Aspect Selection:<br/>helpfulness, honesty,<br/>instruction-following,<br/>truthfulness, overall-rating"]
```

**Sources:** [src/distilabel/steps/tasks/ultrafeedback.py:29-494](), [src/distilabel/steps/tasks/ultrafeedback.py:190-197](), [src/distilabel/steps/tasks/ultrafeedback.py:378-451]()

### Scoring Tasks: Complexity and Quality Assessment

Both `ComplexityScorer` and `QualityScorer` follow similar patterns for numerical assessment:

```mermaid
graph TB
    subgraph "ComplexityScorer Flow"
        CInput["instructions: List[str]"]
        CTemplate["complexity-scorer.jinja2"]
        CParser["_PARSE_SCORE_LINE_REGEX"]
        COutput["scores: List[float]"]
        
        CInput --> CTemplate
        CTemplate --> CParser  
        CParser --> COutput
    end
    
    subgraph "QualityScorer Flow"
        QInput["instruction + responses"]
        QTemplate["quality-scorer.jinja2"] 
        QParser["_PARSE_SCORE_LINE_REGEX"]
        QOutput["scores: List[float]"]
        
        QInput --> QTemplate
        QTemplate --> QParser
        QParser --> QOutput
    end
    
    SharedRegex["_PARSE_SCORE_LINE_REGEX<br/>r'\[\\d+\] score: (\\d+)'"]
    
    CParser -.-> SharedRegex
    QParser -.-> SharedRegex
```

**Sources:** [src/distilabel/steps/tasks/complexity_scorer.py:36-37](), [src/distilabel/steps/tasks/quality_scorer.py:33](), [src/distilabel/steps/tasks/complexity_scorer.py:185-193](), [src/distilabel/steps/tasks/quality_scorer.py:207-216]()

### EvolQuality: Iterative Quality Improvement

The `EvolQuality` task implements response evolution through quality-focused mutations:

```mermaid
graph TD
    InputResponse["Input:<br/>instruction + response"]
    
    MutationTemplates["MUTATION_TEMPLATES<br/>(quality-focused)"]
    
    Evolution["Evolution Loop<br/>(num_evolutions iterations)"]
    
    RandomMutation["_apply_random_mutation()<br/>numpy.random.choice()"]
    
    LLMGeneration["LLM Generation<br/>(evolved response)"]
    
    OutputLogic{"store_evolutions?"}
    
    SingleResponse["evolved_response: str"]
    AllResponses["evolved_responses: List[str]"]
    
    InputResponse --> Evolution
    Evolution --> RandomMutation
    RandomMutation --> MutationTemplates
    MutationTemplates --> LLMGeneration
    LLMGeneration --> OutputLogic
    
    OutputLogic -->|False| SingleResponse
    OutputLogic -->|True| AllResponses
```

**Sources:** [src/distilabel/steps/tasks/evol_quality/base.py:119-128](), [src/distilabel/steps/tasks/evol_quality/base.py:187-202](), [src/distilabel/steps/tasks/evol_quality/base.py:204-257]()

## Common Patterns and Implementation Details

### Structured Output Support

Most feedback tasks support structured output generation for reliable parsing:

| Task | Structured Output Schema | Fallback Parsing |
|------|-------------------------|------------------|
| `UltraFeedback` | JSON with `ratings`/`rationales` arrays | Regex pattern matching |
| `ComplexityScorer` | JSON with `scores` array | Line-by-line regex parsing |
| `QualityScorer` | JSON with `scores` array | Line-by-line regex parsing |

**Sources:** [src/distilabel/steps/tasks/ultrafeedback.py:378-451](), [src/distilabel/steps/tasks/complexity_scorer.py:195-224](), [src/distilabel/steps/tasks/quality_scorer.py:218-247]()

### Template-Based Prompt Generation

All feedback tasks use Jinja2 templates for consistent prompt formatting:

```mermaid
graph LR
    TemplateDir["distilabel/steps/tasks/templates/"]
    
    UltraTemplates["ultrafeedback/<br/>aspect.jinja2"]
    ComplexityTemplate["complexity-scorer.jinja2"] 
    QualityTemplate["quality-scorer.jinja2"]
    
    LoadMethod["load() method"]
    TemplateInstance["Template instance"]
    FormatInput["format_input() method"]
    
    TemplateDir --> UltraTemplates
    TemplateDir --> ComplexityTemplate
    TemplateDir --> QualityTemplate
    
    UltraTemplates --> LoadMethod
    ComplexityTemplate --> LoadMethod
    QualityTemplate --> LoadMethod
    
    LoadMethod --> TemplateInstance
    TemplateInstance --> FormatInput
```

**Sources:** [src/distilabel/steps/tasks/ultrafeedback.py:215-224](), [src/distilabel/steps/tasks/complexity_scorer.py:136-144](), [src/distilabel/steps/tasks/quality_scorer.py:156-164]()

## Usage Examples

### Multi-Aspect Evaluation with UltraFeedback

```python
from distilabel.steps.tasks import UltraFeedback
from distilabel.models import InferenceEndpointsLLM

# Helpfulness evaluation
ultrafeedback = UltraFeedback(
    llm=InferenceEndpointsLLM(
        model_id="meta-llama/Meta-Llama-3.1-70B-Instruct"
    ),
    aspect="helpfulness"
)

# Input: instruction + multiple generations to compare
result = ultrafeedback.process([{
    "instruction": "Explain quantum computing",
    "generations": ["response1", "response2", "response3"]
}])
```

### Quality-Based Response Evolution

```python
from distilabel.steps.tasks import EvolQuality

evol_quality = EvolQuality(
    llm=llm,
    num_evolutions=3,
    store_evolutions=True
)

# Iteratively improve response quality
result = evol_quality.process([{
    "instruction": "Write a tutorial",
    "response": "initial response"
}])
```

**Sources:** [src/distilabel/steps/tasks/ultrafeedback.py:136-174](), [src/distilabel/steps/tasks/evol_quality/base.py:70-103]()

---

# Page: Structured Output Tasks

# Structured Output Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/how_to_guides/advanced/structured_generation.md](docs/sections/how_to_guides/advanced/structured_generation.md)
- [src/distilabel/steps/tasks/base.py](src/distilabel/steps/tasks/base.py)
- [src/distilabel/steps/tasks/text_generation.py](src/distilabel/steps/tasks/text_generation.py)
- [src/distilabel/utils/chat.py](src/distilabel/utils/chat.py)
- [tests/integration/test_offline_batch_generation.py](tests/integration/test_offline_batch_generation.py)
- [tests/unit/steps/tasks/evol_instruct/test_base.py](tests/unit/steps/tasks/evol_instruct/test_base.py)
- [tests/unit/steps/tasks/evol_instruct/test_generator.py](tests/unit/steps/tasks/evol_instruct/test_generator.py)
- [tests/unit/steps/tasks/evol_quality/test_base.py](tests/unit/steps/tasks/evol_quality/test_base.py)
- [tests/unit/steps/tasks/test_base.py](tests/unit/steps/tasks/test_base.py)
- [tests/unit/steps/tasks/test_improving_text_embeddings.py](tests/unit/steps/tasks/test_improving_text_embeddings.py)
- [tests/unit/steps/tasks/test_instruction_backtranslation.py](tests/unit/steps/tasks/test_instruction_backtranslation.py)
- [tests/unit/steps/tasks/test_structured_generation.py](tests/unit/steps/tasks/test_structured_generation.py)
- [tests/unit/steps/tasks/test_text_generation.py](tests/unit/steps/tasks/test_text_generation.py)
- [tests/unit/steps/tasks/test_ultrafeedback.py](tests/unit/steps/tasks/test_ultrafeedback.py)
- [tests/unit/utils/test_chat.py](tests/unit/utils/test_chat.py)

</details>



Structured Output Tasks in distilabel provide a way to generate structured data (like JSON objects or text matching specific patterns) from Large Language Models (LLMs). Unlike free-form text generation, structured output ensures that LLM responses conform to a predefined schema or pattern, making them easier to parse, validate, and use in downstream applications.

For related topics, see [Text Generation Tasks](#5.1) and [Feedback Tasks](#5.2).

## Overview of Structured Output in distilabel

distilabel supports two main approaches for generating structured outputs from LLMs:

1. **JSON generation** - Generates valid JSON objects that conform to a specified schema (typically defined using Pydantic models)
2. **Regex pattern matching** - Generates text that matches a specified regular expression pattern

This functionality is primarily implemented through integration with the [Outlines](https://github.com/outlines-dev/outlines) library, which provides guided decoding to ensure outputs meet structural requirements.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Prompt["Prompt: Create a user profile"]
    end
    
    subgraph "distilabel Structured Output"
        StructuredTask["StructuredOutputTask"]
        OutlinesIntegration["Outlines Integration"]
        
        StructuredTask --> OutlinesIntegration
    end
    
    subgraph "LLM Integration"
        TransformersLLM["TransformersLLM"]
        LlamaCppLLM["LlamaCppLLM"]
        VLLM["vLLM"]
        
        OutlinesIntegration --> TransformersLLM
        OutlinesIntegration --> LlamaCppLLM
        OutlinesIntegration --> VLLM
    end
    
    subgraph "Structured Output"
        JSON["JSON Output\n{\"name\": \"Alice\", \"id\": 123}"]
        RegexPattern["Regex Pattern Match\n192.168.1.1"]
    end
    
    Prompt --> StructuredTask
    TransformersLLM --> JSON
    LlamaCppLLM --> RegexPattern
    VLLM --> JSON
```

Sources: [src/distilabel/steps/tasks/structured_outputs/outlines.py:135-199]()

## Supported Structured Output Types

### JSON Schema-based Output

JSON schema-based output ensures that the LLM generates a valid JSON object that conforms to a specified schema. This is typically defined using a Pydantic model:

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    last_name: str
    id: int

# Can be passed to the LLM's structured_output parameter
structured_output = {"format": "json", "schema": User}
```

Behind the scenes, distilabel converts the Pydantic model to a JSON schema that guides the generation process. The generated output will be a valid JSON object with the required fields and data types.

### Regex Pattern-based Output

Regex pattern-based output ensures that the LLM generates text that matches a specified regular expression pattern:

```python
# Can be passed to the LLM's structured_output parameter
structured_output = {
    "format": "regex", 
    "schema": r"((25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(25[0-5]|2[0-4]\d|[01]?\d\d?)"
}
```

This approach is useful for generating specific formats like IP addresses, URLs, or any other pattern that can be described by a regular expression.

Sources: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:28-33](), [tests/unit/steps/tasks/structured_outputs/test_outlines.py:106-122]()

## Architecture and Implementation

The structured output functionality in distilabel is mainly implemented through the Outlines integration, which modifies the decoding process of LLMs to ensure they generate outputs conforming to the specified format.

```mermaid
classDiagram
    class "OutlinesStructuredOutputType" {
        <<TypeAlias>>
        format: str
        schema: Union[BaseModel, str]
        whitespace_pattern: Optional[str]
    }
    
    class "prepare_guided_output" {
        <<function>>
        +structured_output: OutlinesStructuredOutputType
        +framework: Frameworks
        +llm: Union[_vLLM, Pipeline, Llama]
        +return Dict[str, Any]
    }
    
    class "model_to_schema" {
        <<function>>
        +schema: Type[BaseModel]
        +return Dict[str, Any]
    }
    
    class "LLM" {
        <<abstract>>
        +structured_output: Optional[OutlinesStructuredOutputType]
        +_prepare_structured_output()
    }
    
    class "TransformersLLM" {
        +_prefix_allowed_tokens_fn: Union[Callable, None]
        +_logits_processor: Union[Callable, None]
    }
    
    class "LlamaCppLLM" {
        +_logits_processor: Optional[LogitsProcessorList]
    }
    
    LLM <|-- TransformersLLM
    LLM <|-- LlamaCppLLM
    TransformersLLM --> prepare_guided_output: uses
    LlamaCppLLM --> prepare_guided_output: uses
    prepare_guided_output --> OutlinesStructuredOutputType: processes
    prepare_guided_output --> model_to_schema: uses for JSON schemas
```

Sources: [src/distilabel/steps/tasks/structured_outputs/outlines.py:62-64](), [src/distilabel/steps/tasks/structured_outputs/outlines.py:135-199](), [src/distilabel/models/llms/huggingface/transformers.py:303-323](), [src/distilabel/models/llms/llamacpp.py:392-411]()

### Core Components

1. **OutlinesStructuredOutputType** - A TypeAlias defining the configuration for structured output:
   - `format`: Either "json" or "regex"
   - `schema`: A Pydantic BaseModel class or a regex pattern string
   - `whitespace_pattern` (optional): A pattern to allow for whitespace in JSON generation

2. **prepare_guided_output** - The central function that prepares the LLM to generate guided output:
   - Takes the structured output configuration, the framework ("transformers", "llamacpp", "vllm"), and the LLM instance
   - Returns a processor object that can guide token generation and, for JSON, the schema as a dictionary

3. **Integration with LLMs** - Each supported LLM implementation has methods to configure and use the structured output functionality:
   - `TransformersLLM` uses either `_prefix_allowed_tokens_fn` or `_logits_processor` depending on the Outlines version
   - `LlamaCppLLM` uses `_logits_processor` to guide token generation

Sources: [src/distilabel/steps/tasks/structured_outputs/outlines.py:135-199](), [src/distilabel/models/llms/huggingface/transformers.py:113-116]()

## Framework Support

distilabel supports structured output generation across several LLM frameworks:

| Framework | Integration Method | JSON Support | Regex Support |
|-----------|-------------------|-------------|--------------|
| Transformers | Logits processor or prefix allowed tokens | ✓ | ✓ |
| LlamaCpp | Logits processor | ✓ | ✓ |
| vLLM | Logits processor | ✓ | ✓ |
| MLX | Not implemented | ✗ | ✗ |
| LiteLLM | Uses Instructor | ✓ | ✗ |

The integration method depends on the Outlines version being used. In versions below 0.1.0, the framework-specific integration classes are used. In versions 0.1.0 and above, a more unified approach with tokenizer-based processors is used.

Sources: [src/distilabel/steps/tasks/structured_outputs/outlines.py:67-114](), [src/distilabel/models/llms/mlx.py:204-206](), [src/distilabel/models/llms/litellm.py:90-94]()

## Implementation Details

### Framework-specific Processors

For each supported framework, distilabel selects the appropriate processor classes from Outlines:

```python
# For Outlines versions below 0.1.0
processors = {
    "transformers": (
        "outlines.integrations.transformers",
        "JSONPrefixAllowedTokens",
        "RegexPrefixAllowedTokens",
    ),
    "llamacpp": (
        "outlines.integrations.llamacpp",
        "JSONLogitsProcessor",
        "RegexLogitsProcessor",
    ),
    "vllm": (
        "outlines.integrations.vllm",
        "JSONLogitsProcessor",
        "RegexLogitsProcessor",
    ),
}

# For Outlines versions 0.1.0 and above
processors = {
    "transformers": (
        "outlines.processors",
        "JSONLogitsProcessor",
        "RegexLogitsProcessor",
    ),
    # Similar for llamacpp and vllm
}
```

Sources: [src/distilabel/steps/tasks/structured_outputs/outlines.py:67-104]()

### Processor Initialization

The processors are initialized with the schema and the appropriate model or tokenizer:

```mermaid
sequenceDiagram
    participant LLM as "LLM Implementation"
    participant OutlinesIntegration as "prepare_guided_output"
    participant TokenizerAdapter as "Tokenizer Adapter"
    participant Processor as "JSON/Regex Processor"
    
    LLM->>OutlinesIntegration: Call with structured_output config
    
    alt Outlines version < 0.1.0
        OutlinesIntegration->>Processor: Initialize with (schema, model)
    else Outlines version >= 0.1.0
        OutlinesIntegration->>TokenizerAdapter: Get tokenizer from model
        TokenizerAdapter-->>OutlinesIntegration: Return adapted tokenizer
        OutlinesIntegration->>Processor: Initialize with (schema, tokenizer)
    end
    
    Processor-->>OutlinesIntegration: Return processor
    OutlinesIntegration-->>LLM: Return processor and schema
    
    LLM->>LLM: Configure for structured generation
```

Sources: [src/distilabel/steps/tasks/structured_outputs/outlines.py:117-133](), [src/distilabel/steps/tasks/structured_outputs/outlines.py:160-195]()

## Usage Examples

### JSON Schema Example

```python
from pydantic import BaseModel
from distilabel.models.llms import TransformersLLM
from distilabel.typing import OutlinesStructuredOutputType

# Define a schema using Pydantic
class User(BaseModel):
    name: str
    last_name: str
    id: int

# Initialize the LLM with structured output configuration
llm = TransformersLLM(
    model="mistralai/Mistral-7B-Instruct-v0.1",
    structured_output=OutlinesStructuredOutputType(
        format="json", 
        schema=User
    )
)

llm.load()

# Generate structured output
result = llm.generate(
    inputs=[[
        {"role": "system", "content": ""}, 
        {"role": "user", "content": "Create a user profile with the fields name, last_name and id"}
    ]]
)
```

### Regex Pattern Example

```python
from distilabel.models.llms import LlamaCppLLM
from distilabel.typing import OutlinesStructuredOutputType

# IP address regex pattern
ip_pattern = r"((25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(25[0-5]|2[0-4]\d|[01]?\d\d?)"

# Initialize the LLM with structured output configuration
llm = LlamaCppLLM(
    model_path="/path/to/model.gguf",
    structured_output=OutlinesStructuredOutputType(
        format="regex", 
        schema=ip_pattern
    )
)

llm.load()

# Generate IP address
result = llm.generate(
    inputs=[[
        {"role": "system", "content": ""}, 
        {"role": "user", "content": "What is the IP address of the Google DNS server?"}
    ]]
)
```

Sources: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:105-163]()

## Serialization and Deserialization

Structured output configurations can be serialized and deserialized, allowing LLMs with structured output capabilities to be saved and loaded:

```python
# Serialization
llm = TransformersLLM(
    model="mistralai/Mistral-7B-Instruct-v0.1",
    structured_output={"format": "json", "schema": User}
)
serialized_data = llm.dump()

# Deserialization
loaded_llm = TransformersLLM.from_dict(serialized_data)
```

When serializing a structured output configuration with a Pydantic model, the model is converted to a JSON schema representation. This allows the configuration to be properly serialized and deserialized.

Sources: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:164-179](), [tests/unit/steps/tasks/structured_outputs/test_outlines.py:180-189]()

## Conclusion

Structured Output Tasks in distilabel provide a powerful way to generate structured data from LLMs, ensuring that outputs conform to predefined schemas or patterns. By leveraging the Outlines library and implementing framework-specific integrations, distilabel offers a consistent interface for structured output generation across different LLM backends.

This functionality is particularly valuable for applications that need to extract structured information from natural language or generate data in specific formats for downstream processing.

---

# Page: Embedding Generation Tasks

# Embedding Generation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/images/sections/how_to_guides/tasks/task_print.png](docs/assets/images/sections/how_to_guides/tasks/task_print.png)
- [src/distilabel/steps/tasks/complexity_scorer.py](src/distilabel/steps/tasks/complexity_scorer.py)
- [src/distilabel/steps/tasks/evol_instruct/base.py](src/distilabel/steps/tasks/evol_instruct/base.py)
- [src/distilabel/steps/tasks/evol_instruct/generator.py](src/distilabel/steps/tasks/evol_instruct/generator.py)
- [src/distilabel/steps/tasks/evol_quality/base.py](src/distilabel/steps/tasks/evol_quality/base.py)
- [src/distilabel/steps/tasks/improving_text_embeddings.py](src/distilabel/steps/tasks/improving_text_embeddings.py)
- [src/distilabel/steps/tasks/quality_scorer.py](src/distilabel/steps/tasks/quality_scorer.py)
- [src/distilabel/steps/tasks/ultrafeedback.py](src/distilabel/steps/tasks/ultrafeedback.py)
- [tests/unit/steps/tasks/structured_outputs/test_outlines.py](tests/unit/steps/tasks/structured_outputs/test_outlines.py)
- [tests/unit/steps/tasks/test_generate_embeddings.py](tests/unit/steps/tasks/test_generate_embeddings.py)
- [tests/unit/steps/test_reward_model.py](tests/unit/steps/test_reward_model.py)

</details>



This document covers tasks for generating embeddings and synthetic data for embedding model training. These tasks fall into two categories: (1) synthetic data generation tasks that create training datasets for embedding models using LLMs, and (2) direct embedding generation tasks that produce embeddings from text.

For general information about tasks and LLM integration, see [Tasks](#5). For text generation tasks, see [Text Generation Tasks](#5.2).

## Overview

Embedding generation tasks in distilabel serve two primary purposes:

1. **Synthetic Data Generation**: Generate training data (queries, documents, positive/negative pairs) for embedding model training using LLMs
2. **Direct Embedding Generation**: Generate embeddings from text using pre-trained models

The synthetic data generation tasks are based on the paper "Improving Text Embeddings with Large Language Models" and include task-specific generators for text retrieval, text matching, and text classification scenarios.

```mermaid
graph TB
    subgraph "Embedding Generation Tasks"
        subgraph "Synthetic Data Generation"
            EmbeddingTaskGenerator["EmbeddingTaskGenerator<br/>GeneratorTask"]
            GenerateTextRetrievalData["GenerateTextRetrievalData<br/>Task"]
            GenerateShortTextMatchingData["GenerateShortTextMatchingData<br/>Task"]
            GenerateLongTextMatchingData["GenerateLongTextMatchingData<br/>Task"]
            GenerateTextClassificationData["GenerateTextClassificationData<br/>Task"]
        end
        
        subgraph "Direct Embedding Generation"
            GenerateEmbeddings["GenerateEmbeddings<br/>Task"]
        end
        
        subgraph "Base Classes"
            JSONFormatter["_JSONFormatter<br/>Output Parsing"]
            EmbeddingDataGeneration["_EmbeddingDataGeneration<br/>Task Base"]
            EmbeddingDataGenerator["_EmbeddingDataGenerator<br/>GeneratorTask Base"]
        end
    end
    
    EmbeddingTaskGenerator --> EmbeddingDataGenerator
    GenerateTextRetrievalData --> EmbeddingDataGeneration
    GenerateShortTextMatchingData --> EmbeddingDataGeneration
    GenerateLongTextMatchingData --> EmbeddingDataGeneration
    GenerateTextClassificationData --> EmbeddingDataGeneration
    
    EmbeddingDataGeneration --> JSONFormatter
    EmbeddingDataGenerator --> JSONFormatter
```

**Sources:** [src/distilabel/steps/tasks/improving_text_embeddings.py:1-30](), [src/distilabel/steps/tasks/improving_text_embeddings.py:108-232](), [tests/unit/steps/tasks/test_generate_embeddings.py:1-46]()

## GenerateSentencePair Task

The `GenerateSentencePair` class is the primary embedding task implementation. It generates positive and optionally negative sentences based on an anchor sentence, with configurable generation strategies.

### Core Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        Anchor["anchor<br/>Input Column"]
        Context["context<br/>Optional Guide"]
        Template["generate-sentence-pair.jinja2<br/>Input Template"]
    end
    
    subgraph "GenerateSentencePair Class"
        FormatInput["format_input()<br/>Creates ChatType"]
        SystemPrompt["POSITIVE_SYSTEM_PROMPT<br/>POSITIVE_NEGATIVE_SYSTEM_PROMPT"]
        ActionSentences["GENERATION_ACTION_SENTENCES<br/>Action Mapping"]
    end
    
    subgraph "LLM Generation"
        LLMCall["LLM.generate()<br/>Text Generation"]
        StructuredMode["Structured Output<br/>JSON Schema"]
        RegexMode["Regex Parsing<br/>POSITIVE_NEGATIVE_PAIR_REGEX"]
    end
    
    subgraph "Output Processing"
        FormatOutput["format_output()<br/>Parse Results"]
        Positive["positive<br/>Output Column"]
        Negative["negative<br/>Output Column"]
        ModelName["model_name<br/>Output Column"]
    end
    
    Anchor --> FormatInput
    Context --> Template
    Template --> FormatInput
    FormatInput --> SystemPrompt
    FormatInput --> ActionSentences
    
    SystemPrompt --> LLMCall
    LLMCall --> StructuredMode
    LLMCall --> RegexMode
    
    StructuredMode --> FormatOutput
    RegexMode --> FormatOutput
    FormatOutput --> Positive
    FormatOutput --> Negative
    FormatOutput --> ModelName
```

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:74-410](), [src/distilabel/steps/tasks/templates/generate-sentence-pair.jinja2:1-12]()

### Generation Actions

The task supports four distinct generation actions, each with specific semantic relationships:

| Action | Description | Action Sentence |
|--------|-------------|-----------------|
| `paraphrase` | Generate paraphrases of the anchor | "paraphrase" |
| `semantically-similar` | Generate semantically similar sentences | "be semantically similar to" |
| `query` | Generate queries for which the anchor is relevant | "be a query for" |
| `answer` | Generate answers for which the anchor is a question | "be an answer for" |

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:33-45]()

### Configuration Options

The `GenerateSentencePair` task provides several configuration attributes:

```python
class GenerateSentencePair(Task):
    triplet: bool = False                    # Generate negative sentences
    action: GenerationAction                 # Type of generation
    hard_negative: bool = False              # Generate hard negatives  
    context: str = ""                        # Optional context guidance
```

#### Triplet Mode

When `triplet=True`, the task generates both positive and negative sentences. The negative generation style is controlled by the `hard_negative` parameter:

- **Standard Negatives**: Unrelated sentences that "can use similar words but must not be related to the anchor sentence"
- **Hard Negatives**: Challenging negatives that "use similar keywords or phrases" and have "similar grammatical structure" but are not actually related

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:53-63](), [src/distilabel/steps/tasks/sentence_transformers.py:260-263]()

#### Context Guidance

The optional `context` parameter provides additional guidance to the LLM for more specific generation behavior. When provided, it's included in both the system prompt and the input template.

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:71](), [src/distilabel/steps/tasks/sentence_transformers.py:295-300]()

## Input and Output Processing

### Input Format

The task requires a single input column:

- `anchor` (str): The anchor sentence for which to generate positive/negative pairs

The input is formatted using a Jinja2 template that optionally includes context information.

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:280-282](), [src/distilabel/steps/tasks/templates/generate-sentence-pair.jinja2:1-12]()

### Output Format

The task produces these output columns:

- `positive` (str): The positive sentence related to the anchor
- `negative` (str): The negative sentence (only when `triplet=True`) 
- `model_name` (str): The name of the LLM used for generation

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:322-327]()

### Output Parsing

The task supports two output parsing modes:

1. **Regex Parsing**: Uses `POSITIVE_NEGATIVE_PAIR_REGEX` to extract sections marked with `## Positive` and `## Negative`
2. **Structured Output**: Uses JSON schema to enforce structured responses when `use_default_structured_output=True`

```mermaid
graph TB
    subgraph "Output Parsing Flow"
        LLMOutput["LLM Raw Output"]
        CheckStructured{"use_default_structured_output?"}
        
        subgraph "Structured Path"
            JSONParse["orjson.loads()"]
            StructuredResult["Direct Dictionary"]
        end
        
        subgraph "Regex Path"
            RegexMatch["POSITIVE_NEGATIVE_PAIR_REGEX.search()"]
            ExtractGroups["match.groups()"]
            RegexResult["Extracted Sentences"]
        end
        
        FormatResult["Formatted Output Dictionary"]
    end
    
    LLMOutput --> CheckStructured
    CheckStructured -->|True| JSONParse
    CheckStructured -->|False| RegexMatch
    
    JSONParse --> StructuredResult
    RegexMatch --> ExtractGroups
    ExtractGroups --> RegexResult
    
    StructuredResult --> FormatResult
    RegexResult --> FormatResult
```

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:329-410](), [src/distilabel/steps/tasks/sentence_transformers.py:35-38]()

## Integration with Pipeline System

Embedding tasks integrate seamlessly with distilabel's pipeline system, allowing them to be chained with other steps for comprehensive data processing workflows.

### Usage Example

```python
from distilabel.steps.tasks import GenerateSentencePair
from distilabel.models import InferenceEndpointsLLM

# Configure the task
generate_pairs = GenerateSentencePair(
    triplet=True,
    action="query", 
    hard_negative=True,
    context="Argilla is an open-source data curation platform for LLMs.",
    llm=InferenceEndpointsLLM(
        model_id="meta-llama/Meta-Llama-3.1-70B-Instruct",
    ),
    use_default_structured_output=True
)
```

This configuration would generate query-document pairs with hard negatives, guided by the provided context about Argilla, using structured JSON output.

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:213-257]()

## Structured Output Schema

When using structured output mode, the task defines JSON schemas that vary based on the triplet configuration:

### Pair Schema (triplet=False)
```json
{
    "properties": {
        "positive": {"title": "Positive", "type": "string"}
    },
    "required": ["positive"],
    "title": "Schema", 
    "type": "object"
}
```

### Triplet Schema (triplet=True)
```json
{
    "properties": {
        "positive": {"title": "Positive", "type": "string"},
        "negative": {"title": "Negative", "type": "string"}
    },
    "required": ["positive", "negative"],
    "title": "Schema",
    "type": "object" 
}
```

**Sources:** [src/distilabel/steps/tasks/sentence_transformers.py:369-392]()

---

# Page: LLM Integration

# LLM Integration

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
- [src/distilabel/models/base_clients/inference_endpoints.py](src/distilabel/models/base_clients/inference_endpoints.py)
- [src/distilabel/models/llms/base.py](src/distilabel/models/llms/base.py)
- [src/distilabel/models/llms/huggingface/inference_endpoints.py](src/distilabel/models/llms/huggingface/inference_endpoints.py)
- [src/distilabel/models/llms/openai.py](src/distilabel/models/llms/openai.py)
- [src/distilabel/models/llms/utils.py](src/distilabel/models/llms/utils.py)
- [src/distilabel/models/llms/vllm.py](src/distilabel/models/llms/vllm.py)
- [src/distilabel/typing/models.py](src/distilabel/typing/models.py)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)
- [tests/unit/models/llms/test_openai.py](tests/unit/models/llms/test_openai.py)
- [tests/unit/models/llms/test_vllm.py](tests/unit/models/llms/test_vllm.py)

</details>



The LLM integration layer in distilabel provides a unified interface for interacting with 13+ Large Language Model providers and local inference engines. This abstraction enables seamless switching between providers, supports advanced features like structured output generation and offline batch processing, and handles both synchronous and asynchronous execution patterns.

**Key Features:**
- Unified API across all LLM providers
- Support for both cloud APIs (OpenAI, Anthropic, Cohere, etc.) and local inference (vLLM, llama.cpp, Transformers)
- Structured output generation via `outlines` or `instructor`
- Offline batch generation for cost optimization
- Asynchronous execution for API providers
- Comprehensive token usage tracking

For details on using LLMs within Tasks, see [Tasks](#5). For Task-specific LLM usage patterns, see [Task Architecture](#5.1).

## Architecture Overview

The LLM integration system is built around two base classes—`LLM` (synchronous) and `AsyncLLM` (asynchronous)—with provider-specific implementations that inherit from these bases.

### LLM Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        LLM["LLM<br/>(Synchronous Base)"]
        AsyncLLM["AsyncLLM<br/>(Asynchronous Base)"]
    end
    
    subgraph "Cloud/API Providers"
        OpenAILLM["OpenAILLM"]
        AnthropicLLM["AnthropicLLM"]
        CohereLLM["CohereLLM"]
        MistralLLM["MistralLLM"]
        GroqLLM["GroqLLM"]
        VertexAILLM["VertexAILLM"]
    end
    
    subgraph "Hugging Face Integrations"
        InferenceEndpointsLLM["InferenceEndpointsLLM"]
        TransformersLLM["TransformersLLM"]
    end
    
    subgraph "Local Inference Engines"
        vLLM["vLLM"]
        LlamaCppLLM["LlamaCppLLM"]
        OllamaLLM["OllamaLLM"]
        MLXLLM["MLXLLM"]
    end
    
    LLM --> vLLM
    LLM --> TransformersLLM
    LLM --> LlamaCppLLM
    LLM --> MLXLLM
    
    AsyncLLM --> OpenAILLM
    AsyncLLM --> AnthropicLLM
    AsyncLLM --> CohereLLM
    AsyncLLM --> MistralLLM
    AsyncLLM --> GroqLLM
    AsyncLLM --> VertexAILLM
    AsyncLLM --> InferenceEndpointsLLM
    AsyncLLM --> OllamaLLM
```

**Sources**: [src/distilabel/models/llms/base.py:59-425](), [src/distilabel/models/llms/openai.py:49-778](), [src/distilabel/models/llms/vllm.py:70-736](), [pyproject.toml:76-106]()

### Generation Flow

```mermaid
graph TB
    Task["Task<br/>(TextGeneration, ChatGeneration, etc.)"] --> ProcessBatch["process(batch)"]
    ProcessBatch --> FormatInputs["format_input() for each row"]
    FormatInputs --> LLMGenerateOutputs["llm.generate_outputs(inputs)"]
    
    LLMGenerateOutputs --> CheckOffline{"use_offline_batch_generation?"}
    
    CheckOffline -->|"Yes"| OfflineBatch["offline_batch_generate()"]
    CheckOffline -->|"No"| CheckType{"LLM Type?"}
    
    CheckType -->|"AsyncLLM"| AsyncGenerate["AsyncLLM.generate()"]
    CheckType -->|"LLM"| SyncGenerate["LLM.generate()"]
    
    AsyncGenerate --> AGenerate["_agenerate()"]
    AGenerate --> ProviderAGenerate["agenerate() per input"]
    
    SyncGenerate --> ProviderGenerate["generate() with all inputs"]
    
    ProviderAGenerate --> GenerateOutput["GenerateOutput[]"]
    ProviderGenerate --> GenerateOutput
    OfflineBatch --> GenerateOutput
    
    GenerateOutput --> FormatOutput["format_output()"]
    FormatOutput --> AddMetadata["Add to distilabel_metadata"]
```

**Sources**: [src/distilabel/models/llms/base.py:163-189](), [src/distilabel/models/llms/base.py:307-425](), [src/distilabel/models/llms/openai.py:415-487]()

## Core Concepts

### Base Classes: LLM and AsyncLLM

All LLM implementations inherit from one of two base classes:

- **`LLM`**: Synchronous base class for local inference engines (vLLM, llama.cpp, Transformers)
- **`AsyncLLM`**: Asynchronous base class for API-based providers (OpenAI, Anthropic, Cohere, etc.)

**Core Interface:**

| Component | Purpose |
|-----------|---------|
| `load()` / `unload()` | Lifecycle management (initialize/cleanup resources) |
| `generate()` / `agenerate()` | Core generation method (batch/single input) |
| `model_name` | Property returning model identifier |
| `generate_outputs()` | Main entry point with offline batch support |
| `generation_kwargs` | Runtime parameters for generation (temperature, max_tokens, etc.) |

The `AsyncLLM` subclass enables concurrent processing of multiple inputs through Python's `asyncio`, making it ideal for API providers where network latency dominates.

For detailed implementation guidelines and method signatures, see [LLM Abstraction](#6.1).

**Sources**: [src/distilabel/models/llms/base.py:59-306](), [src/distilabel/models/llms/base.py:307-425]()

### Provider Categories

LLM implementations are organized into three deployment categories:

**Cloud/API Providers:**
- **OpenAI**: GPT-4, GPT-3.5, supports batch API and structured output
- **Anthropic**: Claude models with streaming support
- **Cohere**: Command models for generation and classification
- **Google Vertex AI**: Gemini and PaLM models
- **Mistral AI**: Mistral and Mixtral models
- **Groq**: Ultra-fast inference for Llama and Mixtral

**Hugging Face Ecosystem:**
- **InferenceEndpointsLLM**: Serverless or dedicated endpoints via `huggingface_hub`
- **TransformersLLM**: Local execution using `transformers` library

**Local Inference Engines:**
- **vLLM**: High-throughput serving with PagedAttention
- **llama.cpp**: CPU/GPU inference with quantization support
- **Ollama**: Local model management and serving
- **MLX**: Apple Silicon optimized inference

For complete provider documentation, see [LLM Providers](#6.2).

**Sources**: [pyproject.toml:76-106](), [README.md:84-100]()

### Advanced Features

**Structured Output Generation:**

Distilabel supports constraining LLM outputs to specific formats (JSON schemas, regex patterns) through two backends:

- **`outlines`**: For local models (vLLM, llama.cpp, Transformers) - uses logits processors for guaranteed valid output
- **`instructor`**: For API models (OpenAI, Anthropic) - validates responses against Pydantic schemas with retry logic

See [Structured Output Generation](#6.3) for implementation details.

**Offline Batch Generation:**

Cost-optimized generation for supported API providers (primarily OpenAI). Batch jobs are submitted asynchronously and polled for completion:

1. Submit inputs via `offline_batch_generate()` → raises `DistilabelOfflineBatchGenerationNotFinishedException`
2. Pipeline saves state with `jobs_ids`
3. Resume pipeline → polls for job completion → retrieves results

See [Offline Batch Generation](#6.4) for configuration and usage patterns.

**Token Usage Tracking:**

All LLM implementations return generation statistics including `input_tokens` and `output_tokens` when available. This data is automatically added to `distilabel_metadata` by Tasks for dataset-level analysis.

**Sources**: [src/distilabel/models/llms/base.py:97-108](), [src/distilabel/models/llms/openai.py:415-487](), [src/distilabel/models/llms/utils.py:41-71]()

## Provider Comparison

| Feature | Local (vLLM, llama.cpp) | API (OpenAI, Anthropic) | HF Endpoints |
|---------|-------------------------|-------------------------|--------------|
| **Execution** | Synchronous batching | Async concurrent | Async concurrent |
| **Structured Output** | `outlines` (logits) | `instructor` (validation) | Grammar or `instructor` |
| **Offline Batch** | ❌ | ✅ (OpenAI) | ❌ |
| **Token Tracking** | Via tokenizer | Via API response | Via API response |
| **GPU Management** | ✅ (CUDA placement) | ❌ (cloud) | ✅ (placement groups) |
| **Cost** | Hardware + power | Per-token pricing | Per-token or subscription |
| **Latency** | Low (local) | Network dependent | Network dependent |

**Sources**: [src/distilabel/models/llms/base.py:59-425](), [src/distilabel/models/llms/vllm.py:70-253](), [src/distilabel/models/llms/openai.py:49-778]()

## Integration Examples

### Basic LLM Usage

```python
from distilabel.models.llms import OpenAILLM

# Initialize LLM
llm = OpenAILLM(model="gpt-4-turbo", api_key="your-key")
llm.load()

# Generate responses
outputs = llm.generate_outputs(
    inputs=[[{"role": "user", "content": "Hello world!"}]],
    num_generations=1
)
```

### Structured Output Generation

```python
from pydantic import BaseModel

class User(BaseModel):
    name: str
    age: int

# Configure structured output
llm = OpenAILLM(
    model="gpt-4-turbo",
    structured_output={"schema": User}
)
```

### Runtime Parameter Configuration

```python
# Configure generation parameters
llm = OpenAILLM(
    model="gpt-4-turbo",
    generation_kwargs={
        "temperature": 0.7,
        "max_new_tokens": 512
    }
)
```

**Sources**: [src/distilabel/models/llms/openai.py:82-148](), [src/distilabel/models/llms/vllm.py:117-154](), [docs/sections/how_to_guides/advanced/structured_generation.md:145-187]()

---

# Page: LLM Abstraction

# LLM Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/models/base_clients/inference_endpoints.py](src/distilabel/models/base_clients/inference_endpoints.py)
- [src/distilabel/models/llms/base.py](src/distilabel/models/llms/base.py)
- [src/distilabel/models/llms/huggingface/inference_endpoints.py](src/distilabel/models/llms/huggingface/inference_endpoints.py)
- [src/distilabel/models/llms/openai.py](src/distilabel/models/llms/openai.py)
- [src/distilabel/models/llms/utils.py](src/distilabel/models/llms/utils.py)
- [src/distilabel/models/llms/vllm.py](src/distilabel/models/llms/vllm.py)
- [src/distilabel/typing/models.py](src/distilabel/typing/models.py)
- [tests/unit/models/llms/test_openai.py](tests/unit/models/llms/test_openai.py)
- [tests/unit/models/llms/test_vllm.py](tests/unit/models/llms/test_vllm.py)
- [tests/unit/steps/tasks/structured_outputs/test_outlines.py](tests/unit/steps/tasks/structured_outputs/test_outlines.py)
- [tests/unit/steps/tasks/test_generate_embeddings.py](tests/unit/steps/tasks/test_generate_embeddings.py)
- [tests/unit/steps/test_reward_model.py](tests/unit/steps/test_reward_model.py)

</details>



The LLM abstraction layer provides a unified interface for integrating various Large Language Model providers and frameworks into distilabel pipelines. This document covers the base LLM classes, async patterns for concurrent generation, offline batch generation capabilities, and the type system that supports different input/output formats including structured generation.

For information about specific LLM provider implementations, see [LLM Providers](#6.3). For structured output generation capabilities, see [Structured Output Generation](#6.2).

## Base LLM Classes

The distilabel framework provides two foundational abstract classes that all LLM implementations must inherit from: `LLM` and `AsyncLLM`. These classes establish common interfaces and patterns for model integration.

```mermaid
classDiagram
    class LLM {
        +generation_kwargs: Dict[str, Any]
        +use_offline_batch_generation: bool
        +offline_batch_generation_block_until_done: int
        +jobs_ids: Tuple[str, ...]
        +load() None
        +unload() None
        +model_name() str*
        +generate(inputs, num_generations, **kwargs) List[GenerateOutput]*
        +generate_outputs(inputs, num_generations, **kwargs) List[GenerateOutput]
        +offline_batch_generate(inputs, num_generations, **kwargs) List[GenerateOutput]
        +get_last_hidden_states(inputs) List[HiddenState]
    }
    
    class AsyncLLM {
        +_num_generations_param_supported: bool
        +_event_loop: AbstractEventLoop
        +agenerate(input, num_generations, **kwargs) GenerateOutput*
        +_agenerate(inputs, num_generations, **kwargs) List[GenerateOutput]
        +generate(inputs, num_generations, **kwargs) List[GenerateOutput]
    }
    
    class OpenAILLM {
        +model: str
        +api_key: SecretStr
        +base_url: str
        +structured_output: InstructorStructuredOutputType
        +agenerate(input, num_generations, **kwargs) GenerateOutput
        +offline_batch_generate(inputs, **kwargs) List[GenerateOutput]
    }
    
    class vLLM {
        +model: str
        +structured_output: OutlinesStructuredOutputType
        +_model: _vLLM
        +_tokenizer: PreTrainedTokenizer
        +generate(inputs, num_generations, **kwargs) List[GenerateOutput]
        +prepare_input(input) str
    }
    
    class InferenceEndpointsLLM {
        +model_id: str
        +endpoint_name: str
        +tokenizer_id: str
        +agenerate(input, num_generations, **kwargs) GenerateOutput
    }

    LLM <|-- AsyncLLM
    AsyncLLM <|-- OpenAILLM
    LLM <|-- vLLM
    AsyncLLM <|-- InferenceEndpointsLLM
```

### LLM Base Class

The `LLM` class defines the fundamental interface that all language models must implement. It provides core functionality for loading models, generating outputs, and managing offline batch operations.

Key abstract methods that implementations must provide:
- `model_name` property: Returns the identifier for the specific model
- `generate()` method: Core generation logic for processing multiple inputs

The class also provides concrete methods for:
- `generate_outputs()`: High-level interface that handles both sync and offline batch generation
- `offline_batch_generate()`: Framework for async batch processing
- Resource management through `load()` and `unload()` methods

### AsyncLLM Base Class

The `AsyncLLM` class extends `LLM` to support asynchronous generation patterns. It manages event loops and provides concurrent execution capabilities for improved throughput.

Key features:
- Abstract `agenerate()` method for single input async generation
- Automatic concurrency management via `_agenerate()`
- Event loop lifecycle management
- Fallback support for LLMs that don't support `num_generations` parameter

Sources: [src/distilabel/models/llms/base.py:59-561]()

## Async Generation Patterns

The async generation system enables concurrent processing of multiple inputs, significantly improving throughput for LLM operations. The pattern centers around the `AsyncLLM` class and its event loop management.

```mermaid
flowchart TD
    User["User calls generate()"] --> CheckAsync{"AsyncLLM?"}
    CheckAsync -->|Yes| EventLoop["Get/Create Event Loop"]
    CheckAsync -->|No| SyncGen["Direct generate() call"]
    
    EventLoop --> CreateTasks["Create asyncio.create_task() for each input"]
    CreateTasks --> ParamCheck{"num_generations supported?"}
    
    ParamCheck -->|Yes| TaskPerInput["1 task per input with num_generations"]
    ParamCheck -->|No| TaskPerGeneration["num_generations tasks per input"]
    
    TaskPerInput --> GatherTasks["asyncio.gather(*tasks)"]
    TaskPerGeneration --> GatherTasks
    
    GatherTasks --> MergeResponses["merge_responses() if needed"]
    MergeResponses --> ReturnResults["Return List[GenerateOutput]"]
    
    SyncGen --> ReturnResults
```

### Event Loop Management

The `AsyncLLM` class manages event loops automatically, handling different execution contexts:

- **Running loop detection**: Checks for existing event loops and reuses them when possible
- **New loop creation**: Creates isolated event loops for pipeline execution
- **Lifecycle management**: Properly closes loops when the LLM instance is destroyed

### Concurrent Task Execution

The `_agenerate()` method orchestrates concurrent execution:

1. **Task creation**: Each input gets wrapped in an `asyncio.create_task()`
2. **Parameter handling**: Adapts to LLMs with/without `num_generations` support
3. **Response gathering**: Uses `asyncio.gather()` for concurrent execution
4. **Result merging**: Combines responses when multiple generations per input are requested

Sources: [src/distilabel/models/llms/base.py:307-561](), [src/distilabel/models/llms/base.py:515-561]()

## Offline Batch Generation

Offline batch generation enables processing large datasets through provider-specific batch APIs, allowing for cost-effective and high-throughput generation. The OpenAI Batch API implementation serves as the primary example.

```mermaid
flowchart TD
    StartBatch["offline_batch_generate() called"] --> HasJobIds{"jobs_ids exist?"}
    
    HasJobIds -->|No| CreateJobs["_create_jobs()"]
    HasJobIds -->|Yes| CheckStatus["_check_and_get_batch_results()"]
    
    CreateJobs --> CreateFiles["_create_batch_files()"]
    CreateFiles --> SplitInputs["_create_jsonl_buffers()"]
    SplitInputs --> UploadFiles["Upload to OpenAI Files API"]
    UploadFiles --> CreateBatch["Create Batch API jobs"]
    CreateBatch --> StoreJobIds["Store job IDs"]
    StoreJobIds --> RaiseException["DistilabelOfflineBatchGenerationNotFinishedException"]
    
    CheckStatus --> GetBatch["_get_openai_batch()"]
    GetBatch --> StatusCheck{"Batch Status"}
    
    StatusCheck -->|"validating, in_progress, finalizing"| RaiseException
    StatusCheck -->|"failed, expired, cancelled"| HandleError["Log error / raise RuntimeError"]
    StatusCheck -->|"completed"| RetrieveResults["_retrieve_batch_results()"]
    
    RetrieveResults --> ParseResults["_parse_output()"]
    ParseResults --> SortResults["Sort by custom_id"]
    SortResults --> ReturnOutputs["Return List[GenerateOutput]"]
```

### Batch Job Lifecycle

The offline batch generation follows a two-phase pattern:

**Phase 1 - Job Creation**:
1. Input validation and formatting
2. File size management (splits inputs if > 100MB limit)
3. JSONL file creation and upload
4. Batch job submission
5. Job ID storage

**Phase 2 - Result Retrieval**:
1. Job status polling
2. Result file download
3. Response parsing and sorting
4. Output standardization

### Polling and Recovery

The framework supports automatic polling for batch completion:

- **Configurable intervals**: `offline_batch_generation_block_until_done` parameter
- **Graceful interruption**: Handles SIGINT and KeyboardInterrupt
- **State persistence**: Job IDs stored for pipeline recovery
- **Error handling**: Distinguishes temporary vs permanent failures

Sources: [src/distilabel/models/llms/openai.py:415-778](), [src/distilabel/models/llms/base.py:190-240]()

## Type System and Output Formats

The LLM abstraction uses a comprehensive type system to ensure consistency across different providers and enable structured generation capabilities.

### Core Types

```mermaid
classDiagram
    class FormattedInput {
        <<union>>
        StandardInput
        StructuredInput  
        str
    }
    
    class StandardInput {
        <<alias>>
        ChatType
    }
    
    class StructuredInput {
        <<tuple>>
        +input: StandardInput
        +structured_output: StructuredOutputType
    }
    
    class GenerateOutput {
        +generations: LLMOutput
        +statistics: LLMStatistics
        +logprobs: LLMLogprobs
    }
    
    class LLMStatistics {
        +input_tokens: List[int]
        +output_tokens: List[int]
    }
    
    class LLMLogprobs {
        +token: str
        +logprob: float
    }
    
    FormattedInput --> StandardInput
    FormattedInput --> StructuredInput
    StructuredInput --> StandardInput
```

### Input Processing

The type system supports multiple input formats:

- **StandardInput**: Chat format following OpenAI's message structure
- **StructuredInput**: Tuple containing input and structured output configuration
- **String inputs**: Raw text for completion-style models

### Output Standardization

All LLMs return outputs in the `GenerateOutput` format:

- **generations**: List of generated text responses
- **statistics**: Token counts and usage metrics
- **logprobs**: Token-level probability information (optional)

The `prepare_output()` utility function ensures consistent output formatting across all implementations.

### Structured Output Support

The type system accommodates two structured output frameworks:

- **OutlinesStructuredOutputType**: JSON schema and regex-based constraints
- **InstructorStructuredOutputType**: Pydantic model-based validation

Sources: [src/distilabel/typing/models.py:31-123](), [src/distilabel/models/llms/utils.py:41-71]()

## LLM Integration Patterns

The framework provides consistent patterns for integrating different LLM providers while accommodating their unique characteristics and capabilities.

```mermaid
flowchart LR
    subgraph "Integration Layer"
        BaseClient["Base Client Classes"]
        AsyncPatterns["Async Patterns"]
        CommonInterface["Common Interface"]
    end
    
    subgraph "Provider Implementations"
        OpenAI["OpenAILLM<br/>API-based<br/>Batch support"]
        vLLM["vLLM<br/>Local inference<br/>Structured output"]
        HFEndpoints["InferenceEndpointsLLM<br/>HF Inference<br/>Multiple backends"]
    end
    
    subgraph "Shared Utilities"
        TokenUtils["compute_tokens()"]
        OutputUtils["prepare_output()"]
        TypeSystem["Type System"]
    end
    
    BaseClient --> OpenAI
    BaseClient --> HFEndpoints
    AsyncPatterns --> OpenAI
    AsyncPatterns --> HFEndpoints
    CommonInterface --> vLLM
    
    OpenAI --> TokenUtils
    vLLM --> TokenUtils
    HFEndpoints --> TokenUtils
    
    OpenAI --> OutputUtils
    vLLM --> OutputUtils
    HFEndpoints --> OutputUtils
```

### Common Integration Patterns

**Client Management**:
- Base client classes handle authentication and connection setup
- Runtime parameter validation and environment variable support
- Resource lifecycle management (load/unload patterns)

**Input Processing**:
- Standardized chat template application
- Tokenization and prompt preparation
- Structured output configuration handling

**Output Processing**:
- Consistent response parsing and normalization
- Statistics collection (token counts, timing)
- Error handling and logging

### Provider-Specific Adaptations

**API-based providers** (OpenAI, HuggingFace Inference):
- HTTP client management and retry logic
- Rate limiting and error handling
- Authentication token management

**Local inference providers** (vLLM):
- GPU memory management and device placement
- Model loading and unloading
- Batch processing optimization

**Hybrid providers** (ClientvLLM):
- Server connection management
- Tokenizer synchronization
- Protocol adaptation (OpenAI-compatible endpoints)

Sources: [src/distilabel/models/llms/openai.py:49-153](), [src/distilabel/models/llms/vllm.py:70-185](), [src/distilabel/models/llms/huggingface/inference_endpoints.py:59-165](), [src/distilabel/models/base_clients/inference_endpoints.py:37-154]()

---

# Page: LLM Providers

# LLM Providers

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
- [src/distilabel/models/base_clients/inference_endpoints.py](src/distilabel/models/base_clients/inference_endpoints.py)
- [src/distilabel/models/llms/base.py](src/distilabel/models/llms/base.py)
- [src/distilabel/models/llms/huggingface/inference_endpoints.py](src/distilabel/models/llms/huggingface/inference_endpoints.py)
- [src/distilabel/models/llms/openai.py](src/distilabel/models/llms/openai.py)
- [src/distilabel/models/llms/utils.py](src/distilabel/models/llms/utils.py)
- [src/distilabel/models/llms/vllm.py](src/distilabel/models/llms/vllm.py)
- [src/distilabel/typing/models.py](src/distilabel/typing/models.py)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)
- [tests/unit/models/llms/test_openai.py](tests/unit/models/llms/test_openai.py)
- [tests/unit/models/llms/test_vllm.py](tests/unit/models/llms/test_vllm.py)
- [tests/unit/steps/tasks/structured_outputs/test_outlines.py](tests/unit/steps/tasks/structured_outputs/test_outlines.py)
- [tests/unit/steps/tasks/test_generate_embeddings.py](tests/unit/steps/tasks/test_generate_embeddings.py)
- [tests/unit/steps/test_reward_model.py](tests/unit/steps/test_reward_model.py)

</details>



This document covers the specific LLM provider implementations available in distilabel and their unique features. For information about the base LLM abstraction layer, see [LLM Abstraction](#6.1). For details about structured output generation capabilities, see [Structured Output Generation](#6.2).

## Overview

Distilabel provides a comprehensive set of LLM provider implementations that enable integration with various language models, from cloud APIs to local deployments. Each provider implementation extends the base LLM classes while providing specialized functionality for their respective platforms and deployment models.

```mermaid
graph TB
    subgraph "LLM Provider Ecosystem"
        BaseLLM["BaseLLM<br/>Abstract Base"]
        AsyncLLM["AsyncLLM<br/>Async Base"]
        
        subgraph "Cloud/API Providers"
            OpenAI["OpenAILLM"]
            Anthropic["AnthropicLLM"]
            LiteLLM["LiteLLM"]
            InferenceEndpoints["InferenceEndpointsLLM"]
        end
        
        subgraph "Local/Self-Hosted"
            Transformers["TransformersLLM"]
            vLLM["vLLM"]
            LlamaCpp["LlamaCppLLM"]
        end
        
        subgraph "Specialized Providers"
            MLX["MlxLLM"]
            Ollama["OllamaLLM"]
        end
    end
    
    BaseLLM --> Transformers
    BaseLLM --> vLLM
    BaseLLM --> LlamaCpp
    BaseLLM --> MLX
    
    AsyncLLM --> OpenAI
    AsyncLLM --> Anthropic
    AsyncLLM --> LiteLLM
    AsyncLLM --> InferenceEndpoints
    AsyncLLM --> Ollama
```

Sources: [src/distilabel/models/llms/mlx.py:41-83](), [src/distilabel/models/llms/litellm.py:36-98](), [src/distilabel/models/llms/llamacpp.py:40-171](), [src/distilabel/models/llms/huggingface/transformers.py:43-121]()

## Provider Architecture

Each LLM provider implementation follows a consistent pattern while providing platform-specific optimizations and features:

```mermaid
graph LR
    subgraph "Provider Implementation Pattern"
        Load["load()"]
        Generate["generate()"]
        Prepare["prepare_input()"]
        Format["format_output()"]
        Structured["_prepare_structured_output()"]
    end
    
    subgraph "Provider-Specific Features"
        Auth["Authentication"]
        Config["Configuration"]
        Hardware["Hardware Optimization"]
        Streaming["Streaming Support"]
        Batching["Batch Processing"]
    end
    
    Load --> Auth
    Load --> Config
    Load --> Hardware
    Generate --> Streaming
    Generate --> Batching
    Structured --> Format
```

Sources: [src/distilabel/models/llms/base.py](), [src/distilabel/models/llms/mlx.py:84-108](), [src/distilabel/models/llms/litellm.py:99-132]()

## Local and Self-Hosted Providers

### TransformersLLM

The `TransformersLLM` class provides integration with Hugging Face Transformers library for local model inference.

Key features:
- **Device Management**: Automatic CUDA device placement and memory optimization
- **Chat Templates**: Automatic chat template application with fallback to ChatML
- **Structured Output**: Outlines integration for constrained generation
- **Magpie Support**: Pre-query template application for instruction generation

```mermaid
graph TB
    TransformersLLM --> Pipeline["transformers.Pipeline"]
    TransformersLLM --> Tokenizer["PreTrainedTokenizer"]
    TransformersLLM --> Device["CudaDevicePlacementMixin"]
    TransformersLLM --> Magpie["MagpieChatTemplateMixin"]
    TransformersLLM --> Outlines["OutlinesStructuredOutput"]
    
    Pipeline --> Model["PreTrainedModel"]
    Tokenizer --> ChatTemplate["chat_template"]
    Device --> CUDA["CUDA Memory Management"]
    Outlines --> JSONProcessor["JSONLogitsProcessor"]
    Outlines --> RegexProcessor["RegexLogitsProcessor"]
```

Sources: [src/distilabel/models/llms/huggingface/transformers.py:43-121](), [src/distilabel/models/llms/huggingface/transformers.py:122-165](), [src/distilabel/models/llms/huggingface/transformers.py:303-324]()

### LlamaCppLLM

The `LlamaCppLLM` class provides integration with llama.cpp for efficient CPU and GPU inference of GGUF quantized models.

Key features:
- **GGUF Support**: Native support for GGUF quantized models
- **Multi-Backend**: CPU, CUDA, Metal, and other backend support
- **Memory Efficiency**: Optimized memory usage for large models
- **Structured Output**: Outlines integration for guided generation

```mermaid
graph TB
    LlamaCppLLM --> LlamaModel["llama_cpp.Llama"]
    LlamaCppLLM --> Tokenizer["AutoTokenizer"]
    LlamaCppLLM --> LogitsProcessor["LogitsProcessorList"]
    
    LlamaModel --> GGUF["GGUF Model File"]
    LlamaModel --> Backend["Inference Backend"]
    Backend --> CPU["CPU"]
    Backend --> CUDA["CUDA"]
    Backend --> Metal["Metal"]
    
    LogitsProcessor --> OutlinesJSON["JSONLogitsProcessor"]
    LogitsProcessor --> OutlinesRegex["RegexLogitsProcessor"]
```

Sources: [src/distilabel/models/llms/llamacpp.py:40-171](), [src/distilabel/models/llms/llamacpp.py:184-233](), [src/distilabel/models/llms/llamacpp.py:392-411]()

### MlxLLM

The `MlxLLM` class provides integration with Apple's MLX framework for efficient inference on Apple Silicon.

Key features:
- **Apple Silicon Optimization**: Native MLX framework integration
- **Memory Efficiency**: Optimized for Apple Silicon memory architecture
- **Quantization Support**: Built-in quantization and adapter support
- **Sampling Control**: Advanced sampling with temperature, top-p, and top-k

```mermaid
graph TB
    MlxLLM --> MLXModel["mlx.nn.Module"]
    MlxLLM --> TokenizerWrapper["TokenizerWrapper"]
    MlxLLM --> Generate["mlx_lm.generate"]
    MlxLLM --> Sampler["make_sampler"]
    
    MLXModel --> Adapter["Adapter Path"]
    MLXModel --> Config["MLX Model Config"]
    Generate --> Sampling["Sampling Parameters"]
    Sampling --> Temperature["temp"]
    Sampling --> TopP["top_p"]
    Sampling --> TopK["top_k"]
```

Sources: [src/distilabel/models/llms/mlx.py:41-83](), [src/distilabel/models/llms/mlx.py:84-108](), [src/distilabel/models/llms/mlx.py:139-238]()

## Cloud and API Providers

### LiteLLM

The `LiteLLM` class provides a unified interface to multiple cloud LLM providers through the LiteLLM library.

Key features:
- **Multi-Provider Support**: Single interface for OpenAI, Anthropic, Azure, AWS, etc.
- **Async Operations**: Full async support for high-throughput scenarios
- **Structured Output**: Instructor integration for schema-based generation
- **Parameter Handling**: Automatic parameter validation and dropping

```mermaid
graph TB
    LiteLLM --> LiteLLMClient["litellm.acompletion"]
    LiteLLM --> Instructor["instructor.patch"]
    LiteLLM --> TokenCounter["litellm.token_counter"]
    
    LiteLLMClient --> OpenAI["OpenAI"]
    LiteLLMClient --> Anthropic["Anthropic"]
    LiteLLMClient --> Azure["Azure OpenAI"]
    LiteLLMClient --> AWS["AWS Bedrock"]
    LiteLLMClient --> Others["Other Providers"]
    
    Instructor --> PydanticSchema["BaseModel Schema"]
    TokenCounter --> Usage["Token Usage Stats"]
```

Sources: [src/distilabel/models/llms/litellm.py:36-98](), [src/distilabel/models/llms/litellm.py:99-132](), [src/distilabel/models/llms/litellm.py:139-303]()

## Structured Output Integration

All LLM providers support structured output generation through various mechanisms:

```mermaid
graph TB
    subgraph "Structured Output Methods"
        Outlines["Outlines Integration"]
        Instructor["Instructor Integration"]
        JSONMode["Native JSON Mode"]
    end
    
    subgraph "Provider Support"
        LocalProviders["Local Providers<br/>TransformersLLM, LlamaCppLLM, MlxLLM"]
        APIProviders["API Providers<br/>LiteLLM, OpenAILLM"]
    end
    
    subgraph "Output Formats"
        JSON["JSON Schema"]
        Regex["Regex Patterns"]
        Pydantic["Pydantic Models"]
    end
    
    LocalProviders --> Outlines
    APIProviders --> Instructor
    APIProviders --> JSONMode
    
    Outlines --> JSON
    Outlines --> Regex
    Instructor --> Pydantic
    JSONMode --> JSON
```

Sources: [src/distilabel/steps/tasks/structured_outputs/outlines.py:135-199](), [src/distilabel/models/llms/huggingface/transformers.py:303-324](), [src/distilabel/models/llms/llamacpp.py:392-411]()

## Provider Selection Guidelines

| Provider | Use Case | Hardware | Performance | Structured Output |
|----------|----------|----------|-------------|-------------------|
| `TransformersLLM` | General local inference | GPU recommended | Good | Outlines |
| `LlamaCppLLM` | CPU inference, quantized models | CPU/GPU | Excellent | Outlines |
| `MlxLLM` | Apple Silicon optimization | Apple Silicon | Excellent | Not supported |
| `LiteLLM` | Multi-provider abstraction | N/A | Provider-dependent | Instructor |
| `vLLM` | High-throughput serving | GPU required | Excellent | Outlines |

## Configuration Examples

### Local Provider Configuration

```python
# TransformersLLM with structured output
transformers_llm = TransformersLLM(
    model="microsoft/Phi-3-mini-4k-instruct",
    structured_output={
        "format": "json",
        "schema": UserSchema
    }
)

# LlamaCppLLM with GGUF model
llamacpp_llm = LlamaCppLLM(
    model_path="path/to/model.gguf",
    n_gpu_layers=-1,
    structured_output={
        "format": "regex",
        "schema": r"\d{3}-\d{3}-\d{4}"
    }
)

# MlxLLM for Apple Silicon
mlx_llm = MlxLLM(
    path_or_hf_repo="mlx-community/Meta-Llama-3.1-8B-Instruct-4bit",
    adapter_path="path/to/adapter"
)
```

### Cloud Provider Configuration

```python
# LiteLLM with multiple providers
litellm_openai = LiteLLM(
    model="gpt-4",
    structured_output={"schema": UserSchema}
)

litellm_anthropic = LiteLLM(
    model="anthropic/claude-3-sonnet",
    api_key="your-api-key"
)
```

Sources: [src/distilabel/models/llms/huggingface/transformers.py:86-98](), [src/distilabel/models/llms/llamacpp.py:82-132](), [src/distilabel/models/llms/mlx.py:59-72](), [src/distilabel/models/llms/litellm.py:50-84]()

---

# Page: Structured Output Generation

# Structured Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/how_to_guides/advanced/structured_generation.md](docs/sections/how_to_guides/advanced/structured_generation.md)
- [src/distilabel/models/base_clients/inference_endpoints.py](src/distilabel/models/base_clients/inference_endpoints.py)
- [src/distilabel/models/llms/base.py](src/distilabel/models/llms/base.py)
- [src/distilabel/models/llms/huggingface/inference_endpoints.py](src/distilabel/models/llms/huggingface/inference_endpoints.py)
- [src/distilabel/models/llms/openai.py](src/distilabel/models/llms/openai.py)
- [src/distilabel/models/llms/utils.py](src/distilabel/models/llms/utils.py)
- [src/distilabel/models/llms/vllm.py](src/distilabel/models/llms/vllm.py)
- [src/distilabel/typing/models.py](src/distilabel/typing/models.py)
- [tests/unit/models/llms/test_openai.py](tests/unit/models/llms/test_openai.py)
- [tests/unit/models/llms/test_vllm.py](tests/unit/models/llms/test_vllm.py)
- [tests/unit/steps/tasks/structured_outputs/test_outlines.py](tests/unit/steps/tasks/structured_outputs/test_outlines.py)
- [tests/unit/steps/tasks/test_generate_embeddings.py](tests/unit/steps/tasks/test_generate_embeddings.py)
- [tests/unit/steps/test_reward_model.py](tests/unit/steps/test_reward_model.py)

</details>



Structured Output Generation enables LLMs to produce outputs that conform to predefined schemas, formats, or patterns rather than free-form text. This system provides multiple approaches for constraining LLM generation to produce valid JSON objects, regex-matched strings, or other structured formats.

For information about LLM abstractions and provider integrations, see [LLM Abstraction](#6.1). For details about LLM provider-specific implementations, see [LLM Providers](#6.3).

## Purpose and Scope

This document covers the structured output generation capabilities across different LLM implementations in distilabel. The system supports three main approaches:

- **Outlines Integration**: Local model guidance using constrained generation for JSON schemas and regex patterns
- **Instructor Integration**: API-based structured output using function calling and schema validation  
- **OpenAI JSON Mode**: Native JSON generation support for OpenAI models

## System Architecture Overview

```mermaid
graph TB
    subgraph "Structured Output Approaches"
        OutlinesApproach["Outlines Integration<br/>• Local Models<br/>• Logits Processing<br/>• JSON + Regex Support"]
        InstructorApproach["Instructor Integration<br/>• API Models<br/>• Function Calling<br/>• Pydantic Schemas"]
        OpenAIApproach["OpenAI JSON Mode<br/>• Native JSON<br/>• Format Validation"]
    end
    
    subgraph "LLM Implementations"
        TransformersLLM["TransformersLLM"]
        LlamaCppLLM["LlamaCppLLM"] 
        vLLM["vLLM"]
        LiteLLM["LiteLLM"]
        OpenAILLM["OpenAILLM"]
    end
    
    subgraph "Output Types"
        JSONOutput["JSON Objects<br/>• Pydantic Schemas<br/>• Dict Schemas"]
        RegexOutput["Regex Patterns<br/>• String Validation<br/>• Custom Formats"]
    end
    
    OutlinesApproach --> TransformersLLM
    OutlinesApproach --> LlamaCppLLM
    OutlinesApproach --> vLLM
    
    InstructorApproach --> LiteLLM
    
    OpenAIApproach --> OpenAILLM
    
    OutlinesApproach --> JSONOutput
    OutlinesApproach --> RegexOutput
    InstructorApproach --> JSONOutput
    OpenAIApproach --> JSONOutput
    
    style OutlinesApproach fill:#e8f5e8
    style InstructorApproach fill:#fff3e0
    style OpenAIApproach fill:#f3e5f5
```

**Sources**: [src/distilabel/models/llms/huggingface/transformers.py:113-116](), [src/distilabel/models/llms/llamacpp.py:159-162](), [src/distilabel/models/llms/litellm.py:90-95](), [docs/sections/how_to_guides/advanced/structured_generation.md:1-229]()

## Outlines Integration

The Outlines integration provides constrained generation for local models by manipulating the model's logits during generation. This approach works with `TransformersLLM`, `vLLM`, and `LlamaCppLLM` implementations.

### Configuration Format

Outlines uses the `OutlinesStructuredOutputType` configuration:

| Field | Type | Description |
|-------|------|-------------|
| `format` | `"json"` or `"regex"` | Output format constraint type |
| `schema` | `BaseModel`, `dict`, or `str` | Schema definition or regex pattern |

### JSON Schema Support

```mermaid
flowchart TD
    UserSchema["User Pydantic Schema"] --> SchemaValidation{"Schema Type?"}
    SchemaValidation -->|BaseModel| ModelToSchema["model_to_schema()"]
    SchemaValidation -->|Dict| DirectUse["Direct Usage"]
    
    ModelToSchema --> JSONSchema["JSON Schema Dict"]
    DirectUse --> JSONSchema
    
    JSONSchema --> PrepareGuidedOutput["prepare_guided_output()"]
    PrepareGuidedOutput --> VersionCheck{"Outlines Version?"}
    
    VersionCheck -->|"< 0.1.0"| PrefixTokens["prefix_allowed_tokens_fn"]
    VersionCheck -->|">= 0.1.0"| LogitsProcessor["LogitsProcessor"]
    
    PrefixTokens --> ConstrainedGeneration["Constrained Generation"]
    LogitsProcessor --> ConstrainedGeneration
```

**Sources**: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:21-24](), [src/distilabel/models/llms/huggingface/transformers.py:158-164](), [src/distilabel/steps/tasks/structured_outputs/outlines.py:25-27]()

### Implementation Details

The outlines integration handles version compatibility through feature detection:

```mermaid
graph LR
    LoadModel["Model Load"] --> CheckStructured{"structured_output<br/>provided?"}
    CheckStructured -->|Yes| PrepareOutput["_prepare_structured_output()"]
    CheckStructured -->|No| SkipProcessing["Skip Processing"]
    
    PrepareOutput --> VersionDetection["_is_outlines_version_below_0_1_0()"]
    VersionDetection --> SetProcessor{"Version < 0.1.0?"}
    
    SetProcessor -->|Yes| SetPrefixFn["_prefix_allowed_tokens_fn = processor"]
    SetProcessor -->|No| SetLogitsProc["_logits_processor = [processor]"]
    
    SetPrefixFn --> Generation["Generation with Constraints"]
    SetLogitsProc --> Generation
```

**Sources**: [src/distilabel/models/llms/huggingface/transformers.py:158-164](), [src/distilabel/steps/tasks/structured_outputs/outlines.py:22](), [tests/unit/steps/tasks/structured_outputs/test_outlines.py:184-189]()

### Regex Pattern Support

For regex-based constraints, the system accepts string patterns directly:

```python
structured_output = {
    "format": "regex", 
    "schema": r"((25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(25[0-5]|2[0-4]\d|[01]?\d\d?)"
}
```

**Sources**: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:119-123](), [docs/sections/how_to_guides/advanced/structured_generation.md:76-83]()

## Instructor Integration

The Instructor integration enables structured output for API-based LLMs using function calling and schema validation. This approach works primarily with `LiteLLM` and other API-based implementations.

### Configuration Format

Instructor uses the `InstructorStructuredOutputType` configuration:

| Field | Type | Description |
|-------|------|-------------|
| `schema` | `BaseModel` | Pydantic model defining output structure |

### Implementation Flow

```mermaid
sequenceDiagram
    participant User
    participant LiteLLM
    participant InstructorClient
    participant APIProvider
    
    User->>LiteLLM: generate() with structured_output
    LiteLLM->>LiteLLM: _prepare_structured_output()
    LiteLLM->>InstructorClient: create client wrapper
    LiteLLM->>InstructorClient: messages.create()
    InstructorClient->>APIProvider: API call with function schema
    APIProvider->>InstructorClient: structured response
    InstructorClient->>LiteLLM: validated pydantic object
    LiteLLM->>User: JSON serialized output
```

**Sources**: [src/distilabel/models/llms/litellm.py:123-131](), [src/distilabel/models/llms/litellm.py:209-214](), [src/distilabel/models/llms/litellm.py:277-285]()

### Runtime Schema Override

The instructor integration supports per-input schema overrides:

```mermaid
graph TD
    InputCheck{"Input Type?"} 
    InputCheck -->|Tuple| ExtractSchema["input, structured_output = input"]
    InputCheck -->|Single| UseGlobal["Use self.structured_output"]
    
    ExtractSchema --> PrepareClient["_prepare_structured_output()"]
    UseGlobal --> CheckGlobal{"Global schema<br/>available?"}
    
    CheckGlobal -->|Yes| UseGlobalSchema["Use global schema"]
    CheckGlobal -->|No| NoStructuring["No structured output"]
    
    PrepareClient --> UpdateClient["Update _aclient"]
    UseGlobalSchema --> Generation["Generate with schema"]
    UpdateClient --> Generation
    NoStructuring --> Generation
```

**Sources**: [src/distilabel/models/llms/litellm.py:206-218](), [src/distilabel/models/llms/litellm.py:243-244]()

## LLM Implementation Details

### TransformersLLM Integration

The `TransformersLLM` class integrates outlines through its generation pipeline:

```mermaid
graph TB
    LoadMethod["load()"] --> CheckStructured{"structured_output?"}
    CheckStructured -->|Yes| PrepareProcessor["_prepare_structured_output()"]
    CheckStructured -->|No| StandardLoad["Standard Loading"]
    
    PrepareProcessor --> VersionSwitch{"Outlines Version?"}
    VersionSwitch -->|"< 0.1.0"| SetPrefix["_prefix_allowed_tokens_fn"]
    VersionSwitch -->|">= 0.1.0"| SetLogits["_logits_processor"]
    
    SetPrefix --> GenerateMethod["generate()"]
    SetLogits --> GenerateMethod
    StandardLoad --> GenerateMethod
    
    GenerateMethod --> PipelineCall["self._pipeline()"]
    PipelineCall --> ApplyConstraints["Apply prefix_allowed_tokens_fn<br/>or logits_processor"]
```

**Sources**: [src/distilabel/models/llms/huggingface/transformers.py:122-165](), [src/distilabel/models/llms/huggingface/transformers.py:234-246](), [src/distilabel/models/llms/huggingface/transformers.py:303-323]()

### LlamaCppLLM Integration

The `LlamaCppLLM` implementation uses logits processors for structured generation:

```mermaid
graph LR
    GenerateLoop["Generation Loop"] --> CheckSchema{"structured_output<br/>per input?"}
    CheckSchema -->|Yes| UpdateProcessor["_prepare_structured_output()"]
    CheckSchema -->|No| UseGlobal["Use global processor"]
    
    UpdateProcessor --> ChatCompletion["create_chat_completion()"]
    UseGlobal --> ChatCompletion
    
    ChatCompletion --> PassLogitsProcessor["logits_processor=<br/>self._logits_processor"]
    PassLogitsProcessor --> ConstrainedOutput["Constrained Output"]
```

**Sources**: [src/distilabel/models/llms/llamacpp.py:351-354](), [src/distilabel/models/llms/llamacpp.py:249-258](), [src/distilabel/models/llms/llamacpp.py:392-410]()

### LiteLLM Integration

The `LiteLLM` implementation wraps the client with instructor for structured outputs:

```mermaid
graph TB
    LoadClient["load()"] --> CheckStructured{"structured_output?"}
    CheckStructured -->|Yes| PrepareInstructor["_prepare_structured_output()"]
    CheckStructured -->|No| StandardClient["Standard litellm client"]
    
    PrepareInstructor --> WrapClient["Instructor wrapper"]
    WrapClient --> UpdateClient["self._aclient = result['client'].messages.create"]
    
    StandardClient --> AsyncGenerate["agenerate()"]
    UpdateClient --> AsyncGenerate
    
    AsyncGenerate --> CheckInputTuple{"Input is tuple?"}
    CheckInputTuple -->|Yes| PerInputSchema["Extract per-input schema"]
    CheckInputTuple -->|No| UseGlobalSchema["Use global schema"]
    
    PerInputSchema --> CallWrappedClient["Call instructor client"]
    UseGlobalSchema --> CallWrappedClient
    
    CallWrappedClient --> ReturnPydantic["Return pydantic object"]
    ReturnPydantic --> SerializeJSON["model_dump_json()"]
```

**Sources**: [src/distilabel/models/llms/litellm.py:123-131](), [src/distilabel/models/llms/litellm.py:206-218](), [src/distilabel/models/llms/litellm.py:277-285]()

## Usage Patterns and Examples

### Outlines JSON Schema Example

From the test suite, typical usage involves defining a pydantic model and configuring the LLM:

```python
class DummyUserTest(BaseModel):
    name: str
    last_name: str
    id: int

llm = TransformersLLM(
    model="model-name",
    structured_output=OutlinesStructuredOutputType(
        format="json", 
        schema=DummyUserTest
    ),
)
```

**Sources**: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:28-32](), [tests/unit/steps/tasks/structured_outputs/test_outlines.py:128-133]()

### Serialization and Deserialization

The system handles serialization through standardized dump formats that preserve schema information:

| Component | Serialized Format |
|-----------|------------------|
| `format` | `"json"` or `"regex"` |
| `schema` | JSON schema dict for BaseModel, regex string for patterns |
| `type_info` | Module and class name for deserialization |

**Sources**: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:34-71](), [tests/unit/steps/tasks/structured_outputs/test_outlines.py:180-189]()

### Error Handling and Validation

The outlines integration includes version detection and graceful fallbacks:

```python
def _is_outlines_version_below_0_1_0() -> bool:
    # Version detection logic for compatibility
```

This ensures compatibility across different outlines versions while maintaining the same user interface.

**Sources**: [tests/unit/steps/tasks/structured_outputs/test_outlines.py:22](), [src/distilabel/models/llms/huggingface/transformers.py:25-27]()

---

# Page: Offline Batch Generation

# Offline Batch Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/distilabel/models/base_clients/inference_endpoints.py](src/distilabel/models/base_clients/inference_endpoints.py)
- [src/distilabel/models/llms/base.py](src/distilabel/models/llms/base.py)
- [src/distilabel/models/llms/huggingface/inference_endpoints.py](src/distilabel/models/llms/huggingface/inference_endpoints.py)
- [src/distilabel/models/llms/openai.py](src/distilabel/models/llms/openai.py)
- [src/distilabel/models/llms/utils.py](src/distilabel/models/llms/utils.py)
- [src/distilabel/models/llms/vllm.py](src/distilabel/models/llms/vllm.py)
- [src/distilabel/steps/tasks/base.py](src/distilabel/steps/tasks/base.py)
- [src/distilabel/steps/tasks/text_generation.py](src/distilabel/steps/tasks/text_generation.py)
- [src/distilabel/typing/models.py](src/distilabel/typing/models.py)
- [src/distilabel/utils/chat.py](src/distilabel/utils/chat.py)
- [tests/integration/test_offline_batch_generation.py](tests/integration/test_offline_batch_generation.py)
- [tests/unit/models/llms/test_openai.py](tests/unit/models/llms/test_openai.py)
- [tests/unit/models/llms/test_vllm.py](tests/unit/models/llms/test_vllm.py)
- [tests/unit/steps/tasks/evol_instruct/test_base.py](tests/unit/steps/tasks/evol_instruct/test_base.py)
- [tests/unit/steps/tasks/evol_instruct/test_generator.py](tests/unit/steps/tasks/evol_instruct/test_generator.py)
- [tests/unit/steps/tasks/evol_quality/test_base.py](tests/unit/steps/tasks/evol_quality/test_base.py)
- [tests/unit/steps/tasks/test_base.py](tests/unit/steps/tasks/test_base.py)
- [tests/unit/steps/tasks/test_improving_text_embeddings.py](tests/unit/steps/tasks/test_improving_text_embeddings.py)
- [tests/unit/steps/tasks/test_instruction_backtranslation.py](tests/unit/steps/tasks/test_instruction_backtranslation.py)
- [tests/unit/steps/tasks/test_structured_generation.py](tests/unit/steps/tasks/test_structured_generation.py)
- [tests/unit/steps/tasks/test_text_generation.py](tests/unit/steps/tasks/test_text_generation.py)
- [tests/unit/steps/tasks/test_ultrafeedback.py](tests/unit/steps/tasks/test_ultrafeedback.py)
- [tests/unit/utils/test_chat.py](tests/unit/utils/test_chat.py)

</details>



## Purpose and Scope

Offline Batch Generation enables asynchronous, cost-effective LLM generation by submitting jobs to provider batch APIs (such as OpenAI's Batch API) instead of making synchronous API calls. This feature is particularly useful for large-scale dataset generation where immediate results are not required and cost optimization is important.

This page covers the offline batch generation mechanism in distilabel, including configuration, execution flow, pipeline integration, and resumption logic. For general LLM integration patterns, see [6.1](#6.1). For task-level details about how LLMs are invoked, see [5.1](#5.1).

**Sources**: [src/distilabel/models/llms/base.py:59-120](), [src/distilabel/models/llms/openai.py:415-488]()

---

## Overview

Offline batch generation decouples job submission from result retrieval. Instead of waiting for synchronous responses, the LLM submits batch jobs to the provider's API, stores job identifiers, and raises a special exception to signal incompleteness. The pipeline then saves its state and exits. On subsequent runs with `use_cache=True`, the pipeline polls for job completion and retrieves results.

**Key Benefits**:
- **Cost Reduction**: OpenAI Batch API offers 50% discount compared to standard API
- **Throughput**: Process large datasets without rate limit concerns
- **Pipeline Resumption**: Automatic state management and resumption

**Supported Providers**: Currently, only `OpenAILLM` implements offline batch generation via the [OpenAI Batch API](https://platform.openai.com/docs/guides/batch).

**Sources**: [src/distilabel/models/llms/openai.py:415-488](), [src/distilabel/models/llms/base.py:163-202]()

---

## Architecture

### System Components

```mermaid
graph TB
    subgraph "Task Layer"
        Task["Task<br/>(e.g., TextGeneration)"]
        TaskAttr["_can_be_used_with_offline_batch_generation<br/>(bool)"]
        Task --> TaskAttr
    end
    
    subgraph "LLM Layer"
        LLM["LLM Base Class"]
        LLMAttrs["use_offline_batch_generation<br/>offline_batch_generation_block_until_done<br/>jobs_ids"]
        OpenAILLM["OpenAILLM"]
        OfflineMethod["offline_batch_generate()"]
        
        LLM --> LLMAttrs
        OpenAILLM --> LLM
        OpenAILLM --> OfflineMethod
    end
    
    subgraph "Exception Handling"
        Exception["DistilabelOfflineBatchGenerationNotFinishedException"]
        ExceptionAttrs["jobs_ids: Tuple[str, ...]"]
        Exception --> ExceptionAttrs
    end
    
    subgraph "Pipeline Layer"
        Pipeline["Pipeline"]
        StateManagement["State Serialization<br/>batch_manager.json"]
        Pipeline --> StateManagement
    end
    
    Task --> LLM
    OpenAILLM --> Exception
    Exception --> Pipeline
    
    style Task fill:#e1f5ff
    style OpenAILLM fill:#fff4e1
    style Exception fill:#ffe1f5
    style Pipeline fill:#e8f5e9
```

**Diagram: Offline Batch Generation Component Architecture**

The system consists of four layers:
1. **Task Layer**: Tasks mark compatibility via `_can_be_used_with_offline_batch_generation`
2. **LLM Layer**: Base configuration attributes and provider-specific implementations
3. **Exception Layer**: Custom exception to signal incomplete generation
4. **Pipeline Layer**: State persistence and resumption logic

**Sources**: [src/distilabel/steps/tasks/base.py:83-111](), [src/distilabel/models/llms/base.py:92-109](), [src/distilabel/exceptions.py](), [src/distilabel/pipeline/base.py]()

---

## Configuration

### LLM Configuration

Offline batch generation is configured at the LLM level using three attributes:

| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_offline_batch_generation` | `RuntimeParameter[bool]` | `False` | Enable offline batch generation |
| `offline_batch_generation_block_until_done` | `RuntimeParameter[int]` | `None` | Polling interval in seconds (if set, blocks until done) |
| `jobs_ids` | `Tuple[str, ...]` | `None` | Job IDs from previous run (set automatically) |

**Example: Basic Configuration**

```python
from distilabel.models.llms import OpenAILLM

llm = OpenAILLM(
    model="gpt-3.5-turbo",
    api_key="sk-...",
    use_offline_batch_generation=True
)
```

**Example: Blocking with Polling**

```python
llm = OpenAILLM(
    model="gpt-3.5-turbo",
    api_key="sk-...",
    use_offline_batch_generation=True,
    offline_batch_generation_block_until_done=5  # Poll every 5 seconds
)
```

**Sources**: [src/distilabel/models/llms/base.py:92-109](), [src/distilabel/models/llms/openai.py:132-148]()

### Task Compatibility

Not all tasks support offline batch generation. Tasks must explicitly set `_can_be_used_with_offline_batch_generation = True` to be compatible. The task validates this during initialization:

```python
# From _Task.model_post_init
if (
    self.llm.use_offline_batch_generation
    and not self._can_be_used_with_offline_batch_generation
):
    raise DistilabelUserError(
        f"`{self.__class__.__name__}` task cannot be used with offline batch generation"
        " feature.",
        page="sections/how_to_guides/advanced/offline-batch-generation",
    )
```

**Compatible Tasks**:
- `TextGeneration`: [src/distilabel/steps/tasks/text_generation.py:210]()
- Any task explicitly marking compatibility

**Incompatible Tasks**:
- Most specialized tasks (e.g., `EvolInstruct`, `UltraFeedback`) that require iterative processing
- Tasks with custom processing logic that assumes synchronous generation

**Sources**: [src/distilabel/steps/tasks/base.py:85-96](), [src/distilabel/steps/tasks/text_generation.py:210]()

---

## Execution Flow

### Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant Task
    participant LLM as OpenAILLM
    participant API as OpenAI Batch API
    participant Cache as Pipeline Cache
    
    Note over User,Cache: First Run: Job Submission
    User->>Pipeline: pipeline.run()
    Pipeline->>Task: process(inputs)
    Task->>LLM: generate_outputs(inputs)
    
    alt use_offline_batch_generation=True
        LLM->>LLM: offline_batch_generate()
        LLM->>API: Submit batch jobs
        API-->>LLM: Return job_ids
        LLM->>LLM: Store jobs_ids=("1234", "5678")
        LLM-->>Task: Raise DistilabelOfflineBatchGenerationNotFinishedException
        Task-->>Pipeline: Exception propagated
        Pipeline->>Cache: Save state (jobs_ids in llm config)
        Pipeline-->>User: Return empty Distiset
    end
    
    Note over User,Cache: Second Run: Result Retrieval
    User->>Pipeline: pipeline.run(use_cache=True)
    Pipeline->>Cache: Load state (restore jobs_ids)
    Pipeline->>Task: process(inputs) with cached jobs_ids
    Task->>LLM: generate_outputs(inputs)
    LLM->>LLM: offline_batch_generate() with jobs_ids
    LLM->>API: Poll batch status
    
    alt Batch still processing
        API-->>LLM: Status: in_progress
        LLM-->>Task: Raise DistilabelOfflineBatchGenerationNotFinishedException
        Task-->>Pipeline: Exception propagated
        Pipeline->>Cache: Save state
        Pipeline-->>User: Return empty Distiset
    else Batch completed
        API-->>LLM: Status: completed + results
        LLM->>LLM: Parse and return outputs
        LLM-->>Task: Return GenerateOutput
        Task->>Task: Format outputs
        Task-->>Pipeline: Return processed batch
        Pipeline-->>User: Return Distiset with results
    end
```

**Diagram: Offline Batch Generation Execution Flow**

**Sources**: [src/distilabel/models/llms/openai.py:415-531](), [tests/integration/test_offline_batch_generation.py:64-83]()

### Phase 1: Job Submission

When `offline_batch_generate` is called without `jobs_ids`, the LLM creates batch jobs:

1. **Create JSONL Files**: Format inputs into JSONL batches (max 100MB per file)
   - Method: `_create_jsonl_buffers` [src/distilabel/models/llms/openai.py:701-733]()
   - Each row gets a `custom_id` for result sorting

2. **Upload Files**: Upload JSONL files to OpenAI via Files API
   - Method: `_create_batch_files` [src/distilabel/models/llms/openai.py:660-699]()

3. **Submit Batch Jobs**: Create batch jobs via Batch API
   - Method: `_create_batch_api_job` [src/distilabel/models/llms/openai.py:622-658]()
   - Includes metadata: `distilabel_pipeline_name`, `distilabel_pipeline_cache_id`

4. **Raise Exception**: Store `jobs_ids` and raise `DistilabelOfflineBatchGenerationNotFinishedException`

**Sources**: [src/distilabel/models/llms/openai.py:603-620]()

### Phase 2: Result Retrieval

When `offline_batch_generate` is called with `jobs_ids`, the LLM retrieves results:

1. **Check Batch Status**: Retrieve batch metadata from API
   - Method: `_get_openai_batch` [src/distilabel/models/llms/openai.py:554-575]()

2. **Status Handling**:
   - `validating`, `in_progress`, `finalizing`: Re-raise exception
   - `failed`, `expired`, `cancelled`: Log error and skip (or raise if only job)
   - `completed`: Proceed to result retrieval

3. **Download Results**: Retrieve output JSONL from Files API
   - Method: `_retrieve_batch_results` [src/distilabel/models/llms/openai.py:577-601]()

4. **Parse and Sort**: Convert JSONL to `GenerateOutput`, sorted by `custom_id`
   - Method: `_parse_output` [src/distilabel/models/llms/openai.py:533-552]()

**Sources**: [src/distilabel/models/llms/openai.py:489-531]()

### Polling Mode

If `offline_batch_generation_block_until_done` is set, the LLM enters a polling loop:

```python
# From LLM.generate_outputs
if self.use_offline_batch_generation:
    if self.offline_batch_generation_block_until_done is not None:
        return self._offline_batch_generate_polling(
            inputs=inputs,
            num_generations=num_generations,
            **kwargs,
        )
```

The `_offline_batch_generate_polling` method repeatedly calls `offline_batch_generate` with sleep intervals until results are available or a timeout/cancellation occurs.

**Sources**: [src/distilabel/models/llms/base.py:172-178](), [src/distilabel/models/llms/base.py:203-263]()

---

## Pipeline Integration

### State Persistence

The pipeline automatically serializes the LLM's `jobs_ids` as part of the step configuration when saving cache. This happens in the pipeline's `_cache` method when an exception is raised.

**Cache Structure**:
```
<cache_dir>/
├── pipeline.yaml          # Pipeline structure + LLM config with jobs_ids
├── batch_manager.json     # Batch processing state
└── ...
```

The `jobs_ids` are stored in the LLM's serialized configuration:

```yaml
llm:
  type_info:
    module: distilabel.models.llms.openai
    name: OpenAILLM
  model: gpt-3.5-turbo
  use_offline_batch_generation: true
  jobs_ids: ["batch_abc123", "batch_def456"]  # Persisted here
  ...
```

**Sources**: [src/distilabel/models/llms/base.py:109](), [src/distilabel/pipeline/base.py]()

### Task Global Step Behavior

When a task uses offline batch generation, it is treated as a `GlobalStep` to receive all inputs at once:

```python
@property
def is_global(self) -> bool:
    """Extends the `is_global` property to return `True` if the task is using the
    offline batch generation feature, otherwise it returns the value of the parent
    class property. `offline_batch_generation` requires to receive all the inputs
    at once, so for the `_BatchManager` this is a global step.
    """
    if self.llm.use_offline_batch_generation:
        return True
    
    return super().is_global
```

This ensures the `BatchManager` accumulates all inputs before invoking the task, enabling batch job submission in a single call.

**Sources**: [src/distilabel/steps/tasks/base.py:98-111]()

### Exception Flow

```mermaid
graph TB
    GenerateOutputs["LLM.generate_outputs()"]
    OfflineBatchGen["offline_batch_generate()"]
    JobsExist{"jobs_ids<br/>exists?"}
    CreateJobs["_create_jobs()<br/>Upload JSONL + Submit Batch"]
    RaiseException["Raise DistilabelOfflineBatchGenerationNotFinishedException<br/>with jobs_ids"]
    CheckStatus["_check_and_get_batch_results()<br/>Poll Batch API"]
    BatchStatus{"Batch<br/>Status?"}
    RetrieveResults["_retrieve_batch_results()<br/>Download + Parse JSONL"]
    ReturnOutputs["Return List[GenerateOutput]"]
    
    GenerateOutputs --> OfflineBatchGen
    OfflineBatchGen --> JobsExist
    JobsExist -->|No| CreateJobs
    CreateJobs --> RaiseException
    JobsExist -->|Yes| CheckStatus
    CheckStatus --> BatchStatus
    BatchStatus -->|validating/in_progress/finalizing| RaiseException
    BatchStatus -->|completed| RetrieveResults
    BatchStatus -->|failed/expired/cancelled| RetrieveResults
    RetrieveResults --> ReturnOutputs
    
    style RaiseException fill:#ffe1f5
    style ReturnOutputs fill:#e8f5e9
```

**Diagram: Exception and Control Flow**

The `DistilabelOfflineBatchGenerationNotFinishedException` carries the `jobs_ids` payload, which is caught by the pipeline and used to persist state.

**Sources**: [src/distilabel/models/llms/openai.py:415-488](), [src/distilabel/models/llms/openai.py:489-531](), [src/distilabel/exceptions.py]()

---

## OpenAI Batch API Implementation

### File and Job Creation

The `OpenAILLM` implementation manages batch operations through several methods:

| Method | Responsibility | File Reference |
|--------|---------------|----------------|
| `_create_jsonl_buffers` | Split inputs into 100MB JSONL buffers | [src/distilabel/models/llms/openai.py:701-733]() |
| `_create_jsonl_row` | Format single input as JSONL row | [src/distilabel/models/llms/openai.py:735-757]() |
| `_create_batch_files` | Upload JSONL files to OpenAI Files API | [src/distilabel/models/llms/openai.py:660-699]() |
| `_create_batch_api_job` | Submit batch job to Batch API | [src/distilabel/models/llms/openai.py:622-658]() |
| `_create_jobs` | Orchestrate file upload + job submission | [src/distilabel/models/llms/openai.py:603-620]() |

**JSONL Row Format**:
```json
{
  "custom_id": "0",
  "method": "POST",
  "url": "/v1/chat/completions",
  "body": {
    "messages": [{"role": "user", "content": "..."}],
    "model": "gpt-3.5-turbo",
    "max_tokens": 128,
    ...
  }
}
```

The `custom_id` is a stringified index used for sorting results back to input order.

**Sources**: [src/distilabel/models/llms/openai.py:735-757](), [src/distilabel/models/llms/openai.py:701-733]()

### Result Retrieval

Result retrieval follows this flow:

```mermaid
graph LR
    CheckResults["_check_and_get_batch_results()"]
    GetBatch["_get_openai_batch(batch_id)"]
    CheckStatus{"Status?"}
    RetrieveResults["_retrieve_batch_results(batch)"]
    ParseOutput["_parse_output(row)"]
    SortResults["Sort by custom_id"]
    Return["Return List[GenerateOutput]"]
    
    CheckResults --> GetBatch
    GetBatch --> CheckStatus
    CheckStatus -->|completed| RetrieveResults
    CheckStatus -->|processing| Raise
    CheckStatus -->|failed| LogError
    RetrieveResults --> ParseOutput
    ParseOutput --> SortResults
    SortResults --> Return
    LogError --> Return
    Raise["Raise Exception"]
```

**Diagram: Result Retrieval Flow**

The `_parse_output` method converts the OpenAI Batch API response format to distilabel's `GenerateOutput` structure:

```python
def _parse_output(self, output: Dict[str, Any]) -> "GenerateOutput":
    """Parses the output from the OpenAI Batch API into a list of strings."""
    from openai.types.chat import ChatCompletion as OpenAIChatCompletion
    
    if "response" not in output:
        return []
    
    if output["response"]["status_code"] != 200:
        return []
    
    return self._generations_from_openai_completion(
        OpenAIChatCompletion(**output["response"]["body"])
    )
```

**Sources**: [src/distilabel/models/llms/openai.py:533-552](), [src/distilabel/models/llms/openai.py:489-531]()

### Batch Status Codes

| Status | Description | Action |
|--------|-------------|--------|
| `validating` | Input file being validated | Re-raise exception |
| `in_progress` | Batch processing | Re-raise exception |
| `finalizing` | Results being prepared | Re-raise exception |
| `completed` | All done, results available | Retrieve results |
| `failed` | Batch failed | Log error, skip or raise |
| `expired` | Batch expired (24h timeout) | Log error, skip or raise |
| `cancelled` | User cancelled | Log error, skip or raise |
| `cancelling` | Cancellation in progress | Log error, skip or raise |

**Sources**: [src/distilabel/models/llms/openai.py:509-527](), [tests/unit/models/llms/test_openai.py:422-471]()

---

## Usage Examples

### Basic Usage: Two-Run Pattern

```python
from distilabel.pipeline import Pipeline
from distilabel.steps import LoadDataFromDicts
from distilabel.steps.tasks import TextGeneration
from distilabel.models.llms import OpenAILLM

with Pipeline(name="batch-generation") as pipeline:
    load_data = LoadDataFromDicts(
        data=[{"instruction": f"Task {i}"} for i in range(1000)]
    )
    
    text_gen = TextGeneration(
        llm=OpenAILLM(
            model="gpt-3.5-turbo",
            use_offline_batch_generation=True
        )
    )
    
    load_data >> text_gen

# First run: submits jobs
distiset = pipeline.run()
# Returns empty Distiset, jobs submitted

# Wait 10-30 minutes for OpenAI to process...

# Second run: retrieves results
distiset = pipeline.run(use_cache=True)
# Returns Distiset with results
```

**Sources**: [tests/integration/test_offline_batch_generation.py:64-83]()

### Blocking Mode with Polling

```python
text_gen = TextGeneration(
    llm=OpenAILLM(
        model="gpt-3.5-turbo",
        use_offline_batch_generation=True,
        offline_batch_generation_block_until_done=10  # Poll every 10 seconds
    )
)

# Single run: blocks until complete
distiset = pipeline.run()
# Automatically polls every 10 seconds until results are ready
```

**Sources**: [src/distilabel/models/llms/base.py:203-263]()

### Handling Multiple Batches

If inputs exceed 100MB, multiple batch jobs are created:

```python
# Large dataset example
load_data = LoadDataFromDicts(
    data=[{"instruction": f"Long task {i} " * 1000} for i in range(10000)]
)

# Multiple batch files created automatically
# jobs_ids will contain multiple IDs: ("batch_1", "batch_2", "batch_3")
```

The LLM automatically splits inputs and aggregates results across all jobs.

**Sources**: [src/distilabel/models/llms/openai.py:701-733](), [src/distilabel/models/llms/openai.py:489-531]()

---

## Error Handling

### Exception Details

`DistilabelOfflineBatchGenerationNotFinishedException` structure:

```python
class DistilabelOfflineBatchGenerationNotFinishedException(Exception):
    """Exception raised when the offline batch generation is not finished."""
    
    def __init__(self, jobs_ids: Tuple[str, ...]) -> None:
        self.jobs_ids = jobs_ids
        super().__init__(
            f"Offline batch generation with jobs {jobs_ids} is not finished yet."
        )
```

The pipeline catches this exception and persists the `jobs_ids` in the cache before exiting.

**Sources**: [src/distilabel/exceptions.py]()

### Failure Modes

**Single Job Failure**: If only one batch job exists and it fails, a `RuntimeError` is raised:

```python
if batch.status in ("failed", "expired", "cancelled", "cancelling"):
    self._logger.error(
        f"OpenAI API batch with ID '{batch_id}' failed with status '{batch.status}'."
    )
    if len(self.jobs_ids) == 1:
        self.jobs_ids = None
        raise RuntimeError(
            f"The only OpenAI API Batch that was created with ID '{batch_id}'"
            f" failed with status '{batch.status}'."
        )
```

**Multiple Job Partial Failure**: If one of several jobs fails, it is skipped and processing continues with remaining jobs.

**Sources**: [src/distilabel/models/llms/openai.py:514-526](), [tests/unit/models/llms/test_openai.py:446-471]()

### Debugging Tips

1. **Check Job Status Manually**: Use job IDs from cache to check status on OpenAI dashboard
2. **Enable Logging**: Set log level to DEBUG to see batch API interactions
3. **Inspect Cache**: Check `pipeline.yaml` for serialized `jobs_ids`
4. **Timeout Handling**: OpenAI batches expire after 24 hours

**Sources**: [src/distilabel/models/llms/openai.py:489-531]()

---

## Limitations and Considerations

### Current Limitations

1. **Provider Support**: Only `OpenAILLM` implements offline batch generation
2. **Task Compatibility**: Not all tasks support this mode (must explicitly opt-in)
3. **No Real-time Results**: Minimum wait time based on provider batch processing
4. **Batch Size**: OpenAI has 100MB file limit and 50k request limit per batch

### Best Practices

1. **Large Datasets**: Use for datasets with 1000+ samples to maximize cost savings
2. **Non-urgent Generation**: Suitable when 10-30 minute latency is acceptable
3. **Cost Optimization**: OpenAI Batch API offers 50% discount
4. **State Management**: Always use `use_cache=True` for resumption
5. **Monitoring**: Check OpenAI dashboard for batch status and errors

**Sources**: [src/distilabel/models/llms/openai.py:46]()

### Future Extensions

Potential areas for extension:
- Support for other providers (Anthropic, Cohere) if they offer batch APIs
- Automatic retry logic for failed batches
- Progress reporting during polling mode
- Parallel batch submission and retrieval

**Sources**: [src/distilabel/models/llms/openai.py:415-488]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md](docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md)
- [src/distilabel/__init__.py](src/distilabel/__init__.py)
- [src/distilabel/distiset.py](src/distilabel/distiset.py)
- [src/distilabel/utils/card/distilabel_template.md](src/distilabel/utils/card/distilabel_template.md)
- [src/distilabel/utils/serialization.py](src/distilabel/utils/serialization.py)
- [tests/unit/pipeline/test_write_buffer.py](tests/unit/pipeline/test_write_buffer.py)
- [tests/unit/test_distiset.py](tests/unit/test_distiset.py)

</details>



## Purpose and Scope

This document covers distilabel's data management system, which handles the collection, organization, persistence, and distribution of datasets generated by pipelines. The system encompasses:

- **Distiset**: The primary data container that organizes outputs from pipeline leaf steps
- **Data collection mechanisms**: Internal buffering and writing during pipeline execution
- **Serialization system**: Type-aware persistence for pipeline configurations and state
- **Distribution targets**: Hugging Face Hub integration and local/cloud storage
- **Metadata management**: Pipeline configurations, execution logs, and step-generated artifacts

For information about how pipelines orchestrate data flow between steps during execution, see [Pipeline Execution and DAG](#3.2). For details on step-level input/output definitions, see [Steps](#4).

---

## Distiset: The Output Container

### Overview

`Distiset` is a dictionary-like container that holds the final outputs of a pipeline execution. Each key corresponds to a leaf step name (steps with no successors), and values are `datasets.Dataset` or `datasets.DatasetDict` objects.

**Distiset Structure Diagram**

```mermaid
graph TB
    subgraph "Pipeline Execution"
        Gen["GeneratorStep"]
        Step1["Step"]
        Step2["Step"]
        Leaf1["Leaf Step A"]
        Leaf2["Leaf Step B"]
    end
    
    subgraph "WriteBuffer Collection"
        WB["_WriteBuffer"]
        ParquetA["A/00001.parquet<br/>A/00002.parquet"]
        ParquetB["B/00001.parquet"]
    end
    
    subgraph "Distiset Container"
        DS["Distiset (dict-like)"]
        ConfigA["'leaf_step_a'<br/>Dataset/DatasetDict"]
        ConfigB["'leaf_step_b'<br/>Dataset/DatasetDict"]
    end
    
    subgraph "Associated Metadata"
        Pipeline["pipeline.yaml"]
        Log["pipeline.log"]
        Artifacts["artifacts/<br/>step_name/artifact_name/"]
    end
    
    Gen --> Step1
    Gen --> Step2
    Step1 --> Leaf1
    Step2 --> Leaf2
    
    Leaf1 --> WB
    Leaf2 --> WB
    WB --> ParquetA
    WB --> ParquetB
    
    ParquetA --> ConfigA
    ParquetB --> ConfigB
    ConfigA --> DS
    ConfigB --> DS
    
    DS -.references.-> Pipeline
    DS -.references.-> Log
    DS -.references.-> Artifacts
```

**Sources**: [src/distilabel/distiset.py:69-609]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `_pipeline_path` | `Optional[Path]` | Path to the `pipeline.yaml` configuration file |
| `_artifacts_path` | `Optional[Path]` | Directory containing step-generated artifacts |
| `_log_filename_path` | `Optional[Path]` | Path to the `pipeline.log` execution log |
| `_citations` | `Optional[List[str]]` | BibTeX citations extracted from steps |

**Sources**: [src/distilabel/distiset.py:86-89]()

### Configuration Naming

When a pipeline has multiple leaf steps, each becomes a separate dataset configuration. If there's only one leaf step, the configuration is named `"default"`.

```python
# Multiple leaf steps: configurations named after steps
distiset = {
    "leaf_step_1": Dataset(...),
    "leaf_step_2": Dataset(...),
}

# Single leaf step: configuration named "default"
distiset = {
    "default": Dataset(...),
}
```

**Sources**: [src/distilabel/distiset.py:721-723]()

---

## Data Collection During Execution

### _WriteBuffer: Internal Accumulation

During pipeline execution, the `_WriteBuffer` class accumulates batches from leaf steps and writes them to disk as Parquet files. This prevents memory overflow and enables incremental dataset generation.

**WriteBuffer Architecture**

```mermaid
graph LR
    subgraph "Pipeline Execution"
        LeafA["Leaf Step A<br/>yields batches"]
        LeafB["Leaf Step B<br/>yields batches"]
    end
    
    subgraph "_WriteBuffer"
        BufferA["_buffers['A']<br/>list of rows"]
        BufferB["_buffers['B']<br/>list of rows"]
        BatchSize["_buffers_dump_batch_size<br/>{'A': 50, 'B': 50}"]
    end
    
    subgraph "Disk Storage"
        FileA1["data/steps_outputs/A/00001.parquet"]
        FileA2["data/steps_outputs/A/00002.parquet"]
        FileB1["data/steps_outputs/B/00001.parquet"]
    end
    
    LeafA --> BufferA
    LeafB --> BufferB
    
    BufferA -->|"≥50 rows"| FileA1
    BufferA -->|"≥50 rows"| FileA2
    BufferB -->|"≥50 rows"| FileB1
    
    BatchSize -.controls.-> BufferA
    BatchSize -.controls.-> BufferB
```

**Sources**: [tests/unit/pipeline/test_write_buffer.py:30-61]()

### Buffer Operation Flow

1. **Initialization**: `_WriteBuffer` creates empty buffers for each leaf step
2. **Accumulation**: As batches complete, rows are added via `add_batch()`
3. **Threshold check**: When buffer reaches 50 rows (default), writes to Parquet
4. **File naming**: Sequential numbering (`00001.parquet`, `00002.parquet`, etc.)
5. **Finalization**: `close()` flushes remaining rows regardless of buffer size

**Sources**: [tests/unit/pipeline/test_write_buffer.py:62-109]()

### Creating Distiset from Buffer

The `create_distiset()` function reads the written Parquet files and constructs a `Distiset`:

```python
# Function signature
def create_distiset(
    data_dir: Path,
    pipeline_path: Optional[Path] = None,
    log_filename_path: Optional[Path] = None,
    enable_metadata: bool = False,
    dag: Optional["DAG"] = None,
) -> Distiset
```

**Process**:
1. Scans `data_dir/steps_outputs/` for subdirectories (one per leaf step)
2. Loads Parquet files using `datasets.load_dataset("parquet", ...)`
3. Optionally removes `distilabel_metadata` column if `enable_metadata=False`
4. Attaches pipeline configuration and log files if available
5. Extracts citations from DAG step docstrings

**Sources**: [src/distilabel/distiset.py:656-751]()

---

## Serialization System

### _Serializable Base Class

Distilabel uses a type-aware serialization system centered on the `_Serializable` base class. This enables pipeline configurations and components to be saved and reconstructed with full type information.

**Serialization Architecture**

```mermaid
graph TB
    subgraph "Serializable Objects"
        Pipeline["BasePipeline"]
        Step["_Step"]
        LLM["LLM"]
        Task["Task"]
    end
    
    subgraph "_Serializable Methods"
        Dump["dump()<br/>→ Dict[str, Any]"]
        Save["save()<br/>→ JSON/YAML"]
        FromDict["from_dict()<br/>← Dict"]
        FromFile["from_json()<br/>from_yaml()"]
    end
    
    subgraph "Serialized Format"
        TypeInfo["TYPE_INFO_KEY<br/>{'module': '...', 'name': '...'}"]
        Data["Component attributes"]
        Nested["Nested _Serializable<br/>objects with type_info"]
    end
    
    Pipeline --> Dump
    Step --> Dump
    LLM --> Dump
    Task --> Dump
    
    Dump --> TypeInfo
    Dump --> Data
    Dump --> Nested
    
    TypeInfo --> FromDict
    Data --> FromDict
    Nested --> FromDict
    
    FromDict --> Save
    Save --> FromFile
```

**Sources**: [src/distilabel/utils/serialization.py:175-354]()

### TYPE_INFO_KEY: Type Reconstruction

Every serialized object includes a `type_info` key containing:
- `module`: The full Python module path (e.g., `"distilabel.steps.tasks.text_generation"`)
- `name`: The class name (e.g., `"TextGeneration"`)

This enables `from_dict()` to dynamically import and instantiate the correct class:

```python
TYPE_INFO_KEY = "type_info"

# In serialized form
{
    "type_info": {
        "module": "distilabel.steps.tasks.text_generation",
        "name": "TextGeneration"
    },
    "llm": {...},
    "template": "...",
    ...
}
```

**Sources**: [src/distilabel/utils/serialization.py:50](), [src/distilabel/utils/serialization.py:107-122]()

### Supported Formats

| Format | Library | Use Case |
|--------|---------|----------|
| JSON | `orjson` | Fast serialization, batch manager state |
| YAML | `PyYAML` | Human-readable pipeline configurations |

**Write functions**:
- `write_json(filename: Path, data: Any)` - [src/distilabel/utils/serialization.py:125-134]()
- `write_yaml(filename: Path, data: Dict[str, Any])` - [src/distilabel/utils/serialization.py:150-159]()

**Read functions**:
- `read_json(filename: StrOrPath)` - [src/distilabel/utils/serialization.py:137-147]()
- `read_yaml(filename: StrOrPath)` - [src/distilabel/utils/serialization.py:162-172]()

**Sources**: [src/distilabel/utils/serialization.py:125-172]()

### Backward Compatibility

The serialization system handles import path changes through `_OLD_IMPORT_MODULE_ATTR` mapping:

```python
_OLD_IMPORT_MODULE_ATTR: Dict[Tuple[str, str], Tuple[str, str]] = {
    ("distilabel.pipeline.base", "_Batch"): 
        ("distilabel.pipeline.batch", "_Batch"),
    ("distilabel.pipeline.base", "_BatchManager"): 
        ("distilabel.pipeline.batch_manager", "_BatchManager"),
    ...
}
```

**Sources**: [src/distilabel/utils/serialization.py:58-68]()

---

## Persistence and Distribution

### Push to Hugging Face Hub

The `push_to_hub()` method uploads the `Distiset` to the Hugging Face Hub, with each leaf step becoming a separate dataset configuration.

**Hub Upload Flow**

```mermaid
sequenceDiagram
    participant User
    participant Distiset
    participant HFApi
    participant Repo as "HF Dataset Repo"
    
    User->>Distiset: push_to_hub(repo_id)
    
    loop For each configuration
        Distiset->>HFApi: dataset.push_to_hub(config_name)
        HFApi->>Repo: Upload parquet files
    end
    
    opt If artifacts exist
        Distiset->>HFApi: upload_folder(artifacts/)
        HFApi->>Repo: artifacts/step_name/artifact_name/
    end
    
    opt If include_script=True
        Distiset->>HFApi: upload_file(pipeline_script.py)
        HFApi->>Repo: pipeline_script.py
    end
    
    Distiset->>Distiset: _generate_card()
    Distiset->>HFApi: card.push_to_hub()
    HFApi->>Repo: README.md
    
    Distiset->>HFApi: upload_file(pipeline.yaml)
    HFApi->>Repo: pipeline.yaml
    
    Distiset->>HFApi: upload_file(pipeline.log)
    HFApi->>Repo: pipeline.log
```

**Method Signature**:
```python
def push_to_hub(
    self,
    repo_id: str,
    private: bool = False,
    token: Optional[str] = None,
    generate_card: bool = True,
    include_script: bool = False,
    **kwargs: Any,
) -> None
```

**Sources**: [src/distilabel/distiset.py:91-172]()

### Save to Disk

The `save_to_disk()` method writes the `Distiset` to local storage or cloud file systems (via `fsspec`).

**Directory Structure**:
```
distiset_path/
├── leaf_step_1/
│   ├── data-00000-of-00001.arrow
│   └── dataset_info.json
├── leaf_step_2/
│   ├── data-00000-of-00001.arrow
│   └── dataset_info.json
├── .distiset/
│   ├── README.md
│   ├── pipeline.yaml
│   └── pipeline.log
└── artifacts/
    ├── step_a/
    │   └── artifact_name/
    │       ├── metadata.json
    │       └── [artifact files]
    └── step_b/
        └── artifact_name/
            ├── metadata.json
            └── [artifact files]
```

**Method Signature**:
```python
def save_to_disk(
    self,
    distiset_path: PathLike,
    max_shard_size: Optional[Union[str, int]] = None,
    num_shards: Optional[int] = None,
    num_proc: Optional[int] = None,
    storage_options: Optional[dict] = None,
    save_card: bool = True,
    save_pipeline_config: bool = True,
    save_pipeline_log: bool = True,
) -> None
```

**Sources**: [src/distilabel/distiset.py:377-479]()

### Load from Disk

The `load_from_disk()` class method reconstructs a `Distiset` from a saved directory:

**Loading Process**:
1. Uses `fsspec` to handle local or remote file systems
2. Downloads to temporary directory if remote filesystem detected
3. Iterates through subdirectories, loading each as a `Dataset`
4. Reconstructs references to `pipeline.yaml`, `pipeline.log`, and `artifacts/`
5. Returns fully-configured `Distiset` instance

**Method Signature**:
```python
@classmethod
def load_from_disk(
    cls,
    distiset_path: PathLike,
    keep_in_memory: Optional[bool] = None,
    storage_options: Optional[Dict[str, Any]] = None,
    download_dir: Optional[PathLike] = None,
) -> Self
```

**Sources**: [src/distilabel/distiset.py:481-565]()

### Cloud Storage Support

Via `fsspec`, `Distiset` supports multiple storage backends:

| Backend | Protocol | Storage Options Example |
|---------|----------|-------------------------|
| Amazon S3 | `s3://` | `{"key": "...", "secret": "...", "client_kwargs": {...}}` |
| Google Cloud Storage | `gcs://` | `{"token": "...", "project": "..."}` |
| Azure Blob Storage | `az://` | `{"account_name": "...", "account_key": "..."}` |
| Local File System | `file://` | `None` |

**Sources**: [src/distilabel/distiset.py:412-426]()

---

## Dataset Card Generation

### Automatic Card Creation

`Distiset` automatically generates comprehensive dataset cards (README.md) documenting the pipeline structure, sample records, and artifacts.

**Dataset Card Components**

```mermaid
graph TB
    subgraph "Card Generation"
        GetCard["_get_card()"]
        Metadata["Extract metadata"]
        Samples["Sample records<br/>(first row from each config)"]
        Artifacts["Artifact metadata"]
        Citations["BibTeX citations"]
    end
    
    subgraph "DistilabelDatasetCard"
        Template["distilabel_template.md"]
        CardData["DatasetCardData<br/>(YAML frontmatter)"]
        Content["Markdown content"]
    end
    
    subgraph "Card Sections"
        Summary["Dataset Summary"]
        Structure["Dataset Structure<br/>(per configuration)"]
        ArtifactsList["Artifacts<br/>(generated files)"]
        References["References<br/>(citations)"]
    end
    
    GetCard --> Metadata
    GetCard --> Samples
    GetCard --> Artifacts
    GetCard --> Citations
    
    Metadata --> CardData
    Samples --> Content
    Artifacts --> ArtifactsList
    Citations --> References
    
    CardData --> Template
    Content --> Template
    ArtifactsList --> Template
    References --> Template
```

**Sources**: [src/distilabel/distiset.py:174-246]()

### Card Template

The dataset card is generated from `distilabel_template.md`, which includes:

1. **YAML Frontmatter**: 
   - `size_categories`: Auto-calculated (e.g., `"n<1K"`, `"1K<n<10K"`)
   - `tags`: Always includes `["synthetic", "distilabel", "rlaif"]`
   - Custom metadata preserved from existing repository

2. **Dataset Summary**: Instructions for reproducing the pipeline using `distilabel pipeline run`

3. **Dataset Structure**: JSON examples from each configuration with loading code

4. **Artifacts**: Table of step-generated artifacts with metadata

5. **References**: BibTeX citations extracted from step docstrings

**Sources**: [src/distilabel/utils/card/distilabel_template.md:1-98]()

### Sample Records Processing

The card generation truncates large lists and handles special types:

- **Images**: Detected via `PIL.ImageFile`, set to empty string to avoid bloat
- **Long lists**: Truncated to first 10 elements with `"... (truncated - showing 10 of N elements)"` message

**Sources**: [src/distilabel/distiset.py:199-222]()

---

## Artifacts Management

### Step-Generated Artifacts

Steps can generate auxiliary files (FAISS indices, plots, models) using the `save_artifact()` method. These are preserved and distributed alongside the dataset.

**Artifact Saving Interface**

```mermaid
graph LR
    subgraph "Step Execution"
        Step["Step.process()"]
        SaveArtifact["save_artifact(<br/>name,<br/>write_function,<br/>metadata)"]
    end
    
    subgraph "Artifact Storage"
        ArtifactDir["artifacts/<br/>step_name/<br/>artifact_name/"]
        Files["[artifact files]"]
        Meta["metadata.json"]
    end
    
    subgraph "Distribution"
        Hub["HF Hub:<br/>repo/artifacts/..."]
        Disk["Local:<br/>distiset_path/artifacts/..."]
    end
    
    Step --> SaveArtifact
    SaveArtifact --> ArtifactDir
    ArtifactDir --> Files
    ArtifactDir --> Meta
    
    ArtifactDir --> Hub
    ArtifactDir --> Disk
```

**Sources**: [docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md:1-124]()

### Artifact Metadata Structure

Each artifact includes a `metadata.json` file with user-defined information:

```python
# Example usage in a step
self.save_artifact(
    name="text_character_count_distribution",
    write_function=lambda path: plt.savefig(path / "figure.png"),
    metadata={"type": "image", "library": "matplotlib"},
)
```

The `_get_artifacts_metadata()` method collects this metadata for inclusion in the dataset card:

```python
def _get_artifacts_metadata(self) -> Dict[str, List[Dict[str, Any]]]:
    # Returns: {"step_name": [{"name": "artifact_name", "metadata": {...}}]}
```

**Sources**: [src/distilabel/distiset.py:248-272]()

### Artifacts in Dataset Cards

Artifacts appear in the dataset card's "Artifacts" section:

```markdown
## Artifacts

* **Step**: `count_text_characters`
  * **Artifact name**: `text_character_count_distribution`
    * `type`: image
    * `library`: matplotlib
```

**Sources**: [src/distilabel/utils/card/distilabel_template.md:73-86]()

---

## Metadata Files

### pipeline.yaml

The `pipeline.yaml` file is a YAML-serialized representation of the complete pipeline configuration. It includes:

- All steps with their configurations and type information
- DAG connections between steps
- LLM configurations (excluding sensitive keys like `api_key`)
- Runtime parameters and their default values

This file enables exact pipeline reproduction:
```bash
distilabel pipeline run --config "pipeline.yaml"
```

**Sources**: [src/distilabel/distiset.py:38](), [src/distilabel/distiset.py:328-336]()

### pipeline.log

The `pipeline.log` file contains execution logs from the pipeline run, including:

- Step initialization messages
- Batch processing progress
- Error messages and warnings
- Timing information

**Sources**: [src/distilabel/distiset.py:39](), [src/distilabel/distiset.py:338-346]()

### Citations Extraction

The `_grab_citations()` function extracts citations from step docstrings:

1. Parses Google-style docstrings using `parse_google_docstring()`
2. Extracts explicit `Citations:` sections
3. For `References:` sections, attempts to fetch BibTeX from arXiv URLs using `get_bibtex()`
4. Returns deduplicated list of BibTeX entries

**Sources**: [src/distilabel/distiset.py:754-786]()

---

## Data Management Constants

The following constants define key paths and folder names:

| Constant | Value | Purpose |
|----------|-------|---------|
| `DISTISET_CONFIG_FOLDER` | `".distiset"` | Stores README, pipeline.yaml, pipeline.log |
| `DISTISET_ARTIFACTS_FOLDER` | `"artifacts"` | Stores step-generated artifacts |
| `STEPS_OUTPUTS_PATH` | `"steps_outputs"` | WriteBuffer parquet files during execution |
| `STEPS_ARTIFACTS_PATH` | `"steps_artifacts"` | Artifacts during execution |
| `PIPELINE_CONFIG_FILENAME` | `"pipeline.yaml"` | Pipeline configuration file name |
| `PIPELINE_LOG_FILENAME` | `"pipeline.log"` | Pipeline log file name |

**Sources**: [src/distilabel/distiset.py:35-42]()

---

## Train-Test Split Support

`Distiset` provides a `train_test_split()` method that converts each `Dataset` into a `DatasetDict` with train/test splits:

```python
def train_test_split(
    self,
    train_size: float,
    shuffle: bool = True,
    seed: Optional[int] = None,
) -> Self
```

**Behavior**:
- Applies split to all configurations in the `Distiset`
- Returns the modified `Distiset` with `DatasetDict` values
- Each configuration becomes `{"train": Dataset, "test": Dataset}`

**Sources**: [src/distilabel/distiset.py:348-375]()

---

## Complete Data Lifecycle

```mermaid
graph TB
    subgraph "1. Pipeline Execution"
        Run["Pipeline.run()"]
        Steps["Steps process batches"]
        WriteBuffer["_WriteBuffer accumulates"]
        Parquet["Write to parquet files"]
    end
    
    subgraph "2. Distiset Creation"
        Create["create_distiset()"]
        Load["Load parquet → Dataset"]
        Attach["Attach pipeline.yaml,<br/>pipeline.log, artifacts"]
        Citations["Extract citations"]
    end
    
    subgraph "3. Persistence"
        Hub["push_to_hub()"]
        Disk["save_to_disk()"]
        Card["Generate dataset card"]
    end
    
    subgraph "4. Distribution"
        HFRepo["HF Dataset Repository"]
        LocalFS["Local/Cloud Storage"]
        LoadBack["load_from_disk()"]
    end
    
    Run --> Steps
    Steps --> WriteBuffer
    WriteBuffer --> Parquet
    Parquet --> Create
    
    Create --> Load
    Load --> Attach
    Attach --> Citations
    
    Citations --> Hub
    Citations --> Disk
    Hub --> Card
    Disk --> Card
    
    Card --> HFRepo
    Card --> LocalFS
    HFRepo --> LoadBack
    LocalFS --> LoadBack
```

**Sources**: [src/distilabel/distiset.py:656-751](), [src/distilabel/distiset.py:91-172](), [src/distilabel/distiset.py:377-479](), [src/distilabel/distiset.py:481-565]()

---

# Page: Distiset

# Distiset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md](docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md)
- [src/distilabel/__init__.py](src/distilabel/__init__.py)
- [src/distilabel/distiset.py](src/distilabel/distiset.py)
- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/utils/card/distilabel_template.md](src/distilabel/utils/card/distilabel_template.md)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/pipeline/test_write_buffer.py](tests/unit/pipeline/test_write_buffer.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)
- [tests/unit/test_distiset.py](tests/unit/test_distiset.py)

</details>



The `Distiset` class serves as the primary output container for distilabel pipelines, providing a unified interface for managing multiple datasets, their metadata, artifacts, and publishing capabilities. It extends Python's `dict` interface to store datasets from different pipeline steps while maintaining associated pipeline configuration, logs, and generated artifacts.

For information about pipeline execution and step processing, see [3](#3). For details about data serialization utilities, see [7.2](#7.2).

## Purpose and Architecture

The `Distiset` acts as a comprehensive data management solution that bridges pipeline execution results with data persistence and sharing. It wraps `datasets.Dataset` objects while providing additional functionality for metadata tracking, artifact management, and seamless integration with the Hugging Face Hub.

```mermaid
graph TB
    subgraph "Pipeline Execution"
        PipelineRun["Pipeline.run()"]
        StepOutputs["Step Outputs"]
        WriteBuffer["_WriteBuffer"]
    end
    
    subgraph "Distiset Creation"
        CreateDistiset["create_distiset()"]
        DistisetClass["Distiset"]
    end
    
    subgraph "Distiset Contents"
        Datasets["Multiple datasets.Dataset"]
        PipelineConfig["pipeline.yaml"]
        PipelineLog["pipeline.log"]
        Artifacts["Step Artifacts"]
        Citations["Citations"]
    end
    
    subgraph "Output Destinations"
        HubPush["push_to_hub()"]
        DiskSave["save_to_disk()"]
        HFHub["Hugging Face Hub"]
        LocalStorage["Local/Cloud Storage"]
    end
    
    PipelineRun --> StepOutputs
    StepOutputs --> WriteBuffer
    WriteBuffer --> CreateDistiset
    CreateDistiset --> DistisetClass
    
    DistisetClass --> Datasets
    DistisetClass --> PipelineConfig
    DistisetClass --> PipelineLog
    DistisetClass --> Artifacts
    DistisetClass --> Citations
    
    DistisetClass --> HubPush
    DistisetClass --> DiskSave
    HubPush --> HFHub
    DiskSave --> LocalStorage
```

Sources: [src/distilabel/distiset.py:69-84](), [src/distilabel/distiset.py:656-691]()

## Core Data Structure

The `Distiset` class inherits from `dict` and stores datasets using step names as keys. Each dataset corresponds to the output of a leaf step in the pipeline DAG.

```mermaid
graph LR
    subgraph "Distiset Dictionary Interface"
        DistisetDict["Distiset"]
        LeafStep1["'leaf_step_1': Dataset"]
        LeafStep2["'leaf_step_2': Dataset"]
        LeafStepN["'leaf_step_n': Dataset"]
    end
    
    subgraph "Associated Metadata"
        PipelinePath["_pipeline_path: Path"]
        ArtifactsPath["_artifacts_path: Path"]
        LogPath["_log_filename_path: Path"]
        CitationsList["_citations: List[str]"]
    end
    
    DistisetDict --> LeafStep1
    DistisetDict --> LeafStep2
    DistisetDict --> LeafStepN
    
    DistisetDict --> PipelinePath
    DistisetDict --> ArtifactsPath
    DistisetDict --> LogPath
    DistisetDict --> CitationsList
```

The key attributes include:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_pipeline_path` | `Optional[Path]` | Path to `pipeline.yaml` configuration file |
| `_artifacts_path` | `Optional[Path]` | Directory containing step-generated artifacts |
| `_log_filename_path` | `Optional[Path]` | Path to `pipeline.log` execution log |
| `_citations` | `Optional[List[str]]` | Academic citations from pipeline steps |

Sources: [src/distilabel/distiset.py:69-89]()

## Hub Integration and Publishing

The `push_to_hub()` method provides comprehensive publishing capabilities to the Hugging Face Hub, including dataset upload, artifact management, and automatic dataset card generation.

```mermaid
flowchart TD
    PushToHub["push_to_hub(repo_id)"]
    
    subgraph "Dataset Upload"
        IterateDatasets["Iterate self.items()"]
        DatasetPush["dataset.push_to_hub(config_name=name)"]
    end
    
    subgraph "Artifact Upload"
        CheckArtifacts["Check self.artifacts_path"]
        UploadArtifacts["upload_folder(artifacts)"]
    end
    
    subgraph "Script Upload"
        IncludeScript["include_script=True"]
        UploadScript["upload_file(script)"]
    end
    
    subgraph "Card Generation"
        GenerateCard["generate_card=True"]
        CreateCard["_generate_card()"]
        ExtractMetadata["_extract_readme_metadata()"]
        UploadCard["card.push_to_hub()"]
    end
    
    subgraph "Config Upload"
        UploadPipelineYaml["upload_file(pipeline.yaml)"]
        UploadPipelineLog["upload_file(pipeline.log)"]
    end
    
    PushToHub --> IterateDatasets
    IterateDatasets --> DatasetPush
    
    PushToHub --> CheckArtifacts
    CheckArtifacts --> UploadArtifacts
    
    PushToHub --> IncludeScript
    IncludeScript --> UploadScript
    
    PushToHub --> GenerateCard
    GenerateCard --> CreateCard
    CreateCard --> ExtractMetadata
    CreateCard --> UploadCard
    
    PushToHub --> UploadPipelineYaml
    PushToHub --> UploadPipelineLog
```

Sources: [src/distilabel/distiset.py:91-173]()

## Local Storage and Serialization

The `save_to_disk()` and `load_from_disk()` methods support both local and remote filesystem operations using `fsspec` for cloud storage compatibility.

### Storage Structure

```mermaid
graph TB
    subgraph "Distiset Folder Structure"
        DistisetRoot["distiset_path/"]
        
        subgraph "Dataset Folders"
            LeafStep1Dir["leaf_step_1/"]
            LeafStep2Dir["leaf_step_2/"]
            ParquetFiles["*.parquet files"]
        end
        
        subgraph "DISTISET_CONFIG_FOLDER"
            ConfigDir[".distiset/"]
            PipelineYaml["pipeline.yaml"]
            PipelineLog["pipeline.log"]
            ReadmeMd["README.md"]
        end
        
        subgraph "DISTISET_ARTIFACTS_FOLDER"
            ArtifactsDir["artifacts/"]
            StepArtifacts["step_name/artifact_name/"]
            MetadataJson["metadata.json"]
        end
    end
    
    DistisetRoot --> LeafStep1Dir
    DistisetRoot --> LeafStep2Dir
    LeafStep1Dir --> ParquetFiles
    LeafStep2Dir --> ParquetFiles
    
    DistisetRoot --> ConfigDir
    ConfigDir --> PipelineYaml
    ConfigDir --> PipelineLog
    ConfigDir --> ReadmeMd
    
    DistisetRoot --> ArtifactsDir
    ArtifactsDir --> StepArtifacts
    StepArtifacts --> MetadataJson
```

### Key Methods

| Method | Purpose | Remote Support |
|--------|---------|----------------|
| `save_to_disk()` | Persist Distiset to storage | ✓ via `storage_options` |
| `load_from_disk()` | Load Distiset from storage | ✓ via `storage_options` |

Sources: [src/distilabel/distiset.py:377-480](), [src/distilabel/distiset.py:481-565]()

## Artifact Management

The `Distiset` automatically manages artifacts generated by pipeline steps through the `save_artifact()` method available to steps. These artifacts are preserved and uploaded alongside datasets.

```mermaid
graph LR
    subgraph "Step Execution"
        StepProcess["step.process()"]
        SaveArtifact["step.save_artifact()"]
        ArtifactFiles["Generated Files"]
    end
    
    subgraph "Artifact Storage"
        StepsArtifactsPath["STEPS_ARTIFACTS_PATH"]
        StepFolder["step_name/"]
        ArtifactFolder["artifact_name/"]
        MetadataFile["metadata.json"]
    end
    
    subgraph "Distiset Integration"
        GetArtifactsMetadata["_get_artifacts_metadata()"]
        ArtifactsPath["distiset.artifacts_path"]
        CardGeneration["Dataset Card"]
    end
    
    StepProcess --> SaveArtifact
    SaveArtifact --> ArtifactFiles
    ArtifactFiles --> StepsArtifactsPath
    
    StepsArtifactsPath --> StepFolder
    StepFolder --> ArtifactFolder
    ArtifactFolder --> MetadataFile
    
    ArtifactsPath --> GetArtifactsMetadata
    GetArtifactsMetadata --> CardGeneration
```

The `_get_artifacts_metadata()` method extracts artifact information for dataset card generation:

Sources: [src/distilabel/distiset.py:248-272](), [docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md:1-124]()

## Dataset Card Generation

The `_get_card()` method creates comprehensive dataset cards using the `DistilabelDatasetCard` class and a Jinja2 template.

### Card Components

| Component | Source | Purpose |
|-----------|--------|---------|
| Metadata | `size_categories_parser()`, tags | Hub discoverability |
| Sample Records | First record from each dataset | Data structure preview |
| Artifacts | `_get_artifacts_metadata()` | Generated asset documentation |
| Citations | `_grab_citations()` from DAG | Academic references |
| Script Info | `include_script` parameter | Reproducibility |

### Card Generation Flow

```mermaid
flowchart TD
    GetCard["_get_card()"]
    
    subgraph "Data Collection"
        SampleRecords["Extract sample_records"]
        ExtractMetadata["_extract_readme_metadata()"]
        ArtifactsMetadata["_get_artifacts_metadata()"]
        Citations["self.citations"]
    end
    
    subgraph "Template Processing"
        DistilabelTemplate["distilabel_template.md"]
        Jinja2Render["Jinja2 Rendering"]
        DatasetCardData["DatasetCardData"]
    end
    
    subgraph "Card Creation"
        FromTemplate["DistilabelDatasetCard.from_template()"]
        FinalCard["Generated Card"]
    end
    
    GetCard --> SampleRecords
    GetCard --> ExtractMetadata
    GetCard --> ArtifactsMetadata
    GetCard --> Citations
    
    SampleRecords --> FromTemplate
    ExtractMetadata --> DatasetCardData
    ArtifactsMetadata --> FromTemplate
    Citations --> FromTemplate
    
    DatasetCardData --> FromTemplate
    DistilabelTemplate --> Jinja2Render
    Jinja2Render --> FromTemplate
    FromTemplate --> FinalCard
```

Sources: [src/distilabel/distiset.py:174-246](), [src/distilabel/utils/card/distilabel_template.md:1-98]()

## Utility Functions

### Distiset Creation

The `create_distiset()` function serves as the primary factory method for creating `Distiset` instances from pipeline buffer data:

```mermaid
graph TD
    CreateDistisetFunc["create_distiset(data_dir)"]
    
    subgraph "Data Loading"
        StepsOutputsDir["data_dir/steps_outputs"]
        IterateFiles["Iterate step directories"]
        LoadDataset["load_dataset('parquet')"]
        RemoveMetadata["Remove DISTILABEL_METADATA_KEY"]
    end
    
    subgraph "Metadata Assignment"
        SetPipelinePath["Set pipeline_path"]
        SetLogPath["Set log_filename_path"]
        SetArtifactsPath["Set artifacts_path"]
        GrabCitations["_grab_citations(dag)"]
    end
    
    subgraph "Output Processing"
        SingleDataset["len(distiset) == 1"]
        RenameDefault["Rename to 'default'"]
        FinalDistiset["Distiset"]
    end
    
    CreateDistisetFunc --> StepsOutputsDir
    StepsOutputsDir --> IterateFiles
    IterateFiles --> LoadDataset
    LoadDataset --> RemoveMetadata
    
    CreateDistisetFunc --> SetPipelinePath
    CreateDistisetFunc --> SetLogPath
    CreateDistisetFunc --> SetArtifactsPath
    CreateDistisetFunc --> GrabCitations
    
    RemoveMetadata --> SingleDataset
    SingleDataset --> RenameDefault
    RenameDefault --> FinalDistiset
```

### Citation Extraction

The `_grab_citations()` function extracts academic references from pipeline steps:

Sources: [src/distilabel/distiset.py:656-786](), [src/distilabel/distiset.py:754-786]()

## Dataset Manipulation

The `Distiset` provides additional methods for dataset manipulation:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `train_test_split()` | Split datasets into train/test | `Self` |
| `transform_columns_to_image()` | Convert string columns to PIL Images | `Self` |

These methods operate on all contained datasets simultaneously, maintaining the dictionary structure while transforming the underlying data.

Sources: [src/distilabel/distiset.py:348-375](), [src/distilabel/distiset.py:610-653]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md](docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md)
- [src/distilabel/__init__.py](src/distilabel/__init__.py)
- [src/distilabel/distiset.py](src/distilabel/distiset.py)
- [src/distilabel/utils/card/distilabel_template.md](src/distilabel/utils/card/distilabel_template.md)
- [src/distilabel/utils/serialization.py](src/distilabel/utils/serialization.py)
- [tests/unit/pipeline/test_write_buffer.py](tests/unit/pipeline/test_write_buffer.py)
- [tests/unit/test_distiset.py](tests/unit/test_distiset.py)

</details>



The distilabel serialization system provides type-safe persistence for distilabel objects to JSON and YAML formats. The system preserves complete type information to enable exact reconstruction of complex object hierarchies including pipelines, steps, LLMs, and their configurations.

This page documents the serialization utilities, type safety mechanisms, and backward compatibility features. For information about data management in general, see [Data Management](#7), and for details on how datasets are handled, see [Distiset](#7.1).

## Core Serialization Architecture

Distilabel's serialization system centers on the `_Serializable` base class, which provides type-safe serialization for all distilabel components. The system uses the `TYPE_INFO_KEY` constant to preserve module and class information during serialization.

#### _Serializable Class Structure

```mermaid
classDiagram
    class _Serializable {
        +_type_info Dict
        +dump(**kwargs) Dict
        +save(path, format, dump) None
        +from_dict(data) Self
        +from_json(path) Self  
        +from_yaml(path) Self
        +from_file(path) Self
        -_model_dump(obj, **kwargs) Dict
    }
    
    class RuntimeParametersMixin {
        +runtime_parameters Dict
    }
    
    class BaseModel {
        +model_fields Dict
        +model_dump() Dict
    }
    
    class Pipeline {
        +save()
        +from_dict()
    }
    
    class Step {
        +save()
        +from_dict()
    }
    
    class LLM {
        +save() 
        +from_dict()
    }
    
    _Serializable <|-- Pipeline
    _Serializable <|-- Step
    _Serializable <|-- LLM
    BaseModel <|-- Pipeline
    BaseModel <|-- Step
    BaseModel <|-- LLM
    RuntimeParametersMixin <|-- Step
```

#### Core Constants and Types

| Constant | Value | Purpose |
|----------|-------|---------|
| `DISTILABEL_FILENAME` | `"distilabel-file.json"` | Default filename for serialized objects |
| `TYPE_INFO_KEY` | `"type_info"` | Dictionary key storing module and class information |
| `SaveFormats` | `Literal["json", "yaml"]` | Supported serialization formats |

Sources: [src/distilabel/utils/serialization.py:175-354](), [src/distilabel/utils/serialization.py:49-54]()

## Serialization Format

When a `_Serializable` object is converted to a dictionary via the `dump()` method, it includes the `TYPE_INFO_KEY` field that stores the object's module and class name. The `load_with_type_info()` function uses this information to reconstruct the exact object type.

#### Type Information Structure

```mermaid
flowchart TB
    subgraph SerializedDict ["Serialized Dictionary"]
        objectAttrs["Object Attributes<br/>(model fields, configurations)"]
        typeInfoKey["TYPE_INFO_KEY: 'type_info'"]
        
        subgraph TypeInfo ["type_info Dictionary"]
            moduleField["'module': 'distilabel.steps.tasks'"]
            nameField["'name': 'TextGeneration'"]
        end
        
        typeInfoKey --> TypeInfo
    end
    
    subgraph Reconstruction ["Object Reconstruction"]
        getModuleAttr["_get_module_attr(module, name)"]
        classLookup["importlib.import_module(module)"]
        instanceCreation["cls(**attributes)"]
        
        getModuleAttr --> classLookup
        classLookup --> instanceCreation
    end
    
    SerializedDict --> getModuleAttr
    TypeInfo --> getModuleAttr
```

#### Example Serialized Object

```json
{
  "llm": {
    "model": "gpt-3.5-turbo",
    "api_key": "[EXCLUDED]",
    "type_info": {
      "module": "distilabel.llms.openai",
      "name": "OpenAILLM"
    }
  },
  "system_prompt": "You are a helpful assistant",
  "type_info": {
    "module": "distilabel.steps.tasks",
    "name": "TextGeneration"
  }
}
```

Sources: [src/distilabel/utils/serialization.py:225-242](), [src/distilabel/utils/serialization.py:85-122](), [src/distilabel/utils/serialization.py:71-82]()

## The Serialization Process

The serialization process converts a distilabel object into a dictionary with type information, which can then be saved to a file. The deserialization process reverses this, loading data from a file and reconstructing the original object.

```mermaid
sequenceDiagram
    participant User
    participant Object as Serializable Object
    participant Serializer as Serialization System
    participant Storage as File System
    
    User->>Object: Create object
    User->>Object: Configure object
    User->>Object: Call save() method
    
    Object->>Serializer: dump() to get serializable dict
    Serializer->>Serializer: _model_dump() to serialize attributes
    Serializer->>Serializer: Add type_info
    Serializer->>Serializer: Handle nested objects
    Serializer-->>Object: Return serialized dictionary
    
    Object->>Storage: Write serialized data to file
    
    Note over User,Storage: Later, when deserializing...
    
    User->>Object: Call from_file() (class method)
    Object->>Storage: Read file contents
    Storage-->>Object: Return serialized data
    Object->>Serializer: Parse data and extract type_info
    Serializer->>Serializer: Recreate class instance
    Serializer->>Serializer: Reconstruct nested objects
    Serializer-->>User: Return reconstructed object
```

Sources: [src/distilabel/utils/serialization.py:225-242](), [src/distilabel/utils/serialization.py:244-283](), [src/distilabel/utils/serialization.py:286-353]()

## Using the Serialization System

Distilabel components that inherit from `_Serializable` can be saved and loaded using the provided methods. The system supports both JSON and YAML formats.

### Saving Objects

Objects can be saved to files using the `save()` method:

```python
# Save object to a JSON file
my_object.save(path="my_object.json")

# Save object to a YAML file
my_object.save(path="my_object.yaml", format="yaml")
```

Sources: [src/distilabel/utils/serialization.py:244-283]()

### Loading Objects

Objects can be loaded from files using class methods:

```python
# Load from a JSON file
my_object = MyClass.from_json("my_object.json")

# Load from a YAML file
my_object = MyClass.from_yaml("my_object.yaml")

# Automatically detect file format based on extension
my_object = MyClass.from_file("my_object.json")
```

Sources: [src/distilabel/utils/serialization.py:298-353]()

## Special Type Handling

The `_model_dump()` method in `_Serializable` includes special handling for complex types that require custom serialization logic.

### Enum Serialization

Enum types are detected and serialized with complete type information to enable proper reconstruction:

```json
{
  "_type": "enum",
  "_enum_type": "str",
  "_name": "ModelProviderType", 
  "_values": {"OPENAI": "openai", "ANTHROPIC": "anthropic"}
}
```

The serialization checks for `EnumType` instances and stores the enum name, values mapping, and underlying value type.

### RuntimeParametersMixin Lists

Lists containing `RuntimeParametersMixin` objects are serialized with indexed keys to preserve order and type information:

```json
{
  "steps": {
    "0": {"type_info": {...}, "param1": "value1"},
    "1": {"type_info": {...}, "param2": "value2"}
  }
}
```

### Nested Serializable Objects

The `_extra_serializable_fields()` function identifies nested `_Serializable` objects within a parent object and recursively serializes them. This handles complex hierarchies like LLMs within Tasks within Pipelines.

```mermaid
graph TD
    subgraph ParentObject ["Parent _Serializable Object"]
        parent["Parent Instance"]
        nested1["Nested _Serializable #1"]
        nested2["Nested _Serializable #2"]
        nestedList["List[_Serializable]"]
        
        parent --> nested1
        parent --> nested2
        parent --> nestedList
    end
    
    subgraph SerializationProcess ["_model_dump() Process"]
        modelDump["obj.model_dump()"]
        enumCheck["Check for EnumType attributes"]
        listCheck["Check for RuntimeParametersMixin lists"]
        extraFields["_extra_serializable_fields(obj)"]
        recursiveDump["Recursive .dump() calls"]
        
        modelDump --> enumCheck
        enumCheck --> listCheck
        listCheck --> extraFields
        extraFields --> recursiveDump
    end
    
    ParentObject --> SerializationProcess
```

Sources: [src/distilabel/utils/serialization.py:200-223](), [src/distilabel/utils/serialization.py:361-390](), [src/distilabel/utils/serialization.py:209-214]()

## Utility Functions

The serialization module provides utility functions for:

1. **Reading and Writing Files**:
   - `read_json`/`write_json`: Read/write JSON files
   - `read_yaml`/`write_yaml`: Read/write YAML files

2. **Type Handling**:
   - `load_with_type_info`: Recreate objects from dictionaries with type information
   - `_get_module_attr`: Get class types based on module and name

Sources: [src/distilabel/utils/serialization.py:125-172](), [src/distilabel/utils/serialization.py:71-82](), [src/distilabel/utils/serialization.py:85-122]()

## Backwards Compatibility

The serialization system maintains backwards compatibility through the `_OLD_IMPORT_MODULE_ATTR` mapping, which redirects deprecated import paths to their current locations during deserialization.

### Import Path Migration

| Old Import Path | New Import Path |
|----------------|----------------|
| `distilabel.pipeline.base._Batch` | `distilabel.pipeline.batch._Batch` |
| `distilabel.pipeline.base._BatchManager` | `distilabel.pipeline.batch_manager._BatchManager` |
| `distilabel.pipeline.base._BatchManagerStep` | `distilabel.pipeline.batch_manager._BatchManagerStep` |

The `_get_module_attr()` function checks the mapping before attempting to import modules:

```mermaid
flowchart TD
    loadRequest["load_with_type_info(data)"]
    extractTypeInfo["Extract module, name from type_info"]
    checkMapping["Check _OLD_IMPORT_MODULE_ATTR"]
    
    subgraph ImportResolution ["Module Resolution"]
        oldPathFound["Old path found in mapping?"]
        useNewPath["Use remapped (module, name)"]
        useOriginalPath["Use original (module, name)"]
        importModule["importlib.import_module(module)"]
        getClass["getattr(mod, name)"]
    end
    
    subgraph ObjectCreation ["Object Creation"]
        createInstance["cls(**attributes)"]
        pydanticCheck["Is BaseModel subclass?"]
        filterFields["Filter unknown fields"]
        finalInstance["Return instance"]
    end
    
    loadRequest --> extractTypeInfo
    extractTypeInfo --> checkMapping
    checkMapping --> oldPathFound
    oldPathFound -->|Yes| useNewPath
    oldPathFound -->|No| useOriginalPath
    useNewPath --> importModule
    useOriginalPath --> importModule
    importModule --> getClass
    getClass --> createInstance
    createInstance --> pydanticCheck
    pydanticCheck --> filterFields
    filterFields --> finalInstance
```

This migration system allows objects serialized with older distilabel versions to be loaded seamlessly in newer versions without manual intervention.

Sources: [src/distilabel/utils/serialization.py:58-68](), [src/distilabel/utils/serialization.py:71-82](), [src/distilabel/utils/serialization.py:114-122]()

## Implementation Details

The serialization system uses high-performance libraries and includes specific optimizations for distilabel use cases.

### Core Dependencies

| Library | Purpose | Key Features |
|---------|---------|--------------|
| `orjson` | JSON serialization | High performance, NumPy array support via `OPT_SERIALIZE_NUMPY` |
| `PyYAML` | YAML serialization | Human-readable configuration files with `FullLoader` |
| `Pydantic` | Model validation | Field validation, type checking, model serialization |

### File I/O Functions

```mermaid
graph LR
    subgraph WriteOperations ["Write Operations"]
        writeJson["write_json(filename, data)"]
        writeYaml["write_yaml(filename, data)"]
        
        writeJson --> orjsonDumps["orjson.dumps(data, OPT_SERIALIZE_NUMPY)"]
        writeYaml --> yamlDump["yaml.dump(data, default_flow_style=False)"]
    end
    
    subgraph ReadOperations ["Read Operations"]
        readJson["read_json(filename)"]
        readYaml["read_yaml(filename)"]
        
        readJson --> orjsonLoads["orjson.loads(f.read())"]
        readYaml --> yamlLoad["yaml.load(file, FullLoader)"]
    end
    
    subgraph FileSystem ["File System"]
        createDirs["filename.parent.mkdir(parents=True, exist_ok=True)"]
        jsonFile["*.json files"]
        yamlFile["*.yaml/*.yml files"]
    end
    
    writeJson --> createDirs
    writeYaml --> createDirs
    writeJson --> jsonFile
    writeYaml --> yamlFile
    readJson --> jsonFile
    readYaml --> yamlFile
```

### Security Considerations

- API keys and sensitive fields are excluded from serialization via `exclude="api_key"`
- Private attributes (starting with `_`) are filtered out during serialization
- Unknown fields are dropped when deserializing to Pydantic models to prevent injection

Sources: [src/distilabel/utils/serialization.py:20-44](), [src/distilabel/utils/serialization.py:125-172](), [src/distilabel/utils/serialization.py:196-197](), [src/distilabel/utils/serialization.py:237]()

## Customizing Serialization

Components can customize their serialization behavior by overriding the `_model_dump` method. This is used for classes that need special handling beyond what the default serialization provides.

For example, the DAG class may need special handling for its graph structure, which would be implemented by overriding the `_model_dump` method.

Sources: [src/distilabel/utils/serialization.py:180-223]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md](docs/sections/how_to_guides/advanced/saving_step_generated_artifacts.md)
- [src/distilabel/__init__.py](src/distilabel/__init__.py)
- [src/distilabel/distiset.py](src/distilabel/distiset.py)
- [src/distilabel/pipeline/_dag.py](src/distilabel/pipeline/_dag.py)
- [src/distilabel/pipeline/base.py](src/distilabel/pipeline/base.py)
- [src/distilabel/pipeline/local.py](src/distilabel/pipeline/local.py)
- [src/distilabel/pipeline/ray.py](src/distilabel/pipeline/ray.py)
- [src/distilabel/steps/__init__.py](src/distilabel/steps/__init__.py)
- [src/distilabel/steps/base.py](src/distilabel/steps/base.py)
- [src/distilabel/steps/columns/group.py](src/distilabel/steps/columns/group.py)
- [src/distilabel/steps/columns/utils.py](src/distilabel/steps/columns/utils.py)
- [src/distilabel/steps/tasks/__init__.py](src/distilabel/steps/tasks/__init__.py)
- [src/distilabel/utils/card/distilabel_template.md](src/distilabel/utils/card/distilabel_template.md)
- [src/distilabel/utils/logging.py](src/distilabel/utils/logging.py)
- [tests/integration/test_branching_missaligmnent.py](tests/integration/test_branching_missaligmnent.py)
- [tests/integration/test_pipe_simple.py](tests/integration/test_pipe_simple.py)
- [tests/unit/pipeline/test_base.py](tests/unit/pipeline/test_base.py)
- [tests/unit/pipeline/test_dag.py](tests/unit/pipeline/test_dag.py)
- [tests/unit/pipeline/test_local.py](tests/unit/pipeline/test_local.py)
- [tests/unit/pipeline/test_write_buffer.py](tests/unit/pipeline/test_write_buffer.py)
- [tests/unit/steps/columns/test_group.py](tests/unit/steps/columns/test_group.py)
- [tests/unit/steps/columns/test_utils.py](tests/unit/steps/columns/test_utils.py)
- [tests/unit/steps/test_base.py](tests/unit/steps/test_base.py)
- [tests/unit/test_distiset.py](tests/unit/test_distiset.py)
- [tests/unit/test_imports.py](tests/unit/test_imports.py)

</details>



This document covers distilabel's integrations with external tools and services. These integrations extend distilabel's capabilities by connecting it to specialized platforms for data annotation, visualization, and other AI/ML workflows.

For information about LLM provider integrations (OpenAI, Anthropic, etc.), see [LLM Providers](#6.3). For data loading integrations with HuggingFace Hub and file systems, see [Data Loading Steps](#4.2).

## Argilla Integration

### Overview

The primary external integration in distilabel is with [Argilla](https://github.com/argilla-io/argilla/), a collaboration platform for AI engineers and domain experts to build high-quality datasets. The `ArgillaLabeller` task enables automated annotation of Argilla records using LLMs.

### ArgillaLabeller Task

The `ArgillaLabeller` class provides automated annotation capabilities for Argilla datasets by leveraging distilabel's LLM abstraction layer. It processes Argilla records and generates suggestions that can be added back to the Argilla platform.

#### Architecture

```mermaid
graph TB
    subgraph "Argilla Platform"
        ArgillaDataset["Dataset"]
        ArgillaRecords["Records"]
        ArgillaQuestions["Questions"]
        ArgillaFields["Fields"]
        ArgillaSuggestions["Suggestions"]
    end
    
    subgraph "distilabel Framework"
        ArgillaLabeller["ArgillaLabeller"]
        LLMLayer["LLM Layer"]
        StructuredOutput["Structured Output"]
        Template["Jinja2 Template"]
    end
    
    subgraph "LLM Providers"
        LLMProviders["OpenAI, HF, etc."]
    end
    
    ArgillaDataset --> ArgillaRecords
    ArgillaDataset --> ArgillaQuestions
    ArgillaDataset --> ArgillaFields
    
    ArgillaRecords --> ArgillaLabeller
    ArgillaQuestions --> ArgillaLabeller
    ArgillaFields --> ArgillaLabeller
    
    ArgillaLabeller --> Template
    ArgillaLabeller --> LLMLayer
    LLMLayer --> StructuredOutput
    LLMLayer --> LLMProviders
    
    ArgillaLabeller --> ArgillaSuggestions
    ArgillaSuggestions --> ArgillaDataset
```

**Sources:** [src/distilabel/steps/tasks/argilla_labeller.py:46-602]()

#### Question Types and Structured Output

The `ArgillaLabeller` supports multiple Argilla question types, each with corresponding Pydantic models for structured output validation:

| Question Type | Pydantic Model | Output Field |
|---------------|----------------|--------------|
| `label_selection` | `QuestionValueModel` with `label: str` | Single label selection |
| `multi_label_selection` | `QuestionValueModel` with `labels: List[str]` | Multiple label selection |
| `text` | `QuestionValueModel` with `text: str` | Free text response |
| `rating` | `QuestionValueModel` with `rating: int` | Numerical rating |

#### Integration Flow

```mermaid
sequenceDiagram
    participant U as "User Code"
    participant AL as "ArgillaLabeller"
    participant AT as "Argilla Template"
    participant LLM as "LLM Provider"
    participant AS as "Argilla Suggestion"
    
    U->>AL: "process(records, fields, questions)"
    AL->>AL: "_format_record(record, fields)"
    AL->>AL: "_format_question(question)"
    AL->>AT: "render template with examples"
    AL->>LLM: "generate with structured output"
    LLM->>AL: "structured JSON response"
    AL->>AL: "_get_value_from_question_value_model()"
    AL->>AS: "create Suggestion object"
    AS->>U: "return formatted suggestion"
```

**Sources:** [src/distilabel/steps/tasks/argilla_labeller.py:485-524](), [src/distilabel/steps/tasks/argilla_labeller.py:432-471]()

#### Core Components

**Input Processing**
The `format_input` method handles multiple input formats and converts them to standardized chat messages:

- Converts Argilla `Record` objects to dictionaries
- Serializes question and field configurations
- Formats example records for few-shot learning
- Renders the Jinja2 template with structured prompts

**Sources:** [src/distilabel/steps/tasks/argilla_labeller.py:354-426]()

**Output Formatting**
The `format_output` method creates valid Argilla `Suggestion` objects:

- Validates LLM output against question-specific Pydantic models
- Extracts values using `_get_value_from_question_value_model`
- Creates `Suggestion` objects with proper metadata (agent, type, question_name)

**Sources:** [src/distilabel/steps/tasks/argilla_labeller.py:432-471]()

**Template System**
Uses a Jinja2 template for consistent prompt formatting:

```jinja2
Please provide an answer to the question based on the input fields{% if examples %} and examples{% endif %}.
{% if guidelines %}
# Guidelines
{{ guidelines }}{% endif %}
{% if examples %}
# Examples
{{ examples }}{% endif %}
# Question
{{ question }}

# Fields
{{ fields }}
response:
```

**Sources:** [src/distilabel/steps/tasks/templates/argillalabeller.jinja2:1-13]()

#### Runtime Parameters

The `ArgillaLabeller` supports flexible configuration through runtime parameters:

- `example_records`: Few-shot examples for better LLM performance
- `fields`: Field configurations for input processing
- `question`: Question settings for output validation
- `guidelines`: Annotation guidelines for context

**Sources:** [src/distilabel/steps/tasks/argilla_labeller.py:218-245]()

## Visualization Integrations

### Matplotlib Integration

The `TextClustering` task includes optional matplotlib integration for generating cluster visualizations:

```mermaid
graph LR
    subgraph "TextClustering Task"
        TC["TextClustering"]
        SF["savefig parameter"]
        SaveArtifact["save_artifact()"]
    end
    
    subgraph "External Libraries"
        MPL["matplotlib.pyplot"]
        NPY["numpy"]
        PD["pandas"]
    end
    
    subgraph "Output"
        Figure["figure_clustering.png"]
        Metadata["Visualization Metadata"]
    end
    
    TC --> SF
    SF --> MPL
    TC --> NPY
    TC --> PD
    TC --> SaveArtifact
    SaveArtifact --> Figure
    SaveArtifact --> Metadata
```

**Sources:** [src/distilabel/steps/clustering/text_clustering.py:145-212](), [src/distilabel/steps/clustering/text_clustering.py:138-144]()

The integration includes:
- Automatic dependency checking for matplotlib
- Cluster center calculation and annotation placement
- Color mapping for different clusters
- Artifact saving with metadata for pipeline tracking

**Sources:** [src/distilabel/steps/clustering/text_clustering.py:214-257]()

## External Data Integration

### HuggingFace Hub Integration

While primarily covered in [Data Loading Steps](#4.2), external integrations also leverage HuggingFace Hub for:

- Example dataset loading (`argilla-warehouse/personahub-fineweb-edu-4-clustering-100k`)
- Model sharing and collaboration
- Dataset publishing through `Distiset.push_to_hub()`

**Sources:** [src/distilabel/steps/clustering/text_clustering.py:81-88]()

## Integration Architecture Patterns

### Plugin-Style Integration

External integrations in distilabel follow a plugin-style architecture:

```mermaid
graph TB
    subgraph "Core distilabel"
        BaseTask["Task Base Class"]
        Pipeline["Pipeline System"]
        LLMAbstraction["LLM Abstraction"]
    end
    
    subgraph "Integration Layer"
        ArgillaLabeller["ArgillaLabeller"]
        TextClustering["TextClustering"]
        CustomIntegrations["Future Integrations"]
    end
    
    subgraph "External Services"
        Argilla["Argilla Platform"]
        Matplotlib["Matplotlib"]
        HFHub["HuggingFace Hub"]
        ExternalAPIs["Other APIs"]
    end
    
    BaseTask --> ArgillaLabeller
    BaseTask --> TextClustering
    BaseTask --> CustomIntegrations
    
    Pipeline --> ArgillaLabeller
    Pipeline --> TextClustering
    
    LLMAbstraction --> ArgillaLabeller
    
    ArgillaLabeller --> Argilla
    TextClustering --> Matplotlib
    TextClustering --> HFHub
    CustomIntegrations --> ExternalAPIs
```

**Sources:** [src/distilabel/steps/tasks/argilla_labeller.py:46](), [src/distilabel/steps/clustering/text_clustering.py:34]()

### Integration Characteristics

Key patterns observed in external integrations:

1. **Inheritance from Core Classes**: All integrations extend `Task`, `GlobalTask`, or other base classes
2. **Runtime Parameter Support**: Flexible configuration through `RuntimeParameter` fields
3. **Structured Output**: Leverage distilabel's structured output capabilities
4. **Artifact Management**: Integration outputs are managed as pipeline artifacts
5. **Optional Dependencies**: Graceful handling of missing external libraries

**Sources:** [src/distilabel/steps/tasks/argilla_labeller.py:24](), [src/distilabel/steps/clustering/text_clustering.py:138-144]()

---

# Page: Development and Documentation

# Development and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/docs-pr-close.yml](.github/workflows/docs-pr-close.yml)
- [.github/workflows/docs-pr.yml](.github/workflows/docs-pr.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/scripts/gen_ref_pages.py](docs/scripts/gen_ref_pages.py)
- [docs/sections/community/index.md](docs/sections/community/index.md)
- [docs/sections/how_to_guides/advanced/scaling_with_ray.md](docs/sections/how_to_guides/advanced/scaling_with_ray.md)
- [docs/sections/how_to_guides/basic/llm/index.md](docs/sections/how_to_guides/basic/llm/index.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)
- [scripts/install_dependencies.sh](scripts/install_dependencies.sh)
- [scripts/install_docs_dependencies.sh](scripts/install_docs_dependencies.sh)
- [src/distilabel/utils/__init__.py](src/distilabel/utils/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_ray_pipeline.py](tests/integration/test_ray_pipeline.py)
- [tests/unit/pipeline/test_ray.py](tests/unit/pipeline/test_ray.py)

</details>



This document covers the development workflow for the distilabel project, including testing infrastructure, continuous integration and deployment pipelines, documentation generation system, and contribution guidelines. For information about using distilabel pipelines in production, see [Pipelines](#3). For details on creating custom components, see [Steps](#4) and [Tasks](#5).

## Development Environment Setup

The distilabel project uses a Python-based development environment with dependencies managed through `pip` and `uv` for faster installation. The project supports Python 3.9 through 3.12 as specified in [pyproject.toml:16-19]().

### Installation Process

The development environment installation is automated through [scripts/install_dependencies.sh:1-18](). This script:

1. Installs the `uv` package manager for faster dependency resolution
2. Installs distilabel in editable mode with all optional dependencies except Ray (on Python 3.12)
3. Installs vLLM CPU version via [scripts/install_cpu_vllm.sh]()
4. Installs development and testing dependencies

Core dependencies are defined in [pyproject.toml:23-42]() and include:
- **datasets** (≥2.16.0) - Hugging Face datasets library
- **httpx** - HTTP client for API integrations
- **Jinja2** - Template engine for prompt formatting
- **multiprocess** - Parallel processing capabilities
- **pydantic** (≥2.0) - Data validation
- **networkx** - DAG management
- **orjson** - Fast JSON serialization

Optional dependencies are organized by feature in [pyproject.toml:76-108]():
- **LLM providers**: `anthropic`, `cohere`, `groq`, `openai`, `mistralai`, `vertexai`, `ollama`
- **Local inference**: `hf-transformers`, `vllm`, `llama-cpp`, `mlx`
- **Structured generation**: `outlines`, `instructor`
- **Scaling**: `ray`
- **Data processing**: `sentence-transformers`, `faiss-cpu/gpu`, `text-clustering`, `minhash`

**Development Dependencies** [pyproject.toml:52]():
- **ruff** (0.8.1) - Fast Python linter and formatter
- **pre-commit** (≥3.5.0) - Git pre-commit hooks

**Sources**: [pyproject.toml:1-129](), [scripts/install_dependencies.sh:1-18]()

## Testing Infrastructure

The distilabel testing infrastructure is organized into unit tests and integration tests, with specialized fixtures for handling different Python versions and external dependencies like Ray.

### Test Organization

```mermaid
graph TD
    Tests["tests/"] --> UnitTests["tests/unit/"]
    Tests --> IntegrationTests["tests/integration/"]
    Tests --> Conftest["tests/conftest.py"]
    
    UnitTests --> UnitPipeline["tests/unit/pipeline/"]
    UnitTests --> UnitSteps["tests/unit/steps/"]
    UnitTests --> UnitLLMs["tests/unit/models/"]
    
    IntegrationTests --> IntRay["tests/integration/test_ray_pipeline.py"]
    
    Conftest --> VersionSkip["skip_python_versions marker"]
    
    UnitPipeline --> TestRay["test_ray.py"]
    TestRay --> Fixtures["ray_test_cluster fixture"]
    
    PyTest["pytest"] --> Configuration["pytest.ini_options"]
    Configuration --> TestPaths["testpaths = tests"]
```

**Test Types**:

1. **Unit Tests** [Makefile:15-17](): Execute with `make unit-tests`, running `pytest tests/unit`
2. **Integration Tests** [Makefile:19-21](): Execute with `make integration-tests`, running `pytest tests/integration`

**Test Dependencies** [pyproject.toml:68-74]():
- `pytest` (≥7.4.0) - Testing framework
- `pytest-asyncio` - Async test support
- `nest-asyncio` - Nested async loop support
- `pytest-timeout` - Test timeout management
- `pytest-codspeed` - Performance benchmarking

### Python Version Handling

The test suite includes a custom pytest marker for skipping tests on specific Python versions, defined in [tests/conftest.py:25-40]():

```python
def pytest_configure(config: "Config") -> None:
    config.addinivalue_line(
        "markers",
        "skip_python_versions(versions): mark test to be skipped on specified Python versions",
    )
```

This marker is used extensively in Ray-related tests, as Ray support is limited on Python 3.12. Example usage in [tests/unit/pipeline/test_ray.py:49-50]():

```python
@pytest.mark.skip_python_versions(["3.12"])
@pytest.mark.usefixtures("ray_test_cluster")
class TestRayPipeline:
    ...
```

### Ray Test Infrastructure

For testing distributed Ray pipelines, a specialized fixture creates a local Ray cluster in [tests/unit/pipeline/test_ray.py:28-46]():

```python
@pytest.fixture
def ray_test_cluster() -> Generator[None, None, None]:
    import ray
    from ray.cluster_utils import Cluster
    
    cluster = Cluster(
        initialize_head=True,
        head_node_args={"num_cpus": 8},
    )
    for _ in range(3):
        cluster.add_node(num_gpus=8)
    
    ray.init(address=cluster.address)
    yield
    ray.shutdown()
```

This fixture creates a 4-node Ray cluster (1 head + 3 workers) with 8 GPUs per node for testing distributed execution and GPU placement strategies.

**Sources**: [tests/conftest.py:1-41](), [tests/unit/pipeline/test_ray.py:1-164](), [tests/integration/test_ray_pipeline.py:1-182](), [Makefile:1-22](), [pyproject.toml:68-74](), [pyproject.toml:127-128]()

## Linting and Formatting

The project uses **ruff** for both linting and formatting, providing fast Python code quality checks.

### Ruff Configuration

Configuration is defined in [pyproject.toml:118-125]():

- **Line length**: 88 characters
- **Excluded directories**: `docs/`
- **Selected rule sets**: E (pycodestyle errors), W (pycodestyle warnings), F (Pyflakes), I (isort), C (complexity), B (flake8-bugbear)
- **Ignored rules**: E501 (line too long), B905 (strict zip), B008 (function calls in argument defaults)
- **Extended selection**: RUF022 (unsorted `__all__`)

### Makefile Commands

Development tasks are automated through [Makefile:1-22]():

```makefile
sources = src/distilabel tests

.PHONY: format
format:
    ruff --version
    ruff check --fix $(sources)
    ruff format $(sources)

.PHONY: lint
lint:
    ruff --version
    ruff check $(sources)
    ruff format --check $(sources)
```

- `make format`: Auto-fixes linting issues and formats code
- `make lint`: Checks for linting and formatting issues without modifying files

### Pre-commit Integration

Pre-commit hooks are configured through the `pre-commit` dependency [pyproject.toml:52](), ensuring code quality checks run before commits.

**Sources**: [pyproject.toml:118-125](), [Makefile:1-22](), [pyproject.toml:52]()

## CI/CD Pipelines

The distilabel project uses GitHub Actions for continuous integration and deployment, with separate workflows for testing, benchmarking, and documentation.

### CI/CD Architecture

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["Push to main/develop"]
        PullRequest["Pull Request opened/sync"]
        TagPush["Tag push"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Test Workflow (.github/workflows/test.yml)"
        TestJob["test job"]
        MatrixPython["Python 3.9-3.12 matrix"]
        SetupPython["Setup Python"]
        CacheDeps["Cache dependencies"]
        InstallDeps["install_dependencies.sh"]
        Lint["make lint"]
        UnitTests["make unit-tests"]
        IntegrationTests["make integration-tests"]
        
        TestJob --> MatrixPython
        MatrixPython --> SetupPython
        SetupPython --> CacheDeps
        CacheDeps --> InstallDeps
        InstallDeps --> Lint
        Lint --> UnitTests
        UnitTests --> IntegrationTests
    end
    
    subgraph "Benchmark Workflow (.github/workflows/codspeed.yml)"
        BenchJob["benchmarks job"]
        SetupPython2["Setup Python 3.12"]
        InstallDeps2["install_dependencies.sh"]
        CodSpeed["CodSpeed Action"]
        
        BenchJob --> SetupPython2
        SetupPython2 --> InstallDeps2
        InstallDeps2 --> CodSpeed
    end
    
    subgraph "Documentation Workflows"
        DocsMain[".github/workflows/docs.yml"]
        DocsPR[".github/workflows/docs-pr.yml"]
        DocsCleanup[".github/workflows/docs-pr-close.yml"]
        
        DocsMain --> MikeDeploy["mike deploy"]
        DocsPR --> MikePR["mike deploy pr-N"]
        DocsCleanup --> MikeDelete["mike delete pr-N"]
    end
    
    PushMain --> TestJob
    PushMain --> DocsMain
    PullRequest --> TestJob
    PullRequest --> BenchJob
    PullRequest --> DocsPR
    TagPush --> DocsMain
    Manual -.tmate session.-> TestJob
    
    PullRequest -.close.-> DocsCleanup
```

### Test Workflow

The main testing workflow [.github/workflows/test.yml:1-67]() runs on:
- Pushes to `main` or `develop` branches
- Pull request events (opened, synchronized)
- Manual dispatch with optional tmate debugging session

**Test Matrix** [.github/workflows/test.yml:26-29]():
Tests run across Python versions 3.9, 3.10, 3.11, and 3.12 in parallel with `fail-fast: false` to ensure all versions are tested even if one fails.

**Caching Strategy** [.github/workflows/test.yml:43-47]():
Dependencies are cached using a composite key:
```
${{ runner.os }}-python-${{ env.pythonLocation }}-${{ hashFiles('pyproject.toml') }}-test-v00
```
This ensures cache invalidation when dependencies change while maintaining fast CI runs.

**Test Steps**:
1. Checkout repository
2. Setup Python with specified version
3. Restore or create dependency cache
4. Install dependencies via [scripts/install_dependencies.sh]()
5. Run `make lint` to check code quality
6. Run `make unit-tests` for unit tests
7. Run `make integration-tests` for integration tests

### Benchmarking Workflow

The [.github/workflows/codspeed.yml:1-44]() workflow uses CodSpeed for performance tracking:
- Runs on pushes to `main`/`develop` and pull requests
- Uses Python 3.12
- Executes `pytest tests/ --codspeed` to capture performance metrics
- Tracks performance regressions across commits

### Concurrency Control

All CI workflows use concurrency groups to prevent redundant runs [.github/workflows/test.yml:19-21]():
```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
```

This cancels in-progress runs when new commits are pushed to the same PR or branch, saving CI resources.

**Sources**: [.github/workflows/test.yml:1-67](), [.github/workflows/codspeed.yml:1-44]()

## Documentation System

The distilabel documentation is built with MkDocs Material, using automated API reference generation and versioning with Mike.

### Documentation Architecture

```mermaid
graph TB
    subgraph "Documentation Source"
        DocsDir["docs/"]
        MkdocsYml["mkdocs.yml"]
        Sections["docs/sections/"]
        Scripts["docs/scripts/"]
        
        Scripts --> GenRefPages["gen_ref_pages.py"]
        Scripts --> GenPopular["gen_popular_issues.py"]
    end
    
    subgraph "Configuration (mkdocs.yml)"
        SiteInfo["Site metadata"]
        Theme["Material theme"]
        Plugins["MkDocs plugins"]
        Extensions["Markdown extensions"]
        
        Plugins --> Search["search"]
        Plugins --> Autorefs["autorefs"]
        Plugins --> GenFiles["gen-files"]
        Plugins --> SectionIndex["section-index"]
        Plugins --> Mkdocstrings["mkdocstrings[python]"]
        Plugins --> Social["social"]
        Plugins --> Mknotebooks["mknotebooks"]
        Plugins --> MaterialPlausible["material-plausible"]
        Plugins --> Glightbox["glightbox"]
        Plugins --> ComponentsGallery["distilabel/components-gallery"]
    end
    
    subgraph "API Reference Generation"
        SrcCode["src/distilabel/"]
        GenRefPages --> ScanPython["Scan Python files"]
        ScanPython --> CreateMarkdown["Generate .md files"]
        CreateMarkdown --> ApiReference["reference/"]
        Mkdocstrings --> ParseDocstrings["Parse Google-style docstrings"]
    end
    
    subgraph "Build Process"
        MkdocsBuild["mkdocs build"]
        MikeVersioning["mike deploy"]
        
        MkdocsBuild --> SiteDir["site/"]
        MikeVersioning --> GhPages["gh-pages branch"]
    end
    
    DocsDir --> MkdocsBuild
    MkdocsYml --> MkdocsBuild
    ApiReference --> MkdocsBuild
    
    MkdocsBuild --> MikeVersioning
```

### MkDocs Configuration

The [mkdocs.yml:1-270]() file configures the entire documentation system:

**Theme Configuration** [mkdocs.yml:49-92]():
- **Material theme** with custom logo and favicon
- **Dark/light mode** support with auto-detection
- **Navigation features**: instant loading, sections, tabs, footer, top button, tracking, breadcrumb path
- **Content features**: code copying, annotations, tabbed content, edit actions
- **Search features**: suggestions, highlighting, sharing

**Markdown Extensions** [mkdocs.yml:100-129]():
- `pymdownx.superfences` with mermaid diagram support [mkdocs.yml:113-117]()
- `pymdownx.snippets` for including external code [mkdocs.yml:118-120]()
- `pymdownx.arithmatex` for LaTeX math rendering
- `pymdownx.tabbed` for tabbed content blocks
- `admonition` and `pymdownx.details` for callout boxes
- `footnotes` and `toc` for navigation

**Plugin Configuration** [mkdocs.yml:131-169]():
- **mkdocstrings** [mkdocs.yml:138-163](): Generates API documentation from Python docstrings with Google-style formatting
- **gen-files** [mkdocs.yml:134-136](): Executes scripts for automated content generation
- **section-index**: Creates index pages for sections
- **autorefs**: Enables cross-referencing between pages
- **social**: Generates social media cards
- **mknotebooks**: Renders Jupyter notebooks
- **components-gallery**: Custom plugin for component documentation [mkdocs.yml:168-169]()

### Automated API Reference Generation

The [docs/scripts/gen_ref_pages.py:1-52]() script automatically generates API reference documentation:

1. **Scans** the `src/distilabel` directory for Python files [docs/scripts/gen_ref_pages.py:23-28]()
2. **Excludes** utility files [docs/scripts/gen_ref_pages.py:24]()
3. **Generates** markdown files with mkdocstrings directives [docs/scripts/gen_ref_pages.py:44-46]()
4. **Creates** navigation structure [docs/scripts/gen_ref_pages.py:50-51]()

Example generated reference file:
```markdown
::: distilabel.pipeline.local.Pipeline
```

The mkdocstrings plugin then parses the Python source, extracts docstrings, and renders them as formatted documentation.

### Documentation Versioning

Documentation is versioned using **mike** [pyproject.toml:61](), which manages multiple versions on the `gh-pages` branch:

- **Development version** (`dev`): Built from `develop` branch [.github/workflows/docs.yml:53-56]()
- **Release versions**: Built from git tags with `latest` alias [.github/workflows/docs.yml:58-61]()

The version selector is configured in [mkdocs.yml:12-14]():
```yaml
extra:
  version:
    provider: mike
```

### PR Documentation Preview

The [.github/workflows/docs-pr.yml:1-84]() workflow builds preview documentation for pull requests:

1. Builds documentation from PR branch [.github/workflows/docs-pr.yml:48-51]()
2. Deploys to `pr-{number}` version with `hidden=true` property
3. Comments on PR with preview link [.github/workflows/docs-pr.yml:55-83]()
4. Avoids duplicate comments by checking existing comments [.github/workflows/docs-pr.yml:63-73]()

When a PR is closed, [.github/workflows/docs-pr-close.yml:1-42]() removes the preview version to keep the gh-pages branch clean.

### Documentation Dependencies

Installation is handled by [scripts/install_docs_dependencies.sh:1-10](), which installs the `docs` extra from [pyproject.toml:53-67]():

- **mkdocs-material** (≥9.5.17) - Material theme
- **mkdocstrings[python]** (≥0.24.0) - API reference generation
- **mkdocs-literate-nav** (≥0.6.1) - Navigation from markdown
- **mkdocs-section-index** (≥0.3.8) - Section index pages
- **mkdocs-gen-files** (≥0.5.0) - Automated file generation
- **mkdocs-glightbox** (≥0.4.0) - Image lightbox
- **material-plausible-plugin** (≥0.2.0) - Analytics
- **mike** (≥2.0.0) - Version management
- **Pillow** (≥9.5.0) and **CairoSVG** (≥2.7.1) - Social card generation
- **mknotebooks** (≥0.8.0) - Jupyter notebook rendering
- **pandas** (≥2.0) and **tabulate** (≥0.9.0) - Table rendering

### Analytics and Feedback

Documentation includes Plausible analytics [mkdocs.yml:24-40]() with user feedback widgets on each page, allowing users to rate pages as helpful or not, with the latter prompting them to open a GitHub issue.

**Sources**: [mkdocs.yml:1-270](), [docs/scripts/gen_ref_pages.py:1-52](), [.github/workflows/docs.yml:1-62](), [.github/workflows/docs-pr.yml:1-84](), [.github/workflows/docs-pr-close.yml:1-42](), [scripts/install_docs_dependencies.sh:1-10](), [pyproject.toml:53-67]()

## Documentation Deployment Workflow

The documentation deployment follows a strict workflow to maintain consistency and enable preview functionality.

### Deployment Flow

```mermaid
graph TB
    subgraph "Source Branches"
        Develop["develop branch"]
        PRBranch["PR branch"]
        TagRef["git tag"]
    end
    
    subgraph "GitHub Actions"
        DocsWorkflow[".github/workflows/docs.yml"]
        PRWorkflow[".github/workflows/docs-pr.yml"]
        CleanupWorkflow[".github/workflows/docs-pr-close.yml"]
    end
    
    subgraph "Build Steps"
        Checkout["Checkout gh-pages"]
        CheckoutSource["Checkout source"]
        SetupPython["Setup Python 3.11"]
        InstallDeps["install_docs_dependencies.sh"]
        StrictBuild["mkdocs build --strict"]
        SetGitCreds["Configure git"]
    end
    
    subgraph "Deployment"
        MikeDeployDev["mike deploy dev --push"]
        MikeDeployTag["mike deploy TAG latest --update-aliases --push"]
        MikeDeployPR["mike deploy pr-N --prop-set hidden=true --push"]
        MikeDelete["mike delete pr-N --push"]
        CommentPR["Comment with preview link"]
    end
    
    subgraph "gh-pages Branch"
        DevDocs["dev/"]
        LatestDocs["latest/"]
        VersionDocs["v1.x.x/"]
        PRDocs["pr-123/ (hidden)"]
        VersionsJson["versions.json"]
    end
    
    Develop --> DocsWorkflow
    PRBranch --> PRWorkflow
    TagRef --> DocsWorkflow
    
    DocsWorkflow --> Checkout
    PRWorkflow --> Checkout
    CleanupWorkflow --> CheckoutSource
    
    Checkout --> CheckoutSource
    CheckoutSource --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> StrictBuild
    StrictBuild --> SetGitCreds
    
    SetGitCreds --> MikeDeployDev
    SetGitCreds --> MikeDeployTag
    SetGitCreds --> MikeDeployPR
    SetGitCreds --> MikeDelete
    
    MikeDeployDev --> DevDocs
    MikeDeployTag --> LatestDocs
    MikeDeployTag --> VersionDocs
    MikeDeployPR --> PRDocs
    MikeDeployPR --> CommentPR
    
    MikeDelete -.removes.-> PRDocs
    
    MikeDeployDev --> VersionsJson
    MikeDeployTag --> VersionsJson
    MikeDeployPR --> VersionsJson
```

### Concurrency Management

All documentation workflows use a shared concurrency group [.github/workflows/docs.yml:11-13]():
```yaml
concurrency:
  group: distilabel-docs
  cancel-in-progress: false
```

This ensures that documentation deployments run sequentially to prevent race conditions when updating the `gh-pages` branch.

### Main Documentation Workflow

The [.github/workflows/docs.yml:1-62]() workflow handles production documentation:

**Triggers**:
- Pushes to `develop` branch → deploys to `dev` version
- Pushes to tags → deploys to tagged version with `latest` alias

**Key Steps**:
1. **Checkout gh-pages first** [.github/workflows/docs.yml:23-26]() - Required for mike to work correctly
2. **Checkout source** [.github/workflows/docs.yml:28]() - Overlay source code on top
3. **Cache dependencies** [.github/workflows/docs.yml:35-39]() with key including pyproject.toml hash
4. **Strict build** [.github/workflows/docs.yml:45-46]() - Fails on warnings to ensure documentation quality
5. **Configure git credentials** [.github/workflows/docs.yml:48-51]() - Uses github.actor for commits
6. **Deploy with mike** [.github/workflows/docs.yml:53-61]() - Different commands for dev vs tagged releases

**Environment Variables**:
- `GITHUB_TOKEN` [.github/workflows/docs.yml:56]() - Authenticates pushes to gh-pages

### PR Preview Workflow

The [.github/workflows/docs-pr.yml:1-84]() workflow creates temporary documentation previews:

**Triggers**: Pull request opened or synchronized

**Unique Features**:
1. **Hidden versions** [.github/workflows/docs-pr.yml:51](): `--prop-set hidden=true` prevents PR previews from appearing in version selector
2. **Smart commenting** [.github/workflows/docs-pr.yml:55-83](): Uses GitHub API to check for existing comments before posting, preventing spam
3. **Preview URL pattern**: `https://distilabel.argilla.io/pr-{number}/`

**Comment Logic** [.github/workflows/docs-pr.yml:63-73]():
```javascript
const botComment = comments.data.find(comment => 
  comment.user.type === 'Bot' && 
  comment.body.includes('Documentation for this PR has been built')
);
```

### PR Cleanup Workflow

The [.github/workflows/docs-pr-close.yml:1-42]() workflow removes PR documentation when PRs close:

**Trigger**: Pull request closed event

**Steps**:
1. Checkout merged branch [.github/workflows/docs-pr-close.yml:19-23]()
2. Install dependencies [.github/workflows/docs-pr-close.yml:30-31]()
3. Delete PR version [.github/workflows/docs-pr-close.yml:38-41]() using `mike delete pr-$PR_NUMBER --push`

This keeps the gh-pages branch clean and prevents accumulation of stale preview documentation.

**Sources**: [.github/workflows/docs.yml:1-62](), [.github/workflows/docs-pr.yml:1-84](), [.github/workflows/docs-pr-close.yml:1-42]()

## Contribution Workflow

The distilabel project welcomes contributions from the community with clear guidelines and support channels.

### Community Resources

The [docs/sections/community/index.md:1-60]() page outlines community engagement channels:

- **Discord**: Direct support in #argilla-general and #argilla-help channels
- **Community Meetups**: Bi-weekly events for presentations and discussions
- **Changelog**: Release notes at https://github.com/argilla-io/distilabel/releases
- **Roadmap**: Project planning at https://github.com/orgs/argilla-io/projects/15

### Contribution Entry Points

The [README.md:156-158]() directs contributors to:
- **Good first issues**: https://github.com/argilla-io/distilabel/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22
- **New issue creation**: https://github.com/argilla-io/distilabel/issues/new/choose

### Project Metadata

Project information is defined in [pyproject.toml:5-22]():
- **Name**: distilabel
- **Description**: AI Feedback (AIF) framework for building datasets with and for LLMs
- **License**: Apache-2.0
- **Python requirement**: ≥3.9
- **Keywords**: llm, annotation, alignment, synthetic, data, rlaif
- **Authors**: Argilla team

### Project URLs

[pyproject.toml:110-113]() defines key project resources:
- **Documentation**: https://distilabel.argilla.io/
- **Issues**: https://github.com/argilla/distilabel/issues
- **Source**: https://github.com/argilla/distilabel

### Badges for Community Projects

Both [README.md:144-154]() and [docs/sections/community/index.md:46-56]() provide distilabel badges for community datasets and models:

**Light mode badge**:
```markdown
[<img src="https://raw.githubusercontent.com/argilla-io/distilabel/main/docs/assets/distilabel-badge-light.png" alt="Built with Distilabel" width="200" height="32"/>](https://github.com/argilla-io/distilabel)
```

**Dark mode badge**:
```markdown
[<img src="https://raw.githubusercontent.com/argilla-io/distilabel/main/docs/assets/distilabel-badge-dark.png" alt="Built with Distilabel" width="200" height="32"/>](https://github.com/argilla-io/distilabel)
```

These badges help identify community-created datasets on the Hugging Face Hub.

### Build System

The project uses Hatchling as the build backend [pyproject.toml:1-3]():
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Version is sourced from [pyproject.toml:115-116]():
```toml
[tool.hatch.version]
path = "src/distilabel/__init__.py"
```

### CLI Entry Point

The distilabel CLI is registered as a script entry point [pyproject.toml:45-46]():
```toml
[project.scripts]
distilabel = "distilabel.cli.app:app"
```

### MkDocs Plugin Entry Point

Custom MkDocs plugins are registered [pyproject.toml:48-49]():
```toml
[project.entry-points."mkdocs.plugins"]
"distilabel/components-gallery" = "distilabel.utils.mkdocs.components_gallery:ComponentsGalleryPlugin"
```

**Sources**: [README.md:156-158](), [docs/sections/community/index.md:1-60](), [pyproject.toml:5-22](), [pyproject.toml:45-49](), [pyproject.toml:110-116]()

## Development Workflow Diagram

The complete development workflow integrates all components:

```mermaid
graph TB
    subgraph "Developer Actions"
        Clone["git clone"]
        CreateBranch["git checkout -b feature"]
        Code["Write code"]
        LocalTest["make lint<br/>make unit-tests"]
        Commit["git commit"]
        Push["git push"]
        OpenPR["Create Pull Request"]
    end
    
    subgraph "Local Development"
        InstallScript["scripts/install_dependencies.sh"]
        PreCommit["pre-commit hooks"]
        RuffFormat["ruff format"]
        RuffLint["ruff check"]
        PyTest["pytest tests/unit<br/>pytest tests/integration"]
    end
    
    subgraph "CI/CD (GitHub Actions)"
        TestMatrix["Test on Python 3.9-3.12"]
        BenchmarkRun["CodSpeed benchmarks"]
        DocsBuild["mkdocs build --strict"]
        DocsPreview["mike deploy pr-N"]
        CommentLink["Comment preview link"]
    end
    
    subgraph "Review Process"
        CodeReview["Code review"]
        DocReview["Documentation review"]
        TestReview["Test results review"]
        Approval["Approve PR"]
    end
    
    subgraph "Merge and Deploy"
        MergePR["Merge to develop"]
        CleanupDocs["Delete pr-N docs"]
        DevDocs["Deploy dev docs"]
        CreateTag["Create release tag"]
        ReleaseWorkflow["Deploy versioned docs"]
        PyPIPublish["Publish to PyPI"]
    end
    
    Clone --> InstallScript
    InstallScript --> CreateBranch
    CreateBranch --> Code
    Code --> LocalTest
    
    LocalTest --> RuffFormat
    LocalTest --> RuffLint
    LocalTest --> PyTest
    
    PyTest --> Commit
    Commit --> PreCommit
    PreCommit --> Push
    Push --> OpenPR
    
    OpenPR --> TestMatrix
    OpenPR --> BenchmarkRun
    OpenPR --> DocsBuild
    DocsBuild --> DocsPreview
    DocsPreview --> CommentLink
    
    TestMatrix --> TestReview
    DocsBuild --> DocReview
    CommentLink --> CodeReview
    
    TestReview --> Approval
    DocReview --> Approval
    CodeReview --> Approval
    
    Approval --> MergePR
    MergePR --> CleanupDocs
    MergePR --> DevDocs
    
    DevDocs --> CreateTag
    CreateTag --> ReleaseWorkflow
    ReleaseWorkflow --> PyPIPublish
```

**Development Steps**:

1. **Setup**: Clone repository and run [scripts/install_dependencies.sh]() to install all dependencies
2. **Branch**: Create feature branch from `develop`
3. **Development**: Write code with local testing via `make lint` and `make unit-tests`
4. **Pre-commit**: Hooks run automatically on commit [pyproject.toml:52]()
5. **Pull Request**: Opens automatically triggers CI/CD:
   - Tests across Python versions [.github/workflows/test.yml]()
   - Performance benchmarks [.github/workflows/codspeed.yml]()
   - Documentation preview [.github/workflows/docs-pr.yml]()
6. **Review**: Team reviews code, tests, and documentation
7. **Merge**: Approved PRs merge to `develop`
8. **Deployment**: 
   - Development docs update automatically [.github/workflows/docs.yml:53-56]()
   - Tags trigger versioned release [.github/workflows/docs.yml:58-61]()
9. **Cleanup**: PR documentation removed [.github/workflows/docs-pr-close.yml]()

**Sources**: [scripts/install_dependencies.sh:1-18](), [Makefile:1-22](), [.github/workflows/test.yml:1-67](), [.github/workflows/docs-pr.yml:1-84](), [.github/workflows/docs.yml:1-62](), [.github/workflows/docs-pr-close.yml:1-42]()