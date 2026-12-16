<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 7 FinGPT Benchmark · fetched 2026-11-19 -->

# FinGPT Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [fingpt/FinGPT_Benchmark/__init__.py](fingpt/FinGPT_Benchmark/__init__.py)
- [fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py](fingpt/FinGPT_Benchmark/benchmarks/convfinqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fineval.py](fingpt/FinGPT_Benchmark/benchmarks/fineval.py)
- [fingpt/FinGPT_Benchmark/benchmarks/finred.py](fingpt/FinGPT_Benchmark/benchmarks/finred.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](fingpt/FinGPT_Benchmark/benchmarks/fiqa.py)
- [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](fingpt/FinGPT_Benchmark/benchmarks/fpb.py)
- [fingpt/FinGPT_Benchmark/benchmarks/headline.py](fingpt/FinGPT_Benchmark/benchmarks/headline.py)
- [fingpt/FinGPT_Benchmark/benchmarks/ner.py](fingpt/FinGPT_Benchmark/benchmarks/ner.py)
- [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py](fingpt/FinGPT_Benchmark/benchmarks/nwgi.py)
- [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](fingpt/FinGPT_Benchmark/benchmarks/tfns.py)
- [fingpt/FinGPT_Benchmark/data/__init__.py](fingpt/FinGPT_Benchmark/data/__init__.py)
- [fingpt/FinGPT_Benchmark/data/download.py](fingpt/FinGPT_Benchmark/data/download.py)

</details>



## Purpose and Scope

The FinGPT Benchmark is a comprehensive evaluation framework designed to assess the performance of language models on financial natural language processing (NLP) tasks. It provides standardized datasets, evaluation methodologies, and metrics specifically tailored for financial text understanding. This benchmark serves as the foundation for comparing different models' capabilities in financial contexts and guides the development of more effective financial language models.

For information about specific model implementations that are evaluated using this benchmark, see [Models and Fine-tuning](#2).

Sources: [fingpt/FinGPT_Benchmark/__init__.py](), [fingpt/FinGPT_Benchmark/data/download.py]()

## Benchmark Architecture

The FinGPT Benchmark is organized around a collection of specialized financial datasets and task-specific evaluation modules. The system is designed to be modular, allowing for the evaluation of models across different financial NLP tasks.

```mermaid
flowchart TD
    subgraph "Benchmark System"
        direction TB
        Datasets["Dataset Collection"] --> EvalModules["Evaluation Modules"]
        EvalModules --> Metrics["Performance Metrics"]
    end
    
    subgraph "Dataset Collection"
        direction LR
        SentData["Sentiment Datasets"]
        NERData["Named Entity Recognition"]
        REData["Relation Extraction"]
        QAData["QA Datasets"]
        EvalData["FinEval Dataset"]
    end
    
    subgraph "Evaluation Modules"
        direction LR
        SentEval["Sentiment Evaluators"]
        NEReval["NER Evaluator"]
        REeval["RE Evaluator"]
        QAeval["QA Evaluator"]
        HLeval["Headline Evaluator"]
        FinEval["FinEval Evaluator"]
    end
    
    SentData --> SentEval
    NERData --> NEReval
    REData --> REeval
    QAData --> QAeval
    SentData --> HLeval
    EvalData --> FinEval
    
    subgraph "Performance Metrics"
        direction LR
        Accuracy["Accuracy"]
        F1["F1 Score (Macro/Micro/Weighted)"]
        ClassReport["Classification Report"]
    end
    
    SentEval & HLeval & FinEval --> Accuracy & F1
    NEReval & REeval --> ClassReport
    QAeval --> Accuracy
```

Sources: [fingpt/FinGPT_Benchmark/__init__.py](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py]()

## Benchmark Datasets

The FinGPT Benchmark utilizes a diverse collection of financial datasets, each targeting specific aspects of financial language understanding. These datasets are automatically downloaded and prepared through the benchmark's data management system.

### Dataset Overview

| Dataset Name | Task Type | Description |
|--------------|-----------|-------------|
| fiqa-2018 | Sentiment Analysis | Financial news and social media posts with sentiment scores |
| financial_phrasebank | Sentiment Analysis | Financial news sentences with sentiment labels (negative/neutral/positive) |
| twitter-financial-news-sentiment | Sentiment Analysis | Financial tweets with sentiment classifications |
| news_with_gpt_instructions | Sentiment Analysis | News articles with detailed sentiment annotations |
| fingpt-finred | Named Entity Recognition & Relation Extraction | Financial text with entity and relation annotations |
| fingpt-ner | Named Entity Recognition | Financial texts with entity type annotations |
| fingpt-fiqa_qa | Question Answering | Financial question and answer pairs |
| fingpt-convfinqa | Conversational QA | Multi-turn financial conversations with answers |
| fingpt-headline | Headline Analysis | Financial headlines with categorization |
| fingpt-fineval | Model Evaluation | Comprehensive financial knowledge evaluation dataset |

```mermaid
graph LR
    subgraph "download_datasets Function"
        DatasetDownload["download_datasets()"] --> DataLoad["Load from HuggingFace"]
        DataLoad --> DiskSave["Save to Local Disk"]
    end
    
    subgraph "Dataset Source Formats"
        HFDatasets["HuggingFace Datasets"]
        LocalDisk["Local Disk Storage"]
    end
    
    subgraph "Benchmark Modules"
        FiqaEval["test_fiqa()"]
        FPBEval["test_fpb()"]
        NEReval["test_ner()"]
        REeval["test_re()"]
        HeadlineEval["test_headline()"]
        FinEvalTest["test_fineval()"]
    end
    
    HFDatasets --> DataLoad
    DiskSave --> LocalDisk
    LocalDisk --> FiqaEval & FPBEval & NEReval & REeval & HeadlineEval & FinEvalTest
```

Sources: [fingpt/FinGPT_Benchmark/data/download.py:5-22](), [fingpt/FinGPT_Benchmark/data/download.py:25-41]()

## Evaluation Process

The benchmark implements a standardized evaluation process across different financial NLP tasks. The core evaluation flow follows a consistent pattern while adapting to the specific requirements of each task.

```mermaid
sequenceDiagram
    participant Model as "Language Model"
    participant Benchmark as "Benchmark Module"
    participant Dataset as "Financial Dataset"
    participant Metrics as "Evaluation Metrics"
    
    Benchmark->>Dataset: Load dataset from disk
    Benchmark->>Dataset: Preprocess & format examples
    loop For each batch of examples
        Benchmark->>Model: Send formatted prompts
        Model->>Benchmark: Generate responses
        Benchmark->>Benchmark: Extract predictions from responses
    end
    Benchmark->>Benchmark: Convert predictions to standard format
    Benchmark->>Metrics: Calculate performance metrics
    Metrics->>Benchmark: Return accuracy, F1 scores, etc.
```

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:53-104](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:54-94]()

## Task-Specific Benchmarks

The FinGPT Benchmark includes specialized evaluation modules for different financial NLP tasks. Each module implements task-specific data processing, prediction extraction, and evaluation metrics.

### Financial Sentiment Analysis

The sentiment analysis benchmarks evaluate models' ability to determine sentiment in financial texts, including news articles, social media posts, and financial statements.

```mermaid
flowchart LR
    subgraph "Sentiment Benchmark Modules"
        FIQA["test_fiqa()"]
        FPB["test_fpb()"]
        TFNS["test_tfns()"]
        NWGI["test_nwgi()"]
    end
    
    subgraph "Sentiment Dataset Sources"
        fiqa["fiqa-2018"]
        phrasebank["financial_phrasebank"]
        twitter["twitter-financial-news-sentiment"]
        news["news_with_gpt_instructions"]
    end
    
    subgraph "Metric Calculations"
        Acc["Accuracy"]
        F1macro["F1 Macro"]
        F1micro["F1 Micro"]
        F1weighted["F1 Weighted"]
    end
    
    fiqa --> FIQA
    phrasebank --> FPB
    twitter --> TFNS
    news --> NWGI
    
    FIQA & FPB & TFNS & NWGI --> Acc & F1macro & F1micro & F1weighted
```

The sentiment analysis benchmarks use a consistent approach for evaluation:
1. Load the dataset and format examples with instructions like "What is the sentiment of this news?"
2. Process the text through the model and extract predicted sentiment labels
3. Convert both predictions and ground truth to standard format (positive/negative/neutral)
4. Calculate performance metrics including accuracy and F1 scores

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py](), [fingpt/FinGPT_Benchmark/benchmarks/tfns.py](), [fingpt/FinGPT_Benchmark/benchmarks/nwgi.py]()

### Named Entity Recognition (NER)

The NER benchmark evaluates models' ability to identify and classify named entities in financial texts, such as persons, organizations, and locations.

```mermaid
graph TD
    subgraph "NER Evaluation Pipeline"
        dataset["Load NER Dataset"] --> 
        formatting["Format with Instructions"] -->
        generation["Generate Predictions"] -->
        extraction["Extract Entity Predictions"] -->
        conversion["Convert to Token-level Labels"] -->
        evaluation["Calculate Classification Metrics"]
    end
    
    subgraph "Entity Types"
        PER["Person (PER)"]
        ORG["Organization (ORG)"]
        LOC["Location (LOC)"]
    end
    
    extraction --> PER & ORG & LOC
```

The NER benchmark:
1. Uses a specialized format for instruction prompts that ask models to identify entities
2. Converts free-text outputs back to token-level entity labels (B-PER, I-PER, etc.)
3. Evaluates using the seqeval classification report metrics

Sources: [fingpt/FinGPT_Benchmark/benchmarks/ner.py]()

### Relation Extraction (RE)

The relation extraction benchmark evaluates models' ability to identify semantic relationships between entities in financial texts.

```mermaid
graph LR
    subgraph "Relation Extraction Evaluation"
        dataset["Load FinRED-RE Dataset"] -->
        format["Format with Instructions"] -->
        predict["Generate Predictions"] -->
        extract["Extract Relation Triples"] -->
        evaluate["Calculate Precision/Recall/F1"]
    end
    
    subgraph "Financial Relations"
        direction TB
        R1["product_or_material_produced"]
        R2["manufacturer"]
        R3["distributed_by"]
        R4["owned_by"]
        R5["headquarters_location"]
        R6["Plus 23 other relations..."]
    end
    
    extract --> R1 & R2 & R3 & R4 & R5 & R6
```

The relation extraction benchmark:
1. Processes texts to identify relationship triples (relation, entity1, entity2)
2. Supports 29 different financial relation types
3. Calculates precision, recall, and F1 score for relation extraction

Sources: [fingpt/FinGPT_Benchmark/benchmarks/finred.py:16-49](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:104-149]()

### Financial Evaluation (FinEval)

The FinEval benchmark provides a comprehensive evaluation of financial knowledge and reasoning abilities through multiple-choice questions.

```mermaid
flowchart TD
    subgraph "FinEval Process"
        dataset["Load FinEval Dataset"] -->
        format["Format with Instructions"] -->
        predict["Generate Predictions"] -->
        extract["Extract Multiple-Choice Answers"] -->
        evaluate["Calculate Accuracy"]
    end
    
    subgraph "Answer Extraction"
        text["Model Output Text"] -->
        regex["Apply Regex Pattern"] -->
        match["Match A/B/C/D"] -->
        conversion["Convert to Numeric Index"]
    end
    
    extract --> text
```

The FinEval benchmark:
1. Uses multiple-choice format to evaluate financial knowledge
2. Extracts predicted answers using regular expressions
3. Calculates overall accuracy across different financial topics

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fineval.py]()

## Usage

The FinGPT Benchmark is designed to be used by researchers and developers to evaluate the performance of financial language models. The benchmark can be accessed through the FinGPT library.

### Dataset Download

Before running benchmarks, the required datasets need to be downloaded:

```python
# Download all benchmark datasets
from fingpt.FinGPT_Benchmark import download_datasets
download_datasets()

# Force redownload of all datasets
download_datasets(no_cache=True)
```

The datasets are downloaded from HuggingFace and saved to the local filesystem in the data directory of the FinGPT_Benchmark module.

Sources: [fingpt/FinGPT_Benchmark/data/download.py:25-41](), [fingpt/FinGPT_Benchmark/__init__.py]()

### Running Benchmarks

Each benchmark can be run separately to evaluate a model on a specific task:

```python
# Example of running sentiment analysis benchmark
from fingpt.FinGPT_Benchmark.benchmarks.fiqa import test_fiqa

# Assuming args, model, and tokenizer are already defined
results = test_fiqa(args, model, tokenizer)
```

Benchmarks return pandas DataFrames containing the evaluation results, including predictions and performance metrics.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:59-110](), [fingpt/FinGPT_Benchmark/benchmarks/fpb.py:53-104]()

## Metrics and Evaluation Standards

The FinGPT Benchmark uses several metrics to evaluate model performance, depending on the specific task:

| Task | Primary Metrics | Additional Metrics |
|------|----------------|-------------------|
| Sentiment Analysis | Accuracy, F1 Weighted | F1 Macro, F1 Micro |
| Named Entity Recognition | Classification Report | Precision, Recall, F1 per entity type |
| Relation Extraction | Precision, Recall, F1 Score | Entity-based and relation-based evaluation |
| Financial Evaluation | Accuracy | - |
| Headline Analysis | Accuracy, Binary F1 | Multi-class classification report |

These metrics provide a comprehensive assessment of a model's capabilities across different financial NLP tasks, with an emphasis on practical performance in financial contexts.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:103-108](), [fingpt/FinGPT_Benchmark/benchmarks/ner.py:92](), [fingpt/FinGPT_Benchmark/benchmarks/finred.py:94-101](), [fingpt/FinGPT_Benchmark/benchmarks/headline.py:73-82]()

## Practical Considerations

When using the FinGPT Benchmark, it's important to note several practical considerations:

1. **GPU Memory Usage**: Benchmark modules include `torch.cuda.empty_cache()` calls to manage GPU memory during evaluation.
2. **Long Text Handling**: Maximum sequence lengths can be adjusted in the args parameter to handle longer financial texts.
3. **Output Format**: Benchmark modules extract model predictions from generated text, typically following an "Answer: " pattern.
4. **Multiple Templates**: Some benchmarks support multiple prompt templates for robust evaluation (using multi-template testing).

The benchmark is designed to be compatible with any language model that follows the Hugging Face Transformers API, making it suitable for evaluating a wide range of financial language models.

Sources: [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:96](), [fingpt/FinGPT_Benchmark/benchmarks/fiqa.py:113-175]()

---

