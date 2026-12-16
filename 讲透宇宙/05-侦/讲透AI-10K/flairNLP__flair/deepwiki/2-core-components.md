<!-- source: DeepWiki mcp.deepwiki.com · repo flairNLP/flair · page 2 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [flair/__init__.py](flair/__init__.py)
- [flair/data.py](flair/data.py)
- [flair/models/entity_linker_model.py](flair/models/entity_linker_model.py)
- [flair/models/lemmatizer_model.py](flair/models/lemmatizer_model.py)
- [flair/models/pairwise_classification_model.py](flair/models/pairwise_classification_model.py)
- [flair/models/relation_extractor_model.py](flair/models/relation_extractor_model.py)
- [flair/models/tars_model.py](flair/models/tars_model.py)
- [flair/models/word_tagger_model.py](flair/models/word_tagger_model.py)
- [flair/nn/model.py](flair/nn/model.py)
- [flair/splitter.py](flair/splitter.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of the core components that form the foundation of the Flair NLP library. These components include the fundamental data structures, the model architecture, and other essential building blocks that power Flair's NLP capabilities. This page focuses on the internal architecture rather than specific NLP tasks - for information about how to use these components for specific NLP tasks, see [Main Functionalities](#3).

## Core Data Structures

The foundation of Flair is built upon a set of data structures that handle text representation and annotations. These structures enable both the input processing and output representations across all NLP tasks.

```mermaid
classDiagram
    class DataPoint {
        <<abstract>>
        +annotation_layers: dict
        +_embeddings: dict
        +_metadata: dict
        +embedding() torch.Tensor
        +add_label(typename, value, score)
        +set_label(typename, value, score)
        +get_labels(typename) List~Label~
        +clear_embeddings()
    }
    
    class _PartOfSentence {
        <<abstract>>
        +sentence: Sentence
    }
    
    class Dictionary {
        +item2idx: dict
        +idx2item: list
        +add_item(item) int
        +get_idx_for_item(item) int
        +get_items() list
        +load_from_file(filename)
        +save(savefile)
    }
    
    class Label {
        +data_point: DataPoint
        +value: str
        +score: float
        +metadata: dict
        +typename: str
    }
    
    class Token {
        +form: str
        +idx: int
        +start_position: int
        +end_position: int
        +whitespace_after: int
        +get_tag(tag_type) Label
    }
    
    class Span {
        +tokens: List~Token~
        +start_position: int
        +end_position: int
        +text: str
    }
    
    class Sentence {
        +tokens: List~Token~
        +_spans: dict
        +get_spans(type) List~Span~
    }

    DataPoint <|-- _PartOfSentence
    _PartOfSentence <|-- Token
    _PartOfSentence <|-- Span
    Sentence --* Token
    Sentence --* Span
    DataPoint --o Label
    DataPoint <|-- Sentence
```

### DataPoint

The `DataPoint` class is the abstract base class for all data objects in Flair. It provides core functionality for:

- Managing labels and annotations in different layers
- Storing and retrieving embeddings
- Handling metadata

All text-based elements like sentences, tokens, and spans inherit from this class, providing a consistent interface for embedding and labeling.

```python
# Example of the DataPoint interface
data_point.add_label(typename="ner", value="PERSON", score=0.98)
data_point.get_labels("ner")  # Returns all NER labels
data_point.embedding  # Returns the primary embedding
```

### Dictionary

The `Dictionary` class is a mapping between string items (like words or labels) and integer indices. It's essential for:

- Vocabulary management
- Converting between string labels and indices for models
- Managing special tokens like `<unk>` (unknown)

```python
# Dictionary usage
label_dict = Dictionary()
label_dict.add_item("PERSON")
label_dict.add_item("LOCATION")
idx = label_dict.get_idx_for_item("PERSON")  # Returns index
```

### Label

The `Label` class represents annotations attached to a `DataPoint`. Each label has:
- A string value (e.g., "PERSON", "POSITIVE")
- A confidence score (typically between 0.0 and 1.0)
- A reference to the `DataPoint` it belongs to
- Optional metadata
- A typename identifying the annotation layer (e.g., "ner", "sentiment")

### Token, Span, and Sentence

These three classes represent text at different levels:

- `Token`: A single word or punctuation mark
- `Span`: A sequence of contiguous tokens (e.g., an entity)
- `Sentence`: A complete sentence containing tokens

All of these inherit from `DataPoint` (via `_PartOfSentence` for `Token` and `Span`), allowing them to be embedded and labeled. `Sentence` objects contain `Token` objects and can generate `Span` objects.

Sources: [flair/data.py:413-689](flair/data.py:413-689), [flair/data.py:751-936](flair/data.py:751-936), [flair/data.py:70-304](flair/data.py:70-304), [flair/data.py:310-411](flair/data.py:310-411)

## Model Architecture

Flair implements a hierarchical model architecture that enables a variety of NLP tasks while sharing common functionality.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +label_type: str
        +model_card: dict
        +forward_loss() tuple~torch.Tensor,int~
        +evaluate() Result
        +save(model_file)
        +load(model_path) Model
    }
    
    class Classifier {
        <<abstract>>
        +predict() 
        +evaluate() Result
        +get_used_tokens() Iterable
    }
    
    class DefaultClassifier {
        +embeddings: Embeddings
        +label_dictionary: Dictionary
        +multi_label: bool
        +multi_label_threshold: float
    }
    
    class FewshotClassifier {
        +predict_zero_shot()
        +add_and_switch_to_new_task()
    }
    
    class TaskSpecificModels {
        SequenceTagger
        TextClassifier
        RelationExtractor
        TokenClassifier
        Lemmatizer
        SpanClassifier
    }
    
    Model <|-- Classifier
    Classifier <|-- DefaultClassifier
    Classifier <|-- FewshotClassifier
    DefaultClassifier <|-- TaskSpecificModels
    FewshotClassifier <|.. "TARSClassifier\nTARSTagger"
```

### Base Model Class

The `Model` abstract base class defines the core interface that all Flair models implement:

```python
class Model(torch.nn.Module, typing.Generic[DT], ABC):
    @property
    @abstractmethod
    def label_type(self) -> str:
        # Each model predicts labels of a certain type
        pass
        
    @abstractmethod
    def forward_loss(self, data_points: list[DT]) -> tuple[torch.Tensor, int]:
        # For training
        pass
        
    @abstractmethod
    def evaluate(self, data_points, gold_label_type, ...) -> Result:
        # For evaluation
        pass
```

The `Model` class handles:
- Model saving and loading with state dictionaries
- Model metadata in the form of a "model card"
- Loading pre-trained models from repositories

### Classifier Hierarchy

The `Classifier` abstract class extends `Model` for classification tasks:

- Implements a standardized evaluation method for classification metrics
- Adds an abstract `predict` method for making predictions
- Provides utility for reducing vocabulary in transformer models

`DefaultClassifier` further extends this for common classification scenarios:
- Works with both single-label and multi-label classification
- Handles predictions using embeddings of input data
- Integrates with standard loss functions

### Task-Specific Models

Flair provides several specialized models for different NLP tasks, all inheriting from `DefaultClassifier`:

- `SequenceTagger`: For named entity recognition, part-of-speech tagging, etc.
- `TextClassifier`: For document classification tasks like sentiment analysis
- `RelationExtractor`: For extracting relationships between entities
- `TokenClassifier`: For classifying individual tokens/words
- `SpanClassifier`: For classifying spans of text (e.g., entity linking)
- `Lemmatizer`: For converting words to their dictionary form

### Few-shot Learning Models

The `FewshotClassifier` class enables few-shot and zero-shot learning capabilities:
- Allows adding and switching between multiple tasks dynamically
- Supports zero-shot prediction with arbitrary label sets
- Base class for `TARSClassifier` and `TARSTagger`

Sources: [flair/nn/model.py:29-337](flair/nn/model.py:29-337), [flair/nn/model.py:347-676](flair/nn/model.py:347-676), [flair/models/tars_model.py:30-321](flair/models/tars_model.py:30-321)

## Embedding System

The embedding system is central to Flair's NLP capabilities, allowing flexible combination of different embedding types for optimal performance.

```mermaid
flowchart TD
    subgraph "Embedding Ecosystem"
        E["Embeddings<br/>(abstract base)"]
        TE["TokenEmbeddings"]
        DE["DocumentEmbeddings"]
        
        TE --> WE["WordEmbeddings<br/>(GloVe, fastText)"]
        TE --> CE["CharacterEmbeddings"]
        TE --> FE["FlairEmbeddings<br/>(contextual string)"]
        TE --> TWE["TransformerWordEmbeddings<br/>(BERT, RoBERTa, etc)"]
        TE --> SE["StackedEmbeddings<br/>(combines multiple)"]
        
        DE --> DPE["DocumentPoolEmbeddings"]
        DE --> DRE["DocumentRNNEmbeddings"]
        DE --> TDE["TransformerDocumentEmbeddings"]
    end
    
    subgraph "Usage in Models"
        M["Model"]
        E --> M
        M --> FW["forward_loss()"]
        M --> P["predict()"]
        FW -.-> "|uses|" DE
        FW -.-> "|uses|" TE
        P -.-> "|uses|" DE
        P -.-> "|uses|" TE
    end
    
    subgraph "DataPoint Integration"
        DP["DataPoint"] 
        DP --> EMB["embedding property"]
        DP --> SET["set_embedding()"]
        DP --> GET["get_embedding()"]
        SET -.-> "|stores|" E
        EMB -.-> "|retrieves|" GET
    end
```

### Embedding Types

Flair offers two primary types of embeddings:

1. **TokenEmbeddings** - Create representations for individual tokens (words)
   - **WordEmbeddings**: Classic word embeddings like GloVe or Word2Vec
   - **CharacterEmbeddings**: Character-level embeddings
   - **FlairEmbeddings**: Flair's contextual string embeddings
   - **TransformerWordEmbeddings**: Embeddings from transformer models (BERT, RoBERTa, etc.)
   - **StackedEmbeddings**: Combination of multiple token embeddings

2. **DocumentEmbeddings** - Create representations for entire documents/sentences
   - **DocumentPoolEmbeddings**: Pooling of token embeddings (mean, max, etc.)
   - **DocumentRNNEmbeddings**: Using RNNs over token embeddings
   - **TransformerDocumentEmbeddings**: Document embeddings from transformer models

### Embedding Usage in DataPoints

All `DataPoint` objects (sentences, tokens, spans) can be embedded:

```python
# Setting and retrieving embeddings
data_point.set_embedding("bert", bert_embedding_tensor)
embedding = data_point.get_embedding(["bert", "flair"])  # Concatenated embeddings
data_point.embedding  # Gets all embeddings concatenated
```

The embedding mechanism is flexible:
- Multiple embeddings can be stored under different names
- Embeddings can be concatenated when retrieved
- Embeddings can be cleared to free memory

### Integration with Models

Models use embeddings to create representations of input data:
- `DefaultClassifier` takes an embeddings object in its constructor
- The embed-predict pattern is used across all models
- Different models may use token-level or document-level embeddings

Sources: [flair/data.py:413-506](flair/data.py:413-506)

## Text Processing Pipeline

Flair implements a comprehensive pipeline for processing raw text into structured representations for NLP tasks.

```mermaid
graph TD
    subgraph "Text Processing Flow"
        Text["Raw Text"] --> Splitter["SentenceSplitter"]
        Splitter --> Sentences["List of Sentence objects"]
        Sentences --> Tokenizer["Tokenizer"]
        Tokenizer --> Tokens["Sentence with Tokens"]
        Tokens --> Embedder["Embeddings"]
        Embedder --> Embedded["Embedded Sentence"]
        Embedded --> Model["Model"]
        Model --> Predictions["Predictions"]
    end
    
    subgraph "SentenceSplitter Implementations"
        SS["SentenceSplitter<br/>(abstract)"] --> Seg["SegtokSentenceSplitter"]
        SS --> Spacy["SpacySentenceSplitter"]
        SS --> Tag["TagSentenceSplitter"]
        SS --> Newline["NewlineSentenceSplitter"]
        SS --> NoSplit["NoSentenceSplitter"]
    end
    
    subgraph "Data Structure Creation"
        Splitter -.- |"creates"| S["Sentence"]
        Tokenizer -.- |"creates"| T["Token"]
        S -.- |"contains"| T
        S -.- |"can create"| SP["Span"]
        SP -.- |"contains refs to"| T
    end
```

### Sentence Splitting

The `SentenceSplitter` abstract class defines the interface for splitting text into sentences:

```python
class SentenceSplitter(ABC):
    def split(self, text: str, link_sentences: bool = True) -> list[Sentence]:
        # Implementation that calls _perform_split
        pass
        
    @abstractmethod
    def _perform_split(self, text: str) -> list[Sentence]:
        # Each implementation must define this
        pass
```

Flair provides several implementations:
- `SegtokSentenceSplitter`: Default, using the segtok library
- `SpacySentenceSplitter`: Using spaCy models
- `TagSentenceSplitter`: Splitting on specific tags
- `NewlineSentenceSplitter`: Splitting on newlines
- `NoSentenceSplitter`: Treating the entire text as one sentence

### Tokenization

Tokenization is typically handled by tokenizer implementations (not fully shown in the files provided) that convert raw text in a `Sentence` into `Token` objects. Common tokenizers include:
- `SegtokTokenizer`: Default tokenizer
- `SpacyTokenizer`: Using spaCy models
- `SciSpacyTokenizer`: Specialized for scientific text

### End-to-End Pipeline

A typical text processing flow in Flair:

1. Split raw text into `Sentence` objects using a `SentenceSplitter`
2. Each `Sentence` is tokenized into `Token` objects
3. `Sentence` objects may be processed to create `Span` objects
4. Embeddings are applied to create vector representations
5. Models use these representations to make predictions
6. Predictions are added as labels to the appropriate `DataPoint`s

This pipeline design allows for flexibility:
- Different splitters and tokenizers can be used for different domains
- The same data structures are used across various NLP tasks
- Labels can be added at different levels (sentences, tokens, spans)

Sources: [flair/splitter.py:15-288](flair/splitter.py:15-288)

## Global Settings and Configuration

Flair uses several global settings to control its behavior across the library.

```mermaid
graph TD
    subgraph "Global Configuration"
        Cache["cache_root<br/>Path to cache directory"] --> Cache_usage["Used for storing models,<br/>embeddings, datasets"]
        
        Device["device<br/>PyTorch device"] --> Device_usage["All models and tensors<br/>default to this device"]
        
        EnvVars["Environment Variables"] --> FLAIR_CACHE_ROOT["FLAIR_CACHE_ROOT<br/>Override cache location"]
        EnvVars --> FLAIR_DEVICE["FLAIR_DEVICE<br/>Override default device"]
        
        Logger["logger<br/>Python logging"] --> Log_output["Controls verbosity<br/>and log destinations"]
    end
```

### Key Global Variables

- `cache_root`: Path where Flair stores downloaded models, embeddings, and datasets
  - Default: `~/.flair`
  - Can be overridden with the `FLAIR_CACHE_ROOT` environment variable

- `device`: The PyTorch device used throughout Flair
  - Automatically uses CUDA if available
  - Can be forced to CPU with `FLAIR_DEVICE=cpu` environment variable
  - Can select a specific GPU with `FLAIR_DEVICE=0` (or another index)

- `logger`: Flair's logging interface
  - Configured to log to stdout by default
  - Can be reconfigured for custom logging

### Version Information

- Flair version is stored in `__version__` (currently 0.15.1)
- Version information is included in model cards for compatibility checking

### Other Utilities

- `set_seed(seed)`: Function to set random seeds for reproducibility
- Global arrow symbol `_arrow` for consistent output formatting

Sources: [flair/__init__.py:1-100](flair/__init__.py:1-100)

## Relationships Between Components

This diagram illustrates how the core components work together in the Flair system:

```mermaid
graph TD
    subgraph "Data Flow in Flair"
        Text["Raw Text"] --> Splitting["SentenceSplitter.split()"]
        Splitting --> SentenceObj["Sentence objects"]
        SentenceObj --> Embedding["Embeddings.embed()"]
        Embedding --> EmbeddedSent["Embedded Sentence"]
        EmbeddedSent --> ModelPrediction["Model.predict()"]
        ModelPrediction --> LabeledDP["Labeled DataPoint"]
    end
    
    subgraph "Component Relationships"
        DP["DataPoint"] --> S["Sentence"]
        DP --> T["Token"]
        DP --> SP["Span"]
        
        S -.-> |"contains"| T
        S -.-> |"can create"| SP
        SP -.-> |"references"| T
        
        L["Label"] -.-> |"attached to"| DP
        
        M["Model"] -.-> |"uses"| E["Embeddings"]
        M -.-> |"predicts"| L
        
        D["Dictionary"] -.-> |"used by"| M
        D -.-> |"maps"| L
    end
```

This integrated structure shows how:
1. Raw text is processed into structured `Sentence` objects containing `Token`s
2. Embeddings create vector representations of these data structures
3. Models use these representations to generate predictions
4. Predictions are attached as `Label`s to the appropriate `DataPoint`s
5. The `Dictionary` maps between string labels and indices used by models

The modular design allows components to be mixed and matched for different NLP tasks while maintaining a consistent interface and data flow.

Sources: [flair/data.py:413-936](flair/data.py:413-936), [flair/nn/model.py:29-676](flair/nn/model.py:29-676)

---

