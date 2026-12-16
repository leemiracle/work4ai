<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/LAVIS · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/benchmark.rst](docs/benchmark.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.rst](docs/getting_started.rst)
- [evaluate.py](evaluate.py)
- [lavis/common/registry.py](lavis/common/registry.py)
- [lavis/datasets/builders/__init__.py](lavis/datasets/builders/__init__.py)
- [lavis/datasets/builders/base_dataset_builder.py](lavis/datasets/builders/base_dataset_builder.py)
- [lavis/models/__init__.py](lavis/models/__init__.py)
- [lavis/processors/__init__.py](lavis/processors/__init__.py)
- [projects/xinstructblip/README.md](projects/xinstructblip/README.md)

</details>



This document describes the core architectural components of LAVIS, a comprehensive library for Language-Vision Intelligence. It explains the high-level design, component interactions, and the registry system that enables LAVIS's modular and extensible architecture. For information about specific models, see [Models](#4), and for details on datasets and data loading, see [Datasets and Data Loading](#5).

## Overview of LAVIS Architecture

LAVIS uses a modular, registry-based architecture that facilitates extension and customization while providing simple interfaces for common tasks. The architecture consists of several key components that work together through a central registry system.

```mermaid
flowchart TD
    subgraph "Core Components"
        Registry["Registry System"]
        ModelSystem["Model System"]
        DatasetSystem["Dataset System"]
        ProcessorSystem["Processor System"]
        TaskSystem["Task System"]
        RunnerSystem["Runner System"]
    end

    User["Application/User"] --> ModelLoading["load_model_and_preprocess()"]
    User --> DatasetLoading["load_dataset()"]
    User --> RunnerInterface["RunnerBase"]
    
    ModelLoading --> Registry
    DatasetLoading --> Registry
    RunnerInterface --> Registry
    
    Registry --> ModelSystem
    Registry --> DatasetSystem
    Registry --> ProcessorSystem
    Registry --> TaskSystem
    Registry --> RunnerSystem
    
    ModelSystem --> ProcessorSystem
    TaskSystem --> ModelSystem
    TaskSystem --> DatasetSystem
    RunnerSystem --> TaskSystem
```

**Key Entry Points:**
- `load_model_and_preprocess()`: Loads a model and its associated preprocessors
- `load_dataset()`: Loads a dataset by name
- `Runner`: Manages training and evaluation processes

Sources: [lavis/common/registry.py](), [lavis/models/__init__.py:183-228](), [lavis/datasets/builders/__init__.py:230-265]()

## Registry System

The Registry is the central component that enables the modular design of LAVIS. It maintains mappings between names and implementations for various component types, enabling late binding and dynamic component resolution.

```mermaid
classDiagram
    class Registry {
        +mapping: dict
        +register_builder(name): function
        +register_model(name): function
        +register_processor(name): function
        +register_task(name): function
        +register_runner(name): function
        +get_builder_class(name): class
        +get_model_class(name): class
        +get_processor_class(name): class
        +get_task_class(name): class
        +get_runner_class(name): class
    }

    Registry --> "ModelNameMapping" : mapping["model_name_mapping"]
    Registry --> "BuilderNameMapping" : mapping["builder_name_mapping"]
    Registry --> "ProcessorNameMapping" : mapping["processor_name_mapping"]
    Registry --> "TaskNameMapping" : mapping["task_name_mapping"] 
    Registry --> "RunnerNameMapping" : mapping["runner_name_mapping"]
    Registry --> "PathMapping" : mapping["paths"]
```

The Registry serves as a service locator pattern implementation, allowing components to be registered with names and later retrieved. Components are registered using decorator functions:

```python
@registry.register_model("blip_caption")
class BlipCaption(BlipBase):
    """BLIP Caption model"""
    ...
```

The Registry maintains separate mappings for different component types:
- `model_name_mapping`: Maps model names to model classes
- `builder_name_mapping`: Maps dataset builder names to builder classes
- `processor_name_mapping`: Maps processor names to processor classes
- `task_name_mapping`: Maps task names to task classes
- `runner_name_mapping`: Maps runner names to runner classes

Sources: [lavis/common/registry.py:9-329]()

## Model System

The Model System provides a unified interface for creating, loading, and using various vision-language models. Models in LAVIS follow a hierarchical structure, with base abstract classes defining common interfaces and specific implementations for different model architectures.

```mermaid
flowchart TD
    subgraph "Model Loading System"
        LoadModel["load_model()"]
        LoadModelPreprocess["load_model_and_preprocess()"]
        
        LoadModel --> GetModelClass["registry.get_model_class()"]
        LoadModelPreprocess --> GetModelClass
        LoadModelPreprocess --> LoadPreprocess["load_preprocess()"]
        
        GetModelClass --> FromPretrained["model_cls.from_pretrained()"]
        FromPretrained --> Model["Model Instance"]
        
        LoadPreprocess --> BuildProcFromCfg["_build_proc_from_cfg()"]
        BuildProcFromCfg --> GetProcClass["registry.get_processor_class()"]
        GetProcClass --> ProcFromConfig["processor_cls.from_config()"]
        ProcFromConfig --> Processors["Processor Instances"]
    end
```

### Model Hierarchy

LAVIS implements multiple model families that share common base classes:

```mermaid
classDiagram
    BaseModel <|-- BlipBase
    BaseModel <|-- AlbefBase
    BaseModel <|-- Blip2Base
    BaseModel <|-- ClipBase
    
    BlipBase <|-- BlipCaption
    BlipBase <|-- BlipVQA
    BlipBase <|-- BlipRetrieval
    BlipBase <|-- BlipFeatureExtractor
    
    AlbefBase <|-- AlbefVQA
    AlbefBase <|-- AlbefRetrieval
    AlbefBase <|-- AlbefFeatureExtractor
    
    Blip2Base <|-- Blip2Qformer
    Blip2Base <|-- Blip2OPT
    Blip2Base <|-- Blip2T5
    
    Blip2OPT <|-- BlipDiffusion
    Blip2OPT <|-- InstructBLIP
    Blip2OPT <|-- XInstructBLIP
```

### Model Loading

Models are loaded through the `load_model()` and `load_model_and_preprocess()` functions:

1. `load_model()` retrieves the model class from the registry and calls its `from_pretrained()` method
2. `load_model_and_preprocess()` additionally loads the preprocessors associated with the model

The model zoo provides a convenient way to list available models:

```python
from lavis.models import model_zoo
print(model_zoo)
```

Sources: [lavis/models/__init__.py:97-128](), [lavis/models/__init__.py:183-228](), [lavis/models/__init__.py:231-270]()

## Dataset System

The Dataset System provides a unified interface for loading datasets and their annotations. Dataset builders handle downloading, preprocessing, and construction of dataset instances.

```mermaid
flowchart TD
    subgraph "Dataset Loading System"
        LoadDataset["load_dataset()"]
        LoadDataset --> GetBuilderClass["registry.get_builder_class()"]
        GetBuilderClass --> BuilderInstance["Builder Instance"]
        BuilderInstance --> BuildDatasets["builder.build_datasets()"]
        BuildDatasets --> Download["_download_data()"]
        BuildDatasets --> Build["build()"]
        
        Download --> DownloadAnn["_download_ann()"]
        Download --> DownloadVis["_download_vis()"]
        
        Build --> BuildProcessors["build_processors()"]
        Build --> CreateDatasets["Create Dataset Instances"]
        
        BuildProcessors --> TextProcessors["Text Processors"]
        BuildProcessors --> VisProcessors["Visual Processors"]
    end
```

### Dataset Builders

Dataset builders handle downloading annotations and visual data, creating processors for the dataset, and constructing dataset instances.

```mermaid
classDiagram
    class BaseDatasetBuilder {
        +config: Config
        +vis_processors: dict
        +text_processors: dict
        +build_datasets(): dict
        +build_processors(): None
        +build(): dict
        +_download_data(): None
    }
    
    BaseDatasetBuilder <|-- COCOCapBuilder
    BaseDatasetBuilder <|-- COCOVQABuilder
    BaseDatasetBuilder <|-- Flickr30kBuilder
    BaseDatasetBuilder <|-- MSRVTTRetrievalBuilder
    
    BaseDatasetBuilder --> BaseProcessor
```

### Dataset Loading

Datasets are loaded through the `load_dataset()` function:

1. Get the builder class from the registry
2. Create a builder instance
3. Call `build_datasets()` on the builder
4. Return the dictionary of dataset splits (train, val, test)

The dataset zoo provides a convenient way to list available datasets:

```python
from lavis.datasets.builders import dataset_zoo
print(dataset_zoo.get_names())
```

Sources: [lavis/datasets/builders/__init__.py:230-265](), [lavis/datasets/builders/base_dataset_builder.py:23-236]()

## Processor System

The Processor System handles data transformation and preprocessing. Processors convert raw inputs (images, text) into formats required by models.

```mermaid
flowchart TD
    subgraph "Processor System"
        LoadProcessor["load_processor()"]
        LoadProcessor --> GetProcessorClass["registry.get_processor_class()"]
        GetProcessorClass --> ProcessorFromConfig["processor.from_config()"]
        ProcessorFromConfig --> ProcessorInstance["Processor Instance"]
        
        ProcessorInstance --> ProcessImage["Process Images"]
        ProcessorInstance --> ProcessText["Process Text"]
    end
```

### Processor Types

LAVIS implements various processors for different data types and models:

- **Image Processors**: Transform raw images for model input
  - `BlipImageTrainProcessor`: Image preprocessing for BLIP during training
  - `BlipImageEvalProcessor`: Image preprocessing for BLIP during evaluation
  - `Blip2ImageTrainProcessor`: Image preprocessing for BLIP-2

- **Text Processors**: Transform text for model input
  - `BlipCaptionProcessor`: Process text captions for BLIP
  - `BlipInstructionProcessor`: Process instruction text for BLIP models

- **Other Processors**: For audio, video, 3D data, etc.

Sources: [lavis/processors/__init__.py:61-69](), [lavis/models/__init__.py:131-180]()

## Task and Runner System

Tasks and Runners manage the training and evaluation workflows in LAVIS.

```mermaid
flowchart TD
    subgraph "Training and Evaluation System"
        TrainScript["train.py"]
        TrainScript --> LoadConfig["Load Config"]
        LoadConfig --> SetupTask["tasks.setup_task()"]
        SetupTask --> TaskInstance["Task Instance"]
        
        TaskInstance --> BuildDatasets["task.build_datasets()"]
        TaskInstance --> BuildModel["task.build_model()"]
        
        BuildDatasets --> Datasets["Dataset Instances"]
        BuildModel --> Model["Model Instance"]
        
        TrainScript --> RunnerClass["registry.get_runner_class()"]
        RunnerClass --> RunnerInstance["Runner Instance"]
        
        RunnerInstance --> Train["runner.train()"]
        RunnerInstance --> Evaluate["runner.evaluate()"]
        
        Datasets --> RunnerInstance
        Model --> RunnerInstance
        TaskInstance --> RunnerInstance
    end
```

### Tasks

Tasks encapsulate the task-specific logic for vision-language tasks:
- Define datasets and models required for a specific task
- Implement task-specific evaluation metrics
- Provide task-specific processing logic

Common tasks include:
- Image-text retrieval
- Visual question answering
- Image captioning
- Multimodal classification

### Runners

Runners manage the training and evaluation loops:
- Handle distributed training across multiple GPUs
- Manage checkpointing and model saving
- Implement optimization routines
- Log metrics and results

Sources: [evaluate.py:64-92]()

## Summary

LAVIS's core architecture is built around a central registry system that enables modular, extensible components. The main components include:

1. **Registry System**: Centralized component registration and discovery
2. **Model System**: Hierarchical models with unified interfaces
3. **Dataset System**: Dataset builders with automatic download capabilities
4. **Processor System**: Data transformation for model inputs
5. **Task and Runner System**: Task-specific logic and training/evaluation workflows

This architecture allows LAVIS to:
- Provide easy access to state-of-the-art vision-language models
- Support various tasks with minimal code changes
- Enable extension with new models, datasets, and tasks
- Maintain a consistent interface across different components

The entry points for most users are the `load_model_and_preprocess()` and `load_dataset()` functions, which provide simple interfaces to access the rich functionality of the library.

---

