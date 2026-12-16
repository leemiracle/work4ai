<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNRE · page 5 Data Handling · fetched 2026-11-19 -->

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opennre/framework/__init__.py](opennre/framework/__init__.py)
- [opennre/framework/bag_re.py](opennre/framework/bag_re.py)
- [opennre/framework/data_loader.py](opennre/framework/data_loader.py)
- [opennre/model/base_model.py](opennre/model/base_model.py)
- [opennre/tokenization/utils.py](opennre/tokenization/utils.py)

</details>



## Purpose and Scope

This document details the data handling mechanisms in OpenNRE, covering dataset classes, data loaders, and text processing utilities. It explains how relation extraction data is loaded, processed, and batched for both training and inference. For information about model architecture, see [System Architecture](#2).

## Data Format Overview

OpenNRE supports three primary types of relation extraction settings, each with its own data format requirements:

```mermaid
graph TD
    Data["Data Formats"] --> SentenceRE["Sentence-level RE"]
    Data --> BagRE["Bag-level RE"]
    Data --> MultiLabelRE["Multi-label RE"]
    
    subgraph "Input Format Examples"
        SentenceRE --> SentenceExample["JSON Object:
        {
          'text': 'sentence content',
          'h': {'id': 'head_id', 'pos': [start, end]},
          't': {'id': 'tail_id', 'pos': [start, end]},
          'relation': 'relation_type'
        }"]
        
        BagRE --> BagExample["Multiple sentences with same entity pair
        grouped as a 'bag'"]
        
        MultiLabelRE --> MultiLabelExample["One sentence with multiple
        possible relations"]
    end
```

Sources: [opennre/framework/data_loader.py:7-57](), [opennre/framework/data_loader.py:116-310](), [opennre/framework/data_loader.py:329-446]()

## Dataset Classes

OpenNRE implements three main dataset classes that inherit from PyTorch's `data.Dataset`:

```mermaid
classDiagram
    class PyTorch_Dataset {
        <<PyTorch>>
        +__len__()
        +__getitem__()
    }
    
    class SentenceREDataset {
        -path: string
        -tokenizer: function
        -rel2id: dict
        -kwargs: dict
        -data: list
        +__init__(path, rel2id, tokenizer, kwargs)
        +__len__()
        +__getitem__(index)
        +collate_fn(data) static
        +eval(pred_result, use_name)
    }
    
    class BagREDataset {
        -tokenizer: function
        -rel2id: dict
        -entpair_as_bag: bool
        -bag_size: int
        -data: list
        -bag_scope: list
        -name2id: dict
        -bag_name: list
        +__init__(path, rel2id, tokenizer, entpair_as_bag, bag_size, mode)
        +__len__()
        +__getitem__(index)
        +collate_fn(data) static
        +collate_bag_size_fn(data) static
        +eval(pred_result, threshold)
    }
    
    class MultiLabelSentenceREDataset {
        -path: string
        -tokenizer: function
        -rel2id: dict
        -kwargs: dict
        -data: list
        +__init__(path, rel2id, tokenizer, kwargs)
        +__len__()
        +__getitem__(index)
        +collate_fn(data) static
        +eval(pred_score, threshold, use_name)
    }
    
    PyTorch_Dataset <|-- SentenceREDataset
    PyTorch_Dataset <|-- BagREDataset
    PyTorch_Dataset <|-- MultiLabelSentenceREDataset
```

Sources: [opennre/framework/data_loader.py:7-103](), [opennre/framework/data_loader.py:116-310](), [opennre/framework/data_loader.py:329-446]()

### SentenceREDataset

This class handles sentence-level relation extraction data:

1. **Initialization**: Loads data from a file path and stores the tokenizer and relation mapping
2. **Data Access**: Tokenizes each example on-the-fly when accessed
3. **Evaluation**: Calculates performance metrics including accuracy, precision, recall, and F1 score

Example of accessing an item from the dataset:

```python
item = dataset[index]  # Returns [relation_id] + tokenized_sequence
```

Sources: [opennre/framework/data_loader.py:7-103]()

### BagREDataset

This class handles bag-level relation extraction, where multiple sentences describing the same entity pair are grouped into a "bag":

1. **Initialization**: Similar to SentenceREDataset, but adds bag construction
2. **Bag Construction**: Organizes sentences into bags based on entity pairs or relation facts
3. **Bag Size Control**: Optionally samples a fixed number of sentences per bag
4. **Evaluation**: Uses AUC, precision-recall curves, and F1 scores for evaluation

The bag concept is central to distant supervision where multiple sentences may express the same relation.

Sources: [opennre/framework/data_loader.py:116-310]()

### MultiLabelSentenceREDataset

This class handles cases where a sentence can express multiple relations simultaneously:

1. **Initialization**: Similar to SentenceREDataset
2. **Evaluation**: Calculates multi-label classification metrics

Sources: [opennre/framework/data_loader.py:329-446]()

## Data Loaders

OpenNRE provides wrapper functions that create PyTorch DataLoader instances for each dataset type:

```mermaid
graph TD
    subgraph "Data Loader Creation Flow"
        Dataset["Create Dataset Instance"] --> DataLoader["Create PyTorch DataLoader"]
        DataLoader --> Output["Return DataLoader"]
    end
    
    subgraph "Data Loader Types"
        SRE["SentenceRELoader"]
        BRE["BagRELoader"]
        MLSRE["MultiLabelSentenceRELoader"]
    end
    
    subgraph "Required Parameters"
        Path["path: data file path"]
        Rel2id["rel2id: relation mapping"]
        Tokenizer["tokenizer: function"]
        BatchSize["batch_size: int"]
        Shuffle["shuffle: bool"]
    end
    
    SRE --> Dataset
    BRE --> Dataset
    MLSRE --> Dataset
    
    Path --> Dataset
    Rel2id --> Dataset
    Tokenizer --> Dataset
    BatchSize --> DataLoader
    Shuffle --> DataLoader
```

Sources: [opennre/framework/data_loader.py:105-114](), [opennre/framework/data_loader.py:312-326](), [opennre/framework/data_loader.py:448-457]()

### Collation Functions

Each dataset class provides static `collate_fn` methods that convert individual examples into batches:

1. **SentenceREDataset.collate_fn**: Batches labels and tokenized sequences
2. **BagREDataset.collate_fn**: Batches labels, bag names, and tokenized sequences with scope information
3. **BagREDataset.collate_bag_size_fn**: Similar to the above but handles fixed-size bags

Sources: [opennre/framework/data_loader.py:43-51](), [opennre/framework/data_loader.py:207-236](), [opennre/framework/data_loader.py:365-373]()

## Text Processing and Tokenization

OpenNRE includes utilities for text processing:

```mermaid
graph LR
    subgraph "Tokenization Utilities"
        CharFunctions["Character Functions"] --> TextProc["Text Processing"]
        TextProc --> TokenConversion["Token Conversion"]
    end
    
    subgraph "Character Functions"
        IsWhitespace["is_whitespace()"]
        IsControl["is_control()"]
        IsPunctuation["is_punctuation()"]
        IsChineseChar["is_chinese_char()"]
    end
    
    subgraph "Text Processing"
        ConvertUnicode["convert_to_unicode()"]
        CleanText["clean_text()"]
        SplitWhitespace["split_on_whitespace()"]
        SplitPunctuation["split_on_punctuation()"]
        TokenizeChineseChars["tokenize_chinese_chars()"]
        StripAccents["strip_accents()"]
    end
    
    subgraph "Token Conversion"
        LoadVocab["load_vocab()"]
        ConvertByVocab["convert_by_vocab()"]
        TokensToIds["convert_tokens_to_ids()"]
        IdsToTokens["convert_ids_to_tokens()"]
    end
```

Sources: [opennre/tokenization/utils.py:9-232]()

## Data Flow in Training and Inference

The following diagram illustrates how data flows through the OpenNRE system during training and inference:

```mermaid
sequenceDiagram
    participant User as User
    participant Framework as Framework Layer
    participant DataLoader as Data Loader
    participant Dataset as Dataset Class
    participant Tokenizer as Tokenizer
    participant Model as Model Layer
    
    User->>Framework: Initialize framework with paths
    Framework->>DataLoader: Create data loader
    DataLoader->>Dataset: Create dataset
    
    loop For each batch during training
        Framework->>DataLoader: Request batch
        DataLoader->>Dataset: Get items
        Dataset->>Tokenizer: Tokenize items
        Tokenizer->>Dataset: Return tokenized sequences
        Dataset->>DataLoader: Return processed items
        DataLoader->>Framework: Return batch
        Framework->>Model: Forward pass with batch
        Model->>Framework: Return predictions
        Framework->>Framework: Calculate loss & update model
    end
    
    User->>Model: Request inference
    Model->>Tokenizer: Tokenize input
    Tokenizer->>Model: Return tokenized sequence
    Model->>User: Return predictions
```

Sources: [opennre/framework/bag_re.py:100-151](), [opennre/framework/data_loader.py:37-41](), [opennre/framework/data_loader.py:183-205]()

## Custom Integration

The data handling system in OpenNRE is designed to be modular, allowing users to:

1. **Create custom datasets**: By extending the base dataset classes
2. **Use custom tokenizers**: By providing a tokenization function when creating datasets
3. **Process custom data formats**: By implementing appropriate parsing logic

### Dataset Format Requirements

For reference, here's a table showing the expected format for each dataset type:

| Dataset Type | File Format | Example Line |
|--------------|-------------|--------------|
| SentenceRE | JSON lines | `{"text": "Obama was born in Hawaii.", "h": {"id": "Obama", "pos": [0, 5]}, "t": {"id": "Hawaii", "pos": [18, 24]}, "relation": "place_of_birth"}` |
| BagRE | JSON lines | Same as SentenceRE, but multiple entries with same entity pair (`h["id"]`, `t["id"]`) are grouped |
| MultiLabelRE | JSON lines | Same as SentenceRE, but with optional `anno_relation_list` for multiple labels |

Sources: [opennre/framework/data_loader.py:24-31](), [opennre/framework/data_loader.py:137-143](), [opennre/framework/data_loader.py:347-353]()

### Evaluation Methods

Each dataset class provides an `eval` method with these key features:

1. **SentenceREDataset.eval**: Calculates accuracy, micro precision, recall, and F1
2. **BagREDataset.eval**: Calculates AUC, precision-recall curves, and F1 scores
3. **MultiLabelSentenceREDataset.eval**: Calculates multi-label metrics including accuracy, micro/macro precision, recall, and F1

Sources: [opennre/framework/data_loader.py:53-103](), [opennre/framework/data_loader.py:239-310](), [opennre/framework/data_loader.py:375-446]()

---

