# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notes/examples.rst](docs/source/notes/examples.rst)
- [docs/source/notes/verbalizer.rst](docs/source/notes/verbalizer.rst)
- [openprompt/pipeline_base.py](openprompt/pipeline_base.py)
- [openprompt/prompt_base.py](openprompt/prompt_base.py)
- [openprompt/utils/crossfit_metrics.py](openprompt/utils/crossfit_metrics.py)
- [tutorial/6.1_chinese_dataset_uer_t5.py](tutorial/6.1_chinese_dataset_uer_t5.py)

</details>



This page introduces the fundamental concepts and architecture of OpenPrompt, a framework for prompt-learning with pre-trained language models (PLMs). It explains the key components and their relationships that form the foundation of the prompt-learning paradigm as implemented in OpenPrompt.

For specific implementations of templates, see [Template Types](#3), and for verbalizers, see [Verbalizer Types](#4).

## What is Prompt-Learning?

Prompt-learning is a paradigm for adapting pre-trained language models (PLMs) to downstream NLP tasks by reformulating tasks as prompted language modeling problems. Instead of directly fine-tuning a model on labeled data, prompt-learning modifies the input text with a template and directly instructs the PLM to perform its pre-trained task (like masked token prediction or text generation).

```mermaid
flowchart LR
    subgraph "Traditional Fine-tuning"
        I1["Raw Input"] --> FT["Fine-tuned Model"] --> O1["Task Output"]
    end
    
    subgraph "Prompt-learning"
        I2["Raw Input"] --> T["Template"] --> PLM["Pre-trained LM"] --> V["Verbalizer (optional)"] --> O2["Task Output"]
    end
```

Sources: [README.md:47-48](), [pipeline_base.py:147-150]()

## Core Components

OpenPrompt's design revolves around three primary components that work together to enable prompt-learning:

```mermaid
graph TD
    subgraph "Core Components"
        PLM["Pre-trained Language Model (PLM)"]
        Template["Template"]
        Verbalizer["Verbalizer"]
        
        PLM <--> Template
        PLM <--> Verbalizer
        Template <--> Verbalizer
    end
    
    subgraph "Prompt Models"
        PromptModel["PromptModel"] --> |base class| PC["PromptForClassification"]
        PromptModel --> |base class| PG["PromptForGeneration"]
    end
    
    PLM --> PromptModel
    Template --> PromptModel
    Verbalizer --> PC
```

Sources: [pipeline_base.py:148-176](), [pipeline_base.py:223-245](), [pipeline_base.py:359-397](), [README.md:114-116]()

### PromptModel

The `PromptModel` is the central class that encapsulates a pre-trained language model and a template. It handles the forward pass of inputs through the model and produces outputs appropriate for downstream tasks.

Key characteristics:
- Wraps a pre-trained language model
- Integrates template processing into the model workflow
- Can freeze the PLM parameters if needed
- Supports two main variants:
  - `PromptForClassification`: Adds a classification head using a verbalizer
  - `PromptForGeneration`: Handles text generation tasks with appropriate loss functions

```mermaid
classDiagram
    class PromptModel {
        +plm: PreTrainedModel
        +template: Template
        +freeze_plm: bool
        +plm_eval_mode: bool
        +forward(batch)
        +prepare_model_inputs(batch)
    }
    
    class PromptForClassification {
        +verbalizer: Verbalizer
        +forward(batch)
        +extract_at_mask(outputs, batch)
    }
    
    class PromptForGeneration {
        +tokenizer: PreTrainedTokenizer
        +loss_fct: nn.CrossEntropyLoss
        +forward(batch)
        +generate(batch, **kwargs)
    }
    
    PromptModel <|-- PromptForClassification
    PromptModel <|-- PromptForGeneration
```

Sources: [pipeline_base.py:148-222](), [pipeline_base.py:223-357](), [pipeline_base.py:359-688]()

### Template

A `Template` modifies the original input text by adding prompt-specific content. It wraps the input with instructions, placeholders, and mask tokens to guide the PLM's behavior.

Key characteristics:
- Defines format for input transformation
- Supports text placeholders like `{"placeholder":"text_a"}`
- Handles mask tokens `{"mask"}` for prediction positions
- Manages special tokens and shortening logic
- Various implementations ranging from manual templates to soft/learnable templates

```mermaid
flowchart LR
    subgraph "Template Processing"
        Input["Input Example:
               text_a = 'The film was good.'"] 
        
        Template["Template:
                '{"placeholder":"text_a"} It was {"mask"}.'"]
        
        Processed["Processed Text:
                  'The film was good. It was [MASK].'"]
        
        Input --> Template --> Processed
    end
```

Sources: [prompt_base.py:22-345](), [README.md:158-167]()

### Verbalizer

A `Verbalizer` creates a mapping between the model's output space (vocabulary) and task-specific labels. It projects the probabilities of tokens at the masked positions to class labels.

Key characteristics:
- Maps label space to vocabulary space
- Supports one-to-many mappings (one class to multiple words)
- Handles multi-token labels
- Various implementations from manual to learnable verbalizers
- Optional component (not used in generation tasks)

```mermaid
flowchart LR
    subgraph "Verbalizer Mapping"
        Vocab["Model Vocabulary"] --> |Project| LabelWords["Label Words:
                                                          'bad' → negative
                                                          'good','wonderful','great' → positive"]
        
        LabelWords --> |Aggregate| Labels["Task Labels:
                                          negative, positive"]
    end
```

Sources: [prompt_base.py:350-663](), [README.md:176-186]()

## Data Flow in OpenPrompt

The following diagram illustrates how data flows through the OpenPrompt system:

```mermaid
flowchart TB
    Input["Input Example"] --> Template["Template Processing"]
    Template --> TokenWrapper["Tokenizer Wrapper"]
    TokenWrapper --> InputFeatures["Input Features"]
    InputFeatures --> PromptDL["PromptDataLoader"]
    PromptDL --> BatchData["Batched Data"]
    
    BatchData --> PromptModel["PromptModel"]
    PLM["Pre-trained LM"] --> PromptModel
    PromptModel --> ModelOutputs["Model Outputs"]
    
    subgraph "Task Output"
        ModelOutputs --> |For Classification| Verbalizer["Verbalizer"]
        ModelOutputs --> |For Generation| GenOut["Generated Text"]
        
        Verbalizer --> ClassLabels["Classification Labels"]
    end
```

Sources: [pipeline_base.py:26-144](), [README.md:203-231]()

### PromptDataLoader

The `PromptDataLoader` is responsible for preparing input data for prompt-based models.

Key characteristics:
- Extends the typical PyTorch DataLoader functionality
- Wraps dataset examples with templates
- Handles tokenization and batching
- Manages special tokens and truncation
- Supports teacher forcing for generative tasks

```mermaid
classDiagram
    class PromptDataLoader {
        +dataset: Union[Dataset, List]
        +template: Template
        +tokenizer_wrapper: TokenizerWrapper
        +batch_size: int
        +shuffle: bool
        +wrap()
        +tokenize()
    }
    
    class InputExample {
        +guid: int
        +text_a: str
        +text_b: Optional[str]
        +meta: Dict
        +label: Optional[Union[str, int]]
    }
    
    class InputFeatures {
        +input_ids: List[int]
        +attention_mask: List[int]
        +token_type_ids: List[int]
        +label: Optional[Union[str, int]]
        +to_tensor()
    }
    
    InputExample --> PromptDataLoader: processed by
    PromptDataLoader --> InputFeatures: produces
```

Sources: [pipeline_base.py:26-144](), [README.md:203-214]()

## Sample Workflow

A typical OpenPrompt workflow consists of the following steps:

1. **Define a task**: Specify classes and create `InputExample` objects
2. **Load a PLM**: Select a pre-trained language model
3. **Create a Template**: Define how inputs should be formatted
4. **Define a Verbalizer** (for classification): Map between labels and vocabulary
5. **Construct a PromptModel**: Combine PLM, Template, and Verbalizer
6. **Create a PromptDataLoader**: Prepare data for the model
7. **Train/Inference**: Perform training or inference

```mermaid
flowchart TD
    subgraph "Prompt Learning Workflow"
        Task["1. Define Task and Dataset"] --> PLM["2. Load Pre-trained LM"]
        PLM --> Template["3. Create Template"]
        Template --> Verbalizer["4. Define Verbalizer"]
        Verbalizer --> PromptModel["5. Construct PromptModel"]
        PromptModel --> DataLoader["6. Create PromptDataLoader"]
        DataLoader --> Training["7. Train/Inference"]
    end
```

Sources: [README.md:112-235](), [docs/source/notes/examples.rst:11-151]()

## Key Abstractions and Extension Points

OpenPrompt is designed to be highly extensible, with clear abstract base classes and customization points:

```mermaid
graph TD
    subgraph "Template Hierarchy"
        Template["Template (Abstract)"] --> ManualTemplate["ManualTemplate"]
        Template --> MixedTemplate["MixedTemplate"]
        Template --> PrefixTuningTemplate["PrefixTuningTemplate"]
        MixedTemplate --> SoftTemplate["SoftTemplate"]
        MixedTemplate --> PtuningTemplate["PtuningTemplate"]
    end
    
    subgraph "Verbalizer Hierarchy"
        Verbalizer["Verbalizer (Abstract)"] --> ManualVerbalizer["ManualVerbalizer"]
        Verbalizer --> SoftVerbalizer["SoftVerbalizer"]
        Verbalizer --> GenerationVerbalizer["GenerationVerbalizer"]
        Verbalizer --> ProtoVerbalizer["ProtoVerbalizer"]
        Verbalizer --> AutomaticVerbalizer["AutomaticVerbalizer"]
    end
```

The system is designed for extensibility in several ways:
1. **Custom Templates**: Create new template types by extending the `Template` base class
2. **Custom Verbalizers**: Create new verbalizers by extending the `Verbalizer` base class
3. **Custom PLM Integration**: Support for various pre-trained models through a flexible loading system
4. **Custom Tasks**: Generic architecture that can be adapted to different NLP tasks

Sources: [prompt_base.py:22-345](), [prompt_base.py:350-663](), [README.md:47-48]()

## Conclusion

The core concepts of OpenPrompt create a flexible framework for prompt-learning across various NLP tasks. By abstracting the key components (PromptModel, Template, Verbalizer) and their interactions, OpenPrompt allows researchers to focus on prompt design while providing the infrastructure needed for efficient implementation.

---

# Page: PromptModel

# PromptModel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notes/examples.rst](docs/source/notes/examples.rst)
- [docs/source/notes/verbalizer.rst](docs/source/notes/verbalizer.rst)
- [openprompt/pipeline_base.py](openprompt/pipeline_base.py)
- [openprompt/prompt_base.py](openprompt/prompt_base.py)
- [openprompt/utils/crossfit_metrics.py](openprompt/utils/crossfit_metrics.py)
- [tutorial/6.1_chinese_dataset_uer_t5.py](tutorial/6.1_chinese_dataset_uer_t5.py)

</details>



## Purpose and Overview

`PromptModel` is the central class in OpenPrompt that encapsulates a pre-trained language model (PLM) and a prompt template. It serves as the bridge between natural language prompting and underlying model operations, enabling prompt-based learning techniques. This page covers the core `PromptModel` class and its two primary variants: `PromptForClassification` and `PromptForGeneration`.

For information about templates specifically, see [Templates](#2.2). For information about verbalizers, see [Verbalizers](#2.3).

## Core Concepts

The `PromptModel` class is designed to wrap a pre-trained language model with prompt templates to facilitate prompt-learning paradigms. It manages the interaction between the input text (modified by templates) and the underlying language model.

```mermaid
classDiagram
    class PromptModel {
        +plm: PreTrainedModel
        +template: Template
        +freeze_plm: bool
        +plm_eval_mode: bool
        +__init__(plm, template, freeze_plm, plm_eval_mode)
        +forward(batch)
        +prepare_model_inputs(batch)
        +_prepare_main_input_name()
        +train(mode)
    }
    
    class nn.Module {
    }
    
    class PreTrainedModel {
    }
    
    class Template {
        +wrap_one_example()
        +process_batch()
        +post_processing_outputs()
    }
    
    nn.Module <|-- PromptModel
    PromptModel o-- PreTrainedModel : contains
    PromptModel o-- Template : contains
```

Sources: [openprompt/pipeline_base.py:148-222]()

### Key Components and Relationships

`PromptModel` integrates three principal components:

1. **Pre-trained Language Model (PLM)**: The backbone neural model (e.g., BERT, GPT, T5)
2. **Template**: Defines how to format input text with prompts
3. **Model Parameters**: Configuration for model behavior like freezing weights

```mermaid
flowchart TD
    subgraph "PromptModel Structure"
        PM["PromptModel"] --> |has| PLM["Pre-trained Language Model"]
        PM --> |has| Temp["Template"]
        PM --> |manages| Freeze["Model Freezing Options"]
        
        PLM --> |provides| Embeddings["Token Embeddings"]
        Temp --> |formats| InputText["Input Text"]
        Temp --> |inserts| MaskTokens["Mask Tokens"]
        
        InputText --> |processed into| ProcessedBatch["Processed Batch"]
        MaskTokens --> |targets for| Prediction["Prediction"]
        
        ProcessedBatch --> |fed to| PLM
        PLM --> |generates| ModelOutputs["Model Outputs"]
        ModelOutputs --> |post-processed by| Temp
        Temp --> |produces| FinalOutputs["Final Outputs"]
    end
```

Sources: [openprompt/pipeline_base.py:148-222](), [README.md:111-135]()

## PromptModel API

### Initialization Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `plm` | `PreTrainedModel` | The pre-trained language model (e.g., BERT, RoBERTa, GPT) |
| `template` | `Template` | The template object that wraps input data with prompts |
| `freeze_plm` | `bool` | Whether to freeze the parameters of the pre-trained model |
| `plm_eval_mode` | `bool` | Whether to put the pre-trained model in evaluation mode (stronger than `freeze_plm`) |

Sources: [openprompt/pipeline_base.py:158-163]()

### Key Methods

| Method | Description |
|--------|-------------|
| `forward(batch)` | Process the input batch through the model and return output logits |
| `prepare_model_inputs(batch)` | Prepare the inputs for the model, used in generation |
| `train(mode)` | Set the model to training or evaluation mode |
| `_prepare_main_input_name()` | Internal method to determine the main input name for the model |

Sources: [openprompt/pipeline_base.py:193-221]()

## PromptModel Variants

OpenPrompt provides two main specialized versions of `PromptModel` for different NLP tasks:

```mermaid
classDiagram
    class PromptModel {
        +plm: PreTrainedModel
        +template: Template
        +forward(batch)
    }
    
    class PromptForClassification {
        +verbalizer: Verbalizer
        +extract_at_mask(outputs, batch)
        +forward(batch)
        +forward_without_verbalize(batch)
    }
    
    class PromptForGeneration {
        +tokenizer: PreTrainedTokenizer
        +loss_fct: CrossEntropyLoss
        +generate(batch, **kwargs)
        +_forward(batch)
        +shift_logits_and_labels()
    }
    
    class GenerationMixin {
        +generate()
    }
    
    PromptModel <|-- PromptForClassification
    PromptModel <|-- PromptForGeneration
    GenerationMixin <|-- PromptForGeneration
```

Sources: [openprompt/pipeline_base.py:223-346](), [openprompt/pipeline_base.py:359-686]()

### PromptForClassification

`PromptForClassification` extends `PromptModel` for classification tasks. It adds a verbalizer to map model outputs to classification labels.

Key features:
- Adds a `verbalizer` component to connect model outputs with class labels
- Extracts outputs at mask positions for classification
- Processes outputs through the verbalizer to get label probabilities

Sources: [openprompt/pipeline_base.py:223-356]()

### PromptForGeneration

`PromptForGeneration` extends `PromptModel` for text generation tasks. It incorporates Hugging Face's `GenerationMixin` to enable text generation capabilities.

Key features:
- Handles text generation with various decoding strategies
- Manages token shifting for language modeling loss calculation
- Processes generation outputs for display or evaluation
- Handles encoder-decoder models and decoder-only models

Sources: [openprompt/pipeline_base.py:359-686]()

## Data Flow Through PromptModel

The following diagram illustrates how data flows through the `PromptModel`:

```mermaid
flowchart LR
    InputExample["InputExample"] --> Template["Template"]
    Template --> WrappedExample["Wrapped Example"]
    WrappedExample --> TokenizerWrapper["TokenizerWrapper"]
    TokenizerWrapper --> InputFeatures["InputFeatures"]
    InputFeatures --> PromptDataLoader["PromptDataLoader"]
    
    subgraph "PromptModel Processing"
        PromptDataLoader --> |batch| PromptModel["PromptModel"]
        PromptModel --> |process_batch| Template2["Template"]
        Template2 --> |processed batch| PLM["Pre-trained LM"]
        PLM --> |raw outputs| Template3["Template"]
        Template3 --> |post_processing_outputs| ModelOutputs["Model Outputs"]
    end
    
    subgraph "Task-Specific Processing"
        ModelOutputs --> Task["PromptForClassification/Generation"]
        Task --> |for classification| Verbalizer["Verbalizer"]
        Task --> |for generation| TokenDecoding["Token Decoding"]
        Verbalizer --> ClassLabels["Classification Labels"]
        TokenDecoding --> GeneratedText["Generated Text"]
    end
```

Sources: [openprompt/pipeline_base.py:202-214](), [openprompt/pipeline_base.py:285-302](), [openprompt/pipeline_base.py:460-481]()

## Usage Example

The following is an example of how to use `PromptModel` for a classification task:

```python
# Define a pre-trained language model
plm, tokenizer, model_config, WrapperClass = load_plm("bert", "bert-base-cased")

# Define a template
promptTemplate = ManualTemplate(
    text = '{"placeholder":"text_a"} It was {"mask"}',
    tokenizer = tokenizer,
)

# Define a verbalizer
promptVerbalizer = ManualVerbalizer(
    classes = ["negative", "positive"],
    label_words = {
        "negative": ["bad"],
        "positive": ["good", "wonderful", "great"],
    },
    tokenizer = tokenizer,
)

# Create a PromptModel for classification
promptModel = PromptForClassification(
    template = promptTemplate,
    plm = plm,
    verbalizer = promptVerbalizer,
)

# Use the model for prediction
promptModel.eval()
with torch.no_grad():
    for batch in data_loader:
        logits = promptModel(batch)
        preds = torch.argmax(logits, dim = -1)
```

Sources: [README.md:111-151](), [docs/source/notes/examples.rst:88-151]()

## Implementation Details

### Forward Method

The `forward` method in `PromptModel` is responsible for:
1. Processing the input batch through the template
2. Extracting the appropriate inputs for the PLM
3. Running the PLM on these inputs
4. Post-processing the outputs through the template

```python
def forward(self, batch: Union[Dict, InputFeatures]) -> torch.Tensor:
    batch = self.template.process_batch(batch)
    input_batch = {key: batch[key] for key in batch if key in self.forward_keys}
    outputs = self.plm(**input_batch, output_hidden_states=True)
    outputs = self.template.post_processing_outputs(outputs)
    return outputs
```

The actual implementation in `openprompt/pipeline_base.py` follows this pattern and serves as the foundational method for both classification and generation variants.

Sources: [openprompt/pipeline_base.py:202-214]()

### Model Freezing

`PromptModel` supports two levels of parameter freezing:

1. `freeze_plm`: Sets `requires_grad=False` for all PLM parameters
2. `plm_eval_mode`: Sets the PLM to evaluation mode AND freezes parameters

This flexibility allows for different training strategies:
- Full fine-tuning (no freezing)
- Prompt-only tuning (freeze PLM)
- Training with fixed dropout (plm_eval_mode)

Sources: [openprompt/pipeline_base.py:169-175]()

## Conclusion

`PromptModel` serves as the central architectural component in OpenPrompt, bridging pre-trained language models with prompt templates. It provides a flexible foundation for both classification and generation tasks through its specialized variants. The design allows for various prompt-learning strategies, from frozen model prompt-tuning to full model fine-tuning with prompts.

By effectively encapsulating the interactions between PLMs and templates, `PromptModel` enables researchers and practitioners to focus on prompt design rather than implementation details of the underlying models.

---

# Page: Templates

# Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notes/examples.rst](docs/source/notes/examples.rst)
- [docs/source/notes/verbalizer.rst](docs/source/notes/verbalizer.rst)
- [openprompt/pipeline_base.py](openprompt/pipeline_base.py)
- [openprompt/prompt_base.py](openprompt/prompt_base.py)
- [openprompt/prompts/manual_template.py](openprompt/prompts/manual_template.py)
- [openprompt/prompts/mixed_template.py](openprompt/prompts/mixed_template.py)
- [openprompt/prompts/ptuning_prompts.py](openprompt/prompts/ptuning_prompts.py)
- [openprompt/utils/crossfit_metrics.py](openprompt/utils/crossfit_metrics.py)
- [tutorial/6.1_chinese_dataset_uer_t5.py](tutorial/6.1_chinese_dataset_uer_t5.py)

</details>



Templates are a core component of the OpenPrompt framework, responsible for modifying the original input text into a format suitable for prompt-based learning with language models. A template wraps the input text with predefined patterns that contain placeholders for the input text and special tokens (such as `<mask>`) to guide the language model's prediction.

For information about specific template implementations like soft templates or prefix tuning templates, see [Template Types](#3).

## Purpose and Role in Prompt-Learning

Templates define how input text is transformed into prompts that can effectively elicit knowledge from pre-trained language models. They serve as the interface between raw input text and the language model, creating a standardized format that:

1. Places the original input in an appropriate context
2. Positions special tokens (like `<mask>`) to indicate where predictions should be made
3. Supports various prompt engineering techniques including hard prompts, soft prompts, and hybrid approaches

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        InputExample["Input Example"]
    end
    
    subgraph "Template Processing"
        Template["Template"]
        TemplateText["Template Text Pattern"]
        WrappedExample["Wrapped Example"]
    end
    
    subgraph "Code Entity Space"
        TokenizerWrapper["TokenizerWrapper"]
        InputFeatures["InputFeatures"]
        PLM["Pre-trained Language Model"]
    end
    
    InputExample --> |"wrap_one_example()"| Template
    Template --> |"contains"| TemplateText
    Template --> |"produces"| WrappedExample
    WrappedExample --> |"tokenize()"| TokenizerWrapper
    TokenizerWrapper --> |"creates"| InputFeatures
    InputFeatures --> PLM
```

Sources: [openprompt/prompt_base.py:22-298](). [openprompt/pipeline_base.py:26-139]().

## Template Base Class

All templates in OpenPrompt inherit from the `Template` base class, which provides the foundation for template functionality. This abstract class defines the interface that all template implementations must follow.

### Key Properties and Methods

| Property/Method | Description |
|-----------------|-------------|
| `text` | The template pattern containing placeholders and special tokens |
| `tokenizer` | The tokenizer used to process the template |
| `placeholder_mapping` | Maps placeholder tokens to input fields (e.g., `<text_a>` → `text_a`) |
| `wrap_one_example()` | Processes an input example through the template |
| `parse_text()` | Parses the template text into structured format |
| `process_batch()` | Processes a batch of examples for the language model |
| `get_default_loss_ids()` | Identifies which tokens in the output should be used for loss calculation |
| `get_default_shortenable_ids()` | Identifies which parts of the input can be truncated if needed |

Sources: [openprompt/prompt_base.py:22-133](). [openprompt/prompt_base.py:176-316]().

## Template Format

Templates in OpenPrompt use a special syntax that combines plain text with JSON-like markup:

```
'{"placeholder":"text_a"} It was {"mask"}'
```

### Template Syntax Elements

| Element | Syntax | Description |
|---------|--------|-------------|
| Text placeholder | `{"placeholder":"field_name"}` | Inserts text from the corresponding field in the input example |
| Mask token | `{"mask"}` | Indicates where the model should make predictions |
| Soft token | `{"soft": null}` | Defines a learnable embedding for soft prompting |
| Meta field | `{"meta":"field_name"}` | Accesses metadata fields from the input example |
| Text | Plain text | Fixed text that appears verbatim in the prompt |
| Shortenable flag | `{"shortenable": true/false}` | Marks sections that can be truncated |

The template syntax supports advanced features like referencing soft tokens through IDs, specifying multiple soft tokens, and post-processing functions.

```mermaid
graph TD
    subgraph "Template Text Components"
        TemplateString["Raw Template String"]
        ParsedElements["Parsed Elements"]
        
        subgraph "Element Types"
            PlainText["Plain Text"]
            Placeholder["Placeholder"]
            MaskToken["Mask Token"]
            SoftToken["Soft Token"]
            MetaField["Meta Field"]
        end
    end
    
    subgraph "Code Implementation Classes"
        TemplateClass["Template Class"]
        ParseText["parse_text() Method"]
        IncorporateText["incorporate_text_example()"]
        WrapExample["wrap_one_example()"]
    end
    
    TemplateString --> |"parse_text()"| ParsedElements
    ParsedElements --> PlainText
    ParsedElements --> Placeholder
    ParsedElements --> MaskToken
    ParsedElements --> SoftToken
    ParsedElements --> MetaField
    
    TemplateClass --> ParseText
    ParseText --> IncorporateText
    IncorporateText --> WrapExample
```

Sources: [openprompt/prompt_base.py:138-184](). [openprompt/prompt_base.py:95-121]().

## Types of Templates

OpenPrompt provides several template implementations to support different prompt engineering approaches:

### ManualTemplate

The basic template implementation where the template text is manually defined with placeholders for input texts and special tokens.

```python
template = ManualTemplate(
    text='{"placeholder":"text_a"} It was {"mask"}',
    tokenizer=tokenizer
)
```

### MixedTemplate

Extends the basic template to support both fixed text and soft tokens (learnable embeddings). Soft tokens can be initialized with existing vocabulary or learned from scratch.

```python
template = MixedTemplate(
    model=plm,
    tokenizer=tokenizer, 
    text='{"soft": null} {"soft": null} {"placeholder":"text_a"} {"mask"}'
)
```

### PtuningTemplate

Implements P-tuning, where soft prompts are processed through a neural network (LSTM or MLP) before being used in the template.

```python
template = PtuningTemplate(
    model=plm,
    tokenizer=tokenizer,
    prompt_encoder_type="lstm", 
    text='{"soft": null} {"soft": null} {"placeholder":"text_a"} {"mask"}'
)
```

Sources: [openprompt/prompts/manual_template.py:12-37](). [openprompt/prompts/mixed_template.py:17-193](). [openprompt/prompts/ptuning_prompts.py:11-95]().

## Template Processing Flow

Templates process input examples through several stages:

1. **Parsing the template text**: Convert the template string into structured elements
2. **Wrapping the input example**: Replace placeholders with actual input text
3. **Tokenization**: Convert the wrapped example to token IDs
4. **Batch processing**: Prepare batched inputs for the language model
5. **Post-processing**: Handle model outputs based on template structure

```mermaid
sequenceDiagram
    participant User
    participant PromptDataLoader as "PromptDataLoader"
    participant Template as "Template"
    participant TokenizerWrapper as "TokenizerWrapper"
    participant PLM as "Pre-trained LM"
    
    User->>Template: Create template with text pattern
    User->>PromptDataLoader: Create loader with dataset & template
    
    loop For each example in dataset
        PromptDataLoader->>Template: wrap_one_example(example)
        Template->>Template: parse_text()
        Template->>Template: incorporate_text_example()
        Template-->>PromptDataLoader: Wrapped example
        PromptDataLoader->>TokenizerWrapper: tokenize_one_example(wrapped_example)
        TokenizerWrapper-->>PromptDataLoader: InputFeatures
    end
    
    User->>PLM: Forward batch through model
    PLM->>Template: process_batch(batch)
    Template-->>PLM: Processed batch
    PLM-->>User: Model outputs
```

Sources: [openprompt/pipeline_base.py:26-139](). [openprompt/prompt_base.py:187-242]().

## Implementation Details

### Key Attributes of Templates

- **registered_inputflag_names**: Lists attributes like `loss_ids` and `shortenable_ids` that are broadcasted along the tokenized sentence
- **text**: The template pattern stored as a list of dictionaries after parsing
- **tokenizer**: The pre-trained tokenizer used to process the template
- **placeholder_mapping**: Maps placeholder tokens to fields in the input example

### Special Token Handling

Templates identify and handle several special token types:
- **loss_ids**: Identifies tokens used for loss calculation (typically mask tokens)
- **shortenable_ids**: Identifies parts of the input that can be truncated
- **soft_token_ids**: Identifies learnable soft tokens in the template

### Token Modification

Templates can modify tokens in several ways:
- **Replacing placeholders**: Substituting placeholders with actual input text
- **Adding soft tokens**: Inserting learnable embeddings at specified positions
- **Post-processing**: Applying transformations to inputs before/after model processing

Sources: [openprompt/prompt_base.py:47-93](). [openprompt/prompts/mixed_template.py:40-116]().

## Integration with PromptModel

Templates are a key component of the `PromptModel` class, which combines a pre-trained language model, a template, and optionally a verbalizer.

```mermaid
graph TD
    subgraph "OpenPrompt Framework Components"
        PromptModel["PromptModel"]
        PromptForClassification["PromptForClassification"]
        PromptForGeneration["PromptForGeneration"]
        
        InputExample["InputExample"]
        Template["Template"]
        Verbalizer["Verbalizer"]
        PLM["Pre-trained LM"]
        
        PromptDataLoader["PromptDataLoader"]
        TokenizerWrapper["TokenizerWrapper"]
        InputFeatures["InputFeatures"]
    end
    
    InputExample --> |"processed by"| Template
    Template --> |"component of"| PromptModel
    PLM --> |"backbone of"| PromptModel
    Verbalizer --> |"optional component of"| PromptModel
    
    PromptModel --> PromptForClassification
    PromptModel --> PromptForGeneration
    
    Template --> |"used by"| PromptDataLoader
    TokenizerWrapper --> |"used by"| PromptDataLoader
    PromptDataLoader --> |"creates"| InputFeatures
    InputFeatures --> |"fed to"| PromptModel
```

Sources: [openprompt/pipeline_base.py:148-222](). [openprompt/pipeline_base.py:223-356]().

## Examples

### Basic Template Usage

```python
# Define a template for sentiment analysis
template = ManualTemplate(
    text='{"placeholder":"text_a"} It was {"mask"}',
    tokenizer=tokenizer
)

# Create a prompt model using the template
prompt_model = PromptForClassification(
    template=template,
    plm=plm,
    verbalizer=verbalizer
)

# Load data through the template
data_loader = PromptDataLoader(
    dataset=dataset,
    tokenizer=tokenizer,
    template=template,
    tokenizer_wrapper_class=WrapperClass
)
```

### Mixed Template with Soft Tokens

```python
# Create a template with soft tokens
template = MixedTemplate(
    model=plm,
    tokenizer=tokenizer,
    text='{"soft": null} {"soft": null} {"placeholder":"text_a"} {"mask"}'
)

# Use the template in a prompt model
prompt_model = PromptForClassification(
    template=template,
    plm=plm,
    verbalizer=verbalizer
)
```

Sources: [README.md:126-134](). [docs/source/notes/examples.rst:59-73]().

## Best Practices

1. **Choose the appropriate template type** based on your task:
   - `ManualTemplate` for simple prompt engineering
   - `MixedTemplate` for combining hard and soft prompts
   - `PtuningTemplate` for neural prompt tuning

2. **Be mindful of template length** as very long templates might be truncated based on the model's maximum sequence length

3. **Use shortenable flags** to indicate which parts of the template can be truncated if needed

4. **Consider the placement of mask tokens** carefully, as their position affects what the model predicts

5. **Test different template formulations** as the exact wording can significantly impact performance

Sources: [README.md:158-233](). [openprompt/pipeline_base.py:30-43]().

## Advanced Usage

### Custom Templates

You can create custom templates by subclassing the `Template` base class and implementing required methods:

```python
class MyCustomTemplate(Template):
    def __init__(self, tokenizer, text, **kwargs):
        super().__init__(tokenizer=tokenizer, **kwargs)
        self.text = text
        
    def on_text_set(self):
        # Process the template text
        self.text = self.parse_text(self.text)
        
    # Additional custom functionality
```

### Template Loading from Files

Templates can be loaded from files to facilitate sharing and reuse:

```python
template = ManualTemplate(tokenizer=tokenizer).from_file(
    path="path/to/template.txt",
    choice=0  # Select specific template if file contains multiple
)
```

Sources: [openprompt/prompt_base.py:300-316](). [openprompt/prompt_base.py:175-242]().

---

# Page: Verbalizers

# Verbalizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notes/examples.rst](docs/source/notes/examples.rst)
- [docs/source/notes/verbalizer.rst](docs/source/notes/verbalizer.rst)
- [experiments/classification_proto_verbalizer.yaml](experiments/classification_proto_verbalizer.yaml)
- [experiments/classification_soft_verbalizer.yaml](experiments/classification_soft_verbalizer.yaml)
- [openprompt/pipeline_base.py](openprompt/pipeline_base.py)
- [openprompt/prompt_base.py](openprompt/prompt_base.py)
- [openprompt/prompts/generation_verbalizer.py](openprompt/prompts/generation_verbalizer.py)
- [openprompt/prompts/prototypical_verbalizer.py](openprompt/prompts/prototypical_verbalizer.py)
- [openprompt/prompts/soft_verbalizer.py](openprompt/prompts/soft_verbalizer.py)
- [openprompt/protoverb_trainer.py](openprompt/protoverb_trainer.py)
- [openprompt/utils/crossfit_metrics.py](openprompt/utils/crossfit_metrics.py)
- [scripts/Typing/FewNERD/manual_template.txt](scripts/Typing/FewNERD/manual_template.txt)
- [tutorial/6.1_chinese_dataset_uer_t5.py](tutorial/6.1_chinese_dataset_uer_t5.py)

</details>



Verbalizers are a key component in the OpenPrompt framework, serving as a bridge between the continuous output space of pretrained language models (PLMs) and the discrete label space of downstream tasks. They project the original labels (e.g., "positive", "negative") to words in the vocabulary (called label words), which are then used to compute probabilities over the target classes.

For information about Templates, which work together with Verbalizers, see [Templates](#2.2).

## Verbalizer Overview

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        LabelWords["Label Words"]
        ProbableLabelWords["Probable Label Words"]
    end

    subgraph "Code Entity Space"
        Verbalizer["Verbalizer Class"]
        ManualVerbalizer["ManualVerbalizer"]
        SoftVerbalizer["SoftVerbalizer"]
        ProtoVerbalizer["ProtoVerbalizer"]
        GenerationVerbalizer["GenerationVerbalizer"]
        One2oneVerbalizer["One2oneVerbalizer"]
        AutomaticVerbalizer["AutomaticVerbalizer"]
    end

    subgraph "Model Output Space"
        MaskedTokenLogits["Masked Token Logits"]
        ClassLogits["Class Logits"]
    end

    Verbalizer -->|"project()"| ClassLogits
    MaskedTokenLogits -->|"input to"| Verbalizer
    
    Verbalizer --> ManualVerbalizer
    Verbalizer --> SoftVerbalizer
    Verbalizer --> ProtoVerbalizer
    Verbalizer --> GenerationVerbalizer
    Verbalizer --> One2oneVerbalizer
    Verbalizer --> AutomaticVerbalizer
    
    LabelWords -->|"mapped to"| Verbalizer
    Verbalizer -->|"compute likelihood"| ProbableLabelWords
```

Sources: [openprompt/prompt_base.py:350-376](), [README.md:69-71]()

In the prompt-learning paradigm, verbalizers connect model outputs at the masked positions to class labels by defining a mapping between vocabulary words and target classes. For example, in sentiment analysis, a verbalizer might map the "positive" class to words like "good", "wonderful", and "great", and the "negative" class to words like "bad".

## The Verbalizer Base Class

The `Verbalizer` class is an abstract base class that defines the interface for all verbalizer implementations:

```mermaid
classDiagram
    class Verbalizer {
        +tokenizer: PreTrainedTokenizer
        +classes: List[str]
        +num_classes: int
        +label_words
        +generate_parameters()
        +process_logits()
        +process_outputs()
        +project()
        +aggregate()
        +normalize()
        +gather_outputs()
    }
    
    note for Verbalizer "Abstract base class for all verbalizers\nMaps classes to vocabulary words"
```

Sources: [openprompt/prompt_base.py:350-597]()

The core responsibilities of a verbalizer include:

1. **Mapping labels to words**: The verbalizer maintains a mapping from class labels to corresponding words in the vocabulary.
2. **Processing model outputs**: It processes the logits from the PLM to get probabilities over the classes.
3. **Generating parameters**: For parametric verbalizers, this creates the parameters for the mapping.

Key methods in the base class:

- `project(logits)`: Projects logits over the entire vocabulary to logits of the label words
- `process_outputs(outputs, batch)`: Processes the model's output to get the final logits
- `gather_outputs(outputs)`: Retrieves useful parts from the model's output
- `aggregate(label_words_logits)`: Aggregates logits when multiple words represent a single label
- `normalize(logits)`: Normalizes logits to get probabilities

Sources: [openprompt/prompt_base.py:447-545]()

## Types of Verbalizers

OpenPrompt implements several specialized verbalizers for different scenarios:

```mermaid
flowchart TD
    subgraph "Verbalizer Hierarchy"
        Verbalizer["Verbalizer (Base Class)"]
        ManualVerbalizer["ManualVerbalizer"]
        SoftVerbalizer["SoftVerbalizer"]
        ProtoVerbalizer["ProtoVerbalizer"]
        GenerationVerbalizer["GenerationVerbalizer"]
        One2oneVerbalizer["One2oneVerbalizer"]
        AutomaticVerbalizer["AutomaticVerbalizer"]
        
        Verbalizer --> ManualVerbalizer
        Verbalizer --> SoftVerbalizer
        Verbalizer --> ProtoVerbalizer
        Verbalizer --> GenerationVerbalizer
        Verbalizer --> One2oneVerbalizer
        Verbalizer --> AutomaticVerbalizer
    end
    
    subgraph "Properties"
        direction LR
        ManualFixed["Manual Fixed Mapping"]
        Learnable["Learnable Parameters"]
        Prototype["Prototype-based"]
        GenerationBased["For Generation Tasks"]
    end
    
    ManualVerbalizer --- ManualFixed
    SoftVerbalizer --- Learnable
    ProtoVerbalizer --- Prototype
    GenerationVerbalizer --- GenerationBased
```

Sources: [openprompt/prompts/soft_verbalizer.py](), [openprompt/prompts/prototypical_verbalizer.py](), [openprompt/prompts/generation_verbalizer.py]()

### ManualVerbalizer

A basic verbalizer where the mapping between classes and label words is manually defined. This is the simplest form of verbalizer.

### SoftVerbalizer

The implementation of the verbalizer in [WARP](https://aclanthology.org/2021.acl-long.381/) paper. Unlike the manual verbalizer, the SoftVerbalizer contains learnable parameters, allowing the mapping between labels and words to be learned during training.

Key features:
- Uses the head of the PLM as initialization
- Contains learnable parameters for mapping
- Optimizes the mapping during training

Sources: [openprompt/prompts/soft_verbalizer.py:21-191]()

### ProtoVerbalizer

Implements the prototypical verbalizer from [Prototypical Verbalizer for Prompt-based Few-shot Tuning](https://arxiv.org/pdf/2104.08691v1.pdf). This verbalizer is particularly useful in few-shot learning scenarios.

Key features:
- Learns prototypical representations for each class
- Uses similarity between examples and prototypes for classification
- Can be combined with manual verbalizers through ensemble

Sources: [openprompt/prompts/prototypical_verbalizer.py:21-346](), [openprompt/protoverb_trainer.py:33-163]()

### GenerationVerbalizer

Useful when the label prediction is better defined by a piece of input text rather than fixed words. This is particularly useful for tasks like coreference resolution or when combined with the "All NLP Tasks Are Generation Tasks" paradigm.

Key features:
- Makes any piece of text the target text
- Allows for dynamic label definitions
- Supports integration with metadata from input examples

Sources: [openprompt/prompts/generation_verbalizer.py:18-188]()

## How Verbalizers Work in the Pipeline

Verbalizers are a critical component in the prompt-learning pipeline, working together with Templates and PLMs:

```mermaid
flowchart LR
    subgraph "Prompt Learning Pipeline"
        InputExample["InputExample"] -->|wrapped by| Template["Template"]
        Template -->|tokenized| TokenizedInput["Tokenized Input"]
        TokenizedInput -->|fed to| PLM["Pre-trained LM"]
        PLM -->|produces| MaskedTokenLogits["Masked Token Logits"]
        MaskedTokenLogits -->|processed by| Verbalizer["Verbalizer"]
        Verbalizer -->|outputs| ClassLogits["Class Logits"]
        ClassLogits -->|argmax| Prediction["Prediction"]
    end
```

Sources: [openprompt/pipeline_base.py:148-597]()

The process flow works as follows:

1. The `Template` wraps the input example and adds mask tokens.
2. The wrapped input is tokenized and fed to the PLM.
3. The PLM produces logits for all tokens, including the masked positions.
4. The verbalizer extracts the logits at masked positions.
5. It then projects these logits to label word probabilities.
6. Finally, it aggregates these probabilities to get the final class logits.

Within `PromptForClassification`, the verbalizer's pipeline looks like:

```mermaid
flowchart TD
    subgraph "Verbalizer Processing Pipeline"
        ModelOutputs["Model Outputs"] -->|"gather_outputs()"| LogitsOverVocab["Logits Over Vocabulary"]
        LogitsOverVocab -->|"extract_at_mask()"| MaskLogits["Logits at Mask Positions"]
        MaskLogits -->|"process_outputs()"| LabelWordLogits["Label Word Logits"]
        LabelWordLogits -->|"project()"| ProjectedLogits["Projected Logits"]
        ProjectedLogits -->|"normalize()"| Probabilities["Normalized Probabilities"]
        Probabilities -->|"aggregate()"| ClassLogits["Class Logits"]
    end
```

Sources: [openprompt/pipeline_base.py:285-302]()

## Creating and Using Verbalizers

### Specifying Label Words

There are multiple ways to specify label words for a verbalizer:

1. **As a list**: Simple mapping where position in the list corresponds to class index
   ```python
   ["politics", "technology"]  # For a two-class problem
   ```

2. **As a nested list**: For multiple words per class
   ```python
   [["bad", "terrible"], ["good", "wonderful", "great"]]  # Multiple words for each class
   ```

3. **As a dictionary**: Explicit mapping from class names to label words
   ```python
   {
       "negative": ["bad"],
       "positive": ["good", "wonderful", "great"]
   }
   ```

Sources: [README.md:177-186](), [docs/source/notes/verbalizer.rst:1-106]()

### Loading from Files

Verbalizers can be loaded from various file formats:

1. **JSON/JSONL files**: For dictionary format
2. **TXT/CSV files**: For list format (comma-separated words, one class per line)

Example of loading from a file:

```python
verbalizer = ManualVerbalizer(
    tokenizer=tokenizer,
    classes=classes
).from_file(file_path="path/to/verbalizer.txt", choice=0)
```

Sources: [docs/source/notes/verbalizer.rst:50-111]()

### Basic Usage Example

Here's a simplified example of creating and using a verbalizer:

```python
# Define classes for sentiment analysis
classes = ["negative", "positive"]

# Create a manual verbalizer
verbalizer = ManualVerbalizer(
    tokenizer=tokenizer,
    classes=classes,
    label_words={
        "negative": ["bad"],
        "positive": ["good", "wonderful", "great"]
    }
)

# Use in a prompt model
prompt_model = PromptForClassification(
    template=template,
    plm=plm,
    verbalizer=verbalizer
)

# Make predictions
with torch.no_grad():
    logits = prompt_model(batch)
    preds = torch.argmax(logits, dim=-1)
```

Sources: [README.md:128-151](), [README.md:177-186]()

## Advanced Verbalizer Topics

### Generation-Based Tasks

The `GenerationVerbalizer` allows treating any NLP task as a generation task. This is particularly useful for tasks where the output is a text span rather than a class label.

Example usage:

```python
label_words = {0: ["no", "{'meta':'explanation'}"], 1: ["yes", "{'meta':'explanation'}"]}
verbalizer = GenerationVerbalizer(tokenizer, classes=None, is_rule=True, label_words=label_words)
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-188](), [README.md:40-42]()

### Prototypical Learning

The `ProtoVerbalizer` learns prototypical representations for each class, which is especially useful in few-shot scenarios:

```python
verbalizer = ProtoVerbalizer(
    tokenizer=tokenizer,
    model=model,
    classes=classes,
    lr=0.01,
    mid_dim=64,
    epochs=30,
    multi_verb="multi"  # Combine with manual verbalizer
)
```

Key methods include:
- `train_proto()`: Trains the prototypical representations
- `sim()`: Computes similarity between examples and prototypes
- `pcl_loss()`: Prototypical contrastive learning loss

Sources: [openprompt/prompts/prototypical_verbalizer.py:21-346](), [experiments/classification_proto_verbalizer.yaml:1-69]()

### Ensemble Techniques

The `ProtoVerbalizer` also supports ensemble techniques by combining manual and prototypical approaches:

```mermaid
flowchart TD
    subgraph "Ensemble Verbalizer"
        ManualLogits["Manual Verbalizer Logits"] -->|"scale()"| ScaledManual["Scaled Manual Logits"]
        ProtoLogits["Proto Verbalizer Logits"] -->|"scale()"| ScaledProto["Scaled Proto Logits"]
        ScaledManual -->|"mean()"| EnsembleLogits["Ensemble Logits"]
        ScaledProto -->|"mean()"| EnsembleLogits
    end
```

Sources: [openprompt/prompts/prototypical_verbalizer.py:250-262]()

## Conclusion

Verbalizers are a crucial component in the OpenPrompt framework, enabling the connection between continuous model outputs and discrete class labels. They offer various approaches from simple manual mappings to sophisticated learned representations, making them adaptable to different tasks and learning scenarios.

The flexibility of OpenPrompt's verbalizer system allows for innovative approaches to prompt-learning, such as treating all tasks as generation tasks or using prototypical learning for few-shot scenarios.

---

# Page: Template Types

# Template Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/prompts/manual_template.py](openprompt/prompts/manual_template.py)
- [openprompt/prompts/mixed_template.py](openprompt/prompts/mixed_template.py)
- [openprompt/prompts/ptuning_prompts.py](openprompt/prompts/ptuning_prompts.py)

</details>



## Purpose and Scope

This page documents the various template implementations available in OpenPrompt. Templates are a critical component of prompt-based learning, responsible for formatting the input into a structure suitable for language models. OpenPrompt offers a range of template types with varying capabilities, from basic text templates to advanced soft prompting approaches.

For information about the foundational concept of templates, see [Templates](#2.2). For verbalizer implementations, see [Verbalizer Types](#4).

## Template Hierarchy

Templates in OpenPrompt follow a class hierarchy that provides progressive levels of complexity and capabilities. All template types inherit from the base `Template` class, with increasingly sophisticated implementations building on simpler ones.

```mermaid
classDiagram
    class Template {
        +tokenizer: PreTrainedTokenizer
        +placeholder_mapping: dict
        +register_inputflag_names()
        +wrap_one_example()
        +process_batch()
    }
    class ManualTemplate {
        +text: str
        +parse_text()
        +on_text_set()
    }
    class MixedTemplate {
        +text: str
        +soft_token_ids: List
        +prepare()
        +parse_text()
        +process_batch()
    }
    class PtuningTemplate {
        +prompt_encoder_type: str
        +generate_parameters()
        +process_batch()
    }
    class SoftTemplate
    class PrefixTuningTemplate
    
    Template <|-- ManualTemplate
    Template <|-- MixedTemplate
    MixedTemplate <|-- SoftTemplate
    MixedTemplate <|-- PtuningTemplate
    Template <|-- PrefixTuningTemplate
```

Sources: [openprompt/prompts/manual_template.py:12-38](), [openprompt/prompts/mixed_template.py:17-193](), [openprompt/prompts/ptuning_prompts.py:11-95]()

## Data Flow with Templates

The following diagram illustrates how templates fit into the data processing flow of OpenPrompt:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        InputExample["InputExample (text_a, text_b, etc.)"]
    end
    
    subgraph "Prompt Engineering Space"
        Template["Template class"]
        InputExample --> |"wrap_one_example()"| Template
        Template --> |"on_text_set()"| ParsedText["Parsed template text"]
        ParsedText --> |"creates"| InputFeatures["InputFeatures (input_ids, etc.)"]
    end
    
    subgraph "Model Space"
        InputFeatures --> |"process_batch()"| ProcessedFeatures["Modified features for model"]
        ProcessedFeatures --> |"forward to"| PLM["Pre-trained Language Model"]
    end
```

Sources: [openprompt/prompts/manual_template.py:12-38](), [openprompt/prompts/mixed_template.py:181-193]()

## Base Template Class

All template implementations inherit from the abstract `Template` class, which defines the core functionality:

- Stores the tokenizer for processing text
- Defines placeholder mapping for replacing variables like `<text_a>`
- Implements methods for processing inputs
- Handles the transformation of examples to features

## Manual Template

`ManualTemplate` is the simplest template type in OpenPrompt, providing basic text-based prompt engineering capabilities.

### Key Features

- Designed for hand-crafted prompts with fixed text
- Uses placeholder tokens like `<text_a>` to indicate where original input text should be inserted
- No learnable parameters - templates are fixed after definition
- Suitable for traditional prompt engineering approaches

### Implementation

The `ManualTemplate` class takes a text string with placeholders and tokenizes it appropriately:

```python
# Example usage
template = ManualTemplate(
    tokenizer=tokenizer,
    text="<text_a> It was <mask>.",
    placeholder_mapping={'<text_a>': 'text_a'}
)
```

Sources: [openprompt/prompts/manual_template.py:12-38]()

## Mixed Template

`MixedTemplate` extends manual templates by introducing support for "soft tokens" - tokens with learnable embeddings - alongside regular text.

### Key Features

- Supports both fixed text and soft tokens
- Allows for complex template formats via JSON-like syntax
- Can initialize soft token embeddings from existing vocabulary
- Enables more flexible prompt optimization
- Maintains compatibility with manual templates

### Implementation

`MixedTemplate` introduces complex parsing logic to handle both text and soft tokens:

```mermaid
flowchart TD
    subgraph "MixedTemplate Implementation"
        Text["Template text string"]
        Text --> |"parse_text()"| ParsedPieces["List of template pieces"]
        ParsedPieces --> |"prepare()"| TokenMappings["Soft token mappings"]
        TokenMappings --> |"creates"| SoftEmbeddings["Soft token embeddings"]
        SoftEmbeddings --> |"process_batch()"| ModifiedEmbeds["Modified input embeddings"]
    end
```

The `MixedTemplate` uses a special syntax to define templates with soft tokens:

```
"{'soft': None} {'soft': 'the', 'soft_id': 1} <text_a> {'soft': 'it'} {'mask'}"
```

In this example:
- `{'soft': None}` creates a new soft token with learnable embedding
- `{'soft': 'the'}` initializes a soft token with the embedding of "the"
- `{'soft_id': 1}` refers to a previously defined soft token

Sources: [openprompt/prompts/mixed_template.py:17-193]()

## P-tuning Template

`PtuningTemplate` extends the `MixedTemplate` to implement the P-tuning approach to prompt learning.

### Key Features

- Implements continuous prompt embeddings with neural networks
- Supports different prompt encoder types (LSTM or MLP)
- Uses a parameterized network to generate soft token embeddings
- Allows for more efficient optimization of prompts

### Implementation

`PtuningTemplate` adds several key components to enhance soft token processing:

```mermaid
flowchart LR
    subgraph "P-tuning Components"
        NewEmbs["New token embeddings"]
        EncoderHead["Prompt encoder (LSTM/MLP)"]
        MLP["MLP head"]
        NewEmbs --> EncoderHead
        EncoderHead --> MLP
        MLP --> |"replace in"| InputEmbeddings["Input embeddings"]
    end
```

The P-tuning approach uses either an LSTM or MLP to transform the initial embeddings:

```python
# LSTM encoder (bidirectional)
self.new_lstm_head = nn.LSTM(
    input_size=self.embedding_size,
    hidden_size=self.embedding_size,
    num_layers=2,
    bidirectional=True,
    batch_first=True
)

# MLP encoder
self.new_mlp_head = nn.Sequential(
    nn.Linear(self.embedding_size, self.embedding_size),
    nn.ReLU(),
    nn.Linear(self.embedding_size, self.embedding_size)
)
```

Sources: [openprompt/prompts/ptuning_prompts.py:11-95]()

## Soft Template

`SoftTemplate` extends `MixedTemplate` to implement fully soft prompting, where the entire template consists of learnable embeddings.

### Key Features

- Full template consists of soft tokens
- No fixed text in the template
- Enables complete optimization of the prompt
- Can be initialized from text or randomly

## Prefix Tuning Template

`PrefixTuningTemplate` implements the prefix-tuning approach where prompts are inserted as prefixes to attention layers.

### Key Features

- Operates at deeper layers in the transformer model
- Adds prompt parameters to each transformer layer
- More powerful than embedding-layer-only approaches
- Supports different initialization strategies

## Template Selection Guide

Choosing the right template type depends on your specific use case:

| Template Type | When to Use | Key Benefits | Limitations |
|---------------|-------------|--------------|------------|
| ManualTemplate | Traditional prompt engineering, zero-shot/few-shot | Simple, transparent, no training needed | Fixed templates, limited by vocabulary |
| MixedTemplate | Hybrid approaches, partial prompt tuning | Flexibility, mix of discrete and continuous tokens | More complex to configure |
| PtuningTemplate | Few-shot learning with parameter-efficient tuning | Better performance with fewer examples, compact | Requires training, less interpretable |
| SoftTemplate | Complete prompt optimization | Highly optimizable, not constrained by vocabulary | Requires more training, not human-readable |
| PrefixTuningTemplate | Higher performance prompt tuning | Most powerful, adds prompts at all layers | Most complex, highest computational cost |

## Integration with PromptModel

Templates interact with the `PromptModel` class, which uses them to format inputs for the pre-trained language model:

```mermaid
sequenceDiagram
    participant InputExample
    participant Template
    participant PromptDataLoader
    participant PromptModel
    participant PLM as "Pre-trained LM"
    
    InputExample->>Template: Provide raw text
    Template->>Template: Apply template formatting
    Template->>PromptDataLoader: Generate input features
    PromptDataLoader->>PromptModel: Provide batched inputs
    PromptModel->>Template: Process batch
    Template->>PromptModel: Return modified embeddings
    PromptModel->>PLM: Forward to language model
```

Sources: [openprompt/prompts/mixed_template.py:181-193](), [openprompt/prompts/ptuning_prompts.py:74-95]()

---

# Page: Manual Templates

# Manual Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/prompts/manual_template.py](openprompt/prompts/manual_template.py)
- [openprompt/prompts/mixed_template.py](openprompt/prompts/mixed_template.py)
- [openprompt/prompts/ptuning_prompts.py](openprompt/prompts/ptuning_prompts.py)

</details>



## Purpose and Scope

Manual Templates provide the simplest form of template definition in the OpenPrompt framework. They allow users to explicitly define text patterns with placeholders that are filled with input text during prompt-based learning. Unlike more complex template types that include learnable components (see [Soft Templates](#3.3), [Mixed Templates](#3.2), and [Prefix Tuning Templates](#3.4)), Manual Templates use only fixed text defined by the user.

## Overview

Manual Templates serve as a fundamental building block in prompt-based learning, providing a way to wrap input examples with prompt text. They implement the base `Template` class and focus on text-only prompting without any learnable parameters.

```mermaid
graph TD
    subgraph "Template Hierarchy"
        Template["Template (Abstract Base Class)"] --> ManualTemplate["ManualTemplate (Fixed Text)"]
        Template --> MixedTemplate["MixedTemplate (Fixed + Soft Tokens)"]
        MixedTemplate --> SoftTemplate["SoftTemplate (Learnable Tokens)"]
        MixedTemplate --> PtuningTemplate["PtuningTemplate (P-Tuning)"]
    end
```

Sources: [openprompt/prompts/manual_template.py:12-38]()

## Key Components and Functionality

### Class Definition

`ManualTemplate` is defined with the following key attributes:

```mermaid
classDiagram
    class Template {
        <<Abstract>>
        +tokenizer: PreTrainedTokenizer
        +placeholder_mapping: dict
    }
    class ManualTemplate {
        +tokenizer: PreTrainedTokenizer
        +text: str
        +placeholder_mapping: dict
        +registered_inputflag_names: List[str]
        +on_text_set()
    }
    Template <|-- ManualTemplate
```

Sources: [openprompt/prompts/manual_template.py:12-38]()

### Registered Input Flags

ManualTemplate registers two essential input flags:
- `loss_ids`: Identifies which tokens should be considered for computing the loss
- `shortenable_ids`: Identifies which parts of the input can be shortened if the overall sequence exceeds the model's maximum length

These flags control how the template interacts with inputs during processing.

Sources: [openprompt/prompts/manual_template.py:20-21]()

## Template Text Format

Manual Templates use a string-based format where:
1. Regular text is included verbatim in the prompt
2. Special placeholders (e.g., `<text_a>`, `<text_b>`) are replaced with actual input text
3. Special token `<mask>` is typically used to indicate prediction positions

The template text can include placeholders that will be replaced with the corresponding fields from `InputExample` objects during processing.

```mermaid
flowchart LR
    subgraph "Template Text Processing"
        TemplateString["Template String\n'<text_a> It was <mask>'"] --> ParsedTemplate["Parsed Template Structure"]
        ParsedTemplate --> ProcessedSequence["Final Token Sequence"]
        InputExample["InputExample\n(text_a: 'The movie is great')"] --> ProcessedSequence
    end
```

Sources: [openprompt/prompts/manual_template.py:30-38]()

## Internal Workflow

When a Manual Template is initialized and its text is set:

1. The constructor receives a tokenizer, template text, and placeholder mapping
2. The `on_text_set` method calls `parse_text` to convert the string template into a structured format
3. During data processing, the structured template is applied to input examples, replacing placeholders with actual content

```mermaid
sequenceDiagram
    participant User
    participant ManualTemplate
    participant Tokenizer
    participant InputExample
    
    User->>ManualTemplate: Create with text="<text_a> is <mask>"
    ManualTemplate->>ManualTemplate: on_text_set()
    ManualTemplate->>ManualTemplate: parse_text(text)
    User->>ManualTemplate: Process input example
    ManualTemplate->>InputExample: Get text_a content
    InputExample->>ManualTemplate: Return "The movie" 
    ManualTemplate->>Tokenizer: Tokenize "The movie is [MASK]"
    Tokenizer->>ManualTemplate: Return tokens
    ManualTemplate->>User: Return InputFeatures
```

Sources: [openprompt/prompts/manual_template.py:31-38]()

## Comparison with Other Template Types

The ManualTemplate differs from other templates in OpenPrompt in several key ways:

| Template Type | Key Characteristics | Learnable Parameters | Use Case |
|--------------|---------------------|----------------------|----------|
| ManualTemplate | Fixed text with placeholders | None | Simple prompting scenarios |
| MixedTemplate | Combines hard text and soft tokens | Soft token embeddings | Hybrid prompting with some trainable components |
| SoftTemplate | Primarily soft/virtual tokens | All prompt tokens | Fully trainable prompt learning |
| PtuningTemplate | Continuous prompts with encoder | Embeddings with LSTM/MLP heads | P-tuning style continuous prompt tuning |

Sources: [openprompt/prompts/manual_template.py:12-38](), [openprompt/prompts/mixed_template.py:17-193](), [openprompt/prompts/ptuning_prompts.py:11-95]()

## Template Processing Pipeline

The following diagram illustrates how a Manual Template transforms input examples into features that can be processed by a language model:

```mermaid
flowchart LR
    subgraph "Manual Template Processing"
        Input["InputExample\n(text_a, text_b, etc.)"] --> ApplyTemplate["Apply Template\n(Replace placeholders)"]
        ApplyTemplate --> TokenizeText["Tokenize Text\n(Convert to token IDs)"]
        TokenizeText --> GenerateFlags["Generate Input Flags\n(loss_ids, shortenable_ids)"]
        GenerateFlags --> InputFeatures["InputFeatures\n(input_ids, attention_mask, etc.)"]
    end
```

Sources: [openprompt/prompts/manual_template.py:12-38]()

## Usage Example

To use a ManualTemplate in the OpenPrompt framework, you would typically:

1. Define your template text with placeholders
2. Create a ManualTemplate instance with your text and tokenizer
3. Use this template in a PromptModel for your task

For example, a sentiment classification task might use a template like:
```
<text_a> It was <mask>.
```

Where `<text_a>` would be replaced with a movie review and `<mask>` would be predicted by the model as "great", "terrible", etc.

## Template Inheritance and Extension

Manual Templates serve as a foundation for more complex template types in OpenPrompt. The inheritance structure is:

```mermaid
graph TD
    subgraph "Template Class Hierarchy"
        Template["Template (Base Class)"]
        ManualTemplate["ManualTemplate"]
        MixedTemplate["MixedTemplate"]
        PtuningTemplate["PtuningTemplate"]
        
        Template --> ManualTemplate
        Template --> MixedTemplate
        MixedTemplate --> PtuningTemplate
    end
```

This hierarchical design allows for progressive addition of capabilities while maintaining compatibility with the core template interface.

Sources: [openprompt/prompts/manual_template.py:12-38](), [openprompt/prompts/mixed_template.py:17-193](), [openprompt/prompts/ptuning_prompts.py:11-95]()

## Data Flow with ManualTemplate

The following diagram shows the typical data flow when using ManualTemplate in the OpenPrompt ecosystem:

```mermaid
flowchart LR
    subgraph "NLP Task Data Flow"
        DatasetInput["Dataset (Raw Examples)"] --> InputExample["InputExample Objects"]
        InputExample --> ManualTemplateProcessing["ManualTemplate Processing"]
        ManualTemplateProcessing --> InputFeatures["InputFeatures"]
        InputFeatures --> PromptDataLoader["PromptDataLoader"]
        PromptDataLoader --> PromptModel["PromptModel"]
        PromptModel --> TaskOutput["Task Output (Classification/Generation)"]
    end
```

Sources: [openprompt/prompts/manual_template.py:12-38]()

## Limitations and Extension Points

The key limitation of ManualTemplate is its lack of learnable parameters. For templates that require learning:

1. Use MixedTemplate for a combination of fixed text and learnable tokens
2. Use SoftTemplate for fully learnable prompts
3. Use PtuningTemplate for P-tuning style prompt optimization

Manual Templates provide a simple but effective starting point for prompt-based learning and can be especially useful in few-shot and zero-shot learning scenarios where prompt engineering is done manually.

---

# Page: Mixed Templates

# Mixed Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/prompts/manual_template.py](openprompt/prompts/manual_template.py)
- [openprompt/prompts/mixed_template.py](openprompt/prompts/mixed_template.py)
- [openprompt/prompts/ptuning_prompts.py](openprompt/prompts/ptuning_prompts.py)

</details>



## Purpose and Scope

This page documents the Mixed Template system in OpenPrompt, which enables templates containing both fixed text (hard tokens) and learnable embeddings (soft tokens). Mixed Templates serve as a foundation for various prompt tuning methods that require learnable components within prompts.

For information about basic manual templates without learnable components, see [Manual Templates](#3.1). For specific implementations of soft templates built on the Mixed Template foundation, see [Soft Templates](#3.3) and [Prefix Tuning Templates](#3.4).

Sources: [openprompt/prompts/mixed_template.py:17-24](). [openprompt/prompts/ptuning_prompts.py:11-19]().

## Overview

Mixed Templates extend the basic Template concept by allowing parts of the prompt to be parameterized as learnable embeddings. This provides flexibility for prompt engineering, where some template components can be fixed text while others can be optimized during training.

```mermaid
graph TD
    subgraph "Template Hierarchy"
        Template["Template (Base Class)"]
        Template --> ManualTemplate["ManualTemplate\n(Fixed Text Only)"]
        Template --> MixedTemplate["MixedTemplate\n(Mixed Fixed & Soft Tokens)"]
        Template --> PrefixTuningTemplate["PrefixTuningTemplate"]
        
        MixedTemplate --> SoftTemplate["SoftTemplate"]
        MixedTemplate --> PtuningTemplate["PtuningTemplate"]
    end
```

**Template Type Comparison**

| Template Type | Learnable Components | Fixed Text | Purpose |
|---------------|---------------------|------------|---------|
| ManualTemplate | No | Yes | Manual prompt engineering with fixed text |
| MixedTemplate | Yes | Yes | Prompts with both fixed and learnable components |
| SoftTemplate | Yes | Optional | Fully or mostly soft prompts |
| PtuningTemplate | Yes (with encoder) | Optional | P-tuning implementation with LSTM/MLP encoder |

Sources: [openprompt/prompts/mixed_template.py:17-24](), [openprompt/prompts/ptuning_prompts.py:11-19]().

## Internal Structure

The `MixedTemplate` class extends the base `Template` class but introduces several key components to handle soft tokens:

```mermaid
classDiagram
    class Template {
        +tokenizer: PreTrainedTokenizer
        +placeholder_mapping: dict
        +parse_text(text: str)
    }
    
    class MixedTemplate {
        +model: PreTrainedModel
        +tokenizer: PreTrainedTokenizer
        +text: str
        +soft_token_ids: List[int]
        +num_soft_token: int
        +raw_embedding: Embedding
        +soft_embedding: Embedding
        +embedding_size: int
        +prepare()
        +process_batch()
        +on_text_set()
    }
    
    Template <|-- MixedTemplate
```

Key components of `MixedTemplate`:
- `raw_embedding`: Reference to the PLM's input embedding layer
- `soft_embedding`: New embedding layer for soft tokens
- `soft_token_ids`: Mapping of positions to soft token IDs in the template
- `num_soft_token`: Total number of unique soft tokens

Sources: [openprompt/prompts/mixed_template.py:17-43](). [openprompt/prompts/mixed_template.py:103-111]().

## Template Format and Parsing

Mixed Templates use a special syntax to define template structure with both hard and soft tokens:

```mermaid
flowchart LR
    subgraph "Template Text Parsing"
        Text["Mixed Template Text\n(String Format)"] --> Parser["parse_text()\nmethod"]
        Parser --> Structured["Structured Template\n(List of Dictionaries)"]
        Structured --> Prepare["prepare()\nmethod"]
        Prepare --> Ready["Ready Template\nwith prepared embeddings"]
    end
```

### Template Syntax

The template text format uses special tokens enclosed in curly braces `{}` to define soft tokens and other special tokens. The parsing system converts this string format into a structured representation that can be processed.

Example template format:
```
"The {soft} is {soft} movie . {mask}"
```

When parsed, this becomes a structured template with appropriate markers for soft tokens.

Sources: [openprompt/prompts/mixed_template.py:119-165](). [openprompt/prompts/mixed_template.py:167-178]().

## Soft Token Specification

Mixed Templates support several ways to specify soft tokens:

1. **Basic soft tokens**: `{"soft": None}` - Creates a new learnable embedding
2. **Initialized soft tokens**: `{"soft": "word"}` - Initializes embedding from "word" token  
3. **Referenced soft tokens**: `{"soft_id": 1}` - Reuses embedding from a previous soft token
4. **Multiple soft tokens**: `{"soft": None, "duplicate": 3}` - Creates multiple consecutive soft tokens

### Soft Token References

The `soft_id` mechanism allows reusing soft token embeddings at different positions in the template, which can be useful for maintaining consistency:

```mermaid
flowchart TD
    subgraph "Soft Token Referencing Example"
        Template["Template: 'I {soft} the {soft_id: 1}.'"]
        Template --> Parsed["Parsed: 'I [soft1] the [soft1].'"]
        Parsed --> Embedding["Single Embedding\nShared by Both Positions"]
    end
```

The reference system uses indices starting from 1 (not 0) to reference previous soft tokens.

Sources: [openprompt/prompts/mixed_template.py:43-102]().

## Embedding Initialization and Processing

MixedTemplate handles embedding initialization and processing:

```mermaid
flowchart LR
    subgraph "Template Processing Flow"
        InputIds["input_ids\nin batch"] --> RawEmbedding["Get raw embeddings\nfrom PLM"]
        SoftTokenIds["soft_token_ids\nin batch"] --> SoftEmbedding["Get soft embeddings\nfrom soft_embedding layer"]
        RawEmbedding --> MergeStep["Merge embeddings\nbased on soft_token_ids"]
        SoftEmbedding --> MergeStep
        MergeStep --> Final["inputs_embeds\nfor model input"]
    end
```

The `process_batch` method converts input IDs to input embeddings by:
1. Getting raw embeddings from the PLM's embedding layer
2. Getting soft embeddings from the template's soft embedding layer
3. Replacing embeddings where soft tokens are used (based on soft_token_ids)

Sources: [openprompt/prompts/mixed_template.py:181-193]().

## PtuningTemplate: An Extension of MixedTemplate

The `PtuningTemplate` extends `MixedTemplate` by adding neural encoders (LSTM or MLP) on top of the soft token embeddings:

```mermaid
flowchart TD
    subgraph "PtuningTemplate Architecture"
        TokenEmbedding["Soft Token\nEmbeddings"] --> Encoder["Encoder\n(LSTM or MLP)"]
        Encoder --> MLP["MLP Head"]
        MLP --> FinalEmbeddings["Final Soft Token\nEmbeddings"]
    end
```

Key differences in `PtuningTemplate`:
- Adds a prompt encoder layer (LSTM or MLP) to process raw embeddings
- Applies additional transformation through MLP head
- Uses a different approach for embedding initialization

Sources: [openprompt/prompts/ptuning_prompts.py:11-95]().

## Usage Flow

The following diagram illustrates how MixedTemplate is used in the OpenPrompt pipeline:

```mermaid
flowchart TD
    subgraph "Mixed Template Usage Flow"
        Init["Initialize MixedTemplate\nwith text and PLM"] --> Parse["Parse template text"]
        Parse --> Prepare["Prepare soft token\nembeddings"]
        Prepare --> Ready["Ready template"]
        
        InputExample["InputExample"] --> TemplateProcessing["Template wraps\ninput example"]
        Ready --> TemplateProcessing
        TemplateProcessing --> TokenizerWrapper["Tokenization"]
        TokenizerWrapper --> InputFeatures["InputFeatures"]
        InputFeatures --> DataLoader["PromptDataLoader"]
        DataLoader --> Batch["Batched data"]
        Batch --> ProcessBatch["process_batch()\nreplaces embeddings"]
        ProcessBatch --> Model["PLM processing"]
    end
```

Sources: [openprompt/prompts/mixed_template.py:181-193]().

## Key Implementation Details

### Registered Input Flags

MixedTemplate registers several input flags that control its behavior:
- `soft_token_ids`: Identifies positions of soft tokens in the input
- `loss_ids`: Identifies positions where loss should be calculated
- `shortenable_ids`: Identifies parts of input that can be shortened if needed

Sources: [openprompt/prompts/mixed_template.py:25]().

### Embedding Initialization

When soft tokens are specified with an initial value (e.g., `{"soft": "the"}`), the embedding is initialized using the corresponding token's embedding from the PLM. This provides a better starting point than random initialization.

Sources: [openprompt/prompts/mixed_template.py:108-111]().

## Summary

Mixed Templates provide a flexible foundation for prompt-based learning by allowing templates to combine fixed text and learnable components. They serve as a base class for more specialized template types like SoftTemplate and PtuningTemplate while providing core functionality for handling soft tokens, managing embeddings, and processing batches.

---

# Page: Soft Templates

# Soft Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/prompts/manual_template.py](openprompt/prompts/manual_template.py)
- [openprompt/prompts/mixed_template.py](openprompt/prompts/mixed_template.py)
- [openprompt/prompts/ptuning_prompts.py](openprompt/prompts/ptuning_prompts.py)

</details>



## Purpose and Scope

This document covers Soft Templates in OpenPrompt, which are templates that incorporate learnable embeddings (soft tokens) instead of relying solely on fixed text. Soft Templates allow the prompt to be optimized during training, potentially improving performance on downstream tasks. This page focuses specifically on the implementation and usage of Soft Templates within the OpenPrompt framework, as differentiated from other template types such as Manual Templates ([Manual Templates](#3.1)) or Prefix Tuning Templates ([Prefix Tuning Templates](#3.4)).

## What are Soft Templates?

Soft Templates are a specialized implementation of Mixed Templates that primarily use learnable token embeddings (soft tokens) rather than fixed text. While Manual Templates use hardcoded text patterns, Soft Templates replace some or all template tokens with trainable parameters that can be optimized during the learning process.

```mermaid
flowchart LR
    subgraph "Template Hierarchy"
        Template["Template (Base Class)"] --> ManualTemplate["ManualTemplate"]
        Template --> MixedTemplate["MixedTemplate"]
        MixedTemplate --> SoftTemplate["SoftTemplate"]
        MixedTemplate --> PtuningTemplate["PtuningTemplate"] 
        Template --> PrefixTuningTemplate["PrefixTuningTemplate"]
    end
```

Sources: [openprompt/prompts/mixed_template.py](), [openprompt/prompts/manual_template.py](), [openprompt/prompts/ptuning_prompts.py]()

## Architecture and Implementation

Soft Templates are implemented as an extension of the MixedTemplate class. The MixedTemplate class provides the infrastructure for handling both fixed text and learnable tokens in a single template.

```mermaid
classDiagram
    class Template {
        +tokenizer: PreTrainedTokenizer
        +placeholder_mapping: dict
        +process_batch()
    }
    
    class MixedTemplate {
        +model: PreTrainedModel
        +raw_embedding: Embedding
        +soft_embedding: Embedding
        +num_soft_token: int
        +soft_token_ids: List[int]
        +prepare()
        +parse_text()
        +process_batch()
    }
    
    class SoftTemplate {
        +prepare_soft_tokens()
    }
    
    Template <|-- MixedTemplate
    MixedTemplate <|-- SoftTemplate
```

Sources: [openprompt/prompts/mixed_template.py]()

### Key Components

1. **Soft Tokens**: Learnable embeddings that are optimized during training
2. **Soft Token IDs**: Identifiers for the soft tokens in the template
3. **Embedding Layer**: A dedicated embedding layer for the soft tokens

## How Soft Templates Work

When using a Soft Template, the system processes templates that mix regular text and soft tokens. The workflow follows these steps:

```mermaid
flowchart TD
    A["Template Definition\n(with soft token markers)"] --> B["Parse Template Text"]
    B --> C["Identify Soft Tokens"]
    C --> D["Create Soft Embeddings Layer"]
    D --> E["Initialize Embeddings"]
    E --> F["Forward Pass"]
    F --> G["Replace Original Embeddings\nwith Soft Embeddings"]
    G --> H["Model Processing"]
    H --> I["Gradient Update\nto Soft Embeddings"]
```

Sources: [openprompt/prompts/mixed_template.py:40-112]()

### Template Processing

The MixedTemplate class, which forms the foundation for Soft Templates, processes template text in the following manner:

1. **Text Parsing**: The template text is parsed to identify soft tokens and their positions.
2. **Soft Token Extraction**: The system identifies all soft tokens and assigns them unique IDs.
3. **Embedding Initialization**: Creates a new embedding layer for the soft tokens.
4. **Embedding Replacement**: During the forward pass, the original token embeddings are replaced with the learned soft embeddings.

Source: [openprompt/prompts/mixed_template.py:43-118]()

## Template Syntax

Soft Templates use a special syntax in the template text to indicate soft tokens. This syntax allows for flexible template definition.

| Syntax Element | Description | Example |
|----------------|-------------|---------|
| `{"soft": None}` | A learnable soft token without initialization | `{"soft": None} The movie was {"mask"}.` |
| `{"soft": "word"}` | A soft token initialized with the embedding of "word" | `{"soft": "The"} movie was {"mask"}.` |
| `{"soft_id": id}` | Reference to a previously defined soft token | `{"soft": None} {"soft_id": 1} movie was {"mask"}.` |
| `{"duplicate": n}` | Create n duplicate soft tokens | `{"soft": None, "duplicate": 3} movie was {"mask"}.` |

Sources: [openprompt/prompts/mixed_template.py:46-102]()

## Implementation Details

The core implementation of Soft Templates leverages the `MixedTemplate` class's ability to process and manage soft tokens.

### Soft Token Processing

```mermaid
flowchart LR
    A["Input Text\nwith Soft Tokens"] --> B["Parse Text\n(parse_text)"]
    B --> C["Extract Soft Tokens\n(prepare)"]
    C --> D["Create Soft Embedding Layer"]
    D --> E["Initialize Embeddings"]
    
    subgraph "During Forward Pass"
        F["Input IDs"] --> G["Get Raw Embeddings"]
        H["Soft Token IDs"] --> I["Get Soft Embeddings"]
        G --> J["Combine Embeddings\n(process_batch)"]
        I --> J
        J --> K["Final Inputs Embeds"]
    end
```

Sources: [openprompt/prompts/mixed_template.py:167-193]()

### Key Methods

- **parse_text()**: Parses the template text to extract soft tokens and their properties
- **prepare()**: Sets up the soft token IDs and embedding layer
- **process_batch()**: Replaces original embeddings with soft embeddings during the forward pass

## Data Flow

The following diagram illustrates how data flows through a Soft Template during processing:

```mermaid
flowchart TB
    subgraph "Input Processing"
        A["InputExample"] --> B["Template Processing"]
        B --> C["Tokenization"]
        C --> D["InputFeatures"]
    end
    
    subgraph "Model Processing"
        D --> E["PromptModel"]
        E --> F["Pre-trained LM"]
        F --> G["Model Output"]
    end
    
    subgraph "Soft Template Operations"
        H["Soft Tokens"] --> I["Embedding Layer"]
        I --> J["Replace Embeddings"]
        C --> J
        J --> D
    end
```

Sources: [openprompt/prompts/mixed_template.py:181-193]()

## Comparison with Other Template Types

| Template Type | Description | Learnable Parameters | Use Case |
|---------------|-------------|----------------------|----------|
| Manual Template | Fixed text patterns | None | Simple prompting, zero-shot |
| Mixed Template | Mixture of fixed text and soft tokens | Partial | Flexible prompt engineering |
| **Soft Template** | Primarily or entirely soft tokens | Extensive | Optimizing prompts through learning |
| P-tuning Template | Special case with LSTM/MLP encoders | Encoder + embeddings | Advanced prompt tuning |
| Prefix Tuning Template | Adds vectors to key-value pairs | Prefix vectors | Parameter-efficient tuning |

Sources: [openprompt/prompts/mixed_template.py](), [openprompt/prompts/manual_template.py](), [openprompt/prompts/ptuning_prompts.py]()

## Implementation in Code

The Soft Template implementation builds on the MixedTemplate class in OpenPrompt. While there isn't a separate SoftTemplate class file in the provided code excerpts, the SoftTemplate functionality is implemented through the MixedTemplate class with specific configuration.

### Core Implementation

The `MixedTemplate` class handles soft tokens by:

1. Parsing template text to identify soft token positions
2. Creating a dedicated embedding layer for soft tokens
3. Replacing original embeddings with soft embeddings during forward pass

```
MixedTemplate
├── __init__()              # Initialize with model, tokenizer, text
├── prepare()               # Set up soft token IDs and embedding
├── parse_text()            # Parse template text
├── on_text_set()           # Handle template text setting
└── process_batch()         # Replace embeddings during forward pass
```

Sources: [openprompt/prompts/mixed_template.py:17-193]()

### Embedding Replacement

The key operation in Soft Templates is the replacement of normal token embeddings with soft embeddings:

```python
# This happens in process_batch method
raw_embeds = self.raw_embedding(batch['input_ids'])
soft_embeds = self.soft_embedding(batch['soft_token_ids'])
inputs_embeds = torch.where((batch['soft_token_ids'] > 0).unsqueeze(-1), soft_embeds, raw_embeds)
```

Sources: [openprompt/prompts/mixed_template.py:187-189]()

## Relationship to P-tuning

P-tuning is a closely related approach that extends Soft Templates with additional neural network layers. The `PtuningTemplate` class in OpenPrompt implements this approach.

```mermaid
flowchart TD
    A["Input"] --> B["Embedding Layer"]
    
    subgraph "Soft Template Approach"
        B --> C["Soft Token Embeddings"]
        C --> E["Final Embeddings"]
    end
    
    subgraph "P-tuning Approach"
        B --> F["New Token Embeddings"]
        F --> G["LSTM/MLP Head"]
        G --> H["Final Processed Embeddings"]
    end
```

Sources: [openprompt/prompts/ptuning_prompts.py:11-95]()

P-tuning adds an additional encoder (LSTM or MLP) on top of the soft token embeddings, allowing for more complex transformations of the soft tokens.

Sources: [openprompt/prompts/ptuning_prompts.py:45-72]()

## Summary

Soft Templates provide a powerful mechanism for prompt optimization by replacing fixed text with learnable embeddings. They build on the MixedTemplate infrastructure in OpenPrompt to enable flexible template definition and training. By making the prompt itself learnable, Soft Templates can potentially improve performance on downstream tasks compared to fixed prompts.

---

# Page: Prefix Tuning Templates

# Prefix Tuning Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial/1.1_mixed_template.py](tutorial/1.1_mixed_template.py)
- [tutorial/2.1_conditional_generation.py](tutorial/2.1_conditional_generation.py)

</details>



## Introduction

Prefix Tuning Templates implement the prefix tuning approach for prompt-based learning in the OpenPrompt framework. Prefix tuning is a parameter-efficient fine-tuning method that prepends trainable continuous embeddings (called "prefixes") to the input of a pre-trained language model (PLM) while keeping the original model parameters frozen. This allows for effective adaptation of large language models to specific tasks with minimal parameter updates.

For information about other template types, see [Template Types](#3) and for specific details on manual templates or soft templates, see their respective pages at [Manual Templates](#3.1) and [Soft Templates](#3.3).

Sources: [tutorial/2.1_conditional_generation.py:32-38]()

## Architecture Overview

Prefix Tuning Templates extend the fundamental Template class in OpenPrompt, specifically designed to implement the prefix tuning technique introduced by Li and Liang (2021). Unlike manual templates that use fixed text, prefix tuning introduces continuous, trainable vectors that serve as task-specific prompts for the language model.

```mermaid
graph TD
    subgraph "Template Hierarchy in OpenPrompt"
        Template["Template (Base Class)"]
        Template --> ManualTemplate["ManualTemplate"]
        Template --> MixedTemplate["MixedTemplate"]
        Template --> PrefixTuningTemplate["PrefixTuningTemplate"]
        
        MixedTemplate --> SoftTemplate["SoftTemplate"]
        MixedTemplate --> PtuningTemplate["PtuningTemplate"]
    end
```

Sources: [tutorial/2.1_conditional_generation.py:32-38]()

## Implementation Details

The PrefixTuningTemplate class prepends continuous vectors to the keys and values in the attention layers of transformer-based language models. This allows the model to adapt to specific tasks without modifying the original parameters of the pretrained model.

```mermaid
flowchart LR
    subgraph "Prefix Tuning Mechanism"
        InputText["Input Text"] --> Tokenization["Tokenization"]
        Tokenization --> CombinedRep["Combined Representation"]
        
        PrefixParams["Trainable Prefix Parameters"] --> CombinedRep
        
        CombinedRep --> PLM["Pre-trained Language Model<br>(Parameters Frozen)"]
        PLM --> Output["Model Output"]
    end
```

Key implementation features:
- Continuous vectors are added as prefixes to the model inputs
- These prefixes are optimized during training while the base model remains frozen
- Can be used with both encoder-only and encoder-decoder transformer models
- Support for conditioning on both encoder and decoder sides in sequence-to-sequence models

Sources: [tutorial/2.1_conditional_generation.py:32-38](), [tutorial/2.1_conditional_generation.py:74-87]()

## Usage Example

PrefixTuningTemplate is particularly well-suited for conditional generation tasks. Here's how to initialize and use it:

```python
from openprompt.prompts.prefix_tuning_template import PrefixTuningTemplate

# Initialize the template
prefix_template = PrefixTuningTemplate(
    model=plm,
    tokenizer=tokenizer,
    text=' {"placeholder":"text_a"} {"special": "<eos>"} {"mask"} ',
    using_decoder_past_key_values=False
)

# Use for wrapping examples
wrapped_example = prefix_template.wrap_one_example(example)
```

The text parameter accepts a template string with special syntax:
- `{"placeholder":"text_a"}` - Inserts content from the input example
- `{"special": "<eos>"}` - Inserts special tokens
- `{"mask"}` - Indicates where the model should generate content

Sources: [tutorial/2.1_conditional_generation.py:32-38](), [tutorial/2.1_conditional_generation.py:43-44]()

## Configuration Options

PrefixTuningTemplate offers several configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `model` | The pre-trained language model to use |
| `tokenizer` | Tokenizer associated with the model |
| `text` | Template text with placeholders and special tokens |
| `using_decoder_past_key_values` | Whether to use past key values for the decoder (for seq2seq models) |
| `prefix_dropout` | Dropout rate for the prefix embeddings |
| `mid_dim` | Dimension of the intermediate layer for prefix transformation |

Sources: [tutorial/2.1_conditional_generation.py:38]()

## Training Process

When using PrefixTuningTemplate, only the template parameters are updated during training, while the base language model remains frozen. This makes training more efficient and prevents catastrophic forgetting of the knowledge in the pre-trained model.

```mermaid
flowchart TD
    subgraph "Prefix Tuning Training Process"
        Input["Input Example"] --> PromptDataLoader["PromptDataLoader"]
        PromptDataLoader --> PromptModel["PromptModel"]
        
        PromptModel --> Loss["Loss Calculation"]
        Loss --> Backprop["Backpropagation"]
        
        subgraph "Parameter Updates"
            Backprop --> PrefixParams["Prefix Parameters<br>(Updated)"]
            Backprop -.- PLMParams["PLM Parameters<br>(Frozen)"]
        end
    end
```

Typical training setup:

1. Initialize the PrefixTuningTemplate with the desired model and configuration
2. Create a PromptDataLoader with the template
3. Initialize optimizers only for the template parameters
4. Train by iterating through batches and updating only the prefix parameters

Example optimizer configuration:
```python
# Only include template parameters in training
optimizer_grouped_parameters = [
    {
        "params": [p for n, p in mytemplate.named_parameters() 
                  if p.requires_grad],
        "weight_decay": 0.0,
    }
]
optimizer = AdamW(optimizer_grouped_parameters, lr=5e-5)
```

Sources: [tutorial/2.1_conditional_generation.py:74-87](), [tutorial/2.1_conditional_generation.py:132-151]()

## Use Cases and Performance

Prefix Tuning Templates are particularly effective for:

1. **Conditional Text Generation**: Such as summarization, translation, or data-to-text generation
2. **Parameter-efficient adaptation**: When you want to adapt a large PLM without fine-tuning all parameters
3. **Multi-task scenarios**: Where different prefixes can be used for different tasks with the same base model

The approach offers several advantages:
- Uses significantly fewer trainable parameters than full fine-tuning
- Can achieve comparable performance to full fine-tuning in many generation tasks
- More memory-efficient during training
- Allows for faster task switching by only swapping prefix parameters

Sources: [tutorial/2.1_conditional_generation.py:1-8](), [tutorial/2.1_conditional_generation.py:117-129]()

## Integration with PromptForGeneration

PrefixTuningTemplate integrates seamlessly with the PromptForGeneration class for text generation tasks:

```python
from openprompt import PromptForGeneration

# Create the prompt model
prompt_model = PromptForGeneration(
    plm=plm, 
    template=prefix_template, 
    freeze_plm=True,  # Important for prefix tuning
    tokenizer=tokenizer
)

# Generate text
_, generated_text = prompt_model.generate(inputs, max_length=512, num_beams=5)
```

Generation parameters can be customized to control the output quality, diversity, and length, as shown in the tutorial example.

Sources: [tutorial/2.1_conditional_generation.py:65-70](), [tutorial/2.1_conditional_generation.py:117-129]()

## Comparison with Other Template Types

| Template Type | Trainable Parameters | Text Representation | Typical Use Cases |
|---------------|----------------------|---------------------|-------------------|
| ManualTemplate | None | Fixed text | Classification, zero-shot learning |
| MixedTemplate | Partial | Mix of fixed and soft tokens | General-purpose prompting |
| SoftTemplate | Moderate | Learned soft embeddings | Few-shot classification |
| PrefixTuningTemplate | Moderate | Continuous vectors as attention prefixes | Conditional generation, efficient fine-tuning |

While SoftTemplate and PtuningTemplate also use continuous parameters, PrefixTuningTemplate is unique in that it prepends vectors to the attention mechanism rather than replacing discrete tokens with learned embeddings in the input sequence.

Sources: [tutorial/1.1_mixed_template.py:22-29](), [tutorial/2.1_conditional_generation.py:32-38]()

---

# Page: Verbalizer Types

# Verbalizer Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/classification_proto_verbalizer.yaml](experiments/classification_proto_verbalizer.yaml)
- [experiments/classification_soft_verbalizer.yaml](experiments/classification_soft_verbalizer.yaml)
- [openprompt/prompts/generation_verbalizer.py](openprompt/prompts/generation_verbalizer.py)
- [openprompt/prompts/prototypical_verbalizer.py](openprompt/prompts/prototypical_verbalizer.py)
- [openprompt/prompts/soft_verbalizer.py](openprompt/prompts/soft_verbalizer.py)
- [openprompt/protoverb_trainer.py](openprompt/protoverb_trainer.py)
- [scripts/Typing/FewNERD/manual_template.txt](scripts/Typing/FewNERD/manual_template.txt)

</details>



## Purpose and Scope

This document details the different types of verbalizers available in the OpenPrompt framework. Verbalizers are components that map language model outputs (logits or hidden states) to class labels, playing a critical role in prompt-based learning for classification tasks. For information about templates, see [Template Types](#3).

## Overview of Verbalizers

Verbalizers bridge the gap between a language model's raw outputs and human-interpretable class labels. Each verbalizer type offers different capabilities for various scenarios, from manual mapping to learnable representations.

```mermaid
graph TD
    subgraph "Verbalizer Hierarchy"
        Verbalizer["Verbalizer (Base Class)"] --> GenerationVerbalizer["GenerationVerbalizer"]
        Verbalizer --> SoftVerbalizer["SoftVerbalizer"]
        Verbalizer --> ProtoVerbalizer["ProtoVerbalizer"]
        Verbalizer --> ManualVerbalizer["ManualVerbalizer"]
        Verbalizer --> One2oneVerbalizer["One2oneVerbalizer"]
        Verbalizer --> AutomaticVerbalizer["AutomaticVerbalizer"]
    end

    subgraph "System Integration"
        PromptModel["PromptModel"] --> |"uses"| Verbalizer
        PromptForClassification["PromptForClassification"] --> |"requires"| Verbalizer
        ModelOutputs["Model Outputs"] --> |"processed by"| Verbalizer
        Verbalizer --> |"produces"| ClassLabels["Class Labels"]
    end
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-19](), [openprompt/prompts/soft_verbalizer.py:21-22](), [openprompt/prompts/prototypical_verbalizer.py:21-22]()

## Verbalizer Processing Flow

All verbalizers follow a similar processing flow, though with different implementation details:

```mermaid
flowchart LR
    subgraph "Input"
        ModelOutputs["Model Outputs (Logits/Hidden States)"]
    end

    subgraph "Verbalizer Processing"
        ModelOutputs --> GatherOutputs["gather_outputs()"]
        GatherOutputs --> ProcessOutputs["process_outputs()"]
        ProcessOutputs --> ProcessLogits["process_logits()"]
        
        subgraph "Logits Processing Pipeline"
            ProcessLogits --> Project["project() - Map to label words"]
            Project --> Normalize["normalize() - Optional"]
            Normalize --> Calibrate["calibrate() - Optional"]
            Calibrate --> Aggregate["aggregate() - Combine multi-token"]
        end
    end

    subgraph "Output"
        Aggregate --> ClassLogits["Class Logits"]
    end
```

Sources: [openprompt/prompts/prototypical_verbalizer.py:164-200](), [openprompt/prompts/soft_verbalizer.py:171-189]()

## Generation Verbalizer

### Purpose

The Generation Verbalizer is designed for tasks where the predicted label is better represented by a piece of text rather than a fixed class name. It's particularly useful for:

- Generation tasks following the "All NLP Tasks Are Generation Tasks" paradigm
- Tasks like coreference resolution where the target is a text span
- COPA and WSC tasks in the SuperGlue benchmark

### Implementation

The Generation Verbalizer fills template masks with label words that can be:
- Simple text strings
- Text extracted from input example metadata
- Combinations of text and metadata using rule syntax

```mermaid
flowchart LR
    subgraph "Generation Verbalizer Process"
        InputExample["InputExample"] --> |"wrap_one_example()"| ParseLabelWords["Parse Label Words"]
        ParseLabelWords --> |"rule-based parsing"| FillTgtText["Fill tgt_text Field"]
        FillTgtText --> |"generation model"| OutputText["Generated Text"]
    end
```

### Example Usage

For a task where we want to predict answers and explanations:

```python
# Input example with metadata
input_example = InputExample(
    text_a = "Can fish run?", 
    meta={"answer":"no", "explanation": "The fish have no legs"}, 
    label=0
)

# Template with two masks
template = "{'placeholder':'text_a'} answer: {'mask'} explanation: {'mask'}"

# Verbalizer configuration
label_words = {
    0: ["no", "{'meta':'explanation'}"], 
    1: ["yes", "{'meta':'explanation'}"]
}
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-193]()

## Soft Verbalizer

### Purpose

The Soft Verbalizer implements the approach from the WARP paper, providing learnable label word representations. It's suitable for:

- Cases where manual label words may not be optimal
- Scenarios with sufficient training data to learn good representations
- Classification tasks with complex semantic mappings

### Implementation

The Soft Verbalizer:
1. Copies the language model's head to initialize label word representations
2. Creates a learnable linear projection from hidden states to class logits
3. Allows these representations to be optimized during training

```mermaid
flowchart TD
    subgraph "Soft Verbalizer Architecture"
        HiddenStates["Hidden States"] --> |"copy of model head"| SoftHead["SoftVerbalizer Head"]
        ModelHead["Original Model Head"] --> |"copy weights"| SoftHead
        LabelWords["Label Words"] --> |"initialize"| SoftHead
        SoftHead --> ClassLogits["Class Logits"]
    end
```

### Parameter Groups

The Soft Verbalizer organizes parameters into two groups:
1. `group_parameters_1`: Parameters of the head except the last layer (optimized with the PLM)
2. `group_parameters_2`: Parameters of the last layer (label word representations)

These groups allow for differential optimization strategies during training.

Sources: [openprompt/prompts/soft_verbalizer.py:21-191]()

## Prototypical Verbalizer

### Purpose

The Prototypical Verbalizer (ProtoVerb) is designed for few-shot learning scenarios, implementing the approach from "Prototypical Verbalizer for Prompt-based Few-shot Tuning". It's particularly effective for:

- Few-shot classification tasks
- Scenarios with limited examples per class
- Tasks that benefit from prototype-based representation learning

### Implementation

The Prototypical Verbalizer:
1. Maintains prototype embeddings for each class
2. Projects model outputs into the prototype space
3. Computes similarity between outputs and prototypes
4. Can ensemble with manual verbalizer predictions

```mermaid
flowchart TD
    subgraph "Prototypical Verbalizer Components"
        Hidden["Hidden States"] --> |"head projection"| ProjectedHidden["Projected Representation"]
        ProjectedHidden --> |"similarity calculation"| ProtoLogits["Prototype Logits"]
        
        subgraph "Optional Ensemble"
            LogitsFromPLM["Logits from PLM"] --> |"process_logits()"| ManualLogits["Manual Verbalizer Logits"]
            ProtoLogits --> |"ensemble_logits()"| EnsembledLogits["Ensembled Logits"]
            ManualLogits --> |"ensemble_logits()"| EnsembledLogits
        end
    end
```

### Training Process

The Prototypical Verbalizer can be trained in three modes (configured via `train_verblizer` parameter):
- `pre`: Train before main model training
- `alternate`: Train alternately with main model
- `post`: Train after main model training (default)

The training uses a contrastive learning approach with:
- Instance-prototype contrastive loss
- Instance-instance contrastive loss

### Configuration Options

```yaml
proto_verbalizer:
  lr: 0.01             # Learning rate for prototype training
  mid_dim: 64          # Dimension of prototype embeddings
  epochs: 30           # Training epochs for prototypes
  multi_verb: multi    # Whether to ensemble with manual verbalizer ("multi") or use only proto ("proto")
```

Sources: [openprompt/prompts/prototypical_verbalizer.py:21-346](), [openprompt/protoverb_trainer.py:33-164]()

## Choosing a Verbalizer

The table below summarizes the key characteristics of each verbalizer type to help choose the appropriate one for your task:

| Verbalizer Type | Best For | Learning Setting | Key Advantage | Configuration Example |
|-----------------|----------|------------------|---------------|------------------------|
| GenerationVerbalizer | Generation tasks, text span prediction | Any | Flexible text generation | `label_words: {0: ["no", "{'meta':'explanation'}"], 1: ["yes", "{'meta':'explanation'}"]}` |
| SoftVerbalizer | Classification with sufficient data | Full-data/Few-shot | Learnable representations | `soft_verbalizer: {file_path: manual_verbalizer.txt, num_classes: 4}` |
| ProtoVerbalizer | Classification with limited data | Few-shot | Prototype-based learning | `proto_verbalizer: {lr: 0.01, mid_dim: 64, epochs: 30, multi_verb: multi}` |

## Verbalizer Data Flow in OpenPrompt

This diagram shows how verbalizers integrate with the overall OpenPrompt system:

```mermaid
flowchart LR
    subgraph "Input Processing"
        InputExample["InputExample"] --> Template["Template"]
        Template --> |"forward()"| PLM["Pre-trained LM"]
    end

    subgraph "Output Processing"
        PLM --> |"hidden_states/logits"| PromptModel["PromptModel"]
        PromptModel --> |"extract_at_mask()"| HiddenAtMask["Hidden States at Mask"]
        HiddenAtMask --> |"gather_outputs()"| Verbalizer["Verbalizer"]
        Verbalizer --> |"process_outputs()"| ClassLogits["Class Logits"]
        ClassLogits --> |"argmax"| Prediction["Class Prediction"]
    end
```

Sources: [openprompt/prompts/generation_verbalizer.py](), [openprompt/prompts/soft_verbalizer.py](), [openprompt/prompts/prototypical_verbalizer.py]()

## Implementation Notes

- All verbalizers inherit from the base `Verbalizer` class
- The processing flow typically includes gathering outputs, processing outputs, and processing logits
- Verbalizers can handle multi-token label words through various strategies 
- Configuration is typically done through YAML files, with verbalizer-specific sections

Sources: [openprompt/prompts/generation_verbalizer.py:18-193](), [openprompt/prompts/soft_verbalizer.py:21-191](), [openprompt/prompts/prototypical_verbalizer.py:21-346]()

---

# Page: Generation Verbalizers

# Generation Verbalizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/classification_proto_verbalizer.yaml](experiments/classification_proto_verbalizer.yaml)
- [experiments/classification_soft_verbalizer.yaml](experiments/classification_soft_verbalizer.yaml)
- [openprompt/prompts/generation_verbalizer.py](openprompt/prompts/generation_verbalizer.py)
- [openprompt/prompts/prototypical_verbalizer.py](openprompt/prompts/prototypical_verbalizer.py)
- [openprompt/prompts/soft_verbalizer.py](openprompt/prompts/soft_verbalizer.py)
- [openprompt/protoverb_trainer.py](openprompt/protoverb_trainer.py)
- [scripts/Typing/FewNERD/manual_template.txt](scripts/Typing/FewNERD/manual_template.txt)

</details>



## Purpose and Scope

Generation Verbalizers provide a mechanism to transform natural language processing (NLP) tasks into text generation problems by treating the target output as text to be generated. Unlike standard verbalizers that map fixed label words to class labels, Generation Verbalizers allow for dynamic text generation where the target text can be different for each example. This document explains how Generation Verbalizers work in the OpenPrompt framework, their implementation details, and usage patterns.

For information about other verbalizer types like Manual Verbalizers or Soft Verbalizers, see [Manual Verbalizers](#4.1) and [Soft Verbalizers](#4.3), respectively.

## Key Concepts

Generation Verbalizers are particularly powerful when working with tasks where:

1. The label prediction is better defined by a piece of input text (e.g., coreference resolution)
2. There is no fixed mapping between a class label and its verbal representation
3. The task follows the "All NLP Tasks Are Generation Tasks" paradigm ([Crossfit](https://arxiv.org/abs/2104.08835) and [T0](https://arxiv.org/abs/2103.10360))

### Core Functionality

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        InputExample["InputExample (with meta data)"]
        TargetText["Generated Target Text"]
    end
    
    subgraph "Generation Verbalizer System"
        GenerationVerb["GenerationVerbalizer"]
        RuleParser["Rule Parser"]
        LabelWords["Label Words (static or rule-based)"]
    end

    InputExample --> GenerationVerb
    GenerationVerb --> |"wrap_one_example()"| TargetText
    GenerationVerb --> |"uses"| LabelWords
    LabelWords --> |"rule-based?"| RuleParser
    RuleParser --> |"parse_text()"| TargetText
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-61](), [openprompt/prompts/generation_verbalizer.py:80-99]()

## Implementation Details

The `GenerationVerbalizer` class inherits from the base `Verbalizer` class but specializes in text generation rather than classification.

```mermaid
classDiagram
    class Verbalizer {
        +tokenizer: PreTrainedTokenizer
        +classes: List[Any]
        +process_logits()
        +project()
        +aggregate()
    }
    
    class GenerationVerbalizer {
        +is_rule: bool
        +label_words: Dict
        +mixed_token_start: str
        +mixed_token_end: str
        +wrap_one_example(example)
        +on_label_words_set()
        +parse_text(text)
        +incorporate_text_example(text, example)
    }
    
    Verbalizer <|-- GenerationVerbalizer
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-61]()

### Key Properties

- **is_rule**: Determines whether the verbalizer uses the rule syntax of MixedTemplate
- **label_words**: Dictionary mapping class labels to their text representations (can be simple strings or complex rule-based templates)
- **mixed_token_start** and **mixed_token_end**: Delimiters for special tokens in rules (default: "{" and "}")

### Key Methods

1. **wrap_one_example**: Takes an InputExample and fills its `tgt_text` field with the appropriate target text based on its label
2. **on_label_words_set**: Processes label words according to the syntax of MixedTemplate if using rules
3. **parse_text**: Parses text containing mixed tokens (tokens enclosed in curly braces)
4. **incorporate_text_example**: Combines parsed rule templates with example-specific information

Sources: [openprompt/prompts/generation_verbalizer.py:80-99](), [openprompt/prompts/generation_verbalizer.py:102-184]()

## Rule-Based Text Generation

A key feature of Generation Verbalizers is the ability to use rule-based templates to dynamically generate target text. These rules can include:

### Placeholder Types

| Placeholder Type | Syntax | Description |
|------------------|--------|-------------|
| Text field | `{"placeholder":"text_a"}` | Uses the `text_a` field from the InputExample |
| Metadata | `{"meta":"choice1"}` | Uses the metadata field `choice1` from the InputExample |
| Plain text | `{"text":"answer"}` | Inserts the literal text "answer" |

### Rule Processing Flow

```mermaid
flowchart LR
    subgraph "Input Processing"
        Rule["Rule Template\n{meta:answer} {placeholder:text_a}"]
        InputExample["InputExample\n(text_a, label, meta)"]
    end
    
    subgraph "Rule Parsing"
        ParseText["parse_text()\nBreaks template into tokens"]
        Incorporate["incorporate_text_example()\nReplaces tokens with values"]
    end
    
    subgraph "Output Generation"
        TargetText["Final target text for generation"]
    end
    
    Rule --> ParseText
    InputExample --> Incorporate
    ParseText --> Incorporate
    Incorporate --> TargetText
```

Sources: [openprompt/prompts/generation_verbalizer.py:119-184]()

## Usage Examples

### Basic Usage

The simplest usage of Generation Verbalizer maps each class to a single text string:

```python
# Simple mapping of class labels to text
label_words = {
    0: ["negative"],
    1: ["positive"]
}
verbalizer = GenerationVerbalizer(tokenizer, classes=[0, 1], label_words=label_words)
```

### Advanced Rule-Based Usage

For more complex scenarios, rules can be used to dynamically generate text:

```python
# Complex rule-based mapping
label_words = {
    0: ["no", "{'meta':'explanation'}"],  # Combines "no" with the explanation from metadata
    1: ["yes", "{'meta':'explanation'}"]
}
verbalizer = GenerationVerbalizer(tokenizer, classes=[0, 1], is_rule=True, label_words=label_words)
```

### Template Interaction Example

When used with a MixedTemplate, Generation Verbalizers can fill multiple masks:

```
# Example InputExample
input_example = InputExample(
    text_a="Can fish run?", 
    meta={"answer":"no", "explanation": "Fish have no legs"}, 
    label=0
)

# Example template
template = "{'placeholder':'text_a'} answer: {'mask'} explanation: {'mask'}"

# Compatible verbalizer
label_words = {
    0: ["no", "{'meta':'explanation'}"],
    1: ["yes", "{'meta':'explanation'}"]
}
```

In this example, when processing the input with label 0, the two masks would be filled with "no" and "Fish have no legs" respectively.

Sources: [openprompt/prompts/generation_verbalizer.py:47-57]()

## Implementation Process

### Initialization Process

When initializing a Generation Verbalizer:

1. The base Verbalizer class is initialized with tokenizer and classes
2. The prefix, is_rule flag, and mixed token delimiters are set
3. Label words are stored for later processing

### Rule Processing Flow

When using rule-based label words:

1. **on_label_words_set()**: Called after label words are set, processes them into functional objects if is_rule=True
2. **parse_text()**: Parses text with special tokens into a structured format
3. **incorporate_text_example()**: When wrapping an example, applies the rules to incorporate example-specific data

### Example Wrapping Process

When wrapping an example for model input:

1. Get the label word(s) for the example's label
2. If using rules, process the label word(s) with the example using incorporate_text_example()
3. Set the processed text as the example's tgt_text

Sources: [openprompt/prompts/generation_verbalizer.py:62-78](), [openprompt/prompts/generation_verbalizer.py:102-117](), [openprompt/prompts/generation_verbalizer.py:119-184]()

## Compared to Other Verbalizers

### Verbalizer Type Comparison

| Verbalizer Type | Primary Purpose | Key Characteristic | 
|-----------------|-----------------|---------------------|
| Manual Verbalizer | Classification | Fixed mapping of labels to words |
| Generation Verbalizer | Text Generation | Dynamic text based on examples |
| Soft Verbalizer | Classification | Learnable word embeddings |
| Prototypical Verbalizer | Classification | Prototype-based similarity |

Sources: [openprompt/prompts/generation_verbalizer.py:18-61](), [openprompt/prompts/soft_verbalizer.py:21-62](), [openprompt/prompts/prototypical_verbalizer.py:21-64]()

## Configuration and Integration

Generation Verbalizers can be configured in YAML configuration files and integrated with the broader OpenPrompt framework:

```mermaid
flowchart TD
    subgraph "Framework Integration"
        Template["Template\n(e.g., MixedTemplate)"]
        PromptModel["PromptModel"]
        PromptForGeneration["PromptForGeneration"]
    end
    
    subgraph "Generation Components"
        GenerationVerbalizer["GenerationVerbalizer"]
        LabelWords["Label Words\n(Static or Rule-based)"]
    end
    
    GenerationVerbalizer --> |"provides labels for"| PromptForGeneration
    Template --> |"provides template with masks"| PromptModel
    PromptModel --> PromptForGeneration
    LabelWords --> GenerationVerbalizer
```

Sources: [openprompt/prompts/generation_verbalizer.py:18-61]()

## Conclusion

Generation Verbalizers are a powerful mechanism that extends the OpenPrompt framework beyond classification to support generative tasks. By allowing dynamic, rule-based text generation tied to input examples, they enable a wide range of NLP tasks to be framed as generation problems. This approach aligns well with the "All NLP Tasks Are Generation Tasks" paradigm and provides flexibility for complex text generation scenarios.

---

# Page: Automatic Prompt Generation

# Automatic Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/lmbff.yaml](experiments/lmbff.yaml)
- [openprompt/lm_bff_trainer.py](openprompt/lm_bff_trainer.py)
- [openprompt/prompts/prompt_generator.py](openprompt/prompts/prompt_generator.py)
- [tutorial/3.1_LMBFF.py](tutorial/3.1_LMBFF.py)

</details>



This document covers the automatic prompt generation systems in OpenPrompt. These systems automate the creation of templates and verbalizers, two essential components in prompt-based learning. Automatic generation helps reduce the manual effort in prompt engineering and can discover more effective prompts through algorithmic exploration.

For information about manually defined templates, see [Template Types](#3). For manually defined verbalizers, see [Verbalizer Types](#4).

## Overview

OpenPrompt implements automatic prompt generation based on the approach described in the LM-BFF paper ("Making Pre-trained Language Models Better Few-shot Learners"). The system consists of two main components:

1. **Template Generators**: Generate the text structure for prompts
2. **Verbalizer Generators**: Generate mappings from class labels to appropriate words

These components work either independently or together through the LM-BFF implementation to create optimized prompts for specific tasks.

```mermaid
flowchart TB
    subgraph "Automatic Prompt Generation"
        TG["TemplateGenerator"] --> T5TG["T5TemplateGenerator"]
        VG["VerbalizerGenerator"] --> RVG["RobertaVerbalizerGenerator"]
        
        LMBFFRunner["LMBFFClassificationRunner"] --> |uses| T5TG
        LMBFFRunner --> |uses| RVG
    end
    
    subgraph "Inputs"
        Dataset["Dataset"] --> |feed to| LMBFFRunner
        InitialTemplate["Initial Template"] --> |seed for| T5TG
        InitialVerbalizer["Initial Verbalizer"] --> |seed for| RVG
    end
    
    subgraph "Outputs"
        T5TG --> |generates| FinalTemplate["Optimized Template"]
        RVG --> |generates| FinalVerbalizer["Optimized Verbalizer"]
        LMBFFRunner --> |produces| OptimizedPrompt["Complete Optimized Prompt"]
    end
```

Sources: [openprompt/prompts/prompt_generator.py:51-248](), [openprompt/prompts/prompt_generator.py:331-412](), [openprompt/lm_bff_trainer.py:39-170]()

## Template Generation

Template generation automatically creates text structures for prompt templates. OpenPrompt implements this using a generative language model (T5) to suggest candidate template structures.

### Template Generator Architecture

The `TemplateGenerator` class provides the foundational framework for template generation. It uses a beam search algorithm to generate multiple candidate templates which are then evaluated to find the most effective one.

```mermaid
flowchart LR
    subgraph "Template Generation Process"
        direction TB
        InitTemplate["Initial Template"] --> TG["TemplateGenerator"]
        Dataset["Few-shot Dataset"] --> TG
        TG --> |beam search| CandidateTemplates["Candidate Templates"]
        CandidateTemplates --> |validation| BestTemplate["Best Template"]
    end

    subgraph "Internal Components"
        direction TB
        GenModel["Generation Model\n(e.g., T5)"] --> |powers| TG
        BeamSearch["Beam Search\nLogic"] --> |implements| TG
        TemplateConversion["Template\nConversion"] --> |formats| CandidateTemplates
    end
```

Sources: [openprompt/prompts/prompt_generator.py:51-170](), [openprompt/prompts/prompt_generator.py:269-289]()

### T5 Template Generator

The `T5TemplateGenerator` class implements template generation using T5 models. This approach uses T5's text generation capabilities to create template candidates, with special handling for the T5 tokenizer and model architecture.

Key implementation details:
- Uses beam search with configurable width (default: 100)
- Generates templates with placeholders for input text and mask tokens
- Evaluates candidates on a validation set to select the best template

Sources: [openprompt/prompts/prompt_generator.py:291-328](), [tutorial/3.1_LMBFF.py:118-173]()

### Template Generation Process

The template generation process follows these steps:

1. Start with an initial template structure containing placeholders
2. Register data examples to the generator
3. Generate candidate templates through beam search
4. Convert templates to the proper format for downstream use
5. Evaluate each candidate on validation data
6. Select the best-performing template

```mermaid
sequenceDiagram
    participant User
    participant TG as TemplateGenerator
    participant T5 as T5Model
    participant Eval as Evaluator
    
    User->>TG: Initialize with T5 model
    User->>TG: Register data examples
    TG->>T5: Generate template candidates
    T5-->>TG: Return generated templates
    TG->>TG: Convert templates to proper format
    loop Each Candidate Template
        TG->>Eval: Evaluate template on validation data
        Eval-->>TG: Return performance metrics
    end
    TG->>User: Return best template
```

Sources: [openprompt/prompts/prompt_generator.py:162-247](), [tutorial/3.1_LMBFF.py:142-173]()

## Verbalizer Generation

Verbalizer generation automatically creates mappings from class labels to words in the model's vocabulary. This is implemented using a masked language model to predict suitable words for each class.

### Verbalizer Generator Architecture

The `VerbalizerGenerator` provides the framework for generating and selecting appropriate label words for classification tasks.

```mermaid
flowchart TB
    subgraph "Verbalizer Generation Process"
        MLM["Masked Language Model"] --> |powers| VG["VerbalizerGenerator"]
        Dataset["Dataset"] --> |feed to| VG
        Template["Template"] --> |combined with| Dataset
        VG --> |generates| CandidateLabelWords["Candidate Label Words"]
        CandidateLabelWords --> |evaluation| BestVerbalizer["Best Verbalizer"]
    end
```

Sources: [openprompt/prompts/prompt_generator.py:331-402](), [tutorial/3.1_LMBFF.py:176-224]()

### RoBERTa Verbalizer Generator

The `RobertaVerbalizerGenerator` implements verbalizer generation using RoBERTa models. Key features include:

- Generates top label words for each class based on model predictions
- Post-processes words to ensure they are valid label words (e.g., removing RoBERTa-specific prefixes)
- Groups words into candidate verbalizers and evaluates them

Sources: [openprompt/prompts/prompt_generator.py:470-486](), [tutorial/3.1_LMBFF.py:183-193]()

### Verbalizer Generation Process

The verbalizer generation process follows these steps:

1. Initialize generator with a masked language model
2. Register data examples with the generator
3. Generate candidate label words for each class
4. Group words into candidate verbalizers
5. Evaluate each candidate on validation data
6. Select the best-performing verbalizer

```mermaid
flowchart TD
    subgraph "Verbalizer Generator Workflow"
        Dataset["Dataset\nwith Template"] --> |feed to| RegisterBuffer["Register Buffer"]
        RegisterBuffer --> |calculates| ModelProbs["Model Predictions\nfor Each Position"]
        ModelProbs --> |select top words| CandidateWords["Candidate Label Words\nper Class"]
        CandidateWords --> |group into| CandidateVerbalizers["Candidate Verbalizers"]
        CandidateVerbalizers --> |evaluate on| Validation["Validation Data"]
        Validation --> |select best| FinalVerbalizer["Final Verbalizer"]
    end
```

Sources: [openprompt/prompts/prompt_generator.py:403-468](), [tutorial/3.1_LMBFF.py:194-224]()

## LM-BFF Implementation

OpenPrompt provides an implementation of LM-BFF (Language Model for Better Few-shot Finetuning), which combines automatic template generation and verbalizer generation into a complete pipeline.

### LM-BFF Architecture

The `LMBFFClassificationRunner` class orchestrates the entire process, from data preparation to final model training with the optimized prompt.

```mermaid
flowchart TB
    subgraph "LM-BFF Pipeline"
        Dataset["Few-shot Dataset"] --> |input to| LMBFFRunner["LMBFFClassificationRunner"]
        
        subgraph "Template Generation Phase"
            LMBFFRunner --> |if auto_t enabled| AutoT["Automatic Template\nGeneration"]
            T5Model["T5 Model"] --> |powers| AutoT
            AutoT --> |generates| TemplateSet["Template Candidates"]
            TemplateSet --> |evaluate| BestTemplate["Best Template"]
        end
        
        subgraph "Verbalizer Generation Phase"
            LMBFFRunner --> |if auto_v enabled| AutoV["Automatic Verbalizer\nGeneration"]
            PLM["Pre-trained LM"] --> |powers| AutoV
            BestTemplate --> |used by| AutoV
            AutoV --> |generates| VerbalizerSet["Verbalizer Candidates"]
            VerbalizerSet --> |evaluate| BestVerbalizer["Best Verbalizer"]
        end
        
        BestTemplate --> |combined with| FinalPrompt["Final Optimized\nPrompt"]
        BestVerbalizer --> |combined with| FinalPrompt
        
        FinalPrompt --> |train| FinalModel["Final Model"]
    end
```

Sources: [openprompt/lm_bff_trainer.py:39-148](), [openprompt/lm_bff_trainer.py:149-170]()

### LM-BFF Workflow

The LM-BFF workflow can be configured to perform template generation, verbalizer generation, or both:

1. **Template Generation** (when `auto_t=True`):
   - Uses an initial verbalizer to generate and evaluate template candidates
   - Selects the best template based on validation performance

2. **Verbalizer Generation** (when `auto_v=True`):
   - Uses a template (manually defined or auto-generated) to generate verbalizer candidates
   - Evaluates candidates and selects the best verbalizer

3. **Final Training**:
   - Trains the final model using the optimized template and verbalizer
   - Evaluates on test data

Sources: [openprompt/lm_bff_trainer.py:86-148](), [tutorial/3.1_LMBFF.py:230-250]()

## Usage Examples

### Configuration

LM-BFF can be configured using YAML configuration files. A typical configuration includes:

```yaml
# Template generator configuration
template_generator:
  plm:
    model_name: t5
    model_path: t5-large
  max_length: 20
  target_number: 2
  beam_width: 100

# Verbalizer generator configuration
verbalizer_generator:
  candidate_num: 100
  label_word_num_per_class: 100

# LM-BFF configuration
classification:
  auto_t: True  # Enable template generation
  auto_v: True  # Enable verbalizer generation
```

Sources: [experiments/lmbff.yaml:21-43]()

### Code Example

Here's how to use LM-BFF in OpenPrompt:

1. **Define initial template and verbalizer**:
   - For template generation, you need an initial verbalizer
   - For verbalizer generation, you need a template

2. **Initialize the LM-BFF runner**:
   - Provide datasets, initial template/verbalizer, and configuration

3. **Run the LM-BFF process**:
   - The runner will handle generation, evaluation, and selection

Sources: [tutorial/3.1_LMBFF.py:35-40](), [tutorial/3.1_LMBFF.py:46-52](), [tutorial/3.1_LMBFF.py:118-250]()

## Performance Considerations

The automatic prompt generation process can be computationally intensive:

- Template generation requires running a T5 model multiple times for beam search
- Verbalizer generation needs to evaluate multiple candidate verbalizers
- The combined LM-BFF pipeline evaluates numerous template-verbalizer combinations

For better performance:
- Adjust the beam width and candidate numbers based on available resources
- Use smaller models for development and larger models for final runs
- Consider releasing memory after generation using the `release_memory()` method

Sources: [openprompt/prompts/prompt_generator.py:266-268](), [openprompt/prompts/prompt_generator.py:454-456](), [tutorial/3.1_LMBFF.py:139-140](), [tutorial/3.1_LMBFF.py:193]()

## Integration with OpenPrompt

The automatic prompt generation system integrates with the broader OpenPrompt framework:

```mermaid
flowchart TB
    subgraph "OpenPrompt Framework"
        PromptModel["PromptModel"] --> |may use| Template["Template"]
        PromptModel --> |may use| Verbalizer["Verbalizer"]
        
        subgraph "Automatic Generation"
            TemplateGenerator["TemplateGenerator"] --> |generates| Template
            VerbalizerGenerator["VerbalizerGenerator"] --> |generates| Verbalizer
            LMBFFRunner["LMBFFClassificationRunner"] --> |coordinates| TemplateGenerator
            LMBFFRunner --> |coordinates| VerbalizerGenerator
        end
        
        Template --> |used in| PromptDataLoader["PromptDataLoader"]
        Verbalizer --> |used in| PromptForClassification["PromptForClassification"]
        
        PromptDataLoader --> |provides data for| Training["Training Process"]
        PromptForClassification --> |used in| Training
    end
```

Sources: [openprompt/lm_bff_trainer.py:164-170](), [tutorial/3.1_LMBFF.py:230-250]()

---

# Page: Template Generators

# Template Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/lmbff.yaml](experiments/lmbff.yaml)
- [openprompt/lm_bff_trainer.py](openprompt/lm_bff_trainer.py)
- [openprompt/prompts/prompt_generator.py](openprompt/prompts/prompt_generator.py)
- [tutorial/3.1_LMBFF.py](tutorial/3.1_LMBFF.py)

</details>



## Purpose and Overview

Template Generators in OpenPrompt provide automatic generation of prompt templates for prompt-based learning with large language models. This module eliminates the need for manual template engineering by using language models (particularly T5) to automatically generate effective templates. Template Generators are a key component in the LM-BFF (Language Model for Better Few-shot Finetuning) methodology implemented in OpenPrompt.

For information about using the generated templates, see [Templates](#2.2). For information about automatic verbalizer generation, see [Verbalizer Generators](#5.2).

## Core Components

The Template Generator system consists of a base `TemplateGenerator` class with an implementation specifically for T5 models (`T5TemplateGenerator`). The system also includes a special template class (`LMBFFTemplateGenerationTemplate`) designed for use during template generation.

```mermaid
classDiagram
    class "TemplateGenerator" {
        +model: PreTrainedModel
        +tokenizer: PreTrainedTokenizer
        +tokenizer_wrapper: Tokenizer
        +max_length: int
        +target_number: int
        +beam_width: int
        +_get_templates()
        +generate(dataset)
    }
    
    class "T5TemplateGenerator" {
        +get_part_token_id(part_id)
    }
    
    class "LMBFFTemplateGenerationTemplate" {
        +verbalizer: ManualVerbalizer
        +wrap_one_example(example)
    }
    
    "TemplateGenerator" <|-- "T5TemplateGenerator"
    "ManualTemplate" <|-- "LMBFFTemplateGenerationTemplate"
    "T5TemplateGenerator" ..> "LMBFFTemplateGenerationTemplate" : uses
```

Sources: [openprompt/prompts/prompt_generator.py:51-264](), [openprompt/prompts/prompt_generator.py:291-317](), [openprompt/prompts/prompt_generator.py:24-49]()

## Template Generation Process

The template generation process involves using a language model to generate template texts that work effectively for a specific task and dataset. 

```mermaid
flowchart TD
    subgraph "Input"
        Dataset["Dataset Examples"]
        InitialVerbalizer["Initial Verbalizer"]
    end
    
    subgraph "Template Generation Pipeline"
        LMBFFTemplate["LMBFFTemplateGenerationTemplate"]
        T5Model["T5 Model for Generation"]
        BeamSearch["Beam Search Decoding"]
        Evaluation["Template Evaluation"]
    end
    
    subgraph "Output"
        BestTemplate["Best Performing Template"]
    end
    
    Dataset --> LMBFFTemplate
    InitialVerbalizer --> LMBFFTemplate
    LMBFFTemplate --> |"Processed Examples"| T5Model
    T5Model --> |"Generation Scores"| BeamSearch
    BeamSearch --> |"Template Candidates"| Evaluation
    Dataset --> Evaluation
    Evaluation --> BestTemplate
```

Sources: [openprompt/prompts/prompt_generator.py:162-247](), [openprompt/prompts/prompt_generator.py:269-289](), [tutorial/3.1_LMBFF.py:118-173]()

## Template Generator API

The `TemplateGenerator` class provides the following key functionality:

1. **Initialization** with a pre-trained model, tokenizer, and configuration parameters:
   ```python
   template_generator = T5TemplateGenerator(
       model,               # A pre-trained T5 model
       tokenizer,           # The corresponding tokenizer
       tokenizer_wrapper,   # Tokenizer wrapper for the model
       verbalizer,          # Verbalizer for label words
       beam_width=100,      # Beam search width
       target_number=2      # Number of parts to generate
   )
   ```

2. **Template Generation** with the `generate()` method, which:
   - Processes the dataset with a special template
   - Uses beam search to generate candidate templates
   - Returns a list of generated template texts

3. **Template Conversion** with the `convert_template()` method to transform generated text into the standard template format used by OpenPrompt.

Sources: [openprompt/prompts/prompt_generator.py:64-101](), [openprompt/prompts/prompt_generator.py:269-289](), [openprompt/prompts/prompt_generator.py:124-159]()

## LMBFFTemplateGenerationTemplate

The `LMBFFTemplateGenerationTemplate` class serves as a special template used specifically for the template generation process in LM-BFF. It extends `ManualTemplate` with the ability to handle label words from verbalizers, which is necessary during template generation.

```python
template = LMBFFTemplateGenerationTemplate(
    tokenizer=tokenizer, 
    verbalizer=verbalizer, 
    text='{"placeholder":"text_a"} {"mask"} {"meta":"labelword"} {"mask"}.'
)
```

Key features:
- Integrates with verbalizers to incorporate label words into templates
- Handles special tokens like `{"meta":"labelword"}` which are replaced with actual label words
- Creates templates with mask tokens that the generator model will fill in

Sources: [openprompt/prompts/prompt_generator.py:24-49](), [tutorial/3.1_LMBFF.py:35-38]()

## Beam Search Generation

The template generator uses beam search to generate a diverse set of candidate templates. This process involves:

```mermaid
flowchart LR
    subgraph "Beam Search Process"
        Init["Initialize with Start Token"]
        ForwardPass["Forward Pass on Model"]
        SortTokens["Sort Tokens by Likelihood"]
        FilterTokens["Filter Forbidden Tokens"]
        UpdateBeam["Update Beam with Best Candidates"]
        NextToken["Move to Next Token Position"]
    end
    
    Init --> ForwardPass
    ForwardPass --> SortTokens
    SortTokens --> FilterTokens
    FilterTokens --> UpdateBeam
    UpdateBeam --> NextToken
    NextToken --> |"Until max length or completion"| ForwardPass
```

The beam search algorithm:
1. Processes the input dataset through the model
2. For each position in the output sequence:
   - Computes probabilities for all vocabulary tokens
   - Ranks tokens by likelihood
   - Filters out forbidden tokens (e.g., special tokens or unwanted sequences)
   - Expands the beam with the most promising candidates
   - Prunes back to the beam width
3. Returns the top-scoring template candidates

Sources: [openprompt/prompts/prompt_generator.py:162-247]()

## Template Evaluation and Selection

After generating candidate templates, the system evaluates each template on the training dataset to find the most effective one:

1. For each candidate template:
   - Create a model with the template
   - Train on the training dataset
   - Evaluate on the validation dataset
   - Record performance metrics

2. Select the template with the best performance

This evaluation process ensures that the automatically generated template performs well on the specific task and dataset.

Sources: [tutorial/3.1_LMBFF.py:142-173](), [openprompt/lm_bff_trainer.py:113-125]()

## Integration with LM-BFF

The Template Generator is a key component of the LM-BFF methodology implemented in OpenPrompt. The complete LM-BFF process involves:

```mermaid
flowchart TD
    subgraph "LM-BFF Pipeline"
        direction TB
        InitialSetup["Initial Template and Verbalizer Setup"]
        
        subgraph "Template Generation"
            TGenModel["T5 Model Loading"]
            TGen["Template Generator"]
            TEval["Template Evaluation"]
            TSelect["Best Template Selection"]
        end
        
        subgraph "Verbalizer Generation"
            VGenModel["PLM Loading"]
            VGen["Verbalizer Generator"]
            VEval["Verbalizer Evaluation"]
            VSelect["Best Verbalizer Selection"]
        end
        
        FinalTraining["Final Model Training with Best Template and Verbalizer"]
    end
    
    InitialSetup --> TGenModel
    TGenModel --> TGen
    TGen --> TEval
    TEval --> TSelect
    
    TSelect --> VGenModel
    VGenModel --> VGen
    VGen --> VEval
    VEval --> VSelect
    
    VSelect --> FinalTraining
```

The `LMBFFClassificationRunner` class orchestrates this process, handling:
1. Loading and initialization of models
2. Template generation with T5TemplateGenerator
3. Template evaluation and selection
4. Verbalizer generation (if enabled)
5. Verbalizer evaluation and selection
6. Final training with the best template and verbalizer

Sources: [openprompt/lm_bff_trainer.py:39-170](), [tutorial/3.1_LMBFF.py:118-250]()

## Configuration

Template generators are configured using YAML configuration files. Here's an example configuration:

```yaml
template_generator:
  plm:
    model_name: t5
    model_path: t5-large
  max_length: 20
  target_number: 2
  beam_width: 100
  template: 
    file_path: scripts/LMBFF/SST-2/template_for_auto_t.txt
```

The configuration specifies:
- The pre-trained model to use (T5)
- Maximum generation length
- Number of target segments to generate
- Beam search width
- Initial template file path

Sources: [experiments/lmbff.yaml:21-29]()

## Example Usage

The following example demonstrates how to use the T5TemplateGenerator:

```python
# Load models
plm, tokenizer, model_config, WrapperClass = load_plm("roberta", "roberta-large")
template_generate_model, template_generate_tokenizer, template_generate_model_config, template_tokenizer_wrapper = load_plm('t5', 't5-large')

# Initialize verbalizer and template
verbalizer = ManualVerbalizer(tokenizer=tokenizer, num_classes=2, label_words=[['terrible'],['great']])
template = LMBFFTemplateGenerationTemplate(tokenizer=template_generate_tokenizer, verbalizer=verbalizer, text='{"placeholder":"text_a"} {"mask"} {"meta":"labelword"} {"mask"}.')

# Create template generator
template_generator = T5TemplateGenerator(
    template_generate_model, 
    template_generate_tokenizer, 
    template_tokenizer_wrapper, 
    verbalizer, 
    beam_width=5
)

# Generate templates
template_texts = template_generator.generate(dataset['train'])

# Select best template
best_template_text = evaluate_and_select_best_template(template_texts)
```

Sources: [tutorial/3.1_LMBFF.py:26-173]()

## Performance Considerations

When using Template Generators, consider the following:

1. **Computational Resources**:
   - Template generation with T5 can be resource-intensive
   - The beam width parameter significantly affects memory usage and generation time
   - For exploration, start with a smaller beam width (e.g., 5) and increase for better results

2. **Memory Management**:
   - The generator provides a `release_memory()` method to free GPU memory after generation
   - This allows efficient pipeline execution, especially in limited resource environments

3. **Balancing Parameters**:
   - `max_length` affects the complexity of generated templates
   - `target_number` controls how many distinct parts the template will have
   - `forbidden_word_ids` prevents specific tokens from appearing in templates

Sources: [openprompt/prompts/prompt_generator.py:266-268](), [tutorial/3.1_LMBFF.py:122-123](), [openprompt/prompts/prompt_generator.py:64-86]()

---

# Page: Verbalizer Generators

# Verbalizer Generators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/lmbff.yaml](experiments/lmbff.yaml)
- [openprompt/lm_bff_trainer.py](openprompt/lm_bff_trainer.py)
- [openprompt/prompts/prompt_generator.py](openprompt/prompts/prompt_generator.py)
- [tutorial/3.1_LMBFF.py](tutorial/3.1_LMBFF.py)

</details>



Verbalizer Generators are a critical component in OpenPrompt's automatic prompt learning framework. They automatically generate optimal label words for verbalizers, eliminating the need for manual verbalizer design. This document explains how Verbalizer Generators work, their implementation, and their integration with other components in OpenPrompt.

For information about Template Generators, see [Template Generators](#5.1).

## Purpose and Role

In prompt-based learning, verbalizers map output tokens to class labels (e.g., mapping "great" to the positive sentiment class). Creating effective verbalizers manually requires domain expertise and experimentation. Verbalizer Generators automate this process by:

1. Identifying candidate label words for each class from the model's vocabulary
2. Evaluating different label word combinations to find the optimal set
3. Providing these optimized label words to construct a verbalizer

Verbalizer Generators are particularly important in the LM-BFF (Better Few-shot Finetuning of Language Models) approach as implemented in OpenPrompt.

Sources: [openprompt/prompts/prompt_generator.py:331-335](), [openprompt/lm_bff_trainer.py:39-42]()

## Architecture

### Class Hierarchy

```mermaid
classDiagram
    class VerbalizerGenerator {
        +model: PreTrainedModel
        +tokenizer: PreTrainedTokenizer
        +candidate_num: int
        +label_word_num_per_class: int
        +probs_buffer
        +labels_buffer
        +register_buffer(data)
        +post_process(word): str
        +invalid_label_word(word): bool
        +_find_verbalizer()
        +_get_top_words()
        +_get_top_group()
        +_eval_group(group): float
        +generate(): List[List[str]]
    }
    
    class RobertaVerbalizerGenerator {
        +post_process(word): str
        +invalid_label_word(word): bool
    }
    
    VerbalizerGenerator <|-- RobertaVerbalizerGenerator
    
    note for VerbalizerGenerator "Base class for automatic label word generation"
    note for RobertaVerbalizerGenerator "RoBERTa-specific implementation"
```

The base `VerbalizerGenerator` class provides the core functionality for generating label words, while model-specific implementations like `RobertaVerbalizerGenerator` handle tokenizer-specific behaviors.

Sources: [openprompt/prompts/prompt_generator.py:331-406](), [openprompt/prompts/prompt_generator.py:470-486]()

## Verbalizer Generation Process

The label word generation process follows a systematic approach to identify and select the most effective verbalizers:

```mermaid
flowchart TD
    A["Initialize Generator"] --> B["Register Data Buffer"]
    B --> C["Find Top Words Per Class"]
    C --> D["Generate Word Combinations"]
    D --> E["Evaluate Combinations"]
    E --> F["Select Best Label Words"]
    F --> G["Post-process Words"]
    
    subgraph "Find Top Words"
        C1["Group examples by label"] --> C2["Compute token probabilities"]
        C2 --> C3["Sort tokens by probability"]
        C3 --> C4["Filter invalid tokens"]
    end
    
    subgraph "Evaluate Combinations"
        E1["Generate predictions with candidate words"] --> E2["Compare with true labels"]
        E2 --> E3["Calculate accuracy score"]
    end
```

The key steps in this process are:

1. **Buffer Registration**: Collects model predictions for masked positions in training examples
2. **Top Word Identification**: Finds tokens most strongly associated with each class
3. **Combination Evaluation**: Tests different combinations of label words to find the optimal set
4. **Post-processing**: Applies model-specific formatting to the selected label words

Sources: [openprompt/prompts/prompt_generator.py:352-366](), [openprompt/prompts/prompt_generator.py:408-428](), [openprompt/prompts/prompt_generator.py:457-468]()

## Implementation Details

### Core Components

The `VerbalizerGenerator` class contains several key methods:

| Method | Purpose |
|--------|---------|
| `register_buffer()` | Stores model predictions for masked token positions in examples |
| `_get_top_words()` | Identifies the most probable tokens for each class |
| `_get_top_group()` | Generates and evaluates combinations of label words |
| `_eval_group()` | Scores a label word combination based on prediction accuracy |
| `invalid_label_word()` | Determines if a token is unsuitable as a label word |
| `post_process()` | Applies model-specific formatting to label words |
| `generate()` | Orchestrates the entire generation process |

The class requires three main parameters:
- `model`: A pretrained masked language model
- `tokenizer`: The corresponding tokenizer
- `candidate_num`: Number of label word combinations to evaluate

Sources: [openprompt/prompts/prompt_generator.py:341-350](), [openprompt/prompts/prompt_generator.py:404-440]()

### Model-Specific Extensions

Different language models require specific handling, which is implemented through subclasses:

- `RobertaVerbalizerGenerator`: For RoBERTa models
  - Handles RoBERTa-specific token formatting (removing 'Ġ' prefix)
  - Enforces label word validity rules (requiring words to start with 'Ġ')

Sources: [openprompt/prompts/prompt_generator.py:470-486]()

## Integration with LM-BFF

Verbalizer Generators are a key component of the LM-BFF implementation in OpenPrompt, working alongside Template Generators to automate prompt construction:

```mermaid
flowchart TD
    A["LMBFFClassificationRunner"] --> B{"auto_t and auto_v settings"}
    
    B -->|"auto_t=True"| C["Template Generation"]
    C --> D["Evaluate & Select Best Template"]
    
    B -->|"auto_v=True"| E["Verbalizer Generation"]
    E --> F["Evaluate & Select Best Verbalizer"]
    
    D --> G["Final Training"]
    F --> G
    
    subgraph "Verbalizer Generation Process"
        E1["Create VerbalizerGenerator"] --> E2["Register examples"]
        E2 --> E3["Generate label words"]
        E3 --> E4["Evaluate candidates"]
    end
```

The LM-BFF approach can automatically generate templates, verbalizers, or both:
- When `auto_v=True`, the system uses the `VerbalizerGenerator` to find optimal label words
- The best label words are selected by evaluating their performance on validation data

Sources: [openprompt/lm_bff_trainer.py:96-110](), [openprompt/lm_bff_trainer.py:127-140]()

## Usage Example

Here's a minimal example of using a `RobertaVerbalizerGenerator`:

```python
# Create the verbalizer generator
verbalizer_generator = RobertaVerbalizerGenerator(
    model=plm,  # A RoBERTa model
    tokenizer=tokenizer,
    candidate_num=20,  # Number of combinations to evaluate
    label_word_num_per_class=20  # Top words per class to consider
)

# Register examples from a dataloader
for data in dataloader:
    verbalizer_generator.register_buffer(data)

# Generate candidate label words
label_words_list = verbalizer_generator.generate()

# Select best label words through evaluation
best_label_words = select_best_performing(label_words_list)

# Create verbalizer with the generated label words
verbalizer = ManualVerbalizer(tokenizer, num_classes=2, label_words=best_label_words)
```

Sources: [tutorial/3.1_LMBFF.py:178-193](), [tutorial/3.1_LMBFF.py:196-224]()

## Configuration

Verbalizer Generators can be configured in YAML configuration files:

```yaml
verbalizer_generator:
  candidate_num: 100  # Number of combinations to evaluate
  label_word_num_per_class: 100  # Number of candidate words per class
  score_fct: llr  # Scoring function
  normalize: True  # Whether to normalize scores
```

The configuration drives the behavior of the Verbalizer Generator, controlling:
- How many candidate words to consider per class
- How many combinations to evaluate
- What scoring method to use for evaluation

Sources: [experiments/lmbff.yaml:31-35]()

## Limitations and Considerations

When using Verbalizer Generators, keep in mind:

1. **Computational Cost**: Evaluating multiple label word combinations can be computationally expensive
2. **Model Dependency**: The quality of generated verbalizers depends on the underlying language model
3. **Limited Support**: Currently implemented for specific models (RoBERTa, BERT)
4. **Domain Specificity**: Generated label words may not be optimal across all domains

For many applications, it may be beneficial to start with automatically generated verbalizers and then refine them manually based on domain knowledge.

Sources: [openprompt/prompts/prompt_generator.py:384-384](), [openprompt/prompts/prompt_generator.py:396-402]()

---

# Page: LM-BFF

# LM-BFF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/lmbff.yaml](experiments/lmbff.yaml)
- [openprompt/lm_bff_trainer.py](openprompt/lm_bff_trainer.py)
- [openprompt/prompts/prompt_generator.py](openprompt/prompts/prompt_generator.py)
- [tutorial/3.1_LMBFF.py](tutorial/3.1_LMBFF.py)

</details>



## Overview

LM-BFF (Language Model - Better Few-shot Finetuning) is an implementation of the approach described in the paper "Making Pre-trained Language Models Better Few-shot Learners" (Gao et al. 2020). This module within OpenPrompt provides automated tools for generating and selecting optimal prompts and verbalizers in few-shot learning scenarios.

The primary functionality of LM-BFF includes:

1. **Automatic Template Generation**: Using a language model to automatically generate effective prompt templates
2. **Automatic Verbalizer Generation**: Identifying optimal label words for mapping between class labels and natural language
3. **Selection Strategy**: A systematic approach to evaluate and select the best template-verbalizer combinations

This page focuses on OpenPrompt's implementation of LM-BFF. For information about other template generation methods, see [Template Generators](#5.1), and for other verbalizer generation approaches, see [Verbalizer Generators](#5.2).

Sources: [openprompt/lm_bff_trainer.py:40-43]()

## Architecture

LM-BFF in OpenPrompt consists of three primary components: the template generator, verbalizer generator, and the classification runner that orchestrates the entire process.

```mermaid
flowchart TD
    subgraph "LM-BFF System"
        LMBFFRunner["LMBFFClassificationRunner"]
        
        subgraph "Template Generation"
            TemplateGen["TemplateGenerator"]
            T5Gen["T5TemplateGenerator"]
            LMBFFTemplate["LMBFFTemplateGenerationTemplate"]
            TemplateGen --> T5Gen
        end
        
        subgraph "Verbalizer Generation"
            VerbGen["VerbalizerGenerator"]
            RobertaGen["RobertaVerbalizerGenerator"]
            VerbGen --> RobertaGen
        end
        
        LMBFFRunner --> |"uses"| TemplateGen
        LMBFFRunner --> |"uses"| VerbGen
    end
    
    PLM["Pre-trained Language Models"] --> |"provides foundation for"| LMBFFRunner
    Dataset["Input Dataset"] --> |"used to generate"| LMBFFRunner
    LMBFFRunner --> |"produces"| OptimalTemplate["Optimal Template"]
    LMBFFRunner --> |"produces"| OptimalVerbalizer["Optimal Verbalizer"]
    OptimalTemplate --> |"used by"| PromptModel["PromptModel"]
    OptimalVerbalizer --> |"used by"| PromptModel
```

Sources: [openprompt/lm_bff_trainer.py:39-170](), [openprompt/prompts/prompt_generator.py:51-290](), [openprompt/prompts/prompt_generator.py:331-486]()

## LM-BFF Training Process

The LM-BFF process involves several stages for finding optimal prompts for few-shot learning:

```mermaid
flowchart TB
    Start["Start LM-BFF Process"] --> Config["Load Configuration"]
    Config --> InitModels["Initialize Models"]
    InitModels --> AutoProcess["Determine Process (auto_t/auto_v)"]
    
    subgraph "Template Generation (if auto_t=True)"
        AutoProcess --> |"auto_t=True"| LoadT5["Load T5 Generation Model"]
        LoadT5 --> GenerateTemplates["Generate Template Candidates"]
        GenerateTemplates --> EvalTemplates["Evaluate Each Template"]
        EvalTemplates --> SelectBestT["Select Best Template"]
    end
    
    subgraph "Verbalizer Generation (if auto_v=True)"
        AutoProcess --> |"auto_v=True"| LoadMLM["Load MLM (e.g., RoBERTa)"]
        LoadMLM --> GenerateVerbalizers["Generate Verbalizer Candidates"]
        GenerateVerbalizers --> EvalVerbalizers["Evaluate Each Verbalizer"]
        EvalVerbalizers --> SelectBestV["Select Best Verbalizer"]
    end
    
    SelectBestT --> FinalTrain["Final Training"]
    SelectBestV --> FinalTrain
    AutoProcess --> |"auto_t=False and auto_v=False"| FinalTrain
    FinalTrain --> Evaluate["Evaluate on Test Set"]
    Evaluate --> End["End Process"]
```

Sources: [openprompt/lm_bff_trainer.py:149-170](), [tutorial/3.1_LMBFF.py:106-250]()

## Automatic Template Generation

The template generation process uses a T5 model to generate effective templates for prompt-based learning. It works as follows:

1. **Input Preparation**: Wraps training examples with initial template containing placeholders
2. **Generation**: Uses the T5 model to generate text at specified positions (where `<mask>` tokens appear)
3. **Beam Search**: Employs beam search to generate multiple candidate templates
4. **Evaluation**: Each candidate template is evaluated by training a model with it
5. **Selection**: The template producing the best validation performance is selected

### LMBFFTemplateGenerationTemplate

A specialized template class that supports the inclusion of label words during the template generation process. It wraps examples with placeholders for text and label words for the generation model:

```mermaid
flowchart LR
    Input["Input Example"] --> |"wrapped by"| GenTemplate["LMBFFTemplateGenerationTemplate"]
    GenTemplate --> |"adds label words"| PreparedInput["Prepared Input"]
    PreparedInput --> |"fed to"| T5Model["T5 Generator Model"]
    T5Model --> |"generates"| CandidateTemplates["Candidate Templates"]
    CandidateTemplates --> |"evaluated by"| Evaluation["Model Training & Validation"]
    Evaluation --> |"selects"| BestTemplate["Best Template"]
```

Sources: [openprompt/prompts/prompt_generator.py:24-49](), [openprompt/prompts/prompt_generator.py:161-247]()

## Automatic Verbalizer Generation

The verbalizer generation process identifies optimal label words for classification:

1. **Initial Setup**: Uses a template (either manual or auto-generated) to process examples
2. **Word Selection**: For each class, finds words that are strongly associated with that class
3. **Candidate Generation**: Creates multiple candidate verbalizers with different label word combinations
4. **Evaluation**: Each candidate verbalizer is evaluated by training a model with it
5. **Selection**: The verbalizer producing the best validation performance is selected

### Technical Implementation

The system uses masked language models (like RoBERTa) to find words with high probability at masked positions for examples of each class:

```mermaid
flowchart LR
    Input["Input Examples"] --> |"processed by"| Template["Template"]
    Template --> |"masks at target position"| MaskedInput["Masked Input"]
    MaskedInput --> |"fed to"| MLM["Masked Language Model"]
    MLM --> |"predicts tokens"| TokenProbs["Token Probabilities"]
    TokenProbs --> |"aggregated by class"| ClassScores["Class-specific Word Scores"]
    ClassScores --> |"filtered"| CandidateWords["Candidate Label Words"]
    CandidateWords --> |"combined into"| CandidateVerbalizers["Candidate Verbalizers"]
    CandidateVerbalizers --> |"evaluated by"| Evaluation["Model Training & Validation"]
    Evaluation --> |"selects"| BestVerbalizer["Best Verbalizer"]
```

Sources: [openprompt/prompts/prompt_generator.py:331-486](), [tutorial/3.1_LMBFF.py:176-225]()

## The LMBFFClassificationRunner

The `LMBFFClassificationRunner` class coordinates the entire LM-BFF process, managing both template and verbalizer generation:

```mermaid
classDiagram
    class LMBFFClassificationRunner {
        -train_dataset
        -valid_dataset
        -test_dataset
        -model
        -tokenizer
        -auto_t
        -auto_v
        -verbalizer
        -template
        -config
        +run()
        -_auto_t()
        -_auto_v()
        -_get_best_template_text()
        -_get_best_label_words()
        -_train_eval()
    }
    
    LMBFFClassificationRunner --> TemplateGenerator: uses
    LMBFFClassificationRunner --> VerbalizerGenerator: uses
    LMBFFClassificationRunner --> PromptForClassification: creates
    LMBFFClassificationRunner --> ClassificationRunner: delegates training
    
    class TemplateGenerator {
        +generate()
    }
    
    class VerbalizerGenerator {
        +generate()
    }
    
    class PromptForClassification {
        +forward()
    }
    
    class ClassificationRunner {
        +run()
        +fit()
    }
```

Sources: [openprompt/lm_bff_trainer.py:39-170]()

## Configuration

LM-BFF is configured through a YAML configuration file, which specifies parameters for template generation, verbalizer generation, and the main training process.

Here are the key configuration sections:

| Section | Purpose | Key Parameters |
|---------|---------|----------------|
| `template_generator` | Template generation settings | `plm`, `max_length`, `beam_width` |
| `verbalizer_generator` | Verbalizer generation settings | `candidate_num`, `label_word_num_per_class` |
| `classification` | Classification settings | `auto_t`, `auto_v`, `metric` |
| `train` | Training settings | `num_epochs`, `batch_size` |
| `environment` | Execution environment settings | `num_gpus` |

A typical configuration enables either automatic template generation (`auto_t: True`), automatic verbalizer generation (`auto_v: True`), or both.

Sources: [experiments/lmbff.yaml:1-92]()

## Usage Example

The primary way to use LM-BFF is through the `LMBFFClassificationRunner` class, which can be initialized with datasets and configuration:

```python
# Initialize the runner
runner = LMBFFClassificationRunner(
    train_dataset=train_dataset,
    valid_dataset=valid_dataset,
    test_dataset=test_dataset,
    verbalizer=initial_verbalizer,  # For template generation
    template=initial_template,      # For verbalizer generation
    config=config
)

# Run the LM-BFF process
results = runner.run()
```

For automatic template generation (`auto_t=True`), an initial verbalizer must be provided.
For automatic verbalizer generation (`auto_v=True`), a template must be provided (either manual or from auto_t).

Sources: [tutorial/3.1_LMBFF.py:106-225](), [openprompt/lm_bff_trainer.py:149-170]()

## Behind the Scenes: Template Generation

The template generation works by using a sequence-to-sequence model (T5) to fill in masks within an initial template:

1. A special class `LMBFFTemplateGenerationTemplate` inserts label words into the template
2. The T5 model is then used to generate text at the masked positions
3. Beam search produces multiple candidate templates
4. Each template is evaluated by training a classification model and measuring performance

The process is implemented in the `T5TemplateGenerator` class, which manages the beam search and selection process.

Sources: [openprompt/prompts/prompt_generator.py:291-329](), [openprompt/prompts/prompt_generator.py:161-247]()

## Behind the Scenes: Verbalizer Generation

The verbalizer generation builds upon the idea that words highly associated with certain classes can serve as effective label words:

1. The model processes examples with a template containing a mask token
2. For each class, it identifies words that have high probability at the masked position
3. Words are filtered based on criteria like needing to be start-of-word tokens (for RoBERTa)
4. Combinations of label words are evaluated to find the best verbalizer

The process is implemented in `RobertaVerbalizerGenerator`, which handles token filtering and scoring.

Sources: [openprompt/prompts/prompt_generator.py:470-486](), [openprompt/prompts/prompt_generator.py:367-402]()

## Performance and Considerations

The effectiveness of LM-BFF depends on several factors:

- **Quality of Initial Seeds**: The initial template and verbalizer influence generation quality
- **Beam Width**: Wider beam search (larger `beam_width`) explores more template candidates but increases computation
- **Candidate Numbers**: More label word candidates (`label_word_num_per_class`) can find better verbalizers but require more evaluation
- **Computation Resources**: The search process can be computationally intensive, especially with larger models

The implementation allows trading off between exploration breadth and computational efficiency through configuration parameters.

Sources: [experiments/lmbff.yaml:20-36](), [tutorial/3.1_LMBFF.py:122-124](), [tutorial/3.1_LMBFF.py:184]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/download_nli.sh](datasets/download_nli.sh)
- [datasets/download_text_classification.sh](datasets/download_text_classification.sh)
- [openprompt/data_utils/huggingface_dataset.py](openprompt/data_utils/huggingface_dataset.py)
- [openprompt/data_utils/text_classification_dataset.py](openprompt/data_utils/text_classification_dataset.py)
- [openprompt/data_utils/utils.py](openprompt/data_utils/utils.py)
- [openprompt/pipeline_base.py](openprompt/pipeline_base.py)
- [openprompt/prompt_base.py](openprompt/prompt_base.py)
- [results/README.md](results/README.md)
- [tutorial/4.1_all_tasks_are_generation.py](tutorial/4.1_all_tasks_are_generation.py)

</details>



This page documents the data handling processes in the OpenPrompt system, covering how data flows from raw datasets through various transformations until it becomes model inputs. This includes data structures, dataset processors, and data loading mechanisms that form the backbone of the prompt-based learning pipeline.

For information about Templates and how they interact with data, see [Templates](#2.2). For details about specific dataset processors, see [Dataset Processors](#6.2).

## Overview of Data Flow

The OpenPrompt framework implements a systematic data flow process that transforms raw text data into tokenized features suitable for prompt-based learning. Understanding this flow is essential for effectively using the library.

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        Raw["Raw Datasets"]
        HF["Hugging Face Datasets"]
    end

    subgraph "Core Data Structures"
        IE["InputExample"]
        IF["InputFeatures"]
    end

    subgraph "Processing Components"
        DP["DataProcessor"]
        T["Template"]
        TW["TokenizerWrapper"]
        PDL["PromptDataLoader"]
    end

    Raw --> DP
    HF --> DP
    DP --> IE
    IE --> T
    T --> |"wrap_one_example()"| WE["Wrapped Example"]
    WE --> TW
    TW --> |"tokenize_one_example()"| IF
    IF --> PDL
    PDL --> |"Batching"| MI["Model Input"]
```

Sources: [openprompt/data_utils/utils.py:14-69](), [openprompt/data_utils/utils.py:72-297](), [openprompt/pipeline_base.py:26-144]()

## Core Data Structures

OpenPrompt's data handling revolves around two primary data structures: `InputExample` and `InputFeatures`.

### InputExample

`InputExample` represents a raw input instance before any tokenization or template application. It stores the text data and associated metadata.

```python
InputExample(
    guid="example-0",           # Unique identifier
    text_a="This is text A",    # Primary text input
    text_b="This is text B",    # Optional secondary text input
    label=1,                    # Label for classification
    tgt_text="target output",   # Target text for generation
    meta={"key": "value"}       # Additional metadata
)
```

Key attributes:
- `text_a`: Primary text field (e.g., sentence, paragraph, document)
- `text_b`: Secondary text field (often used in tasks like entailment)
- `label`: Classification label (integer)
- `tgt_text`: Target text for generation tasks
- `meta`: Dictionary for any additional task-specific information

Sources: [openprompt/data_utils/utils.py:14-69]()

### InputFeatures

`InputFeatures` represents a processed example after template application and tokenization, ready for model input. It extends a Python dict with special handling for tensor conversion.

```python
InputFeatures(
    input_ids=[101, 2023, 2003, 1037, 3231, 102],  # Tokenized input
    attention_mask=[1, 1, 1, 1, 1, 1],             # Attention mask
    token_type_ids=[0, 0, 0, 0, 0, 0],             # Token type IDs
    label=1,                                        # Original label
    loss_ids=[0, 0, 1, 0, 0, 0],                   # Position for loss computation
    soft_token_ids=None,                           # Soft token indicators
    guid="example-0"                               # Original ID
)
```

Notable features:
- Storage for standard transformer inputs (`input_ids`, `attention_mask`, etc.)
- Prompt-specific fields like `loss_ids` (to mark positions for loss computation)
- Methods for tensor conversion and device management (`to_tensor()`, `cuda()`)
- Custom collation function for batch creation

Sources: [openprompt/data_utils/utils.py:72-297]()

## Dataset Processors

Dataset processors handle the loading and standardization of datasets into `InputExample` objects.

### Processor Hierarchy

```mermaid
classDiagram
    class DataProcessor {
        +get_examples(data_dir, split)
        +get_train_examples(data_dir)
        +get_dev_examples(data_dir)
        +get_test_examples(data_dir)
        +get_labels()
        +get_num_labels()
    }
    
    class TextClassificationProcessors {
        +AgnewsProcessor
        +DBpediaProcessor
        +ImdbProcessor
        +SST2Processor
        +YahooProcessor
    }
    
    class SuperGLUEProcessors {
        +SuperglueBoolQProcessor
        +SuperglueMultiRCProcessor
        +SuperglueRTEProcessor
        +SuperglueCBProcessor
        +SuperglueWiCProcessor
        +SuperglueWSCProcessor
    }
    
    DataProcessor <|-- TextClassificationProcessors
    DataProcessor <|-- SuperGLUEProcessors
```

Each processor:
1. Defines the task's label set
2. Loads data from specific file formats
3. Converts data to `InputExample` objects with appropriate fields

### Example Processor

A typical text classification processor:

```python
class ImdbProcessor(DataProcessor):
    def __init__(self):
        super().__init__()
        self.labels = ["negative", "positive"]  # Define labels

    def get_examples(self, data_dir, split):
        examples = []
        # Load labels from file
        label_file = open(os.path.join(data_dir, "{}_labels.txt".format(split)), 'r')
        labels = [int(x.strip()) for x in label_file.readlines()]
        # Load texts and create InputExamples
        with open(os.path.join(data_dir, '{}.txt'.format(split)),'r') as fin:
            for idx, line in enumerate(fin):
                text_a = line.strip()
                example = InputExample(guid=str(idx), text_a=text_a, label=int(labels[idx]))
                examples.append(example)
        return examples
```

Sources: [openprompt/data_utils/text_classification_dataset.py:144-182](), [openprompt/data_utils/huggingface_dataset.py:28-275]()

## PromptDataLoader

The `PromptDataLoader` is a crucial component that:
1. Applies templates to `InputExample` objects
2. Tokenizes the templated examples
3. Batches the resulting `InputFeatures` for model input

```mermaid
flowchart TD
    subgraph "PromptDataLoader"
        direction TB
        Ini["Initialize with dataset,\ntemplate, tokenizer_wrapper"]
        Wrap["wrap(): Apply template to examples"]
        Tok["tokenize(): Tokenize wrapped examples"]
        DL["Create DataLoader with custom collate"]
        
        Ini --> Wrap
        Wrap --> Tok
        Tok --> DL
    end
    
    Dataset["Dataset (List[InputExample])"] --> Ini
    DL --> |"__iter__(), __len__()"| Batches["Batched InputFeatures"]
    
    subgraph "External Components Used"
        Temp["Template.wrap_one_example()"]
        TokWrap["TokenizerWrapper.tokenize_one_example()"]
        CollFn["InputFeatures.collate_fct()"]
    end
    
    Wrap --> |"calls"| Temp
    Tok --> |"calls"| TokWrap
    DL --> |"uses"| CollFn
```

### Initialization and Configuration

The `PromptDataLoader` is configured with:
- Dataset (list of `InputExample` objects)
- Template for formatting examples
- Tokenizer wrapper for processing text
- Maximum sequence length, batch size, etc.

```python
dataloader = PromptDataLoader(
    dataset=examples,
    template=my_template,
    tokenizer_wrapper=my_tokenizer_wrapper,
    max_seq_length=512,
    batch_size=16,
    shuffle=True,
    teacher_forcing=False,
    truncate_method="tail"
)
```

### Data Processing Flow

The main data processing flow inside the `PromptDataLoader`:

1. **Wrapping**: Calls `template.wrap_one_example()` on each `InputExample` to create wrapped examples
   - Fills template placeholders with text from the example
   - Applies input flags like `loss_ids` (marks masked positions) and `shortenable_ids` (marks truncatable text)

2. **Tokenization**: Calls `tokenizer_wrapper.tokenize_one_example()` on each wrapped example
   - Converts text to token IDs
   - Creates attention masks and other required inputs
   - Produces `InputFeatures` objects

3. **Batching**: Uses PyTorch's `DataLoader` with a custom collate function
   - Collates `InputFeatures` into batches
   - Converts to tensors for model input

Sources: [openprompt/pipeline_base.py:26-144](), [openprompt/prompt_base.py:186-241]()

## Integration with Template System

The template system plays a key role in data handling by determining how raw text is formatted for the language model.

### Template Application Process

```mermaid
flowchart LR
    IE["InputExample"]
    W["Template.wrap_one_example()"]
    WE["Wrapped Example"]
    T["Tokenize"]
    IF["InputFeatures"]
    
    IE --> W
    W --> |"[{'text': 'It was', 'loss_ids': 0},\n {'text': '<mask>', 'loss_ids': 1}]"| WE
    WE --> T
    T --> IF
    
    subgraph "Example Template"
        TP["Template: 'It was {mask}'"]
    end
    
    TP --> W
```

When a template processes an `InputExample`:

1. The example's text fields (`text_a`, `text_b`) are inserted into template placeholders
2. Special tokens like `{mask}` are preserved for the language model
3. Additional metadata is added:
   - `loss_ids`: Marks positions for computing losses (e.g., masked tokens)
   - `shortenable_ids`: Indicates which parts can be truncated if the sequence is too long

Sources: [openprompt/prompt_base.py:22-317](), [openprompt/prompt_base.py:186-241]()

## Tokenization Process

The tokenization process converts wrapped examples into model-ready `InputFeatures`.

### TokenizerWrapper

Different pre-trained models require different tokenization approaches. OpenPrompt uses `TokenizerWrapper` classes to standardize this process:

```mermaid
classDiagram
    class TokenizerWrapper {
        +tokenizer: PreTrainedTokenizer
        +max_seq_length: int
        +truncate_method: str
        +tokenize_one_example(wrapped_example, teacher_forcing)
    }
    
    class MLMTokenizerWrapper {
        +mask_token_id: int
        +tokenize_one_example()
    }
    
    class T5TokenizerWrapper {
        +mask_token_id: int
        +tokenize_one_example()
    }
    
    class T5LMTokenizerWrapper {
        +tokenize_one_example()
    }
    
    TokenizerWrapper <|-- MLMTokenizerWrapper
    TokenizerWrapper <|-- T5TokenizerWrapper
    TokenizerWrapper <|-- T5LMTokenizerWrapper
```

The tokenization process:
1. Takes a wrapped example (list of dictionaries with text and flags)
2. Tokenizes the text portions
3. Applies special handling for tokens like `<mask>`
4. Handles truncation for long sequences
5. Creates an `InputFeatures` object with all necessary fields

Sources: [openprompt/pipeline_base.py:131-138]()

## Few-Shot Learning Support

OpenPrompt provides tools for few-shot learning scenarios, where only a small number of examples are available for training.

### Few-Shot Sampler

The framework includes a `FewShotSampler` to sample a small subset of examples for few-shot learning:

```python
sampler = FewShotSampler(
    num_examples_per_label=8,  # 8-shot learning
    also_sample_dev=True,      # Also sample a dev set
    num_examples_per_label_dev=8  # Same size dev set
)

train_examples = sampler(dataset["train"], seed=42)
```

This supports:
- Sampling a fixed number of examples per class
- Creating balanced training sets
- Reproducible sampling via seeds
- Cross-validation by sampling multiple sets

Sources: [tutorial/4.1_all_tasks_are_generation.py:78]()

## Complete Data Flow Example

To illustrate the complete data flow, here's an example of how data moves through the system for a text classification task:

```mermaid
flowchart TD
    Raw["Raw Dataset Files"]
    DP["DataProcessor"]
    IE["List[InputExample]"]
    PDL["PromptDataLoader"]
    WE["Wrapped Examples"]
    Tok["Tokenization"]
    IF["InputFeatures"]
    Batch["Batched Tensors"]
    Model["PromptModel"]
    
    Raw --> |"load_data()"| DP
    DP --> |"get_examples()"| IE
    IE --> PDL
    PDL --> |"wrap()"| WE
    WE --> |"tokenize()"| Tok
    Tok --> IF
    IF --> |"DataLoader.collate_fn"| Batch
    Batch --> Model
    
    subgraph "Components Used"
        Temp["Template"]
        TokW["TokenizerWrapper"] 
        PLM["Pre-trained LM"]
    end
    
    Temp --> PDL
    TokW --> PDL
    PLM --> Model
```

This flow demonstrates how:
1. Raw data is loaded via dataset processors
2. Data is converted to `InputExample` objects
3. The `PromptDataLoader` applies templates and tokenizes
4. Resulting features are batched and fed to the model

Sources: [openprompt/pipeline_base.py:26-144](), [tutorial/4.1_all_tasks_are_generation.py:269-282]()

## Conclusion

OpenPrompt's data handling system provides a flexible and powerful way to transform raw text data into formatted inputs for prompt-based learning. The system's modular design allows for easy customization at each stage:

1. **Data Loading**: Custom processors for different datasets and tasks
2. **Template Application**: Various template types for different prompting strategies
3. **Tokenization**: Support for different tokenizers and pre-trained models
4. **Batching**: Configurable batching for efficient training

Understanding this data flow is essential for effectively using OpenPrompt, whether for standard tasks or for developing new prompt-based learning methods.

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/data_utils/utils.py](openprompt/data_utils/utils.py)
- [results/README.md](results/README.md)

</details>



## Purpose and Scope

This page documents the core data structures used in the OpenPrompt system for representing and processing data. These structures form the foundation of the data flow pipeline, from raw input examples to model-ready features that can be consumed by pre-trained language models.

This document focuses specifically on the fundamental data containers. For information about dataset-specific processors, see [Dataset Processors](#6.2), and for details about data loading and batching, see [PromptDataLoader](#6.3).

## Core Data Structures Overview

OpenPrompt uses two primary data structures to represent data at different stages of processing:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Raw["Raw Dataset"]
    end
    
    subgraph "Intermediate Representation"
        InputExample["InputExample
        - text_a, text_b
        - label
        - tgt_text
        - meta"]
    end
    
    subgraph "Model-Ready Features"
        InputFeatures["InputFeatures
        - input_ids
        - attention_mask
        - token_type_ids
        - soft_token_ids
        - loss_ids
        ..."]
    end
    
    Raw --> |"DataProcessor"| InputExample
    InputExample --> |"Template + TokenizerWrapper"| InputFeatures
    InputFeatures --> |"PromptModel"| Output["Model Output"]
```

Sources: [openprompt/data_utils/utils.py:14-69](), [openprompt/data_utils/utils.py:72-297]()

## InputExample

The `InputExample` class represents raw input data before tokenization or other model-specific processing. It's designed to be a general-purpose container for text inputs, labels, and other metadata.

### Structure and Attributes

```mermaid
classDiagram
    class InputExample {
        +guid: str
        +text_a: str
        +text_b: str
        +label: Any
        +meta: Dict
        +tgt_text: Union[str, List[str]]
        +to_dict()
        +to_json_string()
        +keys(keep_none: bool)
        +load_examples(path: str)
        +save_examples(examples: List, path: str)
    }
```

Sources: [openprompt/data_utils/utils.py:14-69]()

### Key Attributes

- `text_a`: Primary text input
- `text_b`: Optional second text segment (used for tasks requiring two inputs like entailment)
- `label`: Classification label or other target annotation
- `tgt_text`: Target text for generation tasks
- `meta`: Dictionary for storing additional task-specific information

### Usage

`InputExample` instances are typically created by dataset processors, which convert raw data from various sources into this standardized format. They serve as the input to templates which will then convert them to `InputFeatures`.

The class provides serialization methods (`to_dict()`, `to_json_string()`) and static methods for saving and loading examples to/from files (`save_examples()`, `load_examples()`).

Sources: [openprompt/data_utils/utils.py:14-69]()

## InputFeatures

The `InputFeatures` class represents processed inputs that are ready to be fed into pre-trained language models. It extends Python's dictionary functionality while providing specialized handling for tensor data.

### Structure and Fields

```mermaid
classDiagram
    class InputFeatures {
        +input_ids: Union[List, torch.Tensor]
        +inputs_embeds: torch.Tensor
        +attention_mask: Union[List, torch.Tensor]
        +token_type_ids: Union[List, torch.Tensor]
        +label: Union[int, torch.Tensor]
        +soft_token_ids: Union[List, torch.Tensor]
        +loss_ids: Union[List, torch.Tensor]
        +tgt_text: str
        +...(other fields)
        +to_tensor(device: str)
        +to(device: str)
        +keys(keep_none: bool)
        +values(keep_none: bool)
        +items()
        +to_dict(keep_none: bool)
        +to_json_string(keep_none: bool)
        +collate_fct(batch: List)
    }
```

Sources: [openprompt/data_utils/utils.py:72-297]()

### Key Attributes

- `input_ids`: Token IDs for the input sequence
- `attention_mask`: Mask to avoid attending to padding tokens
- `token_type_ids`: Segment token indices for distinguishing different parts of input
- `soft_token_ids`: IDs for soft/continuous prompt tokens (for soft prompting methods)
- `loss_ids`: Mask indicating which positions to compute loss on (useful for prompting)
- `label`: Target label for classification tasks

### Special Features

The `InputFeatures` class has several special properties that make it particularly useful for handling prompt-based inputs:

1. **Dict-like Behavior**: Implements methods like `keys()`, `values()`, `items()`, and supports dict-style access with `[]`
2. **Tensor Conversion**: Provides methods to convert fields to PyTorch tensors and move them to specific devices
3. **Predefined Keys**: Maintains a set of predefined keys to ensure consistent structure
4. **Collation Support**: Includes a static `collate_fct()` that can be used with PyTorch's DataLoader

### Key Methods

- `to_tensor()`: Converts all tensorable fields to PyTorch tensors
- `to()` / `cuda()`: Moves tensor fields to a specified device
- `keys()`, `values()`, `items()`: Dict-like access methods
- `collate_fct()`: Static method for combining multiple instances into batches

Sources: [openprompt/data_utils/utils.py:72-297]()

## Data Transformation Process

The transformation from raw data to model-ready features involves several steps:

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        direction LR
        Dataset["Dataset"] --> |"DataProcessor.get_examples()"| Examples["List[InputExample]"]
        Examples --> |"Wrapped with"| TemplateExample["Template + InputExample"]
        TemplateExample --> |"Template.wrap_one_example()"| ProcessedExample["Processed Example"]
        ProcessedExample --> |"TokenizerWrapper.tokenize_one_example()"| Features["InputFeatures"]
        Features --> |"Batching by PromptDataLoader"| Batch["Batch of InputFeatures"]
        Batch --> |"PromptModel forward()"| ModelOutputs["Model Outputs"]
    end
```

### Example Transformation Flow

To illustrate the transformation process, consider a simple text classification example:

1. **Raw Data** → text and label
2. **InputExample** → `{"text_a": "The movie was great", "label": "positive"}`
3. **Template Applied** → `{"text": "The movie was great. It was [MASK]."}`
4. **Tokenization** → `InputFeatures` with tokenized IDs, attention mask, etc.
5. **Model Processing** → Outputs through PromptModel

### InputFeatures Special Handling

The `InputFeatures` class implements a special dict-like interface that makes it particularly useful for:

1. **Handling Tensors**: Converting lists to tensors and moving them to the appropriate device
2. **Batching**: Custom collation function for PyTorch DataLoaders
3. **Serialization**: Converting to/from JSON for saving and loading features

Sources: [openprompt/data_utils/utils.py:170-185](), [openprompt/data_utils/utils.py:274-296]()

## Integration with Other Components

```mermaid
flowchart LR
    subgraph "Data Flow in OpenPrompt"
        InputExample --> |"Used by"| Template["Template"]
        Template --> |"Creates"| InputFeatures
        InputFeatures --> |"Batched by"| PromptDataLoader["PromptDataLoader"]
        PromptDataLoader --> |"Fed to"| PromptModel["PromptModel"]
        PromptModel --> |"Uses"| Verbalizer["Verbalizer (optional)"]
    end
```

The data structures integrate with other key components:

- **Template**: Wraps `InputExample` instances and formats them according to prompt templates
- **TokenizerWrapper**: Handles model-specific tokenization to generate `InputFeatures`
- **PromptDataLoader**: Batches `InputFeatures` for efficient processing
- **PromptModel**: Processes batched `InputFeatures` to produce outputs
- **Verbalizer**: Interprets model outputs to produce final predictions (for classification)

Sources: [openprompt/data_utils/utils.py:14-297]()

## Summary

The `InputExample` and `InputFeatures` classes form the foundation of OpenPrompt's data processing pipeline. The `InputExample` class represents raw inputs before prompt application and tokenization, while `InputFeatures` represents processed, model-ready features with special handling for tensors and batching. Together, they enable a seamless flow from raw data to model inputs in the prompt-based learning framework.

---

# Page: Dataset Processors

# Dataset Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datasets/download_nli.sh](datasets/download_nli.sh)
- [datasets/download_text_classification.sh](datasets/download_text_classification.sh)
- [openprompt/data_utils/huggingface_dataset.py](openprompt/data_utils/huggingface_dataset.py)
- [openprompt/data_utils/text_classification_dataset.py](openprompt/data_utils/text_classification_dataset.py)
- [tutorial/4.1_all_tasks_are_generation.py](tutorial/4.1_all_tasks_are_generation.py)

</details>



Dataset Processors in OpenPrompt provide standardized interfaces for loading and processing various NLP datasets. These processors transform raw data from different sources into a unified format (`InputExample` objects) that can be consumed by the OpenPrompt pipeline. For information about the data structures used by these processors, see [Data Structures](#6.1).

## Overview

Dataset Processors serve as adapters between raw data formats and OpenPrompt's internal data representation. Each processor is specialized for a specific dataset and handles its unique format and characteristics.

```mermaid
flowchart LR
    subgraph "Raw Data Sources"
        RawFiles["Raw Data Files (.csv, .txt, .tsv)"]
        HFDatasets["HuggingFace Datasets"]
    end

    subgraph "Dataset Processors"
        DataProcessor["DataProcessor (Base Class)"] 
        TextClassificationProcessors["Text Classification Processors"]
        HuggingFaceProcessors["HuggingFace Dataset Processors"]
        
        DataProcessor --> TextClassificationProcessors
        DataProcessor --> HuggingFaceProcessors
    end

    subgraph "OpenPrompt Pipeline"
        InputExample["InputExample"]
        Template["Template"]
        PromptDataLoader["PromptDataLoader"]
    end

    RawFiles --> TextClassificationProcessors
    HFDatasets --> HuggingFaceProcessors
    
    TextClassificationProcessors --> |"creates"| InputExample
    HuggingFaceProcessors --> |"creates"| InputExample
    
    InputExample --> |"processed by"| Template
    Template --> |"wrapped by"| PromptDataLoader
```

Sources: [openprompt/data_utils/text_classification_dataset.py](), [openprompt/data_utils/huggingface_dataset.py]()

## DataProcessor Base Class

All dataset processors inherit from the `DataProcessor` base class, which provides a common interface for dataset handling.

Key methods in the DataProcessor class:

- `get_examples(data_dir, split)`: Loads and returns examples for a specific data split (train/validation/test)
- `get_labels()`: Returns the list of possible labels for the dataset
- `get_num_labels()`: Returns the number of possible labels

Sources: [openprompt/data_utils/text_classification_dataset.py:27-28]()

## Text Classification Processors

OpenPrompt provides processors for common text classification datasets. These processors parse data from files and convert them into `InputExample` objects with appropriate text fields and labels.

### Available Text Classification Processors

| Processor | Dataset | Description | Labels |
|-----------|---------|-------------|--------|
| `AgnewsProcessor` | AG News | News Topic classification | "World", "Sports", "Business", "Tech" |
| `DBpediaProcessor` | DBpedia | Wikipedia Topic Classification | 14 categories including "company", "school", etc. |
| `ImdbProcessor` | IMDB | Movie Review Sentiment | "negative", "positive" |
| `AmazonProcessor` | Amazon | Product Review Sentiment | "bad", "good" |
| `SST2Processor` | SST-2 | Stanford Sentiment Treebank | "0", "1" (negative/positive) |
| `MnliProcessor` | MNLI | Multi-Genre Natural Language Inference | "contradiction", "entailment", "neutral" |
| `YahooProcessor` | Yahoo Answers | Topic Classification | 10 categories |

```mermaid
classDiagram
    class DataProcessor {
        +get_examples(data_dir, split)
        +get_labels()
        +get_num_labels()
    }
    
    class AgnewsProcessor {
        +labels: ["World", "Sports", "Business", "Tech"]
        +get_examples(data_dir, split)
    }
    
    class ImdbProcessor {
        +labels: ["negative", "positive"]
        +get_examples(data_dir, split)
    }
    
    class DBpediaProcessor {
        +labels: [14 categories]
        +get_examples(data_dir, split)
    }
    
    class SST2Processor {
        +labels: ["0", "1"]
        +get_examples(data_dir, split)
    }
    
    DataProcessor <|-- AgnewsProcessor
    DataProcessor <|-- ImdbProcessor
    DataProcessor <|-- DBpediaProcessor
    DataProcessor <|-- SST2Processor
```

Sources: [openprompt/data_utils/text_classification_dataset.py:30-361]()

### Example: AgnewsProcessor

The `AgnewsProcessor` loads the AG News dataset, which contains news articles classified into four categories:

```python
processor = AgnewsProcessor()
train_examples = processor.get_examples("datasets/TextClassification/agnews", "train")
test_examples = processor.get_examples("datasets/TextClassification/agnews", "test")

# Example input structure
# Each example contains:
# - guid: unique identifier
# - text_a: headline
# - text_b: body
# - label: integer (0-3)
```

Sources: [openprompt/data_utils/text_classification_dataset.py:54-98]()

## HuggingFace Dataset Processors

For SuperGLUE and other datasets available through the HuggingFace Datasets library, OpenPrompt provides dedicated processors that leverage the HuggingFace API.

### Available HuggingFace Dataset Processors

| Processor | Dataset | Description | Labels |
|-----------|---------|-------------|--------|
| `SuperglueMultiRCProcessor` | MultiRC | Reading Comprehension | "No", "Yes" |
| `SuperglueBoolQProcessor` | BoolQ | Boolean Questions | "No", "Yes" |
| `SuperglueCBProcessor` | CB | Textual Entailment | "Entailment", "Not Entailment", "Neutral" |
| `SuperglueCOPAProcessor` | COPA | Causal Reasoning | "No", "Yes" |
| `SuperglueRTEProcessor` | RTE | Textual Entailment | "Entailment", "Not Entailment" |
| `SuperglueWiCProcessor` | WiC | Word Sense Disambiguation | "Same", "Different" |
| `SuperglueWSCProcessor` | WSC | Coreference Resolution | "Different", "Same" |
| `SuperglueRecordProcessor` | ReCoRD | Reading Comprehension | None (generation task) |
| `YahooAnswersTopicsProcessor` | Yahoo Answers Topics | Topic Classification | 10 categories |

```mermaid
flowchart TD
    subgraph "HuggingFace Dataset Processors"
        HFBase["DataProcessor"]
        BoolQ["SuperglueBoolQProcessor"]
        CB["SuperglueCBProcessor"]
        RTE["SuperglueRTEProcessor"]
        WiC["SuperglueWiCProcessor"]
        MultiRC["SuperglueMultiRCProcessor"]
        COPA["SuperglueCOPAProcessor"]
        
        HFBase --> BoolQ
        HFBase --> CB
        HFBase --> RTE
        HFBase --> WiC
        HFBase --> MultiRC
        HFBase --> COPA
    end
    
    subgraph "Data Flow"
        HFDataset["HuggingFace Dataset API"]
        RawData["Dataset JSON/Arrow"]
        InputExamples["InputExample Objects"]
        
        RawData --> HFDataset
        HFDataset --> |"load_dataset()"| HFBase
        BoolQ & CB & RTE & WiC & MultiRC & COPA --> |"transform()"| InputExamples
    end
```

Sources: [openprompt/data_utils/huggingface_dataset.py:28-276]()

### Example: SuperglueBoolQProcessor

The `SuperglueBoolQProcessor` loads the BoolQ dataset, which contains boolean (yes/no) questions with relevant passages:

```python
processor = SuperglueBoolQProcessor()
train_examples = processor.get_examples("datasets/superglue", "train")
validation_examples = processor.get_examples("datasets/superglue", "validation")

# Each example contains:
# - guid: unique identifier
# - text_a: passage
# - text_b: question
# - label: integer (0 or 1)
```

Sources: [openprompt/data_utils/huggingface_dataset.py:50-69]()

## Usage Pattern

Dataset processors are typically used in the following way:

1. Create an instance of the appropriate processor
2. Load examples for train/validation/test splits
3. Pass the examples to a `PromptDataLoader` along with a template and tokenizer

```mermaid
sequenceDiagram
    participant User
    participant Processor as "DataProcessor"
    participant DataLoader as "PromptDataLoader"
    participant Model as "PromptModel"
    
    User->>Processor: Create processor instance
    User->>Processor: processor.get_examples(data_dir, "train")
    Processor-->>User: list of InputExample objects
    
    User->>DataLoader: Create PromptDataLoader with examples + template
    User->>Model: Train or evaluate with DataLoader
    
    Note over Processor,DataLoader: The Processor transforms raw data<br/>into the format needed by OpenPrompt
```

Sources: [tutorial/4.1_all_tasks_are_generation.py:84-244]()

### Example Usage

Here's a typical usage pattern from the tutorials:

```python
# Import the PROCESSORS registry
from openprompt.data_utils import PROCESSORS

# Get the appropriate processor
Processor = PROCESSORS["super_glue.boolq"]
processor = Processor()

# Load dataset examples
dataset = {}
dataset['train'] = processor.get_train_examples(data_dir)
dataset['validation'] = processor.get_dev_examples(data_dir)
dataset['test'] = processor.get_test_examples(data_dir)

# Get label information
class_labels = processor.get_labels()

# Later, use with PromptDataLoader
train_dataloader = PromptDataLoader(
    dataset=dataset["train"], 
    template=mytemplate, 
    tokenizer=tokenizer,
    # other arguments...
)
```

Sources: [tutorial/4.1_all_tasks_are_generation.py:84-104](), [tutorial/4.1_all_tasks_are_generation.py:269-272]()

## Dataset Registry

For convenience, OpenPrompt maintains registry dictionaries that map dataset names to their processors:

### Text Classification Processors Registry

```python
PROCESSORS = {
    "agnews": AgnewsProcessor,
    "dbpedia": DBpediaProcessor,
    "amazon": AmazonProcessor,
    "imdb": ImdbProcessor,
    "sst-2": SST2Processor,
    "mnli": MnliProcessor,
    "yahoo": YahooProcessor,
}
```

Sources: [openprompt/data_utils/text_classification_dataset.py:353-361]()

### HuggingFace Dataset Processors Registry

```python
PROCESSORS = {
    "super_glue.multirc": SuperglueMultiRCProcessor,
    "super_glue.boolq": SuperglueBoolQProcessor,
    "super_glue.cb": SuperglueCBProcessor,
    "super_glue.copa": SuperglueCOPAProcessor,
    "super_glue.rte": SuperglueRTEProcessor,
    "super_glue.wic": SuperglueWiCProcessor,
    "super_glue.wsc": SuperglueWSCProcessor,
    "super_glue.record": SuperglueRecordProcessor,
    "yahoo_answers_topics": YahooAnswersTopicsProcessor
}
```

Sources: [openprompt/data_utils/huggingface_dataset.py:266-276]()

## Data Format

The processors transform raw data into standardized `InputExample` objects with the following fields:

- `guid`: Unique identifier for the example
- `text_a`: First piece of text (e.g., premise, headline, question)
- `text_b`: Optional second piece of text (e.g., hypothesis, body, answer)
- `label`: Integer label corresponding to the class
- `meta`: Optional dictionary containing additional information

This uniform format allows the rest of the OpenPrompt pipeline to process data consistently regardless of the original dataset format.

Sources: [openprompt/data_utils/text_classification_dataset.py:46-48](), [openprompt/data_utils/huggingface_dataset.py:47-48]()

## Creating Custom Processors

To create a custom processor for a new dataset:

1. Subclass `DataProcessor`
2. Define a `labels` list in the `__init__` method
3. Implement the `get_examples` method to load and parse data
4. Optionally implement a `transform` method to convert individual examples

Example template:

```python
class MyDatasetProcessor(DataProcessor):
    def __init__(self):
        super().__init__()
        self.labels = ["label1", "label2", ...]  # Define your labels
    
    def get_examples(self, data_dir, split):
        examples = []
        # Load data from files in data_dir
        # Create InputExample objects
        return examples
```

Sources: [openprompt/data_utils/text_classification_dataset.py:53-98](), [openprompt/data_utils/huggingface_dataset.py:28-48]()

---

# Page: PromptDataLoader

# PromptDataLoader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/notes/examples.rst](docs/source/notes/examples.rst)
- [docs/source/notes/verbalizer.rst](docs/source/notes/verbalizer.rst)
- [openprompt/pipeline_base.py](openprompt/pipeline_base.py)
- [openprompt/prompt_base.py](openprompt/prompt_base.py)
- [openprompt/utils/crossfit_metrics.py](openprompt/utils/crossfit_metrics.py)
- [tutorial/6.1_chinese_dataset_uer_t5.py](tutorial/6.1_chinese_dataset_uer_t5.py)

</details>



## Purpose and Overview

The `PromptDataLoader` is a specialized data loader component in the OpenPrompt framework that bridges raw input data and prompt-learning models. It transforms input examples by wrapping them with templates, tokenizing the wrapped text, and batching the processed examples for efficient training and inference. This component handles the complex data processing pipeline required for prompt-based learning approaches.

For information about broader data handling concepts, see [Data Structures](#6.1) and [Dataset Processors](#6.2).

## Architecture and Data Flow

`PromptDataLoader` sits at a crucial position in the OpenPrompt data processing pipeline:

```mermaid
flowchart LR
    subgraph "Raw Data"
        RawDataset["Dataset"]
    end

    subgraph "Processing Pipeline"
        RawDataset --> |wrapped with| Template["Template"]
        Template --> |tokenized by| TokenizerWrapper["TokenizerWrapper"]
        TokenizerWrapper --> |produces| InputFeatures["InputFeatures"]
        InputFeatures --> |batched by| PromptDataLoader["PromptDataLoader"]
    end

    PromptDataLoader --> |feeds| PromptModel["PromptModel"]
```

The internal processing flow within `PromptDataLoader`:

```mermaid
flowchart TB
    subgraph "PromptDataLoader Internal Process"
        direction TB
        Initialize["1. Initialize with dataset,\ntemplate, tokenizer"] --> 
        Wrap["2. wrap(): Apply template\nto each example"] --> 
        Tokenize["3. tokenize(): Convert to\nInputFeatures"] -->
        CreateLoader["4. Create PyTorch DataLoader\nwith collation function"] -->
        Iterate["5. Provide iteration interface"]
    end

    Dataset["Dataset of InputExamples"] --> Initialize
    Template["Template"] --> Initialize
    TokenizerWrapper["TokenizerWrapper"] --> Initialize
    
    Iterate --> BatchedFeatures["Batched InputFeatures"]
    BatchedFeatures --> Model["Prompt Model"]
```

Sources: [openprompt/pipeline_base.py:26-144](https://github.com/thunlp/OpenPrompt)

## Key Components and Initialization

### Dataset

The `PromptDataLoader` accepts input data as either:
- A list of `InputExample` objects
- A PyTorch `Dataset` object that implements `__iter__` and `__len__` methods

Each `InputExample` contains input text that can be referenced by the template.

### Template

The template (instance of a `Template` subclass) defines the prompt pattern to wrap around input examples. It processes each example by:
- Inserting input text at specified placeholders
- Adding mask tokens where predictions should occur
- Managing special tokens for the prompt structure

### Tokenizer Wrapper

The tokenizer wrapper adapts a pretrained tokenizer to handle prompt-specific requirements:
- Tokenizes the wrapped examples according to the model's vocabulary
- Manages special tokens for different model architectures
- Handles sequence length constraints through truncation

### Constructor Parameters

The `PromptDataLoader` initializes with these key parameters:

```python
PromptDataLoader(
    dataset,                     # Dataset of examples
    template,                    # Template instance
    tokenizer_wrapper=None,      # Optional pre-configured TokenizerWrapper
    tokenizer=None,              # Pretrained tokenizer 
    tokenizer_wrapper_class=None,# Class to create TokenizerWrapper
    verbalizer=None,             # Optional verbalizer
    max_seq_length=512,          # Maximum sequence length
    batch_size=1,                # Batch size
    shuffle=False,               # Whether to shuffle data
    teacher_forcing=False,       # For generation tasks
    decoder_max_length=-1,       # For encoder-decoder models
    predict_eos_token=False,     # For generation tasks
    truncate_method="tail",      # Truncation strategy
    drop_last=False              # Whether to drop last incomplete batch
)
```

Sources: [openprompt/pipeline_base.py:44-60](https://github.com/thunlp/OpenPrompt)

## Workflow and Core Functions

### Initialization Process

When a `PromptDataLoader` is created:

1. It validates the dataset has `__iter__` and `__len__` methods
2. It initializes internal storage for wrapped and tokenized data
3. If no tokenizer_wrapper is provided, it creates one from the class and tokenizer
4. It validates that the template has a `wrap_one_example` method
5. It processes the dataset through the `wrap()` and `tokenize()` methods
6. It creates an internal PyTorch DataLoader with the specified parameters

### The wrap() Method

The `wrap()` method processes each example in the raw dataset by:

1. Applying any verbalizer preprocessing if available
2. Calling the template's `wrap_one_example()` method on each example
3. Storing the result in the wrapped_dataset list

Source: [openprompt/pipeline_base.py:117-129](https://github.com/thunlp/OpenPrompt)

### The tokenize() Method

The `tokenize()` method:

1. Iterates through each wrapped example
2. Passes it to the tokenizer wrapper's `tokenize_one_example()` method
3. Converts the result to an `InputFeatures` object
4. Stores these features in the tensor_dataset list

Source: [openprompt/pipeline_base.py:131-138](https://github.com/thunlp/OpenPrompt)

### Iteration Interface

The `PromptDataLoader` delegates iteration to its internal PyTorch DataLoader:
- `__len__()` returns the length of the internal dataloader
- `__iter__()` returns an iterator over the dataloader's batches

This allows `PromptDataLoader` to be used in loops like a standard PyTorch DataLoader.

Sources: [openprompt/pipeline_base.py:140-144](https://github.com/thunlp/OpenPrompt)

## Usage Examples

### Basic Usage

```python
# Load a pretrained model and tokenizer
plm, tokenizer, model_config, WrapperClass = load_plm("bert", "bert-base-cased")

# Create a template
template = ManualTemplate(
    text='{"placeholder":"text_a"} It was {"mask"}',
    tokenizer=tokenizer
)

# Initialize the dataloader
data_loader = PromptDataLoader(
    dataset=dataset,
    template=template,
    tokenizer=tokenizer,
    tokenizer_wrapper_class=WrapperClass,
    max_seq_length=128,
    batch_size=16,
    shuffle=True
)

# Use in training or inference
for batch in data_loader:
    logits = prompt_model(batch)
    # Process outputs...
```

### With Teacher Forcing for Generation Tasks

```python
generation_loader = PromptDataLoader(
    dataset=dataset,
    template=template,
    tokenizer=tokenizer,
    tokenizer_wrapper_class=WrapperClass,
    max_seq_length=512,
    batch_size=8,
    teacher_forcing=True,  # Enable teacher forcing
    predict_eos_token=True,  # Predict EOS token for generation
    decoder_max_length=100  # Maximum generation length
)
```

Sources: [README.md:208-214](https://github.com/thunlp/OpenPrompt), [docs/source/notes/examples.rst:128-134](https://github.com/thunlp/OpenPrompt)

## Configuration Options

The `PromptDataLoader` offers various configuration options to adapt to different use cases:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dataset` | Input dataset of examples | Required |
| `template` | Template instance for prompt creation | Required |
| `tokenizer_wrapper` | Preconfigured TokenizerWrapper instance | Optional |
| `tokenizer` | Pretrained tokenizer (with tokenizer_wrapper_class) | Optional |
| `tokenizer_wrapper_class` | Class to create TokenizerWrapper (with tokenizer) | Optional |
| `verbalizer` | Verbalizer for label mapping (may preprocess examples) | None |
| `max_seq_length` | Maximum sequence length for tokenization | 512 |
| `batch_size` | Batch size for data loading | 1 |
| `shuffle` | Whether to shuffle the data | False |
| `teacher_forcing` | Fill mask with target text (for generation models) | False |
| `decoder_max_length` | Maximum decoder length (for encoder-decoder models) | -1 |
| `predict_eos_token` | Whether to predict the EOS token (for generation) | False |
| `truncate_method` | Method for truncation ("head", "tail", "balanced") | "tail" |
| `drop_last` | Whether to drop the last incomplete batch | False |

Sources: [openprompt/pipeline_base.py:44-60](https://github.com/thunlp/OpenPrompt)

## Advanced Customization

### Custom Tokenizer Wrapper

For models or tasks with specific tokenization needs, you can create a custom tokenizer wrapper:

```python
# Example from tutorial/6.1_chinese_dataset_uer_t5.py
class T5BertTokenizerWrapper(T5TokenizerWrapper):
    def mask_token(self, id):
        return f"extra{id}"

    def mask_token_ids(self, id):
        return self.tokenizer.convert_tokens_to_ids(f"extra{id}")
        
# Use the custom wrapper
tokenizer_wrapper = T5BertTokenizerWrapper(
    max_seq_length=128, 
    tokenizer=tokenizer, 
    decoder_max_length=5, 
    decode_from_pad=False
)

data_loader = PromptDataLoader(
    dataset=dataset,
    template=template,
    tokenizer_wrapper=tokenizer_wrapper,
    batch_size=16,
    shuffle=True
)
```

Sources: [tutorial/6.1_chinese_dataset_uer_t5.py:47-55](https://github.com/thunlp/OpenPrompt)

## Integration with Complete Pipeline

The `PromptDataLoader` is typically used within the following workflow:

```mermaid
flowchart LR
    subgraph "Prompt Learning Pipeline"
        direction TB
        Data["1. Prepare Dataset\n(InputExamples)"] --> 
        Template["2. Create Template"] -->
        Verbalizer["3. Create Verbalizer\n(optional)"] -->
        DataLoader["4. Initialize PromptDataLoader"] -->
        Model["5. Create PromptModel"] -->
        Training["6. Train/Evaluate"]
    end
```

A complete example integrating `PromptDataLoader` with other OpenPrompt components:

```python
# 1. Define dataset
dataset = [
    InputExample(guid=0, text_a="Albert Einstein was one of the greatest intellects of his time."),
    InputExample(guid=1, text_a="The film was badly made.")
]

# 2. Load PLM and tokenizer
plm, tokenizer, model_config, WrapperClass = load_plm("bert", "bert-base-cased")

# 3. Create template
template = ManualTemplate(text='{"placeholder":"text_a"} It was {"mask"}', tokenizer=tokenizer)

# 4. Create verbalizer
verbalizer = ManualVerbalizer(
    classes=["negative", "positive"],
    label_words={"negative": ["bad"], "positive": ["good", "wonderful", "great"]},
    tokenizer=tokenizer
)

# 5. Create PromptDataLoader
data_loader = PromptDataLoader(
    dataset=dataset,
    template=template,
    tokenizer=tokenizer,
    tokenizer_wrapper_class=WrapperClass,
    max_seq_length=128,
    batch_size=2
)

# 6. Create model and make predictions
prompt_model = PromptForClassification(template=template, plm=plm, verbalizer=verbalizer)

for batch in data_loader:
    logits = prompt_model(batch)
    preds = torch.argmax(logits, dim=-1)
    # Process predictions...
```

Sources: [README.md:127-232](https://github.com/thunlp/OpenPrompt), [docs/source/notes/examples.rst:20-151](https://github.com/thunlp/OpenPrompt)

## Summary

The `PromptDataLoader` is a critical component in the OpenPrompt framework that:

1. Processes raw data through template wrapping and tokenization
2. Manages data preparation specific to prompt-based learning
3. Provides an iteration interface for efficiently feeding data to models
4. Offers flexible configuration options for various prompt-learning scenarios

By handling the complex data processing required for prompt-based approaches, it allows users to focus on designing effective templates and verbalizers rather than dealing with data preparation logistics.

---

# Page: Few-shot Sampling

# Few-shot Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [experiments/relation_classification_ptr.yaml](experiments/relation_classification_ptr.yaml)
- [openprompt/data_utils/data_sampler.py](openprompt/data_utils/data_sampler.py)
- [openprompt/prompts/automatic_verbalizer.py](openprompt/prompts/automatic_verbalizer.py)
- [openprompt/prompts/manual_verbalizer.py](openprompt/prompts/manual_verbalizer.py)
- [openprompt/prompts/one2one_verbalizer.py](openprompt/prompts/one2one_verbalizer.py)
- [openprompt/prompts/ptr_prompts.py](openprompt/prompts/ptr_prompts.py)
- [openprompt/utils/calibrate.py](openprompt/utils/calibrate.py)
- [referenced_yamls/1107032409468965.yaml](referenced_yamls/1107032409468965.yaml)
- [scripts/TextClassification/agnews/manual_template.txt](scripts/TextClassification/agnews/manual_template.txt)
- [scripts/Typing/FewNERD/knowledeable_verbalizer.json](scripts/Typing/FewNERD/knowledeable_verbalizer.json)
- [tutorial/1.2_soft_verbalizers.py](tutorial/1.2_soft_verbalizers.py)
- [tutorial/1.3_calibration.py](tutorial/1.3_calibration.py)

</details>



Few-shot sampling is a critical component of the OpenPrompt framework that enables the creation of small, balanced datasets for few-shot learning experiments. This page documents the implementation and usage of the `FewShotSampler` class, which provides functionality to sample a small subset of examples from a larger dataset, either by total number or by maintaining a fixed number of examples per class.

For information about the broader data handling in OpenPrompt, see [Data Handling](#6), and for specific data structures used with the sampler, see [Data Structures](#6.1).

## Overview

Few-shot learning is a paradigm where models must learn from a very limited number of examples. In prompt-based learning, this is particularly important as it can demonstrate a model's ability to generalize from minimal supervision. The `FewShotSampler` provides a systematic way to create these small datasets with controlled composition.

```mermaid
flowchart TB
    subgraph "Few-Shot Learning Workflow"
        OriginalDataset["Original Dataset"]
        FewShotSampler["FewShotSampler"]
        SampledTrainData["Sampled Train Data"]
        SampledDevData["Sampled Dev Data (optional)"]
        Template["Template"]
        PromptDataLoader["PromptDataLoader"]
        PLM["Pre-trained Language Model"]
        
        OriginalDataset --> FewShotSampler
        FewShotSampler --> SampledTrainData
        FewShotSampler --> SampledDevData
        
        SampledTrainData --> PromptDataLoader
        SampledDevData --> PromptDataLoader
        Template --> PromptDataLoader
        PromptDataLoader --> PLM
    end
```

Sources: [openprompt/data_utils/data_sampler.py:13-54](openprompt/data_utils/data_sampler.py:13-54), [tutorial/1.2_soft_verbalizers.py:7-11](tutorial/1.2_soft_verbalizers.py:7-11)

## FewShotSampler Class

The `FewShotSampler` class is the core implementation of few-shot sampling in OpenPrompt.

### Initialization Parameters

The sampler can be configured with the following parameters:

- `num_examples_total`: (Strategy I) Total number of examples to sample across all classes
- `num_examples_per_label`: (Strategy II) Number of examples to sample per class
- `also_sample_dev`: Whether to apply sampling to development data
- `num_examples_total_dev`: Total examples for dev set (when using Strategy I)
- `num_examples_per_label_dev`: Examples per label for dev set (when using Strategy II)

Note: You must specify either `num_examples_total` or `num_examples_per_label`, but not both.

```mermaid
classDiagram
    class FewShotSampler {
        +num_examples_total: int
        +num_examples_per_label: int
        +also_sample_dev: bool
        +num_examples_total_dev: int
        +num_examples_per_label_dev: int
        +__init__(num_examples_total, num_examples_per_label, also_sample_dev, num_examples_total_dev, num_examples_per_label_dev)
        +__call__(train_dataset, valid_dataset, seed)
        -_sample(data, seed, sample_twice, is_dev)
        -sample_total(indices, num_examples_total)
        -sample_per_label(indices, labels, num_examples_per_label)
    }
```

Sources: [openprompt/data_utils/data_sampler.py:13-54](openprompt/data_utils/data_sampler.py:13-54)

## Sampling Strategies

The `FewShotSampler` implements two distinct sampling strategies:

### Strategy I: Fixed Total Number

This strategy samples a fixed total number of examples across all classes. The examples are randomly selected from the entire dataset.

```python
# Example usage of Strategy I
sampler = FewShotSampler(num_examples_total=100, also_sample_dev=True, num_examples_total_dev=50)
```

The implementation uses a simple shuffle and slice operation:

```mermaid
flowchart TD
    A["Input: dataset indices"] --> B["Shuffle indices randomly"]
    B --> C["Take first num_examples_total indices"]
    C --> D["Return selected indices"]
```

Sources: [openprompt/data_utils/data_sampler.py:127-142](openprompt/data_utils/data_sampler.py:127-142)

### Strategy II: Fixed Number Per Label

This strategy ensures a balanced dataset by sampling the same number of examples for each class. This is particularly important when dealing with imbalanced datasets.

```python
# Example usage of Strategy II
sampler = FewShotSampler(num_examples_per_label=16, also_sample_dev=True, num_examples_per_label_dev=16)
```

The implementation works by:
1. Grouping examples by label
2. Shuffling within each label group
3. Selecting the specified number from each label group
4. Combining and shuffling the final selection

```mermaid
flowchart TD
    A["Input: dataset indices and labels"] --> B["Group indices by label"]
    B --> C["For each label group, shuffle indices"]
    C --> D["Take num_examples_per_label from each group"]
    D --> E["Combine selected indices from all groups"]
    E --> F["Shuffle combined indices"]
    F --> G["Return selected indices"]
```

Sources: [openprompt/data_utils/data_sampler.py:144-172](openprompt/data_utils/data_sampler.py:144-172)

## Sampling Development/Validation Sets

The `FewShotSampler` can also sample a development or validation set alongside the training set. There are two approaches:

1. **Sampling from the same dataset** (when `valid_dataset` is None): The sampler splits the input dataset into training and development subsets.

2. **Sampling from a separate dataset** (when `valid_dataset` is provided): The sampler samples from both datasets independently.

```mermaid
flowchart TB
    subgraph "Development Set Sampling"
        A["Input: train_dataset, valid_dataset (optional), seed"] 
        
        B{"valid_dataset is None?"}
        C["sample_twice = True"]
        D["Sample train_dataset twice"]
        E["Return (train_subset, dev_subset)"]
        
        F["Sample train_dataset"]
        G["Sample valid_dataset"]
        H["Return (train_subset, valid_subset)"]
        
        A --> B
        B -- Yes --> C
        C --> D
        D --> E
        
        B -- No --> F
        F --> G
        G --> H
    end
```

Sources: [openprompt/data_utils/data_sampler.py:55-81](openprompt/data_utils/data_sampler.py:55-81), [openprompt/data_utils/data_sampler.py:83-124](openprompt/data_utils/data_sampler.py:83-124)

## Usage Examples

### Basic Code Usage

The `FewShotSampler` is typically used after loading the dataset and before creating the `PromptDataLoader`:

```python
from openprompt.data_utils.data_sampler import FewShotSampler

# Create a sampler
sampler = FewShotSampler(
    num_examples_per_label=16,      # Sample 16 examples per class
    num_examples_per_label_dev=16,  # Same for dev set
    also_sample_dev=True            # Create a dev set too
)

# Apply the sampler to the dataset
dataset['train'], dataset['validation'] = sampler(dataset['train'])
```

Sources: [tutorial/1.2_soft_verbalizers.py:7-11](tutorial/1.2_soft_verbalizers.py:7-11)

### Configuration in YAML Files

Few-shot sampling is commonly configured in YAML files for experiments:

```yaml
learning_setting: few_shot

few_shot:
  parent_config: learning_setting
  few_shot_sampling: sampling_from_train
  
sampling_from_train:
  parent_config: few_shot_sampling
  num_examples_per_label: 8
  also_sample_dev: True
  num_examples_per_label_dev: 8
  seed:
    - 123
```

Sources: [referenced_yamls/1107032409468965.yaml:33-111](referenced_yamls/1107032409468965.yaml:33-111), [experiments/relation_classification_ptr.yaml:63-75](experiments/relation_classification_ptr.yaml:63-75)

## Integration with the OpenPrompt Framework

The `FewShotSampler` is a key component in the data processing pipeline of OpenPrompt, typically used after dataset loading and before creating the `PromptDataLoader`.

```mermaid
flowchart LR
    subgraph "OpenPrompt Data Flow"
        direction LR
        DataProcessor["DataProcessor"] --> |"creates"| InputExamples["InputExample[]"]
        InputExamples --> |"sampled by"| FewShotSampler
        FewShotSampler --> |"creates"| SampledExamples["Sampled InputExample[]"]
        SampledExamples --> |"wrapped with"| Template
        Template --> |"tokenized by"| TokenizerWrapper
        TokenizerWrapper --> |"creates"| InputFeatures
        InputFeatures --> |"batched by"| PromptDataLoader
        PromptDataLoader --> |"feeds into"| PromptModel
    end
```

The `FewShotSampler` works with both:

- PyTorch's `Dataset` objects
- Simple Python `List` objects containing `InputExample` instances

The returned type matches the input type, allowing seamless integration with existing data processing code.

Sources: [openprompt/data_utils/data_sampler.py:13-54](openprompt/data_utils/data_sampler.py:13-54), [openprompt/data_utils/data_sampler.py:55-81](openprompt/data_utils/data_sampler.py:55-81)

## Special Considerations

### Handling Insufficient Examples

When using Strategy II (fixed number per label), the sampler checks if there are enough examples for each label. If there aren't enough examples for a label, it will log a warning and use all available examples for that label.

```python
if len(tmp) < num_examples_per_label:
    logger.info("Not enough examples of label {} can be sampled".format(label))
```

Sources: [openprompt/data_utils/data_sampler.py:165-166](openprompt/data_utils/data_sampler.py:165-166)

### Reproducibility with Seeds

To ensure reproducible sampling, you can provide a random seed to the `__call__` method:

```python
# For reproducible sampling
train_subset = sampler(train_dataset, seed=42)
```

The seed is used to initialize a numpy random state for consistent shuffling:

```python
if seed is not None:
    self.rng = np.random.RandomState(seed)
else:
    self.rng = np.random.RandomState()
```

For experiment configurations, you can specify seeds in the YAML file:

```yaml
sampling_from_train:
  # ...other parameters...
  seed:
    - 123
```

Sources: [openprompt/data_utils/data_sampler.py:89-92](openprompt/data_utils/data_sampler.py:89-92), [referenced_yamls/1107032409468965.yaml:109-111](referenced_yamls/1107032409468965.yaml:109-111)

## Common Use Cases and Examples

Few-shot sampling is commonly used in the following scenarios:

1. **Few-shot classification**: Sample a small number of examples per class to train a classifier.
2. **Calibration for verbalizers**: Create a small support set for calibrating verbalizers.
3. **Cross-validation in few-shot settings**: Create multiple few-shot dataset splits with different random seeds.

For example, when calibrating a verbalizer:

```python
support_sampler = FewShotSampler(num_examples_total=200, also_sample_dev=False)
dataset['support'] = support_sampler(dataset['train'], seed=1)

# Remove the labels for calibration
for example in dataset['support']:
    example.label = -1
```

Sources: [tutorial/1.3_calibration.py:29-38](tutorial/1.3_calibration.py:29-38)

## Summary

The `FewShotSampler` is a flexible and powerful tool for creating few-shot learning datasets in the OpenPrompt framework. It supports two main sampling strategies (fixed total and fixed per label) and can handle both training and development set sampling. Its integration with the rest of the OpenPrompt components makes it easy to use in prompt-based learning experiments.

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/cli.py](experiments/cli.py)
- [openprompt/trainer.py](openprompt/trainer.py)

</details>



This document describes the training and evaluation system in OpenPrompt, which manages the complete lifecycle of prompt-based models from initialization through training to final evaluation. The system is built around a flexible Runner architecture that handles different task types (classification, generation) and supports various prompt learning paradigms.

For information about data handling before it reaches the training pipeline, see [Data Handling](#6).

## Runner Architecture

The training and evaluation system in OpenPrompt uses a hierarchical "Runner" architecture that handles all aspects of model training and evaluation.

```mermaid
graph TD
    subgraph "Runner System Hierarchy"
        BaseRunner["BaseRunner"] --> ClassificationRunner["ClassificationRunner"]
        BaseRunner --> GenerationRunner["GenerationRunner"] 
        ClassificationRunner --> LMBFFRunner["LMBFFClassificationRunner"]
        ClassificationRunner --> ProtoVerbRunner["ProtoVerbClassificationRunner"]
    end
```

### Base Runner

The `BaseRunner` class provides the core functionality for:
- Managing training, validation, and test dataloaders
- Configuring optimizers and learning rate schedulers
- Executing training and evaluation loops
- Checkpointing model states
- Logging metrics via TensorBoard

Sources: [openprompt/trainer.py:30-357]()

### Task-Specific Runners

OpenPrompt provides specialized runners for different tasks:

**ClassificationRunner**
- Handles classification-specific loss functions (cross-entropy, NLL)
- Processes classification metrics (accuracy, F1, etc.)
- Manages label handling for classification tasks

**GenerationRunner**
- Manages generation-specific inference processes
- Supports text generation metrics (BLEU, ROUGE, etc.)
- Handles sequence generation parameters

Sources: [openprompt/trainer.py:359-466](), [openprompt/trainer.py:468-520]()

### Specialized Runners

OpenPrompt also includes specialized runners for advanced techniques:

- **LMBFFClassificationRunner**: Implements the Language Model for Better Few-shot Finetuning approach with automatic template and verbalizer generation
- **ProtoVerbClassificationRunner**: Implements the Prototypical Verbalizer approach for few-shot learning

## Training Flow

The complete training process in OpenPrompt follows this structured flow:

```mermaid
flowchart TD
    subgraph "Training Flow"
        Configure["1. Configure Optimizers"] --> Initialize["2. Prompt Initialize"]
        Initialize --> TrainEpoch["3. Training Epoch"]
        TrainEpoch --> ValidEpoch["4. Validation Epoch"]
        ValidEpoch --> |"Better score"| SaveBest["5a. Save Best Checkpoint"]
        ValidEpoch --> SaveLast["5b. Save Last Checkpoint"]
        SaveBest --> NextEpoch["6. Check Stop Criterion"]
        SaveLast --> NextEpoch
        NextEpoch --> |"Continue"| TrainEpoch
        NextEpoch --> |"Finished"| TestEpoch["7. Test Best Model"]
    end
```

Sources: [openprompt/trainer.py:323-356]()

### Optimizer Configuration

A key feature of OpenPrompt's training system is its ability to use different optimizers for different components of the model:

```mermaid
flowchart LR
    subgraph "Component-Specific Optimization"
        OptConfig["Optimizer Configuration"] --> PLMOpt["PLM Optimizer"]
        OptConfig --> TemplateOpt["Template Optimizer"]
        OptConfig --> VerbalizerOpt["Verbalizer Optimizer"]
        
        PLMOpt --> AdamW["AdamW + Scheduler"]
        TemplateOpt --> |"Based on template type"| TemplateOptimizers["AdamW/Adafactor/Custom"]
        VerbalizerOpt --> |"Based on verbalizer type"| VerbalizerOptimizers["AdamW/Custom"]
    end
```

The system distinguishes between:
- PLM parameters - typically using AdamW with linear warmup
- Template parameters - with optimization strategies based on template type
- Verbalizer parameters - for learnable verbalizers

Sources: [openprompt/trainer.py:105-197]()

### Training Loop Execution

The training loop processes each batch with support for:

```mermaid
flowchart TD
    subgraph "Training Loop"
        Batch["Batch from DataLoader"] --> Forward["Forward Pass"]
        Forward --> Loss["Loss Computation"]
        Loss --> Backward["Backward Pass"]
        Backward --> |"Optional"| GradientClip["Gradient Clipping"]
        GradientClip --> |"Every N steps"| Optimize["Optimizer Step"]
        Optimize --> LRSchedule["Learning Rate Schedule"]
        LRSchedule --> NextBatch["Next Batch"]
    end
```

The training loop includes features like:
- Gradient accumulation for effective larger batch sizes
- Gradient clipping to prevent exploding gradients
- Per-component optimization with different optimizers
- Logging of training metrics

Sources: [openprompt/trainer.py:279-317]()

### Checkpointing System

OpenPrompt's comprehensive checkpointing system saves:

| Component | What's Saved |
|-----------|-------------|
| Model | Complete state dictionary |
| Optimizers | States for all optimizers |
| Schedulers | States for all schedulers |
| Training State | Current epoch, step, best score |
| Validation Metrics | Performance on validation set |

This enables:
- Resuming training from interruptions
- Model selection based on validation metrics
- Test-time deployment of best models

Sources: [openprompt/trainer.py:199-253]()

## Evaluation Process

The evaluation process assesses model performance on validation and test datasets:

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        InferenceStep["Inference Step"] --> |"Batch by batch"| CollectOutputs["Collect Outputs"]
        CollectOutputs --> SaveResults["Save Results"]
        SaveResults --> CalculateMetrics["Calculate Metrics"]
        CalculateMetrics --> LogMetrics["Log Metrics"]
    end
```

### Task-Specific Evaluation

Evaluation differs based on the task type:

**Classification Task Evaluation**
- Extracts logits from model outputs
- Converts logits to predicted labels
- Compares predictions with ground truth
- Calculates metrics like accuracy, F1, etc.

**Generation Task Evaluation**
- Generates text sequences from inputs
- Compares generated text with target text
- Calculates metrics like BLEU, ROUGE, etc.

Sources: [openprompt/trainer.py:263-277](), [openprompt/trainer.py:403-425](), [openprompt/trainer.py:495-516]()

## Learning Settings

OpenPrompt supports different learning paradigms:

```mermaid
flowchart TD
    subgraph "Learning Settings"
        CLI["CLI Entry Point"] --> Config["Configuration"]
        Config --> Settings["Learning Setting"]
        Settings --> FullShot["Full-Shot Learning"]
        Settings --> FewShot["Few-Shot Learning"]
        Settings --> ZeroShot["Zero-Shot Learning"]
        
        FewShot --> |"Uses"| Sampler["FewShotSampler"]
        Sampler --> |"Creates"| SampledDatasets["Sampled Datasets"]
        
        FullShot --> Runner["Runner System"]
        SampledDatasets --> Runner
        ZeroShot --> |"Test Only"| Runner
    end
```

- **Full-shot learning**: Uses the entire training dataset
- **Few-shot learning**: Uses a small sample of examples per class
- **Zero-shot learning**: No training data, direct inference

The system handles all these scenarios through the configuration system and appropriate runner selection.

Sources: [experiments/cli.py:57-118]()

## Command-Line Interface Integration

OpenPrompt provides a convenient CLI for running experiments:

```mermaid
flowchart TD
    subgraph "CLI Integration"
        CLI["cli.py"] --> |"Parse Arguments"| Config["Load Configuration"]
        Config --> |"Select"| LearningSettings["Learning Settings"]
        LearningSettings --> BuildTrainer["Build Trainer"]
        
        BuildTrainer --> LoadPLM["Load PLM"]
        BuildTrainer --> LoadTemplate["Load Template"]
        BuildTrainer --> LoadVerbalizer["Load Verbalizer"]
        BuildTrainer --> BuildDataloaders["Build Dataloaders"]
        
        LoadPLM --> CreateModel["Create PromptModel"]
        LoadTemplate --> CreateModel
        LoadVerbalizer --> CreateModel
        
        CreateModel --> SelectRunner["Select Runner Class"]
        BuildDataloaders --> SelectRunner
        
        SelectRunner --> Run["runner.run()"]
    end
```

The CLI handles the full experiment lifecycle, from configuration to results reporting.

Sources: [experiments/cli.py:120-193]()

## Practical Usage Examples

### Training a Classification Model

To train a classification model using OpenPrompt:

1. Define your configuration in a YAML file
2. Run the CLI with your configuration:
   ```bash
   python experiments/cli.py --config_yaml configs/classification_config.yaml
   ```

### Resuming Training

To resume training from a checkpoint:

```bash
python experiments/cli.py --config_yaml configs/classification_config.yaml --resume path/to/experiment
```

### Evaluation Only

To evaluate a trained model without training:

```bash
python experiments/cli.py --config_yaml configs/classification_config.yaml --test path/to/experiment
```

Sources: [experiments/cli.py:42-195]()

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/cli.py](experiments/cli.py)
- [openprompt/trainer.py](openprompt/trainer.py)

</details>



## Purpose and Scope

The Runner System in OpenPrompt provides a comprehensive framework for training and evaluating prompt-based models. It orchestrates the complete lifecycle of model training, including initialization, optimization configuration, training loops, evaluation, and checkpoint management. This document covers the core Runner architecture, specialized runners for different tasks, and the training/evaluation workflows they implement.

For information on specific task implementations like classification and generation, see [Classification Runners](#7.2) and [Generation Runners](#7.3).

## Core Architecture

The Runner System follows a hierarchical design with a base class that implements common functionality and specialized subclasses for different tasks.

```mermaid
classDiagram
    class "BaseRunner" {
        +model
        +train_dataloader
        +valid_dataloader
        +test_dataloader
        +config
        +optimizers[]
        +schedulers[]
        +wrap_model()
        +configure_optimizers()
        +fit(ckpt)
        +test(ckpt)
        +run(ckpt)
        +training_epoch(epoch)
        +inference_epoch(split)
        +save_checkpoint(ckpt)
        +load_checkpoint(ckpt)
    }
    
    class "ClassificationRunner" {
        +loss_function
        +id2label
        +training_step()
        +inference_step()
        +inference_epoch_end()
        +prompt_initialize()
    }
    
    class "GenerationRunner" {
        +training_step()
        +inference_step()
        +inference_epoch_end()
    }
    
    class "LMBFFClassificationRunner" {
        +auto_template_generation()
        +auto_verbalizer_generation()
    }
    
    class "ProtoVerbClassificationRunner" {
        +initialize_prototypes()
    }
    
    BaseRunner <|-- ClassificationRunner
    BaseRunner <|-- GenerationRunner
    BaseRunner <|-- LMBFFClassificationRunner
    BaseRunner <|-- ProtoVerbClassificationRunner
```

Sources: [openprompt/trainer.py:30-356](), [openprompt/trainer.py:359-466](), [openprompt/trainer.py:468-520](), [experiments/cli.py:152-183]()

## Runner Components and Relationships

The Runner System interacts with multiple components in the OpenPrompt framework to facilitate training and evaluation.

```mermaid
flowchart TD
    subgraph "Runner System"
        BaseRunner["BaseRunner"] --> ClassRunner["ClassificationRunner"]
        BaseRunner --> GenRunner["GenerationRunner"]
        BaseRunner --> LMBFFRunner["LMBFFClassificationRunner"]
        BaseRunner --> ProtoRunner["ProtoVerbClassificationRunner"]
    end
    
    subgraph "Model Components"
        PromptModel["PromptModel"] --> PromptForClass["PromptForClassification"]
        PromptModel --> PromptForGen["PromptForGeneration"]
        Template["Template"]
        Verbalizer["Verbalizer"]
    end
    
    subgraph "Data Processing"
        PromptDataLoader["PromptDataLoader"]
    end
    
    subgraph "Optimization"
        Optimizer["Optimizers"]
        Scheduler["LR Schedulers"]
    end
    
    subgraph "Evaluation"
        Metrics["Evaluation Metrics"]
    end
    
    ClassRunner --> PromptForClass
    GenRunner --> PromptForGen
    BaseRunner --> PromptDataLoader
    BaseRunner --> Optimizer
    BaseRunner --> Scheduler
    BaseRunner --> Metrics
    PromptForClass --> Template
    PromptForClass --> Verbalizer
    PromptForGen --> Template
```

Sources: [openprompt/trainer.py:47-57](), [experiments/cli.py:138-142](), [openprompt/trainer.py:105-197]()

## BaseRunner

The `BaseRunner` class serves as the foundation of the Runner System, providing core functionality for training and evaluation.

### Key Components

| Component | Description |
|-----------|-------------|
| `model` | The prompt model to be trained (PromptForClassification or PromptForGeneration) |
| `train_dataloader` | DataLoader for training data |
| `valid_dataloader` | DataLoader for validation data |
| `test_dataloader` | DataLoader for test data |
| `config` | Configuration object containing hyperparameters and settings |
| `optimizers` | List of optimizers for different components (PLM, template, verbalizer) |
| `schedulers` | List of learning rate schedulers |
| `best_score` | Best validation score achieved during training |
| `global_step` | Current training step count |

Sources: [openprompt/trainer.py:47-57](), [openprompt/trainer.py:59-66]()

### Optimization Configuration

The `BaseRunner` configures separate optimizers for different components:

1. **Pre-trained Language Model (PLM)**: Typically uses AdamW with optional weight decay
2. **Template**: Separate optimizer for template parameters (e.g., soft prompts)
3. **Verbalizer**: Separate optimizer for verbalizer parameters (if present)

This design allows for different learning rates and optimization strategies for each component.

Sources: [openprompt/trainer.py:105-197]()

### Training and Evaluation Flow

```mermaid
flowchart TB
    Start["Start Training"]
    Config["Configure Optimizers"]
    Load["Load Checkpoint (optional)"]
    Train["Training Epoch"]
    Valid["Validation"]
    BestCheck["Check Best Score"]
    Save["Save Checkpoint"]
    Test["Test Evaluation"]
    End["End"]

    Start --> Config
    Config --> Load
    Load --> Train
    Train --> Valid
    Valid --> BestCheck
    BestCheck --> Save
    BestCheck -- "Continue Training" --> Train
    BestCheck -- "Training Complete" --> Test
    Test --> End
```

Sources: [openprompt/trainer.py:323-356](), [openprompt/trainer.py:279-317](), [openprompt/trainer.py:263-277]()

## Specialized Runners

The Runner System provides specialized implementations for different tasks and techniques.

### ClassificationRunner

The `ClassificationRunner` extends `BaseRunner` for classification tasks with:

- Custom loss functions (CrossEntropy, NLLLoss)
- Classification-specific metrics (accuracy, F1, precision, recall)
- Label handling with optional ID-to-label mapping
- Support for prompt initialization

Sources: [openprompt/trainer.py:359-466]()

### GenerationRunner

The `GenerationRunner` extends `BaseRunner` for text generation tasks with:

- Generation-specific inference handling
- Text generation metrics (BLEU, ROUGE)
- Support for generation parameters (beam size, max length, etc.)

Sources: [openprompt/trainer.py:468-520]()

### Other Specialized Runners

- **LMBFFClassificationRunner**: Implements automatic template and verbalizer generation
- **ProtoVerbClassificationRunner**: Implements prototypical verbalizer techniques

Sources: [experiments/cli.py:152-165]()

## Checkpoint Management

The Runner System implements comprehensive checkpoint management:

- **Save Checkpoint**: Saves model state, optimizer states, scheduler states, and training progress
- **Load Checkpoint**: Restores training from a saved checkpoint
- **Best Model Tracking**: Maintains the best model based on validation metrics

The system automatically saves checkpoints and can resume training from the last saved state.

Sources: [openprompt/trainer.py:199-253]()

## Training Process Details

### Step-by-Step Training Flow

1. **Initialization**:
   - Model wrapping for distributed training
   - Optimizer and scheduler configuration
   - Optional checkpoint loading

2. **Training Epoch**:
   - Batch iteration through training data
   - Forward pass through model
   - Loss calculation and backward pass
   - Gradient accumulation (optional)
   - Optimizer step and scheduler step
   - Logging and metrics tracking

3. **Validation**:
   - Evaluation on validation data
   - Metric calculation
   - Best model tracking

4. **Checkpointing**:
   - Regular checkpoint saving
   - Best model preservation

Sources: [openprompt/trainer.py:279-317](), [openprompt/trainer.py:323-356]()

### Optimizer Configuration Process

```mermaid
flowchart LR
    Start["Configure Optimizers"]
    PLMCheck["Check PLM Freeze Setting"]
    PLMOpt["Create PLM Optimizer"]
    PLMSched["Create PLM Scheduler"]
    
    TempCheck["Check Template Config"]
    TempOpt["Create Template Optimizer"]
    TempSched["Create Template Scheduler"]
    
    VerbCheck["Check Verbalizer Config"]
    VerbOpt["Create Verbalizer Optimizer"]
    VerbSched["Create Verbalizer Scheduler"]
    
    Finish["Store Optimizers and Schedulers"]
    
    Start --> PLMCheck
    PLMCheck -- "Not Frozen" --> PLMOpt --> PLMSched
    PLMCheck -- "Frozen" --> TempCheck
    PLMSched --> TempCheck
    
    TempCheck -- "Has Optimize Config" --> TempOpt --> TempSched
    TempCheck -- "No Config" --> VerbCheck
    TempSched --> VerbCheck
    
    VerbCheck -- "Has Optimize Config" --> VerbOpt --> VerbSched
    VerbCheck -- "No Config" --> Finish
    VerbSched --> Finish
```

Sources: [openprompt/trainer.py:105-197]()

## Inference and Evaluation

The Runner System provides a standardized approach to model evaluation:

1. **Inference Step**:
   - Task-specific inference implementation
   - For classification: logits computation and label prediction
   - For generation: text generation with configured parameters

2. **Inference Epoch**:
   - Batch iteration through evaluation data
   - Accumulation of predictions and ground truth
   - Result saving

3. **Metric Calculation**:
   - Task-specific metric computation
   - Logging of metrics

Sources: [openprompt/trainer.py:263-277](), [openprompt/trainer.py:403-425](), [openprompt/trainer.py:495-516]()

## Integration with CLI and Configuration System

The Runner System is integrated with OpenPrompt's CLI and configuration system through:

1. **Runner Selection**: The appropriate runner is instantiated based on task type and configuration
2. **Configuration Passing**: Hyperparameters and settings are provided via a configuration object
3. **Command Execution**: The runner is invoked with appropriate commands (fit, test, run)

```mermaid
flowchart TD
    CLI["Command Line Interface"]
    Config["Configuration System"]
    Trainer["Trainer Function"]
    
    TaskCheck["Task Type Check"]
    
    CLRunner["ClassificationRunner"]
    GenRunner["GenerationRunner"]
    LMBFFRunner["LMBFFClassificationRunner"]
    ProtoRunner["ProtoVerbClassificationRunner"]
    
    Execute["Execute (run/test)"]
    
    CLI --> Config
    Config --> Trainer
    Trainer --> TaskCheck
    
    TaskCheck -- "Classification" --> AutoCheck["Auto Template/Verbalizer?"]
    TaskCheck -- "Generation" --> GenRunner
    
    AutoCheck -- "Yes" --> LMBFFRunner
    AutoCheck -- "No" --> ProtoCheck["ProtoVerbalizer?"]
    
    ProtoCheck -- "Yes" --> ProtoRunner
    ProtoCheck -- "No" --> CLRunner
    
    CLRunner --> Execute
    GenRunner --> Execute
    LMBFFRunner --> Execute
    ProtoRunner --> Execute
```

Sources: [experiments/cli.py:120-193](), [experiments/cli.py:152-183]()

## Usage Examples

To use the Runner System in OpenPrompt:

1. **Via CLI**: Configure YAML files and use the command-line interface:
   ```bash
   python experiments/cli.py --config config.yaml
   ```

2. **Programmatically**: Create and use runners directly in code:
   ```python
   runner = ClassificationRunner(
       model=prompt_model,
       train_dataloader=train_dataloader,
       valid_dataloader=valid_dataloader,
       test_dataloader=test_dataloader,
       config=config
   )
   result = runner.run()  # Train and test
   # or
   result = runner.test(ckpt='best')  # Only test using best checkpoint
   ```

Sources: [experiments/cli.py:186-192]()

## Runner System in Learning Settings

The Runner System supports different learning settings through the CLI:

1. **Full-shot Learning**: Train on the complete dataset
2. **Few-shot Learning**: Train on a small subset with FewShotSampler
3. **Zero-shot Learning**: Evaluate directly without training

Each setting uses the same Runner classes but with different initialization and execution paths.

Sources: [experiments/cli.py:60-118]()

---

# Page: Classification Runners

# Classification Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/cli.py](experiments/cli.py)
- [openprompt/trainer.py](openprompt/trainer.py)

</details>



## Purpose and Scope

Classification Runners in OpenPrompt provide a framework for training and evaluating prompt-based classification models. These runners handle the entire lifecycle of classification tasks including training, validation, testing, metric calculation, and checkpoint management. This page documents the `ClassificationRunner` class, its functionality, and how it integrates with the rest of the OpenPrompt ecosystem.

For information about generation tasks, see [Generation Runners](#7.3). For a general overview of the runner system, see [Runner System](#7.1).

## Overview

Classification Runners extend the base runner functionality with specific capabilities for handling classification tasks. They work with `PromptForClassification` model instances and implement classification-specific loss functions, metrics, and initialization procedures.

```mermaid
flowchart TD
    subgraph "Classification Training System"
        CR["ClassificationRunner"] --> |extends| BR["BaseRunner"]
        CR --> |uses| PFC["PromptForClassification"]
        PFC --> |contains| PLM["Pre-trained Language Model"]
        PFC --> |contains| Template["Template"]
        PFC --> |contains| Verbalizer["Verbalizer"]
        
        CR --> |uses| PDL["PromptDataLoader"]
        CR --> |calculates| Metrics["Classification Metrics"]
        
        CR --> |creates| LMBFF["LMBFFClassificationRunner"]
        CR --> |creates| PVC["ProtoVerbClassificationRunner"]
    end
```

Sources: [openprompt/trainer.py:359-466]()

## Core Implementation

The `ClassificationRunner` class is defined in [openprompt/trainer.py:359-466](). It extends the `BaseRunner` class with specialized functionality for classification tasks.

### Initialization

```mermaid
classDiagram
    BaseRunner <|-- ClassificationRunner
    
    class ClassificationRunner {
        +model: PromptForClassification
        +loss_function: Callable
        +id2label: Dict
        +label_path_sep: str
        +__init__(model, config, train_dataloader, valid_dataloader, test_dataloader, loss_function, id2label)
        +configure_loss_function()
        +inference_step(batch, batch_idx)
        +inference_epoch_end(split, outputs)
        +training_step(batch, batch_idx)
        +prompt_initialize()
    }
    
    class BaseRunner {
        +model: nn.Module
        +config: CfgNode
        +train_dataloader: PromptDataLoader
        +valid_dataloader: PromptDataLoader
        +test_dataloader: PromptDataLoader
        +fit(ckpt)
        +test(ckpt)
        +run(ckpt)
        +training_epoch(epoch)
        +inference_epoch(split)
    }
```

Sources: [openprompt/trainer.py:359-392]()

The `ClassificationRunner` is initialized with:

- `model`: A `PromptForClassification` instance that combines a PLM, template, and verbalizer
- `config`: Configuration parameters for training and evaluation
- Data loaders for train, validation, and test sets
- Optional loss function
- `id2label`: A dictionary mapping from class IDs to label names

### Loss Function Configuration

The `ClassificationRunner` supports two types of loss functions by default:

1. Cross-entropy loss
2. Negative log-likelihood loss

```python
def configure_loss_function(self,):
    """config the loss function if it's not passed."""
    if self.config.classification.loss_function == "cross_entropy":
        return torch.nn.CrossEntropyLoss()
    elif self.config.classification.loss_function == "nll_loss":
        return torch.nn.NLLLoss()
    else:
        raise NotImplementedError
```

Sources: [openprompt/trainer.py:394-401]()

### Training and Inference

The runner implements two key methods for the training loop:

1. `training_step`: Calculates loss for each batch during training
2. `inference_step`: Makes predictions for evaluation

```python
def training_step(self, batch, batch_idx):
    logits = self.model(batch)
    loss = self.loss_function(logits, batch['label'])
    return loss

def inference_step(self, batch, batch_idx):
    label = batch.pop('label')
    logits = self.model(batch)
    pred = torch.argmax(logits, dim=-1)
    return pred.cpu().tolist(), label.cpu().tolist()
```

Sources: [openprompt/trainer.py:403-430]()

### Metric Calculation

The `inference_epoch_end` method processes all predictions from an evaluation epoch and calculates metrics:

```python
def inference_epoch_end(self, split, outputs):
    preds = []
    labels = []
    for pred, label in outputs:
        preds.extend(pred)
        labels.extend(label)

    # Save results to files
    self.save_results(split, {
        'preds': preds,
        'labels': labels,
    })

    # Calculate metrics according to configuration
    metrics = OrderedDict()
    for metric_name in self.config.classification.metric:
        metric = classification_metrics(preds, labels, metric_name, id2label=self.id2label, label_path_sep=self.label_path_sep)
        metrics[metric_name] = metric
    return metrics
```

Sources: [openprompt/trainer.py:409-425]()

### Prompt Initialization

The `prompt_initialize` method handles initialization of template and verbalizer components:

```python
def prompt_initialize(self):
    # Check if initialization is needed
    if not hasattr(self.inner_model.verbalizer, "optimize_to_initialize") and \
        not hasattr(self.inner_model.template, "optimize_to_initialize"):
        return None
    
    # Determine which split to use for initialization
    if hasattr(verbalizer_config, "init_using_split"):
        using_split = verbalizer_config.init_using_split
    elif hasattr(template_config, "init_using_split"):
        using_split = template_config.init_using_split
    else:
        using_split = "valid"
    
    # Initialize using the selected dataloader
    with torch.no_grad():
        for batch in dataloader:
            batch = batch.to("cuda:{}".format(self.config.environment.local_rank)).to_dict()
            logits = self.model(batch)
        if hasattr(self.inner_model.verbalizer, "optimize_to_initialize"):
            self.inner_model.verbalizer.optimize_to_initialize()
        if hasattr(self.inner_model.template, "optimize_to_initialize"):
            self.inner_model.template.optimize_to_initialize()
```

Sources: [openprompt/trainer.py:436-466]()

## Data Flow in Classification Runners

```mermaid
flowchart LR
    subgraph "Classification Data Flow"
        Dataset["Dataset"] --> PDL["PromptDataLoader"]
        PDL --> |batches| CR["ClassificationRunner"]
        CR --> |forward pass| PFC["PromptForClassification"]
        PFC --> |logits| CR
        CR --> |loss| OptimizationStep["Optimization Step"]
        CR --> |predictions| Metrics["Classification Metrics"]
        
        subgraph "Training Loop"
            CR --> |epoch| TrainingEpoch["training_epoch()"]
            TrainingEpoch --> |batch| TrainingStep["training_step()"]
            TrainingStep --> OptimizationStep
        end
        
        subgraph "Evaluation Loop"
            CR --> |validation/test| InferenceEpoch["inference_epoch()"]
            InferenceEpoch --> |batch| InferenceStep["inference_step()"]
            InferenceStep --> Predictions["Predictions"]
            Predictions --> InferenceEpochEnd["inference_epoch_end()"]
            InferenceEpochEnd --> Metrics
        end
    end
```

Sources: [openprompt/trainer.py:263-278](), [openprompt/trainer.py:279-317]()

## Classification Runner Variants

OpenPrompt offers specialized classification runners for specific techniques:

| Runner Type | Purpose | Description |
|-------------|---------|-------------|
| `ClassificationRunner` | Basic classification | Standard runner for prompt-based classification |
| `LMBFFClassificationRunner` | Automatic prompt generation | Uses automatic template and verbalizer generation |
| `ProtoVerbClassificationRunner` | Prototypical verbalizers | Specialized for training with prototypical verbalizers |

Sources: [experiments/cli.py:151-175](), [openprompt/trainer.py:359-466]()

## Usage

Classification runners are typically instantiated through the experiment CLI system:

```python
# Create a classification runner based on configuration
if config.classification.auto_t or config.classification.auto_v:
    runner = LMBFFClassificationRunner(train_dataset=train_dataset,
                                       valid_dataset=valid_dataset,
                                       test_dataset=test_dataset,
                                       template=template,
                                       verbalizer=verbalizer,
                                       config=config)
elif config.verbalizer == "proto_verbalizer":
    runner = ProtoVerbClassificationRunner(model=prompt_model,
                                          train_dataloader=train_dataloader,
                                          valid_dataloader=valid_dataloader,
                                          test_dataloader=test_dataloader,
                                          id2label=Processor.id2label,
                                          config=config)
else:
    runner = ClassificationRunner(model=prompt_model,
                                 train_dataloader=train_dataloader,
                                 valid_dataloader=valid_dataloader,
                                 test_dataloader=test_dataloader,
                                 id2label=Processor.id2label,
                                 config=config)
```

Sources: [experiments/cli.py:151-175]()

### Execution Flow

Once a runner is created, it can be executed in several ways:

```mermaid
flowchart TD
    subgraph "Runner Execution Options"
        Run["run()"] --> |"Complete pipeline"| RunFlow["1. train<br>2. validate<br>3. test best model"]
        
        Fit["fit()"] --> |"Training only"| FitFlow["1. train<br>2. validate<br>3. save checkpoint"]
        
        Test["test()"] --> |"Testing only"| TestFlow["1. load checkpoint<br>2. test model"]
        
        ZeroShot["zero-shot"] --> |"No training"| ZeroFlow["1. test model directly"]
        
        FewShot["few-shot"] --> |"Limited training"| FewFlow["1. sample examples<br>2. train<br>3. test"]
    end
```

Sources: [experiments/cli.py:184-192](), [openprompt/trainer.py:346-356]()

### Key Execution Methods

- `run()`: Complete pipeline that trains and evaluates the model
- `fit()`: Trains the model and validates on the validation set
- `test()`: Evaluates a trained model on the test set

Each method supports loading from checkpoints to resume training or perform testing.

Sources: [openprompt/trainer.py:323-356]()

## Checkpoint Management

Classification runners inherit checkpoint management from the base runner:

```python
# Save checkpoint
def save_checkpoint(self, ckpt:str, save_state=True, extra: dict={}, copy: str=None):
    state_dict = {
        "state_dict": self.inner_model.state_dict(),
    }
    state_dict.update(extra)
    
    if save_state:
        state_dict["optimizer"] = [opt.state_dict() for opt in self.optimizers]
        state_dict["scheduler"] = [sch.state_dict() for sch in self.schedulers]
        state_dict.update({
            "cur_epoch": self.cur_epoch,
            "best_score": self.best_score,
            "global_step": self.global_step,
        })
    torch.save(state_dict, self.checkpoint_path(ckpt))
```

This allows saving and loading model states, optimizers, schedulers, and training progress.

Sources: [openprompt/trainer.py:199-253](), [openprompt/trainer.py:202-227]()

## Using Classification Runners for Custom Tasks

To use a classification runner for a custom task:

1. Create a dataset processor that inherits from `DataProcessor`
2. Define your task-specific template and verbalizer
3. Configure the model using YAML configurations
4. Instantiate a `ClassificationRunner` with your model and dataloaders
5. Call `run()`, `fit()`, or `test()` as needed

Sources: [experiments/cli.py:42-119](), [experiments/cli.py:120-193]()

## Summary

Classification Runners provide a comprehensive framework for training and evaluating prompt-based classification models in OpenPrompt. They handle the complexities of the training loop, metric calculation, checkpointing, and prompt initialization while being extensible for specialized techniques.

---

# Page: Generation Runners

# Generation Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/cli.py](experiments/cli.py)
- [openprompt/trainer.py](openprompt/trainer.py)
- [tutorial/1.1_mixed_template.py](tutorial/1.1_mixed_template.py)
- [tutorial/2.1_conditional_generation.py](tutorial/2.1_conditional_generation.py)

</details>



## Purpose and Scope

Generation Runners are specialized execution components within the OpenPrompt framework designed for training and evaluating text generation models. They handle the complete lifecycle of prompt-based generation tasks, including training loops, inference, evaluation metrics, and checkpoint management.

For information about classification tasks, see [Classification Runners](#7.2). For the general runner architecture, see [Runner System](#7.1).

Sources: [openprompt/trainer.py:468-520]()

## Architecture Overview

Generation Runners extend the core BaseRunner class, customizing it for sequence generation tasks with prompt-based models. The diagram below illustrates the inheritance structure and key components:

```mermaid
classDiagram
    class BaseRunner {
        +model
        +config
        +train_dataloader
        +valid_dataloader
        +test_dataloader
        +fit()
        +test()
        +run()
        +training_epoch()
        +inference_epoch()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class GenerationRunner {
        +model: PromptForGeneration
        +inference_step()
        +inference_epoch_end()
        +training_step()
    }
    
    BaseRunner <|-- GenerationRunner
    
    class PromptForGeneration {
        +generate()
    }
    
    GenerationRunner --> PromptForGeneration : uses
```

Sources: [openprompt/trainer.py:30-467](), [openprompt/trainer.py:468-520]()

## Generation Runner Components

The GenerationRunner specializes in handling text generation tasks through these key methods:

### 1. Initialization and Setup

When initializing a GenerationRunner, you provide a `PromptForGeneration` model and dataloader objects:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant GR as "GenerationRunner"
    participant PFG as "PromptForGeneration"
    participant Template
    participant PLM as "Pre-trained LM"
    
    User->>CLI: Run generation task
    CLI->>PFG: Create generation model
    PFG->>Template: Incorporate template
    PFG->>PLM: Integrate language model
    CLI->>GR: Initialize with model & dataloaders
    GR->>GR: Configure optimizers
    GR->>GR: Setup training environment
```

Sources: [openprompt/trainer.py:468-493](), [experiments/cli.py:177-183]()

### 2. Inference Process

The generation inference process differs from classification by producing complete text sequences rather than class labels:

```mermaid
flowchart TD
    subgraph "GenerationRunner"
        IS["inference_step()"] --> PFG["model.generate()"]
        PFG --> RT["Return predictions & targets"]
        RT --> IEE["inference_epoch_end()"]
        IEE --> SR["save_results()"]
        IEE --> EM["Calculate metrics"]
    end
    
    subgraph "Input/Output"
        ID["Input data"] --> IS
        EM --> Metrics["Return metrics"]
    end
```

Sources: [openprompt/trainer.py:495-516]()

## Key Methods

### inference_step

The `inference_step` method handles the generation of text from input data during validation or testing:

```python
def inference_step(self, batch, batch_idx):
    target = batch['tgt_text'] 
    _, pred = self.model.generate(batch, **self.config.generation)
    return pred, target
```

This method:
1. Takes a batch of input data
2. Extracts the target text from the batch
3. Uses the model's `generate` method to produce predictions
4. Returns both predictions and targets for evaluation

Sources: [openprompt/trainer.py:495-498]()

### inference_epoch_end

The `inference_epoch_end` method processes all outputs from an inference epoch, calculates metrics, and saves results:

```python
def inference_epoch_end(self, split, outputs):
    preds = []
    targets = []
    for pred, target in outputs:
        preds.extend(pred)
        targets.extend(target)

    self.save_results(split, {
        'preds': preds,
        'targets': targets
    })

    metrics = OrderedDict()
    for metric_name in self.config.generation.metric:
        metric = generation_metric(preds, targets, metric_name)
        metrics[metric_name] = metric
    return metrics
```

This method:
1. Collects all predictions and targets from the entire evaluation or test dataset
2. Saves the results to disk
3. Calculates various generation metrics (e.g., BLEU, ROUGE)
4. Returns the metrics as an ordered dictionary

Sources: [openprompt/trainer.py:500-516]()

### training_step

The `training_step` method handles the forward pass during training:

```python
def training_step(self, batch, batch_idx):
    loss = self.model(batch)
    return loss
```

This method:
1. Takes a batch of training data
2. Passes it to the model to compute the loss
3. Returns the loss for backpropagation

Sources: [openprompt/trainer.py:518-520]()

## Usage Example

The GenerationRunner is typically initialized and used through the CLI interface. Here's how it works in the context of the entire system:

```mermaid
flowchart TD
    subgraph "CLI Interface"
        Config["Configuration Setup"]
        PLMLoader["Load PLM & Tokenizer"]
        TemplateLoad["Load Template"]
        ModelSetup["Create PromptForGeneration"]
        DataLoaderSetup["Build Data Loaders"]
        RunnerInit["Initialize GenerationRunner"]
    end
    
    subgraph "Generation Flow"
        Training["runner.run()"]
        Testing["runner.test()"]
    end
    
    Config --> PLMLoader
    PLMLoader --> TemplateLoad
    TemplateLoad --> ModelSetup
    ModelSetup --> DataLoaderSetup
    DataLoaderSetup --> RunnerInit
    RunnerInit --> Training
    RunnerInit --> Testing
```

Sources: [experiments/cli.py:140-183](), [experiments/cli.py:177-193]()

## Generation Configuration

The GenerationRunner uses generation-specific configuration parameters that control the text generation process:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| max_length | Maximum length of generated text | 512 |
| min_length | Minimum length of generated text | 5 |
| temperature | Controls randomness (higher = more random) | 1.0 |
| do_sample | Whether to use sampling for generation | False |
| top_k | Sample from top k most likely tokens | 0 (disabled) |
| top_p | Nucleus sampling threshold | 0.9 |
| num_beams | Number of beams for beam search | 5 |
| repetition_penalty | Penalty for repeating tokens | 1.0 |

These parameters are typically specified in the configuration and passed to the model's `generate` method.

Sources: [tutorial/2.1_conditional_generation.py:118-129]()

## Integration with Metrics

Generation tasks use specialized metrics different from classification tasks:

```mermaid
flowchart LR
    subgraph "Generation Pipeline"
        GR["GenerationRunner"]
        GM["generation_metric()"]
        Metrics["BLEU, ROUGE, etc."]
    end
    
    GR -->|"preds, targets"| GM
    GM -->|"calculate"| Metrics
    Metrics -->|"return to"| GR
```

The GenerationRunner calculates generation-specific metrics such as BLEU and ROUGE to evaluate the quality of generated text against reference targets.

Sources: [openprompt/trainer.py:511-515](), [tutorial/2.1_conditional_generation.py:97-113]()

## Generation vs. Classification

The main differences between GenerationRunner and ClassificationRunner are:

| Aspect | GenerationRunner | ClassificationRunner |
|--------|------------------|----------------------|
| Model | PromptForGeneration | PromptForClassification |
| Output | Generated text sequences | Class labels |
| Metrics | BLEU, ROUGE, etc. | Accuracy, F1, etc. |
| Verbalizer | Not required | Required for mapping tokens to classes |
| Loss computation | Internally handled by model | Explicitly defined |

Sources: [openprompt/trainer.py:359-466](), [openprompt/trainer.py:468-520]()

## Example Workflow

Here's an example of how the GenerationRunner handles the entire generation process:

1. **Initialization**: The runner is created with a model and dataloaders
2. **Training**: The model learns to generate text based on prompts
3. **Inference**: The model generates text from new prompts
4. **Evaluation**: The generated text is compared to reference text using metrics

Throughout this process, the GenerationRunner leverages the BaseRunner functionality for checkpoint management, logging, and other common tasks.

Sources: [openprompt/trainer.py:30-356](), [experiments/cli.py:120-193]()

---

# Page: PLM Integration

# PLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/plms/__init__.py](openprompt/plms/__init__.py)
- [openprompt/plms/seq2seq.py](openprompt/plms/seq2seq.py)
- [openprompt/plms/utils.py](openprompt/plms/utils.py)
- [openprompt/prompts/prefix_tuning_template.py](openprompt/prompts/prefix_tuning_template.py)
- [openprompt/prompts/soft_template.py](openprompt/prompts/soft_template.py)
- [tutorial/0_basic.py](tutorial/0_basic.py)
- [tutorial/1.4_soft_template.py](tutorial/1.4_soft_template.py)

</details>



This page documents the Pre-trained Language Model (PLM) integration in OpenPrompt. It covers how different language models are loaded, configured, and integrated with the template and verbalizer systems. For information about specific template types see [Template Types](#3), and for verbalizer information see [Verbalizer Types](#4).

## Overview

OpenPrompt provides a flexible system to integrate various pre-trained language models (PLMs) from Hugging Face Transformers into the prompt-based learning framework. This integration involves:

1. Loading and configuring PLMs
2. Wrapping tokenizers to standardize their interface
3. Handling model-specific tokenization details
4. Managing special tokens for prompting

```mermaid
flowchart LR
    subgraph "PLM Integration"
        loadPLM["load_plm()"]
        modelClass["ModelClass"]
        wrappedTokenizer["TokenizerWrapper"]
    end
    
    subgraph "Pre-trained Models"
        huggingface["HuggingFace Models"]
        BERT["BERT Models"]
        T5["T5 Models"]
        GPT["GPT Models"]
    end
    
    subgraph "OpenPrompt Core"
        templates["Templates"]
        verbalizers["Verbalizers"]
        promptModel["PromptModel"]
    end
    
    huggingface --> loadPLM
    loadPLM --> modelClass
    modelClass --> wrappedTokenizer
    wrappedTokenizer --> templates
    wrappedTokenizer --> verbalizers
    wrappedTokenizer --> promptModel
```

Sources: [openprompt/plms/__init__.py:94-126](), [openprompt/plms/utils.py:14-53]()

## Supported PLMs

OpenPrompt supports multiple pre-trained language models through a registry system. Each model is registered with its configuration, tokenizer, model class, and appropriate tokenizer wrapper.

Currently supported models include:

| Model Type | Model Class | Tokenizer | Wrapper Type |
|------------|-------------|-----------|--------------|
| BERT | BertForMaskedLM | BertTokenizer | MLMTokenizerWrapper |
| RoBERTa | RobertaForMaskedLM | RobertaTokenizer | MLMTokenizerWrapper |
| ALBERT | AlbertForMaskedLM | AlbertTokenizer | MLMTokenizerWrapper |
| GPT | OpenAIGPTLMHeadModel | OpenAIGPTTokenizer | LMTokenizerWrapper |
| GPT-2 | GPT2LMHeadModel | GPT2Tokenizer | LMTokenizerWrapper |
| T5 | T5ForConditionalGeneration | T5Tokenizer | T5TokenizerWrapper |
| T5-LM | T5ForConditionalGeneration | T5Tokenizer | T5LMTokenizerWrapper |
| OPT | OPTForCausalLM | GPT2Tokenizer | LMTokenizerWrapper |
| ELECTRA | ElectraForMaskedLM | ElectraTokenizer | MLMTokenizerWrapper |
| GPT-J | GPTJForCausalLM | GPT2Tokenizer | LMTokenizerWrapper |

Each model is registered in the `_MODEL_CLASSES` dictionary, which maps model names to their respective configuration, tokenizer, model class, and wrapper.

Sources: [openprompt/plms/__init__.py:26-87]()

## Model Class Registry

OpenPrompt uses a `ModelClass` named tuple to organize the components needed for each PLM:

```mermaid
classDiagram
    class ModelClass {
        config
        tokenizer
        model
        wrapper
    }
    
    ModelClass --> "1" PreTrainedTokenizer: tokenizer
    ModelClass --> "1" PreTrainedModel: model
    ModelClass --> "1" TokenizerWrapper: wrapper
    ModelClass --> "1" PretrainedConfig: config
    
    class _MODEL_CLASSES {
        bert: ModelClass
        roberta: ModelClass
        albert: ModelClass
        gpt: ModelClass
        gpt2: ModelClass
        t5: ModelClass
        t5-lm: ModelClass
        opt: ModelClass
        electra: ModelClass
        gptj: ModelClass
    }
```

Sources: [openprompt/plms/__init__.py:24-87]()

## PLM Loading System

The PLM loading system centralizes the process of loading pre-trained models, tokenizers, configurations, and appropriate tokenizer wrappers. Two main functions handle this process:

### `load_plm(model_name, model_path, specials_to_add=None)`

This function loads a PLM based on the model name and path:

1. Gets the appropriate model class from the registry
2. Loads the model configuration
3. Loads the model with the configuration
4. Loads the tokenizer
5. Adds special tokens if needed
6. Returns the model, tokenizer, config, and wrapper

### `load_plm_from_config(config)`

This function loads a PLM based on a configuration object:

1. Gets the model name and path from the config
2. Performs the same steps as `load_plm()`
3. Particularly useful for loading models from experiment configurations

Sources: [openprompt/plms/__init__.py:94-157]()

## Tokenizer Wrappers

Tokenizer wrappers are a critical component that standardize the interface for tokenization across different model types. The base `TokenizerWrapper` class defines common functionality:

```mermaid
classDiagram
    class TokenizerWrapper {
        +tokenizer: PreTrainedTokenizer
        +max_seq_length: int
        +truncate_method: str
        +template_mask_token: str
        +special_tokens_maps: Dict
        +tokenize_one_example(wrapped_example, teacher_forcing): Dict
        +truncate(encoder_inputs): Dict
        +padding(input_dict, max_len, pad_id_for_inputs): Dict
        +add_special_tokens(encoder_inputs): Dict
    }
    
    TokenizerWrapper <|-- MLMTokenizerWrapper
    TokenizerWrapper <|-- LMTokenizerWrapper
    TokenizerWrapper <|-- T5TokenizerWrapper
    TokenizerWrapper <|-- T5LMTokenizerWrapper
    
    class T5TokenizerWrapper {
        +decoder_max_length: int
        +decode_from_pad: bool
        +predict_eos: bool
        +mask_token(i): str
        +mask_token_ids(i): int
        +truncate_decoder_inputs(inputs): Dict
    }
    
    class T5LMTokenizerWrapper {
        +decoder_max_length: int
        +decode_from_pad: bool
        +predict_eos: bool
        +mask_token(i): str
        +mask_token_ids(i): int
        +truncate_decoder_inputs(inputs): Dict
    }
```

The `TokenizerWrapper` handles common operations like:
- Truncating inputs that exceed maximum sequence length
- Padding sequences to a fixed length
- Adding special tokens
- Processing template placeholders

Each PLM type has a specialized tokenizer wrapper that handles model-specific tokenization details.

Sources: [openprompt/plms/utils.py:14-194](), [openprompt/plms/seq2seq.py:10-261]()

### T5 Tokenizer Wrappers

T5 and T5-LM models have specialized tokenizer wrappers:

#### T5TokenizerWrapper

This wrapper handles tokenization for T5 models used in a standard way:
- Encodes inputs with mask tokens (`<extra_id_N>`)
- Creates decoder inputs with appropriate mask tokens
- Manages loss IDs to indicate which tokens should be predicted

#### T5LMTokenizerWrapper

This wrapper is specifically designed for T5 when used in a language model fashion:
- Adapted from the approach in "The Power of Scale for Parameter-Efficient Prompt Tuning"
- Supports autoregressive generation from the end of text
- Special handling for teacher forcing mode

Sources: [openprompt/plms/seq2seq.py:10-129](), [openprompt/plms/seq2seq.py:136-260]()

## Special Token Handling

Special tokens are crucial for prompting, as they define the boundaries and placeholders in templates. OpenPrompt provides a unified interface for handling special tokens across different PLM types:

### `add_special_tokens(model, tokenizer, specials_to_add)`

This function:
1. Adds special tokens to the tokenizer if not already present
2. Resizes model embeddings to accommodate the new tokens
3. Particularly important for models like GPT that may need pad tokens added

Special token mapping between templating and actual tokens is handled through dictionaries:
- `template_mask_token` → model's mask token
- `template_eos_token` → model's EOS token
- And others for standardized template creation

Sources: [openprompt/plms/__init__.py:159-183](), [openprompt/plms/utils.py:35-51]()

## Integration with Templates

PLMs integrate with OpenPrompt templates through their tokenizer wrappers. This diagram shows the data flow from raw text through the PLM system:

```mermaid
flowchart TB
    input["Input Example"] --> template["Template"]
    template --> wrapped["Wrapped Example"]
    wrapped --> tokenizer["TokenizerWrapper"]
    tokenizer --> features["Input Features"]
    features --> promptModel["PromptModel"]
    promptModel --> outputs["Model Outputs"]
    
    subgraph "PLM Integration"
        tokenizer
        plm["Pre-trained LM"]
    end
    
    plm --> promptModel
```

Different template types interact with PLMs in specific ways:

1. **Manual Templates**: Text-based templates use the tokenizer wrapper directly
2. **Soft Templates**: Append soft prompts to PLM embeddings
3. **Prefix Tuning Templates**: Modify the PLM's attention mechanism

Sources: [openprompt/prompts/soft_template.py:88-117](), [openprompt/prompts/prefix_tuning_template.py:98-126]()

## Usage Example

To demonstrate how to use the PLM integration system, here's a basic workflow:

1. Load a PLM using the `load_plm` function:

```python
from openprompt.plms import load_plm
plm, tokenizer, model_config, WrapperClass = load_plm("t5", "t5-base")
```

2. Create a template using the loaded tokenizer:

```python
from openprompt.prompts import ManualTemplate
template_text = '{"placeholder":"text_a"} Question: {"placeholder":"text_b"}? Is it correct? {"mask"}.'
mytemplate = ManualTemplate(tokenizer=tokenizer, text=template_text)
```

3. Create a tokenizer wrapper for processing examples:

```python
wrapped_tokenizer = WrapperClass(max_seq_length=128, 
                                decoder_max_length=3, 
                                tokenizer=tokenizer,
                                truncate_method="head")
```

4. Process examples using the template and tokenizer wrapper:

```python
wrapped_example = mytemplate.wrap_one_example(example)
tokenized_example = wrapped_tokenizer.tokenize_one_example(wrapped_example, teacher_forcing=False)
```

Sources: [tutorial/0_basic.py:34-64]()

## Extending PLM Support

To add support for a new PLM:

1. Add the model to the `_MODEL_CLASSES` dictionary in `openprompt/plms/__init__.py`
2. Ensure an appropriate tokenizer wrapper exists for the model type
3. If needed, create a new tokenizer wrapper class that inherits from `TokenizerWrapper`

Sources: [openprompt/plms/__init__.py:26-87]()

## Performance Considerations

When using PLMs, consider:

1. Memory usage: Larger models require more GPU memory
2. Sequence length: Longer sequences require more memory and computation
3. Model parallelism: For large models, consider using model parallelism across GPUs
4. Truncation: Configure appropriate truncation strategies for your task

Sources: [tutorial/1.4_soft_template.py:54-93]()

---

# Page: Supported PLMs

# Supported PLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/plms/__init__.py](openprompt/plms/__init__.py)
- [openprompt/prompts/prefix_tuning_template.py](openprompt/prompts/prefix_tuning_template.py)
- [openprompt/prompts/soft_template.py](openprompt/prompts/soft_template.py)
- [tutorial/0_basic.py](tutorial/0_basic.py)
- [tutorial/1.4_soft_template.py](tutorial/1.4_soft_template.py)

</details>



This document describes the pre-trained language models (PLMs) supported by OpenPrompt and how to use them in your prompt-based applications. For information about how TokenizerWrappers work with these PLMs, see [Tokenizer Wrappers](#8.2).

## Overview of Supported Models

OpenPrompt integrates with the Hugging Face Transformers library to provide access to various PLMs. Each supported model is associated with its appropriate configuration, tokenizer, model class, and a specialized wrapper for prompt-based learning.

```mermaid
graph TD
    subgraph "PLM Integration System"
        loadPLM["load_plm()"] --> ModelClass["ModelClass namedtuple"]
        ModelClass --> |"config"| HFConfig["HuggingFace Config"]
        ModelClass --> |"tokenizer"| HFTokenizer["HuggingFace Tokenizer"]
        ModelClass --> |"model"| HFModel["HuggingFace Model"]
        ModelClass --> |"wrapper"| TokenizerWrapper["OpenPrompt TokenizerWrapper"]
    end
    
    subgraph "PLM Usage Flow"
        loadPLM --> |"returns"| returnValues["plm, tokenizer, model_config, WrapperClass"]
        returnValues --> PromptModel["PromptModel"]
        returnValues --> Template["Template"]
        returnValues --> PromptDataLoader["PromptDataLoader"]
    end
```

Sources: [openprompt/plms/__init__.py:24-87](), [openprompt/plms/__init__.py:90-126]()

## Supported PLM Types

OpenPrompt supports the following pre-trained language models:

| Model Type | Architecture | Tokenizer Wrapper | Typical Use Cases |
|------------|-------------|-------------------|-------------------|
| BERT       | MLM         | MLMTokenizerWrapper | Classification, span extraction |
| RoBERTa    | MLM         | MLMTokenizerWrapper | Classification, span extraction |
| ALBERT     | MLM         | MLMTokenizerWrapper | Classification, span extraction |
| GPT        | CLM         | LMTokenizerWrapper | Text generation, completion |
| GPT-2      | CLM         | LMTokenizerWrapper | Text generation, completion |
| GPT-J      | CLM         | LMTokenizerWrapper | Text generation, completion |
| OPT        | CLM         | LMTokenizerWrapper | Text generation, completion |
| T5         | Encoder-Decoder | T5TokenizerWrapper | Classification, generation, translation |
| T5-LM      | Encoder-Decoder | T5LMTokenizerWrapper | Adapted for language modeling tasks |
| ELECTRA    | MLM         | MLMTokenizerWrapper | Classification, span extraction |

Sources: [openprompt/plms/__init__.py:26-87]()

### Model Architecture Categories

The supported models can be categorized into three main groups based on their architecture:

```mermaid
graph TD
    subgraph "Model Architecture Types"
        PLMs["Pre-trained Language Models"] --> MLM["Masked Language Models"]
        PLMs --> CLM["Causal Language Models"]
        PLMs --> EncoderDecoder["Encoder-Decoder Models"]
        
        MLM --> |"Examples"| MLMExamples["BERT, RoBERTa, ALBERT, ELECTRA"]
        CLM --> |"Examples"| CLMExamples["GPT, GPT-2, GPT-J, OPT"]
        EncoderDecoder --> |"Examples"| EDExamples["T5, T5-LM"]
    end
    
    subgraph "Tokenizer Wrapper Mapping"
        MLM --> MLMWrapper["MLMTokenizerWrapper"]
        CLM --> CLMWrapper["LMTokenizerWrapper"]
        EncoderDecoder --> T5Wrapper["T5TokenizerWrapper/T5LMTokenizerWrapper"]
    end
```

Sources: [openprompt/plms/__init__.py:6-8](), [openprompt/plms/__init__.py:26-87]()

## Loading PLMs in OpenPrompt

OpenPrompt provides a convenient function `load_plm()` to load pre-trained models, which handles all the necessary setup:

```python
from openprompt.plms import load_plm

# Load a T5 model
plm, tokenizer, model_config, WrapperClass = load_plm("t5", "t5-base")

# Load a BERT model 
plm, tokenizer, model_config, WrapperClass = load_plm("bert", "bert-base-uncased")
```

The `load_plm()` function returns:
1. The pre-trained model instance
2. The appropriate tokenizer
3. The model configuration
4. The compatible TokenizerWrapper class

Sources: [openprompt/plms/__init__.py:94-126](), [tutorial/0_basic.py:33-35]()

### Special Token Handling

When loading PLMs, OpenPrompt automatically adds special tokens based on model requirements. For example:

- For GPT-type models, a padding token `<pad>` is automatically added if not present
- Other special tokens can be added via the `specials_to_add` parameter

```python
# Add custom special tokens when loading a model
plm, tokenizer, model_config, WrapperClass = load_plm("roberta", "roberta-base", 
                                                      specials_to_add=["<prompt>"])
```

Sources: [openprompt/plms/__init__.py:112-116](), [openprompt/plms/__init__.py:159-183]()

## PLM Integration Architecture

The internal architecture for PLM integration uses a `ModelClass` namedtuple to organize all components related to a specific model type:

```mermaid
classDiagram
    class ModelClass {
        +config
        +tokenizer
        +model
        +wrapper
    }
    
    class _MODEL_CLASSES {
        +bert: ModelClass
        +roberta: ModelClass
        +albert: ModelClass
        +gpt: ModelClass
        +gpt2: ModelClass
        +t5: ModelClass
        +t5-lm: ModelClass
        +opt: ModelClass
        +electra: ModelClass
        +gptj: ModelClass
    }
    
    _MODEL_CLASSES --> "10" ModelClass
    
    class get_model_class {
        +plm_type: str
        +returns ModelClass
    }
    
    get_model_class --> _MODEL_CLASSES: Looks up
    
    class load_plm {
        +model_name: str
        +model_path: str 
        +specials_to_add: List[str]
        +returns: model, tokenizer, config, wrapper
    }
    
    load_plm --> get_model_class: Calls
    load_plm --> "model_class.model.from_pretrained()": Loads model
    load_plm --> "model_class.tokenizer.from_pretrained()": Loads tokenizer
    load_plm --> "add_special_tokens()": Processes tokens
```

Sources: [openprompt/plms/__init__.py:24-87](), [openprompt/plms/__init__.py:90-126]()

## PLM Compatibility with Template Types

Different PLM architectures have specific compatibility requirements with OpenPrompt template types:

| Template Type | Compatibility Notes |
|---------------|---------------------|
| ManualTemplate | Compatible with all PLMs |
| SoftTemplate | Requires access to model embeddings, works with all PLMs |
| PrefixTuningTemplate | Special handling for T5 and GPT-2 models, modifies model forward pass |
| MixedTemplate | Compatible with all PLMs, combines manual and soft templates |
| PtuningTemplate | Originally designed for BERT-like models, can be adapted |

For example, when using `PrefixTuningTemplate` with T5 models, the template works by injecting additional key-value pairs into the model's attention mechanism:

```python
# Example usage with T5 and prefix tuning
from openprompt.plms import load_plm
from openprompt.prompts import PrefixTuningTemplate

plm, tokenizer, model_config, WrapperClass = load_plm("t5", "t5-base")
template = PrefixTuningTemplate(model=plm, tokenizer=tokenizer, text="Example prompt text")
```

Sources: [openprompt/prompts/prefix_tuning_template.py:19-68](), [openprompt/prompts/soft_template.py:20-44]()

## Advanced PLM Configuration

OpenPrompt also supports loading PLMs from configuration files using `load_plm_from_config()`, which is useful for more complex experimental setups:

```python
from openprompt.plms import load_plm_from_config
from yacs.config import CfgNode

# Create a configuration
config = CfgNode()
config.plm = CfgNode()
config.plm.model_name = "bert"
config.plm.model_path = "bert-base-uncased"
config.plm.specials_to_add = ["<prompt>"]

# Load the model from config
plm, tokenizer, model_config, wrapper = load_plm_from_config(config)
```

This approach is particularly useful for maintaining consistent experimental settings across multiple runs.

Sources: [openprompt/plms/__init__.py:131-157]()

## Example Usage in a Complete Pipeline

Here's how a PLM is typically integrated into a complete OpenPrompt pipeline:

```mermaid
flowchart LR
    subgraph "Model Loading"
        L["load_plm()"] --> PLM["PLM"]
        L --> Tokenizer["Tokenizer"]
        L --> WrapperClass["WrapperClass"]
    end
    
    subgraph "Prompt Components"
        PLM --> PM["PromptModel"]
        Tokenizer --> Template["Template"]
        WrapperClass --> DataLoader["PromptDataLoader"]
        Template --> DataLoader
        Template --> PM
        PM --> |"Optional"| Verbalizer["Verbalizer"]
    end
    
    subgraph "Task Execution"
        PM --> |"Classification"| PFC["PromptForClassification"]
        PM --> |"Generation"| PFG["PromptForGeneration"]
        DataLoader --> |"Batched Data"| PFC
        DataLoader --> |"Batched Data"| PFG
    end
```

Sources: [tutorial/0_basic.py:33-35](), [tutorial/0_basic.py:105-109](), [tutorial/0_basic.py:77-83]()

## Extending Support to New PLMs

To add support for a new pre-trained language model to OpenPrompt, you need to:

1. Determine the appropriate tokenizer wrapper type for the new model (MLM, LM, or a new custom wrapper)
2. Add an entry to the `_MODEL_CLASSES` dictionary in `openprompt/plms/__init__.py`
3. Ensure compatibility with the template types you plan to use

For example, to add support for a hypothetical new model called "NewGPT", you would add:

```python
'newgpt': ModelClass(**{
    'config': NewGPTConfig,
    'tokenizer': NewGPTTokenizer,
    'model': NewGPTLMHeadModel,
    'wrapper': LMTokenizerWrapper
}),
```

Sources: [openprompt/plms/__init__.py:26-87]()

## Common Issues and Solutions

When working with different PLMs in OpenPrompt, you may encounter these common issues:

- **Model Loading Errors**: Ensure you have the correct Hugging Face Transformers version installed
- **Memory Issues**: Large models (e.g., GPT-J) may require model parallelism, as shown in the tutorials
- **Special Token Handling**: Some models require specific tokens; check if special tokens need to be added
- **Tokenizer Wrapper Compatibility**: Each model family requires a specific tokenizer wrapper; using an incompatible wrapper will cause errors

Sources: [openprompt/plms/__init__.py:159-183](), [tutorial/1.4_soft_template.py:247-253]()

---

# Page: Tokenizer Wrappers

# Tokenizer Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openprompt/plms/lm.py](openprompt/plms/lm.py)
- [openprompt/plms/mlm.py](openprompt/plms/mlm.py)
- [openprompt/plms/seq2seq.py](openprompt/plms/seq2seq.py)
- [openprompt/plms/utils.py](openprompt/plms/utils.py)

</details>



## Purpose and Overview

TokenizerWrapper classes are a vital component of the OpenPrompt framework that bridge between natural language templates and the specific tokenization requirements of different Pre-trained Language Models (PLMs). These wrappers adapt the general template representation into model-specific token sequences that can be properly processed by different model architectures. For information about the broader PLM integration system, see [PLM Integration](#8).

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLTemplate["Template Text with Placeholders"]
        InputExample["Input Example"]
    end
    
    subgraph "Tokenization Layer"
        TW["TokenizerWrapper"]
        PT["PreTrainedTokenizer"]
        TW -->|"Wraps"| PT
    end
    
    subgraph "Model Space"
        InputFeatures["InputFeatures"]
        ModelInput["Model-Ready Input Tensors"]
    end
    
    InputExample --> NLTemplate
    NLTemplate --> TW
    TW --> InputFeatures
    InputFeatures --> ModelInput
```

Sources: [openprompt/plms/utils.py:14-55](openprompt/plms/utils.py:14-55)

## Core Concepts

The TokenizerWrapper base class provides essential functionality for processing templates with different tokenization strategies. It handles challenges such as:

- Converting template special tokens to model-specific tokens
- Managing sequence length constraints through various truncation methods
- Adding model-specific special tokens (e.g., CLS, SEP)
- Padding sequences to a uniform length
- Tracking which tokens should contribute to the loss function

```mermaid
classDiagram
    class TokenizerWrapper {
        +tokenizer: PreTrainedTokenizer
        +max_seq_length: int
        +truncate_method: str
        +truncate(encoder_inputs)
        +concate_parts(input_dict)
        +padding(input_dict, max_len)
        +add_special_tokens(encoder_inputs)
        +special_tokens_maps()
    }
    
    class MLMTokenizerWrapper {
        +mask_token
        +mask_token_ids
        +tokenize_one_example()
    }
    
    class LMTokenizerWrapper {
        +predict_eos: bool
        +tokenize_one_example()
    }
    
    class T5TokenizerWrapper {
        +decoder_max_length: int
        +decode_from_pad: bool
        +predict_eos_token: bool
        +tokenize_one_example()
        +truncate_decoder_inputs()
    }

    class T5LMTokenizerWrapper {
        +tokenize_one_example()
    }

    class CPM2TokenizerWrapper {
        +tokenize_one_example()
    }
    
    TokenizerWrapper <|-- MLMTokenizerWrapper
    TokenizerWrapper <|-- LMTokenizerWrapper
    TokenizerWrapper <|-- T5TokenizerWrapper
    TokenizerWrapper <|-- T5LMTokenizerWrapper
    TokenizerWrapper <|-- CPM2TokenizerWrapper
```

Sources: [openprompt/plms/utils.py:14-184](openprompt/plms/utils.py:14-184), [openprompt/plms/mlm.py:8-89](openprompt/plms/mlm.py:8-89), [openprompt/plms/lm.py:9-106](openprompt/plms/lm.py:9-106), [openprompt/plms/seq2seq.py:10-388](openprompt/plms/seq2seq.py:10-388)

## Base TokenizerWrapper

The base TokenizerWrapper class in [openprompt/plms/utils.py](openprompt/plms/utils.py) provides foundational functionality used by all specific implementations.

### Key Properties and Methods

| Method/Property | Purpose |
|-----------------|---------|
| `__init__` | Initializes wrapper with tokenizer, max length, and truncation strategy |
| `truncate_rate` | Tracks how many sentences are being truncated |
| `special_tokens_maps` | Maps template tokens to model-specific tokens |
| `truncate` | Handles sequence length constraints |
| `balanced_truncate` | Truncates proportionally across all shortenable parts |
| `truncate_from_tail` | Truncates from the end of shortenable parts |
| `truncate_from_head` | Truncates from the beginning of shortenable parts |
| `concate_parts` | Flattens part-based representations into single sequences |
| `padding` | Pads sequences to uniform length |
| `add_special_tokens` | Adds model-specific special tokens |

Sources: [openprompt/plms/utils.py:14-194](openprompt/plms/utils.py:14-194)

### Tokenization Workflow

```mermaid
flowchart TD
    Input["Template with Parts"] --> Truncate["Truncate if needed"]
    Truncate --> RemoveShort["Remove shortenable_ids"]
    RemoveShort --> Concatenate["Concatenate parts"]
    Concatenate --> AddSpecial["Add special tokens"]
    AddSpecial --> CreateAttention["Create attention mask"]
    CreateAttention --> Padding["Apply padding"]
    Padding --> Output["Final tokenized input"]
```

Sources: [openprompt/plms/utils.py:185-194](openprompt/plms/utils.py:185-194), [openprompt/plms/mlm.py:72-82](openprompt/plms/mlm.py:72-82), [openprompt/plms/lm.py:88-105](openprompt/plms/lm.py:88-105)

## Model-Specific TokenizerWrappers

OpenPrompt includes specialized TokenizerWrapper implementations for different model architectures, each handling the unique requirements of that model type.

### MLMTokenizerWrapper

The MLMTokenizerWrapper is designed for Masked Language Models like BERT, RoBERTa, etc. These models perform prediction at positions marked with a mask token.

**Key features:**
- Handles a single mask token that can appear anywhere in the sequence
- Cannot perform teacher forcing during training (raises RuntimeError)
- Maps the template mask token to the specific model's mask token

```mermaid
graph TD
    subgraph "MLMTokenizerWrapper"
        Input["Template: 'A {text_a} is {mask}'"] --> 
        Tokenized["Tokenized: 'A movie is [MASK]'"] -->
        Output["Model Input with mask_token_id at masked position"]
    end
```

Sources: [openprompt/plms/mlm.py:8-89](openprompt/plms/mlm.py:8-89)

### LMTokenizerWrapper

The LMTokenizerWrapper is for autoregressive/causal language models like GPT. These models can only predict tokens at the end of the sequence.

**Key features:**
- Only supports prediction at the end of the sequence
- Raises an exception for templates where text appears after a mask token
- Can optionally predict the EOS token
- Only supports single mask prediction

```mermaid
graph TD
    subgraph "LMTokenizerWrapper"
        Input["Template: '{text_a} The answer is {mask}'"] --> 
        Check["Check if mask is at the end"]
        Check -->|"Yes"| Tokenized["Tokenized: 'The movie is great. The answer is'"]
        Check -->|"No"| Error["Error: Mask must be at the end"]
        Tokenized --> Output["Model input with loss_ids=1 at final position"]
    end
```

Sources: [openprompt/plms/lm.py:9-106](openprompt/plms/lm.py:9-106)

### T5TokenizerWrapper

The T5TokenizerWrapper is designed for the T5 model which uses a sequence-to-sequence architecture with special sentinel tokens for masking.

**Key features:**
- Maps mask tokens to T5's sentinel tokens (e.g., `<extra_id_0>`)
- Supports multiple masks in a sequence
- Creates both encoder and decoder inputs
- Handles teacher forcing during training

```mermaid
graph TD
    subgraph "T5TokenizerWrapper"
        Input["Template: 'A {text_a} movie! It is {mask} and {mask}.'"] --> 
        EncoderTokenized["Encoder: 'A fun movie! It is <extra_id_0> and <extra_id_1>.'"]
        EncoderTokenized --> EncoderOutput["Encoder Input"]
        
        Template --> DecoderTokenized["Decoder: '<pad> <extra_id_0> <extra_id_1>'"]
        DecoderTokenized --> DecoderOutput["Decoder Input"]
        
        EncoderOutput --> ModelInput["Complete Model Input"]
        DecoderOutput --> ModelInput
    end
```

Sources: [openprompt/plms/seq2seq.py:10-134](openprompt/plms/seq2seq.py:10-134)

### T5LMTokenizerWrapper

The T5LMTokenizerWrapper is for the LM-adapted version of T5 proposed in "The Power of Scale for Parameter-Efficient Prompt Tuning". It handles T5 in an autoregressive language model fashion.

**Key features:**
- Only supports generation from the end of the text
- Creates decoder inputs with sentinel tokens
- Different structure from standard T5 tokenization

Sources: [openprompt/plms/seq2seq.py:136-260](openprompt/plms/seq2seq.py:136-260)

### CPM2TokenizerWrapper

The CPM2TokenizerWrapper is designed for the CPM-2 Chinese language model, which has its own tokenization requirements.

**Key features:**
- Supports both encoder and decoder inputs
- Uses different special tokens than T5
- Handles multiple masks within a single template

Sources: [openprompt/plms/seq2seq.py:265-388](openprompt/plms/seq2seq.py:265-388)

## Tokenization Process

The tokenization process in OpenPrompt follows these general steps, with model-specific adaptations:

```mermaid
flowchart TB
    subgraph "Input Preparation"
        Text["Raw Text"] --> WrappedExample["Wrapped Example with Metadata"]
    end
    
    subgraph "TokenizerWrapper Processing"
        WrappedExample --> TokenizeParts["Tokenize Individual Parts"]
        TokenizeParts --> HandleMasks["Handle Mask Tokens"]
        HandleMasks --> CreateInputs["Create Encoder/Decoder Inputs"]
        CreateInputs --> ApplyTruncation["Apply Truncation Strategy"]
        ApplyTruncation --> AddModelTokens["Add Model-specific Tokens"]
        AddModelTokens --> CreateMasks["Create Attention Masks"]
        CreateMasks --> PadSequences["Pad to Max Length"]
    end
    
    subgraph "Output"
        PadSequences --> ModelInputs["Model-Ready Inputs"]
    end
```

Sources: [openprompt/plms/utils.py:156-166](openprompt/plms/utils.py:156-166), [openprompt/plms/utils.py:185-194](openprompt/plms/utils.py:185-194), [openprompt/plms/mlm.py:25-89](openprompt/plms/mlm.py:25-89)

## Truncation Strategies

TokenizerWrapper provides three truncation strategies to handle inputs that exceed the maximum sequence length:

| Strategy | Description |
|----------|-------------|
| `tail` | Truncates tokens from the end of shortenable parts |
| `head` | Truncates tokens from the beginning of shortenable parts |
| `balanced` | Truncates proportionally from all shortenable parts based on their length |

The truncation process only affects parts marked as "shortenable" in the template, preserving critical elements like mask tokens.

Sources: [openprompt/plms/utils.py:87-145](openprompt/plms/utils.py:87-145)

## Integration with PromptDataLoader

TokenizerWrapper is primarily used by the PromptDataLoader to convert template-wrapped examples into model-ready inputs. The PromptDataLoader handles batching and dataset loading, while the TokenizerWrapper performs the token-level processing.

```mermaid
flowchart LR
    subgraph "Data Flow"
        InputExample["InputExample"] --> Template["Template"]
        Template --> WrappedExample["Wrapped Example"]
        WrappedExample --> TokenizerWrapper["TokenizerWrapper"]
        TokenizerWrapper --> InputFeatures["InputFeatures"]
        InputFeatures --> PromptDataLoader["PromptDataLoader"]
        PromptDataLoader --> PromptModel["PromptModel"]
    end
```

Sources: [openprompt/plms/utils.py:14-184](openprompt/plms/utils.py:14-184)

## Special Token Handling

TokenizerWrapper maps template special tokens to model-specific tokens. This abstracts away differences between tokenizers, allowing templates to use consistent placeholder tokens.

| Template Token | Description | Example Model Token |
|----------------|-------------|---------------------|
| `<mask>` | Masked prediction location | `[MASK]` in BERT, `<extra_id_0>` in T5 |
| `<eos>` | End of sequence | `</s>` or `[SEP]` depending on model |
| `<bos>` | Beginning of sequence | `<s>` or `[CLS]` depending on model |
| `<sep>` | Separator token | `[SEP]` in BERT |
| `<cls>` | Classification token | `[CLS]` in BERT |
| `<pad>` | Padding token | `[PAD]` in BERT |

Sources: [openprompt/plms/utils.py:35-51](openprompt/plms/utils.py:35-51), [openprompt/plms/utils.py:66-74](openprompt/plms/utils.py:66-74)

## Common Usage Patterns

When creating a PromptModel with a specific PLM, the appropriate TokenizerWrapper is typically chosen automatically based on the model type. However, if you need custom tokenization behavior, you can manually specify the TokenizerWrapper:

```python
# For a BERT-like model
tokenizer_wrapper = MLMTokenizerWrapper(
    max_seq_length=128,
    tokenizer=tokenizer,
    truncate_method="balanced"
)

# For a GPT-like model
tokenizer_wrapper = LMTokenizerWrapper(
    max_seq_length=128, 
    tokenizer=tokenizer,
    predict_eos_token=True
)

# For a T5 model
tokenizer_wrapper = T5TokenizerWrapper(
    max_seq_length=128,
    tokenizer=tokenizer,
    decoder_max_length=64,
    decode_from_pad=True
)
```

## Conclusion

TokenizerWrappers serve as a critical adaptor layer in OpenPrompt, making it possible to use a consistent template interface across various model architectures with different tokenization requirements. They handle the complexity of token-level processing specific to each model type, allowing users to focus on prompt design rather than tokenization details.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/notes/configuration.rst](docs/source/notes/configuration.rst)
- [experiments/classification_avs.yaml](experiments/classification_avs.yaml)
- [experiments/classification_manual_prompt.yaml](experiments/classification_manual_prompt.yaml)
- [experiments/classification_ptuning.yaml](experiments/classification_ptuning.yaml)
- [experiments/typing_ptyping.yaml](experiments/typing_ptyping.yaml)
- [openprompt/data_utils/data_processor.py](openprompt/data_utils/data_processor.py)
- [openprompt/default_config.py](openprompt/default_config.py)
- [openprompt/utils/cuda.py](openprompt/utils/cuda.py)

</details>



This document details OpenPrompt's configuration system, which enables users to customize their prompt-learning experiments without modifying source code. The configuration system provides a flexible way to configure all aspects of prompt-learning pipelines, from hardware settings to template and verbalizer specifications.

For information about running experiments with configurations, see [CLI Interface](#9.2).

## Overview

OpenPrompt's configuration system is built on YACS (Yet Another Configuration System) and implements a hierarchical structure of configuration parameters with sensible defaults. This allows users to specify only the parameters they want to change while relying on defaults for the rest.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        DefaultConfig["Default Configuration\n(CfgNode)"] --> |"override with"| UserYAML["User YAML Config"]
        UserYAML --> |"loaded by"| CLI["Command Line Interface"]
        CLI --> ExpRunner["Experiment Runner"]
    end
    
    subgraph "Runtime Application"
        ExpRunner --> |"configures"| Environment["Hardware Settings"]
        ExpRunner --> |"configures"| Dataset["Dataset Selection"]
        ExpRunner --> |"configures"| PLM["Pre-trained Model"]
        ExpRunner --> |"configures"| PromptComponents["Template & Verbalizer"]
        ExpRunner --> |"configures"| Training["Training Settings"]
    end
```

Sources: [openprompt/default_config.py:1-291](), [docs/source/notes/configuration.rst:1-269]()

## Configuration Structure

The configuration system is organized into logical sections that correspond to different aspects of prompt-learning experiments:

```mermaid
graph TD
    RootConfig["Configuration\n(CfgNode)"] --> Env["Environment\nSettings"]
    RootConfig --> Reproduce["Reproduction\nSettings"]
    RootConfig --> PLM["PLM\nParameters"]
    RootConfig --> Pipeline["Pipeline\nSettings"]
    RootConfig --> Task["Task\nSpecifications"]
    RootConfig --> Dataset["Dataset\nConfiguration"]
    RootConfig --> Dataloader["Dataloader\nSettings"]
    RootConfig --> LearnSetting["Learning\nSettings"]
    RootConfig --> PromptSpec["Prompt-specific\nConfigurations"]
    RootConfig --> Calibrate["Calibration\nSettings"]
    
    Pipeline --> Train["Training\nParameters"] 
    Pipeline --> Dev["Development\nParameters"]
    Pipeline --> Test["Testing\nParameters"]
    Pipeline --> Logging["Logging\nSettings"]
    Pipeline --> Checkpoint["Checkpoint\nSettings"]
    
    PromptSpec --> Template["Template\nConfigurations"]
    PromptSpec --> Verbalizer["Verbalizer\nConfigurations"]
    
    LearnSetting --> FullShot["Full-shot\nSettings"]
    LearnSetting --> ZeroShot["Zero-shot\nSettings"]
    LearnSetting --> FewShot["Few-shot\nSettings"]
```

Sources: [openprompt/default_config.py:3-290](), [docs/source/notes/configuration.rst:30-204]()

## Default Configuration

The default configuration is defined in `get_default_config()` within `default_config.py`. This function creates a CfgNode object with default values for all configuration parameters. Users only need to specify the parameters they want to change in their YAML files.

Key sections in the default configuration include:

### Environment Settings

Controls hardware usage, including GPU configuration:

```
environment:
  num_gpus: 1
  cuda_visible_devices: [0]
  local_rank: 0
  model_parallel: False
  device_map: None
```

Sources: [openprompt/default_config.py:7-15](), [openprompt/utils/cuda.py:4-33]()

### Pre-trained Language Model (PLM) Settings

Configures the pre-trained model and its optimization:

```
plm:
  model_name: None
  model_path: None
  specials_to_add: ['<pad>']
  optimize:
    freeze_para: False
    no_decay: ['bias', 'LayerNorm.weight']
    lr: 0.0005
    weight_decay: 0.01
    # More optimization settings...
```

Sources: [openprompt/default_config.py:20-37]()

### Training and Evaluation Settings

Controls training, development, and testing pipelines:

```
train:
  num_epochs: 5
  batch_size: 2
  shuffle_data: True
  teacher_forcing: False
  gradient_accumulation_steps: 1
  max_grad_norm: -1.0
  clean: False

dev:
  batch_size: 2
  shuffle_data: False

test:
  batch_size: 2
  shuffle_data: False
```

Sources: [openprompt/default_config.py:80-100]()

### Task-specific Settings

For classification, generation, or other specific tasks:

```
task: classification

classification:
  parent_config: task
  metric: ['micro-f1']
  loss_function: cross_entropy
  # Other classification settings...

generation:
  parent_config: task
  metric: ['sentence_bleu']
  max_length: 512
  # Other generation settings...
```

Sources: [openprompt/default_config.py:102-156]()

### Learning Settings

Controls learning paradigms such as full-shot, few-shot, or zero-shot learning:

```
learning_setting: None  # selecting from "full", "zero-shot", "few-shot"

zero_shot:
  parent_config: learning_setting

few_shot:
  parent_config: learning_setting
  few_shot_sampling: None

sampling_from_train:
  parent_config: few_shot_sampling
  num_examples_per_label: 10
  also_sample_dev: True
  num_examples_per_label_dev: 10
  seed: [123]
```

Sources: [openprompt/default_config.py:176-191]()

### Prompt-specific Settings

Configurations for templates and verbalizers:

```
template: None
verbalizer: None

manual_template:
  parent_config: template
  text: None
  mask_token: '<mask>'
  placeholder_mapping:
    '<text_a>': 'text_a'
    '<text_b>': 'text_b'
  file_path: None
  choice: 0
  
manual_verbalizer:
  parent_config: verbalizer
  label_words: None
  prefix: " "
  multi_token_handler: first
  file_path: None
  choice: None
  num_classes: None
  optimize: None
```

Sources: [openprompt/default_config.py:204-250]()

## Configuration File Format

OpenPrompt uses YAML files for user-defined configurations. Users only need to specify the parameters they want to change. Here's an example of a typical configuration file:

```yaml
dataset:
  name: agnews
  path: datasets/TextClassification/agnews

plm:
  model_name: bert
  model_path: bert-large-cased
  optimize:
    freeze_para: False
    lr: 0.00003

template: manual_template
verbalizer: manual_verbalizer

manual_template:
  choice: 0
  file_path: scripts/TextClassification/agnews/manual_template.txt

manual_verbalizer:
  choice: 0
  file_path: scripts/TextClassification/agnews/manual_verbalizer.txt
  
environment:
  num_gpus: 1
  cuda_visible_devices: [0]
  local_rank: 0

learning_setting: few_shot
few_shot:
  parent_config: learning_setting
  few_shot_sampling: sampling_from_train
  
sampling_from_train:
  parent_config: few_shot_sampling
  num_examples_per_label: 10
  seed: [123, 456, 789, 321, 654]
```

Sources: [experiments/classification_manual_prompt.yaml:1-62](), [experiments/typing_ptyping.yaml:1-62](), [experiments/classification_ptuning.yaml:1-62]()

## Configuration to Code Mapping

The following diagram shows how configuration parameters map to specific code entities in OpenPrompt:

```mermaid
graph LR
    subgraph "Configuration Space"
        EnvConfig["environment"] --> |"controls"| ModelToDevice["model_to_device()"]
        PLMConfig["plm"] --> |"configures"| PLMClass["PromptModelForX"]
        TemplateConfig["template"] --> |"initializes"| TemplateClass["ManualTemplate\nMixedTemplate\nPrefixTuningTemplate"]
        VerbalizerConfig["verbalizer"] --> |"initializes"| VerbalizerClass["ManualVerbalizer\nAutoVerbalizer\nProtoVerbalizer"]
        DatasetConfig["dataset"] --> |"loads"| DataProcessor["DataProcessor"]
        DataloaderConfig["dataloader"] --> |"initializes"| PromptDataLoader["PromptDataLoader"]
        TrainConfig["train"] --> |"configures"| RunnerObj["Runner"]
    end

    subgraph "Code Entities"
        ModelToDevice
        PLMClass
        TemplateClass
        VerbalizerClass
        DataProcessor
        PromptDataLoader
        RunnerObj
    end
```

Sources: [openprompt/default_config.py:7-290](), [openprompt/utils/cuda.py:4-33]()

## Parent-Child Relationship in Configuration

OpenPrompt's configuration system uses a parent-child hierarchy to organize related settings. This is implemented through the `parent_config` parameter:

```mermaid
graph TD
    subgraph "Task Configuration"
        TaskConfig["task"] --> ClassificationConfig["classification"]
        TaskConfig --> GenerationConfig["generation"]
        TaskConfig --> RelationConfig["relation_classification"]
        
        ClassificationConfig --> |"parent_config: task"| ClassParams["metric\nloss_function\nauto_t\nauto_v"]
        GenerationConfig --> |"parent_config: task"| GenParams["metric\nmax_length\ndo_sample\nnum_beams"]
    end
    
    subgraph "Template Configuration"
        TemplateConfig["template"] --> ManualTemplate["manual_template"]
        TemplateConfig --> MixedTemplate["mixed_template"]
        TemplateConfig --> PrefixTemplate["prefix_tuning_template"]
        
        ManualTemplate --> |"parent_config: template"| ManualParams["text\nfile_path\nchoice"]
        MixedTemplate --> |"parent_config: template"| MixedParams["text\nplaceholder_mapping\noptimize"]
    end
    
    subgraph "Learning Setting"
        LearnSetting["learning_setting"] --> ZeroShot["zero_shot"]
        LearnSetting --> FewShot["few_shot"]
        
        FewShot --> |"parent_config: learning_setting"| FewShotSampling["few_shot_sampling"]
        FewShotSampling --> SamplingFromTrain["sampling_from_train"]
        SamplingFromTrain --> |"parent_config: few_shot_sampling"| SamplingParams["num_examples_per_label\nseed"]
    end
```

Sources: [openprompt/default_config.py:102-205](), [docs/source/notes/configuration.rst:139-204]()

## Configuration Loading and Usage

When an experiment is run, the configuration is loaded and processed as follows:

1. Default configuration is created using `get_default_config()`
2. User's YAML configuration file overrides specific parameters
3. The combined configuration is used to instantiate various components:
   - Environment setup (GPU usage)
   - Data processing components
   - PLM loading
   - Template and verbalizer creation
   - Training and evaluation pipelines

The following table summarizes the main configuration sections and their purposes:

| Section | Purpose | Example Parameters |
|---------|---------|-------------------|
| environment | Hardware settings | num_gpus, cuda_visible_devices, model_parallel |
| reproduce | Reproducibility | seed |
| plm | Pre-trained model | model_name, model_path, optimize.lr |
| train/dev/test | Pipeline settings | batch_size, num_epochs, shuffle_data |
| task | Task-specific settings | classification.metric, generation.max_length |
| dataset | Dataset configuration | name, path, label_path_sep |
| dataloader | Data loading | max_seq_length, truncate_method |
| learning_setting | Learning paradigm | zero_shot, few_shot |
| template/verbalizer | Prompt components | Various template/verbalizer specific settings |

Sources: [openprompt/default_config.py:3-290](), [docs/source/notes/configuration.rst:25-269]()

## Configuration Examples

Here are some example configurations for different prompt-learning scenarios:

### Example 1: Manual Prompt Classification with Few-shot Learning

```yaml
dataset:
  name: agnews
  path: datasets/TextClassification/agnews

plm:
  model_name: bert
  model_path: bert-large-cased

template: manual_template
verbalizer: manual_verbalizer

manual_template:
  file_path: scripts/TextClassification/agnews/manual_template.txt

manual_verbalizer:
  file_path: scripts/TextClassification/agnews/manual_verbalizer.txt

learning_setting: few_shot
few_shot:
  few_shot_sampling: sampling_from_train
  
sampling_from_train:
  num_examples_per_label: 10
  seed: [123, 456, 789]
```

### Example 2: P-tuning with Automatic Verbalizer

```yaml
dataset:
  name: agnews

plm:
  model_name: roberta
  model_path: roberta-large

template: mixed_template
verbalizer: automatic_verbalizer

mixed_template:
  file_path: scripts/TextClassification/agnews/ptuning_template.txt

automatic_verbalizer:
  num_cadidates: 1000
  label_word_num_per_class: 1
  score_fct: llr
  balance: true
  num_classes: 4
```

Sources: [experiments/classification_manual_prompt.yaml:1-62](), [experiments/classification_avs.yaml:1-60](), [experiments/classification_ptuning.yaml:1-62]()

## Best Practices

1. **Start with existing examples**: Use the YAML files in the `experiments/` directory as templates
2. **Only specify what you need**: The default configuration covers most parameters
3. **Organize by experiment type**: Create separate configuration files for different types of experiments
4. **Keep track of seeds**: For reproducibility, explicitly set and log the seeds used
5. **Use file paths for templates/verbalizers**: Storing templates and verbalizers in separate files improves readability

Sources: [experiments/classification_manual_prompt.yaml:1-62](), [docs/source/notes/configuration.rst:11-24]()

---

# Page: YAML Configuration

# YAML Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/source/notes/configuration.rst](docs/source/notes/configuration.rst)
- [experiments/classification_avs.yaml](experiments/classification_avs.yaml)
- [experiments/classification_manual_prompt.yaml](experiments/classification_manual_prompt.yaml)
- [experiments/classification_ptuning.yaml](experiments/classification_ptuning.yaml)
- [experiments/generation_manual_template.yaml](experiments/generation_manual_template.yaml)
- [experiments/relation_classification_ptr.yaml](experiments/relation_classification_ptr.yaml)
- [experiments/typing_ptyping.yaml](experiments/typing_ptyping.yaml)
- [openprompt/data_utils/data_processor.py](openprompt/data_utils/data_processor.py)
- [openprompt/utils/calibrate.py](openprompt/utils/calibrate.py)
- [openprompt/utils/cuda.py](openprompt/utils/cuda.py)
- [openprompt/utils/logging.py](openprompt/utils/logging.py)
- [openprompt/utils/metrics.py](openprompt/utils/metrics.py)
- [referenced_yamls/1107032409468965.yaml](referenced_yamls/1107032409468965.yaml)
- [scripts/TextClassification/agnews/manual_template.txt](scripts/TextClassification/agnews/manual_template.txt)
- [scripts/Typing/FewNERD/knowledeable_verbalizer.json](scripts/Typing/FewNERD/knowledeable_verbalizer.json)
- [tutorial/1.2_soft_verbalizers.py](tutorial/1.2_soft_verbalizers.py)
- [tutorial/1.3_calibration.py](tutorial/1.3_calibration.py)

</details>



This document describes the YAML configuration system used in OpenPrompt for defining and controlling experiments. The configuration system provides a flexible, declarative way to set up all aspects of prompt-based learning experiments without modifying code. For information about using the command-line interface with these configuration files, see [CLI Interface](#9.2).

## Overview of the Configuration System

OpenPrompt uses YAML configuration files to define experiment parameters, model settings, datasets, and prompt learning components. These configurations control everything from basic environment settings to complex prompt engineering specifications.

```mermaid
flowchart TD
    YAML["YAML Configuration File"] --> |loaded by| CLI["CLI Interface"]
    YAML --> |defines| ExpSettings["Experiment Settings"]
    ExpSettings --> Environment["Environment Settings"]
    ExpSettings --> PLMConfig["PLM Configuration"]
    ExpSettings --> DataConfig["Dataset Configuration"]
    ExpSettings --> TaskConfig["Task Configuration"]
    ExpSettings --> PromptsConfig["Template & Verbalizer Configuration"]
    ExpSettings --> TrainingConfig["Training Parameters"]
    ExpSettings --> LearningSetting["Learning Setting (few-shot/zero-shot)"]
    CLI --> |executes| Runner["Runner System"]
    Runner --> |uses| PromptModel["PromptModel"]
    PromptModel --> |configured by| PLMConfig
    PromptModel --> |uses| Template["Template"]
    Template --> |configured by| PromptsConfig
    PromptModel --> |uses| Verbalizer["Verbalizer"]
    Verbalizer --> |configured by| PromptsConfig
```

*Diagram: Configuration System and Component Relationships in OpenPrompt*

Sources: [docs/source/notes/configuration.rst:1-260](), [experiments/classification_manual_prompt.yaml:1-62]()

## Configuration File Structure

A typical OpenPrompt YAML configuration file is organized into hierarchical sections that define different aspects of an experiment. The configuration system supports inheritance through the `parent_config` property, allowing specific configurations to inherit from more general ones.

### Core Configuration Sections

```mermaid
classDiagram
    class ConfigFile {
        dataset
        plm
        environment
        template
        verbalizer
        train
        dev
        test
        task
        learning_setting
        reproduce
        dataloader
    }
    
    class DatasetConfig {
        name
        path
        label_path_sep
    }
    
    class PLMConfig {
        model_name
        model_path
        optimize
        specials_to_add
    }
    
    class EnvironmentConfig {
        num_gpus
        cuda_visible_devices
        local_rank
        model_parallel
        device_map
    }
    
    class TemplateConfig {
        choice
        file_path
        text
        mask_token
        placeholder_mapping
        optimize
    }
    
    class VerbalizerConfig {
        choice
        file_path
        label_words
        multi_token_handler
        prefix
        optimize
    }
    
    class TrainConfig {
        batch_size
        num_epochs
        shuffle_data
        gradient_accumulation_steps
        clean
    }

    ConfigFile --> DatasetConfig
    ConfigFile --> PLMConfig
    ConfigFile --> EnvironmentConfig
    ConfigFile --> TemplateConfig
    ConfigFile --> VerbalizerConfig
    ConfigFile --> TrainConfig
```

*Diagram: Structure of Configuration File Sections*

Sources: [referenced_yamls/1107032409468965.yaml:1-149](), [docs/source/notes/configuration.rst:25-100]()

## Environment Configuration

The `environment` section configures hardware resources and device settings.

```yaml
environment:
  num_gpus: 1
  cuda_visible_devices: [0]
  local_rank: 0
  model_parallel: false
  device_map: null
```

This section controls:
- Number of GPUs to use (`num_gpus`)
- Which GPUs are visible (`cuda_visible_devices`)
- Local rank for distributed training (`local_rank`)
- Model parallelism settings (`model_parallel` and `device_map`)

The environment configuration is processed by the `model_to_device` function in the CUDA utilities module.

Sources: [openprompt/utils/cuda.py:4-33](), [docs/source/notes/configuration.rst:30-47]()

## Dataset Configuration

The `dataset` section defines which dataset to use and its location.

```yaml
dataset:
  name: agnews
  path: datasets/TextClassification/agnews
  label_path_sep: '-'  # Optional, for hierarchical labels
```

This section controls:
- Name of the dataset (`name`)
- Path to the dataset files (`path`)
- Label path separator for hierarchical labels (`label_path_sep`)

The dataset configuration is used by the DataProcessor classes to load and process datasets.

Sources: [openprompt/data_utils/data_processor.py:1-141](), [referenced_yamls/1107032409468965.yaml:19-22]()

## PLM (Pre-trained Language Model) Configuration

The `plm` section configures the pre-trained language model to use.

```yaml
plm:
  model_name: bert
  model_path: bert-base-cased
  optimize:
    freeze_para: false
    lr: 3.0e-05
    weight_decay: 0.01
    scheduler:
      num_warmup_steps: 500
    betas: [0.9, 0.999]
    adam_epsilon: 1.0e-08
  specials_to_add: ['<pad>']
```

This section controls:
- Model type (`model_name`)
- Model path or HuggingFace identifier (`model_path`)
- Optimization parameters (`optimize`)
- Special tokens to add (`specials_to_add`)

Sources: [referenced_yamls/1107032409468965.yaml:82-101](), [experiments/classification_manual_prompt.yaml:5-14]()

## Template and Verbalizer Configuration

Templates and verbalizers are core components of prompt-based learning, and their configuration is specified in dedicated sections.

### Template Configuration

```yaml
template: manual_template  # Specifies which template section to use

manual_template:
  choice: 0  # Which template to use if multiple are provided in file
  file_path: scripts/TextClassification/agnews/manual_template.txt
  mask_token: <mask>
  placeholder_mapping:
    <text_a>: text_a
    <text_b>: text_b
  optimize:  # Optional optimization parameters for the template
    lr: 5.0e-05
    name: AdamW
```

Templates can be:
- Manual templates (`manual_template`)
- Mixed templates (`mixed_template`)
- P-tuning templates (`ptuning_template`)
- Prefix tuning templates (`prefix_tuning_template`)

Sources: [referenced_yamls/1107032409468965.yaml:60-81](), [scripts/TextClassification/agnews/manual_template.txt:1-6]()

### Verbalizer Configuration

```yaml
verbalizer: manual_verbalizer  # Specifies which verbalizer section to use

manual_verbalizer:
  choice: 0  # Which verbalizer to use if multiple are provided
  file_path: scripts/TextClassification/agnews/manual_verbalizer.txt
  prefix: " "  # Prefix added before label words
  multi_token_handler: first  # How to handle multi-token label words
  num_classes: null  # Auto-detected if null
```

Verbalizers can be:
- Manual verbalizers (`manual_verbalizer`)
- Automatic verbalizers (`automatic_verbalizer`)
- One-to-one verbalizers (`one2one_verbalizer`)
- Knowledgeable verbalizers (with external knowledge)
- Soft verbalizers (learnable)

Sources: [referenced_yamls/1107032409468965.yaml:51-59](), [experiments/classification_avs.yaml:22-37]()

## Training, Development, and Testing Configuration

These sections configure the training, development, and testing processes.

### Training Configuration

```yaml
train:
  batch_size: 8
  num_epochs: 5
  shuffle_data: true
  gradient_accumulation_steps: 1
  max_grad_norm: -1.0
  teacher_forcing: false
  clean: false
```

### Development and Testing Configuration

```yaml
dev:
  batch_size: 16
  shuffle_data: false

test:
  batch_size: 16
  shuffle_data: false
```

Sources: [referenced_yamls/1107032409468965.yaml:131-142](), [experiments/relation_classification_ptr.yaml:24-34]()

## Task Configuration

The `task` section defines the type of task and task-specific settings.

```yaml
task: classification

classification:
  parent_config: task
  auto_t: false
  auto_v: false
  loss_function: cross_entropy
  metric:
    - accuracy
    - loose-micro-f1
    - loose-macro-f1
```

Task types include:
- Classification
- Generation
- Relation classification

Task-specific metrics are defined here, and processed by the metrics utilities.

Sources: [referenced_yamls/1107032409468965.yaml:6-14](), [openprompt/utils/metrics.py:57-99]()

## Learning Settings Configuration

Learning settings define whether the experiment is using full-data, few-shot, or zero-shot learning.

```yaml
learning_setting: few_shot

few_shot:
  parent_config: learning_setting
  few_shot_sampling: sampling_from_train

sampling_from_train:
  parent_config: few_shot_sampling
  num_examples_per_label: 8
  also_sample_dev: true
  num_examples_per_label_dev: 8
  seed: [123]
```

For few-shot learning, the configuration specifies:
- Sampling strategy (`few_shot_sampling`)
- Number of examples per label (`num_examples_per_label`)
- Whether to also sample a development set (`also_sample_dev`)
- Seeds for reproducible sampling (`seed`)

Sources: [referenced_yamls/1107032409468965.yaml:33-110](), [experiments/typing_ptyping.yaml:48-61]()

## Dataloader Configuration

The `dataloader` section configures how data is loaded and processed.

```yaml
dataloader:
  max_seq_length: 256
  decoder_max_length: 256
  truncate_method: head
```

This controls:
- Maximum sequence length (`max_seq_length`)
- Maximum decoder length for generation tasks (`decoder_max_length`)
- How to truncate sequences that exceed the maximum length (`truncate_method`)

Sources: [referenced_yamls/1107032409468965.yaml:15-18]()

## Additional Configuration Features

### Logging Configuration

The `logging` section controls how experiment logs are managed.

```yaml
logging:
  console_level: INFO
  file_level: NOTSET
  path_base: logs
  overwrite: true
  datetime_format: '%m%d%H%M%S%f'
  unique_string_keys:
    - dataset.name
    - plm.model_path
    - template
    - verbalizer
    - datetime
```

This configuration is used by the logging utilities to set up log directories and format logs. The `unique_string_keys` property creates unique identifiers for experiments based on key configuration values.

Sources: [openprompt/utils/logging.py:8-59](), [referenced_yamls/1107032409468965.yaml:37-50]()

### Checkpoint Configuration

The `checkpoint` section configures model checkpointing during training.

```yaml
checkpoint:
  higher_better: true
  save_best: true
  save_latest: true
```

Sources: [referenced_yamls/1107032409468965.yaml:2-5]()

## Using YAML Configuration Files

The YAML configuration files are used with the CLI interface to run experiments. Here's a typical workflow:

1. Create or modify a YAML configuration file
2. Run the experiment using the CLI: `python experiments/cli.py --config_yaml experiments/your_config.yaml`
3. Results and logs are saved in the directory specified by the logging configuration

### Example: Classification with Manual Prompts

A minimal configuration file for text classification with manual prompts:

```yaml
dataset:
  name: agnews
  path: datasets/TextClassification/agnews

plm:
  model_name: bert
  model_path: bert-large-cased

template: manual_template
verbalizer: manual_verbalizer

manual_template:
  choice: 0
  file_path: scripts/TextClassification/agnews/manual_template.txt

manual_verbalizer:
  choice: 0
  file_path: scripts/TextClassification/agnews/manual_verbalizer.txt

environment:
  num_gpus: 1

learning_setting: few_shot

few_shot:
  parent_config: learning_setting
  few_shot_sampling: sampling_from_train
  
sampling_from_train:
  parent_config: few_shot_sampling
  num_examples_per_label: 10
  also_sample_dev: true
  num_examples_per_label_dev: 10
```

Sources: [experiments/classification_manual_prompt.yaml:1-62]()

### Example: Generation with Manual Templates

For text generation tasks, the configuration differs:

```yaml
dataset:
  name: webnlg
  path: ./datasets/CondGen/webnlg_2017

task: generation

template: manual_template
verbalizer: 

manual_template:
  choice: 0
  file_path: scripts/CondGen/webnlg_2017/manual_template.txt

plm:
  model_name: gpt2
  model_path: gpt2-medium

generation:
  parent_config: task
  max_length: 512
```

Sources: [experiments/generation_manual_template.yaml:1-50]()

## Best Practices

1. **Modular Configuration**: Create base configuration files for common settings and extend them for specific experiments
2. **Reproducibility**: Always set seed values in the `reproduce` section
3. **Documentation**: Include comments in YAML files to document non-obvious settings
4. **Validation**: Check that referenced files (templates, verbalizers) exist before running experiments
5. **Organization**: Group related experiments with similar configuration files in the same directory

Sources: [docs/source/notes/configuration.rst:1-260]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial/1.1_mixed_template.py](tutorial/1.1_mixed_template.py)
- [tutorial/2.1_conditional_generation.py](tutorial/2.1_conditional_generation.py)

</details>



This page provides a practical guide to OpenPrompt's tutorial scripts and example implementations. It serves as a starting point for users who want to learn how to implement prompt-based learning approaches using the OpenPrompt framework. For detailed explanations of core concepts, see [Core Concepts](#2), and for specific component implementations, refer to pages on [Templates](#3) and [Verbalizers](#4).

## Tutorial Structure and Workflow

OpenPrompt tutorials follow a consistent pattern that reflects the typical workflow when using the framework. This pattern is illustrated below:

```mermaid
flowchart LR
    subgraph "Tutorial Workflow"
        direction LR
        DataLoad["1. Load Dataset"] --> PLMLoad["2. Load PLM"]
        PLMLoad --> TemplateInit["3. Initialize Template"]
        TemplateInit --> VerbInit["4. Initialize Verbalizer\n(Classification only)"]
        VerbInit --> DataLdr["5. Create PromptDataLoader"]
        DataLdr --> ModelInit["6. Initialize PromptModel"]
        ModelInit --> Training["7. Train Model"]
        Training --> Eval["8. Evaluate Results"]
    end
```

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:1-156]()

## Available Tutorials

OpenPrompt includes several tutorial examples demonstrating different use cases and techniques:

```mermaid
graph TD
    subgraph "OpenPrompt Tutorials"
        direction TB
        Root["Tutorial Examples"] --> Class["Classification Tutorials"]
        Root --> Gen["Generation Tutorials"]
        Root --> Adv["Advanced Techniques"]
        
        Class --> MixedTemp["Mixed Template Classification\n(1.1_mixed_template.py)"]
        Class --> ManualTemp["Manual Template Classification"]
        Class --> SoftTemp["Soft Template Classification"]
        
        Gen --> CondGen["Conditional Generation\n(2.1_conditional_generation.py)"]
        Gen --> PrefixTune["Prefix Tuning Generation"]
        
        Adv --> LMBFF["LM-BFF Prompt Search"]
        Adv --> ProtoVerb["Prototypical Verbalizer"]
        Adv --> AutoPrompt["Automatic Prompt Generation"]
    end
```

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:1-156]()

## Classification Examples

### Mixed Template Classification Example

The mixed template classification tutorial demonstrates how to use a combination of fixed text and soft (learnable) tokens in a template for a classification task.

```mermaid
graph TD
    subgraph "Classification Example Components"
        direction TB
        Dataset["SuperGLUE CB Dataset"] --> InputEx["InputExample Objects"]
        InputEx --> MixedTemp["MixedTemplate"]
        MixedTemp --> PromptDL["PromptDataLoader"]
        
        ManualVerb["ManualVerbalizer\n(yes, no, maybe)"] --> PromptClass["PromptForClassification"]
        MixedTemp --> PromptClass
        PLM["T5-base PLM"] --> PromptClass
        
        PromptDL --> Train["Training Loop"]
        PromptClass --> Train
        Train --> Eval["Accuracy Evaluation"]
    end
```

Key components in the classification example:
- `MixedTemplate`: Combines fixed text with learnable soft tokens
- `ManualVerbalizer`: Maps model outputs to class labels
- Separate optimization strategy for PLM parameters and template parameters

Sources: [tutorial/1.1_mixed_template.py:22-30](), [tutorial/1.1_mixed_template.py:48-58](), [tutorial/1.1_mixed_template.py:60-66]()

### Sample Classification Code Structure

The classification example follows this general structure:

1. **Load and process dataset**:
```python
dataset = {}
for split in ['train', 'validation', 'test']:
    dataset[split] = []
    for data in raw_dataset[split]:
        input_example = InputExample(text_a=data['premise'], 
                                    text_b=data['hypothesis'], 
                                    label=int(data['label']))
        dataset[split].append(input_example)
```

2. **Define template and verbalizer**:
```python
mytemplate = MixedTemplate(model=plm, tokenizer=tokenizer, 
                          text='{"placeholder":"text_a"} {"soft"} {"soft"} {"placeholder":"text_b"} {"soft"} {"mask"}.')
                          
myverbalizer = ManualVerbalizer(tokenizer, num_classes=3,
                               label_words=[["yes"], ["no"], ["maybe"]])
```

3. **Initialize model and train**:
```python
prompt_model = PromptForClassification(plm=plm, template=mytemplate, verbalizer=myverbalizer)
# Training loop and evaluation code
```

Sources: [tutorial/1.1_mixed_template.py:8-14](), [tutorial/1.1_mixed_template.py:25-29](), [tutorial/1.1_mixed_template.py:48-53](), [tutorial/1.1_mixed_template.py:62-65]()

## Generation Examples

### Conditional Generation Example

The conditional generation tutorial demonstrates how to use prefix tuning for text generation tasks, using the WebNLG dataset for data-to-text generation.

```mermaid
graph TD
    subgraph "Generation Example Components"
        direction TB
        Dataset["WebNLG Dataset"] --> InputEx["InputExample Objects"]
        InputEx --> PrefixTemp["PrefixTuningTemplate"]
        PrefixTemp --> PromptDL["PromptDataLoader"]
        
        PLM["T5 or GPT-2 Model"] --> PromptGen["PromptForGeneration"]
        PrefixTemp --> PromptGen
        GenArgs["Generation Arguments\n(beam size, temperature, etc.)"] --> GenFunc["Generation Function"]
        
        PromptDL --> Train["Training Loop"]
        PromptGen --> Train
        Train --> GenFunc
        GenFunc --> Metrics["BLEU Evaluation"]
    end
```

Key components in the generation example:
- `PrefixTuningTemplate`: Implements prefix tuning for generation
- `PromptForGeneration`: Model for text generation with prompts
- Generation arguments controlling output (beam search, temperature, etc.)
- Training with teacher forcing and freezing PLM parameters

Sources: [tutorial/2.1_conditional_generation.py:32-38](), [tutorial/2.1_conditional_generation.py:65-70](), [tutorial/2.1_conditional_generation.py:118-129]()

### Sample Generation Code Structure

The generation example follows this structure:

1. **Define PrefixTuningTemplate**:
```python
mytemplate = PrefixTuningTemplate(model=plm, tokenizer=tokenizer, 
                                 text=' {"placeholder":"text_a"} {"special": "<eos>"} {"mask"} ', 
                                 using_decoder_past_key_values=False)
```

2. **Initialize PromptForGeneration**:
```python
prompt_model = PromptForGeneration(plm=plm, template=mytemplate, 
                                   freeze_plm=True, tokenizer=tokenizer)
```

3. **Define generation arguments**:
```python
generation_arguments = {
    "max_length": 512,
    "min_length": 5,
    "temperature": 1.0,
    "do_sample": False,
    "top_k": 0,
    "top_p": 0.9,
    "num_beams": 5,
    # Additional parameters
}
```

4. **Train and generate**:
```python
# Training loop
# Evaluation function that generates text and calculates metrics
```

Sources: [tutorial/2.1_conditional_generation.py:32-38](), [tutorial/2.1_conditional_generation.py:65-70](), [tutorial/2.1_conditional_generation.py:118-129](), [tutorial/2.1_conditional_generation.py:131-156]()

## Component Relationships in Tutorials

The following diagram illustrates how natural language space concepts map to code entities in OpenPrompt tutorials:

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawInput["Raw Input Text"] --> PromptedText["Prompted Text with Mask Token"]
        PromptedText --> TokenLogits["Token Logits at Mask Position"]
        TokenLogits --> ClassLabels["Classification Labels\nor Generated Text"]
    end
    
    subgraph "Code Entity Space"
        InputExample["InputExample Class"] --> Template["Template Classes\n(ManualTemplate, MixedTemplate,\nPrefixTuningTemplate, etc.)"]
        Template --> PromptDataLoader["PromptDataLoader Class"]
        PromptDataLoader --> PromptModel["PromptModel Classes\n(PromptForClassification,\nPromptForGeneration)"]
        Verbalizer["Verbalizer Classes\n(ManualVerbalizer, etc.)"] --> PromptModel
        PromptModel --> Output["Model Output\n(Classification or Generation)"]
    end
    
    RawInput -.-> InputExample
    PromptedText -.-> Template
    TokenLogits -.-> Verbalizer
    ClassLabels -.-> Output
```

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:1-156]()

## Data Flow in Tutorials

The following diagram shows the typical data flow in OpenPrompt tutorials:

```mermaid
flowchart LR
    subgraph "Data Flow Through System"
        direction LR
        NLData["Natural Language Data"] --> DataProcessor["Dataset Processor\n(e.g., WebNLGProcessor)"]
        DataProcessor --> InputExample["InputExample Objects"]
        InputExample --> Template["Template.wrap_one_example()"]
        Template --> TokenizerWrapper["TokenizerWrapper.tokenize()"]
        TokenizerWrapper --> InputFeatures["InputFeatures"]
        InputFeatures --> PromptDataLoader["PromptDataLoader Batching"]
        PromptDataLoader --> PromptModel["PromptModel Forward Pass"]
        PromptModel --> |"For Classification"| Verbalizer["Verbalizer Processing"]
        PromptModel --> |"For Generation"| Generator["Text Generation"]
        Verbalizer --> Output["Classification Output"]
        Generator --> GeneratedText["Generated Text"]
    end
```

Sources: [tutorial/1.1_mixed_template.py:6-14](), [tutorial/1.1_mixed_template.py:38-42](), [tutorial/2.1_conditional_generation.py:20-24](), [tutorial/2.1_conditional_generation.py:49-63]()

## Running Tutorials

To run the tutorial examples:

1. Clone the OpenPrompt repository
2. Install the required dependencies
3. Download or prepare the required datasets
4. Run the tutorial scripts, for example:
   ```bash
   python tutorial/1.1_mixed_template.py
   python tutorial/2.1_conditional_generation.py --model t5 --model_name_or_path t5-base
   ```

Each tutorial can be modified to experiment with different:
- Pre-trained language models
- Template designs
- Verbalizer configurations (for classification)
- Training hyperparameters
- Generation parameters (for generation tasks)

Sources: [tutorial/1.1_mixed_template.py:1-126](), [tutorial/2.1_conditional_generation.py:9-18]()

## Common Patterns in Tutorials

When using the tutorials as reference, note these common patterns:

1. **Component Initialization**: All tutorials follow a standard order of component initialization (dataset → PLM → template → [verbalizer] → model)

2. **Optimization Strategies**: 
   - Classification examples often use different optimizers for PLM and prompt parameters
   - Generation examples typically freeze the PLM and only update template parameters

3. **Evaluation**: 
   - Classification uses accuracy or other classification metrics
   - Generation uses BLEU or other text generation metrics

4. **Training Loop Structure**: Standard PyTorch training loop with forward pass, loss calculation, backward pass, and optimization step

Sources: [tutorial/1.1_mixed_template.py:73-102](), [tutorial/2.1_conditional_generation.py:74-91](), [tutorial/2.1_conditional_generation.py:99-113]()

---

# Page: Generation Examples

# Generation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial/1.1_mixed_template.py](tutorial/1.1_mixed_template.py)
- [tutorial/2.1_conditional_generation.py](tutorial/2.1_conditional_generation.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide to using OpenPrompt for text generation tasks. It covers conditional text generation using various prompt templates, with a focus on the PrefixTuning approach. For information about classification with prompts, see [Classification Examples](#10.1).

The examples in this document demonstrate how to:
- Set up generation tasks with pre-trained language models
- Configure and use prompt templates specifically for generation
- Train and evaluate prompt-based generation models
- Control the text generation process with various parameters

Sources: [tutorial/2.1_conditional_generation.py:1-5]()

## Generation Workflow Overview

The following diagram illustrates the general workflow for text generation in OpenPrompt:

```mermaid
flowchart LR
    subgraph "Input Processing"
        InputExample["InputExample"] --> |"wrapped by"| Template["Template"]
        Template --> |"tokenized by"| TokenizerWrapper["TokenizerWrapper"]
        TokenizerWrapper --> |"batched by"| PromptDataLoader["PromptDataLoader"]
    end

    subgraph "Model Processing"
        PromptDataLoader --> PromptForGeneration["PromptForGeneration"]
        PLM["Pre-trained LM"] --> PromptForGeneration
        Template --> PromptForGeneration
    end

    subgraph "Generation Process"
        PromptForGeneration --> |"generate()"| GeneratedText["Generated Text"]
        GenArgs["Generation Arguments"] --> PromptForGeneration
    end

    subgraph "Evaluation"
        GeneratedText --> |"metrics"| Evaluation["Generation Metrics"]
    end
```

Sources: [tutorial/2.1_conditional_generation.py:65-127]()

## Setting Up a Generation Task

### Data Preparation

For generation tasks, you need to prepare your dataset in the format expected by OpenPrompt. The example below uses the WebNLG dataset for conditional generation:

```mermaid
flowchart TD
    Dataset["WebNLGProcessor"] --> |"get_train_examples()"| TrainData["Train Data"]
    Dataset --> |"get_dev_examples()"| ValidationData["Validation Data"]
    Dataset --> |"get_test_examples()"| TestData["Test Data"]
    TrainData --> InputExample["InputExample objects"]
    ValidationData --> InputExample
    TestData --> InputExample
```

Sources: [tutorial/2.1_conditional_generation.py:19-24]()

### Loading a Pre-trained Language Model

OpenPrompt provides a convenient function to load pre-trained language models:

```mermaid
flowchart LR
    LoadPLM["load_plm()"] --> PLM["Pre-trained Model"]
    LoadPLM --> Tokenizer["Tokenizer"]
    LoadPLM --> ModelConfig["Model Config"]
    LoadPLM --> WrapperClass["Tokenizer Wrapper Class"]
```

The `load_plm` function returns the model, tokenizer, configuration, and an appropriate tokenizer wrapper class for the selected model.

Sources: [tutorial/2.1_conditional_generation.py:27-29]()

## Template Configuration for Generation

### PrefixTuning Template

PrefixTuning is particularly effective for generation tasks. It prepends a continuous prompt (prefix) to the input for the attention layers:

```mermaid
flowchart LR
    subgraph "PrefixTuningTemplate Components"
        PLM["Pre-trained LM"] --> Template["PrefixTuningTemplate"]
        Tokenizer["Tokenizer"] --> Template
        TextFormat["Text Format"] --> Template
        DecoderSettings["Decoder Settings"] --> Template
    end
    
    subgraph "Template Usage"
        InputExample["InputExample"] --> |"wrap_one_example()"| ProcessedExample["Processed Example"]
        Template --> ProcessedExample
    end
```

The template defines how input examples are formatted before being fed to the model. For generation tasks, templates typically include a `{"mask"}` placeholder where the model will generate text.

Sources: [tutorial/2.1_conditional_generation.py:31-44]()

## Data Loading for Generation

The `PromptDataLoader` handles the batching and processing of examples for the model:

```mermaid
flowchart TD
    subgraph "PromptDataLoader Configuration"
        Dataset["Dataset"] --> PromptDataLoader["PromptDataLoader"]
        Template["Template"] --> PromptDataLoader
        Tokenizer["Tokenizer"] --> PromptDataLoader
        TokenizerWrapper["Tokenizer Wrapper"] --> PromptDataLoader
        BatchSize["Batch Size"] --> PromptDataLoader
        MaxLength["Max Sequence Length"] --> PromptDataLoader
        DecoderLength["Decoder Max Length"] --> PromptDataLoader
        TeacherForcing["Teacher Forcing"] --> PromptDataLoader
        PredictEOS["Predict EOS Token"] --> PromptDataLoader
    end
```

Important parameters for generation:
- `teacher_forcing`: When set to `True`, uses target outputs during training
- `predict_eos_token`: When set to `True`, ensures the model generates an end-of-sequence token
- `decoder_max_length`: Controls the maximum length of generated sequences

Sources: [tutorial/2.1_conditional_generation.py:47-63]()

## Prompt Model for Generation

OpenPrompt provides the `PromptForGeneration` class specifically for generation tasks:

```mermaid
flowchart TD
    subgraph "PromptForGeneration Components"
        PLM["Pre-trained LM"] --> PromptModel["PromptForGeneration"]
        Template["Template"] --> PromptModel
        Tokenizer["Tokenizer"] --> PromptModel
        FreezeSettings["PLM Freeze Settings"] --> PromptModel
    end
```

The `PromptForGeneration` class wraps a pre-trained language model with the prompt template, creating a pipeline for generation tasks.

Sources: [tutorial/2.1_conditional_generation.py:65-70]()

## Training Process

Training a generation model involves:

1. Defining an optimizer (typically only for template parameters if freezing the base model)
2. Setting up a training loop
3. Computing and backpropagating loss

```mermaid
flowchart TD
    subgraph "Training Loop"
        DataLoader["DataLoader"] --> |"batches"| Inputs["Input Batch"]
        Inputs --> |"forward pass"| PromptModel["PromptModel"]
        PromptModel --> |"computes"| Loss["Loss"]
        Loss --> |"backward()"| Backprop["Backpropagation"]
        Backprop --> |"updates"| TemplateParams["Template Parameters"]
        Scheduler["Learning Rate Scheduler"] --> PromptModel
    end
```

Note that you can choose to freeze the pre-trained language model and only update the template parameters for efficiency, which is common in prefix tuning.

Sources: [tutorial/2.1_conditional_generation.py:73-151]()

## Text Generation Control

OpenPrompt provides various parameters to control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| max_length | Maximum length of generated sequence | 512 |
| min_length | Minimum length of generated sequence | 5 |
| temperature | Controls randomness (higher = more random) | 1.0 |
| do_sample | Whether to use sampling instead of greedy decoding | False |
| top_k | Number of highest probability tokens to keep for top-k sampling | 0 (disabled) |
| top_p | Probability threshold for nucleus sampling | 0.9 |
| repetition_penalty | Penalty for repeating tokens | 1.0 |
| num_beams | Number of beams for beam search | 5 |
| bad_words_ids | IDs of tokens to avoid generating | [[628], [198]] (example) |

These parameters are passed to the `generate()` method of the `PromptForGeneration` class.

Sources: [tutorial/2.1_conditional_generation.py:117-129]()

## Generation Process

The actual generation happens through the `generate()` method of the `PromptForGeneration` class:

```mermaid
flowchart LR
    subgraph "Generation Process"
        Inputs["Input Batch"] --> |"generate()"| PromptModel["PromptForGeneration"]
        GenArgs["Generation Arguments"] --> PromptModel
        PromptModel --> OutputSentence["Generated Sentences"]
    end
```

The `generate()` method returns both the raw model outputs and the decoded text sentences.

Sources: [tutorial/2.1_conditional_generation.py:105-108]()

## Evaluation of Generated Text

Evaluating generated text often involves comparing against reference texts using metrics like BLEU:

```mermaid
flowchart TD
    subgraph "Evaluation Workflow"
        GeneratedText["Generated Sentences"] --> Metric["Generation Metric"]
        ReferenceText["Reference Sentences"] --> Metric
        MetricType["Metric Type (e.g., BLEU)"] --> Metric
        Metric --> Score["Evaluation Score"]
    end
```

OpenPrompt provides a `generation_metric` function that can compute various metrics for generation tasks, including sentence BLEU.

Sources: [tutorial/2.1_conditional_generation.py:97-113]()

## Complete Example Workflow

The following diagram shows the complete workflow for setting up, training, and evaluating a generation model in OpenPrompt:

```mermaid
flowchart TD
    subgraph "Data Preparation"
        DatasetProcessor["WebNLGProcessor"] --> Dataset["Dataset"]
    end
    
    subgraph "Model Setup"
        LoadPLM["load_plm()"] --> PLM["PLM"]
        LoadPLM --> Tokenizer["Tokenizer"]
        PLM --> Template["PrefixTuningTemplate"]
        Tokenizer --> Template
        PLM --> PromptModel["PromptForGeneration"]
        Template --> PromptModel
        Tokenizer --> PromptModel
    end
    
    subgraph "Data Loading"
        Dataset --> Dataloader["PromptDataLoader"]
        Template --> Dataloader
        Tokenizer --> Dataloader
    end
    
    subgraph "Training"
        Dataloader --> |"batches"| TrainingLoop["Training Loop"]
        PromptModel --> TrainingLoop
        Optimizer["Optimizer"] --> TrainingLoop
        Scheduler["LR Scheduler"] --> TrainingLoop
    end
    
    subgraph "Generation"
        TestDataloader["Test Dataloader"] --> |"inputs"| PromptModel
        GenArgs["Generation Arguments"] --> PromptModel
        PromptModel --> |"generate()"| GeneratedText["Generated Text"]
    end
    
    subgraph "Evaluation"
        GeneratedText --> Metric["Generation Metric"]
        ReferenceText["Reference Text"] --> Metric
        Metric --> Score["Evaluation Score"]
    end
```

Sources: [tutorial/2.1_conditional_generation.py:1-156]()

## Using Mixed Templates for Generation

While PrefixTuning is a powerful approach for generation, OpenPrompt also supports mixed templates:

```mermaid
flowchart LR
    subgraph "MixedTemplate Components"
        PLM["PLM"] --> MixedTemplate["MixedTemplate"]
        Tokenizer["Tokenizer"] --> MixedTemplate
        TextFormat["Template Text"] --> MixedTemplate
    end
    
    subgraph "Template Text Format"
        Placeholders["{'placeholder':'text_x'}"] --> Format["Template Format"]
        SoftTokens["{'soft'}"] --> Format
        MaskToken["{'mask'}"] --> Format
    end
```

Mixed templates allow combining fixed text with soft (learnable) tokens, which can be useful for controlling generation while still leveraging the benefits of learned prompts.

Sources: [tutorial/1.1_mixed_template.py:25-29]()