# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_static/css/footer.css](docs/_static/css/footer.css)
- [docs/_static/css/header.css](docs/_static/css/header.css)
- [docs/_templates/darkmode-toggle.html](docs/_templates/darkmode-toggle.html)
- [docs/_templates/footer-links/linkedin.html](docs/_templates/footer-links/linkedin.html)
- [docs/_templates/footer-links/x.html](docs/_templates/footer-links/x.html)
- [docs/_templates/landing_page_styles.html](docs/_templates/landing_page_styles.html)
- [docs/conf.py](docs/conf.py)
- [flair/__init__.py](flair/__init__.py)
- [flair/splitter.py](flair/splitter.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



Flair is a lightweight yet powerful framework for state-of-the-art Natural Language Processing (NLP). Developed by Humboldt University of Berlin and contributors, it provides a simple interface for applying and training NLP models, managing text embeddings, and working with various NLP tasks.

## Purpose and Scope

This document provides a high-level overview of the Flair NLP library, explaining its key components, architecture, and basic usage patterns. It serves as an entry point for understanding how Flair works and what it offers. For more detailed information on specific components, please refer to the respective wiki pages like [Data Structures](#2.1), [Model Architecture](#2.2), and [Embeddings System](#2.3).

## What is Flair?

As described in the [README.md:13-24](), Flair is designed to be:

1. **A powerful NLP library** for applying state-of-the-art models to text data for tasks such as named entity recognition (NER), sentiment analysis, part-of-speech tagging (PoS), and more.

2. **A text embedding library** for using and combining different word and document embeddings, including Flair's contextual string embeddings and various transformers.

3. **A PyTorch-based framework** for training custom NLP models and experimenting with new approaches.

The library is built with simplicity in mind, making advanced NLP techniques accessible to both researchers and practitioners.

## Core System Architecture

Flair's architecture consists of several key components organized in a modular fashion:

```mermaid
graph TD
    subgraph "Core Data Structures"
        DP["DataPoint"] --> S["Sentence"]
        DP --> DP2["DataPair"]
        DP --> DT["DataTriple"]
        S --> T["Token"]
        S --> SP["Span"]
        S --> R["Relation"]
        D["Dictionary"]
    end

    subgraph "Embeddings System"
        TE["TokenEmbeddings"] --> WE["WordEmbeddings"]
        TE --> CE["CharacterEmbeddings"]
        TE --> FE["FlairEmbeddings"]
        TE --> TWE["TransformerWordEmbeddings"]
        TE --> SE["StackedEmbeddings"]
        DE["DocumentEmbeddings"] --> DPE["DocumentPoolEmbeddings"]
        DE --> DRE["DocumentRNNEmbeddings"]
        DE --> TDE["TransformerDocumentEmbeddings"]
    end

    subgraph "Model System"
        M["Model"] --> CL["Classifier"]
        CL --> DC["DefaultClassifier"]
        CL --> FC["FewshotClassifier"]
        DC --> ST["SequenceTagger"]
        DC --> TC["TextClassifier"]
        DC --> TR["TextRegressor"]
        DC --> RE["RelationExtractor"]
        FC --> TARS["TARSClassifier"]
        FC --> TARST["TARSTagger"]
    end

    subgraph "Training System"
        MT["ModelTrainer"] --> C["Corpus"]
        MT --> TP["TrainerPlugin"]
        C --> CC["ColumnCorpus"]
        C --> JC["JsonlCorpus"] 
        C --> MC["MultiCorpus"]
    end

    S --> TE
    S --> DE
    SE --> M
    C --> M
    D --> M
```

Sources: [README.md](), [flair/__init__.py]()

The architecture diagram shows the main components of Flair and their relationships:

1. **Core Data Structures**: These are the foundational elements that represent text and annotations.
2. **Embeddings System**: Provides vector representations for words and documents.
3. **Model System**: Contains various model types for different NLP tasks.
4. **Training System**: Handles model training and dataset management.

## From Text to Predictions: Data Flow

This diagram illustrates how raw text is processed through Flair's pipeline:

```mermaid
flowchart LR
    subgraph "Input Processing"
        Text["Raw Text"] --> Splitter["SentenceSplitter"]
        Splitter --> SentenceObj["Sentence"]
        SentenceObj --> Tokenizer["Tokenizer"]
        Tokenizer --> TokenObj["Tokens"]
    end
    
    subgraph "Feature Extraction"
        TokenObj --> Embedder["TokenEmbeddings"]
        Embedder --> EmbeddedTokens["Embedded Tokens"]
    end
    
    subgraph "Model Prediction"
        EmbeddedTokens --> ModelForward["Model.forward()"]
        ModelForward --> CRF["CRF Layer"]
        CRF --> Decoder["ViterbiDecoder"]
        Decoder --> Predictions["Predicted Labels"]
    end
    
    Predictions --> AnnotatedSentence["Labeled Sentence"]
```

Sources: [README.md:58-116](), [flair/splitter.py]()

This data flow shows how:
1. Raw text is processed into `Sentence` and `Token` objects
2. Tokens are embedded to create vector representations
3. A model processes these embeddings to make predictions
4. The predictions are attached to the original sentence/tokens

## Model Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant S as Sentence
    participant C as Classifier
    participant E as Embeddings
    participant L as LabelDictionary
    
    User->>S: create("I love Berlin.")
    User->>C: load("ner")
    User->>C: predict(sentence)
    C->>S: get_tokens()
    C->>E: embed(tokens)
    E->>S: adds embeddings
    C->>C: forward pass
    C->>L: get_label_name(prediction)
    C->>S: add_label("Berlin", "LOC")
    User->>S: print(sentence)
```

Sources: [README.md:58-83]()

## Global Configuration

Flair provides several global configuration options in [flair/__init__.py:11-72]():

```python
import flair

# Cache location for downloaded models and embeddings
flair.cache_root = "/custom/cache/path"  # Default: ~/.flair

# Device for computation (CPU or GPU)
flair.device = torch.device("cuda:1")  # Default: First GPU or CPU

# Set random seed for reproducibility
flair.set_seed(123)
```

## Basic Usage Examples

### Named Entity Recognition

```python
from flair.data import Sentence
from flair.nn import Classifier

# Create a sentence
sentence = Sentence("I love Berlin.")

# Load NER tagger and predict
tagger = Classifier.load("ner")
tagger.predict(sentence)

# Print result
print(sentence)
# Output: Sentence: "I love Berlin." → ["Berlin"/LOC]
```

Sources: [README.md:58-83]()

### Sentiment Analysis

```python
from flair.data import Sentence
from flair.nn import Classifier

# Create a sentence
sentence = Sentence("I love Berlin.")

# Load sentiment classifier and predict
classifier = Classifier.load("sentiment")
classifier.predict(sentence)

# Print result
print(sentence)
# Output: Sentence[4]: "I love Berlin." → POSITIVE (0.9983)
```

Sources: [README.md:90-116]()

## Supported NLP Tasks

Flair supports a wide range of NLP tasks:

| Task | Models | Description |
|------|--------|-------------|
| Named Entity Recognition | SequenceTagger | Identifies entities like persons, locations, organizations |
| Part-of-Speech Tagging | SequenceTagger | Assigns grammatical tags to words |
| Sentiment Analysis | TextClassifier | Determines sentiment of text (positive/negative) |
| Text Classification | TextClassifier | Categorizes text into predefined classes |
| Relation Extraction | RelationExtractor | Extracts relationships between entities |
| Zero-shot Learning | TARSClassifier | Classification without task-specific training data |
| Biomedical NLP | HunFlair models | Specialized models for biomedical text analysis |

Sources: [README.md:29-40]()

## Available Pre-trained Models

Flair ships with state-of-the-art pre-trained models for various tasks:

| Language | Task | Performance | Model Access |
|----------|------|-------------|--------------|
| English | NER (4-class) | 94.09 F1 | `Classifier.load("ner")` |
| English | Ontonotes (18-class) | 90.93 F1 | `Classifier.load("ner-ontonotes")` |
| German | NER (4-class) | 92.31 F1 | `Classifier.load("ner-german")` |
| Multi-language | Sentiment | Various | `Classifier.load("sentiment")` |

Many models are also hosted on the Hugging Face model hub.

Sources: [README.md:29-42]()

## Requirements and Installation

Flair requires Python 3.9+ and can be installed simply via pip:

```
pip install flair
```

Core dependencies include:
- PyTorch (1.13.1+)
- Transformers (4.25.0+)
- Various NLP utilities

For the complete list of dependencies, see [requirements.txt]().

## Conclusion

Flair provides a simple yet powerful framework for state-of-the-art NLP. Its modular design allows for flexibility while maintaining ease of use. Whether you're looking to apply pre-trained models or train your own, Flair offers the tools and capabilities needed for modern NLP tasks.

For more detailed information, see:
- [Data Structures](#2.1) for details on Sentence, Token, and other core classes
- [Model Architecture](#2.2) for information on model types and structures
- [Embeddings System](#2.3) for details on available embeddings
- [Dataset Handling](#2.4) for working with corpora
- For specific tasks, see the respective pages under [Main Functionalities](#3)

Sources: [README.md](), [flair/__init__.py](), [setup.py]()

---

# Page: Core Components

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

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/datasets/base.rst](docs/api/datasets/base.rst)
- [docs/api/flair.datasets.rst](docs/api/flair.datasets.rst)
- [docs/api/flair.embeddings.rst](docs/api/flair.embeddings.rst)
- [flair/data.py](flair/data.py)

</details>



## Purpose and Scope

This page documents the core data structures that form the foundation of the Flair NLP library. These data structures provide the basic building blocks for representing text, tokens, spans, and their relationships, as well as mechanisms for storing annotations and embeddings. Understanding these fundamental structures is essential for effectively using and extending the Flair library.

For information about how these data structures are used in specific NLP tasks, see [Main Functionalities](#3). For details on how embeddings are represented within these structures, see [Embeddings System](#2.3).

## Hierarchical Overview of Data Structures

```mermaid
classDiagram
    DataPoint <|-- Sentence
    DataPoint <|-- _PartOfSentence
    _PartOfSentence <|-- Token
    _PartOfSentence <|-- Span
    _PartOfSentence <|-- Relation
    
    Sentence "1" *-- "n" Token: contains
    Sentence "1" *-- "n" Span: caches
    Sentence "1" *-- "n" Relation: caches
    
    DataPoint "1" *-- "n" Label: has
    Span "1" o-- "n" Token: references
    Relation "1" o-- "2" Span: connects
    
    class DataPoint {
        +annotation_layers: dict
        +_embeddings: dict
        +_metadata: dict
        +embedding()
        +add_label()
        +get_labels()
        +clear_embeddings()
    }
    
    class Sentence {
        +tokens: list[Token]
        +text: str
        +start_position: int
        +get_spans()
        +_known_spans: dict
    }
    
    class Token {
        +form: str
        +idx: int
        +start_position: int
        +whitespace_after: int
    }
    
    class Span {
        +tokens: list[Token]
        +text: str
        +start_position: int
        +end_position: int
    }
    
    class Relation {
        +first: Span
        +second: Span
        +start_position: int
        +end_position: int
    }
    
    class Label {
        +data_point: DataPoint
        +value: str
        +score: float
        +metadata: dict
        +typename: str
    }
```

Sources: [flair/data.py:413-689](), [flair/data.py:751-793](), [flair/data.py:796-935](), [flair/data.py:938-1035](), [flair/data.py:1038-1138](), [flair/data.py:1141-1450](), [flair/data.py:310-411]()

## Data Flow from Text to Structured Representation

```mermaid
flowchart TD
    RawText["Raw Text"] --> |initialize| Sentence
    Sentence --> |tokenize| Tokens["Token Objects"]
    Tokens --> |span construction| Spans["Span Objects"]
    Spans --> |relation construction| Relations["Relation Objects"]
    
    Sentence --> |add_label| SentenceLabels["Sentence-level Labels"]
    Tokens --> |add_label| TokenLabels["Token-level Labels"]
    Spans --> |add_label| SpanLabels["Span-level Labels"]
    Relations --> |add_label| RelationLabels["Relation-level Labels"]
    
    Tokens --> |embedding| TokenEmbeddings["Token Embeddings"]
    Sentence --> |embedding| SentenceEmbedding["Sentence Embedding"]
    
    subgraph "Label Storage"
        SentenceLabels
        TokenLabels
        SpanLabels
        RelationLabels
    end
    
    subgraph "Embedding Storage"
        TokenEmbeddings
        SentenceEmbedding
    end
```

Sources: [flair/data.py:1142-1270](), [flair/data.py:432-511]()

## Core Data Structures

### DataPoint

`DataPoint` is the abstract base class for all data structures in Flair. It provides the fundamental capabilities for:

1. Storing and accessing labels through annotation layers
2. Managing embeddings
3. Storing arbitrary metadata

```mermaid
classDiagram
    class DataPoint {
        +annotation_layers: dict[str, list[Label]]
        +_embeddings: dict[str, torch.Tensor]
        +_metadata: dict[str, Any]
        +embedding() torch.Tensor
        +set_embedding(name: str, vector: torch.Tensor)
        +get_embedding(names: list[str]) torch.Tensor
        +add_label(typename: str, value: str, score: float)
        +get_labels(typename: str) list[Label]
        +add_metadata(key: str, value: Any)
        +start_position() int
        +end_position() int
        +text() str
    }
```

Key attributes and methods:
- `annotation_layers`: A dictionary mapping label types (e.g., "ner", "sentiment") to lists of `Label` objects
- `_embeddings`: A dictionary mapping embedding names to PyTorch tensors
- `_metadata`: A dictionary for storing arbitrary metadata
- `add_label()`: Adds a new label to a specific annotation layer
- `get_labels()`: Retrieves all labels for a specific annotation layer
- `set_embedding()`: Stores an embedding tensor under a given name
- `get_embedding()`: Retrieves embeddings, concatenating them if multiple names are requested

Sources: [flair/data.py:413-689]()

### Sentence

`Sentence` is a central data structure representing a text passage as a sequence of tokens. It inherits from `DataPoint` and implements additional functionality specific to sentences.

```mermaid
classDiagram
    class Sentence {
        +tokens: list[Token]
        +text: str
        +_known_spans: dict[str, Union[Span, Relation]]
        +language_code: Optional[str]
        +start_position: int
        +tokenizer: Tokenizer
        +is_document_boundary: bool
        +get_token(idx: int) Token
        +get_spans(label_type: str) list[Span]
        +to_original_text() str
        +to_tagged_string() str
        +get_relations(label_type: str) list[Relation]
    }
```

Key attributes and methods:
- `tokens`: List of `Token` objects representing the tokenized text
- `text`: The original untokenized text
- `_known_spans`: Dictionary caching all spans and relations created for this sentence
- `language_code`: Optional ISO language code (e.g., "en", "de")
- `get_token()`: Retrieves a token by its index
- `get_spans()`: Gets all spans with a specific label type
- `get_relations()`: Gets all relations with a specific label type

A `Sentence` can be created from:
1. A string (which gets tokenized)
2. A list of strings (converted to tokens)
3. A list of pre-constructed `Token` objects

Sources: [flair/data.py:1141-1450]()

### Token

`Token` represents a single word or punctuation mark within a sentence. It inherits from `_PartOfSentence` (which inherits from `DataPoint`), ensuring that labels added to tokens are also registered in the parent sentence.

```mermaid
classDiagram
    class Token {
        +form: str
        +idx: int
        +head_id: Optional[int]
        +whitespace_after: int
        +start_position: int
        +sentence: Sentence
        +tags_proba_dist: dict[str, list[Label]]
        +text() str
        +end_position() int
        +get_head() Optional[Token]
        +add_tags_proba_dist(tag_type: str, tags: list[Label])
    }
```

Key attributes and methods:
- `form`: The textual content of the token
- `idx`: The 1-based index within the sentence (-1 if not attached)
- `head_id`: Optional 1-based index of the dependency head
- `whitespace_after`: Number of spaces following this token
- `start_position`: Character offset where this token begins
- `tags_proba_dist`: Dictionary storing probability distributions over possible tags

Sources: [flair/data.py:796-935]()

### Span

`Span` represents a contiguous sequence of tokens within a sentence. It implements a caching mechanism via `__new__` to ensure that identical spans return the same object instance.

```mermaid
classDiagram
    class Span {
        +tokens: list[Token]
        +sentence: Sentence
        +text() str
        +start_position() int
        +end_position() int
        +__getitem__(idx: int) Token
        +__len__() int
    }
```

Key attributes and methods:
- `tokens`: List of `Token` objects constituting the span
- `text`: The combined text of tokens in the span (property)
- `start_position`: Character offset where the span begins (property)
- `end_position`: Character offset where the span ends (property)
- `__getitem__`: Allows indexing to access tokens within the span
- `__len__`: Returns number of tokens in the span

Spans are typically created through the `Sentence.get_spans()` method or directly with a list of `Token` objects. The caching mechanism ensures that multiple requests for the same span return the same object.

Sources: [flair/data.py:938-1035]()

### Relation

`Relation` represents a directed relationship between two spans in the same sentence. Like `Span`, it uses caching via `__new__` to ensure uniqueness.

```mermaid
classDiagram
    class Relation {
        +first: Span
        +second: Span
        +sentence: Sentence
        +text() str
        +start_position() int
        +end_position() int
    }
```

Key attributes and methods:
- `first`: The head (source) span of the relation
- `second`: The tail (target) span of the relation
- `text`: A textual representation like "head_text -> tail_text" (property)
- `start_position`: The minimum start position of the two spans (property)
- `end_position`: The maximum end position of the two spans (property)

Relations are used in relation extraction tasks to connect entity spans and label their relationships.

Sources: [flair/data.py:1038-1138]()

### Label

`Label` represents an annotation assigned to a `DataPoint` (e.g., Token, Span, Sentence). 

```mermaid
classDiagram
    class Label {
        +data_point: DataPoint
        +value: str
        +score: float
        +metadata: dict
        +typename: Optional[str]
        +set_value(value: str, score: float)
        +to_dict() dict
        +labeled_identifier() str
    }
```

Key attributes and methods:
- `data_point`: Reference to the labeled data point
- `value`: The string value of the label (e.g., "PERSON", "POSITIVE")
- `score`: Confidence score (typically 0.0 to 1.0)
- `metadata`: Dictionary for storing arbitrary additional information
- `typename`: Name of the annotation layer (e.g., "ner", "sentiment")

Labels are typically created through the `DataPoint.add_label()` or `DataPoint.set_label()` methods.

Sources: [flair/data.py:310-411]()

### Dictionary

`Dictionary` maps strings to unique integer IDs. It's used throughout Flair for representing words, tags, characters, etc.

```mermaid
classDiagram
    class Dictionary {
        +item2idx: dict[bytes, int]
        +idx2item: list[bytes]
        +add_unk: bool
        +multi_label: bool
        +span_labels: bool
        +add_item(item: str) int
        +get_idx_for_item(item: str) int
        +get_item_for_index(idx: int) str
        +has_item(item: str) bool
        +save(savefile: PathLike)
        +load_from_file(filename: Union[str, Path]) Dictionary
    }
```

Key attributes and methods:
- `item2idx`: Dictionary mapping items (as bytes) to their integer IDs
- `idx2item`: List of items (as bytes) in order of their IDs
- `add_unk`: Boolean indicating whether the dictionary handles unknown items
- `add_item()`: Adds a string item to the dictionary, returning its ID
- `get_idx_for_item()`: Gets the ID for a given string item
- `get_item_for_index()`: Gets the string item for a given ID
- `save()`: Saves the dictionary to a file
- `load_from_file()`: Loads a dictionary from a file

The `Dictionary` class provides special handling for span labels (in BIOES/BIO format) and supports special tokens like `<START>` and `<STOP>` for CRFs.

Sources: [flair/data.py:70-304]()

## Common Operations

### Creating and Manipulating a Sentence

When working with Flair, most operations start with creating a `Sentence` object:

```python
# Create from raw text (automatically tokenized)
sentence = Sentence("John visited New York last year.")

# Access tokens
for token in sentence:
    print(token.text, token.idx)

# Get specific token
token = sentence[4]  # 0-based indexing, gets "York"

# Add a sentence-level label
sentence.add_label("sentiment", "POSITIVE")
```

Sources: [flair/data.py:1141-1450]()

### Working with Spans and Named Entities

Spans are typically used for named entities or other multi-token phrases:

```python
# Create a span manually
tokens = [sentence[3], sentence[4]]  # "New York"
span = Span(tokens)

# Add an entity label
span.add_label("ner", "LOC")

# Access spans by label type
for entity in sentence.get_spans("ner"):
    print(f"Entity: {entity.text}, Type: {entity.get_label('ner').value}")
```

Sources: [flair/data.py:938-1035]()

### Working with Relations

Relations connect two spans:

```python
# Create two spans
person = Span([sentence[0]])  # "John"
location = Span([sentence[3], sentence[4]])  # "New York"

# Create a relation
relation = Relation(person, location)
relation.add_label("relation", "VISITED")
```

Sources: [flair/data.py:1038-1138]()

### Working with Embeddings

All `DataPoint` objects can store embeddings:

```python
# Store a token embedding
token = sentence[0]
token.set_embedding("word", torch.tensor([0.1, 0.2, 0.3]))

# Store a sentence embedding
sentence.set_embedding("document", torch.tensor([0.5, 0.6, 0.7, 0.8]))

# Retrieve embeddings
token_embedding = token.get_embedding()
sentence_embedding = sentence.get_embedding()

# Clear embeddings to free memory
sentence.clear_embeddings()
```

Sources: [flair/data.py:432-511]()

## Label Propagation and Storage

A key feature of Flair's data structures is how labels are propagated and stored:

```mermaid
flowchart TD
    subgraph "Sentence Object"
        SentenceAnnotation["annotation_layers: dict[str, list[Label]]"]
    end
    
    subgraph "Token/Span/Relation Objects"
        ElementAnnotation["annotation_layers: dict[str, list[Label]]"]
    end
    
    ElementAddLabel["element.add_label(type, value)"] --> |"1. Add to own layers"| ElementAnnotation
    ElementAddLabel --> |"2. Add to sentence layers"| SentenceAnnotation
    
    SentenceAccess["sentence.get_labels(type)"] --> SentenceAnnotation
    ElementAccess["element.get_labels(type)"] --> ElementAnnotation
    
    SentenceAnnotation --> |"contains labels for all elements"| AllLabels["All Labels in Document"]
    ElementAnnotation --> |"contains only own labels"| OwnLabels["Element-specific Labels"]
```

This design ensures that:
1. Each element (`Token`, `Span`, `Relation`) stores its own labels
2. The `Sentence` also maintains a complete registry of all labels in the document
3. Labels can be accessed either from individual elements or aggregated from the sentence

Sources: [flair/data.py:751-793](), [flair/data.py:543-622]()

## Caching and Object Identity

Flair uses caching mechanisms for `Span` and `Relation` objects to ensure that identical spans/relations share the same object identity:

```mermaid
flowchart TD
    CreateSpan["Create Span(tokens)"] --> CheckCache{"Exists in sentence._known_spans?"}
    CheckCache --> |"Yes"| ReturnExisting["Return existing object"]
    CheckCache --> |"No"| CreateNew["Create new object"]
    CreateNew --> StoreCache["Store in sentence._known_spans"]
    StoreCache --> ReturnNew["Return new object"]
```

This approach:
1. Prevents duplicate objects for the same spans/relations
2. Ensures that adding labels to a span affects all references to that span
3. Reduces memory usage by reusing objects

Sources: [flair/data.py:947-970](), [flair/data.py:1048-1072]()

## Conclusion

The data structures in Flair form a rich foundation for NLP tasks, providing a consistent interface for representing text and annotations at various levels of granularity. The hierarchical design with `DataPoint` as the base class ensures that core capabilities like label and embedding storage are available throughout the system, while specialized classes like `Sentence`, `Token`, `Span`, and `Relation` add domain-specific functionality.

Understanding these data structures is essential for effectively using Flair for tasks like named entity recognition, part-of-speech tagging, relation extraction, and text classification.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/__init__.py](flair/models/__init__.py)
- [flair/models/entity_linker_model.py](flair/models/entity_linker_model.py)
- [flair/models/lemmatizer_model.py](flair/models/lemmatizer_model.py)
- [flair/models/multitask_model.py](flair/models/multitask_model.py)
- [flair/models/pairwise_classification_model.py](flair/models/pairwise_classification_model.py)
- [flair/models/relation_extractor_model.py](flair/models/relation_extractor_model.py)
- [flair/models/sequence_tagger_model.py](flair/models/sequence_tagger_model.py)
- [flair/models/tars_model.py](flair/models/tars_model.py)
- [flair/models/text_classification_model.py](flair/models/text_classification_model.py)
- [flair/models/text_regression_model.py](flair/models/text_regression_model.py)
- [flair/models/word_tagger_model.py](flair/models/word_tagger_model.py)
- [flair/nn/__init__.py](flair/nn/__init__.py)
- [flair/nn/decoder.py](flair/nn/decoder.py)
- [flair/nn/model.py](flair/nn/model.py)
- [flair/trainers/plugins/functional/deepncm_trainer_plugin.py](flair/trainers/plugins/functional/deepncm_trainer_plugin.py)
- [flair/trainers/trainer.py](flair/trainers/trainer.py)
- [tests/models/test_deepncm_classifier.py](tests/models/test_deepncm_classifier.py)

</details>



This document provides a detailed explanation of the model architecture in the Flair NLP library. We cover the core hierarchy of model classes, their relationships, specific implementations for different NLP tasks, and how they interact with the training system. For information about embeddings, see [Embeddings System](#2.3), and for details on dataset handling, see [Dataset Handling](#2.4).

## Core Model Hierarchy

Flair's model architecture is built around a clean inheritance hierarchy that enables code reuse while supporting a wide range of NLP tasks. All models inherit from abstract base classes that define common interfaces for training, evaluation, and prediction.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +label_type: str
        +forward_loss()
        +evaluate()
        +save()
        +load()
        +predict()
    }
    
    class Classifier {
        <<abstract>>
        +predict()
        +evaluate()
    }
    
    class DefaultClassifier {
        +embeddings
        +label_dictionary
        +forward_loss()
        +predict()
    }
    
    Model <|-- Classifier
    Classifier <|-- DefaultClassifier
    DefaultClassifier <|-- SequenceTagger
    DefaultClassifier <|-- TextClassifier
    DefaultClassifier <|-- RelationExtractor
    DefaultClassifier <|-- SpanClassifier
    Classifier <|-- FewshotClassifier
    FewshotClassifier <|-- TARSClassifier
    FewshotClassifier <|-- TARSTagger
    DefaultClassifier <|-- TextRegressor
    DefaultClassifier <|-- TokenClassifier
    Model <|-- MultitaskModel
    Model <|-- Lemmatizer
```

Sources:
- [flair/nn/model.py:29-97](flair/nn/model.py:29-97)
- [flair/nn/model.py:347-617](flair/nn/model.py:347-617)
- [flair/models/__init__.py:1-41](flair/models/__init__.py:1-41)

### Base Model Class

The `Model` abstract base class defines the core interface that all Flair models must implement. It provides common functionality for training, evaluation, prediction, saving, and loading.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +model_card: dict
        +optimizer_state_dict: dict
        +scheduler_state_dict: dict
        +label_type: str
        +forward_loss(data_points): tuple[torch.Tensor, int]
        +evaluate(data_points, gold_label_type, ...): Result
        +save(model_file): None
        +load(model_path): Model
        +_get_state_dict(): dict
        +_init_model_with_state_dict(state, **kwargs): Model
    }
```

Key methods:
- `forward_loss()`: Computes loss for a batch of data points
- `evaluate()`: Evaluates model performance on a dataset
- `save()`: Saves model to disk
- `load()`: Loads model from disk
- `_get_state_dict()`: Returns model's state dictionary for serialization
- `_init_model_with_state_dict()`: Initializes model from a state dictionary

Sources:
- [flair/nn/model.py:29-97](flair/nn/model.py:29-97)
- [flair/nn/model.py:98-176](flair/nn/model.py:98-176)
- [flair/nn/model.py:198-288](flair/nn/model.py:198-288)

### Classifier Class

The `Classifier` class extends the base `Model` class, adding specialized functionality for classification tasks. It provides a unified evaluation method for both single and multi-label classification.

```mermaid
classDiagram
    class Classifier {
        <<abstract>>
        +evaluate(data_points, gold_label_type, ...): Result
        +predict(sentences, ...): None
    }
```

The `evaluate()` method handles:
- Computing classification metrics (precision, recall, F1-score)
- Support for both single-label and multi-label classification
- Generating detailed evaluation reports

Sources:
- [flair/nn/model.py:347-617](flair/nn/model.py:347-617)

### DefaultClassifier Class

The `DefaultClassifier` is a concrete implementation that serves as the foundation for most task-specific models. It implements the core classification functionality and defines a standard architecture for Flair models:

1. Embed input data
2. (Optional) Apply additional encoding
3. Project to label space via a linear layer
4. Apply task-specific loss function

This class performs:
- Input embedding and feature extraction
- Classification with optional multi-label support
- Probability calculation with configurable thresholds
- Loss computation

Sources:
- [flair/nn/model.py:618-858](flair/nn/model.py:618-858)

## Task-Specific Models

Flair provides specialized model implementations for various NLP tasks. Each model extends the base architecture with task-specific components.

### Sequence Tagger

The `SequenceTagger` is used for token-level sequence labeling tasks like Named Entity Recognition (NER) and Part-of-Speech (POS) tagging.

```mermaid
flowchart TD
    subgraph "SequenceTagger Architecture"
        Input["Input Tokens"] --> Embeddings["Token Embeddings"]
        Embeddings --> |"Optional Reprojection"| Projected["Projected Embeddings"]
        Projected --> |"Optional BiLSTM/GRU/RNN"| RNN["RNN Encoding"]
        RNN --> |"Linear Projection"| TagSpace["Tag Space Projection"]
        TagSpace --> |"Optional CRF"| Output["Tag Sequence"]
        
        subgraph "Decoding Options"
            CRF["Conditional Random Field"] --> ViterbiDecoder
            Linear["Linear Layer + Softmax"] --> MaxDecoder["Max Decode"]
        end
        
        subgraph "Loss Functions"
            CRFLoss["Viterbi Loss"]
            CELoss["Cross Entropy Loss"]
        end
    end
```

Key components:
- Token embeddings (word, character, transformer-based)
- Optional bidirectional RNN (LSTM/GRU)
- Linear projection to tag space
- Optional Conditional Random Field (CRF) for sequence modeling
- BIOES/BIO tagging schemes for span prediction

The sequence tagger implements two decoding strategies:
1. CRF-based decoding with Viterbi algorithm (when `use_crf=True`)
2. Standard softmax-based classification (when `use_crf=False`)

Sources:
- [flair/models/sequence_tagger_model.py:24-209](flair/models/sequence_tagger_model.py:24-209)
- [flair/models/sequence_tagger_model.py:279-357](flair/models/sequence_tagger_model.py:279-357)

### Text Classifier

The `TextClassifier` implements document-level classification for tasks like sentiment analysis, topic classification, and others.

```mermaid
flowchart TD
    subgraph "TextClassifier Architecture"
        Input["Input Text"] --> DocEmbeddings["Document Embeddings"]
        DocEmbeddings --> Linear["Linear Layer"]
        Linear --> Output["Class Probabilities"]
        
        subgraph "Loss Functions"
            CELoss["Cross Entropy Loss (Single-label)"]
            BCELoss["BCE Loss (Multi-label)"]
        end
    end
```

Key features:
- Uses document embeddings to encode the entire text
- Simple linear projection for classification
- Supports both single-label and multi-label classification
- Configurable loss weighting for imbalanced datasets

Sources:
- [flair/models/text_classification_model.py:15-140](flair/models/text_classification_model.py:15-140)

### Relation Extractor

The `RelationExtractor` is designed for extracting relationships between entities in text.

```mermaid
flowchart TD
    subgraph "RelationExtractor Architecture"
        Input["Text with Entity Spans"] --> SpanPairGeneration["Entity Pair Generation"]
        SpanPairGeneration --> |"Optional Filtering"| FilteredPairs["Filtered Entity Pairs"]
        FilteredPairs --> EmbeddingExtraction["Token Embedding Extraction"]
        EmbeddingExtraction --> |"Pooling"| RelationRepresentation["Relation Representation"]
        RelationRepresentation --> Linear["Linear Layer"]
        Linear --> Output["Relation Classification"]
    end
```

Key features:
- Extracts relation candidates from entity pairs in text
- Configurable entity pair filtering based on entity types
- Flexible pooling operations to create relation representations
- Can be trained on gold entity pairs or predicted entity pairs

Sources:
- [flair/models/relation_extractor_model.py:15-179](flair/models/relation_extractor_model.py:15-179)

### Entity Linking Models

The `SpanClassifier` model (previously called `EntityLinker`) links entity mentions to a knowledge base or predefined entity set.

```mermaid
flowchart TD
    subgraph "SpanClassifier Architecture"
        Input["Text with Entity Mentions"] --> SpanEmbedding["Span Embedding"]
        SpanEmbedding --> |"Aggregation"| AggregatedEmbedding["Aggregated Embedding"]
        AggregatedEmbedding --> |"Optional Filtering"| CandidateScoring["Candidate Scoring"]
        CandidateScoring --> Output["Entity Link Predictions"]

        subgraph "Aggregation Methods"
            FirstToken["First Token"]
            LastToken["Last Token"] 
            FirstLast["First+Last Token"]
            Average["Token Average"]
        end

        subgraph "Candidate Generation"
            PrecomputedCandidates["Dictionary Lookup"]
            DynamicCandidates["Dynamic Generation"]
        end
    end
```

Key components:
- Flexible span representation methods (first token, last token, average, first+last)
- Optional candidate filtering for efficiency
- Handles ambiguous entity mentions

Sources:
- [flair/models/entity_linker_model.py:19-250](flair/models/entity_linker_model.py:19-250)

### Zero-Shot Learning Models

Flair implements Task-Aware Representation of Sentences (TARS) for zero-shot learning capabilities through `TARSClassifier` and `TARSTagger`.

```mermaid
flowchart TD
    subgraph "TARS Architecture"
        PromptedInput["Task Prompt + Input Text"] --> TransformerEmbedding["Transformer Embedding"]
        TransformerEmbedding --> TaskClassifier["Task-specific Classification"]
        TaskClassifier --> Output["Task Predictions"]
        
        subgraph "Task Switching"
            TaskDictionaries["Task-specific Dictionaries"]
            TaskPrompts["Task-specific Prompts"]
        end
    end
```

Key features:
- Enables zero-shot learning by embedding task descriptions with input text
- Supports multiple tasks in a single model
- Can dynamically add new tasks without retraining the entire model
- Uses transformer models for effective transfer learning

Sources:
- [flair/models/tars_model.py:30-320](flair/models/tars_model.py:30-320)
- [flair/models/tars_model.py:323-420](flair/models/tars_model.py:323-420)

### Other Specialized Models

Flair includes several other specialized models for specific NLP tasks:

- `TextRegressor`: Text regression for predicting numeric values from text
- `TokenClassifier`: Token-level classification (similar to SequenceTagger but without sequence modeling)
- `Lemmatizer`: Character-sequence generation model for lemmatization
- `MultitaskModel`: Wrapper for training and using multiple models with parameter sharing

Sources:
- [flair/models/text_regression_model.py:22-256](flair/models/text_regression_model.py:22-256)
- [flair/models/word_tagger_model.py:15-100](flair/models/word_tagger_model.py:15-100)
- [flair/models/lemmatizer_model.py:17-100](flair/models/lemmatizer_model.py:17-100)
- [flair/models/multitask_model.py:18-100](flair/models/multitask_model.py:18-100)

## Decoder Architectures

Flair supports multiple decoder architectures that can be plugged into models for different classification approaches.

```mermaid
classDiagram
    class Decoder {
        <<interface>>
        +forward(embedded): Tensor
    }
    
    class LinearDecoder {
        +weight: Parameter
        +bias: Parameter
    }
    
    class PrototypicalDecoder {
        +prototype_vectors: Parameter
        +prototype_radii: Parameter
        +distance: Module
    }
    
    class DeepNCMDecoder {
        +class_prototypes: Parameter
        +class_counts: Parameter
        +encoder: Sequential
        +update_prototypes()
    }
    
    Decoder <|-- LinearDecoder
    Decoder <|-- PrototypicalDecoder
    Decoder <|-- DeepNCMDecoder
```

### Standard Linear Decoder

The default decoder used in most models is a simple linear layer that projects embeddings to the label space.

### Prototypical Decoder

The `PrototypicalDecoder` implements prototype-based classification:
- Each class is represented by a prototype vector
- Classification is based on the distance between input embedding and prototypes
- Supports various distance functions (Euclidean, cosine, hyperbolic)
- Optional prototype radius for open-set recognition

Sources:
- [flair/nn/decoder.py:21-123](flair/nn/decoder.py:21-123)

### DeepNCM Decoder

The `DeepNCMDecoder` implements Deep Nearest Class Mean (DeepNCM) classification:
- Classes are represented by centroids of observed examples
- Centroids are updated during training with various strategies
- Supports non-linear encoding of input embeddings

Sources:
- [flair/nn/decoder.py:126-200](flair/nn/decoder.py:126-200)
- [tests/models/test_deepncm_classifier.py:15-233](tests/models/test_deepncm_classifier.py:15-233)
- [flair/trainers/plugins/functional/deepncm_trainer_plugin.py:1-42](flair/trainers/plugins/functional/deepncm_trainer_plugin.py:1-42)

## Training Architecture

The `ModelTrainer` class handles the training of all Flair models with extensive customization options.

```mermaid
flowchart TD
    subgraph "Training Architecture"
        Corpus["Corpus"] --> ModelTrainer["ModelTrainer"]
        Model["Flair Model"] --> ModelTrainer
        ModelTrainer --> TrainingLoop["Training Loop"]
        
        subgraph "Training Loop"
            ForEachEpoch["For Each Epoch"]
            ForEachBatch["For Each Batch"]
            ForwardLoss["Forward Loss"]
            Backward["Backward"]
            OptimizerStep["Optimizer Step"]
            Evaluation["Evaluation"]
            ModelCheckpoint["Model Checkpoint"]
        end
        
        subgraph "Plugin System"
            BeforeEpoch["before_training_epoch"]
            AfterEpoch["after_training_epoch"]
            BeforeBatch["before_training_batch"]
            AfterBatch["after_training_batch"]
            AfterEval["after_evaluation"]
        end
        
        TrainingLoop --> TrainedModel["Trained Model"]
    end
```

Key components:
- High-level interface for training and fine-tuning models
- Flexible optimization configuration
- Extensible plugin system for customizing the training process
- Automatic evaluation and checkpointing
- Learning rate scheduling and early stopping

The trainer offers several training methods:
- `train()`: Standard training with annealing for non-transformer models
- `fine_tune()`: Specialized training for transformer-based models with warm-up
- `train_custom()`: Fully customizable training loop

Sources:
- [flair/trainers/trainer.py:44-100](flair/trainers/trainer.py:44-100)
- [flair/trainers/trainer.py:148-225](flair/trainers/trainer.py:148-225)
- [flair/trainers/trainer.py:227-322](flair/trainers/trainer.py:227-322)
- [flair/trainers/trainer.py:323-450](flair/trainers/trainer.py:323-450)

## Model Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Embeddings
    participant ModelTrainer
    participant Storage
    
    User->>Model: Create model instance
    Model->>Embeddings: Initialize embeddings
    User->>ModelTrainer: Initialize with model & corpus
    
    User->>ModelTrainer: train() or fine_tune()
    loop Training
        ModelTrainer->>Model: forward_loss()
        Model->>ModelTrainer: Return loss
        ModelTrainer->>Model: Optimize
        
        ModelTrainer->>Model: evaluate()
        Model->>ModelTrainer: Return metrics
        
        alt Best model so far
            ModelTrainer->>Storage: Save checkpoint
        end
    end
    
    ModelTrainer->>User: Return trained model
    
    User->>Model: predict(sentences)
    Model->>User: Return annotated sentences
    
    User->>Storage: model.save(path)
    User->>Model: Model.load(path)
```

This diagram illustrates the typical lifecycle of a Flair model, from creation through training to inference and serialization.

Sources:
- [flair/nn/model.py:163-196](flair/nn/model.py:163-196)
- [flair/nn/model.py:198-288](flair/nn/model.py:198-288)
- [flair/trainers/trainer.py:599-650](flair/trainers/trainer.py:599-650)

## Code to Model Connection

The following diagram connects natural language concepts to the actual code entities in Flair, helping users locate relevant components for specific NLP tasks:

```mermaid
flowchart TD
    subgraph "NLP Tasks"
        NER["Named Entity Recognition"]
        POS["Part-of-Speech Tagging"]
        SA["Sentiment Analysis"]
        RE["Relation Extraction"]
        EL["Entity Linking"]
        ZSL["Zero-shot Learning"]
    end
    
    subgraph "Flair Model Classes"
        SeqTagger["SequenceTagger"]
        TxtClassifier["TextClassifier"]
        RelExtractor["RelationExtractor"]
        SpanCls["SpanClassifier"]
        TARS["TARSClassifier/TARSTagger"]
    end
    
    NER --> SeqTagger
    POS --> SeqTagger
    SA --> TxtClassifier
    RE --> RelExtractor
    EL --> SpanCls
    ZSL --> TARS
    
    SeqTagger -.-> |"flair/models/sequence_tagger_model.py"| SeqTaggerFile["SequenceTagger class"]
    TxtClassifier -.-> |"flair/models/text_classification_model.py"| TxtClassFile["TextClassifier class"]
    RelExtractor -.-> |"flair/models/relation_extractor_model.py"| RelExtFile["RelationExtractor class"]
    SpanCls -.-> |"flair/models/entity_linker_model.py"| SpanClsFile["SpanClassifier class"]
    TARS -.-> |"flair/models/tars_model.py"| TARSFile["TARS classes"]
```

This provides a direct mapping between common NLP tasks and the corresponding model classes and files in the Flair codebase.

Sources:
- [flair/models/__init__.py:1-41](flair/models/__init__.py:1-41)

---

# Page: Embeddings System

# Embeddings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/embeddings/__init__.py](flair/embeddings/__init__.py)
- [flair/embeddings/base.py](flair/embeddings/base.py)
- [flair/embeddings/document.py](flair/embeddings/document.py)
- [flair/embeddings/image.py](flair/embeddings/image.py)
- [flair/embeddings/legacy.py](flair/embeddings/legacy.py)
- [flair/embeddings/token.py](flair/embeddings/token.py)
- [flair/models/language_model.py](flair/models/language_model.py)
- [flair/optim.py](flair/optim.py)
- [flair/trainers/language_model_trainer.py](flair/trainers/language_model_trainer.py)
- [flair/training_utils.py](flair/training_utils.py)
- [flair/visual/training_curves.py](flair/visual/training_curves.py)
- [tests/test_language_model.py](tests/test_language_model.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Embeddings System in Flair provides a flexible framework for creating and using various types of embeddings to represent tokens and documents in natural language processing tasks. This page describes the architecture of the embedding system, the types of embeddings available, and how they can be combined and used in Flair.

For information about specific NLP tasks that use these embeddings, such as Sequence Tagging, see [Sequence Tagging](3.1) or [Text Classification](3.2). For dataset handling that works with these embeddings, see [Dataset Handling](2.4).

## Embedding System Architecture

The embedding system in Flair follows a hierarchical design with clear abstractions that allow for easy extension and combining of different embedding types.

### Embedding Base Classes

```mermaid
classDiagram
    class Embeddings {
        <<abstract>>
        +name: str
        +static_embeddings: bool
        +embedding_length(): int
        +embedding_type(): str
        +embed()
        +_add_embeddings_internal()
        +get_names(): List[str]
    }
    
    class TokenEmbeddings {
        <<abstract>>
        +embedding_type = "word-level"
        +_everything_embedded()
    }
    
    class DocumentEmbeddings {
        <<abstract>>
        +embedding_type = "sentence-level"
    }
    
    Embeddings <|-- TokenEmbeddings
    Embeddings <|-- DocumentEmbeddings
```

At the core of the embedding system are three abstract base classes that define the embedding interface:

- **`Embeddings`** (abstract base class): Provides the interface for all embedding types
- **`TokenEmbeddings`**: Base class for all word/token-level embeddings
- **`DocumentEmbeddings`**: Base class for all sentence/document-level embeddings

Sources: [flair/embeddings/base.py:16-230](). These base classes define the fundamental contract that all embedding implementations must follow, including the ability to embed sentences and provide metadata like embedding length.

### Registration System

Flair uses a registration system for embeddings, allowing them to be loaded dynamically by name:

```mermaid
flowchart LR
    A["register_embeddings
    decorator"] --> B["EMBEDDING_CLASSES
    registry"]
    B --> C["load_embeddings()
    function"]
    C --> D["EmbeddingClass.load_embedding()"]
```

The `register_embeddings` decorator is used to register embedding classes in a global registry, enabling serialization and deserialization of embedding objects.

Sources: [flair/embeddings/base.py:207-229]()

## Token Embeddings

Token embeddings represent words or sub-word units and are the foundation of many NLP tasks.

### Types of Token Embeddings

```mermaid
classDiagram
    class TokenEmbeddings {
        <<abstract>>
    }
    
    class WordEmbeddings {
        +embedding_length: int
        +vocab: dict
        +fine_tune: bool
        +static_embeddings: bool
    }
    
    class CharacterEmbeddings {
        +char_dictionary: Dictionary
        +char_embedding_dim: int
        +hidden_size_char: int
    }
    
    class FlairEmbeddings {
        +lm: LanguageModel
        +fine_tune: bool
        +static_embeddings: bool
        +is_forward_lm: bool
    }
    
    class TransformerWordEmbeddings {
        +model: str
        +layers: str
        +fine_tune: bool
    }
    
    class StackedEmbeddings {
        +embeddings: List[TokenEmbeddings]
    }
    
    TokenEmbeddings <|-- WordEmbeddings
    TokenEmbeddings <|-- CharacterEmbeddings
    TokenEmbeddings <|-- FlairEmbeddings
    TokenEmbeddings <|-- TransformerWordEmbeddings
    TokenEmbeddings <|-- StackedEmbeddings
```

Flair provides several token embedding implementations:

1. **`WordEmbeddings`**: Classic static word embeddings such as GloVe, FastText, etc.
2. **`CharacterEmbeddings`**: Character-level embeddings using bi-directional LSTMs
3. **`FlairEmbeddings`**: Contextual string embeddings using character-level language models
4. **`TransformerWordEmbeddings`**: Embeddings from transformer models like BERT, RoBERTa, etc.
5. **`StackedEmbeddings`**: Combines multiple embedding types

Sources: [flair/embeddings/token.py:28-554]()

### WordEmbeddings

`WordEmbeddings` represent tokens using pre-trained vector spaces:

```python
from flair.embeddings import WordEmbeddings

# Load pre-trained English GloVe embeddings
glove_embeddings = WordEmbeddings('glove')

# Or language-specific embeddings
german_embeddings = WordEmbeddings('de')

# Custom embeddings from local path
custom_embeddings = WordEmbeddings('/path/to/embeddings/file.gensim')
```

The class handles various embedding formats and provides built-in support for popular embeddings like GloVe, FastText for multiple languages, and domain-specific embeddings like PubMed.

Sources: [flair/embeddings/token.py:139-434]()

### CharacterEmbeddings

`CharacterEmbeddings` use character-level information to represent words:

```python
from flair.embeddings import CharacterEmbeddings

# Initialize with default parameters
char_embeddings = CharacterEmbeddings()

# With custom parameters
char_embeddings = CharacterEmbeddings(
    char_embedding_dim=25,
    hidden_size_char=25
)
```

These embeddings are useful for capturing morphological features and handling out-of-vocabulary words.

Sources: [flair/embeddings/token.py:437-549]()

### FlairEmbeddings

`FlairEmbeddings` are contextual string embeddings that leverage pre-trained character-level language models:

```python
from flair.embeddings import FlairEmbeddings

# Forward language model for English
flair_forward = FlairEmbeddings('news-forward')

# Backward language model for English
flair_backward = FlairEmbeddings('news-backward')

# Language-specific embeddings
german_forward = FlairEmbeddings('german-forward')
```

These embeddings capture context in both directions and are effective for many sequence labeling tasks.

Sources: [flair/embeddings/token.py:553-731](), [flair/models/language_model.py:14-470]()

### TransformerWordEmbeddings

`TransformerWordEmbeddings` leverage transformer models from the Hugging Face library:

```python
from flair.embeddings import TransformerWordEmbeddings

# BERT embeddings
bert_embeddings = TransformerWordEmbeddings('bert-base-uncased')

# RoBERTa embeddings
roberta_embeddings = TransformerWordEmbeddings('roberta-base')
```

These provide state-of-the-art performance for many NLP tasks by leveraging transformer architecture.

Sources: [flair/embeddings/token.py:28-60]()

## Document Embeddings

Document embeddings represent entire sentences or documents rather than individual tokens.

### Types of Document Embeddings

```mermaid
classDiagram
    class DocumentEmbeddings {
        <<abstract>>
    }
    
    class DocumentPoolEmbeddings {
        +embeddings: StackedEmbeddings
        +pooling: str
        +fine_tune_mode: str
    }
    
    class DocumentRNNEmbeddings {
        +embeddings: StackedEmbeddings
        +hidden_size: int
        +rnn_type: str
        +bidirectional: bool
    }
    
    class TransformerDocumentEmbeddings {
        +model: str
        +fine_tune: bool
    }
    
    class DocumentLMEmbeddings {
        +embeddings: List[FlairEmbeddings]
    }
    
    class DocumentTFIDFEmbeddings {
        +vectorizer: TfidfVectorizer
    }
    
    DocumentEmbeddings <|-- DocumentPoolEmbeddings
    DocumentEmbeddings <|-- DocumentRNNEmbeddings
    DocumentEmbeddings <|-- TransformerDocumentEmbeddings
    DocumentEmbeddings <|-- DocumentLMEmbeddings
    DocumentEmbeddings <|-- DocumentTFIDFEmbeddings
```

Flair's document embedding implementations include:

1. **`DocumentPoolEmbeddings`**: Aggregates token embeddings using pooling operations
2. **`DocumentRNNEmbeddings`**: Uses recurrent neural networks over token embeddings
3. **`TransformerDocumentEmbeddings`**: Document embeddings from transformer models
4. **`DocumentLMEmbeddings`**: Uses language model embeddings
5. **`DocumentTFIDFEmbeddings`**: Classic TF-IDF document representations
6. **`DocumentCNNEmbeddings`**: Uses convolutional neural networks over tokens
7. **`SentenceTransformerDocumentEmbeddings`**: Uses SentenceTransformers library

Sources: [flair/embeddings/document.py:26-601]()

### DocumentPoolEmbeddings

`DocumentPoolEmbeddings` creates document embeddings by pooling token embeddings:

```python
from flair.embeddings import WordEmbeddings, DocumentPoolEmbeddings

# Create token embeddings
word_embeddings = WordEmbeddings('glove')

# Create a document embedding using mean pooling
document_embeddings = DocumentPoolEmbeddings([word_embeddings], 
                                            pooling='mean')

# Other pooling options: 'max', 'min'
max_pooled = DocumentPoolEmbeddings([word_embeddings], pooling='max')
```

This is a simple but effective way to create document representations from token embeddings.

Sources: [flair/embeddings/document.py:66-165]()

### DocumentRNNEmbeddings

`DocumentRNNEmbeddings` uses recurrent neural networks to create document representations:

```python
from flair.embeddings import WordEmbeddings, DocumentRNNEmbeddings

# Create token embeddings
word_embeddings = WordEmbeddings('glove')

# Create document embeddings using GRU (default)
doc_rnn_embeddings = DocumentRNNEmbeddings([word_embeddings], 
                                          hidden_size=128,
                                          bidirectional=True)

# Using LSTM
doc_lstm_embeddings = DocumentRNNEmbeddings([word_embeddings], 
                                           hidden_size=128, 
                                           rnn_type='LSTM')
```

These embeddings capture sequential information in the document.

Sources: [flair/embeddings/document.py:232-482]()

### TransformerDocumentEmbeddings

`TransformerDocumentEmbeddings` leverages transformer models for document representation:

```python
from flair.embeddings import TransformerDocumentEmbeddings

# BERT for document classification
bert_doc_embeddings = TransformerDocumentEmbeddings('bert-base-uncased')

# RoBERTa for document classification
roberta_doc_embeddings = TransformerDocumentEmbeddings('roberta-base')
```

These embeddings are particularly powerful for document classification tasks.

Sources: [flair/embeddings/document.py:26-63]()

## Stacked Embeddings

Flair allows combining multiple embeddings to create richer representations:

```mermaid
flowchart TD
    subgraph "StackedEmbeddings"
        A["Input Sentence"] --> B["WordEmbeddings"]
        A --> C["CharacterEmbeddings"]
        A --> D["FlairEmbeddings"]
        B --> E["Concatenation"]
        C --> E
        D --> E
        E --> F["Final Embedding Vector"]
    end
```

The `StackedEmbeddings` class enables concatenation of different embedding types:

```python
from flair.embeddings import WordEmbeddings, CharacterEmbeddings, FlairEmbeddings, StackedEmbeddings

# Create individual embeddings
word_embeddings = WordEmbeddings('glove')
char_embeddings = CharacterEmbeddings()
flair_forward = FlairEmbeddings('news-forward')
flair_backward = FlairEmbeddings('news-backward')

# Combine them using StackedEmbeddings
stacked_embeddings = StackedEmbeddings([
    word_embeddings,
    char_embeddings,
    flair_forward,
    flair_backward
])
```

The resulting embedding vector is the concatenation of all individual embeddings, allowing models to leverage different types of information.

Sources: [flair/embeddings/token.py:63-127]()

## Language Models for Embeddings

Flair includes a system for training and using character-level language models, which are the basis for `FlairEmbeddings`.

### Language Model Architecture

```mermaid
classDiagram
    class LanguageModel {
        +dictionary: Dictionary
        +is_forward_lm: bool
        +hidden_size: int
        +nlayers: int
        +embedding_size: int
        +dropout: float
        +encoder: Embedding
        +rnn: RNN
        +decoder: Linear
        +forward()
        +get_representation()
        +generate_text()
        +calculate_perplexity()
    }
    
    class Dictionary {
        +idx2item: List
        +item2idx: Dict
        +add_item()
        +get_idx_for_item()
    }
    
    class FlairEmbeddings {
        +lm: LanguageModel
        +is_forward_lm: bool
        +fine_tune: bool
    }
    
    LanguageModel --> Dictionary: uses
    FlairEmbeddings --> LanguageModel: contains
```

The `LanguageModel` class provides functionality for character-level language modeling:

- Forward and backward language models
- Character-level RNN architecture
- Text generation capabilities
- Perplexity calculation

Sources: [flair/models/language_model.py:14-470]()

### Training Language Models

Flair provides a complete system for training custom language models:

```mermaid
flowchart TD
    A["Text Corpus"] --> B["TextCorpus"]
    B --> C["LanguageModelTrainer"]
    D["LanguageModel"] --> C
    C --> E["Trained Language Model"]
    E --> F["FlairEmbeddings"]
```

The training process involves:

1. Preparing a text corpus
2. Creating a `TextCorpus` object
3. Initializing a `LanguageModel`
4. Using `LanguageModelTrainer` to train the model
5. Using the trained model with `FlairEmbeddings`

Sources: [flair/trainers/language_model_trainer.py:154-459]()

Example code for training a custom language model:

```python
from flair.data import Dictionary
from flair.models import LanguageModel
from flair.trainers.language_model_trainer import LanguageModelTrainer, TextCorpus

# Create a dictionary
dictionary = Dictionary.load('chars')

# Initialize a language model
language_model = LanguageModel(dictionary, 
                              is_forward_lm=True, 
                              hidden_size=1024, 
                              nlayers=1)

# Create a corpus
corpus = TextCorpus('/path/to/corpus', 
                   dictionary, 
                   language_model.is_forward_lm)

# Train the model
trainer = LanguageModelTrainer(language_model, corpus)
trainer.train('/output/path', 
             sequence_length=250, 
             mini_batch_size=100, 
             max_epochs=10)
```

After training, the language model can be used to create `FlairEmbeddings`:

```python
from flair.embeddings import FlairEmbeddings

custom_embeddings = FlairEmbeddings('/output/path/best-lm.pt')
```

Sources: [flair/trainers/language_model_trainer.py:154-394](), [tests/test_language_model.py:9-40]()

## Using Embeddings

The primary way to use embeddings in Flair is by embedding `Sentence` objects:

```mermaid
sequenceDiagram
    participant User
    participant Sentence
    participant Embeddings
    participant TokenEmbed as TokenEmbeddings
    participant DocEmbed as DocumentEmbeddings
    
    User->>Sentence: create Sentence
    User->>Embeddings: create Embeddings
    User->>Embeddings: embed(sentence)
    Embeddings->>TokenEmbed: _add_embeddings_internal(sentence)
    TokenEmbed->>Sentence: token.set_embedding()
    
    User->>Embeddings: create DocumentEmbeddings
    User->>Embeddings: embed(sentence)
    Embeddings->>DocEmbed: _add_embeddings_internal(sentence)
    DocEmbed->>Sentence: sentence.set_embedding()
```

Example usage:

```python
from flair.data import Sentence
from flair.embeddings import WordEmbeddings, DocumentPoolEmbeddings

# Create a sentence
sentence = Sentence("This is a sample sentence.")

# Create token embeddings
word_embeddings = WordEmbeddings('glove')

# Embed tokens
word_embeddings.embed(sentence)

# Access token embeddings
for token in sentence:
    embedding = token.get_embedding()
    # Use embedding vector...

# Create document embeddings
doc_embeddings = DocumentPoolEmbeddings([word_embeddings])

# Embed document
doc_embeddings.embed(sentence)

# Access document embedding
doc_embedding = sentence.get_embedding()
# Use document embedding vector...
```

The embeddings are stored within the `Sentence` object, attached either to individual tokens (for `TokenEmbeddings`) or to the sentence itself (for `DocumentEmbeddings`).

Sources: [flair/embeddings/base.py:41-53](), [flair/embeddings/document.py:117-148]()

## Embedding Storage and Management

Flair provides utilities for managing embeddings in memory:

```mermaid
flowchart LR
    A["Sentence with Embeddings"] --> B["store_embeddings()"]
    B -->|"storage_mode='cpu'"| C["CPU Memory"]
    B -->|"storage_mode='gpu'"| D["GPU Memory"]
    B -->|"storage_mode='none'"| E["Delete Embeddings"]
```

The `store_embeddings` function manages where embeddings are stored:

```python
from flair.data import Sentence
from flair.embeddings import WordEmbeddings
from flair.training_utils import store_embeddings

# Create and embed sentences
sentences = [Sentence("Example sentence.") for _ in range(100)]
embeddings = WordEmbeddings('glove')
embeddings.embed(sentences)

# Store embeddings in CPU memory (useful during training on GPU)
store_embeddings(sentences, storage_mode='cpu')

# Delete embeddings to save memory
store_embeddings(sentences, storage_mode='none')
```

This is particularly useful for managing memory during training with large datasets.

Sources: [flair/training_utils.py:379-432]()

## Summary

The Embeddings System in Flair provides a comprehensive framework for working with various types of embeddings:

1. **Base Classes**: `Embeddings`, `TokenEmbeddings`, and `DocumentEmbeddings` provide the abstraction layer
2. **Token Embeddings**: Multiple options from static word vectors to contextual embeddings
3. **Document Embeddings**: Various strategies for representing entire documents
4. **Stacked Embeddings**: The ability to combine different embedding types
5. **Language Models**: Support for training and using custom language models for embeddings

This flexible architecture allows for creating state-of-the-art NLP models by leveraging different types of embeddings for different tasks.

---

# Page: Dataset Handling

# Dataset Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/datasets/base.rst](docs/api/datasets/base.rst)
- [docs/api/flair.datasets.rst](docs/api/flair.datasets.rst)
- [docs/api/flair.embeddings.rst](docs/api/flair.embeddings.rst)
- [flair/datasets/__init__.py](flair/datasets/__init__.py)
- [flair/datasets/base.py](flair/datasets/base.py)
- [flair/datasets/document_classification.py](flair/datasets/document_classification.py)
- [flair/datasets/entity_linking.py](flair/datasets/entity_linking.py)
- [flair/datasets/sequence_labeling.py](flair/datasets/sequence_labeling.py)
- [flair/datasets/text_text.py](flair/datasets/text_text.py)
- [flair/datasets/treebanks.py](flair/datasets/treebanks.py)
- [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md](resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md)
- [resources/docs/TUTORIAL_EMBEDDINGS_OVERVIEW.md](resources/docs/TUTORIAL_EMBEDDINGS_OVERVIEW.md)
- [resources/docs/embeddings/ONE_HOT_EMBEDDINGS.md](resources/docs/embeddings/ONE_HOT_EMBEDDINGS.md)

</details>



This page documents how datasets are managed and processed in the Flair library. It covers the core abstractions for datasets, corpus objects, various dataset types, and how to load and manipulate different kinds of datasets.

For information about embeddings used with these datasets, see [Embeddings System](#2.3).

## Core Dataset Abstractions

Flair provides a layered approach to dataset handling with several key abstractions:

```mermaid
classDiagram
    class FlairDataset {
        <<abstract>>
        +is_in_memory()
        +__len__()
        +__getitem__()
    }
    
    class FlairDatapointDataset~DT~ {
        +datapoints: List[DT]
        +is_in_memory()
        +__len__()
        +__getitem__()
    }
    
    class StringDataset {
        +texts: List[str]
        +use_tokenizer
        +__getitem__()
    }
    
    class ColumnDataset {
        +column_name_map
        +word_level_tag_columns
        +span_level_tag_columns
        +in_memory
        +sentences/sentences_raw/indices
    }
    
    class JsonlDataset {
        +path_to_jsonl_file
        +text_column_name
        +label_column_name
        +sentences
    }
    
    class ClassificationDataset {
        +label_prefix
        +memory_mode
        +truncate_to_max_tokens
        +sentences/lines/indices
    }
    
    class DataPairDataset {
        +first_elements
        +second_elements
        +labels
        +in_memory
    }
    
    FlairDataset <|-- FlairDatapointDataset
    FlairDataset <|-- StringDataset
    FlairDataset <|-- ColumnDataset
    FlairDataset <|-- JsonlDataset
    FlairDataset <|-- ClassificationDataset
    FlairDataset <|-- DataPairDataset
```

The base `FlairDataset` class is the common interface that all dataset implementations follow, providing methods to access individual examples and information about storage modes.

Sources: [flair/datasets/base.py:41-229](). [flair/datasets/sequence_labeling.py:187-311](), [flair/datasets/sequence_labeling.py:475-873](), [flair/datasets/document_classification.py:123-303](), [flair/datasets/text_text.py:128-206]()

## Corpus System

The Corpus classes gather and manage train, development, and test splits of data:

```mermaid
classDiagram
    class Corpus {
        +train: Dataset
        +dev: Dataset
        +test: Dataset
        +name: str
        +get_all_sentences()
        +make_vocab_dictionary()
        +obtain_statistics()
    }
    
    class MultiCorpus {
        +corpora: List[Corpus]
        +train: ConcatDataset
        +dev: ConcatDataset
        +test: ConcatDataset
    }
    
    class ColumnCorpus {
        +column_format: Dict
        +train_files
        +dev_files
        +test_files
    }
    
    class JsonlCorpus {
        +train_file
        +test_file
        +dev_file
        +autofind_splits
    }
    
    class ClassificationCorpus {
        +label_type
        +truncate_to_max_tokens
        +truncate_to_max_chars
    }
    
    Corpus <|-- MultiCorpus
    Corpus <|-- ColumnCorpus
    Corpus <|-- JsonlCorpus
    Corpus <|-- ClassificationCorpus
    ColumnCorpus <|-- ONTONOTES
    JsonlCorpus <|-- NER_ENGLISH_WIKIGOLD
    ClassificationCorpus <|-- IMDB
```

The `Corpus` class is central to dataset handling in Flair, providing unified access to dataset splits and corpus-wide operations.

Sources: [flair/datasets/sequence_labeling.py:41-134](), [flair/datasets/sequence_labeling.py:313-429](), [flair/datasets/sequence_labeling.py:431-472](), [flair/datasets/document_classification.py:25-121]()

## Dataset Loading Process

This diagram illustrates the typical process of loading datasets in Flair:

```mermaid
flowchart TD
    A["User Specifies Data Source"] --> B["find_train_dev_test_files()"]
    B --> C{"Files Found?"}
    C -- "Yes" --> D["Load Files into Datasets"]
    C -- "No" --> E["Use autofind_splits to search"]
    E --> F{"Files Found?"}
    F -- "Yes" --> D
    F -- "No" --> G["Handle Missing Splits\n(sample or None)"]
    G --> H["Create Corpus Object"]
    D --> H
    H --> I["Access train/dev/test\nFor Model Training"]
    
    subgraph "Loading Individual Datasets"
        D -- "Column Format" --> J["ColumnDataset"]
        D -- "JSONL Format" --> K["JsonlDataset"]
        D -- "Classification Format" --> L["ClassificationDataset"]
        D -- "Pair Data Format" --> M["DataPairDataset"]
    end
```

The dataset loading process typically starts with file path resolution, followed by file reading and parsing into appropriate dataset objects, and finally construction of a corpus.

Sources: [flair/datasets/base.py:234-276](), [flair/datasets/sequence_labeling.py:169-184](), [flair/datasets/sequence_labeling.py:169-184]()

## Memory Management Modes

Flair supports three memory management modes for datasets:

```mermaid
flowchart TD
    A["Dataset Memory Modes"] --> B["in_memory=True\n(Full Memory Mode)"]
    A --> C["in_memory=\"partial\"\n(Partial Memory Mode)"]
    A --> D["in_memory=False\n(Disk Mode)"]
    
    B --> E["Stores complete Sentence objects\nFastest but uses most memory"]
    C --> F["Stores raw text strings\nCreates Sentence objects on demand"]
    D --> G["Stores only file positions\nReads from disk on demand"]
    
    E --> H["self.sentences = [...]"]
    F --> I["self.lines = [...]"]
    G --> J["self.indices = [...]"]
    
    H --> K["Return cached Sentence"]
    I --> L["Parse line into Sentence"]
    J --> M["Seek to position and read"]
```

These memory modes allow Flair to handle datasets of different sizes efficiently, trading off between speed and memory usage.

Sources: [flair/datasets/sequence_labeling.py:530-613](), [flair/datasets/document_classification.py:171-243]()

## Main Dataset Types

### Column-based Datasets

Column-based datasets are commonly used for sequence labeling tasks like named entity recognition or part-of-speech tagging. The data is organized in columns with tokens in rows:

```
Paul    B-PER
Newman  I-PER
is      O
a       O
great   O
actor   O
.       O

Marlon  B-PER  
Brando  I-PER
was     O
another O
great   O
actor   O
.       O
```

```python
# Loading a column corpus
corpus = ColumnCorpus(
    data_folder='path/to/conll_data',
    column_format={0: 'text', 1: 'ner'},
    train_file='train.txt',
    test_file='test.txt', 
    dev_file='dev.txt'
)
```

The `ColumnCorpus` and `ColumnDataset` classes provide comprehensive handling for CoNLL-like formats, automatically detecting word-level and span-level tag columns.

Sources: [flair/datasets/sequence_labeling.py:313-429](), [flair/datasets/sequence_labeling.py:475-873]()

### JSONL Datasets

JSONL datasets store one JSON object per line, useful for complex annotation structures:

```json
{"data": "Paul Newman is a great actor.", "label": [[0, 11, "PER"]]}
{"data": "Marlon Brando was another great actor.", "label": [[0, 13, "PER"]]}
```

```python
# Loading a JSONL corpus
corpus = JsonlCorpus(
    data_folder='path/to/jsonl_data',
    train_file='train.jsonl',
    test_file='test.jsonl',
    dev_file='dev.jsonl'
)
```

The `JsonlCorpus` and `JsonlDataset` classes handle JSONL-formatted data, extracting spans and their labels.

Sources: [flair/datasets/sequence_labeling.py:41-134](), [flair/datasets/sequence_labeling.py:136-184](), [flair/datasets/sequence_labeling.py:187-311]()

### Classification Datasets

Classification datasets follow a format where each line contains one or more labels followed by the text:

```
__label__POSITIVE This movie was fantastic!
__label__NEGATIVE I hated every minute of it.
__label__POSITIVE __label__INSPIRING An uplifting story that everyone should see.
```

```python
# Loading a classification corpus
corpus = ClassificationCorpus(
    data_folder='path/to/classification_data',
    label_type='sentiment',
    train_file='train.txt',
    test_file='test.txt',
    dev_file='dev.txt'
)
```

The `ClassificationCorpus` and `ClassificationDataset` classes handle text classification data efficiently.

Sources: [flair/datasets/document_classification.py:25-121](), [flair/datasets/document_classification.py:123-303]()

### Data Pair Datasets

Data pair datasets are used for tasks involving sentence pairs, such as textual entailment or paraphrase detection:

```
This film is incredible	The movie was great	PARAPHRASE
He went home	She attended the meeting	NOT_PARAPHRASE
```

```python
# Loading a data pair corpus
corpus = DataPairCorpus(
    data_folder='path/to/pair_data',
    columns=[0, 1, 2],  # First sentence, second sentence, label
    train_file='train.tsv',
    test_file='test.tsv',
    dev_file='dev.tsv'
)
```

The `DataPairCorpus` and `DataPairDataset` classes handle paired text data for relationship modeling tasks.

Sources: [flair/datasets/text_text.py:209-320](), [flair/datasets/text_text.py:323-553]()

## Pre-defined Datasets

Flair comes with a wide range of pre-defined datasets across various NLP tasks:

| Task Type | Example Datasets | Description |
|-----------|------------------|-------------|
| Named Entity Recognition | `CONLL_03`, `WNUT_17`, `ONTONOTES` | Standard benchmarks for NER |
| Part-of-Speech Tagging | `UD_ENGLISH`, `UD_GERMAN` | Universal Dependencies treebanks |
| Text Classification | `IMDB`, `AMAZON_REVIEWS`, `TREC_6` | Sentiment and topic classification |
| Biomedical NER | `NCBI_DISEASE`, `BC2GM`, `JNLPBA` | Domain-specific biomedical NER |
| Entity Linking | `ZELDA`, `NEL_ENGLISH_AIDA` | Entity disambiguation datasets |
| Relation Extraction | `RE_ENGLISH_TACRED`, `RE_ENGLISH_CONLL04` | Relationship identification datasets |

These pre-defined datasets can be imported directly and used without manual corpus setup:

```python
from flair.datasets import CONLL_03
corpus = CONLL_03()
```

Sources: [flair/datasets/__init__.py:1-610]()

## Dataset Handling for Training

When training models, datasets are typically loaded into a `Corpus` object and then passed to a `ModelTrainer`:

```mermaid
sequenceDiagram
    participant User
    participant Corpus
    participant Dataset
    participant ModelTrainer
    participant Model
    
    User->>Corpus: Load corpus
    Corpus->>Dataset: Create train/dev/test datasets
    Dataset->>Dataset: Load and parse data files
    User->>ModelTrainer: Create trainer with corpus
    
    loop Training Loop
        ModelTrainer->>Corpus: Get training data
        Corpus->>Dataset: Get training examples
        Dataset->>ModelTrainer: Return batch of Sentences
        ModelTrainer->>Model: Forward pass
        Model->>ModelTrainer: Return loss
        ModelTrainer->>Model: Update parameters
    end
    
    ModelTrainer->>Corpus: Get test data
    Corpus->>Dataset: Get test examples
    Dataset->>ModelTrainer: Return evaluation sentences
    ModelTrainer->>Model: Evaluate
    Model->>User: Return final model
```

This workflow shows how datasets feed into the model training process in Flair.

Sources: [flair/datasets/sequence_labeling.py:41-134](), [flair/datasets/document_classification.py:25-121]()

## Creating Custom Datasets

For custom dataset formats, you can extend the `FlairDataset` class:

```python
class MyCustomDataset(FlairDataset):
    def __init__(self, data_path, in_memory=True):
        self.data_path = data_path
        self.in_memory = in_memory
        
        if self.in_memory:
            self.sentences = [self._parse_line(line) for line in open(data_path)]
        else:
            self.indices = [i for i, _ in enumerate(open(data_path))]
    
    def _parse_line(self, line):
        # Custom parsing logic here
        return sentence
    
    def is_in_memory(self):
        return self.in_memory
    
    def __len__(self):
        return len(self.sentences if self.in_memory else self.indices)
    
    def __getitem__(self, index):
        if self.in_memory:
            return self.sentences[index]
        else:
            with open(self.data_path) as f:
                for i, line in enumerate(f):
                    if i == self.indices[index]:
                        return self._parse_line(line)
```

Custom datasets need to implement the core `FlairDataset` methods to integrate with the rest of the Flair ecosystem.

Sources: [flair/datasets/base.py:41-62](), [flair/datasets/sequence_labeling.py:187-311]()

## Multi-corpus Training

For training on multiple datasets simultaneously, Flair provides the `MultiCorpus` class:

```python
# Create individual corpora
corpus_1 = CONLL_03()
corpus_2 = ONTONOTES()

# Combine into a MultiCorpus
multi_corpus = MultiCorpus([corpus_1, corpus_2])

# Use like a regular corpus
trainer = ModelTrainer(model, multi_corpus)
trainer.train('resources/taggers/example-ner')
```

`MultiCorpus` allows for joint training across multiple datasets, which can improve model generalization.

Sources: [flair/datasets/sequence_labeling.py:41-134]()

## Automatic Split Detection

Flair can automatically find train, development, and test files in a directory:

```python
# Automatic split detection (looks for files with train/dev/test in the name)
corpus = ColumnCorpus(
    data_folder='path/to/data',
    column_format={0: 'text', 1: 'ner'},
    autofind_splits=True
)
```

This functionality simplifies corpus creation when following standard naming conventions.

Sources: [flair/datasets/base.py:234-276](), [flair/datasets/sequence_labeling.py:169-184]()

## Dictionary Creation from Corpora

Datasets can be used to create vocabulary dictionaries for embeddings:

```python
# Create a dictionary from a corpus
corpus = CONLL_03()
dictionary = corpus.make_vocab_dictionary()

# Use for embeddings
embeddings = OneHotEmbeddings(dictionary)
```

This functionality is useful for embeddings that require a predefined vocabulary.

Sources: [flair/embeddings/one_hot.py]()

## Conclusion

Flair's dataset handling system provides a flexible and efficient framework for working with various types of NLP datasets. The abstraction layers allow for consistent interfaces across different data formats while offering memory management options to handle datasets of varying sizes. Pre-defined datasets cover a wide range of NLP tasks, and the ability to create custom datasets ensures compatibility with specialized formats.

---

# Page: Main Functionalities

# Main Functionalities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/sequence_tagger_model.py](flair/models/sequence_tagger_model.py)
- [flair/models/text_classification_model.py](flair/models/text_classification_model.py)
- [flair/models/text_regression_model.py](flair/models/text_regression_model.py)
- [flair/trainers/trainer.py](flair/trainers/trainer.py)
- [resources/docs/EXPERIMENTS.md](resources/docs/EXPERIMENTS.md)
- [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md](resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md)

</details>



This document provides an overview of the core functionalities in the Flair NLP library. Flair is a powerful framework for state-of-the-art Natural Language Processing (NLP) that makes it easy to apply word embeddings and train sequence labeling and text classification models. For information about the core data structures that support these functionalities, see [Core Components](#2).

## Overview of Functionalities

Flair provides several key NLP capabilities built on a modular and extensible architecture:

```mermaid
flowchart TD
    subgraph "Main Functionalities"
        SequenceLabeling["Sequence Labeling"]
        TextClassification["Text Classification"]
        TextRegression["Text Regression"]
        RelationExtraction["Relation Extraction"]
        ZeroShot["Few-Shot/Zero-Shot Learning"]
    end
    
    subgraph "Core Architecture"
        Model["Model"]
        Embeddings["Embeddings"]
        Training["Model Training"]
    end
    
    Model --> SequenceLabeling
    Model --> TextClassification
    Model --> TextRegression
    Model --> RelationExtraction
    Model --> ZeroShot
    
    Embeddings --> Model
    Training --> Model
```

Sources:
- `flair/models/sequence_tagger_model.py`
- `flair/models/text_classification_model.py`
- `flair/models/text_regression_model.py`
- `flair/trainers/trainer.py`
- `resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md`

## Sequence Labeling

Sequence labeling tasks involve predicting a label for each token in a given text. Flair's sequence labeling functionality is primarily implemented through the `SequenceTagger` class, supporting various tasks like:

- Named Entity Recognition (NER)
- Part-of-Speech (POS) tagging
- Chunking
- Other token-level labeling tasks

### SequenceTagger Architecture

The `SequenceTagger` class uses a bi-directional LSTM with a CRF layer for decoding:

```mermaid
flowchart TD
    subgraph "SequenceTagger Architecture"
        Input["Input Tokens"] --> Embeddings["Token Embeddings"]
        Embeddings --> BiLSTM["Bidirectional LSTM"]
        BiLSTM --> Linear["Linear Layer"]
        Linear --> CRF["Conditional Random Field"]
        CRF --> Output["Tagged Tokens"]
    end
    
    subgraph "Key Components"
        Model["SequenceTagger Class"]
        TagDict["Label Dictionary"]
        Decoder["Viterbi Decoder"]
    end
    
    Model --- Embeddings
    Model --- BiLSTM
    Model --- CRF
    TagDict --- Model
    Decoder --- CRF
```

Sources:
- `flair/models/sequence_tagger_model.py:24-210`

### Key Features

- Supports both span-level (e.g., NER) and token-level (e.g., POS) predictions
- Configurable to use CRF or softmax for final prediction layer
- Handles BIOES or BIO tagging formats for span encoding
- Customizable RNN architecture (LSTM, GRU, or RNN)
- Pre-trained models available for various languages and tasks

### Usage Example

```python
# Load pre-trained NER model
tagger = SequenceTagger.load('ner')

# Create a sentence
sentence = Sentence("George Washington went to Washington.")

# Predict NER tags
tagger.predict(sentence)

# Print predicted entities
for entity in sentence.get_spans('ner'):
    print(f"{entity.text} - {entity.tag}")
```

Sources:
- `flair/models/sequence_tagger_model.py:449-565`
- `resources/docs/EXPERIMENTS.md:40-88`

## Text Classification

Text classification assigns categories to entire documents or sentences. Flair implements this functionality through the `TextClassifier` class.

### TextClassifier Architecture

```mermaid
flowchart TD
    subgraph "TextClassifier Architecture"
        Input["Input Text"] --> DocEmbed["Document Embeddings"]
        DocEmbed --> Classifier["Linear Classifier"]
        Classifier --> Output["Class Labels"]
    end
    
    subgraph "Types of Document Embeddings"
        DocEmbed --- PoolEmbed["DocumentPoolEmbeddings"]
        DocEmbed --- RNNEmbed["DocumentRNNEmbeddings"]
        DocEmbed --- TransformerEmbed["TransformerDocumentEmbeddings"]
    end
```

Sources:
- `flair/models/text_classification_model.py:15-45`

### Key Features

- Supports both single-label and multi-label classification
- Works with various document embedding types
- Customizable classification threshold for multi-label tasks
- Pre-trained models for sentiment analysis and other common tasks

### Usage Example

```python
# Load sentiment analysis model
classifier = TextClassifier.load('sentiment')

# Create a sentence
sentence = Sentence("This movie is fantastic!")

# Predict sentiment
classifier.predict(sentence)

# Print predicted class
print(f"Sentiment: {sentence.labels[0].value} ({sentence.labels[0].score:.4f})")
```

Sources:
- `flair/models/text_classification_model.py:55-61`
- `resources/docs/EXPERIMENTS.md:104-127`

## Text Regression

Flair supports regression tasks on text through the `TextRegressor` class, allowing for prediction of continuous values rather than discrete classes.

### TextRegressor Architecture

```mermaid
flowchart LR
    subgraph "TextRegressor Architecture"
        Input["Input Text"] --> DocEmbed["Document Embeddings"]
        DocEmbed --> Decoder["Linear Decoder"]
        Decoder --> Output["Continuous Value"]
    end
```

Sources:
- `flair/models/text_regression_model.py:22-40`

### Key Features

- Predicts continuous numeric values from text
- Uses MSE loss function
- Customizable evaluation metrics (Pearson/Spearman correlation, MSE, MAE)
- Shares document embedding capabilities with the text classifier

### Usage Example

```python
# Create text regressor
regressor = TextRegressor(document_embeddings, label_name="price")

# Create a sentence
sentence = Sentence("This luxury apartment has 3 bedrooms and 2 bathrooms.")

# Predict value
regressor.predict(sentence)

# Print predicted value
print(f"Predicted price: ${sentence.get_label('price').value}")
```

Sources:
- `flair/models/text_regression_model.py:75-124`

## Model Training

Flair provides a unified training interface through the `ModelTrainer` class that works with all model types.

### Training Architecture and Workflow

```mermaid
sequenceDiagram
    participant User
    participant Trainer as ModelTrainer
    participant Model
    participant Corpus
    participant Plugins as TrainerPlugins
    
    User->>Trainer: Initialize(model, corpus)
    User->>Trainer: train() or fine_tune()
    
    activate Trainer
    Trainer->>Plugins: Activate plugins
    
    loop For each epoch
        Trainer->>Corpus: Get training data
        Trainer->>Model: Forward pass
        Model-->>Trainer: Return loss
        Trainer->>Model: Backward pass
        
        Trainer->>Model: Evaluate on dev
        Model-->>Trainer: Return metrics
        
        Trainer->>Plugins: Process metrics and state
        
        alt Best performance so far
            Trainer->>Model: Save best model
        end
    end
    
    Trainer->>Model: Final evaluation
    Model-->>Trainer: Final metrics
    Trainer-->>User: Return trained model
    deactivate Trainer
```

Sources:
- `flair/trainers/trainer.py:44-599`

### Training Methods

Flair's `ModelTrainer` offers three main training approaches:

1. **Standard Training** (`train()`) - Conventional training with annealing scheduler
2. **Fine-tuning** (`fine_tune()`) - Specialized for transformer models with linear learning rate scheduler
3. **Custom Training** (`train_custom()`) - Fully customizable training loop

### Key Features

- Plugin-based architecture for extending training functionality
- Automatic checkpointing and model saving
- Comprehensive logging and monitoring
- Support for early stopping and learning rate scheduling
- Multi-GPU training capabilities
- Customizable training parameters

### Usage Example

```python
# Create model trainer
trainer = ModelTrainer(model, corpus)

# Standard training
trainer.train(
    base_path='models/my-model',
    learning_rate=0.1,
    mini_batch_size=32,
    max_epochs=100,
    embeddings_storage_mode='gpu'
)

# Or fine-tuning for transformer models
trainer.fine_tune(
    base_path='models/my-fine-tuned-model',
    learning_rate=5e-5,
    mini_batch_size=4,
    max_epochs=10
)
```

Sources:
- `flair/trainers/trainer.py:148-321`

## Zero-Shot and Few-Shot Learning

Flair implements Task-Aware Representation of Sentences (TARS) for few-shot and zero-shot learning, allowing classification with limited or no training examples.

### TARS Architecture

```mermaid
flowchart TD
    subgraph "TARS Architecture"
        Input["Input Text"] --> TaskRep["Task Representation"]
        Labels["Label Names/Descriptions"] --> TaskRep
        TaskRep --> Transformer["Transformer Encoder"]
        Transformer --> Classifier["Classification Layer"]
        Classifier --> Output["Predicted Labels"]
    end
    
    subgraph "Key Components"
        TARSClassifier["TARSClassifier"]
        TARSTagger["TARSTagger"]
        TaskSwitching["Task Switching"]
    end
    
    TARSClassifier --- TaskRep
    TARSTagger --- TaskRep
    TaskSwitching --- TARSClassifier
    TaskSwitching --- TARSTagger
```

Sources:
- `resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:1-245`

### Key Features

- Zero-shot text classification without any training examples
- Zero-shot sequence labeling (NER)
- Few-shot learning with minimal training data
- Multi-task capabilities with easy switching between tasks
- Task-aware representation that combines task description with text

### Usage Example

```python
# Load pre-trained TARS model
tars = TARSClassifier.load('tars-base')

# Define classes without any training data
classes = ["positive", "negative", "neutral"]

# Zero-shot prediction
sentence = Sentence("I love this product!")
tars.predict_zero_shot(sentence, classes)

# Print result
print(f"{sentence.text} → {sentence.labels[0].value} ({sentence.labels[0].score:.4f})")
```

Sources:
- `resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:11-48`

## Integration with Model Architectures

The following diagram shows how the different model types in Flair inherit from a common architecture but implement specialized functionality:

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +label_type: str
        +forward_loss()
        +evaluate()
        +predict()
    }
    
    class Classifier {
        <<abstract>>
        +embeddings
        +label_dictionary
        +forward_loss()
        +predict()
    }
    
    class DefaultClassifier {
        +embeddings
        +label_dictionary
        +forward_loss()
        +predict()
    }
    
    class SequenceTagger {
        +tag_dictionary
        +use_crf: bool
        +predict()
    }
    
    class TextClassifier {
        +document_embeddings
        +predict()
    }
    
    class TextRegressor {
        +document_embeddings
        +decoder
        +predict()
    }
    
    class TARSClassifier {
        +predict_zero_shot()
        +add_and_switch_to_new_task()
    }
    
    Model <|-- Classifier
    Classifier <|-- DefaultClassifier
    DefaultClassifier <|-- SequenceTagger
    DefaultClassifier <|-- TextClassifier
    Model <|-- TextRegressor
    Classifier <|-- TARSClassifier
```

Sources:
- `flair/models/sequence_tagger_model.py:24-46`
- `flair/models/text_classification_model.py:15-30`
- `flair/models/text_regression_model.py:22-40`
- `resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:93-153`

## Summary of Methods and Key Parameters

The table below summarizes the main model classes and their key parameters:

| Model Class | Primary Task | Key Parameters | Core Methods |
|-------------|--------------|----------------|--------------|
| SequenceTagger | Token/Span labeling | embeddings, tag_dictionary, tag_type, use_crf, hidden_size | predict(), forward_loss() |
| TextClassifier | Document classification | embeddings, label_dictionary, label_type, multi_label | predict(), forward_loss() |
| TextRegressor | Predicting numeric values | document_embeddings, label_name | predict(), evaluate() |
| TARSClassifier | Zero/few-shot classification | embeddings | predict_zero_shot(), add_and_switch_to_new_task() |
| ModelTrainer | Training all models | model, corpus | train(), fine_tune(), train_custom() |

Sources:
- `flair/models/sequence_tagger_model.py:36-79`
- `flair/models/text_classification_model.py:24-43`
- `flair/models/text_regression_model.py:23-37`
- `flair/trainers/trainer.py:77-89`
- `resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:20-38`

---

# Page: Sequence Tagging

# Sequence Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ner/run_ner.py](examples/ner/run_ner.py)
- [flair/models/sequence_tagger_model.py](flair/models/sequence_tagger_model.py)
- [flair/models/sequence_tagger_utils/crf.py](flair/models/sequence_tagger_utils/crf.py)
- [flair/models/sequence_tagger_utils/viterbi.py](flair/models/sequence_tagger_utils/viterbi.py)
- [flair/models/text_classification_model.py](flair/models/text_classification_model.py)
- [flair/models/text_regression_model.py](flair/models/text_regression_model.py)
- [flair/trainers/trainer.py](flair/trainers/trainer.py)
- [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md](resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md)

</details>



Sequence tagging is one of the core functionalities in Flair, providing a powerful mechanism for labeling tokens in a sequence of text. This page explains the sequence tagging architecture, components, and workflow in Flair. It covers the `SequenceTagger` class, its interaction with CRF and Viterbi decoding, and how to train and use sequence tagging models.

For text classification without sequential dependencies, see [Text Classification](#3.2).

## Overview

Sequence tagging refers to the task of assigning a label to each token in a sequence. Common sequence tagging tasks include:

- Named Entity Recognition (NER)
- Part-of-Speech (POS) tagging
- Chunking
- Semantic Role Labeling

Flair implements sequence tagging using an LSTM-CRF architecture by default, where tokens are first embedded, then processed through an LSTM layer, and finally decoded using a Conditional Random Field (CRF) to ensure coherent label sequences.

Sources: [flair/models/sequence_tagger_model.py:24-34]()

## Architecture

The `SequenceTagger` class is the main implementation of the sequence tagging model in Flair. Its architecture consists of several key components:

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Input"
        Sentence --> TokenEmbeddings
        TokenEmbeddings --> EmbeddedTokens
    end
    
    subgraph "SequenceTagger"
        EmbeddedTokens --> id1["Dropout Layers"]
        id1 --> id2["Reproject (Optional)"]
        id2 --> id3["LSTM / RNN Layer"]
        id3 --> id4["Linear Layer"]
        
        subgraph "Decoding"
            id4 --> CRF["CRF (Optional)"]
            id4 --> StandardDecoder["Standard Decoder"]
            CRF --> ViterbiDecoder
            StandardDecoder --> SoftmaxScores
            ViterbiDecoder --> ViterbiScores
        end
    end
    
    subgraph "Output"
        ViterbiScores --> PredictedLabels
        SoftmaxScores --> PredictedLabels
        PredictedLabels --> LabeledSentence
    end
```

Sources: [flair/models/sequence_tagger_model.py:24-115](), [flair/models/sequence_tagger_model.py:311-350]()

### Components and Data Flow

```mermaid
sequenceDiagram
    participant Sentence
    participant Embeddings
    participant SequenceTagger
    participant CRF
    participant ViterbiDecoder
    
    Sentence->>Embeddings: Request token embeddings
    Embeddings->>SequenceTagger: Return embedded tokens
    
    SequenceTagger->>SequenceTagger: Apply dropouts
    SequenceTagger->>SequenceTagger: Run LSTM/RNN (if enabled)
    SequenceTagger->>SequenceTagger: Apply linear projection
    
    alt use_crf = True
        SequenceTagger->>CRF: Forward pass with features
        CRF->>SequenceTagger: Return CRF scores
        SequenceTagger->>ViterbiDecoder: Decode with CRF scores
        ViterbiDecoder->>SequenceTagger: Return best tag sequence
    else use_crf = False
        SequenceTagger->>SequenceTagger: Apply softmax to get scores
        SequenceTagger->>SequenceTagger: Get max scores as predictions
    end
    
    SequenceTagger->>Sentence: Add predicted labels
```

Sources: [flair/models/sequence_tagger_model.py:311-350](), [flair/models/sequence_tagger_model.py:449-565]()

## Key Components

### 1. Token Embeddings

Token embeddings are the foundation of sequence tagging in Flair. They convert tokens into dense vector representations that capture semantic meaning. The `SequenceTagger` accepts any implementation of `TokenEmbeddings` including:

- Word embeddings (GloVe, Word2Vec, FastText)
- Character embeddings
- Flair embeddings (contextual string embeddings)
- Transformer embeddings (BERT, RoBERTa, etc.)
- Stacked embeddings (combinations of the above)

Sources: [flair/models/sequence_tagger_model.py:36-39](), [flair/models/sequence_tagger_model.py:118]()

### 2. RNN Layer

The RNN layer processes the token embeddings and captures contextual information. The `SequenceTagger` supports different RNN types:

- LSTM (default)
- GRU
- Standard RNN

Key parameters include:
- `hidden_size`: Size of the hidden layer(s)
- `rnn_layers`: Number of stacked RNN layers
- `bidirectional`: Whether to use bidirectional RNNs

Sources: [flair/models/sequence_tagger_model.py:126-130](), [flair/models/sequence_tagger_model.py:165-178](), [flair/models/sequence_tagger_model.py:249-277]()

### 3. Conditional Random Field

The CRF layer models dependencies between adjacent labels to ensure coherent output sequences. It's especially important for tasks like NER where tag patterns must follow specific rules (e.g., I-PER cannot follow O directly in BIOES format).

The CRF implementation consists of two main classes:
- `CRF`: Handles the forward pass to compute emission and transition scores
- `ViterbiDecoder`: Decodes the most likely sequence of tags

Sources: [flair/models/sequence_tagger_utils/crf.py:9-52](), [flair/models/sequence_tagger_model.py:134-139](), [flair/models/sequence_tagger_model.py:205-209]()

### 4. Viterbi Decoding

For models using CRF, Flair employs the Viterbi algorithm to find the most likely sequence of tags. The implementation includes:

- `ViterbiLoss`: Computes loss for training
- `ViterbiDecoder`: Finds the optimal tag sequence during prediction

Sources: [flair/models/sequence_tagger_utils/viterbi.py:14-125](), [flair/models/sequence_tagger_utils/viterbi.py:127-257]()

## Tag Formats

Flair supports different formats for encoding span labels:

1. **BIOES Format (default)**:
   - B-: Beginning of a span
   - I-: Inside of a span
   - O: Outside any span
   - E-: End of a span
   - S-: Single token span

2. **BIO Format**:
   - B-: Beginning of a span
   - I-: Inside of a span
   - O: Outside any span

These formats are used to represent entity spans for tasks like NER.

Sources: [flair/models/sequence_tagger_model.py:84-109](), [flair/models/sequence_tagger_model.py:403-437]()

## Training Process

Training a sequence tagger model involves:

1. **Data Preparation**: Preparing a corpus with labeled sentences
2. **Model Initialization**: Creating a `SequenceTagger` instance with appropriate embeddings and parameters
3. **Training**: Using a `ModelTrainer` to train the model with the corpus

### Training Workflow Diagram

```mermaid
flowchart TD
    subgraph "Initialization"
        Corpus --> LabelDictionary["Label Dictionary"]
        Embeddings --> SequenceTagger
        LabelDictionary --> SequenceTagger
    end
    
    subgraph "Training"
        SequenceTagger --> ModelTrainer
        Corpus --> ModelTrainer
        ModelTrainer --> TrainingLoop
    end
    
    subgraph "TrainingLoop"
        Batch["Sentence Batch"] --> ForwardPass
        ForwardPass --> Loss["ViterbiLoss/CrossEntropyLoss"]
        Loss --> Backpropagation
        Backpropagation --> OptimizerStep
        OptimizerStep --> NextBatch
        NextBatch --> Batch
    end
    
    subgraph "Evaluation"
        TrainingLoop --> ModelEvaluation
        ModelEvaluation --> UpdateBestModel
    end
    
    UpdateBestModel --> SaveModel
```

Key training parameters:
- Learning rate
- Mini-batch size
- Number of epochs
- Optimizer type
- Annealing options

Sources: [flair/trainers/trainer.py:76-92](), [flair/trainers/trainer.py:323-366](), [examples/ner/run_ner.py:127-147]()

## Prediction Workflow

The prediction process in the `SequenceTagger` class:

1. Embed tokens in the input sentences
2. Process through the sequence tagger model
3. Based on `use_crf` parameter:
   - If `True`, use Viterbi decoding to get the best tag sequence
   - If `False`, use standard inference with softmax
4. Add predictions back to the sentences
5. For span predictions (e.g., NER), convert token-level tags to spans using the BIO/BIOES scheme

Sources: [flair/models/sequence_tagger_model.py:449-565](), [flair/models/sequence_tagger_model.py:567-597]()

## Practical Usage

### Initializing and Training a Model

To train a sequence tagger, you need:
1. A corpus with tagged sentences
2. Token embeddings
3. A tag dictionary
4. A model trainer

Example workflow:

```
1. Prepare corpus
2. Create embeddings (e.g., TransformerWordEmbeddings)
3. Create tag dictionary from corpus
4. Initialize SequenceTagger with embeddings and tag dictionary
5. Create ModelTrainer with model and corpus
6. Call trainer.train() or trainer.fine_tune()
```

Sources: [examples/ner/run_ner.py:110-147]()

### Using Pre-trained Models

Flair provides pre-trained sequence tagging models for common tasks:

| Model ID | Description |
|----------|-------------|
| `ner` | English NER (4-class) |
| `ner-fast` | Faster English NER |
| `ner-ontonotes` | English NER (18-class) |
| `pos` | English Part-of-Speech |
| `chunk` | English Chunking |
| `de-ner` | German NER |
| `fr-ner` | French NER |

Sources: [flair/models/sequence_tagger_model.py:668-790]()

## Advanced Features

### Zero-shot Learning with TARS

Flair extends sequence tagging to zero-shot learning using Task-Aware Representation of Sentences (TARS). This allows tagging entities of previously unseen types without training data.

```python
# Example (not actual code):
tars = TARSTagger.load('tars-ner')
labels = ["Soccer Team", "University", "Vehicle"]
tars.add_and_switch_to_new_task('task 1', labels, label_type='ner')
tars.predict(sentence)
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:51-92]()

### FLERT Context Enhancement

Flair also supports the FLERT (document-level Features for named entity Recognition) approach, which enhances sequence taggers by incorporating document-level context.

```python
# Example (not actual code):
embeddings = TransformerWordEmbeddings(
    use_context=True,
    context_size=64,
    respect_document_boundaries=True
)
```

Sources: [examples/ner/run_ner.py:118-125]()

## Integration with Flair Ecosystem

The `SequenceTagger` integrates with the broader Flair ecosystem:

```mermaid
flowchart TD
    subgraph "Core Data Structures"
        Sentence --> Token
        Sentence --> Span
    end
    
    subgraph "Embedding System"
        TokenEmbeddings --> WordEmbeddings
        TokenEmbeddings --> FlairEmbeddings
        TokenEmbeddings --> TransformerWordEmbeddings
        TokenEmbeddings --> StackedEmbeddings
    end
    
    subgraph "Model System"
        Model --> Classifier
        Classifier --> DefaultClassifier
        DefaultClassifier --> SequenceTagger["SequenceTagger"]
        DefaultClassifier --> TextClassifier
        DefaultClassifier --> TextRegressor
    end
    
    subgraph "Training System"
        ModelTrainer --> SequenceTagger
        ModelTrainer --> Corpus
    end
    
    TokenEmbeddings --> SequenceTagger
    Sentence --> SequenceTagger
    SequenceTagger --> Span
```

Sources: [flair/models/sequence_tagger_model.py:24-35]()

---

# Page: Text Classification

# Text Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/entity_linker_model.py](flair/models/entity_linker_model.py)
- [flair/models/lemmatizer_model.py](flair/models/lemmatizer_model.py)
- [flair/models/pairwise_classification_model.py](flair/models/pairwise_classification_model.py)
- [flair/models/relation_extractor_model.py](flair/models/relation_extractor_model.py)
- [flair/models/sequence_tagger_model.py](flair/models/sequence_tagger_model.py)
- [flair/models/tars_model.py](flair/models/tars_model.py)
- [flair/models/text_classification_model.py](flair/models/text_classification_model.py)
- [flair/models/text_regression_model.py](flair/models/text_regression_model.py)
- [flair/models/word_tagger_model.py](flair/models/word_tagger_model.py)
- [flair/nn/model.py](flair/nn/model.py)
- [flair/trainers/trainer.py](flair/trainers/trainer.py)

</details>



This document covers Flair's text classification system, a framework for assigning labels to entire text documents (sentences, paragraphs, or longer texts). For sequence tagging where individual tokens are labeled, see [Sequence Tagging](#3.1). For relation extraction between entities, see [Relation Extraction](#3.3).

## Architecture Overview

The text classification system in Flair builds on the library's core architecture to provide a flexible and powerful way to classify text documents. At a high level, it follows a straightforward workflow:

```mermaid
flowchart TD
    subgraph "Input Processing"
        Text["Raw Text"] --> A["Sentence Object"]
    end

    subgraph "Document Embedding"
        A --> B["DocumentEmbeddings"]
        B --> C["Embedded Sentence"]
    end

    subgraph "Classification"
        C --> D["TextClassifier"]
        D --> E["Linear Layer"]
        E --> F["Class Probabilities"]
    end

    F --> G["Predicted Labels"]
```

Sources:
- [flair/models/text_classification_model.py:15-59](flair/models/text_classification_model.py:15-59)
- [flair/models/text_classification_model.py:55-58](flair/models/text_classification_model.py:55-58)

## Core Components

### TextClassifier

The `TextClassifier` is the main class for text classification, inheriting from `DefaultClassifier`. It takes document embeddings to obtain a text representation, which is then passed to a linear layer for classification.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +label_type: str
        +forward_loss()
        +evaluate()
        +predict()
        +save()
        +load()
    }
    
    class Classifier {
        <<abstract>>
        +predict()
        +forward_loss()
    }
    
    class DefaultClassifier {
        +embeddings
        +label_dictionary
        +forward()
    }
    
    class TextClassifier {
        +embeddings: DocumentEmbeddings
        +_label_type: str
        +_get_embedding_for_data_point()
        +_get_data_points_from_sentence()
    }
    
    Model <|-- Classifier
    Classifier <|-- DefaultClassifier
    DefaultClassifier <|-- TextClassifier
```

Sources:
- [flair/models/text_classification_model.py:15-59](flair/models/text_classification_model.py:15-59)
- [flair/nn/model.py:29-54](flair/nn/model.py:29-54)
- [flair/nn/model.py:347-614](flair/nn/model.py:347-614)

### Document Embeddings

Document embeddings are critical for text classification as they convert text into numerical representations that the classifier can process. Flair supports various document embedding types, including:

- Document pooling embeddings (pooling token embeddings)
- Document RNN embeddings (using RNNs over token embeddings)
- Transformer document embeddings (using pre-trained language models)

```mermaid
flowchart TD
    subgraph "Document Embedding Process"
        S["Sentence"] --> TE["Token Embeddings"]
        TE --> CP["Combine/Pool Embeddings"]
        CP --> DE["Document Embedding"]
    end
```

Sources:
- [flair/models/text_classification_model.py:55-58](flair/models/text_classification_model.py:55-58)

## Training and Prediction

### Training Process

Training a text classifier involves:

1. Creating a corpus with labeled data
2. Selecting document embeddings
3. Initializing the classifier with embeddings and label information
4. Using `ModelTrainer` to train the model

```mermaid
sequenceDiagram
    participant User
    participant Corpus
    participant TextClassifier
    participant ModelTrainer
    
    User->>Corpus: Create/load labeled data
    User->>TextClassifier: Initialize with embeddings
    User->>ModelTrainer: Create with model & corpus
    User->>ModelTrainer: train()
    
    loop For each epoch
        ModelTrainer->>TextClassifier: forward_loss()
        TextClassifier->>TextClassifier: Compute embeddings
        TextClassifier->>ModelTrainer: Return loss
        ModelTrainer->>TextClassifier: Update parameters
        ModelTrainer->>TextClassifier: evaluate()
        TextClassifier->>ModelTrainer: Return results
    end
    
    ModelTrainer->>User: Return final model
```

Sources:
- [flair/trainers/trainer.py:148-565](flair/trainers/trainer.py:148-565)
- [flair/models/text_classification_model.py:15-59](flair/models/text_classification_model.py:15-59)

### Prediction Process

The prediction process in text classification:

1. Input text is converted to a `Sentence` object
2. Document embeddings are computed
3. The classifier predicts labels based on the embeddings

```mermaid
flowchart LR
    subgraph "Prediction Workflow"
        A["Input Text"] --> B["Sentence Object"]
        B --> C["Calculate Document Embeddings"]
        C --> D["Forward Pass Through Classifier"]
        D --> E["Label Probabilities"]
        E --> F["Predicted Label(s)"]
    end
```

Sources:
- [flair/nn/model.py:617-635](flair/nn/model.py:617-635)
- [flair/models/text_classification_model.py:55-58](flair/models/text_classification_model.py:55-58)

## Single-Label vs. Multi-Label Classification

Flair's text classification system can handle both single-label classification (where each text has exactly one class) and multi-label classification (where each text can have multiple classes).

| Feature | Single-Label | Multi-Label |
|---------|--------------|-------------|
| Output format | One label per text | Multiple labels per text |
| Loss function | Cross-entropy | Binary cross-entropy per class |
| Prediction threshold | Not applicable | Configurable (default: 0.5) |
| Evaluation metrics | Accuracy, F1-score | Micro/macro F1-score |

Sources:
- [flair/nn/model.py:485-493](flair/nn/model.py:485-493)

## Advanced Features

### Zero-Shot Classification with TARSClassifier

Flair provides zero-shot text classification capabilities through the `TARSClassifier`, which can predict classes it hasn't seen during training:

```mermaid
flowchart TD
    subgraph "Zero-Shot Classification"
        A["Input Text"] --> B["TARSClassifier"]
        C["Candidate Labels"] --> B
        B --> D["Label Embeddings"]
        B --> E["Text Embedding"]
        D --> F["Similarity Matching"]
        E --> F
        F --> G["Predicted Labels"]
    end
```

Sources:
- [flair/models/tars_model.py:30-132](flair/models/tars_model.py:30-132)
- [flair/models/tars_model.py:259-304](flair/models/tars_model.py:259-304)

### Regression with TextRegressor

For predicting continuous values instead of discrete classes, Flair provides the `TextRegressor`:

```mermaid
flowchart LR
    A["Input Text"] --> B["Document Embeddings"]
    B --> C["TextRegressor"]
    C --> D["Linear Layer"]
    D --> E["Continuous Value"]
```

Sources:
- [flair/models/text_regression_model.py:22-78](flair/models/text_regression_model.py:22-78)

## Implementation Details

### TextClassifier Implementation

The `TextClassifier` implements several key methods that define its behavior:

1. `_get_embedding_for_data_point`: Retrieves document embeddings for a sentence
2. `_get_data_points_from_sentence`: Extracts the relevant data points (just returns the sentence)

```python
def _get_embedding_for_data_point(self, prediction_data_point: Sentence) -> torch.Tensor:
    embedding_names = self.embeddings.get_names()
    return prediction_data_point.get_embedding(embedding_names)

def _get_data_points_from_sentence(self, sentence: Sentence) -> list[Sentence]:
    return [sentence]
```

Sources:
- [flair/models/text_classification_model.py:55-61](flair/models/text_classification_model.py:55-61)

### Training Configuration

The `ModelTrainer` provides various configuration options for training text classifiers:

| Parameter | Description |
|-----------|-------------|
| learning_rate | Learning rate for optimizer |
| mini_batch_size | Batch size for training |
| epochs | Number of training epochs |
| embeddings_storage_mode | Where to store embeddings (none/cpu/gpu) |
| main_evaluation_metric | Metric to optimize (e.g., macro F1-score) |

Sources:
- [flair/trainers/trainer.py:148-226](flair/trainers/trainer.py:148-226)
- [flair/trainers/trainer.py:323-413](flair/trainers/trainer.py:323-413)

## Evaluation

Flair uses a comprehensive evaluation system that provides detailed metrics for classification performance:

```mermaid
flowchart TD
    subgraph "Evaluation Process"
        A["Test Sentences"] --> B["TextClassifier.evaluate()"]
        B --> C["Prediction"]
        C --> D["Metrics Calculation"]
        D --> E["Classification Report"]
        E --> F["Main Score (e.g., F1)"]
    end
```

The evaluation provides metrics such as:
- Precision, recall, and F1-score per class
- Micro and macro averages
- Accuracy
- Confusion matrix (indirectly through classification report)

Sources:
- [flair/nn/model.py:354-614](flair/nn/model.py:354-614)

## Integration with Transformers

Text classification in Flair can leverage pre-trained transformer models for powerful language understanding:

```mermaid
flowchart LR
    subgraph "Transformer-based Classification"
        A["Text Input"] --> B["TransformerDocumentEmbeddings"]
        B --> C["TextClassifier"]
        C --> D["Predictions"]
    end
```

This approach is particularly effective for complex classification tasks and can be fine-tuned using the `fine_tune` method of `ModelTrainer`.

Sources:
- [flair/trainers/trainer.py:227-321](flair/trainers/trainer.py:227-321)

## Pairwise Text Classification

For tasks that involve classifying pairs of texts (such as textual entailment or paraphrase detection), Flair provides the `TextPairClassifier`:

```mermaid
flowchart TD
    subgraph "Text Pair Classification"
        T1["Text 1"] --> TE1["Text 1 Embedding"]
        T2["Text 2"] --> TE2["Text 2 Embedding"]
        TE1 --> C["Concatenate or Combine"]
        TE2 --> C
        C --> CL["Classification Layer"]
        CL --> P["Prediction"]
    end
```

The `TextPairClassifier` can either embed the two texts separately and concatenate the embeddings, or combine the texts first and then embed them together.

Sources:
- [flair/models/pairwise_classification_model.py:10-128](flair/models/pairwise_classification_model.py:10-128)

---

# Page: Relation Extraction

# Relation Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/datasets/relation_extraction.py](flair/datasets/relation_extraction.py)
- [flair/models/relation_classifier_model.py](flair/models/relation_classifier_model.py)
- [tests/models/test_relation_extractor.py](tests/models/test_relation_extractor.py)
- [tests/resources/tasks/conllu/universal_dependencies.conllu](tests/resources/tasks/conllu/universal_dependencies.conllu)
- [tests/test_datasets.py](tests/test_datasets.py)

</details>



This page documents Flair's relation extraction system, which identifies semantic relationships between entities in text. For more general information about NLP tasks supported by Flair, see [Main Functionalities](#3).

## Overview

Relation extraction is the task of identifying semantic relationships between entities in text. Given a sentence with annotated entities, the goal is to determine the type of relationship (if any) between each pair of entities. Flair provides dedicated models and encoding strategies to tackle this task effectively.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        sentence["Sentence with annotated entities"]
        relation["Identified relation between entities"]
    end
    
    subgraph "Code Entity Space"
        enc["EncodingSentence via EncodingStrategy classes"]
        RelationClassifier["RelationClassifier model"]
        predict["predict() method"]
    end

    sentence --> |"transform_sentence()"|enc
    enc --> RelationClassifier
    RelationClassifier --> |"forward_loss()/predict()"|predict
    predict --> relation
```

Sources: [flair/models/relation_classifier_model.py:573-585](). [flair/models/relation_classifier_model.py:214-240]()

## Key Components

Flair implements relation extraction through two main components:

1. **Encoding Strategies**: Methods to mark entity pairs in text for relation classification
2. **RelationClassifier**: A model that predicts relation types based on encoded sentences

```mermaid
classDiagram
    class EncodingStrategy {
        <<abstract>>
        +encode_head(head_span, label)
        +encode_tail(tail_span, label)
    }
    
    class EntityMask {
        +encode_head()
        +encode_tail()
    }
    
    class TypedEntityMask {
        +encode_head()
        +encode_tail()
    }
    
    class EntityMarker {
        +encode_head()
        +encode_tail()
    }
    
    class TypedEntityMarker {
        +encode_head()
        +encode_tail()
    }
    
    class RelationClassifier {
        +embeddings
        +label_dictionary
        +entity_label_types
        +encoding_strategy
        +transform_sentence()
        +predict()
    }
    
    EncodingStrategy <|-- EntityMask
    EncodingStrategy <|-- TypedEntityMask
    EncodingStrategy <|-- EntityMarker
    EncodingStrategy <|-- TypedEntityMarker
    RelationClassifier --> EncodingStrategy
```

Sources: [flair/models/relation_classifier_model.py:45-155](). [flair/models/relation_classifier_model.py:214-240]()

## Encoding Strategies

Encoding strategies define how entity pairs in text are marked/masked to prepare them for relation classification. Each strategy offers a different approach to highlighting the relevant entities.

| Strategy | Description | Example |
|----------|-------------|---------|
| `EntityMask` | Replaces entities with `[HEAD]` and `[TAIL]` tokens | "[TAIL] and Sergey Brin founded [HEAD]" |
| `TypedEntityMask` | Masks entities with their types included | "[TAIL-PER] and Sergey Brin founded [HEAD-ORG]" |
| `EntityMarker` | Surrounds entities with marker tokens | "[HEAD] Larry Page [/HEAD] and Sergey Brin founded [TAIL] Google [/TAIL]" |
| `TypedEntityMarker` | Surrounds entities with typed markers | "[HEAD-PER] Larry Page [/HEAD-PER] and ... [TAIL-ORG] Google [/TAIL-ORG]" |
| `EntityMarkerPunct` | Uses punctuation as control tokens | "@ Larry Page @ and Sergey Brin founded # Google #" |
| `TypedEntityMarkerPunct` | Combines punctuation with type info | "@ * PER * Larry Page @ and ... # ^ ORG ^ Google #" |

Sources: [flair/models/relation_classifier_model.py:70-199]()

### How Encoding Works

For the sentence "Larry Page and Sergey Brin founded Google", the relation extraction system generates different encodings for each potential entity pair relationship:

```mermaid
flowchart LR
    subgraph "Original Sentence"
        original["Larry Page and Sergey Brin founded Google"]
    end
    
    subgraph "Entity Recognition"
        ner["Larry Page (PER) and Sergey Brin (PER) founded Google (ORG)"]
    end
    
    subgraph "Encoded Sentences (using TypedEntityMarker)"
        enc1["[HEAD-PER] Larry Page [/HEAD-PER] and Sergey Brin founded [TAIL-ORG] Google [/TAIL-ORG]"]
        enc2["Larry Page and [HEAD-PER] Sergey Brin [/HEAD-PER] founded [TAIL-ORG] Google [/TAIL-ORG]"]
    end
    
    original --> ner
    ner --> enc1
    ner --> enc2
```

Sources: [flair/models/relation_classifier_model.py:135-146](). [flair/models/relation_classifier_model.py:431-515]()

## RelationClassifier Model

The `RelationClassifier` is the main model for relation extraction in Flair. It takes sentences with pre-annotated entities and predicts the relationships between them.

### Key Features

- Supports different encoding strategies for relation classification
- Filters entity pairs based on type, distance, and other criteria
- Handles both single sentences and batch processing
- Can use any document embedding as the underlying representation model

```mermaid
sequenceDiagram
    participant User
    participant Sentence
    participant RelationClassifier
    participant EncodingStrategy
    participant DocumentEmbeddings
    
    User->>Sentence: Annotate entities (NER)
    User->>RelationClassifier: predict(sentence)
    RelationClassifier->>RelationClassifier: _encode_sentence_for_inference()
    RelationClassifier->>EncodingStrategy: encode_head/encode_tail
    EncodingStrategy->>RelationClassifier: Return encoded text
    RelationClassifier->>DocumentEmbeddings: Embed encoded sentences
    DocumentEmbeddings->>RelationClassifier: Return embeddings
    RelationClassifier->>RelationClassifier: Classify relations
    RelationClassifier->>User: Return relations
```

Sources: [flair/models/relation_classifier_model.py:663-741]()

### Initialization Parameters

The `RelationClassifier` accepts several parameters to customize its behavior:

- `embeddings`: Document embeddings to represent encoded sentences
- `label_dictionary`: Dictionary of possible relation types
- `entity_label_types`: Entity types to consider for relations
- `entity_pair_labels`: Valid entity type pairs to consider for relations
- `entity_threshold`: Confidence threshold for considering entities
- `max_allowed_tokens_between_entities`: Limits distance between entities
- `encoding_strategy`: Strategy for encoding entity pairs

Sources: [flair/models/relation_classifier_model.py:247-280]()

## How Relation Extraction Works

The relation extraction process involves several steps:

1. **Entity Annotation**: Sentences are first annotated with entity spans (typically using named entity recognition)
2. **Entity Pair Generation**: Valid pairs of entities are identified as relation candidates
3. **Sentence Encoding**: For each entity pair, a specially encoded sentence is created
4. **Embedding & Classification**: Each encoded sentence is embedded and classified to predict the relation type
5. **Relation Assignment**: Predicted relations are associated with the original entity pairs

```mermaid
flowchart TD
    subgraph "1. Input Processing"
        input["Annotated Sentence"]
        candidates["Entity Pair Candidates"]
    end
    
    subgraph "2. Sentence Transformation"
        transform["transform_sentence()"]
        encoded["EncodedSentence objects"]
    end
    
    subgraph "3. Relation Classification"
        embed["Document Embeddings"]
        classify["Linear Classification Layer"]
        predictions["Relation Type Predictions"]
    end
    
    subgraph "4. Result Assignment"
        assign["Assign predictions to original relations"]
        final["Sentence with relation annotations"]
    end
    
    input --> |"_entity_pair_permutations()"|candidates
    candidates --> |"_encode_sentence()"|transform
    transform --> encoded
    encoded --> |"_get_embedding_for_data_point()"|embed
    embed --> classify
    classify --> predictions
    predictions --> assign
    assign --> final
```

Sources: [flair/models/relation_classifier_model.py:356-516](). [flair/models/relation_classifier_model.py:663-741]()

## Datasets for Relation Extraction

Flair provides several pre-implemented dataset classes for relation extraction:

| Dataset Class | Description | Source |
|---------------|-------------|--------|
| `RE_ENGLISH_SEMEVAL2010` | SemEval-2010 Task 8 relation dataset | [SemEval 2010](https://aclanthology.org/S10-1006.pdf) |
| `RE_ENGLISH_TACRED` | TAC Relation Extraction Dataset | [Stanford TACRED](https://nlp.stanford.edu/projects/tacred/) |
| `RE_ENGLISH_CONLL04` | CoNLL04 relation extraction dataset | GitHub repository cited in code |
| `RE_ENGLISH_DRUGPROT` | Biocreative VII Track 1 for drug/chemical-protein interactions | Zenodo repository |

Sources: [flair/datasets/relation_extraction.py:37-47](). [flair/datasets/relation_extraction.py:224-229](). [flair/datasets/relation_extraction.py:340-342](). [flair/datasets/relation_extraction.py:527-531]()

## Example Usage

Here's a basic example of how to use the relation extraction system:

1. Create a sentence and annotate entities:
```python
from flair.data import Sentence
sentence = Sentence("Larry Page and Sergey Brin founded Google.")
# Add entity annotations (typically from NER tagger)
sentence[0:2].add_label("ner", "PER")
sentence[4:6].add_label("ner", "PER")
sentence[7:8].add_label("ner", "ORG")
```

2. Initialize and use the relation classifier:
```python
from flair.embeddings import TransformerDocumentEmbeddings
from flair.models import RelationClassifier
from flair.data import Dictionary

# Initialize model
embeddings = TransformerDocumentEmbeddings("distilbert-base-uncased")
label_dict = Dictionary(["founded_by", "works_for", "no_relation"])
classifier = RelationClassifier(
    embeddings=embeddings,
    label_dictionary=label_dict,
    label_type="relation",
    entity_label_types="ner"
)

# Predict relations
classifier.predict(sentence)

# Access predicted relations
for relation in sentence.get_relations("relation"):
    print(f"{relation.first.text} -- {relation.get_label().value} --> {relation.second.text}")
```

Sources: [tests/models/test_relation_extractor.py:10-62]()

## Advanced Features

### Entity Pair Filtering

The `RelationClassifier` provides several mechanisms to filter candidate entity pairs:

- **Entity type filtering**: Specify which entity types should be considered (e.g., only PER, ORG, LOC)
- **Entity pair combination filtering**: Specify which entity type combinations are valid (e.g., only PER-ORG pairs)
- **Confidence threshold filtering**: Set minimum confidence score for entities to be considered
- **Distance filtering**: Set maximum token distance between entities
- **Context truncation**: Truncate excess context to focus on the relevant parts

Sources: [flair/models/relation_classifier_model.py:333-353](). [flair/models/relation_classifier_model.py:393-399]()

### Transformer Integration

The `RelationClassifier` can work with transformer models by using `TransformerDocumentEmbeddings`. It can also add special tokens from the encoding strategy to the transformer's vocabulary:

```python
# When using transformer embeddings with special tokens
from flair.embeddings import TransformerDocumentEmbeddings
from flair.models import RelationClassifier
from flair.models.relation_classifier_model import TypedEntityMarker

embeddings = TransformerDocumentEmbeddings("distilbert-base-uncased")
encoding_strategy = TypedEntityMarker(add_special_tokens=True)
classifier = RelationClassifier(
    embeddings=embeddings,
    encoding_strategy=encoding_strategy,
    # other parameters...
)
```

Sources: [flair/models/relation_classifier_model.py:315-328]()

## Implementation Details

### EncodedSentence Class

The `EncodedSentence` class is a specialized version of `Sentence` that indicates a sentence has been properly encoded for relation classification:

```python
class EncodedSentence(Sentence):
    """A Sentence that expresses that a sentence is encoded and compatible with the relation classifier.

    For inference, i.e. `predict` and `evaluate`, the relation classifier internally encodes the sentences.
    Therefore, these functions work with the regular flair sentence objects.
    """
```

Sources: [flair/models/relation_classifier_model.py:37-42]()

### Training Process

For training, the `RelationClassifier` can generate positive examples from annotated relations and negative examples through cross-augmentation:

```mermaid
flowchart TD
    subgraph "Training Data Generation"
        sentence["Sentence with entity and relation annotations"]
        positive["Positive examples from gold relations"]
        negative["Negative examples from other entity pairs"]
        all["Complete training set"]
    end
    
    subgraph "Model Training"
        embedding["Document embedding of encoded sentences"]
        loss["Loss computation"]
        update["Parameter update"]
    end
    
    sentence --> |"cross_augmentation = True"|positive
    sentence --> |"cross_augmentation = True"|negative
    positive --> all
    negative --> all
    all --> embedding
    embedding --> loss
    loss --> update
```

Sources: [flair/models/relation_classifier_model.py:548-571]()

## Conclusion

Flair's relation extraction system provides a flexible and powerful approach to identifying relationships between entities in text. By using various encoding strategies and filtering mechanisms, it can be adapted to different domains and relationship types. The system is designed to work with pre-annotated entities and can be integrated with other components of the Flair NLP library such as named entity recognition.

---

# Page: Entity Linking

# Entity Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/entity_mention_linking.py](flair/models/entity_mention_linking.py)
- [flair/models/prefixed_tagger.py](flair/models/prefixed_tagger.py)
- [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md](resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md)
- [tests/test_augmentation.py](tests/test_augmentation.py)
- [tests/test_biomedical_entity_linking.py](tests/test_biomedical_entity_linking.py)

</details>



## Purpose and Scope

This document covers the entity linking system in Flair, which enables mapping entity mentions in text to standardized identifiers in knowledge bases or dictionaries. Entity linking follows named entity recognition (NER) in the NLP pipeline, taking already identified entities and resolving them to canonical identifiers.

The Flair entity linking system is particularly robust for biomedical domains, supporting entity types like diseases, genes, chemicals, and species through specialized models and dictionaries.

For information about first identifying entities in text, see [Sequence Tagging](#3.1), which must be performed before entity linking.

## Overview of Entity Linking

Entity linking (also known as entity normalization or grounding) is the task of matching entity mentions in text to their corresponding entries in knowledge bases or ontologies. For example, linking the disease mention "Lou Gehrig's disease" to its standardized identifier "MESH:D000690" (amyotrophic lateral sclerosis) in the Medical Subject Headings (MeSH) ontology.

```mermaid
flowchart TD
    subgraph "Entity Linking Process"
        A["Text with Entity Mentions"] --> B["Entity Preprocessing"]
        B --> C["Candidate Generation"]
        C --> D["Entity Ranking"]
        D --> E["Final Entity Links"]
    end
```

Sources: [flair/models/entity_mention_linking.py:667-830]()

## Architecture

The Flair entity linking system consists of four main components:

1. **EntityMentionLinker**: The main model class that coordinates the linking process
2. **EntityPreprocessor**: Prepares entity mentions for matching
3. **CandidateSearchIndex**: Generates and ranks candidate entries from dictionaries
4. **EntityLinkingDictionary**: Contains the knowledge base mappings

```mermaid
classDiagram
    class EntityMentionLinker {
        +candidate_generator: CandidateSearchIndex
        +preprocessor: EntityPreprocessor
        +dictionary: EntityLinkingDictionary
        +predict()
        +extract_entities_mentions()
    }
    
    class EntityPreprocessor {
        <<abstract>>
        +process_mention()
        +process_entity_name()
        +initialize()
    }
    
    class BioSynEntityPreprocessor {
        +lowercase: bool
        +remove_punctuation: bool
    }
    
    class Ab3PEntityPreprocessor {
        +preprocessor: EntityPreprocessor
        +abbreviation_dict: dict
    }
    
    class CandidateSearchIndex {
        <<abstract>>
        +index()
        +search()
    }
    
    class ExactMatchCandidateSearchIndex {
        +name_to_id_index: dict
    }
    
    class SemanticCandidateSearchIndex {
        +embeddings: dict
        +hybrid_search: bool
        +sparse_weight: float
    }
    
    class EntityLinkingDictionary {
        +candidates: list
        +database_name: str
    }
    
    EntityPreprocessor <|-- BioSynEntityPreprocessor
    EntityPreprocessor <|-- Ab3PEntityPreprocessor
    CandidateSearchIndex <|-- ExactMatchCandidateSearchIndex
    CandidateSearchIndex <|-- SemanticCandidateSearchIndex
    
    EntityMentionLinker --> EntityPreprocessor
    EntityMentionLinker --> CandidateSearchIndex
    EntityMentionLinker --> EntityLinkingDictionary
```

Sources: [flair/models/entity_mention_linking.py:152-666](), [flair/models/entity_mention_linking.py:667-682]()

## Entity Mention Linker

The `EntityMentionLinker` is the main class that integrates all components of the entity linking system. It processes sentences with pre-tagged entities, links these entities to knowledge base entries, and adds the resulting canonical identifiers as labels to the original entities.

```mermaid
sequenceDiagram
    participant User
    participant EntityMentionLinker
    participant EntityPreprocessor
    participant CandidateSearchIndex
    participant EntityLinkingDictionary
    
    User->>EntityMentionLinker: predict(sentences)
    
    loop For each sentence
        EntityMentionLinker->>EntityMentionLinker: extract_entities_mentions()
        
        loop For each entity mention
            EntityMentionLinker->>EntityPreprocessor: process_mention(mention)
            EntityPreprocessor-->>EntityMentionLinker: processed_mention
        end
    end
    
    EntityMentionLinker->>CandidateSearchIndex: search(processed_mentions, top_k)
    CandidateSearchIndex-->>EntityMentionLinker: candidate_matches
    
    loop For each match
        EntityMentionLinker->>EntityLinkingDictionary: lookup canonical name
        EntityLinkingDictionary-->>EntityMentionLinker: concept_name
        EntityMentionLinker->>EntityMentionLinker: add label to entity
    end
    
    EntityMentionLinker-->>User: sentences with linked entities
```

The `EntityMentionLinker` can be initialized with different preprocessors and candidate search strategies to accommodate different domains and requirements. It works with entity mentions that have already been tagged in the text (typically by a sequence tagger).

Sources: [flair/models/entity_mention_linking.py:667-830]()

## Entity Preprocessors

Entity preprocessors transform both the entity mentions in text and the entity names in dictionaries to facilitate better matching. Flair provides two main preprocessor implementations:

### BioSynEntityPreprocessor

Performs basic text normalization for entity mentions:
- Lowercasing (optional)
- Punctuation removal (optional)

This preprocessor is based on the "Biomedical Entity Representations with Synonym Marginalization" paper by Sung et al. (2020).

### Ab3PEntityPreprocessor

This preprocessor resolves abbreviations in biomedical texts using the Ab3P (Abbreviation Plus Pseudo-Precision) tool. For example, it can expand "RA" to "rheumatoid arthritis" based on context within the sentence.

```python
from flair.models.entity_mention_linking import BioSynEntityPreprocessor, Ab3PEntityPreprocessor

# Simple preprocessing
preprocessor = BioSynEntityPreprocessor(lowercase=True, remove_punctuation=True)

# With abbreviation resolution (requires pyab3p package)
advanced_preprocessor = Ab3PEntityPreprocessor(preprocessor=BioSynEntityPreprocessor())
```

Sources: [flair/models/entity_mention_linking.py:152-348](), [tests/test_biomedical_entity_linking.py:52-80]()

## Candidate Search Indices

Candidate search indices are responsible for finding potential matches for entity mentions in the dictionary. Flair implements two main strategies:

### ExactMatchCandidateSearchIndex

Uses exact string matching to find dictionary entries that match entity mentions precisely. This is the simplest approach but has limited recall for variants and synonyms not explicitly listed in the dictionary.

### SemanticCandidateSearchIndex

Uses dense and/or sparse vector representations to find semantically similar matches in the dictionary. This approach can match entity mentions even when the exact wording differs from dictionary entries.

The semantic index supports:
- Dense embedding-based matching (using transformer models)
- Sparse vector matching (TF-IDF character n-grams)
- Hybrid matching (combining both approaches)

```mermaid
flowchart LR
    subgraph "Hybrid Semantic Search"
        direction TB
        A["Entity Mention"] --> B["Dense Embedding"]
        A --> C["Sparse Representation"]
        
        B --> D["Dense Similarity Score"]
        C --> E["Sparse Similarity Score"]
        
        D --> F["Weighted Combination"]
        E --> F
        
        F --> G["Ranked Candidate Entities"]
    end
```

Sources: [flair/models/entity_mention_linking.py:352-664]()

## Entity Linking Dictionaries

Dictionaries provide the mapping between entity names/synonyms and their canonical identifiers. Flair includes several pre-configured dictionaries for biomedical entities:

| Dictionary | Entity Type | Source | ID Format |
|------------|-------------|--------|-----------|
| CTD_DISEASES_DICTIONARY | Diseases | Comparative Toxicogenomics Database | MESH:D000xxx |
| CTD_CHEMICALS_DICTIONARY | Chemicals | Comparative Toxicogenomics Database | MESH:D000xxx |
| NCBI_GENE_HUMAN_DICTIONARY | Genes | NCBI Gene | Numeric IDs |
| NCBI_TAXONOMY_DICTIONARY | Species | NCBI Taxonomy | Numeric IDs |

You can also create custom dictionaries for your specific domain by implementing the `EntityLinkingDictionary` interface.

Sources: [flair/models/entity_mention_linking.py:22-28](), [flair/models/entity_mention_linking.py:93-98](), [tests/test_biomedical_entity_linking.py:13-49]()

## Pretrained Models

Flair provides several pretrained entity linking models specialized for biomedical texts:

| Model Name | Entity Type | Dictionary | Abbreviation Resolution |
|------------|-------------|------------|-------------------------|
| disease-linker | Diseases | CTD-Diseases | Yes |
| disease-linker-no-ab3p | Diseases | CTD-Diseases | No |
| chemical-linker | Chemicals | CTD-Chemicals | Yes |
| chemical-linker-no-ab3p | Chemicals | CTD-Chemicals | No |
| gene-linker | Genes | NCBI-Gene | Yes |
| gene-linker-no-ab3p | Genes | NCBI-Gene | No |
| species-linker | Species | NCBI-Taxonomy | Yes |
| species-linker-no-ab3p | Species | NCBI-Taxonomy | No |

These models use different combinations of preprocessors and candidate search strategies optimized for each entity type.

Sources: [flair/models/entity_mention_linking.py:837-859]()

## Usage Examples

### Basic Usage

To perform entity linking, first tag entities in your text using a named entity recognition model, then apply the entity linker:

```python
from flair.data import Sentence
from flair.nn import Classifier
from flair.models import EntityMentionLinker

# Create a sentence
sentence = Sentence("The mutation in the ABCD1 gene causes X-linked adrenoleukodystrophy.")

# Tag entities using a NER model
ner_tagger = Classifier.load("hunflair")
ner_tagger.predict(sentence)

# Link disease entities to a knowledge base
disease_linker = EntityMentionLinker.load("disease-linker")
disease_linker.predict(sentence)

# Link gene entities to a knowledge base
gene_linker = EntityMentionLinker.load("gene-linker")
gene_linker.predict(sentence)

# Print the results
for entity in sentence.get_spans():
    print(entity)
    for label in entity.labels:
        if label.type == "link":
            print(f"  → {label.value}: {label.name}")
```

This would output something like:

```
Span[4:5]: "ABCD1" → Gene (0.9575)
  → 215: abcd1
Span[7:11]: "X-linked adrenoleukodystrophy" → Disease (0.9867)
  → MESH:D000326: x linked adrenoleukodystrophy
```

Sources: [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md:1-50](), [tests/test_biomedical_entity_linking.py:82-98]()

### Advanced Usage

You can also create custom entity linkers with specific configurations:

```python
from flair.models import EntityMentionLinker
from flair.models.entity_mention_linking import BioSynEntityPreprocessor, SimilarityMetric

# Build a custom entity linker
linker = EntityMentionLinker.build(
    model_name_or_path="cambridgeltl/SapBERT-from-PubMedBERT-fulltext",
    label_type="custom_link",
    dictionary_name_or_path="disease",
    hybrid_search=True,
    preprocessor=BioSynEntityPreprocessor(lowercase=True, remove_punctuation=True),
    similarity_metric=SimilarityMetric.COSINE,
    entity_type="disease"
)

# Predict with custom configuration
linker.predict(
    sentences=sentence,
    top_k=5,  # Return top 5 matches
    entity_label_types={"ner": {"disease"}}  # Only link "disease" entities from "ner" layer
)
```

Sources: [flair/models/entity_mention_linking.py:885-898]()

## Integration with Sequence Tagging

Entity linking is typically used after entity recognition (sequence tagging) in an NLP pipeline. Flair provides a seamless integration between the two steps:

```mermaid
flowchart LR
    A["Raw Text"] --> B["SequenceTagger/HunFlair"]
    B --> C["Text with Tagged Entities"]
    C --> D["EntityMentionLinker"]
    D --> E["Text with Linked Entities"]
    
    subgraph "Entity Recognition"
        B
    end
    
    subgraph "Entity Linking"
        D
    end
```

The `EntityMentionLinker` extracts entities based on the labels produced by sequence taggers, supporting both the standard `ner` label type and specialized biomedical label types from HunFlair.

In the biomedical domain, Flair's HunFlair2 model (based on the `PrefixedSequenceTagger`) can be used to tag entities of multiple types, which can then be linked using the appropriate entity linkers.

```python
from flair.nn import Classifier
from flair.models import EntityMentionLinker

# Use HunFlair2 for multi-entity tagging
tagger = Classifier.load("hunflair2")
tagger.predict(sentence)

# Link all supported entity types
for entity_type in ["disease", "gene", "chemical", "species"]:
    linker = EntityMentionLinker.load(f"{entity_type}-linker")
    linker.predict(sentence)
```

Sources: [flair/models/entity_mention_linking.py:732-762](), [flair/models/prefixed_tagger.py:112-190]()

## Performance Considerations

The entity linking process can be computationally intensive, especially when using semantic search with transformer models. Here are some performance considerations:

1. **Batch Processing**: Use batches of sentences for more efficient processing
2. **Hybrid Search**: While hybrid search (dense + sparse) typically achieves the best accuracy, it requires more computation
3. **Abbreviation Resolution**: Using `Ab3PEntityPreprocessor` improves accuracy for biomedical texts but adds processing overhead
4. **Model Size**: The transformer models used for dense embedding can be large; consider using smaller models for resource-constrained environments

To control these tradeoffs, use the appropriate configuration options when initializing or loading entity linkers.

Sources: [flair/models/entity_mention_linking.py:446-456](), [flair/models/entity_mention_linking.py:851-858]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/__init__.py](flair/models/__init__.py)
- [flair/models/multitask_model.py](flair/models/multitask_model.py)
- [flair/nn/__init__.py](flair/nn/__init__.py)
- [flair/nn/decoder.py](flair/nn/decoder.py)
- [flair/trainers/plugins/functional/deepncm_trainer_plugin.py](flair/trainers/plugins/functional/deepncm_trainer_plugin.py)
- [tests/models/test_deepncm_classifier.py](tests/models/test_deepncm_classifier.py)

</details>



## Introduction

This page provides an overview of the advanced capabilities in the Flair NLP library that extend beyond basic text classification and sequence labeling. These features enable more sophisticated natural language processing tasks, including multitask learning, zero-shot classification, prototype-based learning approaches, and more.

For specific details on individual advanced features, see the dedicated pages on [Zero-Shot Learning](#4.1), [Language Model Training](#4.2), [Transformer Integration](#4.3), and [Multitask Learning](#4.4).

## Multitask Learning Architecture

Flair supports multitask learning through the `MultitaskModel` class, which allows multiple NLP tasks to be trained simultaneously with shared parameters across models.

```mermaid
classDiagram
    class MultitaskModel {
        <<Classifier>>
        -tasks: Dict[str, Classifier]
        -loss_factors: Dict[str, float]
        -use_all_tasks: bool
        +forward_loss()
        +predict()
        +evaluate()
        +split_batch_to_task_ids()
    }

    class Classifier {
        <<abstract>>
        +forward_loss()
        +predict()
        +evaluate()
    }

    MultitaskModel o-- "n" Classifier: Contains

    class TextClassifier {
        <<Classifier>>
    }

    class SequenceTagger {
        <<Classifier>>
    }

    class RelationExtractor {
        <<Classifier>>
    }

    Classifier <|-- TextClassifier
    Classifier <|-- SequenceTagger
    Classifier <|-- RelationExtractor
```

The `MultitaskModel` acts as a container for multiple task-specific models that can be trained jointly while sharing components like embeddings. Key features include:

- Task identification via `multitask_id` labels in sentences
- Weighted loss functions across tasks
- Flexible parameter sharing by passing the same embedding objects to different models

Sources: [flair/models/multitask_model.py:18-302]()

## Prototype-Based Decoders

Flair implements several prototype-based decoders that enable more efficient and interpretable classification by comparing embeddings to learned prototypes rather than using traditional linear layers.

### PrototypicalDecoder

The `PrototypicalDecoder` implements classification through learned prototype vectors:

```mermaid
flowchart TD
    subgraph "PrototypicalDecoder"
        A["Input Embeddings"] --> B["Optional Metric Space Decoder"]
        B --> C["Distance Calculation"]
        D["Prototype Vectors"] --> C
        E["Optional Prototype Radii"] --> C
        C --> F["Negative Distance as Score"]
        F --> G["Output Scores"]
    end
```

Features include:
- Multiple distance functions: Euclidean, cosine, hyperbolic, etc.
- Optional prototype radius for flexible decision boundaries
- Different learning modes for prototypes and embeddings

Sources: [flair/nn/decoder.py:21-123]()

### DeepNCM Decoder

The `DeepNCMDecoder` (Deep Nearest Class Mean) implements a prototype-based classification approach where each class is represented by a learned prototype in the embedding space:

```mermaid
flowchart TD
    subgraph "DeepNCMDecoder"
        A["Input Document"] --> B["Embeddings"]
        B --> C["Optional Encoder"]
        C --> D["Distance to Class Prototypes"]
        E["Class Prototypes"] --> D
        D --> F["Negative Distance as Score"]
        G["True Labels"] --> H["Prototype Updates"]
        C --> H
        H --> E
    end
```

Key features:
- Different prototype update methods:
  - Online: Incrementally updates prototypes with each batch
  - Condensation: Resets class counts each epoch for balanced updates
  - Decay: Uses exponential moving average for prototype updates
- Optional encoder network before prototype comparison
- Can be used with any document-level task

Sources: [flair/nn/decoder.py:126-343](), [tests/models/test_deepncm_classifier.py:15-232](), [flair/trainers/plugins/functional/deepncm_trainer_plugin.py:10-42]()

### LabelVerbalizerDecoder

The `LabelVerbalizerDecoder` enables direct comparison between document embeddings and label embeddings:

```mermaid
flowchart TD
    subgraph "LabelVerbalizerDecoder"
        A["Input Document"] --> B["Document Embeddings"]
        C["Label Names"] --> D["Label Embedding Model"]
        D --> E["Label Embeddings"]
        B --> F["Similarity Calculation"]
        E --> F
        F --> G["Output Scores"]
    end
```

This decoder:
- Verbalizes labels (e.g., "B-PER" becomes "begin person")
- Embeds labels using the same embedding model
- Calculates similarity scores between inputs and label embeddings
- Is particularly useful for zero-shot approaches

Sources: [flair/nn/decoder.py:345-437]()

## Integration with Training System

Advanced decoders in Flair integrate with the training system through specialized plugins like `DeepNCMPlugin`:

```mermaid
sequenceDiagram
    participant Model as DeepNCMClassifier
    participant Trainer as ModelTrainer
    participant Plugin as DeepNCMPlugin
    participant Decoder as DeepNCMDecoder

    Note over Model,Decoder: Setup Phase
    Trainer->>Plugin: attach_to(trainer)
    
    Note over Model,Decoder: Training Loop
    Trainer->>Model: forward_loss(batch)
    Model->>Decoder: forward(embeddings, labels)
    Decoder-->>Model: class scores
    
    Trainer->>Plugin: after_training_batch()
    Plugin->>Decoder: update_prototypes()
    
    Trainer->>Plugin: after_training_epoch()
    Plugin->>Decoder: reset counts (if condensation)
```

The plugin system enables specialized behavior needed by advanced models without modifying the core training loop. For DeepNCM specifically, the plugin:
- Updates prototypes after each batch
- Resets class counts after each epoch when using the condensation update method
- Works with both single-task and multitask scenarios

Sources: [flair/trainers/plugins/functional/deepncm_trainer_plugin.py:10-42]()

## Code Structure Relationship

This diagram shows how the advanced features in Flair relate to the core components:

```mermaid
classDiagram
    class Classifier {
        <<abstract>>
        +forward_loss()
        +predict()
        +evaluate()
    }

    class MultitaskModel {
        -tasks: Dict[str, Classifier]
        -loss_factors: Dict[str, float]
        +forward_loss()
        +predict()
    }

    class TextClassifier {
        -embeddings
        -decoder
        +forward_loss()
        +predict()
    }

    class Decoder {
        <<abstract>>
        +forward()
    }

    class DeepNCMDecoder {
        -encoder
        -class_prototypes
        -class_counts
        +update_prototypes()
        +get_prototype()
        +get_closest_prototypes()
    }

    class PrototypicalDecoder {
        -prototype_vectors
        -prototype_radii
        -distance
        +forward()
    }

    class LabelVerbalizerDecoder {
        -label_embedding
        -verbalized_labels
        +forward()
        +verbalize_labels()
    }

    class TrainerPlugin {
        <<abstract>>
        +hook()
    }

    class DeepNCMPlugin {
        +after_training_epoch()
        +after_training_batch()
    }

    Classifier <|-- MultitaskModel
    Classifier <|-- TextClassifier
    TextClassifier --> Decoder
    Decoder <|-- DeepNCMDecoder
    Decoder <|-- PrototypicalDecoder
    Decoder <|-- LabelVerbalizerDecoder
    TrainerPlugin <|-- DeepNCMPlugin
    DeepNCMPlugin --> DeepNCMDecoder: Updates
```

Sources: [flair/nn/__init__.py:1-14](), [flair/models/__init__.py:1-41]()

## Example: Creating a Multitask Model

The following example shows how to create a multitask model that performs both NER and sentiment analysis:

```python
# Create individual models
ner_model = SequenceTagger(
    embeddings=embeddings,
    tag_dictionary=ner_dictionary,
    tag_type="ner"
)

sentiment_model = TextClassifier(
    embeddings=embeddings,  # same embeddings object = parameter sharing
    label_dictionary=sentiment_dictionary,
    label_type="sentiment"
)

# Combine into multitask model
multitask_model = MultitaskModel(
    models=[ner_model, sentiment_model],
    task_ids=["ner", "sentiment"],
    loss_factors=[1.0, 0.5],  # weight NER task more heavily
    use_all_tasks=True  # train each sentence on all applicable tasks
)
```

To train this model, each sentence needs a `multitask_id` label indicating which task(s) it belongs to.

Sources: [flair/models/multitask_model.py:18-70]()

## Example: Creating a DeepNCM Classifier

```python
# Create the DeepNCM decoder
deepncm_decoder = DeepNCMDecoder(
    label_dictionary=label_dict,
    embeddings_size=embeddings.embedding_length,
    use_encoder=True,
    encoding_dim=128, 
    mean_update_method="online"
)

# Create the model with the decoder
classifier = TextClassifier(
    embeddings=embeddings,
    label_dictionary=label_dict,
    label_type="class",
    decoder=deepncm_decoder
)

# Train with the DeepNCM plugin
trainer = ModelTrainer(classifier, corpus)
trainer.train(
    "output/path",
    plugins=[DeepNCMPlugin()],
    learning_rate=1e-4,
    mini_batch_size=32
)
```

The `DeepNCMPlugin` ensures that the prototypes are updated properly during training.

Sources: [tests/models/test_deepncm_classifier.py:40-65](), [tests/models/test_deepncm_classifier.py:156-165]()

## Summary

The advanced features in Flair enable sophisticated NLP capabilities beyond standard classification and tagging:

| Feature | Description | Key Classes |
|---------|-------------|-------------|
| Multitask Learning | Train multiple tasks with shared parameters | `MultitaskModel` |
| Prototype-Based Classification | Use distance to prototypes instead of linear layers | `PrototypicalDecoder`, `DeepNCMDecoder` |
| Label Verbalization | Compare embeddings directly to verbalized labels | `LabelVerbalizerDecoder` |
| Trainer Plugins | Extend training loop with specialized behavior | `DeepNCMPlugin`, other plugins |

These advanced features can be combined in various ways to create sophisticated NLP systems tailored to specific use cases and requirements.

---

# Page: Zero-Shot Learning

# Zero-Shot Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md](resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md)

</details>



## Purpose and Scope

This document explains Flair's zero-shot learning capabilities, which allow NLP models to perform classification and sequence labeling tasks with little or no task-specific training data. We cover the TARS (Task-Aware Representation of Sentences) approach that enables these capabilities, its implementation through `TARSClassifier` and `TARSTagger` classes, and how to use these models for zero-shot text classification and named entity recognition.

For information about language model training that may complement zero-shot learning, see [Language Model Training](#4.2). For details on multitask learning, which can enhance zero-shot capabilities, see [Multitask Learning](#4.4).

## TARS Architecture Overview

Flair implements zero-shot learning through TARS (Task-Aware Representation of Sentences), introduced by Halder et al. (2020). TARS represents tasks in natural language, enabling a model to generalize to unseen classes or tasks.

```mermaid
graph TD
    subgraph "TARS Architecture"
        Model --> Classifier
        Classifier --> FewshotClassifier["FewshotClassifier"]
        FewshotClassifier --> TARSClassifier["TARSClassifier"]
        FewshotClassifier --> TARSTagger["TARSTagger"]
        
        TARSClassifier --> ZSC["predict_zero_shot()"]
        TARSTagger --> ZST["predict_zero_shot()"]
        
        FewshotClassifier --> Task["add_and_switch_to_new_task()"]
    end
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:1-246]()

### Class Hierarchy and Implementation

TARS models extend the standard Flair model hierarchy with specialized capabilities for zero-shot learning:

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +label_type: str
        +forward_loss()
        +evaluate()
        +save()
        +load()
    }
    
    class Classifier {
        <<abstract>>
        +predict()
    }
    
    class FewshotClassifier {
        +predict_zero_shot()
        +add_and_switch_to_new_task()
        +list_existing_tasks()
        +switch_to_task()
    }
    
    class TARSClassifier {
        +load(model_name: str)
        +predict_zero_shot(sentence, labels)
    }
    
    class TARSTagger {
        +load(model_name: str)
        +predict_zero_shot(sentence, labels)
    }
    
    Model <|-- Classifier
    Classifier <|-- FewshotClassifier
    FewshotClassifier <|-- TARSClassifier
    FewshotClassifier <|-- TARSTagger
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:6-7](), [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:14-15](), [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:58-59]()

## Zero-Shot Text Classification

Zero-shot text classification allows classifying text into arbitrary categories without training data for those specific categories.

### How It Works

```mermaid
sequenceDiagram
    participant User
    participant TARSClassifier
    participant InternalRepresentation as "Task-Aware Representation"
    participant Prediction
    
    User->>TARSClassifier: Load pre-trained model
    User->>TARSClassifier: Define classes in natural language (e.g. "happy", "sad")
    User->>TARSClassifier: Provide text to classify
    TARSClassifier->>InternalRepresentation: Create task-aware representations
    InternalRepresentation->>Prediction: Match text to most likely class
    Prediction->>User: Return predicted class
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:11-48]()

### Using Zero-Shot Classification

To use a pre-trained TARS model for zero-shot text classification:

1. Load the pre-trained TARS model
2. Prepare your text as a `Sentence` object
3. Define classes in natural language
4. Use `predict_zero_shot()` to classify the text

Example usage:

```python
from flair.models import TARSClassifier
from flair.data import Sentence

# Load pre-trained model
tars = TARSClassifier.load('tars-base')

# Prepare text
sentence = Sentence("I am so glad you liked it!")

# Define classes
classes = ["happy", "sad"]

# Predict
tars.predict_zero_shot(sentence, classes)
print(sentence)  # Output: Sentence: "I am so glad you liked it!" → happy (0.8667)
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:20-44]()

## Zero-Shot Named Entity Recognition

Similar to text classification, TARS enables zero-shot named entity recognition, where entity types can be defined in natural language without task-specific training.

### How It Works

```mermaid
sequenceDiagram
    participant User
    participant TARSTagger
    participant EntityRepresentation as "Entity Type Representation"
    participant Prediction
    
    User->>TARSTagger: Load pre-trained NER model
    User->>TARSTagger: Define entity types (e.g. "Person", "City")
    User->>TARSTagger: Provide text with entities
    TARSTagger->>EntityRepresentation: Create entity type representations
    EntityRepresentation->>Prediction: Identify and classify entities
    Prediction->>User: Return labeled entities
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:50-92]()

### Using Zero-Shot NER

To use a pre-trained TARS model for zero-shot named entity recognition:

1. Load the pre-trained TARS NER model
2. Prepare your text as a `Sentence` object
3. Define entity types in natural language
4. Add and switch to a new task with these entity types
5. Use `predict()` to identify and label entities

Example usage:

```python
from flair.models import TARSTagger
from flair.data import Sentence

# Load pre-trained model
tars = TARSTagger.load('tars-ner')

# Prepare text
sentence = Sentence("Bayern Munich played against Real Madrid")

# Define entity types
labels = ["Soccer Team", "City", "Person"]
tars.add_and_switch_to_new_task('task 1', labels, label_type='ner')

# Predict
tars.predict(sentence)
print(sentence.to_tagged_string("ner"))
# Output: "Bayern Munich/Soccer Team played against Real Madrid/Soccer Team"
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:54-89]()

## Training TARS Models

While pre-trained TARS models work for many zero-shot scenarios, you can train your own models for improved performance on specific domains.

### Training Workflow

```mermaid
flowchart TD
    A["Start with pre-trained\nTARS model or train from scratch"] --> B["Define label names\nin natural language"]
    B --> C["Prepare corpus"]
    C --> D["Define label type"]
    D --> E["Create label dictionary"]
    E --> F["Add and switch to new task"]
    F --> G["Initialize ModelTrainer"]
    G --> H["Train model"]
    
    I["Optional: Train on\nadditional datasets"] --> J["Load trained model"]
    J --> K["Prepare new corpus"]
    K --> L["Define new label type"]
    L --> M["Create new label dictionary"]
    M --> N["Add and switch to new task"]
    N --> O["Initialize ModelTrainer"]
    O --> P["Train on new dataset"]
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:93-199]()

### Training with One Dataset

Training a TARS model with one dataset:

1. Start with a pre-trained TARS model or initialize a new one
2. Define descriptive label names in natural language
3. Prepare your corpus
4. Define label type and create label dictionary
5. Add and switch to a new task
6. Initialize model trainer and train

Example:

```python
from flair.data import Corpus
from flair.datasets import TREC_6
from flair.models import TARSClassifier
from flair.trainers import ModelTrainer

# Define descriptive label names
label_name_map = {
    'ENTY': 'question about entity',
    'DESC': 'question about description',
    # etc.
}

# Prepare corpus
corpus = TREC_6(label_name_map=label_name_map)
label_type = 'question_class'
label_dict = corpus.make_label_dictionary(label_type=label_type)

# Initialize model
tars = TARSClassifier.load("tars-base")
# Or train from scratch: tars = TARSClassifier(embeddings="bert-base-uncased")

# Add and switch to new task
tars.add_and_switch_to_new_task(
    task_name="question classification",
    label_dictionary=label_dict,
    label_type=label_type
)

# Train
trainer = ModelTrainer(tars, corpus)
trainer.train(
    base_path='resources/taggers/trec',
    learning_rate=0.02,
    mini_batch_size=16,
    max_epochs=10
)
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:98-152]()

### Training with Multiple Datasets

Training on multiple datasets improves zero-shot performance:

1. Load a previously trained TARS model
2. Prepare a new corpus
3. Define label type and create label dictionary
4. Add and switch to a new task for the new dataset
5. Initialize model trainer and train

Example:

```python
from flair.datasets import GO_EMOTIONS
from flair.models import TARSClassifier
from flair.trainers import ModelTrainer

# Load trained model
tars = TARSClassifier.load('resources/taggers/trec/best-model.pt')

# Prepare new corpus
new_corpus = GO_EMOTIONS()
label_type = "emotion"
label_dict = new_corpus.make_label_dictionary(label_type=label_type)

# Switch to new task
tars.add_and_switch_to_new_task(
    "GO_EMOTIONS",
    label_dictionary=label_dict,
    label_type=label_type
)

# Train
trainer = ModelTrainer(tars, new_corpus)
trainer.train(
    base_path='resources/taggers/go_emotions',
    learning_rate=0.02,
    mini_batch_size=16,
    max_epochs=10
)
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:159-198]()

## Managing Multiple Tasks in TARS

TARS can handle multiple tasks in a single model and switch between them as needed.

### Workflow for Task Management

```mermaid
flowchart TD
    A["Load TARS model"] --> B["List existing tasks\ntars.list_existing_tasks()"]
    B --> C["Switch to task\ntars.switch_to_task(task_name)"]
    C --> D["Make predictions for current task\ntars.predict(sentence)"]
    
    E["Add new task\ntars.add_and_switch_to_new_task(...)"] --> F["Train on new task"]
    F --> C
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:206-234]()

### Switching Between Tasks

Example of switching between tasks:

```python
# Load model
tars = TARSClassifier.load('tars-base')

# List existing tasks
existing_tasks = tars.list_existing_tasks()
print(f"Existing tasks are: {existing_tasks}")

# Switch to a task
tars.switch_to_task("GO_EMOTIONS")

# Make predictions for current task
sentence = Sentence("I absolutely love this!")
tars.predict(sentence)
print(sentence)
```

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:213-234]()

## Limitations and Best Practices

When using zero-shot learning in Flair:

1. Performance varies depending on how well the class names describe the actual labels
2. Using descriptive label names (e.g., "question about entity" instead of "ENTY") improves performance
3. Training on multiple datasets generally improves zero-shot capabilities
4. Zero-shot prediction works well for many cases but is not always accurate
5. Pre-trained models may have biases from their training data

Sources: [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:48](), [resources/docs/TUTORIAL_10_TRAINING_ZERO_SHOT_MODEL.md:113-120]()

---

# Page: Language Model Training

# Language Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/language_model.py](flair/models/language_model.py)
- [flair/trainers/language_model_trainer.py](flair/trainers/language_model_trainer.py)
- [flair/training_utils.py](flair/training_utils.py)
- [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md](resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md)
- [resources/docs/TUTORIAL_EMBEDDINGS_OVERVIEW.md](resources/docs/TUTORIAL_EMBEDDINGS_OVERVIEW.md)
- [resources/docs/embeddings/ONE_HOT_EMBEDDINGS.md](resources/docs/embeddings/ONE_HOT_EMBEDDINGS.md)
- [tests/test_language_model.py](tests/test_language_model.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page provides a detailed guide on training custom character-level language models in Flair. These language models serve as the foundation for Flair Embeddings, which are a key component of Flair's high-performance NLP capabilities. For information about using pre-trained language models as embeddings, see [Embeddings System](#2.3).

## Overview of Language Models in Flair

Flair's language models are character-level recurrent neural networks that predict the next character in a sequence. They can be trained in either forward or backward direction, creating context-sensitive representations of text.

```mermaid
flowchart LR
    subgraph "Language Model Architecture"
        input["Character Input"] --> encoder["Encoder\n(Embedding Layer)"]
        encoder --> rnn["RNN Layer\n(LSTM/GRU)"]
        rnn --> proj["Projection Layer\n(Optional)"]
        proj --> decoder["Decoder\n(Output Layer)"]
        decoder --> output["Character Prediction"]
    end
```

Sources: [flair/models/language_model.py:14-104]()

The `LanguageModel` class forms the core of Flair's language modeling capabilities. It consists of:

- A character dictionary that maps characters to indices
- An embedding layer that converts character indices to dense vectors
- Recurrent layers (LSTM by default) that process the sequence
- A projection layer (optional) for dimension reduction
- A decoder layer that outputs probabilities for the next character

### Forward vs. Backward Models

Flair trains both forward and backward language models:

- **Forward models** predict the next character in a sequence reading from left to right
- **Backward models** predict the next character reading from right to left

Training both directions enables the creation of contextual embeddings that capture information from both past and future contexts.

```mermaid
flowchart LR
    subgraph "Forward & Backward Language Models"
        input["Input Text: 'Hello'"]
        
        subgraph fm["Forward Model"]
            direction LR
            f1["H"] --> f2["e"] --> f3["l"] --> f4["l"] --> f5["o"]
            f1 -..-> fp1["Predict 'e'"]
            f2 -..-> fp2["Predict 'l'"]
            f3 -..-> fp3["Predict 'l'"]
            f4 -..-> fp4["Predict 'o'"]
        end
        
        subgraph bm["Backward Model"]
            direction RL
            b5["o"] --> b4["l"] --> b3["l"] --> b2["e"] --> b1["H"]
            b5 -..-> bp5["Predict 'l'"]
            b4 -..-> bp4["Predict 'l'"]
            b3 -..-> bp3["Predict 'e'"]
            b2 -..-> bp2["Predict 'H'"]
        end
        
        input --> fm
        input --> bm
    end
```

Sources: [flair/models/language_model.py:34](), [flair/trainers/language_model_trainer.py:101-151]()

## Preparing a Training Corpus

Training a language model requires a properly structured corpus. The `TextCorpus` class expects the following folder structure:

```
corpus/
corpus/train/           # Contains multiple training splits
corpus/train/train_split_1
corpus/train/train_split_2
...
corpus/valid.txt        # Validation data
corpus/test.txt         # Test data
```

Splitting training data into multiple files allows Flair to handle large corpora that may not fit into memory at once.

```mermaid
classDiagram
    class TextCorpus {
        +Dictionary dictionary
        +bool forward
        +bool split_on_char
        +str document_delimiter
        +TextDataset train
        +tensor valid
        +tensor test
    }
    
    class TextDataset {
        +Path path
        +Dictionary dictionary
        +bool split_on_char
        +bool forward
        +bool expand_vocab
        +str document_delimiter
        +list~Path~ files
        +__getitem__() tensor
    }
    
    TextCorpus --> TextDataset : contains
    TextCorpus --> "1" Dictionary : uses
```

Sources: [flair/trainers/language_model_trainer.py:26-89](), [flair/trainers/language_model_trainer.py:101-151]()

### Corpus Preprocessing Considerations

- Language models in Flair operate at the character level by default
- The corpus should be provided in plain text format
- Document separators (default: newline character) can be customized
- For large datasets, splitting into multiple files improves training efficiency

## Training a Language Model

The training process is managed by the `LanguageModelTrainer` class, which handles the optimization process, learning rate scheduling, and model evaluation.

```mermaid
sequenceDiagram
    participant User
    participant Trainer as LanguageModelTrainer
    participant Model as LanguageModel
    participant Corpus as TextCorpus
    
    User->>Model: Create LanguageModel
    User->>Corpus: Create TextCorpus
    User->>Trainer: Create LanguageModelTrainer(model, corpus)
    User->>Trainer: train(base_path, parameters)
    
    loop For each epoch
        loop For each split in corpus.train
            Trainer->>Corpus: Get batch data
            Trainer->>Model: Forward pass
            Trainer->>Model: Backward pass & optimize
        end
        Trainer->>Model: Evaluate on validation set
        opt If best model so far
            Trainer->>Model: Save model
        end
    end
    
    Trainer->>Model: Final evaluation on test set
```

Sources: [flair/trainers/language_model_trainer.py:154-394]()

### Basic Training Example

Here's how to train a language model in Flair:

```python
from flair.data import Dictionary
from flair.models import LanguageModel
from flair.trainers.language_model_trainer import LanguageModelTrainer, TextCorpus

# 1. Load or create a character dictionary
dictionary = Dictionary.load('chars')

# 2. Initialize a language model
language_model = LanguageModel(
    dictionary=dictionary,
    is_forward_lm=True,        # Forward language model
    hidden_size=1024,          # Size of hidden layers
    nlayers=2,                 # Number of recurrent layers
    embedding_size=100,        # Character embedding size
    dropout=0.1                # Dropout rate
)

# 3. Prepare corpus
corpus = TextCorpus(
    '/path/to/corpus',
    dictionary,
    is_forward_lm=True,
    character_level=True
)

# 4. Train the model
trainer = LanguageModelTrainer(language_model, corpus)
trainer.train(
    'output/path',             # Where to save models
    sequence_length=250,       # Length of text sequences for training
    mini_batch_size=100,       # Batch size
    max_epochs=10,             # Maximum number of training epochs
    learning_rate=20,          # Initial learning rate
    patience=10,               # Patience for learning rate adjustment
    checkpoint=True            # Enable checkpointing
)
```

Sources: [flair/trainers/language_model_trainer.py:180-394](), [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md:42-74]()

### Important Training Parameters

| Parameter | Description | Recommended Value |
|-----------|-------------|------------------|
| `sequence_length` | Length of character sequences for training | 250-500 |
| `mini_batch_size` | Number of sequences in each batch | 50-100 |
| `learning_rate` | Initial learning rate | 20 |
| `anneal_factor` | Factor to reduce learning rate when validation loss plateaus | 0.25-0.5 |
| `patience` | How many evaluation steps without improvement before reducing learning rate | 10-25 |
| `max_epochs` | Maximum number of training epochs | Depends on corpus size |
| `checkpoint` | Whether to save checkpoints during training | True for long training |

Sources: [flair/trainers/language_model_trainer.py:180-195](), [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md:76-79]()

## Model Evaluation and Generation

During training, the model is evaluated on the validation set after each epoch. The model with the lowest validation loss is saved as the best model.

The trainer also periodically generates sample text from the model to provide qualitative feedback on the training progress.

```mermaid
flowchart LR
    subgraph "Language Model Evaluation & Generation"
        eval["Evaluation"]
        gen["Text Generation"]
        perp["Perplexity Calculation"]
        
        eval --> |"Calculate validation loss"| loss["Loss Value"]
        gen --> |"Sample characters"| text["Generated Text"]
        perp --> |"Measure probability"| score["Perplexity Score"]
        
        loss --> |"Lower is better"| quality["Model Quality"]
        text --> |"Human evaluation"| quality
        score --> |"Lower is better"| quality
    end
```

Sources: [flair/models/language_model.py:293-370](), [flair/models/language_model.py:372-395]()

## Fine-tuning Existing Language Models

Instead of training from scratch, you can fine-tune an existing language model for your specific domain:

```python
# Load an existing language model
from flair.embeddings import FlairEmbeddings
language_model = FlairEmbeddings('news-forward', decoder=True).lm

# Create corpus for fine-tuning
corpus = TextCorpus(
    '/path/to/domain/corpus',
    language_model.dictionary,  # Use the same dictionary
    language_model.is_forward_lm,  # Same direction (forward/backward)
    character_level=True
)

# Fine-tune
trainer = LanguageModelTrainer(language_model, corpus)
trainer.train(
    'output/path',
    sequence_length=250,
    mini_batch_size=100,
    learning_rate=20,  # Can use a lower learning rate for fine-tuning
    patience=5,  # Can use lower patience for fine-tuning
    checkpoint=True
)
```

Sources: [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md:189-226]()

## Working with Non-Latin Alphabets

For non-Latin alphabets, you need to create a custom character dictionary before training:

1. Create an empty dictionary
2. Process your corpus to identify all unique characters
3. Add characters to the dictionary with appropriate frequency thresholds
4. Save the dictionary for use in training

This is particularly important for languages with large character sets like Chinese, Japanese, or Arabic.

Sources: [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md:102-176]()

## Using Trained Models as Embeddings

After training, the language model can be used to create Flair embeddings:

```python
from flair.embeddings import FlairEmbeddings
from flair.data import Sentence

# Initialize embeddings using your trained model
embeddings = FlairEmbeddings('/path/to/your/model/best-lm.pt')

# Create a sentence
sentence = Sentence('Example sentence to embed.')

# Embed the sentence
embeddings.embed(sentence)

# Access token embeddings
for token in sentence:
    print(token.text, token.embedding.shape)
```

Sources: [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md:83-96]()

## Integration with Flair's Embedding System

The trained language models become part of Flair's embedding ecosystem, enabling their use in any downstream task.

```mermaid
flowchart TD
    subgraph "Language Model to Embeddings Pipeline"
        corpus["Text Corpus"] --> training["Language Model Training"]
        training --> model["Trained LM\n(best-lm.pt)"]
        model --> flairEmb["FlairEmbeddings"]
        flairEmb --> stackedEmb["StackedEmbeddings"]
        flairEmb --> token["Token Representation"]
        
        stackedEmb --> downstream["Downstream NLP Tasks"]
        token --> downstream
    end
    
    subgraph "Downstream Tasks" 
        downstream --> ner["Named Entity Recognition"]
        downstream --> pos["Part-of-Speech Tagging"]
        downstream --> classification["Text Classification"]
        downstream --> other["Other Tasks"]
    end
```

Sources: [flair/models/language_model.py:191-212](), [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md:83-96]()

## Performance Considerations

Training language models is computationally intensive. For good results, consider the following:

- Use a GPU with sufficient VRAM (at least 8GB recommended)
- Larger models (higher `hidden_size` and `nlayers`) generally perform better but require more resources
- Training typically takes multiple days or even weeks for large corpora
- For large corpora, split the training data into multiple files
- Use checkpointing (`checkpoint=True`) to resume training if interrupted
- Monitor memory usage and adjust `mini_batch_size` and `sequence_length` accordingly

Sources: [flair/trainers/language_model_trainer.py:180-195](), [resources/docs/TUTORIAL_9_TRAINING_LM_EMBEDDINGS.md:76-79]()

---

# Page: Transformer Integration

# Transformer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/embeddings/transformer.py](flair/embeddings/transformer.py)

</details>



This page documents how Flair integrates with transformer models from Hugging Face's transformers library. Transformer integration provides powerful contextual embeddings that can be used at both token and document level for various NLP tasks. For information about using these embeddings in zero-shot learning scenarios, see [Zero-Shot Learning](#4.1), and for details on training custom language models, see [Language Model Training](#4.2).

## Overview

Flair implements transformer integration through a flexible embedding system that allows users to leverage pre-trained transformer models like BERT, RoBERTa, XLM, T5, and others. These embeddings can be used as either token-level embeddings, document-level embeddings, or both simultaneously.

```mermaid
flowchart TB
    subgraph "Transformer Integration"
        direction TB
        HF["Hugging Face Transformers Library"]
        TB["TransformerBaseEmbeddings"]
        TE["TransformerEmbeddings"]
        ONNX["TransformerOnnxEmbeddings"]
        JIT["TransformerJitEmbeddings"]
        
        HF --> TB
        TB --> TE
        TB --> ONNX
        TB --> JIT
        
        TEW["TransformerJitWordEmbeddings"]
        TED["TransformerJitDocumentEmbeddings"]
        TOW["TransformerOnnxWordEmbeddings"]
        TOD["TransformerOnnxDocumentEmbeddings"]
        
        JIT --> TEW
        JIT --> TED
        ONNX --> TOW
        ONNX --> TOD
    end
    
    subgraph "Flair Embedding System"
        TokenEmbeddings
        DocumentEmbeddings
    end
    
    TEW --> TokenEmbeddings
    TOW --> TokenEmbeddings
    TED --> DocumentEmbeddings
    TOD --> DocumentEmbeddings
    TE --> TokenEmbeddings
    TE --> DocumentEmbeddings
```

Sources: [flair/embeddings/transformer.py:328-1548]()

## Embedding Architecture

The transformer embedding implementation in Flair follows a hierarchical design with a base class that handles common functionality and specialized implementations for different usage scenarios.

```mermaid
classDiagram
    class Embeddings {
        <<abstract>>
        +_add_embeddings_internal()
    }
    
    class TransformerBaseEmbeddings {
        +tokenizer: PreTrainedTokenizer
        +feature_extractor: FeatureExtractionMixin
        +embedding_length: int
        +context_length: int
        +truncate: bool
        +allow_long_sentences: bool
        +prepare_tensors()
        +_forward_tensors()
    }
    
    class TransformerEmbeddings {
        +model: AutoModel
        +layer_indexes: list
        +subtoken_pooling: str
        +cls_pooling: str
        +layer_mean: bool
        +fine_tune: bool
        +forward()
        +export_onnx()
    }
    
    class TransformerOnnxEmbeddings {
        +onnx_model: str
        +session
        +create_session()
        +optimize_model()
        +quantize_model()
    }
    
    class TransformerJitEmbeddings {
        +jit_model: ScriptModule
        +param_names: list
    }
    
    class TokenEmbeddings {
        <<abstract>>
    }
    
    class DocumentEmbeddings {
        <<abstract>>
    }
    
    Embeddings <|-- TransformerBaseEmbeddings
    TransformerBaseEmbeddings <|-- TransformerEmbeddings
    TransformerBaseEmbeddings <|-- TransformerOnnxEmbeddings
    TransformerBaseEmbeddings <|-- TransformerJitEmbeddings
    
    TransformerJitEmbeddings <|-- TransformerJitWordEmbeddings
    TransformerJitEmbeddings <|-- TransformerJitDocumentEmbeddings
    TransformerOnnxEmbeddings <|-- TransformerOnnxWordEmbeddings
    TransformerOnnxEmbeddings <|-- TransformerOnnxDocumentEmbeddings
    
    TokenEmbeddings <|-- TransformerJitWordEmbeddings
    TokenEmbeddings <|-- TransformerOnnxWordEmbeddings
    DocumentEmbeddings <|-- TransformerJitDocumentEmbeddings
    DocumentEmbeddings <|-- TransformerOnnxDocumentEmbeddings
    
    TokenEmbeddings <|-- TransformerEmbeddings
    DocumentEmbeddings <|-- TransformerEmbeddings
```

Sources: [flair/embeddings/transformer.py:328-1534]()

## Core Components

### TransformerBaseEmbeddings

The `TransformerBaseEmbeddings` class is the foundation for all transformer-based embeddings in Flair. It handles:

- Tokenization and input preparation
- Context handling around sentences
- Tensor preparation for model input
- Serialization and deserialization of embeddings

The base class is model-agnostic and delegates the actual embedding computation to its subclasses.

Sources: [flair/embeddings/transformer.py:328-762]()

### TransformerEmbeddings

The primary implementation is `TransformerEmbeddings`, which integrates Hugging Face transformer models directly into Flair. It supports:

- Any transformer model from Hugging Face Hub
- Both token-level and document-level embeddings
- Layer selection and aggregation strategies
- Fine-tuning capabilities
- Context-aware embedding
- PEFT (Parameter-Efficient Fine-Tuning) adapters

Sources: [flair/embeddings/transformer.py:1024-1548]()

### Optimized Implementations

For improved inference performance, Flair offers two optimized implementations:

1. **TransformerOnnxEmbeddings**: Uses ONNX runtime for faster inference, with support for model optimization and quantization.

2. **TransformerJitEmbeddings**: Uses PyTorch's JIT compilation for efficient execution.

Both implementations maintain the same API as `TransformerEmbeddings` but with enhanced performance characteristics.

Sources: [flair/embeddings/transformer.py:764-1023]()

## Embedding Process

The diagram below illustrates the flow of text through the transformer embedding system:

```mermaid
sequenceDiagram
    participant S as Sentence
    participant TB as TransformerBaseEmbeddings
    participant TK as Tokenizer
    participant TM as Transformer Model
    participant P as Pooling

    S->>TB: _add_embeddings_internal(sentences)
    Note over TB: prepare_tensors()
    TB->>TB: __gather_flair_tokens()
    TB->>TB: _expand_sentence_with_context()
    TB->>TK: tokenize(tokens)
    TK->>TB: Return input_ids, attention_mask, etc.
    
    TB->>TM: _forward_tensors(tensors)
    TM->>TB: Return hidden_states
    
    alt Document Embedding
        TB->>P: cls_pooling/mean_pooling/max_pooling
        P->>TB: Return document_embeddings
        TB->>S: set_embedding(document_embeddings)
    end
    
    alt Token Embedding
        TB->>P: first/last/first_last/mean subtoken pooling
        P->>TB: Return token_embeddings
        TB->>S: set_embedding(token_embeddings)
    end
```

Sources: [flair/embeddings/transformer.py:690-761](), [flair/embeddings/transformer.py:1425-1533]()

## Key Features

### Token vs Document Embeddings

Transformer embeddings in Flair can be configured to work at both levels:

| Feature | Token-level | Document-level |
|---------|------------|----------------|
| Embedding target | Individual tokens | Entire sentence/document |
| Pooling strategy | subtoken_pooling (first, last, first_last, mean) | cls_pooling (cls, mean, max) |
| Use case | Sequence labeling (NER, POS) | Text classification, similarity |

Sources: [flair/embeddings/transformer.py:1056-1085]()

### Context Handling

Flair transformer embeddings support contextual representation by considering neighboring sentences:

- `context_length`: Controls how many tokens from neighboring sentences are included
- `context_dropout`: Probability to randomly drop context during training for regularization
- `respect_document_boundaries`: Whether to stop at document boundaries when gathering context
- `use_context_separator`: Whether to add a special token between context and the target sentence

This is especially useful for tasks like NER or relation extraction where surrounding context matters.

Sources: [flair/embeddings/transformer.py:690-737]()

### Layer Selection and Aggregation

Users can control which transformer layers to use for embeddings:

- Select specific layers via comma-separated list (e.g., "-1,-2,-3,-4")
- Use all layers by setting `layers="all"`
- Aggregate layers either by mean (`layer_mean=True`) or by concatenation (`layer_mean=False`)

This flexibility allows tuning the representation for specific tasks.

Sources: [flair/embeddings/transformer.py:1222-1236]()

### Subtoken Pooling Strategies

Since transformers use subword tokenization, Flair provides multiple strategies to aggregate subwords into token embeddings:

| Strategy | Description |
|----------|-------------|
| `first` | Use embedding of the first subtoken |
| `last` | Use embedding of the last subtoken |
| `first_last` | Concatenate first and last subtoken embeddings |
| `mean` | Average all subtoken embeddings |

Sources: [flair/embeddings/transformer.py:1484-1531]()

### Handling Long Texts

Transformer models typically have a maximum sequence length. Flair provides options to handle longer texts:

- `allow_long_sentences`: When enabled, uses a striding window approach to process longer texts
- `stride`: Controls overlap between windows when processing long sentences
- `truncate`: Whether to truncate inputs exceeding maximum length

Sources: [flair/embeddings/transformer.py:67-101]()

## Optimization Techniques

### ONNX Export

Flair allows exporting transformer embeddings to ONNX format for faster inference:

```python
transformer_embedding.export_onnx(
    path="bert.onnx", 
    example_sentences=[Sentence("Example text")]
)
```

The ONNX model can be further optimized and quantized:

```python
onnx_embeddings.optimize_model("optimized_bert.onnx")
onnx_embeddings.quantize_model("quantized_bert.onnx")
```

Sources: [flair/embeddings/transformer.py:764-848](), [flair/embeddings/transformer.py:1535-1547]()

### JIT Compilation

For PyTorch-native optimization, Flair supports JIT compilation through the `TransformerJitEmbeddings` class. This provides a good balance between performance and compatibility.

Sources: [flair/embeddings/transformer.py:929-986]()

## Integration with Multimodal Models

Flair supports multimodal transformer models that combine text with other modalities:

- **LayoutLM** models for document understanding (requires OCR bounding box information)
- **LayoutLMv2** models with image processing capabilities

These models can be used by providing appropriate metadata:

- `bbox` metadata on tokens for OCR information
- `image` metadata on sentences for document images

Sources: [flair/embeddings/transformer.py:528-685]()

## Advanced Configuration

### PEFT (Parameter-Efficient Fine-Tuning)

Flair supports Parameter-Efficient Fine-Tuning through the Hugging Face PEFT library:

- Adapters for memory-efficient training
- QLoRA for quantized low-rank adaptation
- Gradient checkpointing for reduced memory footprint

This allows fine-tuning large transformer models on limited hardware.

Sources: [flair/embeddings/transformer.py:1151-1180]()

### Serialization and Deserialization

Transformer embeddings can be saved and loaded with all their configurations:

- Tokenizer is serialized as a zip file in memory
- Model configuration is saved for recreation
- Model state can be saved for fine-tuned models

This ensures transportability and reproducibility of embeddings.

Sources: [flair/embeddings/transformer.py:398-445](), [flair/embeddings/transformer.py:1375-1403]()

## Conclusion

Flair's transformer integration provides a flexible and powerful way to use state-of-the-art transformer models from Hugging Face while maintaining Flair's easy-to-use API. The design allows for both experimentation and production deployment through optimized implementations.

The integration supports a wide range of use cases from token-level tasks like NER to document-level tasks like text classification, with additional features for handling context, long texts, and efficient fine-tuning.

---

# Page: Multitask Learning

# Multitask Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/models/__init__.py](flair/models/__init__.py)
- [flair/models/multitask_model.py](flair/models/multitask_model.py)
- [flair/nn/__init__.py](flair/nn/__init__.py)
- [flair/nn/decoder.py](flair/nn/decoder.py)
- [flair/trainers/plugins/functional/deepncm_trainer_plugin.py](flair/trainers/plugins/functional/deepncm_trainer_plugin.py)
- [tests/models/test_deepncm_classifier.py](tests/models/test_deepncm_classifier.py)

</details>



Multitask learning in Flair allows for training models on multiple related tasks simultaneously. This approach can lead to improved performance across tasks by leveraging shared representations and transferring knowledge between different objectives. This document explains how to implement multitask learning in Flair, covering the core `MultitaskModel` class, associated decoders, and training procedures.

## Overview

Flair's multitask learning implementation revolves around the `MultitaskModel` class which acts as a wrapper for multiple task-specific models. These models can share parameters (e.g., through common embedding layers) while having task-specific components.

```mermaid
flowchart LR
    subgraph "MultitaskModel Architecture"
        MM["MultitaskModel"] --- Tasks
        Tasks --- T1["Task_1: Classifier"]
        Tasks --- T2["Task_2: Classifier"]
        Tasks --- T3["Task_n: Classifier"]
        
        MM --- Params["Loss Factors"]
        MM --- Switch["Task Switching"]
    end
    
    subgraph "Sentence Processing"
        S["Sentence"] --- MTL["multitask_id Labels"]
        MTL --- ID1["Task_1"]
        MTL --- ID2["Task_2"]
        S --- Embed["Embeddings"]
    end
    
    S --> MM
    MM --> Result["Predictions for all tasks"]
```

Sources: [flair/models/multitask_model.py:17-144]()

## MultitaskModel Implementation

The `MultitaskModel` class inherits from `flair.nn.Classifier` and serves as the primary interface for multitask learning. It maintains a dictionary of task-specific models and manages the routing of sentences to appropriate models during training and inference.

### Initialization

When creating a multitask model, you provide:

1. A list of task-specific classifier models
2. Optional task IDs (names) for each model
3. Optional loss factors for weighting the contribution of each task
4. Flag for using all tasks vs. randomly selecting one task per sentence

```python
MultitaskModel(
    models: list[flair.nn.Classifier],
    task_ids: Optional[list[str]] = None,
    loss_factors: Optional[list[float]] = None,
    use_all_tasks: bool = False
)
```

Sources: [flair/models/multitask_model.py:28-61]()

### Loss Calculation

The `forward_loss` method processes sentences by:
1. Splitting the batch according to task IDs
2. Calculating task-specific losses 
3. Combining them using specified loss factors

```mermaid
sequenceDiagram
    participant Sentences
    participant MultitaskModel
    participant TaskModel1
    participant TaskModel2
    
    Sentences->>MultitaskModel: forward_loss(sentences)
    MultitaskModel->>MultitaskModel: split_batch_to_task_ids(sentences)
    
    loop For each task_id
        MultitaskModel->>TaskModel1: forward_loss(task_sentences)
        TaskModel1->>MultitaskModel: task_loss, task_count
        MultitaskModel->>MultitaskModel: weighted_loss += loss_factor * task_loss
    end
    
    MultitaskModel->>Sentences: combined_loss, total_count
```

Sources: [flair/models/multitask_model.py:69-84]()

### Task Assignment

Sentences are assigned to tasks using the "multitask_id" label. During training, each sentence can be processed by:
- All relevant tasks (when `use_all_tasks=True`)
- A randomly selected task from its assigned tasks (when `use_all_tasks=False`)

The `split_batch_to_task_ids` static method handles this assignment:

```python
@staticmethod
def split_batch_to_task_ids(
    sentences: Union[list[Sentence], Sentence], all_tasks: bool = False
) -> dict[str, list[int]]
```

This method returns a dictionary mapping task IDs to lists of sentence indices.

Sources: [flair/models/multitask_model.py:110-136]()

## Decoders for Multitask Learning

Flair provides several decoder options that can be used within task-specific models in a multitask setting.

### PrototypicalDecoder

The `PrototypicalDecoder` implements a prototype-based classification approach where class prototypes are learned in an embedding space and predictions are made based on distances to these prototypes.

```mermaid
classDiagram
    class PrototypicalDecoder {
        +prototype_vectors: Parameter
        +prototype_radii: Parameter
        +metric_space_decoder: Optional[Linear]
        +distance: Module
        +forward(embedded)
    }
    
    class Distance {
        <<interface>>
        +__call__(x, y)
    }
    
    Distance <|-- EuclideanDistance
    Distance <|-- CosineDistance
    Distance <|-- HyperbolicDistance
    Distance <|-- LogitCosineDistance
    
    PrototypicalDecoder --> Distance
```

Key features:
- Supports multiple distance functions (euclidean, cosine, hyperbolic, etc.)
- Optional metric space decoder for dimensionality adjustments
- Configurable learning modes (joint, prototypes-only, embeddings-only)
- Optional radius parameters for more flexible decision boundaries

Sources: [flair/nn/decoder.py:21-123]()

### DeepNCMDecoder

The `DeepNCMDecoder` (Deep Nearest Class Mean) combines deep learning with prototype-based classification. It maintains class prototypes that are updated during training according to specified strategies.

```mermaid
classDiagram
    class DeepNCMDecoder {
        +class_prototypes: Parameter
        +class_counts: Parameter
        +encoder: Sequential
        +mean_update_method: str
        +forward(embedded, label_tensor)
        +update_prototypes()
        +get_prototype(class_name)
        +get_closest_prototypes(input_vector, top_k)
    }
    
    class Dictionary {
        +get_idx_for_item(item)
        +get_item_for_index(idx)
    }
    
    DeepNCMDecoder --> Dictionary
```

Key features:
- Optional encoder network for input embeddings
- Multiple prototype update methods:
  - "online": Incrementally update prototypes
  - "condensation": Reset and recompute prototypes each epoch
  - "decay": Use exponential moving average for updates
- Methods for retrieving and analyzing prototypes

Sources: [flair/nn/decoder.py:126-344]()

## Training Multitask Models

Training multitask models requires assigning "multitask_id" labels to sentences in your corpus to indicate which tasks they should be used for.

### DeepNCMPlugin for Multitask Training

When using `DeepNCMDecoder` in a multitask setting, the `DeepNCMPlugin` helps manage the prototype updates:

```mermaid
flowchart TD
    subgraph "Training Loop"
        TE["Training Epoch"]
        TB["Training Batch"]
    end
    
    subgraph "DeepNCMPlugin"
        ATE["after_training_epoch()"]
        ATB["after_training_batch()"]
    end
    
    subgraph "DeepNCMDecoder"
        UP["update_prototypes()"]
        CC["class_counts"]
    end
    
    TE --> ATE
    ATE --> CC
    TB --> ATB
    ATB --> UP
```

The plugin:
- Resets class counts after each epoch when using "condensation" update method
- Updates prototypes after each training batch
- Works with both multitask and single-task models

Sources: [flair/trainers/plugins/functional/deepncm_trainer_plugin.py:10-41]()

## Creating and Training a Multitask Model

### Model Creation

To create a multitask model, you need:
1. Individual task models (classifiers)
2. Task IDs for each model
3. Optional loss weights for each task

```python
# Create task-specific models
task1_model = TextClassifier(embeddings, task1_label_dict, label_type="task1")
task2_model = SequenceTagger(embeddings, task2_label_dict, label_type="task2")

# Combine into multitask model
multitask_model = MultitaskModel(
    models=[task1_model, task2_model],
    task_ids=["task1", "task2"],
    loss_factors=[1.0, 0.5]  # Weight task1 twice as much as task2
)
```

### Data Preparation

For multitask learning, sentences must be labeled with "multitask_id" to indicate which tasks they should be processed by:

```python
# Assign tasks to sentences
for sentence in corpus.train:
    sentence.add_label("multitask_id", "task1")  # For task1 only
    # Or for multiple tasks:
    # sentence.add_label("multitask_id", "task1")
    # sentence.add_label("multitask_id", "task2")
```

### Training

Training uses the standard `ModelTrainer` with optional plugins for specific decoders:

```python
trainer = ModelTrainer(multitask_model, corpus)

# For models using DeepNCMDecoder
trainer.train(
    "multitask-model",
    learning_rate=0.1,
    mini_batch_size=32,
    max_epochs=5,
    plugins=[DeepNCMPlugin()]
)
```

## Evaluation

The `MultitaskModel.evaluate` method can:
- Evaluate all tasks together (using `evaluate_all=True`)
- Evaluate a specific task (by specifying `gold_label_type` and setting `evaluate_all=False`)

```python
# Evaluate all tasks
result = multitask_model.evaluate(test_data, evaluate_all=True)

# Evaluate specific task
result = multitask_model.evaluate(
    test_data, 
    gold_label_type="task1",
    evaluate_all=False
)
```

Sources: [flair/models/multitask_model.py:138-226]()

## Pre-trained Models

Flair provides some pre-trained multitask models that can be loaded directly:

```python
# Load HunFlair for biomedical NER
model = MultitaskModel.load("hunflair")

# Load ZELDA entity linker
model = MultitaskModel.load("zelda")
```

Sources: [flair/models/multitask_model.py:271-296]()

The multitask architecture in Flair enables efficient training on multiple related tasks, leveraging shared embeddings and components while maintaining task-specific outputs. This can lead to improved performance and reduced training time compared to training separate models for each task.

---

# Page: Domain-Specific Applications

# Domain-Specific Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/datasets/biomedical.py](flair/datasets/biomedical.py)
- [flair/file_utils.py](flair/file_utils.py)
- [flair/models/entity_mention_linking.py](flair/models/entity_mention_linking.py)
- [flair/models/prefixed_tagger.py](flair/models/prefixed_tagger.py)
- [flair/tokenization.py](flair/tokenization.py)
- [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md](resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md)
- [tests/test_augmentation.py](tests/test_augmentation.py)
- [tests/test_biomedical_entity_linking.py](tests/test_biomedical_entity_linking.py)
- [tests/test_datasets_biomedical.py](tests/test_datasets_biomedical.py)
- [tests/test_tokenize_sentence.py](tests/test_tokenize_sentence.py)

</details>



This page describes domain-specific applications in the Flair NLP library, focusing primarily on biomedical text analysis capabilities. Flair provides specialized tools for handling scientific and biomedical text, including named entity recognition (NER), entity linking, and specialized text processing.

## Biomedical Text Analysis

Flair's biomedical text analysis capabilities are primarily implemented through HunFlair, a specialized system for biomedical named entity recognition and entity linking. HunFlair supports the identification and normalization of various biomedical entities in scientific literature.

### Supported Entity Types

HunFlair recognizes the following biomedical entity types, defined in `flair/datasets/biomedical.py`:

| Entity Type | Description | Tag Constant |
|-------------|-------------|--------------|
| Disease | Medical conditions and disorders | `DISEASE_TAG` |
| Chemical | Chemical compounds, drugs, substances | `CHEMICAL_TAG` | 
| Gene | Genes and gene products | `GENE_TAG` |
| Species | Organisms and taxonomic entities | `SPECIES_TAG` |
| Cell Line | Cultured cell lines | `CELL_LINE_TAG` |

### Biomedical NLP Architecture

```mermaid
graph TD
    subgraph "Biomedical Text Processing Pipeline"
        RawText["Raw Biomedical Text"] --> SciSpacyTokenizer["SciSpacyTokenizer"]
        SciSpacyTokenizer --> SentenceObj["Sentence Object"]
        
        SentenceObj --> HunFlair["HunFlair (NER Tagger)"]
        HunFlair --> AnnotatedSentence["Sentence with NER Spans"]
        
        AnnotatedSentence --> EntityLinkers["Entity Linkers"]
        EntityLinkers --> DiseaseLinker["disease-linker"]
        EntityLinkers --> GeneLinker["gene-linker"]
        EntityLinkers --> ChemicalLinker["chemical-linker"]
        EntityLinkers --> SpeciesLinker["species-linker"]
        
        DiseaseLinker --> CTDDiseases["CTD_DISEASES_DICTIONARY"]
        GeneLinker --> NCBIGene["NCBI_GENE_HUMAN_DICTIONARY"]
        ChemicalLinker --> CTDChemicals["CTD_CHEMICALS_DICTIONARY"]
        SpeciesLinker --> NCBITaxonomy["NCBI_TAXONOMY_DICTIONARY"]
        
        EntityLinkers --> LinkedSentence["Sentence with Linked Entities"]
    end
```

Sources: [flair/datasets/biomedical.py:41-47](), [flair/models/entity_mention_linking.py:72-73](), [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md]()

## Domain-Specific Data Structures

### Core Data Structures

Flair uses several specialized data structures to represent biomedical data:

1. **Entity**: Represents a biomedical entity annotation with character span and type
   ```python
   class Entity:
       def __init__(self, char_span: tuple[int, int], entity_type: str)
   ```

2. **InternalBioNerDataset**: Internal representation of a biomedical NER dataset
   ```python
   class InternalBioNerDataset:
       def __init__(self, documents, entities_per_document, entity_types)
   ```

3. **HunerDataset**: Base class for HUNER (HUman-annotated Named Entity Recognition) datasets

```mermaid
classDiagram
    class Entity {
        char_span: range
        type: str
        is_before()
        contains()
        overlaps()
    }
    
    class InternalBioNerDataset {
        documents: dict
        entities_per_document: dict
        entity_types: list
    }
    
    class HunerDataset {
        <<abstract>>
        to_internal()
        split_url()
        get_corpus_sentence_splitter()
    }
    
    class ColumnCorpus {
        train: Dataset
        dev: Dataset
        test: Dataset
    }
    
    ColumnCorpus <|-- HunerDataset
    HunerDataset -- InternalBioNerDataset
    InternalBioNerDataset -- Entity
```

Sources: [flair/datasets/biomedical.py:53-95](), [flair/datasets/biomedical.py:97-109](), [flair/datasets/biomedical.py:436-543]()

### Biomedical Datasets

Flair supports various biomedical corpora through specialized dataset classes:

```mermaid
classDiagram
    class HunerDataset {
        <<abstract>>
        to_internal()
        split_url()
        get_corpus_sentence_splitter()
    }
    
    class HUNER_GENE_BIO_INFER {
        entity_type_mapping: dict
    }
    
    class HUNER_GENE_JNLPBA {
        entity_type_mapping: dict
    }
    
    class HUNER_CELL_LINE_JNLPBA {
        entity_type_mapping: dict
    }
    
    class HUNER_ALL_JNLPBA {
        entity_type_mapping: dict
    }
    
    class HUNER_CELL_LINE_CELL_FINDER {
        entity_type_mapping: dict
    }
    
    HunerDataset <|-- HUNER_GENE_BIO_INFER
    HunerDataset <|-- HUNER_GENE_JNLPBA
    HunerDataset <|-- HUNER_CELL_LINE_JNLPBA
    HunerDataset <|-- HUNER_ALL_JNLPBA
    HunerDataset <|-- HUNER_CELL_LINE_CELL_FINDER
```

Sources: [flair/datasets/biomedical.py:624-649](), [flair/datasets/biomedical.py:792-850](), [flair/datasets/biomedical.py:935-950]()

## Science-Specific Text Processing

### Specialized Tokenizers

Flair provides specialized tokenizers for scientific text:

```mermaid
graph TD
    subgraph "Science Tokenizers"
        Text["Scientific Text"] --> Tokenizers["Tokenizers"]
        Tokenizers --> SciSpacyTokenizer["SciSpacyTokenizer"]
        Tokenizers --> SpaceTokenizer["SpaceTokenizer"]
        
        SciSpacyTokenizer --> Features["Special Features"]
        Features --> HandleFormulas["Handle Chemical Formulas"]
        Features --> HandleBrackets["Special Bracket Handling"]
        Features --> HandleSymbols["Scientific Symbol Handling"]
    end
```

The `SciSpacyTokenizer` class is specifically designed for scientific and biomedical text:

```python
class SciSpacyTokenizer(Tokenizer):
    """Tokenizer that uses the en_core_sci_sm Spacy model and some special heuristics."""
```

This tokenizer includes special rules for handling scientific content like brackets, hyphens, and chemical formulas.

Sources: [flair/tokenization.py:226-309]()

### Entity Preprocessors

For entity linking, Flair provides specialized entity preprocessors:

```mermaid
classDiagram
    class EntityPreprocessor {
        <<abstract>>
        initialize()
        process_mention()
        process_entity_name()
    }
    
    class BioSynEntityPreprocessor {
        lowercase: bool
        remove_punctuation: bool
        process_entity_name()
    }
    
    class Ab3PEntityPreprocessor {
        preprocessor: EntityPreprocessor
        ab3p: Ab3p
        abbreviation_dict: dict
        initialize()
        process_mention()
        process_entity_name()
    }
    
    EntityPreprocessor <|-- BioSynEntityPreprocessor
    EntityPreprocessor <|-- Ab3PEntityPreprocessor
```

1. **BioSynEntityPreprocessor**: Performs standardization like lowercasing and punctuation removal
2. **Ab3PEntityPreprocessor**: Resolves biomedical abbreviations (e.g., "AD" → "Alzheimer's Disease")

Sources: [flair/models/entity_mention_linking.py:152-348]()

## Entity Mention Linking

Flair provides a comprehensive entity linking system that connects biomedical entity mentions to standard identifiers in knowledge bases.

### Entity Linking Architecture

```mermaid
graph TD
    subgraph "Entity Linking Components"
        EntityMention["Entity Mention"] --> EntityPreprocessor["EntityPreprocessor"]
        EntityPreprocessor --> NormalizedMention["Normalized Mention"]
        
        NormalizedMention --> CandidateSearchIndex["CandidateSearchIndex"]
        
        EntityLinkingDictionary["EntityLinkingDictionary"] --> CandidateSearchIndex
        
        CandidateSearchIndex --> ExactMatchIndex["ExactMatchCandidateSearchIndex"]
        CandidateSearchIndex --> SemanticSearchIndex["SemanticCandidateSearchIndex"]
        
        SemanticSearchIndex --> DenseEmbeddings["Dense Embeddings (Transformers)"]
        SemanticSearchIndex --> SparseEmbeddings["Sparse Embeddings (TF-IDF)"]
        SemanticSearchIndex --> HybridSearch["Hybrid Search"]
        
        ExactMatchIndex --> CandidateList["Candidate List (entity_id, score)"]
        SemanticSearchIndex --> CandidateList
    end
```

Sources: [flair/models/entity_mention_linking.py:352-636]()

### Biomedical Knowledge Bases

Flair connects to several biomedical knowledge bases through dictionary classes:

```python
BIOMEDICAL_DICTIONARIES: dict[str, type] = {
    "ctd-diseases": CTD_DISEASES_DICTIONARY,
    "ctd-chemicals": CTD_CHEMICALS_DICTIONARY,
    "ncbi-gene": NCBI_GENE_HUMAN_DICTIONARY,
    "ncbi-taxonomy": NCBI_TAXONOMY_DICTIONARY,
}
```

These dictionaries link entities to standard identifiers:

| Entity Type | Knowledge Base | Example Identifier |
|-------------|----------------|-------------------|
| Disease | CTD-Diseases, MESH | `MESH:D000326` |
| Chemical | CTD-Chemicals, MESH | `MESH:D008628` |
| Gene | NCBI Gene (Human) | `215` |
| Species | NCBI Taxonomy | `9726` |

Sources: [flair/models/entity_mention_linking.py:93-98]()

### Pretrained Models

Flair provides pretrained entity linking models:

```python
# Dense embedding models
PRETRAINED_DENSE_MODELS = [
    "cambridgeltl/SapBERT-from-PubMedBERT-fulltext",
]

# Hybrid models (dense + sparse)
PRETRAINED_HYBRID_MODELS = {
    "dmis-lab/biosyn-sapbert-bc5cdr-disease": "disease",
    "dmis-lab/biosyn-sapbert-ncbi-disease": "disease",
    "dmis-lab/biosyn-sapbert-bc5cdr-chemical": "chemical",
    # ...more models
}
```

Sources: [flair/models/entity_mention_linking.py:37-51]()

## Domain-Specific Task Augmentation

Flair also supports specialized task augmentation strategies for domain-specific applications:

```mermaid
classDiagram
    class SentenceAugmentationStrategy {
        <<abstract>>
        augment_sentence()
        apply_predictions()
        _get_state_dict()
    }
    
    class EntityTypeTaskPromptAugmentationStrategy {
        entity_types: list[str]
        task_prompt: list[str]
        augment_sentence()
        apply_predictions()
        _build_tag_prompt_prefix()
    }
    
    SentenceAugmentationStrategy <|-- EntityTypeTaskPromptAugmentationStrategy
```

The `EntityTypeTaskPromptAugmentationStrategy` creates prompts to specify which entity types to tag:

- For a single entity type: `[Tag gene]`
- For multiple entity types: `[Tag gene, disease and chemical]`

This approach is specifically useful for biomedical NER tasks where different entity types need to be targeted.

Sources: [flair/models/prefixed_tagger.py:112-198]()

## Usage Examples

### Basic Biomedical NER and Entity Linking

```python
from flair.data import Sentence
from flair.nn import Classifier
from flair.models import EntityMentionLinker
from flair.tokenization import SciSpacyTokenizer

# Create sentence with scientific tokenizer
sentence = Sentence(
    "The mutation in the ABCD1 gene causes X-linked adrenoleukodystrophy.",
    use_tokenizer=SciSpacyTokenizer()
)

# Apply biomedical NER
ner_tagger = Classifier.load("hunflair")
ner_tagger.predict(sentence)

# Apply entity linking
disease_linker = EntityMentionLinker.load("disease-linker")
disease_linker.predict(sentence)

gene_linker = EntityMentionLinker.load("gene-linker")
gene_linker.predict(sentence)

# Print results
for span in sentence.get_spans():
    print(span)
```

Output:
```
Span[4:5]: "ABCD1" → Gene (0.9575)
Span[4:5]: "ABCD1" → abcd1 - NCBI-GENE-HUMAN:215 (14.5503)
Span[7:9]: "X-linked adrenoleukodystrophy" → Disease (0.9867)
Span[7:9]: "X-linked adrenoleukodystrophy" → x linked adrenoleukodystrophy - CTD-DISEASES:MESH:D000326 (13.9717)
```

Sources: [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md:5-34]()

## Summary

Flair's domain-specific applications, particularly for biomedical text, provide specialized components for accurate analysis of scientific content:

1. **Biomedical NER (HunFlair)**: Recognition of diseases, genes, chemicals, species, and cell lines
2. **Entity Linking**: Connection to biomedical knowledge bases and ontologies
3. **Specialized Processing**: Scientific text tokenization and entity preprocessing
4. **Comprehensive Knowledge Bases**: Pre-built dictionaries for major biomedical entity types

These components work together as a pipeline to enable accurate extraction and normalization of biomedical entities from scientific literature.

Sources: [flair/datasets/biomedical.py](), [flair/models/entity_mention_linking.py](), [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md]()

---

# Page: Biomedical NLP

# Biomedical NLP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flair/datasets/biomedical.py](flair/datasets/biomedical.py)
- [flair/file_utils.py](flair/file_utils.py)
- [flair/models/entity_mention_linking.py](flair/models/entity_mention_linking.py)
- [flair/models/prefixed_tagger.py](flair/models/prefixed_tagger.py)
- [flair/tokenization.py](flair/tokenization.py)
- [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md](resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md)
- [tests/test_augmentation.py](tests/test_augmentation.py)
- [tests/test_biomedical_entity_linking.py](tests/test_biomedical_entity_linking.py)
- [tests/test_datasets_biomedical.py](tests/test_datasets_biomedical.py)
- [tests/test_tokenize_sentence.py](tests/test_tokenize_sentence.py)

</details>



## Introduction
Flair provides specialized support for biomedical natural language processing (NLP) tasks with a focus on named entity recognition (NER) and entity linking. This page covers the biomedical-specific components, models, and utilities available in the Flair library that enable effective processing of scientific and medical text.

Flair's biomedical NLP capabilities include:
- Named entity recognition for biomedical entities (genes, diseases, chemicals, species, cell lines)
- Entity linking to standard biomedical knowledge bases (NCBI, CTD)
- Specialized tokenization for scientific text
- Pre-configured biomedical datasets and corpora

Sources: [flair/datasets/biomedical.py:42-46](), [flair/models/entity_mention_linking.py:72-90]()

## Architecture Overview

### Biomedical NLP Pipeline

```mermaid
graph TD
    subgraph "Text Processing"
        BioText["Biomedical Text"] --> |"tokenize"| SciSpacyTokenizer["SciSpacyTokenizer"]
        SciSpacyTokenizer --> Sentence["Flair Sentence"]
    end

    subgraph "Named Entity Recognition"
        Sentence --> |"predict"| HunFlair["HunFlair Classifier"]
        HunFlair --> |"annotates"| TaggedSentence["Sentence with Entity Spans"]
    end

    subgraph "Entity Linking"
        TaggedSentence --> |"process mentions"| EntityPreprocessor["EntityPreprocessor"]
        EntityPreprocessor --> |"search candidates"| CandidateSearchIndex["CandidateSearchIndex"]
        CandidateSearchIndex --> |"lookup in"| BiomedicalDictionaries["EntityLinkingDictionary"]
        CandidateSearchIndex --> |"returns"| LinkedEntities["Entities with IDs"]
    end

    LinkedEntities --> |"final output"| AnnotatedText["Fully Annotated Biomedical Text"]
```

Sources: [flair/models/entity_mention_linking.py:152-389](), [flair/tokenization.py:226-309]()

### Biomedical Entity Types and Knowledge Bases

```mermaid
graph LR
    subgraph "Entity Types in Code"
        DiseaseTag["DISEASE_TAG = 'Disease'"]
        ChemicalTag["CHEMICAL_TAG = 'Chemical'"]
        GeneTag["GENE_TAG = 'Gene'"]
        SpeciesTag["SPECIES_TAG = 'Species'"]
        CellLineTag["CELL_LINE_TAG = 'CellLine'"]
    end

    subgraph "Dictionary Classes"
        CTD_Diseases["CTD_DISEASES_DICTIONARY"]
        CTD_Chemicals["CTD_CHEMICALS_DICTIONARY"]
        NCBI_Gene["NCBI_GENE_HUMAN_DICTIONARY"]
        NCBI_Taxonomy["NCBI_TAXONOMY_DICTIONARY"]
    end

    subgraph "Entity Linking Models"
        DiseaseLinker["disease-linker"]
        GeneLinker["gene-linker"]
        ChemicalLinker["chemical-linker"]
        SpeciesLinker["species-linker"]
    end

    DiseaseTag --> CTD_Diseases
    ChemicalTag --> CTD_Chemicals
    GeneTag --> NCBI_Gene
    SpeciesTag --> NCBI_Taxonomy

    CTD_Diseases --> DiseaseLinker
    CTD_Chemicals --> ChemicalLinker
    NCBI_Gene --> GeneLinker
    NCBI_Taxonomy --> SpeciesLinker

    DiseaseLinker --> |"links to"| MESH["MESH:D000xxx IDs"]
    GeneLinker --> |"links to"| GeneIDs["NCBI Gene IDs"]
    ChemicalLinker --> |"links to"| CTD["CTD:MESH:D000xxx IDs"]
    SpeciesLinker --> |"links to"| Taxonomy["NCBI Taxonomy IDs"]
```

Sources: [flair/datasets/biomedical.py:42-46](), [flair/models/entity_mention_linking.py:92-98](), [flair/models/entity_mention_linking.py:136-149]()

## Biomedical Named Entity Recognition

### Entity Types
Flair defines five primary biomedical entity types:

```python
DISEASE_TAG = "Disease"
CHEMICAL_TAG = "Chemical"
CELL_LINE_TAG = "CellLine"
GENE_TAG = "Gene"
SPECIES_TAG = "Species"
```

Sources: [flair/datasets/biomedical.py:42-46]()

### HunFlair Model
The "hunflair" model is a pre-trained biomedical entity tagger that recognizes the entity types defined above. This model can be loaded and used like any Flair classifier:

```python
from flair.nn import Classifier
from flair.data import Sentence
from flair.tokenization import SciSpacyTokenizer

# Create a sentence with biomedical content using specialized tokenizer
sentence = Sentence(
    "Mutations in the BRCA1 gene increase risk of breast cancer.",
    use_tokenizer=SciSpacyTokenizer()
)

# Load biomedical NER model
tagger = Classifier.load("hunflair")
tagger.predict(sentence)

# Print entities
for entity in sentence.get_spans('ner'):
    print(f"{entity.text} ({entity.get_label('ner').value})")
```

The model provides a dedicated tagger for each entity type, optimizing recognition for the specific characteristics of biomedical entities.

Sources: [tests/test_biomedical_entity_linking.py:82-97]()

### Multi-entity Type Tagging
Flair also supports a newer model "hunflair2" based on the `PrefixedSequenceTagger` architecture with `EntityTypeTaskPromptAugmentationStrategy`. This model can tag multiple entity types in a single pass by using task prompts:

```mermaid
graph TD
    subgraph "HunFlair2 Architecture"
        TextInput["Input Text"] --> Augmentation["EntityTypeTaskPromptAugmentationStrategy"]
        Augmentation --> |"adds prompt"| AugmentedText["'[Tag gene and disease] Input Text'"]
        AugmentedText --> PrefixedTagger["PrefixedSequenceTagger"]
        PrefixedTagger --> |"predicts"| TaggedText["Text with Entity Tags"]
    end
```

Sources: [flair/models/prefixed_tagger.py:112-198](), [tests/test_augmentation.py:5-99]()

## Biomedical Tokenization

Flair provides the `SciSpacyTokenizer` specifically designed for biomedical texts, handling scientific notation, chemical formulas, and gene names:

```python
from flair.tokenization import SciSpacyTokenizer

tokenizer = SciSpacyTokenizer()
tokens = tokenizer.tokenize("The BRCA1-mutated cells showed p53-dependent apoptosis.")
```

Key features of the biomedical tokenizer:
- Designed to handle biomedical and scientific terminology
- Preserves important punctuation as separate tokens (critical for chemical formulas)
- Special handling of hyphens in gene/protein names
- Correctly segments scientific notation and compounds

Sources: [flair/tokenization.py:226-309](), [tests/test_tokenize_sentence.py:139-179]()

## Biomedical Entity Linking

Entity linking connects biomedical entity mentions to standardized identifiers in knowledge bases such as NCBI Gene or MeSH (Medical Subject Headings).

### Architecture

```mermaid
classDiagram
    class EntityMentionLinker {
        +dictionary: EntityLinkingDictionary
        +preprocessor: EntityPreprocessor
        +candidate_search: CandidateSearchIndex
        +predict()
    }

    class EntityPreprocessor {
        <<abstract>>
        +process_mention()
        +process_entity_name()
    }

    class BioSynEntityPreprocessor {
        +lowercase: bool
        +remove_punctuation: bool
    }

    class Ab3PEntityPreprocessor {
        +abbreviation_dict: dict
    }

    class CandidateSearchIndex {
        <<abstract>>
        +index()
        +search()
    }

    class ExactMatchCandidateSearchIndex {
        +name_to_id_index: dict
    }

    class SemanticCandidateSearchIndex {
        +embeddings: dict
        +hybrid_search: bool
    }

    class EntityLinkingDictionary {
        +candidates: list
        +database_name: str
    }

    EntityMentionLinker --> EntityPreprocessor: uses
    EntityMentionLinker --> CandidateSearchIndex: uses
    EntityMentionLinker --> EntityLinkingDictionary: uses
    
    EntityPreprocessor <|-- BioSynEntityPreprocessor: extends
    EntityPreprocessor <|-- Ab3PEntityPreprocessor: extends
    
    CandidateSearchIndex <|-- ExactMatchCandidateSearchIndex: extends
    CandidateSearchIndex <|-- SemanticCandidateSearchIndex: extends
```

Sources: [flair/models/entity_mention_linking.py:152-389](), [flair/models/entity_mention_linking.py:392-664]()

### Biomedical Knowledge Base Dictionaries

Flair includes built-in support for major biomedical knowledge bases:

| Dictionary | Knowledge Base | Entity Type | ID Format |
|------------|----------------|-------------|-----------|
| CTD_DISEASES_DICTIONARY | Comparative Toxicogenomics Database | Disease | MESH:D000xxx |
| CTD_CHEMICALS_DICTIONARY | Comparative Toxicogenomics Database | Chemical | MESH:D000xxx |
| NCBI_GENE_HUMAN_DICTIONARY | NCBI Gene | Gene | NCBI Gene ID |
| NCBI_TAXONOMY_DICTIONARY | NCBI Taxonomy | Species | NCBI Taxonomy ID |

These dictionaries can be loaded using:

```python
from flair.models.entity_mention_linking import load_dictionary

# Load by entity type
disease_dict = load_dictionary("disease")
gene_dict = load_dictionary("gene")

# Or directly by dictionary name
ctd_diseases = load_dictionary("ctd-diseases")
```

Sources: [flair/models/entity_mention_linking.py:92-98](), [flair/models/entity_mention_linking.py:136-149](), [tests/test_biomedical_entity_linking.py:13-50]()

### Entity Preprocessors

Entity preprocessors handle the specific challenges of biomedical terminology:

1. `BioSynEntityPreprocessor`: Basic preprocessing for biomedical terms
   - Lowercasing
   - Punctuation removal
   - Handling of empty strings

2. `Ab3PEntityPreprocessor`: Advanced preprocessing with abbreviation resolution
   - Resolves abbreviations using context
   - Example: "AD" → "Alzheimer's disease" based on text context
   - Uses the Ab3P tool (Abbreviation Definition Finder)

Sources: [flair/models/entity_mention_linking.py:152-241](), [flair/models/entity_mention_linking.py:249-350](), [tests/test_biomedical_entity_linking.py:52-80]()

### Candidate Search Approaches

Flair provides two main approaches for entity candidate search:

1. `ExactMatchCandidateSearchIndex`: Simple string matching
   - Fast, but lacks flexibility
   - Requires exact matches between mentions and dictionary entries

2. `SemanticCandidateSearchIndex`: Embedding-based search
   - Supports fuzzy matching via semantic similarity
   - Can use biomedical language models like SapBERT, BioBERT
   - Optional hybrid search combining sparse and dense representations

Sources: [flair/models/entity_mention_linking.py:352-667]()

### Pre-configured Entity Linkers

Flair provides ready-to-use entity linkers for major biomedical entity types:

```python
from flair.models import EntityMentionLinker

# Disease linker using CTD Diseases dictionary
disease_linker = EntityMentionLinker.load("disease-linker")

# Gene linker using NCBI Gene dictionary
gene_linker = EntityMentionLinker.load("gene-linker") 

# Chemical linker using CTD Chemicals dictionary
chemical_linker = EntityMentionLinker.load("chemical-linker")

# Species linker using NCBI Taxonomy dictionary
species_linker = EntityMentionLinker.load("species-linker")
```

Sources: [flair/models/entity_mention_linking.py:72-84](), [tests/test_biomedical_entity_linking.py:82-97]()

## Biomedical Datasets

### HUNER Datasets
Flair implements the HUNER framework for biomedical NER, providing standardized datasets for different entity types:

```mermaid
graph TD
    subgraph "HUNER Dataset Hierarchy"
        HunerDataset["HunerDataset (abstract)"] --> HUNER_GENE["HUNER_GENE_*"]
        HunerDataset --> HUNER_DISEASE["HUNER_DISEASE_*"]
        HunerDataset --> HUNER_CHEMICAL["HUNER_CHEMICAL_*"]
        HunerDataset --> HUNER_SPECIES["HUNER_SPECIES_*"]
        HunerDataset --> HUNER_CELL_LINE["HUNER_CELL_LINE_*"]
        
        HUNER_GENE --> HUNER_GENE_BIO_INFER["HUNER_GENE_BIO_INFER"]
        HUNER_GENE --> HUNER_GENE_JNLPBA["HUNER_GENE_JNLPBA"]
        
        HUNER_CELL_LINE --> HUNER_CELL_LINE_JNLPBA["HUNER_CELL_LINE_JNLPBA"]
        HUNER_CELL_LINE --> HUNER_CELL_LINE_CELL_FINDER["HUNER_CELL_LINE_CELL_FINDER"]
    end
```

Each HUNER dataset class follows a consistent pattern of:
1. Loading raw data
2. Converting to an internal representation
3. Filtering and mapping entity types
4. Converting to CoNLL format for training

Sources: [flair/datasets/biomedical.py:436-650](), [flair/datasets/biomedical.py:792-851]()

### Data Format Handling

The `biomedical.py` module provides utilities for handling various biomedical corpus formats:

- `bioc_to_internal()`: Converts BioC XML format
- `brat_to_internal()`: Converts BRAT standoff format
- `CoNLLWriter`: Converts to CoNLL format for sequence labeling tasks

Sources: [flair/datasets/biomedical.py:210-293](), [flair/datasets/biomedical.py:296-345](), [flair/datasets/biomedical.py:348-434]()

### Entity Representation

Biomedical entities are represented through the `Entity` class, which handles:
- Character span information (start, end positions)
- Entity type
- Operations for entity comparison and overlap detection

Sources: [flair/datasets/biomedical.py:53-95](), [tests/test_datasets_biomedical.py:20-49]()

## Usage Examples

### Complete Biomedical NLP Pipeline

Here's a complete example combining NER and entity linking for biomedical text:

```python
from flair.models import EntityMentionLinker
from flair.nn import Classifier
from flair.tokenization import SciSpacyTokenizer
from flair.data import Sentence

# Create a sentence with biomedical content
sentence = Sentence(
    "The mutation in the ABCD1 gene causes X-linked adrenoleukodystrophy, "
    "a neurodegenerative disease, which is exacerbated by exposure to high "
    "levels of mercury in dolphin populations.",
    use_tokenizer=SciSpacyTokenizer()
)

# Step 1: Named Entity Recognition
ner_tagger = Classifier.load("hunflair")
ner_tagger.predict(sentence)

# Step 2: Entity Linking for different entity types
disease_linker = EntityMentionLinker.load("disease-linker")
disease_linker.predict(sentence)

gene_linker = EntityMentionLinker.load("gene-linker")
gene_linker.predict(sentence)

chemical_linker = EntityMentionLinker.load("chemical-linker")
chemical_linker.predict(sentence)

species_linker = EntityMentionLinker.load("species-linker")
species_linker.predict(sentence)

# Print results
for span in sentence.get_spans():
    print(span)
```

Expected output:
```
Span[4:5]: "ABCD1" → Gene (0.9575)
Span[4:5]: "ABCD1" →  abcd1 - NCBI-GENE-HUMAN:215 (14.5503)
Span[7:11]: "X-linked adrenoleukodystrophy" → Disease (0.9867)
Span[7:11]: "X-linked adrenoleukodystrophy" →  x linked adrenoleukodystrophy - CTD-DISEASES:MESH:D000326 (13.9717)
Span[13:15]: "neurodegenerative disease" → Disease (0.8865)
Span[13:15]: "neurodegenerative disease" →  neurodegenerative disease - CTD-DISEASES:MESH:D019636 (14.2779)
Span[25:26]: "mercury" → Chemical (0.9456)
Span[25:26]: "mercury" →  mercury - CTD-CHEMICALS:MESH:D008628 (14.9185)
Span[27:28]: "dolphin" → Species (0.8082)
Span[27:28]: "dolphin" →  marine dolphins - NCBI-TAXONOMY:9726 (14.473)
```

Sources: [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md:5-49](), [tests/test_biomedical_entity_linking.py:82-97]()

### Custom Biomedical Entity Linking

You can create custom entity linkers with your own models or dictionaries:

```python
from flair.models import EntityMentionLinker

# Using pre-trained model with custom dictionary
custom_linker = EntityMentionLinker.build(
    "cambridgeltl/SapBERT-from-PubMedBERT-fulltext", 
    dictionary_names_or_path="path/to/custom/dictionary", 
    dictionary_dataset_name="your_dataset"
)

# Using standard dictionary with custom model
custom_disease_linker = EntityMentionLinker.build(
    "path/to/custom/model", 
    dictionary_names_or_path="disease"
)

# Using specialized biomedical entity linking model
biosyn_disease_linker = EntityMentionLinker.build(
    "dmis-lab/biosyn-sapbert-bc5cdr-disease",
    dictionary_names_or_path="disease"
)
```

Sources: [resources/docs/HUNFLAIR_TUTORIAL_3_ENTITY_LINKING.md:54-66](), [flair/models/entity_mention_linking.py:468-513]()

## Summary

Flair's biomedical NLP capabilities provide comprehensive support for processing scientific and medical texts, from specialized tokenization to named entity recognition and linking to standard biomedical databases. The modular architecture allows for customization at each level, enabling adaptation to specific biomedical NLP tasks and domains.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [flair/__init__.py](flair/__init__.py)
- [flair/class_utils.py](flair/class_utils.py)
- [flair/splitter.py](flair/splitter.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [resources/docs/KOR_docs/README.md](resources/docs/KOR_docs/README.md)
- [setup.py](setup.py)
- [tests/resources/text_sequences/resume1.txt](tests/resources/text_sequences/resume1.txt)
- [tests/test_sentence_labeling.py](tests/test_sentence_labeling.py)

</details>



This guide is intended for developers who want to contribute to the Flair NLP library codebase. It covers the development environment setup, codebase structure, testing procedures, and contribution guidelines. For information about using Flair for model training and evaluation, see [Model Training and Evaluation](#6.2).

## Development Environment Setup

### Prerequisites

Flair requires:
- Python 3.9 or higher
- PyTorch 1.13.1 or higher

Sources: [setup.py:17-24](), [requirements.txt:20-23](), [CONTRIBUTING.md:27-29]()

### Setting Up Your Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/flairNLP/flair.git
   cd flair
   ```

2. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   pip install -e .
   ```

The `-e` flag installs Flair in development mode, allowing you to modify the code without reinstalling.

Sources: [CONTRIBUTING.md:30-34]()

### Cache and Device Configuration

Flair uses environment variables to configure various aspects of its behavior:

- `FLAIR_CACHE_ROOT`: Controls the cache directory (defaults to `~/.flair`)
- `FLAIR_DEVICE`: Controls which device to use for computation (defaults to first available GPU or CPU)

Sources: [flair/__init__.py:11-34]()

## Codebase Structure

### Core Components

Flair's codebase is organized into several key modules, with a focus on modularity and extensibility.

```mermaid
graph TD
    subgraph "Core Structure"
        A["flair"]
        A --> B["data"]
        A --> C["nn"]
        A --> D["embeddings"]
        A --> E["trainers"]
        A --> F["models"]
        A --> G["datasets"]
        A --> H["visual"]
    end

    subgraph "Data Processing"
        B --> B1["Sentence"]
        B --> B2["Token"]
        B --> B3["Dictionary"]
        B --> B4["Span"]
    end

    subgraph "Neural Network Components"
        C --> C1["Model"]
        C --> C2["Classifier"]
        C --> C3["DefaultClassifier"]
        C --> C4["FewshotClassifier"]
    end

    subgraph "Embeddings"
        D --> D1["TokenEmbeddings"]
        D --> D2["DocumentEmbeddings"]
        D --> D3["StackedEmbeddings"]
        D --> D4["TransformerEmbeddings"]
    end

    subgraph "Training Infrastructure"
        E --> E1["ModelTrainer"]
        E --> E2["TrainerPlugin"]
    end
```

Sources: [flair/__init__.py:43-49]()

### Key Classes and Their Relationships

The following diagram shows the relationship between the core classes in Flair:

```mermaid
classDiagram
    class DataPoint {
        <<abstract>>
        +get_embedding() Vector
        +to()
    }
    
    class Sentence {
        +tokens List[Token]
        +get_spans(layer_name) List[Span]
        +to_tagged_string() String
        +apply_annotation(layer_name)
    }
    
    class Token {
        +text String
        +idx int
        +add_tag(tag_type, tag_value)
        +get_tag(tag_type) Label
    }
    
    class Model {
        <<abstract>>
        +forward_loss() Loss
        +predict(sentences)
        +evaluate() Result
        +save(model_path)
        +load(model_path)
    }
    
    class Classifier {
        <<abstract>>
        +predict(sentences)
    }
    
    class Embeddings {
        <<abstract>>
        +embed(sentences)
        +embedding_length int
    }
    
    class SentenceSplitter {
        <<abstract>>
        +split(text) List[Sentence]
        +_perform_split(text) List[Sentence]
    }
    
    DataPoint <|-- Sentence
    DataPoint <|-- Token
    Sentence o-- Token : contains
    Model <|-- Classifier
    Classifier --> Embeddings : uses
    Embeddings --> Sentence : embeds
    SentenceSplitter --> Sentence : creates
```

Sources: [flair/splitter.py:15-29](), [flair/splitter.py:72-119]()

## Development Workflow

### Git Workflow

1. **Fork the repository**: Create your own fork of the Flair repository.
2. **Create a feature branch**: Work on your changes in a dedicated branch.
3. **Make changes**: Implement your feature or fix.
4. **Write tests**: Add tests for your changes.
5. **Submit a pull request**: Create a PR against the main repository.

### Commit Guidelines

When committing changes, follow these guidelines:

- If there's an existing issue, include the issue number at the start of your commit message.
- Use meaningful commit messages that describe what you did.
- Example: `GH-42: Added new type of embeddings: DocumentEmbedding.`

Sources: [CONTRIBUTING.md:12-17]()

## Code Style and Formatting

Flair uses several tools to ensure code quality and consistency:

- **Black**: For code formatting
- **Ruff**: For import organization
- **Mypy**: For type checking

The project configuration for these tools is defined in `pyproject.toml`.

```mermaid
flowchart LR
    A["Your Code"] --> B["Black Formatter"]
    B --> C["Ruff Linter"]
    C --> D["Mypy Type Checker"]
    D --> E["Pytest"]
    E --> F["Ready for Commit"]
```

To format your code manually:

```bash
black .
ruff --fix .
```

These checks are automatically run when you execute tests.

Sources: [pyproject.toml:1-15](), [pyproject.toml:41-49](), [pyproject.toml:51-113](), [CONTRIBUTING.md:59-65]()

## Testing

Flair uses pytest for testing. There are different types of tests you can run:

### Basic Tests

These tests check code formatting, linting, and basic functionality:

```bash
pytest
```

### Integration Tests

Integration tests train small models to verify that the training functionality works correctly:

```bash
pytest --runintegration
```

The integration tests take longer to run, so it's recommended to run the basic tests first.

```mermaid
graph TD
    A["Contributor Code"] --> B["Basic Tests"]
    B -- "Pass" --> C["Integration Tests"]
    C -- "Pass" --> D["Ready for Pull Request"]
    B -- "Fail" --> E["Fix Issues"]
    C -- "Fail" --> E
    E --> B
```

Sources: [CONTRIBUTING.md:36-57](), [.github/workflows/ci.yml:8-36]()

## Continuous Integration

Flair uses GitHub Actions for continuous integration. The CI workflow:

1. Sets up a Python 3.9 environment
2. Installs Flair dependencies
3. Runs tests
4. Caches downloaded models/datasets for faster future runs

This ensures that all contributions maintain code quality and don't break existing functionality.

Sources: [.github/workflows/ci.yml:1-36]()

## Common Development Tasks

### Adding a New Dependency

To add a new dependency:

1. Add it to `requirements.txt` for runtime dependencies
2. Add it to `requirements-dev.txt` for development dependencies
3. Update `setup.py` if needed

Sources: [requirements.txt:1-26](), [requirements-dev.txt:1-16](), [setup.py:1-24]()

### Creating a New Class

When creating a new class:

1. Follow the existing patterns and inheritance hierarchy
2. Make use of abstract base classes when appropriate
3. Implement all required methods from parent classes
4. Add type hints to all methods and parameters
5. Add docstrings in Google style format

```python
from abc import ABC, abstractmethod

class MyNewClass(ABC):
    """Short description of the class.
    
    Longer description that explains what this class does
    and how to use it.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    """
    
    def __init__(self, param1, param2):
        self.param1 = param1
        self.param2 = param2
    
    @abstractmethod
    def my_abstract_method(self):
        """Description of what this method does.
        
        Args:
            No arguments
            
        Returns:
            Description of return value
        """
        raise NotImplementedError
```

Sources: [flair/splitter.py:15-29](), [pyproject.toml:109-111]()

### Finding Subclasses

Flair provides utility functions for working with class hierarchies:

- `get_non_abstract_subclasses`: Get all non-abstract subclasses of a given class
- `get_state_subclass_by_name`: Find a subclass by name

Use these functions when you need to work with different implementations of an abstract class.

Sources: [flair/class_utils.py:14-26]()

## Common Issues and Solutions

### Import Errors

If you encounter import errors for optional dependencies, use the `lazy_import` function:

```python
from flair.class_utils import lazy_import

# Import a module with optional dependency
spacy = lazy_import("word-embeddings", "spacy")

# Import specific symbols from a module
Word2Vec, KeyedVectors = lazy_import(
    "word-embeddings", "gensim.models", "Word2Vec", "KeyedVectors"
)
```

Sources: [flair/class_utils.py:30-50]()

### Device Configuration

If you're having issues with GPU usage, you can force Flair to use the CPU by setting:

```python
import os
os.environ["FLAIR_DEVICE"] = "cpu"
import flair
```

Sources: [flair/__init__.py:25-34]()

## Contributing Your Changes

1. Before submitting a PR, ensure:
   - Your code is formatted correctly (Black, Ruff)
   - All tests pass
   - You've added tests for your new features
   - You've updated documentation if necessary

2. Create a Pull Request with:
   - A clear description of the changes
   - Reference to any related issues
   - Any additional context that might be helpful

Sources: [CONTRIBUTING.md:1-9]()

## Documentation

When adding new features, make sure to update the documentation:

1. Add docstrings in Google style format to all new classes and methods
2. Update README.md if necessary
3. Consider adding examples to the tutorials directory

Sources: [docs/conf.py:102-111]()

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [flair/__init__.py](flair/__init__.py)
- [flair/class_utils.py](flair/class_utils.py)
- [flair/splitter.py](flair/splitter.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements.txt](requirements.txt)
- [resources/docs/KOR_docs/README.md](resources/docs/KOR_docs/README.md)
- [setup.py](setup.py)
- [tests/resources/text_sequences/resume1.txt](tests/resources/text_sequences/resume1.txt)
- [tests/test_sentence_labeling.py](tests/test_sentence_labeling.py)

</details>



This document provides detailed instructions for setting up and installing the Flair NLP library. It covers both standard installation for users and development environment setup for contributors. For information about training and evaluating models after installation, see [Model Training and Evaluation](#6.2).

## System Requirements

Flair has specific system requirements that must be met before installation:

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| Python      | 3.9 or higher | Flair takes advantage of modern Python features |
| Operating System | Windows, macOS, Linux | Cross-platform compatibility |
| Disk Space  | ~1 GB | For the library and dependencies |
| RAM         | 4 GB minimum, 8+ GB recommended | More RAM needed for larger models |
| GPU         | Optional | CUDA-capable GPU recommended for training models |

Sources: [setup.py:23](), [CONTRIBUTING.md:27-28]()

## Standard Installation

### Basic Installation

The simplest way to install Flair is using pip:

```bash
pip install flair
```

This installs the core Flair library and all required dependencies.

Sources: [README.md:49-53]()

### Optional Dependencies

Flair offers optional dependencies for specific functionality:

```bash
# For word embeddings (gensim and bpemb)
pip install flair[word-embeddings]
```

Sources: [setup.py:19-21]()

## Configuration

### Cache Directory

Flair stores downloaded models and embeddings in a cache directory:

```mermaid
flowchart TD
    A["Environment Check"] --> B{"FLAIR_CACHE_ROOT set?"}
    B -->|Yes| C["Use specified path"]
    B -->|No| D["Use default: ~/.flair"]
    C --> E["Cache directory configured"]
    D --> E
```

The cache location can be configured through an environment variable:

```bash
# Linux/macOS
export FLAIR_CACHE_ROOT=/path/to/custom/cache

# Windows
set FLAIR_CACHE_ROOT=C:\path\to\custom\cache
```

Sources: [flair/__init__.py:11-16]()

### Device Configuration

Flair automatically selects the appropriate device (GPU/CPU) for model operations:

```mermaid
flowchart TD
    A["Device Selection"] --> B{"FLAIR_DEVICE set?"}
    B -->|Yes| C{"FLAIR_DEVICE='cpu'?"}
    B -->|No| D{"CUDA available?"}
    C -->|Yes| E["Use CPU"]
    C -->|No| F["Use specified GPU"]
    D -->|Yes| G["Use first GPU (cuda:0)"]
    D -->|No| E
    F --> H["Device configured"]
    G --> H
    E --> H
```

To explicitly set the device:

```bash
# Use CPU even if GPU is available
export FLAIR_DEVICE=cpu

# Use a specific GPU (if multiple are available)
export FLAIR_DEVICE=0  # Uses cuda:0
```

Sources: [flair/__init__.py:18-34]()

## Development Environment Setup

For contributors who want to develop or modify Flair, a development environment setup is required.

### Clone Repository

First, clone the Flair repository:

```bash
git clone https://github.com/flairNLP/flair.git
cd flair
```

### Install Development Dependencies

Install the necessary development tools and dependencies:

```bash
pip install -r requirements-dev.txt
pip install -e .
```

This installs Flair in development mode, allowing changes to the source code to take effect immediately without reinstallation.

Sources: [CONTRIBUTING.md:30-34]()

## System Architecture

The following diagram illustrates how the installation components relate to the Flair system architecture:

```mermaid
graph TD
    subgraph "Installation Components"
        pip["pip install flair"] --> core["Core Package"]
        pip --> deps["Dependencies"]
        devSetup["Development Setup"] --> devDeps["Development Dependencies"]
        devSetup --> core
    end
    
    subgraph "Runtime Configuration"
        env["Environment Variables"] --> cache["Cache Configuration"]
        env --> device["Device Selection"]
    end
    
    subgraph "Flair System"
        core --> dataStructures["Data Structures\n(Sentence, Token, etc.)"]
        core --> models["Models\n(Classifiers, Taggers)"]
        deps --> embeddings["Embeddings System"]
        cache --> embeddings
        device --> models
        device --> embeddings
    end
    
    dataStructures --> models
    embeddings --> models
```

Sources: [flair/__init__.py:11-34](), [setup.py:6-24]()

## Code Environment and Dependencies

The following diagram shows how Flair's dependencies relate to its core functionality:

```mermaid
flowchart TD
    subgraph "Flair Library"
        Core["Core Functionality"]
        Embeddings["Embeddings"]
        Models["Models"]
        Training["Training System"]
    end
    
    subgraph "Dependencies"
        PyTorch["torch>=1.13.1"]
        Transformers["transformers>=4.25.0"]
        SciPy["scikit-learn>=1.0.2"]
        HF["huggingface-hub>=0.10.0"]
        OtherDeps["Other Dependencies"]
    end
    
    subgraph "Optional Dependencies"
        WordEmbed["word-embeddings\ngensim>=4.2.0\nbpemb>=0.3.5"]
    end
    
    Core --> Embeddings
    Core --> Models
    Core --> Training
    
    PyTorch --> Core
    PyTorch --> Models
    PyTorch --> Training
    
    Transformers --> Embeddings
    HF --> Embeddings
    
    SciPy --> Models
    SciPy --> Training
    
    OtherDeps --> Core
    
    WordEmbed -.-> Embeddings
```

Sources: [requirements.txt:1-26](), [setup.py:19-21]()

## Testing

After setting up the development environment, it's important to run tests to ensure everything is working correctly.

### Running Tests

There are different test types in Flair:

```bash
# Run type checks and formatting tests only
pytest flair

# Run all basic tests
pytest

# Run integration tests (trains small models)
pytest --runintegration
```

Integration tests may take longer to run as they train small models.

Sources: [CONTRIBUTING.md:38-54]()

## Troubleshooting

### Common Installation Issues

| Issue | Possible Solution |
|-------|------------------|
| `ModuleNotFoundError` | Ensure all dependencies are correctly installed |
| CUDA errors | Check CUDA version compatibility with PyTorch |
| Memory errors | Reduce batch size or model size if RAM/VRAM is limited |
| Slow performance | Set `FLAIR_DEVICE` environment variable to use GPU |
| Import errors | Ensure Python 3.9+ is being used |

### Verifying Installation

To verify that Flair is correctly installed:

```python
import flair
print(flair.__version__)
```

This should print the current version of Flair without errors.

Sources: [.github/workflows/ci.yml:34-36]()

## Additional Tools

### Sentence Splitters

Flair requires proper text processing components that are set up during installation:

```mermaid
graph TD
    subgraph "Flair Text Processing System"
        A["Input Text"]
        B["SentenceSplitter"]
        C["Tokenizer"]
        D["Sentence Objects"]
        E["Token Objects"]
        
        B -->|inherits from| BS["SentenceSplitter\n(Abstract Base Class)"]
        
        BS -->|implementations| SSS["SegtokSentenceSplitter\n(Default)"]
        BS -->|implementations| SPS["SpacySentenceSplitter"]
        BS -->|implementations| SSPS["SciSpacySentenceSplitter"]
        BS -->|implementations| TSS["TagSentenceSplitter"]
        BS -->|implementations| NSS["NewlineSentenceSplitter"]
        BS -->|implementations| NOSS["NoSentenceSplitter"]
        
        A --> B
        B --> D
        D --> C
        C --> E
    end
```

Sources: [flair/splitter.py:15-28](), [flair/splitter.py:72-79]()

These components are automatically set up during installation but may require additional configuration for specialized use cases.

---

# Page: Model Training and Evaluation

# Model Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/docs/EXPERIMENTS.md](resources/docs/EXPERIMENTS.md)

</details>



This document provides a comprehensive guide to training and evaluating models in the Flair NLP library. It covers the key components involved in the training process, configuration options, and evaluation procedures. For information about setting up a development environment, see [Setup and Installation](#6.1).

## Overview

The Flair library provides a streamlined approach to training NLP models through its `ModelTrainer` class, which manages the training loop, evaluation, and model persistence. This guide explains how to efficiently train models for various NLP tasks like named entity recognition, part-of-speech tagging, and text classification.

```mermaid
flowchart TB
    subgraph "Training Components"
        C["Corpus"] --> MT["ModelTrainer"]
        M["Model"] --> MT
        TP["TrainerPlugin"] -.-> MT
    end
    
    subgraph "Training Process"
        MT --> TL["Training Loop"]
        TL --> |"forward_loss()"| M
        TL --> |"evaluate()"| M
        TL --> |"save()"| SM["Saved Model"]
    end
    
    subgraph "Evaluation"
        SM --> EM["Evaluation Metrics"]
        EM --> |"Results"| R["F1, Accuracy, etc."]
    end
```
**Diagram: Core Training and Evaluation Flow**

Sources: [flair/trainers/trainer.py]()

## Training Components

### ModelTrainer

The `ModelTrainer` class is the central component for training models in Flair. It handles the training loop, evaluation, and model persistence.

```python
trainer: ModelTrainer = ModelTrainer(model, corpus)
trainer.train('output/path', 
              learning_rate=0.1,
              train_with_dev=True,
              max_epochs=150)
```

Key parameters for the `train()` method include:
- `base_path`: Path where model checkpoints will be saved
- `learning_rate`: Initial learning rate (default: 0.1)
- `mini_batch_size`: Size of mini-batches during training (default: 32)
- `max_epochs`: Maximum number of training epochs (default: 100)
- `train_with_dev`: Whether to train with the development set
- `embeddings_storage_mode`: How to store word embeddings ('none', 'cpu', or 'gpu')

Sources: [flair/trainers/trainer.py]()

### Models

Flair supports various model types that can be trained with `ModelTrainer`:

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +forward_loss()
        +evaluate()
        +save()
        +load()
    }
    
    class Classifier {
        <<abstract>>
        +predict()
    }
    
    class SequenceTagger {
        +tag_dictionary
        +predict()
    }
    
    class TextClassifier {
        +predict()
    }
    
    class RelationExtractor {
        +predict()
    }
    
    Model <|-- Classifier
    Classifier <|-- SequenceTagger
    Classifier <|-- TextClassifier
    Classifier <|-- RelationExtractor
```
**Diagram: Model Types for Training**

Sources: [flair/models/sequence_tagger_model.py](), [flair/models/text_classification_model.py](), [flair/models/relation_extractor_model.py]()

### Corpus

The `Corpus` class provides training, development, and test data for model training. Flair supports various corpus types for different datasets and formats.

```mermaid
classDiagram
    class Corpus {
        +train: List~Dataset~
        +dev: List~Dataset~
        +test: List~Dataset~
        +make_tag_dictionary()
        +obtain_statistics()
    }
    
    class ColumnCorpus {
        +column_format
    }
    
    class JsonlCorpus {
        +text_field
        +label_field
    }
    
    class MultiCorpus {
        +corpora: List~Corpus~
    }
    
    Corpus <|-- ColumnCorpus
    Corpus <|-- JsonlCorpus
    Corpus <|-- MultiCorpus
```
**Diagram: Corpus Types**

Sources: [flair/datasets/sequence_labeling.py](), [flair/data.py]()

### TrainerPlugins

Flair supports plugins to customize the training process. These are optional components that can be added to a `ModelTrainer` to modify its behavior.

```mermaid
classDiagram
    class TrainerPlugin {
        <<interface>>
        +on_epoch_begin()
        +on_epoch_end()
        +on_batch_begin()
        +on_batch_end()
    }
    
    class LearningRateScheduler {
        +scheduler
        +on_epoch_end()
    }
    
    class EarlyStoppingPlugin {
        +patience
        +on_epoch_end()
    }
    
    TrainerPlugin <|-- LearningRateScheduler
    TrainerPlugin <|-- EarlyStoppingPlugin
```
**Diagram: TrainerPlugins for Customizing Training**

Sources: [flair/trainers/plugins.py]()

## Training Process

### Training Loop

The training process in Flair follows a standard epoch-based loop with evaluation steps:

```mermaid
sequenceDiagram
    participant ModelTrainer
    participant Model
    participant Corpus
    participant Optimizer
    
    ModelTrainer->>ModelTrainer: Initialize training
    
    loop For each epoch
        ModelTrainer->>Corpus: Get training batches
        
        loop For each batch
            ModelTrainer->>Model: forward_loss(batch)
            Model-->>ModelTrainer: Return loss
            ModelTrainer->>Optimizer: optimizer.step()
        end
        
        ModelTrainer->>Model: evaluate(corpus.dev)
        Model-->>ModelTrainer: Return metrics
        
        alt Best model so far
            ModelTrainer->>Model: save(best_model_path)
        end
        
        ModelTrainer->>ModelTrainer: Check early stopping
    end
    
    ModelTrainer->>Model: evaluate(corpus.test)
    Model-->>ModelTrainer: Return final metrics
```
**Diagram: Training Loop Sequence**

Sources: [flair/trainers/trainer.py]()

### Example Training Configuration

Here's a complete example for training a named entity recognition model:

```python
from flair.data import Corpus
from flair.datasets import CONLL_03
from flair.embeddings import TokenEmbeddings, WordEmbeddings, StackedEmbeddings, FlairEmbeddings
from flair.models import SequenceTagger
from flair.trainers import ModelTrainer

# 1. Get the corpus
corpus: Corpus = CONLL_03(base_path='resources/tasks')

# 2. Define tag type
tag_type = 'ner'

# 3. Create tag dictionary
tag_dictionary = corpus.make_tag_dictionary(tag_type=tag_type)

# 4. Initialize embeddings
embedding_types: list[TokenEmbeddings] = [
    WordEmbeddings('glove'),
    FlairEmbeddings('news-forward'),
    FlairEmbeddings('news-backward'),
]
embeddings = StackedEmbeddings(embeddings=embedding_types)

# 5. Initialize sequence tagger
tagger = SequenceTagger(hidden_size=256,
                       embeddings=embeddings,
                       tag_dictionary=tag_dictionary,
                       tag_type=tag_type)

# 6. Initialize trainer
trainer = ModelTrainer(tagger, corpus)

# 7. Start training
trainer.train('resources/taggers/example-ner',
              learning_rate=0.1,
              mini_batch_size=32,
              max_epochs=150,
              train_with_dev=True)
```

Sources: [resources/docs/EXPERIMENTS.md:38-88]()

### Configuration Options

The `ModelTrainer.train()` method accepts various parameters to customize the training process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| base_path | str | - | Path to save model checkpoints |
| learning_rate | float | 0.1 | Initial learning rate |
| mini_batch_size | int | 32 | Mini batch size |
| mini_batch_chunk_size | int | None | If set, chunks each batch into smaller units |
| max_epochs | int | 100 | Maximum number of epochs |
| scheduler | LRScheduler | AnnealOnPlateau | Learning rate scheduler |
| train_with_dev | bool | False | Use dev data for training if true |
| embeddings_storage_mode | str | 'none' | Storage mode for embeddings ('none', 'cpu', 'gpu') |
| checkpoint | bool | False | Save a checkpoint each epoch |
| anneal_factor | float | 0.5 | Learning rate annealing factor |
| patience | int | 3 | Patience for early stopping |

Sources: [flair/trainers/trainer.py]()

## Evaluation

### Evaluation Metrics

Flair supports various evaluation metrics depending on the task:

- **Sequence Labeling (NER, POS)**: Precision, Recall, F1-score per class and micro/macro averages
- **Text Classification**: Accuracy, Precision, Recall, F1-score, Confusion Matrix
- **Relation Extraction**: Precision, Recall, F1-score

### Evaluation Process

Evaluation happens automatically during training at the end of each epoch. Additionally, you can manually evaluate a trained model:

```python
# Load a trained model
model = SequenceTagger.load('resources/taggers/example-ner/best-model.pt')

# Get evaluation result on test data
result = model.evaluate(corpus.test)

# Print detailed results
result.log_line()
result.detailed_results
```

The `evaluate()` method returns a `Result` object containing various metrics and statistics.

Sources: [flair/models/sequence_tagger_model.py](), [flair/trainers/trainer.py]()

### Monitoring Training

During training, Flair provides progress updates, including:
- Current epoch, loss, and learning rate
- Time taken for each epoch
- Evaluation metrics on development data
- Best model score so far

You can monitor these metrics in real-time in the console or integrate them with external monitoring tools.

## Best Practices

### Optimizing Training Performance

1. **Memory Management**: Use `embeddings_storage_mode='none'` for large datasets to avoid out-of-memory errors.
2. **Batch Size**: Adjust `mini_batch_size` based on available GPU memory and dataset size.
3. **GPU Acceleration**: Ensure PyTorch is properly configured to use available GPUs.
4. **Checkpointing**: Enable checkpointing for long training runs to avoid losing progress.

### Task-Specific Recommendations

Based on experiments from the Flair repository, here are recommended configurations for different NLP tasks:

| Task | Dataset | Embeddings | Hidden Size | Other Parameters |
|------|---------|------------|-------------|------------------|
| NER (English) | CoNLL-03 | GloVe + PooledFlairEmbeddings | 256 | train_with_dev=True, max_epochs=150 |
| NER (German) | CoNLL-03 German | FastText + PooledFlairEmbeddings | 256 | train_with_dev=True, max_epochs=150 |
| NER (Dutch) | CoNLL-02 | TransformerWordEmbeddings | 256 | train_with_dev=True, max_epochs=150 |
| POS Tagging | Penn Treebank | WordEmbeddings + FlairEmbeddings | 256 | train_with_dev=True, max_epochs=150 |
| Chunking | CoNLL-2000 | WordEmbeddings + FlairEmbeddings | 256 | train_with_dev=True, max_epochs=150 |

Sources: [resources/docs/EXPERIMENTS.md]()

### Handling Large Datasets

For large datasets, consider these techniques:
1. Use `embeddings_storage_mode='none'` to avoid storing embeddings in memory
2. Reduce batch size if facing memory issues
3. Use `mini_batch_chunk_size` to process batches in smaller chunks
4. Consider using simpler embeddings if training time is an issue

Sources: [flair/trainers/trainer.py]()

## Advanced Training Options

### Using TrainerPlugins

You can extend the training process with plugins:

```python
from flair.trainers import ModelTrainer
from flair.trainers.plugins import EarlyStoppingPlugin, LearningRateSchedulerPlugin

trainer = ModelTrainer(model, corpus)

# Add early stopping plugin
early_stopping = EarlyStoppingPlugin(
    patience=5,
    monitor_key='f1-score',
    monitor_mode='max'
)
trainer.add_plugin(early_stopping)

# Add learning rate scheduler plugin
lr_scheduler = LearningRateSchedulerPlugin(
    scheduler=torch.optim.lr_scheduler.StepLR,
    step_size=5,
    gamma=0.5
)
trainer.add_plugin(lr_scheduler)

# Train with plugins
trainer.train('resources/models/example-model')
```

Sources: [flair/trainers/plugins.py]()

### Using Callbacks

Training can be further customized using callback functions for status updates:

```python
def training_status_callback(status):
    # Log status to external system
    print(f"Epoch {status['epoch']}: loss = {status['loss']}")

trainer.train('resources/models/example-model',
              callback=training_status_callback)
```

Sources: [flair/trainers/trainer.py]()

## Conclusion

Flair provides a flexible and powerful framework for training and evaluating NLP models. The `ModelTrainer` class simplifies the training process while offering extensive customization options through plugins and parameters. By following the practices outlined in this guide, you can efficiently train high-quality models for a variety of NLP tasks.

For specific use cases and examples of different NLP tasks, refer to the documentation for [Main Functionalities](#3).