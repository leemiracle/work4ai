<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 8 Data and Datasets · fetched 2026-11-28 -->

# Data and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_data.rst](docs/source/api_ref_data.rst)
- [tests/torchtune/data/test_data_utils.py](tests/torchtune/data/test_data_utils.py)
- [tests/torchtune/data/test_messages.py](tests/torchtune/data/test_messages.py)
- [tests/torchtune/data/test_prompt_templates.py](tests/torchtune/data/test_prompt_templates.py)
- [torchtune/data/__init__.py](torchtune/data/__init__.py)
- [torchtune/data/_messages.py](torchtune/data/_messages.py)
- [torchtune/data/_prompt_templates.py](torchtune/data/_prompt_templates.py)
- [torchtune/data/_utils.py](torchtune/data/_utils.py)
- [torchtune/datasets/_alpaca.py](torchtune/datasets/_alpaca.py)
- [torchtune/datasets/_chat.py](torchtune/datasets/_chat.py)
- [torchtune/datasets/_grammar.py](torchtune/datasets/_grammar.py)
- [torchtune/datasets/_hh_rlhf_helpful.py](torchtune/datasets/_hh_rlhf_helpful.py)
- [torchtune/datasets/_instruct.py](torchtune/datasets/_instruct.py)
- [torchtune/datasets/_samsum.py](torchtune/datasets/_samsum.py)
- [torchtune/datasets/_slimorca.py](torchtune/datasets/_slimorca.py)
- [torchtune/datasets/_stack_exchange_paired.py](torchtune/datasets/_stack_exchange_paired.py)

</details>



This document covers the architecture and design of the data and dataset system in torchtune. It explains how datasets are configured, built, processed, and integrated into training recipes. For specific information about chat datasets and prompt templates, see [Chat Datasets and Templates](#8.1). For guidance on creating your own datasets, see [Custom Datasets](#8.2). For vision-language data handling, see [Multimodal Datasets](#8.3).

## Purpose and Scope

The data system in torchtune provides:

- **Dataset builders** that instantiate datasets from various sources (HuggingFace Hub, local files).
- **Transforms** that convert raw data into tokenized sequences via `ModelTokenizer` [torchtune/datasets/_chat.py:12]().
- **Configuration-driven** dataset specification through YAML files using the `_component_` pattern.
- **Standardized Messaging**: A unified `Message` class [torchtune/data/_messages.py:29-64]() to represent data across text and multimodal tasks.

Sources: [torchtune/datasets/_chat.py:15-27](), [torchtune/data/_messages.py:29-64]()

## Dataset System Architecture

The following diagram shows how datasets fit into the overall torchtune training pipeline:

### Data Pipeline Architecture
```mermaid
graph TB
    subgraph "Configuration Layer"
        YAML["YAML Config<br/>dataset section"]
        CLI["CLI Overrides"]
    end
    
    subgraph "Dataset Builder Layer"
        BUILDER["Dataset Builder<br/>chat_dataset()<br/>instruct_dataset()"]
        SOURCE["Data Source<br/>load_dataset()"]
    end
    
    subgraph "Transformation Layer"
        TOKENIZER["ModelTokenizer<br/>tokenize_messages()"]
        MSG_TRANSFORM["Message Transform<br/>InputOutputToMessages<br/>ShareGPTToMessages"]
    end
    
    subgraph "Dataset Layer"
        SFT_DS["SFTDataset<br/>__getitem__"]
        PACKED_DS["PackedDataset<br/>(Optional)"]
    end
    
    subgraph "DataLoader Layer"
        COLLATE["Collate Function<br/>padded_collate_sft<br/>padded_collate_dpo"]
        DATALOADER["DataLoader<br/>Batches for Recipe"]
    end
    
    YAML --> BUILDER
    CLI --> BUILDER
    BUILDER --> SOURCE
    
    BUILDER --> MSG_TRANSFORM
    MSG_TRANSFORM --> SFT_DS
    TOKENIZER --> SFT_DS
    
    SOURCE --> SFT_DS
    SFT_DS --> PACKED_DS
    PACKED_DS --> COLLATE
    SFT_DS --> COLLATE
    COLLATE --> DATALOADER
```

**Dataset Flow:**
1. **Configuration**: Specifies the builder (e.g., `chat_dataset`) and parameters [torchtune/datasets/_chat.py:141-150]().
2. **Builder**: Loads data via `load_dataset` and initializes a message transform like `ShareGPTToMessages` [torchtune/datasets/_chat.py:158-163]().
3. **Transformation**: `SFTDataset` uses the transform to turn raw rows into `Message` objects [torchtune/datasets/_sft.py:46]().
4. **Tokenization**: The `ModelTokenizer` converts these messages into token IDs [torchtune/datasets/_chat.py:72]().
5. **Collation**: Functions like `padded_collate_sft` handle padding to the maximum sequence length in the batch [torchtune/data/_collate.py:84]().

Sources: [torchtune/datasets/_chat.py:15-59](), [torchtune/datasets/_instruct.py:15-26](), [torchtune/data/_collate.py:7-14]()

## Dataset Builders

Dataset builders are factory functions that instantiate dataset objects. They handle loading data from various sources and applying the appropriate transformations.

### Common Dataset Builders

| Builder | Purpose | Key Parameters |
|---------|---------|----------------|
| `chat_dataset` | Multi-turn conversations | `conversation_column`, `conversation_style` [torchtune/datasets/_chat.py:15]() |
| `instruct_dataset` | Instruction-following data | `column_map`, `train_on_input` [torchtune/datasets/_instruct.py:15]() |
| `alpaca_dataset` | Alpaca-style prompt format | `source`, `train_on_input` [torchtune/datasets/_alpaca.py:18]() |
| `slimorca_dataset` | SlimOrca-style conversations | `new_system_prompt`, `packed` [torchtune/datasets/_slimorca.py:16]() |
| `samsum_dataset` | Summarization tasks | `SummarizeTemplate` recommended [torchtune/datasets/_samsum.py:16]() |

### Message Transform Logic
```mermaid
graph LR
    subgraph "Raw Data Row"
        RAW["{'input': '...', 'output': '...'}"]
    end
    
    subgraph "Message Transform Entity"
        TRANSFORM["InputOutputToMessages"]
    end
    
    subgraph "Internal State"
        MSG_LIST["List[Message]"]
        USER_MSG["Message(role='user')"]
        ASST_MSG["Message(role='assistant')"]
    end
    
    RAW --> TRANSFORM
    TRANSFORM --> USER_MSG
    TRANSFORM --> ASST_MSG
    USER_MSG --> MSG_LIST
    ASST_MSG --> MSG_LIST
```

**Builder Responsibilities:**
- Load raw data using `datasets.load_dataset()`.
- Apply `Message` transforms (e.g., `AlpacaToMessages`) to convert data to a standard list of `Message` objects [torchtune/datasets/_alpaca.py:78-80]().
- Handle **Packing**: If `packed=True`, the builder wraps the dataset in a `PackedDataset` for training efficiency [torchtune/datasets/_instruct.py:149-154]().

Sources: [torchtune/datasets/_chat.py:152-154](), [torchtune/datasets/_instruct.py:134-155](), [torchtune/data/_messages.py:152-170]()

## Dataset Configuration

Datasets are configured declaratively in YAML files using the `_component_` pattern.

### Single Dataset Configuration
```yaml
dataset:
  _component_: torchtune.datasets.chat_dataset
  source: json
  data_files: my_dataset.json
  conversation_column: conversations
  conversation_style: sharegpt
  train_on_input: False
  packed: False
  split: train
```
Sources: [torchtune/datasets/_chat.py:141-150]()

### Common Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `source` | Path to HF repo or local file type (json, csv) [torchtune/datasets/_chat.py:73](). |
| `train_on_input` | Whether the model is trained on the prompt. If False, prompt tokens are replaced with -100 [torchtune/datasets/_chat.py:64-69](). |
| `packed` | Whether to pack multiple samples into `max_seq_len` to reduce padding [torchtune/datasets/_chat.py:85](). |
| `new_system_prompt` | Optional string to prepend as a system message [torchtune/datasets/_chat.py:83](). |

Sources: [torchtune/datasets/_chat.py:71-92]()

## Data Processing Utilities

torchtune provides several utilities for manipulating data during the transformation phase:

- **Truncation**: `truncate()` can trim tokens from the "left" or "right" and optionally append an `eos_id` [torchtune/data/_utils.py:25-48]().
- **Image Loading**: `load_image()` handles loading images from local paths or remote URLs into `torch.Tensor` format [torchtune/data/_utils.py:66-92]().
- **Content Formatting**: `format_content_with_images()` splits raw text by tags (e.g., `<|image|>`) to interleave text and image dictionaries for multimodal `Message` objects [torchtune/data/_utils.py:113-157]().
- **Masking**: `mask_messages()` is used to apply labels masking based on the `Message.masked` attribute [torchtune/data/_messages.py:20]().

Sources: [torchtune/data/_utils.py:25-173](), [torchtune/data/_messages.py:16-26]()

## Collation and Batching

The collation layer is responsible for turning a list of samples into a batch tensor.

- **`padded_collate_sft`**: Standard collator for Supervised Fine-Tuning. Pads `tokens` and `labels` to the longest sequence in the batch [torchtune/data/_collate.py:84]().
- **`padded_collate_dpo`**: Specialized for preference datasets, handling chosen and rejected pairs [torchtune/data/_collate.py:10]().
- **`padded_collate_tiled_images_and_mask`**: Used for multimodal models (like Llama 3.2 Vision) to handle tiled image tensors and their corresponding masks [torchtune/data/_collate.py:13]().

Sources: [torchtune/data/_collate.py:7-14](), [torchtune/data/__init__.py:7-14]()

## Child Pages

For detailed deep-dives into specific dataset categories, refer to the following:

- **[Chat Datasets and Templates](#8.1)**: Detailed guide on `Message`, `Role`, and formatting conversations for specific models.
- **[Custom Datasets](#8.2)**: How to implement your own dataset builders and integrate custom data formats.
- **[Multimodal Datasets](#8.3)**: Handling images, tiling, and vision-language specific transforms.

---

