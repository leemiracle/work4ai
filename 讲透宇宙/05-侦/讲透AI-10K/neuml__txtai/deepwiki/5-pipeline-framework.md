<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 5 Pipeline Framework · fetched 2026-11-19 -->

# Pipeline Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pipeline/data/tokenizer.md](docs/pipeline/data/tokenizer.md)
- [docs/pipeline/index.md](docs/pipeline/index.md)
- [mkdocs.yml](mkdocs.yml)
- [src/python/txtai/models/models.py](src/python/txtai/models/models.py)
- [src/python/txtai/pipeline/data/tokenizer.py](src/python/txtai/pipeline/data/tokenizer.py)
- [src/python/txtai/pipeline/factory.py](src/python/txtai/pipeline/factory.py)
- [src/python/txtai/pipeline/hfmodel.py](src/python/txtai/pipeline/hfmodel.py)
- [src/python/txtai/pipeline/hfpipeline.py](src/python/txtai/pipeline/hfpipeline.py)
- [src/python/txtai/pipeline/tensors.py](src/python/txtai/pipeline/tensors.py)
- [src/python/txtai/workflow/task/factory.py](src/python/txtai/workflow/task/factory.py)

</details>



## Purpose and Scope

The Pipeline Framework provides a modular, extensible system for executing specialized AI tasks in txtai. Pipelines wrap machine learning models, data processors, and transformation logic behind a simple, uniform interface. Each pipeline implements a `__call__` method [src/python/txtai/pipeline/factory.py:73](), enabling them to be composed into complex processing chains through [Workflow System](#6) or invoked directly via the Python API or [Application and API](#8).

This document covers the architecture, instantiation, and integration of the pipeline framework. For specific pipeline implementations, see:
- Text pipelines (LLM, RAG, Translation, etc.): [Text Pipelines](#5.2)
- Audio pipelines (Transcription, TextToSpeech, etc.): [Audio Pipelines](#5.3)
- Data and Image pipelines: [Data and Image Pipelines](#5.4)
- Training pipelines: [Training Pipelines](#5.5)

For details on the base architecture, see [Pipeline Architecture](#5.1).

---

## Core Architecture

### Base Pipeline Class and Factory Pattern

All pipelines inherit from the `Pipeline` base class [src/python/txtai/pipeline/factory.py:11]() and are instantiated through the `PipelineFactory` [src/python/txtai/pipeline/factory.py:14](). This design enables dynamic pipeline creation from configuration files and consistent integration across the txtai ecosystem.

```mermaid
graph TB
    subgraph "PipelineBaseClasses"
        ["Pipeline"]
        ["Tensors"]
        ["HFPipeline"]
        ["HFModel"]
    end
    
    subgraph "FactoryAndRegistration"
        ["PipelineFactory"]
        ["Resolver"]
    end
    
    subgraph "ConcreteImplementations"
        ["LLM"]
        ["RAG"]
        ["Transcription"]
        ["Translation"]
        ["Textractor"]
        ["Summary"]
        ["Labels"]
        ["Caption"]
        ["Trainer"]
    end
    
    ["Pipeline"] --> ["Tensors"]
    ["Tensors"] --> ["HFPipeline"]
    ["Tensors"] --> ["HFModel"]
    
    ["HFPipeline"] --> ["LLM"]
    ["HFPipeline"] --> ["Translation"]
    ["HFPipeline"] --> ["Transcription"]
    
    ["HFModel"] --> ["Caption"]
    
    ["Pipeline"] --> ["RAG"]
    ["Pipeline"] --> ["Textractor"]
    ["Pipeline"] --> ["Summary"]
    ["Pipeline"] --> ["Labels"]
    ["Pipeline"] --> ["Trainer"]
    
    ["PipelineFactory"] -- "uses" --> ["Resolver"]
    ["PipelineFactory"] -- "creates" --> ["LLM"]
    ["PipelineFactory"] -- "creates" --> ["RAG"]
    ["PipelineFactory"] -- "creates" --> ["Transcription"]
    ["PipelineFactory"] -- "creates" --> ["Translation"]
    ["PipelineFactory"] -- "creates" --> ["Textractor"]
    ["PipelineFactory"] -- "creates" --> ["Summary"]
    ["PipelineFactory"] -- "creates" --> ["Labels"]
    ["PipelineFactory"] -- "creates" --> ["Caption"]
    ["PipelineFactory"] -- "creates" --> ["Trainer"]
```

**Pipeline Base Class Interface**

The `Pipeline` class defines the core interface that all pipelines must implement. The `PipelineFactory.list()` method specifically looks for classes with a `__call__` method [src/python/txtai/pipeline/factory.py:72-73]().

| Method | Purpose |
|--------|---------|
| `__call__` | Primary execution method - accepts input data and returns results [src/python/txtai/pipeline/data/tokenizer.py:97]() |
| `__init__` | Constructor for setting up pipeline parameters and loading models [src/python/txtai/pipeline/hfpipeline.py:21]() |

Sources: [src/python/txtai/pipeline/factory.py:14-78](), [src/python/txtai/pipeline/tensors.py:10-13]()

**PipelineFactory Registration**

Pipelines are registered by name (typically the lowercase class name) and instantiated dynamically via the `create` method [src/python/txtai/pipeline/factory.py:39-55]().

```mermaid
sequenceDiagram
    participant Config as "YAML Configuration"
    participant App as "Application"
    participant Factory as "PipelineFactory"
    participant Resolver as "Resolver"
    participant Instance as "Pipeline Instance"
    
    Config->>App: llm: {path: "model-name"}
    App->>Factory: create("llm", config)
    Factory->>Factory: get("llm")
    Factory->>Resolver: __call__("llm")
    Resolver-->>Factory: LLM Class
    Factory->>Instance: LLM(**config)
    Instance-->>App: Pipeline instance
```

Sources: [src/python/txtai/pipeline/factory.py:19-55](), [docs/pipeline/index.md:8-9]()

---

## Pipeline Categories and Dependencies

txtai organizes pipelines into functional categories. The framework uses a modular dependency system where only required packages are installed.

### Dependency Groups

| Category | Key Pipelines | Purpose |
|----------|---------------|---------|
| Audio | `Transcription`, `TextToSpeech`, `AudioMixer` | Audio processing, speech recognition, TTS |
| Data | `Textractor`, `Segmentation`, `Tabular`, `Tokenizer` | Document parsing, text extraction, segmentation |
| Image | `Caption`, `Objects`, `ImageHash` | Image captioning, object detection, hashing |
| LLM | `LLM`, `RAG` | Large language model inference and retrieval-augmentation |
| Text | `Labels`, `Summary`, `Translation`, `Similarity` | NLP tasks including classification and translation |
| Training | `Trainer`, `HFOnnx`, `MLOnnx` | Model fine-tuning and ONNX export |

Sources: [docs/pipeline/index.md:16-46](), [mkdocs.yml:81-112]()

---

## Available Pipelines by Category

The framework provides 25+ specialized pipelines organized by function:

### Text Processing Pipelines

```mermaid
graph LR
    subgraph "TextPipelines"
        ["LLM"]
        ["RAG"]
        ["Summary"]
        ["Translation"]
        ["Labels"]
        ["Entity"]
        ["Reranker"]
        ["Similarity"]
    end
    
    ["InputText"] --> ["LLM"]
    ["InputText"] --> ["RAG"]
    ["InputText"] --> ["Summary"]
    ["InputText"] --> ["Translation"]
    ["InputText"] --> ["Labels"]
    ["InputText"] --> ["Entity"]
    ["InputText"] --> ["Reranker"]
    ["InputText"] --> ["Similarity"]
```

Sources: [docs/pipeline/index.md:34-42](), [mkdocs.yml:99-108]()

### Audio Processing Pipelines

| Pipeline | Function |
|----------|----------|
| `Transcription` | Speech to text using models like Whisper [docs/pipeline/index.md:22]() |
| `TextToSpeech` | Text to audio using models like ESPnet [docs/pipeline/index.md:21]() |
| `TextToAudio` | Generates audio from text descriptions [docs/pipeline/index.md:20]() |
| `AudioStream` | Real-time audio processing [docs/pipeline/index.md:18]() |
| `Microphone` | Hardware microphone integration [docs/pipeline/index.md:19]() |
| `AudioMixer` | Audio mixing and effects [docs/pipeline/index.md:17]() |

Sources: [docs/pipeline/index.md:16-22](), [mkdocs.yml:81-87]()

### Data Processing Pipelines

| Pipeline | Function |
|----------|----------|
| `Textractor` | Extract text from various file formats [docs/pipeline/index.md:28]() |
| `Segmentation` | Split text into semantic or structural chunks [docs/pipeline/index.md:26]() |
| `Tabular` | Process CSV, Excel, and SQL data [docs/pipeline/index.md:27]() |
| `Tokenizer` | Tokenizes text into terms for keyword indexing [src/python/txtai/pipeline/data/tokenizer.py:13-26]() |
| `FileToHTML` | Convert documents to HTML [docs/pipeline/index.md:24]() |
| `HTMLToMarkdown` | Convert HTML content to Markdown [docs/pipeline/index.md:25]() |

Sources: [docs/pipeline/index.md:23-29](), [mkdocs.yml:88-94]()

---

## Configuration and Instantiation

### YAML Configuration

Pipelines are instantiated in configuration using the lowercase name of the pipeline class [docs/pipeline/index.md:8]().

```yaml
# config.yml
llm:
  path: google/flan-t5-base
  
rag:
  path: google/flan-t5-base
  template: "Answer {question} using {context}"

tokenizer:
  whitespace: true
```

Sources: [docs/pipeline/index.md:8-9](), [docs/pipeline/data/tokenizer.md:44-54]()

### Python API

Pipelines can be used directly in Python. The `Tokenizer` example shows the standard `__init__` and `__call__` pattern [src/python/txtai/pipeline/data/tokenizer.py:58-138]().

```python
from txtai.pipeline import Tokenizer

# Create and run pipeline
tokenizer = Tokenizer(lowercase=True)
tokens = tokenizer("Text to tokenize")
```

Sources: [docs/pipeline/data/tokenizer.md:14-38](), [src/python/txtai/pipeline/data/tokenizer.py:13-56]()

---

## HuggingFace Model Support

Many pipelines leverage Hugging Face's transformers library through wrapper classes.

### HFPipeline and HFModel

The `HFPipeline` class provides a light wrapper around the Transformers `pipeline` component, adding support for quantization [src/python/txtai/pipeline/hfpipeline.py:15-19]().

- **Quantization**: Compresses models to int8 precision for CPU performance [src/python/txtai/pipeline/hfpipeline.py:58-61]().
- **Device Management**: Automatically handles GPU device IDs and accelerator detection [src/python/txtai/models/models.py:73-114]().
- **Tokenization**: The `HFModel` class provides `tokenize` methods that handle overflowing tokens by splitting them into chunks [src/python/txtai/pipeline/hfmodel.py:55-102]().

Sources: [src/python/txtai/pipeline/hfpipeline.py:15-61](), [src/python/txtai/pipeline/hfmodel.py:9-112](), [src/python/txtai/models/models.py:22-217]()

---

## Pipeline Execution Model

### Tensors and Hardware Acceleration

Pipelines that process tensors inherit from the `Tensors` class, which currently supports PyTorch [src/python/txtai/pipeline/tensors.py:10-13]().

- **Dynamic Quantization**: Supported for CPU devices using `torch.quantization.quantize_dynamic` [src/python/txtai/pipeline/tensors.py:15-27]().
- **Accelerator Detection**: The `Models` utility detects CUDA, MPS (Apple Silicon), and XPU devices [src/python/txtai/models/models.py:150-180]().

Sources: [src/python/txtai/pipeline/tensors.py:10-53](), [src/python/txtai/models/models.py:73-136]()

### Batch Processing

Pipelines like `HFModel` use a `batchsize` parameter to incrementally process content [src/python/txtai/pipeline/hfmodel.py:37]().

---

## Summary

The Pipeline Framework provides txtai's modular execution layer:

- **Base Classes**: `Pipeline`, `Tensors`, `HFPipeline`, and `HFModel` define the core abstractions.
- **Factory Pattern**: `PipelineFactory` enables dynamic instantiation and discovery of callable pipelines [src/python/txtai/pipeline/factory.py:65-77]().
- **Model Utilities**: The `Models` class provides centralized logic for loading models, tokenizers, and managing hardware devices [src/python/txtai/models/models.py:22-235]().
- **Uniform Interface**: Every pipeline is a callable object that can be integrated into Workflows or the REST API [docs/pipeline/index.md:6-9]().

For details on specific pipeline types, see the child pages for [Text Pipelines](#5.2), [Audio Pipelines](#5.3), [Data and Image Pipelines](#5.4), and [Training Pipelines](#5.5) pipelines.

---

