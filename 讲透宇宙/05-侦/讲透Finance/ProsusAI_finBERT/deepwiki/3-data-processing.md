<!-- source: DeepWiki mcp.deepwiki.com · repo ProsusAI/finBERT · page 3 Data Processing · fetched 2026-11-12 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finbert/utils.py](finbert/utils.py)
- [scripts/datasets.py](scripts/datasets.py)

</details>



This document explains how FinBERT processes financial text data for sentiment analysis. It covers the data structures, processing pipeline, and key functions involved in transforming raw text into model-ready inputs. For information about preparing specific datasets, see [Dataset Preparation](#3.1). For details about using these processed data in the model, see [Model Architecture](#2).

## Overview of Data Processing Flow

The data processing system in FinBERT transforms raw financial text into features that can be used by the BERT-based model for training and prediction. The pipeline handles dataset splitting, text tokenization, feature extraction, and label mapping.

```mermaid
flowchart TD
    A["Raw Financial Text"] --> B["DataProcessor._read_tsv()"]
    B --> C["FinSentProcessor._create_examples()"]
    C --> D["InputExample Objects"]
    D --> E["convert_examples_to_features()"]
    E --> F["InputFeatures Objects"]
    F --> G["BERT Model Input"]
    
    H["Dataset Splitting (datasets.py)"] --> I["train.csv / validation.csv / test.csv"]
    I --> B
    
    subgraph "Feature Conversion"
        E --> E1["Tokenization"]
        E1 --> E2["Special Token Addition [CLS], [SEP]"]
        E2 --> E3["Convert to IDs"]
        E3 --> E4["Create Attention Masks"]
        E4 --> E5["Padding"]
        E5 --> E6["Label Mapping"]
    end
```

Sources: [finbert/utils.py:24-204](), [scripts/datasets.py:1-20]()

## Key Data Structures

FinBERT uses several custom classes to represent and process data:

### InputExample

The `InputExample` class represents a single training or testing instance:

```
InputExample:
- guid: Unique identifier for the example (e.g., "train-123")
- text: The financial text to analyze
- label: Sentiment label ("positive", "negative", "neutral")
- agree: Inter-annotator agreement level (optional)
```

Sources: [finbert/utils.py:27-47]()

### InputFeatures

The `InputFeatures` class holds the processed features that are directly fed into the model:

```
InputFeatures:
- input_ids: Token IDs (numerical representation of tokens)
- attention_mask: Indicates which tokens should be attended to (1) vs padding (0)
- token_type_ids: Segment identifiers (all 0 for single sequence tasks)
- label_id: Numerical representation of the label
- agree: Inter-annotator agreement level
```

Sources: [finbert/utils.py:50-60]()

### Data Processors

FinBERT uses two processor classes to handle data loading and preparation:

1. `DataProcessor`: Base class with a utility method `_read_tsv()` that reads tab-separated files
2. `FinSentProcessor`: Financial sentiment-specific processor that:
   - Loads data files from specified directories
   - Creates `InputExample` objects
   - Provides the label set ["positive", "negative", "neutral"]

Sources: [finbert/utils.py:63-115]()

## Dataset Preparation and Splitting

The script `datasets.py` handles the initial dataset preparation:

```mermaid
flowchart LR
    A["Input CSV (.@-separated)"] --> B["pandas.read_csv()"]
    B --> C["train_test_split (80/20)"]
    C --> D["Training Data (80%)"]
    C --> E["Test Data (20%)"]
    D --> F["train_test_split (90/10)"]
    F --> G["Final Training Data (72%)"]
    F --> H["Validation Data (8%)"]
    
    G --> I["train.csv"]
    H --> J["validation.csv"]
    E --> K["test.csv"]
```

The script:
1. Takes a raw data file with financial text and sentiment labels
2. Splits it into train (72%), validation (8%), and test (20%) sets
3. Saves each split as a tab-separated CSV file

Sources: [scripts/datasets.py:1-20]()

## Text Processing and Feature Extraction

The core of FinBERT's data processing is the `convert_examples_to_features` function, which transforms `InputExample` objects into model-ready `InputFeatures`:

```mermaid
flowchart TD
    A["InputExample"] --> B["Tokenize Text"]
    B --> C["Truncate if > max_seq_length"]
    C --> D["Add Special Tokens ([CLS], [SEP])"]
    D --> E["Create Token Type IDs"]
    E --> F["Convert Tokens to IDs"]
    F --> G["Create Attention Mask"]
    G --> H["Add Padding"]
    H --> I["Map Labels to IDs"]
    I --> J["Create InputFeatures"]
```

Key aspects of this process:

1. **Tokenization**: The text is tokenized using BERT's WordPiece tokenizer
2. **Truncation Strategy**: Long sequences are truncated by keeping the first quarter and last three quarters of tokens
3. **Special Tokens**: [CLS] token is added at the beginning and [SEP] at the end
4. **Padding**: Sequences are padded to the maximum sequence length
5. **Label Mapping**: Text labels are converted to numeric IDs (positive=0, negative=1, neutral=2)

Sources: [finbert/utils.py:118-204]()

## Prediction Pipeline

For making predictions on new text, FinBERT provides the `get_prediction` function:

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenize"]
    B --> C["Add Special Tokens"]
    C --> D["Generate Masks"]
    D --> E["Convert to Tensors"]
    E --> F["Model Inference"]
    F --> G["Apply Softmax"]
    G --> H["Sentiment Probabilities"]
```

This function:
1. Processes a single text input through the same tokenization pipeline
2. Converts the processed input to PyTorch tensors
3. Runs the model to get predictions
4. Applies softmax to get probability distributions across sentiment classes

Sources: [finbert/utils.py:243-285]()

## Evaluation Metrics

The `get_metrics` function calculates performance metrics for sentiment analysis:

- Overall accuracy
- Per-class precision, recall, and F1-scores (for positive, negative, and neutral sentiments)

This function helps evaluate the model's performance on test data and provides insights into how well it handles different sentiment categories.

Sources: [finbert/utils.py:218-240]()

## Usage in the FinBERT Workflow

Data processing is integrated into FinBERT's workflow as follows:

1. **Dataset Preparation**: Using `datasets.py` to split raw data into train/validation/test sets
2. **Training Data Loading**: `FinSentProcessor` loads and processes datasets
3. **Feature Extraction**: `convert_examples_to_features` transforms examples into model inputs
4. **Evaluation**: Processed test data is used with `get_metrics` to evaluate model performance
5. **Inference**: New texts are processed with `get_prediction` for sentiment analysis

For specific usage examples of these processing components, see the [Training](#4.1) and [Prediction](#4.2) documentation pages.

Sources: [finbert/utils.py:27-285](), [scripts/datasets.py:1-20]()

---

