<!-- source: DeepWiki mcp.deepwiki.com · repo RUCAIBox/RecBole · page 3 Model Module · fetched 2026-11-13 -->

# Model Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/recbole/recbole.model.general_recommender.asymknn.rst](docs/source/recbole/recbole.model.general_recommender.asymknn.rst)
- [docs/source/recbole/recbole.model.general_recommender.rst](docs/source/recbole/recbole.model.general_recommender.rst)
- [docs/source/user_guide/model/general/asymknn.rst](docs/source/user_guide/model/general/asymknn.rst)
- [recbole/data/dataset/customized_dataset.py](recbole/data/dataset/customized_dataset.py)
- [recbole/data/dataset/kg_seq_dataset.py](recbole/data/dataset/kg_seq_dataset.py)
- [recbole/model/abstract_recommender.py](recbole/model/abstract_recommender.py)
- [recbole/model/context_aware_recommender/autoint.py](recbole/model/context_aware_recommender/autoint.py)
- [recbole/model/context_aware_recommender/dcn.py](recbole/model/context_aware_recommender/dcn.py)
- [recbole/model/context_aware_recommender/xdeepfm.py](recbole/model/context_aware_recommender/xdeepfm.py)
- [recbole/model/general_recommender/__init__.py](recbole/model/general_recommender/__init__.py)
- [recbole/model/general_recommender/diffrec.py](recbole/model/general_recommender/diffrec.py)
- [recbole/model/general_recommender/enmf.py](recbole/model/general_recommender/enmf.py)
- [recbole/model/general_recommender/ldiffrec.py](recbole/model/general_recommender/ldiffrec.py)
- [recbole/model/layers.py](recbole/model/layers.py)
- [recbole/model/sequential_recommender/dien.py](recbole/model/sequential_recommender/dien.py)
- [recbole/model/sequential_recommender/din.py](recbole/model/sequential_recommender/din.py)
- [recbole/properties/model/AsymKNN.yaml](recbole/properties/model/AsymKNN.yaml)
- [recbole/properties/model/DIEN.yaml](recbole/properties/model/DIEN.yaml)
- [recbole/properties/model/ENMF.yaml](recbole/properties/model/ENMF.yaml)

</details>



The Model Module is the core component of RecBole that implements various recommendation algorithms. It provides a foundation for developing, training, and evaluating recommendation models through a unified, extensible interface.

## Overview

The Model Module abstracts recommendation algorithms into a hierarchical class structure, allowing for easy extension and comparison. It includes four main categories of recommendation models: General, Sequential, Context-aware, and Knowledge-based recommenders, each designed for specific recommendation scenarios.

```mermaid
classDiagram
    class AbstractRecommender {
        +calculate_loss(interaction)
        +predict(interaction)
        +full_sort_predict(interaction)
    }
    
    AbstractRecommender <|-- GeneralRecommender
    AbstractRecommender <|-- SequentialRecommender
    AbstractRecommender <|-- KnowledgeRecommender
    AbstractRecommender <|-- ContextRecommender
    
    class GeneralRecommender {
        +type: ModelType.GENERAL
        +USER_ID: str
        +ITEM_ID: str
        +n_users: int
        +n_items: int
    }
    
    class SequentialRecommender {
        +type: ModelType.SEQUENTIAL
        +ITEM_SEQ: str
        +ITEM_SEQ_LEN: str
        +gather_indexes(output, gather_index)
        +get_attention_mask(item_seq, bidirectional)
    }
    
    class KnowledgeRecommender {
        +type: ModelType.KNOWLEDGE
        +ENTITY_ID: str
        +RELATION_ID: str
        +n_entities: int
        +n_relations: int
    }
    
    class ContextRecommender {
        +type: ModelType.CONTEXT
        +input_type: InputType.POINTWISE
        +embed_float_fields(float_fields)
        +embed_token_fields(token_fields)
        +embed_token_seq_fields(token_seq_fields)
    }
```

Sources: [recbole/model/abstract_recommender.py:25-88](), [recbole/model/abstract_recommender.py:91-110](), [recbole/model/abstract_recommender.py:146-184](), [recbole/model/abstract_recommender.py:187-212](), [recbole/model/abstract_recommender.py:215-614]()

## Abstract Recommender Classes

The foundation of the Model Module is a set of abstract base classes that define common interfaces and functionality for all recommendation models.

### AbstractRecommender

`AbstractRecommender` is the base class for all recommendation models in RecBole. It provides the fundamental interface that all models must implement:

- `calculate_loss(interaction)`: Calculates the training loss for a batch of data
- `predict(interaction)`: Predicts scores for given user-item pairs
- `full_sort_predict(interaction)`: Predicts scores between users and all candidate items

These methods establish a standardized way to train models and generate recommendations, regardless of the specific algorithm implementation.

Sources: [recbole/model/abstract_recommender.py:25-88]()

### Specialized Abstract Recommenders

Four specialized abstract classes extend `AbstractRecommender`, each tailored for a specific type of recommendation approach:

1. **GeneralRecommender**: For models that focus on general user-item interactions without considering sequence or context.
   
2. **SequentialRecommender**: For models that capture user behavior sequences and temporal patterns.
   
3. **KnowledgeRecommender**: For models that incorporate knowledge graphs and external information.
   
4. **ContextRecommender**: For models that utilize contextual features beyond simple user-item interactions.

Each abstract class provides specific functionality and data handling relevant to its recommendation paradigm.

Sources: [recbole/model/abstract_recommender.py:91-110](), [recbole/model/abstract_recommender.py:146-184](), [recbole/model/abstract_recommender.py:187-212](), [recbole/model/abstract_recommender.py:215-614]()

## Model Types

### General Recommenders

General recommenders focus on modeling user-item interactions without sequential or contextual information. They include classic collaborative filtering methods, matrix factorization approaches, and neural network-based models.

Examples include:
- BPR (Bayesian Personalized Ranking)
- EASE (Embarrassingly Shallow Autoencoders)
- LightGCN (Light Graph Convolutional Network)
- NeuMF (Neural Matrix Factorization)
- DiffRec (Diffusion Recommender Model)

```mermaid
flowchart TD
    GenRec["GeneralRecommender"] --> BPR["BPR"]
    GenRec --> EASE["EASE"]
    GenRec --> LightGCN["LightGCN"]
    GenRec --> NeuMF["NeuMF"]
    GenRec --> DiffRec["DiffRec"]
    GenRec --> LDiffRec["LDiffRec"]
    GenRec --> NGCF["NGCF"]
    GenRec --> ItemKNN["ItemKNN"]
    GenRec --> RecVAE["RecVAE"]
    
    DiffRec --> LDiffRec["LDiffRec"]
    
    subgraph AutoEncoder["AutoEncoder Models"]
        RecVAE
    end
    
    subgraph Graph["Graph-based Models"]
        LightGCN
        NGCF
    end
    
    subgraph Diffusion["Diffusion Models"]
        DiffRec
        LDiffRec
    end
    
    subgraph KNN["KNN Models"]
        ItemKNN
    end
```

Sources: [recbole/model/general_recommender/__init__.py:1-34](), [recbole/model/general_recommender/diffrec.py:83-146](), [recbole/model/general_recommender/ldiffrec.py:200-345]()

### Sequential Recommenders

Sequential recommenders model temporal dynamics and sequential patterns in user behavior. They typically use recurrent neural networks, attention mechanisms, or transformer architectures.

Examples include:
- BERT4Rec (BERT for Sequential Recommendation)
- SASRec (Self-Attention based Sequential Recommendation)
- GRU4Rec (GRU for Sequential Recommendation)
- DIN (Deep Interest Network)
- DIEN (Deep Interest Evolution Network)

Sequential recommenders often employ advanced neural architectures to capture temporal dependencies and evolution of user interests over time.

Sources: [recbole/model/sequential_recommender/din.py:32-172](), [recbole/model/sequential_recommender/dien.py:39-504]()

### Context-aware Recommenders

Context-aware recommenders leverage additional contextual features beyond simple user-item interactions. They often employ feature interaction techniques to model complex relationships between various features.

Examples include:
- FM (Factorization Machines)
- DeepFM (Deep Factorization Machines)
- xDeepFM (eXtreme Deep Factorization Machines)
- AutoInt (Automatic Feature Interaction)
- DCN (Deep & Cross Network)

```mermaid
flowchart TD
    Context["ContextRecommender"] --> FM["FM"]
    Context --> DeepFM["DeepFM"]
    Context --> xDeepFM["xDeepFM"]
    Context --> AutoInt["AutoInt"]
    Context --> DCN["DCN"]
    
    subgraph FeatureInteraction["Feature Interaction Models"]
        FM
        DeepFM
        xDeepFM
        DCN
        AutoInt
    end
```

Sources: [recbole/model/context_aware_recommender/xdeepfm.py:31-205](), [recbole/model/context_aware_recommender/dcn.py:30-136](), [recbole/model/context_aware_recommender/autoint.py:24-120]()

### Knowledge-based Recommenders

Knowledge-based recommenders incorporate knowledge graphs and external information into the recommendation process. They leverage entity and relation embeddings to enhance recommendation quality.

Examples include:
- KGAT (Knowledge Graph Attention Network)
- KGNNLS (Knowledge Graph Neural Network)
- RippleNet (Propagating User Preferences on Knowledge Graph)
- KGCN (Knowledge Graph Convolutional Network)

Sources: [recbole/model/abstract_recommender.py:187-212]()

## Neural Network Layers

The Model Module includes a rich collection of neural network layers specifically designed for recommendation tasks. These layers serve as building blocks for constructing complex recommendation models.

```mermaid
graph TD
    Layers["Neural Network Layers"] --> Basic["Basic Layers"]
    Layers --> Attention["Attention Mechanisms"]
    Layers --> Interaction["Feature Interaction Layers"]
    Layers --> Transformer["Transformer Components"]
    
    Basic --> MLPLayers["MLPLayers"]
    Basic --> FMEmbedding["FMEmbedding"]
    Basic --> FLEmbedding["FLEmbedding"]
    Basic --> BaseFactorizationMachine["BaseFactorizationMachine"]
    
    Attention --> MultiHeadAttention["MultiHeadAttention"]
    Attention --> SequenceAttLayer["SequenceAttLayer"]
    Attention --> VanillaAttention["VanillaAttention"]
    
    Interaction --> BiGNNLayer["BiGNNLayer"]
    Interaction --> AttLayer["AttLayer"]
    
    Transformer --> TransformerLayer["TransformerLayer"]
    Transformer --> TransformerEncoder["TransformerEncoder"]
    Transformer --> FeedForward["FeedForward"]
    Transformer --> LightTransformerLayer["LightTransformerLayer"]
    Transformer --> LightTransformerEncoder["LightTransformerEncoder"]
```

### Basic Layers

- **MLPLayers**: Multi-layer perceptron with configurable activation functions, dropout, and batch normalization.
- **FMEmbedding**: Embedding for token fields in factorization machines.
- **FLEmbedding**: Embedding for float fields in factorization machines.
- **BaseFactorizationMachine**: Calculates factorization machine results over embeddings.

Sources: [recbole/model/layers.py:30-96](), [recbole/model/layers.py:134-157](), [recbole/model/layers.py:160-185](), [recbole/model/layers.py:188-212]()

### Attention Mechanisms

- **MultiHeadAttention**: Multi-head self-attention mechanism for transformer architectures.
- **SequenceAttLayer**: Attention layer specifically designed for sequence data.
- **VanillaAttention**: Simple attention mechanism using linear projections.

Sources: [recbole/model/layers.py:392-476](), [recbole/model/layers.py:294-361](), [recbole/model/layers.py:364-389]()

### Feature Interaction Layers

- **BiGNNLayer**: Bi-interaction graph neural network layer for modeling feature interactions.
- **InterestExtractorNetwork**: Extracts interest states from sequential user behaviors (used in DIEN).
- **InterestEvolvingLayer**: Models the evolution of user interests over time (used in DIEN).

Sources: [recbole/model/layers.py:215-240](), [recbole/model/sequential_recommender/dien.py:197-273](), [recbole/model/sequential_recommender/dien.py:276-390]()

### Transformer Components

- **TransformerLayer**: Transformer encoder layer combining multi-head attention and feed-forward networks.
- **TransformerEncoder**: Stack of transformer layers for sequence modeling.
- **LightTransformerLayer**: Lightweight version of transformer layer with optimizations.
- **LightTransformerEncoder**: Stack of lightweight transformer layers.

Sources: [recbole/model/layers.py:537-576](), [recbole/model/layers.py:579-637](), [recbole/model/layers.py:758-803](), [recbole/model/layers.py:806-866]()

## Implementation Example: DiffRec

To illustrate how models are implemented in RecBole, let's examine the DiffRec model, which uses diffusion processes for recommendation.

```mermaid
flowchart TD
    DiffRec["DiffRec"] --> GenRec["GeneralRecommender"]
    DiffRec --> AutoEncoder["AutoEncoderMixin"]
    
    DiffRec --> MLP["DNN (MLP)"]
    DiffRec --> Diffusion["Diffusion Process"]
    
    Diffusion --> Forward["Forward Diffusion"]
    Diffusion --> Reverse["Reverse Diffusion"]
    
    Forward --> q_sample["q_sample()"]
    Reverse --> p_sample["p_sample()"]
    Reverse --> p_mean_variance["p_mean_variance()"]
    
    subgraph Components
        MLP
        Diffusion
    end
    
    subgraph LDiffRec["LDiffRec (Extension)"]
        DiffRec --> LDiffRec
        LDiffRec --> VAE["Variational Autoencoder"]
        VAE --> Encoder["Encoder"]
        VAE --> Decoder["Decoder"]
    end
```

The DiffRec model:
1. Extends `GeneralRecommender` and `AutoEncoderMixin`
2. Implements diffusion processes (forward and reverse) for recommendation
3. Uses neural networks to model the diffusion process
4. Provides loss calculation and prediction methods

The LDiffRec model extends DiffRec by incorporating latent representations through a variational autoencoder architecture.

Sources: [recbole/model/general_recommender/diffrec.py:83-637](), [recbole/model/general_recommender/ldiffrec.py:200-345]()

## Integration with Other Modules

The Model Module integrates closely with other RecBole modules:

```mermaid
flowchart TD
    ModelModule["Model Module"] --> AbstractRecommender
    
    DataModule["Data Module"] --> ModelModule
    ModelModule --> TrainerModule["Trainer Module"]
    TrainerModule --> EvaluatorModule["Evaluator Module"]
    
    DataModule --> Dataset
    Dataset --> DataLoader
    DataLoader --> Interaction
    
    AbstractRecommender --> calculate_loss
    calculate_loss --> TrainerModule
    
    AbstractRecommender --> predict
    AbstractRecommender --> full_sort_predict
    predict --> EvaluatorModule
    full_sort_predict --> EvaluatorModule
```

- **Data Module**: Provides data (interactions, features) to models through standardized interfaces
- **Trainer Module**: Uses model's `calculate_loss()` method to perform training
- **Evaluator Module**: Uses model's prediction methods to evaluate performance

Sources: [recbole/model/abstract_recommender.py:25-88]()

## Model Extension

To create a new recommendation model in RecBole, you need to:

1. Inherit from the appropriate base class (GeneralRecommender, SequentialRecommender, etc.)
2. Implement required methods (`calculate_loss()`, `predict()`, `full_sort_predict()`)
3. Register your model by importing it in the appropriate `__init__.py` file

The modular design of the Model Module makes it easy to implement new recommendation algorithms while leveraging the existing infrastructure for data handling, training, and evaluation.

Sources: [recbole/model/abstract_recommender.py:25-88]()

---

