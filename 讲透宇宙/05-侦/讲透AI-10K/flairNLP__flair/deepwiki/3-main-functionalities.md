<!-- source: DeepWiki mcp.deepwiki.com · repo flairNLP/flair · page 3 Main Functionalities · fetched 2026-11-19 -->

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

