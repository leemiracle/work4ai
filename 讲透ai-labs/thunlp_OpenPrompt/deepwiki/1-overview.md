<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dist/openprompt-1.0.1-py3-none-any.whl](dist/openprompt-1.0.1-py3-none-any.whl)
- [dist/openprompt-1.0.1.tar.gz](dist/openprompt-1.0.1.tar.gz)
- [docs/source/notes/examples.rst](docs/source/notes/examples.rst)
- [docs/source/notes/verbalizer.rst](docs/source/notes/verbalizer.rst)
- [openprompt/__init__.py](openprompt/__init__.py)
- [openprompt/utils/crossfit_metrics.py](openprompt/utils/crossfit_metrics.py)
- [setup.py](setup.py)
- [tutorial/6.1_chinese_dataset_uer_t5.py](tutorial/6.1_chinese_dataset_uer_t5.py)

</details>



## Purpose and Scope

OpenPrompt is an open-source framework for prompt-learning with pre-trained language models (PLMs). The framework provides a standard, flexible, and extensible infrastructure that allows researchers and practitioners to design and implement prompt-learning methods for various NLP tasks.

As stated in the project README:
> "Prompt-learning is the latest paradigm to adapt pre-trained language models (PLMs) to downstream NLP tasks, which modifies the input text with a textual template and directly uses PLMs to conduct pre-trained tasks."

This overview introduces the architecture and key components of OpenPrompt. For more specific information about topics like template types or verbalizer implementations, see their dedicated wiki pages.

Sources: [README.md:46-49]()

## Core Architecture

OpenPrompt is built around four main components:

```mermaid
graph TD
    subgraph "Core Framework"
        PromptModel["PromptModel"] --> |contains| Template["Template"]
        PromptModel --> |may contain| Verbalizer["Verbalizer"]
        PromptDataLoader["PromptDataLoader"] --> |uses| Template
        PromptDataLoader --> |uses| TokenizerWrapper["TokenizerWrapper"]
    end

    subgraph "Pre-trained Models"
        PLM["Pre-trained Language Model"] --> |backbone of| PromptModel
        PLMLoading["PLM Loading System"] --> |loads| PLM
    end

    subgraph "Task Variants"
        PromptModel --> PromptForClassification["PromptForClassification"]
        PromptModel --> PromptForGeneration["PromptForGeneration"]
    end
```

The four key components, as defined in [openprompt/__init__.py:2-4](), are:

1. **PromptModel**: The central class that integrates a PLM with prompting mechanisms
2. **Template**: Defines how input text is modified to create prompts
3. **Verbalizer**: Maps model outputs (tokens) to task labels
4. **PromptDataLoader**: Processes and batches data for prompt learning

Sources: [openprompt/__init__.py:2-4](), [README.md:113-115]()

## Data Flow

The data flow in OpenPrompt follows a clear pipeline from raw input to task-specific output:

```mermaid
flowchart LR
    subgraph "Data Sources"
        NLPDatasets["NLP Datasets"]
        HuggingFaceDatasets["HuggingFace Datasets"]
    end

    subgraph "Data Processing"
        NLPDatasets --> DataProcessor["DataProcessor"]
        HuggingFaceDatasets --> DataProcessor
        DataProcessor --> InputExample["InputExample"]
        InputExample --> |wrapped with| Template["Template"]
        Template --> |tokenized by| TokenizerWrapper["TokenizerWrapper"]
        TokenizerWrapper --> InputFeatures["InputFeatures"]
        InputFeatures --> |batched by| PromptDataLoader["PromptDataLoader"]
    end

    subgraph "Model Processing"
        PromptDataLoader --> PromptModel["PromptModel"]
        PLM["Pre-trained LM"] --> PromptModel
        Template --> PromptModel
        PromptModel --> |outputs| ModelLogits["Model Logits"]
    end

    subgraph "Task Specific"
        ModelLogits --> |for classification| Verbalizer["Verbalizer"]
        ModelLogits --> |for generation| TextGeneration["Text Generation"]
        Verbalizer --> ClassLabels["Classification Labels"]
        TextGeneration --> GeneratedText["Generated Text"]
    end
```

1. Raw data is processed into `InputExample` objects
2. `Template` wraps each example with prompt text
3. `TokenizerWrapper` handles tokenization specific to the PLM type
4. `PromptDataLoader` batches the processed examples
5. `PromptModel` runs the prompts through the PLM
6. Task-specific outputs are generated (via `Verbalizer` for classification or direct generation)

Sources: [README.md:122-141](), [README.md:205-214]()

## Key Components in Detail

### PromptModel

`PromptModel` is the central class that orchestrates the prompt-learning pipeline. It's specialized into two main variants:

1. **PromptForClassification**: Used for classification tasks with a template and verbalizer
2. **PromptForGeneration**: Used for text generation tasks with a template

The model handles forwarding inputs through the PLM and applying the template and verbalizer logic.

Sources: [openprompt/__init__.py:2](), [README.md:195-200]()

### Templates

Templates define how to modify input text to create prompts suitable for PLMs. The framework supports various template types with different capabilities:

```mermaid
graph TD
    subgraph "Templates"
        Template["Template"] --> ManualTemplate["ManualTemplate"]
        Template --> MixedTemplate["MixedTemplate"]
        Template --> PrefixTuningTemplate["PrefixTuningTemplate"]
        MixedTemplate --> SoftTemplate["SoftTemplate"]
        MixedTemplate --> PtuningTemplate["PtuningTemplate"]
    end
```

- **ManualTemplate**: Hand-crafted templates with text and mask tokens
- **SoftTemplate**: Templates with learnable soft tokens (continuous embeddings)
- **PrefixTuningTemplate**: Implements prefix-tuning by adding prompts to each transformer layer
- **PtuningTemplate**: Implements P-tuning with continuous prompts
- **MixedTemplate**: Combines hard text and soft tokens

Templates transform raw text inputs into model-ready prompts, including the placement of mask tokens for prediction.

Sources: [openprompt/prompt_base.py](), [README.md:164-167]()

### Verbalizers

Verbalizers map model outputs (tokens) to task labels, serving as the interface between language model space and label space:

```mermaid
graph TD
    subgraph "Verbalizers"
        Verbalizer["Verbalizer"] --> ManualVerbalizer["ManualVerbalizer"]
        Verbalizer --> GenerationVerbalizer["GenerationVerbalizer"]
        Verbalizer --> SoftVerbalizer["SoftVerbalizer"]
        Verbalizer --> ProtoVerbalizer["ProtoVerbalizer"]
        Verbalizer --> One2oneVerbalizer["One2oneVerbalizer"]
        Verbalizer --> AutomaticVerbalizer["AutomaticVerbalizer"]
    end
```

- **ManualVerbalizer**: Manual mapping from tokens to class labels
- **GenerationVerbalizer**: For generation tasks, converting model outputs to target text
- **SoftVerbalizer**: Uses learnable embeddings for label representation
- **ProtoVerbalizer**: Uses prototypical networks for label mapping
- **One2oneVerbalizer**: Simple one-to-one mapping from tokens to labels
- **AutomaticVerbalizer**: Automatically learned verbalizer

Verbalizers are essential for classification tasks, translating the PLM's token predictions into task-specific labels.

Sources: [openprompt/prompt_base.py](), [README.md:177-185]()

### Data Processing

OpenPrompt defines several data structures and processing components:

1. **InputExample**: Represents a data instance with text and metadata
2. **PromptDataLoader**: Manages the data processing flow from examples to model inputs
3. **TokenizerWrapper**: Adapts different tokenizers for prompt-based learning

The framework handles the conversion between raw data and model-ready inputs, with support for various PLM-specific tokenization requirements.

Sources: [README.md:122-140](), [README.md:208-214]()

### Training System

OpenPrompt provides several runner classes to manage training and evaluation:

```mermaid
graph TD
    subgraph "Training"
        Runner["Runner"] --> |trains| PromptModel
        Runner --> |uses| PromptDataLoader
        ClassificationRunner["ClassificationRunner"] --> |extends| Runner
        GenerationRunner["GenerationRunner"] --> |extends| Runner
        LMBFFRunner["LMBFFClassificationRunner"] --> |extends| Runner
        ProtoVerbRunner["ProtoVerbClassificationRunner"] --> |extends| Runner
    end
```

1. **ClassificationRunner**: For standard classification tasks
2. **GenerationRunner**: For text generation tasks
3. **LMBFFClassificationRunner**: Implements LM-BFF approach for few-shot learning
4. **ProtoVerbClassificationRunner**: Implements prototypical verbalizer approach

These runner classes encapsulate the training logic, including optimization, evaluation, and checkpointing.

Sources: [openprompt/__init__.py:5-7](), [openprompt/lm_bff_trainer.py](), [openprompt/protoverb_trainer.py]()

## Framework Capabilities

### PLM Integration

OpenPrompt supports various types of pre-trained language models:

| Model Type | Examples | Features |
|------------|----------|----------|
| Masked Language Models (MLM) | BERT, RoBERTa, ALBERT | Prediction of masked tokens |
| Autoregressive Language Models (LM) | GPT, GPT2 | Next token prediction |
| Sequence-to-Sequence Models | T5 | Text-to-text generation |

Models can be loaded using the `load_plm` function, which provides a unified interface for different model architectures.

Sources: [README.md:151-152]()

### Task Types

OpenPrompt supports different NLP tasks:

1. **Classification**: Using `PromptForClassification` with a verbalizer
2. **Generation**: Using `PromptForGeneration` for text generation
3. **Multi-choice**: Using specific templates and verbalizers for multiple-choice tasks

The framework includes support for metrics evaluation for different tasks in [openprompt/utils/crossfit_metrics.py]().

### Advanced Techniques

OpenPrompt implements several advanced prompt-learning techniques:

1. **Soft Prompts**: Learnable continuous embeddings instead of discrete tokens
2. **Prefix Tuning**: Prepending soft prompts to transformer layers
3. **P-Tuning**: Continuous prompts with a neural network
4. **LM-BFF**: Automatic prompt generation and few-shot fine-tuning
5. **ProtoVerb**: Prototypical verbalizer for improved label mapping

## Getting Started Example

The framework is designed for straightforward use, following this general pattern:

```mermaid
flowchart LR
    subgraph "Setup Steps"
        Task["1. Define Task"] --> PLM["2. Load PLM"]
        PLM --> Template["3. Create Template"]
        Template --> Verbalizer["4. Define Verbalizer"]
        Verbalizer --> Model["5. Construct PromptModel"]
        Model --> DataLoader["6. Create PromptDataLoader"]
        DataLoader --> Train["7. Train/Inference"]
    end
```

A basic example from the README demonstrates this workflow:

1. Define a task using `InputExample` objects
2. Load a PLM using `load_plm` function
3. Create a template (e.g., `ManualTemplate`)
4. Define a verbalizer (e.g., `ManualVerbalizer`) 
5. Construct a `PromptModel` (e.g., `PromptForClassification`)
6. Create a `PromptDataLoader`
7. Perform training and inference

For more complex applications, the tutorial directory contains examples for specific use cases, including working with Chinese datasets ([tutorial/6.1_chinese_dataset_uer_t5.py]()) and treating all tasks as generation ([openprompt/utils/crossfit_metrics.py]()).

Sources: [README.md:122-232](), [tutorial/6.1_chinese_dataset_uer_t5.py]()

## Extensions and Customization

OpenPrompt is designed to be extensible, allowing users to:

1. Create custom templates by extending the `Template` base class
2. Implement new verbalizers by extending the `Verbalizer` base class
3. Develop specialized tokenizer wrappers for unique PLM requirements
4. Define new training strategies by extending the runner classes

These extension points enable researchers to implement novel prompt-learning methods while leveraging the framework's infrastructure for data processing, evaluation, and other common tasks.

Sources: [tutorial/6.1_chinese_dataset_uer_t5.py:47-54]()

---

