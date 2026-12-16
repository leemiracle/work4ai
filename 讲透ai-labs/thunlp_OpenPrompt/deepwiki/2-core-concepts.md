<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 2 Core Concepts · fetched 2026-11-19 -->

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

