<!-- source: DeepWiki mcp.deepwiki.com · repo ucinlp/autoprompt · page 3 Data Processing Infrastructure · fetched 2026-11-28 -->

# Data Processing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/utils.py](autoprompt/utils.py)

</details>



The Data Processing Infrastructure provides the foundational data handling capabilities for the AutoPrompt system. This module encompasses template processing, dataset loading, batching mechanisms, and various utility classes that transform raw text data into model-ready tensors. The infrastructure handles multiple data formats, implements custom tokenization logic, and manages the complex process of integrating trigger tokens into language model inputs.

For information about the template-specific functionality, see [Template System](#3.1). For dataset loading and collation details, see [Dataset Loading and Collation](#3.2).

## Core Components Overview

The data processing infrastructure is primarily implemented in [autoprompt/utils.py:1-381]() and consists of several interconnected components that work together to prepare data for the AutoPrompt algorithm.

```mermaid
graph TB
    subgraph "Input Sources"
        TSV["TSV Files<br/>(.tsv format)"]
        JSONL["JSONL Files<br/>(.jsonl format)"]
        RAW["Raw Text Data"]
    end
    
    subgraph "Data Loading Layer"
        load_tsv["load_tsv()"]
        load_jsonl["load_jsonl()"]
        LOADERS["LOADERS dict<br/>{'.tsv': load_tsv, '.jsonl': load_jsonl}"]
    end
    
    subgraph "Dataset Processing"
        load_trigger_dataset["load_trigger_dataset()"]
        load_augmented_trigger_dataset["load_augmented_trigger_dataset()"]
        load_classification_dataset["load_classification_dataset()"]
    end
    
    subgraph "Template Processing"
        TriggerTemplatizer["TriggerTemplatizer class<br/>Template → Model Inputs"]
        add_task_specific_tokens["add_task_specific_tokens()"]
        encode_label["encode_label()"]
    end
    
    subgraph "Batching & Utilities"
        Collator["Collator class<br/>Batching & Padding"]
        pad_squeeze_sequence["pad_squeeze_sequence()"]
        OutputStorage["OutputStorage class"]
        ExponentialMovingAverage["ExponentialMovingAverage class"]
    end
    
    TSV --> load_tsv
    JSONL --> load_jsonl
    load_tsv --> LOADERS
    load_jsonl --> LOADERS
    
    LOADERS --> load_trigger_dataset
    LOADERS --> load_augmented_trigger_dataset
    LOADERS --> load_classification_dataset
    
    load_trigger_dataset --> TriggerTemplatizer
    load_augmented_trigger_dataset --> TriggerTemplatizer
    load_classification_dataset --> encode_label
    
    TriggerTemplatizer --> Collator
    add_task_specific_tokens --> TriggerTemplatizer
    encode_label --> TriggerTemplatizer
    
    Collator --> pad_squeeze_sequence
```

**Sources:** [autoprompt/utils.py:211-227](), [autoprompt/utils.py:230-267](), [autoprompt/utils.py:340-381](), [autoprompt/utils.py:107-193](), [autoprompt/utils.py:57-82]()

## Template Processing System

The `TriggerTemplatizer` class is the core component responsible for converting template strings into model-compatible inputs. It processes templates containing special placeholders and transforms them into tokenized sequences with appropriate masks.

```mermaid
graph LR
    subgraph "Template Input"
        TEMPLATE["Template String<br/>'[T] [T] [T] {sentence} [P] .'"]
        FORMAT_KWARGS["Format Arguments<br/>{sentence: 'text', label: '1'}"]
    end
    
    subgraph "TriggerTemplatizer Processing"
        INIT["__init__()<br/>template, config, tokenizer<br/>label_field, label_map"]
        CALL["__call__(format_kwargs)<br/>Main processing method"]
        FORMAT["Template Formatting<br/>Replace {fields} with values"]
        TOKENIZE["Tokenizer.encode_plus()<br/>Text → Token IDs"]
        MASK_CREATE["Create Masks<br/>trigger_mask, predict_mask"]
        LABEL_ENCODE["encode_label()<br/>Process label tokens"]
    end
    
    subgraph "Output"
        MODEL_INPUTS["model_inputs dict<br/>input_ids, attention_mask<br/>trigger_mask, predict_mask"]
        LABEL_ID["label_id tensor<br/>Encoded label"]
    end
    
    TEMPLATE --> INIT
    FORMAT_KWARGS --> CALL
    INIT --> CALL
    CALL --> FORMAT
    FORMAT --> TOKENIZE
    TOKENIZE --> MASK_CREATE
    MASK_CREATE --> LABEL_ENCODE
    LABEL_ENCODE --> MODEL_INPUTS
    LABEL_ENCODE --> LABEL_ID
```

**Sources:** [autoprompt/utils.py:107-193](), [autoprompt/utils.py:84-104]()

### TriggerTemplatizer Key Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Template Placeholders | `[T]` for triggers, `[P]` for predictions, `{fields}` for data | Flexible template definition |
| Special Token Handling | `trigger_token_id`, `predict_token_id`, `mask_token_id` | Integration with tokenizer vocabulary |
| Mask Generation | `trigger_mask`, `predict_mask` boolean tensors | Identify token positions for optimization |
| Label Mapping | `label_map` dictionary and `encode_label()` function | Convert string labels to token IDs |
| Context Support | `use_ctx` parameter for relation extraction | Handle multi-sequence inputs |

The class maintains several important properties:

- **num_trigger_tokens**: Computed by counting `[T]` tokens in template [autoprompt/utils.py:150-151]()
- **Template formatting**: Uses Python string `.format()` to replace `{fields}` [autoprompt/utils.py:154-157]()
- **Mask token replacement**: Replaces `[P]` tokens with `[MASK]` tokens [autoprompt/utils.py:172]()

**Sources:** [autoprompt/utils.py:125-148](), [autoprompt/utils.py:153-192]()

## Dataset Loading Pipeline

The system supports multiple dataset loading patterns through a unified interface. Each loader function handles specific data formats and processing requirements.

```mermaid
graph TD
    subgraph "File Format Loaders"
        load_tsv_func["load_tsv(fname)<br/>CSV.DictReader with tab delimiter"]
        load_jsonl_func["load_jsonl(fname)<br/>JSON.loads per line"]
    end
    
    subgraph "Dataset Type Loaders"
        load_trigger_dataset_func["load_trigger_dataset()<br/>fname, templatizer, use_ctx, limit"]
        load_augmented_trigger_dataset_func["load_augmented_trigger_dataset()<br/>fname, templatizer, limit"]
        load_classification_dataset_func["load_classification_dataset()<br/>fname, tokenizer, fields, labels"]
    end
    
    subgraph "Processing Steps"
        VALIDATE["Validation & Filtering<br/>Skip invalid samples"]
        CONTEXT["Context Processing<br/>Handle evidences, truncation"]
        TEMPLATIZE["Apply Templatizer<br/>Convert to model inputs"]
        AUGMENT["Data Augmentation<br/>Synthetic fact generation"]
        LIMIT["Apply Sample Limit<br/>random.sample()"]
    end
    
    subgraph "Output"
        INSTANCES["List of (model_inputs, label_id)<br/>tuples ready for training"]
        LABEL_MAP["Label mapping dictionary<br/>For classification tasks"]
    end
    
    load_tsv_func --> load_trigger_dataset_func
    load_jsonl_func --> load_trigger_dataset_func
    load_tsv_func --> load_augmented_trigger_dataset_func
    load_jsonl_func --> load_augmented_trigger_dataset_func
    load_tsv_func --> load_classification_dataset_func
    load_jsonl_func --> load_classification_dataset_func
    
    load_trigger_dataset_func --> VALIDATE
    load_augmented_trigger_dataset_func --> VALIDATE
    load_classification_dataset_func --> VALIDATE
    
    VALIDATE --> CONTEXT
    CONTEXT --> TEMPLATIZE
    TEMPLATIZE --> AUGMENT
    AUGMENT --> LIMIT
    LIMIT --> INSTANCES
    load_classification_dataset_func --> LABEL_MAP
```

**Sources:** [autoprompt/utils.py:211-227](), [autoprompt/utils.py:230-267](), [autoprompt/utils.py:269-337](), [autoprompt/utils.py:340-381]()

### Context Processing for Relation Extraction

For relation extraction tasks, the system implements sophisticated context processing logic:

1. **Evidence Selection**: Randomly selects from available evidence sentences [autoprompt/utils.py:245]()
2. **Length Truncation**: Limits context to `MAX_CONTEXT_LEN` tokens [autoprompt/utils.py:247-249]()
3. **MASK Replacement**: Replaces `[MASK]` with object surface forms [autoprompt/utils.py:253]()

For augmented datasets, the system generates synthetic facts by:

1. **Object Collection**: Gathers unique objects and surface forms [autoprompt/utils.py:291-294]()
2. **Label Substitution**: Replaces objects with different ones [autoprompt/utils.py:315-316]()
3. **Context Update**: Updates masked sentences with new surface forms [autoprompt/utils.py:317]()

**Sources:** [autoprompt/utils.py:236-255](), [autoprompt/utils.py:274-324]()

## Batching and Collation System

The `Collator` class handles the complex task of batching variable-length sequences and creating properly padded tensors for model input.

```mermaid
graph LR
    subgraph "Input"
        FEATURES["List of (model_inputs, labels)<br/>Variable length sequences"]
    end
    
    subgraph "Collator.__call__ Processing"
        SEPARATE["Separate inputs and labels<br/>list(zip(*features))"]
        EXTRACT_KEYS["Extract input keys<br/>from first sample"]
        PAD_INPUTS["Pad each input type<br/>input_ids, attention_mask, etc."]
        PAD_LABELS["Pad label sequences<br/>pad_squeeze_sequence()"]
        DETERMINE_PADDING["Determine padding values<br/>pad_token_id for input_ids<br/>0 for others"]
    end
    
    subgraph "Output"
        PADDED_INPUTS["Padded model inputs dict<br/>All sequences same length"]
        PADDED_LABELS["Padded labels tensor<br/>Batch-first format"]
    end
    
    FEATURES --> SEPARATE
    SEPARATE --> EXTRACT_KEYS
    EXTRACT_KEYS --> DETERMINE_PADDING
    DETERMINE_PADDING --> PAD_INPUTS
    SEPARATE --> PAD_LABELS
    PAD_INPUTS --> PADDED_INPUTS
    PAD_LABELS --> PADDED_LABELS
```

**Sources:** [autoprompt/utils.py:57-82](), [autoprompt/utils.py:19-21]()

### Padding Strategy

The collator implements a sophisticated padding strategy:

| Input Type | Padding Value | Reason |
|------------|---------------|---------|
| `input_ids` | `pad_token_id` (configurable) | Preserves tokenizer padding convention |
| Other inputs | `0` | Standard padding for attention masks, token types |
| Labels | `0` | Standard label padding |

The `pad_squeeze_sequence()` function is crucial because it removes the fake batch dimension added by tokenizers before applying PyTorch's `pad_sequence()` [autoprompt/utils.py:19-21]().

**Sources:** [autoprompt/utils.py:64-82]()

## Utility Classes and Functions

### Special Token Management

The `add_task_specific_tokens()` function extends tokenizer vocabularies with AutoPrompt-specific tokens:

```mermaid
graph LR
    subgraph "Token Addition"
        ADD_SPECIAL["tokenizer.add_special_tokens()<br/>['[T]', '[P]', '[Y]']"]
        SET_TRIGGER["Set trigger_token = '[T]'<br/>trigger_token_id"]
        SET_PREDICT["Set predict_token = '[P]'<br/>predict_token_id"]
        SET_LAMA["Set lama_y = '[Y]'<br/>lama_x_id"]
    end
    
    subgraph "Result"
        ENHANCED_TOKENIZER["Enhanced Tokenizer<br/>with task-specific tokens"]
    end
    
    ADD_SPECIAL --> SET_TRIGGER
    SET_TRIGGER --> SET_PREDICT
    SET_PREDICT --> SET_LAMA
    SET_LAMA --> ENHANCED_TOKENIZER
```

**Sources:** [autoprompt/utils.py:195-208]()

### Label Encoding System

The `encode_label()` function provides flexible label encoding for different data types:

| Input Type | Processing | Output |
|------------|------------|---------|
| String | Tokenize and validate single token | `torch.tensor` |
| List | Convert token list to IDs | `torch.tensor` |  
| Integer | Wrap in tensor format | `torch.tensor` |

Key validation includes:
- Multi-token rejection [autoprompt/utils.py:94-95]()
- UNK token detection [autoprompt/utils.py:96-97]()
- Consistent tensor format [autoprompt/utils.py:99-104]()

**Sources:** [autoprompt/utils.py:84-104]()

### Helper Utilities

The module includes several utility classes for training and monitoring:

- **OutputStorage**: Captures intermediate gradients using forward hooks [autoprompt/utils.py:24-37]()
- **ExponentialMovingAverage**: Tracks running averages of metrics [autoprompt/utils.py:40-54]()

These utilities support the gradient-based optimization process in the main AutoPrompt algorithm.

**Sources:** [autoprompt/utils.py:24-54]()

---

