<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 6 Data Handling · fetched 2026-11-19 -->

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

