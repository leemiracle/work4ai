<!-- source: DeepWiki mcp.deepwiki.com · repo flairNLP/flair · page 1 Overview · fetched 2026-11-19 -->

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

