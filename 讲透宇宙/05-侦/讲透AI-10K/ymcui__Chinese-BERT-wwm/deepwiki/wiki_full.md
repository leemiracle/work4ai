# Page: Overview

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

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This document provides a comprehensive overview of the Chinese BERT-wwm model family architecture, including the base architecture, technical specifications, and relationships between different model variants. For information about the Whole Word Masking technique itself, see [Whole Word Masking](#3), and for training data details, see [Training Data and Process](#4).

## Model Family Overview

The Chinese BERT-wwm repository includes several pre-trained language models that build upon the original BERT architecture with whole word masking techniques for Chinese. These models differ in terms of training data, training methodology, and model size.

### Model Evolution and Relationships

The following diagram illustrates the evolutionary relationships between the different models in the Chinese BERT-wwm family:

```mermaid
graph TD
    BERT["BERT-base, Chinese<br>(Google)"] --> BERT_WWM["BERT-wwm<br>(Base model with<br>Whole Word Masking)"]
    BERT_WWM --> BERT_WWM_EXT["BERT-wwm-ext<br>(+ Extended data)"]
    BERT_WWM --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext<br>(+ RoBERTa training<br>+ Extended data)"]
    ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large<br>(Large model<br>24-layer, 1024-hidden)"]
    
    ROBERTA_WWM_EXT --> RBT3["RBT3<br>(RoBERTa-wwm-ext<br>3-layer version)"]
    ROBERTA_WWM_EXT_LARGE --> RBTL3["RBTL3<br>(RoBERTa-wwm-ext-large<br>3-layer version)"]
```

Sources: [README.md:72-125](), [README.md:204-219](), [README_EN.md:99-111]()

## Base Architecture 

All models in the Chinese BERT-wwm family are based on the Transformer architecture originally introduced in BERT. The models come in different sizes with varying parameters:

### Model Sizes and Parameters

| Model Type | Layers | Hidden Size | Attention Heads | Parameters |
|------------|--------|-------------|-----------------|------------|
| BERT-base variants | 12 | 768 | 12 | 110M |
| BERT-large variants | 24 | 1024 | 16 | 330M |
| Small models (RBT3/RBTL3) | 3 | 768/1024 | 12/16 | 38M/61M |

The core architecture follows the original BERT design with multi-headed self-attention mechanism, feed-forward networks, and layer normalization. The key innovation is the application of whole word masking specifically tailored for Chinese language processing.

```mermaid
graph TD
    subgraph "BERT-wwm Architecture"
        Input["Input Embeddings<br>(Token + Position + Segment)"] --> Encoder
        Encoder --> Output["Output Representations"]
        
        subgraph "Encoder"
            L1["Transformer Layer 1"] --> L2["Transformer Layer 2"]
            L2 --> L3["..."]
            L3 --> L4["Transformer Layer N"]
            
            subgraph "Transformer Layer"
                Attention["Multi-Head<br>Self-Attention"] --> Add1["Add & Norm"]
                Add1 --> FFN["Feed-Forward<br>Network"]
                FFN --> Add2["Add & Norm"]
            end
        end
    end
```

Sources: [README.md:114-115](), [README_EN.md:97-98]()

## Technical Differences Between Models

The following table highlights the key technical differences between the models in the Chinese BERT-wwm family:

| Attribute | BERT<sup>Google</sup> | BERT-wwm | BERT-wwm-ext | RoBERTa-wwm-ext | RoBERTa-wwm-ext-large |
|-----------|-------|---------|-------------|----------------|----------------------|
| Masking Strategy | WordPiece | Whole Word | Whole Word | Whole Word | Whole Word |
| Model Type | base | base | base | base | large |
| Training Data | Chinese Wikipedia (0.4B tokens) | Chinese Wikipedia (0.4B tokens) | Wikipedia + Extended data (5.4B tokens) | Wikipedia + Extended data (5.4B tokens) | Wikipedia + Extended data (5.4B tokens) |
| Training Steps | ? | 100K<sup>MAX128</sup> + 100K<sup>MAX512</sup> | 1M<sup>MAX128</sup> + 400K<sup>MAX512</sup> | 1M<sup>MAX512</sup> | 2M<sup>MAX512</sup> |
| Batch Size | ? | 2,560 / 384 | 2,560 / 384 | 384 | 512 |
| Optimizer | AdamW | LAMB | LAMB | AdamW | AdamW |
| NSP Task | Yes | Yes | Yes | No | No |
| Vocabulary Size | 21,128 | 21,128 | 21,128 | 21,128 | 21,128 |

Sources: [README.md:204-219](), [README_EN.md:186-198]()

## Masking Strategy Comparison

A key innovation in these models is the masking strategy. The following diagram illustrates the difference between the original WordPiece masking in BERT and the Whole Word Masking approach used in BERT-wwm models:

```mermaid
graph TD
    subgraph "Masking Strategies"
        subgraph "WordPiece Masking (Original BERT)"
            Original["Original Text:<br>'使用语言模型来预测下一个词的probability'"] --> Tokenized1["Tokenized: '使 用 语 言 模 型 来 预 测 下 一 个 词 的 pro ##bability'"]
            Tokenized1 --> Masked1["Masked: '使 用 语 言 [MASK] 型 来 [MASK] 测 下 一 个 词 的 pro [MASK] ##lity'"]
        end
        
        subgraph "Whole Word Masking (BERT-wwm)"
            Original2["Original Text:<br>'使用语言模型来预测下一个词的probability'"] --> Tokenized2["Tokenized & Segmented:<br>'使用 语言 模型 来 预测 下 一个 词 的 probability'"]
            Tokenized2 --> Masked2["Masked: '使用 语言 [MASK] [MASK] 来 [MASK] [MASK] 下 一个 词 的 [MASK] [MASK] [MASK]'"]
        end
    end
```

In Whole Word Masking, if any part of a word is masked, the entire word is masked. This is particularly important for Chinese language processing, where:
1. The original BERT treats each Chinese character independently
2. BERT-wwm uses Chinese Word Segmentation (via [HIT-LTP](http://ltp.ai)) to identify whole words
3. When a word is selected for masking, all tokens that are part of that word are masked together

Sources: [README.md:89-108](), [README_EN.md:68-84]()

## RoBERTa-wwm Specific Changes

The RoBERTa-wwm-ext models incorporate additional changes inspired by the RoBERTa approach:

1. Removal of Next Sentence Prediction (NSP) loss
2. Direct training with max_len=512 (instead of first max_len=128 then max_len=512)
3. Extended training steps
4. Different optimizer choice (AdamW instead of LAMB)

Note that despite the name, these are not true RoBERTa models, but rather BERT models trained with RoBERTa-like training methodology. This is why they should be loaded using `BertTokenizer` and `BertModel` classes, not the RoBERTa equivalents.

Sources: [README.md:476-486](), [README_EN.md:435-441]()

## Small Parameter Models

The repository also includes smaller, more efficient models with fewer parameters:

```mermaid
graph TD
    subgraph "Small Model Architecture"
        RBT3["RBT3<br>(3-layer RoBERTa-wwm-ext)<br>38M parameters (37.3%)<br>of original size"]
        RBTL3["RBTL3<br>(3-layer RoBERTa-wwm-ext-large)<br>61M parameters (59.8%)<br>of original size"]
        
        Original1["RoBERTa-wwm-ext<br>(12 layers, 102M params)"] --> RBT3
        Original2["RoBERTa-wwm-ext-large<br>(24 layers, 325M params)"] --> RBTL3
    end
```

These models were created by:
1. Initializing with the first 3 layers of their respective full-sized models
2. Continuing training for an additional 1M steps
3. The resulting models retain approximately 93-94% of the performance of the full models on average, while using only 37-60% of the parameters

Sources: [README.md:381-407](), [README_EN.md:343-370]()

## Model Loading and Usage

The models can be loaded through several methods:

### Hugging Face Transformers Integration

```python
# All models use BertTokenizer and BertModel (even RoBERTa variants)
from transformers import BertTokenizer, BertModel

tokenizer = BertTokenizer.from_pretrained("MODEL_NAME")
model = BertModel.from_pretrained("MODEL_NAME")
```

Where MODEL_NAME corresponds to the following identifiers:
- RoBERTa-wwm-ext-large: "hfl/chinese-roberta-wwm-ext-large"
- RoBERTa-wwm-ext: "hfl/chinese-roberta-wwm-ext"
- BERT-wwm-ext: "hfl/chinese-bert-wwm-ext"
- BERT-wwm: "hfl/chinese-bert-wwm"
- RBT3: "hfl/rbt3"
- RBTL3: "hfl/rbtl3"

Sources: [README.md:162-182](), [README_EN.md:141-159]()

### PaddleHub Integration

```python
import paddlehub as hub
module = hub.Module(name="MODULE_NAME")
```

Where MODULE_NAME corresponds to the appropriate model identifier in PaddleHub.

Sources: [README.md:183-201](), [README_EN.md:161-179]()

## Implementation Details

The models in this repository are implemented using TensorFlow and are based on the original Google BERT repository. The direct download packages include the following files:

```
chinese_wwm_L-12_H-768_A-12.zip
    |- bert_model.ckpt      # Model weights
    |- bert_model.meta      # Meta info
    |- bert_model.index     # Index info
    |- bert_config.json     # Config file
    |- vocab.txt            # Vocabulary
```

The `bert_config.json` and `vocab.txt` files are identical to the original Google Chinese BERT, maintaining compatibility while improving performance with the whole word masking approach.

Sources: [README.md:146-160](), [README_EN.md:126-138]()

---

# Page: BERT-wwm Base Models

# BERT-wwm Base Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This document provides a detailed technical explanation of the original BERT-wwm (Whole Word Masking) and BERT-wwm-ext (Extended) base models for Chinese natural language processing. For information about RoBERTa-wwm models, see [RoBERTa-wwm Models](#2.2). For information about small parameter models like RBT3, see [Small Parameter Models](#2.3).

## Overview

BERT-wwm base models are pre-trained language models that employ a whole word masking strategy rather than the standard WordPiece masking used in the original BERT. This family includes:

1. **BERT-wwm**: The original whole word masking model trained on Chinese Wikipedia (0.4B tokens)
2. **BERT-wwm-ext**: An enhanced version trained on extended data sources (5.4B tokens)

Both models maintain the same architecture as BERT-base (12-layer, 768-hidden, 12-heads, 110M parameters), but differ in their pre-training approach and data.

Sources: [README.md:89-93](), [README.md:112-116]()

## Model Architecture

BERT-wwm base models retain the same architecture as the original BERT-base by Google but differ in their masking strategy during pre-training. The models are constructed with 12 Transformer layers, 768 hidden dimensions, and 12 attention heads, totaling approximately 110M parameters.

```mermaid
graph TD
    subgraph "BERT-wwm Base Models"
        BERTwwm["BERT-wwm"]
        BERTwwmExt["BERT-wwm-ext"]
    end
    
    subgraph "Architecture"
        L12["12 Transformer Layers"]
        H768["768 Hidden Dimensions"]
        A12["12 Attention Heads"]
        P110M["110M Parameters"]
    end
    
    BERTwwm --> L12
    BERTwwm --> H768
    BERTwwm --> A12
    BERTwwm --> P110M
    
    BERTwwmExt --> L12
    BERTwwmExt --> H768
    BERTwwmExt --> A12
    BERTwwmExt --> P110M
```

Sources: [README.md:112-116](), [README.md:204-217]()

## Whole Word Masking Strategy

The key innovation in BERT-wwm models is the whole word masking strategy. In standard BERT, Chinese text is segmented at the character level, and individual characters may be randomly masked during pre-training. In contrast, BERT-wwm uses Chinese word segmentation (via the HIT-LTP tool) and masks all characters belonging to the same word.

```mermaid
graph TD
    subgraph "Masking Comparison"
        Original["Original Text:\n使用语言模型来预测下一个词的probability。"]
        
        subgraph "Standard BERT"
            BERTTokenization["Character Tokenization:\n使 用 语 言 模 型 来 预 测 下 一 个 词 的 probability 。"]
            BERTMasking["Random Character Masking:\n使 用 语 言 [MASK] 型 来 [MASK] 测 下 一 个 词 的 pro [MASK] ##lity 。"]
        end
        
        subgraph "BERT-wwm"
            WWMTokenization["Word Segmentation:\n使用 语言 模型 来 预测 下 一个 词 的 probability 。"]
            WWMMasking["Whole Word Masking:\n使用 语言 [MASK] [MASK] 来 [MASK] [MASK] 下 一个 词 的 [MASK] [MASK] [MASK] 。"]
        end
        
        Original --> BERTTokenization
        Original --> WWMTokenization
        BERTTokenization --> BERTMasking
        WWMTokenization --> WWMMasking
    end
```

Sources: [README.md:89-108]()

## Training Data Comparison

A significant difference between BERT-wwm and BERT-wwm-ext is the training data used:

| Model | Training Data | Tokens |
|-------|---------------|--------|
| BERT-wwm | Chinese Wikipedia | 0.4B |
| BERT-wwm-ext | Wikipedia + Other encyclopedias, news, Q&A | 5.4B |

This extended training dataset allows BERT-wwm-ext to achieve better performance across various NLP tasks.

Sources: [README.md:133](), [README.md:204-217]()

## Training Process

Both BERT-wwm models were trained on Google TPU v3 hardware using the LAMB optimizer, which is designed for larger batch sizes.

```mermaid
flowchart TD
    subgraph "BERT-wwm Training Process"
        Init["Initialization\nfrom BERT-base Chinese weights"] --> Phase1["Phase 1\nSequence Length = 128\n100K Steps"]
        Phase1 --> Phase2["Phase 2\nSequence Length = 512\n100K Steps"]
        Phase2 --> Final["Final BERT-wwm Model"]
    end
    
    subgraph "BERT-wwm-ext Training Process"
        InitExt["Initialization\nfrom BERT-base Chinese weights"] --> Phase1Ext["Phase 1\nSequence Length = 128\n1M Steps"]
        Phase1Ext --> Phase2Ext["Phase 2\nSequence Length = 512\n400K Steps"]
        Phase2Ext --> FinalExt["Final BERT-wwm-ext Model"]
    end
```

Training specifics:
- BERT-wwm: Trained for 100K steps (max_len=128) + 100K steps (max_len=512) with batch size 2,560/384
- BERT-wwm-ext: Trained for 1M steps (max_len=128) + 400K steps (max_len=512) with batch size 2,560/384

Sources: [README.md:204-217](), [README.md:450-453]()

## Performance Comparison

BERT-wwm base models show performance improvements over the original BERT-base Chinese on various NLP tasks. Below are some key results (showing maximum and average values in parentheses):

### Machine Reading Comprehension (CMRC 2018)
| Model | Development (EM/F1) | Test (EM/F1) | Challenge (EM/F1) |
|-------|---------------------|--------------|-------------------|
| BERT-base | 65.5 (64.4) / 84.5 (84.0) | 70.0 (68.7) / 87.0 (86.3) | 18.6 (17.0) / 43.3 (41.3) |
| BERT-wwm | 66.3 (65.0) / 85.6 (84.7) | 70.5 (69.1) / 87.4 (86.7) | 21.0 (19.3) / 47.0 (43.9) |
| BERT-wwm-ext | 67.1 (65.6) / 85.7 (85.0) | 71.4 (70.0) / 87.7 (87.0) | 24.0 (20.0) / 47.3 (44.6) |

### Natural Language Inference (XNLI)
| Model | Development (Accuracy) | Test (Accuracy) |
|-------|------------------------|-----------------|
| BERT-base | 77.8 (77.4) | 77.8 (77.5) |
| BERT-wwm | 79.0 (78.4) | 78.2 (78.0) |
| BERT-wwm-ext | 79.4 (78.6) | 78.7 (78.3) |

Sources: [README.md:246-275](), [README.md:307-317]()

## Model Integration

The BERT-wwm base models can be easily integrated into existing workflows through several methods:

```mermaid
graph TD
    subgraph "Integration Methods"
        HF["Hugging Face\nTransformers"]
        PH["PaddleHub"]
        DD["Direct Download"]
    end
    
    subgraph "BERT-wwm Models"
        BERTwwm["BERT-wwm"]
        BERTwwmExt["BERT-wwm-ext"]
    end
    
    BERTwwm --> HF
    BERTwwmExt --> HF
    
    BERTwwm --> PH
    BERTwwmExt --> PH
    
    BERTwwm --> DD
    BERTwwmExt --> DD
    
    HF --> HFCode["tokenizer = BertTokenizer.from_pretrained(MODEL_NAME)\nmodel = BertModel.from_pretrained(MODEL_NAME)"]
    PH --> PHCode["import paddlehub as hub\nmodule = hub.Module(name=MODULE_NAME)"]
    DD --> DDFiles["bert_model.ckpt\nbert_model.meta\nbert_model.index\nbert_config.json\nvocab.txt"]
```

### Hugging Face Transformers Integration

```python
# For BERT-wwm
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-bert-wwm")
model = BertModel.from_pretrained("hfl/chinese-bert-wwm")

# For BERT-wwm-ext
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-bert-wwm-ext")
model = BertModel.from_pretrained("hfl/chinese-bert-wwm-ext")
```

### PaddleHub Integration

```python
# For BERT-wwm
import paddlehub as hub
module = hub.Module(name="chinese-bert-wwm")

# For BERT-wwm-ext
import paddlehub as hub
module = hub.Module(name="chinese-bert-wwm-ext")
```

### Direct Download

Both models can be downloaded directly in TensorFlow or PyTorch format from Google Drive or Baidu Pan. The downloaded package contains:
- `bert_model.ckpt` (Model weights)
- `bert_model.meta` (Meta info)
- `bert_model.index` (Index info)
- `bert_config.json` (Config file)
- `vocab.txt` (Vocabulary)

Sources: [README.md:162-170](), [README.md:174-180](), [README.md:183-201](), [README.md:145-159]()

## Model Comparison

The following table compares the base models released in this project:

| Feature | BERT-base Chinese | BERT-wwm | BERT-wwm-ext |
|---------|------------------|----------|--------------|
| Masking Strategy | WordPiece | Whole Word | Whole Word |
| Training Data | Wikipedia (0.4B) | Wikipedia (0.4B) | Wikipedia + Ext (5.4B) |
| Training Steps | ? | 100K+100K | 1M+400K |
| Batch Size | ? | 2,560/384 | 2,560/384 |
| Optimizer | AdamW | LAMB | LAMB |
| Vocabulary | 21,128 tokens | Same as BERT | Same as BERT |
| Initialization | Random | BERT weights | BERT weights |

Sources: [README.md:204-217]()

## Usage Recommendations

Based on performance evaluations across multiple tasks, here are some recommendations for using BERT-wwm base models:

1. BERT-wwm-ext generally performs better than BERT-wwm due to its larger training data
2. For formal text (e.g., news, official documents), BERT-wwm models perform well
3. For long text tasks like reading comprehension or document classification, BERT-wwm models show advantages
4. Both models can handle Traditional Chinese text better than ERNIE
5. When fine-tuning, use learning rates similar to those used for original BERT (typically 2e-5 to 4e-5)

Sources: [README.md:410-416]()

## Download Links

Both models are available for download in TensorFlow and PyTorch formats:

| Model | Format | Google Drive | Baidu Pan |
|-------|--------|--------------|-----------|
| BERT-wwm | TensorFlow | Available | Available (pw: qfh8) |
| BERT-wwm | PyTorch | Available | - |
| BERT-wwm-ext | TensorFlow | Available | Available (pw: wgnt) |
| BERT-wwm-ext | PyTorch | Available | - |

Sources: [README.md:126-128]()

---

# Page: RoBERTa-wwm Models

# RoBERTa-wwm Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document describes the RoBERTa-wwm family of Chinese pre-trained language models, specifically focusing on RoBERTa-wwm-ext and RoBERTa-wwm-ext-large variants. These models combine the whole word masking technique with training improvements inspired by RoBERTa. For information about the base BERT-wwm models, see [BERT-wwm Base Models](#2.1).

Sources: [README.md:16-16](), [README.md:485-485]()

## Model Overview

The RoBERTa-wwm models represent an evolution in Chinese pre-trained language models, integrating the whole word masking approach with optimized training strategies from RoBERTa. Despite their name, these are not direct ports of the original RoBERTa architecture but rather "RoBERTa-like BERT" models - meaning they are BERT models trained using techniques from the RoBERTa paper.

### Model Lineage and Development

```mermaid
flowchart TD
    BERT["BERT-base, Chinese<br>Google's original Chinese BERT"]
    BERT_WWM["BERT-wwm<br>Added Whole Word Masking"]
    BERT_WWM_EXT["BERT-wwm-ext<br>Extended training data<br>(5.4B tokens)"]
    ROBERTA_WWM_EXT["RoBERTa-wwm-ext<br>- Removed NSP<br>- Direct 512 seq length<br>- Extended training"]
    ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large<br>- 24-layer, 1024-hidden<br>- 330M parameters"]
    
    BERT --> BERT_WWM
    BERT_WWM --> BERT_WWM_EXT
    BERT_WWM_EXT --> ROBERTA_WWM_EXT
    ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE
```

Sources: [README.md:65-67](), [README.md:125-128]()

## Model Variants

The RoBERTa-wwm family includes two main variants:

### RoBERTa-wwm-ext

Released on September 10, 2019, this model uses the BERT-base architecture but incorporates RoBERTa-inspired training techniques combined with whole word masking. It maintains the same parameter count as BERT-base but demonstrates significantly improved performance.

### RoBERTa-wwm-ext-large

Released on October 14, 2019, this is a larger version with a BERT-large architecture. It represents the most powerful model in the entire Chinese BERT-wwm series, with substantially more parameters and better performance across all evaluated tasks.

Sources: [README.md:65-67](), [README.md:114-115]()

## Technical Specifications

Both RoBERTa-wwm models incorporate several key improvements over the base BERT models:

```mermaid
graph LR
    subgraph "RoBERTa-wwm Improvements"
        WWM["Whole Word<br>Masking"]
        NSP["Removed Next<br>Sentence Prediction"]
        SEQ["Direct 512<br>Sequence Length"]
        STEPS["Extended<br>Training Steps"]
    end
```

Sources: [README.md:476-485]()

### Detailed Specifications

| Parameter | RoBERTa-wwm-ext | RoBERTa-wwm-ext-large |
|-----------|-----------------|------------------------|
| Layers | 12 | 24 |
| Hidden size | 768 | 1024 |
| Attention heads | 12 | 16 |
| Parameters | ~110M | ~330M |
| Training data | Wikipedia + Extended (5.4B tokens) | Wikipedia + Extended (5.4B tokens) |
| Training device | TPU v3 | TPU Pod v3-32 (512G HBM) |
| Training steps | 1M steps (max_len=512) | 2M steps (max_len=512) |
| Batch size | 384 | 512 |
| Optimizer | AdamW | AdamW |
| Vocabulary size | 21,128 | 21,128 |
| Release date | September 10, 2019 | October 14, 2019 |

Sources: [README.md:186-198](), [README.md:208-223]()

## Key Technical Differences

The RoBERTa-wwm models differ from both the original BERT and BERT-wwm models in several important ways:

1. **Whole Word Masking**: Like BERT-wwm, they mask entire words rather than subword tokens during pre-training.

2. **No Next Sentence Prediction (NSP)**: Following RoBERTa's approach, the NSP objective was removed, as it was found to be less effective for improving downstream task performance.

3. **Direct 512 Sequence Length Training**: Unlike the original BERT's two-stage approach (first training with shorter sequences then with longer ones), RoBERTa-wwm models are trained directly with maximum sequence length of 512.

4. **Extended Training**: The models are trained for more steps than the original BERT and BERT-wwm models.

5. **AdamW Optimizer**: Uses the AdamW optimizer instead of LAMB, which was used for BERT-wwm.

Sources: [README.md:476-485](), [README.md:186-198]()

## Architecture Comparison

```mermaid
graph TD
    subgraph "Pre-Training Changes"
        WWM["Whole Word Masking"]
        NSP["Next Sentence Prediction"]
        SEQ["Sequence Length Strategy"]
        OPT["Optimizer"]
    end
    
    subgraph "BERT"
        BERT_WWM["WordPiece Masking"]
        BERT_NSP["With NSP"]
        BERT_SEQ["128 then 512"]
        BERT_OPT["AdamW"]
    end
    
    subgraph "RoBERTa-wwm"
        ROB_WWM["Whole Word Masking"]
        ROB_NSP["No NSP"]
        ROB_SEQ["Direct 512"]
        ROB_OPT["AdamW"]
    end
    
    WWM --- BERT_WWM
    WWM --- ROB_WWM
    NSP --- BERT_NSP
    NSP --- ROB_NSP
    SEQ --- BERT_SEQ
    SEQ --- ROB_SEQ
    OPT --- BERT_OPT
    OPT --- ROB_OPT
```

Sources: [README.md:186-198](), [README.md:476-485]()

## Model Loading and Usage

RoBERTa-wwm models can be loaded through several methods:

### Using Hugging Face Transformers

```python
from transformers import BertTokenizer, BertModel

# For RoBERTa-wwm-ext
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-roberta-wwm-ext")
model = BertModel.from_pretrained("hfl/chinese-roberta-wwm-ext")

# For RoBERTa-wwm-ext-large
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-roberta-wwm-ext-large")
model = BertModel.from_pretrained("hfl/chinese-roberta-wwm-ext-large")
```

**Important**: Despite their names, these models should be loaded using `BertTokenizer` and `BertModel`, not the RoBERTa equivalents.

Sources: [README.md:167-170](), [README.md:174-181]()

### Using PaddleHub

```python
import paddlehub as hub

# For RoBERTa-wwm-ext
module = hub.Module(name="chinese-roberta-wwm-ext")

# For RoBERTa-wwm-ext-large
module = hub.Module(name="chinese-roberta-wwm-ext-large")
```

Sources: [README.md:188-190](), [README.md:194-201]()

### Direct Download

The models can also be downloaded directly from Google Drive or Baidu Pan for manual integration:

| Model | Google Drive | Baidu Pan |
|-------|--------------|-----------|
| RoBERTa-wwm-ext | [TensorFlow](https://drive.google.com/open?id=1jMAKIJmPn7kADgD3yQZhpsqM-IRM1qZt) / [PyTorch](https://drive.google.com/open?id=1eHM3l4fMo6DsQYGmey7UZGiTmQquHw25) | [TensorFlow (pw:vybq)](https://pan.baidu.com/s/1oR0cgSXE3Nz6dESxr98qVA?pwd=vybq) |
| RoBERTa-wwm-ext-large | [TensorFlow](https://drive.google.com/open?id=1dtad0FFzG11CBsawu8hvwwzU2R0FDI94) / [PyTorch](https://drive.google.com/open?id=1-2vEZfIFCdM1-vJ3GD6DlSyKT4eVXMKq) | [TensorFlow (pw:dqqe)](https://pan.baidu.com/s/1F68xzCLWEonTEVP7HQ0Ciw?pwd=dqqe) |

Sources: [README.md:125-126](), [README.md:147-156]()

## Performance Evaluation

The RoBERTa-wwm models have been evaluated on a variety of Chinese NLP tasks, consistently outperforming the original BERT and BERT-wwm models.

### Performance Highlights

```mermaid
graph LR
    subgraph "Task Categories"
        MRC["Machine Reading<br>Comprehension"]
        NLI["Natural Language<br>Inference"]
        SA["Sentiment<br>Analysis"]
        SM["Sentence<br>Matching"]
        TC["Text<br>Classification"]
    end
    
    subgraph "Performance Trend"
        BERT["BERT-base"]
        BERT_WWM["BERT-wwm"]
        BERT_WWM_EXT["BERT-wwm-ext"]
        ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
    end
    
    BERT --> BERT_WWM --> BERT_WWM_EXT --> ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE
    
    MRC -.-> ROBERTA_WWM_EXT_LARGE
    NLI -.-> ROBERTA_WWM_EXT_LARGE
    SA -.-> ROBERTA_WWM_EXT_LARGE
    SM -.-> ROBERTA_WWM_EXT_LARGE
    TC -.-> ROBERTA_WWM_EXT_LARGE
```

Sources: [README.md:227-246](), [README.md:275-378]()

### Task-Specific Performance

Below is a summary of performance on selected tasks, showing both the maximum and average (in parentheses) scores:

#### Machine Reading Comprehension (CMRC 2018)
- **RoBERTa-wwm-ext**: 72.6 (71.4) / 89.4 (88.8) [EM/F1]
- **RoBERTa-wwm-ext-large**: 74.2 (72.4) / 90.6 (90.0) [EM/F1]

#### Natural Language Inference (XNLI)
- **RoBERTa-wwm-ext**: 78.8 (78.3) [Accuracy]
- **RoBERTa-wwm-ext-large**: 81.2 (80.6) [Accuracy]

#### Sentiment Analysis (ChnSentiCorp)
- **RoBERTa-wwm-ext**: 95.6 (94.8) [Accuracy]
- **RoBERTa-wwm-ext-large**: 95.8 (94.9) [Accuracy]

The comprehensive evaluations demonstrate that:
1. RoBERTa-wwm-ext consistently outperforms BERT and BERT-wwm models
2. RoBERTa-wwm-ext-large achieves the highest scores across almost all tasks
3. The performance gains are most significant in complex tasks like machine reading comprehension

Sources: [README.md:236-246](), [README.md:262-301]()

## Conclusion

The RoBERTa-wwm models represent significant advancements in Chinese pre-trained language models by combining whole word masking with training techniques from RoBERTa. The RoBERTa-wwm-ext-large model, in particular, demonstrates state-of-the-art performance across a wide range of Chinese NLP tasks, making it a valuable resource for researchers and practitioners working with Chinese language processing.

Sources: [README.md:476-485](), [README.md:386-406]()

---

# Page: Small Parameter Models

# Small Parameter Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page documents the small parameter models (RBT3 and RBTL3) in the Chinese-BERT-wwm model family. These models provide efficient alternatives to the larger pre-trained models while maintaining competitive performance on Chinese NLP tasks. For information about the base BERT-wwm models, see [BERT-wwm Base Models](#2.1), and for RoBERTa-wwm models, see [RoBERTa-wwm Models](#2.2).

## Introduction to Small Parameter Models

The small parameter models RBT3 and RBTL3 were released on January 20, 2020, as part of the Chinese-BERT-wwm model family. They are compact versions derived from the RoBERTa-wwm-ext model architecture, featuring only 3 Transformer layers instead of the standard 12 or 24 layers in base and large models respectively. These models are designed to address scenarios where computational resources are limited but reasonable NLP performance is still required.

Sources: [README.md:61-62](), [README.md:380-386]()

## Model Architecture

RBT3 and RBTL3 maintain the same basic architecture as their larger counterparts but with a significantly reduced number of layers.

```mermaid
graph TD
    subgraph "Base Model Hierarchy"
        BERT_WWM["BERT-wwm<br>12-layer, 768-hidden<br>110M parameters"] --> BERT_WWM_EXT["BERT-wwm-ext<br>12-layer, 768-hidden<br>110M parameters"]
        BERT_WWM_EXT --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext<br>12-layer, 768-hidden<br>110M parameters"]
        ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large<br>24-layer, 1024-hidden<br>325M parameters"]
    end
    
    subgraph "Small Parameter Models"
        ROBERTA_WWM_EXT --> RBT3["RBT3<br>3-layer, 768-hidden<br>38M parameters"]
        ROBERTA_WWM_EXT_LARGE --> RBTL3["RBTL3<br>3-layer, 1024-hidden<br>61M parameters"]
    end
    
    style BERT_WWM stroke-width:1px
    style BERT_WWM_EXT stroke-width:1px
    style ROBERTA_WWM_EXT stroke-width:1px
    style ROBERTA_WWM_EXT_LARGE stroke-width:1px
    style RBT3 stroke-width:2px
    style RBTL3 stroke-width:2px
```

Sources: [README.md:124-129](), [README.md:400-404]()

## Model Characteristics

The small parameter models have the following key characteristics:

- **RBT3**: Initialized from the first 3 layers of RoBERTa-wwm-ext, then trained for an additional 1M steps
- **RBTL3**: Initialized from the first 3 layers of RoBERTa-wwm-ext-large, then trained for an additional 1M steps
- The name "RBT" is derived from the syllables of "RoBERTa", with "L" denoting the large model variant

Important note: These models are not simply truncated versions of the larger models. Directly using the first three layers of RoBERTa-wwm-ext-large for fine-tuning would result in significantly worse performance (e.g., only 42.9/65.3 on CMRC 2018 test set compared to RBTL3's 63.3/83.4).

```mermaid
graph LR
    subgraph "Standard Models"
        A1["Full Model Training"] --> B1["12/24-layer Models<br>Large # of Parameters"]
    end
    
    subgraph "Small Parameter Models"
        A2["Initialize with<br>First 3 Layers"] --> B2["Additional 1M<br>Training Steps"] --> C2["Efficient 3-layer Models<br>Reduced Parameters"]
    end
```

Sources: [README.md:400-405](), [README_EN.md:365-369]()

## Parameter Comparison

The small parameter models achieve significant reduction in model size compared to their base counterparts:

| Model | Parameters | % of Base Model | Hidden Size | Layers |
|-------|------------|----------------|-------------|--------|
| RoBERTa-wwm-ext-large | 325M | 318.6% | 1024 | 24 |
| RoBERTa-wwm-ext | 102M | 100% | 768 | 12 |
| RBTL3 | 61M | 59.8% | 1024 | 3 |
| RBT3 | 38M | 37.3% | 768 | 3 |

Sources: [README.md:385-386](), [README.md:401-402]()

## Performance Benchmarks

The small parameter models maintain impressive performance despite having significantly fewer parameters. The following table shows performance on various Chinese NLP tasks (test set results only):

| Model | CMRC 2018 (EM/F1) | DRCD (EM/F1) | XNLI | CSC | LCQMC | BQ | Average |
|-------|------------------|--------------|------|-----|-------|----|---------| 
| RoBERTa-wwm-ext-large | 74.2 / 90.6 | 89.6 / 94.5 | 81.2 | 95.8 | 87.0 | 85.8 | 87.335 |
| RoBERTa-wwm-ext | 72.6 / 89.4 | 85.6 / 92.0 | 78.8 | 95.6 | 86.4 | 85.0 | 85.675 |
| RBTL3 | 63.3 / 83.4 | 77.2 / 85.6 | 74.0 | 94.2 | 85.1 | 83.6 | 80.800 |
| RBT3 | 62.2 / 81.8 | 75.0 / 83.9 | 72.3 | 92.8 | 85.1 | 83.3 | 79.550 |

Relative performance comparison (% of RoBERTa-wwm-ext performance):

| Model | CMRC 2018 (EM/F1) | DRCD (EM/F1) | XNLI | CSC | LCQMC | BQ | Average | Classification Avg |
|-------|------------------|--------------|------|-----|-------|----|---------|--------------------|
| RoBERTa-wwm-ext-large | 102.2% / 101.3% | 104.7% / 102.7% | 103.0% | 100.2% | 100.7% | 100.9% | 101.9% | 101.2% |
| RoBERTa-wwm-ext | 100% / 100% | 100% / 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| RBTL3 | 87.2% / 93.3% | 90.2% / 93.0% | 93.9% | 98.5% | 98.5% | 98.4% | 94.3% | 97.35% |
| RBT3 | 85.7% / 91.5% | 87.6% / 91.2% | 91.8% | 97.1% | 98.5% | 98.0% | 92.9% | 96.35% |

The performance data reveals that:
- On classification tasks (XNLI, CSC, LCQMC, BQ), small models retain over 96% of the base model performance
- Reading comprehension tasks (CMRC 2018, DRCD) show more degradation but still maintain good performance
- RBT3 achieves 92.9% of RoBERTa-wwm-ext's average performance with only 37.3% of the parameters
- RBTL3 achieves 94.3% of RoBERTa-wwm-ext's average performance with only 59.8% of the parameters

Sources: [README.md:383-398](), [README_EN.md:345-360]()

## Model Integration

The small parameter models can be easily accessed and used through two main methods:

### Hugging Face Transformers

```python
from transformers import BertTokenizer, BertModel

# For RBT3
tokenizer = BertTokenizer.from_pretrained("hfl/rbt3")
model = BertModel.from_pretrained("hfl/rbt3")

# For RBTL3
tokenizer = BertTokenizer.from_pretrained("hfl/rbtl3")
model = BertModel.from_pretrained("hfl/rbtl3")
```

**Note**: Use `BertTokenizer` and `BertModel` for loading these models, not `RobertaTokenizer`/`RobertaModel`.

### PaddleHub

```python
import paddlehub as hub

# For RBT3
module_rbt3 = hub.Module(name="rbt3")

# For RBTL3
module_rbtl3 = hub.Module(name="rbtl3")
```

Sources: [README.md:162-181](), [README.md:184-201](), [README_EN.md:143-159](), [README_EN.md:162-179]()

## Model Download

The models are available for direct download in both TensorFlow and PyTorch formats:

| Model | Google Drive | Baidu Pan |
|-------|--------------|-----------|
| RBTL3 | [TensorFlow](https://drive.google.com/open?id=1Jzn1hYwmv0kXkfTeIvNT61Rn1IbRc-o8) / [PyTorch](https://drive.google.com/open?id=1qs5OasLXXjOnR2XuGUh12NanUl0pkjEv) | [TensorFlow (pw:s6cu)](https://pan.baidu.com/s/1vV9ClBMbsSpt8wUpfQz62Q?pwd=s6cu) |
| RBT3 | [TensorFlow](https://drive.google.com/open?id=1-rvV0nBDvRCASbRz8M9Decc3_8Aw-2yi) / [PyTorch](https://drive.google.com/open?id=1_LqmIxm8Nz1Abvlqb8QFZaxYo-TInOed) | [TensorFlow (pw:5a57)](https://pan.baidu.com/s/1AnapwWj1YBZ_4E6AAtj2lg?pwd=5a57) |

Sources: [README.md:123-124](), [README_EN.md:103-104]()

## Practical Considerations

When choosing whether to use these smaller models, consider the following:

1. **Computational Efficiency**: These models are significantly more efficient in terms of memory usage and inference speed due to their reduced parameter count.

2. **Task Suitability**: Classification tasks show minimal performance degradation (3-4%), making the small models particularly well-suited for text classification, sentiment analysis, and sentence matching tasks.

3. **Trade-offs**: Reading comprehension tasks show more significant performance drops (7-15%), so consider your application's specific accuracy requirements.

4. **Deployment Scenarios**: These models are ideal for mobile applications, edge devices, or any scenario where computational resources are limited but reasonable NLP performance is required.

5. **Newer Alternatives**: For newer applications, also consider the more recent MiniRBT models, which may offer improved performance: https://github.com/iflytek/MiniRBT

Sources: [README.md:397-407](), [README_EN.md:362-369]()

## Parameter Efficiency Visualization

The following diagram illustrates the parameter efficiency of the small models compared to their larger counterparts:

```mermaid
graph TD
    subgraph "Model Performance and Size Comparison"
        direction LR
        
        subgraph "Parameter Count"
            P1["RoBERTa-wwm-ext-large<br>325M params (318.6%)"]
            P2["RoBERTa-wwm-ext<br>102M params (100%)"]
            P3["RBTL3<br>61M params (59.8%)"]
            P4["RBT3<br>38M params (37.3%)"]
        end
        
        subgraph "Performance"
            Q1["Average Score: 87.335 (101.9%)"]
            Q2["Average Score: 85.675 (100%)"]
            Q3["Average Score: 80.800 (94.3%)"]
            Q4["Average Score: 79.550 (92.9%)"]
        end
        
        P1 --- Q1
        P2 --- Q2
        P3 --- Q3
        P4 --- Q4
    end
```

Sources: [README.md:385-398](), [README_EN.md:347-360]()

---

# Page: Whole Word Masking

# Whole Word Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Overview

Whole Word Masking (WWM) is a critical pre-training technique used in the Chinese-BERT-wwm project that significantly improves the performance of Chinese language models. This document explains the technical details of the whole word masking approach, how it differs from the original BERT masking strategy, its implementation for Chinese language, and its impact on model performance.

This page focuses specifically on the masking technique itself. For information about model architectures that implement this technique, see [Model Architecture](#2). For details on integration methods, see [Model Integration Guide](#5).

Sources: [README.md:90-95](), [README_EN.md:68-84]()

## Technical Details

### The Masking Problem in Original BERT

In the original BERT model, the pre-training process uses WordPiece tokenization, which often splits words into multiple subword tokens. During masking (a key component of the Masked Language Modeling objective), these subword tokens are randomly selected for masking independently of each other. This creates a situation where only portions of a word might be masked, making the prediction task potentially easier and less linguistically meaningful.

```mermaid
graph LR
    subgraph "Original BERT Masking"
        direction LR
        A["Original Text"] --> B["WordPiece Tokenization"]
        B --> C["Random Token Selection"]
        C --> D["Mask Individual Tokens"]
    end
```

Sources: [README.md:90-95](), [README_EN.md:72-76]()

### Whole Word Masking Approach

Whole Word Masking (WWM) addresses this issue by ensuring that when any WordPiece token belonging to a word is selected for masking, all other tokens that are part of the same word are also masked. This forces the model to predict entire words rather than just parts of words, creating a more challenging and linguistically meaningful learning objective.

```mermaid
graph LR
    subgraph "Whole Word Masking"
        direction LR
        A["Original Text"] --> B["WordPiece Tokenization"]
        B --> C["Word-aware Token Selection"]
        C --> D["Mask All Tokens of Selected Words"]
    end
```

Sources: [README.md:90-95](), [README_EN.md:78-83]()

### Important Note on Masking Semantics

It's important to note that "masking" in this context refers to a broader concept than simply replacing tokens with the `[MASK]` token. The BERT masking strategy actually involves three possibilities when a token is selected for masking:
1. Replace with the `[MASK]` token (80% of the time)
2. Replace with a random token (10% of the time)
3. Keep the original token (10% of the time)

WWM maintains this same distribution but applies it at the word level rather than the token level.

Sources: [README.md:94-95]()

## Chinese-Specific Implementation

Applying WWM to Chinese presents unique challenges and opportunities due to the nature of the Chinese writing system.

### Character vs. Word Segmentation

In the original Google BERT for Chinese, text is tokenized at the character level, without consideration for word boundaries. This approach doesn't leverage the semantic units that whole words represent in Chinese.

The Chinese-BERT-wwm implementation addresses this by incorporating Chinese Word Segmentation (CWS) using the Harbin Institute of Technology's LTP tool. This allows the model to identify proper word boundaries and apply whole word masking more effectively.

```mermaid
graph TD
    subgraph "Chinese WWM Processing Pipeline"
        A["Chinese Text"] --> B["Chinese Word Segmentation\n(HIT LTP Tool)"]
        B --> C["WordPiece Tokenization"]
        C --> D["Whole Word Masking"]
    end
```

Sources: [README.md:97-98](), [README_EN.md:89-91]()

## Examples

The following example illustrates the difference between the original BERT masking approach and the whole word masking approach for Chinese text:

| Description | Example |
| ----------- | ------- |
| Original Text | 使用语言模型来预测下一个词的probability。 |
| Segmented Text | 使用 语言 模型 来 预测 下 一个 词 的 probability 。 |
| Original BERT Masking Input | 使 用 语 言 [MASK] 型 来 [MASK] 测 下 一 个 词 的 pro [MASK] ##lity 。 |
| Whole Word Masking Input | 使 用 语 言 [MASK] [MASK] 来 [MASK] [MASK] 下 一 个 词 的 [MASK] [MASK] [MASK] 。 |

In the original BERT masking, only parts of words like "模型" (model) and "预测" (predict) are masked, while in whole word masking, the entire words are masked. Similarly, for "probability", WWM masks the entire word, while original BERT only masks parts of it.

Sources: [README.md:100-108]()

## Implementation Architecture

The whole word masking implementation involves several key components that work together to create the pre-training data with this masking strategy.

```mermaid
graph TD
    subgraph "Whole Word Masking Implementation"
        A["Chinese Text Corpus"] --> B["Word Segmentation\n(HIT LTP)"]
        B --> C["WordPiece Tokenization"]
        C --> D["Token-to-Word Mapping"]
        D --> E["Masking Decision Module"]
        E --> F["Apply Masking\n(80% [MASK], 10% random, 10% unchanged)"]
        F --> G["Training Examples"]
    end
```

This architecture ensures that when tokens belonging to the same word are identified through the token-to-word mapping, they will all be masked together when any one of them is selected for masking.

Sources: [README.md:90-98](), [README_EN.md:68-91]()

## Impact on Model Performance

The whole word masking technique has shown significant improvements across various Chinese NLP tasks compared to the original BERT masking strategy. These improvements are particularly notable in tasks that require a deeper understanding of semantics, such as reading comprehension and natural language inference.

The following table represents sample performance gains (using the maximum scores) achieved by using whole word masking compared to the original BERT model:

| Task | BERT | BERT-wwm | Improvement |
| ---- | ---- | -------- | ----------- |
| CMRC 2018 (F1) | 87.0 | 87.4 | +0.4 |
| DRCD (F1) | 89.2 | 89.7 | +0.5 |
| XNLI (Acc) | 77.8 | 78.2 | +0.4 |
| ChnSentiCorp (Acc) | 95.0 | 95.4 | +0.4 |
| LCQMC (Acc) | 86.9 | 87.0 | +0.1 |
| BQ Corpus (Acc) | 84.8 | 85.2 | +0.4 |
| THUCNews (Acc) | 97.8 | 97.8 | +0.0 |

The performance continues to improve with more advanced models that incorporate WWM, such as BERT-wwm-ext, RoBERTa-wwm-ext, and RoBERTa-wwm-ext-large, which combine WWM with additional training data and different training strategies.

Sources: [README.md:226-378](), [README_EN.md:200-341]()

## Model Hierarchy

The following diagram illustrates the evolutionary path of the Chinese pre-trained language models and how whole word masking fits into this progression:

```mermaid
graph TD
    BERT["BERT-base, Chinese\n(Google)"] --> BERT_WWM["BERT-wwm\n(Base model with\nWhole Word Masking)"]
    BERT_WWM --> BERT_WWM_EXT["BERT-wwm-ext\n(+ Extended data)"]
    BERT_WWM --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext\n(+ RoBERTa training\n+ Extended data)"]
    ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large\n(Large model\n24-layer, 1024-hidden)"]
    
    ROBERTA_WWM_EXT --> RBT3["RBT3\n(RoBERTa-wwm-ext\n3-layer version)"]
    ROBERTA_WWM_EXT_LARGE --> RBTL3["RBTL3\n(RoBERTa-wwm-ext-large\n3-layer version)"]
```

This hierarchy shows how whole word masking was first incorporated into the base BERT model (BERT-wwm), then extended with more training data (BERT-wwm-ext), and finally combined with RoBERTa training techniques to create more powerful models (RoBERTa-wwm-ext and RoBERTa-wwm-ext-large). The repository also provides smaller, distilled versions (RBT3 and RBTL3) for more efficient deployment.

Sources: [README.md:15-16](), [README.md:67-71](), [README.md:89-95](), [README.md:126-128]()

## Masking Strategy Comparison

This diagram illustrates the key differences between the original WordPiece masking strategy used in BERT and the Whole Word Masking approach used in the WWM models:

```mermaid
graph TD
    subgraph "Masking Strategies Comparison"
        direction TB
        
        subgraph "Original WordPiece Masking"
            A1["Chinese Text"] --> B1["Character Segmentation"]
            B1 --> C1["Random Masking\nof Individual Characters"]
            C1 --> D1["Masked Training Example"]
        end
        
        subgraph "Whole Word Masking"
            A2["Chinese Text"] --> B2["Word Segmentation (LTP)"]
            B2 --> C2["Identify Complete Words"]
            C2 --> D2["Mask All Characters\nin Selected Words"]
            D2 --> E2["Masked Training Example"]
        end
    end
```

The fundamental difference is that the original BERT masking operates at the character level for Chinese, while WWM identifies proper word boundaries first and then masks all characters that belong to the same word together.

Sources: [README.md:90-98](), [README_EN.md:68-91]()

## Implementation Considerations

When implementing or using models with whole word masking, there are several important considerations:

1. **No Changes to Fine-tuning Input**: While WWM affects the pre-training process, it does not change how input text is processed during fine-tuning or inference. You do not need to perform word segmentation when using these models for downstream tasks.

2. **Compatible with Original BERT Architecture**: The WWM technique only changes the pre-training data generation strategy, not the model architecture itself. This means WWM models are fully compatible with code that works with the original BERT.

3. **Vocabulary Consistency**: The models in this repository use the same vocabulary as the original Chinese BERT by Google, ensuring compatibility with existing BERT implementations.

4. **Pre-processing Tools**: The specific word segmentation tool used (HIT LTP) influences how words are identified and subsequently masked. Different segmentation tools might produce slightly different results.

Sources: [README.md:140-158](), [README.md:428-431](), [README_EN.md:394-395]()

## Conclusion

Whole Word Masking represents a significant improvement to the pre-training methodology for Chinese language models. By respecting word boundaries during the masking process, models can develop a better understanding of Chinese language semantics, leading to performance improvements across a wide range of NLP tasks.

The Chinese-BERT-wwm project provides several pre-trained models that incorporate this technique, giving researchers and practitioners more options when choosing a pre-trained model for their specific Chinese NLP tasks.

---

# Page: Training Data and Process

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

# Page: Model Integration Guide

# Model Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This guide provides comprehensive instructions for integrating Chinese-BERT-wwm models into your applications. It covers three primary integration methods: Hugging Face Transformers, PaddleHub, and direct download from repositories. For detailed information about model architecture and performance, please refer to [Model Architecture](#2) and [Performance Evaluation](#6).

## Available Models

Before diving into integration methods, let's review the available pre-trained models:

| Model Name | Description | Architecture | Training Data |
|------------|-------------|--------------|---------------|
| BERT-wwm | Original Chinese BERT with Whole Word Masking | 12-layer, 768-hidden, 12-heads | Chinese Wikipedia (0.4B tokens) |
| BERT-wwm-ext | Extended version with more training data | 12-layer, 768-hidden, 12-heads | Wiki + Extended Data (5.4B tokens) |
| RoBERTa-wwm-ext | RoBERTa-style with WWM and no NSP | 12-layer, 768-hidden, 12-heads | Wiki + Extended Data (5.4B tokens) |
| RoBERTa-wwm-ext-large | Large architecture version | 24-layer, 1024-hidden, 16-heads | Wiki + Extended Data (5.4B tokens) |
| RBT3 | 3-layer version of RoBERTa-wwm-ext | 3-layer, 768-hidden, 12-heads | Same as RoBERTa-wwm-ext |
| RBTL3 | 3-layer version of RoBERTa-wwm-ext-large | 3-layer, 1024-hidden, 16-heads | Same as RoBERTa-wwm-ext-large |

Sources: [README.md:100-130](), [README.md:185-201]()

## Integration Methods Overview

The following diagram illustrates the three main methods to integrate Chinese-BERT-wwm models into your applications:

```mermaid
flowchart TD
    subgraph "Pre-trained Models"
        direction LR
        BERT_WWM["BERT-wwm"]
        BERT_WWM_EXT["BERT-wwm-ext"]
        ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
        RBT3["RBT3"]
        RBTL3["RBTL3"]
    end

    subgraph "Integration Methods"
        direction TB
        HF["Hugging Face\nTransformers"]
        PH["PaddleHub"]
        DD["Direct Download"]
    end

    subgraph "Application"
        direction LR
        FINE_TUNE["Fine-tuning"]
        INFERENCE["Inference"]
        EMBED["Text Embedding"]
    end

    BERT_WWM --- HF
    BERT_WWM_EXT --- HF
    ROBERTA_WWM_EXT --- HF
    ROBERTA_WWM_EXT_LARGE --- HF
    RBT3 --- HF
    RBTL3 --- HF

    BERT_WWM --- PH
    BERT_WWM_EXT --- PH
    ROBERTA_WWM_EXT --- PH
    ROBERTA_WWM_EXT_LARGE --- PH
    RBT3 --- PH
    RBTL3 --- PH

    BERT_WWM --- DD
    BERT_WWM_EXT --- DD
    ROBERTA_WWM_EXT --- DD
    ROBERTA_WWM_EXT_LARGE --- DD
    RBT3 --- DD
    RBTL3 --- DD

    HF --> FINE_TUNE
    HF --> INFERENCE
    HF --> EMBED

    PH --> FINE_TUNE
    PH --> INFERENCE
    PH --> EMBED

    DD --> FINE_TUNE
    DD --> INFERENCE
    DD --> EMBED
```

Sources: [README.md:162-201]()

## Hugging Face Integration

[Hugging Face Transformers](https://github.com/huggingface/transformers) provides the simplest way to use these models. All the Chinese-BERT-wwm models are available through the Hugging Face model hub.

### Loading Models from Hugging Face

```python
from transformers import BertTokenizer, BertModel

# Load tokenizer and model
tokenizer = BertTokenizer.from_pretrained("MODEL_NAME")
model = BertModel.from_pretrained("MODEL_NAME")
```

Replace `MODEL_NAME` with the appropriate model identifier from the table below:

| Model | Hugging Face Model Name |
|-------|-------------------------|
| BERT-wwm | hfl/chinese-bert-wwm |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext |
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large |
| RBT3 | hfl/rbt3 |
| RBTL3 | hfl/rbtl3 |

**Important Note**: Even though some model names contain "RoBERTa", always use `BertTokenizer` and `BertModel` to load these models, not `RobertaTokenizer` or `RobertaModel`.

### Using Models for Downstream Tasks

```python
from transformers import BertTokenizer, BertForSequenceClassification
import torch

# Load tokenizer and model for sequence classification
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-bert-wwm-ext")
model = BertForSequenceClassification.from_pretrained("hfl/chinese-bert-wwm-ext", num_labels=2)

# Encode text
inputs = tokenizer("这是一个测试句子", return_tensors="pt")

# Forward pass
outputs = model(**inputs)
logits = outputs.logits
predicted_class = torch.argmax(logits, dim=1).item()
```

Sources: [README.md:162-181]()

## PaddleHub Integration

[PaddleHub](https://github.com/PaddlePaddle/PaddleHub) is another option for using these pre-trained models, particularly if you're working within the PaddlePaddle ecosystem.

### Loading Models from PaddleHub

```python
import paddlehub as hub

# Load model
module = hub.Module(name="MODULE_NAME")
```

Replace `MODULE_NAME` with the appropriate module name from the table below:

| Model | PaddleHub Module Name |
|-------|----------------------|
| BERT-wwm | chinese-bert-wwm |
| BERT-wwm-ext | chinese-bert-wwm-ext |
| RoBERTa-wwm-ext | chinese-roberta-wwm-ext |
| RoBERTa-wwm-ext-large | chinese-roberta-wwm-ext-large |
| RBT3 | rbt3 |
| RBTL3 | rbtl3 |

### Example: Text Classification with PaddleHub

```python
import paddlehub as hub
from paddlehub.datasets import ChnSentiCorp

# Load data
dataset = ChnSentiCorp()
train_set = dataset.get_train_examples()
dev_set = dataset.get_dev_examples()
test_set = dataset.get_test_examples()

# Load model
module = hub.Module(name="chinese-bert-wwm-ext")

# Create task
classifier = hub.TextClassifierTask(
    data_reader=hub.reader.ClassifyReader(
        dataset=dataset,
        vocab_path=module.get_vocab_path(),
        max_seq_len=128),
    feature=hub.BertTextFeature(
        dataset=dataset,
        vocab_path=module.get_vocab_path(),
        max_seq_len=128),
    num_classes=dataset.num_labels,
    config=hub.RunConfig(
        use_cuda=True,
        num_epoch=3,
        batch_size=32,
        strategy=hub.AdamWeightDecayStrategy(
            learning_rate=5e-5,
            weight_decay=0.01,
            warmup_proportion=0.1,
            lr_scheduler="linear_decay")))

# Fine-tune and evaluate
classifier.finetune_and_eval()
```

Sources: [README.md:183-201]()

## Direct Download and Manual Integration

You can also download the pre-trained models directly and integrate them manually into your projects.

### Download Links

Models are available through Google Drive and Baidu Pan:

| Model | Google Drive | Baidu Pan |
|-------|-------------|-----------|
| BERT-wwm | [TensorFlow](https://drive.google.com/open?id=1RoTQsXp2hkQ1gSRVylRIJfQxJUgkfJMW) [PyTorch](https://drive.google.com/open?id=1AQitrjbvCWc51SYiLN-cJq4e0WiNN4KY) | [TensorFlow (pw:qfh8)](https://pan.baidu.com/s/1HDdDXiYxGT5ub5OeO7qdWw?pwd=qfh8) |
| BERT-wwm-ext | [TensorFlow](https://drive.google.com/open?id=1buMLEjdtrXE2c4G1rpsNGWEx7lUQ0RHi) [PyTorch](https://drive.google.com/open?id=1iNeYFhCBJWeUsIlnW_2K6SMwXkM4gLb_) | [TensorFlow (pw:wgnt)](https://pan.baidu.com/s/1x-jIw1X2yNYHGak2yiq4RQ?pwd=wgnt) |
| RoBERTa-wwm-ext | [TensorFlow](https://drive.google.com/open?id=1jMAKIJmPn7kADgD3yQZhpsqM-IRM1qZt) [PyTorch](https://drive.google.com/open?id=1eHM3l4fMo6DsQYGmey7UZGiTmQquHw25) | [TensorFlow (pw:vybq)](https://pan.baidu.com/s/1oR0cgSXE3Nz6dESxr98qVA?pwd=vybq) |
| RoBERTa-wwm-ext-large | [TensorFlow](https://drive.google.com/open?id=1dtad0FFzG11CBsawu8hvwwzU2R0FDI94) [PyTorch](https://drive.google.com/open?id=1-2vEZfIFCdM1-vJ3GD6DlSyKT4eVXMKq) | [TensorFlow (pw:dqqe)](https://pan.baidu.com/s/1F68xzCLWEonTEVP7HQ0Ciw?pwd=dqqe) |
| RBT3 | [TensorFlow](https://drive.google.com/open?id=1-rvV0nBDvRCASbRz8M9Decc3_8Aw-2yi) [PyTorch](https://drive.google.com/open?id=1_LqmIxm8Nz1Abvlqb8QFZaxYo-TInOed) | [TensorFlow (pw:5a57)](https://pan.baidu.com/s/1AnapwWj1YBZ_4E6AAtj2lg?pwd=5a57) |
| RBTL3 | [TensorFlow](https://drive.google.com/open?id=1Jzn1hYwmv0kXkfTeIvNT61Rn1IbRc-o8) [PyTorch](https://drive.google.com/open?id=1qs5OasLXXjOnR2XuGUh12NanUl0pkjEv) | [TensorFlow (pw:s6cu)](https://pan.baidu.com/s/1vV9ClBMbsSpt8wUpfQz62Q?pwd=s6cu) |

### Model Package Structure

After downloading and unzipping, you'll find the following structure for TensorFlow models:

```
chinese_wwm_L-12_H-768_A-12.zip
    |- bert_model.ckpt      # Model weights
    |- bert_model.meta      # Model meta information
    |- bert_model.index     # Model index information
    |- bert_config.json     # Model configuration
    |- vocab.txt            # Vocabulary file
```

For PyTorch models:

```
chinese_wwm_pytorch.zip
    |- pytorch_model.bin    # Model weights
    |- bert_config.json     # Model configuration
    |- vocab.txt            # Vocabulary file
```

### Manual Integration with TensorFlow 1.x

```python
import tensorflow as tf
import modeling
import tokenization

# Configuration
bert_config_file = "path_to_model/bert_config.json"
vocab_file = "path_to_model/vocab.txt"
init_checkpoint = "path_to_model/bert_model.ckpt"
max_seq_length = 128
do_lower_case = True

# Create tokenizer
tokenizer = tokenization.FullTokenizer(
    vocab_file=vocab_file, do_lower_case=do_lower_case)

# Create model
bert_config = modeling.BertConfig.from_json_file(bert_config_file)
model = modeling.BertModel(
    config=bert_config,
    is_training=False,
    input_ids=input_ids,  # Your input tensor
    input_mask=input_mask,  # Your input mask tensor
    token_type_ids=segment_ids,  # Your segment ids tensor
    use_one_hot_embeddings=False)

# Restore checkpoint
tvars = tf.trainable_variables()
(assignment_map, initialized_variable_names) = modeling.get_assignment_map_from_checkpoint(
    tvars, init_checkpoint)
tf.train.init_from_checkpoint(init_checkpoint, assignment_map)
```

Sources: [README.md:147-159](), [README.md:126-138]()

## Model Architecture Mapping to Code

The following diagram illustrates how the conceptual model architecture maps to the actual code components:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        WWM["Whole Word Masking"]
        BERT_BASE["BERT Base Architecture"]
        ROBERTA["RoBERTa Improvements"]
        CHINESE_TEXT["Chinese Text Processing"]
    end

    subgraph "Code Entity Space"
        TOKENIZER["BertTokenizer"]
        CONFIG["BertConfig"]
        MODEL["BertModel"]
        VOCABULARY["vocab.txt"]
        WEIGHTS["bert_model.ckpt/pytorch_model.bin"]
    end

    WWM --> TOKENIZER
    CHINESE_TEXT --> VOCABULARY
    BERT_BASE --> CONFIG
    BERT_BASE --> MODEL
    ROBERTA --> MODEL
    
    TOKENIZER --> PREPROC["tokenizer.tokenize(text)"]
    VOCABULARY --> VOCAB_MAP["token_to_id mapping"]
    CONFIG --> MODEL_PARAMS["hidden_size: 768\nlayers: 12\nattention_heads: 12"]
    MODEL --> ENCODER["self.encoder = BertEncoder(config)"]
    MODEL --> POOLER["self.pooler = BertPooler(config)"]
```

Sources: [README.md:88-101](), [README.md:162-170]()

## Integration Path Workflow

This diagram shows the workflow from model selection to integration and final application:

```mermaid
flowchart LR
    subgraph "Model Selection"
        direction TB
        MODEL_CHOICE["Choose Model"]
        SIZE_CHOICE["Consider Size Requirements"]
        DOMAIN_CHOICE["Consider Domain"]
    end

    subgraph "Integration Method"
        direction TB
        HF_CHOICE["Hugging Face API"]
        PH_CHOICE["PaddleHub API"]
        DIRECT_CHOICE["Manual Integration"]
    end

    subgraph "Implementation"
        direction TB
        TOKENIZE["1. Tokenize Input"]
        FORWARD["2. Forward Pass"]
        FINETUNE["3. Fine-tune (Optional)"]
        DEPLOY["4. Deploy Model"]
    end

    MODEL_CHOICE --> HF_CHOICE
    MODEL_CHOICE --> PH_CHOICE
    MODEL_CHOICE --> DIRECT_CHOICE
    SIZE_CHOICE --> HF_CHOICE
    SIZE_CHOICE --> PH_CHOICE
    SIZE_CHOICE --> DIRECT_CHOICE
    DOMAIN_CHOICE --> HF_CHOICE
    DOMAIN_CHOICE --> PH_CHOICE
    DOMAIN_CHOICE --> DIRECT_CHOICE

    HF_CHOICE --> TOKENIZE
    PH_CHOICE --> TOKENIZE
    DIRECT_CHOICE --> TOKENIZE
    
    TOKENIZE --> FORWARD
    FORWARD --> FINETUNE
    FINETUNE --> DEPLOY
```

Sources: [README.md:409-417]()

## Integration Best Practices

1. **Model Selection Guidelines**:
   - For standard NLP tasks, the base models (BERT-wwm, BERT-wwm-ext, RoBERTa-wwm-ext) are recommended
   - For higher performance requirements, use RoBERTa-wwm-ext-large
   - For resource-constrained environments, consider the smaller models (RBT3, RBTL3)
   - For formal text (news, academic papers), BERT-wwm/-ext perform better
   - For casual text (social media, comments), RoBERTa-based models may work better

2. **Hyperparameter Settings**:
   | Model | Learning Rate Range |
   |-------|---------------------|
   | BERT-wwm (all variants) | 2e-5 to 4e-5 |
   | RoBERTa-wwm (all variants) | 2e-5 to 4e-5 |

3. **Recommendations for Traditional Chinese**:
   - Use BERT-wwm or BERT-wwm-ext for traditional Chinese text
   - Avoid using other models which may not handle traditional Chinese characters well

4. **Domain-Specific Tasks**:
   - If your domain differs significantly from the pre-training data, consider further pre-training on domain-specific text before fine-tuning
   - Batch size significantly affects performance; use the largest batch size your hardware supports

Sources: [README.md:409-417](), [README.md:232-242]()

## Troubleshooting Common Issues

1. **Model Loading Issues**:
   - All the models should be loaded using `BertTokenizer` and `BertModel` (for RoBERTa-based models as well)
   - Common error: using `RobertaTokenizer` for RoBERTa-based models

2. **Performance Issues**:
   - Decreasing batch size can significantly reduce performance
   - Learning rate is crucial - start with recommended rates and fine-tune
   - For long text processing, BERT-wwm and BERT-wwm-ext typically perform better

3. **Memory Management**:
   - For resource-constrained environments, consider:
     - Using smaller models (RBT3/RBTL3)
     - Reducing batch size
     - Using gradient accumulation
     - Setting `no_cuda=True` for CPU-only operation with Transformers

Sources: [README.md:429-447]()

## Version Compatibility

| Framework | Recommended Version | Compatibility Notes |
|-----------|---------------------|---------------------|
| TensorFlow | 1.x, 2.x | All models are compatible with TF 1.x and 2.x since Jan 2021 |
| PyTorch | 1.0+ | All PyTorch models are maintained through Hugging Face |
| Hugging Face Transformers | 3.0.0+ | Recommended for easiest integration |
| PaddleHub | 1.8.0+ | For PaddlePaddle integration |

Sources: [README.md:49-50]()

This comprehensive guide should help you successfully integrate and use any of the Chinese BERT-wwm models in your applications. For more detailed information on model performance across various Chinese NLP tasks, please refer to the [Performance Evaluation](#6) page.

---

# Page: Hugging Face Integration

# Hugging Face Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This document provides a comprehensive guide on how to use Chinese BERT-wwm models through the Hugging Face Transformers library. It covers loading pre-trained models, important usage notes, and best practices for integrating Chinese BERT-wwm models into your NLP projects. For information about other integration methods, see [PaddleHub Integration](#5.2) or [Direct Download and Usage](#5.3).

## Overview of Hugging Face Integration

The Chinese BERT-wwm family of models is accessible through Hugging Face's Transformers library, a popular Python package that provides a unified API for utilizing pre-trained models. This integration allows users to easily access, load, and fine-tune these models with minimal code.

```mermaid
graph TD
    subgraph "Hugging Face Hub" 
        HF["huggingface.co/hfl"]
        HF_Models["Pre-trained Chinese BERT-wwm Models"]
    end
    
    subgraph "Local Environment"
        TR["Transformers Library"]
        APP["User Application"]
    end
    
    HF --- HF_Models
    HF_Models --> TR
    TR --> APP
    
    subgraph "Model Variants"
        BW["BERT-wwm"]
        BWE["BERT-wwm-ext"]
        RWE["RoBERTa-wwm-ext"]
        RWEL["RoBERTa-wwm-ext-large"]
        RBT3["RBT3"]
        RBTL3["RBTL3"]
    end
    
    HF_Models --- BW
    HF_Models --- BWE
    HF_Models --- RWE
    HF_Models --- RWEL
    HF_Models --- RBT3
    HF_Models --- RBTL3
```

Sources: [README.md:163-182](), [README_EN.md:143-159]()

## Available Models

All Chinese BERT-wwm models are hosted in the Hugging Face Hub under the "hfl" (HIT-SCIR & iFLYTEK Joint Laboratory) organization. Each model has a specific identifier used when loading with the Transformers library.

| Original Model | Hugging Face Model ID |
| --- | --- |
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext |
| BERT-wwm | hfl/chinese-bert-wwm |
| RBT3 | hfl/rbt3 |
| RBTL3 | hfl/rbtl3 |

Sources: [README.md:173-182](), [README_EN.md:152-159]()

### Model Architecture Relationships

The following diagram illustrates the relationship between the different models and their architecture:

```mermaid
graph TD
    BERT["BERT-base Chinese Original"] --> BERT_WWM["BERT-wwm"]
    BERT_WWM --> BERT_WWM_EXT["BERT-wwm-ext"]
    BERT_WWM_EXT --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
    ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
    ROBERTA_WWM_EXT --> RBT3["RBT3 (3-layer)"]
    ROBERTA_WWM_EXT_LARGE --> RBTL3["RBTL3 (3-layer)"]
    
    subgraph "Model Details"
        BERT_WWM_DET["12-layer, 768-hidden<br>Chinese Wikipedia"]
        BERT_WWM_EXT_DET["12-layer, 768-hidden<br>Extended data (5.4B tokens)"]
        ROBERTA_WWM_EXT_DET["12-layer, 768-hidden<br>Extended data, no NSP"]
        ROBERTA_WWM_EXT_LARGE_DET["24-layer, 1024-hidden<br>Extended data, no NSP"]
        RBT3_DET["3-layer, 768-hidden<br>Distilled from RoBERTa-wwm-ext"]
        RBTL3_DET["3-layer, 1024-hidden<br>Distilled from RoBERTa-wwm-ext-large"]
    end
    
    BERT_WWM ---- BERT_WWM_DET
    BERT_WWM_EXT ---- BERT_WWM_EXT_DET
    ROBERTA_WWM_EXT ---- ROBERTA_WWM_EXT_DET
    ROBERTA_WWM_EXT_LARGE ---- ROBERTA_WWM_EXT_LARGE_DET
    RBT3 ---- RBT3_DET
    RBTL3 ---- RBTL3_DET
```

Sources: [README.md:89-109](), [README.md:205-218](), [README_EN.md:186-197]()

## Basic Usage

### Loading Models with Transformers

Loading Chinese BERT-wwm models with Hugging Face Transformers is straightforward. The following code snippet demonstrates the basic loading process:

```python
from transformers import BertTokenizer, BertModel

# Load the tokenizer
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-bert-wwm")

# Load the model
model = BertModel.from_pretrained("hfl/chinese-bert-wwm")
```

The model loading process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Transformers
    participant HuggingFaceHub
    participant BertTokenizer
    participant BertModel
    
    User->>Transformers: Import libraries
    User->>BertTokenizer: from_pretrained("hfl/...")
    BertTokenizer->>HuggingFaceHub: Request tokenizer files
    HuggingFaceHub->>BertTokenizer: Return vocab.txt and configs
    BertTokenizer->>User: Return initialized tokenizer
    
    User->>BertModel: from_pretrained("hfl/...")
    BertModel->>HuggingFaceHub: Request model files
    HuggingFaceHub->>BertModel: Return model weights and config
    BertModel->>User: Return initialized model
```

Sources: [README.md:165-170](), [README_EN.md:145-147]()

### Important Notes

1. **Use BertTokenizer and BertModel**: Despite some models having "RoBERTa" in their names, you should always use `BertTokenizer` and `BertModel` to load them, not `RobertaTokenizer` or `RobertaModel`.

2. **Model selection**: Choose the appropriate model based on your task requirements:
   - For formal text: BERT-wwm or BERT-wwm-ext
   - For general purposes: RoBERTa-wwm-ext
   - For maximum performance: RoBERTa-wwm-ext-large
   - For resource-constrained environments: RBT3 or RBTL3

Sources: [README.md:170](), [README_EN.md:148](), [README.md:410-416](), [README_EN.md:372-380]()

## Framework Support

### TensorFlow and PyTorch

All Chinese BERT-wwm models support both TensorFlow and PyTorch frameworks. Hugging Face Transformers provides seamless integration for both frameworks.

For TensorFlow:
```python
from transformers import TFBertModel

model = TFBertModel.from_pretrained("hfl/chinese-bert-wwm")
```

For PyTorch:
```python
from transformers import BertModel

model = BertModel.from_pretrained("hfl/chinese-bert-wwm")
```

Sources: [README.md:49-50](), [README_EN.md:27]()

## Downloading Model Files

Users have two options to obtain PyTorch versions of the models:

1. Download directly from Hugging Face Hub:
   - Visit https://huggingface.co/hfl
   - Select the desired model
   - Click on "Files and versions" tab
   - Download the model files (PyTorch bin files, config.json, vocab.txt)

2. Convert TensorFlow checkpoints to PyTorch:
   - Use the conversion scripts provided by Hugging Face Transformers
   - Load the TensorFlow checkpoint and save as PyTorch model

```mermaid
graph TD
    subgraph "PyTorch Model Acquisition"
        HF["Hugging Face Hub<br>(huggingface.co/hfl)"]
        CONVERT["TensorFlow to PyTorch<br>Conversion"]
        TF_CKPT["TensorFlow Checkpoint Files"]
        PT_MODEL["PyTorch Model Files"]
    end
    
    HF -->|"Direct Download"| PT_MODEL
    TF_CKPT -->|"Convert with Transformers"| CONVERT
    CONVERT --> PT_MODEL
    
    subgraph "PyTorch Files"
        CONFIG["config.json"]
        VOCAB["vocab.txt"]
        WEIGHTS["pytorch_model.bin"]
    end
    
    PT_MODEL --- CONFIG
    PT_MODEL --- VOCAB
    PT_MODEL --- WEIGHTS
```

Sources: [README.md:135-143](), [README_EN.md:113-121]()

## Fine-tuning with Hugging Face

When fine-tuning Chinese BERT-wwm models on downstream tasks, here's a typical process:

```python
from transformers import BertTokenizer, BertForSequenceClassification, Trainer, TrainingArguments

# Load tokenizer and model
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-bert-wwm")
model = BertForSequenceClassification.from_pretrained("hfl/chinese-bert-wwm", num_labels=2)

# Prepare training arguments
training_args = TrainingArguments(
    output_dir="./results",
    learning_rate=3e-5,  # Important: use task-specific learning rates
    per_device_train_batch_size=16,
    num_train_epochs=3,
)

# Initialize Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
)

# Train model
trainer.train()
```

### Learning Rate Recommendations

The following learning rates are recommended for different tasks when fine-tuning:

| Task | Learning Rate |
| --- | --- |
| CMRC 2018 (Reading Comprehension) | 3e-5 |
| DRCD (Reading Comprehension) | 3e-5 |
| CJRC (Legal Reading Comprehension) | 4e-5 |
| XNLI (Natural Language Inference) | 3e-5 |
| ChnSentiCorp (Sentiment Analysis) | 2e-5 |
| LCQMC (Sentence Matching) | 2e-5 |
| BQ Corpus (Sentence Matching) | 3e-5 |
| THUCNews (Text Classification) | 2e-5 |

Sources: [README.md:229-244](), [README_EN.md:209-217](), [README.md:410-412](), [README_EN.md:372-374]()

## Common Issues and Solutions

1. **Unexpected results when using RobertaTokenizer/RobertaModel**:
   - Even though some models have "RoBERTa" in their names, always use `BertTokenizer` and `BertModel` classes.
   - The "RoBERTa" in the model names indicates the training methodology, not the model architecture for loading.

2. **Performance considerations**:
   - Initial learning rate is crucial for performance and should be tuned for specific tasks.
   - Batch size affects performance significantly; smaller batch sizes typically lead to lower performance.

3. **Multilingual and Traditional Chinese**:
   - For Traditional Chinese text, BERT-wwm and BERT-wwm-ext are recommended.

Sources: [README.md:170](), [README_EN.md:148](), [README.md:410-416](), [README_EN.md:372-380](), [README.md:445](), [README_EN.md:409]()

## Comparing Performance

Users should select the appropriate model based on their specific task requirements. The following table provides a general performance comparison across different tasks (showing test set scores):

| Model | CMRC 2018 | DRCD | XNLI | ChnSentiCorp | LCQMC | BQ Corpus |
| --- | --- | --- | --- | --- | --- | --- |
| BERT-wwm | 70.5/87.4 | 82.8/89.7 | 78.2 | 95.4 | 87.0 | 85.2 |
| BERT-wwm-ext | 71.4/87.7 | 83.6/90.4 | 78.7 | 95.3 | 87.1 | 85.3 |
| RoBERTa-wwm-ext | 72.6/89.4 | 85.6/92.0 | 78.8 | 95.6 | 86.4 | 85.0 |
| RoBERTa-wwm-ext-large | 74.2/90.6 | 89.6/94.5 | 81.2 | 95.8 | 87.0 | 85.8 |
| RBT3 | 62.2/81.8 | 75.0/83.9 | 72.3 | 92.8 | 85.1 | 83.3 |
| RBTL3 | 63.3/83.4 | 77.2/85.6 | 74.0 | 94.2 | 85.1 | 83.6 |

Sources: [README.md:266-304](), [README_EN.md:240-301](), [README.md:384-398](), [README_EN.md:346-360]()

## Conclusion

Hugging Face integration provides a convenient and efficient way to use Chinese BERT-wwm models in NLP applications. By following the guidelines in this document, users can effectively leverage these pre-trained models for various Chinese language processing tasks. Remember to use `BertTokenizer` and `BertModel` for loading all variants of these models, and adjust the learning rate according to your specific task for optimal performance.

---

# Page: PaddleHub Integration

# PaddleHub Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page provides a comprehensive guide on how to use the Chinese BERT-wwm family of models through PaddleHub, a pre-trained model management toolkit developed by Baidu's PaddlePaddle team. For information about integrating with Hugging Face Transformers, see [Hugging Face Integration](#5.1), and for direct model downloads, see [Direct Download and Usage](#5.3).

## What is PaddleHub

PaddleHub is a pre-trained model toolkit developed by Baidu, allowing users to easily download, manage, and fine-tune various pre-trained models using the PaddlePaddle deep learning framework. As of March 2020, all Chinese BERT-wwm models have been officially integrated into PaddleHub, providing a convenient alternative method for model access.

Sources: [README.md:55-55](), [README_EN.md:35-35]()

## Model Integration Architecture

The following diagram illustrates how PaddleHub integrates with the Chinese BERT-wwm models, and how users interact with these models:

```mermaid
graph TD
    subgraph "Chinese-BERT-wwm Model Family"
        BERT_WWM["BERT-wwm"]
        BERT_WWM_EXT["BERT-wwm-ext"]
        ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
        RBT3["RBT3"]
        RBTL3["RBTL3"]
    end

    subgraph "PaddleHub Framework"
        MODULE_REG["Module Registry"]
        DOWNLOAD["Download Manager"]
        TASK_FINETUNE["Task Fine-tuning API"]
        INFERENCE["Inference API"]
    end

    subgraph "User Application"
        HUB_IMPORT["import paddlehub as hub"]
        MODULE_LOAD["module = hub.Module(name=...)"]
        TASK_API["Task API Usage"]
        PREDICT["Prediction"]
    end

    BERT_WWM --> MODULE_REG
    BERT_WWM_EXT --> MODULE_REG
    ROBERTA_WWM_EXT --> MODULE_REG
    ROBERTA_WWM_EXT_LARGE --> MODULE_REG
    RBT3 --> MODULE_REG
    RBTL3 --> MODULE_REG

    MODULE_REG --> DOWNLOAD
    HUB_IMPORT --> MODULE_LOAD
    MODULE_LOAD --> DOWNLOAD
    DOWNLOAD --> TASK_FINETUNE
    DOWNLOAD --> INFERENCE
    TASK_FINETUNE --> TASK_API
    INFERENCE --> PREDICT
```

Sources: [README.md:183-201](), [README_EN.md:161-179]()

## Installation

Before using PaddleHub, you need to install PaddlePaddle and PaddleHub packages:

```bash
# Install PaddlePaddle (CPU version)
pip install paddlepaddle

# Install PaddlePaddle (GPU version - optional)
pip install paddlepaddle-gpu

# Install PaddleHub
pip install paddlehub
```

Sources: [README.md:184-185](), [README_EN.md:163-167]()

## Available Models in PaddleHub

The following table lists all Chinese BERT-wwm models available through PaddleHub:

| Model | MODULE_NAME | Description |
|-------|-------------|-------------|
| BERT-wwm | chinese-bert-wwm | Original Chinese BERT with whole word masking, trained on Chinese Wikipedia |
| BERT-wwm-ext | chinese-bert-wwm-ext | Extended version with additional training data beyond Wikipedia |
| RoBERTa-wwm-ext | chinese-roberta-wwm-ext | RoBERTa-like optimization on BERT-wwm-ext |
| RoBERTa-wwm-ext-large | chinese-roberta-wwm-ext-large | Large version of RoBERTa-wwm-ext with 24-layer Transformer |
| RBT3 | rbt3 | 3-layer distilled version of RoBERTa-wwm-ext |
| RBTL3 | rbtl3 | 3-layer distilled version of RoBERTa-wwm-ext-large |

Sources: [README.md:192-201](), [README_EN.md:170-179]()

## Loading Models with PaddleHub

Loading a model with PaddleHub is straightforward and requires only a few lines of code:

```python
import paddlehub as hub

# Load a specific model by its MODULE_NAME
# For example, to load the RoBERTa-wwm-ext model:
module = hub.Module(name="chinese-roberta-wwm-ext")
```

You can replace `"chinese-roberta-wwm-ext"` with any of the MODULE_NAME values from the table above to load different models.

Sources: [README.md:187-189](), [README_EN.md:166-168]()

## PaddleHub Model Workflow

The following diagram illustrates the typical workflow when using Chinese BERT-wwm models through PaddleHub:

```mermaid
sequenceDiagram
    participant User
    participant PaddleHub as "PaddleHub Client"
    participant Registry as "PaddleHub Registry"
    participant Model as "Chinese-BERT-wwm Model"
    participant Task as "Downstream NLP Task"
    
    User->>PaddleHub: import paddlehub as hub
    User->>PaddleHub: module = hub.Module(name="MODULE_NAME")
    PaddleHub->>Registry: Request model
    Registry-->>PaddleHub: Download model if not cached
    PaddleHub-->>User: Return loaded module
    
    Note over User,Task: Task-specific usage
    
    alt Text Classification
        User->>Model: Create ClassifyReader
        User->>Model: Create ClassifyTask with module
        User->>Model: Execute finetune/predict
    else Sequence Labeling
        User->>Model: Create SequenceLabelReader
        User->>Model: Create SequenceLabelTask with module
        User->>Model: Execute finetune/predict
    else Reading Comprehension
        User->>Model: Create MRCReader
        User->>Model: Create MRCTask with module
        User->>Model: Execute finetune/predict
    end
    
    Model-->>Task: Apply model to task
    Task-->>User: Return results
```

Sources: [README.md:183-201](), [README_EN.md:161-179]()

## Basic Usage Examples

### Text Classification Example

```python
import paddlehub as hub
from paddlehub.dataset.base_nlp_dataset import TextClassificationDataset

# Load model
module = hub.Module(name="chinese-roberta-wwm-ext")

# Prepare dataset (customize with your own data)
train_dataset = TextClassificationDataset(
    data=train_data,
    label_list=label_list
)

# Create text classification task
classifiction_task = hub.TextClassifierTask(
    data_reader=ClassifyReader(
        dataset=train_dataset,
        vocab_path=module.get_vocab_path()
    ),
    feature=hub.BertTextFeature(
        max_seq_len=128,
        tokenizer=module.get_tokenizer()
    ),
    num_classes=len(label_list),
    hub_module=module
)

# Fine-tune the model
classifiction_task.finetune_and_eval()

# Predict with the model
classifiction_task.predict(data=predict_data)
```

### Sequence Labeling Example

```python
import paddlehub as hub
from paddlehub.dataset.base_nlp_dataset import SequenceLabelingDataset

# Load model
module = hub.Module(name="chinese-bert-wwm")

# Prepare dataset (customize with your own data)
train_dataset = SequenceLabelingDataset(
    data=train_data,
    label_list=label_list
)

# Create sequence labeling task
sequence_task = hub.SequenceLabelTask(
    data_reader=SequenceLabelReader(
        dataset=train_dataset,
        vocab_path=module.get_vocab_path()
    ),
    feature=hub.BertTextFeature(
        max_seq_len=128,
        tokenizer=module.get_tokenizer()
    ),
    num_classes=len(label_list),
    hub_module=module
)

# Fine-tune the model
sequence_task.finetune_and_eval()

# Predict with the model
sequence_task.predict(data=predict_data)
```

Sources: [README.md:187-201](), [README_EN.md:166-179]()

## PaddleHub Model Integration Details

The following diagram shows how Chinese BERT-wwm models are integrated into PaddleHub and how they connect to the PaddlePaddle ecosystem:

```mermaid
graph TD
    subgraph "PaddleHub Framework Components"
        HubModule["hub.Module Class"]
        HubTask["hub.Task Classes"]
        HubFeature["hub.Feature Classes"]
        HubReader["hub.Reader Classes"]
    end

    subgraph "Chinese-BERT-wwm Model Components"
        Assets["Model Assets (Parameters)"]
        Vocab["Vocabulary File"]
        Config["Configuration File"]
        Tokenizer["Tokenizer"]
    end

    subgraph "PaddlePaddle Components"
        Fluid["Fluid API"]
        Layers["Neural Network Layers"]
        IO["Data Input/Output"]
        Executor["Executor (Training/Inference)"]
    end

    HubModule --> Assets
    HubModule --> Vocab
    HubModule --> Config
    HubModule --> Tokenizer
    
    HubModule --> HubTask
    HubFeature --> HubTask
    HubReader --> HubTask
    
    HubTask --> Fluid
    Fluid --> Layers
    Fluid --> IO
    Fluid --> Executor
    
    Assets --> Fluid
```

Sources: [README.md:183-201](), [README_EN.md:161-179]()

## Advantages of Using PaddleHub

1. **Simplified Model Management**: PaddleHub handles downloading, caching, and versioning of models automatically.

2. **Task-Oriented API**: PaddleHub provides high-level APIs for common NLP tasks, reducing the code needed for fine-tuning and inference.

3. **PaddlePaddle Integration**: Seamless integration with the PaddlePaddle deep learning framework and ecosystem.

4. **Chinese-Optimized**: PaddlePaddle has strong support for Chinese NLP tasks, making it a good fit for Chinese BERT-wwm models.

5. **Serverless Deployment**: PaddleHub supports easy deployment to PaddleServing for production environments.

Sources: [README.md:182-201](), [README_EN.md:161-179]()

## Comparison with Other Integration Methods

| Feature | PaddleHub | Hugging Face | Direct Download |
|---------|-----------|--------------|----------------|
| Framework | PaddlePaddle | PyTorch/TensorFlow | TensorFlow (original) |
| Installation | `pip install paddlehub` | `pip install transformers` | Manual download |
| Model Loading | `hub.Module(name="...")` | `BertModel.from_pretrained("...")` | Manual loading |
| Ease of Use | High-level task APIs | Mid-level model APIs | Low-level, requires custom code |
| Additional Features | Task fine-tuning, serving | Model conversion, pipeline API | Full control |
| Ecosystem | PaddlePaddle tools | Hugging Face tools | Any TensorFlow tools |

Sources: [README.md:162-201](), [README_EN.md:140-179]()

## Additional Resources

- [PaddleHub GitHub Repository](https://github.com/PaddlePaddle/PaddleHub)
- [PaddleHub Documentation](https://www.paddlepaddle.org.cn/hubdetail)
- [PaddlePaddle Official Website](https://www.paddlepaddle.org.cn/)

For more specific use cases or advanced configurations, please refer to the PaddleHub documentation.

Sources: [README.md:195-201](), [README_EN.md:174-179]()

---

# Page: Direct Download and Usage

# Direct Download and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page provides comprehensive instructions for directly downloading Chinese BERT-wwm model files and manually integrating them into your projects. Unlike the integration methods covered in [Hugging Face Integration](#5.1) and [PaddleHub Integration](#5.2), this approach gives you more control over the model files and implementation details.

## 1. Available Models for Direct Download

The following pre-trained models are available for direct download from both Google Drive (for users outside China) and Baidu Pan (for users in China). All models are provided in both TensorFlow and PyTorch formats where available.

| Model | Description | Google Drive | Baidu Pan |
| ----- | ----------- | ------------ | --------- |
| **`RBT6, Chinese`** | 6-layer RoBERTa on extended data | - | TensorFlow (password: hniy) |
| **`RBT4, Chinese`** | 4-layer RoBERTa on extended data | - | TensorFlow (password: sjpt) |
| **`RBTL3, Chinese`** | 3-layer RoBERTa-large on extended data | TensorFlow & PyTorch | TensorFlow (password: s6cu) |
| **`RBT3, Chinese`** | 3-layer RoBERTa on extended data | TensorFlow & PyTorch | TensorFlow (password: 5a57) |
| **`RoBERTa-wwm-ext-large, Chinese`** | Large RoBERTa with WWM on extended data | TensorFlow & PyTorch | TensorFlow (password: dqqe) |
| **`RoBERTa-wwm-ext, Chinese`** | RoBERTa with WWM on extended data | TensorFlow & PyTorch | TensorFlow (password: vybq) |
| **`BERT-wwm-ext, Chinese`** | BERT with WWM on extended data | TensorFlow & PyTorch | TensorFlow (password: wgnt) |
| **`BERT-wwm, Chinese`** | BERT with WWM on Chinese Wikipedia | TensorFlow & PyTorch | TensorFlow (password: qfh8) |
| `BERT-base, Chinese` (Google) | Original Google Chinese BERT | [Google Cloud](https://storage.googleapis.com/bert_models/2018_11_03/chinese_L-12_H-768_A-12.zip) | - |

Sources: [README.md:120-131](), [README_EN.md:99-111]()

## 2. Model Package Contents

Upon downloading and extracting any of the model packages (approximately 400MB in size), you will find the following files:

```
chinese_wwm_L-12_H-768_A-12.zip
    |- bert_model.ckpt      # Model weights
    |- bert_model.meta      # Model meta information
    |- bert_model.index     # Model index information
    |- bert_config.json     # Model parameters
    |- vocab.txt            # Vocabulary
```

For PyTorch versions, the package will contain:
```
chinese_wwm_L-12_H-768_A-12.zip
    |- pytorch_model.bin    # PyTorch model weights
    |- bert_config.json     # Model parameters
    |- vocab.txt            # Vocabulary
```

Note that `bert_config.json` and `vocab.txt` are identical to Google's original Chinese BERT.

Sources: [README.md:147-159](), [README_EN.md:126-138]()

## 3. Direct Download Workflow

The following diagram illustrates the typical workflow for directly downloading and using the model files:

```mermaid
flowchart TD
    subgraph "Download Options"
        GD["Google Drive"] --> |"For users outside China"| ZIP["Model ZIP File"]
        BP["Baidu Pan"] --> |"For users in China"| ZIP
    end
    
    ZIP --> |"Extract"| FILES["Model Files"]
    
    subgraph "Usage Options"
        FILES --> TF["TensorFlow Usage"]
        FILES --> PT["PyTorch Usage"]
        FILES --> CONVERT["Convert to Other Format"]
    end
    
    CONVERT --> HF["Hugging Face Format"]
    CONVERT --> PH["PaddleHub Format"]
```

Sources: [README.md:120-131](), [README.md:137-142](), [README_EN.md:99-111]()

## 4. TensorFlow Direct Usage

To use the downloaded TensorFlow model directly, you'll need to load the checkpoint files using TensorFlow's built-in functions:

```python
import tensorflow as tf

# Initialize session
session = tf.Session()

# Load checkpoint 
saver = tf.train.Saver()
saver.restore(session, "path/to/bert_model.ckpt")

# Now you can use the model for inference
```

You'll need to replicate the BERT model structure using TensorFlow code, which can be found in the original BERT repository. For Chinese BERT-wwm, the model structure is identical to the original BERT.

Sources: [README.md:147-159](), [README.md:22]()

## 5. PyTorch Direct Usage

If you've downloaded the PyTorch version, you can load it directly using PyTorch:

```python
import torch
from torch import nn

# Load the model state dictionary
model_state_dict = torch.load("path/to/pytorch_model.bin")

# Initialize your model architecture (needs to match the pre-trained model)
model = YourBertModel(config)  # Define this class according to BERT architecture
model.load_state_dict(model_state_dict)

# Set to evaluation mode
model.eval()
```

As with TensorFlow, you'll need to define the model architecture that matches the BERT structure.

Sources: [README.md:135-142]()

## 6. Converting Between Formats

### TensorFlow to PyTorch Conversion

If you only have the TensorFlow checkpoint and need a PyTorch version, you can convert it using the Transformers library:

```python
from transformers import BertConfig
from transformers.models.bert.convert_bert_original_tf_checkpoint_to_pytorch import convert_tf_checkpoint_to_pytorch

# Paths to your checkpoint files
tf_checkpoint_path = "path/to/bert_model.ckpt"
bert_config_file = "path/to/bert_config.json"
pytorch_dump_path = "path/to/output/pytorch_model.bin"

# Convert
convert_tf_checkpoint_to_pytorch(
    tf_checkpoint_path,
    bert_config_file,
    pytorch_dump_path
)
```

### Manual vs. Framework Integration

The following diagram illustrates the relationship between direct model usage and framework-based integration:

```mermaid
graph TD
    subgraph "Model Files"
        TF["TensorFlow Checkpoint Files<br>bert_model.ckpt<br>bert_model.meta<br>bert_model.index"]
        PT["PyTorch Model File<br>pytorch_model.bin"]
        CONFIG["Configuration Files<br>bert_config.json<br>vocab.txt"]
    end
    
    subgraph "Direct Usage"
        TF --> TFDIR["TensorFlow Direct Loading<br>tf.train.Saver().restore()"]
        PT --> PTDIR["PyTorch Direct Loading<br>torch.load()"]
        CONFIG --> TFDIR
        CONFIG --> PTDIR
    end
    
    subgraph "Framework Integration"
        TF --> |"Convert or Upload"| HF["Hugging Face Transformers<br>from_pretrained()"]
        PT --> |"Upload"| HF
        CONFIG --> HF
        TF --> |"Convert or Upload"| PH["PaddleHub<br>hub.Module()"]
        CONFIG --> PH
    end
```

Sources: [README.md:137-142](), [README.md:162-182](), [README_EN.md:140-179]()

## 7. Downloading Large Files

### From Google Drive

For Google Drive links:
1. Click on the provided Google Drive link
2. If the file is too large, you might see a message indicating that Google Drive can't scan it for viruses
3. Click on "Download anyway" to proceed
4. Wait for the download to complete

### From Baidu Pan

For Baidu Pan links:
1. Click on the provided Baidu Pan link
2. Enter the password provided in the model table
3. Click the download button
4. You may need to install Baidu's download application for large files
5. Follow the instructions to complete the download

Sources: [README.md:146-147](), [README_EN.md:123-125]()

## 8. Format Comparison

The following table compares the different ways to access the models:

| Access Method | Advantages | Disadvantages |
| ------------- | ---------- | ------------- |
| Direct Download | Full control over model files, No dependencies on external frameworks | Requires manual implementation of model loading and usage, Larger file storage |
| Hugging Face Transformers | Easy to use API, Consistent interface across models, Automatic downloading | Requires internet for first use, Dependent on external library |
| PaddleHub | Native integration with PaddlePaddle, Easy to use API | Requires PaddlePaddle, Limited to specific frameworks |

Sources: [README.md:162-182](), [README_EN.md:140-179]()

## 9. Usage Considerations

When directly using the model files, keep in mind:

1. The models do not include MLM (Masked Language Modeling) task weights. If you need to do MLM, you'll need to further pre-train the model with additional data.

2. Chinese text does not need to be word-segmented for input. Whole Word Masking only affects the pre-training process, not the downstream task input format.

3. For all models in this repository, use the original BERT tokenization approach (not RoBERTa tokenization, despite some models having "RoBERTa" in their name).

4. The initialization learning rate is a critical hyperparameter that needs to be tuned for each task.

Sources: [README.md:117-118](), [README.md:170](), [README.md:428-431](), [README_EN.md:393-395]()

---

# Page: Performance Evaluation

# Performance Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the performance evaluation methodology and results for the Chinese BERT-wwm model family. It details the benchmarking process across multiple Chinese natural language processing tasks, comparison against baseline models, and analysis of performance characteristics. For information about the model architecture itself, see [Model Architecture](#2), and for details on how to integrate these models into your applications, see [Model Integration Guide](#5).

Sources: [README.md:226-257](), [README_EN.md:200-231]()

## Evaluation Methodology

### Experimental Setup

To ensure reliable and reproducible results, the following methodology was implemented:

- Each experiment was run 10 times with different random seeds
- Both maximum and average scores are reported (average scores in parentheses)
- Standard fine-tuning approach from the official BERT implementation was used
- Optimization was performed using AdamWeightDecayOptimizer for downstream tasks

For all models (except ERNIE), the same optimal learning rates were used across tasks to ensure fair comparison. ERNIE typically requires higher learning rates than other models in the comparison.

```mermaid
flowchart LR
    subgraph "Evaluation Process"
        direction TB
        A["Load Pre-trained Model"] --> B["Fine-tune on Task Data"]
        B --> C["Run 10 Experiments\nwith Different Seeds"]
        C --> D["Report Max and\nAverage Performance"]
    end
```

Sources: [README.md:226-257](), [README_EN.md:200-231]()

### Optimal Learning Rates

The following table shows the optimal learning rates for each model across different tasks. These rates were determined through extensive experimentation and are recommended as starting points when using these models.

| Task | BERT | ERNIE | BERT-wwm* |
|:-----|:----:|:-----:|:---------:|
| CMRC 2018 | 3e-5 | 8e-5 | 3e-5 |
| DRCD | 3e-5 | 8e-5 | 3e-5 |
| CJRC | 4e-5 | 8e-5 | 4e-5 |
| XNLI | 3e-5 | 5e-5 | 3e-5 |
| ChnSentiCorp | 2e-5 | 5e-5 | 2e-5 |
| LCQMC | 2e-5 | 3e-5 | 2e-5 |
| BQ Corpus | 3e-5 | 5e-5 | 3e-5 |
| THUCNews | 2e-5 | 5e-5 | 2e-5 |

*BERT-wwm* represents all WWM-based models including BERT-wwm, BERT-wwm-ext, RoBERTa-wwm-ext, and RoBERTa-wwm-ext-large.

Sources: [README.md:230-243](), [README_EN.md:205-217]()

### Evaluation Tasks and Metrics

The models were evaluated across a diverse set of Chinese NLP tasks spanning different complexity levels and language processing requirements:

```mermaid
graph TD
    subgraph "Chinese NLP Evaluation Tasks"
        MRC["Machine Reading Comprehension<br>(EM/F1 Metrics)"]
        NLI["Natural Language Inference<br>(Accuracy)"]
        SA["Sentiment Analysis<br>(Accuracy)"]
        SM["Sentence Matching<br>(Accuracy)"]
        TC["Text Classification<br>(Accuracy)"]
    end
    
    subgraph "MRC Tasks"
        CMRC["CMRC 2018<br>(Simplified Chinese)"]
        DRCD["DRCD<br>(Traditional Chinese)"]
        CJRC["CJRC<br>(Legal Domain)"]
    end
    
    subgraph "Sentence Tasks"
        XNLI["XNLI"]
        CSC["ChnSentiCorp"]
        LCQMC["LCQMC"]
        BQ["BQ Corpus<br>(Banking Domain)"]
        THUC["THUCNews<br>(10-category)"]
    end
    
    MRC --> CMRC
    MRC --> DRCD
    MRC --> CJRC
    NLI --> XNLI
    SA --> CSC
    SM --> LCQMC
    SM --> BQ
    TC --> THUC
```

Sources: [README.md:248-256](), [README_EN.md:220-227]()

## Performance Results

### Machine Reading Comprehension Tasks

Machine reading comprehension evaluates a model's ability to understand text and answer questions based on the given context. We use three datasets of increasing difficulty and domain specialization.

#### CMRC 2018

CMRC 2018 is a span-extraction machine reading comprehension dataset in simplified Chinese, similar to SQuAD. The model must extract spans from a given passage to answer questions.

| Model | Development Set | Test Set | Challenge Set |
|:------|:---------------:|:--------:|:-------------:|
| BERT | 65.5 (64.4) / 84.5 (84.0) | 70.0 (68.7) / 87.0 (86.3) | 18.6 (17.0) / 43.3 (41.3) |
| ERNIE | 65.4 (64.3) / 84.7 (84.2) | 69.4 (68.2) / 86.6 (86.1) | 19.6 (17.0) / 44.3 (42.8) |
| **BERT-wwm** | 66.3 (65.0) / 85.6 (84.7) | 70.5 (69.1) / 87.4 (86.7) | 21.0 (19.3) / 47.0 (43.9) |
| **BERT-wwm-ext** | 67.1 (65.6) / 85.7 (85.0) | 71.4 (70.0) / 87.7 (87.0) | 24.0 (20.0) / 47.3 (44.6) |
| **RoBERTa-wwm-ext** | 67.4 (66.5) / 87.2 (86.5) | 72.6 (71.4) / 89.4 (88.8) | 26.2 (24.6) / 51.0 (49.1) |
| **RoBERTa-wwm-ext-large** | **68.5 (67.6) / 88.4 (87.9)** | **74.2 (72.4) / 90.6 (90.0)** | **31.5 (30.1) / 60.1 (57.5)** |

*Metrics: EM / F1. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:262-275](), [README_EN.md:233-246]()

#### DRCD

DRCD is a span-extraction machine reading comprehension dataset in traditional Chinese. This helps evaluate model performance on traditional Chinese text.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 83.1 (82.7) / 89.9 (89.6) | 82.2 (81.6) / 89.2 (88.8) |
| ERNIE | 73.2 (73.0) / 83.9 (83.8) | 71.9 (71.4) / 82.5 (82.3) |
| **BERT-wwm** | 84.3 (83.4) / 90.5 (90.2) | 82.8 (81.8) / 89.7 (89.0) |
| **BERT-wwm-ext** | 85.0 (84.5) / 91.2 (90.9) | 83.6 (83.0) / 90.4 (89.9) |
| **RoBERTa-wwm-ext** | 86.6 (85.9) / 92.5 (92.2) | 85.6 (85.2) / 92.0 (91.7) |
| **RoBERTa-wwm-ext-large** | **89.6 (89.1) / 94.8 (94.4)** | **89.6 (88.9) / 94.5 (94.1)** |

*Metrics: EM / F1. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:277-290](), [README_EN.md:248-260]()

#### CJRC

CJRC is a machine reading comprehension dataset focused on the Chinese legal domain, testing domain-specific understanding.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 54.6 (54.0) / 75.4 (74.5) | 55.1 (54.1) / 75.2 (74.3) |
| ERNIE | 54.3 (53.9) / 75.3 (74.6) | 55.0 (53.9) / 75.0 (73.9) |
| **BERT-wwm** | 54.7 (54.0) / 75.2 (74.8) | 55.1 (54.1) / 75.4 (74.4) |
| **BERT-wwm-ext** | 55.6 (54.8) / 76.0 (75.3) | 55.6 (54.9) / 75.8 (75.0) |
| **RoBERTa-wwm-ext** | 58.7 (57.6) / 79.1 (78.3) | 59.0 (57.8) / 79.0 (78.0) |
| **RoBERTa-wwm-ext-large** | **62.1 (61.1) / 82.4 (81.6)** | **62.4 (61.4) / 82.2 (81.0)** |

*Metrics: EM / F1. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:292-304](), [README_EN.md:262-274]()

### Natural Language Inference

#### XNLI

The XNLI dataset is used to evaluate cross-lingual natural language inference ability. The task requires determining whether a premise entails a hypothesis, contradicts it, or neither (neutral).

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 77.8 (77.4) | 77.8 (77.5) |
| ERNIE | 79.7 (79.4) | 78.6 (78.2) |
| **BERT-wwm** | 79.0 (78.4) | 78.2 (78.0) |
| **BERT-wwm-ext** | 79.4 (78.6) | 78.7 (78.3) |
| **RoBERTa-wwm-ext** | 80.0 (79.2) | 78.8 (78.3) |
| **RoBERTa-wwm-ext-large** | **82.1 (81.3)** | **81.2 (80.6)** |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:307-319](), [README_EN.md:276-288]()

### Sentiment Analysis

#### ChnSentiCorp

ChnSentiCorp is a binary sentiment classification dataset for evaluating sentiment analysis capabilities.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 94.7 (94.3) | 95.0 (94.7) |
| ERNIE | 95.4 (94.8) | 95.4 **(95.3)** |
| **BERT-wwm** | 95.1 (94.5) | 95.4 (95.0) |
| **BERT-wwm-ext** | 95.4 (94.6) | 95.3 (94.7) |
| **RoBERTa-wwm-ext** | 95.0 (94.6) | 95.6 (94.8) |
| **RoBERTa-wwm-ext-large** | **95.8 (94.9)** | **95.8** (94.9) |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:321-333](), [README_EN.md:289-301]()

### Sentence Matching Tasks

These tasks evaluate the model's ability to determine semantic equivalence between sentence pairs.

#### LCQMC

LCQMC evaluates whether two questions have the same intent, focused on general domain text.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 89.4 (88.4) | 86.9 (86.4) |
| ERNIE | 89.8 (89.6) | **87.2 (87.0)** |
| **BERT-wwm** | 89.4 (89.2) | 87.0 (86.8) |
| **BERT-wwm-ext** | 89.6 (89.2) | 87.1 (86.6) |
| **RoBERTa-wwm-ext** | 89.0 (88.7) | 86.4 (86.1) |
| **RoBERTa-wwm-ext-large** | **90.4 (90.0)** | 87.0 (86.8) |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:339-350](), [README_EN.md:306-316]()

#### BQ Corpus

BQ Corpus is a sentence pair matching dataset focused on the banking domain.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 86.0 (85.5) | 84.8 (84.6) |
| ERNIE | 86.3 (85.5) | 85.0 (84.6) |
| **BERT-wwm** | 86.1 (85.6) | 85.2 **(84.9)** |
| **BERT-wwm-ext** | **86.4** (85.5) | 85.3 (84.8) |
| **RoBERTa-wwm-ext** | 86.0 (85.4) | 85.0 (84.6) |
| **RoBERTa-wwm-ext-large** | 86.3 **(85.7)** | **85.8 (84.9)** |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:352-364](), [README_EN.md:317-328]()

### Text Classification

#### THUCNews

THUCNews is a document-level text classification dataset with 10 categories of news articles.

| Model | Development Set | Test Set |
|:------|:---------------:|:--------:|
| BERT | 97.7 (97.4) | 97.8 (97.6) |
| ERNIE | 97.6 (97.3) | 97.5 (97.3) |
| **BERT-wwm** | 98.0 (97.6) | 97.8 (97.6) |
| **BERT-wwm-ext** | 97.7 (97.5) | 97.7 (97.5) |
| **RoBERTa-wwm-ext** | 98.3 (97.9) | 97.7 (97.5) |
| **RoBERTa-wwm-ext-large** | 98.3 (97.7) | 97.8 (97.6) |

*Metric: Accuracy. The first number is the maximum score, and the number in parentheses is the average score across 10 runs.*

Sources: [README.md:366-379](), [README_EN.md:330-342]()

## Small Parameter Models Performance

The project also evaluated smaller parameter models (RBT3 and RBTL3) which have only 3 Transformer layers instead of the standard 12 or 24 layers. These models are designed for scenarios where computational resources are limited.

```mermaid
graph TD
    subgraph "Model Size Comparison"
        direction LR
        RL["RoBERTa-wwm-ext-large<br>24-layer, 1024-hidden<br>325M parameters"]
        R["RoBERTa-wwm-ext<br>12-layer, 768-hidden<br>102M parameters"]
        RBTL["RBTL3<br>3-layer, 1024-hidden<br>61M parameters (59.8%)"]
        RBT["RBT3<br>3-layer, 768-hidden<br>38M parameters (37.3%)"]
        
        RL --- R
        R --- RBTL
        RBTL --- RBT
    end
```

Performance comparison of small models across tasks (test set only):

| Model | CMRC 2018 | DRCD | XNLI | ChnSentiCorp | LCQMC | BQ Corpus | Average | Parameters |
|:------|:---------:|:----:|:----:|:------------:|:-----:|:---------:|:-------:|:----------:|
| RoBERTa-wwm-ext-large | 74.2 / 90.6 | 89.6 / 94.5 | 81.2 | 95.8 | 87.0 | 85.8 | 87.335 | 325M |
| RoBERTa-wwm-ext | 72.6 / 89.4 | 85.6 / 92.0 | 78.8 | 95.6 | 86.4 | 85.0 | 85.675 | 102M |
| RBTL3 | 63.3 / 83.4 | 77.2 / 85.6 | 74.0 | 94.2 | 85.1 | 83.6 | 80.800 | 61M (59.8%) |
| RBT3 | 62.2 / 81.8 | 75.0 / 83.9 | 72.3 | 92.8 | 85.1 | 83.3 | 79.550 | 38M (37.3%) |

Relative performance compared to RoBERTa-wwm-ext:

| Model | CMRC 2018 | DRCD | XNLI | ChnSentiCorp | LCQMC | BQ Corpus | Average | Classification Average |
|:------|:---------:|:----:|:----:|:------------:|:-----:|:---------:|:-------:|:----------------------:|
| RoBERTa-wwm-ext-large | 102.2% / 101.3% | 104.7% / 102.7% | 103.0% | 100.2% | 100.7% | 100.9% | 101.9% | 101.2% |
| RoBERTa-wwm-ext | 100% / 100% | 100% / 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| RBTL3 | 87.2% / 93.3% | 90.2% / 93.0% | 93.9% | 98.5% | 98.5% | 98.4% | 94.3% | 97.35% |
| RBT3 | 85.7% / 91.5% | 87.6% / 91.2% | 91.8% | 97.1% | 98.5% | 98.0% | 92.9% | 96.35% |

Key observations:
- Small models (RBT3, RBTL3) retain a surprisingly high percentage of performance despite having far fewer parameters
- Classification tasks see less performance degradation than more complex MRC tasks
- RBTL3 (based on large architecture with 3 layers) outperforms RBT3 (based on base architecture with 3 layers)

Sources: [README.md:381-407](), [README_EN.md:343-370]()

## Performance Trends and Analysis

```mermaid
graph TD
    subgraph "Performance Patterns by Task Type"
        direction TB
        MRC["Machine Reading Comprehension<br>(Complex, Context-Heavy)"]
        NLI["Natural Language Inference<br>(Medium Complexity)"]
        CLAS["Classification/Matching<br>(Lower Complexity)"]
        
        MRC --> MH["High Gain from:<br>- Larger Models<br>- Whole Word Masking<br>- Extended Data"]
        NLI --> MM["Medium Gain from:<br>- Larger Models<br>- Whole Word Masking"]
        CLAS --> ML["Lower Gain from:<br>- Model Variations<br>- More Similar Performance"]
    end
```

Based on the evaluation results, several performance patterns emerge:

1. **Task Complexity Impact**: 
   - Complex tasks like machine reading comprehension show much larger performance gaps between different model variants
   - Simpler classification tasks show smaller performance differences between models

2. **Model Size Effects**:
   - RoBERTa-wwm-ext-large consistently outperforms other models across all tasks
   - Performance gains from larger models are more pronounced in complex tasks

3. **Whole Word Masking Benefits**:
   - WWM variants consistently outperform their non-WWM counterparts
   - The benefit is most noticeable in reading comprehension tasks

4. **Training Data Impact**:
   - Models trained on extended data (ext suffix) perform better than those trained only on Wikipedia
   - The performance gap is more evident in domain-specific tasks

5. **Small Model Efficiency**:
   - 3-layer models (RBT3, RBTL3) retain 92-97% of base model performance on classification tasks
   - Even on complex MRC tasks, they maintain 85-93% performance with only 37-60% of the parameters

Sources: [README.md:248-407](), [README_EN.md:219-370]()

## Practical Recommendations

Based on the performance evaluation results, here are some practical recommendations for model selection:

1. **For resource-constrained environments**:
   - RBT3 provides a good balance of performance and efficiency for classification tasks
   - RBTL3 is recommended when additional performance is needed and resources permit

2. **For machine reading comprehension**:
   - RoBERTa-wwm-ext-large offers the best performance, especially on difficult examples
   - If compute resources are limited, RoBERTa-wwm-ext provides strong performance

3. **For sentiment analysis and text classification**:
   - The performance differences between models are smaller
   - BERT-wwm or BERT-wwm-ext offer a good balance of performance and efficiency

4. **For traditional Chinese text**:
   - BERT-wwm and BERT-wwm-ext perform well on traditional Chinese (DRCD dataset)
   - ERNIE is not recommended for traditional Chinese tasks (significant performance drop)

5. **For domain-specific tasks**:
   - Models with extended training data (ext suffix) generally perform better on domain-specific tasks
   - For legal domain (CJRC), RoBERTa-wwm-ext or its large variant is strongly recommended

Remember to always tune the learning rate according to the recommended values for each task, as this significantly impacts performance.

Sources: [README.md:409-416](), [README_EN.md:372-380]()

---

# Page: Machine Reading Comprehension

# Machine Reading Comprehension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [data/cjrc/README.md](data/cjrc/README.md)
- [data/cmrc2018/README.md](data/cmrc2018/README.md)
- [data/drcd/README.md](data/drcd/README.md)
- [pics/cmrc2018.png](pics/cmrc2018.png)
- [pics/drcd.png](pics/drcd.png)

</details>



This page documents the performance and implementation details of Machine Reading Comprehension (MRC) tasks using the Chinese BERT-wwm family of models. MRC evaluates a model's ability to understand text and extract answers to questions from given passages. For information about model architecture, see [Model Architecture](#2), and for evaluation on other NLP tasks, see [Performance Evaluation](#6).

## Overview of Chinese MRC Tasks

In the context of the Chinese BERT-wwm model family, MRC focuses primarily on span-extraction tasks where the model must identify a continuous span of text from a passage that answers a given question. The repository evaluates models on three major Chinese MRC datasets, each with different characteristics and challenges.

## MRC Task Structure

```mermaid
graph TD
    A["Input"] --> B["Chinese Passage"]
    A --> C["Chinese Question"]
    B --> D["Chinese BERT-wwm Model"]
    C --> D
    D --> E["Start Position Logits"]
    D --> F["End Position Logits"]
    E --> G["Extracted Answer Span"]
    F --> G
```

Sources: README.md:262-278, README_EN.md:233-245

## MRC Datasets

### CMRC 2018
The CMRC 2018 dataset was released by the Joint Laboratory of HIT and iFLYTEK Research. It's a span-extraction MRC dataset for Simplified Chinese, similar in format to the English SQuAD dataset.

The dataset is divided into:
- Development set
- Test set
- Challenge set (with more difficult questions designed to test deeper linguistic understanding)

Sources: README.md:263-264, data/cmrc2018/README.md

### DRCD
The DRCD (Delta Reading Comprehension Dataset) is a span-extraction MRC dataset for Traditional Chinese released by Delta Research Center in Taiwan. Like CMRC 2018, it follows a SQuAD-like format but focuses on Traditional Chinese text.

The dataset is divided into:
- Development set
- Test set

Sources: README.md:277-279, data/drcd/README.md

### CJRC
The CJRC (Chinese Judiciary Reading Comprehension) dataset focuses on the legal domain, testing domain-specific understanding and extraction. It was released by the Joint Laboratory of HIT and iFLYTEK Research.

The dataset is divided into:
- Development set
- Test set

Sources: README.md:292-294, data/cjrc/README.md

## Model Performance

Performance is measured using two key metrics:
- **EM (Exact Match)**: Percentage of predictions that exactly match the ground truth answer
- **F1 Score**: Harmonic mean of precision and recall at the token level

Values outside parentheses represent maximum scores across multiple runs, while values in parentheses show the average scores.

### CMRC 2018 Results

| Model | Development | Test | Challenge |
| :------- | :---------: | :---------: | :---------: |
| BERT | 65.5 (64.4) / 84.5 (84.0) | 70.0 (68.7) / 87.0 (86.3) | 18.6 (17.0) / 43.3 (41.3) |
| ERNIE | 65.4 (64.3) / 84.7 (84.2) | 69.4 (68.2) / 86.6 (86.1) | 19.6 (17.0) / 44.3 (42.8) |
| **BERT-wwm** | 66.3 (65.0) / 85.6 (84.7) | 70.5 (69.1) / 87.4 (86.7) | 21.0 (19.3) / 47.0 (43.9) |
| **BERT-wwm-ext** | 67.1 (65.6) / 85.7 (85.0) | 71.4 (70.0) / 87.7 (87.0) | 24.0 (20.0) / 47.3 (44.6) |
| **RoBERTa-wwm-ext** | 67.4 (66.5) / 87.2 (86.5) | 72.6 (71.4) / 89.4 (88.8) | 26.2 (24.6) / 51.0 (49.1) |
| **RoBERTa-wwm-ext-large** | **68.5 (67.6) / 88.4 (87.9)** | **74.2 (72.4) / 90.6 (90.0)** | **31.5 (30.1) / 60.1 (57.5)** |

Sources: README.md:269-274, README_EN.md:240-245

### DRCD Results

| Model | Development | Test |
| :------- | :---------: | :---------: |
| BERT | 83.1 (82.7) / 89.9 (89.6) | 82.2 (81.6) / 89.2 (88.8) |
| ERNIE | 73.2 (73.0) / 83.9 (83.8) | 71.9 (71.4) / 82.5 (82.3) |
| **BERT-wwm** | 84.3 (83.4) / 90.5 (90.2) | 82.8 (81.8) / 89.7 (89.0) |
| **BERT-wwm-ext** | 85.0 (84.5) / 91.2 (90.9) | 83.6 (83.0) / 90.4 (89.9) |
| **RoBERTa-wwm-ext** | 86.6 (85.9) / 92.5 (92.2) | 85.6 (85.2) / 92.0 (91.7) |
| **RoBERTa-wwm-ext-large** | **89.6 (89.1) / 94.8 (94.4)** | **89.6 (88.9) / 94.5 (94.1)** |

Sources: README.md:283-289, README_EN.md:252-258

### CJRC Results

| Model | Development | Test |
| :------- | :---------: | :---------: |
| BERT | 54.6 (54.0) / 75.4 (74.5) | 55.1 (54.1) / 75.2 (74.3) |
| ERNIE | 54.3 (53.9) / 75.3 (74.6) | 55.0 (53.9) / 75.0 (73.9) |
| **BERT-wwm** | 54.7 (54.0) / 75.2 (74.8) | 55.1 (54.1) / 75.4 (74.4) |
| **BERT-wwm-ext** | 55.6 (54.8) / 76.0 (75.3) | 55.6 (54.9) / 75.8 (75.0) |
| **RoBERTa-wwm-ext** | 58.7 (57.6) / 79.1 (78.3) | 59.0 (57.8) / 79.0 (78.0) |
| **RoBERTa-wwm-ext-large** | **62.1 (61.1) / 82.4 (81.6)** | **62.4 (61.4) / 82.2 (81.0)** |

Sources: README.md:298-304, README_EN.md:266-272

## Model Hierarchy and MRC Performance

The following diagram illustrates the relationship between the different models in the BERT-wwm family and their relative progression:

```mermaid
graph LR
    BERT["BERT-base Chinese"] --> BERT_WWM["BERT-wwm"]
    BERT_WWM --> BERT_WWM_EXT["BERT-wwm-ext"]
    BERT_WWM_EXT --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
    ROBERTA_WWM_EXT --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
    
    ROBERTA_WWM_EXT -->|"3-Layer Distillation"| RBT3["RBT3"]
    ROBERTA_WWM_EXT_LARGE -->|"3-Layer Distillation"| RBTL3["RBTL3"]
```

Sources: README.md:204-218, README_EN.md:186-197

## Small Parameter Models Performance

The smaller 3-layer models (RBT3 and RBTL3) show competitive performance on MRC tasks despite having significantly fewer parameters:

| Model | CMRC 2018 | DRCD | Parameters |
| :------- | :---------: | :---------: | :---------: |
| RoBERTa-wwm-ext-large | 74.2 / 90.6 | 89.6 / 94.5 | 325M |
| RoBERTa-wwm-ext | 72.6 / 89.4 | 85.6 / 92.0 | 102M |
| RBTL3 | 63.3 / 83.4 | 77.2 / 85.6 | 61M (59.8%) |
| RBT3 | 62.2 / 81.8 | 75.0 / 83.9 | 38M (37.3%) |

Sources: README.md:384-389, README_EN.md:347-351

## Fine-tuning for MRC Tasks

### Recommended Learning Rates

For optimal performance when fine-tuning on MRC tasks, the following learning rates are recommended:

| Dataset | Best Learning Rate |
| :------- | :---------: |
| CMRC 2018 | 3e-5 |
| DRCD | 3e-5 |
| CJRC | 4e-5 |

Sources: README.md:234-238, README_EN.md:209-216

### Fine-tuning Pipeline

The diagram below shows the process of fine-tuning a pre-trained Chinese BERT-wwm model for MRC tasks:

```mermaid
graph TD
    A["Pre-trained Chinese BERT-wwm Model"] --> B["Add MRC Layer: BertForQuestionAnswering"]
    B --> C["Fine-tune with Optimal Learning Rate"]
    C --> D["CMRC 2018 (3e-5)"]
    C --> E["DRCD (3e-5)"]
    C --> F["CJRC (4e-5)"]
    D --> G["Evaluate: EM/F1 Scores"]
    E --> G
    F --> G
```

Sources: README.md:230-238, README_EN.md:205-216

## Implementation Architecture

The following diagram illustrates how the natural language MRC task maps to the code implementation:

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Chinese Passage"] --> Q["Chinese Question"]
        Q --> A["Extracted Answer Span"]
    end
    
    subgraph "Code Entity Space"
        BT["BertTokenizer.from_pretrained()"] --> BM["BertModel.from_pretrained()"]
        BM --> BQA["BertForQuestionAnswering"]
        BQA --> SP["start_logits"]
        BQA --> EP["end_logits"]
        SP --> PS["Predicted Start Position"]
        EP --> PE["Predicted End Position"]
        PS --> EAS["Extracted Answer Span"]
        PE --> EAS
    end
    
    P -.-> BT
    Q -.-> BT
    EAS -.-> A
```

Sources: README.md:163-182, README_EN.md:144-179

## Integrating Models for MRC Tasks

### Using Hugging Face Transformers

```python
from transformers import BertTokenizer, BertForQuestionAnswering

# Load tokenizer
tokenizer = BertTokenizer.from_pretrained("MODEL_NAME")

# Load model for question answering
model = BertForQuestionAnswering.from_pretrained("MODEL_NAME")
```

Where `MODEL_NAME` can be:
- `hfl/chinese-bert-wwm`
- `hfl/chinese-bert-wwm-ext`
- `hfl/chinese-roberta-wwm-ext`
- `hfl/chinese-roberta-wwm-ext-large`
- `hfl/rbt3`
- `hfl/rbtl3`

Sources: README.md:163-182, README_EN.md:144-158

### Using PaddleHub

```python
import paddlehub as hub

# Load model
module = hub.Module(name=MODULE_NAME)
```

Where `MODULE_NAME` can be:
- `chinese-bert-wwm`
- `chinese-bert-wwm-ext`
- `chinese-roberta-wwm-ext`
- `chinese-roberta-wwm-ext-large`
- `rbt3`
- `rbtl3`

Sources: README.md:183-201, README_EN.md:161-179

## Key Findings

1. **Whole Word Masking Effectiveness**: The whole word masking technique consistently improves performance on Chinese MRC tasks compared to character-level masking.

2. **Model Size Progression**: Performance improves progressively from BERT-wwm to BERT-wwm-ext to RoBERTa-wwm-ext to RoBERTa-wwm-ext-large.

3. **Challenge Performance**: The performance improvement is more pronounced on the challenging subset of CMRC 2018, demonstrating better generalization capability of the WWM models.

4. **Traditional Chinese Handling**: ERNIE performs notably worse on DRCD (Traditional Chinese) because it removed Traditional Chinese characters during pre-training.

5. **Small Model Efficiency**: The 3-layer models (RBT3, RBTL3) achieve competitive performance while using only a fraction of the parameters, with RBTL3 retaining approximately 80.8% of the full model's performance with only 59.8% of the parameters.

6. **Domain-Specific Challenges**: All models show lower absolute performance on the CJRC dataset compared to general domain datasets, highlighting the difficulty of domain-specific MRC tasks.

Sources: README.md:257-304, README_EN.md:229-272, README.md:384-406, README_EN.md:347-369

---

# Page: Natural Language Inference

# Natural Language Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page documents the performance evaluation of Chinese BERT-wwm and related models on Natural Language Inference (NLI) tasks, specifically focusing on the XNLI (Cross-lingual Natural Language Inference) dataset. For information about other performance evaluations, see [Performance Evaluation](#6).

## Overview of Natural Language Inference

Natural Language Inference is a fundamental NLP task that involves determining the relationship between a premise and a hypothesis. The model must classify this relationship into one of three categories:

- **Entailment**: The hypothesis is true based on the premise
- **Neutral**: The hypothesis may be true or false (cannot be determined from the premise)
- **Contradiction**: The hypothesis contradicts the premise

### Task Architecture

```mermaid
graph LR
    Input["Input Text Pair"] --> Tokenizer["BertTokenizer"]
    Tokenizer --> Model["BERT/BERT-wwm Variants"]
    Model --> ClassHead["Classification Head"]
    ClassHead --> Output["Output Classification<br>(Entailment/Neutral/Contradiction)"]
    
    subgraph "Natural Language Space"
      Input
      Output
    end
    
    subgraph "Model Processing"
      Tokenizer
      Model
      ClassHead
    end
```

Sources: [README.md:307-318]()

## XNLI Dataset

The XNLI (Cross-lingual Natural Language Inference) dataset is used to evaluate natural language inference capabilities across different languages. It was created by translating the English MultiNLI dataset into multiple languages, including Chinese.

Key characteristics of the dataset:
- Task type: Sentence pair classification
- Number of classes: 3 (entailment, neutral, contradiction)
- Input format: Two sentences (premise and hypothesis)
- Evaluation metric: Accuracy

### Data Processing Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawData["Chinese Premise/Hypothesis Pairs"]
    end

    subgraph "Code Entity Space"
        Tokenization["BertTokenizer.from_pretrained()"]
        ModelProcessing["BertModel.from_pretrained()"]
        Classification["run_classifier.py"]
    end

    RawData --> Tokenization
    Tokenization --> ModelProcessing
    ModelProcessing --> Classification
    Classification --> Results["Classification Results"]
```

Sources: [README.md:307-318](), [README_EN.md:276-287]()

## Experimental Setup

### Hyperparameters

The table below shows the best learning rates determined for each model on the XNLI task:

| Model | Best Learning Rate |
| ----- | ----------------- |
| BERT | 3e-5 |
| ERNIE | 5e-5 |
| BERT-wwm* | 3e-5 |

*BERT-wwm* represents all wwm-series models (BERT-wwm, BERT-wwm-ext, RoBERTa-wwm-ext, RoBERTa-wwm-ext-large)

Sources: [README.md:230-241]()

### Implementation Details

- The implementation uses the simplest classification approach, directly utilizing Google's `run_classifier.py` script
- Each experiment was run 10 times with different random seeds to ensure stability
- Performance is reported as maximum score (average score in parentheses)
- Lower batch size can significantly decrease experimental results

Sources: [README.md:441-445]()

## Performance Results

### Main Model Comparison

The following table presents the accuracy of various models on the XNLI dataset:

| Model | Development Set | Test Set |
| ----- | --------------- | -------- |
| BERT | 77.8 (77.4) | 77.8 (77.5) |
| ERNIE | 79.7 (79.4) | 78.6 (78.2) |
| BERT-wwm | 79.0 (78.4) | 78.2 (78.0) |
| BERT-wwm-ext | 79.4 (78.6) | 78.7 (78.3) |
| RoBERTa-wwm-ext | 80.0 (79.2) | 78.8 (78.3) |
| RoBERTa-wwm-ext-large | 82.1 (81.3) | 81.2 (80.6) |

Numbers outside parentheses represent maximum scores, while numbers in parentheses represent average scores across 10 runs.

Sources: [README.md:311-318](), [README_EN.md:280-287]()

### Performance Visualization

```mermaid
graph LR
    subgraph "Model Performance on XNLI Test Set"
        BERT["BERT-base: 77.8%"]
        ERNIE["ERNIE: 78.6%"]
        WWM["BERT-wwm: 78.2%"]
        WWMEXT["BERT-wwm-ext: 78.7%"]
        RoBERTaEXT["RoBERTa-wwm-ext: 78.8%"]
        RoBERTaLarge["RoBERTa-wwm-ext-large: 81.2%"]
    end
    
    style BERT fill:white,stroke:black
    style ERNIE fill:white,stroke:black
    style WWM fill:white,stroke:black
    style WWMEXT fill:white,stroke:black
    style RoBERTaEXT fill:white,stroke:black
    style RoBERTaLarge fill:white,stroke:black
```

Sources: [README.md:311-318]()

### Small Model Performance

The table below compares the performance of full-sized models with their smaller counterparts on the XNLI test set:

| Model | Accuracy | Parameters | Relative Size |
| ----- | -------- | ---------- | ------------- |
| RoBERTa-wwm-ext-large | 81.2% | 325M | 100% |
| RoBERTa-wwm-ext | 78.8% | 102M | 100% (base) |
| RBTL3 | 74.0% | 61M | 59.8% |
| RBT3 | 72.3% | 38M | 37.3% |

RBT3 and RBTL3 are 3-layer Transformer models derived from RoBERTa-wwm-ext and RoBERTa-wwm-ext-large respectively.

Sources: [README.md:384-398](), [README_EN.md:346-369]()

### Model Architecture Comparison

```mermaid
graph TD
    subgraph "Model Architecture Space"
        BERT["BERT-base Chinese"]
        ERNIE["ERNIE"]
        WWM["BERT-wwm"]
        WWMEXT["BERT-wwm-ext"]
        RoBERTaEXT["RoBERTa-wwm-ext"]
        RoBERTaLarge["RoBERTa-wwm-ext-large"]
        RBT3["RBT3 (3-layer)"]
        RBTL3["RBTL3 (3-layer)"]
        
        BERT --> WWM
        WWM --> WWMEXT
        WWMEXT --> RoBERTaEXT
        RoBERTaEXT --> RoBERTaLarge
        RoBERTaEXT --> RBT3
        RoBERTaLarge --> RBTL3
    end
```

Sources: [README.md:89-96](), [README.md:204-217]()

## Key Observations

1. **Overall Performance**: RoBERTa-wwm-ext-large achieves the best performance on XNLI, with a significant improvement over other models.

2. **Whole Word Masking Impact**: Models with Whole Word Masking (WWM) consistently outperform the original BERT model, demonstrating the effectiveness of this technique for Chinese NLI tasks.

3. **Data Scale Effect**: BERT-wwm-ext, trained on larger corpus (wiki+ext), performs better than BERT-wwm trained only on wiki data, highlighting the importance of training data size.

4. **Model Size Trade-off**: Small models (RBT3, RBTL3) retain a significant portion of the performance (91.8% and 93.9% relative to RoBERTa-wwm-ext) while using only 37.3% and 59.8% of the parameters, offering efficient alternatives for resource-constrained scenarios.

Sources: [README.md:311-318](), [README.md:384-398]()

## Usage Recommendations

For Natural Language Inference tasks in Chinese:

1. When computational resources are sufficient, RoBERTa-wwm-ext-large is recommended for optimal performance.

2. For balanced performance and efficiency, RoBERTa-wwm-ext offers strong results with moderate resource requirements.

3. In resource-constrained environments, RBTL3 provides a good compromise, retaining 93.9% of the performance of RoBERTa-wwm-ext while using only 59.8% of the parameters.

4. The optimal initial learning rate is a critical hyperparameter that significantly affects performance. For BERT and BERT-wwm variants, 3e-5 is recommended; for ERNIE, 5e-5 is recommended.

Sources: [README.md:409-416](), [README_EN.md:372-379]()

---

# Page: Sentiment Analysis

# Sentiment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [data/chnsenticorp/README.md](data/chnsenticorp/README.md)
- [data/chnsenticorp/chnsenticorp.zip](data/chnsenticorp/chnsenticorp.zip)

</details>



## Purpose and Scope

This page documents the sentiment analysis capabilities and performance of the Chinese-BERT-wwm family of models. We focus specifically on how the various pre-trained models perform on the Chinese sentiment analysis benchmark, implementation details, and usage guidelines. For general information about the model architecture, see [Model Architecture](#2).

## ChnSentiCorp Dataset Overview

The ChnSentiCorp dataset is a binary sentiment classification dataset widely used for evaluating Chinese sentiment analysis capabilities. It contains hotel reviews labeled as either positive or negative.

```mermaid
graph LR
    A["ChnSentiCorp Dataset"] --> B["Training Set"]
    A --> C["Development Set"]
    A --> D["Test Set"]
    B --> E["Positive Reviews"]
    B --> F["Negative Reviews"]
    style A stroke-width:2px
```

Sources: [README.md:322-324](), [data/chnsenticorp/README.md:1]()

## Model Performance

The table below shows the accuracy of various models on the ChnSentiCorp dataset. Numbers outside parentheses represent the maximum scores over 10 runs with different random seeds, while numbers inside parentheses show the average scores.

| Model | Development Set | Test Set |
| :------- | :---------: | :---------: |
| BERT | 94.7 (94.3) | 95.0 (94.7) |
| ERNIE | 95.4 (94.8) | 95.4 (95.3) |
| BERT-wwm | 95.1 (94.5) | 95.4 (95.0) |
| BERT-wwm-ext | 95.4 (94.6) | 95.3 (94.7) |
| RoBERTa-wwm-ext | 95.0 (94.6) | 95.6 (94.8) |
| RoBERTa-wwm-ext-large | 95.8 (94.9) | 95.8 (94.9) |

Sources: [README.md:320-332](), [README_EN.md:289-300]()

### Performance Analysis

The experimental results demonstrate that all BERT-based models achieve high accuracy on the ChnSentiCorp dataset, with scores above 94.5%. Key observations:

1. RoBERTa-wwm-ext-large achieves the highest maximum score of 95.8% on the test set.
2. ERNIE shows strong stability with the highest average score of 95.3% on the test set.
3. The whole word masking (WWM) strategy helps improve the performance of vanilla BERT.
4. Extended data training (ext) generally enhances model performance.

## Implementation Details

### Hyperparameters

Based on the repository documentation, the recommended hyperparameters for fine-tuning on the ChnSentiCorp dataset are:

| Model | Best Learning Rate |
| :------- | :---------: |
| BERT / BERT-wwm* | 2e-5 |
| ERNIE | 5e-5 |

*Note: All wwm-series models (BERT-wwm, BERT-wwm-ext, RoBERTa-wwm-ext, RoBERTa-wwm-ext-large) use the same learning rate as the base BERT model.

Sources: [README.md:238](), [README_EN.md:213]()

### Sentiment Analysis Pipeline

The following diagram illustrates the typical sentiment analysis pipeline using the Chinese BERT-wwm models:

```mermaid
flowchart TD
    A["Input Chinese Text"] --> B["BertTokenizer"]
    B --> C["Tokenized Input"]
    C --> D["BERT-WWM Model"]
    D --> E["[CLS] Token Representation"]
    E --> F["Linear Classification Layer"]
    F --> G["Sentiment Prediction"]
    
    subgraph "Fine-tuning Process"
    H["ChnSentiCorp Dataset"] --> I["Label: Positive/Negative"]
    I --> J["Loss Calculation"]
    J --> K["Update Model Weights"]
    K --> D
    end
```

Sources: [README.md:165-169](), [README_EN.md:144-147]()

### Model Architecture for Sentiment Classification

```mermaid
flowchart TD
    A["Input Text"] --> B["Tokenization"]
    B --> C["Token IDs"]
    C --> D["Token Type IDs"]
    C --> E["Attention Mask"]
    
    C --> F["BERT-WWM Encoder"]
    D --> F
    E --> F
    
    F --> G["Pooled Output\n[CLS] Token"]
    G --> H["Dropout"]
    H --> I["Linear Layer"]
    I --> J["Softmax"]
    J --> K["Sentiment Prediction"]
    
    subgraph "Pre-trained Model"
    F
    end
    
    subgraph "Task-specific Layers"
    H
    I
    J
    end
```

Sources: [README.md:16-21](), [README_EN.md:6-9]()

## Usage Guide

### Loading Models

The Chinese-BERT-wwm models can be easily loaded using Hugging Face Transformers:

```python
from transformers import BertTokenizer, BertForSequenceClassification

# Choose one of the models: 
# - hfl/chinese-bert-wwm
# - hfl/chinese-bert-wwm-ext
# - hfl/chinese-roberta-wwm-ext
# - hfl/chinese-roberta-wwm-ext-large
MODEL_NAME = "hfl/chinese-roberta-wwm-ext"

# Load tokenizer and model
tokenizer = BertTokenizer.from_pretrained(MODEL_NAME)
model = BertForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=2)
```

Important: Always use `BertTokenizer` and `BertModel`/`BertForSequenceClassification` for all WWM models, including RoBERTa-wwm variants. Do not use RobertaTokenizer or RobertaModel.

Sources: [README.md:164-171](), [README_EN.md:143-148]()

### Example Code for Sentiment Classification

Here's an example of how to use the model for sentiment classification:

```python
import torch

# Sample text
text = "这家酒店的服务非常好，房间也很干净。"  # "The service at this hotel is very good, and the room is clean."

# Tokenize input
inputs = tokenizer(text, return_tensors="pt", padding=True, truncation=True, max_length=512)

# Forward pass
with torch.no_grad():
    outputs = model(**inputs)
    
# Get prediction
logits = outputs.logits
prediction = torch.argmax(logits, dim=1).item()
sentiment = "Positive" if prediction == 1 else "Negative"
print(f"Sentiment: {sentiment}")
```

Sources: [README.md:166-169](), [README_EN.md:145-147]()

### Using PaddleHub

Alternatively, you can use PaddleHub:

```python
import paddlehub as hub

# Choose one of: 
# - chinese-bert-wwm
# - chinese-bert-wwm-ext
# - chinese-roberta-wwm-ext
# - chinese-roberta-wwm-ext-large
module = hub.Module(name="chinese-roberta-wwm-ext")

# Use the module for sentiment analysis
results = module.sentiment_classify(
    texts=["这家酒店的服务非常好，房间也很干净。"],
    use_gpu=False,
    batch_size=1
)
```

Sources: [README.md:183-190](), [README_EN.md:162-168]()

## Model Selection Recommendations

1. For general sentiment analysis tasks, all models perform comparably well, with accuracy differences of less than 1%.
2. If computational resources are not constrained, `RoBERTa-wwm-ext-large` provides the best performance.
3. For deployment in resource-constrained environments, `BERT-wwm` offers a good balance of performance and efficiency.
4. For casual text like social media posts, `ERNIE` may be more suitable as it was trained on additional web text data.

Sources: [README.md:409-416](), [README_EN.md:372-380]()

## Model Comparison across Different NLP Tasks

The following chart compares the relative performance of different models across multiple NLP tasks including sentiment analysis:

```mermaid
graph TD
    A["Model Performance Comparison"] --> B["RoBERTa-wwm-ext-large\n(Best Overall Performance)"]
    A --> C["RoBERTa-wwm-ext\n(Good Balance)"]
    A --> D["BERT-wwm-ext\n(Solid Performance)"]
    A --> E["BERT-wwm\n(Base WWM Model)"]
    A --> F["ERNIE\n(Strong on Web Text)"]
    A --> G["BERT-base\n(Baseline)"]
    
    B --> H["Sentiment Analysis: 95.8%"]
    C --> I["Sentiment Analysis: 95.6%"] 
    D --> J["Sentiment Analysis: 95.3%"]
    E --> K["Sentiment Analysis: 95.4%"]
    F --> L["Sentiment Analysis: 95.4%"]
    G --> M["Sentiment Analysis: 95.0%"]
```

Sources: [README.md:320-332](), [README_EN.md:289-300]()

---

# Page: Sentence Matching

# Sentence Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [data/bqcorpus/README.md](data/bqcorpus/README.md)
- [data/lcqmc/README.md](data/lcqmc/README.md)

</details>



## Overview

This page details the performance analysis of Chinese BERT-wwm and related models on sentence matching tasks. Sentence matching is a key natural language processing (NLP) task that aims to determine whether two sentences express similar meanings or intentions, despite potentially having different wording. The task is typically formulated as a binary classification problem, where the model predicts whether a pair of sentences is semantically equivalent.

This document focuses on the evaluation of various pre-trained models on two Chinese sentence matching datasets: LCQMC and BQ Corpus. For other NLP tasks like machine reading comprehension or sentiment analysis, please refer to their respective pages ([Machine Reading Comprehension](#6.1), [Sentiment Analysis](#6.3)).

Sources: [README.md:335-349, 352-364](), [README_EN.md:303-327]()

## Sentence Matching Task

The sentence matching task examines a model's ability to determine semantic equivalence between two text sequences. In the context of Chinese text, this presents unique challenges due to the language's rich semantic structures and variations in expression.

### Task Description

Sentence matching requires a model to process two input sentences and output a binary classification result indicating whether they convey the same meaning. The process typically involves:

1. Encoding both sentences using the pre-trained model
2. Creating a representation that captures the relationship between the two sentences
3. Classifying the pair as semantically equivalent or not

Diagram: Sentence Matching Process
```mermaid
flowchart TD
    subgraph "Input"
        S1["Sentence A"]
        S2["Sentence B"]
    end
    
    subgraph "BERT-based Model"
        PE["Paired Encoding"]
        CLS["[CLS] Token Representation"]
        FC["Fully Connected Layer"]
    end
    
    subgraph "Output"
        PRED["Binary Prediction<br>0: Not Matching<br>1: Matching"]
    end
    
    S1 --> PE
    S2 --> PE
    PE --> CLS
    CLS --> FC
    FC --> PRED
    
    style PE fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CLS fill:#f9f9f9,stroke:#333,stroke-width:1px
    style FC fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:335-336](), [README_EN.md:303-304]()

## Datasets

Two primary datasets are used for evaluating Chinese sentence matching performance: LCQMC and BQ Corpus. Both datasets were developed by the Intelligent Computing Research Center at Harbin Institute of Technology Shenzhen.

### LCQMC (Large-scale Chinese Question Matching Corpus)

LCQMC is a general-domain dataset focused on question matching, where the task is to determine if two questions are asking for the same information despite being phrased differently.

- **Source**: Harbin Institute of Technology Shenzhen Research Graduate School
- **Task Type**: Binary classification (semantically equivalent or not)
- **Evaluation Metric**: Accuracy
- **Optimal Learning Rate**:
  - BERT/BERT-wwm: 2e-5
  - ERNIE: 3e-5

### BQ Corpus (Bank Question Corpus)

BQ Corpus is a domain-specific dataset containing question pairs from the banking domain. This dataset examines a model's capability to identify semantically equivalent questions in a specialized financial context.

- **Source**: Harbin Institute of Technology Shenzhen Research Graduate School
- **Domain**: Banking/Financial
- **Task Type**: Binary classification (semantically equivalent or not)
- **Evaluation Metric**: Accuracy
- **Optimal Learning Rate**:
  - BERT/BERT-wwm: 3e-5
  - ERNIE: 5e-5

Diagram: Sentence Matching Dataset Examples
```mermaid
graph LR
    subgraph "LCQMC Examples"
        LCQMC1["Pair 1<br>Q1: 怎么更改花呗手机号码<br>How to change Huabei mobile number<br>Q2: 怎么更改支付宝绑定手机号<br>How to change Alipay bound mobile number<br>Label: Not Matching"]
        LCQMC2["Pair 2<br>Q1: 茶叶一般煮多久<br>How long to brew tea<br>Q2: 茶叶煮多长时间<br>How much time to brew tea<br>Label: Matching"]
    end
    
    subgraph "BQ Corpus Examples"
        BQ1["Pair 1<br>Q1: 如何开通招行信用卡<br>How to apply for a CMB credit card<br>Q2: 招商银行信用卡怎么办理<br>How to apply for a China Merchants Bank credit card<br>Label: Matching"]
        BQ2["Pair 2<br>Q1: 信用卡丢了怎么办<br>What to do if credit card is lost<br>Q2: 银行卡被冻结如何解冻<br>How to unfreeze a frozen bank card<br>Label: Not Matching"]
    end
```

Sources: [README.md:339-340, 352-353](), [README_EN.md:305-306, 317-318](), [data/lcqmc/README.md](), [data/bqcorpus/README.md]()

## Implementation with BERT-wwm Models

Implementing sentence matching with BERT-wwm and related models follows a standard approach for sequence pair classification tasks. The paired sentences are concatenated with special tokens and processed through the model.

### Input Preparation

For a sentence pair (A, B), the input to the model is formatted as:
`[CLS] Sentence A [SEP] Sentence B [SEP]`

The model uses:
- Token embeddings for each word
- Segment embeddings to distinguish between the two sentences
- Position embeddings to capture token order

Diagram: Sentence Matching Implementation with BERT-wwm
```mermaid
flowchart TD
    INPUT["Input: [CLS] Sentence A [SEP] Sentence B [SEP]"]
    
    subgraph "BERT-wwm Model"
        EMB["Embedding Layer<br>(Token + Segment + Position)"]
        TL["Transformer Layers<br>(Self-Attention + Feed-Forward)"]
        CLS["[CLS] Token Final Representation"]
    end
    
    subgraph "Classification Head"
        FC["Fully Connected Layer"]
        SOFT["Softmax"]
        PRED["Prediction<br>(Match/No Match)"]
    end
    
    INPUT --> EMB
    EMB --> TL
    TL --> CLS
    CLS --> FC
    FC --> SOFT
    SOFT --> PRED
```

Sources: [README.md:126-141](), [README_EN.md:163-170]()

## Performance Evaluation

This section presents the performance of various models on the LCQMC and BQ Corpus datasets. Results are reported using accuracy on the development and test sets. For each model, we report both the maximum score (from 10 runs with different random seeds) and the average score (in parentheses).

### LCQMC Results

| Model | Development | Test |
| :------- | :---------: | :---------: |
| BERT | 89.4 (88.4) | 86.9 (86.4) |
| ERNIE | 89.8 (89.6) | **87.2 (87.0)** |
| **BERT-wwm** | 89.4 (89.2) | 87.0 (86.8) |
| **BERT-wwm-ext** | 89.6 (89.2) | 87.1 (86.6) |
| **RoBERTa-wwm-ext** | 89.0 (88.7) | 86.4 (86.1) |
| **RoBERTa-wwm-ext-large** | **90.4 (90.0)** | 87.0 (86.8) |

### BQ Corpus Results

| Model | Development | Test |
| :------- | :---------: | :---------: |
| BERT | 86.0 (85.5) | 84.8 (84.6) |
| ERNIE | 86.3 (85.5) | 85.0 (84.6) |
| **BERT-wwm** | 86.1 (85.6) | 85.2 **(84.9)** |
| **BERT-wwm-ext** | **86.4** (85.5) | 85.3 (84.8) |
| **RoBERTa-wwm-ext** | 86.0 (85.4) | 85.0 (84.6) |
| **RoBERTa-wwm-ext-large** | 86.3 **(85.7)** | **85.8 (84.9)** |

Diagram: Performance Comparison on Test Sets
```mermaid
graph TD
    subgraph "Test Set Accuracy (Maximum Values)"
        subgraph "LCQMC"
            L1["BERT: 86.9%"]
            L2["ERNIE: 87.2%"]
            L3["BERT-wwm: 87.0%"]
            L4["BERT-wwm-ext: 87.1%"]
            L5["RoBERTa-wwm-ext: 86.4%"]
            L6["RoBERTa-wwm-ext-large: 87.0%"]
        end
        
        subgraph "BQ Corpus"
            B1["BERT: 84.8%"]
            B2["ERNIE: 85.0%"]
            B3["BERT-wwm: 85.2%"]
            B4["BERT-wwm-ext: 85.3%"]
            B5["RoBERTa-wwm-ext: 85.0%"]
            B6["RoBERTa-wwm-ext-large: 85.8%"]
        end
    end
```

Key observations:
- On LCQMC, ERNIE achieves the highest accuracy on the test set
- On BQ Corpus, RoBERTa-wwm-ext-large performs best, followed by BERT-wwm-ext
- BERT-wwm models generally outperform the original BERT model
- The whole word masking approach seems particularly beneficial for the banking domain in BQ Corpus

Sources: [README.md:339-349, 352-364](), [README_EN.md:305-327]()

## Small Parameter Models Performance

The project also evaluated smaller models (RBT3 and RBTL3) with only 3 transformer layers, which provide a good trade-off between performance and computational efficiency.

### Results on Sentence Matching Tasks

| Model | LCQMC Test | BQ Corpus Test | Parameters |
| :------- | :---------: | :---------: | :---------: |
| RoBERTa-wwm-ext-large | 87.0 | 85.8 | 325M |
| RoBERTa-wwm-ext | 86.4 | 85.0 | 102M |
| RBTL3 | 85.1 | 83.6 | 61M (59.8%) |
| RBT3 | 85.1 | 83.3 | 38M (37.3%) |

### Relative Performance

| Model | LCQMC Relative | BQ Corpus Relative |
| :------- | :---------: | :---------: |
| RoBERTa-wwm-ext-large | 100.7% | 100.9% |
| RoBERTa-wwm-ext | 100% | 100% |
| RBTL3 | 98.5% | 98.4% |
| RBT3 | 98.5% | 98.0% |

The small parameter models show impressive results:
- RBT3, with only 37.3% of the parameters of RoBERTa-wwm-ext, achieves 98.5% of its performance on LCQMC
- RBTL3, derived from the large model, offers a better performance-to-size ratio than RBT3

Diagram: Model Size vs. Performance
```mermaid
graph LR
    subgraph "Model Size (Parameters)"
        S1["RoBERTa-wwm-ext-large<br>325M"]
        S2["RoBERTa-wwm-ext<br>102M"]
        S3["RBTL3<br>61M"]
        S4["RBT3<br>38M"]
    end
    
    subgraph "Performance (LCQMC)"
        P1["87.0%"]
        P2["86.4%"]
        P3["85.1%"]
        P4["85.1%"]
    end
    
    S1 -.-> P1
    S2 -.-> P2
    S3 -.-> P3
    S4 -.-> P4
```

Sources: [README.md:382-398](), [README_EN.md:343-360]()

## Best Practices

Based on the experimental results, here are some recommendations for using these models on sentence matching tasks:

1. **Learning Rate Selection**:
   - For LCQMC: Use 2e-5 for BERT/BERT-wwm models and 3e-5 for ERNIE
   - For BQ Corpus: Use 3e-5 for BERT/BERT-wwm models and 5e-5 for ERNIE

2. **Model Selection**:
   - For general domain tasks similar to LCQMC: ERNIE or BERT-wwm-ext are good choices
   - For banking/financial domain tasks: RoBERTa-wwm-ext-large offers the best performance, but BERT-wwm-ext provides a good balance of performance and efficiency
   - When computational resources are limited: The 3-layer models (RBT3/RBTL3) offer competitive performance with significantly fewer parameters

3. **Implementation Notes**:
   - Use batch size as large as possible within your hardware constraints (reducing batch size can significantly impact performance)
   - For most tasks, the standard implementation with the [CLS] token representation is sufficient
   - When fine-tuning, a moderate number of epochs (2-4) typically yields the best results

Sources: [README.md:238-241, 410-416](), [README_EN.md:205-208, 372-380]()

## Conclusion

The sentence matching evaluation shows that Chinese BERT models with whole word masking generally outperform the original BERT model. The improvements are more pronounced on domain-specific tasks like BQ Corpus, suggesting that the whole word masking strategy helps capture domain-specific semantic relationships more effectively.

For applications requiring a balance between performance and computational efficiency, the smaller 3-layer models (RBT3 and RBTL3) offer compelling alternatives, retaining over 98% of the performance with a fraction of the parameters.

Sources: [README.md:415-462](), [README_EN.md:372-430]()

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [pics/thucnews.png](pics/thucnews.png)

</details>



This document explains how to use Chinese BERT-wwm models for text classification tasks, with a specific focus on the THUCNews dataset. Text classification is the task of categorizing text documents into predefined classes. For information about other tasks evaluated with these models, see [Machine Reading Comprehension](#6.1), [Natural Language Inference](#6.2), [Sentiment Analysis](#6.3), [Sentence Matching](#6.4), and [Named Entity Recognition](#6.6).

## THUCNews Dataset

THUCNews is a document-level text classification dataset released by Tsinghua University's Natural Language Processing Laboratory. It's used as a benchmark to evaluate the performance of Chinese pre-trained models on classification tasks.

| Dataset Attribute | Description |
| --- | --- |
| Source | Tsinghua University THUCTC (http://thuctc.thunlp.org) |
| Task Type | Multi-class document classification |
| Categories | 10 classes |
| Evaluation Metric | Accuracy |

Sources: [README.md:365-378]()

## Model Architecture for Text Classification

Text classification with Chinese BERT-wwm models follows this architecture:

```mermaid
graph TD
    A["Chinese Document Input"] --> B["BertTokenizer"]
    B --> C["Token IDs + Attention Mask"]
    C --> D["BERT Encoder"]
    D --> E["[CLS] Token Embedding"]
    E --> F["Classification Layer"]
    F --> G["Softmax"]
    G --> H["10-Class Probabilities"]
    
    subgraph "Pre-trained Model Component"
        D["BERT Encoder (12/24 layers)"]
    end
    
    subgraph "Classification Head"
        F["Linear(hidden_size, num_labels=10)"]
    end
```

Sources: [README.md:165-170](), [README.md:365-378]()

## Implementation Process

The implementation workflow for text classification with Chinese BERT-wwm connects language inputs to model components:

```mermaid
graph LR
    A["THUCNews Dataset"] --> B["Data Preprocessing"]
    B --> C["Tokenization"]
    C --> D["Model Fine-tuning"]
    D --> E["Evaluation"]
    
    subgraph "Natural Language Space"
        A["News Documents (10 categories)"]
    end
    
    subgraph "Code Entity Space"
        C["BertTokenizer.from_pretrained('hfl/chinese-bert-wwm')"]
        D["BertForSequenceClassification.from_pretrained('hfl/chinese-bert-wwm', num_labels=10)"]
        E["Accuracy Calculation"]
    end
```

Sources: [README.md:165-170](), [README.md:189-190]()

## Fine-tuning Configuration

The optimal hyperparameters for text classification on THUCNews dataset:

| Hyperparameter | Value |
| --- | --- |
| Learning Rate | 2e-5 |
| Batch Size | Varies by model capacity |
| Max Sequence Length | 512 tokens |
| Multiple Runs | 10 (for statistical significance) |

Sources: [README.md:241]()

## Performance Results

Performance comparison of different pre-trained models on the THUCNews dataset:

| Model | Development Set | Test Set |
| --- | --- | --- |
| BERT-base | 97.7 (97.4) | 97.8 (97.6) |
| ERNIE | 97.6 (97.3) | 97.5 (97.3) |
| BERT-wwm | 98.0 (97.6) | 97.8 (97.6) |
| BERT-wwm-ext | 97.7 (97.5) | 97.7 (97.5) |
| RoBERTa-wwm-ext | 98.3 (97.9) | 97.7 (97.5) |
| RoBERTa-wwm-ext-large | 98.3 (97.7) | 97.8 (97.6) |

*Note: Values outside parentheses are maximum scores across 10 runs, values inside parentheses are average scores.*

Sources: [README.md:365-378]()

## Integration with Libraries

### Hugging Face Transformers Integration

```mermaid
graph TD
    A["Document Text"] --> B["Tokenization"]
    B --> C["Model Encoding"]
    C --> D["Classification"]
    
    subgraph "HuggingFace API Implementation"
        B["tokenizer = BertTokenizer.from_pretrained('MODEL_NAME')"]
        C["encoded_input = tokenizer(text, padding=True, truncation=True, return_tensors='pt')"]
        D["model = BertForSequenceClassification.from_pretrained('MODEL_NAME', num_labels=10)"]
    end
```

Example implementation:

```python
from transformers import BertTokenizer, BertForSequenceClassification
import torch

# Load model and tokenizer
tokenizer = BertTokenizer.from_pretrained("hfl/chinese-bert-wwm")
model = BertForSequenceClassification.from_pretrained("hfl/chinese-bert-wwm", num_labels=10)

# Process input
text = "新闻文本内容..."
encoded_input = tokenizer(text, padding=True, truncation=True, max_length=512, return_tensors="pt")

# Forward pass and prediction
outputs = model(**encoded_input)
predicted_class = torch.argmax(outputs.logits, dim=1).item()
```

Sources: [README.md:165-170](), [README.md:173-181]()

### PaddleHub Integration

```mermaid
graph TD
    A["Document Text"] --> B["Module Loading"]
    B --> C["Prediction"]
    
    subgraph "PaddleHub API Implementation"
        B["module = hub.Module(name='MODULE_NAME')"]
        C["module.text_classification()"]
    end
```

Example implementation:

```python
import paddlehub as hub

# Load model
module = hub.Module(name="chinese-bert-wwm")

# Process input and predict
text = "新闻文本内容..."
results = module.text_classification(texts=[text])
```

Sources: [README.md:187-190](), [README.md:194-201]()

## Model Names Reference

### Hugging Face Model Mappings

| Model | MODEL_NAME |
| --- | --- |
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext |
| BERT-wwm | hfl/chinese-bert-wwm |
| RBT3 | hfl/rbt3 |
| RBTL3 | hfl/rbtl3 |

Sources: [README.md:173-181]()

### PaddleHub Model Mappings

| Model | MODULE_NAME |
| --- | --- |
| RoBERTa-wwm-ext-large | chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | chinese-roberta-wwm-ext |
| BERT-wwm-ext | chinese-bert-wwm-ext |
| BERT-wwm | chinese-bert-wwm |
| RBT3 | rbt3 |
| RBTL3 | rbtl3 |

Sources: [README.md:194-201]()

## Implementation Best Practices

Based on experimental results for text classification:

1. Use learning rate 2e-5 for all Chinese BERT-wwm models
2. Run multiple experiments (10+) with different random seeds for reliable results
3. Maintain adequate batch size (smaller batch sizes may significantly degrade performance)
4. For document classification, use maximum sequence length (512 tokens)
5. For domain-specific tasks, consider further pre-training on relevant data

Sources: [README.md:228-242](), [README.md:410-416]()

## Small Parameter Models

For resource-constrained environments, consider using smaller models:

| Model | Parameters | Relative Performance |
| --- | --- | --- |
| RBT3 | 38M (37.3% of base) | 96.35% of base model performance |
| RBTL3 | 61M (59.8% of base) | 97.35% of base model performance |

These models offer a good trade-off between performance and computational requirements.

Sources: [README.md:381-408]()

## Comparative Analysis

The Chinese BERT-wwm models show consistently strong performance on text classification. The differences between models on the THUCNews dataset are small, indicating that:

1. All models in the Chinese BERT-wwm family perform well on text classification
2. RoBERTa-wwm-ext achieves the highest development set performance (98.3%)
3. For most practical applications, any model from the family will provide good results
4. Small parameter models (RBT3, RBTL3) maintain competitive performance while requiring fewer resources

Sources: [README.md:365-378](), [README.md:381-408]()

---

# Page: Named Entity Recognition

# Named Entity Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [data/msra-ner/README.md](data/msra-ner/README.md)
- [data/peopledaily/README.md](data/peopledaily/README.md)
- [pics/ner.png](pics/ner.png)

</details>



Named Entity Recognition (NER) is a key natural language processing task that involves identifying and classifying named entities in text into predefined categories such as persons, organizations, locations, and more. This page documents the performance and usage of Chinese BERT-wwm models on NER tasks, specifically focusing on the MSRA-NER and People's Daily NER datasets.

## NER Datasets

The repository evaluates the Chinese BERT-wwm models on two standard Chinese NER datasets:

### MSRA-NER
The Microsoft Research Asia NER dataset contains annotations for three entity types:
- Person (PER)
- Location (LOC)
- Organization (ORG)

The dataset can be accessed from the `data/msra-ner` directory.

Sources: [data/msra-ner/README.md]()

### People's Daily NER
This dataset is derived from the People's Daily newspaper with similar entity type annotations. It can be accessed from the `data/peopledaily` directory.

Sources: [data/peopledaily/README.md]()

## NER Architecture with BERT-wwm

### NER Processing Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        A["Raw Chinese Text"] --> B["Character Tokenization"]
        B --> C["BERT Input Format"]
    end
    
    subgraph "BERT-wwm Model"
        C --> D["Embedding Layer"]
        D --> E["Transformer Layers"]
        E --> F["Contextual Representations"]
    end
    
    subgraph "NER Layer"
        F --> G["Token Classification Head"]
        G --> H["BIO/BIOES Tag Predictions"]
    end
    
    subgraph "Post-processing"
        H --> I["Entity Extraction"]
        I --> J["Final Named Entities"]
    end
```

Sources: [README.md:133-134](), [README.md:92-98]()

### Model Architecture for NER

```mermaid
graph TD
    subgraph "Pre-trained Components"
        A["Input Tokens"] --> B["Embedding Layer"]
        B --> C["BERT-wwm Encoder"]
    end
    
    subgraph "Task-specific Components"
        C --> D["Token Classification Layer"]
        D --> E["CRF Layer (optional)"]
        E --> F["NER Tags"]
    end
    
    subgraph "Model Variants"
        B1["BERT-wwm-base: 12-layer, 768-hidden"]
        B2["RoBERTa-wwm-ext: 12-layer, 768-hidden"]
        B3["RoBERTa-wwm-ext-large: 24-layer, 1024-hidden"]
    end
```

Sources: [README.md:114-116](), [README.md:205-218]()

## Performance Evaluation

While specific NER metrics are not explicitly listed in the main README, the general performance trends across other sequence labeling tasks suggest that the models follow this performance hierarchy:

| Model | Relative NER Performance | Parameters |
|-------|--------------------------|------------|
| RoBERTa-wwm-ext-large | Best | 325M |
| RoBERTa-wwm-ext | Better | 102M |
| BERT-wwm-ext | Good | 102M |
| BERT-wwm | Improved | 102M |
| BERT-base (original) | Baseline | 102M |
| RBT3 | Efficient | 38M |
| RBTL3 | Balanced | 61M |

Sources: [README.md:390-398](), [README.md:384-386]()

## Implementation Methods

### Using Hugging Face Transformers

The models can be easily loaded and fine-tuned for NER tasks using the Hugging Face Transformers library:

```python
tokenizer = BertTokenizer.from_pretrained("MODEL_NAME")
model = BertForTokenClassification.from_pretrained("MODEL_NAME", num_labels=num_ner_labels)
```

Where `MODEL_NAME` corresponds to one of the following model identifiers:

| Model | MODEL_NAME for Hugging Face |
|-------|----------------------------|
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext |
| BERT-wwm | hfl/chinese-bert-wwm |
| RBT3 | hfl/rbt3 |
| RBTL3 | hfl/rbtl3 |

Sources: [README.md:167-169](), [README.md:174-181]()

### Using PaddleHub

Alternatively, the models can be loaded and used through PaddleHub:

```python
import paddlehub as hub
module = hub.Module(name=MODULE_NAME)
```

Where `MODULE_NAME` corresponds to one of the following model identifiers:

| Model | MODULE_NAME for PaddleHub |
|-------|--------------------------|
| RoBERTa-wwm-ext-large | chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | chinese-roberta-wwm-ext |
| BERT-wwm-ext | chinese-bert-wwm-ext |
| BERT-wwm | chinese-bert-wwm |
| RBT3 | rbt3 |
| RBTL3 | rbtl3 |

Sources: [README.md:188-189](), [README.md:194-201]()

## Sequence Labeling Format

The standard approach for NER with BERT-wwm models uses the BIO (Beginning, Inside, Outside) tagging scheme:

```mermaid
graph LR
    subgraph "Example Text: '李明在北京大学工作'"
        A1["李"] --- B["B-PER"]
        A2["明"] --- C["I-PER"]
        A3["在"] --- D["O"]
        A4["北"] --- E["B-ORG"]
        A5["京"] --- F["I-ORG"]
        A6["大"] --- G["I-ORG"]
        A7["学"] --- H["I-ORG"]
        A8["工"] --- I["O"]
        A9["作"] --- J["O"]
    end
```

Sources: [README.md:92-98]()

## Recommended Best Practices

1. **Model Selection**: Use RoBERTa-wwm-ext-large for best performance when resources permit; RoBERTa-wwm-ext offers a good balance of performance and efficiency.

2. **Learning Rate**: The recommended learning rate for NER tasks is typically between 2e-5 and 5e-5, similar to other sequence labeling tasks.

3. **Performance Optimization**:
   - Consider adding a Conditional Random Field (CRF) layer on top of the token classification layer to capture label dependencies
   - For longer texts, break them into appropriate chunk sizes (the models have a context length limit of 512 tokens)
   - Use the whole word information to improve entity boundary recognition

4. **Small Model Alternatives**: For resource-constrained environments, consider using RBT3 or RBTL3, which provide approximately 92-94% of the full model performance with only 37-60% of the parameters.

Sources: [README.md:410-416](), [README.md:228-242](), [README.md:382-405]()

## Comparison with Traditional Methods

BERT-wwm models offer several advantages over traditional statistical or rule-based NER methods for Chinese:

1. No need for explicit word segmentation as a preprocessing step
2. Better handling of out-of-vocabulary entities through contextual representations
3. Transfer learning capabilities across different domains
4. Improved performance on ambiguous entity boundaries

Sources: [README.md:89-98]()

## Usage Example Workflow

```mermaid
graph TD
    A["1. Load Pre-trained BERT-wwm Model"] --> B["2. Add Token Classification Layer"]
    B --> C["3. Prepare NER Dataset with BIO Tags"]
    C --> D["4. Fine-tune on NER Dataset"]
    D --> E["5. Evaluate Performance"]
    E --> F["6. Deploy for Inference"]
```

Sources: [README.md:167-181](), [README.md:188-201]()

## Conclusion

The Chinese BERT-wwm family of models provides strong performance on Named Entity Recognition tasks. The whole word masking technique is particularly beneficial for NER, as it helps the model better understand complete semantic units rather than just individual characters, which is crucial for accurate entity boundary detection in Chinese. While specific performance metrics for NER tasks are not explicitly listed in the documentation, the general trends observed across other sequence labeling tasks suggest that RoBERTa-wwm-ext-large would provide the best performance, followed by RoBERTa-wwm-ext and BERT-wwm-ext.

---

# Page: License and Citation

# License and Citation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page provides comprehensive information about the licensing terms for the Chinese-BERT-wwm models and how to properly cite these resources in academic work. For details about the model architecture and technical specifications, see [Model Architecture](#2).

## License Information

All models and resources in the Chinese-BERT-wwm repository are released under the **Apache License 2.0**. This is an open-source license that permits users to freely use, modify, and distribute the models subject to certain conditions.

```mermaid
graph TD
    A["Chinese-BERT-wwm Repository"] -->|"Licensed under"| B["Apache License 2.0"]
    B --> C["Freedom to use, modify,<br>and distribute"]
    B --> D["Must include license<br>and copyright notice"]
    B --> E["No warranty or liability"]
    B --> F["Must state changes<br>if modified"]
```

Sources: [LICENSE:1-201](), [README.md:10-14]()

### Key License Provisions

The Apache License 2.0 grants you the following rights, provided you comply with all conditions:

1. **Freedom to use**: You can freely use the models for any purpose
2. **Freedom to modify**: You can adapt the models to your needs
3. **Freedom to distribute**: You can share your modified or unmodified versions

#### License Requirements

When using the Chinese-BERT-wwm models, you must:

- Include a copy of the Apache License 2.0 with any distribution
- Retain all copyright, patent, and attribution notices
- Clearly mark any modified files indicating your changes
- Include proper attribution to the original work

Sources: [LICENSE:1-201]()

### Disclaimer

The project includes important disclaimers that users should be aware of:

- This is NOT an official project by Google
- This is NOT an official product of Harbin Institute of Technology (HIT) or iFLYTEK
- Experimental results represent specific conditions and should not be considered definitive
- Results may vary due to random seeds, computing devices, and other factors
- The project contents are for technical research purposes only and do not provide conclusive recommendations
- The creators are not responsible for direct or indirect losses resulting from the use of this project

Sources: [README.md:527-532](), [README_EN.md:476-479]()

## Citation Information

If you use Chinese-BERT-wwm models in your research, the authors request that you cite their work. Two main publications document this research:

### Primary Citation (Journal Paper)

The preferred citation is the journal paper published in IEEE Transactions on Audio, Speech and Language Processing:

```
@journal{cui-etal-2021-pretrain,
  title={Pre-Training with Whole Word Masking for Chinese BERT},
  author={Cui, Yiming and Che, Wanxiang and Liu, Ting and Qin, Bing and Yang, Ziqing},
  journal={IEEE Transactions on Audio, Speech and Language Processing},
  year={2021},
  url={https://ieeexplore.ieee.org/document/9599397},
  doi={10.1109/TASLP.2021.3124365},
}
```

Sources: [README.md:490-500](), [README_EN.md:444-454]()

### Secondary Citation (Conference Paper)

Alternatively, you can cite the conference paper from the Findings of EMNLP 2020:

```
@inproceedings{cui-etal-2020-revisiting,
    title = "Revisiting Pre-Trained Models for {C}hinese Natural Language Processing",
    author = "Cui, Yiming  and
      Che, Wanxiang  and
      Liu, Ting  and
      Qin, Bing  and
      Wang, Shijin  and
      Hu, Guoping",
    booktitle = "Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing: Findings",
    month = nov,
    year = "2020",
    address = "Online",
    publisher = "Association for Computational Linguistics",
    url = "https://www.aclweb.org/anthology/2020.findings-emnlp.58",
    pages = "657--668",
}
```

Sources: [README.md:502-520](), [README_EN.md:455-473]()

## Model Integration and Citation Relationships

The following diagram illustrates how the Chinese-BERT-wwm models relate to the licensing and citation frameworks, as well as how they connect with various integration methods:

```mermaid
graph TD
    subgraph "Legal and Citation Framework"
        L["Apache License 2.0"] 
        C1["Journal Citation:<br>Pre-Training with Whole<br>Word Masking for Chinese BERT"]
        C2["Conference Citation:<br>Revisiting Pre-Trained Models<br>for Chinese NLP"]
    end

    subgraph "Chinese-BERT-wwm Models"
        BERT_WWM["BERT-wwm"]
        BERT_WWM_EXT["BERT-wwm-ext"]
        ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
        RBT3["RBT3"]
        RBTL3["RBTL3"]
    end

    subgraph "Integration Methods"
        HF["Hugging Face<br>Transformers"]
        PH["PaddleHub"]
        DD["Direct Download"]
    end

    L --> BERT_WWM
    L --> BERT_WWM_EXT
    L --> ROBERTA_WWM_EXT
    L --> ROBERTA_WWM_EXT_LARGE
    L --> RBT3
    L --> RBTL3

    BERT_WWM --> HF
    BERT_WWM --> PH
    BERT_WWM --> DD
    BERT_WWM_EXT --> HF
    BERT_WWM_EXT --> PH
    BERT_WWM_EXT --> DD
    ROBERTA_WWM_EXT --> HF
    ROBERTA_WWM_EXT --> PH
    ROBERTA_WWM_EXT --> DD
    ROBERTA_WWM_EXT_LARGE --> HF
    ROBERTA_WWM_EXT_LARGE --> PH
    ROBERTA_WWM_EXT_LARGE --> DD
    RBT3 --> HF
    RBT3 --> PH
    RBT3 --> DD
    RBTL3 --> HF
    RBTL3 --> PH
    RBTL3 --> DD

    C1 --> BERT_WWM
    C1 --> BERT_WWM_EXT
    C1 --> ROBERTA_WWM_EXT
    C1 --> ROBERTA_WWM_EXT_LARGE
    C1 --> RBT3
    C1 --> RBTL3

    C2 -.-> BERT_WWM
    C2 -.-> BERT_WWM_EXT
    C2 -.-> ROBERTA_WWM_EXT
    C2 -.-> ROBERTA_WWM_EXT_LARGE
    C2 -.-> RBT3
    C2 -.-> RBTL3
```

Sources: [README.md:101-131](), [README.md:162-182](), [README_EN.md:99-111](), [README_EN.md:141-159]()

## Code Entities and License Relationships

This diagram shows the relationship between the code entities in the repository and the license/citation framework:

```mermaid
graph LR
    subgraph "Repository Structure"
        REPO["ymcui/Chinese-BERT-wwm"]
        LICENSE_FILE["LICENSE file<br>(Apache 2.0)"]
        README["README.md<br>(Citation info)"]
        MODEL_FILES["Model Files<br>(.ckpt, .bin, .json)"]
    end

    subgraph "Model Types"
        BERT_TYPES["BERT Models"]
        BERT_TYPES --> BERT_BASE["BERT-base, Chinese"]
        BERT_TYPES --> BERT_WWM["BERT-wwm"]
        BERT_TYPES --> BERT_WWM_EXT["BERT-wwm-ext"]
        
        ROBERTA_TYPES["RoBERTa Models"]
        ROBERTA_TYPES --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_TYPES --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
        
        SMALL_TYPES["Small Models"]
        SMALL_TYPES --> RBT3["RBT3"]
        SMALL_TYPES --> RBTL3["RBTL3"]
    end

    REPO --> LICENSE_FILE
    REPO --> README
    REPO --> MODEL_FILES
    REPO --> BERT_TYPES
    REPO --> ROBERTA_TYPES
    REPO --> SMALL_TYPES

    LICENSE_FILE -.-> BERT_TYPES
    LICENSE_FILE -.-> ROBERTA_TYPES
    LICENSE_FILE -.-> SMALL_TYPES
    
    README -.-> BERT_TYPES
    README -.-> ROBERTA_TYPES
    README -.-> SMALL_TYPES
```

Sources: [README.md:101-131](), [README.md:487-520](), [LICENSE:1-201]()

## Integration Methods and Model Names

The following table shows the specific model names to use when integrating with different libraries:

### Hugging Face Transformers

| Original Model | MODEL_NAME for Hugging Face |
|----------------|------------------------------|
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext |
| BERT-wwm | hfl/chinese-bert-wwm |
| RBT3 | hfl/rbt3 |
| RBTL3 | hfl/rbtl3 |

Sources: [README.md:173-181](), [README_EN.md:152-159]()

### PaddleHub

| Original Model | MODULE_NAME for PaddleHub |
|----------------|---------------------------|
| RoBERTa-wwm-ext-large | chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | chinese-roberta-wwm-ext |
| BERT-wwm-ext | chinese-bert-wwm-ext |
| BERT-wwm | chinese-bert-wwm |
| RBT3 | rbt3 |
| RBTL3 | rbtl3 |

Sources: [README.md:194-201](), [README_EN.md:172-179]()

## Acknowledgments

The first author of the Chinese-BERT-wwm project was partially supported by the Google TensorFlow Research Cloud (TFRC) Program, which provided computing resources for training the models.

Sources: [README.md:523-524](), [README_EN.md:482-482]()

## Issues and Support

For problems or questions related to the models, users are encouraged to submit issues on the GitHub repository.

Sources: [README.md:540-541](), [README_EN.md:485-485]()