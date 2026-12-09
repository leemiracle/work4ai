<!-- source: DeepWiki mcp.deepwiki.com · repo argilla-io/distilabel · page 1 Overview · fetched 2026-11-28 -->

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

