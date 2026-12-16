<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-BERT-wwm · page 4 Training Data and Process · fetched 2026-11-19 -->

# Training Data and Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This document provides a detailed overview of the training data sources and training process used in the development of the Chinese BERT-wwm model family. It covers the datasets used, the whole word masking strategy, training configurations, and hardware environments. For information about model architecture, see [Model Architecture](#2), and for integration methods, refer to [Model Integration Guide](#5).

## Training Data Sources

The Chinese BERT-wwm model family uses two main data sources of varying sizes and compositions:

### Chinese Wikipedia Corpus

The original BERT-wwm model was trained on Chinese Wikipedia, which contains approximately 0.4 billion tokens.

### Extended Data (EXT)

Later models (BERT-wwm-ext, RoBERTa-wwm-ext, and RoBERTa-wwm-ext-large) were trained on a significantly larger corpus with 5.4 billion tokens, which includes:

- Chinese Wikipedia (simplified and traditional)
- Other Chinese encyclopedias
- News articles
- Question-answering (Q&A) websites

The following table compares the training data used for each model:

| Model | Data Source | Token Count |
|-------|-------------|-------------|
| BERT-wwm | Chinese Wikipedia | 0.4B |
| BERT-wwm-ext | Wikipedia + Extended Data | 5.4B |
| RoBERTa-wwm-ext | Wikipedia + Extended Data | 5.4B |
| RoBERTa-wwm-ext-large | Wikipedia + Extended Data | 5.4B |
| RBT3 | Wikipedia + Extended Data | 5.4B |
| RBTL3 | Wikipedia + Extended Data | 5.4B |

Sources: [README.md:133-134](), [README_EN.md:191-191]()

## Whole Word Masking Approach

### Masking Strategy Overview

The Chinese BERT-wwm models use the Whole Word Masking (WWM) strategy, which was introduced by Google as an improvement over the original BERT's WordPiece masking.

In the original BERT, Chinese characters are tokenized individually, and masking is applied randomly to these individual characters. With WWM, if any character within a word gets masked, all other characters in the same word are also masked.

The diagram below illustrates the difference between original BERT masking and Whole Word Masking:

```mermaid
flowchart TD
    subgraph "Original Text"
        ot["使用语言模型来预测下一个词的probability。"]
    end
    
    subgraph "Tokenized Text"
        tt["使用 语言 模型 来 预测 下 一个 词 的 probability 。"]
    end
    
    subgraph "Original BERT Masking"
        bm["使 用 语 言 [MASK] 型 来 [MASK] 测 下 一 个 词 的 pro [MASK] ##lity 。"]
    end
    
    subgraph "Whole Word Masking"
        wwm["使 用 语 言 [MASK] [MASK] 来 [MASK] [MASK] 下 一 个 词 的 [MASK] [MASK] [MASK] 。"]
    end
    
    ot --> tt
    tt --> bm
    tt --> wwm
```

Sources: [README.md:89-109](), [README_EN.md:68-93]()

### Chinese Word Segmentation

To implement WWM for Chinese text, a proper word segmentation tool is necessary. The Chinese BERT-wwm models use [HIT-LTP (Language Technology Platform)](http://ltp.ai) from Harbin Institute of Technology to segment Chinese text into words before applying masking.

Sources: [README.md:98-98](), [README_EN.md:90-91]()

## Training Process Details

### Training Configuration

The following table outlines the key training configurations for each model:

| Model | Training Steps | Sequence Length | Batch Size | Optimizer | Device |
|-------|----------------|-----------------|------------|-----------|--------|
| BERT-wwm | 100K + 100K | 128 → 512 | 2,560 → 384 | LAMB | TPU v3 |
| BERT-wwm-ext | 1M + 400K | 128 → 512 | 2,560 → 384 | LAMB | TPU v3 |
| RoBERTa-wwm-ext | 1M | 512 | 384 | AdamW | TPU v3 |
| RoBERTa-wwm-ext-large | 2M | 512 | 512 | AdamW | TPU Pod v3-32 |

Notes:
- For BERT-wwm and BERT-wwm-ext, training was done in two phases: first with maximum sequence length of 128, then with maximum length of 512
- RoBERTa models were trained directly with maximum sequence length of 512
- LAMB optimizer was used for larger batch sizes (for BERT-wwm and BERT-wwm-ext)
- AdamW optimizer was used for RoBERTa models

Sources: [README.md:193-198](), [README_EN.md:191-197]()

### Training Hardware

The models were trained on Google Cloud TPU hardware:

- BERT-wwm: TPU v3 (128GB HBM)
- BERT-wwm-ext: TPU v3 (128GB HBM)
- RoBERTa-wwm-ext: TPU v3 (128GB HBM)
- RoBERTa-wwm-ext-large: TPU Pod v3-32 (512GB HBM)

Training the BERT-wwm model took approximately 1.5 days, while BERT-wwm-ext and other extended data models required several weeks due to the significantly larger corpus.

Sources: [README.md:451-452](), [README_EN.md:415-415]()

## Model Variants and Training Differences

The following diagram illustrates the evolutionary path of the Chinese BERT-wwm model family and highlights key differences in their training processes:

```mermaid
graph TD
    BERT["BERT-base Chinese"]
    BERT_WWM["BERT-wwm"]
    BERT_WWM_EXT["BERT-wwm-ext"]
    ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
    ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
    RBT3["RBT3 - 3 layers"]
    RBTL3["RBTL3 - 3 layers"]
    
    BERT --> |"+ Whole Word Masking"| BERT_WWM
    BERT_WWM --> |"+ Extended Data (5.4B tokens)"| BERT_WWM_EXT
    BERT_WWM_EXT --> |"+ RoBERTa training strategy\n- No NSP loss\n- Direct 512 max_len"| ROBERTA_WWM_EXT
    ROBERTA_WWM_EXT --> |"+ Large architecture\n(24-layer, 1024-hidden)"| ROBERTA_WWM_EXT_LARGE
    ROBERTA_WWM_EXT --> |"Extract 3 layers\n+ Continued training"| RBT3
    ROBERTA_WWM_EXT_LARGE --> |"Extract 3 layers\n+ Continued training"| RBTL3
```

Sources: [README.md:195-216](), [README_EN.md:193-197](), [README.md:16-17]()

### BERT-wwm

- Based on original BERT architecture (12-layer, 768-hidden, 12-heads)
- Trained on Chinese Wikipedia (0.4B tokens)
- Implements Whole Word Masking strategy using HIT-LTP for word segmentation
- Training strategy: 100K steps with max_len=128 followed by 100K steps with max_len=512
- Used LAMB optimizer with batch sizes of 2,560 and 384
- Trained on TPU v3

Sources: [README.md:193-198](), [README_EN.md:193-197]()

### BERT-wwm-ext

- Same architecture as BERT-wwm
- Trained on extended data (5.4B tokens)
- Training strategy: 1M steps with max_len=128 followed by 400K steps with max_len=512
- Used LAMB optimizer with batch sizes of 2,560 and 384
- Trained on TPU v3

Sources: [README.md:193-198](), [README_EN.md:193-197]()

### RoBERTa-wwm-ext

- Same base architecture as BERT-wwm
- Trained on extended data (5.4B tokens)
- Training strategy inspired by RoBERTa:
  - No Next Sentence Prediction (NSP) loss
  - Directly trained with max_len=512 (without the two-phase approach)
  - Extended training steps (1M steps)
- Used AdamW optimizer with batch size of 384
- Trained on TPU v3

Sources: [README.md:193-198](), [README.md:476-485](), [README_EN.md:193-197](), [README_EN.md:436-440]()

### RoBERTa-wwm-ext-large

- Large architecture (24-layer, 1024-hidden, 16-heads)
- Trained on extended data (5.4B tokens)
- Same RoBERTa-inspired training strategy:
  - No NSP loss
  - Directly trained with max_len=512
  - Extended training steps (2M steps)
- Used AdamW optimizer with batch size of 512
- Trained on TPU Pod v3-32 (equivalent to 4 TPU v3)

Sources: [README.md:193-198](), [README_EN.md:193-197]()

### Small Parameter Models (RBT3 and RBTL3)

Two small parameter models with 3 Transformer layers were also released:

- **RBT3**:
  - Initialized with the first 3 layers of RoBERTa-wwm-ext
  - Further trained for 1M steps
  - 38M parameters (37.3% of the base model size)

- **RBTL3**:
  - Initialized with the first 3 layers of RoBERTa-wwm-ext-large
  - Further trained for 1M steps
  - 61M parameters (59.8% of the base model size)

Direct use of the first three layers without additional training would result in poor performance. For example, using just the first three layers of RoBERTa-wwm-ext-large directly would only achieve 42.9/65.3 on CMRC 2018, while RBTL3 (with additional training) reaches 63.3/83.4.

Sources: [README.md:402-405](), [README_EN.md:366-369]()

## Training Data Processing Pipeline

The following diagram illustrates the data processing pipeline used for training the Chinese BERT-wwm models:

```mermaid
flowchart TD
    rawData["Raw Text Data"]
    tokenizer["Chinese Word Segmentation\n(HIT-LTP)"]
    wwmProcessor["Whole Word Masking Processor"]
    finalData["Training Data"]
    
    subgraph "Data Sources"
        wiki["Chinese Wikipedia\n(0.4B tokens)"]
        encycl["Other Encyclopedias"]
        news["News Articles"]
        qa["Q&A Websites"]
    end
    
    subgraph "Masking Strategies"
        mask1["Replace with [MASK]"]
        mask2["Keep Original Word"]
        mask3["Replace with Random Word"]
    end
    
    wiki --> rawData
    encycl --> rawData
    news --> rawData
    qa --> rawData
    
    rawData --> tokenizer
    tokenizer --> wwmProcessor
    
    mask1 --> wwmProcessor
    mask2 --> wwmProcessor
    mask3 --> wwmProcessor
    
    wwmProcessor --> finalData
    finalData --> |"Input to"| pretraining["Pre-training Process"]
```

Sources: [README.md:89-109](), [README.md:133-134](), [README_EN.md:68-93](), [README_EN.md:91-91]()

## Comparison with Other Masking Strategies

The diagram below compares the Whole Word Masking approach used in Chinese BERT-wwm with the original WordPiece masking used in Google's BERT:

```mermaid
graph TD
    subgraph "Chinese Sentence"
        original["原始文本: 使用语言模型来预测下一个词的probability。"]
    end
    
    subgraph "WordPiece Masking (Original BERT)"
        wpm1["Step 1: Character-level Tokenization"]
        wpm2["Step 2: Random Masking of Individual Characters"]
        wpm3["Result: 使 用 语 言 [MASK] 型 来 [MASK] 测 下 一 个 词 的 pro [MASK] ##lity 。"]
    end
    
    subgraph "Whole Word Masking (BERT-wwm)"
        wwm1["Step 1: Word-level Segmentation (HIT-LTP)"]
        wwm2["Step 2: Whole Word Masking"]
        wwm3["Result: 使 用 语 言 [MASK] [MASK] 来 [MASK] [MASK] 下 一 个 词 的 [MASK] [MASK] [MASK] 。"]
    end
    
    original --> wpm1
    original --> wwm1
    
    wpm1 --> wpm2 --> wpm3
    wwm1 --> wwm2 --> wwm3
```

Sources: [README.md:89-109](), [README_EN.md:68-93]()

## Training Optimization Methods

Two primary optimization methods were used during training:

### LAMB Optimizer

- Used for BERT-wwm and BERT-wwm-ext models
- Designed for training with large batch sizes
- Implementation referenced in the repository: [TensorFlow version implementation](https://github.com/ymcui/LAMB_Optimizer_TF)

### AdamW Optimizer

- Used for RoBERTa-wwm-ext and RoBERTa-wwm-ext-large models
- Default optimizer from BERT

Sources: [README.md:452-454](), [README_EN.md:415-415]()

## Training Timeline

Here's a chronological view of the model releases:

| Date | Model | Key Features |
|------|-------|-------------|
| 2019/6/20 | BERT-wwm | First release, trained on Chinese Wikipedia |
| 2019/7/30 | BERT-wwm-ext | Trained on larger corpus (5.4B tokens) |
| 2019/9/10 | RoBERTa-wwm-ext | Incorporated RoBERTa training strategies |
| 2019/10/14 | RoBERTa-wwm-ext-large | Large version (24-layer) |
| 2020/1/20 | RBT3, RBTL3 | 3-layer small models |

Sources: [README.md:69-71](), [README_EN.md:45-49]()

---

