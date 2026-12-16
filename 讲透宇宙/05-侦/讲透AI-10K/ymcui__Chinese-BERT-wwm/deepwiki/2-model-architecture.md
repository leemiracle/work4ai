<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-BERT-wwm · page 2 Model Architecture · fetched 2026-11-19 -->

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

