<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/Few-NERD · page 3 Data Management · fetched 2026-11-22 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util/data_loader.py](util/data_loader.py)
- [util/fewshotsampler.py](util/fewshotsampler.py)

</details>



This document covers the data processing pipeline in the Few-NERD system, from raw text files to model-ready batches for few-shot Named Entity Recognition training. The system handles both pre-sampled episodes (structured JSON files) and dynamic episode generation for N-way K-shot learning scenarios.

For detailed information about specific aspects of data management, see [Data Loading and Processing](#3.1) and [Few-shot Episode Sampling](#3.2).

## Overview

The data management system processes Named Entity Recognition data through a multi-stage pipeline that transforms raw text files into episode-based training batches. The system supports two primary modes:

1. **Pre-sampled Episodes**: Loading structured episodes from JSON files containing support and query sets
2. **Dynamic Sampling**: Real-time generation of N-way K-shot episodes from raw training data

The pipeline handles tokenization, label alignment, sequence truncation, and batch collation to prepare data for BERT-based models.

## Data Processing Pipeline

The following diagram illustrates the complete data processing flow from raw files to model-ready batches:

```mermaid
flowchart TD
    subgraph "Raw Data Sources"
        RAW_FILES["Raw Text Files<br/>word\ttag format"]
        JSON_FILES["Pre-sampled Episodes<br/>JSON format"]
    end
    
    subgraph "Data Parsing & Sample Creation"
        SAMPLE_CLASS["Sample Class<br/>word/tag parsing"]
        EPISODE_LOADER["Episode Loader<br/>JSON parsing"]
    end
    
    subgraph "Dataset Classes"
        RANDOM_DATASET["FewShotNERDatasetWithRandomSampling<br/>Dynamic episode generation"]
        PRESAMPLED_DATASET["FewShotNERDataset<br/>Pre-sampled episodes"]
    end
    
    subgraph "Episode Generation"
        FEWSHOT_SAMPLER["FewshotSampler<br/>N-way K-shot sampling"]
        TARGET_CLASSES["Target Classes<br/>Random selection"]
        SUPPORT_QUERY["Support/Query Sets<br/>Episode structure"]
    end
    
    subgraph "Tokenization & Processing"
        TOKENIZER["BERT Tokenizer<br/>Word piece tokenization"]
        LABEL_ALIGNMENT["Label Alignment<br/>Token-level labels"]
        SEQUENCE_CHUNKING["Sequence Chunking<br/>Max length handling"]
    end
    
    subgraph "Batch Preparation"
        COLLATE_FN["collate_fn<br/>Batch collation"]
        TENSOR_CONVERSION["Tensor Conversion<br/>PyTorch tensors"]
        FINAL_BATCH["Final Batch<br/>Support/Query structure"]
    end
    
    RAW_FILES --> SAMPLE_CLASS
    JSON_FILES --> EPISODE_LOADER
    
    SAMPLE_CLASS --> RANDOM_DATASET
    EPISODE_LOADER --> PRESAMPLED_DATASET
    
    RANDOM_DATASET --> FEWSHOT_SAMPLER
    FEWSHOT_SAMPLER --> TARGET_CLASSES
    TARGET_CLASSES --> SUPPORT_QUERY
    
    RANDOM_DATASET --> TOKENIZER
    PRESAMPLED_DATASET --> TOKENIZER
    SUPPORT_QUERY --> TOKENIZER
    
    TOKENIZER --> LABEL_ALIGNMENT
    LABEL_ALIGNMENT --> SEQUENCE_CHUNKING
    SEQUENCE_CHUNKING --> COLLATE_FN
    COLLATE_FN --> TENSOR_CONVERSION
    TENSOR_CONVERSION --> FINAL_BATCH
```

Sources: [util/data_loader.py:1-325](), [util/fewshotsampler.py:1-124]()

## Core Components

### Sample Representation

The `Sample` class serves as the fundamental unit for representing individual training instances:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `Sample` | Encapsulates word-tag pairs from raw text | [util/data_loader.py:15-61]() |
| `FewshotSampleBase` | Abstract base class for sample types | [util/fewshotsampler.py:2-16]() |

The `Sample` class provides key functionality:
- Parsing tab-separated word-tag pairs
- Normalizing tags by removing BIO prefixes
- Counting entity occurrences per class
- Validating samples against target class sets

### Dataset Classes

Two primary dataset classes handle different data loading scenarios:

```mermaid
classDiagram
    class FewShotNERDatasetWithRandomSampling {
        -samples: List[Sample]
        -classes: List[str]
        -sampler: FewshotSampler
        -tokenizer: BertTokenizer
        +__init__(filepath, tokenizer, N, K, Q, max_length)
        +__getitem__(index) support_set, query_set
        +__len__() 100000
    }
    
    class FewShotNERDataset {
        -samples: List[dict]
        -tokenizer: BertTokenizer
        +__init__(filepath, tokenizer, max_length)
        +__getitem__(index) support_set, query_set
        +__len__() len(samples)
    }
    
    class Sample {
        -words: List[str]
        -tags: List[str]
        -normalized_tags: List[str]
        -class_count: Dict[str, int]
        +get_class_count() Dict[str, int]
        +get_tag_class() List[str]
        +valid(target_classes) bool
    }
    
    class FewshotSampler {
        -N: int
        -K: int
        -Q: int
        -samples: List[Sample]
        -classes: List[str]
        +__next__() target_classes, support_idx, query_idx
    }
    
    FewShotNERDatasetWithRandomSampling --> Sample
    FewShotNERDatasetWithRandomSampling --> FewshotSampler
    FewshotSampler --> Sample
    FewShotNERDataset --> "JSON Episodes"
```

Sources: [util/data_loader.py:63-217](), [util/data_loader.py:218-291](), [util/fewshotsampler.py:18-124]()

### Episode Generation

The `FewshotSampler` implements the core N-way K-shot episode generation logic:

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `N` | Number of entity classes per episode | Controls episode diversity |
| `K` | Support examples per class | Defines few-shot constraint |
| `Q` | Query examples per class | Sets evaluation instances |

The sampling process follows these steps:
1. Random selection of N target classes from available classes
2. Greedy search for K support examples per class
3. Greedy search for Q query examples per class (disjoint from support)
4. Validation of sample compatibility with target classes

### Tokenization and Batch Processing

The system handles BERT tokenization with careful label alignment:

```mermaid
sequenceDiagram
    participant Sample as "Sample Instance"
    participant Tokenizer as "BERT Tokenizer"
    participant Aligner as "Label Aligner"
    participant Chunker as "Sequence Chunker"
    participant Collator as "Batch Collator"
    
    Sample->>Tokenizer: words = ["John", "works", "at", "Microsoft"]
    Tokenizer->>Aligner: tokens = ["John", "works", "at", "Micro", "##soft"]
    Aligner->>Aligner: Align labels to subword tokens
    Note over Aligner: First subword gets real label<br/>Subsequent subwords get ignore_label_id
    Aligner->>Chunker: tokens + aligned labels
    Chunker->>Chunker: Split sequences > max_length-2
    Chunker->>Collator: Add [CLS] and [SEP] tokens
    Collator->>Collator: Create attention masks
    Collator->>Collator: Convert to tensors
```

Sources: [util/data_loader.py:118-172](), [util/data_loader.py:242-252]()

## Data Loading Interface

The `get_loader` function provides a unified interface for creating PyTorch DataLoaders:

```python
def get_loader(filepath, tokenizer, N, K, Q, batch_size, max_length, 
               num_workers=8, collate_fn=collate_fn, ignore_index=-1, 
               use_sampled_data=True)
```

The function automatically selects the appropriate dataset class based on the `use_sampled_data` parameter:
- `True`: Uses `FewShotNERDataset` for pre-sampled episodes
- `False`: Uses `FewShotNERDatasetWithRandomSampling` for dynamic sampling

## Batch Structure

The final batch structure contains both support and query sets with the following components:

| Field | Type | Description |
|-------|------|-------------|
| `word` | `torch.Tensor` | Tokenized word indices |
| `mask` | `torch.Tensor` | BERT attention masks |
| `text_mask` | `torch.Tensor` | Masks for real text tokens |
| `label` | `List[torch.Tensor]` | NER labels per sequence |
| `sentence_num` | `List[int]` | Number of sentences per batch |
| `label2tag` | `List[Dict]` | Label-to-tag mapping (query only) |

Sources: [util/data_loader.py:294-311](), [util/data_loader.py:313-325]()

---

