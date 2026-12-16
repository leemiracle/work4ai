<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenPrompt · page 3 Template Types · fetched 2026-11-19 -->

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

