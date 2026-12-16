<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-BERT-wwm · page 3 Whole Word Masking · fetched 2026-11-19 -->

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

