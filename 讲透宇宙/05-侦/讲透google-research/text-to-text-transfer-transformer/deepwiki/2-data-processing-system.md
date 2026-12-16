<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/text-to-text-transfer-transformer · page 2 Data Processing System · fetched 2026-11-24 -->

# Data Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/data/utils.py](t5/data/utils.py)

</details>



The T5 Data Processing System is a flexible framework for transforming raw datasets into the text-to-text format required for training and evaluating T5 models. This document provides a comprehensive overview of the data processing architecture, its core components, and how they interact to prepare data for model training and evaluation.

For specific details about individual preprocessor functions, see [Preprocessors](#2.1). For information about task and mixture definitions, see [Tasks and Task Registry](#2.2) and [Mixtures and Mixture Registry](#2.3) respectively.

## Architecture Overview

The Data Processing System acts as a bridge between raw data sources and the T5 model training pipeline. It enables the unified text-to-text approach by transforming diverse NLP tasks into a consistent format.

### Data Processing System Architecture

```mermaid
flowchart TD
    subgraph "Data Processing System"
        direction TB
        RawData["Raw Datasets"] --> DataProviders["Dataset Providers"]
        DataProviders --> Tasks["Tasks"]
        Tasks --> Mixtures["Mixtures"]
        
        subgraph "Task Processing"
            direction TB
            PreprocessorFns["Preprocessor Functions"] --> TaskDef["Task Definition"]
            MetricFns["Metric Functions"] --> TaskDef
            TaskDef --> TaskRegistry["TaskRegistry"]
        end
        
        subgraph "Mixture Processing"
            direction TB
            TaskRegistry --> MixtureDef["Mixture Definition"]
            MixingRates["Mixing Rate Functions"] --> MixtureDef
            MixtureDef --> MixtureRegistry["MixtureRegistry"]
        end
        
        TaskRegistry --> DataPipeline["Data Pipeline"]
        MixtureRegistry --> DataPipeline
        DataPipeline --> ModelInput["Model-Ready Data"]
    end
    
    ModelInput --> ModelTraining["Model Training"]
    ModelInput --> ModelEvaluation["Model Evaluation"]
```

Sources: [t5/data/utils.py:15-45]()

### Data Flow from Natural Language to Model Input

```mermaid
flowchart LR
    RawText["Raw Text Data"] --> TextPreprocess["Text Preprocessing"]
    TextPreprocess --> TokenizeText["Tokenization"]
    TokenizeText --> TokenPreprocess["Token Preprocessing"]
    TokenPreprocess --> Features["Feature Dictionary"]
    
    subgraph "Natural Language Space"
        RawText
        TextPreprocess
    end
    
    subgraph "Token Space"
        TokenizeText
        TokenPreprocess
    end
    
    subgraph "Code Entity Space"
        Features
        Features --> |"input_ids"| ModelTensor["Tensor Batch"]
        Features --> |"targets"| ModelTensor
        Features --> |"decoder_target_tokens"| ModelTensor
        Features --> |"decoder_input_tokens"| ModelTensor
    end
    
    SentencePieceVocabulary["SentencePieceVocabulary\n(from get_default_vocabulary)"] -.- TokenizeText
```

Sources: [t5/data/utils.py:24-25]()

## Core Components

The T5 Data Processing System consists of several key components that work together to transform raw data into a format suitable for T5 models.

### Dataset Providers

Dataset providers are responsible for loading and providing access to raw data sources. The system primarily uses TensorFlow Datasets (TFDS) and custom text line datasets.

| Provider Type | Description | Source |
|---------------|-------------|--------|
| TfdsTask | Loads datasets from TensorFlow Datasets | t5.data module |
| TextLineTask | Loads data from text files with one example per line | t5.data module |
| TsvTask | Loads data from tab-separated value files | t5.data module |
| FunctionTask | Creates datasets programmatically via a function | t5.data module |

### Tasks and Task Registry

Tasks are the fundamental units of data processing in T5. Each task encapsulates a dataset source, preprocessing function, and evaluation metrics.

```mermaid
classDiagram
    class TaskRegistry {
        +get(name)
        +add(name, task_cls, dataset_fn, splits, text_preprocessor, metric_fns, etc.)
        +add_provider(name, provider)
        +get_dataset_providers()
    }
    
    class Task {
        +name
        +dataset_fn
        +splits
        +preprocessor
        +metric_fns
        +get_dataset()
        +get_vocabulary()
    }
    
    TaskRegistry -- Task : registers >
```

Tasks are registered in the global `TaskRegistry` which serves as a central repository for accessing tasks by name.

Sources: [t5/data/utils.py:15-45]()

### Mixtures and Mixture Registry

Mixtures combine multiple tasks for multi-task training, specifying how to sample from each task. Similar to tasks, mixtures are registered in a global `MixtureRegistry`.

```mermaid
classDiagram
    class MixtureRegistry {
        +get(name)
        +add(name, tasks, default_rate)
        +add_provider(name, provider)
    }
    
    class Mixture {
        +name
        +tasks
        +rate_fn
        +get_rate()
        +get_dataset()
    }
    
    class MixingRateFunctions {
        +rate_num_examples()
        +rate_unsupervised()
    }
    
    MixtureRegistry -- Mixture : registers >
    MixingRateFunctions -- Mixture : configures >
```

The mixture registry allows for flexible composition of tasks with controlled mixing rates.

Sources: [t5/data/utils.py:31-45]()

### Mixing Rate Functions

Mixing rate functions determine how to sample from different tasks when creating mixture datasets. The T5 data processing system provides several configurable mixing rate functions:

| Function | Description | Source |
|----------|-------------|--------|
| `rate_num_examples` | Mixing rate proportional to number of examples | [t5/data/utils.py:32-38]() |
| `rate_unsupervised` | Fixed mixing rate for unsupervised tasks | [t5/data/utils.py:42-45]() |

Both functions are configurable via gin, allowing for flexible control of task mixing.

### Vocabulary and Tokenization

The T5 data processing system provides a default SentencePiece vocabulary, which is used to tokenize text inputs and targets:

```python
DEFAULT_SPM_PATH = "gs://t5-data/vocabs/cc_all.32000/sentencepiece.model"
DEFAULT_EXTRA_IDS = 100

def get_default_vocabulary():
  return seqio.SentencePieceVocabulary(DEFAULT_SPM_PATH, DEFAULT_EXTRA_IDS)
```

Sources: [t5/data/utils.py:20-25]()

## Data Processing Pipeline

The data processing pipeline transforms raw text into model-ready features through a series of steps:

```mermaid
flowchart TB
    subgraph "Task Definition"
        RawData["Raw Dataset"] --> TextProcessor["Text Preprocessor"]
        TextProcessor --> TokenProcessor["Token Preprocessor"]
        TokenProcessor --> Features["Feature Dictionary"]
    end
    
    subgraph "Data Pipeline"
        Features --> Shuffle["Shuffle (if training)"]
        Shuffle --> Batch["Batch"]
        Batch --> Pad["Pad"]
        Pad --> ModelReady["Model-Ready Batches"]
    end
    
    MixingFn["Mixing Rate Function"] --> |"combines multiple tasks"| RawData
    
    subgraph "Feature Dictionary Format"
        direction TB
        InputIds["input_ids: Tokenized input sequence"]
        TargetIds["targets: Tokenized target sequence"]
        DecoderInputs["decoder_input_tokens: Shifted targets with BOS"]
        DecoderTargets["decoder_target_tokens: Targets for loss computation"]
    end
    
    Features -.- InputIds
    Features -.- TargetIds
    Features -.- DecoderInputs
    Features -.- DecoderTargets
```

This pipeline handles the transformation from natural language text to the tensor representations required by the model.

Sources: [t5/data/utils.py:15-45]()

## Integration with the T5 System

The Data Processing System integrates with other components of the T5 framework, particularly the Model and Evaluation modules:

```mermaid
flowchart LR
    subgraph "Data Processing System"
        Tasks["Tasks"] --> Mixtures["Mixtures"]
        Mixtures --> DataPipeline["Data Pipeline"]
    end
    
    subgraph "Model System"
        MtfModel["MtfModel"]
        HfModel["HfPyTorchModel"]
    end
    
    subgraph "Evaluation System"
        Metrics["Evaluation Metrics"]
        PostProcessors["Postprocessors"]
    end
    
    DataPipeline --> |"training data"| MtfModel
    DataPipeline --> |"training data"| HfModel
    DataPipeline --> |"evaluation data"| Metrics
    MtfModel --> |"predictions"| PostProcessors
    HfModel --> |"predictions"| PostProcessors
    PostProcessors --> Metrics
    
    TasksRegistry["TaskRegistry"] -.- Tasks
    MixtureRegistry["MixtureRegistry"] -.- Mixtures
```

The Data Processing System provides both training and evaluation data to models, and integrates with the evaluation system to assess model performance.

Sources: [t5/data/utils.py:15-45]()

## Configuration with gin

The T5 Data Processing System is heavily configurable using gin, allowing for flexible parameterization of various components:

```mermaid
flowchart TB
    subgraph "Gin Configuration"
        GinConfig["gin.configurable"]
        GinParams["Gin Parameters"]
    end
    
    GinConfig --> |"decorates"| MixingRates["Mixing Rate Functions"]
    GinConfig --> |"decorates"| Preprocessors["Preprocessor Functions"]
    GinParams --> |"configures"| TaskDefinitions["Task Definitions"]
    GinParams --> |"configures"| MixtureDefinitions["Mixture Definitions"]
    
    MixingRates --> |"rate_num_examples"| MixtureCreation["Mixture Creation"]
    MixingRates --> |"rate_unsupervised"| MixtureCreation
    Preprocessors --> TaskCreation["Task Creation"]
    
    TaskCreation --> TaskRegistry["TaskRegistry"]
    MixtureCreation --> MixtureRegistry["MixtureRegistry"]
```

The use of gin-config allows for flexible configuration of data processing components without modifying code.

Sources: [t5/data/utils.py:17-45]()

## Utility Functions

The T5 Data Processing System provides various utility functions to simplify common operations:

| Function | Purpose | Source |
|----------|---------|--------|
| `get_default_vocabulary()` | Returns the default SentencePiece vocabulary | [t5/data/utils.py:24-25]() |
| `rate_num_examples()` | Computes mixing rate based on example count | [t5/data/utils.py:32-38]() |
| `rate_unsupervised()` | Provides fixed mixing rate for unsupervised tasks | [t5/data/utils.py:42-45]() |

These utilities support the core data processing functionality and make it easier to work with the T5 system.

Sources: [t5/data/utils.py:15-45]()

## Summary

The T5 Data Processing System provides a powerful, flexible framework for transforming diverse NLP datasets into the unified text-to-text format required by T5 models. Its modular architecture, consisting of dataset providers, tasks, mixtures, and preprocessing functions, allows for composable data transformations and multi-task learning. The system's integration with gin-config enables flexible parameterization without code changes.

For more detailed information about specific components, refer to the related pages on [Preprocessors](#2.1), [Tasks and Task Registry](#2.2), and [Mixtures and Mixture Registry](#2.3).

---

