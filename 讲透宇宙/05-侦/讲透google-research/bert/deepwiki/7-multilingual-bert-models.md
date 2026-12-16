<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bert · page 7 Multilingual BERT Models · fetched 2026-11-24 -->

# Multilingual BERT Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multilingual.md](multilingual.md)

</details>



## Purpose and Scope

This document describes the multilingual BERT models available in the BERT repository, their capabilities, and how to use them for multilingual NLP tasks. It covers model variants, supported languages, tokenization details, fine-tuning processes, and performance characteristics. For information about general BERT architecture and functionality, see [BERT Overview](#1).

## Available Multilingual Models

BERT provides two primary multilingual models and a specialized Chinese model:

| Model | Description | Parameters | Languages |
|-------|-------------|------------|-----------|
| BERT-Base, Multilingual Cased (Recommended) | Preserves case and accent markers | 110M | 104 languages |
| BERT-Base, Multilingual Uncased (Original) | Lowercases text and removes accent markers | 110M | 102 languages |
| BERT-Base, Chinese | Optimized for Chinese text | 110M | Chinese (Simplified and Traditional) |

The Multilingual Cased model is recommended for most use cases, especially for languages with non-Latin alphabets. It addresses normalization issues present in many languages that were not properly handled in the original Uncased model.

### Key Model Characteristics

```mermaid
flowchart TD
    A["BERT-Base Multilingual Models"]
    A --> B["Multilingual Cased<br>(Recommended)"]
    A --> C["Multilingual Uncased<br>(Original)"]
    
    B --> D["104 languages<br>Case preserved<br>Accent markers preserved"]
    C --> E["102 languages<br>Lowercase text<br>No accent markers"]
    
    F["Special Features"]
    F --> G["Shared WordPiece Vocabulary<br>(110k tokens)"]
    F --> H["Language-balanced Training<br>(Smoothed sampling)"]
    F --> I["Zero-shot Cross-lingual<br>Transfer Capability"]
```

Sources: [multilingual.md:1-13](), [README.md:356-364]()

### Model Download Links

The multilingual models can be downloaded from the following links:

- [BERT-Base, Multilingual Cased](https://storage.googleapis.com/bert_models/2018_11_23/multi_cased_L-12_H-768_A-12.zip) (Recommended)
- [BERT-Base, Multilingual Uncased](https://storage.googleapis.com/bert_models/2018_11_03/multilingual_L-12_H-768_A-12.zip) (Original, not recommended)
- [BERT-Base, Chinese](https://storage.googleapis.com/bert_models/2018_11_03/chinese_L-12_H-768_A-12.zip)

Each download includes:
- TensorFlow checkpoint files (`bert_model.ckpt`)
- Vocabulary file (`vocab.txt`)
- Configuration file (`bert_config.json`)

Sources: [README.md:356-364](), [multilingual.md:1-13]()

## Languages Support

The multilingual models support the top 100 languages with the largest Wikipedias. The Multilingual Cased model additionally supports Thai and Mongolian, which were not included in the original Uncased model.

Key language groups include:
- Germanic: English, German, Dutch, Swedish, etc.
- Romance: Spanish, French, Italian, Portuguese, etc.
- Slavic: Russian, Polish, Czech, Bulgarian, etc.
- Indo-Aryan: Hindi, Bengali, Punjabi, etc.
- East Asian: Chinese, Japanese, Korean
- Middle Eastern: Arabic, Hebrew, Persian, etc.
- And many others across different language families

For the complete list of 104 supported languages, see the detailed list in the source documentation.

Sources: [multilingual.md:194-304]()

## Technical Implementation

### Multilingual Tokenization Process

```mermaid
flowchart TD
    A["Input Text"] --> B["Language Detection"]
    B --> C{"Language Type?"}
    
    C -->|"CJK Languages<br>(Chinese, Japanese Kanji, Korean Hanja)"| D["Add spaces around each character"]
    C -->|"Other Languages"| E["Standard Processing"]
    
    D --> F["WordPiece Tokenization"]
    E --> G["Optional: Lowercase + Remove Accents"]
    G --> H["Punctuation Splitting"]
    H --> I["Whitespace Tokenization"]
    I --> F
    
    F --> J["Convert to Token IDs"]
    J --> K["BERT Model Input"]
```

BERT's multilingual tokenization has special handling for different language groups:

1. For most languages:
   - Lowercase text and remove accent markers (in Uncased model only)
   - Split on punctuation
   - Apply whitespace tokenization
   - Apply WordPiece tokenization

2. For Chinese, Japanese Kanji, and Korean Hanja:
   - Add spaces around every character in the CJK Unicode range
   - Apply WordPiece tokenization (effectively character-level tokenization)
   - Note: This doesn't include Hangul Korean or Katakana/Hiragana Japanese, which are processed like other languages

The tokenizer is implemented in `tokenization.py` with modified `BasicTokenizer` to support multilingual processing.

Sources: [multilingual.md:170-192](), [README.md:173-175]()

### Data Sampling and Training

To address the imbalance between high-resource languages (like English) and low-resource languages (like Icelandic), BERT uses exponentially smoothed weighting:

1. The training data consists of Wikipedia dumps for each language
2. The natural probability of a language P(L) is adjusted using:
   - P'(L) = P(L)^S, where S = 0.7
   - Then renormalize so all P'(L) sum to 1
3. This upweights low-resource languages and downweights high-resource languages
4. The same weighting is applied to the WordPiece vocabulary creation

For example, if English would naturally be sampled 1000x more than Icelandic based on data size, after smoothing it's only sampled 100x more.

Sources: [multilingual.md:145-168]()

## Usage Guide

### Basic Usage of Multilingual Models

Using the multilingual models requires no special API changes compared to English BERT. The only important difference is that for the Cased model, you should specify `do_lower_case=False`:

```python
# For Multilingual Cased model
tokenizer = tokenization.FullTokenizer(
    vocab_file=vocab_file, do_lower_case=False)

# For Multilingual Uncased model
tokenizer = tokenization.FullTokenizer(
    vocab_file=vocab_file, do_lower_case=True)
```

Sources: [multilingual.md:15-19](), [multilingual.md:90-94]()

### Fine-tuning on Multilingual Tasks

```mermaid
flowchart LR
    A["Pre-trained<br>Multilingual BERT"] --> B["Fine-tuning Data<br>(Target Language)"]
    A --> C["Fine-tuning Data<br>(English/Other Languages)"]
    
    B --> D["Language-specific<br>Fine-tuning"]
    C --> E["Cross-lingual<br>Zero-shot Transfer"]
    
    D --> F["Model for<br>Target Language Tasks"]
    E --> G["Multilingual<br>Zero-shot Model"]
    
    subgraph "Usage Scenarios"
        H["Direct Use in<br>Target Language"]
        I["Train in One Language<br>Test in Another"]
    end
    
    F --> H
    G --> I
```

BERT multilingual models support two main approaches:

1. **Direct fine-tuning** in the target language:
   - Fine-tune directly on data in your target language
   - Best performance when sufficient training data is available

2. **Zero-shot cross-lingual transfer**:
   - Fine-tune in one language (typically English)
   - Evaluate/use in another language without any training data in that language
   - Useful for low-resource languages with limited labeled data

For an example fine-tuning script using the XNLI multilingual dataset, see the following template:

```shell
export BERT_BASE_DIR=/path/to/bert/multi_cased_L-12_H-768_A-12
export XNLI_DIR=/path/to/xnli

python run_classifier.py \
  --task_name=XNLI \
  --do_train=true \
  --do_eval=true \
  --data_dir=$XNLI_DIR \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --train_batch_size=32 \
  --learning_rate=5e-5 \
  --num_train_epochs=2.0 \
  --output_dir=/tmp/xnli_output/
```

Sources: [multilingual.md:90-141]()

## Performance and Benchmarks

### Multilingual vs. Single-Language Models

When comparing performance, single-language models generally outperform multilingual models on their specific language. For example:

| System | English Accuracy | Chinese Accuracy |
|--------|-----------------|------------------|
| BERT Multilingual Model | 81.4% | 74.2% |
| BERT Language-specific Model | 84.2% | 77.2% |
| Difference | -2.8% | -3.0% |

This suggests that for high-resource languages, if maximum performance is required, training a single-language model may be beneficial. However, the multilingual models provide good performance across many languages with a single model.

Sources: [multilingual.md:76-87]()

### Cross-lingual Transfer Results

The table below shows XNLI benchmark results for various approaches:

| System | English | Chinese | Spanish | German | Arabic | Urdu |
|--------|---------|---------|---------|--------|--------|------|
| BERT - Translate Train Cased | 81.9% | 76.6% | 77.8% | 75.9% | 70.7% | 61.6% |
| BERT - Translate Train Uncased | 81.4% | 74.2% | 77.3% | 75.2% | 70.5% | 61.7% |
| BERT - Zero Shot Uncased | 81.4% | 63.8% | 74.3% | 70.5% | 62.1% | 58.3% |

Results show that:
1. The Cased model generally outperforms the Uncased model
2. Zero-shot transfer works well for related languages (English→Spanish) but less well for distant languages (English→Chinese)
3. The performance gap between training in the target language and zero-shot transfer increases with language distance

Sources: [multilingual.md:26-67]()

## Best Practices and Recommendations

1. **Model Selection**:
   - Use the Multilingual Cased model for most multilingual applications
   - Set `do_lower_case=False` when using the Cased model
   - For Chinese-only applications, use the dedicated Chinese model

2. **Performance Optimization**:
   - For high-resource languages, consider additional pre-training steps from the multilingual model on your language
   - For languages not in the top 104, consider adapting a model of a related language

3. **Fine-tuning Approaches**:
   - Direct fine-tuning: When you have sufficient labeled data in the target language
   - Translate-train: Translate English training data to the target language
   - Zero-shot: Fine-tune on English, apply to other languages

4. **Data Balance**:
   - For multilingual applications, balance your training data across languages
   - Consider oversampling low-resource languages similar to BERT's training approach

5. **Tokenization**:
   - Be aware of the special handling for CJK languages in the tokenizer
   - For languages with important accent markers, the Cased model will preserve these distinctions

Sources: [multilingual.md:15-19](), [multilingual.md:73-75]()

## Related Resources

- For more information on the BERT model architecture, see [Core Model Architecture](#2)
- For text processing and tokenization details, see [Text Processing and Tokenization](#3)
- For fine-tuning BERT on specific tasks, see [Fine-tuning BERT](#4)
- For working specifically with Chinese text, see [Working with Chinese and Multilingual Text](#3.1)

---

