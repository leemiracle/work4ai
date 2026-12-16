<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-BERT-wwm · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pics/header.png](pics/header.png)

</details>



This page provides a comprehensive overview of the Chinese BERT with Whole Word Masking (BERT-wwm) project, which offers a family of pre-trained language models specifically optimized for Chinese natural language processing tasks. The repository contains multiple variants of pre-trained models that implement the Whole Word Masking technique for Chinese text, advancing beyond the character-level masking used in the original BERT.

For details about model integration methods, please see [Model Integration Guide](#5), and for comprehensive performance evaluations across different NLP tasks, see [Performance Evaluation](#6).

## Purpose and Scope

The Chinese BERT-wwm project aims to:

1. Provide Chinese pre-trained language models that implement Whole Word Masking
2. Improve performance on Chinese NLP tasks by better handling of word-level semantics
3. Offer various model variants with different parameter sizes and training approaches
4. Establish benchmarks across multiple Chinese NLP tasks

Sources: [README.md:16-21](), [README_EN.md:3-4]()

## Model Family Overview

The repository contains several pre-trained language models that build upon each other:

```mermaid
graph TD
    BERT["BERT-base, Chinese<br>(Google)"] --> BERT_WWM["BERT-wwm<br>(Base model with<br>Whole Word Masking)"]
    BERT_WWM --> BERT_WWM_EXT["BERT-wwm-ext<br>(+ Extended data)"]
    BERT_WWM --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext<br>(+ RoBERTa training<br>+ Extended data)"]
    ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large<br>(Large model<br>24-layer, 1024-hidden)"]
    
    ROBERTA_WWM_EXT --> RBT3["RBT3<br>(RoBERTa-wwm-ext<br>3-layer version)"]
    ROBERTA_WWM_EXT_LARGE --> RBTL3["RBTL3<br>(RoBERTa-wwm-ext-large<br>3-layer version)"]
```

Sources: [README.md:112-125](), [README.md:186-197](), [README_EN.md:186-197]()

## Whole Word Masking Technique

Whole Word Masking (WWM) is an improvement over the original BERT masking strategy. While the original BERT model masks individual tokens (which could be part of a word), WWM ensures that if any part of a word is masked, the entire word will be masked. For Chinese text, this provides a significant improvement as it better preserves the semantic integrity of words.

```mermaid
graph LR
    subgraph "WordPiece Masking (Original BERT)"
        original["使 用 语 言 [MASK] 型 来 [MASK] 测 下 一 个 词 的 pro [MASK] ##lity 。"]
    end
    
    subgraph "Whole Word Masking (BERT-wwm)"
        wwm["使 用 语 言 [MASK] [MASK] 来 [MASK] [MASK] 下 一 个 词 的 [MASK] [MASK] [MASK] 。"]
    end
    
    text["Original Text:<br>使用语言模型来预测下一个词的probability。"]
    
    text --> original
    text --> wwm
```

In the above example:
- In original BERT, only portions of the words "模型" (model), "预测" (predict), and "probability" are masked
- In BERT-wwm, the entire words are masked, preserving word integrity

Sources: [README.md:89-108](), [README_EN.md:67-84]()

## Model Variants and Parameters

The repository offers several model variants with different characteristics:

| Model | Type | Layers | Hidden Size | Heads | Parameters | Training Data | Masking Strategy | Training Steps |
|-------|------|--------|-------------|-------|------------|--------------|------------------|---------------|
| BERT-wwm | Base | 12 | 768 | 12 | 110M | Wikipedia (0.4B tokens) | Whole Word | 100K+100K |
| BERT-wwm-ext | Base | 12 | 768 | 12 | 110M | Wikipedia + Ext (5.4B tokens) | Whole Word | 1M+400K |
| RoBERTa-wwm-ext | Base | 12 | 768 | 12 | 110M | Wikipedia + Ext (5.4B tokens) | Whole Word | 1M |
| RoBERTa-wwm-ext-large | Large | 24 | 1024 | 16 | 325M | Wikipedia + Ext (5.4B tokens) | Whole Word | 2M |
| RBT3 | Small | 3 | 768 | 12 | 38M (37.3%) | Wikipedia + Ext (5.4B tokens) | Whole Word | - |
| RBTL3 | Small | 3 | 1024 | 16 | 61M (59.8%) | Wikipedia + Ext (5.4B tokens) | Whole Word | - |

Note: "Ext" refers to extended data that includes other encyclopedias, news, and Q&A data beyond Wikipedia.

Sources: [README.md:204-218](), [README_EN.md:186-197](), [README.md:112-131](), [README.md:382-405]()

## Integration Methods

The models can be easily accessed through three main methods:

```mermaid
graph TD
    subgraph "Integration Methods"
        HF["Hugging Face<br>Transformers"]
        PH["PaddleHub"]
        DIRECT["Direct Download<br>TensorFlow/PyTorch"]
    end
    
    subgraph "Hugging Face Usage"
        HF --> |"BertTokenizer.from_pretrained(MODEL_NAME)<br>BertModel.from_pretrained(MODEL_NAME)"| USER1["End User"]
    end
    
    subgraph "PaddleHub Usage"
        PH --> |"import paddlehub as hub<br>module = hub.Module(name=MODULE_NAME)"| USER2["End User"]
    end
    
    subgraph "Direct Usage"
        DIRECT --> |"Download ZIP files<br>Load model weights manually"| USER3["End User"]
    end
```

### Model Identifiers

| Model | Hugging Face MODEL_NAME | PaddleHub MODULE_NAME |
|-------|-------------------------|----------------------|
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large | chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext | chinese-roberta-wwm-ext |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext | chinese-bert-wwm-ext |
| BERT-wwm | hfl/chinese-bert-wwm | chinese-bert-wwm |
| RBT3 | hfl/rbt3 | rbt3 |
| RBTL3 | hfl/rbtl3 | rbtl3 |

Sources: [README.md:162-202](), [README_EN.md:140-179]()

## Performance Overview

The models have been evaluated on a wide range of Chinese NLP tasks, including:

1. Machine Reading Comprehension (CMRC 2018, DRCD, CJRC)
2. Natural Language Inference (XNLI)
3. Sentiment Analysis (ChnSentiCorp)
4. Sentence Matching (LCQMC, BQ Corpus)
5. Text Classification (THUCNews)
6. Named Entity Recognition

The general performance trends show:

- RoBERTa-wwm-ext-large consistently achieves the best results across all tasks
- Whole Word Masking models outperform the original BERT-base Chinese model
- Extended training data significantly improves performance
- Even the smaller models (RBT3, RBTL3) maintain competitive performance with much fewer parameters

Sample performance highlights (accuracy/F1 on test sets):

| Model | CMRC 2018 | XNLI | ChnSentiCorp |
|-------|-----------|------|--------------|
| BERT-base, Chinese | 70.0/87.0 | 77.8 | 95.0 |
| BERT-wwm | 70.5/87.4 | 78.2 | 95.4 |
| BERT-wwm-ext | 71.4/87.7 | 78.7 | 95.3 |
| RoBERTa-wwm-ext | 72.6/89.4 | 78.8 | 95.6 |
| RoBERTa-wwm-ext-large | 74.2/90.6 | 81.2 | 95.8 |

For detailed performance metrics across all tasks, see [Performance Evaluation](#6).

Sources: [README.md:226-378](), [README_EN.md:200-370]()

## Development Background

The Chinese BERT-wwm models were developed by the Joint Laboratory of HFL (Harbin Institute of Technology and iFLYTEK Research). The research is documented in the paper "Pre-Training with Whole Word Masking for Chinese BERT" published in IEEE/ACM Transactions on Audio, Speech, and Language Processing.

The models build upon Google's original BERT implementation and incorporate techniques from RoBERTa while adapting them specifically for Chinese language processing.

Sources: [README.md:16-22](), [README_EN.md:6-8]()

---

