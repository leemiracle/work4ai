<!-- source: DeepWiki mcp.deepwiki.com · repo DLLXW/baby-llama2-chinese · page 3 Data Processing · fetched 2026-11-26 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data_clean/clear.py](data_clean/clear.py)
- [data_clean/functions.py](data_clean/functions.py)
- [data_clean/logger.py](data_clean/logger.py)
- [data_process.py](data_process.py)

</details>



## Overview

This document describes the data processing pipeline for the Baby-Llama2-Chinese project. Data processing is a crucial component that transforms raw text corpora into formats suitable for model training. The pipeline handles both pre-training data and Supervised Fine-Tuning (SFT) data, applying different processing techniques for each purpose.

For information about the data cleaning process, see [Data Cleaning](#3.1).

Sources: [README.md:62-116]()

## Data Processing Pipeline

The data processing pipeline consists of several key stages, from raw data collection to preparing tokenized datasets ready for model training.

```mermaid
flowchart TD
    subgraph "Raw Data Sources"
        A["Chinese Wikipedia"] --> E
        B["Baidu Baike"] --> E
        C["C4_zh"] --> E
        D["WuDaoCorpora"] --> E
        MedData["Medical Datasets"] --> E
    end

    subgraph "Data Cleaning"
        E["Raw Text"] --> F["Short Text Filtering"]
        F --> G["Minhash/Simhash Deduplication"]
        G --> H["Format Conversion"]
    end

    subgraph "Pre-training Data Processing"
        H --> I["Tokenization with ChatGLM"]
        I --> J["Add <eos> Token"]
        J --> K["Convert to Binary Format (.bin)"]
        K --> L["Concatenate Data Files"]
        L --> M["pretrain_data.bin"]
    end

    subgraph "SFT Data Processing"
        N["Instruction Datasets"] --> O["Formatting Q&A Pairs"]
        O --> P["CSV Format Conversion"]
        P --> Q["sft_data.csv"]
    end

    M --> R["Pre-training"]
    Q --> S["Supervised Fine-Tuning"]
```

Sources: [README.md:66-116](), [data_process.py:1-278]()

## Data Sources

The project utilizes diverse Chinese language sources to ensure broad knowledge coverage and linguistic capabilities:

| Data Source | Description | Size |
|-------------|-------------|------|
| Wikipedia (中文) | Chinese Wikipedia articles | Part of pre-training corpus |
| Baidu Baike | Chinese encyclopedia similar to Baidu Baike | Part of pre-training corpus |
| C4_zh | Chinese subset of the Common Crawl Corpus | Part of pre-training corpus |
| WuDaoCorpora | Large-scale Chinese corpus from BAAI | 200G of text data |
| Medical datasets | Domain-specific medical text | For both pre-training and SFT |

Combined, these sources provide approximately 634 billion tokens after processing, serving as the foundation for model training.

Sources: [README.md:52-61]()

## Data Cleaning Process

Data cleaning is a critical first step that improves the quality of training data by removing low-quality or redundant content.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Short Text Filtering"]
    B --> C["Duplicate Detection"]
    C --> D1["MinHash Deduplication"]
    C --> D2["SimHash Deduplication"]
    D1 --> E["Cleaned Data"]
    D2 --> E
    E --> F["Format Conversion to Parquet"]
```

### Short Text Filtering

Short texts with limited information value are removed from the dataset. The implementation sets a minimum character threshold (typically 15 characters) to filter out these texts.

### Deduplication Methods

The system implements two deduplication approaches:

1. **MinHash Deduplication**: Uses MinHash algorithm with Locality-Sensitive Hashing (LSH) to identify similar documents. More effective but computationally intensive.
   
2. **SimHash Deduplication**: A faster alternative that uses SimHash algorithm to detect near-duplicates based on the Hamming distance between hash values.

Experimental results on the Baidu Baike dataset show the following performance:

| Function | Purpose | Effect | Processing Time |
|----------|---------|--------|----------------|
| `process_baike()` | Short text filtering + format conversion | 5,634,898 → 3,605,212 texts | 552.046s |
| `remove_dataset_duplicate_rows()` | MinHash deduplication | 3,605,212 → 2,736,033 texts | 4 hours |
| `remove_dataset_duplicate_rows_simhash()` | SimHash deduplication | 3,605,212 → 3,548,779 texts | 23 minutes |

MinHash provides better deduplication but requires significantly more processing time compared to SimHash.

Sources: [data_clean/clear.py:28-477](), [data_clean/functions.py:60-155](), [README.md:66-90]()

## Pre-training Data Processing

Pre-training data processing transforms cleaned text into a tokenized format suitable for training a language model.

```mermaid
flowchart TD
    A["Cleaned Text Data"] --> B["ChatGLM Tokenizer"]
    B --> C["Tokenized Text"]
    C --> D["Add <eos> Token"]
    D --> E["Convert to Binary Format"]
    
    subgraph "Data Processing Functions"
        F["process_wiki_clean()"] --> J
        G["process_medical()"] --> J
        H["process_baidu()"] --> J
        I["process_c4()"] --> J
        W["process_wudao()"] --> J
        J["Processed Binary Files"]
    end
    
    J --> K["Concatenate Files"]
    K --> L["pretrain_data.bin"]
    
    L --> M["Pre-training Process"]
```

### Tokenization Approach

The project uses ChatGLM2-6B's tokenizer with a vocabulary size of 64,793 tokens. This tokenizer is chosen for its comprehensive Chinese vocabulary and efficient storage capabilities (each token requires only 2 bytes as uint16).

### Processing Functions

The `data_process.py` file contains several functions to process different data sources:

1. **`process_wiki_clean()`**: Processes Wikipedia data
2. **`process_medical()`**: Processes medical text data
3. **`process_baidu()`**: Processes Baidu Baike data
4. **`process_c4()`**: Processes C4_zh data
5. **`process_wudao()`**: Processes WuDaoCorpora data

Each function:
- Reads the raw text
- Tokenizes it using the ChatGLM tokenizer
- Appends an `<eos>` token to mark the end of each sample
- Converts the tokenized data to binary format
- Saves as .bin files

### Final Data Assembly

The final step concatenates all processed binary files into a single `pretrain_data.bin` file used for pre-training:

```python
data_lst = []
for data_path in tqdm(data_path_list):
    with open(data_path, 'rb') as f:
        data = np.fromfile(f, dtype=np.uint16)
        data_lst.append(data)
arr = np.concatenate(data_lst)
with open('./data/pretrain_data.bin', 'wb') as f:
    f.write(arr.tobytes())
```

This approach ensures efficient data loading during training.

Sources: [data_process.py:8-188](), [data_process.py:221-278](), [README.md:91-106]()

## SFT Data Processing

SFT (Supervised Fine-Tuning) data processing differs from pre-training data processing in that it requires maintaining the instruction-response structure.

### SFT Data Sources

The project uses two main categories of SFT data:

1. **General instruction following datasets**:
   - alpaca-zh (~50K instruction-response pairs)
   - bell dataset (~1M instruction-response pairs)

2. **Medical domain datasets**:
   - shibing624/medical
   - HuatuoGPT-sft-data-v1
   - DISC-Med-SFT
   - ChatMed_Consult-v0.3

### SFT Sample Construction

Unlike pre-training data, SFT data is not pre-tokenized. Instead, tokenization happens during dataloader construction. The sample structure follows this pattern:

- The prompt and answer are separated by a `<bos>` token
- The answer ends with an `<eos>` token
- When calculating loss, the prompt portion is masked, and only the answer portion contributes to the loss

The processing creates a CSV file containing the formatted instruction-response pairs ready for training.

```mermaid
flowchart TD
    A["Raw SFT Datasets"] --> B["Extract Q&A Pairs"]
    B --> C["Format with Special Tokens"]
    C --> D["Save as CSV"]
    D --> E["sft_data.csv"]
    
    E --> F["SFT DataLoader"]
    F --> G["Dynamic Tokenization"]
    G --> H["Create Attention Masks"]
    H --> I["SFT Training"]
    
    subgraph "Special Token Handling"
        J["Add <bos> between Q&A"]
        K["Add <eos> after answer"]
        L["Mask prompt tokens for loss"]
    end
    
    C --> J
    J --> K
    K --> D
    F --> L
```

The final SFT data structure allows the model to learn to generate appropriate responses following human instructions.

Sources: [README.md:108-153](), [README.md:122-153]()

## Data Processing Implementation

### Main Processing Functions

The core data processing logic is implemented in `data_process.py`, which contains functions for each data source:

| Function | Purpose |
|----------|---------|
| `process_wiki_clean()` | Process Wikipedia data |
| `process_medical()` | Process medical datasets |
| `process_baidu()` | Process Baidu Baike encyclopedia |
| `process_c4()` | Process C4_zh webtext |
| `process_wudao()` | Process WuDaoCorpora data |
| `sft_to_pretrain()` | Convert SFT data to pre-training format |

Each function follows a similar pattern:
1. Read the raw data
2. Tokenize text
3. Add an `<eos>` token
4. Filter out samples that are too short (< 5 tokens)
5. Convert to binary format and save

### Data Cleaning Implementation

The data cleaning logic is in `data_clean/clear.py` and includes:

1. **Short text filtering**: Removes texts shorter than a threshold
2. **Deduplication**: 
   - `remove_dataset_duplicate_rows()`: MinHash-based deduplication
   - `remove_dataset_duplicate_rows_simhash()`: SimHash-based deduplication

3. **Format conversion**:
   - Converts to Parquet format for efficient storage

The implementation includes additional helper functions in `data_clean/functions.py`:

| Class/Function | Purpose |
|----------------|---------|
| `DropDatasetDuplicate` | Implements MinHash-based deduplication |
| `DropDatasetDuplicate_SimHash` | Implements SimHash-based deduplication |
| `remove_duplicate_punctuation()` | Cleans redundant punctuation |
| `write_single_parquet_file()` | Saves data in Parquet format |

Sources: [data_process.py:8-188](), [data_clean/clear.py:28-477](), [data_clean/functions.py:60-155]()

## Data Processing Execution

To process the data for pre-training, the following steps are executed:

1. **Data Cleaning**:
```bash
cd data_clean
python clear.py
```

2. **Tokenization and Binary Conversion**:
```bash
python data_process.py
```

3. **SFT Data Processing**:
```bash
python sft_data_process.py
```

The output files include:
- `pretrain_data.bin`: Used for pre-training
- `sft_data.csv`: Used for supervised fine-tuning

Sources: [README.md:17-39](), [README.md:73-78](), [README.md:149-153]()

## Conclusion

The data processing pipeline is a critical component of the Baby-Llama2-Chinese project, preparing high-quality data for both pre-training and fine-tuning stages. The system implements robust cleaning, deduplication, and formatting techniques to optimize the training process and improve model quality.

By employing a combination of data sources and processing methods, the pipeline provides a comprehensive foundation for training Chinese language models capable of understanding and generating text across various domains.

---

