<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNRE · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [opennre/__init__.py](opennre/__init__.py)
- [opennre/framework/__init__.py](opennre/framework/__init__.py)
- [opennre/framework/bag_re.py](opennre/framework/bag_re.py)
- [opennre/framework/data_loader.py](opennre/framework/data_loader.py)
- [opennre/pretrain.py](opennre/pretrain.py)

</details>



This document outlines the overall architecture of OpenNRE, a modular toolkit for neural relation extraction. For an introduction to the toolkit's purpose and capabilities, see [Overview](#1).

## Core Architecture

OpenNRE implements a layered, modular architecture that enables flexible composition of different components for various relation extraction tasks. The system is designed to support both supervised and distantly supervised relation extraction using various neural network architectures.

```mermaid
graph TD
    subgraph "Core Components"
        Encoders["Sentence Encoders"]
        Models["Relation Extraction Models"]
        Frameworks["Training Frameworks"]
        DataLoaders["Data Loaders"]
    end
    
    subgraph "External Resources"
        Datasets["Benchmark Datasets"]
        PretrainedModels["Pre-trained Models"]
    end
    
    subgraph "Utilities"
        Pretrain["pretrain module"]
    end
    
    Pretrain -->|"downloads"| PretrainedModels
    Pretrain -->|"downloads"| Datasets
    
    Encoders -->|"embedded by"| Models
    DataLoaders -->|"feed data to"| Frameworks
    Models -->|"trained by"| Frameworks
    
    PretrainedModels -->|"initialize"| Encoders
    Datasets -->|"train/evaluate"| Frameworks
```

Sources: `opennre/pretrain.py`, `opennre/framework/__init__.py`

## Component Layers

The architecture consists of four main layers, each with specific responsibilities:

| Layer | Responsibility | Key Components |
|-------|---------------|----------------|
| **Encoder Layer** | Transforms text into vector representations | BERTEncoder, CNNEncoder, PCNNEncoder |
| **Model Layer** | Performs relation classification | SoftmaxNN, SigmoidNN, BagAttention |
| **Framework Layer** | Manages training and evaluation | SentenceRE, BagRE, MultiLabelSentenceRE |
| **Data Layer** | Handles data loading and preprocessing | SentenceREDataset, BagREDataset |

### Encoder Layer

The encoder layer is responsible for transforming raw text into vector representations that capture semantic information relevant to relation extraction.

```mermaid
classDiagram
    class BaseEncoder {
        <<abstract>>
        +tokenize(item)
        +forward(token, pos1, pos2)
    }
    
    class BERTEncoder {
        -bert
        -tokenizer
        +forward(token, att_mask, pos1, pos2)
        +tokenize(item)
    }
    
    class BERTEntityEncoder {
        -bert
        -tokenizer
        -linear
        +forward(token, att_mask, pos1, pos2)
        +tokenize(item)
    }
    
    class CNNEncoder {
        -conv
        -word_embedding
        -pos1_embedding
        -pos2_embedding
        +forward(token, pos1, pos2)
        +tokenize(item)
    }
    
    class PCNNEncoder {
        -conv
        -mask_embedding
        -pool
        +forward(token, pos1, pos2, mask)
        +tokenize(item)
    }
    
    BaseEncoder <|-- CNNEncoder
    BaseEncoder <|-- PCNNEncoder
    BaseEncoder <|-- BERTEncoder
    BERTEncoder <|-- BERTEntityEncoder
```

Sources: `opennre/__init__.py`

### Model Layer

The model layer implements relation extraction models that use encoder outputs to predict relations between entities.

```mermaid
graph TD
    subgraph "Models"
        SoftmaxNN["SoftmaxNN (sentence-level)"]
        SigmoidNN["SigmoidNN (multi-label)"]
        BagAttention["BagAttention (bag-level)"]
        BagAverage["BagAverage (bag-level)"]
        BagOne["BagOne (bag-level)"]
    end
    
    subgraph "Encoders"
        BERT["BERTEncoder"]
        BERTEntity["BERTEntityEncoder"]
        CNN["CNNEncoder"]
        PCNN["PCNNEncoder"]
    end
    
    CNN -->|"encodes for"| SoftmaxNN
    CNN -->|"encodes for"| SigmoidNN
    CNN -->|"encodes for"| BagAttention
    
    PCNN -->|"encodes for"| BagAttention
    PCNN -->|"encodes for"| BagAverage
    PCNN -->|"encodes for"| BagOne
    
    BERT -->|"encodes for"| SoftmaxNN
    BERT -->|"encodes for"| SigmoidNN
    
    BERTEntity -->|"encodes for"| SoftmaxNN
    BERTEntity -->|"encodes for"| SigmoidNN
```

Sources: `opennre/pretrain.py:126-178`

### Framework Layer

The framework layer provides high-level interfaces for training and evaluation of relation extraction models.

```mermaid
graph TD
    subgraph "Frameworks"
        SentenceRE["SentenceRE (sentence-level RE)"]
        BagRE["BagRE (bag-level RE)"]
        MultiLabelSentenceRE["MultiLabelSentenceRE (multi-label)"]
    end
    
    subgraph "Data Loaders"
        SentenceRELoader["SentenceRELoader"]
        BagRELoader["BagRELoader"]
        MultiLabelSentenceRELoader["MultiLabelSentenceRELoader"]
    end
    
    subgraph "Models"
        SentenceModels["Sentence-level Models (SoftmaxNN)"]
        MultiLabelModels["Multi-label Models (SigmoidNN)"]
        BagModels["Bag-level Models (BagAttention, etc.)"]
    end
    
    SentenceRELoader -->|"feeds data to"| SentenceRE
    BagRELoader -->|"feeds data to"| BagRE
    MultiLabelSentenceRELoader -->|"feeds data to"| MultiLabelSentenceRE
    
    SentenceModels -->|"used by"| SentenceRE
    MultiLabelModels -->|"used by"| MultiLabelSentenceRE
    BagModels -->|"used by"| BagRE
```

Sources: `opennre/framework/__init__.py:1-20`, `opennre/framework/bag_re.py:1-185`

### Data Layer

OpenNRE provides specialized data handling components for different relation extraction scenarios.

```mermaid
graph TD
    subgraph "Datasets"
        SentenceREDataset["SentenceREDataset"]
        BagREDataset["BagREDataset"]
        MultiLabelSentenceREDataset["MultiLabelSentenceREDataset"]
    end
    
    subgraph "Data Loaders"
        SentenceRELoader["SentenceRELoader"]
        BagRELoader["BagRELoader"]
        MultiLabelSentenceRELoader["MultiLabelSentenceRELoader"]
    end
    
    subgraph "External Data"
        BenchmarkDatasets["Benchmark Datasets (NYT10, Wiki80, etc.)"]
    end
    
    SentenceREDataset -->|"loaded by"| SentenceRELoader
    BagREDataset -->|"loaded by"| BagRELoader
    MultiLabelSentenceREDataset -->|"loaded by"| MultiLabelSentenceRELoader
    
    BenchmarkDatasets -->|"parsed into"| SentenceREDataset
    BenchmarkDatasets -->|"parsed into"| BagREDataset
    BenchmarkDatasets -->|"parsed into"| MultiLabelSentenceREDataset
```

Sources: `opennre/framework/data_loader.py:1-458`

## Data Flow

### Training Flow

The following diagram illustrates how data flows through the system during training:

```mermaid
sequenceDiagram
    participant User
    participant Framework as "Framework (SentenceRE/BagRE)"
    participant DataLoader as "DataLoader"
    participant Model as "Model"
    participant Encoder as "Encoder"
    
    User->>Framework: Initialize training
    Framework->>DataLoader: Load dataset
    DataLoader->>Framework: Return processed data batches
    
    loop For each epoch
        loop For each batch
            Framework->>Model: Forward pass (input + label)
            Model->>Encoder: tokenize() and forward()
            Encoder->>Model: Return encoded representations
            Model->>Framework: Return predictions
            Framework->>Framework: Calculate loss
            Framework->>Framework: Backpropagate & update parameters
        end
        Framework->>Framework: Evaluate on validation set
    end
    
    Framework->>User: Return trained model and metrics
```

Sources: `opennre/framework/bag_re.py:100-153`

### Inference Flow

The following diagram shows how data flows during inference:

```mermaid
sequenceDiagram
    participant User
    participant Model as "Model (e.g., SoftmaxNN)"
    participant Encoder as "Encoder (e.g., BERTEncoder)"
    
    User->>Model: infer({'text': '...', 'h': {'pos': (...)}, 't': {'pos': (...)}})
    Model->>Encoder: tokenize(item)
    Encoder->>Model: Return tokenized data
    Model->>Encoder: forward(tokens, ...)
    Encoder->>Model: Return encoded representation
    Model->>Model: Apply classification layer
    Model->>User: Return (relation, confidence)
```

Sources: `opennre/pretrain.py:126-178`, `README.md:97-115`

## Resource Management

OpenNRE includes a comprehensive system for managing pretrained models and datasets:

```mermaid
graph TD
    subgraph "Download System (pretrain module)"
        Download["download() function"]
        GetModel["get_model() function"]
        CheckRoot["check_root() function"]
    end
    
    subgraph "Benchmark Datasets"
        NYT10["NYT10"]
        Wiki80["Wiki80"]
        TACRED["TACRED"]
        SemEval["SemEval"]
    end
    
    subgraph "Pretrained Resources"
        BERT["bert-base-uncased"]
        GloVe["GloVe embeddings"]
        ModelCheckpoints["Pretrained model checkpoints"]
    end
    
    Download -->|"downloads"| NYT10
    Download -->|"downloads"| Wiki80
    Download -->|"downloads"| TACRED
    Download -->|"downloads"| SemEval
    Download -->|"downloads"| BERT
    Download -->|"downloads"| GloVe
    
    GetModel -->|"loads"| BERT
    GetModel -->|"loads"| GloVe
    GetModel -->|"loads"| ModelCheckpoints
    GetModel -->|"creates"| ReadyModels["Ready-to-use models"]
    
    CheckRoot -->|"ensures"| Directory["~/.opennre directory structure"]
```

Sources: `opennre/pretrain.py:11-96`, `opennre/pretrain.py:126-178`

## Component Interaction Example

The following diagram illustrates how components interact in a typical bag-level relation extraction task:

```mermaid
graph TD
    subgraph "Data Processing"
        RawData["Raw text data"]
        BagREDataset["BagREDataset"]
        BagRELoader["BagRELoader"]
    end
    
    subgraph "Model Components"
        PCNNEncoder["PCNNEncoder"]
        BagAttention["BagAttention"]
    end
    
    subgraph "Training Framework"
        BagRE["BagRE framework"]
        ForwardPass["Forward pass"]
        BackwardPass["Backward pass"]
        Evaluation["Evaluation"]
    end
    
    RawData -->|"loaded into"| BagREDataset
    BagREDataset -->|"processed by"| BagRELoader
    BagRELoader -->|"feeds batches to"| BagRE
    
    PCNNEncoder -->|"embedded in"| BagAttention
    BagAttention -->|"trained with"| BagRE
    
    BagRE -->|"performs"| ForwardPass
    ForwardPass -->|"uses"| BagAttention
    BagAttention -->|"uses"| PCNNEncoder
    ForwardPass -->|"followed by"| BackwardPass
    BackwardPass -->|"updates"| BagAttention
    BagAttention -->|"updates"| PCNNEncoder
    BackwardPass -->|"followed by"| Evaluation
```

Sources: `opennre/framework/bag_re.py`, `README.md:126-141`

## Usage Examples

The following shows how to use the pretrained models through the system architecture:

```python
# Load a pre-trained model
model = opennre.get_model('wiki80_bert_softmax')

# Use for inference
result = model.infer({
    'text': 'Bill Gates founded Microsoft.', 
    'h': {'pos': (0, 10)}, 
    't': {'pos': (19, 28)}
})
```

For training a custom model:

```python
# Create an encoder
sentence_encoder = CNNEncoder(
    token2id=word2id,
    max_length=120,
    word_size=50,
    position_size=5,
    hidden_size=230,
    word2vec=word2vec
)

# Create a model
model = SoftmaxNN(
    sentence_encoder=sentence_encoder, 
    num_class=len(rel2id),
    rel2id=rel2id
)

# Use a framework for training
framework = SentenceRE(
    model=model,
    train_path='data/train.txt',
    val_path='data/val.txt',
    test_path='data/test.txt',
    batch_size=64
)

# Train the model
framework.train_model()
```

Sources: `README.md:97-148`

## Summary

The OpenNRE architecture provides a modular, extensible framework for neural relation extraction. Key design principles include:

1. **Modularity**: Clear separation between encoders, models, and training frameworks allows for flexible component substitution
2. **Extensibility**: New encoders, models, or frameworks can be added without changing the core architecture
3. **Unified Interfaces**: Standardized interfaces for data loading, model training, and inference
4. **Resource Management**: Built-in utilities for downloading and managing datasets and pretrained models

This architecture supports both sentence-level and bag-level relation extraction, making it suitable for a wide range of relation extraction tasks and scenarios.

Sources: `README.md`, `opennre/framework/__init__.py`, `opennre/pretrain.py`

---

