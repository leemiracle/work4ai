<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenNRE · page 3 Models · fetched 2026-11-19 -->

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

