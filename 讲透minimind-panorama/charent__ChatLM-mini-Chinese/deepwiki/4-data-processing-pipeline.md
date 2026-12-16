<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 4 Data Processing Pipeline · fetched 2026-11-26 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/dataset.py](model/dataset.py)
- [utils/functions.py](utils/functions.py)
- [utils/raw_data_process.py](utils/raw_data_process.py)

</details>



This document explains the data processing workflow used in ChatLM-mini-Chinese, covering the journey from raw data collection to training-ready datasets. The pipeline handles multiple data sources, transforming them into standardized format for model training.

For tokenizer training details, see [Tokenizer Training](#4.2). For information about using these processed datasets in model training, see [Model Training](#5).

## 1. Overview

The data processing pipeline transforms various Chinese text sources into standardized Parquet files used for model training. The pipeline applies cleaning, filtering, deduplication, and formatting operations to ensure high-quality training data.

```mermaid
flowchart TB
    subgraph "Input Data Sources"
        WebText["Web Text\n(4.25M Q&A)"]
        BaiduQA["Baidu Zhidao\n(1.47M Q&A)"]
        Medical["Medical Dialogues"]
        Finance["Finance Q&A"]
        Zhihu["Zhihu KOL"]
        BELLE["BELLE Datasets"]
        Wiki["Wikipedia"]
    end
    
    subgraph "Processing Stages"
        Cleaning["Text Cleaning\n- Remove duplicate punctuation\n- Convert punctuation\n- Fix errors"]
        Filtering["Filtering\n- Response length\n- Quality criteria"]
        Deduplication["Deduplication\n- MinHash algorithm\n- Similarity threshold"]
        Conversion["Format Conversion\n- Parquet files\n- JSON/Text as needed"]
        Splitting["Dataset Splitting\n- Train/Val/Test"]
    end
    
    subgraph "Output Files"
        TrainParquet["Training Dataset\n(my_train_dataset.parquet)"]
        ValidParquet["Validation Dataset\n(my_valid_dataset.parquet)"]
        TestParquet["Test Dataset\n(my_test_dataset.parquet)"]
        TextCorpus["Text Corpus\n(For tokenizer training)"]
    end
    
    WebText --> Cleaning
    BaiduQA --> Cleaning
    Medical --> Cleaning
    Finance --> Cleaning
    Zhihu --> Cleaning
    BELLE --> Cleaning
    Wiki --> Cleaning
    
    Cleaning --> Filtering
    Filtering --> Deduplication
    Deduplication --> Conversion
    Conversion --> Splitting
    
    Splitting --> TrainParquet
    Splitting --> ValidParquet
    Splitting --> TestParquet
    Conversion --> TextCorpus
```

Sources: [utils/raw_data_process.py](), [utils/functions.py:58-101]()

## 2. Data Sources

The pipeline processes multiple Chinese language data sources, each requiring specific handling:

| Data Source | Description | Size | Processing Function |
|-------------|-------------|------|---------------------|
| Web Text | Community Q&A knowledge dataset | 4.25M entries | `process_web_text` |
| Baidu Zhidao | Knowledge Q&A dataset | 1.47M entries | `process_bake_qa` |
| Medical Dialogue | Chinese medical Q&A datasets | Multiple files | `process_chinese_medical_datasets` |
| Finance Q&A | Financial domain QA | Single dataset | `process_finace_dataset` |
| Zhihu KOL | Question-answering from Zhihu | Multiple files | `process_zhihu_kol_dataset` |
| BELLE | Knowledge-enhanced dataset | Multiple files | `process_belle_knowledge_enhanced_dataset` |
| Wikipedia | Chinese encyclopedia | Single file | `process_zh_wiki_data_to_datset` |

Each dataset is transformed into a prompt-response pair format, where:
- **Prompt**: The question or instruction text
- **Response**: The answer or completion text

Sources: [utils/raw_data_process.py:170-214](), [utils/raw_data_process.py:210-264](), [utils/raw_data_process.py:286-362](), [utils/raw_data_process.py:365-424](), [utils/raw_data_process.py:427-496](), [utils/raw_data_process.py:499-550](), [utils/raw_data_process.py:599-714]()

## 3. Processing Steps

### 3.1. Text Cleaning

The pipeline applies several text cleaning operations:

```mermaid
flowchart LR
    RawText["Raw Text"] --> RemoveDuplicate["Remove Duplicate\nPunctuation"]
    RemoveDuplicate --> ConvertPunct["Convert English\nPunctuation to Chinese"]
    ConvertPunct --> SpaceHandling["Space\nHandling"]
    SpaceHandling --> SpecialChar["Special Character\nProcessing"]
    SpecialChar --> CleanedText["Cleaned Text"]
```

Key cleaning functions:
- `remove_duplicate_punctuation`: Removes consecutive punctuation marks and converts spaces to commas
- `convert_en_punctuation_to_zh_punct`: Converts English punctuation to Chinese equivalents
- For Wikipedia: Traditional to simplified Chinese conversion using OpenCC

Sources: [utils/raw_data_process.py:45-62](), [utils/raw_data_process.py:64-71](), [utils/raw_data_process.py:552-597]()

### 3.2. Filtering and Selection

Each dataset uses specific filtering criteria to maintain quality:

- **WebText**: Keep entries with star ratings ≥ 5 and response length ≥ 10 characters
- **Baidu QA**: Response length ≥ 15 characters
- **Medical Dialogue**: Response length ≥ 15 characters
- **Finance Q&A**: Prompt length ≥ 10 characters, response length ≥ 15 characters
- **Zhihu KOL**: Prompt length ≥ 4 characters, response length ≥ 10 characters
- **BELLE**: Remove translation tasks and table-formatting tasks

Additionally, similarity between title and description fields is calculated using Dice similarity to determine if they should be combined or just use one:

```python
# Similarity calculation example
def get_sentences_dice_similarity(st_a: str, st_b: str) -> float:
    '''
    Calculates Dice similarity between two sentences
    s(a, b) = 2 * len(set(a) & set(b)) / (len(set(a)) + len(set(b)))
    '''
    set_a, set_b = set(st_a), set(st_b)
    total_len = len(set_a) + len(set_b)
    
    if total_len == 0: 
        return 0.0

    inter_set = set_a & set_b
    
    return (2 * len(inter_set)) / total_len
```

Sources: [utils/raw_data_process.py:73-85](), [utils/raw_data_process.py:188-202](), [utils/raw_data_process.py:231-259]()

### 3.3. Deduplication

The pipeline detects and removes duplicate or highly similar documents using MinHash algorithm:

```mermaid
flowchart LR
    InputData["Input Dataset"] --> HashFunction["MinHash\nAlgorithm"]
    HashFunction --> LSH["Locality Sensitive\nHashing"]
    LSH --> SimilarityCheck["Check Against\nThreshold (0.85)"]
    SimilarityCheck --> DuplicateIndexes["Identify Duplicate\nIndexes"]
    DuplicateIndexes --> FilteredData["Filtered Dataset"]
```

The `DropDatasetDuplicate` class:
- Creates document signatures using MinHash
- Uses Locality-Sensitive Hashing (LSH) to efficiently find similar documents
- Sets similarity threshold (default 0.85)
- Returns indexes of duplicate documents to be removed

Sources: [utils/functions.py:58-101](), [utils/raw_data_process.py:769-821]()

### 3.4. Format Standardization

All datasets are converted to a standard Parquet format with two primary fields:
- `prompt`: The input text (question or instruction)
- `response`: The target output text (answer or completion)

```python
# Standard schema example
write_dict = {
    "prompt": prompt,
    "response": response,
}
```

The `read_and_write_template` function processes input files using callback functions specific to each dataset type, then writes the results to Parquet format in batches.

Sources: [utils/raw_data_process.py:87-95](), [utils/raw_data_process.py:98-164]()

### 3.5. Dataset Creation and Splitting

After processing individual data sources, the pipeline:

1. Merges all datasets into a single file
2. Shuffles the data
3. Splits into train/validation/test sets

```mermaid
flowchart TB
    ProcessedDatasets["Individual\nProcessed Datasets"] --> MergeDatasets["Merge Datasets\n(merge_dataset_as_single_file)"]
    MergeDatasets --> Deduplicate["Remove Duplicates\n(remove_dataset_duplicate_rows)"]
    Deduplicate --> ShuffleData["Shuffle Dataset\n(shuffle_parquet_dataset)"]
    ShuffleData --> SplitDatasets["Split Dataset\n(split_train_valid_test_datasets)"]
    SplitDatasets --> Train["Training Set\n(91%)"]
    SplitDatasets --> Test["Test Set\n(8.75%)"]
    SplitDatasets --> Valid["Validation Set\n(0.25%)"]
```

The default split ratio is:
- Training: 91%
- Test: 8.75%
- Validation: 0.25%

Sources: [utils/raw_data_process.py:718-766](), [utils/raw_data_process.py:822-842](), [utils/raw_data_process.py:917-974]()

## 4. Dataset Classes

The repository provides two dataset classes for loading the processed data during training:

### 4.1. MyDataset

`MyDataset` is a PyTorch dataset class for reading Parquet files:

```mermaid
classDiagram
    class MyDataset {
        +parquet_file: str
        +tokenizer_dir: str
        +keep_in_memory: bool
        +max_seq_len: int
        +buffer_size: int
        +__init__(parquet_file, tokenizer_dir, keep_in_memory, max_seq_len, buffer_size)
        +item_generator() tuple
        +__getitem__(index) tuple
        +collate_fn(data) dict
        +__len__() int
    }
```

Key features:
- Option to keep data in memory or stream it (for memory efficiency)
- Buffer-based approach for large datasets
- Adds `[EOS]` tokens to both prompt and response
- Built-in collate function for DataLoader

Sources: [model/dataset.py:19-123]()

### 4.2. ParquetDataset

`ParquetDataset` uses HuggingFace's `load_dataset` method:

```mermaid
classDiagram
    class ParquetDataset {
        +parquet_file: Union[str, dict]
        +tokenizer_dir: str
        +keep_in_memory: bool
        +cache_dir: str
        +buffer_size: int
        +max_len: int
        +seed: int
        +__init__(parquet_file, tokenizer_dir, keep_in_memory, cache_dir, buffer_size, max_len, seed)
        +precess_batch_func(item, max_len) dict
        +collate_fn(data) dict
        +__getitem__(index) datasets.Dataset
        +get_dataset_size(split_name) int
        +get_tokenizer() PreTrainedTokenizerFast
    }
```

Key features:
- Supports multiple dataset splits (train/validation/test)
- Streaming capabilities for large datasets
- Efficient batched processing
- Integrates with HuggingFace datasets ecosystem

Sources: [model/dataset.py:125-254]()

## 5. Data Format Conversions

The pipeline can convert between different formats as needed:

### 5.1. Parquet to Text Conversion

For tokenizer training, Parquet files are converted to plain text:

```python
# Simplified schema
parquet_file = "/data/my_dataset.parquet"
txt_file = "/data/my_corpus.txt"
separator = "[SEP]"  # Separator between prompt and response
```

The function `parquet_to_text` reads Parquet files and writes content as plain text with separators, which is needed for training tokenizers.

Sources: [utils/raw_data_process.py:975-1004]()

### 5.2. Parquet to JSON Conversion

For certain training workflows, Parquet files can be converted to JSON:

```python
# Schema example
json_data = [
    {
        "prompt": "What is machine learning?",
        "response": "Machine learning is..."
    },
    ...
]
```

The function `parquet_to_json` handles this conversion for compatibility with other tools and training scripts.

Sources: [utils/raw_data_process.py:1005-1030]()

## 6. Usage and Implementation Examples

### 6.1. Processing a New Dataset

To process a new dataset, follow this pattern:

1. Create a processing function that transforms your data format into prompt-response pairs
2. Use the `read_and_write_template` function to apply your processing
3. Merge the new dataset with existing ones

Example processing function:

```python
def process_function(line: str) -> dict:
    # Parse input
    item = ujson.loads(line)
    
    # Apply filtering criteria
    if len(item['answer']) < min_length: 
        return None
    
    # Clean text
    prompt = remove_duplicate_punctuation(item['question'])
    response = remove_duplicate_punctuation(item['answer'])
    
    # Return in standard format
    return {
        "prompt": prompt,
        "response": response,
    }
```

### 6.2. Loading Datasets for Training

Using the `ParquetDataset` class:

```python
from torch.utils.data import DataLoader

# Load dataset (supports multiple splits)
dataset = ParquetDataset(
    parquet_file={
        'train': '/data/my_train_dataset.parquet',
        'validation': '/data/my_valid_dataset.parquet'
    },
    tokenizer_dir='/model_save/tokenizer',
    keep_in_memory=True,
    max_len=512
)

# Create dataloaders
train_dataloader = DataLoader(
    dataset['train'], 
    batch_size=32, 
    collate_fn=dataset.collate_fn
)

validation_dataloader = DataLoader(
    dataset['validation'], 
    batch_size=32, 
    collate_fn=dataset.collate_fn
)
```

Sources: [model/dataset.py:258-288]()

## 7. Data Statistics and Analysis

The pipeline includes functionality to analyze processed datasets:

- `count_my_parquet_data`: Counts records in Parquet files
- `dataset_length_cnt`: Analyzes prompt and response length distributions

Example statistics visualization:

```mermaid
flowchart LR
    subgraph "Length Distribution"
        Prompt["Prompt Length\nMostly 10-100 chars"]
        Response["Response Length\nMostly 50-300 chars"]
    end
    
    subgraph "Dataset Sizes"
        Train["Training Set\n(~90%)"]
        Valid["Validation Set\n(~0.25%)"]
        Test["Test Set\n(~8.75%)"]
    end
```

The pipeline also generates visualizations of length distributions to help with model parameter decisions such as maximum sequence length.

Sources: [utils/raw_data_process.py:875-914](), [utils/raw_data_process.py:1031-1098]()

## 8. Summary

The data processing pipeline transforms diverse Chinese language data sources into standardized, high-quality datasets for training the ChatLM-mini-Chinese model. It implements:

1. Flexible data cleaning and transformation
2. Quality filtering
3. Efficient deduplication
4. Format standardization and conversion
5. Dataset splitting and analysis

The resulting datasets provide the foundation for all subsequent model training steps, including tokenizer training, pre-training, supervised fine-tuning, and DPO optimization.

Sources: [utils/raw_data_process.py](), [model/dataset.py](), [utils/functions.py:58-101]()

---

