<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/Few-NERD · page 5 Models · fetched 2026-11-22 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/nnshot.py](model/nnshot.py)
- [model/proto.py](model/proto.py)
- [util/viterbi.py](util/viterbi.py)

</details>



This document covers the three model implementations in the Few-NERD system: Prototypical Networks, Nearest Neighbor Shot, and Structured Prediction. These models represent different approaches to few-shot Named Entity Recognition, each with distinct methodologies for classifying tokens based on limited training examples.

For information about the training framework that orchestrates these models, see [Core Framework](#4). For details about evaluation metrics and training procedures, see [Training and Evaluation](#6).

## Architecture Overview

The Few-NERD system implements three distinct model architectures that share a common base class and word encoder but differ in their classification strategies:

```mermaid
graph TB
    subgraph "Base Framework"
        BASE["FewShotNERModel<br/>(Abstract Base)"]
        ENCODER["BERTWordEncoder<br/>(Shared Component)"]
    end
    
    subgraph "Model Implementations"
        PROTO["Proto<br/>(Prototypical Networks)"]
        NNSHOT["NNShot<br/>(Nearest Neighbor)"]
        STRUCT["StructShot<br/>(Structured Prediction)"]
    end
    
    subgraph "Specialized Components"
        VITERBI["ViterbiDecoder<br/>(Sequential Structure)"]
        DISTANCE["Distance Metrics<br/>(Dot Product / L2)"]
    end
    
    BASE --> PROTO
    BASE --> NNSHOT
    BASE --> STRUCT
    
    ENCODER --> PROTO
    ENCODER --> NNSHOT
    ENCODER --> STRUCT
    
    PROTO --> DISTANCE
    NNSHOT --> DISTANCE
    STRUCT --> VITERBI
    STRUCT --> DISTANCE
```

**Model Architecture Hierarchy**

Sources: [model/proto.py:9-12](), [model/nnshot.py:9-12](), [util/viterbi.py:8-19]()

## Common Components

All model implementations share several key components and design patterns:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `FewShotNERModel` | Abstract base class | Defines common interface and ignore_index handling |
| `BERTWordEncoder` | Text encoding | Provides contextualized embeddings for all models |
| `__dist__` method | Distance calculation | Supports both dot product and L2 distance metrics |
| `__batch_dist__` method | Batch distance computation | Optimized distance calculation for query-support pairs |
| `nn.Dropout` | Regularization | Applied to embeddings in all models |

### Distance Metrics

Both `Proto` and `NNShot` models implement identical distance calculation methods:

```mermaid
graph LR
    subgraph "Distance Calculation"
        INPUT["Query/Support<br/>Embeddings"]
        CHOICE{"dot parameter"}
        DOT["Dot Product<br/>(x * y).sum(dim)"]
        L2["L2 Distance<br/>-(x - y)^2.sum(dim)"]
        OUTPUT["Distance Scores"]
    end
    
    INPUT --> CHOICE
    CHOICE -->|"dot=True"| DOT
    CHOICE -->|"dot=False"| L2
    DOT --> OUTPUT
    L2 --> OUTPUT
```

**Distance Metric Selection**

Sources: [model/proto.py:16-21](), [model/nnshot.py:16-21]()

## Model Classification Strategies

Each model implements a different approach to few-shot classification:

```mermaid
graph TB
    subgraph "Input Processing"
        SUPPORT["Support Set<br/>(N classes, K examples)"]
        QUERY["Query Set<br/>(Tokens to classify)"]
        EMBED["BERT Embeddings<br/>(Contextualized)"]
    end
    
    subgraph "Proto Strategy"
        PROTO_COMP["Compute Prototypes<br/>Mean of class embeddings"]
        PROTO_DIST["Distance to Prototypes<br/>Query vs Class Centers"]
    end
    
    subgraph "NNShot Strategy"
        NN_COMP["Find Nearest Examples<br/>Max distance per class"]
        NN_DIST["Distance to Instances<br/>Query vs Individual Examples"]
    end
    
    subgraph "StructShot Strategy"
        STRUCT_NN["NNShot Base<br/>Instance-based distances"]
        STRUCT_VITERBI["Viterbi Decoding<br/>Sequential constraints"]
    end
    
    SUPPORT --> EMBED
    QUERY --> EMBED
    
    EMBED --> PROTO_COMP
    EMBED --> NN_COMP
    EMBED --> STRUCT_NN
    
    PROTO_COMP --> PROTO_DIST
    NN_COMP --> NN_DIST
    STRUCT_NN --> STRUCT_VITERBI
```

**Classification Strategy Comparison**

Sources: [model/proto.py:28-36](), [model/nnshot.py:28-37](), [util/viterbi.py:77-105]()

## Forward Pass Implementation

All models follow a similar forward pass structure but with different classification logic:

```mermaid
graph TD
    subgraph "Common Forward Pass"
        START["forward(support, query)"]
        ENCODE["Encode with BERT<br/>support_emb, query_emb"]
        DROPOUT["Apply Dropout<br/>Regularization"]
        LOOP["For each episode<br/>sentence_num iterations"]
    end
    
    subgraph "Model-Specific Logic"
        PROTO_LOGIC["Proto: __get_proto__<br/>Compute class prototypes"]
        NN_LOGIC["NNShot: __get_nearest_dist__<br/>Find nearest examples"]
        STRUCT_LOGIC["StructShot: Viterbi<br/>Structured prediction"]
    end
    
    subgraph "Output Generation"
        LOGITS["Concatenate logits<br/>torch.cat(logits, 0)"]
        PRED["Generate predictions<br/>torch.max(logits, 1)"]
        RETURN["Return (logits, pred)"]
    end
    
    START --> ENCODE
    ENCODE --> DROPOUT
    DROPOUT --> LOOP
    
    LOOP --> PROTO_LOGIC
    LOOP --> NN_LOGIC
    LOOP --> STRUCT_LOGIC
    
    PROTO_LOGIC --> LOGITS
    NN_LOGIC --> LOGITS
    STRUCT_LOGIC --> LOGITS
    
    LOGITS --> PRED
    PRED --> RETURN
```

**Forward Pass Flow**

Sources: [model/proto.py:38-74](), [model/nnshot.py:39-70]()

## Batch Processing

The models handle variable-length sequences and multiple episodes through careful batch processing:

| Processing Step | Implementation | Purpose |
|----------------|----------------|---------|
| Sentence tracking | `sentence_num` indexing | Handle variable episode sizes |
| Mask application | `text_mask` filtering | Extract valid token embeddings |
| Label concatenation | `torch.cat(tag, 0)` | Flatten labels for processing |
| Embedding reshaping | `embedding[mask==1].view(-1, dim)` | Remove padding tokens |
| Logit concatenation | `torch.cat(logits, 0)` | Combine episode results |

### Episode Processing Loop

Both `Proto` and `NNShot` models implement identical episode processing logic:

```mermaid
graph LR
    subgraph "Episode Loop"
        INIT["current_support_num = 0<br/>current_query_num = 0"]
        ITER["For i, sent_support_num<br/>in enumerate(sentence_num)"]
        SLICE["Slice embeddings<br/>support[current:current+sent_num]"]
        PROCESS["Model-specific processing<br/>Proto: prototypes, NN: nearest"]
        UPDATE["Update counters<br/>current_num += sent_num"]
    end
    
    INIT --> ITER
    ITER --> SLICE
    SLICE --> PROCESS
    PROCESS --> UPDATE
    UPDATE --> ITER
```

**Episode Processing Pattern**

Sources: [model/proto.py:52-71](), [model/nnshot.py:52-67]()

## Structured Prediction Enhancement

The `ViterbiDecoder` provides sequence-level constraints for the `StructShot` model:

```mermaid
graph TB
    subgraph "Viterbi Components"
        TRANS["Transition Matrix<br/>Abstract transitions"]
        EMIT["Emission Scores<br/>From base model"]
        FEAT["Feature Matrix<br/>transitions + emissions"]
    end
    
    subgraph "Decoding Process"
        INIT["Initialize deltas<br/>delta_t = features[:, 0, START_ID, :]"]
        DP["Dynamic Programming<br/>Forward pass calculation"]
        BACK["Backward Tracking<br/>Optimal path recovery"]
        SEQ["Sequence Output<br/>Most probable tags"]
    end
    
    TRANS --> FEAT
    EMIT --> FEAT
    FEAT --> INIT
    INIT --> DP
    DP --> BACK
    BACK --> SEQ
```

**Viterbi Decoding Process**

Sources: [util/viterbi.py:54-75](), [util/viterbi.py:77-105]()

### Transition Matrix Design

The `ViterbiDecoder` uses abstract transition parameters to model sequence constraints:

| Transition Type | Parameter | Purpose |
|----------------|-----------|---------|
| `START_ID` to `O_ID` | `s_o` | Start to Outside |
| `START_ID` to `I_X` | `s_i` | Start to Inside tags |
| `O_ID` to `O_ID` | `o_o` | Outside to Outside |
| `O_ID` to `I_X` | `o_i` | Outside to Inside tags |
| `I_X` to `O_ID` | `i_o` | Inside to Outside |
| `I_X` to `I_X` | `i_i` | Inside to Inside (same) |
| `I_X` to `I_Y` | `x_y` | Inside to Inside (different) |

Sources: [util/viterbi.py:22-52]()

---

