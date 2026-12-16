<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/OpenKE · page 3 Knowledge Graph Embedding Models · fetched 2026-11-19 -->

# Knowledge Graph Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/train_analogy_WN18RR.py](examples/train_analogy_WN18RR.py)
- [examples/train_complex_WN18RR.py](examples/train_complex_WN18RR.py)
- [examples/train_distmult_WN18RR.py](examples/train_distmult_WN18RR.py)
- [examples/train_distmult_WN18RR_adv.py](examples/train_distmult_WN18RR_adv.py)
- [examples/train_rotate_WN18RR_adv.py](examples/train_rotate_WN18RR_adv.py)
- [examples/train_simple_WN18RR.py](examples/train_simple_WN18RR.py)
- [openke/module/model/HolE.py](openke/module/model/HolE.py)

</details>



This page provides a comprehensive overview of the knowledge graph embedding (KGE) models implemented in OpenKE. KGE models represent entities and relations in a knowledge graph as continuous vectors in low-dimensional space, enabling various tasks such as link prediction, entity classification, and knowledge graph completion. For information about training these models, see [Training and Evaluation](#4), and for details about the data loading system, see [Data System](#2).

## Introduction to Knowledge Graph Embedding

Knowledge graphs (KGs) store factual information as triplets in the form of (head entity, relation, tail entity), often denoted as (h, r, t). For example, (Barack Obama, presidentOf, United States) would be a triplet in a knowledge graph. Knowledge graph embedding projects these symbolic entities and relations into continuous vector spaces while preserving the structural information of the knowledge graph.

```mermaid
graph LR
    subgraph "Knowledge Graph"
        E1["Entity1"]
        E2["Entity2"]
        E3["Entity3"]
        E4["Entity4"]
        E1 -- "Relation1" --> E2
        E2 -- "Relation2" --> E3
        E1 -- "Relation3" --> E4
    end
    
    subgraph "Embedding Space"
        V1["Vector1"]
        V2["Vector2"]
        V3["Vector3"]
        V4["Vector4"]
        R1["Relation_Vector1"]
        R2["Relation_Vector2"]
        R3["Relation_Vector3"]
    end
    
    E1 -.-> V1
    E2 -.-> V2
    E3 -.-> V3
    E4 -.-> V4
```

Sources: [README.md:19-29]()

## Model Categories in OpenKE

OpenKE implements three main categories of knowledge graph embedding models:

```mermaid
graph TD
    subgraph "OpenKE Models"
        KGEModels["Knowledge Graph Embedding Models"]
        
        TransBased["Translation-based Models"]
        Bilinear["Bilinear Models"]
        ComplexSpace["Complex Space Models"]
        
        KGEModels --> TransBased
        KGEModels --> Bilinear
        KGEModels --> ComplexSpace
        
        TransBased --> TransE["TransE"]
        TransBased --> TransH["TransH"]
        TransBased --> TransR["TransR"]
        TransBased --> TransD["TransD"]
        
        Bilinear --> RESCAL["RESCAL"]
        Bilinear --> DistMult["DistMult"]
        Bilinear --> SimplE["SimplE"]
        Bilinear --> Analogy["Analogy"]
        
        ComplexSpace --> ComplEx["ComplEx"]
        ComplexSpace --> RotatE["RotatE"]
        ComplexSpace --> HolE["HolE"]
    end
```

Sources: [README.md:20-45]()

### 1. Translation-based Models

Translation-based models interpret relations as translations in the embedding space. For a valid triplet (h, r, t), these models try to ensure that h + r ≈ t.

#### TransE

TransE is the simplest translation model that embeds entities and relations in the same vector space. The scoring function is:

`f_r(h, t) = -||h + r - t||`

where h, r, and t are the embedding vectors for the head entity, relation, and tail entity respectively.

#### TransH

TransH projects entities onto relation-specific hyperplanes to better model complex relations (many-to-many, one-to-many, many-to-one). The scoring function is:

`f_r(h, t) = -||(h - w_r^T h w_r) + r - (t - w_r^T t w_r)||`

where w_r is the normal vector of the hyperplane.

#### TransR

TransR introduces separate spaces for entities and relations, with relation-specific projection matrices. The scoring function is:

`f_r(h, t) = -||M_r h + r - M_r t||`

where M_r is the projection matrix for relation r.

#### TransD

TransD simplifies TransR by using vectors instead of matrices for projection. The scoring function is:

`f_r(h, t) = -||(I + r_p h_p^T)h + r - (I + r_p t_p^T)t||`

where h_p, r_p, and t_p are projection vectors.

Sources: [README.md:20-29](), [README.md:32-35](), [README.md:39](), [README.md:43]()

### 2. Bilinear Models

Bilinear models use bilinear operations to model the interaction between entities through relations.

#### RESCAL

RESCAL uses a bilinear product between entity vectors with a relation-specific matrix. The scoring function is:

`f_r(h, t) = h^T M_r t`

where M_r is a matrix specific to relation r.

#### DistMult

DistMult is a simplified version of RESCAL where relation matrices are diagonal. The scoring function is:

`f_r(h, t) = h^T diag(r) t`

This simplification reduces the number of parameters but can only model symmetric relations.

```mermaid
graph LR
    subgraph "DistMult"
        H["Head Vector"]
        R["Relation Vector"]
        T["Tail Vector"]
        
        H --> ER["Element-wise Multiplication"]
        R --> ER
        T --> ER
        
        ER --> S["Sum"]
        S --> Score["Score"]
    end
```

Sources: [README.md:26](), [examples/train_distmult_WN18RR.py:24-28]()

#### SimplE

SimplE uses two embeddings for each entity and relation, considering both forward (h, r, t) and inverse (t, r^-1, h) relations. The scoring function is:

`f_r(h, t) = 0.5 * (h_1^T diag(r_1) t_2 + t_1^T diag(r_2) h_2)`

where h_1, h_2 are the two embeddings for head entity and t_1, t_2 are for tail entity.

Sources: [README.md:28](), [examples/train_simple_WN18RR.py:24-28]()

#### Analogy

Analogy combines the ideas of DistMult and ComplEx to handle analogical reasoning. It imposes constraints on the embedding matrices to model linear analogical relationships.

Sources: [README.md:26](), [examples/train_analogy_WN18RR.py:24-28]()

### 3. Complex Space Models

Complex space models use complex number embeddings to handle asymmetry in relations effectively.

#### ComplEx

ComplEx extends DistMult to the complex domain to handle asymmetrical relations. The scoring function is:

`f_r(h, t) = Re(h^T diag(r) t̄)`

where t̄ is the complex conjugate of t, and Re is the real part of a complex number.

```mermaid
graph TD
    subgraph "ComplEx"
        H["Head Vector (Complex)"]
        R["Relation Vector (Complex)"]
        T["Tail Vector (Complex)"]
        
        T --> Conj["Complex Conjugate"]
        
        H --> Mult["Complex Multiplication"]
        R --> Mult
        Conj --> Mult
        
        Mult --> Real["Real Part"]
        Real --> Score["Score"]
    end
```

Sources: [README.md:26](), [examples/train_complex_WN18RR.py:24-28]()

#### RotatE

RotatE defines relations as rotations in the complex plane, with entities as points in the complex space. The scoring function is:

`f_r(h, t) = -||h ○ r - t||`

where ○ represents Hadamard (element-wise) product in the complex space, effectively rotating h by r.

Sources: [README.md:29](), [examples/train_rotate_WN18RR_adv.py:24-30]()

#### HolE

HolE (Holographic Embeddings) uses circular correlation to model interactions between entities. The scoring function is:

`f_r(h, t) = r^T (h ⋆ t)`

where ⋆ represents circular correlation.

```mermaid
graph LR
    subgraph "HolE Model"
        H["Head Vector"]
        T["Tail Vector"]
        R["Relation Vector"]
        
        H --> FFT["Fast Fourier Transform"]
        T --> FFT2["Fast Fourier Transform"]
        
        FFT --> Conj["Complex Conjugate"]
        
        Conj --> Mult["Element-wise Multiplication"]
        FFT2 --> Mult
        
        Mult --> IFFT["Inverse FFT"]
        
        IFFT --> Dot["Dot Product"]
        R --> Dot
        
        Dot --> Score["Score"]
    end
```

Sources: [openke/module/model/HolE.py:7-102]()

## Model Implementation in OpenKE

All knowledge graph embedding models in OpenKE extend the base `Model` class and implement common methods:

```mermaid
classDiagram
    class Model {
        +__init__(ent_tot, rel_tot)
        +forward(data)
        +predict(data)
        +regularization(data)
    }
    
    class TransE {
        +__init__(ent_tot, rel_tot, dim, margin, epsilon)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    class DistMult {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    class ComplEx {
        +__init__(ent_tot, rel_tot, dim)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    class RotatE {
        +__init__(ent_tot, rel_tot, dim, margin, epsilon)
        +_calc(h, t, r, mode)
        +forward(data)
        +regularization(data)
        +predict(data)
    }
    
    Model <|-- TransE
    Model <|-- DistMult
    Model <|-- ComplEx
    Model <|-- RotatE
```

The key components of a model implementation include:

1. **Initialization**: Setting up entity and relation embeddings, often with dimension parameters
2. **Scoring Function**: Implemented in the `_calc` method, calculates how likely a triplet is to be true
3. **Forward Pass**: The `forward` method calls `_calc` with the appropriate inputs
4. **Regularization**: The `regularization` method implements regularization to prevent overfitting
5. **Prediction**: The `predict` method returns scores for evaluation

Sources: [openke/module/model/HolE.py:7-102]()

## Common Usage Pattern

All models follow a similar usage pattern in OpenKE:

```python
# 1. Initialize the model
model = ModelClass(
    ent_tot=train_dataloader.get_ent_tot(),
    rel_tot=train_dataloader.get_rel_tot(),
    dim=embedding_dimension,
    # other model-specific parameters
)

# 2. Define loss function and negative sampling
model = NegativeSampling(
    model=model, 
    loss=LossFunction(),
    batch_size=batch_size,
    regul_rate=regularization_rate
)

# 3. Train the model
trainer = Trainer(
    model=model, 
    data_loader=train_dataloader, 
    train_times=epochs, 
    alpha=learning_rate, 
    use_gpu=True
)
trainer.run()

# 4. Save model checkpoint
model.save_checkpoint('./checkpoint/model.ckpt')

# 5. Evaluate the model
tester = Tester(model=model, data_loader=test_dataloader, use_gpu=True)
tester.run_link_prediction(type_constrain=False)
```

Sources: [examples/train_complex_WN18RR.py:1-46](), [examples/train_distmult_WN18RR.py:1-47](), [examples/train_simple_WN18RR.py:1-47](), [examples/train_analogy_WN18RR.py:1-46](), [examples/train_rotate_WN18RR_adv.py:1-48](), [examples/train_distmult_WN18RR_adv.py:1-49]()

## Performance Comparison

OpenKE provides benchmark results for various models on standard datasets. Below is a comparison of model performance on WN18RR and FB15K237 datasets (Hits@10 metric):

| Model | WN18RR | FB15K237 |
|:-----:|:------:|:--------:|
| TransE | 0.512 | 0.476 |
| TransH | 0.507 | 0.490 |
| TransR | 0.519 | 0.511 |
| TransD | 0.508 | 0.487 |
| DistMult | 0.479 | 0.419 |
| ComplEx | 0.485 | 0.426 |
| RotatE | 0.549 | 0.479 |
| RotatE+adv | 0.565 | 0.522 |

RotatE with adversarial training achieves the best performance overall, while TransR shows strong performance with real-valued representations that can be more easily integrated with other neural network models.

Sources: [README.md:62-76]()

## Model Selection Guidelines

- **Translation-based models** (TransE, TransH, TransR, TransD): Good general-purpose models, with TransR particularly effective for complex relations.
- **Bilinear models** (DistMult, SimplE, Analogy): Computationally efficient, with DistMult being the simplest but limited to symmetric relations.
- **Complex space models** (ComplEx, RotatE, HolE): Most effective for asymmetric relations, with RotatE+adv achieving state-of-the-art performance.

For integration with other neural models (e.g., language models), TransR is recommended due to its real-valued representations and strong performance.

Sources: [README.md:76]()

---

