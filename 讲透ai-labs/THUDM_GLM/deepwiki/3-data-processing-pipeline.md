<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/GLM · page 3 Data Processing Pipeline · fetched 2026-11-19 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arguments.py](arguments.py)
- [blocklm_utils.py](blocklm_utils.py)
- [configure_data.py](configure_data.py)
- [data_utils/__init__.py](data_utils/__init__.py)
- [data_utils/corpora.py](data_utils/corpora.py)
- [data_utils/datasets.py](data_utils/datasets.py)
- [data_utils/lazy_loader.py](data_utils/lazy_loader.py)
- [data_utils/tokenization.py](data_utils/tokenization.py)
- [data_utils/tokenization_gpt2.py](data_utils/tokenization_gpt2.py)
- [tasks/data_utils.py](tasks/data_utils.py)

</details>



This document provides a comprehensive overview of the data processing pipeline in the GLM (General Language Model) system. It explains how raw text data is loaded, preprocessed, tokenized, and transformed into a format suitable for training and fine-tuning GLM models.

## Overview

The GLM data processing pipeline is designed to handle diverse text sources, provide efficient tokenization, and support various training objectives, including Block Language Modeling, masked language modeling, and sequence-to-sequence tasks. The pipeline is highly configurable and supports distributed training across multiple GPUs.

```mermaid
flowchart TD
    subgraph "Data Sources"
        raw["Raw Text Sources"]
        wiki["Wikipedia"]
        web["OpenWebText"]
        json["JSON Files"]
        csv["CSV Files"]
    end
    
    subgraph "Data Processing Pipeline"
        reader["Data Readers"]
        tokenizer["Tokenizers"]
        datasets["Dataset Classes"]
        strategy["Block Construction Strategy"]
        loader["Data Loaders"]
    end
    
    subgraph "Training System"
        train["Training Loop"]
    end
    
    raw --> reader
    wiki --> reader
    web --> reader
    json --> reader
    csv --> reader
    
    reader --> tokenizer
    tokenizer --> datasets
    datasets --> strategy
    strategy --> loader
    loader --> train
```

Sources: [data_utils/corpora.py](), [data_utils/tokenization.py](), [data_utils/datasets.py](), [blocklm_utils.py](), [configure_data.py]()

## Data Sources and Loading

GLM supports multiple data sources, including Wikipedia, OpenWebText, and custom JSON/CSV files. The pipeline handles loading data from these sources through specialized data reader classes.

### Data Readers

The `DataReader` class in `corpora.py` serves as the base class for all data readers. It provides methods for reading and processing text from different sources. Specialized readers exist for different data formats:

```mermaid
classDiagram
    class DataReader {
        +PATH: string
        +tokenize_worker()
        +process()
        +write_result()
        +process_line()
    }
    
    class PromptReader {
        +process_line()
        +write_result()
    }
    
    class KeyReader {
        +process_line()
        +write_result()
    }
    
    DataReader <|-- PromptReader
    DataReader <|-- KeyReader
    
    PromptReader <|-- wikipedia
    PromptReader <|-- OpenWebText
    PromptReader <|-- zhihu
    PromptReader <|-- CCNews
    PromptReader <|-- BertData
    
    KeyReader <|-- WikipediaKey
```

Sources: [data_utils/corpora.py:92-529]()

### Lazy Loading Mechanism

To efficiently handle large datasets, GLM implements a lazy loading mechanism through the `LazyLoader` and `LazyWriter` classes. This approach processes raw text files once, saves the processed data to disk, and then loads data on-demand during training.

```mermaid
flowchart TD
    raw["Raw Text Files"] --> writer["LazyWriter"]
    writer --> disk["Processed Data Files"]
    disk --> loader["LazyLoader"]
    loader --> dataset["Dataset Classes"]
    
    subgraph "Memory Map or Streaming"
        loader --> chunk["Load Data Chunks"]
        chunk --> process["Process Chunks"]
    end
```

Sources: [data_utils/lazy_loader.py:23-263](), [data_utils/__init__.py:52-137]()

## Tokenization System

The tokenization system converts raw text into tokens and numerical IDs that can be processed by the model. GLM supports multiple tokenization methods to accommodate different languages and tasks.

### Tokenizer Classes

```mermaid
classDiagram
    class Tokenizer {
        +text_tokenizer
        +command_tokens
        +type_tokens
        +EncodeAsIds()
        +EncodeAsTokens()
        +DecodeIds()
        +DecodeTokens()
    }
    
    class TextTokenizer {
        +tokens
        +vocab
        +EncodeAsIds()
        +EncodeAsTokens()
    }
    
    class CharacterLevelTokenizer {
        +IdToToken()
        +TokenToId()
    }
    
    class GPT2BPETokenizer {
        +bpe()
        +encode()
        +decode()
    }
    
    class BertWordPieceTokenizer {
        +wordpiece_tokenize()
        +convert_tokens_to_ids()
    }
    
    Tokenizer --> TextTokenizer: wraps
    TextTokenizer <|-- CharacterLevelTokenizer
    TextTokenizer <|-- GPT2BPETokenizer
    TextTokenizer <|-- BertWordPieceTokenizer
```

Sources: [data_utils/tokenization.py:217-476](), [data_utils/tokenization.py:479-610](), [data_utils/tokenization_gpt2.py:88-310]()

### Command and Special Tokens

GLM uses special tokens for controlling model behavior, including:
- Command tokens (e.g., `<pad>`, `<eos>`, `<bos>`, `<unk>`, `<MASK>`)
- Type tokens for input type identification
- Custom tokens for different tasks (e.g., `<gMASK>` and `<sMASK>` for generation and sentence masking)

```mermaid
flowchart LR
    text["Raw Text"] --> preprocess["Preprocessing"]
    preprocess --> tokens["Text Tokens"]
    
    tokens --> combined["Combined Token Sequence"]
    cmd["Command Tokens"] --> combined
    type["Type Tokens"] --> combined
    
    combined --> ids["Token IDs"]
    ids --> model["GLM Model"]
```

Sources: [data_utils/tokenization.py:144-214]()

## Dataset Classes

GLM implements various dataset classes to handle different training objectives and data formats.

### Core Dataset Classes

```mermaid
classDiagram
    class torch.utils.data.Dataset {
        +__getitem__()
        +__len__()
    }
    
    class BlockDataset {
        +ds
        +tokenizer
        +max_seq_len
        +sample_across_doc
        +non_sentence_start
        +__getitem__()
    }
    
    class XLDataset {
        +ds
        +tokenizer
        +max_seq_len
        +mem_len
        +__getitem__()
    }
    
    class GPT2Dataset {
        +ds
        +tokenizer
        +max_seq_len
        +__getitem__()
    }
    
    class BertSentencepairDataset {
        +ds
        +max_seq_len
        +presplit_sentences
        +__getitem__()
    }
    
    torch.utils.data.Dataset <|-- BlockDataset
    torch.utils.data.Dataset <|-- XLDataset
    torch.utils.data.Dataset <|-- GPT2Dataset
    torch.utils.data.Dataset <|-- BertSentencepairDataset
```

Sources: [data_utils/datasets.py:570-892]()

### Utility Dataset Classes

```mermaid
flowchart TD
    subgraph "Utility Datasets"
        concat["ConcatDataset: Combine multiple datasets"]
        split["SplitDataset: Create subset of dataset"]
        shuffle["ShuffleDataset: Randomize dataset order"]
    end
    
    datasets["Original Datasets"] --> concat
    datasets --> split
    datasets --> shuffle
```

Sources: [data_utils/datasets.py:40-190](), [data_utils/datasets.py:193-237]()

## Block Construction Strategy

The `ConstructBlockStrategy` class is a key component for Block Language Modeling, which is one of GLM's core innovations. It constructs blocks of text with different masking strategies for training.

### Task Modes

The strategy supports three primary task modes:

1. **BERT Mode**: Masks random spans of text for the model to predict
2. **Gap Sentence Mode**: Masks entire sentences for sentence prediction
3. **Generation Mode**: Creates inputs for autoregressive text generation

```mermaid
flowchart TD
    input["Input Documents"] --> strategy["ConstructBlockStrategy"]
    
    strategy --> bert["BERT Mode (bert_prob)"]
    strategy --> gap["Gap Sentence Mode (gap_sentence_prob)"]
    strategy --> gpt["Generation Mode (1-bert_prob-gap_sentence_prob)"]
    
    bert --> blocks1["Masked Text Blocks"]
    gap --> blocks2["Masked Sentence Blocks"]
    gpt --> blocks3["Generation Prefix + Target"]
    
    blocks1 --> output["Model Training Data"]
    blocks2 --> output
    blocks3 --> output
```

Sources: [blocklm_utils.py:30-475]()

### Block Processing

Block construction involves several steps:
1. Selecting spans of text to mask based on the chosen mode
2. Creating target sequences for prediction
3. Generating position IDs for indicating block structure
4. Assembling source and target tokens into training examples

```mermaid
flowchart LR
    text["Input Text"] --> spans["Select Spans to Mask"]
    spans --> positions["Generate Position IDs"]
    positions --> blocks["Create Block Structure"]
    blocks --> source["Source Sequence"]
    blocks --> target["Target Sequence"]
    
    source --> batch["Batch for Training"]
    target --> batch
```

Sources: [blocklm_utils.py:160-459]()

## Data Pipeline Configuration

The data pipeline is highly configurable through command-line arguments and configuration objects.

### Arguments and Configuration

The pipeline is configured through the `arguments.py` file, which defines command-line arguments for:
- Data paths and formats
- Tokenization options
- Sequence lengths
- Block language modeling parameters
- Distributed training settings

The `DataConfig` class in `configure_data.py` manages default settings and applies them to the arguments.

```mermaid
flowchart TD
    args["Command-line Arguments"] --> config["DataConfig"]
    config --> prepare["prepare_tokenizer()"]
    prepare --> tokenizer["Tokenizer Instance"]
    
    config --> make["make_loaders()"]
    tokenizer --> make
    make --> loaders["Data Loaders"]
    
    subgraph "Data Arguments"
        data_args["add_data_args()
        - train_data
        - valid_data
        - test_data
        - seq_length
        - tokenizer_type
        - shuffle
        - split"]
    end
    
    subgraph "Block LM Arguments"
        block_args["BlockLM Arguments
        - block_lm
        - bert_prob
        - gap_sentence_prob
        - avg_block_length
        - short_seq_prob"]
    end
    
    data_args --> args
    block_args --> args
```

Sources: [arguments.py:266-354](), [configure_data.py:94-118]()

## End-to-End Data Flow

The complete data processing pipeline integrates all the components described above into a seamless flow from raw text to training batches.

```mermaid
flowchart TD
    raw["Raw Text Files"] --> reader["DataReader"]
    reader --> processed["Processed Text"]
    processed --> lazy["LazyLoader"]
    
    lazy --> dataset["Dataset Creation"]
    tokenizer["Tokenizer"] --> dataset
    
    dataset --> block["BlockDataset / GPT2Dataset / XLDataset"]
    block --> loader["DataLoader"]
    
    subgraph "Block Construction"
        loader --> strategy["ConstructBlockStrategy"]
        strategy --> masked["Masked Sequences"]
        masked --> targets["Target Sequences"]
        masked --> positions["Position IDs"]
    end
    
    targets --> batch["Training Batch"]
    positions --> batch
    
    batch --> model["GLM Model"]
```

Sources: [configure_data.py:154-214](), [configure_data.py:248-346](), [data_utils/__init__.py:164-214]()

## Dataset Implementation Details

### Multi-Task Datasets

GLM supports training on multiple tasks simultaneously through the `MultiTaskDataset` class, which combines different datasets with task-specific weights.

```mermaid
flowchart TD
    task1["Task 1 Dataset"] --> weight1["Apply Weight"]
    task2["Task 2 Dataset"] --> weight2["Apply Weight"]
    task3["Task 3 Dataset"] --> weight3["Apply Weight"]
    
    weight1 --> multi["MultiTaskDataset"]
    weight2 --> multi
    weight3 --> multi
    
    multi --> sample["Sample Based on Weights"]
    sample --> loader["Data Loader"]
```

Sources: [configure_data.py:35-92](), [configure_data.py:348-373]()

### Handling Special Tasks

For tasks like fine-tuning on SuperGLUE benchmarks, the pipeline includes specialized dataset classes and data processing utilities:

```mermaid
flowchart TD
    input["Input Examples"] --> process["Process Examples"]
    
    process --> build["build_input_from_ids()"]
    tokenizer["Tokenizer"] --> build
    
    build --> ids["Token IDs"]
    build --> types["Token Types"]
    build --> positions["Position IDs"]
    build --> masks["Attention Masks"]
    
    ids --> sample["build_sample()"]
    types --> sample
    positions --> sample
    masks --> sample
    
    sample --> loader["Data Loader"]
```

Sources: [tasks/data_utils.py:143-298](), [tasks/data_utils.py:362-384]()

## Summary

The GLM data processing pipeline provides a flexible and efficient framework for handling diverse text data sources and transforming them into the specialized formats required for training General Language Models. Key features include:

1. Support for multiple data sources and formats
2. Efficient lazy loading for handling large datasets
3. Flexible tokenization with support for multiple encodings
4. Specialized dataset classes for different learning objectives
5. Block construction strategies for masked language modeling, gap sentence prediction, and generation
6. Configuration options for controlling data processing behavior
7. Support for distributed training across multiple GPUs

This pipeline enables the GLM model to be trained on diverse datasets with different training objectives, contributing to its versatility and effectiveness across various natural language processing tasks.

---

