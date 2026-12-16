<!-- source: DeepWiki mcp.deepwiki.com · repo hankcs/HanLP · page 4 Transformer-Based Components · fetched 2026-11-19 -->

# Transformer-Based Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hanlp/components/mtl/tasks/srl/bio_srl.py](hanlp/components/mtl/tasks/srl/bio_srl.py)
- [hanlp/components/parsers/conll.py](hanlp/components/parsers/conll.py)
- [hanlp/components/parsers/constituency/crf_constituency_parser.py](hanlp/components/parsers/constituency/crf_constituency_parser.py)
- [hanlp/components/srl/span_bio/span_bio.py](hanlp/components/srl/span_bio/span_bio.py)
- [hanlp/components/srl/span_rank/span_rank.py](hanlp/components/srl/span_rank/span_rank.py)
- [hanlp/components/srl/span_rank/span_ranking_srl_model.py](hanlp/components/srl/span_rank/span_ranking_srl_model.py)
- [hanlp/components/taggers/tagger.py](hanlp/components/taggers/tagger.py)
- [hanlp/components/taggers/transformers/transformer_tagger.py](hanlp/components/taggers/transformers/transformer_tagger.py)
- [hanlp/components/tokenizers/transformer.py](hanlp/components/tokenizers/transformer.py)
- [hanlp/datasets/tokenization/loaders/txt.py](hanlp/datasets/tokenization/loaders/txt.py)
- [hanlp/layers/embeddings/char_rnn.py](hanlp/layers/embeddings/char_rnn.py)
- [hanlp/layers/transformers/__init__.py](hanlp/layers/transformers/__init__.py)
- [hanlp/layers/transformers/relative_transformer.py](hanlp/layers/transformers/relative_transformer.py)
- [hanlp/metrics/chunking/sequence_labeling.py](hanlp/metrics/chunking/sequence_labeling.py)
- [hanlp/transform/transformer_tokenizer.py](hanlp/transform/transformer_tokenizer.py)
- [hanlp/version.py](hanlp/version.py)
- [tests/test_mtl.py](tests/test_mtl.py)

</details>



This page documents the transformer-based components in HanLP, which provide state-of-the-art NLP capabilities powered by transformer architectures like BERT, RoBERTa, XLM-R, and others. These components form the backbone of HanLP's modern NLP capabilities and support multiple tasks including tokenization, tagging, named entity recognition, and classification. For information about multi-task learning specifically, see [Multi-Task Learning](#3).

## Architecture Overview

Transformer-based components in HanLP extend the base `Component` system and specifically build upon the PyTorch component infrastructure. They leverage pre-trained transformer models from libraries like Hugging Face Transformers while providing task-specific adaptations and fine-tuning capabilities.

```mermaid
classDiagram
    class Component {
        <<abstract>>
        +predict()
        +__call__()
    }
    
    class TorchComponent {
        +model
        +fit()
        +evaluate()
        +save()
        +load()
    }
    
    class TransformerComponent {
        +transformer_tokenizer
        +build_transformer()
        +fit()
        +build_optimizer_scheduler_with_transformer()
    }
    
    class TransformerTagger {
        +tokenizer_transform
        +feed_batch()
        +decode_output()
    }
    
    class TransformerClassifier {
        +build_dataloader()
        +predict()
    }
    
    class TransformerNamedEntityRecognizer {
        +dict_whitelist
        +dict_blacklist
        +tag_to_span()
    }
    
    class TransformerTaggingTokenizer {
        +dict_force
        +dict_combine
        +spans_to_tokens()
    }
    
    Component <|-- TorchComponent
    TorchComponent <|-- TransformerComponent
    TransformerComponent <|-- TransformerTagger
    TransformerComponent <|-- TransformerClassifier
    TransformerTagger <|-- TransformerNamedEntityRecognizer
    TransformerTagger <|-- TransformerTaggingTokenizer
```

**Transformer Component Hierarchy**

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:67-294](hanlp/components/taggers/transformers/transformer_tagger.py:67-294)

The diagram shows how transformer-based components inherit from the base Component system, with specialized implementations for different NLP tasks. The `TransformerComponent` class provides common functionality for working with transformer models, while task-specific classes like `TransformerTagger` and `TransformerClassifier` implement particular NLP capabilities.

## Core Components

### TransformerComponent

The `TransformerComponent` is the base class for all transformer-based models in HanLP. It provides common functionality:

- Loading and initializing pre-trained transformer models
- Managing tokenization for transformer inputs
- Building optimizers with scheduled learning rates for efficient fine-tuning
- Handling gradient accumulation for training with large batch sizes
- Creating data loaders with appropriate preprocessing for transformer inputs

### TransformerSequenceTokenizer

The `TransformerSequenceTokenizer` is a critical component that handles the tokenization of input text for transformer models. It manages the complex process of converting tokens into subtokens suitable for transformer models while preserving the necessary information to reconstruct the original tokens after processing.

```mermaid
flowchart TD
    subgraph "TransformerSequenceTokenizer Workflow"
        Input["Input Tokens"] --> TokenizerTransform["TransformerSequenceTokenizer"]
        TokenizerTransform --> SubtokenGeneration["Generate Subtokens"]
        SubtokenGeneration --> SpecialTokens["Add Special Tokens\n[CLS], [SEP]"]
        SpecialTokens --> ConvertToIDs["Convert to IDs"]
        ConvertToIDs --> CreateAttentionMask["Create Attention Mask"]
        CreateAttentionMask --> CreatePrefixMask["Create Prefix Mask"]
        CreatePrefixMask --> CreateTokenSpans["Create Token Spans"]
        CreateTokenSpans --> Output["Transformer-Ready Input"]
    end
```

**Transformer Tokenization Pipeline**

Sources: [hanlp/transform/transformer_tokenizer.py:82-549](hanlp/transform/transformer_tokenizer.py:82-549)

Key features of the `TransformerSequenceTokenizer`:

1. Honors token boundaries by tracking which subtokens belong to which original tokens
2. Handles special tokens ([CLS], [SEP], etc.) appropriately for different transformer architectures
3. Supports sliding window for processing long sequences beyond the transformer's maximum context length
4. Provides prefix masks to identify the first subtoken of each token
5. Supports dictionary-based forced tokenization for handling custom vocabularies

## Transformer-Based Taggers

The `TransformerTagger` class implements sequence labeling tasks using transformer models. It's the base for several specific tagging tasks like POS tagging and named entity recognition.

```mermaid
graph TD
    subgraph "TransformerTagger Architecture"
        Input["Text Input"] --> Tokenizer["TransformerSequenceTokenizer"]
        Tokenizer --> TokenIDs["Token IDs\nAttention Mask\nToken Spans"]
        TokenIDs --> EncoderLayer["Transformer Encoder"]
        EncoderLayer --> EncodedSeq["Contextual Representations"]
        EncodedSeq --> ClassifierLayer["Linear Classifier Layer"]
        ClassifierLayer --> OptionalCRF["Optional CRF Layer"]
        OptionalCRF --> OutputTags["Tag Sequence"]
    end
```

**Transformer Tagger Architecture**

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:28-64](hanlp/components/taggers/transformers/transformer_tagger.py:28-64)

The `TransformerTagger` uses a transformer encoder to generate contextual representations for each token, followed by a classification layer to predict tags. It optionally includes a Conditional Random Field (CRF) layer for modeling tag transitions.

### TransformerTaggingModel

The core model architecture used by transformer taggers is defined in the `TransformerTaggingModel` class:

```python
class TransformerTaggingModel(nn.Module):
    def __init__(self,
                 encoder: TransformerEncoder,
                 num_labels,
                 crf=False,
                 secondary_encoder=None,
                 extra_embeddings=None) -> None:
        # Initialize model with encoder, classifier, and optional CRF
```

This model takes sequence input, runs it through a transformer encoder, and uses a linear classifier to predict tags for each token. The CRF layer can be added to model label dependencies.

### TransformerTaggingTokenizer

The `TransformerTaggingTokenizer` extends `TransformerTagger` specifically for tokenization tasks. It implements a word segmentation approach based on sequence labeling, where tokens are tagged with BIO or BMES labels to indicate word boundaries.

Key features:

1. `dict_force`: High-priority dictionary for forcing specific tokenizations
2. `dict_combine`: Low-priority dictionary for combining predicted tokens
3. Support for span output to track character offsets of tokens

```mermaid
flowchart LR
    Input["Input Text"] --> DictForce["Dictionary Force\nLongest-Prefix-Matching"]
    
    DictForce --> Match{"Match Found?"}
    Match -->|Yes| ExtractKeyword["Extract Keyword"]
    Match -->|No| TransformerTokenize["Transformer Tokenize"]
    
    ExtractKeyword --> Combine["Combine Results"]
    TransformerTokenize --> PostProcess["Tag with BIO/BMES"]
    PostProcess --> Combine
    
    Combine --> DictCombine["Dictionary Combine\nMerge Tokens"]
    DictCombine --> Output["Final Tokens"]
```

**Tokenization Pipeline with Dictionary Integration**

Sources: [hanlp/components/tokenizers/transformer.py:21-239](hanlp/components/tokenizers/transformer.py:21-239)

## Named Entity Recognition

The `TransformerNamedEntityRecognizer` extends the tagging framework for named entity recognition. It uses the same tagging approach but with specialized logic for converting BIO/BMES tags to entity spans.

Key features:

1. Identifies entity spans based on token tags (B-XXX, I-XXX, etc.)
2. Supports dictionary-based entity recognition with whitelists and blacklists
3. Handles subtoken-level entity identification for efficient recognition

## Training and Optimization

Transformer-based components include specialized training routines to handle the unique challenges of fine-tuning transformer models:

1. **Separate Learning Rates**: Different learning rates for transformer parameters vs. task-specific parameters
2. **Gradient Accumulation**: Support for virtual batch sizes to handle memory constraints
3. **Warmup Schedules**: Learning rate warmup for stable transformer fine-tuning
4. **Weight Decay**: L2 regularization applied selectively

The `fit_dataloader` method of `TransformerTagger` illustrates this approach:

```python
def fit_dataloader(self,
                  trn: DataLoader,
                  criterion,
                  optimizer,
                  metric,
                  logger: logging.Logger,
                  history: History,
                  gradient_accumulation=1,
                  grad_norm=None,
                  transformer_grad_norm=None,
                  teacher: Tagger = None,
                  # ... more parameters ...)
```

Sources: [hanlp/components/taggers/transformers/transformer_tagger.py:81-139](hanlp/components/taggers/transformers/transformer_tagger.py:81-139)

The optimization process includes specialized clipping of gradients, with separate norms for transformer parameters and task-specific parameters.

## Integration with Multi-Task Learning

Transformer-based components serve as the foundation for HanLP's multi-task learning architecture. The shared transformer encoder provides contextual representations for multiple NLP tasks, enabling efficient knowledge sharing across tasks.

```mermaid
flowchart TD
    subgraph "Multi-Task Learning with Transformer Components"
        Input["Text Input"] --> SharedEncoder["Shared Transformer Encoder"]
        SharedEncoder --> TaskSpecificLayers["Task-Specific Layers"]
        
        TaskSpecificLayers --> Tokenization["Tokenization\nTransformerTaggingTokenizer"]
        TaskSpecificLayers --> POS["POS Tagging\nTransformerTagger"]
        TaskSpecificLayers --> NER["Named Entity Recognition\nTransformerNamedEntityRecognizer"]
        TaskSpecificLayers --> Parsing["Dependency Parsing"]
        TaskSpecificLayers --> SRL["Semantic Role Labeling"]
    end
```

**Multi-Task Architecture with Transformer Components**

Sources: [tests/test_mtl.py:1-89](tests/test_mtl.py:1-89), [hanlp/components/mtl/tasks/srl/bio_srl.py:22-127](hanlp/components/mtl/tasks/srl/bio_srl.py:22-127)

## Example Usage

Here's a simplified example of using a transformer-based component for tokenization:

```python
# Load a transformer tokenizer
tokenizer = hanlp.load('BERT_BASE_TOKENIZER')
tokenizer.dict_force = {'HanLP'} # Force 'HanLP' as a token
tokenizer.dict_combine = {'state-of-the-art'} # Combine tokens into 'state-of-the-art'

# Tokenize text
tokens = tokenizer('HanLP is a state-of-the-art toolkit for NLP')
# ['HanLP', 'is', 'a', 'state-of-the-art', 'toolkit', 'for', 'NLP']
```

For more complex tasks like named entity recognition:

```python
# Load a transformer-based NER model
ner = hanlp.load('BERT_BASE_NER')

# Recognize entities
entities = ner('John Smith visited New York last month')
# [('John Smith', 'PERSON'), ('New York', 'LOCATION'), ('last month', 'TIME')]
```

## Advanced Features

### Sliding Window for Long Sequences

Transformer models typically have a maximum sequence length (e.g., 512 tokens). HanLP's transformer components include sliding window functionality to handle longer inputs:

```mermaid
flowchart LR
    subgraph "Sliding Window for Long Sequences"
        Input["Long Input"] --> Split["Split into Windows"]
        Split --> Window1["Window 1\n[CLS] ... [SEP]"]
        Split --> Window2["Window 2\n[CLS] ... [SEP]"]
        Split --> Window3["Window 3\n[CLS] ... [SEP]"]
        
        Window1 --> Process["Process Each Window"]
        Window2 --> Process
        Window3 --> Process
        
        Process --> Merge["Merge Results"]
        Merge --> Output["Final Output"]
    end
```

**Sliding Window Process**

Sources: [hanlp/transform/transformer_tokenizer.py:19-38](hanlp/transform/transformer_tokenizer.py:19-38)

The sliding window technique uses overlapping windows with a 50% stride, ensuring that each token appears in at least one window's central region for reliable processing.

### Dictionary Integration

Transformer-based components in HanLP provide sophisticated dictionary integration:

1. **Dictionary Force**: A high-priority lexicon used to force segmentation of specific words prior to transformer processing.
2. **Dictionary Combine**: A low-priority lexicon used to merge transformer outputs according to a predefined vocabulary.

This approach combines the strengths of rule-based and neural approaches:

```mermaid
flowchart TD
    subgraph "Dictionary Integration Flow"
        Input["Input Text"] --> DictForce["Apply dict_force\nLongest-Prefix-Match"]
        DictForce --> Model["Transformer Model Processing"]
        Model --> DictCombine["Apply dict_combine\nMerge Tokens"]
        DictCombine --> Output["Final Output"]
    end
```

**Dictionary Integration Process**

Sources: [hanlp/components/tokenizers/transformer.py:42-96](hanlp/components/tokenizers/transformer.py:42-96)

## Conclusion

Transformer-based components form the foundation of HanLP's modern NLP capabilities. They leverage pre-trained transformer models while adding task-specific adaptations for tokenization, tagging, classification, and other NLP tasks. The components provide a flexible and efficient framework for building NLP applications, with features like dictionary integration, sliding windows for long sequences, and specialized optimization techniques for transformer fine-tuning.

These components seamlessly integrate with HanLP's multi-task learning architecture, enabling efficient knowledge sharing across different NLP tasks while maintaining task-specific performance.

---

