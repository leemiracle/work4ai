<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 2 Data Processing · fetched 2026-11-28 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llmfoundry/callbacks/run_timeout_callback.py](llmfoundry/callbacks/run_timeout_callback.py)
- [llmfoundry/command_utils/data_prep/convert_text_to_mds.py](llmfoundry/command_utils/data_prep/convert_text_to_mds.py)
- [llmfoundry/data/__init__.py](llmfoundry/data/__init__.py)
- [llmfoundry/data/contrastive_pairs/dataloader.py](llmfoundry/data/contrastive_pairs/dataloader.py)
- [llmfoundry/data/data.py](llmfoundry/data/data.py)
- [llmfoundry/data/dataloader.py](llmfoundry/data/dataloader.py)
- [llmfoundry/data/text_data.py](llmfoundry/data/text_data.py)
- [llmfoundry/utils/data_prep_utils.py](llmfoundry/utils/data_prep_utils.py)
- [scripts/data_prep/README.md](scripts/data_prep/README.md)
- [scripts/data_prep/convert_dataset_hf.py](scripts/data_prep/convert_dataset_hf.py)
- [scripts/data_prep/convert_dataset_json.py](scripts/data_prep/convert_dataset_json.py)
- [scripts/data_prep/convert_delta_to_json.py](scripts/data_prep/convert_delta_to_json.py)
- [scripts/data_prep/convert_text_to_mds.py](scripts/data_prep/convert_text_to_mds.py)
- [tests/a_scripts/data_prep/test_convert_text_to_mds.py](tests/a_scripts/data_prep/test_convert_text_to_mds.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)

</details>



## Purpose and Scope

This document covers the data processing pipeline in LLM Foundry, from raw data sources through conversion, formatting, and validation to training-ready datasets. This includes both pretraining data (continuous text) and finetuning data (prompt-response or chat format).

For information about dataloaders, streaming mechanisms, and batch construction, see [Dataloaders and Streaming](#2.3). For data packing optimization, see [Data Packing and Optimization](#2.4). For the actual conversion scripts and commands, see [Data Preparation and Conversion](#2.1).

---

## Overview: Data Processing Architecture

The data processing system in LLM Foundry handles two primary data types:

1. **Pretraining Data**: Continuous text tokenized and concatenated into fixed-length sequences.
2. **Finetuning Data**: Structured prompt-response pairs or multi-turn conversations.
3. **Contrastive Data**: Pairs or groups of queries and responses for contrastive training [llmfoundry/data/contrastive_pairs/dataloader.py:5-28]().

Both data types are typically converted to MosaicML's StreamingDataset (MDS) format for efficient distributed training.

```mermaid
graph TB
    subgraph Sources["Data Sources"]
        HF["HuggingFace Hub"]
        Delta["Databricks Delta Tables"]
        Cloud["Cloud Storage<br/>(S3, OCI, Azure)"]
        Local["Local Files<br/>(JSONL, TXT, Parquet)"]
    end
    
    subgraph Conversion["Conversion Layer"]
        ConvHF["convert_dataset_hf.py<br/>Tokenizes & Concatenates"]
        ConvDelta["convert_delta_to_json.py<br/>Delta → JSONL"]
        ConvText["convert_text_to_mds.py<br/>Text → MDS"]
        ConvFT["convert_finetuning_dataset.py<br/>Format & Tokenize"]
    end
    
    subgraph Storage["MDS Format Storage"]
        MDS["StreamingDataset Shards<br/>.mds files"]
    end
    
    subgraph Datasets["Dataset Classes"]
        TextDS["StreamingTextDataset<br/>Pretraining"]
        FineTuneDS["StreamingFinetuningDataset<br/>Instruction Tuning"]
        PairDS["StreamingPairsDataset<br/>Contrastive"]
    end
    
    subgraph Processing["Preprocessing & Validation"]
        TaskReg["DatasetConstructor<br/>Task Registry"]
        Tokenize["tokenize_formatted_example"]
        Concat["ConcatTokensFromFilesDataset"]
    end
    
    HF --> ConvHF
    HF --> ConvFT
    Delta --> ConvDelta
    Cloud --> MDS
    Local --> ConvText
    Local --> ConvFT
    
    ConvHF --> MDS
    ConvDelta --> Local
    ConvText --> MDS
    ConvFT --> MDS
    
    MDS --> TextDS
    MDS --> FineTuneDS
    MDS --> PairDS
    
    TaskReg --> FineTuneDS
    Tokenize --> FineTuneDS
    Concat --> ConvText
```

**Sources:** [llmfoundry/data/text_data.py:38-110](), [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-118](), [llmfoundry/data/contrastive_pairs/dataloader.py:62-90](), [scripts/data_prep/convert_delta_to_json.py:1-92]()

---

## Data Sources and Formats

LLM Foundry supports multiple data source types:

### Supported Source Formats

| Source Type | Format | Use Case | Conversion Tool |
|------------|--------|----------|-----------------|
| HuggingFace Datasets | Arrow/Parquet | Pretraining, Finetuning | `convert_dataset_hf.py` |
| Databricks Delta Tables | Delta Lake | Enterprise data | `convert_delta_to_json.py` |
| Raw Text | `.txt` files | Custom pretraining | `convert_text_to_mds.py` |
| Local Files | JSONL, CSV, Parquet | Local development | `convert_dataset_json.py` |

**File Processing**: For raw text, the `ConcatTokensFromFilesDataset` reads files in 1MB chunks to avoid memory issues while tokenizing [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:75-77]().

**Sources:** [scripts/data_prep/README.md:7-53](), [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-118](), [scripts/data_prep/convert_delta_to_json.py:1-92]()

---

## Dataset Types and Classes

### StreamingTextDataset (Pretraining)

The `StreamingTextDataset` is a generic text dataset class using MosaicML's `StreamingDataset` [llmfoundry/data/text_data.py:38-39](). It handles on-the-fly tokenization of text samples or reading pre-tokenized binary data.

**Key Features:**
- **On-the-fly Tokenization**: Uses a HuggingFace tokenizer to process raw text fields [llmfoundry/data/text_data.py:42-43]().
- **Legacy Support**: Handles datasets written directly as bytes using `token_encoding_type` [llmfoundry/data/text_data.py:45-47]().
- **Multi-Stream**: Supports multiple `Stream` objects for upsampling or downsampling different data sources [llmfoundry/data/text_data.py:48-50]().

**Sources:** [llmfoundry/data/text_data.py:38-110]()

### StreamingPairsDataset (Contrastive Training)

Used for training models on pairs of queries and responses (e.g., embedding models or reward models) [llmfoundry/data/contrastive_pairs/dataloader.py:3-6]().

```mermaid
graph LR
    Sample["Sample"]
    TypeCheck["_get_contrastive_sample_type"]
    
    OneQueryOne["one_query_one_response<br/>(text_a, text_b)"]
    OneQueryMulti["one_query_multiple_responses<br/>(query, positive, negatives)"]
    
    Tokenize["_tokenize()"]
    
    Sample --> TypeCheck
    TypeCheck --> OneQueryOne
    TypeCheck --> OneQueryMulti
    OneQueryOne --> Tokenize
    OneQueryMulti --> Tokenize
```

**Key Features:**
- Supports query-response pairs (`text_a`, `text_b`) or query with multiple hard negatives [llmfoundry/data/contrastive_pairs/dataloader.py:49-52]().
- Handles prepending text to queries or passages and appending EOS tokens [llmfoundry/data/contrastive_pairs/dataloader.py:69-72]().
- Can shuffle and limit the number of hard negatives via `max_hard_negatives` [llmfoundry/data/contrastive_pairs/dataloader.py:66-68]().

**Sources:** [llmfoundry/data/contrastive_pairs/dataloader.py:31-162]()

---

## Data Conversion and Preparation

### Text to MDS Conversion

The `convert_text_to_mds.py` script provides a high-performance way to convert local or remote text files into MDS shards.

**Processing Pipeline:**
1. **Discovery**: `get_object_names` finds `.txt` files in local or remote (S3, OCI, etc.) folders [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:120-148]().
2. **Parallelization**: Tasks are split into groups for multi-process execution [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:150-201]().
3. **Tokenization**: `ConcatTokensFromFilesDataset` tokenizes text, prepending `bos_text` and appending `eos_text` [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-62]().
4. **Writing**: `MDSWriter` creates shards in temporary subdirectories [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:236-250]().
5. **Merging**: `merge_shard_groups` renames shards and creates a unified `index.json` [llmfoundry/utils/data_prep_utils.py:37-82]().

**Sources:** [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:1-250](), [llmfoundry/utils/data_prep_utils.py:37-82]()

### Delta Table to JSONL

For enterprise data residing in Databricks, `convert_delta_to_json.py` facilitates downloading Delta tables to local JSONL files for further conversion [scripts/data_prep/convert_delta_to_json.py:21-25]().

**Key Arguments:**
- `--delta_table_name`: Full UC path (`catalog.schema.table`) [scripts/data_prep/convert_delta_to_json.py:27-31]().
- `--batch_size`: Controls row chunks to avoid OOM during transmission [scripts/data_prep/convert_delta_to_json.py:45-50]().
- `--use_serverless`: Option to use Databricks serverless compute [scripts/data_prep/convert_delta_to_json.py:66-72]().

**Sources:** [scripts/data_prep/convert_delta_to_json.py:1-92]()

---

## Dataloader Construction

The `build_dataloader` function serves as the central entry point for creating data specifications from configuration [llmfoundry/data/dataloader.py:18-22]().

```mermaid
graph TD
    Config["YAML Config"]
    Registry["llmfoundry.registry.dataloaders"]
    
    Build["build_dataloader()"]
    
    Text["build_text_dataloader"]
    FT["build_finetuning_dataloader"]
    Pairs["build_pairs_dataloader"]
    
    Config --> Build
    Build --> Registry
    Registry --> Text
    Registry --> FT
    Registry --> Pairs
```

**Registry Mappings:**
- `text`: `build_text_dataloader` [llmfoundry/data/__init__.py:40]()
- `finetuning`: `build_finetuning_dataloader` [llmfoundry/data/__init__.py:41]()
- `contrastive_pairs`: `build_pairs_dataloader` [llmfoundry/data/__init__.py:42]()

**Sources:** [llmfoundry/data/dataloader.py:18-45](), [llmfoundry/data/__init__.py:1-51]()

---

## Summary: Core Components Reference

| Component | Purpose | Key File |
|-----------|---------|----------|
| `StreamingTextDataset` | Generic text streaming dataset | [llmfoundry/data/text_data.py:38-110]() |
| `StreamingPairsDataset` | Contrastive training dataset | [llmfoundry/data/contrastive_pairs/dataloader.py:62-90]() |
| `ConcatTokensFromFilesDataset` | Tokenizes and concatenates raw files | [llmfoundry/command_utils/data_prep/convert_text_to_mds.py:44-118]() |
| `merge_shard_groups` | Merges parallel MDS output | [llmfoundry/utils/data_prep_utils.py:37-82]() |
| `build_dataloader` | Registry-based dataloader builder | [llmfoundry/data/dataloader.py:18-45]() |
| `convert_dataset_hf.py` | HF to MDS conversion script | [scripts/data_prep/convert_dataset_hf.py:1-64]() |

**Sources:** All files listed in table above.

---

