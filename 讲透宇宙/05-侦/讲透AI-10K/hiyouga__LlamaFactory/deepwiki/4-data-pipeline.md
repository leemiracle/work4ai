<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 4 Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)
- [tests/data/test_template.py](tests/data/test_template.py)

</details>



## Purpose and Scope

The Data Pipeline is responsible for loading, processing, and preparing training data for all stages of model training (pre-training, supervised fine-tuning, reward modeling, preference learning). It handles data from multiple sources, applies model-specific chat templates, processes multimodal inputs (images, videos, audio), tokenizes text, generates training labels, and batches sequences for efficient training.

For model loading and configuration, see [Model Loading and Configuration](#5). For training system details, see [Training System](#6). For dataset format specifications, see [Dataset Format Reference](#10.2).

## Overview

The data pipeline flows through six major stages:

| Stage | Primary Components | Output |
|-------|-------------------|--------|
| **Dataset Loading** | `get_dataset_list()`, `_load_single_dataset()` | Raw datasets from various sources |
| **Format Alignment** | `align_dataset()` in converter | Standardized format (Alpaca/ShareGPT) |
| **Template Application** | `Template` classes, `ReasoningTemplate` | Formatted conversation strings |
| **Multimodal Processing** | `BasePlugin` and subclasses | Regularized media + placeholder expansion |
| **Tokenization** | Dataset processors (`SupervisedDatasetProcessor`, etc.) | Token IDs + labels |
| **Batching** | `MultiModalDataCollatorForSeq2Seq` | Training batches with attention masks |

**Sources:** [src/llamafactory/data/loader.py:276-337](), [src/llamafactory/data/loader.py:51-162]()

## Pipeline Architecture

```mermaid
flowchart TB
    subgraph Sources["Data Sources"]
        HF["Hugging Face Hub<br/>(hf_hub)"]
        MS["ModelScope Hub<br/>(ms_hub)"]
        OM["OpenMind Hub<br/>(om_hub)"]
        Local["Local Files<br/>(file)"]
        Script["Loading Scripts<br/>(script)"]
        Cloud["Cloud Storage<br/>(cloud_file)"]
    end
    
    subgraph Loading["Dataset Loading Stage"]
        Parser["get_dataset_list()<br/>DatasetAttr"]
        Loader["_load_single_dataset()"]
        Align["align_dataset()"]
    end
    
    subgraph Template["Template Application Stage"]
        GetTemplate["get_template_and_fix_tokenizer()"]
        TemplateObj["Template / ReasoningTemplate"]
        MMPlug["BasePlugin<br/>mm_plugin.process_messages()"]
    end
    
    subgraph Processing["Tokenization Stage"]
        ProcSelect["_get_dataset_processor()"]
        PreProc["PretrainDatasetProcessor"]
        SFTProc["SupervisedDatasetProcessor"]
        PackedProc["PackedSupervisedDatasetProcessor"]
        PairProc["PairwiseDatasetProcessor"]
        FeedProc["FeedbackDatasetProcessor"]
    end
    
    subgraph Batching["Batching Stage"]
        Collator["MultiModalDataCollatorForSeq2Seq"]
        MMInputs["mm_plugin.get_mm_inputs()"]
    end
    
    HF --> Loader
    MS --> Loader
    OM --> Loader
    Local --> Loader
    Script --> Loader
    Cloud --> Loader
    
    Parser --> Loader
    Loader --> Align
    
    Align --> GetTemplate
    GetTemplate --> TemplateObj
    TemplateObj --> MMPlug
    
    MMPlug --> ProcSelect
    ProcSelect --> PreProc
    ProcSelect --> SFTProc
    ProcSelect --> PackedProc
    ProcSelect --> PairProc
    ProcSelect --> FeedProc
    
    PreProc --> Collator
    SFTProc --> Collator
    PackedProc --> Collator
    PairProc --> Collator
    FeedProc --> Collator
    
    Collator --> MMInputs
```

**Sources:** [src/llamafactory/data/loader.py:51-162](), [src/llamafactory/data/loader.py:276-337](), [src/llamafactory/data/processor/supervised.py:51-146]()

## Dataset Loading and Sources

### Source Routing

The pipeline supports multiple data source types, configured via `dataset_info.json` and parsed into `DatasetAttr` objects.

```mermaid
flowchart LR
    Config["dataset_info.json<br/>DatasetAttr"]
    
    Config --> CheckHF{"hf_hub_url?"}
    Config --> CheckMS{"ms_hub_url?"}
    Config --> CheckOM{"om_hub_url?"}
    Config --> CheckScript{"script_url?"}
    Config --> CheckCloud{"cloud_file_name?"}
    Config --> File["file_name"]
    
    CheckHF -->|Yes| HFLoad["load_dataset(path=hf_url)"]
    CheckMS -->|Yes| MSLoad["MsDataset.load()"]
    CheckOM -->|Yes| OMLoad["OmDataset.load_dataset()"]
    CheckScript -->|Yes| ScriptLoad["load_dataset(path=script)"]
    CheckCloud -->|Yes| CloudLoad["read_cloud_json()"]
    File --> FileLoad["load_dataset(data_files)"]
    
    HFLoad --> Dataset["Dataset/IterableDataset"]
    MSLoad --> Dataset
    OMLoad --> Dataset
    ScriptLoad --> Dataset
    CloudLoad --> Dataset
    FileLoad --> Dataset
```

**Sources:** [src/llamafactory/data/parser.py:93-149](), [src/llamafactory/data/loader.py:51-162](), [src/llamafactory/data/data_utils.py:183-196]()

### DatasetAttr Configuration

The `DatasetAttr` class stores all dataset metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `load_from` | Literal | Source type: `hf_hub`, `ms_hub`, `om_hub`, `script`, `file`, `cloud_file` |
| `dataset_name` | str | Repository ID, file path, or cloud URL |
| `formatting` | Literal | Data format: `alpaca`, `sharegpt`, `openai` |
| `ranking` | bool | Whether dataset is for preference learning (DPO/RM) |
| `num_samples` | int \| None | Specific number of samples to extract |

**Sources:** [src/llamafactory/data/parser.py:26-91](), [data/README.md:7-44]()

### Loading Process

The `_load_single_dataset()` function implements the loading workflow:

1. **Parse configuration**: Extract metadata from `dataset_info.json` via `get_dataset_list()` [src/llamafactory/data/parser.py:93-149]().
2. **Load dataset**: Call appropriate loading function (e.g., `load_dataset` for HF, `MsDataset.load` for ModelScope) [src/llamafactory/data/loader.py:93-141]().
3. **Cloud Support**: Supports S3/GCS via `read_cloud_json()` and `fsspec` [src/llamafactory/data/data_utils.py:158-196]().
4. **Sampling**: If `num_samples` is specified, uses `np.random.permutation` to select indices [src/llamafactory/data/loader.py:145-155]().
5. **Align format**: Call `align_dataset()` to convert raw columns to standard internal keys [src/llamafactory/data/loader.py:161]().

For details, see [Dataset Loading and Sources](#4.1).

## Template System

The template system formats raw conversations into model-specific prompt formats.

### Template Components

A `Template` object (or `ReasoningTemplate` for thinking models) contains logic for different roles and special token handling [src/llamafactory/data/template.py:40-58]().

| Component | Purpose |
|-----------|---------|
| `encode_oneturn` | Encodes a single turn of conversation [tests/data/test_template.py:95-106]() |
| `encode_multiturn` | Encodes multiple turns of conversation [tests/data/test_template.py:110-127]() |
| `efficient_eos` | Optimization to handle EOS tokens without redundant padding [src/llamafactory/data/processor/supervised.py:102-105]() |

### Reasoning and Thinking Mode

For reasoning models (e.g., Qwen3, DeepSeek-R1), the `ReasoningTemplate` manages chain-of-thought (CoT) content.
- **Slow Thinking**: `enable_thinking=True` adds empty CoT to model responses for loss computation [tests/data/test_template.py:133-153]().
- **Fast Thinking**: `enable_thinking=False` adds CoT to user prompts (ignored in loss) [tests/data/test_template.py:158-175]().
- **Preservation**: `preserve_thinking` controls whether thinking content is kept in history turns [src/llamafactory/data/processor/supervised.py:66]().

For details, see [Dataset Formats and Templates](#4.2).

## Multimodal Processing

The multimodal plugin system (`MMPlugin`) handles images, videos, and audio inputs.

### Plugin Interface

Model-specific plugins implement specialized logic for media processing.

1. **Message Processing**: `process_messages()` expands media tags (e.g., `<image>`) into the correct number of patch tokens [src/llamafactory/data/processor/supervised.py:62]().
2. **Token ID Processing**: `process_token_ids()` adjusts labels and input IDs after tokenization [src/llamafactory/data/processor/supervised.py:63-65]().
3. **Input Generation**: Prepares the final tensors (e.g., `pixel_values`) for the model forward pass.

For details, see [Multimodal Data Processing](#4.3).

## Data Collation and Batching

### Dataset Processors

Processors like `SupervisedDatasetProcessor` handle the transition from text/media to tokenized features.
- **Multiturn Encoding**: `encode_multiturn()` processes conversation history, applying `mask_history` if configured [src/llamafactory/data/processor/supervised.py:67-100]().
- **Sequence Packing**: `PackedSupervisedDatasetProcessor` uses a `greedy_knapsack` algorithm to pack multiple short examples into a single `cutoff_len` sequence [src/llamafactory/data/processor/supervised.py:146-162]().

### Data Collators

The `MultiModalDataCollatorForSeq2Seq` and its subclasses handle batch preparation.
- **Padding and Masking**: Handles sequence padding and creates attention masks.
- **Multimodal Inputs**: Aggregates media tensors into batches for the model.

For details, see [Data Collation and Batching](#4.4).

## Key Configuration Parameters

### DataArguments

The configuration for the pipeline is defined in `DataArguments` [src/llamafactory/hparams/data_args.py:23-145]().

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dataset` | `None` | Comma-separated list of dataset names from `dataset_info.json` [src/llamafactory/hparams/data_args.py:30-33](). |
| `cutoff_len` | `2048` | Maximum sequence length for tokenization [src/llamafactory/hparams/data_args.py:46-49](). |
| `packing` | `None` | Enable sequence packing for higher throughput [src/llamafactory/hparams/data_args.py:108-111](). |
| `streaming` | `False` | Load datasets via streaming (useful for massive datasets) [src/llamafactory/hparams/data_args.py:58-61](). |
| `mix_strategy` | `"concat"` | How to merge multiple datasets (`concat` or `interleave`) [src/llamafactory/hparams/data_args.py:66-71](). |
| `enable_thinking`| `True` | Whether to enable thinking mode for reasoning models [src/llamafactory/hparams/data_args.py:124-127](). |

**Sources:** [src/llamafactory/hparams/data_args.py:23-145](), [src/llamafactory/data/data_utils.py:51-82]()

---

