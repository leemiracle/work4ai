# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/t5-trivia.ipynb](notebooks/t5-trivia.ipynb)
- [setup.py](setup.py)
- [t5/__init__.py](t5/__init__.py)
- [t5/evaluation/__init__.py](t5/evaluation/__init__.py)
- [t5/models/__init__.py](t5/models/__init__.py)

</details>



## Purpose and Scope

The Text-to-Text Transfer Transformer (T5) is a framework for applying transfer learning techniques to natural language processing (NLP) tasks. This repository implements the architecture described in the paper ["Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer"](https://arxiv.org/abs/1910.10683) and provides tools for reproducing the experiments in that paper, as well as for developing new models based on the same approach.

The core concept of T5 is to frame all NLP tasks as text-to-text problems, where both input and output are text strings. This unified approach allows a single model architecture to be applied to a wide range of tasks, from translation to summarization to classification, facilitating transfer learning across these tasks.

For in-depth information about specific components, see the Data Processing System ([Data Processing System](#2)), Model Components ([Model Components](#3)), and Evaluation System ([Evaluation System](#4)) pages.

**Note**: As of July 2022, the project recommends using T5X, a new implementation in JAX and Flax. T5 on TensorFlow with MeshTF is no longer actively developed.

Sources: [README.md:1-17]()

## System Architecture Overview

T5 has a modular architecture with three main components that handle different aspects of the text-to-text framework:

```mermaid
graph TD
    subgraph "T5 Framework Core Components"
        Data["t5.data"] -- "feeds data to" --> Models["t5.models"]
        Models -- "outputs evaluated by" --> Evaluation["t5.evaluation"]
    end
    
    subgraph "External Interface"
        CLI["Command Line Tools"] -- "interact with" --> Framework["T5 Framework"]
        Framework -- "provides access to" --> Data
        Framework -- "provides access to" --> Models
        Framework -- "provides access to" --> Evaluation
    end
```

**Core Components of T5 Framework**

Sources: [README.md:38-96](), [t5/__init__.py:15-21]()

### Component Responsibilities

| Component | Primary Responsibility | Key Abstractions |
|-----------|------------------------|------------------|
| **t5.data** | Data processing and management | Tasks, Mixtures, Preprocessors |
| **t5.models** | Model implementation and execution | MtfModel, HfPyTorchModel |
| **t5.evaluation** | Metrics and evaluation utilities | Metrics, Evaluation functions |

Sources: [README.md:38-96]()

## Core Components in Detail

### t5.data

The `t5.data` module handles dataset management, preprocessing, and mixing for the T5 framework. It provides abstractions to define NLP tasks in a text-to-text format.

```mermaid
graph TD
    subgraph "t5.data Component"
        Task["Task"] -- "registers in" --> TaskRegistry["TaskRegistry"]
        TaskRegistry -- "combined in" --> Mixture["Mixture"]
        Mixture -- "registers in" --> MixtureRegistry["MixtureRegistry"]
        
        DataSource["Data Source"] -- "provides data to" --> Task
        Preprocessors["Preprocessors"] -- "transform data in" --> Task
        Metrics["Metric Functions"] -- "evaluate outputs from" --> Task
        
        subgraph "Data Source Types"
            TFDS["TfdsTask\n(TensorFlow Datasets)"]
            TextLine["TextLineTask\n(Line-by-line files)"]
            Custom["Custom Dataset Functions"]
        end
        
        DataSource --> TFDS
        DataSource --> TextLine
        DataSource --> Custom
    end
```

**T5 Data System Components**

Each `Task` contains:
- A data source (TFDS, text files, or custom functions)
- Text preprocessor functions 
- A SentencePiece tokenization model
- Evaluation metrics
- Optional token preprocessors and postprocessors

This component handles the transformation of raw data into the text-to-text format required by T5 models, where each example has `inputs` and `targets` fields as text.

Sources: [README.md:40-78]()

### t5.models

The `t5.models` module provides interfaces to connect T5 tasks to model implementations for training, evaluation, and inference.

```mermaid
graph TD
    subgraph "t5.models Component"
        Interface["Model Interface"] --> MTF["MtfModel"]
        Interface --> HF["HfPyTorchModel"]
        
        MTF -- "uses" --> MeshTF["Mesh TensorFlow"]
        HF -- "uses" --> PyTorch["Hugging Face Transformers"]
        
        MTF -- "executes on" --> TPU["TPUs (preferred)"]
        MTF -- "executes on" --> GPU1["GPUs (supported)"]
        HF -- "executes on" --> GPU2["GPUs (preferred)"]
        
        MTF -- "defined in" --> MTFFile["mtf_model.py"]
        HF -- "defined in" --> HFFile["hf_model.py"]
    end
```

**T5 Model Implementations**

T5 provides two main model implementations:

1. **MtfModel**: Primary implementation using Mesh TensorFlow, optimized for TPUs
2. **HfPyTorchModel**: Alternative implementation using the Hugging Face Transformers library for PyTorch, better for GPU usage

The models consume data from `t5.data` tasks and produce outputs that can be evaluated with metrics from `t5.evaluation`.

Sources: [README.md:87-96](), [t5/models/__init__.py:15-19]()

### t5.evaluation

The `t5.evaluation` module handles the evaluation of model outputs against reference targets using various metrics.

```mermaid
graph TD
    subgraph "t5.evaluation Component"
        Predictions["Model Predictions"] -- "compared with" --> References["Reference Targets"]
        References -- "processed by" --> MetricFns["Metric Functions"]
        Predictions -- "processed by" --> MetricFns
        MetricFns -- "output" --> Scores["Evaluation Scores"]
        
        subgraph "Available Metrics"
            BLEU["BLEU (Translation)"]
            ROUGE["ROUGE (Summarization)"]
            Accuracy["Accuracy (Classification)"]
            F1["F1 Score (QA)"]
            EM["Exact Match (QA)"]
            Corr["Correlation Metrics"]
        end
        
        MetricFns --- BLEU
        MetricFns --- ROUGE
        MetricFns --- Accuracy
        MetricFns --- F1
        MetricFns --- EM
        MetricFns --- Corr
    end
```

**T5 Evaluation System**

The evaluation system provides metrics for various NLP tasks and utilities for processing evaluation results. It works closely with the data postprocessors to prepare model outputs and reference targets for accurate comparison.

Sources: [README.md:80-86](), [t5/evaluation/__init__.py:15-17]()

## Data Flow

The following diagram illustrates the complete data flow through the T5 system, from raw data to evaluation results:

```mermaid
flowchart LR
    subgraph "Input Processing"
        RawData["Raw Datasets"] --> DataProvider["Dataset Provider"]
        DataProvider --> TextPreproc["Text Preprocessor"]
        TextPreproc --> Tokenizer["SentencePiece Tokenizer"]
        Tokenizer --> TokenPreproc["Token Preprocessor"]
    end
    
    subgraph "Model Operations"
        TokenPreproc --> ModelData["Model-Ready Data"]
        ModelData --> Training["Model Training"]
        ModelData --> Inference["Model Inference"]
        Training --> Checkpoint["Model Checkpoint"]
        Checkpoint --> Inference
    end
    
    subgraph "Output Processing"
        Inference --> Predictions["Text Predictions"]
        Predictions --> Postproc["Output Postprocessor"]
        References["Reference Targets"] --> Postproc
        Postproc --> Metrics["Evaluation Metrics"]
    end
    
    Metrics --> Results["Evaluation Results"]
```

**T5 End-to-End Data Flow**

This flow shows how data moves through the system:
1. Raw data is loaded by a dataset provider
2. Text is preprocessed into a text-to-text format
3. Text is tokenized and token-level processing may be applied
4. The model is trained or used for inference
5. Predictions are compared with references to calculate metrics

Sources: [README.md:40-86]()

## System Integration

T5 integrates with several external libraries to provide its functionality:

```mermaid
graph TD
    subgraph "T5 Framework"
        Data["t5.data"]
        Models["t5.models"]
        Eval["t5.evaluation"]
    end
    
    subgraph "External Libraries"
        MeshTF["Mesh TensorFlow"]
        HFTransformers["Hugging Face Transformers"]
        TFDS["TensorFlow Datasets"]
        Gin["gin-config"]
        SentencePiece["SentencePiece"]
        SeqIO["seqio"]
    end
    
    MeshTF --> Models
    HFTransformers --> Models
    TFDS --> Data
    Gin --> Models
    Gin --> Data
    SentencePiece --> Data
    SeqIO --> Data
    SeqIO --> Eval
    
    subgraph "Command Line Tools"
        MeshMain["t5_mesh_transformer"]
        CacheTasks["t5_cache_tasks"]
        InspectTasks["t5_inspect_tasks"]
    end
    
    Data --> CacheTasks
    Data --> InspectTasks
    Models --> MeshMain
    Eval --> MeshMain
```

**T5 System Integration**

The framework leverages:
- **Mesh TensorFlow** for distributed model execution, especially on TPUs
- **Hugging Face Transformers** for PyTorch-based model implementations
- **TensorFlow Datasets** for data loading and processing
- **gin-config** for flexible configuration management
- **SentencePiece** for tokenization
- **seqio** for data pipeline management

Sources: [README.md:40-96](), [setup.py:45-95]()

## Command Line Entry Points

T5 provides three main command-line entry points for interacting with the system:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| **t5_mesh_transformer** | Main entry point for training, evaluation, inference, and export | [t5.models.mesh_transformer_main:console_entry_point]() |
| **t5_cache_tasks** | Utility for caching task data | [seqio.scripts.cache_tasks_main:console_entry_point]() |
| **t5_inspect_tasks** | Utility for inspecting task definitions and data | [seqio.scripts.inspect_tasks_main:console_entry_point]() |

These tools provide access to the core functionality of T5 through a command-line interface, allowing users to train models, prepare data, and analyze tasks without writing code.

Sources: [setup.py:80-95]()

## Code Structure to Concept Mapping

The following diagram maps the conceptual components of T5 to their actual code implementations:

```mermaid
graph TD
    subgraph "Conceptual Components"
        TaskConcept["Task"]
        MixtureConcept["Mixture"]
        ModelConcept["Model"]
        EvalConcept["Evaluation"]
    end
    
    subgraph "Code Entities"
        TaskRegistry["t5.data.TaskRegistry"]
        MixtureRegistry["t5.data.MixtureRegistry"]
        TfdsTask["t5.data.TfdsTask"]
        TextLineTask["t5.data.TextLineTask"]
        
        MtfModel["t5.models.MtfModel"]
        HfModel["t5.models.HfPyTorchModel"]
        
        Metrics["t5.evaluation.metrics"]
    end
    
    TaskConcept --> TaskRegistry
    TaskConcept --> TfdsTask
    TaskConcept --> TextLineTask
    
    MixtureConcept --> MixtureRegistry
    
    ModelConcept --> MtfModel
    ModelConcept --> HfModel
    
    EvalConcept --> Metrics
```

**T5 Concept to Code Mapping**

This diagram shows how the high-level concepts in T5 map to specific code entities in the repository, helping users navigate the codebase.

Sources: [README.md:40-96](), [t5/models/__init__.py:15-19](), [t5/evaluation/__init__.py:15-17]()

## Configuration with Gin

T5 uses [gin-config](https://github.com/google/gin-config) for configuration management. This allows for flexible parameterization of models, training, and evaluation without changing code.

Key gin files and their purposes include:
- **dataset.gin**: Configures data loading and preprocessing
- **models/*.gin**: Define model architectures (e.g., bi_v1.gin)
- **eval.gin**: Sets up evaluation parameters
- **beam_search.gin**, **greedy_decode.gin**, **sample_decode.gin**: Configure different decoding strategies

For detailed information on configuration, see the [Configuration with Gin](#5) page.

Sources: [README.md:198-210]()

---

# Page: Data Processing System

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

# Page: Preprocessors

# Preprocessors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/data/preprocessors.py](t5/data/preprocessors.py)
- [t5/data/preprocessors_test.py](t5/data/preprocessors_test.py)

</details>



## Purpose and Scope

This document covers the T5 preprocessors system, which transforms raw data into the text2text format required by T5 models. Preprocessors are functions that manipulate data examples, either at the text level before tokenization or at the token level after tokenization. They are a crucial component of the T5 data pipeline, enabling diverse NLP tasks to be converted into a unified text-to-text format.

For information about how preprocessors integrate with Tasks and Mixtures, see [Tasks and Task Registry](#2.2) and [Mixtures and Mixture Registry](#2.3).

## Overview of the Preprocessor System

Preprocessors in T5 transform data in two main stages:

1. **Text Preprocessors**: Modify raw text before tokenization
2. **Token Preprocessors**: Operate on tokenized sequences

```mermaid
flowchart LR
    RawData["Raw Dataset"] --> TextPrep["Text Preprocessors"]
    TextPrep --> Tokenize["Tokenization"]
    Tokenize --> TokenPrep["Token Preprocessors"]
    TokenPrep --> ModelData["Model-Ready Data"]
    
    subgraph "Preprocessor Types"
        direction TB
        TextPrepTypes["Text Preprocessors:<br/>- translate<br/>- summarize<br/>- glue<br/>- squad<br/>- trivia_qa<br/>- etc."]
        TokenPrepTypes["Token Preprocessors:<br/>- span_corruption<br/>- iid_denoising<br/>- prefix_lm<br/>- denoise<br/>- etc."]
    end
```

Sources: [t5/data/preprocessors.py:15-42](t5/data/preprocessors.py:15-42)

## Preprocessor Implementation

Most preprocessors in T5 are functions decorated with `@seqio.map_over_dataset`, which applies the function to each example in a dataset. They typically follow this pattern:

```mermaid
classDiagram
    class PreprocessorFunction {
        <<function>>
        +input: tf.data.Dataset
        +output: tf.data.Dataset
        +transform(example) example
    }
    
    class MapOverDataset {
        <<decorator>>
        +apply_function_to_each_example()
    }
    
    MapOverDataset --> PreprocessorFunction: decorates
```

Sources: [t5/data/preprocessors.py:42-77](t5/data/preprocessors.py:42-77)

## Text Preprocessors

Text preprocessors convert raw data into a consistent text-to-text format by adding task-specific prefixes and formatting.

### Common Text Preprocessors

| Preprocessor | Purpose | Input | Output |
|--------------|---------|-------|--------|
| `translate` | Translation tasks | `{'de': 'Das ist gut.', 'en': 'That is good.'}` | `{'inputs': 'translate German to English: Das ist gut.', 'targets': 'That is good.'}` |
| `summarize` | Text summarization | `{'article': 'An article.', 'highlights': 'A summary.'}` | `{'inputs': 'summarize: An article.', 'targets': 'A summary.'}` |
| `squad` | Question answering | `{'context': 'Context.', 'question': 'Question?', 'answers': {'text': ['Answer.']}}` | `{'inputs': 'question: Question? context: Context.', 'targets': 'Answer.'}` |
| `glue` | GLUE benchmark tasks | `{'sentence1': 'S1.', 'sentence2': 'S2.', 'label': 1}` | `{'inputs': 'glue-task sentence1: S1. sentence2: S2.', 'targets': 'entailment'}` |

Sources: 
- [t5/data/preprocessors.py:42-101](t5/data/preprocessors.py:42-101)
- [t5/data/preprocessors.py:167-296](t5/data/preprocessors.py:167-296)
- [t5/data/preprocessors.py:734-811](t5/data/preprocessors.py:734-811)

### Text Manipulation Functions

Several utility functions support text preprocessors:

- `_pad_punctuation`: Adds spaces around punctuation marks
- `_string_join`: Joins strings with spaces, collapsing consecutive spaces
- Text segmentation: Functions for splitting or joining text segments

```mermaid
flowchart TD
    Raw["Raw Text"] --> Pad["_pad_punctuation()"]
    Pad --> Join["_string_join()"]
    Join --> Formatted["Formatted Text"]
    
    Raw2["Multiple Texts"] --> Join
    
    subgraph "Example: SQuAD Formatting"
        direction LR
        Question["Question Text"] -- "pad_punctuation" --> PaddedQ["Padded Question"]
        Context["Context Text"] -- "pad_punctuation" --> PaddedC["Padded Context"]
        PaddedQ & PaddedC -- "string_join" --> Input["'question: Q context: C'"]
    end
```

Sources: 
- [t5/data/preprocessors.py:152-164](t5/data/preprocessors.py:152-164)
- [t5/data/preprocessors.py:264-296](t5/data/preprocessors.py:264-296)

## Token Preprocessors

Token preprocessors work with tokenized sequences and are primarily used for pretraining objectives.

### Key Token Preprocessors

| Preprocessor | Purpose | Description |
|--------------|---------|-------------|
| `span_corruption` | Main T5 pretraining | Randomly masks spans of tokens and replaces with sentinels |
| `iid_denoising` | Baseline T5 pretraining | Independently masks random tokens |
| `prefix_lm` | Language modeling | Predicts latter portion of text given prefix |
| `denoise` | Core denoising function | Applies noise patterns to token sequences |

Sources: 
- [t5/data/preprocessors.py:1931-2011](t5/data/preprocessors.py:1931-2011)
- [t5/data/preprocessors.py:2015-2052](t5/data/preprocessors.py:2015-2052)

### Span Corruption (Main Pretraining Objective)

The `span_corruption` preprocessor implements the primary pretraining objective used in T5. It:

1. Takes a sequence of tokens
2. Randomly selects spans of tokens to mask
3. Replaces each span with a unique sentinel token
4. Creates an input/target pair for denoising

```mermaid
flowchart LR
    Original["Original Tokens: [t1, t2, t3, t4, t5, t6, t7, t8]"]
    
    subgraph "Span Corruption Process"
        direction TB
        Original --> SpanMask["Apply span mask<br>[1, 1, 0, 0, 1, 1, 1, 0]"]
        SpanMask --> ReplaceMasked["Replace masked spans with sentinels<br>[S1, t3, t4, S2, t8]"]
        SpanMask --> ExtractMasked["Extract masked tokens<br>[t1, t2, t5, t6, t7]"]
        ReplaceMasked --> InputTokens["Input Tokens"]
        ExtractMasked --> TargetTokens["Target Tokens"]
    end
    
    InputTokens --> Model["T5 Model"]
    TargetTokens --> Model
```

Sources: 
- [t5/data/preprocessors.py:1931-2011](t5/data/preprocessors.py:1931-2011)
- [t5/data/preprocessors.py:78-126](t5/data/preprocessors.py:78-126)

### Noise Mask Functions

T5 provides several strategies for creating noise masks:

| Function | Description | Use Case |
|----------|-------------|----------|
| `random_spans_noise_mask` | Creates random spans of noise | Main span corruption |
| `iid_noise_mask` | Independent noise for each token | IID denoising |
| `random_prefix_noise_mask` | Masks a prefix of the sequence | Prefix LM |

Sources:
- [t5/data/preprocessors.py:78-126](t5/data/preprocessors.py:78-126)
- [t5/data/preprocessors.py:129-146](t5/data/preprocessors.py:129-146)

### Noise Manipulation Functions

These functions transform token sequences based on noise masks:

| Function | Purpose | Effect |
|----------|---------|--------|
| `noise_span_to_unique_sentinel` | Replace spans with unique sentinels | `[a,b,c,d,e]` → `[a,<S1>,e]` |
| `nonnoise_span_to_unique_sentinel` | Inverse of above | `[a,b,c,d,e]` → `[<S1>,c,d,<S2>]` |
| `drop_noise_tokens` | Remove noise tokens | `[a,b,c,d,e]` → `[c,d]` |
| `drop_nonnoise_tokens` | Remove non-noise tokens | `[a,b,c,d,e]` → `[a,b,e]` |

Sources:
- [t5/data/preprocessors.py:165-201](t5/data/preprocessors.py:165-201)

## Core Utility Preprocessors

### Data Splitting and Chunking

T5 provides several preprocessors for manipulating sequences:

| Preprocessor | Purpose | Description |
|--------------|---------|-------------|
| `select_random_chunk` | Extract chunk from longer sequence | Extracts a random chunk of tokens up to max_length |
| `split_tokens` | Split sequences into segments | Divides token sequences into multiple segments |
| `reduce_concat_tokens` | Concatenate multiple examples | Joins sequences to maximize efficiency |

```mermaid
flowchart TD
    Data["Multiple Sequences"] --> Concat["reduce_concat_tokens()"]
    Concat --> LongSeq["Long Concatenated Sequence"]
    LongSeq --> RandomChunk["select_random_chunk()"]
    RandomChunk --> Chunk["Random Chunk"]
    Chunk --> Split["split_tokens()"]
    Split --> Segments["Multiple Fixed-Length Segments"]
```

Sources:
- [t5/data/preprocessors.py:2182-2205](t5/data/preprocessors.py:2182-2205)
- [t5/data/preprocessors.py:2429-2556](t5/data/preprocessors.py:2429-2556)
- [t5/data/preprocessors.py:2215-2243](t5/data/preprocessors.py:2215-2243)

## Integration with Task Pipeline

Preprocessors are typically used in a sequence to transform raw data into the format needed for T5 models:

```mermaid
flowchart LR
    Dataset["Raw Dataset"] --> TaskPreproc["Task-Specific Preprocessor<br>(e.g., squad, translate)"]
    TaskPreproc --> TokenizePreproc["tokenize()"]
    TokenizePreproc --> PretrainingPreproc["Pretraining Preprocessor<br>(e.g., span_corruption)"]
    PretrainingPreproc --> BatchPreproc["Batching"]
    BatchPreproc --> Model["T5 Model"]
    
    subgraph "Task Registry"
        direction TB
        Task["Task Definition"]
        TaskReg["TaskRegistry.add()"]
        Task --> TaskReg
    end
    
    Task -- "specifies" --> TaskPreproc
```

Sources:
- [t5/data/preprocessors.py:15-42](t5/data/preprocessors.py:15-42)
- [t5/data/preprocessors.py:2391-2427](t5/data/preprocessors.py:2391-2427)

## Common Usage Patterns

### Text-to-Text Conversion Example

This example shows how raw text data is transformed through the T5 preprocessing pipeline:

```mermaid
flowchart LR
    Raw["'Question: What is the capital of France?<br>Context: Paris is the capital of France.'"] --> Squad["squad() preprocessor"]
    Squad --> TextFormat["{'inputs': 'question: What is the capital of France? context: Paris is the capital of France.', 'targets': 'Paris'}"]
    TextFormat --> Tokenize["tokenize() preprocessor"]
    Tokenize --> TokenFormat["{'inputs': [token_ids], 'targets': [token_ids]}"]
    TokenFormat --> Model["T5 Model"]
```

Sources:
- [t5/data/preprocessors.py:264-296](t5/data/preprocessors.py:264-296)

### Span Corruption Example

This example illustrates the span corruption pretraining objective:

```mermaid
flowchart TD
    Original["Original Text: 'The quick brown fox jumps over the lazy dog'"] --> Tokenize["Tokenize"]
    Tokenize --> Tokens["Tokens: [The, quick, brown, fox, jumps, over, the, lazy, dog]"]
    Tokens --> SpanMask["Apply random_spans_noise_mask"]
    SpanMask --> MaskedTokens["Masked Sequence: [The, quick, <mask>, jumps, over, <mask>, dog]"]
    MaskedTokens --> InputProc["noise_span_to_unique_sentinel"]
    MaskedTokens --> TargetProc["nonnoise_span_to_unique_sentinel"]
    InputProc --> InputTokens["Inputs: [The, quick, <S1>, jumps, over, <S2>, dog]"]
    TargetProc --> TargetTokens["Targets: [<S1>, brown, fox, <S2>, the, lazy]"]
    InputTokens & TargetTokens --> Model["T5 Model Training"]
```

Sources:
- [t5/data/preprocessors.py:1931-2011](t5/data/preprocessors.py:1931-2011)

## Configuring Preprocessors with Gin

T5 uses the Gin configuration framework to configure preprocessors:

```mermaid
flowchart TD
    GinConfig["Gin Configuration"] --> TaskConfig["Task Configuration"]
    TaskConfig --> PreprocessorConfig["Preprocessor Selection and Configuration"]
    PreprocessorConfig --> Pipeline["Data Pipeline"]
    
    subgraph "Example Gin Configuration"
        direction TB
        ConfigExample["preprocessors.unsupervised.preprocessors = [@preprocessors.span_corruption]<br>preprocessors.span_corruption.noise_density = 0.15<br>preprocessors.span_corruption.mean_noise_span_length = 3.0"]
    end
```

Sources:
- [t5/data/preprocessors.py:916-927](t5/data/preprocessors.py:916-927)
- [t5/data/preprocessors.py:2391-2427](t5/data/preprocessors.py:2391-2427)

## Conclusion

T5 preprocessors form a comprehensive system for transforming diverse data formats into the unified text-to-text format required by T5 models. They cover both text-level preprocessing for specific tasks and token-level transformations for pretraining objectives. The modularity of the preprocessor system allows for flexible combination of preprocessing steps to handle a wide range of NLP tasks within the T5 framework.

---

# Page: Tasks and Task Registry

# Tasks and Task Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/data/dataset_providers.py](t5/data/dataset_providers.py)
- [t5/data/dataset_providers_test.py](t5/data/dataset_providers_test.py)
- [t5/data/tasks.py](t5/data/tasks.py)

</details>



This document explains how tasks are defined, registered, and used in the T5 framework. Tasks in T5 are the fundamental building blocks that define datasets, their preprocessing, and evaluation metrics. The Task Registry provides a central system for registering, accessing, and managing these tasks.

For information about combining multiple tasks into mixtures, see [Mixtures and Mixture Registry](#2.3). For details on the preprocessing functions used by tasks, see [Preprocessors](#2.1).

## Overview of Tasks and Task Registry

In the T5 framework, a task encapsulates:
1. A dataset source (like TensorFlow Datasets, text files, or function-based data)
2. Preprocessing logic to transform raw data into model-ready format
3. Evaluation metrics for measuring model performance
4. Output feature specifications

The Task Registry serves as a central repository that manages task registration and provides a unified interface for accessing tasks throughout the framework.

```mermaid
graph TD
    subgraph "Task Definition and Registration"
        RawData["Raw Data Sources"] --> TaskDefinition["Task Definition"]
        TextPreprocessors["Text Preprocessors"] --> TaskDefinition
        TokenPreprocessors["Token Preprocessors"] --> TaskDefinition
        MetricFunctions["Metric Functions"] --> TaskDefinition
        OutputFeatures["Output Features"] --> TaskDefinition
        
        TaskDefinition --> |"register"| TaskRegistry["TaskRegistry"]
    end
    
    subgraph "Task Usage"
        TaskRegistry --> |"get_dataset"| ModelTraining["Model Training"]
        TaskRegistry --> |"get_dataset"| ModelEvaluation["Model Evaluation"]
        TaskRegistry --> |"get_task"| MixtureDefinition["Mixture Definition"]
    end
```

Sources: [t5/data/dataset_providers.py:15-41](), [t5/data/tasks.py:15-41]()

## Task Registry Implementation

The `TaskRegistry` in T5 is a wrapper around `seqio.TaskRegistry` for backward compatibility. It maintains a global registry of all available tasks that can be accessed by name.

```mermaid
classDiagram
    class seqio.TaskRegistry {
        +add_provider(name, provider)
        +get(name)
        +names()
        +reset()
    }
    
    class t5.data.TaskRegistry {
        +add(name, task_cls, **kwargs)
        +reset()
    }
    
    t5.data.TaskRegistry --|> seqio.TaskRegistry: Wraps
    
    class Task {
        +name
        +source
        +output_features
        +preprocessors
        +postprocess_fn
        +metric_fns
        +get_dataset()
    }
    
    t5.data.TaskRegistry --> Task: Creates and registers
```

The `TaskRegistry` class provides methods to:
- Add tasks to the registry with `add()`
- Retrieve tasks with `get()`
- List all registered task names with `names()`
- Clear the registry with `reset()`

Sources: [t5/data/dataset_providers.py:280-301]()

## Task Types

T5 provides several task classes to handle different data sources:

```mermaid
graph TD
    subgraph "Task Hierarchy"
        seqioTask["seqio.Task"] --> FunctionTask["FunctionTask"]
        FunctionTask --> TfdsTask["TfdsTask"]
        FunctionTask --> TextLineTask["TextLineTask"]
        FunctionTask --> TFExampleTask["TFExampleTask"]
    end
    
    subgraph "Data Sources"
        TensorFlowDatasets["TensorFlow Datasets"] --> TfdsTask
        TextFiles["Text Files"] --> TextLineTask
        TFExampleFiles["TFExample Files"] --> TFExampleTask
        CustomFunctions["Custom Dataset Functions"] --> FunctionTask
    end
    
    style seqioTask fill:#f9f9f9,stroke:#333,stroke-width:1px
    style FunctionTask fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TfdsTask fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TextLineTask fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TFExampleTask fill:#f9f9f9,stroke:#333,stroke-width:1px
```

### FunctionTask

The `FunctionTask` class is a wrapper for `seqio.Task` that uses a `seqio.FunctionDataSource`. This task type is designed for backward compatibility with the original T5 task format, separating preprocessing into text and token stages with optional caching in between.

### TfdsTask

The `TfdsTask` class reads raw data from TensorFlow Datasets. It's useful for standard datasets available in TFDS.

```python
TaskRegistry.add(
    "glue_task_example",
    TfdsTask,
    tfds_name="glue/sst2:1.0.0",
    text_preprocessor=[get_glue_text_preprocessor(...)],
    metric_fns=[metrics.accuracy],
    ...
)
```

### TextLineTask

The `TextLineTask` class reads raw data from text files. It's useful for custom datasets stored in text format.

```python
TaskRegistry.add(
    "text_line_task_example",
    TextLineTask,
    split_to_filepattern={"train": "path/to/train.txt", "validation": "path/to/dev.txt"},
    text_preprocessor=[preprocessors.preprocess_tsv],
    metric_fns=[metrics.accuracy],
    ...
)
```

### TFExampleTask

The `TFExampleTask` class reads raw data from TensorFlow Example protocol buffer files. It's useful for datasets stored in TFRecord format.

Sources: [t5/data/dataset_providers.py:41-278]()

## Task Definition and Registration

Tasks are defined and registered through the `TaskRegistry.add()` method. Let's examine the key components of task definition:

```mermaid
flowchart TD
    Add["TaskRegistry.add()"] --> Name["Task Name"]
    Add --> TaskClass["Task Class"]
    Add --> Source["Data Source"]
    Add --> TextPreprocessors["Text Preprocessors"]
    Add --> TokenPreprocessors["Token Preprocessors"]
    Add --> MetricFns["Metric Functions"]
    Add --> OutputFeatures["Output Features"]
    Add --> PostprocessFn["Postprocess Function"]
    
    subgraph "Task Creation Process"
        TaskClass --> |"instantiates"| TaskInstance["Task Instance"]
        Source --> TaskInstance
        TextPreprocessors --> TaskInstance
        TokenPreprocessors --> TaskInstance
        MetricFns --> TaskInstance
        OutputFeatures --> TaskInstance
        PostprocessFn --> TaskInstance
    end
    
    TaskInstance --> |"registered with"| Registry["Global TaskRegistry"]
```

Here's an example of task registration from the C4 dataset:

```python
TaskRegistry.add(
    "c4_v220_span_corruption",                          # Task name
    source=seqio.TfdsDataSource(tfds_name="c4/en:2.2.0"), # Data source
    preprocessors=[                                      # Preprocessors
        functools.partial(
            preprocessors.rekey, key_map={
                "inputs": None,
                "targets": "text"
            }),
        seqio.preprocessors.tokenize,
        seqio.CacheDatasetPlaceholder(),
        preprocessors.span_corruption,
        seqio.preprocessors.append_eos_after_trim,
    ],
    output_features=DEFAULT_OUTPUT_FEATURES,            # Output features
    metric_fns=[])                                      # Metric functions
```

Sources: [t5/data/tasks.py:44-61](), [t5/data/dataset_providers.py:280-290]()

### Default Output Features

Most tasks in T5 use the default output features defined in `tasks.py`:

```python
DEFAULT_OUTPUT_FEATURES = {
    "inputs": seqio.Feature(
        vocabulary=t5.data.get_default_vocabulary(), add_eos=True,
        required=False),
    "targets": seqio.Feature(
        vocabulary=t5.data.get_default_vocabulary(), add_eos=True)
}
```

This defines two features, "inputs" and "targets", with the default vocabulary and EOS (end-of-sequence) tokens added. The "inputs" feature is optional while the "targets" feature is required.

Sources: [t5/data/tasks.py:35-41]()

## Task Data Flow and Processing

Tasks in T5 process data through a series of steps from raw data to model-ready format:

```mermaid
flowchart LR
    RawData["Raw Dataset"] --> DataSource["Data Source"]
    DataSource --> TextPreprocessing["Text Preprocessing"]
    TextPreprocessing --> Tokenization["Tokenization"]
    Tokenization --> Cache["Optional Caching"]
    Cache --> TokenPreprocessing["Token Preprocessing"]
    TokenPreprocessing --> AppendEOS["Append EOS"]
    AppendEOS --> ModelReadyData["Model-Ready Data"]
    
    subgraph "Task Processing Pipeline"
        DataSource
        TextPreprocessing
        Tokenization
        Cache
        TokenPreprocessing
        AppendEOS
    end
```

This separation into text preprocessing (before tokenization) and token preprocessing (after tokenization) with optional caching in between is a design pattern specific to T5, maintained for backward compatibility.

Sources: [t5/data/dataset_providers.py:15-23](), [t5/data/dataset_providers.py:74-86]()

## Task Examples in T5

T5 comes with numerous predefined tasks for common NLP datasets and benchmarks:

### Pretraining Tasks

```python
# C4 span corruption (main pretraining objective)
TaskRegistry.add(
    "c4_v220_span_corruption",
    source=seqio.TfdsDataSource(tfds_name="c4/en:2.2.0"),
    preprocessors=[...],
    output_features=DEFAULT_OUTPUT_FEATURES,
    metric_fns=[])
```

### Fine-tuning Tasks

```python
# GLUE benchmarks for natural language understanding
for b in tfds.text.glue.Glue.builder_configs.values():
  TaskRegistry.add(
      "glue_%s_v002" % b.name,
      source=seqio.TfdsDataSource(
          tfds_name="glue/%s:1.0.0" % b.name,
          splits=["test"] if b.name == "ax" else None),
      preprocessors=[...],
      metric_fns=get_glue_metric(b.name),
      output_features=DEFAULT_OUTPUT_FEATURES,
      postprocess_fn=get_glue_postprocess_fn(b))

# CNN DailyMail for summarization
TaskRegistry.add(
    "cnn_dailymail_v002",
    source=seqio.TfdsDataSource(tfds_name="cnn_dailymail:3.4.0"),
    preprocessors=[...],
    metric_fns=[metrics.rouge],
    output_features=DEFAULT_OUTPUT_FEATURES)

# WMT for translation
TaskRegistry.add(
    "wmt_t2t_ende_v003",
    source=seqio.TfdsDataSource(tfds_name="wmt_t2t_translate/de-en:1.0.0"),
    preprocessors=[...],
    metric_fns=[metrics.bleu],
    output_features=DEFAULT_OUTPUT_FEATURES)
```

The tasks defined in T5 cover a wide range of NLP tasks, from pretraining on large corpora to fine-tuning on specialized benchmarks. Each task is carefully crafted with appropriate preprocessors and evaluation metrics.

Sources: [t5/data/tasks.py:44-99](), [t5/data/tasks.py:143-158](), [t5/data/tasks.py:161-174](), [t5/data/tasks.py:210-224]()

## Task Registry Integration with Model Training and Evaluation

Tasks from the Task Registry are used during model training and evaluation:

```mermaid
flowchart TD
    subgraph "Task Registry Integration"
        TaskRegistry["TaskRegistry"] --> |"get_task"| Task["Task"]
        Task --> |"get_dataset"| Dataset["Dataset"]
        
        Dataset --> ModelTraining["Model Training Loop"]
        Dataset --> ModelEvaluation["Model Evaluation"]
        
        ModelTraining --> Checkpoints["Model Checkpoints"]
        ModelEvaluation --> Metrics["Evaluation Metrics"]
    end
    
    subgraph "seqio & T5 Integration"
        Task --> |"preprocess"| PreprocessedData["Preprocessed Data"]
        Task --> |"postprocess"| PostprocessedOutputs["Postprocessed Outputs"]
        Task --> |"evaluate"| MetricResults["Metric Results"]
    end
```

During training and evaluation:
1. Models request datasets from tasks via the TaskRegistry
2. Tasks provide preprocessed data in the expected format
3. After model inference, task postprocessors format the outputs for evaluation
4. Task-specific metrics measure model performance

This integration creates a seamless pipeline from data processing to model evaluation.

Sources: [t5/data/dataset_providers.py:41-122]()

## Creating Custom Tasks

To create a custom task, you can use one of the task classes based on your data source:

```python
# Example of creating a custom TFDS task
TaskRegistry.add(
    "my_custom_task",
    TfdsTask,
    tfds_name="my_dataset:1.0.0",
    text_preprocessor=[
        my_custom_preprocessor,
        another_preprocessor
    ],
    token_preprocessor=[
        token_level_preprocessor
    ],
    metric_fns=[
        my_custom_metric
    ],
    output_features={
        "inputs": seqio.Feature(vocabulary=my_vocab, add_eos=True),
        "targets": seqio.Feature(vocabulary=my_vocab, add_eos=True)
    }
)
```

The separation of text and token preprocessors allows for efficient caching of intermediate results, which is particularly useful for large datasets.

Sources: [t5/data/dataset_providers.py:41-122]()

## Task Registry and SeqIO

T5's Task Registry is built on top of SeqIO, a library for sequence input-output processing. While T5 maintains its own task types for backward compatibility, it's recommended to use `seqio.Task` directly for new projects.

The tight integration with SeqIO provides T5 with a flexible and extensible data processing pipeline, making it easier to define and experiment with various NLP tasks.

Sources: [t5/data/dataset_providers.py:15-19](), [t5/data/dataset_providers.py:280-301]()

---

# Page: Mixtures and Mixture Registry

# Mixtures and Mixture Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/data/__init__.py](t5/data/__init__.py)
- [t5/data/glue_utils.py](t5/data/glue_utils.py)
- [t5/data/mixtures.py](t5/data/mixtures.py)

</details>



## Purpose and Scope

This document explains the Mixtures and Mixture Registry system within the T5 framework. Mixtures allow combining multiple tasks with specific mixing rates for multi-task learning and training efficiency. The Mixture Registry provides a centralized mechanism for registering, storing, and retrieving these task combinations.

For information about individual Tasks and the Task Registry, see [Tasks and Task Registry](#2.2).

## Overview of Mixtures in T5

Mixtures in T5 are collections of tasks combined with specific mixing rates to create a unified training or evaluation dataset. They provide an elegant solution for multi-task learning by allowing models to train on multiple different datasets simultaneously, with control over the relative importance of each task.

```mermaid
graph TD
    subgraph "Task Registration System"
        Task1["Task1: glue_cola_v002"] --> |"register"| TaskRegistry["TaskRegistry"]
        Task2["Task2: glue_sst2_v002"] --> |"register"| TaskRegistry
        Task3["Task3: glue_mrpc_v002"] --> |"register"| TaskRegistry
    end
    
    subgraph "Mixture Creation System"
        TaskRegistry --> |"retrieve tasks"| MixtureDef["Mixture Definition"]
        MixingRates["Mixing Rates\n(e.g., GLUE_WEIGHT_MAPPING)"] --> MixtureDef
        MixtureDef --> |"register"| MixtureRegistry["MixtureRegistry"]
    end
    
    subgraph "Training System"
        MixtureRegistry --> |"get mixture"| DataPipeline["Data Pipeline"]
        DataPipeline --> ModelTraining["Model Training"]
    end
```

Sources: [t5/data/mixtures.py:15-26](), [t5/data/mixtures.py:70-76]()

## The Mixture Registry

The Mixture Registry is a central repository for all defined mixtures in the T5 system. It's implemented as a direct import from the `seqio` library:

```mermaid
graph LR
    subgraph "Code Components"
        SeqIO["seqio.MixtureRegistry"] --> |"imported as"| T5MixtureRegistry["MixtureRegistry in t5.data.mixtures"]
        T5MixtureRegistry --> |"provides"| AddMethod["add() method"]
        T5MixtureRegistry --> |"provides"| GetMethod["get() method"]
    end
    
    subgraph "Registration Process"
        Task1["Task with weight"] --> |"add to"| MixtureDef["Mixture Definition"]
        Task2["Task with weight"] --> |"add to"| MixtureDef
        Task3["Task with weight"] --> |"add to"| MixtureDef
        MixtureDef --> |"register via\nMixtureRegistry.add()"| Registry["Registered Mixture"]
    end
```

Sources: [t5/data/mixtures.py:26]()

### Key Operations

The Mixture Registry supports these primary operations:

1. **Registration**: Adding a new mixture with a unique name and a collection of tasks with mixing rates
2. **Retrieval**: Getting a previously registered mixture by name
3. **Enumeration**: Listing all available registered mixtures

## Mixture Definition and Registration

Mixtures are defined by three key components:

1. **Name**: A unique identifier for the mixture
2. **Tasks**: A list of task names or (task_name, mixing_rate) tuples
3. **Default Rate**: An optional default mixing rate function for tasks without an explicit rate

### Registration Syntax

Mixtures are registered using the `MixtureRegistry.add()` method:

```python
MixtureRegistry.add(
    name,                 # Unique name for the mixture
    tasks_or_mixtures,    # List of tasks or (task, rate) tuples
    default_rate=None     # Optional default rate function
)
```

For example, the GLUE mixture is registered as:

```python
MixtureRegistry.add(
    "glue_v002_proportional",
    _glue_tasks_with_weight)
```

Sources: [t5/data/mixtures.py:70-72]()

## Mixing Rates and Strategies

Mixing rates determine how frequently examples from each task appear during training. T5 supports several mixing strategies:

```mermaid
graph TD
    subgraph "Example Tasks"
        Task1["Task1: 8,551 examples"]
        Task2["Task2: 67,349 examples"] 
        Task3["Task3: 3,668 examples"]
    end
    
    Task1 --> Proportional
    Task2 --> Proportional
    Task3 --> Proportional
    
    Task1 --> Equal
    Task2 --> Equal
    Task3 --> Equal
    
    Task1 --> Custom
    Task2 --> Custom
    Task3 --> Custom
    
    subgraph "Mixing Strategies"
        Proportional["Proportional Mixing\n(Based on dataset size)\n• Task1: 10.7%\n• Task2: 84.6%\n• Task3: 4.7%"]
        Equal["Equal Mixing\n(Equal weight to each task)\n• Task1: 33.3%\n• Task2: 33.3%\n• Task3: 33.3%"]
        Custom["Custom Mixing\n(Manually defined weights)\n• Task1: 50%\n• Task2: 30%\n• Task3: 20%"]
    end
```

Sources: [t5/data/mixtures.py:70-72](), [t5/data/mixtures.py:133-146]()

### Common Mixing Rate Functions

T5 provides several mixing rate functions:

1. **Proportional**: `rate_num_examples` - Weight tasks by their number of examples
2. **Equal**: Constant rate (1.0) - Give equal weight to all tasks
3. **Unsupervised**: `rate_unsupervised` - Special handling for unsupervised tasks

These functions can be passed as the `default_rate` parameter when registering a mixture or included with individual tasks.

Sources: [t5/data/mixtures.py:106-110](), [t5/data/mixtures.py:133-146]()

## Pre-defined Mixture Categories

The T5 codebase includes several pre-defined mixture categories for different purposes:

| Mixture Category | Example | Purpose |
|------------------|---------|---------|
| GLUE | `glue_v002_proportional` | Natural language understanding benchmark |
| SuperGLUE | `super_glue_v102_proportional` | Advanced natural language understanding benchmark |
| Co-training | `en_mix`, `all_mix` | Combining supervised and unsupervised tasks |
| Leave-one-out | `leave_one_out_glue_v002_proportional` | For transfer learning experiments |
| Supervised Task Mixing | `large_supervised_equal` | Mixing only supervised tasks |
| Task-specific | `squad_trivia_qa_equal` | Focused on specific task types |

Sources: [t5/data/mixtures.py:68-212]()

### GLUE and SuperGLUE Mixtures

GLUE and SuperGLUE mixtures are particularly important in the codebase, combining multiple natural language understanding tasks:

```python
# GLUE mixture
MixtureRegistry.add(
    "glue_v002_proportional",
    _glue_tasks_with_weight)

# SuperGLUE mixture
MixtureRegistry.add(
    "super_glue_v102_proportional",
    _super_glue_tasks_with_weight)
```

The weights for these tasks are defined in weight mappings:

```python
# Example weights for GLUE tasks
GLUE_WEIGHT_MAPPING = {
    "glue_cola_v002": 8_551.,
    "glue_sst2_v002": 67_349.,
    "glue_mrpc_v002": 3_668.,
    # ... more tasks
}
```

Sources: [t5/data/mixtures.py:70-82](), [t5/data/glue_utils.py:58-70]()

### Co-training Mixtures

Co-training mixtures combine supervised and unsupervised tasks:

```python
MixtureRegistry.add(
    "en_mix",
    [("c4_v020_unsupervised", t5.data.rate_unsupervised)] +
    _glue_tasks + _super_glue_tasks +
    ["squad_v010_allanswers"],
    default_rate=t5.data.rate_num_examples)
```

This allows the model to leverage both labeled and unlabeled data during training.

Sources: [t5/data/mixtures.py:105-110]()

## Leave-one-out Mixtures

The T5 codebase includes a powerful pattern for generating "leave-one-out" mixtures for transfer learning experiments:

```mermaid
flowchart TD
    AllTasks["All Supervised Tasks"] --> |"Remove one task"| LOO["Leave-one-out Mixture"]
    LOO --> |"Train on"| Model["T5 Model"]
    Model --> |"Evaluate on"| RemovedTask["Removed Task"]
    
    subgraph "Example"
        Step1["1. Define all_tasks = \nGLUE tasks + SuperGLUE tasks + others"]
        Step2["2. For each task (e.g., glue_v002_proportional):\n   - Remove it from all_tasks\n   - Create leave_one_out_{task_name}"]
        Step3["3. Train on leave_one_out_{task_name}"]
        Step4["4. Evaluate on {task_name}"]
    end
```

The code uses a for-loop to generate these mixtures automatically:

```python
for task_name in _finetune_tasks:
  task_names = set(_supervised_tasks + ["c4_v020_unsupervised"])
  # ... (special case handling)
  task_names -= {task_name}
  tasks = [(t, _dedupe(t)) for t in task_names]
  MixtureRegistry.add("leave_one_out_{}".format(task_name), tasks)
```

Sources: [t5/data/mixtures.py:161-179]()

## Mixture De-duplication

The T5 codebase includes a deduplication mechanism to avoid overtraining on tasks that appear in multiple benchmarks:

```python
def _dedupe(name):
  rate = None
  if name in _GLUE_WEIGHT_MAPPING:
    rate = _GLUE_WEIGHT_MAPPING[name]
  elif name in _SUPER_GLUE_WEIGHT_MAPPING:
    rate = _SUPER_GLUE_WEIGHT_MAPPING[name]
  if rate is None:
    return t5.data.rate_num_examples
  if "glue" in name and "rte" in name:
    rate *= 0.5  # Reduce weight for RTE which appears in both GLUE and SuperGLUE
  return rate
```

This adjusts the weights of tasks that appear in multiple benchmarks to avoid oversampling them.

Sources: [t5/data/mixtures.py:119-129]()

## Creating Custom Mixtures

To create a custom mixture, follow these steps:

1. Define the tasks to be included (they must be registered in the TaskRegistry)
2. Determine the mixing rates for each task
3. Register the mixture with the MixtureRegistry

Example:

```python
# Define tasks with weights (as tuples)
my_tasks = [
    ("custom_task_1", 1.0),  # Equal weight
    ("custom_task_2", 0.5),  # Half weight
    ("custom_task_3", t5.data.rate_num_examples)  # Proportional to examples
]

# Register the mixture
MixtureRegistry.add("my_custom_mixture", my_tasks)
```

For tasks without explicit weights, a default rate can be provided:

```python
MixtureRegistry.add(
    "my_equal_mixture",
    ["custom_task_1", "custom_task_2", "custom_task_3"],
    default_rate=1.0  # All tasks get equal weight
)
```

Sources: [t5/data/mixtures.py:70-76](), [t5/data/mixtures.py:192-196]()

## Using Mixtures in Training

Once registered, mixtures can be used for training and evaluation:

```mermaid
flowchart LR
    subgraph "T5 Training Pipeline"
        MixtureRegistry["MixtureRegistry"] --> |"get('glue_v002_proportional')"| Mixture["Mixture Object"]
        Mixture --> |"provides examples"| DataPipeline["Data Pipeline"]
        DataPipeline --> |"feeds batches to"| Model["T5 Model"]
        Model --> |"updates"| Parameters["Model Parameters"]
    end
```

Mixtures are referenced by name when specifying the training dataset for a model.

Sources: [t5/data/mixtures.py:15-26]()

---

# Page: Postprocessors

# Postprocessors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/data/postprocessors.py](t5/data/postprocessors.py)
- [t5/data/postprocessors_test.py](t5/data/postprocessors_test.py)

</details>



## Purpose and Scope

This page documents the postprocessor functions in the T5 framework, which transform model outputs and reference targets into formats suitable for evaluation metrics. Postprocessors operate between model prediction generation and metric calculation, ensuring that both predictions and references are appropriately processed for accurate evaluation.

For information about preprocessing data before model training, see [Preprocessors](#2.1). For details on evaluation metrics that consume postprocessed outputs, see [Evaluation Metrics](#4.1).

## Overview

Postprocessors are functions that take the raw text output from a model (or reference target) and convert it into the format required by evaluation metrics. They handle tasks such as text normalization, type conversion, and task-specific transformations.

```mermaid
flowchart LR
    subgraph "Evaluation Flow"
        Model["T5 Model"] --> |"generates"| Predictions["Model Predictions\n(raw text)"]
        Dataset["Dataset"] --> |"provides"| References["Reference Targets\n(raw text)"]
        
        Predictions --> |"processed by"| PostP["postprocessors.py\nFunctions"]
        References --> |"processed by"| PostP
        
        PostP --> |"feeds into"| Metrics["Evaluation Metrics"]
        Metrics --> Results["Evaluation Results"]
    end
```

Sources: [t5/data/postprocessors.py:15-23]()

## Postprocessor Interface

All postprocessors in T5 follow a common interface pattern:

```mermaid
classDiagram
    class "PostprocessorFunction" {
        +process(string, example, is_target, **kwargs)
    }
    
    class "string_to_float" {
        +process(string, default, **unused_kwargs)
    }
    
    class "multirc" {
        +process(string_label, example, is_target)
    }
    
    class "qa" {
        +process(answer, example, is_target)
    }
    
    "PostprocessorFunction" <|-- "string_to_float"
    "PostprocessorFunction" <|-- "multirc" 
    "PostprocessorFunction" <|-- "qa"
```

Postprocessors must:
- Accept a string input (the model output or target)
- Either accept `example` and `is_target` parameters or include `**unused_kwargs` in their signature
- Handle unicode input strings, while strings in the `example` dict are in bytes format

The `example` parameter provides access to the full example for additional context, and `is_target` indicates whether the function is processing a prediction or a reference target.

Sources: [t5/data/postprocessors.py:15-23]()

## Available Postprocessors

T5 includes several built-in postprocessors for common tasks:

### Basic Text Processing

| Function | Purpose | Example |
|----------|---------|---------|
| `string_to_float` | Converts string to float value | "10" → 10.0 |
| `lower_text` | Converts text to lowercase | "Text" → "text" |

Sources: [t5/data/postprocessors.py:28-38]()

### Classification Postprocessors

| Function | Purpose | 
|----------|---------|
| `string_label_to_class_id` | Maps string labels to class indices based on provided label classes |
| `rank_classification` | Processes outputs for the rank classification metric |

Sources: [t5/data/postprocessors.py:41-49](), [t5/data/postprocessors.py:137-153]()

### Task-Specific Postprocessors

T5 includes specialized postprocessors for common NLP tasks:

```mermaid
flowchart TD
    subgraph "Task-Specific Postprocessors"
        QA["qa()\nGeneral QA"]
        SpanQA["span_qa()\nSpan-based QA"]
        WSC["wsc_simple()\nWinograd Schema Challenge"]
        MULTIRC["multirc()\nMulti-sentence Reading Comprehension"]
        RECORD["record()\nReading Comprehension with Commonsense Reasoning"]
    end
    
    subgraph "Input / Output"
        Input["Input: Model Prediction or Reference"]
        Output["Output: Formatted for Metrics"]
    end
    
    Input --> QA & SpanQA & WSC & MULTIRC & RECORD
    QA & SpanQA & WSC & MULTIRC & RECORD --> Output
```

#### Question Answering Postprocessors

* `qa`: Handles general question-answering tasks
  - For targets: Returns list of all possible answers
  - For predictions: Returns the answer as-is

* `span_qa`: Extends `qa` with context information
  - For targets: Returns dict with answers and context
  - For predictions: Returns the answer as-is

* `record`: For the ReCoRD dataset
  - Adds grouping information for passage/query pairs
  - Supports multiple valid answers

Sources: [t5/data/postprocessors.py:65-92]()

#### Other Task-Specific Postprocessors

* `multirc`: For MultiRC dataset
  - Converts string labels to class IDs
  - Adds question index for grouping

* `wsc_simple`: For Winograd Schema Challenge
  - Determines if prediction refers to the correct referent
  - Handles determiners, capitalization, and fuzzy matching

Sources: [t5/data/postprocessors.py:52-64](), [t5/data/postprocessors.py:95-134]()

## Detailed Functionality

### The Distinction Between Target and Prediction Processing

A key feature of T5 postprocessors is the differential handling of predictions versus targets:

```mermaid
flowchart LR
    subgraph "Target Processing (is_target=True)"
        TargetIn["Target String"] --> TargetProcess["Extract Additional Context\nAdd Grouping Information\nFormat Reference Data"]
        TargetProcess --> TargetOut["Prepared Reference\n(For Metric Comparison)"]
    end
    
    subgraph "Prediction Processing (is_target=False)"
        PredIn["Prediction String"] --> PredProcess["Basic Formatting\nType Conversion"]
        PredProcess --> PredOut["Prepared Prediction\n(For Metric Comparison)"]
    end
```

This separation allows:
- Targets to contain additional information from the example that predictions won't have
- Appropriate grouping of examples for metrics that evaluate sets of predictions
- Fair comparison between model outputs and reference data

Sources: [t5/data/postprocessors.py:52-64](), [t5/data/postprocessors.py:65-80]()

### Example: Question Answering Postprocessing

For QA tasks, the postprocessor behavior changes based on whether it's processing a target or prediction:

```mermaid
sequenceDiagram
    participant Model as "T5 Model"
    participant QA as "qa() Postprocessor"
    participant Metric as "QA Metric"
    
    Model->>QA: "New York" (prediction string)
    QA->>Metric: "New York" (single answer)
    
    Note over QA,Metric: For target processing
    
    QA->>QA: Access example["answers"]
    QA->>Metric: ["New York", "NYC", "The Big Apple"] (all valid answers)
```

This allows the metric to match the prediction against any of the valid reference answers.

Sources: [t5/data/postprocessors.py:76-80](), [t5/data/postprocessors_test.py:70-75]()

### Example: WSC Simple Postprocessor

The `wsc_simple` postprocessor demonstrates complex text matching logic:

1. For targets, it simply returns the example's label
2. For predictions, it:
   - Removes determiners and normalizes case
   - Checks if prediction and reference are subsets of each other
   - Handles special cases like possessives
   - Returns 1 if the prediction correctly identifies the referent, 0 otherwise

This enables evaluation of coreference resolution while accommodating variation in how the referent is expressed.

Sources: [t5/data/postprocessors.py:95-134](), [t5/data/postprocessors_test.py:94-146]()

## Integration with T5 Evaluation System

Postprocessors are a critical component in the T5 evaluation pipeline:

```mermaid
flowchart TB
    subgraph "T5 Evaluation Pipeline"
        Model["T5 Model"]
        Task["Task Definition"]
        Eval["Evaluation Module"]
        
        Task --> |"provides targets"| Targets["Reference Targets"]
        Model --> |"generates"| Predictions["Model Predictions"]
        
        Targets --> |"processed by"| PostP["Postprocessors"]
        Predictions --> |"processed by"| PostP
        
        PostP --> |"feeds into"| Metrics["Metric Functions"]
        Metrics --> Results["Evaluation Results"]
        
        Task --> |"specifies"| PostP
        Task --> |"specifies"| Metrics
    end
```

When setting up a task in T5, the appropriate postprocessor is specified as part of the task definition. This ensures that model outputs and references are processed correctly for the specific task requirements before metric calculation.

Sources: [t5/data/postprocessors.py:15-23]()

## Implementing Custom Postprocessors

Custom postprocessors can be implemented by following these guidelines:

1. Accept a string input (the model output or reference target)
2. Include parameters for `example` and `is_target`, or use `**unused_kwargs`
3. Return data in the format expected by the metric function

For example, a simple postprocessor that extracts the first word:

```python
def first_word(string, **unused_kwargs):
  """Returns only the first word of the input string."""
  return string.split()[0] if string.strip() else ""
```

More complex postprocessors can use the `example` parameter to access the full example data and the `is_target` flag to determine if they're processing a prediction or reference.

Sources: [t5/data/postprocessors.py:15-23]()

---

# Page: Task Manipulation Utilities

# Task Manipulation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/scripts/dump_task.py](t5/scripts/dump_task.py)
- [t5/scripts/dump_task_test.py](t5/scripts/dump_task_test.py)

</details>



## Purpose and Scope

This document covers the utilities provided by the T5 framework for inspecting and manipulating tasks. These utilities help developers examine task contents, verify preprocessing functions, and debug task configurations. While [Tasks and Task Registry](#2.2) and [Mixtures and Mixture Registry](#2.3) explain how to define and register tasks and mixtures, this section focuses on tools for interacting with already registered tasks.

## Task Inspection Tools

The T5 framework provides utility scripts that allow developers to examine the contents and behavior of registered tasks and mixtures. These tools are essential for debugging and understanding how data is processed through the T5 pipeline.

### Dump Task Utility

The primary utility for task inspection is the `dump_task.py` script, which allows you to print examples from any registered task or mixture to the console.

```mermaid
flowchart LR
    CLI["Command Line Arguments"] --> TaskLoader["Task/Mixture Loader"]
    TaskLoader --> Dataset["Dataset Generator"]
    Dataset --> Processor["Example Processor"]
    Processor --> Formatter["Output Formatter"]
    Formatter --> Terminal["Terminal Output"]
    
    subgraph "Processing Options"
        Detokenize["Detokenize"]
        PostProcess["Apply Postprocess Function"]
        Pretty["Pretty Print"]
        MaxExamples["Limit Examples"]
    end
    
    Processor --- Detokenize
    Processor --- PostProcess
    Formatter --- Pretty
    Dataset --- MaxExamples
```

#### Command-Line Interface

The dump_task utility accepts various command-line arguments to control its behavior:

| Argument | Description | Default |
|----------|-------------|---------|
| `--task` | Name of a registered task to dump | None (Required if `--mixture` not provided) |
| `--mixture` | Name of a registered mixture to dump | None (Required if `--task` not provided) |
| `--max_examples` | Maximum number of examples to print | -1 (no limit) |
| `--format_string` | String template for output format | `"{inputs}\t{targets}"` |
| `--split` | Dataset split to use | `"train"` |
| `--detokenize` | Whether to decode ids to strings | `False` |
| `--apply_postprocess_fn` | Whether to apply the task's postprocess function | `False` |
| `--pretty` | Whether to format output for readability | `False` |
| `--delimiters` | Regex patterns to highlight in output | `[]` |
| `--shuffle` | Whether to shuffle the dataset | `True` |
| `--module_import` | Additional modules to import | `[]` |

Sources: [t5/scripts/dump_task.py:52-76]()

#### Usage Examples

Basic usage to examine a task:

```bash
python -m t5.scripts.dump_task \
    --task=glue_mnli_v002 \
    --max_examples=10
```

Examining a task with detokenized output:

```bash
python -m t5.scripts.dump_task \
    --task=glue_mnli_v002 \
    --max_examples=5 \
    --detokenize \
    --pretty
```

Examining a mixture with a custom format:

```bash
python -m t5.scripts.dump_task \
    --mixture=glue_v002 \
    --format_string="Input: {inputs}\nTarget: {targets}" \
    --max_examples=3 \
    --detokenize
```

Sources: [t5/scripts/dump_task.py:15-22]()

## Implementation Details

### Task and Mixture Loading

The dump_task utility first determines whether to load a task or mixture based on the provided command-line arguments:

```mermaid
flowchart TD
    Start["Start"] --> CheckArgs["Check Arguments"]
    CheckArgs --> TaskProvided{"--task provided?"}
    TaskProvided -->|"Yes"| GetTask["Get Task from Registry"]
    TaskProvided -->|"No"| MixtureProvided{"--mixture provided?"}
    MixtureProvided -->|"Yes"| GetMixture["Get Mixture from Registry"]
    MixtureProvided -->|"No"| Error["Error: No task or mixture specified"]
    GetTask --> GetDataset["Get Dataset"]
    GetMixture --> GetDataset
    GetDataset --> ProcessExamples["Process Examples"]
    ProcessExamples --> End["End"]
```

The code for loading the task or mixture:

```python
if FLAGS.task is not None:
  task_or_mixture = seqio.TaskRegistry.get(FLAGS.task)
elif FLAGS.mixture is not None:
  task_or_mixture = seqio.MixtureRegistry.get(FLAGS.mixture)
```

Sources: [t5/scripts/dump_task.py:134-137]()

### Dataset Processing

Once the task or mixture is loaded, the utility gets the dataset and processes each example according to the specified options:

1. The dataset is retrieved with configurable sequence length and shuffle options
2. Each example is processed based on the format string and formatting options
3. If detokenizing, the utility uses the task's output feature vocabulary to decode IDs to strings
4. If the postprocess function is enabled, it's applied to the "targets" field

Sources: [t5/scripts/dump_task.py:139-176]()

### Format String Parsing

The utility uses a format string to determine which fields to extract from each example and how to display them. The format string can reference any field in the examples using curly braces:

```python
keys = re.findall(r"{([\w+]+)}", FLAGS.format_string)
```

This allows for flexible output formatting, such as `"{inputs}\t{targets}"` or `"Input: {inputs}\nTarget: {targets}"`.

Sources: [t5/scripts/dump_task.py:145]()

### Sequence Length Configuration

The `sequence_length` function provides flexibility in specifying maximum sequence lengths for task examples. It can accept either a single integer (applied to both inputs and targets) or a dictionary with specific lengths for each field:

```python
@gin.configurable
def sequence_length(value=512):
  """Sequence length used when tokenizing.
  
  Args:
    value: an integer or dictionary
    
  Returns:
    a dictionary
  """
  if isinstance(value, int):
    return {"inputs": value, "targets": value}
  else:
    return value
```

Sources: [t5/scripts/dump_task.py:79-92]()

### Pretty Printing

When the `--pretty` and `--detokenize` flags are enabled, the utility can highlight specified delimiters in the output using terminal escape codes for bold text:

```python
def pretty(value):
  """Optional pretty printing helper for detokenized inputs."""
  if not FLAGS.pretty or not FLAGS.detokenize:
    return value
  combined_matcher = re.compile(f"({'|'.join(FLAGS.delimiters)})")
  return combined_matcher.sub(u"\u001b[1m\\1\u001b[0m", value)
```

This is particularly useful for highlighting special tokens or delimiters in the text.

Sources: [t5/scripts/dump_task.py:95-110]()

## Use Cases

### Debugging Task Definitions

The dump_task utility is invaluable for debugging task definitions. By examining the raw examples, you can verify that:

1. The task loads correctly
2. The examples have the expected format
3. The preprocessing functions are working as intended

### Verifying Preprocessing Steps

By using the `--detokenize` and `--apply_postprocess_fn` flags, you can inspect how data transforms through the preprocessing pipeline:

1. Raw text data
2. Tokenized representation
3. Post-processed output

This helps identify issues in preprocessing functions or tokenization.

### Understanding Dataset Content

For complex mixtures or unfamiliar tasks, the dump_task utility allows you to examine the actual content of the dataset, which is essential for understanding model behavior and performance.

### Extracting Examples for Testing

The utility can be used to extract a small set of examples for unit testing or regression testing by redirecting the output to a file.

## Integration with T5 Framework

```mermaid
graph TD
    subgraph "T5 Framework"
        DataModule["t5.data Module"]
        TaskRegistry["TaskRegistry"]
        MixtureRegistry["MixtureRegistry"]
        Tasks["Tasks"]
        Mixtures["Mixtures"]
    end
    
    subgraph "Task Manipulation Utilities"
        DumpTask["dump_task.py"]
    end
    
    TaskRegistry --> Tasks
    MixtureRegistry --> Mixtures
    DataModule --> TaskRegistry
    DataModule --> MixtureRegistry
    
    DumpTask --> TaskRegistry
    DumpTask --> MixtureRegistry
    
    User["User/Developer"] --> DumpTask
    DumpTask --> Output["Console Output"]
```

The Task Manipulation Utilities integrate with the core T5 framework by interfacing with the TaskRegistry and MixtureRegistry to access registered tasks and mixtures. They provide a convenient way to examine and debug tasks without modifying the core framework.

Sources: [t5/scripts/dump_task.py]()

## Limitations and Considerations

When using the Task Manipulation Utilities, keep in mind:

1. Large datasets may produce excessive output if `--max_examples` is not specified
2. Pretty printing and detokenization may not work correctly for all vocabularies or special token formats
3. Custom postprocessing functions may behave differently when invoked through the utility versus during normal model evaluation
4. The utility requires the task or mixture to be properly registered and accessible when invoked

## Summary

The Task Manipulation Utilities in T5, primarily the `dump_task.py` script, provide essential tools for inspecting, debugging, and understanding tasks and mixtures. These utilities help bridge the gap between task definitions and their actual content, allowing developers to verify preprocessing steps and ensure that data flows correctly through the T5 pipeline.

---

# Page: MtfModel - Mesh TensorFlow Implementation

# MtfModel - Mesh TensorFlow Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/models/mesh_transformer_main.py](t5/models/mesh_transformer_main.py)
- [t5/models/mtf_model.py](t5/models/mtf_model.py)
- [t5/version.py](t5/version.py)

</details>



## Purpose and Scope

This document covers the `MtfModel` class, which is the primary implementation of the T5 model architecture using Mesh TensorFlow. It provides a scalable way to train and run inference on T5 models using Tensor Processing Units (TPUs). For information about the alternative PyTorch implementation, see [HfPyTorchModel - Hugging Face Implementation](#3.3).

Sources: [t5/models/mtf_model.py:41-42]()

## Architecture Overview

`MtfModel` is a wrapper class for Mesh-TensorFlow models that extends the base `T5Model` class. It leverages Mesh TensorFlow to efficiently distribute computation across TPU cores, enabling training of large language models.

```mermaid
graph TD
    subgraph "MtfModel Class Hierarchy"
        T5Model["T5Model (Base Class)"] --> MtfModel["MtfModel Class"]
    end
    
    subgraph "Core Components"
        MtfModel -- "creates" --> Estimator["TF Estimator"]
        MtfModel -- "configures" --> MeshTF["Mesh TensorFlow"]
        MtfModel -- "uses" --> Gin["Gin Configuration"]
    end
    
    subgraph "External Resources"
        TPU["TPU Hardware"] -- "utilized by" --> MeshTF
    end
    
    subgraph "Key Methods"
        Train["train()"] 
        Evaluate["eval()"]
        Predict["predict()"]
        Finetune["finetune()"]
        Score["score()"]
        Export["export()"]
    end
    
    MtfModel --- Train
    MtfModel --- Evaluate
    MtfModel --- Predict
    MtfModel --- Finetune
    MtfModel --- Score
    MtfModel --- Export
```

Sources: [t5/models/mtf_model.py:41-42](), [t5/models/mtf_model.py:171-549]()

## Initialization and Configuration

The `MtfModel` constructor takes numerous parameters to configure model behavior, TPU setup, and training characteristics.

```mermaid
flowchart LR
    subgraph "MtfModel Initialization Parameters"
        model_dir["model_dir\n(checkpoint directory)"]
        tpu["tpu\n(TPU address)"]
        model_parallelism["model_parallelism\n(cores per replica)"]
        batch_size["batch_size\n(global batch size)"]
        sequence_length["sequence_length\n(token limits)"]
        layout_rules["layout_rules\n(parallelization strategy)"]
        mesh_shape["mesh_shape\n(mesh topology)"]
    end
    
    subgraph "Derived Configuration"
        mesh_config["Mesh Configuration"] 
        batch_calc["Batch Size Calculation"]
        estimator_config["Estimator Configuration"]
    end
    
    model_dir --> mesh_config
    tpu --> mesh_config
    model_parallelism --> mesh_config
    mesh_shape --> mesh_config
    
    sequence_length --> batch_calc
    mesh_shape --> batch_calc
    layout_rules --> batch_calc
    batch_size --> batch_calc
    
    mesh_config --> estimator_config
    batch_calc --> estimator_config
```

Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model_dir` | Directory to save model checkpoints | Required |
| `tpu` | TPU address to use | Required |
| `model_parallelism` | Number of cores per model replica | 8 |
| `batch_size` | Global batch size | ("sequences_per_batch", 1) |
| `sequence_length` | Token limits for inputs/targets | {"inputs": 512, "targets": 512} |
| `model_type` | Model architecture type | "bitransformer" |
| `layout_rules` | Parallelization strategy | "ensemble:ensemble,batch:batch,d_ff:model,heads:model,vocab:model,experts:batch" |
| `learning_rate_schedule` | Learning rate function | Noam schedule |
| `optimizer` | Optimizer class | AdafactorOptimizer |

Sources: [t5/models/mtf_model.py:44-113](), [t5/models/mtf_model.py:114-157]()

## Core Functionality

### Estimator Creation

The `estimator` method creates a TensorFlow Estimator configured with the model parameters, vocabulary, and TPU settings. This is the core method used by all other functionality.

```mermaid
flowchart TD
    estimator_method["estimator() method"] --> mtf_utils["mtf_utils.get_estimator()"]
    
    subgraph "Estimator Configuration"
        model_type["model_type"]
        vocabulary["vocabulary"]
        layout_rules["layout_rules"]
        mesh_shape["mesh_shape"]
        batch_size["batch_size"]
        sequence_length["sequence_length"]
        optimizer["optimizer"]
    end
    
    model_type --> mtf_utils
    vocabulary --> mtf_utils
    layout_rules --> mtf_utils
    mesh_shape --> mtf_utils
    batch_size --> mtf_utils
    sequence_length --> mtf_utils
    optimizer --> mtf_utils
    
    mtf_utils --> TFEstimator["TensorFlow Estimator"]
```

Sources: [t5/models/mtf_model.py:171-204]()

### Training

The `train` method trains the model on a specified mixture or task.

```mermaid
flowchart TD
    train_method["train() method"] --> get_vocab["get_vocabulary()"]
    train_method --> dataset_fn["mesh_train_dataset_fn()"]
    train_method --> train_model["mtf_utils.train_model()"]
    
    get_vocab --> vocabulary["Vocabulary"]
    dataset_fn --> dataset["Dataset"]
    
    vocabulary --> estimator["Create Estimator"]
    dataset --> train_model
    estimator --> train_model
    
    subgraph "Training Parameters"
        mixture_task["mixture_or_task_name"]
        steps["steps"]
        init_checkpoint["init_checkpoint (optional)"]
        split["split"]
    end
    
    mixture_task --> dataset_fn
    steps --> train_model
    init_checkpoint --> estimator
    split --> dataset_fn
```

Sources: [t5/models/mtf_model.py:206-233]()

### Evaluation

The `eval` method evaluates the model on a specified mixture or task.

```mermaid
flowchart TD
    eval_method["eval() method"] --> parse_config["_parse_operative_config()"]
    eval_method --> get_checkpoints["utils.get_checkpoints_iterator()"]
    eval_method --> run_eval["utils.run_eval()"]
    
    subgraph "Evaluation Process"
        predict_score_fn["_predict_or_score_fn()"]
        dataset_fn["_get_task_eval_dataset()"]
    end
    
    predict_score_fn --> run_eval
    dataset_fn --> run_eval
    
    subgraph "Evaluation Parameters"
        mixture_task["mixture_or_task_name"]
        checkpoint_steps["checkpoint_steps"]
        summary_dir["summary_dir"]
        split["split"]
        eval_with_score["eval_with_score"]
    end
    
    mixture_task --> run_eval
    checkpoint_steps --> get_checkpoints
    get_checkpoints --> run_eval
    summary_dir --> run_eval
    split --> dataset_fn
    eval_with_score --> predict_score_fn
```

Sources: [t5/models/mtf_model.py:300-354](), [t5/models/mtf_model.py:242-298]()

### Prediction, Scoring, and Export

The model provides methods for generating predictions from inputs, scoring existing inputs/targets pairs, and exporting the model for deployment.

| Method | Description | Key Parameters |
|--------|-------------|----------------|
| `predict()` | Generates predictions from input text | `input_file`, `output_file`, `checkpoint_steps`, `beam_size`, `temperature` |
| `score()` | Computes log-likelihood scores | `inputs`, `targets`, `mixture_or_task_name`, `scores_file` |
| `export()` | Exports a TensorFlow SavedModel | `export_dir`, `checkpoint_step`, `beam_size`, `temperature` |
| `finetune()` | Fine-tunes from a pretrained model | `mixture_or_task_name`, `finetune_steps`, `pretrained_model_dir` |

Sources: [t5/models/mtf_model.py:388-431](), [t5/models/mtf_model.py:433-505](), [t5/models/mtf_model.py:507-549](), [t5/models/mtf_model.py:356-386]()

## Integration with T5 Framework

`MtfModel` is a central component in the T5 framework, serving as the primary model implementation for TPU-based training and inference.

```mermaid
flowchart TB
    subgraph "Model API Integration"
        MtfModel["MtfModel Class"]
        mesh_transformer_main["mesh_transformer_main.py"]
        mesh_transformer["mesh_transformer.py"]
    end
    
    subgraph "Data Pipeline"
        TaskRegistry["TaskRegistry"]
        MixtureRegistry["MixtureRegistry"]
        mesh_train_dataset_fn["mesh_train_dataset_fn()"]
        mesh_eval_dataset_fn["mesh_eval_dataset_fn()"]
    end
    
    subgraph "Mesh TensorFlow"
        mtf_utils["mtf_utils"]
        optimize["optimize"]
        mtf["mesh_tensorflow"]
    end
    
    mesh_transformer_main -- "instantiates" --> MtfModel
    MtfModel -- "uses" --> mesh_transformer
    mesh_transformer -- "accesses" --> TaskRegistry
    mesh_transformer -- "accesses" --> MixtureRegistry
    mesh_transformer -- "provides" --> mesh_train_dataset_fn
    mesh_transformer -- "provides" --> mesh_eval_dataset_fn
    
    MtfModel -- "uses" --> mtf_utils
    MtfModel -- "uses" --> optimize
    mtf_utils -- "uses" --> mtf
```

Sources: [t5/models/mtf_model.py:15-30](), [t5/models/mesh_transformer_main.py:189-269]()

## Command-Line Interface

The `mesh_transformer_main.py` script provides a command-line interface for using `MtfModel`. It supports multiple modes of operation:

| Mode | Description |
|------|-------------|
| `train` | Train a model from scratch |
| `finetune` | Fine-tune a pretrained model |
| `eval` | Evaluate a model on a task |
| `predict` | Generate predictions from inputs |
| `score` | Score existing input/target pairs |
| `export_predict` | Export a model for prediction |
| `export_score` | Export a model for scoring |

Example command for training:
```
python -m t5.models.mesh_transformer_main \
  --model_dir=/path/to/model_dir \
  --tpu=tpu-name \
  --use_model_api=True \
  --mode=train \
  --mixture_or_task=my_task \
  --train_steps=10000
```

Sources: [t5/models/mesh_transformer_main.py:85-88](), [t5/models/mesh_transformer_main.py:217-269]()

## Performance Considerations

When using `MtfModel`, several parameters significantly impact performance:

1. `model_parallelism`: Controls how the model is distributed across TPU cores
2. `batch_size`: Affects memory usage and training speed
3. `layout_rules`: Determines how tensors are sharded across the mesh
4. `sequence_length`: Affects memory usage

The appropriate settings depend on:
- TPU topology (e.g., v2-8, v3-8, v3-32)
- Model size (parameters)
- Available memory per core

For very large models, higher model parallelism is needed, while smaller models can use more cores for data parallelism.

Sources: [t5/models/mtf_model.py:77-79](), [t5/models/mtf_model.py:158-169]()

## Limitations and Constraints

- `MtfModel` is primarily designed for TPUs, though it can run on other hardware with reduced performance
- When using beam search (`beam_size > 1`), temperature must be set to 0
- For very large models, specific layout rules may be needed to fit the model in memory
- The batch size calculation is complex and depends on sequence length and mesh configuration

Sources: [t5/models/mtf_model.py:402-405](), [t5/models/mtf_model.py:164-169]()

---

# Page: Mesh Transformer Dataset Functions

# Mesh Transformer Dataset Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/models/mesh_transformer.py](t5/models/mesh_transformer.py)
- [t5/models/mesh_transformer_test.py](t5/models/mesh_transformer_test.py)

</details>



## Purpose and Scope

This document details the dataset handling functions specifically designed for Mesh TensorFlow models in the T5 framework. These functions are responsible for converting task and mixture data into the format required by Mesh TensorFlow's transformer implementation. They serve as the critical bridge between the data processing system (see [Data Processing System](#2)) and the Mesh TensorFlow model implementation (see [MtfModel - Mesh TensorFlow Implementation](#3.1)).

The functions documented here handle three primary use cases:
- Dataset preparation for training
- Dataset preparation for inference
- Dataset preparation for evaluation

Sources: [t5/models/mesh_transformer.py:15-15]()

## Architecture Overview

The Mesh Transformer dataset functions are positioned as middleware between the T5 data processing system and the Mesh TensorFlow model implementation.

```mermaid
flowchart LR
    subgraph "seqio"
        TaskRegistry["TaskRegistry"]
        MixtureRegistry["MixtureRegistry"]
    end

    subgraph "t5.models.mesh_transformer"
        mesh_train_dataset_fn["mesh_train_dataset_fn"]
        mesh_inference_dataset_fn["mesh_inference_dataset_fn"]
        mesh_eval_dataset_fn["mesh_eval_dataset_fn"]
        tsv_dataset_fn["tsv_dataset_fn"]
        get_vocabulary["get_vocabulary"]
    end

    subgraph "mesh_tensorflow.transformer"
        transformer_dataset["transformer_dataset"]
    end

    subgraph "Model Training/Inference"
        MTFModel["MtfModel"]
    end

    TaskRegistry --> mesh_train_dataset_fn
    TaskRegistry --> mesh_inference_dataset_fn
    TaskRegistry --> mesh_eval_dataset_fn
    MixtureRegistry --> mesh_train_dataset_fn
    MixtureRegistry --> mesh_inference_dataset_fn
    MixtureRegistry --> mesh_eval_dataset_fn

    mesh_train_dataset_fn --> transformer_dataset
    mesh_inference_dataset_fn --> transformer_dataset
    mesh_eval_dataset_fn --> transformer_dataset
    tsv_dataset_fn --> transformer_dataset

    transformer_dataset --> MTFModel
```

Sources: [t5/models/mesh_transformer.py:15-26]()

## Core Dataset Functions

The module provides three primary dataset functions, each serving a different purpose in the model lifecycle:

| Function | Purpose | Return Type |
|----------|---------|------------|
| `mesh_train_dataset_fn` | Creates datasets for model training | `tf.data.Dataset` |
| `mesh_inference_dataset_fn` | Creates datasets for model inference | List of `EvalDataset` tuples |
| `mesh_eval_dataset_fn` | Creates datasets for model evaluation | List of `EvalDataset` tuples |

All these functions are configurable via gin and handle tasks/mixtures from the seqio registry system.

Sources: [t5/models/mesh_transformer.py:42-323]()

### Training Dataset Function

```mermaid
flowchart TD
    A["Input: mixture_or_task_name"] --> B["seqio.get_mixture_or_task()"]
    B --> C["mixture_or_task.get_dataset()"]
    C --> D["Filter feature keys"]
    D --> E["transformer_dataset.pack_or_pad()"]
    E --> F["Output: tf.data.Dataset"]
```

The `mesh_train_dataset_fn` creates datasets for training T5 models. It performs the following steps:
1. Retrieves the specified mixture or task from the seqio registry
2. Gets the dataset with appropriate sequence lengths and other parameters
3. Filters the feature keys to include only those present in the dataset
4. Applies packing or padding to optimize training efficiency
5. Returns a TensorFlow dataset ready for training

Key parameters:
- `mixture_or_task_name`: Name of registered mixture or task
- `sequence_length`: Dict mapping feature keys to their max sequence lengths
- `dataset_split`: Dataset split to use (typically "train")
- `pack`: Whether to pack examples for efficient training

Sources: [t5/models/mesh_transformer.py:42-100]()

### Inference Dataset Function

```mermaid
flowchart TD
    A["Input: mixture_or_task_name"] --> B["seqio.get_mixture_or_task()"]
    B --> C["seqio.get_subtasks()"]
    C --> D{"Has dataset_split?"}
    D -->|"No"| E["Skip task"]
    D -->|"Yes"| F["Create _get_dataset_for_single_task closure"]
    F --> G["Handle tasks without inputs"]
    G --> H["Apply transformer_dataset.pack_or_pad()"]
    H --> I["Create EvalDataset object"]
    I --> J["Output: List of EvalDataset objects"]
```

The `mesh_inference_dataset_fn` creates datasets for model inference, with special handling for tasks without inputs (like language modeling tasks). It:
1. Retrieves the mixture or task from the registry
2. Gets all subtasks (individual tasks in case of mixtures)
3. For each subtask with the requested split:
   - Creates a dataset function that handles special cases (like priming sequences)
   - Packages the task's dataset, postprocessing function, and metrics into an EvalDataset tuple
4. Returns a list of these EvalDataset tuples

A unique feature is the support for "priming sequences" when tasks don't have explicit inputs, which is useful for decoder-only language models.

Sources: [t5/models/mesh_transformer.py:104-221]()

### Evaluation Dataset Function

The `mesh_eval_dataset_fn` is similar to the inference dataset function but optimized for evaluation. It:
1. Processes each subtask in the mixture separately
2. Applies packing only when explicitly requested (typically for perplexity evaluations)
3. Allows sampling a fixed number of examples for faster evaluation
4. Handles caching to improve evaluation speed

This function returns a list of `EvalDataset` tuples, each containing:
- Task name
- Dataset function
- Postprocessing function
- Metric functions

Sources: [t5/models/mesh_transformer.py:225-323]()

## Utility Functions

### TSV Dataset Function

The `tsv_dataset_fn` creates datasets from tab-separated value (TSV) files. This utility function is useful for working with simple text data sources formatted as `<input>\t<target>`.

Parameters include:
- `filename`: Path to the TSV file
- `sequence_length`: Maximum sequence lengths
- `vocabulary`: Vocabulary for tokenization
- `shuffle_buffer_size`: Size of shuffle buffer

Sources: [t5/models/mesh_transformer.py:327-342]()

### Vocabulary Function

```mermaid
flowchart LR
    A["get_vocabulary()"] --> B["model_utils.get_vocabulary()"]
    B --> C{"Single or dual vocabulary?"}
    C -->|"Single"| D["Single Vocabulary object"]
    C -->|"Dual"| E["Tuple of Vocabulary objects"]
```

The `get_vocabulary` function retrieves the appropriate vocabulary objects for a given mixture or task. This is a thin wrapper around `model_utils.get_vocabulary()`.

Sources: [t5/models/mesh_transformer.py:346-357]()

## Data Flow Through Dataset Functions

```mermaid
flowchart TD
    subgraph "Input Data Sources"
        Tasks["seqio Tasks"]
        Mixtures["seqio Mixtures"]
        TSVFiles["TSV Files"]
    end

    subgraph "Dataset Functions"
        mesh_train_dataset_fn
        mesh_inference_dataset_fn
        mesh_eval_dataset_fn
        tsv_dataset_fn
    end

    subgraph "Transformations"
        pack_or_pad["transformer_dataset.pack_or_pad()"]
        filter_features["Feature filtering"]
        priming["Priming sequence handling"]
    end

    subgraph "Output Formats"
        TrainingDS["tf.data.Dataset (Training)"]
        EvalDatasetList["List of EvalDataset tuples"]
    end

    Tasks --> mesh_train_dataset_fn
    Tasks --> mesh_inference_dataset_fn
    Tasks --> mesh_eval_dataset_fn
    Mixtures --> mesh_train_dataset_fn
    Mixtures --> mesh_inference_dataset_fn
    Mixtures --> mesh_eval_dataset_fn
    TSVFiles --> tsv_dataset_fn

    mesh_train_dataset_fn --> filter_features
    mesh_inference_dataset_fn --> priming
    mesh_eval_dataset_fn --> pack_or_pad
    tsv_dataset_fn --> pack_or_pad

    filter_features --> pack_or_pad
    priming --> pack_or_pad

    pack_or_pad --> TrainingDS
    pack_or_pad --> EvalDatasetList
```

Sources: [t5/models/mesh_transformer.py:42-323]()

## Integration with Mesh TensorFlow

The dataset functions are designed to work with Mesh TensorFlow's transformer implementation. They prepare data in the format expected by `mesh_tensorflow.transformer.dataset`.

Key integration points:
1. Use of `transformer_dataset.pack_or_pad` to format sequences
2. Creation of `transformer_dataset.EvalDataset` tuples for evaluation and inference
3. Handling of EOS tokens and other special tokens as expected by Mesh TensorFlow

The output from these functions feeds directly into the MtfModel implementation for training, evaluation, and inference.

Sources: [t5/models/mesh_transformer.py:97-99](), [t5/models/mesh_transformer.py:206-215](), [t5/models/mesh_transformer.py:307-317]()

## Gin Configuration

All dataset functions are annotated with `@gin.configurable()`, allowing them to be configured via gin configuration files. This enables flexible customization of dataset behavior without code changes.

Common gin configurations include:
- Specifying different mixtures or tasks
- Setting sequence lengths
- Enabling/disabling packing
- Configuring the number of examples for evaluation

Sources: [t5/models/mesh_transformer.py:42-42](), [t5/models/mesh_transformer.py:104-104](), [t5/models/mesh_transformer.py:225-225](), [t5/models/mesh_transformer.py:327-327](), [t5/models/mesh_transformer.py:346-346]()

## Testing and Validation

The dataset functions are tested in the `mesh_transformer_test.py` file, which verifies:
- Correct dataset shapes based on the specified sequence lengths
- Proper handling of cached and uncached datasets
- Compatibility with both tasks and mixtures
- Correct output format for each function type

These tests ensure the reliability of the dataset functions across different use cases.

Sources: [t5/models/mesh_transformer_test.py:26-85]()

---

# Page: HfPyTorchModel - Hugging Face Implementation

# HfPyTorchModel - Hugging Face Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/models/hf_model.py](t5/models/hf_model.py)
- [t5/models/t5_model.py](t5/models/t5_model.py)

</details>



This document describes the HfPyTorchModel class, which provides an alternative PyTorch-based implementation of the T5 model using the Hugging Face Transformers library. For information about the primary Mesh TensorFlow implementation, see [MtfModel - Mesh TensorFlow Implementation](#3.1).

## Purpose and Overview

The HfPyTorchModel serves as a PyTorch-based alternative to the main MtfModel implementation, offering:

- GPU-optimized training and inference via PyTorch
- Compatibility with Hugging Face's T5 implementation
- Support for standard T5 tasks and mixtures
- Checkpoint management
- Training, evaluation, and inference functionality

While fully functional, this implementation is marked as experimental in the codebase comments. If precise replication of the original T5 paper results is needed, the MtfModel implementation is recommended instead.

Sources: [t5/models/hf_model.py:15-22]()

## Architecture

### Class Hierarchy and Dependencies

```mermaid
classDiagram
    class T5Model {
        <<abstract>>
        +train(mixture_or_task_name, steps)
        +eval(mixture_or_task_name)
        +predict()
        +finetune(mixture_or_task_name, finetune_steps)
    }
    
    class HfPyTorchModel {
        -_model: T5ForConditionalGeneration
        -_writer: SummaryWriter
        -_model_dir: str
        -_device: torch.device
        -_step: int
        +train()
        +eval()
        +predict()
        +finetune()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class "transformers.T5ForConditionalGeneration" {
        +from_pretrained()
        +generate()
        +forward()
    }
    
    T5Model <|-- HfPyTorchModel
    HfPyTorchModel --> "transformers.T5ForConditionalGeneration"
```

The HfPyTorchModel extends the abstract T5Model class, implementing its core methods while wrapping the Hugging Face T5ForConditionalGeneration model to perform the actual computations.

Sources: [t5/models/t5_model.py:20-37](), [t5/models/hf_model.py:177-215]()

### Integration with T5 Framework

```mermaid
flowchart TD
    subgraph "T5 Framework"
        TaskRegistry["TaskRegistry"] --> DataPipeline["Data Pipeline"]
        MixtureRegistry["MixtureRegistry"] --> DataPipeline
        
        DataPipeline -->|"Feeds data to"| ModelImplementations["Model Implementations"]
        ModelImplementations -->|"Outputs evaluated by"| Evaluation["Evaluation System"]
    end
    
    subgraph "Model Implementations"
        T5Model["T5Model (Abstract)"]
        MtfModel["MtfModel (MeshTF)"]
        HfModel["HfPyTorchModel (PyTorch)"]
        
        T5Model --> MtfModel
        T5Model --> HfModel
    end
    
    subgraph "External Libraries"
        MeshTF["Mesh TensorFlow"]
        HfTransformers["Hugging Face\nTransformers"]
        PyTorch["PyTorch"]
        
        MtfModel --> MeshTF
        HfModel --> HfTransformers
        HfTransformers --> PyTorch
    end
```

Sources: [t5/models/hf_model.py:177-215]()

## Core Functionality

### Model Initialization

The model is initialized by providing:
1. A model specification (either a string like "t5-base" or a custom T5Config)
2. A directory for saving/loading checkpoints
3. A PyTorch device for running the model

```python
model = t5.models.HfPyTorchModel("t5-base", "/tmp/model_dir/", torch.device("cuda"))
```

The constructor loads the specified model, sets up TensorBoard logging, and attempts to restore from the latest checkpoint (if available).

Sources: [t5/models/hf_model.py:180-215]()

### Data Flow

```mermaid
flowchart LR
    subgraph "Data Processing"
        RawTask["Task/Mixture\nDefinition"] --> GetDataset["_get_dataset()"]
        GetDataset --> TokenDataset["Token\nSequences"]
        TokenDataset --> TokensToBatches["tokens_to_batches()"]
        TokensToBatches --> BatchedData["Batched Padded\nSequences"]
    end
    
    subgraph "Model Operations"
        BatchedData --> ModelForward["Model Forward Pass\n(train/generate)"]
        ModelForward --> ModelOutputs["Model Outputs\n(loss/predictions)"]
    end
    
    subgraph "Post-Processing"
        ModelOutputs --> DecodeTokens["Decode Tokens"]
        DecodeTokens --> TextOutputs["Text Predictions\nor Metrics"]
    end
```

The HfPyTorchModel uses helper functions to convert token sequences from T5 tasks into batched inputs for the PyTorch model.

Sources: [t5/models/hf_model.py:102-148](), [t5/models/hf_model.py:151-174]()

### Training

The `train` method trains the model on a specified mixture or task:

```mermaid
sequenceDiagram
    participant User
    participant HfModel as HfPyTorchModel
    participant DataSystem as T5 Data System
    participant PyTorch as PyTorch Model
    
    User->>HfModel: train(mixture_or_task_name, steps, ...)
    HfModel->>DataSystem: Get dataset for task/mixture
    DataSystem-->>HfModel: Token sequences
    HfModel->>HfModel: Convert to batches
    
    loop For each training step
        HfModel->>PyTorch: Forward pass with inputs/targets
        PyTorch-->>HfModel: Loss
        HfModel->>PyTorch: Backward pass
        HfModel->>PyTorch: Optimizer step
        
        alt Every save_steps
            HfModel->>HfModel: Save checkpoint
        end
        
        HfModel->>HfModel: Log metrics to TensorBoard
    end
    
    HfModel->>HfModel: Save final checkpoint
    HfModel-->>User: Training complete
```

Key parameters:
- `mixture_or_task_name`: The task or mixture to train on
- `steps`: Total training steps
- `save_steps`: Checkpoint frequency
- `sequence_length`: Length limits for inputs/targets
- `batch_size`: Batch size for training
- `optimizer`: PyTorch optimizer function

Sources: [t5/models/hf_model.py:290-361]()

### Evaluation

The `eval` method evaluates the model on a specified task or mixture:

```mermaid
sequenceDiagram
    participant User
    participant HfModel as HfPyTorchModel
    participant DataSystem as T5 Data System
    participant PyTorch as PyTorch Model
    participant EvalSystem as T5 Evaluation System
    
    User->>HfModel: eval(mixture_or_task_name, ...)
    
    loop For each checkpoint to evaluate
        alt If not current checkpoint
            HfModel->>HfModel: load_checkpoint(step)
        end
        
        HfModel->>DataSystem: Get dataset for task/mixture
        DataSystem-->>HfModel: Token sequences
        HfModel->>HfModel: Convert to batches
        
        loop For each batch
            HfModel->>PyTorch: generate(input_ids)
            PyTorch-->>HfModel: predicted_tokens
            HfModel->>HfModel: Decode tokens to text
        end
        
        HfModel->>EvalSystem: Compute metrics
        EvalSystem-->>HfModel: Evaluation results
        HfModel->>HfModel: Write results to TensorBoard
    end
    
    HfModel-->>User: Evaluation complete
```

Key parameters:
- `mixture_or_task_name`: Task/mixture to evaluate
- `sequence_length`: Length limits for inputs/targets
- `batch_size`: Batch size for evaluation
- `checkpoint_steps`: Which checkpoint(s) to evaluate

Sources: [t5/models/hf_model.py:363-456]()

### Prediction

The `predict` method generates predictions for input text:

```mermaid
flowchart TD
    InputData["Input Texts\nor File Path"] --> PrepInputs["Process Inputs"]
    PrepInputs --> Tokenization["Tokenize with Vocabulary"]
    Tokenization --> Batching["Create Batches"]
    
    Batching --> ModelGenerate["model.generate()"]
    ModelGenerate --> TokenDecoding["Decode Tokens to Text"]
    TokenDecoding --> OutputDisplay["Log Predictions"]
    
    TokenDecoding --> OutputSaving["Write to File\n(if output_file provided)"]
```

Key parameters:
- `inputs`: List of input strings or path to text file
- `sequence_length`: Length limits for inputs
- `batch_size`: Batch size for inference
- `output_file`: Optional path to save predictions
- `vocabulary`: Optional custom vocabulary

Sources: [t5/models/hf_model.py:458-537]()

### Checkpoint Management

```mermaid
flowchart TD
    subgraph "Checkpoint Operations"
        SaveCheckpoint["save_checkpoint(step)"]
        LoadCheckpoint["load_checkpoint(step, model_dir)"]
        GetAllSteps["get_all_checkpoint_steps()"]
        GetLatestStep["get_latest_checkpoint_step()"]
        LoadLatest["load_latest_checkpoint()"]
    end
    
    SaveCheckpoint -->|"Saves to"| CheckpointFile["model-{step}.checkpoint"]
    LoadCheckpoint -->|"Loads from"| CheckpointFile
    GetAllSteps -->|"Lists"| AllCheckpoints["All available checkpoint steps"]
    GetLatestStep -->|"Finds max of"| AllCheckpoints
    LoadLatest -->|"Uses"| GetLatestStep
    LoadLatest -->|"Calls"| LoadCheckpoint
```

The checkpoint file format is `model-{step}.checkpoint`, containing the PyTorch model's state dictionary.

Sources: [t5/models/hf_model.py:225-288]()

## Fine-tuning Pre-trained Models

The `finetune` method provides a convenient way to continue training from a pre-trained checkpoint:

```mermaid
sequenceDiagram
    participant User
    participant HfModel as HfPyTorchModel
    
    User->>HfModel: finetune(mixture_or_task_name, finetune_steps, pretrained_model_dir, ...)
    
    alt If pretrained_checkpoint_step is -1
        HfModel->>HfModel: get_latest_checkpoint_step(pretrained_model_dir)
    end
    
    HfModel->>HfModel: load_checkpoint(step, pretrained_model_dir)
    HfModel->>HfModel: train(mixture_or_task_name, finetune_steps, ...)
    HfModel-->>User: Fine-tuning complete
```

This method:
1. Loads parameters from a pre-trained model checkpoint
2. Continues training on the specified task/mixture for additional steps

Sources: [t5/models/hf_model.py:539-572]()

## Usage Example

The following example shows how to fine-tune and evaluate a T5 model on the CoLA (Corpus of Linguistic Acceptability) task from the GLUE benchmark:

```python
# Initialize the model
model = t5.models.HfPyTorchModel("t5-base", "/tmp/hft5/", device)

# Evaluate pre-trained checkpoint
model.eval(
    "glue_cola_v002",
    sequence_length={"inputs": 64, "targets": 4},
    batch_size=128,
)

# Fine-tune for 1000 steps
model.train(
    mixture_or_task_name="glue_cola_v002",
    steps=1000,
    save_steps=100,
    sequence_length={"inputs": 64, "targets": 4},
    split="train",
    batch_size=32,
    optimizer=functools.partial(transformers.AdamW, lr=1e-4),
)

# Evaluate all checkpoints
model.eval(
    "glue_cola_v002",
    checkpoint_steps="all",
    sequence_length={"inputs": 64, "targets": 4},
    batch_size=128,
)

# Generate predictions
inputs = [
    "cola sentence: This is a totally valid sentence.",
    "cola sentence: A doggy detail was walking famously.",
]
model.predict(
    inputs,
    sequence_length={"inputs": 32},
    batch_size=2,
    output_file="/tmp/hft5/example_predictions.txt",
)
```

Sources: [t5/models/hf_model.py:25-78]()

## Implementation Notes

- The HfPyTorchModel implementation bridges the gap between the T5 task/mixture framework and Hugging Face's PyTorch T5 implementation.
- Unlike the primary MtfModel implementation, this version doesn't support distributed training on TPUs.
- While intended to be functionally equivalent to the MtfModel, there may be subtle implementation differences that could lead to different results.
- The implementation lazily imports the transformers library to avoid creating a TensorFlow graph at import time.

Sources: [t5/models/hf_model.py:15-22](), [t5/models/hf_model.py:193-196]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/evaluation/metrics.py](t5/evaluation/metrics.py)
- [t5/evaluation/metrics_test.py](t5/evaluation/metrics_test.py)
- [t5/evaluation/scoring_test.py](t5/evaluation/scoring_test.py)
- [t5/evaluation/testdata/expected_bootstrap_results.json](t5/evaluation/testdata/expected_bootstrap_results.json)
- [t5/evaluation/testdata/prediction_large.txt](t5/evaluation/testdata/prediction_large.txt)
- [t5/evaluation/testdata/target_large.txt](t5/evaluation/testdata/target_large.txt)

</details>



The `t5.evaluation.metrics` module provides a comprehensive set of functions for quantitatively measuring the performance of T5 models across various NLP tasks. These metrics are critical components of the evaluation pipeline, allowing researchers and developers to assess model quality by comparing generated outputs against ground truth targets.

For information about evaluation utilities and result processing, see [Evaluation Utilities](#4.2). For specialized question answering evaluation methods, see [Question Answering Evaluation](#4.3).

Sources: [t5/evaluation/metrics.py:15-22]()

## Metrics System Architecture

Evaluation metrics in T5 operate within a structured pipeline where model outputs are compared against reference targets to produce quantitative performance measurements.

```mermaid
flowchart TD
    ModelPredictions["Model Predictions"] --> Postprocessors["Postprocessors (optional)"]
    TargetValues["Ground Truth Targets"] --> Postprocessors
    Postprocessors --> MetricFunctions["Metric Functions"]
    MetricFunctions --> EvaluationResults["Evaluation Results Dictionary"]
    
    subgraph core [Core Metric Interface]
        direction LR
        Targets["targets: list"] --> MetricFn["metric_fn()"]
        Predictions["predictions: list"] --> MetricFn
        MetricFn --> ResultDict["dict: {metric_name: value}"]
    end
```

All metric functions in the module follow a consistent interface pattern: they accept a list of targets (ground truth) and a list of predictions (model outputs) and return a dictionary mapping metric names to their computed values. This consistency enables easy interchangeability of metrics and simple integration with the broader T5 evaluation system.

Sources: [t5/evaluation/metrics.py:15-22]()

## Metric Categories

The T5 evaluation metrics are organized by NLP task type, with specialized functions designed for each category of evaluation need.

```mermaid
graph TD
    subgraph "Metric Functions by Task"
        subgraph "Text Generation"
            BLEU["bleu()"] --> BLEU_Val["BLEU score"]
            ROUGE["rouge()"] --> ROUGE_Val["ROUGE1, ROUGE2, ROUGEL scores<br>(with bootstrap confidence)"]
            ROUGE_MEAN["rouge_mean()"] --> ROUGE_MEAN_Val["ROUGE1, ROUGE2, ROUGEL scores<br>(deterministic)"]
        end
        
        subgraph "Question Answering"
            SQUAD["squad()"] --> SQUAD_Val["Exact Match, F1 score"]
            SPAN_SQUAD["span_squad()"] --> SPAN_SQUAD_Val["EM, F1 for span predictions"]
            TRIVIA_QA["trivia_qa()"] --> TRIVIA_QA_Val["EM, F1 with TriviaQA normalization"]
            COQA_F1["coqa_f1()"] --> COQA_F1_Val["F1 for conversational QA"]
        end
        
        subgraph "Classification"
            ACCURACY["accuracy()"] --> ACCURACY_Val["Classification accuracy"]
            SEQ_ACCURACY["sequence_accuracy()"] --> SEQ_ACCURACY_Val["Exact sequence match percentage"]
            F1["f1_score_with_invalid()"] --> F1_Val["Binary F1 score"]
            MULTI_F1["mean_multiclass_f1()"] --> MULTI_F1_Val["Average F1 across classes"]
            AUC["auc()"] --> AUC_Val["ROC-AUC and PR-AUC"]
        end
        
        subgraph "Regression"
            PEARSON["pearson_corrcoef()"] --> PEARSON_Val["Pearson correlation"]
            SPEARMAN["spearman_corrcoef()"] --> SPEARMAN_Val["Spearman correlation"]
        end
        
        subgraph "Specialized"
            RANK_CLS["rank_classification()"] --> RANK_CLS_Val["Metrics for rank-based classification"]
            EDIT_DIST["edit_distance()"] --> EDIT_DIST_Val["Word-level edit distance"]
            MULTIRC["multirc_f1_over_all_answers()"] --> MULTIRC_Val["F1 for MultiRC dataset"]
        end
    end
```

Sources: [t5/evaluation/metrics.py:48-779]()

## Text Generation Metrics

Text generation metrics evaluate how closely the model's generated text matches reference texts, commonly used for tasks like translation, summarization, and paraphrasing.

### BLEU

The `bleu()` function computes BLEU (Bilingual Evaluation Understudy) scores which measure n-gram precision between generated and reference texts, with a penalty for short outputs.

```python
metrics.bleu(targets=["reference sentence"], predictions=["generated sentence"])
# Returns: {"bleu": score_value}
```

Sources: [t5/evaluation/metrics.py:48-73]()

### ROUGE

The `rouge()` function computes ROUGE (Recall-Oriented Understudy for Gisting Evaluation) scores, which measure overlap between generated and reference texts, primarily used for summarization evaluation.

```python
metrics.rouge(
    targets=["reference summary"], 
    predictions=["generated summary"],
    score_keys=("rouge1", "rouge2", "rougeLsum")
)
# Returns: {"rouge1": score1, "rouge2": score2, "rougeLsum": score3}
```

The `rouge_mean()` function provides a deterministic version that doesn't use bootstrap sampling.

Sources: [t5/evaluation/metrics.py:83-154]()

## Question Answering Metrics

These metrics evaluate the ability of models to correctly answer questions, typically measuring exact match and token-level F1 scores.

### SQuAD

The `squad()` function computes exact match and F1 scores for question answering, based on the Stanford Question Answering Dataset methodology.

```python
metrics.squad(
    targets=[["first possible answer", "alternative answer"]], 
    predictions=["model's answer"]
)
# Returns: {"em": exact_match_score, "f1": f1_score}
```

The `span_squad()` variant handles span-based answers where the model predicts the start and end positions in a context.

Sources: [t5/evaluation/metrics.py:157-200](), [t5/evaluation/metrics.py:203-215]()

### TriviaQA and CoQA

The `trivia_qa()` and `coqa_f1()` functions implement specialized metrics for these particular question answering datasets, with appropriate text normalization and scoring methods.

Sources: [t5/evaluation/metrics.py:218-230](), [t5/evaluation/metrics.py:633-692]()

## Classification Metrics

Classification metrics evaluate the model's ability to correctly classify inputs into categories.

### Accuracy and F1

Basic classification metrics include:

- `accuracy()`: Percentage of correct classifications
- `sequence_accuracy()`: Accuracy requiring exact matches for entire sequences
- `f1_score_with_invalid()`: F1 score for binary classification, handling invalid predictions
- `mean_multiclass_f1()`: Average F1 score across multiple classes

```python
metrics.accuracy([0, 1, 0, 1], [0, 1, 1, 0])
# Returns: {"accuracy": 50.0}
```

Sources: [t5/evaluation/metrics.py:233-252](), [t5/evaluation/metrics.py:267-300]()

### AUC Metrics

The `auc()` function computes Area Under Curve metrics for the ROC and Precision-Recall curves, useful for evaluating binary classifiers that output probabilities or scores.

Sources: [t5/evaluation/metrics.py:393-438]()

## Regression Metrics

Regression metrics evaluate the correlation between predicted and target values.

### Correlation Coefficients

Two key correlation metrics are provided:

- `pearson_corrcoef()`: Pearson correlation coefficient (linear relationship)
- `spearman_corrcoef()`: Spearman correlation coefficient (monotonic relationship)

```python
metrics.pearson_corrcoef([1, 2, 3, 4], [0, 2, 4, 6])
# Returns: {"pearson_corrcoef": 100.0}
```

Sources: [t5/evaluation/metrics.py:255-264]()

## Specialized Metrics

Specialized metrics handle specific evaluation scenarios that don't fit into standard categories.

### Rank Classification

The `rank_classification()` function computes metrics for classification based on log likelihood ranking, useful when the model scores multiple possible labels.

Sources: [t5/evaluation/metrics.py:470-630]()

### Edit Distance

The `edit_distance()` function calculates word-level edit distance between targets and predictions, capturing how many word insertions, deletions, or substitutions are needed.

Sources: [t5/evaluation/metrics.py:695-713]()

## Metric Utility Functions

The module provides several utility functions that enhance or transform basic metrics for specialized use cases.

| Utility Function | Purpose | Use Case |
|------------------|---------|----------|
| `deduplicate_metric()` | Ensures only unique examples are counted | Tasks with duplicate examples |
| `mean_group_metric()` | Averages metric results across groups | Group-wise evaluation |
| `sklearn_metrics_wrapper()` | Adapts scikit-learn metrics for T5 | Using additional sklearn metrics |

```python
# Example: Create a deduplicated version of the accuracy metric
dedup_accuracy = metrics.deduplicate_metric(metrics.accuracy)

# Example: Create a group-averaged version of the F1 metric
avg_f1 = metrics.mean_group_metric(metrics.f1_score_with_invalid)
```

Sources: [t5/evaluation/metrics.py:302-370](), [t5/evaluation/metrics.py:441-467]()

## ShardedSquad for Distributed Evaluation

For large-scale evaluation of SQuAD-style question answering tasks, T5 provides the `ShardedSquad` class which implements the `seqio.metrics.Metric` interface for distributed evaluation.

```mermaid
flowchart TD
    Inputs["Evaluation Inputs"] --> ModelOutputs["Model Outputs"]
    ModelOutputs --> ShardedSquad["ShardedSquad.from_model_output()"]
    ShardedSquad --> LocalMetric["Local Metric Instance"]
    
    subgraph "Distributed Computation"
        LocalMetric --> |"merge()"| MergedMetric["Merged Metric Results"]
        MergedMetric --> |"compute()"| FinalResults["Final Metric Values"]
    end
```

This class computes exact match and F1 scores for question answering while efficiently handling distributed computation across multiple devices or hosts.

Sources: [t5/evaluation/metrics.py:716-778]()

## Using Metrics in T5

Metrics are typically used in two main contexts within the T5 framework:

### In Task Definitions

```python
from t5.data import TaskRegistry
from t5.evaluation import metrics

TaskRegistry.add(
    "my_translation_task",
    dataset_fn=translation_dataset_fn,
    splits=["train", "validation"],
    text_preprocessor=translation_preprocessor,
    metric_fns=[metrics.bleu, metrics.rouge]  # Multiple metrics can be specified
)
```

### In Standalone Evaluation Scripts

```python
from t5.evaluation import metrics

targets = ["The cat sat on the mat.", "It was raining outside."]
predictions = ["The cat was sitting on the mat.", "Rain was falling outside."]

bleu_results = metrics.bleu(targets, predictions)
rouge_results = metrics.rouge(targets, predictions)

print(f"BLEU score: {bleu_results['bleu']}")
print(f"ROUGE-1 score: {rouge_results['rouge1']}")
```

## Creating Custom Metrics

Custom metrics can be created by following the standard interface pattern:

```python
def my_custom_metric(targets, predictions):
    # Compute some measurement between targets and predictions
    score = compute_score(targets, predictions)
    return {"my_metric_name": score}

# Use like any other metric
TaskRegistry.add(
    "my_task",
    dataset_fn=dataset_fn,
    metric_fns=[my_custom_metric]
)
```

For more complex metrics, you can use the utility functions to add functionality:

```python
# Create a grouped version of your metric
grouped_metric = metrics.mean_group_metric(my_custom_metric)

# Create a deduplicated version
deduped_metric = metrics.deduplicate_metric(my_custom_metric)
```

Sources: [t5/evaluation/metrics.py:15-22]()

## Summary Table of Metrics

| Metric Function | Returns | Primary Use Case |
|-----------------|---------|------------------|
| `bleu()` | `{"bleu": float}` | Machine translation |
| `rouge()`/`rouge_mean()` | `{"rouge1": float, "rouge2": float, "rougeLsum": float}` | Summarization |
| `squad()`/`span_squad()` | `{"em": float, "f1": float}` | Question answering |
| `trivia_qa()` | `{"em": float, "f1": float}` | TriviaQA question answering |
| `coqa_f1()` | `{"f1": float}` | Conversational question answering |
| `accuracy()` | `{"accuracy": float}` | Classification |
| `sequence_accuracy()` | `{"sequence_accuracy": float}` | Exact sequence matching |
| `f1_score_with_invalid()` | `{"f1": float}` | Binary classification |
| `mean_multiclass_f1()` | `{"mean_Nclass_f1": float}` | Multiclass classification |
| `auc()`/`score_auc()` | `{"auc-roc": float, "auc-pr": float}` | Binary classification with scores |
| `pearson_corrcoef()` | `{"pearson_corrcoef": float}` | Regression/correlation |
| `spearman_corrcoef()` | `{"spearman_corrcoef": float}` | Rank correlation |
| `rank_classification()` | `{"accuracy": float, "f1": float, ...}` | Classification with rankings |
| `edit_distance()` | `{"min_edit": float, "max_edit": float, ...}` | Text similarity |

Sources: [t5/evaluation/metrics.py:48-778]()

---

# Page: Evaluation Utilities

# Evaluation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/evaluation/eval_utils.py](t5/evaluation/eval_utils.py)
- [t5/evaluation/eval_utils_test.py](t5/evaluation/eval_utils_test.py)
- [t5/models/utils.py](t5/models/utils.py)
- [t5/seqio/__init__.py](t5/seqio/__init__.py)

</details>



## Overview

The Evaluation Utilities module provides tools for processing, analyzing, and reporting evaluation results in the T5 (Text-to-Text Transfer Transformer) framework. These utilities primarily handle offline evaluation by parsing TensorBoard event files, managing metrics, and generating reports from evaluation runs.

For information about the specific evaluation metrics used in T5, see [Evaluation Metrics](#4.1). For specialized evaluation tools for question answering tasks, see [Question Answering Evaluation](#4.3).

Sources: [t5/evaluation/eval_utils.py:15-16]()

## Architecture Overview

The evaluation utilities serve as a critical post-processing layer in the T5 evaluation pipeline, sitting between the raw evaluation results and the final analysis.

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        ModelGen["Model Predictions"] --> TBEvents["TensorBoard Events"]
        TBEvents --> EventParsing["Event Parsing\n(parse_events_files)"]
        EventParsing --> MetricFiltering["Metric Filtering\n(get_eval_metric_values)"]
        MetricFiltering --> DataFrame["Pandas DataFrame\n(scores_to_df)"]
        DataFrame --> MetricAnalysis["Metric Analysis\n(metric_group_max)"]
        DataFrame --> AverageComputation["Average Computation\n(compute_avg_glue)"]
        MetricAnalysis --> Reporting["Reporting\n(log_csv)"]
        AverageComputation --> Reporting
    end
```

Sources: [t5/evaluation/eval_utils.py:27-263]()

## Core Components

### The `Metric` Class

The foundation of the evaluation utilities is the `Metric` class, which represents a single evaluation metric with a name and an optional group.

```mermaid
classDiagram
    class Metric {
        +name: string
        +group: string
        +__init__(name, group=None)
    }
```

The `group` property enables aggregating related metrics (e.g., grouping F1 and accuracy metrics for the same task).

Sources: [t5/evaluation/eval_utils.py:27-32]()

### Predefined Metrics

The module provides a comprehensive set of predefined metrics in the `METRIC_NAMES` OrderedDict, mapping TensorBoard tags to user-friendly metric names.

| Category | Examples |
|----------|----------|
| GLUE Benchmark | CoLA, SST-2, MRPC, STSB, QQP, MNLI, QNLI, RTE |
| SuperGLUE Benchmark | BoolQ, CB, CoPA, MultiRC, ReCoRD, RTE, WiC, WSC |
| Text Generation | CNN/DM (ROUGE scores) |
| Question Answering | SQuAD (EM, F1) |
| Translation | WMT En-De, WMT En-Fr, WMT En-Ro |

Sources: [t5/evaluation/eval_utils.py:33-76]()

## Event Parsing

### TensorBoard Event Processing

The evaluation utilities primarily work with TensorBoard event files, which contain the evaluation metrics computed during model evaluation.

```mermaid
flowchart LR
    subgraph "TensorBoard Event Processing"
        EventsFile["Events Files"] --> EventParser["parse_events_files"]
        EventParser --> EventDict["Events Dictionary\n{tag → [(step, value)]"}]
        EventDict --> MetricFilter["get_eval_metric_values"]
        MetricFilter --> EvalMetrics["Filtered Eval Metrics"]
    end
```

The `parse_events_files` function extracts metrics from TensorBoard events files, handling both standard TensorFlow events and those generated by SeqIO evaluators.

Sources: [t5/evaluation/eval_utils.py:81-114](), [t5/evaluation/eval_utils_test.py:30-75]()

### Metric Filtering

The `get_eval_metric_values` function filters TensorBoard events to include only evaluation metrics, extracting task names and metric names from event tags.

Sources: [t5/evaluation/eval_utils.py:117-136](), [t5/evaluation/eval_utils_test.py:77-106]()

## Result Processing

### Converting to DataFrames

Evaluation results are converted to pandas DataFrames for easier analysis and reporting using the `scores_to_df` function.

```mermaid
flowchart TD
    subgraph "Result Processing"
        ScoresDict["Scores Dictionary\n{tag → [(step, value)]}"] --> ScoresToDF["scores_to_df"]
        ScoresToDF --> DataFrame["Pandas DataFrame"]
        DataFrame --> SortColumns["sort_columns"]
        DataFrame --> ComputeAvg["compute_avg_glue"]
        DataFrame --> MetricGroupMax["metric_group_max"]
        SortColumns --> SortedDF["Sorted DataFrame"]
        ComputeAvg --> AvgDF["DataFrame with Averages"]
        MetricGroupMax --> MaxMetrics["Maximum Metrics"]
        SortedDF --> LogCSV["log_csv"]
        AvgDF --> LogCSV
        MaxMetrics --> LogCSV
        LogCSV --> CSV["CSV Output"]
    end
```

The DataFrame structure makes it easy to analyze metrics across different evaluation steps.

Sources: [t5/evaluation/eval_utils.py:185-222]()

### Benchmark Averages

For GLUE and SuperGLUE benchmarks, the `compute_avg_glue` function calculates average scores across all tasks in the benchmark.

Sources: [t5/evaluation/eval_utils.py:147-182](), [t5/evaluation/eval_utils_test.py:108-140]()

### Finding Best Checkpoints

The `metric_group_max` function identifies the checkpoint step that achieves the highest mean value for each metric group, which is useful for selecting the best model checkpoint.

Sources: [t5/evaluation/eval_utils.py:225-247](), [t5/evaluation/eval_utils_test.py:141-160]()

### Reporting Results

The `log_csv` function logs scores in a CSV format that can be easily copied into spreadsheets, and optionally writes results to a file.

Sources: [t5/evaluation/eval_utils.py:250-262](), [t5/evaluation/eval_utils_test.py:161-182]()

## Integration with Model Evaluation

The evaluation utilities integrate with the model evaluation process through the `run_eval` function in the models module.

```mermaid
flowchart TD
    subgraph "Model Evaluation Integration"
        RunEval["run_eval"] --> GetVocab["get_vocabulary"]
        RunEval --> GetTasks["get_subtasks"]
        RunEval --> GetTargets["get_targets_and_examples"]
        GetTargets --> CachedTargets["Cached Targets"]
        GetTargets --> CachedDatasets["Cached Datasets"]
        RunEval --> |"for each checkpoint"| PredictFn["predict_or_score_fn"]
        PredictFn --> Predictions["Model Predictions"]
        Predictions --> PostProcess["Postprocess"]
        PostProcess --> MetricFns["Metric Functions"]
        MetricFns --> TBSummary["TensorBoard Summary"]
        TBSummary --> EventsFiles["Events Files"]
        EventsFiles --> |"read by"| EvalUtils["Evaluation Utilities"]
    end
```

This integration enables a seamless workflow from model evaluation to result analysis.

Sources: [t5/models/utils.py:321-455]()

## Example Usage

### Basic Workflow

The typical workflow for using the evaluation utilities involves:

1. Running model evaluation, which generates TensorBoard event files
2. Parsing the event files with `parse_events_files`
3. Filtering evaluation metrics with `get_eval_metric_values`
4. Converting scores to a DataFrame with `scores_to_df`
5. Computing aggregate metrics with `compute_avg_glue`
6. Finding best checkpoints with `metric_group_max`
7. Reporting results with `log_csv`

### Code Example

Here's a simplified example of how to use the evaluation utilities to analyze results from a completed evaluation:

```python
# Parse TensorBoard events
events = eval_utils.parse_events_files("/path/to/tb/summary/dir")

# Filter evaluation metrics
eval_metrics = eval_utils.get_eval_metric_values(events)

# Convert to DataFrame
df = eval_utils.scores_to_df(eval_metrics)

# Compute benchmark averages
df = eval_utils.compute_avg_glue(df)

# Find best checkpoints
metric_max, metric_max_step = eval_utils.metric_group_max(df)

# Report results
eval_utils.log_csv(df, output_file="/path/to/output.csv")
```

## Additional Features

### SeqIO Support

The evaluation utilities support both traditional TensorFlow evaluation metrics and those generated by SeqIO evaluators, providing flexibility in evaluation approaches.

Sources: [t5/evaluation/eval_utils.py:100-110](), [t5/evaluation/eval_utils_test.py:55-75]()

### Target and Example Management

The `write_targets_and_examples` function saves plaintext targets and inputs to a summary directory, facilitating manual inspection of model inputs and expected outputs.

Sources: [t5/models/utils.py:77-106]()

### Checkpoint Handling

The utilities work with checkpoints at specific steps or ranges of steps, enabling fine-grained analysis of model performance throughout training.

Sources: [t5/models/utils.py:155-228]()

## Conclusion

The Evaluation Utilities module provides a comprehensive set of tools for processing and analyzing evaluation results in the T5 framework. By integrating with TensorBoard and providing functions for metric management, result processing, and reporting, these utilities enable researchers to effectively evaluate and compare model performance across different tasks and benchmarks.

---

# Page: Question Answering Evaluation

# Question Answering Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/evaluation/qa_utils.py](t5/evaluation/qa_utils.py)
- [t5/evaluation/qa_utils_test.py](t5/evaluation/qa_utils_test.py)
- [t5/evaluation/test_utils.py](t5/evaluation/test_utils.py)

</details>



## Introduction

This document describes the Question Answering (QA) evaluation system in the T5 framework. The system provides specialized utilities for assessing model performance on question answering tasks through standardized metrics. It is designed to match the results produced by the official evaluation scripts for popular QA datasets such as SQuAD (v1.1) and TriviaQA (v1.0).

For general evaluation metrics and utilities, see [Evaluation Metrics](#4.1) and [Evaluation Utilities](#4.2).

```mermaid
flowchart LR
    subgraph "QA Evaluation Workflow"
        Input["Raw Predictions & References"] --> Normalization["Text Normalization"]
        Normalization --> MetricCalc["Metric Calculation"]
        MetricCalc --> Results["Evaluation Results\n(EM & F1 Scores)"]
    end
```

Sources: [t5/evaluation/qa_utils.py:15-20]()

## Normalization Functions

Before calculating metrics, answer strings must be normalized to ensure fair comparison. The QA evaluation system provides dataset-specific normalization functions.

### Core Normalization Process

All normalization functions perform the following operations:
1. Convert text to lowercase
2. Remove or replace punctuation (varies by dataset)
3. Remove articles ("a", "an", "the")
4. Normalize whitespace

```mermaid
flowchart TD
    subgraph "Normalization Process"
        Input["Raw Answer Text"] --> Lowercase["Convert to lowercase"]
        Lowercase --> Punctuation["Handle punctuation"]
        Punctuation --> Articles["Remove articles"]
        Articles --> Whitespace["Fix whitespace"]
        Whitespace --> Output["Normalized Text"]
    end

    subgraph "Dataset-Specific Functions"
        SQuAD["normalize_squad()"] -->|"removes punctuation"| Base["_normalize_answer()"]
        TriviaQA["normalize_trivia_qa()"] -->|"replaces punctuation with spaces"| Base
    end
```

Sources: [t5/evaluation/qa_utils.py:28-57]()

### Dataset-Specific Normalization

The system provides two specialized normalization functions:

1. **SQuAD Normalization**: `normalize_squad(answer)`
   - Completely removes punctuation
   - Example: "`Needs\tA_LOT of the 'normalization'.`" → "needs alot of normalization"

2. **TriviaQA Normalization**: `normalize_trivia_qa(answer)`
   - Replaces punctuation with spaces
   - Example: "`Needs\tA_LOT of the 'normalization'.`" → "needs lot of normalization"

Sources: [t5/evaluation/qa_utils.py:49-57](), [t5/evaluation/qa_utils_test.py:23-42]()

## QA Metrics

The QA evaluation system calculates two primary metrics that are standard in QA evaluation:

### Exact Match (EM)

The Exact Match score indicates whether the predicted answer exactly matches any of the ground truth answers after normalization.

- Binary score (1 for match, 0 for no match)
- For examples with multiple acceptable answers, counts as correct if the prediction matches any ground truth
- Final score is the average across all examples, multiplied by 100 (percentage)

### F1 Score

The F1 score measures the token-level overlap between the prediction and ground truth.

- Tokenization: Split text by whitespace
- Precision: (Number of tokens in both prediction and ground truth) / (Number of tokens in prediction)
- Recall: (Number of tokens in both prediction and ground truth) / (Number of tokens in ground truth)
- F1 = 2 * (precision * recall) / (precision + recall)
- For examples with multiple ground truths, the maximum F1 across all ground truths is used
- Final score is the average F1 across all examples, multiplied by 100 (percentage)

```mermaid
flowchart LR
    subgraph "F1 Score Calculation"
        Prediction["Prediction Tokens"] --> CommonTokens["Common Tokens"]
        GroundTruth["Ground Truth Tokens"] --> CommonTokens
        
        CommonTokens --> Precision["Precision\nCommon/Prediction"]
        CommonTokens --> Recall["Recall\nCommon/Ground Truth"]
        
        Precision --> F1["F1 Score\n2*(P*R)/(P+R)"]
        Recall --> F1
    end
```

Sources: [t5/evaluation/qa_utils.py:67-83]()

## Main API: qa_metrics Function

The primary function for calculating QA metrics is `qa_metrics(targets, predictions)`.

### Inputs

- `targets`: List of lists, where each inner list contains all acceptable answers for a question
- `predictions`: List of predicted answers (one per question)

### Outputs

- Dictionary with two keys:
  - `em`: Exact match score (percentage)
  - `f1`: F1 score (percentage)

```mermaid
flowchart TD
    subgraph "qa_metrics Function"
        Input["Inputs:\n- targets: List[List[str]]\n- predictions: List[str]"] 
        
        Validate["Validate input lengths match"]
        
        EMCalc["Calculate EM Score:\n_metric_max_over_ground_truths(_exact_match_score, ...)"]
        F1Calc["Calculate F1 Score:\n_metric_max_over_ground_truths(_f1_score, ...)"]
        
        Average["Average across examples\nand multiply by 100"]
        
        Output["Output:\n{\"em\": float, \"f1\": float}"]
        
        Input --> Validate
        Validate --> EMCalc
        Validate --> F1Calc
        EMCalc --> Average
        F1Calc --> Average
        Average --> Output
    end
```

Sources: [t5/evaluation/qa_utils.py:86-101]()

## Integration with T5 Evaluation System

The QA evaluation utilities fit into the broader T5 evaluation framework, providing specialized metrics for question answering tasks.

```mermaid
graph TD
    subgraph "T5 System Architecture"
        TaskDef["Task Definition"] --> |"specifies metrics"| Metrics["Evaluation Metrics"]
        ModelOutput["Model Prediction"] --> Evaluation["Evaluation"]
        RefOutput["Reference Output"] --> Evaluation
        Evaluation --> |"uses"| QAUtils["qa_utils Module"]
        QAUtils --> QAMetrics["QA Metrics\n(EM & F1)"]
        Metrics --> |"includes"| QAMetrics
    end
```

Sources: [t5/evaluation/qa_utils.py:15-20]()

## Usage Examples

### Basic Usage

This example demonstrates calculating QA metrics for a set of predictions and references:

```python
from t5.evaluation import qa_utils

# Ground truth answers - each question can have multiple acceptable answers
targets = [
    ["big moose", "hippo"],     # Question 1
    ["correct1"],               # Question 2
    ["correct2.1", "correct2.2"] # Question 3
]

# Model predictions (one prediction per question)
predictions = [
    "a big moose'",  # Prediction for question 1
    "wrong",         # Prediction for question 2
    "correct2.2"     # Prediction for question 3
]

# Calculate metrics
results = qa_utils.qa_metrics(targets, predictions)
# Returns: {"em": 25.0, "f1": 35.0}
```

### With Normalization

For proper evaluation, answers should be normalized using the appropriate function:

```python
from t5.evaluation import qa_utils

# Normalize ground truth answers
normalized_targets = [
    [qa_utils.normalize_squad(answer) for answer in answers] 
    for answers in targets
]

# Normalize predictions
normalized_predictions = [
    qa_utils.normalize_squad(prediction) 
    for prediction in predictions
]

# Calculate metrics with normalized text
results = qa_utils.qa_metrics(normalized_targets, normalized_predictions)
```

## Implementation Details

The QA evaluation metrics are implemented in the `qa_utils.py` file in the T5 evaluation module. Key functions include:

| Function | Purpose |
|---|---|
| `_normalize_answer()` | Core normalization logic used by dataset-specific functions |
| `normalize_squad()` | SQuAD-specific text normalization |
| `normalize_trivia_qa()` | TriviaQA-specific text normalization |
| `_exact_match_score()` | Calculates exact match between two strings |
| `_f1_score()` | Calculates token-level F1 score between two strings |
| `_metric_max_over_ground_truths()` | Gets maximum metric score across all ground truths |
| `qa_metrics()` | Main function for calculating QA evaluation metrics |

Sources: [t5/evaluation/qa_utils.py:15-101]()

---

# Page: GLUE Submission Preparation

# GLUE Submission Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/scripts/parse_tb.py](t5/scripts/parse_tb.py)
- [t5/scripts/prepare_glue_submission.py](t5/scripts/prepare_glue_submission.py)
- [t5/scripts/transform_checkpoints.py](t5/scripts/transform_checkpoints.py)

</details>



## Purpose and Scope

This document explains how to prepare submissions for the GLUE (General Language Understanding Evaluation) and SuperGLUE benchmarks using the T5 framework. It covers the process of transforming raw model predictions into the proper format required by the GLUE and SuperGLUE leaderboard submission systems.

For information about general evaluation of T5 models, see [Evaluation System](#4), and for metrics used in evaluation, see [Evaluation Metrics](#4.1).

## Overview of GLUE Submission Workflow

The GLUE submission preparation process involves three main steps:

1. **Generate predictions** on the test split using a trained T5 model
2. **Format predictions** into the required submission format using the prepare_glue_submission script
3. **Submit the formatted file** to the GLUE/SuperGLUE leaderboard

```mermaid
flowchart LR
    subgraph "Step 1: Generate Predictions"
        TrainedModel["Trained T5 Model"] --> RunEval["Run Evaluation on Test Split"]
        RunEval --> RawPredictions["Raw Prediction File\n(line-by-line text)"]
    end
    
    subgraph "Step 2: Format Predictions"
        RawPredictions --> PrepareGlueScript["prepare_glue_submission.py"]
        TaskInfo["Task Information\n(task name, tfds_name)"] --> PrepareGlueScript
        PrepareGlueScript --> FormattedSubmission["Formatted Submission File\n(.tsv or .jsonl)"]
    end
    
    subgraph "Step 3: Submit to Leaderboard"
        FormattedSubmission --> LeaderboardSubmission["GLUE/SuperGLUE\nLeaderboard Submission"]
    end
```

Sources: [t5/scripts/prepare_glue_submission.py:15-25]()

## The prepare_glue_submission.py Script

The primary tool for preparing GLUE/SuperGLUE submissions is the `prepare_glue_submission.py` script. This script takes the raw predictions from your T5 model and converts them into the format required for leaderboard submission.

### Script Requirements

Before using the script, you need:

1. A file containing predictions generated by running the T5 model in evaluation mode on the test split
2. The T5 task name corresponding to the benchmark
3. The TFDS (TensorFlow Datasets) name for the benchmark task

### Command Line Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--predictions_file` | Path to the model predictions | `--predictions_file=/path/to/predictions.txt` |
| `--task` | T5 task name for this benchmark | `--task=glue_mnli_v002` |
| `--tfds_name` | Short name of TFDS (e.g., 'cb', 'mnli_matched') | `--tfds_name=mnli_matched` |
| `--out_dir` | Directory to write the output file | `--out_dir=/path/to/output` |
| `--split` | Data split (default: "test") | `--split=test` |
| `--super` | Whether to make SuperGLUE-style file (default: False) | `--super=True` |
| `--cached` | Whether to use cached dataset (default: True) | `--cached=True` |
| `--additional_task_cache_dirs` | Dirs with cached tasks (list) | `--additional_task_cache_dirs=/path/to/cache` |

Sources: [t5/scripts/prepare_glue_submission.py:40-49]()

### Task Name Mappings

The script maps TFDS short names to the file names required by the GLUE/SuperGLUE submission system:

```mermaid
flowchart LR
    subgraph "TFDS Names"
        cola["cola"]
        sst2["sst2"]
        mrpc["mrpc"]
        qqp["qqp"]
        stsb["stsb"]
        mnli_matched["mnli_matched"]
        mnli_mismatched["mnli_mismatched"]
        qnli["qnli"]
        rte["rte"]
        wnli["wnli"]
        boolq["boolq"]
        cb["cb"]
        copa["copa"]
        multirc["multirc"]
        record["record"]
        wic["wic"]
        wsc["wsc"]
    end
    
    subgraph "Submission File Names"
        CoLA["CoLA.tsv/jsonl"]
        SST2["SST-2.tsv/jsonl"]
        MRPC["MRPC.tsv/jsonl"]
        QQP["QQP.tsv/jsonl"]
        STSB["STS-B.tsv/jsonl"]
        MNLIm["MNLI-m.tsv/jsonl"]
        MNLImm["MNLI-mm.tsv/jsonl"]
        QNLI["QNLI.tsv/jsonl"]
        RTE["RTE.tsv/jsonl"]
        WNLI["WNLI.tsv/jsonl"]
        BoolQ["BoolQ.jsonl"]
        CB["CB.jsonl"]
        COPA["COPA.jsonl"]
        MultiRC["MultiRC.jsonl"]
        ReCoRD["ReCoRD.jsonl"]
        WiC["WiC.jsonl"]
        WSC["WSC.jsonl"]
    end
    
    cola --> CoLA
    sst2 --> SST2
    mrpc --> MRPC
    qqp --> QQP
    stsb --> STSB
    mnli_matched --> MNLIm
    mnli_mismatched --> MNLImm
    qnli --> QNLI
    rte --> RTE
    wnli --> WNLI
    boolq --> BoolQ
    cb --> CB
    copa --> COPA
    multirc --> MultiRC
    record --> ReCoRD
    wic --> WiC
    wsc --> WSC
```

Sources: [t5/scripts/prepare_glue_submission.py:51-71]()

## Prediction Processing

The script processes predictions differently based on the task type:

### Text-Based vs. Integer-Based Predictions

For some tasks, predictions are text labels that need to be converted to the appropriate format:

1. **Text-Based Tasks** (cb, rte, mnli_matched, mnli_mismatched, qnli, etc.):
   - Model predictions are mapped to the corresponding label classes from the TFDS config
   
2. **Boolean Tasks** (boolq, wic, wsc):
   - Integer predictions (0/1) are converted to text labels ("false"/"true" or "False"/"True")
   
3. **Record Task**:
   - Uses raw string predictions without Python code string evaluation
   
4. **Other Tasks**:
   - Predictions are evaluated as Python code strings using `ast.literal_eval()`

```mermaid
flowchart TD
    RawPredictions["Raw Predictions\n(line-by-line text)"] --> ParsePredictions["Parse Predictions"]
    
    ParsePredictions --> IsRecord{"Is ReCoRD Task?"}
    IsRecord -- "Yes" --> RawStrings["Use Raw Strings"]
    IsRecord -- "No" --> LiteralEval["ast.literal_eval()"]
    
    LiteralEval --> TaskType{"Task Type"}
    
    TaskType -- "Text-Based\n(MNLI, RTE, etc.)" --> TextConversion["Convert to Label Classes\nfrom TFDS Config"]
    TaskType -- "Boolean\n(BoolQ, WiC, WSC)" --> BoolConversion["Convert Integers to\nText Labels (true/false)"]
    TaskType -- "MultiRC" --> MultiRCProcess["Special MultiRC\nJSON Processing"]
    TaskType -- "Other" --> NoConversion["No Further Conversion"]
    
    RawStrings --> OutputFormat{"Output Format"}
    TextConversion --> OutputFormat
    BoolConversion --> OutputFormat
    MultiRCProcess --> JsonlFile["Write .jsonl File"]
    NoConversion --> OutputFormat
    
    OutputFormat -- "SuperGLUE" --> JsonlFile
    OutputFormat -- "GLUE" --> TsvFile["Write .tsv File"]
```

Sources: [t5/scripts/prepare_glue_submission.py:92-109](), [t5/scripts/prepare_glue_submission.py:145-157]()

### Special Case: MultiRC

MultiRC requires special handling due to its nested structure:

1. The script creates a mapping from paragraph and question indices to answers
2. For each paragraph:
   - It collects all questions and their answers
   - It formats them according to the required JSON structure
3. The output is written as a JSONL file with each line containing a paragraph entry

Sources: [t5/scripts/prepare_glue_submission.py:110-126]()

## Usage Examples

### Example 1: GLUE MNLI Task

```bash
python -m t5.scripts.prepare_glue_submission \
  --predictions_file=/path/to/mnli_predictions.txt \
  --task=glue_mnli_v002 \
  --tfds_name=mnli_matched \
  --out_dir=/path/to/output \
  --split=test \
  --super=False
```

This command will generate a file named `MNLI-m.tsv` in the specified output directory.

### Example 2: SuperGLUE BoolQ Task

```bash
python -m t5.scripts.prepare_glue_submission \
  --predictions_file=/path/to/boolq_predictions.txt \
  --task=super_glue_boolq_v102 \
  --tfds_name=boolq \
  --out_dir=/path/to/output \
  --split=test \
  --super=True
```

This command will generate a file named `BoolQ.jsonl` in the specified output directory.

## Output File Formats

### GLUE Format (TSV)

GLUE submissions use TSV files with two columns:
- `index`: The example index
- `prediction`: The predicted label

Example:
```
index	prediction
0	entailment
1	contradiction
2	neutral
...
```

### SuperGLUE Format (JSONL)

SuperGLUE submissions use JSONL files, where each line is a JSON object containing:
- `idx`: The example index
- `label`: The predicted label

Example:
```
{"idx": 0, "label": "entailment"}
{"idx": 1, "label": "contradiction"}
{"idx": 2, "label": "neutral"}
...
```

MultiRC has a more complex format due to its nested structure.

Sources: [t5/scripts/prepare_glue_submission.py:146-157]()

## Related Evaluation Tools

### parse_tb.py

The `parse_tb.py` script can be useful when preparing for GLUE submissions as it allows you to:

1. Parse TensorBoard event files from your evaluation runs
2. Extract and compute GLUE metrics
3. Output them to a CSV file for analysis

This helps in selecting the best checkpoint to use for generating predictions for submission.

```bash
python -m t5.scripts.parse_tb \
  --summary_dir=/path/to/tensorboard/events \
  --out_file=metrics.csv
```

The script automatically computes the average GLUE score, which is useful for tracking overall performance.

Sources: [t5/scripts/parse_tb.py:15-20](), [t5/scripts/parse_tb.py:65-67]()

### transform_checkpoints.py

For improved GLUE submissions, you might want to use the `transform_checkpoints.py` script to:

1. Average multiple checkpoints to improve stability
2. Create an ensemble of models to boost performance

```bash
python -m t5.scripts.transform_checkpoints \
  --model_dirs_or_checkpoints=/path/to/ckpt1,/path/to/ckpt2,/path/to/ckpt3 \
  --output_dir=/path/to/output_ckpt \
  --operation=average
```

This creates a new checkpoint that can be used to generate predictions for GLUE submission.

Sources: [t5/scripts/transform_checkpoints.py:15-38]()

## Best Practices

1. **Generate predictions using cached datasets**: Ensure that the order of examples in your predictions matches exactly with the order in the test set.
   
2. **Verify prediction length**: The script will throw an error if the number of predictions doesn't match the number of examples in the test set.

3. **Use appropriate checkpoints**: Consider using checkpoint averaging or model ensembling for improved performance.

4. **Test on validation sets first**: Before submitting to the leaderboard, verify your pipeline works correctly by preparing submissions for validation sets and checking the metrics.

Sources: [t5/scripts/prepare_glue_submission.py:128-138]()

---

# Page: Configuration with Gin

# Configuration with Gin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [t5/models/gin/eval.gin](t5/models/gin/eval.gin)
- [t5/models/gin/perplexity_eval.gin](t5/models/gin/perplexity_eval.gin)
- [t5/models/gin/score_eval.gin](t5/models/gin/score_eval.gin)
- [t5/models/gin/score_from_file.gin](t5/models/gin/score_from_file.gin)
- [t5/models/gin/score_from_task.gin](t5/models/gin/score_from_task.gin)

</details>



## Purpose and Scope

This document explains how the T5 framework uses the Gin configuration system to manage parameters and configure various aspects of model training, evaluation, and inference. Gin allows for flexible dependency injection and configuration without modifying code, making T5 more modular and configurable.

## Introduction to Gin Configuration

[Gin-config](https://github.com/google/gin-config) is a lightweight configuration framework for Python that enables parameter binding through a simple DSL (domain-specific language). T5 leverages Gin extensively to configure model parameters, dataset processing, evaluation settings, and more without requiring code changes.

```mermaid
graph TD
    subgraph "Gin Configuration System"
        GinConfig["Gin Configuration Files (.gin)"] --> |"parsed by"| GinParser["Gin Parser"]
        GinParser --> |"binds values to"| FunctionParams["Function Parameters"]
        FunctionParams --> |"configures"| T5Components["T5 Components"]
    end
    
    subgraph "T5 Components"
        ModelParams["Model Parameters"]
        DatasetConfig["Dataset Configuration"]
        TrainingConfig["Training Configuration"]
        EvalConfig["Evaluation Configuration"]
    end
    
    T5Components --- ModelParams
    T5Components --- DatasetConfig
    T5Components --- TrainingConfig
    T5Components --- EvalConfig
```

Sources: [t5/models/gin/eval.gin](), [t5/models/gin/score_from_task.gin]()

## Gin Configuration Basics

### Configuration Syntax

Gin configurations in T5 follow these key patterns:

1. **Parameter binding**: `function_name.parameter_name = value`
2. **Macro definition**: `macro_name = value`
3. **Macro usage**: `%macro_name`
4. **Function reference**: `@function_name`
5. **Config inclusion**: `include 'other_config.gin'`

```mermaid
flowchart LR
    subgraph "Gin Configuration Elements"
        A["Parameter Binding\n(function.param = value)"] 
        B["Macro Definition\n(name = value)"] 
        C["Macro Usage\n(%name)"] 
        D["Function Reference\n(@function)"] 
        E["Config Inclusion\n(include 'file.gin')"]
    end
```

Sources: [t5/models/gin/score_from_file.gin:11-13](), [t5/models/gin/score_eval.gin:2]()

### Configuration Loading

T5 loads Gin configurations through the command-line interface, typically using the `--gin_file` and `--gin_param` flags. Multiple configuration files can be loaded, with later files overriding earlier ones for the same parameters.

## Key Configuration Areas

### Model Configuration

T5 uses Gin to configure model architecture parameters, such as:
- Number of layers
- Hidden size
- Number of attention heads
- Activation functions
- Dropout rates

### Training Configuration

Training parameters configured through Gin include:
- Batch size
- Learning rate and schedule
- Optimizer settings
- Gradient clipping
- Mixed precision settings

Example from configuration files:

```
utils.run.batch_size = ("tokens_per_replica", 32768)
```

Sources: [t5/models/gin/eval.gin:7]()

### Evaluation Configuration

Evaluation settings are extensively configured using Gin, including:
- Evaluation dataset and splits
- Checkpoint selection
- Decode strategy and parameters
- Metrics calculation

```mermaid
graph TD
    subgraph "Evaluation Configuration"
        EvalConfig["eval.gin"] --> |"configures"| EvalMode["utils.run.mode = 'eval'"]
        EvalConfig --> |"sets"| DatasetFn["eval_dataset_fn"]
        EvalConfig --> |"defines"| CheckpointStep["eval_checkpoint_step"]
        EvalConfig --> |"limits"| DecodeLength["max_decode_length"]
    end
    
    subgraph "Specialized Evaluation"
        ScoreEval["score_eval.gin"] --> |"includes"| EvalConfig
        ScoreEval --> |"overrides"| ScoreMode["mode = 'score_eval'"]
        
        PerplexityEval["perplexity_eval.gin"] --> |"sets"| PerplexityMode["mode = 'perplexity_eval'"]
        PerplexityEval --> |"configures"| PerplexityDataset["mesh_eval_dataset_fn"]
    end
```

Sources: [t5/models/gin/eval.gin:1-19](), [t5/models/gin/score_eval.gin:1-4](), [t5/models/gin/perplexity_eval.gin:1-12]()

### Scoring Configuration

T5 provides specialized Gin configurations for scoring model outputs:
- Scoring from files
- Scoring from datasets
- Score processing and saving

```mermaid
graph TD
    subgraph "Scoring Configuration"
        ScoreFromFile["score_from_file.gin"] --> |"sets"| FileMode["mode = 'score_from_strings'"]
        ScoreFromFile --> |"configures"| InputsFile["inputs_filename"]
        ScoreFromFile --> |"configures"| TargetsFile["targets_filename"]
        ScoreFromFile --> |"configures"| ScoresFile["scores_filename"]
        ScoreFromFile --> |"sets"| PostprocessFn["score_postprocess_fn = @save_scores"]
        
        ScoreFromTask["score_from_task.gin"] --> |"sets"| TaskMode["mode = 'score_from_dataset'"]
        ScoreFromTask --> |"configures"| DatasetFn["score_dataset_fn = @mesh_eval_dataset_fn"]
        ScoreFromTask --> |"sets"| TaskPostprocessFn["score_postprocess_fn = @save_scores"]
        ScoreFromTask --> |"configures"| MixtureName["mixture_or_task_name = %MIXTURE_NAME"]
    end
```

Sources: [t5/models/gin/score_from_file.gin:1-16](), [t5/models/gin/score_from_task.gin:1-16]()

## Common Configuration Patterns

### Overriding Default Values

Gin allows overriding default parameter values without modifying code. This is done by binding new values to parameters in configuration files or through command-line flags.

Example from configuration files:

```
# Default value can be overridden
utils.run.batch_size = ("tokens_per_replica", 32768)
```

Sources: [t5/models/gin/eval.gin:7]()

### Including Other Configurations

T5 Gin configurations often include other configuration files to build upon base settings:

```
# Include base evaluation configuration
include 'eval.gin'

# Override specific parameters
utils.run.mode = "score_eval"
```

Sources: [t5/models/gin/score_eval.gin:2-4]()

### Using Variables and Macros

Gin macros (prefixed with `%`) allow defining values once and reusing them throughout the configuration:

```
inputs_filename = "/path/to/inputs"
targets_filename = "/path/to/targets"
scores_filename = "/path/to/scores"

score_from_strings.inputs = %inputs_filename
score_from_strings.targets = %targets_filename
save_scores.scores_filename = %scores_filename
```

Sources: [t5/models/gin/score_from_file.gin:3-5](), [t5/models/gin/score_from_file.gin:11-12](), [t5/models/gin/score_from_file.gin:15]()

## Integration with T5 Architecture

```mermaid
graph TD
    subgraph "T5 Architecture with Gin Configuration"
        GinConfigs["Gin Configuration Files"] --> |"configure"| Runner["utils.run"]
        Runner --> |"executes"| RunMode["Run Mode"]
        
        RunMode --> |"could be"| Train["Training"]
        RunMode --> |"could be"| Eval["Evaluation"]
        RunMode --> |"could be"| ScoreEval["Score Evaluation"]
        RunMode --> |"could be"| Perplexity["Perplexity Evaluation"]
        RunMode --> |"could be"| ScoreFromFile["Score From File"]
        RunMode --> |"could be"| ScoreFromDataset["Score From Dataset"]
        
        GinConfigs --> |"binds parameters to"| DatasetFns["Dataset Functions"]
        GinConfigs --> |"configures"| ModelParams["Model Parameters"]
        GinConfigs --> |"sets"| EvalMetrics["Evaluation Metrics"]
    end
```

Sources: [t5/models/gin/eval.gin:12](), [t5/models/gin/score_from_file.gin:7](), [t5/models/gin/score_from_task.gin:7](), [t5/models/gin/perplexity_eval.gin:9]()

## Example Configuration Workflows

### Configuring Model Evaluation

To configure model evaluation, T5 uses Gin to specify the evaluation dataset, metrics, and checkpoint selection:

1. Base configuration in `eval.gin`:
   - Sets evaluation mode
   - Configures dataset function
   - Sets batch size and decode parameters
   - Specifies checkpoint selection strategy

```
# From eval.gin
eval_checkpoint_step = "all"
utils.run.eval_dataset_fn = @t5.models.mesh_transformer.mesh_eval_dataset_fn
utils.run.mode = "eval"
Bitransformer.decode.max_decode_length = 128
```

Sources: [t5/models/gin/eval.gin:4-17]()

### Configuring Model Scoring

T5 provides two main approaches for scoring, each with its own Gin configuration:

1. **Scoring from files** (`score_from_file.gin`):
   - Configure input and output file paths
   - Set score processing function
   - Configure data types

```
# From score_from_file.gin
inputs_filename = "/path/to/inputs"
targets_filename = "/path/to/targets"
scores_filename = "/path/to/scores"
utils.run.mode = "score_from_strings"
```

Sources: [t5/models/gin/score_from_file.gin:3-7]()

2. **Scoring from dataset** (`score_from_task.gin`):
   - Configure dataset function
   - Specify mixture or task name
   - Set score processing function

```
# From score_from_task.gin
utils.run.mode = "score_from_dataset"
score_from_dataset.score_dataset_fn = @t5.models.mesh_transformer.mesh_eval_dataset_fn
mesh_eval_dataset_fn.mixture_or_task_name = %MIXTURE_NAME
```

Sources: [t5/models/gin/score_from_task.gin:7-14]()

## Best Practices for Gin Configuration in T5

1. **Use includes for layered configuration**: Build configurations by including base files and overriding specific parameters.

2. **Use macros for repeated values**: Define values once as macros and reference them with `%`.

3. **Reference functions with @**: Use the `@` syntax to reference functions for dependency injection.

4. **Override configurations from the command line**: Use `--gin_param` to override specific parameters without modifying configuration files.

5. **Document expected parameters**: Add comments in Gin files to indicate which parameters are expected to be overridden.

The Gin configuration system is central to T5's flexibility and ease of use. By understanding how to use Gin effectively, you can customize T5's behavior for your specific needs without modifying the underlying code.

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [setup.py](setup.py)

</details>



This page covers the development workflow, installation procedures, and deployment options for the T5 (Text-to-Text Transfer Transformer) framework. It focuses on practical aspects of working with the codebase, including setting up a development environment, running models, and deploying T5 in production settings. For information about the model architecture and components, see [Model Components](#3).

## Installation and Dependencies

T5 is distributed as a Python package with several dependencies. The framework provides flexible installation options depending on your use case.

### Basic Installation

```
pip install t5
```

### Development Installation

For development purposes, install directly from the repository:

```
git clone https://github.com/google-research/text-to-text-transfer-transformer.git
cd text-to-text-transfer-transformer
pip install -e .
```

### Optional Dependencies

T5 provides several optional dependency groups:

```mermaid
graph TD
    T5["T5 Core Package"] --> CoreDeps["Core Dependencies"]
    T5 --> OptionalDeps["Optional Dependencies"]
    
    subgraph "Core Dependencies"
        MeshTF["mesh-tensorflow[transformer]"]
        SeqIO["seqio-nightly"]
        TFDS["tfds-nightly"]
        Transformers["transformers>=2.7.0"]
        GinConfig["gin-config"]
        Other["Other utilities\n(absl, numpy, etc.)"]
    end
    
    subgraph "Optional Dependencies"
        GCP["GCP Integration\n(-e .[gcp])"]
        CacheTasks["Task Caching\n(-e .[cache-tasks])"]
        Test["Testing\n(-e .[test])"]
    end
    
    GCP --> GCPDeps["google-cloud-storage\ngoogle-api-python-client\netc."]
    CacheTasks --> ApacheBeam["apache-beam"]
    Test --> TestDeps["pytest\ntorch"]
```

Sources: [setup.py:44-79]()

### Package Structure

The T5 package is organized into several modules that handle different aspects of the text-to-text transfer framework.

```mermaid
graph TD
    T5["T5 Package"] --> Data["t5.data\nData Processing"]
    T5 --> Models["t5.models\nModel Implementations"]
    T5 --> Eval["t5.evaluation\nEvaluation Tools"]
    
    Models --> MeshTF["mesh_transformer\nTensorFlow Implementation"]
    Models --> HFModel["hf_model\nHuggingFace PyTorch Implementation"]
    
    T5 --> EntryPoints["Command-Line Entry Points"]
    EntryPoints --> MeshTransformer["t5_mesh_transformer"]
    EntryPoints --> CacheTasks["t5_cache_tasks"]
    EntryPoints --> InspectTasks["t5_inspect_tasks"]
```

Sources: [setup.py:30-104]()

## Development Workflow

### Development Environment Setup

The recommended development workflow for T5 involves setting up a development environment with testing capabilities.

```mermaid
flowchart LR
    Clone["Clone Repository"] --> Install["Install Dev Dependencies\npip install -e .[test]"]
    Install --> Develop["Develop/Modify Code"]
    Develop --> Test["Run Tests\npytest"]
    Test -->|Pass| Commit["Commit Changes"]
    Test -->|Fail| Develop
    Commit --> Push["Push Changes"]
    Push --> CI["CI Pipeline Runs"]
```

Sources: [.github/workflows/build.yml:4-17]()

### Continuous Integration

T5 uses GitHub Actions for continuous integration. The CI pipeline runs on each push and executes the test suite to ensure code quality.

```mermaid
flowchart TD
    Push["Push to Repository"] --> Workflow["GitHub Actions Workflow"]
    Workflow --> Setup["Setup Python 3.8"]
    Setup --> Install["Install Dependencies\npip install -e .[cache-tasks,test]"]
    Install --> RunTests["Run pytest"]
    RunTests --> Report["Report Status"]
```

Sources: [.github/workflows/build.yml:1-35]()

## Running T5 Models

T5 provides several command-line entry points for common operations:

### Entry Points and Their Relationships to Code

```mermaid
flowchart LR
    subgraph "Entry Points"
        MeshTrans["t5_mesh_transformer"]
        CacheTasks["t5_cache_tasks"]
        InspectTasks["t5_inspect_tasks"]
    end
    
    subgraph "Code Implementation"
        MeshTransMain["t5.models.mesh_transformer_main"]
        SeqIOCache["seqio.scripts.cache_tasks_main"]
        SeqIOInspect["seqio.scripts.inspect_tasks_main"]
    end
    
    MeshTrans --> MeshTransMain
    CacheTasks --> SeqIOCache
    InspectTasks --> SeqIOInspect
```

Sources: [setup.py:80-95]()

### Training a Model

The primary entry point for training and evaluating T5 models is the `t5_mesh_transformer` command, which interfaces with the `t5.models.mesh_transformer_main` module.

```
t5_mesh_transformer \
  --model_dir=/path/to/model_dir \
  --gin_file=t5/models/defaults/operative_config.gin \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '2x2'" \
  --gin_param="MIXTURE_NAME = 'glue_v002/cola'" \
  --gin_param="utils.run.mode = 'train'"
```

### Caching Task Data

For improved performance, especially with large datasets, you can pre-cache task data:

```
t5_cache_tasks \
  --tasks=glue_v002/cola \
  --output_cache_dir=/path/to/cache \
  --module_import=t5.data.mixtures
```

### Inspecting Tasks

To inspect task configurations and sample examples:

```
t5_inspect_tasks \
  --tasks=glue_v002/cola \
  --module_import=t5.data.mixtures
```

Sources: [setup.py:80-95]()

## Deployment Options

T5 models can be deployed in various environments, depending on your computational resources and requirements.

### Deployment Environments

```mermaid
flowchart TD
    T5["T5 Models"] --> TPUs["TPU Deployment"]
    T5 --> GPUs["GPU Deployment"]
    T5 --> CPUs["CPU Deployment"]
    
    subgraph "TPU Deployment"
        TPUs --> MeshTF["Mesh TensorFlow Implementation"]
        MeshTF --> TPUPod["TPU Pod Configuration"]
        MeshTF --> TPUType["TPU v2/v3/v4"]
    end
    
    subgraph "GPU Deployment"
        GPUs --> HF["HuggingFace Implementation"]
        HF --> SingleGPU["Single GPU"]
        HF --> MultiGPU["Multi-GPU with DataParallel"]
    end
    
    subgraph "CPU Deployment"
        CPUs --> Inference["Inference-only Deployment"]
        CPUs --> LightTraining["Lightweight Training"]
    end
```

Sources: [setup.py:44-95]()

### Google Cloud Platform Integration

T5 provides specific integrations for Google Cloud Platform, which can be installed with the `gcp` extra:

```
pip install -e .[gcp]
```

This enables:
- Direct integration with Google Cloud Storage for model checkpoints
- Tools for TPU provisioning and management
- API clients for GCP services

GCP-specific dependencies include:
- `google-cloud-storage` for checkpoint storage
- `google-api-python-client` for API access
- `google-compute-engine` for VM management

Sources: [setup.py:70-76]()

## Development Tools and Utilities

### Package Testing

T5 uses pytest for testing. To run the test suite:

```
pip install -e .[test]
pytest
```

The test dependencies include:
- `pytest` for test runner
- `torch` for testing PyTorch integrations

Sources: [setup.py:78](), [.github/workflows/build.yml:16-17]()

### Common Development Tasks

#### Adding a New Task

To add a new task to T5:

1. Define a new task in a module imported by `t5.data.mixtures`
2. Register the task using `TaskRegistry.add_task()`
3. Add the task to relevant mixtures
4. Test the task with `t5_inspect_tasks`

#### Adding a New Model Configuration

To add a new model configuration:

1. Create a new gin configuration file
2. Include model architecture parameters
3. Reference the configuration file in the `t5_mesh_transformer` command

#### Extending Evaluation Metrics

To add new evaluation metrics:

1. Define a metric function in `t5.evaluation.metrics`
2. Register the metric with tasks that will use it
3. Test with `t5_mesh_transformer` in evaluation mode

## Conclusion

This page covered the essential aspects of developing with and deploying T5 models. The framework provides a flexible and modular architecture that supports a wide range of development and deployment scenarios, from research experimentation to production deployment.

For more detailed information on specific components, refer to the [Model Components](#3) and [Evaluation System](#4) pages.

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/t5-trivia.ipynb](notebooks/t5-trivia.ipynb)

</details>



This page provides practical guides, tutorials, and examples for using the T5 (Text-to-Text Transfer Transformer) framework. These resources are designed to help users get started with T5, understand its capabilities, and learn how to implement specific use cases. For detailed information about the underlying architectural components, see [Data Processing System](#2) and [Model Components](#3).

## Interactive Tutorials

T5 provides interactive Colab notebooks that allow you to experiment with the framework without needing to set up your own infrastructure.

### T5 Trivia Notebook

The most comprehensive tutorial is the T5 Trivia notebook, which demonstrates how to fine-tune a pre-trained T5 model on closed-book question answering tasks. This notebook covers:

- Creating and preprocessing custom datasets (Natural Questions and TriviaQA)
- Defining new tasks and mixtures
- Fine-tuning pre-trained T5 models on a free Cloud TPU
- Evaluating model performance
- Running inference on new questions
- Exporting models for deployment

You can access this tutorial via the following link: [t5-trivia.ipynb](https://colab.research.google.com/github/google-research/text-to-text-transfer-transformer/blob/main/notebooks/t5-trivia.ipynb)

#### Workflow Diagram

```mermaid
flowchart LR
    subgraph "Data Preparation"
        Raw["Raw Datasets"] --> Process["Preprocess Data"]
        Process --> Tasks["Define Tasks"]
        Tasks --> Mixture["Create Mixture"]
    end
    
    subgraph "Model Training"
        Mixture --> Finetune["Fine-tune Model"]
        PretrainedModel["Pre-trained T5 Model"] --> Finetune
    end
    
    subgraph "Evaluation & Inference"
        Finetune --> Eval["Evaluate Model"]
        Finetune --> Predict["Predict on New Data"]
        Finetune --> Export["Export SavedModel"]
    end

    style Raw fill:white,stroke:black
    style Process fill:white,stroke:black
    style Tasks fill:white,stroke:black
    style Mixture fill:white,stroke:black
    style PretrainedModel fill:white,stroke:black
    style Finetune fill:white,stroke:black
    style Eval fill:white,stroke:black
    style Predict fill:white,stroke:black
    style Export fill:white,stroke:black
```

Sources: [notebooks/t5-trivia.ipynb:54-99](), [notebooks/t5-trivia.ipynb:724-735](), [notebooks/t5-trivia.ipynb:844-869](), [notebooks/t5-trivia.ipynb:903-920](), [notebooks/t5-trivia.ipynb:1175-1215](), [notebooks/t5-trivia.ipynb:1244-1261]()

### T5 Deploy Notebook

There is also a notebook demonstrating how to export a T5 model and package it in a Docker image for serving:

[t5-deploy.ipynb](https://colab.research.google.com/github/google-research/text-to-text-transfer-transformer/blob/main/notebooks/t5-deploy.ipynb)

Sources: [README.md:331-342]()

## Command-Line Examples

The following examples show how to use the T5 framework from the command line for common tasks.

### Training a Model from Scratch

To train a model from scratch on a specific task, use the following command:

```bash
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --t5_tfds_data_dir="${DATA_DIR}" \
  --gin_file="dataset.gin" \
  --gin_file="models/bi_v1.gin" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'"
```

Sources: [README.md:188-204]()

### Fine-Tuning a Pre-trained Model

To fine-tune one of the pre-trained T5 models:

```bash
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --t5_tfds_data_dir="${DATA_DIR}" \
  --gin_file="dataset.gin" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'" \
  --gin_file="gs://t5-data/pretrained_models/small/operative_config.gin"
```

Sources: [README.md:221-232]()

### Evaluating a Model

To evaluate a model on a specific task:

```bash
t5_mesh_transformer \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --gin_file="${MODEL_DIR}/operative_config.gin" \
  --t5_tfds_data_dir=${DATA_DIR} \
  --gin_file="eval.gin" \
  --gin_file="beam_search.gin" \
  --gin_param="run.dataset_split = 'validation'" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'" \
  --gin_param="eval_checkpoint_step = 'all'"
```

Sources: [README.md:266-282]()

### Generating Predictions

To generate predictions from a trained model:

```bash
t5_mesh_transformer \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --gin_file="${MODEL_DIR}/operative_config.gin" \
  --gin_file="infer.gin" \
  --gin_file="sample_decode.gin" \
  --gin_param="input_filename = '/path/to/inputs.txt'" \
  --gin_param="output_filename = '/tmp/outputs.txt'" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'" \
  --gin_param="infer_checkpoint_step = 'all'"
```

Sources: [README.md:297-310]()

### Exporting a SavedModel

To export a trained model as a SavedModel:

```bash
t5_mesh_transformer \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --use_model_api \
  --mode="export_predict" \
  --export_dir="/path/to/export/dir"
```

Sources: [README.md:324-332]()

### Using GPU Instead of TPU

For users who wish to use GPUs instead of TPUs:

```bash
t5_mesh_transformer  \
  --model_dir="${MODEL_DIR}" \
  --t5_tfds_data_dir="${DATA_DIR}" \
  --gin_file="dataset.gin" \
  --gin_param="utils.run.mesh_shape = 'model:3,batch:2'" \
  --gin_param="utils.run.mesh_devices = ['gpu:0','gpu:1','gpu:2','gpu:3','gpu:4','gpu:5']" \
  --gin_param="MIXTURE_NAME = 'glue_mrpc_v002'" \
  --gin_file="gs://t5-data/pretrained_models/small/operative_config.gin"
```

Sources: [README.md:350-358]()

## Task and Mixture Creation

T5 allows you to define custom tasks and combine them into mixtures for multi-task learning. The following diagram illustrates the components involved in task creation and their relationships to the T5 code entities:

```mermaid
graph TD
    subgraph "Task Definition Flow"
        DSF["dataset_fn()"] --> Task["seqio.Task"]
        PP1["Preprocessor 1"] --> Task
        PP2["Preprocessor 2"] --> Task
        SPM["SentencePiece Model"] --> Task
        MF["Metric Function"] --> Task
        Task --> TR["seqio.TaskRegistry"]
    end

    subgraph "Mixture Creation Flow"
        Task1["Task 1"] --> Mix["seqio.Mixture"]
        Task2["Task 2"] --> Mix
        Rate["Mixing Rate"] --> Mix
        Mix --> MR["seqio.MixtureRegistry"]
    end

    subgraph "Model Usage"
        TR --> Model["t5.models.MtfModel"]
        MR --> Model
        Model --> Train["model.train()"]
        Model --> Finetune["model.finetune()"]
        Model --> Evaluate["model.eval()"]
        Model --> Predict["model.predict()"]
    end

    style DSF fill:white,stroke:black
    style PP1 fill:white,stroke:black
    style PP2 fill:white,stroke:black
    style SPM fill:white,stroke:black
    style MF fill:white,stroke:black
    style Task fill:white,stroke:black
    style TR fill:white,stroke:black
    style Task1 fill:white,stroke:black
    style Task2 fill:white,stroke:black
    style Rate fill:white,stroke:black
    style Mix fill:white,stroke:black
    style MR fill:white,stroke:black
    style Model fill:white,stroke:black
    style Train fill:white,stroke:black
    style Finetune fill:white,stroke:black
    style Evaluate fill:white,stroke:black
    style Predict fill:white,stroke:black
```

Sources: [README.md:40-56](), [README.md:76-78](), [notebooks/t5-trivia.ipynb:447-476](), [notebooks/t5-trivia.ipynb:730-735]()

### Task Examples

#### Example 1: TFDS Dataset Task

Creating a task from a TensorFlow Datasets source:

```python
seqio.TaskRegistry.add(
    "triviaqa_context_free",
    source=seqio.TfdsDataSource(
        tfds_name="trivia_qa/unfiltered.nocontext:1.1.0",
        tfds_data_dir=DATA_DIR),
    preprocessors=[
        tiviaqa_extract_qa,
        trivia_preprocessor,
        seqio.preprocessors.tokenize_and_append_eos,
    ],
    postprocess_fn=t5.data.postprocessors.lower_text,
    metric_fns=[t5.evaluation.metrics.accuracy],
    output_features=DEFAULT_OUTPUT_FEATURES,
)
```

Sources: [notebooks/t5-trivia.ipynb:685-699]()

#### Example 2: Custom Dataset Function Task

Creating a task from a custom dataset function:

```python
seqio.TaskRegistry.add(
    "nq_context_free",
    source=seqio.FunctionDataSource(
        dataset_fn=nq_dataset_fn,
        splits=["train", "validation"],
        num_input_examples=num_nq_examples),
    preprocessors=[
        trivia_preprocessor,
        seqio.preprocessors.tokenize_and_append_eos,
    ],
    postprocess_fn=t5.data.postprocessors.lower_text,
    metric_fns=[t5.evaluation.metrics.accuracy],
    output_features=DEFAULT_OUTPUT_FEATURES,
)
```

Sources: [notebooks/t5-trivia.ipynb:457-476]()

### Mixture Example

Creating a mixture that combines multiple tasks:

```python
seqio.MixtureRegistry.add(
    "trivia_all",
    ["nq_context_free", "triviaqa_context_free"],
     default_rate=1.0
)
```

Sources: [notebooks/t5-trivia.ipynb:730-735]()

## Code Entity Mapping

The following diagram maps tutorial examples to their corresponding T5 code entities, helping users understand how the tutorial components relate to the actual implementation:

```mermaid
graph LR
    subgraph "Tutorial Examples"
        TQ["Trivia QA Example"] --> DSP["Data Source & Preprocessing"]
        TQ --> TC["Task Creation"]
        TQ --> MC["Mixture Creation"]
        TQ --> FT["Fine-tuning"]
        TQ --> EV["Evaluation"]
        TQ --> PR["Prediction"]
    end
    
    subgraph "T5 Code Entities"
        DSP --> TFS["seqio.TfdsDataSource"]
        DSP --> FDS["seqio.FunctionDataSource"]
        TC --> TR["seqio.TaskRegistry"]
        MC --> MR["seqio.MixtureRegistry"]
        FT --> MM["t5.models.MtfModel.finetune()"]
        EV --> ME["t5.models.MtfModel.eval()"]
        PR --> MP["t5.models.MtfModel.predict()"]
    end
    
    subgraph "Framework Tools"
        TR --> SMT["t5_mesh_transformer"]
        MR --> SMT
        MM --> SMT
        ME --> SMT
        MP --> SMT
    end

    style TQ fill:white,stroke:black
    style DSP fill:white,stroke:black
    style TC fill:white,stroke:black
    style MC fill:white,stroke:black
    style FT fill:white,stroke:black
    style EV fill:white,stroke:black
    style PR fill:white,stroke:black
    style TFS fill:white,stroke:black
    style FDS fill:white,stroke:black
    style TR fill:white,stroke:black
    style MR fill:white,stroke:black
    style MM fill:white,stroke:black
    style ME fill:white,stroke:black
    style MP fill:white,stroke:black
    style SMT fill:white,stroke:black
```

Sources: [notebooks/t5-trivia.ipynb:457-476](), [notebooks/t5-trivia.ipynb:685-699](), [notebooks/t5-trivia.ipynb:730-735](), [notebooks/t5-trivia.ipynb:862-869](), [notebooks/t5-trivia.ipynb:916-920](), [notebooks/t5-trivia.ipynb:1196-1204]()

## End-to-End Example Workflows

This section demonstrates complete workflows for common T5 use cases.

### Closed-Book Question Answering

The following table outlines the steps to implement a closed-book QA system using T5, as demonstrated in the T5 Trivia notebook:

| Step | Description | Code Reference |
|------|-------------|---------------|
| 1. Data Preparation | Convert raw QA datasets to T5-compatible format | [notebooks/t5-trivia.ipynb:274-327]() |
| 2. Create Dataset Functions | Define functions to load and preprocess the data | [notebooks/t5-trivia.ipynb:375-392]() |
| 3. Define Preprocessors | Create functions to convert examples to text-to-text format | [notebooks/t5-trivia.ipynb:412-428]() |
| 4. Register Tasks | Define tasks for each dataset | [notebooks/t5-trivia.ipynb:457-476](), [notebooks/t5-trivia.ipynb:685-699]() |
| 5. Create Mixture | Combine tasks into a mixture | [notebooks/t5-trivia.ipynb:730-735]() |
| 6. Initialize Model | Set up the T5 model with appropriate parameters | [notebooks/t5-trivia.ipynb:776-816]() |
| 7. Fine-tune | Fine-tune the pre-trained model on the mixture | [notebooks/t5-trivia.ipynb:862-869]() |
| 8. Evaluate | Evaluate model performance on validation data | [notebooks/t5-trivia.ipynb:916-920]() |
| 9. Predict | Generate answers for new questions | [notebooks/t5-trivia.ipynb:1196-1204]() |
| 10. Export (Optional) | Export the model for deployment | [notebooks/t5-trivia.ipynb:1244-1261]() |

Sources: [notebooks/t5-trivia.ipynb]()

### Reproducing Paper Experiments

To reproduce experiments from the T5 paper:

1. Choose an experiment from the `gs://t5-data/experiments` directory
2. Pre-train using the provided operative config:

```bash
export PRETRAIN_MODEL_DIR="${BUCKET}/obj-prefix_lm"
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${PRETRAIN_MODEL_DIR}" \
  --gin_file="gs://t5-data/experiments/objectives/obj-prefix_lm/operative_config.gin" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'"
```

3. Fine-tune on a downstream task:

```bash
export FINETUNE_MODEL_DIR="${BUCKET}/obj-prefix_lm/cnn_dailymail_v002"
t5_mesh_transformer  \
  --tpu="${TPU_NAME}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${FINETUNE_MODEL_DIR}" \
  --gin_file="gs://t5-data/experiments/objectives/obj-prefix_lm/cnn_dailymail_v002/operative_config.gin" \
  --gin_param="init_checkpoint = '${PRETRAIN_MODEL_DIR}/model.ckpt-524288'" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = '${TPU_SIZE}'"
```

Sources: [README.md:376-414]()

## Tips and Best Practices

Here are some useful tips for working with the T5 framework:

### Deterministic Training

For reproducible results, use the following parameters:

```bash
--train_gin_param="mesh_train_dataset_fn.seed=${SEED}" \
--train_gin_param="utils.run.skip_seen_data = True" 
```

Sources: [README.md:423-426]()

### Language Model Training

For language modeling tasks:

```bash
--objective="lm" \
--train_gin_param="utils.run.model_type = \"lm\"" 
```

Sources: [README.md:430-433]()

### Model Size Selection

The following table can help you choose an appropriate model size based on available resources:

| Model Size | Parameters | TPU Requirements | Batch Size (v2-8 TPU) | Notes |
|------------|------------|------------------|------------------------|-------|
| Small | 60M | v2-8 | 256 | Good for quick experiments |
| Base | 220M | v2-8 | 128 | Good balance of size and performance |
| Large | 770M | v2-8 | 64 | Better performance, slower training |
| 3B | 3B | v2-8 | 16 | High performance, requires >5GB storage |
| 11B | 11B | v3-8+ | Not suitable for v2-8 | Best performance, requires larger TPU |

Sources: [notebooks/t5-trivia.ipynb:776-802](), [README.md:436-445]()