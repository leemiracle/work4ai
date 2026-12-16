# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tests/test_inference.py](tests/test_inference.py)

</details>



OpenNRE is an open-source toolkit that provides a unified framework for implementing neural relation extraction models. This document introduces the basic concepts, system architecture, and core functionalities of OpenNRE, serving as an entry point for understanding the toolkit.

## What is OpenNRE?

OpenNRE is a framework designed for extracting structured relations between entities from plain text. It unifies the input and output interfaces of different relation extraction models and provides scalable options for implementing and experimenting with these models.

Relation extraction is a natural language processing (NLP) task that aims to identify relationships between entities mentioned in text. For example, from the sentence "Bill Gates founded Microsoft", a relation extraction system would extract the relation triple: (Bill Gates, founder of, Microsoft).

```mermaid
graph LR
    A["Plain Text"] --> B["Relation Extraction Model"]
    B --> C["Structured Relation"]
    D["Bill Gates founded Microsoft"] --> E["OpenNRE Model"]
    E --> F["(Bill Gates, founder of, Microsoft)"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
```

Sources: [README.md:7-11]()

## System Architecture

OpenNRE implements a modular architecture with four primary components:

1. **Encoder Layer**: Transforms natural language text into vector representations
2. **Model Layer**: Performs relation classification using the encoded representations
3. **Framework Layer**: Manages training, evaluation, and prediction workflows
4. **Data Layer**: Handles data loading, preprocessing, and batching

```mermaid
graph TD
    subgraph "OpenNRE Architecture"
        DataLoader["DataLoaders<br>(SentenceREDataLoader, BagREDataLoader)"] --> Framework["Training Frameworks<br>(SentenceRE, BagRE)"]
        Encoder["Sentence Encoders<br>(BERTEncoder, CNNEncoder, PCNNEncoder)"] --> Model["Relation Extraction Models<br>(SoftmaxNN, BagAttention)"]
        Model --> Framework
        Framework --> Output["Relation Predictions"]
        PretrainedModels["Pre-trained Models<br>(BERT, GloVe)"] -.-> Encoder
        Datasets["Benchmark Datasets<br>(NYT10, Wiki80, TACRED)"] -.-> DataLoader
    end
    
    style DataLoader fill:white
    style Framework fill:white
    style Encoder fill:white
    style Model fill:white
    style Output fill:white
    style PretrainedModels fill:white
    style Datasets fill:white
```

Sources: [README.md:5-13]()

## Key Capabilities

OpenNRE provides several key capabilities to support different relation extraction scenarios:

### Model Support

OpenNRE supports various relation extraction architectures, including:

1. **Sentence-level models**: Process one sentence at a time (e.g., `SoftmaxNN`, `SigmoidNN`)
2. **Bag-level models**: Process multiple sentences containing the same entity pair (e.g., `BagAttention`, `BagAverage`, `BagOne`)

For more details about these models, see [Models](#3).

### Encoder Support

The toolkit provides different text encoding strategies:

1. **BERT-based encoders**: Leverage pre-trained language models for encoding text (`BERTEncoder`, `BERTEntityEncoder`)
2. **CNN-based encoders**: Use convolutional neural networks for efficient encoding (`CNNEncoder`, `PCNNEncoder`)

For more details about encoders, see [Encoders](#4).

### Training Settings

OpenNRE supports two major training paradigms:

1. **Supervised relation extraction**: Training with manually labeled data
2. **Distantly supervised relation extraction**: Training with automatically generated labels using a knowledge base

```mermaid
graph LR
    subgraph "Training Paradigms"
        A["Supervised RE<br>(SentenceRE)"] --> B["Manual annotations<br>High quality / Small scale"]
        C["Distantly Supervised RE<br>(BagRE)"] --> D["Automatic annotations<br>Noisy / Large scale"]
    end
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
```

Sources: [README.md:7-13](), [README.md:126-141]()

### Pretrained Resources

OpenNRE provides access to:

1. **Pretrained models**: Ready-to-use relation extraction models
2. **Benchmark datasets**: Standard datasets for training and evaluating relation extraction systems

The available pretrained models include:

| Model | Dataset | Encoder Type | Notes |
|-------|---------|--------------|-------|
| wiki80_cnn_softmax | Wiki80 | CNN | Fast inference |
| wiki80_bert_softmax | Wiki80 | BERT | Better accuracy |
| wiki80_bertentity_softmax | Wiki80 | BERT with entity features | Best accuracy on Wiki80 |
| tacred_bert_softmax | TACRED | BERT | Standard BERT encoder |
| tacred_bertentity_softmax | TACRED | BERT with entity features | Best accuracy on TACRED |

Sources: [README.md:93-123]()

## Workflow

The typical workflow for using OpenNRE includes:

```mermaid
flowchart TD
    A["1. Choose/Implement<br>Encoder"] --> B["2. Choose/Implement<br>Model"]
    B --> C{"3. Training or Inference?"}
    C -->|Training| D["4a. Prepare Training Data"]
    C -->|Inference| E["4b. Load Pretrained Model"]
    D --> F["5a. Train Model"]
    E --> G["5b. Run Inference"]
    F --> H["6. Evaluate Results"]
    G --> I["6. Get Relation Predictions"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
```

### Example Usage

For quick inference using a pretrained model:

```python
import opennre
model = opennre.get_model('wiki80_cnn_softmax')
model.infer({
    'text': 'Bill Gates founded Microsoft in 1975.',
    'h': {'pos': (0, 10)},  # Position of head entity
    't': {'pos': (19, 28)}  # Position of tail entity
})
```

For training a new model, you can use the provided example scripts, which configure the training process with appropriate parameters for different scenarios.

Sources: [README.md:97-116](), [README.md:126-148]()

## System Requirements

### Dependencies

OpenNRE requires the following main dependencies:

- Python 3.6+
- PyTorch 1.6.0 (or compatible version matching your CUDA version)
- Transformers 3.4.0
- Scikit-learn 0.22.1
- NLTK 3.6.4+

For a complete list of dependencies, see [requirements.txt:1-7]().

### Installation

OpenNRE can be installed either as a Python package or by cloning the GitHub repository:

```bash
# Option 1: Install from GitHub
git clone https://github.com/thunlp/OpenNRE.git
cd OpenNRE
pip install -r requirements.txt
python setup.py install

# Option 2: For development
python setup.py develop
```

Sources: [README.md:49-82]()

## Related Pages

For more detailed information about specific components of OpenNRE, refer to the following pages:

- For detailed architecture information, see [System Architecture](#2)
- For relation extraction models, see [Models](#3)
- For sentence encoders, see [Encoders](#4)
- For data handling, see [Data Handling](#5)
- For pretrained resources, see [Pretrained Resources](#6)
- For usage examples, see [Usage Examples](#7)

Sources: [README.md:1-13]()

---

# Page: System Architecture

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

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [opennre/model/__init__.py](opennre/model/__init__.py)
- [opennre/model/bag_attention.py](opennre/model/bag_attention.py)
- [opennre/model/bag_average.py](opennre/model/bag_average.py)
- [opennre/model/bag_one.py](opennre/model/bag_one.py)
- [opennre/model/sigmoid_nn.py](opennre/model/sigmoid_nn.py)
- [opennre/model/softmax_nn.py](opennre/model/softmax_nn.py)

</details>



This page provides an overview of the relation extraction models supported by OpenNRE. It covers both sentence-level and bag-level relation extraction models, detailing their architectures, key features, and implementations. For information about encoders used by these models to transform text into vector representations, see [Encoders](#4).

## Model Architecture Overview

OpenNRE implements a modular approach to relation extraction models, separating the model architecture from the text encoding process. Models are responsible for converting encoded representations into relation predictions, while encoders handle the transformation of text into vector representations.

```mermaid
graph TD
    subgraph "Model Hierarchy"
        BaseModel["Base Models"]
        SentenceRE["SentenceRE (Abstract)"]
        BagRE["BagRE (Abstract)"]
        
        SoftmaxNN["SoftmaxNN"]
        SigmoidNN["SigmoidNN"]
        
        BagAttention["BagAttention"]
        BagAverage["BagAverage"]
        BagOne["BagOne"]
        
        BaseModel --> SentenceRE
        BaseModel --> BagRE
        
        SentenceRE --> SoftmaxNN
        SentenceRE --> SigmoidNN
        
        BagRE --> BagAttention
        BagRE --> BagAverage
        BagRE --> BagOne
    end
    
    Encoders["Sentence Encoders"] --> SentenceRE
    Encoders --> BagRE
```

Sources: [opennre/model/__init__.py:5-10](), [README.md:25-26]()

## Model Types

OpenNRE provides two main types of relation extraction models based on how they process input data:

1. **Sentence-level models**: Process individual sentences to extract relations between entities
2. **Bag-level models**: Process multiple sentences (bags) containing the same entity pair to extract relations

```mermaid
graph LR
    subgraph "Input Data"
        Sentence["Single Sentence"]
        Bag["Bag of Sentences"]
    end
    
    subgraph "Model Types"
        SentenceModels["Sentence-level Models"]
        BagModels["Bag-level Models"]
    end
    
    subgraph "Output"
        RelationClassification["Relation Classification"]
    end
    
    Sentence --> SentenceModels
    Bag --> BagModels
    
    SentenceModels --> RelationClassification
    BagModels --> RelationClassification
    
    SentenceModels --- SentenceTypes["SoftmaxNN\nSigmoidNN"]
    BagModels --- BagTypes["BagAttention\nBagAverage\nBagOne"]
```

Sources: [opennre/model/__init__.py:5-10](), [README.md:25-26]()

## Sentence-Level Models

Sentence-level models take a single sentence as input and predict the relation between a pair of entities in that sentence.

### SoftmaxNN

SoftmaxNN is a multi-class classification model for sentence-level relation extraction. It applies a softmax function to classify relations.

**Key features:**
- Uses a linear layer followed by softmax for classification
- Supports multi-class classification (one relation per entity pair)
- Implements the `infer()` method for inference on new data

**Implementation details:**
- Forward pass receives encoded sentence representation and projects it to relation space
- Uses dropout for regularization
- Provides mapping between relation IDs and relation names

```mermaid
classDiagram
    class SentenceRE {
        <<abstract>>
        +infer(item)
    }
    
    class SoftmaxNN {
        -sentence_encoder
        -fc: Linear
        -softmax: Softmax
        -rel2id: dict
        -id2rel: dict
        -drop: Dropout
        +infer(item)
        +forward(*args)
        +logit_to_score(logits)
    }
    
    SentenceRE <|-- SoftmaxNN
```

Sources: [opennre/model/softmax_nn.py:1-54]()

### SigmoidNN

SigmoidNN is a binary (or multi-label) classification model for sentence-level relation extraction. It applies a sigmoid function to enable multi-label classification where an entity pair can have multiple relations.

**Key features:**
- Uses sigmoid activation for multi-label classification
- Similar architecture to SoftmaxNN but with different output activation
- Suitable for cases where entity pairs can have multiple relations

```mermaid
classDiagram
    class SentenceRE {
        <<abstract>>
        +infer(item)
    }
    
    class SigmoidNN {
        -sentence_encoder
        -fc: Linear
        -rel2id: dict
        -id2rel: dict
        -drop: Dropout
        +forward(*args)
        +logit_to_score(logits)
    }
    
    SentenceRE <|-- SigmoidNN
```

Sources: [opennre/model/sigmoid_nn.py:1-40]()

## Bag-Level Models

Bag-level models handle multiple sentences (a "bag") containing the same entity pair. This approach is commonly used in distant supervision settings where the relation between an entity pair is known, but not which specific sentence expresses that relation.

### Data Structure for Bag-Level Models

Bag-level models receive multiple sentences containing the same entity pair as input:

```
[
  {
    'text': 'First sentence containing entity1 and entity2',
    'h': {'pos': [start_idx1, end_idx1], ...},
    't': {'pos': [start_idx2, end_idx2], ...}
  },
  {
    'text': 'Second sentence containing entity1 and entity2',
    'h': {'pos': [start_idx1, end_idx1], ...},
    't': {'pos': [start_idx2, end_idx2], ...}
  },
  ...
]
```

### BagAttention

BagAttention implements the attention mechanism for bag-level relation extraction. This model was proposed in the paper "Neural Relation Extraction with Selective Attention over Instances" and is a key feature of OpenNRE.

**Key features:**
- Uses attention mechanism to focus on the most informative sentences in a bag
- Computes attention scores between sentences and relation representations
- Weighted combination of sentence representations based on attention scores

**Implementation details:**
- Attention scores calculated using the relation embedding and sentence representations
- Optional diagonal attention matrix for additional representation power
- Supports both training and inference modes with different processing paths

```mermaid
graph TD
    subgraph "BagAttention Model"
        Input["Bag of Sentences"]
        Encoder["Sentence Encoder"]
        AttMatrix["Attention Calculation"]
        Weighted["Weighted Combination"]
        Classification["Relation Classification"]
        
        Input --> Encoder
        Encoder --> AttMatrix
        AttMatrix --> Weighted
        Encoder --> Weighted
        Weighted --> Classification
    end
```

Sources: [opennre/model/bag_attention.py:1-183](), [README.md:25-26]()

### BagAverage

BagAverage is a simpler bag-level model that uses the average of all sentence representations in a bag.

**Key features:**
- Averages all sentence representations in a bag
- Simple but effective approach for bag-level relation extraction
- Less computationally intensive than attention-based methods

**Implementation details:**
- Computes the mean of sentence representations for each bag
- Uses a linear layer for classification
- Supports both training and inference with optimizations for batch processing

```mermaid
graph TD
    subgraph "BagAverage Model"
        Input["Bag of Sentences"]
        Encoder["Sentence Encoder"]
        Average["Average Pooling"]
        Classification["Relation Classification"]
        
        Input --> Encoder
        Encoder --> Average
        Average --> Classification
    end
```

Sources: [opennre/model/bag_average.py:1-134]()

### BagOne

BagOne (also known as "max" approach) selects the sentence with the highest prediction score for the target relation.

**Key features:**
- Selects the most confident sentence for each relation
- During training, uses the known label to select the most informative sentence
- During inference, computes scores for all relations and selects the maximum

**Implementation details:**
- For training, selects the sentence with the highest score for the ground truth relation
- For inference, selects the sentence with the highest score for each relation
- Optimized implementation for batch processing

```mermaid
graph TD
    subgraph "BagOne Model"
        Input["Bag of Sentences"]
        Encoder["Sentence Encoder"]
        ScoreComputation["Score Computation"]
        MaxSelection["Maximum Selection"]
        Classification["Relation Classification"]
        
        Input --> Encoder
        Encoder --> ScoreComputation
        ScoreComputation --> MaxSelection
        MaxSelection --> Classification
    end
```

Sources: [opennre/model/bag_one.py:1-156]()

## Model Usage

Models in OpenNRE are designed to be used in conjunction with encoders. The general pattern is:

1. Initialize an encoder (e.g., CNN, PCNN, BERT)
2. Pass the encoder to a model (e.g., SoftmaxNN, BagAttention)
3. Train the model or use it for inference

### Available Pre-trained Models

OpenNRE provides several pre-trained models that can be loaded directly:

| Model Name | Dataset | Encoder | Model Type |
|------------|---------|---------|------------|
| wiki80_cnn_softmax | Wiki80 | CNN | SoftmaxNN |
| wiki80_bert_softmax | Wiki80 | BERT | SoftmaxNN |
| wiki80_bertentity_softmax | Wiki80 | BERTEntityEncoder | SoftmaxNN |
| tacred_bert_softmax | TACRED | BERT | SoftmaxNN |
| tacred_bertentity_softmax | TACRED | BERTEntityEncoder | SoftmaxNN |

These pre-trained models can be loaded with a single line of code:

```python
model = opennre.get_model('wiki80_bert_softmax')
```

Sources: [README.md:117-123]()

## Model Integration with Encoders

The following diagram shows how models interact with encoders in OpenNRE:

```mermaid
sequenceDiagram
    participant User
    participant Model as Relation Model
    participant Encoder as Sentence Encoder
    
    User->>Model: infer(input_data)
    Model->>Encoder: tokenize(input_data)
    Encoder-->>Model: token, pos1, pos2, mask
    Model->>Encoder: forward(token, pos1, pos2, mask)
    Encoder-->>Model: sentence_representation
    Model->>Model: fc(sentence_representation)
    Model->>User: relation, confidence_score
```

The model first uses the encoder to tokenize the input data and convert it into vector representations. It then applies a classification layer to predict the relation between the entities.

Sources: [opennre/model/softmax_nn.py:28-39](), [opennre/model/bag_attention.py:33-66]()

---

# Page: Sentence-Level Models

# Sentence-Level Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/test_multilabel_bert.py](example/test_multilabel_bert.py)
- [example/test_multilabel_cnn.py](example/test_multilabel_cnn.py)
- [example/train_supervised_bert.py](example/train_supervised_bert.py)
- [example/train_supervised_cnn.py](example/train_supervised_cnn.py)
- [opennre/model/__init__.py](opennre/model/__init__.py)
- [opennre/model/bag_average.py](opennre/model/bag_average.py)
- [opennre/model/bag_one.py](opennre/model/bag_one.py)
- [opennre/model/sigmoid_nn.py](opennre/model/sigmoid_nn.py)
- [opennre/model/softmax_nn.py](opennre/model/softmax_nn.py)

</details>



## Introduction

Sentence-Level Models in OpenNRE are designed for relation extraction at the individual sentence level, where each input example is a single sentence containing a pair of entities. These models classify the relationship between the two marked entities in the sentence. For models that handle multiple sentences per entity pair (distant supervision setting), see [Bag-Level Models](#3.2).

Sources: [opennre/model/softmax_nn.py:1-55](), [opennre/model/sigmoid_nn.py:1-41]()

## Model Architecture

OpenNRE provides two primary sentence-level relation extraction models:

1. **SoftmaxNN**: A standard softmax classifier for single-label classification
2. **SigmoidNN**: A sigmoid-based classifier for multi-label classification

Both models follow a similar architecture where a sentence encoder produces representations which are then fed to a classifier layer.

```mermaid
graph TD
    subgraph "Sentence-Level Model Architecture"
        Input["Input Sentence with Entity Markers"] --> Tokenizer["Tokenizer"]
        Tokenizer --> Encoder["Sentence Encoder (BERT/CNN/PCNN)"]
        Encoder --> Representation["Sentence Representation"]
        Representation --> Dropout["Dropout Layer"]
        Dropout --> FC["Fully Connected Layer"]
        FC --> Activation["Activation (Softmax/Sigmoid)"]
        Activation --> Prediction["Relation Prediction"]
    end
```

Sources: [opennre/model/softmax_nn.py:5-54](), [opennre/model/sigmoid_nn.py:5-40]()

### SoftmaxNN

SoftmaxNN is the standard classifier for sentence-level relation extraction tasks that require a single relation assignment per entity pair. It implements the `SentenceRE` interface and uses softmax activation to produce a probability distribution over relation classes.

Key components:
- Sentence encoder (configurable, e.g., BERT, CNN)
- Dropout layer for regularization
- Fully connected layer that maps from encoder hidden size to number of relation classes
- Softmax activation function

```mermaid
classDiagram
    class SentenceRE {
        <<abstract>>
        +infer(item)
    }
    class SoftmaxNN {
        -sentence_encoder
        -fc: Linear
        -softmax: Softmax
        -drop: Dropout
        -rel2id: dict
        -id2rel: dict
        +__init__(sentence_encoder, num_class, rel2id)
        +forward(*args)
        +infer(item)
        +logit_to_score(logits)
    }
    SentenceRE <|-- SoftmaxNN
```

Sources: [opennre/model/softmax_nn.py:5-54]()

### SigmoidNN

SigmoidNN is designed for multi-label relation extraction, where multiple relations can exist between the same entity pair. Instead of softmax, it uses sigmoid activation to produce independent probabilities for each relation class.

```mermaid
classDiagram
    class SentenceRE {
        <<abstract>>
        +infer(item)
    }
    class SigmoidNN {
        -sentence_encoder
        -fc: Linear
        -drop: Dropout
        -rel2id: dict
        -id2rel: dict
        +__init__(sentence_encoder, num_class, rel2id)
        +forward(*args)
        +logit_to_score(logits)
    }
    SentenceRE <|-- SigmoidNN
```

Sources: [opennre/model/sigmoid_nn.py:5-40]()

## Implementation Details

### SoftmaxNN Implementation

The SoftmaxNN model implements the following key methods:

1. **Initialization**: Takes a sentence encoder, number of classes, and relation-to-id mapping
   ```python
   def __init__(self, sentence_encoder, num_class, rel2id)
   ```

2. **Forward Pass**: Processes inputs through the encoder and classifier
   ```python
   def forward(self, *args)
   ```

3. **Inference**: Makes predictions on new data
   ```python
   def infer(self, item)
   ```

The model flow during inference is:
1. Tokenize the input using the encoder's tokenizer
2. Process the tokenized input through the encoder to get a representation
3. Apply dropout for regularization
4. Pass the representation through the fully connected layer
5. Apply softmax to get relation probabilities
6. Return the relation with the highest probability

Sources: [opennre/model/softmax_nn.py:28-51]()

### SigmoidNN Implementation

SigmoidNN follows a similar implementation pattern but uses sigmoid activation for multi-label classification:

1. **Forward Pass**: Similar to SoftmaxNN but without softmax activation
   ```python
   def forward(self, *args)
   ```

2. **Logit to Score**: Converts logits to probabilities using sigmoid
   ```python
   def logit_to_score(self, logits)
   ```

Sources: [opennre/model/sigmoid_nn.py:27-40]()

## Data Flow

The following diagram illustrates the data flow for sentence-level models during both training and inference:

```mermaid
sequenceDiagram
    participant User
    participant SentenceRE as SentenceRE Framework
    participant Model as SoftmaxNN/SigmoidNN
    participant Encoder as Sentence Encoder
    
    User->>SentenceRE: Create framework with model
    Note over SentenceRE: Load dataset and prepare batches
    
    loop For each batch during training
        SentenceRE->>Model: Forward pass with input batch
        Model->>Encoder: Encode sentence token, pos1, pos2
        Encoder->>Model: Return sentence representation
        Model->>Model: Apply dropout
        Model->>Model: Pass through fully connected layer
        Model->>SentenceRE: Return logits
        SentenceRE->>SentenceRE: Calculate loss and update model
    end
    
    User->>Model: infer(item) for prediction
    Model->>Encoder: tokenize(item)
    Encoder->>Model: Return tokenized input
    Model->>Encoder: forward(*tokenized_input)
    Encoder->>Model: Return sentence representation
    Model->>Model: Apply classifier and activation
    Model->>User: Return predicted relation and confidence
```

Sources: [opennre/model/softmax_nn.py:28-39](), [example/train_supervised_bert.py:113-136]()

## Integration with Different Encoders

Sentence-level models are designed to work with various encoder architectures. The most common encoders used with sentence-level models in OpenNRE are:

1. **BERT-based encoders**:
   - `BERTEncoder`: Uses BERT's [CLS] token
   - `BERTEntityEncoder`: Uses entity markers and pooling

2. **CNN-based encoders**:
   - `CNNEncoder`: Standard CNN for sentence encoding
   - `PCNNEncoder`: Piece-wise CNN with position awareness

```mermaid
graph TD
    subgraph "Code Components Relationship"
        SentenceRE["SentenceRE (Base class)"]
        SoftmaxNN["SoftmaxNN (opennre.model.softmax_nn)"]
        SigmoidNN["SigmoidNN (opennre.model.sigmoid_nn)"]
        
        BaseEncoder["BaseEncoder (abstract)"]
        BERTEncoder["BERTEncoder"]
        BERTEntityEncoder["BERTEntityEncoder"]
        CNNEncoder["CNNEncoder"]
        PCNNEncoder["PCNNEncoder"]
        
        Framework["SentenceRE Framework"]
        
        SentenceRE --> SoftmaxNN
        SentenceRE --> SigmoidNN
        
        BaseEncoder --> BERTEncoder
        BaseEncoder --> BERTEntityEncoder
        BaseEncoder --> CNNEncoder
        BaseEncoder --> PCNNEncoder
        
        BERTEncoder -.->|used by| SoftmaxNN
        BERTEntityEncoder -.->|used by| SoftmaxNN
        CNNEncoder -.->|used by| SoftmaxNN
        PCNNEncoder -.->|used by| SoftmaxNN
        
        BERTEncoder -.->|used by| SigmoidNN
        BERTEntityEncoder -.->|used by| SigmoidNN
        CNNEncoder -.->|used by| SigmoidNN
        PCNNEncoder -.->|used by| SigmoidNN
        
        SoftmaxNN -.->|used by| Framework
        SigmoidNN -.->|used by| Framework
    end
```

Sources: [example/train_supervised_bert.py:97-114](), [example/train_supervised_cnn.py:96-126]()

## Usage Examples

### Using SoftmaxNN with BERT Encoder

```python
# Define the encoder
sentence_encoder = opennre.encoder.BERTEntityEncoder(
    max_length=args.max_length, 
    pretrain_path=args.pretrain_path,
    mask_entity=args.mask_entity
)

# Define the model
model = opennre.model.SoftmaxNN(sentence_encoder, len(rel2id), rel2id)

# Define the training framework
framework = opennre.framework.SentenceRE(
    train_path=args.train_file,
    val_path=args.val_file,
    test_path=args.test_file,
    model=model,
    ckpt=ckpt,
    batch_size=args.batch_size,
    max_epoch=args.max_epoch,
    lr=args.lr,
    opt='adamw'
)

# Train the model
framework.train_model('micro_f1')
```

Sources: [example/train_supervised_bert.py:97-131]()

### Using SoftmaxNN with CNN Encoder

```python
# Define the encoder
sentence_encoder = opennre.encoder.CNNEncoder(
    token2id=word2id,
    max_length=args.max_length,
    word_size=50,
    position_size=5,
    hidden_size=230,
    blank_padding=True,
    kernel_size=3,
    padding_size=1,
    word2vec=word2vec,
    dropout=0.5
)

# Define the model
model = opennre.model.SoftmaxNN(sentence_encoder, len(rel2id), rel2id)

# Define the training framework
framework = opennre.framework.SentenceRE(
    train_path=args.train_file,
    val_path=args.val_file,
    test_path=args.test_file,
    model=model,
    ckpt=ckpt,
    batch_size=args.batch_size,
    max_epoch=args.max_epoch,
    lr=args.lr,
    weight_decay=args.weight_decay,
    opt='sgd'
)
```

Sources: [example/train_supervised_cnn.py:109-140]()

## Inference with Sentence-Level Models

To perform inference with a trained sentence-level model, you can use the `infer` method:

```python
# Load a pre-trained model
model = opennre.model.SoftmaxNN(...)
model.load_state_dict(...)

# Prepare input
item = {
    'text': 'Bill Gates is the founder of Microsoft.',
    'h': {'pos': [0, 10]},  # Position of "Bill Gates"
    't': {'pos': [26, 35]}  # Position of "Microsoft"
}

# Get prediction
relation, confidence = model.infer(item)
```

The `infer` method internally:
1. Tokenizes the input using the encoder's tokenizer
2. Passes the tokenized input through the model
3. Applies softmax to get probabilities
4. Returns the predicted relation and its confidence score

Sources: [opennre/model/softmax_nn.py:28-39]()

## Conclusion

Sentence-level models in OpenNRE provide a flexible framework for relation extraction from individual sentences. With the ability to use different encoder architectures (BERT, CNN, PCNN) and classification strategies (softmax for single-label, sigmoid for multi-label), these models can be adapted to various relation extraction scenarios. For more complex scenarios involving multiple sentences per entity pair, consider using [Bag-Level Models](#3.2).

---

# Page: Bag-Level Models

# Bag-Level Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/train_bag_bert.py](example/train_bag_bert.py)
- [example/train_bag_cnn.py](example/train_bag_cnn.py)
- [opennre/framework/multi_label_sentence_re.py](opennre/framework/multi_label_sentence_re.py)
- [opennre/model/__init__.py](opennre/model/__init__.py)
- [opennre/model/bag_attention.py](opennre/model/bag_attention.py)
- [opennre/model/bag_average.py](opennre/model/bag_average.py)
- [opennre/model/bag_one.py](opennre/model/bag_one.py)
- [opennre/model/sigmoid_nn.py](opennre/model/sigmoid_nn.py)
- [opennre/model/softmax_nn.py](opennre/model/softmax_nn.py)

</details>



This document provides a detailed explanation of bag-level relation extraction models in OpenNRE. While sentence-level models (see [Sentence-Level Models](#3.1)) extract relations from individual sentences, bag-level models are designed to handle multiple sentences containing the same entity pair, treating them as a "bag" of instances to make a single prediction.

## 1. Introduction to Bag-Level Relation Extraction

In distantly supervised relation extraction, training data is often created by automatically aligning a knowledge base (like Freebase) with text. This process introduces noise, as not every sentence containing an entity pair necessarily expresses their knowledge base relation. Bag-level models address this issue by treating all sentences mentioning the same entity pair as a collection (bag), assuming that at least one sentence in the bag expresses the correct relation.

```mermaid
flowchart TD
    subgraph "Bag-Level Relation Extraction"
        EntityPair["Entity Pair (Head, Tail)"]
        KB["Knowledge Base Relation"]
        
        subgraph "Bag of Sentences"
            S1["Sentence 1 mentioning entities"]
            S2["Sentence 2 mentioning entities"]
            S3["Sentence 3 mentioning entities"]
            SN["..."]
        end
        
        EntityPair --> S1
        EntityPair --> S2
        EntityPair --> S3
        EntityPair --> SN
        
        Bag["Bag-Level Model"]
        S1 --> Bag
        S2 --> Bag
        S3 --> Bag
        SN --> Bag
        
        Bag --> KB
    end
```

Sources: [opennre/model/bag_attention.py:5-9](), [opennre/model/bag_average.py:5-9](), [opennre/model/bag_one.py:5-9]()

## 2. OpenNRE Bag-Level Model Architecture

OpenNRE provides three different bag-level relation extraction models, all inheriting from the `BagRE` base class:

```mermaid
classDiagram
    class BagRE {
        <<abstract>>
        +infer(bag)
        +forward(label, scope, token, pos1, pos2, mask, train, bag_size)
    }
    
    class BagAttention {
        -sentence_encoder
        -fc
        -softmax
        -diag
        +infer(bag)
        +forward(label, scope, token, pos1, pos2, mask, train, bag_size)
    }
    
    class BagAverage {
        -sentence_encoder
        -fc
        -softmax
        +infer(bag)
        +forward(label, scope, token, pos1, pos2, mask, train, bag_size)
    }
    
    class BagOne {
        -sentence_encoder
        -fc
        -softmax
        +infer(bag)
        +forward(label, scope, token, pos1, pos2, mask, train, bag_size)
    }
    
    BagRE <|-- BagAttention
    BagRE <|-- BagAverage
    BagRE <|-- BagOne
```

Sources: [opennre/model/__init__.py:5-10](), [opennre/model/bag_attention.py:5-32](), [opennre/model/bag_average.py:5-27](), [opennre/model/bag_one.py:5-27]()

### 2.1. Common Structure

All bag-level models in OpenNRE share a similar structure:

1. **Sentence Encoder**: Encodes individual sentences into fixed-length vectors
2. **Fully Connected Layer**: Maps encoded sentences to relation classes
3. **Aggregation Mechanism**: Combines multiple sentence representations into a single bag representation
4. **Softmax Layer**: Converts final scores to probabilities

The models differ primarily in their aggregation mechanisms.

```mermaid
flowchart TD
    subgraph "Bag-Level Model Architecture"
        Input["Input: Bag of Sentences"]
        
        subgraph "Encoding"
            SE["Sentence Encoder"]
            Rep["Sentence Representations"]
        end
        
        subgraph "Aggregation"
            Att["Attention\n(BagAttention)"]
            Avg["Average\n(BagAverage)"]
            One["Best Selection\n(BagOne)"]
        end
        
        FC["Fully Connected Layer"]
        Output["Output: Relation Prediction"]
        
        Input --> SE
        SE --> Rep
        Rep --> Att
        Rep --> Avg
        Rep --> One
        
        Att -.-> FC
        Avg -.-> FC
        One -.-> FC
        
        FC --> Output
    end
```

Sources: [opennre/model/bag_attention.py:10-32](), [opennre/model/bag_average.py:10-27](), [opennre/model/bag_one.py:10-27]()

## 3. Bag Aggregation Strategies

### 3.1. Attention-Based Aggregation (BagAttention)

`BagAttention` uses an attention mechanism to weight the importance of each sentence in a bag. It learns to focus on sentences that are more likely to express the relation.

```mermaid
flowchart LR
    subgraph "BagAttention Model"
        I1["Input Sentence 1"] 
        I2["Input Sentence 2"]
        I3["Input Sentence 3"]
        
        E1["Encoded Sentence 1"]
        E2["Encoded Sentence 2"]
        E3["Encoded Sentence 3"]
        
        A1["Attention Score 1"]
        A2["Attention Score 2"]
        A3["Attention Score 3"]
        
        BagRep["Bag Representation"]
        Output["Relation Prediction"]
        
        I1 --> E1
        I2 --> E2
        I3 --> E3
        
        E1 --> |"att_mat = fc.weight[query]"| A1
        E2 --> |"att_mat = fc.weight[query]"| A2
        E3 --> |"att_mat = fc.weight[query]"| A3
        
        E1 --> |"weighted by softmax_att_score"| BagRep
        E2 --> |"weighted by softmax_att_score"| BagRep
        E3 --> |"weighted by softmax_att_score"| BagRep
        
        BagRep --> |"fc(bag_rep)"| Output
    end
```

Key features:

1. **Query-based Attention**: Uses the relation embedding as a query to compute attention scores
2. **Optional Diagonal Transformation**: Can apply a learnable diagonal matrix to the attention weights
3. **Training/Inference Modes**: Different behavior during training and inference
4. **Bag Size Handling**: Can work with variable bag sizes or fixed-size bags

Sources: [opennre/model/bag_attention.py:68-181]()

### 3.2. Average-Based Aggregation (BagAverage)

`BagAverage` simply takes the average of all sentence representations in a bag. This approach treats all sentences equally, assuming that the signal from sentences expressing the relation will outweigh the noise from irrelevant sentences.

```mermaid
flowchart LR
    subgraph "BagAverage Model"
        I1["Input Sentence 1"] 
        I2["Input Sentence 2"]
        I3["Input Sentence 3"]
        
        E1["Encoded Sentence 1"]
        E2["Encoded Sentence 2"]
        E3["Encoded Sentence 3"]
        
        BagRep["Bag Representation\n(Average)"]
        Output["Relation Prediction"]
        
        I1 --> E1
        I2 --> E2
        I3 --> E3
        
        E1 --> BagRep
        E2 --> BagRep
        E3 --> BagRep
        
        BagRep --> |"fc(bag_rep)"| Output
    end
```

The averaging operation is implemented in the `forward` method:

```python
# Average
bag_rep = []
if bag_size is None or bag_size == 0:
    for i in range(len(scope)):
        bag_rep.append(rep[scope[i][0]:scope[i][1]].mean(0))
    bag_rep = torch.stack(bag_rep, 0) # (B, H)
else:
    batch_size = len(scope)
    rep = rep.view(batch_size, bag_size, -1) # (B, bag, H)
    bag_rep = rep.mean(1) # (B, H)
```

Sources: [opennre/model/bag_average.py:71-133]()

### 3.3. One-Instance Selection (BagOne)

`BagOne` selects a single sentence from each bag - typically the one that gives the highest score for the target relation. During training, it selects the sentence that scores highest on the known label.

```mermaid
flowchart LR
    subgraph "BagOne Model"
        I1["Input Sentence 1"] 
        I2["Input Sentence 2"]
        I3["Input Sentence 3"]
        
        E1["Encoded Sentence 1"]
        E2["Encoded Sentence 2"]
        E3["Encoded Sentence 3"]
        
        S1["Score 1"]
        S2["Score 2"]
        S3["Score 3"]
        
        Max["Select Maximum Score"]
        BagRep["Selected Sentence Rep"]
        Output["Relation Prediction"]
        
        I1 --> E1
        I2 --> E2
        I3 --> E3
        
        E1 --> S1
        E2 --> S2
        E3 --> S3
        
        S1 --> Max
        S2 --> Max
        S3 --> Max
        
        Max --> |"Select highest scoring\nsentence representation"| BagRep
        
        BagRep --> |"fc(bag_rep)"| Output
    end
```

Key implementation details:

- During training, selects the sentence that scores highest on the known label
- During inference, selects the maximum score for each relation class

Sources: [opennre/model/bag_one.py:63-154]()

## 4. Inference Process

The `infer` method is implemented similarly across all bag-level models and provides a common interface for making predictions:

```python
def infer(self, bag):
    """
    Args:
        bag: bag of sentences with the same entity pair
            [{
              'text' or 'token': ..., 
              'h': {'pos': [start, end], ...}, 
              't': {'pos': [start, end], ...}
            }]
    Return:
        (relation, score)
    """
    # Tokenize each sentence in the bag
    # Forward pass with inference mode
    # Return predicted relation and confidence score
```

The general inference workflow:

```mermaid
sequenceDiagram
    participant User
    participant BagModel as Bag-Level Model
    participant Encoder as Sentence Encoder
    
    User->>BagModel: infer(bag_of_sentences)
    activate BagModel
    
    loop For each sentence in bag
        BagModel->>Encoder: tokenize(sentence)
        Encoder-->>BagModel: tokens, positions, mask
    end
    
    Note over BagModel: Stack tokenized inputs
    
    BagModel->>BagModel: forward(..., train=False)
    
    alt BagAttention
        Note over BagModel: Apply attention mechanism
    else BagAverage
        Note over BagModel: Average sentence representations
    else BagOne
        Note over BagModel: Select highest scoring sentence
    end
    
    BagModel->>BagModel: Get highest scoring relation
    BagModel-->>User: relation_name, confidence_score
    deactivate BagModel
```

Sources: [opennre/model/bag_attention.py:33-66](), [opennre/model/bag_one.py:28-61]()

## 5. Usage Examples

### 5.1. Training a Bag-Level Model

OpenNRE provides example scripts for training bag-level models with different encoders:

```python
# Define the encoder (BERT or CNN/PCNN)
sentence_encoder = opennre.encoder.BERTEntityEncoder(
    max_length=args.max_length, 
    pretrain_path=args.pretrain_path,
    mask_entity=args.mask_entity
)

# Choose the bag aggregation strategy
if args.aggr == 'att':
    model = opennre.model.BagAttention(sentence_encoder, len(rel2id), rel2id)
elif args.aggr == 'avg':
    model = opennre.model.BagAverage(sentence_encoder, len(rel2id), rel2id)
elif args.aggr == 'one':
    model = opennre.model.BagOne(sentence_encoder, len(rel2id), rel2id)

# Create the framework
framework = opennre.framework.BagRE(
    train_path=args.train_file,
    val_path=args.val_file,
    test_path=args.test_file,
    model=model,
    batch_size=args.batch_size,
    bag_size=args.bag_size  # 0 for original bag sizes
)

# Train the model
framework.train_model(args.metric)
```

The `bag_size` parameter controls whether to use the original bag sizes (0) or fix them to a certain size.

Sources: [example/train_bag_bert.py:101-139](), [example/train_bag_cnn.py:104-156]()

### 5.2. Configuration Options

When setting up a bag-level model, several key parameters can be configured:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `sentence_encoder` | Encoder for individual sentences | BERT, CNN, PCNN |
| `num_class` | Number of relation classes | Integer |
| `rel2id` | Dictionary mapping relation names to IDs | Dict |
| `use_diag` | Whether to use diagonal transformation (BagAttention only) | True/False |
| `bag_size` | Fixed bag size or use original bag sizes (0) | Integer |

Sources: [opennre/model/bag_attention.py:10-32](), [example/train_bag_bert.py:46-47](), [example/train_bag_cnn.py:40-41]()

## 6. Implementation Details

### 6.1. Training vs. Inference Differences

The bag-level models have different behavior during training and inference:

- **During training**:
  - Uses label information to guide attention or selection
  - Processes all sentences in a bag at once (when possible)
  - Returns logits before softmax

- **During inference**:
  - Processes sentences in batches to handle memory constraints
  - Returns probabilities after softmax
  - Selects the highest scoring relation

Sources: [opennre/model/bag_attention.py:101-135](), [opennre/model/bag_attention.py:136-164]()

### 6.2. Fixed vs. Variable Bag Sizes

OpenNRE supports both fixed and variable bag sizes:

- **Variable bag sizes** (bag_size=0):
  - Each entity pair can have a different number of sentences
  - Uses "scope" to track which sentences belong to which bag
  
- **Fixed bag sizes** (bag_size>0):
  - All bags have the same number of sentences
  - Simplifies processing but may require padding or truncation

```mermaid
flowchart TD
    Input["Input Data"]
    
    subgraph VariableBags["Variable Bag Sizes (bag_size=0)"]
        B1["Bag 1: 3 sentences"]
        B2["Bag 2: 5 sentences"]
        B3["Bag 3: 2 sentences"]
    end
    
    subgraph FixedBags["Fixed Bag Sizes (bag_size=4)"]
        FB1["Bag 1: 4 sentences"]
        FB2["Bag 2: 4 sentences"]
        FB3["Bag 3: 4 sentences"]
    end
    
    Input --> VariableBags
    Input --> FixedBags
    
    Process["Process in Model"]
    
    VariableBags --> |"Track with scope\n[[0,3], [3,8], [8,10]]"| Process
    FixedBags --> |"Reshape tensors\nrep.view(batch_size, bag_size, -1)"| Process
```

Sources: [opennre/model/bag_attention.py:85-99](), [example/train_bag_bert.py:46-47](), [example/train_bag_cnn.py:40-41]()

## 7. Summary

Bag-level models are essential for distantly supervised relation extraction, where training data contains noise. OpenNRE provides three strategies for handling bags of sentences:

1. **BagAttention**: Uses an attention mechanism to focus on relevant sentences
2. **BagAverage**: Averages representations of all sentences in a bag
3. **BagOne**: Selects the single most informative sentence from each bag

Each strategy has its own trade-offs in terms of complexity, interpretability, and performance. The choice depends on the specific application and dataset characteristics.

---

# Page: Encoders

# Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opennre/encoder/base_encoder.py](opennre/encoder/base_encoder.py)
- [opennre/encoder/bert_encoder.py](opennre/encoder/bert_encoder.py)
- [opennre/encoder/cnn_encoder.py](opennre/encoder/cnn_encoder.py)
- [opennre/encoder/pcnn_encoder.py](opennre/encoder/pcnn_encoder.py)
- [opennre/framework/sentence_re.py](opennre/framework/sentence_re.py)
- [opennre/tokenization/word_tokenizer.py](opennre/tokenization/word_tokenizer.py)

</details>



Encoders in OpenNRE are responsible for transforming text inputs (sentences containing entity pairs) into vector representations suitable for relation extraction models. They handle tokenization, positional information, and encode semantic features based on different neural architectures.

For information about how these encoders are utilized by relation extraction models, see [Models](#3).

## Overview of Encoders in OpenNRE

Encoders serve as the foundation for relation extraction by converting natural language text into machine-readable embeddings. They process sentences that contain entity pairs and produce fixed-dimensional feature vectors that capture the semantic relationships between these entities.

```mermaid
flowchart LR
    subgraph "Natural Language Text"
        Text["Raw Text with Entities"]
    end
    
    subgraph "Encoder Process"
        Tokenize["Tokenization"]
        Position["Position Embedding"]
        EntityMark["Entity Marking"]
        Encode["Neural Encoding"]
    end
    
    subgraph "Vector Space"
        Output["Sentence Embedding"]
    end
    
    Text --> Tokenize --> EntityMark --> Position --> Encode --> Output
```

Sources: [opennre/encoder/base_encoder.py](), [opennre/encoder/bert_encoder.py](), [opennre/encoder/cnn_encoder.py]()

## Encoder Architecture

OpenNRE implements a modular encoder architecture with a base abstract class and specialized implementations. All encoders share a common interface that includes methods for tokenization and encoding.

```mermaid
classDiagram
    class BaseEncoder {
        <<abstract>>
        +hidden_size
        +word_embedding
        +pos1_embedding
        +pos2_embedding
        +tokenize(item)
        +forward(token, pos1, pos2)
    }
    
    class BERTEncoder {
        +bert
        +tokenizer
        +hidden_size
        +max_length
        +tokenize(item)
        +forward(token, att_mask, pos1, pos2)
    }
    
    class BERTEntityEncoder {
        +bert
        +tokenizer
        +linear
        +hidden_size
        +max_length
        +tokenize(item)
        +forward(token, att_mask, pos1, pos2)
    }
    
    class CNNEncoder {
        +conv
        +pool
        +hidden_size
        +kernel_size
        +tokenize(item)
        +forward(token, pos1, pos2)
    }
    
    class PCNNEncoder {
        +conv
        +pool
        +mask_embedding
        +hidden_size
        +tokenize(item)
        +forward(token, pos1, pos2, mask)
    }
    
    BaseEncoder <|-- CNNEncoder
    BaseEncoder <|-- PCNNEncoder
    BERTEncoder -- BERTEntityEncoder
```

Sources: [opennre/encoder/base_encoder.py:8-84](), [opennre/encoder/bert_encoder.py:7-105](), [opennre/encoder/bert_encoder.py:106-215](), [opennre/encoder/cnn_encoder.py:9-68](), [opennre/encoder/pcnn_encoder.py:11-174]()

## Types of Encoders

OpenNRE primarily offers two families of encoders: BERT-based and CNN-based.

### BERT-based Encoders

BERT-based encoders leverage pre-trained BERT models to capture deep contextual representations of text.

#### BERTEncoder

The `BERTEncoder` uses BERT to encode the entire sentence, producing a representation that captures the contextual semantics.

Key characteristics:
- Utilizes the final hidden state of BERT's `[CLS]` token
- Hidden size: 768 (BERT base)
- Handles entity positions using special tokens

```python
# Example of BERTEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs
# Output: (batch_size, 768) - sentence embeddings
```

Sources: [opennre/encoder/bert_encoder.py:7-104]()

#### BERTEntityEncoder

The `BERTEntityEncoder` extends the standard `BERTEncoder` by specifically focusing on entity representations.

Key characteristics:
- Extracts and combines embeddings at head and tail entity positions
- Hidden size: 768 * 2 = 1536 (concatenates head and tail entity representations)
- Uses a linear layer for dimensionality adjustment

```python
# Example of BERTEntityEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs
# Output: (batch_size, 1536) - combined entity embeddings
```

Sources: [opennre/encoder/bert_encoder.py:106-215]()

### CNN-based Encoders

CNN-based encoders use convolutional neural networks to extract features from token sequences augmented with positional information.

#### CNNEncoder

The `CNNEncoder` applies a CNN over the token sequence with positional embeddings, followed by max-pooling.

Key characteristics:
- Uses word embeddings and position embeddings
- Convolutional layer with configurable kernel size (default: 3)
- Max-pooling over the entire sequence

```python
# Example of CNNEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs and position IDs
# Output: (batch_size, hidden_size) - typically 230 dimensional
```

Sources: [opennre/encoder/cnn_encoder.py:9-68]()

#### PCNNEncoder

The `PCNNEncoder` (Piecewise CNN) extends `CNNEncoder` by applying piece-wise max-pooling over different segments of the sentence.

Key characteristics:
- Divides the sentence into three segments based on entity positions
- Applies separate max-pooling to each segment
- Hidden size is tripled compared to CNNEncoder (typically 230 * 3 = 690)
- Uses a mask to identify different segments

```python
# Example of PCNNEncoder output shape:
# Input: (batch_size, sequence_length) - token IDs, position IDs, and segment mask
# Output: (batch_size, hidden_size * 3) - typically 690 dimensional
```

Sources: [opennre/encoder/pcnn_encoder.py:11-174]()

## Data Flow and Processing

The following diagram illustrates how data flows through encoders in OpenNRE:

```mermaid
flowchart TD
    subgraph "Input Data"
        InputText["Text with Entity Pair"]
        EntityPos["Entity Positions"]
    end
    
    subgraph "Tokenization Process"
        SplitText["Split Text Around Entities"]
        TokenizeSegments["Tokenize Text Segments"]
        AddSpecial["Add Special Tokens"]
        PositionCalc["Calculate Relative Positions"]
    end
    
    subgraph "Encoding Process"
        WordEmbed["Word Embedding Layer"]
        PosEmbed["Position Embedding Layer"]
        NeuralLayer["Neural Encoder Layer (BERT/CNN)"]
        Pooling["Pooling Layer"]
    end
    
    subgraph "Output"
        SentenceVector["Sentence Representation"]
    end
    
    InputText --> SplitText
    EntityPos --> SplitText
    SplitText --> TokenizeSegments --> AddSpecial --> PositionCalc
    
    PositionCalc --> WordEmbed
    PositionCalc --> PosEmbed
    
    WordEmbed --> NeuralLayer
    PosEmbed --> NeuralLayer
    NeuralLayer --> Pooling --> SentenceVector
```

Sources: [opennre/encoder/base_encoder.py:84-154](), [opennre/encoder/bert_encoder.py:35-103](), [opennre/encoder/pcnn_encoder.py:82-173]()

## Tokenization

All encoders implement a `tokenize` method that processes input text into the format required for encoding. The tokenization process differs between BERT-based and CNN-based encoders.

### BERT Tokenization

BERT encoders use subword tokenization through the Hugging Face `BertTokenizer`:

1. Split text around head and tail entities
2. Tokenize each segment separately
3. Add special markers around entities (`[unused0]`, `[unused1]`, etc.)
4. Add `[CLS]` and `[SEP]` tokens
5. Convert tokens to IDs
6. Create attention masks
7. Calculate entity positions in the tokenized sequence

Sources: [opennre/encoder/bert_encoder.py:35-103](), [opennre/encoder/bert_encoder.py:145-215]()

### CNN Tokenization

CNN-based encoders use word-level tokenization through the `WordTokenizer`:

1. Split text around head and tail entities
2. Tokenize each segment separately
3. Calculate relative positions to head and tail entities
4. Pad or truncate to max_length
5. For PCNN, create segment masks based on entity positions

Sources: [opennre/encoder/base_encoder.py:84-154](), [opennre/encoder/pcnn_encoder.py:82-173](), [opennre/tokenization/word_tokenizer.py:31-70]()

## Implementation Details

### Input and Output Formats

All encoders accept:
- Text with marked entity positions
- Entity positions as `[start, end]` indices

They output:
- Fixed-dimensional vectors representing the sentence with emphasis on the relation between entities

### Key Parameters

| Parameter | Description | Used In |
|-----------|-------------|---------|
| `max_length` | Maximum sequence length | All encoders |
| `hidden_size` | Dimension of output embedding | All encoders |
| `word_size` | Dimension of word embeddings | Base/CNN/PCNN |
| `position_size` | Dimension of position embeddings | Base/CNN/PCNN |
| `blank_padding` | Whether to pad sequences to max_length | All encoders |
| `word2vec` | Pre-trained word embeddings | Base/CNN/PCNN |
| `kernel_size` | Size of convolutional kernels | CNN/PCNN |
| `mask_entity` | Whether to mask entity tokens | All encoders |

Sources: [opennre/encoder/base_encoder.py:10-47](), [opennre/encoder/bert_encoder.py:8-21](), [opennre/encoder/cnn_encoder.py:11-42](), [opennre/encoder/pcnn_encoder.py:13-43]()

## Usage in the Framework

Encoders are the backbone of relation extraction models in OpenNRE. They are typically used as follows:

```mermaid
sequenceDiagram
    participant User
    participant Framework as SentenceRE Framework
    participant Model as Relation Extraction Model
    participant Encoder as Sentence Encoder
    
    User->>Framework: Create with model
    Framework->>Model: Initialize
    Model->>Encoder: Initialize
    
    User->>Framework: train_model()
    Framework->>Framework: Load data
    Framework->>Model: Forward pass with batch
    Model->>Encoder: tokenize(item)
    Encoder->>Model: Return tokens, positions
    Model->>Encoder: forward(tokens, positions)
    Encoder->>Model: Return sentence embedding
    Model->>Framework: Return relation prediction
    
    User->>Model: infer(text)
    Model->>Encoder: tokenize(text)
    Encoder->>Model: Return tokens, positions
    Model->>Encoder: forward(tokens, positions)
    Encoder->>Model: Return sentence embedding
    Model->>User: Return relation prediction
```

Sources: [opennre/framework/sentence_re.py:8-171]()

## Examples

The following examples illustrate how to instantiate encoders:

For BERT Encoder:
```python
encoder = BERTEncoder(
    max_length=128,
    pretrain_path='bert-base-uncased',
    blank_padding=True
)
```

For CNN Encoder:
```python
encoder = CNNEncoder(
    token2id=word_dict,
    max_length=128,
    word_size=50,
    position_size=5,
    hidden_size=230,
    blank_padding=True,
    kernel_size=3,
    padding_size=1,
    word2vec=word2vec,
    dropout=0.5
)
```

Sources: [opennre/encoder/bert_encoder.py:8-21](), [opennre/encoder/cnn_encoder.py:11-42]()

---

# Page: BERT Encoders

# BERT Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/test_multilabel_bert.py](example/test_multilabel_bert.py)
- [example/test_multilabel_cnn.py](example/test_multilabel_cnn.py)
- [example/train_supervised_bert.py](example/train_supervised_bert.py)
- [example/train_supervised_cnn.py](example/train_supervised_cnn.py)
- [opennre/encoder/base_encoder.py](opennre/encoder/base_encoder.py)
- [opennre/encoder/bert_encoder.py](opennre/encoder/bert_encoder.py)
- [opennre/framework/sentence_re.py](opennre/framework/sentence_re.py)

</details>



## Purpose and Scope

This document describes the BERT-based sentence encoders in OpenNRE, which transform text data containing entities into vector representations suitable for relation extraction tasks. These encoders serve as the foundation for many of the higher-level relation extraction models in the framework. For information about CNN-based encoders, see [CNN Encoders](#4.2).

## Overview

OpenNRE provides two BERT-based encoder implementations for relation extraction tasks:

1. `BERTEncoder` - Uses the [CLS] token representation from BERT as the sentence embedding
2. `BERTEntityEncoder` - Creates sentence embeddings by extracting and combining entity representations

Both encoders handle the complex process of converting natural language with marked entities into fixed-size vector representations, which downstream relation extraction models can use to classify the relationship between entities.

```mermaid
flowchart LR
    subgraph "Input"
        text["Natural Language Text\nwith Entity Markers"]
    end
    
    subgraph "BERTEncoder Classes"
        be["BERTEncoder"]
        bee["BERTEntityEncoder"]
    end
    
    subgraph "Output"
        rep["Vector Representation"]
    end
    
    text --> be
    text --> bee
    be --> rep
    bee --> rep
    
    style text fill:none
    style rep fill:none
    style be fill:none
    style bee fill:none
```

Sources: [opennre/encoder/bert_encoder.py:7-105](), [opennre/encoder/bert_encoder.py:106-215]()

## Architecture and Components

The BERT encoders follow a similar processing flow but differ in how they extract the final representation:

```mermaid
flowchart TD
    input["Input Text\nwith Entity Position Information"] --> tokenize["tokenize() Method"]
    tokenize --> indexed["Indexed Tokens\nAttention Mask\nEntity Positions"]
    indexed --> bert["BERT Model"]
    
    subgraph "BERTEncoder"
        bert --> cls["Extract [CLS] Token"]
        cls --> output1["Sentence Representation"]
    end
    
    subgraph "BERTEntityEncoder"
        bert --> ent["Extract Entity Tokens"]
        ent --> concat["Concatenate Entity Representations"]
        concat --> linear["Linear Layer"]
        linear --> output2["Enhanced Sentence Representation"]
    end
    
    style input fill:none
    style output1 fill:none
    style output2 fill:none
```

Sources: [opennre/encoder/bert_encoder.py:23-33](), [opennre/encoder/bert_encoder.py:123-143]()

### Class Hierarchy

```mermaid
classDiagram
    class nn.Module {
        <<PyTorch>>
        +forward()
        +parameters()
    }
    
    class BERTEncoder {
        -max_length: int
        -blank_padding: bool
        -hidden_size: int = 768
        -mask_entity: bool
        -bert: BertModel
        -tokenizer: BertTokenizer
        +forward(token, att_mask, pos1, pos2)
        +tokenize(item)
    }
    
    class BERTEntityEncoder {
        -max_length: int
        -blank_padding: bool
        -hidden_size: int = 768*2
        -mask_entity: bool
        -bert: BertModel
        -tokenizer: BertTokenizer
        -linear: nn.Linear
        +forward(token, att_mask, pos1, pos2)
        +tokenize(item)
    }
    
    nn.Module <|-- BERTEncoder
    nn.Module <|-- BERTEntityEncoder
```

Sources: [opennre/encoder/bert_encoder.py:7-13](), [opennre/encoder/bert_encoder.py:106-121]()

## BERTEncoder

The `BERTEncoder` class utilizes BERT's pre-trained capabilities to encode sentences for relation extraction. It takes the [CLS] token representation as the sentence embedding.

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_length` | int | Maximum length of processed sentences |
| `pretrain_path` | str | Path to pre-trained BERT model or model name from Hugging Face |
| `blank_padding` | bool | Whether to pad sequences to `max_length` |
| `mask_entity` | bool | Whether to mask entity mentions with special tokens |

### Forward Method

The `forward` method processes tokenized inputs through BERT and returns the sentence representation:

```python
def forward(self, token, att_mask, pos1, pos2):
    """
    Args:
        token: (B, L), index of tokens
        att_mask: (B, L), attention mask (1 for contents and 0 for padding)
    Return:
        (B, H), representations for sentences
    """
    _, x = self.bert(token, attention_mask=att_mask, return_dict=False)
    return x
```

In this method, the second output of BERT (corresponding to the [CLS] token representation) is returned as the sentence representation. The dimensions are:
- `B`: Batch size
- `L`: Sequence length (limited by `max_length`)
- `H`: Hidden size (768 for BERT base)

Sources: [opennre/encoder/bert_encoder.py:23-33]()

## BERTEntityEncoder

The `BERTEntityEncoder` uses a more sophisticated approach by focusing specifically on the entity representations within the BERT output. Instead of using the [CLS] token, it extracts the hidden states at the entity positions and concatenates them.

### Key Parameters

Same as `BERTEncoder`, plus:
- `linear`: A linear layer that processes the concatenated entity representations

### Forward Method

```python
def forward(self, token, att_mask, pos1, pos2):
    """
    Args:
        token: (B, L), index of tokens
        att_mask: (B, L), attention mask (1 for contents and 0 for padding)
        pos1: (B, 1), position of the head entity starter
        pos2: (B, 1), position of the tail entity starter
    Return:
        (B, 2H), representations for sentences
    """
    hidden, _ = self.bert(token, attention_mask=att_mask, return_dict=False)
    # Get entity start hidden state
    onehot_head = torch.zeros(hidden.size()[:2]).float().to(hidden.device)  # (B, L)
    onehot_tail = torch.zeros(hidden.size()[:2]).float().to(hidden.device)  # (B, L)
    onehot_head = onehot_head.scatter_(1, pos1, 1)
    onehot_tail = onehot_tail.scatter_(1, pos2, 1)
    head_hidden = (onehot_head.unsqueeze(2) * hidden).sum(1)  # (B, H)
    tail_hidden = (onehot_tail.unsqueeze(2) * hidden).sum(1)  # (B, H)
    x = torch.cat([head_hidden, tail_hidden], 1)  # (B, 2H)
    x = self.linear(x)
    return x
```

This method:
1. Processes the tokens through BERT to get hidden states for each token
2. Creates one-hot vectors to select the positions of head and tail entities
3. Extracts the hidden states at these positions
4. Concatenates them and applies a linear transformation

The output dimension is doubled compared to `BERTEncoder` because it concatenates two entity representations.

Sources: [opennre/encoder/bert_encoder.py:123-143]()

## Tokenization Process

Both encoders share a similar tokenization methodology, which is crucial for properly handling entities in the text. The tokenization process prepares text for BERT by:
1. Segmenting the sentence around entity positions
2. Tokenizing each segment separately
3. Inserting special entity marker tokens
4. Combining everything into a BERT-compatible format

```mermaid
flowchart TD
    input["Input: Text + Entity Positions"] --> split["Split Text at Entity Boundaries"]
    split --> tokenize["Tokenize Each Segment"]
    tokenize --> markers["Insert Entity Markers"]
    markers --> combine["Combine into Final Sequence"]
    combine --> output["Output: Tokens + Entity Positions + Attention Mask"]
    
    style input fill:none
    style output fill:none
```

### Entity Marking Strategy

OpenNRE uses special unused tokens from BERT's vocabulary to mark entity boundaries:

- For head entity: `[unused0]` (start), `[unused1]` (end)
- For tail entity: `[unused2]` (start), `[unused3]` (end)

If entity order is reversed in the sentence, the markers are swapped accordingly.

When `mask_entity=True`, the entire entity is replaced with a single special token:
- `[unused4]` for head entity
- `[unused5]` for tail entity

This approach allows the model to focus on contextual patterns rather than specific entity mentions.

Sources: [opennre/encoder/bert_encoder.py:74-79](), [opennre/encoder/bert_encoder.py:184-189]()

### Tokenization Example

Given the sentence "Barack Obama was born in Hawaii." with "Barack Obama" as the head entity and "Hawaii" as the tail entity:

1. Split around entities:
   - Before head: ""
   - Head entity: "Barack Obama"
   - Between entities: "was born in "
   - Tail entity: "Hawaii"
   - After tail: "."

2. Tokenize segments and add markers:
   - `[CLS]` + `[unused0]` + "barack", "obama" + `[unused1]` + "was", "born", "in" + `[unused2]` + "hawaii" + `[unused3]` + "." + `[SEP]`

3. Track entity positions for later extraction:
   - `pos1`: Position of `[unused0]` (head entity start marker)
   - `pos2`: Position of `[unused2]` (tail entity start marker)

Sources: [opennre/encoder/bert_encoder.py:35-103](), [opennre/encoder/bert_encoder.py:145-215]()

## Usage in Models

BERT encoders are typically used as the sentence encoding component in relation extraction models. Below is how they're initialized in training scripts:

```python
# Define the sentence encoder with entity markers
sentence_encoder = opennre.encoder.BERTEntityEncoder(
    max_length=args.max_length, 
    pretrain_path=args.pretrain_path,
    mask_entity=args.mask_entity
)

# Or use the standard CLS token version
sentence_encoder = opennre.encoder.BERTEncoder(
    max_length=args.max_length, 
    pretrain_path=args.pretrain_path,
    mask_entity=args.mask_entity
)

# Create a relation extraction model using the encoder
model = opennre.model.SoftmaxNN(sentence_encoder, len(rel2id), rel2id)
```

The encoders are used with various relation extraction models like `SoftmaxNN` for classification tasks. Training frameworks like `SentenceRE` or `MultiLabelSentenceRE` handle the training process using these models.

Sources: [example/train_supervised_bert.py:98-111](), [example/test_multilabel_bert.py:98-114]()

## Performance Considerations

BERT encoders offer several advantages and considerations:

- **Advantages**:
  - Capture complex semantic relationships through contextual embeddings
  - Benefit from BERT's pre-trained language understanding
  - Handle long-range dependencies effectively

- **Considerations**:
  - Higher computational and memory requirements than CNN encoders
  - Slower inference time
  - Limited sequence length (typically 512 tokens)

- **Entity-focused vs. CLS pooling**:
  - `BERTEntityEncoder` often performs better for relation extraction as it focuses directly on entities
  - `BERTEncoder` is more generalized but may capture less entity-specific information

Sources: [example/train_supervised_bert.py:98-114](), [opennre/encoder/bert_encoder.py:7-215]()

## Integration with Training Framework

```mermaid
flowchart LR
    subgraph "Data Processing"
        data["Dataset"] --> loader["SentenceRELoader"]
    end
    
    subgraph "Model Components"
        encoder["BERTEncoder/BERTEntityEncoder"] --> model["SoftmaxNN"]
    end
    
    subgraph "Training Framework"
        framework["SentenceRE"]
    end
    
    loader -->|"tokenized batches"| framework
    model -->|"predictions"| framework
    encoder -->|"tokenize()"| loader
    
    style data fill:none
    style framework fill:none
```

The BERT encoders integrate with the training framework through:

1. The `tokenize()` method is used by data loaders to preprocess text
2. The `forward()` method is called during model execution to generate representations
3. The encoder is a component of the relation extraction model, which is managed by the framework

Sources: [opennre/framework/sentence_re.py:26-49](), [example/train_supervised_bert.py:116-127]()

---

# Page: CNN Encoders

# CNN Encoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opennre/encoder/cnn_encoder.py](opennre/encoder/cnn_encoder.py)
- [opennre/encoder/pcnn_encoder.py](opennre/encoder/pcnn_encoder.py)
- [opennre/tokenization/word_tokenizer.py](opennre/tokenization/word_tokenizer.py)

</details>



This page documents the CNN-based sentence encoders in OpenNRE, which transform text into vector representations using convolutional neural networks. These encoders serve as the foundation for various relation extraction models. For information about BERT-based encoders, see [BERT Encoders](#4.1).

## Overview

OpenNRE implements two CNN-based encoder architectures:

1. **CNNEncoder** - A standard CNN architecture that uses a single max-pooling operation
2. **PCNNEncoder** (Piecewise CNN) - An enhanced CNN architecture that performs piecewise max-pooling based on entity positions

Both encoders inherit from the `BaseEncoder` class and follow the same general pattern of embedding words and positions, applying convolutional operations, and then pooling to create a fixed-length sentence representation.

```mermaid
flowchart TD
    subgraph "CNN-based Encoders"
        BaseEncoder["BaseEncoder (Abstract)"]
        CNNEncoder["CNNEncoder"]
        PCNNEncoder["PCNNEncoder"]
    end
    
    BaseEncoder --> CNNEncoder
    BaseEncoder --> PCNNEncoder
    
    subgraph "Input Processing"
        Tokenization["tokenize()"]
        Embeddings["word_embedding, pos1_embedding, pos2_embedding"]
    end
    
    subgraph "Forward Processing"
        CNN["Convolutional Layer"]
        MaxPool["MaxPool (CNNEncoder)"]
        PiecewisePool["Piecewise MaxPool (PCNNEncoder)"]
    end
    
    Tokenization --> CNNEncoder
    Tokenization --> PCNNEncoder
    Embeddings --> CNNEncoder
    Embeddings --> PCNNEncoder
    
    CNNEncoder --> CNN
    PCNNEncoder --> CNN
    
    CNN --> MaxPool
    CNN --> PiecewisePool
```

Sources: [opennre/encoder/cnn_encoder.py:1-69](), [opennre/encoder/pcnn_encoder.py:1-81]()

## Architecture Components

### Embeddings

Both CNN encoders use three types of embeddings:

1. **Word Embeddings** - Represent the semantic meaning of words
2. **Position Embeddings (pos1)** - Encode the relative distance to the head entity
3. **Position Embeddings (pos2)** - Encode the relative distance to the tail entity

These embeddings are concatenated to form the input representation for each token in the sentence.

### Convolutional Layer

The convolutional layer applies a sliding window (kernel) over the embedded sequence to capture local features. Key parameters include:

- **Kernel Size** - Default size is 3, meaning the CNN considers 3 tokens at a time
- **Padding Size** - Default padding of 1, to preserve sequence length
- **Hidden Size** - Dimension of the output features (default: 230)

### Pooling Layer

- **CNNEncoder** uses standard max pooling across the entire sequence
- **PCNNEncoder** uses piecewise max pooling, applying separate max pooling operations to different segments of the sentence based on entity positions

## CNNEncoder Implementation

The CNNEncoder implements a standard CNN architecture for sentence encoding.

```mermaid
flowchart LR
    subgraph "CNNEncoder Components"
        WE["word_embedding"]
        PE1["pos1_embedding"]
        PE2["pos2_embedding"]
        Conv["nn.Conv1d()"]
        Pool["nn.MaxPool1d()"]
        Drop["nn.Dropout()"]
    end
    
    subgraph "Forward Flow"
        direction TB
        Input["Input: tokens, pos1, pos2"]
        Embed["Concatenated Embeddings"]
        ConvOp["1D Convolution"]
        PoolOp["Max Pooling"]
        DropOp["Dropout"]
        Output["Output: Sentence Representation"]
        
        Input --> Embed
        Embed --> ConvOp
        ConvOp --> PoolOp
        PoolOp --> DropOp
        DropOp --> Output
    end
    
    WE & PE1 & PE2 --> Embed
    Conv --> ConvOp
    Pool --> PoolOp
    Drop --> DropOp
```

Sources: [opennre/encoder/cnn_encoder.py:9-65]()

### Initialization

The CNNEncoder initializes with several configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| token2id | required | Mapping of tokens to indices |
| max_length | 128 | Maximum sequence length |
| hidden_size | 230 | Dimension of output representation |
| word_size | 50 | Dimension of word embeddings |
| position_size | 5 | Dimension of position embeddings |
| blank_padding | True | Whether to pad to max_length |
| word2vec | None | Pre-trained word vectors |
| kernel_size | 3 | Size of the convolutional kernel |
| padding_size | 1 | Padding size for convolution |
| dropout | 0 | Dropout rate |
| activation_function | F.relu | Activation function |
| mask_entity | False | Whether to mask entity mentions |

Key components initialized in the constructor include:
- Convolutional layer (`self.conv`)
- Max pooling layer (`self.pool`)
- Dropout layer (`self.drop`)

Sources: [opennre/encoder/cnn_encoder.py:11-45]()

### Forward Pass

The forward pass of CNNEncoder processes:

1. Token indices
2. Relative position to head entity (pos1)
3. Relative position to tail entity (pos2)

The process flow:
1. Embed tokens and positions
2. Concatenate the embeddings
3. Transpose dimensions for CNN input
4. Apply convolution and activation
5. Apply max pooling
6. Apply dropout

The output is a fixed-length vector representation of the input sentence with dimension `hidden_size`.

Sources: [opennre/encoder/cnn_encoder.py:46-65]()

## PCNNEncoder Implementation

The PCNNEncoder (Piecewise CNN) extends the CNN architecture by dividing the sentence into three segments based on entity positions and applying separate pooling operations to each segment.

```mermaid
flowchart TD
    subgraph "PCNNEncoder Architecture"
        Input["Input: tokens, pos1, pos2, mask"]
        Embed["Embeddings Layer"]
        Conv["Convolutional Layer"]
        MaskEmbed["Mask Embedding Layer"]
        PoolSegments["Piecewise Pooling"]
        Concat["Concatenation"]
        Output["Output: Sentence Representation"]
        
        Input --> Embed
        Input --> MaskEmbed
        Embed --> Conv
        Conv & MaskEmbed --> PoolSegments
        PoolSegments --> Concat
        Concat --> Output
    end
    
    subgraph "Piecewise Pooling"
        Mask["Entity Position Mask"]
        Pool1["Pool Before Head Entity"]
        Pool2["Pool Between Entities"]
        Pool3["Pool After Tail Entity"]
        
        Mask --> Pool1 & Pool2 & Pool3
    end
    
    PoolSegments --> Pool1 & Pool2 & Pool3
    Pool1 & Pool2 & Pool3 --> Concat
```

Sources: [opennre/encoder/pcnn_encoder.py:11-80]()

### Key Differences from CNNEncoder

1. **Mask Embedding**: PCNNEncoder introduces a mask embedding layer to identify different segments of the sentence:
   - Before the first entity (mask value 1)
   - Between the two entities (mask value 2)
   - After the second entity (mask value 3)

2. **Piecewise Max Pooling**: Instead of pooling over the entire sentence, PCNNEncoder applies separate max pooling to each segment.

3. **Output Dimension**: The output dimension is three times the hidden size, as it concatenates the pooled representations from all three segments.

Sources: [opennre/encoder/pcnn_encoder.py:46-80]()

### Mask Generation

The mask is generated during tokenization based on entity positions:
- Tokens before the first entity receive mask value 1
- Tokens between entities receive mask value 2
- Tokens after the second entity receive mask value 3
- Padding tokens receive mask value 0

This mask is used during the forward pass to perform piecewise max pooling.

Sources: [opennre/encoder/pcnn_encoder.py:155-172]()

## Tokenization Process

Both encoders inherit tokenization functionality from the BaseEncoder but PCNNEncoder extends it to handle entity masking and position information.

```mermaid
flowchart TD
    subgraph "Tokenization Process"
        Input["Input: Text with Entity Positions"]
        TokenizeSent["Tokenize Sentence"]
        ProcessEntities["Process Entity Positions"]
        TokenToIDs["Convert Tokens to IDs"]
        PositionCalc["Calculate Relative Positions"]
        GenerateMask["Generate Masks (PCNNEncoder only)"]
        Output["Output: token_ids, pos1, pos2, mask"]
        
        Input --> TokenizeSent
        TokenizeSent --> ProcessEntities
        ProcessEntities --> TokenToIDs
        ProcessEntities --> PositionCalc
        ProcessEntities --> GenerateMask
        TokenToIDs & PositionCalc & GenerateMask --> Output
    end
```

Sources: [opennre/encoder/pcnn_encoder.py:82-173](), [opennre/tokenization/word_tokenizer.py:31-70]()

### Position Encoding

The key innovation in these encoders is how they represent entity positions:

1. Positions are calculated relative to each entity:
   - For each token, compute its distance to each entity
   - Offset by max_length to handle tokens before entities
   - Clamp to a maximum of 2*max_length-1 to limit the range

2. These relative positions are then embedded using the position embedding layers.

Sources: [opennre/encoder/pcnn_encoder.py:134-150]()

## Usage Example

Here's how to initialize and use a CNN encoder in OpenNRE:

```python
# Initialize a CNNEncoder
encoder = CNNEncoder(
    token2id=word_dict,
    max_length=128,
    hidden_size=230,
    word_size=50,
    position_size=5,
    word2vec=word_vec,
    dropout=0.5
)

# Process a relation extraction example
tokens, pos1, pos2 = encoder.tokenize({
    'text': 'Bill Gates founded Microsoft in 1975.',
    'h': {'pos': [0, 10]},  # Position of "Bill Gates"
    't': {'pos': [19, 28]}  # Position of "Microsoft"
})

# Get sentence representation
representation = encoder(tokens, pos1, pos2)
```

For PCNNEncoder, you would also need to handle the mask:

```python
# Initialize a PCNNEncoder
encoder = PCNNEncoder(
    token2id=word_dict,
    max_length=128,
    hidden_size=230
)

# Process a relation extraction example
tokens, pos1, pos2, mask = encoder.tokenize({
    'text': 'Bill Gates founded Microsoft in 1975.',
    'h': {'pos': [0, 10]},
    't': {'pos': [19, 28]}
})

# Get sentence representation
representation = encoder(tokens, pos1, pos2, mask)
```

Note that the output representation from PCNNEncoder has three times the dimension of the hidden size, due to the concatenation of three pooled segments.

Sources: [opennre/encoder/cnn_encoder.py:9-68](), [opennre/encoder/pcnn_encoder.py:11-80]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opennre/framework/__init__.py](opennre/framework/__init__.py)
- [opennre/framework/bag_re.py](opennre/framework/bag_re.py)
- [opennre/framework/data_loader.py](opennre/framework/data_loader.py)
- [opennre/model/base_model.py](opennre/model/base_model.py)
- [opennre/tokenization/utils.py](opennre/tokenization/utils.py)

</details>



## Purpose and Scope

This document details the data handling mechanisms in OpenNRE, covering dataset classes, data loaders, and text processing utilities. It explains how relation extraction data is loaded, processed, and batched for both training and inference. For information about model architecture, see [System Architecture](#2).

## Data Format Overview

OpenNRE supports three primary types of relation extraction settings, each with its own data format requirements:

```mermaid
graph TD
    Data["Data Formats"] --> SentenceRE["Sentence-level RE"]
    Data --> BagRE["Bag-level RE"]
    Data --> MultiLabelRE["Multi-label RE"]
    
    subgraph "Input Format Examples"
        SentenceRE --> SentenceExample["JSON Object:
        {
          'text': 'sentence content',
          'h': {'id': 'head_id', 'pos': [start, end]},
          't': {'id': 'tail_id', 'pos': [start, end]},
          'relation': 'relation_type'
        }"]
        
        BagRE --> BagExample["Multiple sentences with same entity pair
        grouped as a 'bag'"]
        
        MultiLabelRE --> MultiLabelExample["One sentence with multiple
        possible relations"]
    end
```

Sources: [opennre/framework/data_loader.py:7-57](), [opennre/framework/data_loader.py:116-310](), [opennre/framework/data_loader.py:329-446]()

## Dataset Classes

OpenNRE implements three main dataset classes that inherit from PyTorch's `data.Dataset`:

```mermaid
classDiagram
    class PyTorch_Dataset {
        <<PyTorch>>
        +__len__()
        +__getitem__()
    }
    
    class SentenceREDataset {
        -path: string
        -tokenizer: function
        -rel2id: dict
        -kwargs: dict
        -data: list
        +__init__(path, rel2id, tokenizer, kwargs)
        +__len__()
        +__getitem__(index)
        +collate_fn(data) static
        +eval(pred_result, use_name)
    }
    
    class BagREDataset {
        -tokenizer: function
        -rel2id: dict
        -entpair_as_bag: bool
        -bag_size: int
        -data: list
        -bag_scope: list
        -name2id: dict
        -bag_name: list
        +__init__(path, rel2id, tokenizer, entpair_as_bag, bag_size, mode)
        +__len__()
        +__getitem__(index)
        +collate_fn(data) static
        +collate_bag_size_fn(data) static
        +eval(pred_result, threshold)
    }
    
    class MultiLabelSentenceREDataset {
        -path: string
        -tokenizer: function
        -rel2id: dict
        -kwargs: dict
        -data: list
        +__init__(path, rel2id, tokenizer, kwargs)
        +__len__()
        +__getitem__(index)
        +collate_fn(data) static
        +eval(pred_score, threshold, use_name)
    }
    
    PyTorch_Dataset <|-- SentenceREDataset
    PyTorch_Dataset <|-- BagREDataset
    PyTorch_Dataset <|-- MultiLabelSentenceREDataset
```

Sources: [opennre/framework/data_loader.py:7-103](), [opennre/framework/data_loader.py:116-310](), [opennre/framework/data_loader.py:329-446]()

### SentenceREDataset

This class handles sentence-level relation extraction data:

1. **Initialization**: Loads data from a file path and stores the tokenizer and relation mapping
2. **Data Access**: Tokenizes each example on-the-fly when accessed
3. **Evaluation**: Calculates performance metrics including accuracy, precision, recall, and F1 score

Example of accessing an item from the dataset:

```python
item = dataset[index]  # Returns [relation_id] + tokenized_sequence
```

Sources: [opennre/framework/data_loader.py:7-103]()

### BagREDataset

This class handles bag-level relation extraction, where multiple sentences describing the same entity pair are grouped into a "bag":

1. **Initialization**: Similar to SentenceREDataset, but adds bag construction
2. **Bag Construction**: Organizes sentences into bags based on entity pairs or relation facts
3. **Bag Size Control**: Optionally samples a fixed number of sentences per bag
4. **Evaluation**: Uses AUC, precision-recall curves, and F1 scores for evaluation

The bag concept is central to distant supervision where multiple sentences may express the same relation.

Sources: [opennre/framework/data_loader.py:116-310]()

### MultiLabelSentenceREDataset

This class handles cases where a sentence can express multiple relations simultaneously:

1. **Initialization**: Similar to SentenceREDataset
2. **Evaluation**: Calculates multi-label classification metrics

Sources: [opennre/framework/data_loader.py:329-446]()

## Data Loaders

OpenNRE provides wrapper functions that create PyTorch DataLoader instances for each dataset type:

```mermaid
graph TD
    subgraph "Data Loader Creation Flow"
        Dataset["Create Dataset Instance"] --> DataLoader["Create PyTorch DataLoader"]
        DataLoader --> Output["Return DataLoader"]
    end
    
    subgraph "Data Loader Types"
        SRE["SentenceRELoader"]
        BRE["BagRELoader"]
        MLSRE["MultiLabelSentenceRELoader"]
    end
    
    subgraph "Required Parameters"
        Path["path: data file path"]
        Rel2id["rel2id: relation mapping"]
        Tokenizer["tokenizer: function"]
        BatchSize["batch_size: int"]
        Shuffle["shuffle: bool"]
    end
    
    SRE --> Dataset
    BRE --> Dataset
    MLSRE --> Dataset
    
    Path --> Dataset
    Rel2id --> Dataset
    Tokenizer --> Dataset
    BatchSize --> DataLoader
    Shuffle --> DataLoader
```

Sources: [opennre/framework/data_loader.py:105-114](), [opennre/framework/data_loader.py:312-326](), [opennre/framework/data_loader.py:448-457]()

### Collation Functions

Each dataset class provides static `collate_fn` methods that convert individual examples into batches:

1. **SentenceREDataset.collate_fn**: Batches labels and tokenized sequences
2. **BagREDataset.collate_fn**: Batches labels, bag names, and tokenized sequences with scope information
3. **BagREDataset.collate_bag_size_fn**: Similar to the above but handles fixed-size bags

Sources: [opennre/framework/data_loader.py:43-51](), [opennre/framework/data_loader.py:207-236](), [opennre/framework/data_loader.py:365-373]()

## Text Processing and Tokenization

OpenNRE includes utilities for text processing:

```mermaid
graph LR
    subgraph "Tokenization Utilities"
        CharFunctions["Character Functions"] --> TextProc["Text Processing"]
        TextProc --> TokenConversion["Token Conversion"]
    end
    
    subgraph "Character Functions"
        IsWhitespace["is_whitespace()"]
        IsControl["is_control()"]
        IsPunctuation["is_punctuation()"]
        IsChineseChar["is_chinese_char()"]
    end
    
    subgraph "Text Processing"
        ConvertUnicode["convert_to_unicode()"]
        CleanText["clean_text()"]
        SplitWhitespace["split_on_whitespace()"]
        SplitPunctuation["split_on_punctuation()"]
        TokenizeChineseChars["tokenize_chinese_chars()"]
        StripAccents["strip_accents()"]
    end
    
    subgraph "Token Conversion"
        LoadVocab["load_vocab()"]
        ConvertByVocab["convert_by_vocab()"]
        TokensToIds["convert_tokens_to_ids()"]
        IdsToTokens["convert_ids_to_tokens()"]
    end
```

Sources: [opennre/tokenization/utils.py:9-232]()

## Data Flow in Training and Inference

The following diagram illustrates how data flows through the OpenNRE system during training and inference:

```mermaid
sequenceDiagram
    participant User as User
    participant Framework as Framework Layer
    participant DataLoader as Data Loader
    participant Dataset as Dataset Class
    participant Tokenizer as Tokenizer
    participant Model as Model Layer
    
    User->>Framework: Initialize framework with paths
    Framework->>DataLoader: Create data loader
    DataLoader->>Dataset: Create dataset
    
    loop For each batch during training
        Framework->>DataLoader: Request batch
        DataLoader->>Dataset: Get items
        Dataset->>Tokenizer: Tokenize items
        Tokenizer->>Dataset: Return tokenized sequences
        Dataset->>DataLoader: Return processed items
        DataLoader->>Framework: Return batch
        Framework->>Model: Forward pass with batch
        Model->>Framework: Return predictions
        Framework->>Framework: Calculate loss & update model
    end
    
    User->>Model: Request inference
    Model->>Tokenizer: Tokenize input
    Tokenizer->>Model: Return tokenized sequence
    Model->>User: Return predictions
```

Sources: [opennre/framework/bag_re.py:100-151](), [opennre/framework/data_loader.py:37-41](), [opennre/framework/data_loader.py:183-205]()

## Custom Integration

The data handling system in OpenNRE is designed to be modular, allowing users to:

1. **Create custom datasets**: By extending the base dataset classes
2. **Use custom tokenizers**: By providing a tokenization function when creating datasets
3. **Process custom data formats**: By implementing appropriate parsing logic

### Dataset Format Requirements

For reference, here's a table showing the expected format for each dataset type:

| Dataset Type | File Format | Example Line |
|--------------|-------------|--------------|
| SentenceRE | JSON lines | `{"text": "Obama was born in Hawaii.", "h": {"id": "Obama", "pos": [0, 5]}, "t": {"id": "Hawaii", "pos": [18, 24]}, "relation": "place_of_birth"}` |
| BagRE | JSON lines | Same as SentenceRE, but multiple entries with same entity pair (`h["id"]`, `t["id"]`) are grouped |
| MultiLabelRE | JSON lines | Same as SentenceRE, but with optional `anno_relation_list` for multiple labels |

Sources: [opennre/framework/data_loader.py:24-31](), [opennre/framework/data_loader.py:137-143](), [opennre/framework/data_loader.py:347-353]()

### Evaluation Methods

Each dataset class provides an `eval` method with these key features:

1. **SentenceREDataset.eval**: Calculates accuracy, micro precision, recall, and F1
2. **BagREDataset.eval**: Calculates AUC, precision-recall curves, and F1 scores
3. **MultiLabelSentenceREDataset.eval**: Calculates multi-label metrics including accuracy, micro/macro precision, recall, and F1

Sources: [opennre/framework/data_loader.py:53-103](), [opennre/framework/data_loader.py:239-310](), [opennre/framework/data_loader.py:375-446]()

---

# Page: Pretrained Resources

# Pretrained Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/download_fewrel.sh](benchmark/download_fewrel.sh)
- [benchmark/download_nyt10m.sh](benchmark/download_nyt10m.sh)
- [benchmark/download_semeval.sh](benchmark/download_semeval.sh)
- [benchmark/download_wiki20m.sh](benchmark/download_wiki20m.sh)
- [benchmark/download_wiki80.sh](benchmark/download_wiki80.sh)
- [opennre/__init__.py](opennre/__init__.py)
- [opennre/pretrain.py](opennre/pretrain.py)
- [pretrain/download_bert.sh](pretrain/download_bert.sh)
- [pretrain/download_glove.sh](pretrain/download_glove.sh)

</details>



## Overview

This document covers the pretrained resources available in OpenNRE, including benchmark datasets, pretrained word embeddings, language models, and pre-trained relation extraction models. It also explains how to download and use these resources within the OpenNRE framework.

OpenNRE provides a comprehensive set of functions for managing pretrained resources, making it easy to acquire, organize, and utilize various datasets and models for relation extraction tasks. For information about using these resources in training or inference, see [Usage Examples](#7).

## Resource Organization

OpenNRE organizes pretrained resources in a consistent directory structure, making it simple to locate and use them in your projects.

```mermaid
graph TD
    subgraph "File System Organization"
        Root["~/.opennre (default_root_path)"]
        Benchmark["benchmark/"]
        Pretrain["pretrain/"]
        
        Root --> Benchmark
        Root --> Pretrain
        
        Benchmark --> Wiki80["wiki80/"]
        Benchmark --> NYT10["nyt10/"]
        Benchmark --> NYT10M["nyt10m/"]
        Benchmark --> Wiki20M["wiki20m/"]
        Benchmark --> WikiDistant["wiki_distant/"]
        Benchmark --> SemEval["semeval/"]
        Benchmark --> TACRED["tacred/"]
        
        Pretrain --> Glove["glove/"]
        Pretrain --> BERT["bert-base-uncased/"]
        Pretrain --> NRE["nre/"]

        Wiki80 --> Wiki80Files["- wiki80_rel2id.json
                              - wiki80_train.txt
                              - wiki80_val.txt"]
        NYT10 --> NYT10Files["- nyt10_rel2id.json
                             - nyt10_train.txt 
                             - nyt10_test.txt"]
        
        Glove --> GloveFiles["- glove.6B.50d_mat.npy
                             - glove.6B.50d_word2id.json"]
        BERT --> BERTFiles["- config.json
                           - pytorch_model.bin
                           - vocab.txt"]
        NRE --> NREFiles["- wiki80_cnn_softmax.pth.tar
                         - wiki80_bert_softmax.pth.tar
                         - wiki80_bertentity_softmax.pth.tar
                         - tacred_bert_softmax.pth.tar
                         - tacred_bertentity_softmax.pth.tar"]
    end
```

Sources: [opennre/pretrain.py:11-19]()

## Available Resources

### Benchmark Datasets

OpenNRE provides access to several benchmark datasets for relation extraction:

| Dataset | Description | Files Included | Size |
|---------|-------------|----------------|------|
| Wiki80 | A dataset derived from FewRel with 80 relation types | rel2id.json, train.txt, val.txt | Medium |
| NYT10 | New York Times dataset with distant supervision | rel2id.json, train.txt, test.txt | Large |
| NYT10m | Modified version of NYT10 | rel2id.json, train.txt, test.txt, val.txt | Large |
| Wiki20m | Wikipedia-based dataset with distant supervision | rel2id.json, train.txt, test.txt, val.txt | Large |
| Wiki_distant | Distantly supervised Wikipedia dataset | rel2id.json, train.txt, test.txt, val.txt | Large |
| SemEval | SemEval-2010 Task 8 dataset | rel2id.json, train.txt, test.txt, val.txt | Small |
| TACRED | The TAC Relation Extraction Dataset | rel2id.json | Large |

**Note**: Due to copyright limitations, only the relation schema (rel2id.json) is provided for TACRED. Users need to download the actual data manually and convert it to OpenNRE format.

Sources: [opennre/pretrain.py:21-78](), [benchmark/download_wiki80.sh](), [benchmark/download_nyt10m.sh](), [benchmark/download_wiki20m.sh](), [benchmark/download_semeval.sh](), [benchmark/download_fewrel.sh]()

### Pretrained Word Embeddings and Language Models

OpenNRE provides functions to download and use the following pretrained embeddings and language models:

| Resource | Description | Files Included |
|----------|-------------|----------------|
| GloVe | 50-dimensional GloVe word embeddings | glove.6B.50d_mat.npy, glove.6B.50d_word2id.json |
| BERT Base Uncased | Pretrained BERT base uncased model | config.json, pytorch_model.bin, vocab.txt |

Sources: [opennre/pretrain.py:80-93](), [pretrain/download_glove.sh](), [pretrain/download_bert.sh]()

### Pretrained Relation Extraction Models

OpenNRE provides several pretrained relation extraction models:

| Model Name | Architecture | Dataset | Encoder Type |
|------------|--------------|---------|--------------|
| wiki80_cnn_softmax | CNN + Softmax | Wiki80 | CNN |
| wiki80_bert_softmax | BERT + Softmax | Wiki80 | BERT |
| wiki80_bertentity_softmax | BERT-Entity + Softmax | Wiki80 | BERT with entity markers |
| tacred_bert_softmax | BERT + Softmax | TACRED | BERT |
| tacred_bertentity_softmax | BERT-Entity + Softmax | TACRED | BERT with entity markers |

Sources: [opennre/pretrain.py:95-178]()

## Resource Management System

OpenNRE provides a straightforward API for downloading and managing resources. Below is a diagram showing the resource management workflow:

```mermaid
sequenceDiagram
    participant User
    participant download as "download(name, root_path)"
    participant dataset_download as "download_dataset()"
    participant embedding_download as "download_embeddings()"
    participant model_download as "download_pretrain()"
    participant get_model as "get_model(model_name)"
    participant FileSystem

    User->>download: download('wiki80')
    activate download
    download->>dataset_download: download_wiki80()
    activate dataset_download
    dataset_download->>FileSystem: Create directories if needed
    dataset_download->>FileSystem: Download dataset files
    deactivate dataset_download
    deactivate download

    User->>download: download('glove')
    activate download
    download->>embedding_download: download_glove()
    activate embedding_download
    embedding_download->>FileSystem: Download embedding files
    deactivate embedding_download
    deactivate download

    User->>download: download('bert_base_uncased')
    activate download
    download->>embedding_download: download_bert_base_uncased()
    activate embedding_download
    embedding_download->>FileSystem: Download model files
    deactivate embedding_download
    deactivate download

    User->>get_model: get_model('wiki80_bert_softmax')
    activate get_model
    get_model->>model_download: download_pretrain('wiki80_bert_softmax')
    get_model->>download: download('bert_base_uncased')
    get_model->>download: download('wiki80')
    get_model->>FileSystem: Load model files
    get_model->>User: Return initialized model
    deactivate get_model
```

Sources: [opennre/pretrain.py:95-178](), [opennre/pretrain.py:100-124]()

### The Download API

OpenNRE provides the `download()` function as the primary interface for downloading resources:

```python
opennre.download(name, root_path=default_root_path)
```

Where:
- `name`: The resource to download (e.g., 'wiki80', 'nyt10', 'glove', 'bert_base_uncased')
- `root_path`: (Optional) The directory to store downloaded resources (defaults to '~/.opennre')

Sources: [opennre/pretrain.py:100-124](), [opennre/__init__.py:5]()

### The Model Loading API

To load a pretrained model, use the `get_model()` function:

```python
model = opennre.get_model(model_name, root_path=default_root_path)
```

Where:
- `model_name`: The name of the pretrained model to load (e.g., 'wiki80_bert_softmax')
- `root_path`: (Optional) The directory where resources are stored (defaults to '~/.opennre')

This function:
1. Downloads the model checkpoint if not already present
2. Downloads any required dependencies (datasets, embeddings, etc.)
3. Constructs the appropriate encoder and model architecture
4. Loads the weights from the checkpoint
5. Returns the initialized model ready for inference

Sources: [opennre/pretrain.py:126-178](), [opennre/__init__.py:5]()

## Connecting Resources to Model Architecture

The following diagram shows how pretrained resources are integrated into the OpenNRE model architecture:

```mermaid
graph TD
    subgraph "Natural Language Space"
        Sentence["Input Sentence"]
        Entities["Entity Mentions"]
        Relations["Relation Types"]
    end

    subgraph "Pretrained Resources"
        WordEmbed["GloVe Word Embeddings
        (download_glove)"]
        LM["BERT Language Model
        (download_bert_base_uncased)"]
        RelSchema["Relation Schema
        (dataset_rel2id.json)"]
        PretrainedWeights["Pretrained Model Weights
        (download_pretrain)"]
    end

    subgraph "OpenNRE Code Components"
        TokenizeFn["sentence_encoder.tokenize()"]
        EncoderFn["sentence_encoder.forward()"]
        ModelFn["model.forward() / model.infer()"]
    end

    Sentence --> TokenizeFn
    Entities --> TokenizeFn
    
    WordEmbed --> |"initialize"| EncoderFn
    LM --> |"initialize"| EncoderFn
    
    TokenizeFn --> |"tokens, pos1, pos2"| EncoderFn
    
    EncoderFn --> |"sentence_repr"| ModelFn
    
    RelSchema --> |"initialize"| ModelFn
    PretrainedWeights --> |"initialize"| ModelFn
    
    ModelFn --> |"relation prediction"| Relations
```

Sources: [opennre/pretrain.py:126-178]()

## Usage Example

Here's a simple example of how to download resources and load a pretrained model:

```python
import opennre

# Download datasets and pretrained models
opennre.download('wiki80')
opennre.download('glove')
opennre.download('bert_base_uncased')

# Load a pretrained model
model = opennre.get_model('wiki80_bert_softmax')

# Perform inference
result = model.infer({'text': 'Bill Gates is the founder of Microsoft.', 
                      'h': {'pos': [0, 10]}, 
                      't': {'pos': [25, 34]}})
```

For more detailed usage examples, see the [Usage Examples](#7) page.

Sources: [opennre/pretrain.py:126-178](), [opennre/__init__.py:5]()

---

# Page: Pretrained Models

# Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [benchmark/download_fewrel.sh](benchmark/download_fewrel.sh)
- [benchmark/download_semeval.sh](benchmark/download_semeval.sh)
- [benchmark/download_wiki80.sh](benchmark/download_wiki80.sh)
- [opennre/__init__.py](opennre/__init__.py)
- [opennre/pretrain.py](opennre/pretrain.py)
- [pretrain/download_bert.sh](pretrain/download_bert.sh)
- [pretrain/download_glove.sh](pretrain/download_glove.sh)

</details>



## Purpose and Scope

This document details the pretrained relation extraction models available in OpenNRE, how to obtain them, and how to use them for inference. It covers the architecture of these models, their components, and provides practical guidance for implementation. For information about benchmark datasets used for training these models, see [Benchmark Datasets](#6.2).

## Available Pretrained Models

OpenNRE provides several ready-to-use pretrained models for relation extraction tasks. These models have been trained on specific datasets and can be used directly for inference without any additional training.

Currently, the following pretrained models are available:

| Model Name | Base Architecture | Training Dataset | Description |
|------------|------------------|------------------|-------------|
| `wiki80_cnn_softmax` | CNN | Wiki80 | CNN-based model trained on Wiki80 dataset with softmax classifier |
| `wiki80_bert_softmax` | BERT | Wiki80 | BERT-based model trained on Wiki80 dataset with softmax classifier |
| `wiki80_bertentity_softmax` | BERT (entity-aware) | Wiki80 | Entity-aware BERT model trained on Wiki80 dataset |
| `tacred_bert_softmax` | BERT | TACRED | BERT-based model trained on TACRED dataset with softmax classifier |
| `tacred_bertentity_softmax` | BERT (entity-aware) | TACRED | Entity-aware BERT model trained on TACRED dataset |

Sources: [opennre/pretrain.py:126-178](), [README.md:117-123]()

## Pretrained Model Architecture

The pretrained models in OpenNRE follow a consistent architecture with two main components:

1. **Sentence Encoder**: Transforms input text into vector representations
2. **Neural Network Model**: Performs relation classification based on the encoded representations

```mermaid
graph TD
    subgraph "Pretrained Model Architecture"
        Input["Input Text + Entity Positions"] --> Encoder
        subgraph "Sentence Encoder"
            Encoder["Encoder (CNN/BERT)"] --> Representation["Sentence Representation"]
        end
        Representation --> Model
        subgraph "Neural Network"
            Model["SoftmaxNN"] --> Output["Relation Prediction"]
        end
    end
```

Sources: [opennre/pretrain.py:132-147](), [opennre/pretrain.py:154-161]()

### Encoder Types

Each pretrained model uses one of the following encoder types:

1. **CNNEncoder**: Convolutional Neural Network for encoding sentences
   - Uses word embeddings (GloVe) and position embeddings
   - Applied in `wiki80_cnn_softmax`

2. **BERTEncoder**: BERT-based encoder for sentences
   - Uses pretrained BERT models
   - Applied in `wiki80_bert_softmax` and `tacred_bert_softmax`

3. **BERTEntityEncoder**: BERT-based encoder with special handling for entities
   - Enhances entity representation in the encoding process
   - Applied in `wiki80_bertentity_softmax` and `tacred_bertentity_softmax`

```mermaid
classDiagram
    class CNNEncoder {
        +word_embedding
        +position_embedding
        +convolutional_layers
        +tokenize(item)
        +forward(token, pos1, pos2)
    }
    
    class BERTEncoder {
        +bert
        +tokenizer
        +tokenize(item)
        +forward(token, att_mask, pos1, pos2)
    }
    
    class BERTEntityEncoder {
        +bert
        +tokenizer
        +linear
        +tokenize(item)
        +forward(token, att_mask, pos1, pos2)
    }
    
    class SoftmaxNN {
        +sentence_encoder
        +fc
        +forward()
        +infer(item)
    }
    
    CNNEncoder --> SoftmaxNN : "used by"
    BERTEncoder --> SoftmaxNN : "used by"
    BERTEntityEncoder --> SoftmaxNN : "used by"
```

Sources: [opennre/pretrain.py:136-145](), [opennre/pretrain.py:155-159](), [opennre/pretrain.py:168-173]()

## Using Pretrained Models

### Loading Models

To use a pretrained model, first import the OpenNRE package and then load the model using the `get_model()` function:

```python
import opennre
model = opennre.get_model('wiki80_cnn_softmax')
```

The `get_model()` function will automatically download the model if it's not already present on your system. Downloaded models are stored in `~/.opennre/pretrain/nre/` by default.

### Inference

Once loaded, the model can be used to predict relations between entities in a text:

```python
result = model.infer({
    'text': 'Bill Gates founded Microsoft in 1975.',
    'h': {'pos': (0, 10)},  # position of head entity (Bill Gates)
    't': {'pos': (19, 28)}  # position of tail entity (Microsoft)
})
```

The result is a tuple containing the predicted relation and its confidence score.

### Using GPU

To use the model on GPU, simply call the `.cuda()` method:

```python
model = model.cuda()
```

Sources: [README.md:97-116]()

## Download and Storage Mechanism

```mermaid
sequenceDiagram
    participant User
    participant GetModel as "get_model()"
    participant Download as "download_pretrain()"
    participant Storage as "~/.opennre/pretrain"
    
    User->>GetModel: Request model
    GetModel->>GetModel: Check if model exists
    
    alt Model doesn't exist
        GetModel->>Download: Download model
        Download->>Storage: Save model file
        Download->>GetModel: Return path
    end
    
    GetModel->>GetModel: Load pretrained resources
    GetModel->>GetModel: Initialize encoder
    GetModel->>GetModel: Initialize model
    GetModel->>User: Return model
```

The pretrained models are managed through the following mechanisms:

1. **Default Storage Location**: `~/.opennre/pretrain/nre/`
2. **Download Function**: `download_pretrain(model_name)` downloads the model from a remote server
3. **Model Loading**: `get_model(model_name)` loads the model from the local storage
4. **Dependencies**: Automatically downloads required resources like word embeddings and BERT models

### Required Resources

Different model types require different pretrained resources:

| Model Type | Required Resources |
|------------|-------------------|
| CNN-based | GloVe word embeddings |
| BERT-based | BERT base uncased model |

Resources are downloaded to the following locations:
- GloVe embeddings: `~/.opennre/pretrain/glove/`
- BERT models: `~/.opennre/pretrain/bert-base-uncased/`

You can manually download these resources using the provided scripts:
- `bash pretrain/download_glove.sh`
- `bash pretrain/download_bert.sh`

Sources: [opennre/pretrain.py:81-94](), [opennre/pretrain.py:95-98](), [opennre/pretrain.py:126-178]()

## Model Implementation Details

The pretrained models in OpenNRE use the `SoftmaxNN` neural network implementation, which consists of:

1. A sentence encoder (CNN, BERT, or BERTEntity)
2. A fully connected layer for classification
3. A softmax function for relation probability distribution

For CNN-based models, the neural network architecture includes:
- Word embeddings (dimension: 50)
- Position embeddings (dimension: 5)
- CNN layers (hidden size: 230, kernel size: 3)
- Dropout (rate: 0.5)

For BERT-based models, the architecture includes:
- BERT encoder (pretrained BERT base uncased)
- Maximum sequence length: 80 tokens
- Classification layer

Sources: [opennre/pretrain.py:136-146](), [opennre/pretrain.py:155-160](), [opennre/pretrain.py:168-175]()

## Example Usage in a Workflow

```mermaid
graph TD
    subgraph "Relation Extraction Workflow"
        A["Import OpenNRE"] --> B["Load Pretrained Model"]
        B --> C["Prepare Input Text"]
        C --> D["Identify Entity Positions"]
        D --> E["Run Inference"]
        E --> F["Process Results"]
    end
    
    subgraph "Code Implementation"
        A1["import opennre"] --> B1["model = opennre.get_model('wiki80_bert_softmax')"]
        B1 --> C1["text = 'Bill Gates founded Microsoft in 1975.'"]
        C1 --> D1["input = {'text': text, 'h': {'pos': (0, 10)}, 't': {'pos': (19, 28)}}"]
        D1 --> E1["relation, confidence = model.infer(input)"]
        E1 --> F1["print(f'Relation: {relation}, Confidence: {confidence}')"]
    end
```

Sources: [README.md:97-107]()

## Supported Relation Types

Each pretrained model is trained to recognize a specific set of relations, determined by the training dataset:

- **Wiki80 models**: Trained to recognize 80 relation types from Wikipedia
- **TACRED models**: Trained to recognize 42 relation types from the TAC Relation Extraction Dataset

The relation types are mapped internally using a relation-to-ID mapping (`rel2id`) that is loaded along with the model.

Sources: [opennre/pretrain.py:135](), [opennre/pretrain.py:153](), [opennre/pretrain.py:167]()

---

# Page: Benchmark Datasets

# Benchmark Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [benchmark/download_fewrel.sh](benchmark/download_fewrel.sh)
- [benchmark/download_nyt10m.sh](benchmark/download_nyt10m.sh)
- [benchmark/download_semeval.sh](benchmark/download_semeval.sh)
- [benchmark/download_wiki20m.sh](benchmark/download_wiki20m.sh)
- [benchmark/download_wiki80.sh](benchmark/download_wiki80.sh)
- [pretrain/download_bert.sh](pretrain/download_bert.sh)
- [pretrain/download_glove.sh](pretrain/download_glove.sh)

</details>



This document describes the benchmark datasets included in OpenNRE for training and evaluating relation extraction models. For information about pretrained models, see [Pretrained Models](#6.1).

## Overview

OpenNRE provides several widely-used benchmark datasets for relation extraction tasks. These datasets are categorized based on the task settings they support:

1. **Sentence-level relation extraction**: Each sample contains a single sentence with a pair of entities
2. **Bag-level relation extraction**: Multiple sentences containing the same entity pair are grouped into a "bag"
3. **Few-shot relation extraction**: Evaluation on relations with limited training examples

The datasets are not included in the repository by default but can be downloaded using provided scripts in the `benchmark` folder.

Sources: [README.md:89-91](), [README.md:89-91]()

## Dataset Categories and Data Structure

The following diagram illustrates the organization of benchmark datasets in OpenNRE:

```mermaid
graph TD
    subgraph "Benchmark Datasets"
        subgraph "Sentence-Level"
            Wiki80["Wiki80"]
            TACRED["TACRED"]
            SemEval["SemEval"]
        end
        
        subgraph "Bag-Level"
            NYT10m["NYT10m"]
            Wiki20m["Wiki20m"]
        end
        
        subgraph "Few-Shot"
            FewRel["FewRel"]
        end
    end
    
    subgraph "Common File Structure"
        rel2id["rel2id.json<br>Maps relations to IDs"]
        train["train.txt<br>Training samples"]
        val["val.txt<br>Validation samples"]
        test["test.txt<br>Test samples"]
    end
    
    Wiki80 --- rel2id
    Wiki80 --- train
    Wiki80 --- val
    
    TACRED --- rel2id
    TACRED --- train
    TACRED --- val
    TACRED --- test
    
    NYT10m --- rel2id
    NYT10m --- train
    NYT10m --- val
    NYT10m --- test
    
    SemEval --- rel2id
    SemEval --- train
    SemEval --- val
    SemEval --- test
    
    FewRel --- train
    FewRel --- train_rel2id["fewrel_train_rel2id.json"]
    FewRel --- val
    FewRel --- val_rel2id["fewrel_val_rel2id.json"]
```

Sources: [benchmark/download_nyt10m.sh:1-6](), [benchmark/download_wiki20m.sh:1-6](), [benchmark/download_wiki80.sh:1-5](), [benchmark/download_semeval.sh:1-6](), [benchmark/download_fewrel.sh:1-6]()

## Dataset Integration with OpenNRE

The following diagram shows how benchmark datasets interact with the OpenNRE framework:

```mermaid
flowchart TD
    subgraph "Download System"
        DownloadScripts["Download Scripts<br>*.sh files"]
        DL["Dataset Downloader"]
    end
    
    subgraph "Dataset Files"
        RelMap["rel2id.json"]
        TrainData["train.txt"]
        ValData["val.txt"]
        TestData["test.txt"]
    end
    
    subgraph "OpenNRE Framework"
        DataLoaders["Data Loaders<br>SentenceREDataset<br>BagREDataset"]
        Framework["Training Framework<br>SentenceRE / BagRE"]
        Models["Relation Extraction Models"]
        Evaluation["Evaluation Metrics"]
    end
    
    DownloadScripts -->|"executes"| DL
    DL -->|"downloads"| RelMap
    DL -->|"downloads"| TrainData
    DL -->|"downloads"| ValData
    DL -->|"downloads"| TestData
    
    RelMap -->|"maps relations"| DataLoaders
    TrainData -->|"loads"| DataLoaders
    ValData -->|"loads"| DataLoaders
    TestData -->|"loads"| DataLoaders
    
    DataLoaders -->|"provides batches"| Framework
    Framework -->|"trains"| Models
    Models -->|"evaluated using"| Evaluation
```

Sources: [README.md:31-44](), [README.md:89-91](), [README.md:126-141]()

## Dataset Descriptions

### Sentence-Level Relation Extraction Datasets

#### Wiki80

Wiki80 is a dataset for sentence-level relation extraction derived from Wikipedia and Wikidata. It contains 80 relations with clean, human-annotated sentences.

**Characteristics:**
- 80 relation types
- Clean, manually annotated data
- Used for supervised relation extraction

**Download Command:**
```bash
bash benchmark/download_wiki80.sh
```

**Usage Example:**
```python
# Loading a model trained on Wiki80
model = opennre.get_model('wiki80_cnn_softmax')
```

Sources: [benchmark/download_wiki80.sh:1-5](), [README.md:119-120]()

#### TACRED

TACRED (TAC Relation Extraction Dataset) is a large-scale relation extraction dataset focusing on relations between named entities found in text.

**Characteristics:**
- Large-scale dataset with diverse relations
- Created by The Stanford NLP Group
- Contains both person-oriented and organization-oriented relations

**Usage Example:**
```python
# Loading a model trained on TACRED
model = opennre.get_model('tacred_bert_softmax')
```

Sources: [README.md:122-123](), [.gitignore:115-116]()

#### SemEval

SemEval is based on the SemEval-2010 Task 8 dataset, a standard benchmark for relation extraction. It focuses on semantic relation classification between pairs of nominals.

**Characteristics:**
- 9 relation types (plus an "Other" category)
- Focused on semantic relations between nominals
- Commonly used for evaluation in research

**Download Command:**
```bash
bash benchmark/download_semeval.sh
```

Sources: [benchmark/download_semeval.sh:1-6]()

### Bag-Level Relation Extraction Datasets

#### NYT10m

NYT10m is a distantly supervised dataset derived from the New York Times corpus and FreeBase. It includes a manually annotated test set for reliable evaluation.

**Characteristics:**
- Created using distant supervision
- Contains bags of sentences mentioning the same entity pair
- Includes a human-annotated test set
- Commonly used for evaluating bag-level relation extraction

**Download Command:**
```bash
bash benchmark/download_nyt10m.sh
```

**Usage Example:**
```bash
python example/train_bag_cnn.py --dataset nyt10m
```

Sources: [benchmark/download_nyt10m.sh:1-6](), [README.md:30-43]()

#### Wiki20m

Wiki20m is another distantly supervised dataset with human-annotated test sets, derived from Wikipedia.

**Characteristics:**
- Created using distant supervision on Wikipedia
- Contains human-annotated test sets
- Suitable for bag-level relation extraction

**Download Command:**
```bash
bash benchmark/download_wiki20m.sh
```

Sources: [benchmark/download_wiki20m.sh:1-6](), [README.md:91]()

### Few-Shot Relation Extraction Dataset

#### FewRel

FewRel is a dataset designed for few-shot relation extraction, where models must learn to classify relations with very few examples.

**Characteristics:**
- Designed for few-shot learning scenarios
- Contains examples for training N-way K-shot models
- Separate relation IDs for training and validation sets

**Download Command:**
```bash
bash benchmark/download_fewrel.sh
```

Sources: [benchmark/download_fewrel.sh:1-6](), [README.md:84-88]()

## Dataset Format and Structure

All datasets in OpenNRE follow a consistent format with slight variations depending on the task:

### Common File Structure
- `rel2id.json`: Maps relation names to unique numerical IDs
- `train.txt`: Training samples in JSON format
- `val.txt`: Validation samples in JSON format
- `test.txt`: Test samples in JSON format (when available)

### Sample Format

#### Sentence-Level Format
Each line in the data file contains a JSON object with the following structure:

```json
{
  "text": "Bill Gates founded Microsoft in 1975.",
  "h": {"id": "Q5284", "name": "Bill Gates", "pos": [0, 10]},
  "t": {"id": "Q2283", "name": "Microsoft", "pos": [19, 28]},
  "relation": "founder"
}
```

#### Bag-Level Format
For bag-level datasets, multiple sentences are grouped by the same entity pair:

```json
{
  "h": {"id": "Q5284", "name": "Bill Gates"},
  "t": {"id": "Q2283", "name": "Microsoft"},
  "relation": "founder",
  "sentences": [
    {"text": "Bill Gates founded Microsoft in 1975.", "pos1": [0, 10], "pos2": [19, 28]},
    {"text": "Microsoft was started by Bill Gates and Paul Allen.", "pos1": [25, 35], "pos2": [0, 9]}
  ]
}
```

Sources: [README.md:97-106]()

## Dataset Statistics and Comparison

The following table provides a comparison of the key benchmark datasets in OpenNRE:

| Dataset | Type | # Relations | # Training Samples | # Test Samples | Evaluation Metrics |
|---------|------|-------------|-------------------|---------------|-------------------|
| Wiki80 | Sentence-level | 80 | ~56,000 | ~5,600 | Accuracy |
| TACRED | Sentence-level | 42 | ~68,124 | ~15,509 | F1 Score |
| SemEval | Sentence-level | 10 | ~8,000 | ~2,717 | F1 Score |
| NYT10m | Bag-level | 53 | ~523,233 | ~3,000 | AUC, P@N, F1 |
| Wiki20m | Bag-level | 98 | ~456,000 | ~5,000 | AUC, P@N, F1 |
| FewRel | Few-shot | 80 + 20 | 64,000 | 16,000 | Accuracy |

Sources: [README.md:31-44]()

## Dataset Usage Workflow

The following diagram illustrates the typical workflow for using benchmark datasets in OpenNRE:

```mermaid
sequenceDiagram
    participant User
    participant DownloadScript as Download Script
    participant DataLoader as Data Loader
    participant Framework as OpenNRE Framework
    participant Model as RE Model
    
    User->>DownloadScript: Execute download script
    DownloadScript->>User: Dataset files downloaded
    
    User->>DataLoader: Load dataset with appropriate loader
    Note over DataLoader: SentenceREDataset for sentence-level<br>BagREDataset for bag-level
    
    DataLoader->>Framework: Pass data batches
    Framework->>Model: Train model
    
    Model->>User: Return trained model
    
    User->>Model: Evaluate on test set
    Model->>User: Return evaluation metrics
```

Sources: [README.md:126-141]()

## Downloading and Preparing Datasets

To download a specific dataset, use the corresponding download script from the `benchmark` directory:

```bash
# Example for downloading Wiki80 dataset
bash benchmark/download_wiki80.sh
```

The datasets will be downloaded to a folder with the same name as the dataset in the `benchmark` directory.

After downloading, datasets can be used directly in the training scripts, for example:

```bash
# Training a BERT model on Wiki80
python example/train_supervised_bert.py \
    --pretrain_path bert-base-uncased \
    --dataset wiki80
```

Sources: [README.md:84-88](), [README.md:144-148]()

## Conclusion

OpenNRE provides a comprehensive set of benchmark datasets for various relation extraction tasks. These datasets cover different settings (sentence-level, bag-level, few-shot) and allow researchers to evaluate their models on standardized benchmarks. The unified data format facilitates easy integration with the OpenNRE framework and enables fair comparison between different approaches.

For information about using these datasets with specific models, see the usage examples in the [Training Examples](#7.1) section.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [example/test_multilabel_bert.py](example/test_multilabel_bert.py)
- [example/test_multilabel_cnn.py](example/test_multilabel_cnn.py)
- [example/train_supervised_bert.py](example/train_supervised_bert.py)
- [example/train_supervised_cnn.py](example/train_supervised_cnn.py)
- [requirements.txt](requirements.txt)
- [tests/test_inference.py](tests/test_inference.py)

</details>



This page provides practical examples of how to use the OpenNRE toolkit for various relation extraction tasks. We cover both inference with pre-trained models and training new models with different architectures and datasets. For information about the system architecture and components, see [System Architecture](#2).

## Quick Start with Pre-trained Models

OpenNRE provides several pre-trained models that can be used immediately for relation extraction tasks without training. This section demonstrates how to use these models for inference.

### Loading a Pre-trained Model

You can easily load a pre-trained model using the `get_model` function:

```python
import opennre
model = opennre.get_model('wiki80_cnn_softmax')
```

The first time you run this code, it will download the model checkpoint and required data files automatically.

### Performing Inference

Once the model is loaded, you can use the `infer` method to extract relations from text:

```python
result = model.infer({
    'text': 'He was the son of Máel Dúin mac Máele Fithrich, and grandson of the high king Áed Uaridnach (died 612).',
    'h': {'pos': (18, 46)},  # Position of head entity (son)
    't': {'pos': (78, 91)}   # Position of tail entity (grandson)
})

# Output: ('father', 0.5108704566955566)
```

The `infer` method returns a tuple containing the predicted relation and its confidence score.

### Using GPU Acceleration

To run inference on GPU:

```python
model = model.cuda()
result = model.infer({...})  # Same inference call as above
```

### Available Pre-trained Models

OpenNRE provides the following pre-trained models:

| Model Name | Dataset | Encoder Type | Description |
|------------|---------|--------------|-------------|
| `wiki80_cnn_softmax` | Wiki80 | CNN | CNN encoder with softmax classification |
| `wiki80_bert_softmax` | Wiki80 | BERT | BERT encoder with softmax classification | 
| `wiki80_bertentity_softmax` | Wiki80 | BERT | BERT encoder with entity representation concatenation |
| `tacred_bert_softmax` | TACRED | BERT | BERT encoder for TACRED dataset |
| `tacred_bertentity_softmax` | TACRED | BERT | BERT encoder with entity representation for TACRED |

Sources: [README.md:95-123]()

## Model Inference Workflow

The following diagram illustrates the workflow for performing inference with a pre-trained model:

```mermaid
sequenceDiagram
    participant User
    participant get_model as "opennre.get_model()"
    participant Model as "SoftmaxNN/SigmoidNN"
    participant Encoder as "BERTEncoder/CNNEncoder"
    participant infer as "model.infer()"
    
    User->>get_model: Load pre-trained model
    get_model->>Model: Initialize model
    Model->>Encoder: Initialize encoder
    User->>infer: Send text with entity positions
    infer->>Encoder: Tokenize text
    Encoder->>Encoder: Process text into embeddings
    Encoder->>Model: Return embeddings
    Model->>Model: Classify relation
    Model->>User: Return (relation, confidence)
```

Sources: [README.md:95-107](), [tests/test_inference.py:6-11]()

## Training Custom Models

OpenNRE allows you to train custom relation extraction models on various datasets. This section provides examples for different training scenarios.

### Training a BERT-based Model

The following example shows how to train a BERT-based model on the Wiki80 dataset:

```bash
python example/train_supervised_bert.py \
    --pretrain_path bert-base-uncased \
    --dataset wiki80 \
    --batch_size 64 \
    --max_epoch 3
```

Key parameters:
- `--pretrain_path`: The pre-trained BERT model to use
- `--dataset`: The dataset to train on
- `--pooler`: Entity representation method (`cls` or `entity`)
- `--batch_size`: Training batch size
- `--max_epoch`: Number of training epochs

Sources: [example/train_supervised_bert.py:19-54](), [README.md:145-148]()

### Training a CNN-based Model

To train a CNN model on the Wiki80 dataset:

```bash
python example/train_supervised_cnn.py \
    --dataset wiki80 \
    --encoder cnn \
    --batch_size 160 \
    --lr 0.1
```

Key parameters:
- `--encoder`: Encoder type (`cnn` or `pcnn`)
- `--dataset`: Dataset name
- `--batch_size`: Training batch size
- `--lr`: Learning rate
- `--max_epoch`: Number of training epochs

Sources: [example/train_supervised_cnn.py:19-50]()

### Training Bag-level Models

For distant supervision settings with multiple sentences per entity pair, you can train bag-level models:

```bash
python example/train_bag_cnn.py \
    --metric auc \
    --dataset nyt10m \
    --batch_size 160 \
    --lr 0.1 \
    --weight_decay 1e-5 \
    --max_epoch 100 \
    --encoder pcnn \
    --aggr att
```

Key parameters:
- `--encoder`: Encoder type (`cnn` or `pcnn`)
- `--aggr`: Aggregation method for bags (`att`, `avg`, or `one`)
- `--metric`: Evaluation metric (`auc` or `micro_f1`)

Sources: [README.md:129-141]()

## Training Workflow

The following diagram illustrates the workflow for training a model:

```mermaid
graph TD
    subgraph "Input Configuration"
        config["Command Line Args"]
    end
    
    subgraph "Data Preparation"
        download["opennre.download()"]
        dataset["Dataset Loading"]
        encoder_init["Initialize Encoder"]
        model_init["Initialize Model"]
        framework_init["Initialize Framework"]
    end
    
    subgraph "Training Process"
        train["framework.train_model()"]
        train_loop["Training Loop"]
        eval["Validation"]
        save["Save Checkpoint"]
    end
    
    subgraph "Testing"
        load["Load Best Checkpoint"]
        test["Evaluate on Test Set"]
        metrics["Output Metrics"]
    end
    
    config-->download
    download-->dataset
    config-->encoder_init
    encoder_init-->model_init
    model_init-->framework_init
    dataset-->framework_init
    
    framework_init-->train
    train-->train_loop
    train_loop-->eval
    eval-->save
    eval-->train_loop
    
    save-->load
    load-->test
    test-->metrics
```

Sources: [example/train_supervised_bert.py:62-142](), [example/train_supervised_cnn.py:57-157]()

## Model Architecture

This diagram shows how encoders and models are connected in OpenNRE:

```mermaid
graph TD
    subgraph "Text Input"
        text["Text with Entity Positions"]
    end
    
    subgraph "Encoders"
        bert["BERTEncoder"]
        bert_entity["BERTEntityEncoder"]
        cnn["CNNEncoder"]
        pcnn["PCNNEncoder"]
    end
    
    subgraph "Models"
        softmax["SoftmaxNN"]
        sigmoid["SigmoidNN"]
        bag_att["BagAttention"]
        bag_avg["BagAverage"]
        bag_one["BagOne"]
    end
    
    subgraph "Frameworks"
        sent_re["SentenceRE"]
        bag_re["BagRE"]
        multilabel["MultiLabelSentenceRE"]
    end
    
    text-->bert
    text-->bert_entity
    text-->cnn
    text-->pcnn
    
    bert-->softmax
    bert-->sigmoid
    bert_entity-->softmax
    bert_entity-->sigmoid
    cnn-->softmax
    cnn-->sigmoid
    cnn-->bag_att
    cnn-->bag_avg
    cnn-->bag_one
    pcnn-->bag_att
    pcnn-->bag_avg
    pcnn-->bag_one
    
    softmax-->sent_re
    softmax-->multilabel
    sigmoid-->sent_re
    sigmoid-->multilabel
    bag_att-->bag_re
    bag_avg-->bag_re
    bag_one-->bag_re
```

Sources: [README.md:25-26]()

## Advanced Usage Examples

### Multi-label Classification

For scenarios where a sentence can have multiple relations, you can use the `MultiLabelSentenceRE` framework:

```python
# Define model components 
sentence_encoder = opennre.encoder.BERTEntityEncoder(...)
model = opennre.model.SoftmaxNN(sentence_encoder, len(rel2id), rel2id)

# Use MultiLabelSentenceRE framework 
framework = opennre.framework.MultiLabelSentenceRE(
    train_path=args.train_file,
    val_path=args.val_file,
    test_path=args.test_file,
    model=model,
    batch_size=64,
    max_epoch=3
)

# Train and evaluate
framework.train_model('micro_f1')
```

Sources: [example/test_multilabel_bert.py:117-135]()

### Using Custom Datasets

To use your own datasets:

```python
framework = opennre.framework.SentenceRE(
    train_path='path/to/train.txt',
    val_path='path/to/val.txt',
    test_path='path/to/test.txt',
    model=model,
    batch_size=64,
    max_epoch=10
)
```

Your data files should be in the OpenNRE format, with each line containing a JSON object with text, entity positions, and relation labels.

Sources: [example/train_supervised_bert.py:80-89]()

### Data Processing Workflow

```mermaid
sequenceDiagram
    participant File as "Dataset File"
    participant Loader as "SentenceREDataLoader"
    participant Dataset as "SentenceREDataset"
    participant Encoder as "SentenceEncoder"
    participant Model as "Relation Model"
    
    File->>Dataset: Load JSON data
    Dataset->>Loader: Create batches
    Loader->>Encoder: Process text/entities
    Encoder->>Encoder: Tokenize
    Encoder->>Encoder: Generate embeddings
    Encoder->>Model: Forward pass
    Model->>Model: Predict relations
```

Sources: [example/train_supervised_bert.py:95-114](), [example/train_supervised_cnn.py:90-126]()

## Common Parameters for Training Scripts

The following table lists common parameters used in OpenNRE training scripts:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `--dataset` | Dataset to use | `none` | `wiki80`, `semeval`, `tacred` |
| `--encoder` | Type of encoder | `cnn` | `cnn`, `pcnn` |
| `--pretrain_path` | Pre-trained model path | `bert-base-uncased` | `bert-base-uncased` |
| `--batch_size` | Batch size for training | `64` for BERT, `160` for CNN | `32`, `64`, `160` |
| `--lr` | Learning rate | `2e-5` for BERT, `0.1` for CNN | `1e-5`, `1e-4`, `0.01` |
| `--max_epoch` | Maximum training epochs | `3` for BERT, `100` for CNN | `3`, `10`, `100` |
| `--max_length` | Maximum sequence length | `128` | `64`, `128`, `256` |
| `--weight_decay` | Weight decay for regularization | `1e-5` | `1e-6`, `1e-5`, `1e-4` |
| `--seed` | Random seed | `42` | any integer |
| `--metric` | Evaluation metric | `micro_f1` | `micro_f1`, `auc`, `acc` |

Sources: [example/train_supervised_bert.py:20-58](), [example/train_supervised_cnn.py:19-54](), [README.md:130-140]()

---

# Page: Training Examples

# Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/test_multilabel_bert.py](example/test_multilabel_bert.py)
- [example/test_multilabel_cnn.py](example/test_multilabel_cnn.py)
- [example/train_bag_bert.py](example/train_bag_bert.py)
- [example/train_bag_cnn.py](example/train_bag_cnn.py)
- [example/train_supervised_bert.py](example/train_supervised_bert.py)
- [example/train_supervised_cnn.py](example/train_supervised_cnn.py)
- [opennre/encoder/pcnn_encoder.py](opennre/encoder/pcnn_encoder.py)
- [opennre/framework/multi_label_sentence_re.py](opennre/framework/multi_label_sentence_re.py)

</details>



This page provides a comprehensive guide to training relation extraction models using the OpenNRE framework. It covers the various training script examples included in the repository, explaining how to train models using different encoders, architectures, and supervision paradigms. For information about making predictions with trained models, see [Inference Examples](#7.2).

## Overview of Training in OpenNRE

The OpenNRE framework supports several training paradigms for relation extraction:

1. **Supervised Sentence-Level Training**: Training on labeled sentences with a single relation per sentence
2. **Distant Supervision (Bag-Level) Training**: Training on bags of sentences for each entity pair
3. **Multi-Label Training**: Training on sentences with potentially multiple relations

Each paradigm has examples using different encoders (BERT, CNN, PCNN) and model architectures.

### Generic Training Flow

```mermaid
flowchart TD
    A["Parse Command Line Arguments"] --> B["Initialize Environment"]
    B --> C["Download Data (if needed)"]
    C --> D["Load Relation Mapping"]
    D --> E["Create Sentence Encoder"]
    E --> F["Build RE Model"]
    F --> G["Initialize Training Framework"]
    G --> H["Train Model"]
    H --> I["Evaluate on Test Set"]
    I --> J["Output Performance Metrics"]
```

Sources: [example/train_supervised_bert.py:20-143](), [example/train_bag_cnn.py:17-180]()

## Sentence-Level Training

Sentence-level relation extraction treats each sentence as an independent instance with a single relation label. OpenNRE provides examples for training BERT-based and CNN-based sentence-level models.

### BERT-based Sentence-Level Training

The `train_supervised_bert.py` script demonstrates how to train a BERT-based model for supervised sentence-level relation extraction.

```mermaid
graph TD
    subgraph "Components"
        sentEncoder["BERTEncoder or BERTEntityEncoder 
        (sentence_encoder)"]
        model["SoftmaxNN Model"]
        framework["SentenceRE Framework"]
    end
    
    subgraph "Data Flow"
        args["Command Line Arguments"] --> sentEncoder
        args --> model
        args --> framework
        sentEncoder --> model
        model --> framework
        framework -->|train_model| trained["Trained Model"]
        trained -->|eval_model| results["Evaluation Results"]
    end

    subgraph "Key Parameters"
        pooler["--pooler: cls/entity"]
        dataset["--dataset: semeval/wiki80/tacred"]
        pretrain["--pretrain_path: bert-base-uncased"]
        batchSize["--batch_size: 64"]
        lr["--lr: 2e-5"]
    end

    pooler --> sentEncoder
    pretrain --> sentEncoder
    dataset --> framework
    batchSize --> framework
    lr --> framework
```

Sources: [example/train_supervised_bert.py:98-114](), [example/train_supervised_bert.py:117-127](), [example/train_supervised_bert.py:130-135]()

#### Key Features:

- **Encoder Options**: 
  - `--pooler cls`: Uses BERT's [CLS] token representation
  - `--pooler entity`: Uses entity-aware representation (recommended)
- **Datasets**: Supports SemEval, Wiki80, and TACRED datasets
- **Evaluation Metrics**: Micro F1 score or accuracy depending on the dataset

Usage example:

```
python example/train_supervised_bert.py \
  --dataset wiki80 \
  --pretrain_path bert-base-uncased \
  --pooler entity \
  --batch_size 64 \
  --max_epoch 3
```

Sources: [example/train_supervised_bert.py:20-30](), [example/train_supervised_bert.py:32-44](), [example/train_supervised_bert.py:46-54]()

### CNN-based Sentence-Level Training

The `train_supervised_cnn.py` script demonstrates training with CNN or PCNN encoders for sentence-level relation extraction.

```mermaid
graph TD
    subgraph "Components"
        wordEmbedding["Word Embeddings (GloVe)"]
        sentEncoder["CNNEncoder or PCNNEncoder"]
        model["SoftmaxNN Model"]
        framework["SentenceRE Framework"]
    end
    
    subgraph "Data Flow"
        args["Command Line Arguments"] --> sentEncoder
        wordEmbedding --> sentEncoder
        args --> model
        args --> framework
        sentEncoder --> model
        model --> framework
        framework -->|train_model| trained["Trained Model"]
        trained -->|eval_model| results["Evaluation Results"]
    end

    subgraph "Key Parameters"
        encoder["--encoder: cnn/pcnn"]
        dataset["--dataset: semeval/wiki80/tacred"]
        batchSize["--batch_size: 160"]
        lr["--lr: 0.1"]
    end

    encoder --> sentEncoder
    dataset --> framework
    batchSize --> framework
    lr --> framework
```

Sources: [example/train_supervised_cnn.py:90-123](), [example/train_supervised_cnn.py:126](), [example/train_supervised_cnn.py:129-141]()

#### Key Features:

- **Encoder Options**:
  - `--encoder cnn`: Standard CNN encoder
  - `--encoder pcnn`: Piecewise CNN encoder (splits sentence by entity positions)
- **Pretrained Embeddings**: Automatically downloads and uses GloVe embeddings
- **Optimization**: Uses SGD with higher learning rate (0.1 by default)

Usage example:

```
python example/train_supervised_cnn.py \
  --dataset semeval \
  --encoder pcnn \
  --batch_size 160 \
  --max_epoch 100
```

Sources: [example/train_supervised_cnn.py:20-24](), [example/train_supervised_cnn.py:26-38](), [example/train_supervised_cnn.py:40-50]()

## Bag-Level Training (Distant Supervision)

Bag-level training handles multiple sentences (a "bag") that share the same entity pair. This approach is typically used for distantly supervised datasets where relation labels are available at the entity-pair level rather than the sentence level.

### BERT-based Bag-Level Training

The `train_bag_bert.py` script demonstrates training BERT-based models for bag-level relation extraction.

```mermaid
graph TD
    subgraph "Components"
        sentEncoder["BERTEncoder or BERTEntityEncoder"]
        model["BagAttention/BagAverage/BagOne"]
        framework["BagRE Framework"]
    end
    
    subgraph "Data Flow"
        args["Command Line Arguments"] --> sentEncoder
        args --> model
        args --> framework
        sentEncoder --> model
        model --> framework
        framework -->|train_model| trained["Trained Model"]
        trained -->|eval_model| results["PR Curve & Metrics"]
    end

    subgraph "Key Parameters"
        pooler["--pooler: cls/entity"]
        aggr["--aggr: one/att/avg"]
        dataset["--dataset: wiki_distant/nyt10"]
        bagSize["--bag_size: 0 (variable) or N (fixed)"]
        pretrain["--pretrain_path: bert-base-uncased"]
    end

    pooler --> sentEncoder
    pretrain --> sentEncoder
    aggr --> model
    dataset --> framework
    bagSize --> framework
```

Sources: [example/train_bag_bert.py:101-112](), [example/train_bag_bert.py:118-123](), [example/train_bag_bert.py:128-139]()

#### Key Features:

- **Bag Aggregation Options**:
  - `--aggr att`: Attention-based bag aggregation (default, recommended)
  - `--aggr avg`: Average of sentence representations
  - `--aggr one`: Selects one sentence from the bag
- **Datasets**: Supports distantly-supervised datasets like NYT10 and Wiki-Distant
- **Evaluation Metrics**: AUC, precision@N, max F1 scores
- **Bag Size**: Can use variable-sized bags or fix bag size with `--bag_size`

Usage example:

```
python example/train_bag_bert.py \
  --dataset nyt10 \
  --pretrain_path bert-base-uncased \
  --pooler entity \
  --aggr att \
  --bag_size 4
```

Sources: [example/train_bag_bert.py:18-30](), [example/train_bag_bert.py:32-43](), [example/train_bag_bert.py:46-47](), [example/train_bag_bert.py:60]()

### CNN/PCNN-based Bag-Level Training

The `train_bag_cnn.py` script demonstrates training CNN or PCNN models for bag-level relation extraction.

```mermaid
graph TD
    subgraph "Components"
        wordEmbedding["Word Embeddings (GloVe)"]
        sentEncoder["CNNEncoder or PCNNEncoder"]
        model["BagAttention/BagAverage/BagOne"]
        framework["BagRE Framework"]
    end
    
    subgraph "Data Flow"
        args["Command Line Arguments"] --> sentEncoder
        wordEmbedding --> sentEncoder
        args --> model
        args --> framework
        sentEncoder --> model
        model --> framework
        framework -->|train_model| trained["Trained Model"]
        trained -->|eval_model| results["PR Curve & Metrics"]
    end

    subgraph "Key Parameters"
        encoder["--encoder: cnn/pcnn"]
        aggr["--aggr: one/att/avg"]
        dataset["--dataset: wiki_distant/nyt10"]
        bagSize["--bag_size: 0 (variable) or N (fixed)"]
        optim["--optim: sgd"]
    end

    encoder --> sentEncoder
    aggr --> model
    dataset --> framework
    bagSize --> framework
    optim --> framework
```

Sources: [example/train_bag_cnn.py:104-129](), [example/train_bag_cnn.py:135-141](), [example/train_bag_cnn.py:145-156]()

#### Key Features:

- **Encoder Options**:
  - PCNN (Piecewise CNN) is particularly effective for bag-level RE
  - Enhanced with position embeddings for entity awareness
- **Special Tokenization**: PCNN encoder has specialized tokenization that captures entity positions using masks (see [opennre/encoder/pcnn_encoder.py:154-172]())
- **Hyperparameters**: Higher batch size (160), learning rate (0.1) than BERT models
- **Training Epochs**: Typically requires more epochs (default: 100)

Usage example:

```
python example/train_bag_cnn.py \
  --dataset nyt10 \
  --encoder pcnn \
  --aggr att \
  --batch_size 160 \
  --max_epoch 100
```

Sources: [example/train_bag_cnn.py:18-21](), [example/train_bag_cnn.py:26-37](), [example/train_bag_cnn.py:40-41](), [example/train_bag_cnn.py:62-63]()

## Multi-Label Relation Extraction Training

Multi-label relation extraction handles cases where a single sentence may express multiple relations between entities. OpenNRE provides examples for both BERT and CNN-based multi-label training.

### Multi-Label Framework Architecture

```mermaid
graph TD
    subgraph "MultiLabelSentenceRE Framework"
        dataLoader["MultiLabelSentenceRELoader"]
        criterion["BCEWithLogitsLoss"]
        optimizer["SGD/Adam/AdamW"]
        scheduler["Linear Warmup Scheduler (optional)"]
        train["train_model()"]
        eval["eval_model()"]
    end
    
    subgraph "Components"
        sentEncoder["Sentence Encoder (BERT/CNN/PCNN)"]
        model["SoftmaxNN Model (modified)"]
    end
    
    subgraph "Data Flow"
        dataLoader --> train
        criterion --> train
        optimizer --> train
        scheduler --> train
        
        model --> train
        train --> |"Updates"| model
        model --> eval
        eval --> metrics["Precision/Recall/F1"]
    end
    
    sentEncoder --> model
```

Sources: [opennre/framework/multi_label_sentence_re.py:11-49](), [opennre/framework/multi_label_sentence_re.py:97-148](), [opennre/framework/multi_label_sentence_re.py:150-171]()

#### Implementation Details:

- Uses `BCEWithLogitsLoss` instead of `CrossEntropyLoss` to support multiple positive labels
- Converts labels to one-hot vectors for multi-label training
- Special evaluation logic for multi-label metrics
- Supports same encoders and models as regular sentence-level training

Usage examples can be found in `test_multilabel_bert.py` and `test_multilabel_cnn.py`:

```
python example/test_multilabel_bert.py \
  --dataset tacred \
  --pretrain_path bert-base-uncased \
  --pooler entity
```

```
python example/test_multilabel_cnn.py \
  --dataset tacred \
  --encoder pcnn
```

Sources: [example/test_multilabel_bert.py:117-127](), [example/test_multilabel_cnn.py:116-126]()

## Custom Training Scenarios

### Using Your Own Datasets

All training scripts support using custom datasets by specifying file paths:

```
python example/train_supervised_bert.py \
  --train_file /path/to/train.txt \
  --val_file /path/to/val.txt \
  --test_file /path/to/test.txt \
  --rel2id_file /path/to/rel2id.json
```

The data files should follow OpenNRE's JSON format with the following structure:

```json
{
  "text": "Bill Gates is the founder of Microsoft.",
  "h": {"id": "Q5284", "name": "Bill Gates", "pos": [0, 10]},
  "t": {"id": "Q2283", "name": "Microsoft", "pos": [27, 36]},
  "relation": "founder"
}
```

Sources: [example/train_supervised_bert.py:32-44](), [example/train_bag_bert.py:32-43](), [example/train_supervised_cnn.py:26-38](), [example/train_bag_cnn.py:26-37]()

### Training with Different Metrics

You can specify different evaluation metrics for selecting the best checkpoint:

- For supervised training: `--metric micro_f1` or `--metric acc`
- For bag-level training: `--metric auc` or `--metric micro_f1`

The metrics affect which model checkpoint is saved during training.

Sources: [example/train_supervised_bert.py:33-34](), [example/train_bag_bert.py:32-33](), [example/train_supervised_cnn.py:27-28](), [example/train_bag_cnn.py:26-27]()

### Hyperparameter Tuning

Each training script provides hyperparameter arguments that can be adjusted:

| Parameter | Description | BERT Default | CNN Default |
|-----------|-------------|--------------|------------|
| `--batch_size` | Batch size for training | 64 | 160 |
| `--lr` | Learning rate | 2e-5 | 0.1 |
| `--max_length` | Maximum sequence length | 128 | 128 |
| `--max_epoch` | Maximum training epochs | 3 | 100 |
| `--weight_decay` | Weight decay for regularization | N/A | 1e-5 |
| `--seed` | Random seed for reproducibility | 42 | 42 |

For models with specific hyperparameters:
- Bag models: `--bag_size`, `--aggr`
- CNN models: `--kernel_size`, `--hidden_size` (in encoder initialization)
- BERT models: `--pooler`, `--pretrain_path`

Sources: [example/train_supervised_bert.py:46-54](), [example/train_bag_bert.py:49-57](), [example/train_supervised_cnn.py:40-50](), [example/train_bag_cnn.py:44-55]()

---

# Page: Inference Examples

# Inference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [opennre/__init__.py](opennre/__init__.py)
- [opennre/pretrain.py](opennre/pretrain.py)
- [requirements.txt](requirements.txt)
- [tests/test_inference.py](tests/test_inference.py)

</details>



This page demonstrates how to use OpenNRE's pre-trained models to perform relation extraction inference on text data. For information about training your own models, see [Training Examples](#7.1).

## 1. Basic Inference Overview

Inference in OpenNRE refers to the process of using trained models to predict the relationship between two entities in a text. The framework provides several pre-trained models that can be directly used without further training.

### Inference Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant OpenNRE
    participant Model as "SoftmaxNN Model"
    participant Encoder as "Sentence Encoder"
    
    User->>OpenNRE: Import library
    User->>OpenNRE: get_model('model_name')
    OpenNRE->>OpenNRE: Download model if needed
    OpenNRE->>Model: Load model weights
    OpenNRE->>User: Return model
    
    User->>Model: model.infer(input_data)
    Model->>Encoder: tokenize(input_data)
    Encoder->>Model: Return tokenized data
    Model->>Encoder: encode text and entity positions
    Encoder->>Model: Return encoded representation
    Model->>Model: Predict relation
    Model->>User: Return (relation, confidence)
```

Sources: [README.md:92-115](), [opennre/pretrain.py:126-178]()

## 2. Loading Pre-trained Models

OpenNRE provides a simple API to load pre-trained models. The first time you request a model, it will be automatically downloaded along with its dependencies.

```python
import opennre
model = opennre.get_model('wiki80_cnn_softmax')
```

### Pre-trained Model Loading Process

```mermaid
graph TD
    A["User Code"] -->|"opennre.get_model()"| B["check_root()"]
    B -->|"Create if needed"| C[".opennre directory"]
    A -->|"Model Name"| D["download_pretrain()"]
    D -->|"If not exists"| E["Download checkpoint"]
    A -->|"Model Name"| F["download resources"]
    F -->|"glove/bert/datasets"| G["Download dependencies"]
    A -->|"Model Name"| H["Initialize model"]
    H -->|"Create encoder"| I["sentence_encoder"]
    H -->|"Create model"| J["SoftmaxNN"]
    H -->|"Load state_dict"| K["Load weights"]
    K --> L["Return model"]
```

Sources: [opennre/pretrain.py:96-178](), [opennre/__init__.py:5]()

## 3. Available Pre-trained Models

OpenNRE includes several pre-trained models that can be used for inference:

| Model Name | Encoder Type | Dataset | Description |
|------------|--------------|---------|-------------|
| wiki80_cnn_softmax | CNNEncoder | Wiki80 | CNN-based model with softmax classifier |
| wiki80_bert_softmax | BERTEncoder | Wiki80 | BERT-based model with softmax classifier |
| wiki80_bertentity_softmax | BERTEntityEncoder | Wiki80 | BERT-based model that emphasizes entity representation |
| tacred_bert_softmax | BERTEncoder | TACRED | BERT-based model trained on TACRED dataset |
| tacred_bertentity_softmax | BERTEntityEncoder | TACRED | BERT-based model with entity emphasis for TACRED |

Sources: [README.md:116-123](), [opennre/pretrain.py:129-176]()

## 4. Basic Inference Example

Here's a simple example of performing inference with a pre-trained model:

```python
import opennre

# Load a pre-trained model
model = opennre.get_model('wiki80_cnn_softmax')

# Prepare input data with text and entity positions
input_data = {
    'text': 'He was the son of Máel Dúin mac Máele Fithrich, and grandson of the high king Áed Uaridnach (died 612).',
    'h': {'pos': (18, 46)},  # Head entity position (start, end)
    't': {'pos': (78, 91)}   # Tail entity position (start, end)
}

# Perform inference
relation, confidence = model.infer(input_data)
print(relation, confidence)
# Output: ('father', 0.5108704566955566)
```

The input format requires:
- `text`: The sentence containing the entities
- `h`: Head entity with position specified as `(start_idx, end_idx)`
- `t`: Tail entity with position specified as `(start_idx, end_idx)`

Sources: [README.md:92-107](), [tests/test_inference.py:6-11]()

## 5. GPU Acceleration

For faster inference, especially with BERT-based models, you can move the model to GPU:

```python
# Load model
model = opennre.get_model('wiki80_bert_softmax')

# Move to GPU
model = model.cuda()

# Now inference will run on the GPU
relation, confidence = model.infer(input_data)
```

Sources: [README.md:111-115]()

## 6. Inference with Different Model Architectures

### 6.1 CNN-based Models

```mermaid
graph TD
    A["Input Text + Entity Positions"] -->|"tokenize()"| B["Token IDs"]
    B -->|"word_embedding"| C["Word Embeddings"]
    B -->|"pos1/pos2_embedding"| D["Position Embeddings"]
    C --> E["CNNEncoder"]
    D --> E
    E -->|"conv + pooling"| F["Sentence Representation"]
    F -->|"SoftmaxNN.forward()"| G["Relation Logits"]
    G -->|"softmax"| H["Relation Probabilities"]
    H -->|"argmax + mapping"| I["Predicted Relation"]
```

Sources: [opennre/pretrain.py:129-148]()

### 6.2 BERT-based Models

```mermaid
graph TD
    A["Input Text + Entity Positions"] -->|"BERTEncoder.tokenize()"| B["BERT Tokens + Attention Mask"]
    B -->|"BERT Model"| C["Contextualized Representations"]
    C -->|"[CLS] token or pooling"| D["Sentence Representation"]
    D -->|"SoftmaxNN.forward()"| E["Relation Logits"]
    E -->|"softmax"| F["Relation Probabilities"] 
    F -->|"argmax + mapping"| G["Predicted Relation"]
```

Sources: [opennre/pretrain.py:149-162]()

### 6.3 Entity-Enhanced BERT Models

```mermaid
graph TD
    A["Input Text + Entity Positions"] -->|"BERTEntityEncoder.tokenize()"| B["BERT Tokens + Entity Markers"]
    B -->|"BERT Model"| C["Contextualized Representations"]
    C -->|"Extract Entity Representations"| D["Entity-aware Representation"]
    D -->|"SoftmaxNN.forward()"| E["Relation Logits"]
    E -->|"softmax"| F["Relation Probabilities"]
    F -->|"argmax + mapping"| G["Predicted Relation"]
```

Sources: [opennre/pretrain.py:149-162]()

## 7. Practical Examples

### 7.1 Basic Example with CNN Model

```python
import opennre

model = opennre.get_model('wiki80_cnn_softmax')
result = model.infer({
    'text': 'Barack Obama was born in Hawaii.',
    'h': {'pos': (0, 12)},  # Barack Obama
    't': {'pos': (22, 28)}   # Hawaii
})
print(f"Relation: {result[0]}, Confidence: {result[1]}")
# Expected output: Relation: place_of_birth, Confidence: ~0.78
```

### 7.2 Example with BERT Model

```python
import opennre

model = opennre.get_model('wiki80_bert_softmax')
result = model.infer({
    'text': 'Bill Gates founded Microsoft in 1975.',
    'h': {'pos': (0, 10)},  # Bill Gates
    't': {'pos': (19, 28)}   # Microsoft
})
print(f"Relation: {result[0]}, Confidence: {result[1]}")
# Expected output: Relation: founder, Confidence: ~0.89
```

### 7.3 Processing Multiple Sentences

```python
import opennre

model = opennre.get_model('wiki80_bertentity_softmax')
sentences = [
    {
        'text': 'Albert Einstein developed the theory of relativity.',
        'h': {'pos': (0, 15)},  # Albert Einstein
        't': {'pos': (30, 49)}   # theory of relativity
    },
    {
        'text': 'Marie Curie discovered radium and polonium.',
        'h': {'pos': (0, 11)},  # Marie Curie
        't': {'pos': (22, 28)}   # radium
    }
]

for sentence in sentences:
    relation, confidence = model.infer(sentence)
    head_entity = sentence['text'][sentence['h']['pos'][0]:sentence['h']['pos'][1]]
    tail_entity = sentence['text'][sentence['t']['pos'][0]:sentence['t']['pos'][1]]
    print(f"{head_entity} -> {relation} -> {tail_entity} (Confidence: {confidence:.4f})")
```

Sources: [README.md:92-115](), [tests/test_inference.py:6-11]()

## 8. Best Practices and Performance Considerations

### 8.1 Model Selection Guidelines

- **CNN-based models** (e.g., `wiki80_cnn_softmax`):
  - Faster inference speed
  - Lower memory requirements
  - Suitable for resource-constrained environments

- **BERT-based models** (e.g., `wiki80_bert_softmax`):
  - Higher accuracy
  - More computationally expensive
  - Better for complex language understanding

- **Entity-enhanced models** (e.g., `wiki80_bertentity_softmax`):
  - Best accuracy for entity-centered tasks
  - Most computationally intensive
  - Recommended for production-quality results

### 8.2 Performance Optimization

```mermaid
graph TD
    A["Choose Model"] -->|"Higher Accuracy"| B["BERT Models"]
    A -->|"Faster Inference"| C["CNN Models"]
    B --> D["wiki80_bert_softmax"]
    B --> E["wiki80_bertentity_softmax"]
    C --> F["wiki80_cnn_softmax"]
    D --> G["Performance Considerations"]
    E --> G
    F --> G
    G --> H["GPU Acceleration"]
    G --> I["Model Preloading"]
    G --> J["Batch Processing"]
    H --> K["Production Deployment"]
    I --> K
    J --> K
```

### 8.3 Troubleshooting Common Issues

1. **Model download failures**: Check your internet connection and firewall settings
2. **CUDA out of memory**: Reduce batch size or switch to a smaller model
3. **Incorrect entity positions**: Ensure positions are character-level indices (not token-level)
4. **Low confidence scores**: Try a different model or consider fine-tuning on domain-specific data

Sources: [README.md:92-123](), [opennre/pretrain.py:96-98]()

## 9. Conclusion

This page has demonstrated how to use OpenNRE's pre-trained models for relation extraction inference. We've covered loading models, basic and advanced inference examples, working with different model architectures, and performance considerations. The inference functionality in OpenNRE provides a straightforward way to extract structured relationships from unstructured text.