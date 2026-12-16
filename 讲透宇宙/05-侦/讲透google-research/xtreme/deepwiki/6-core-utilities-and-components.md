<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/xtreme · page 6 Core Utilities and Components · fetched 2026-11-24 -->

# Core Utilities and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run_bucc2018.sh](scripts/run_bucc2018.sh)
- [third_party/processors/pawsx.py](third_party/processors/pawsx.py)
- [third_party/utils_retrieve.py](third_party/utils_retrieve.py)
- [utils_preprocess.py](utils_preprocess.py)

</details>



## Purpose and Scope

This document provides reference documentation for shared utility functions and components used across the XTREME benchmark tasks. These utilities handle common operations such as data preprocessing, embedding manipulation, similarity search, bitext mining, and data loading. They provide the foundational infrastructure that enables consistent evaluation across all nine XTREME tasks.

For task-specific data structures and processors, see the child pages:
- [Retrieval Utilities (utils_retrieve.py)](#6.1) - KNN search, bitext mining, and retrieval operations
- [Data Processors](#6.2) - Task-specific dataset loaders and feature converters
- [LAReQA and Mewsli-X Data Structures](#6.3) - Specialized data structures for retrieval tasks

## Overview of Utility Categories

The XTREME repository organizes utilities into three main categories:

| Utility Category | Primary File | Key Functions | Used By |
|------------------|--------------|---------------|---------|
| **Preprocessing** | `utils_preprocess.py` | Task-specific format conversion, tokenization, language splitting | All tasks during data preparation |
| **Retrieval Operations** | `third_party/utils_retrieve.py` | KNN search, bitext mining, similarity metrics, FAISS integration | BUCC2018, Tatoeba, LAReQA, Mewsli-X |
| **Data Loading** | `third_party/processors/*.py` | Task-specific `DataProcessor` classes, example builders | All tasks during training/evaluation |

```mermaid
graph TB
    subgraph "Raw Data Sources"
        DATASETS["Raw Dataset Files<br/>CoNLL, TSV, JSON"]
    end
    
    subgraph "Preprocessing Layer"
        PREPROC["utils_preprocess.py"]
        TOKENIZE["Tokenization Functions"]
        SPLIT["Language Splitting"]
        FORMAT["Format Conversion"]
        
        PREPROC --> TOKENIZE
        PREPROC --> SPLIT
        PREPROC --> FORMAT
    end
    
    subgraph "Processing Layer"
        PROC["DataProcessor Classes"]
        RETRIEVAL["utils_retrieve.py"]
        LAREQA["utils_lareqa.py"]
        MEWSLIX["utils_mewslix.py"]
    end
    
    subgraph "Training/Evaluation"
        TRAIN["Training Scripts"]
        EVAL["Evaluation Scripts"]
    end
    
    DATASETS --> PREPROC
    TOKENIZE --> PROC
    SPLIT --> PROC
    FORMAT --> PROC
    
    PROC --> TRAIN
    RETRIEVAL --> TRAIN
    RETRIEVAL --> EVAL
    LAREQA --> TRAIN
    MEWSLIX --> TRAIN
    
    style PREPROC fill:#f9f9f9
    style PROC fill:#f9f9f9
    style RETRIEVAL fill:#f9f9f9
```

**Sources:** [utils_preprocess.py:1-622](), [third_party/utils_retrieve.py:1-340]()

## Preprocessing Utilities (utils_preprocess.py)

The `utils_preprocess.py` module provides task-specific preprocessing functions that convert raw downloaded data into formats suitable for model training. Each preprocessing function follows a consistent pattern: read raw data, apply task-specific transformations, and write standardized output files.

### Tokenizer Configuration

The preprocessing module supports three tokenizer types through a unified interface:

[utils_preprocess.py:28-32]()

```python
TOKENIZERS = {
  'bert': BertTokenizer,
  'xlm': XLMTokenizer,
  'xlmr': XLMRobertaTokenizer,
}
```

Each tokenizer has specific characteristics that affect preprocessing:

| Tokenizer | Lowercasing | Special Token Count | Use Case |
|-----------|-------------|---------------------|----------|
| `BertTokenizer` | Optional | 2 ([CLS], [SEP]) | BERT-based models |
| `XLMTokenizer` | Optional | 2 | XLM models |
| `XLMRobertaTokenizer` | Required | 3 (<s>, </s>, </s>) | XLM-RoBERTa models |

### Sequence Tagging Preprocessing

For sequence tagging tasks (PAN-X and UD-POS), preprocessing involves tokenization-aware sequence splitting to ensure sequences fit within maximum length constraints.

**PAN-X Tokenization** [utils_preprocess.py:38-100]():

```mermaid
graph LR
    RAW["Raw CoNLL File<br/>train-{lang}.tsv"]
    TOKENIZE["_preprocess_one_file"]
    CHECK["Subword Length Check"]
    SPLIT["Sequence Splitting"]
    OUTPUT["Tokenized File<br/>{split}.{model}"]
    INDEX["Index File<br/>{split}.{model}.idx"]
    
    RAW --> TOKENIZE
    TOKENIZE --> CHECK
    CHECK --> SPLIT
    SPLIT --> OUTPUT
    SPLIT --> INDEX
```

Key operations:
1. **Subword counting:** Each token is tokenized to count subwords: [utils_preprocess.py:62-66]()
2. **Sequence splitting:** When accumulated subwords exceed `max_seq_len`, a new sequence is started: [utils_preprocess.py:68-75]()
3. **Index tracking:** An index file tracks which original sequence each line belongs to

**UD-POS Preprocessing** follows a two-stage approach:

1. **Format conversion** [utils_preprocess.py:190-289](): Reads CoNLL-U format files and extracts word-tag pairs
2. **Tokenization** [utils_preprocess.py:129-188](): Applies the same subword-aware splitting as PAN-X

### Classification Task Preprocessing

Classification tasks (XNLI, PAWS-X) require simpler preprocessing focused on format standardization.

**XNLI** [utils_preprocess.py:325-373]():
- Reads tab-separated multilingual files
- Normalizes label names (`contradictory` → `contradiction`)
- Splits into language-specific files
- Removes labels from test splits

**PAWS-X** [utils_preprocess.py:291-323]():
- Converts from original TSV format
- Maps split names (`test_2k` → `test`, `dev_2k` → `dev`)
- Creates separate files per language and split

### Question Answering Preprocessing

QA tasks (XQuAD, MLQA, TyDiQA) use SQuAD-style JSON format. Preprocessing focuses on:

**TyDiQA Language Splitting** [utils_preprocess.py:417-463]():
- Extracts language from question IDs (format: `{lang}-...`)
- Splits single training file into per-language files
- Renames dev files to standard naming convention
- Removes test annotations to prevent data leakage

**Test Annotation Removal** [utils_preprocess.py:466-491]():
```python
def remove_qa_test_annotations(test_dir):
    # For each test file, replace all answers with empty strings
    new_data.append({'paragraphs': [{
        'context': context,
        'qas': [{'answers': [{'answer_start': 0, 'text': ''}],
                 'question': question,
                 'id': question_id}]}]})
```

### Retrieval Task Preprocessing

**Tatoeba** [utils_preprocess.py:376-405]():
- Converts 3-letter language codes to 2-letter codes using `lang3_dict`
- Creates bidirectional language pair files
- Sorts target sentences alphabetically for consistent evaluation

**Mewsli-X** [utils_preprocess.py:514-567]():
- Shards monolithic files into per-language JSONL files
- Separates mentions and labels into different directories
- Removes entity IDs from test data

### Language Coverage

The preprocessing module defines standard language sets for each task:

[utils_preprocess.py:34-36]()
```python
PANX_LANGUAGES = 'ar he vi id jv ms tl eu ml ta te af nl en de el bn hi mr ur fa fr it pt es bg ru ja ka ko th sw yo my zh kk tr et fi hu qu pl uk az lt pa gu ro'.split(' ')
UDPOS_LANGUAGES = 'af ar bg de el en es et eu fa fi fr he hi hu id it ja kk ko mr nl pt ru ta te th tl tr ur vi yo zh lt pl uk wo ro'.split(' ')
MEWSLIX_INPUT_LANGUAGES = 'ar de en es fa ja pl ro ta tr uk'.split(' ')
```

**Sources:** [utils_preprocess.py:1-622]()

## Preprocessing Pipeline Architecture

The following diagram illustrates how preprocessing functions are invoked and how they interact with tokenizers:

```mermaid
graph TB
    CLI["Command Line<br/>--task={task_name}"]
    MAIN["__main__ dispatcher"]
    
    subgraph "Task-Specific Functions"
        PANX_TOK["panx_tokenize_preprocess"]
        PANX_PREP["panx_preprocess"]
        UDPOS_TOK["udpos_tokenize_preprocess"]
        UDPOS_PREP["udpos_preprocess"]
        PAWSX["pawsx_preprocess"]
        XNLI["xnli_preprocess"]
        QA["xquad/mlqa/tydiqa_preprocess"]
        XCOPA["xcopa_preprocess"]
        MEWSLIX["mewslix_preprocess"]
    end
    
    subgraph "Shared Components"
        TOKENIZERS_DICT["TOKENIZERS dict"]
        BERT_TOK["BertTokenizer"]
        XLM_TOK["XLMTokenizer"]
        XLMR_TOK["XLMRobertaTokenizer"]
    end
    
    subgraph "Outputs"
        TOKENIZED["Tokenized Files<br/>{split}.{model}"]
        INDEX["Index Files<br/>{split}.{model}.idx"]
        FORMATTED["Formatted TSV/JSON"]
    end
    
    CLI --> MAIN
    MAIN --> PANX_TOK
    MAIN --> PANX_PREP
    MAIN --> UDPOS_TOK
    MAIN --> UDPOS_PREP
    MAIN --> PAWSX
    MAIN --> XNLI
    MAIN --> QA
    MAIN --> XCOPA
    MAIN --> MEWSLIX
    
    TOKENIZERS_DICT --> BERT_TOK
    TOKENIZERS_DICT --> XLM_TOK
    TOKENIZERS_DICT --> XLMR_TOK
    
    PANX_TOK --> BERT_TOK
    PANX_TOK --> XLM_TOK
    PANX_TOK --> XLMR_TOK
    UDPOS_TOK --> BERT_TOK
    UDPOS_TOK --> XLM_TOK
    UDPOS_TOK --> XLMR_TOK
    
    PANX_TOK --> TOKENIZED
    PANX_TOK --> INDEX
    UDPOS_TOK --> TOKENIZED
    UDPOS_TOK --> INDEX
    PANX_PREP --> FORMATTED
    UDPOS_PREP --> FORMATTED
    PAWSX --> FORMATTED
    XNLI --> FORMATTED
    QA --> FORMATTED
    XCOPA --> FORMATTED
    MEWSLIX --> FORMATTED
```

**Sources:** [utils_preprocess.py:570-622]()

## Integration with Training Pipeline

Preprocessing utilities integrate with the training pipeline through a standard workflow:

```mermaid
sequenceDiagram
    participant User
    participant PreprocessScript as utils_preprocess.py
    participant Tokenizer
    participant DataDir as Data Directory
    participant Processor as DataProcessor
    participant Training as Training Script
    
    User->>PreprocessScript: python utils_preprocess.py<br/>--task=panx_tokenize
    PreprocessScript->>Tokenizer: Load from model_name_or_path
    PreprocessScript->>DataDir: Read raw files
    PreprocessScript->>DataDir: Write tokenized + index files
    
    User->>Training: python run_tag.py
    Training->>DataDir: Read processed files
    Training->>Processor: Load via DataProcessor
    Processor->>Training: Return InputExamples
    Training->>Training: Convert to Features
```

**Key Integration Points:**

1. **File naming convention:** Preprocessing creates files with pattern `{split}.{model_name}` that training scripts expect
2. **Index files:** Enable training scripts to reconstruct original sequences from tokenized versions
3. **Label preservation:** Test splits have labels removed to prevent accidental evaluation on training data

**Sources:** [utils_preprocess.py:38-100](), [utils_preprocess.py:129-188]()

## Utility Function Usage Patterns

### Common Preprocessing Pattern

All preprocessing functions follow this structure:

1. **Directory validation:**
   ```python
   if not os.path.exists(args.output_dir):
       os.makedirs(args.output_dir)
   ```

2. **Language iteration:**
   ```python
   for lang in TASK_LANGUAGES:
       for split in ['train', 'dev', 'test']:
           # Process each split
   ```

3. **Format-specific reading:**
   - CoNLL format: Line-by-line with empty line separators
   - TSV format: Tab-separated with `csv.reader`
   - JSON format: `json.load()` for structured data

4. **Output generation:**
   - Standardized file naming: `{split}-{lang}.{extension}`
   - Consistent encoding: UTF-8 with error handling

### Error Handling and Validation

Preprocessing includes several validation mechanisms:

**File existence checks** [utils_preprocess.py:40-42]():
```python
if not os.path.exists(infile):
    print(f'{infile} not exists')
    return 0
```

**Format validation** [utils_preprocess.py:206]():
```python
assert len(sent) == int(items[0]), 'line={}, sent={}, tag={}'.format(line, sent, tag)
```

**Answer span verification** (for QA tasks) [utils_preprocess.py:440-441]():
```python
a_end = a_start + len(a_text)
assert context[a_start:a_end] == a_text
```

**Sources:** [utils_preprocess.py:1-622]()

## Data Processor Examples

While detailed documentation of data processors is in [page 6.2](#6.2), here's an example of how they integrate with preprocessing:

**PawsxProcessor** [third_party/processors/pawsx.py:29-96]():

```mermaid
graph LR
    PREP["Preprocessed Files<br/>train-en.tsv"]
    PROC["PawsxProcessor.get_examples"]
    READ["_read_tsv"]
    EXAMPLES["List[InputExample]"]
    
    PREP --> PROC
    PROC --> READ
    READ --> EXAMPLES
    
    EXAMPLES --> |"guid, text_a, text_b,<br/>label, language"| TRAIN["Training"]
```

The processor:
1. Reads preprocessed TSV files using `_read_tsv()` inherited from `DataProcessor`
2. Creates `InputExample` objects with standardized fields
3. Supports multi-language loading by iterating over comma-separated language codes
4. Handles test splits where labels may be missing

**Sources:** [third_party/processors/pawsx.py:1-109]()

## Command-Line Interface

The preprocessing module provides a unified CLI for all tasks:

```bash
# Sequence tagging with tokenization
python utils_preprocess.py \
    --task=panx_tokenize \
    --data_dir=download/panx_dataset \
    --output_dir=processed/panx \
    --model_type=bert \
    --model_name_or_path=bert-base-multilingual-cased \
    --max_len=512 \
    --languages=en,de,es

# Classification task
python utils_preprocess.py \
    --task=xnli \
    --data_dir=download/xnli \
    --output_dir=processed/xnli

# QA task with language splitting
python utils_preprocess.py \
    --task=tydiqa \
    --data_dir=download/tydiqa \
    --output_dir=processed/tydiqa
```

**Common Arguments:**

| Argument | Required | Default | Purpose |
|----------|----------|---------|---------|
| `--task` | Yes | - | Task name (e.g., `panx`, `xnli`, `tydiqa`) |
| `--data_dir` | Yes | - | Directory containing raw downloaded data |
| `--output_dir` | Yes | - | Directory for preprocessed output files |
| `--model_type` | No | `bert` | Model type for tokenizer (`bert`, `xlm`, `xlmr`) |
| `--model_name_or_path` | No | `bert-base-multilingual-cased` | Pretrained model for tokenizer |
| `--max_len` | No | 512 | Maximum sequence length for tokenization |
| `--do_lower_case` | No | False | Enable lowercasing for tokenizer |
| `--languages` | No | `en` | Comma-separated language codes to process |

**Sources:** [utils_preprocess.py:570-622]()

## Retrieval Utilities Overview

The `third_party/utils_retrieve.py` module provides core functionality for embedding-based retrieval tasks. This module is detailed in [page 6.1](#6.1), but key functions include:

- `knn()` / `knnGPU()` / `knnCPU()`: K-nearest neighbor search with CPU/GPU support
- `mine_bitext()`: Bitext mining for BUCC2018
- `bucc_eval()`: BUCC2018 evaluation with threshold optimization
- `score_candidates()`: Similarity scoring for candidate pairs
- `similarity_search()`: FAISS-based similarity search for Tatoeba

These utilities are invoked by retrieval evaluation scripts and used in combination with model embeddings to perform cross-lingual retrieval.

**Sources:** [third_party/utils_retrieve.py:1-340]()

## Utility Dependencies and Imports

Key dependencies across utility modules:

```mermaid
graph TB
    subgraph "External Libraries"
        TRANS["transformers"]
        FAISS["faiss-cpu/gpu"]
        NUMPY["numpy"]
        JSON["json"]
        CSV["csv"]
    end
    
    subgraph "Core Utilities"
        PREPROC["utils_preprocess.py"]
        RETRIEVE["utils_retrieve.py"]
        LAREQA["utils_lareqa.py"]
        MEWSLIX["utils_mewslix.py"]
    end
    
    subgraph "Data Processors"
        PAWSX_PROC["processors/pawsx.py"]
        XNLI_PROC["processors/xnli.py"]
        SQUAD_PROC["processors/squad.py"]
        UDPOS_PROC["processors/udpos.py"]
    end
    
    TRANS --> PREPROC
    TRANS --> PAWSX_PROC
    TRANS --> XNLI_PROC
    TRANS --> SQUAD_PROC
    TRANS --> UDPOS_PROC
    
    FAISS --> RETRIEVE
    NUMPY --> RETRIEVE
    NUMPY --> PREPROC
    
    JSON --> PREPROC
    JSON --> LAREQA
    JSON --> MEWSLIX
    
    CSV --> PREPROC
    CSV --> PAWSX_PROC
```

**Sources:** [utils_preprocess.py:17-25](), [third_party/utils_retrieve.py:21-25]()

---

