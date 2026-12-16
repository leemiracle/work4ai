<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/CogDL · page 7 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cogdl/datasets/README.md](cogdl/datasets/README.md)
- [cogdl/models/README.md](cogdl/models/README.md)
- [cogdl/oag/README.md](cogdl/oag/README.md)
- [cogdl/oag/bert_model.py](cogdl/oag/bert_model.py)
- [cogdl/oag/dual_position_bert_model.py](cogdl/oag/dual_position_bert_model.py)
- [cogdl/oag/oagbert.py](cogdl/oag/oagbert.py)
- [cogdl/oag/oagbert_metainfo.py](cogdl/oag/oagbert_metainfo.py)
- [cogdl/oag/utils.py](cogdl/oag/utils.py)
- [examples/oagbert/calculate_paper_similarity.py](examples/oagbert/calculate_paper_similarity.py)
- [examples/oagbert/generate_title.py](examples/oagbert/generate_title.py)
- [examples/oagbert/oagbert_encode_paper.py](examples/oagbert/oagbert_encode_paper.py)
- [examples/oagbert/oagbert_metainfo_zh_similarity.py](examples/oagbert/oagbert_metainfo_zh_similarity.py)
- [examples/simple_hgn/README.md](examples/simple_hgn/README.md)
- [examples/simple_hgn/conv.py](examples/simple_hgn/conv.py)
- [examples/simple_hgn/run.py](examples/simple_hgn/run.py)
- [tests/tasks/test_encode_paper.py](tests/tasks/test_encode_paper.py)
- [tests/test_oag.py](tests/test_oag.py)

</details>



This document covers CogDL's advanced capabilities that extend beyond basic graph neural network training. These features include specialized academic language models, optimized graph operations, and advanced model architectures for complex graph learning scenarios.

For basic model training and standard GNN implementations, see [Models](#4). For performance optimizations and third-party integrations, see [Performance and Optimization](#6).

## OAG-BERT Integration

CogDL's most prominent advanced feature is its integration with OAG-BERT (Open Academic Graph BERT), a heterogeneous entity-augmented academic language model. This integration provides specialized capabilities for academic text understanding and entity-aware language modeling.

### Architecture Overview

```mermaid
graph TB
    subgraph "OAG-BERT Versions"
        V1["oagbert-v1<br/>Vanilla Academic BERT"]
        V2["oagbert-v2<br/>Entity-Augmented"]
        V2LM["oagbert-v2-lm<br/>Language Model"]
        V2SIM["oagbert-v2-sim<br/>Similarity Model"]
        V2ZH["oagbert-v2-zh<br/>Chinese Version"]
    end
    
    subgraph "Core Components"
        OAGBERT["OAGBertPretrainingModel"]
        METAINFO["OAGMetaInfoBertModel"]
        DUAL["DualPositionBertModel"]
        TOKENIZER["BertTokenizer/SentencePiece"]
    end
    
    subgraph "Advanced Capabilities"
        ENCODE["encode_paper()"]
        DECODE["decode_beamsearch()"]
        GENTITLE["generate_title()"]
        CALCPROB["calculate_span_prob()"]
    end
    
    V1 --> OAGBERT
    V2 --> METAINFO
    V2LM --> METAINFO
    V2SIM --> METAINFO
    V2ZH --> METAINFO
    
    METAINFO --> DUAL
    OAGBERT --> DUAL
    METAINFO --> TOKENIZER
    
    METAINFO --> ENCODE
    METAINFO --> DECODE
    METAINFO --> GENTITLE
    METAINFO --> CALCPROB
```

Sources: [cogdl/oag/oagbert.py:12-21](), [cogdl/oag/oagbert_metainfo.py:11-27](), [cogdl/oag/README.md:6-87]()

### Entity-Augmented Language Model

The `OAGMetaInfoBertModel` class provides advanced entity-aware language modeling capabilities, supporting multiple heterogeneous entity types within academic texts.

```mermaid
graph LR
    subgraph "Input Processing"
        TITLE["title"]
        ABSTRACT["abstract"]
        AUTHORS["authors[]"]
        VENUE["venue"]
        CONCEPTS["concepts[]"]
        AFFILIATIONS["affiliations[]"]
    end
    
    subgraph "Entity Type Mapping"
        TEXT["TEXT (0)"]
        AUTHOR["AUTHOR (1)"]
        VENUE_TYPE["VENUE (2)"]
        AFF["AFF (3)"]
        FOS["FOS (4)"]
        FUND["FUND (5)"]
    end
    
    subgraph "Core Methods"
        BUILD["build_inputs()"]
        ENCODE_PAPER["encode_paper()"]
        CALC_SPAN["calculate_span_prob()"]
        BEAM_SEARCH["decode_beamsearch()"]
    end
    
    TITLE --> TEXT
    ABSTRACT --> TEXT
    AUTHORS --> AUTHOR
    VENUE --> VENUE_TYPE
    CONCEPTS --> FOS
    AFFILIATIONS --> AFF
    
    TEXT --> BUILD
    AUTHOR --> BUILD
    VENUE_TYPE --> BUILD
    AFF --> BUILD
    FOS --> BUILD
    
    BUILD --> ENCODE_PAPER
    BUILD --> CALC_SPAN
    BUILD --> BEAM_SEARCH
```

Sources: [cogdl/oag/oagbert_metainfo.py:167-258](), [cogdl/oag/utils.py:21]()

### Key Capabilities

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `build_inputs()` | Constructs model inputs from academic paper metadata | Tuple of tensors |
| `encode_paper()` | Generates embeddings for different entity types | Dictionary with entity embeddings |
| `calculate_span_prob()` | Computes probability for entity spans using greedy decoding | Tuple of (probability, token_probs) |
| `decode_beamsearch()` | Generates entity spans using beam search | List of (span, probability) |
| `generate_title()` | Generates paper titles from other metadata | List of (title, probability) |

Sources: [cogdl/oag/oagbert_metainfo.py:167-814]()

## Advanced Graph Operations

CogDL includes optimized graph operations that enhance performance for large-scale graph processing, particularly for heterogeneous graphs.

### Multi-Head Sparse Matrix Multiplication

```mermaid
graph TB
    subgraph "Input Components"
        GRAPH["Graph Object"]
        EDGE_ATTN["edge_attention"]
        NODE_FEAT["node_features"]
    end
    
    subgraph "Operation Layers"
        MHSPMM["MultiHeadSpMM"]
        EDGE_SOFT["edge_softmax()"]
        GATCONV["myGATConv"]
    end
    
    subgraph "Optimization Path"
        GPU_CHECK["GPU Available?"]
        OPTIMIZED["Optimized SPMM"]
        FALLBACK["CPU Fallback"]
    end
    
    GRAPH --> EDGE_SOFT
    EDGE_ATTN --> MHSPMM
    NODE_FEAT --> MHSPMM
    EDGE_SOFT --> GATCONV
    
    MHSPMM --> GPU_CHECK
    GPU_CHECK -->|Yes| OPTIMIZED
    GPU_CHECK -->|No| FALLBACK
```

Sources: [examples/simple_hgn/conv.py:44-109](), [cogdl/utils:7]()

### Heterogeneous Graph Attention

The `myGATConv` class demonstrates advanced attention mechanisms for heterogeneous graphs with edge type embeddings.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `edge_emb` | Edge type embeddings | `nn.Parameter(torch.zeros(num_etypes, edge_feats))` |
| `W_e` | Edge feature transformation | `nn.Parameter(torch.FloatTensor(edge_feats, edge_feats * nhead))` |
| `a_e` | Edge attention parameters | `nn.Parameter(torch.zeros(1, nhead, edge_feats))` |
| `mhspmm` | Multi-head sparse multiplication | `MultiHeadSpMM()` |

Sources: [examples/simple_hgn/conv.py:30-57]()

## Specialized Model Examples

### Simple-HGN Architecture

CogDL includes advanced model implementations like Simple-HGN that demonstrate sophisticated heterogeneous graph processing.

```mermaid
graph TB
    subgraph "SimpleHGN Model"
        INPUT["Input Features"]
        LAYERS["GAT Layers"]
        OUTPUT["Classification Output"]
    end
    
    subgraph "Layer Components"
        CONV1["myGATConv Layer 1"]
        CONV2["myGATConv Layer 2"]
        CONV3["myGATConv Layer 3"]
    end
    
    subgraph "Graph Processing"
        EDGE2TYPE["edge2type mapping"]
        BUILD_G["build_g_feat()"]
        GRAPH_OBJ["Graph object with edge_type"]
    end
    
    INPUT --> CONV1
    CONV1 --> CONV2
    CONV2 --> CONV3
    CONV3 --> OUTPUT
    
    EDGE2TYPE --> BUILD_G
    BUILD_G --> GRAPH_OBJ
    GRAPH_OBJ --> LAYERS
```

Sources: [examples/simple_hgn/run.py:15-132](), [examples/simple_hgn/conv.py:11-120]()

### Advanced Training Integration

The Simple-HGN example shows integration with CogDL's experiment framework for heterogeneous graph datasets.

```python
# Model instantiation pattern
hgn = SimpleHGN(in_dims=dataset.num_features, num_classes=dataset.num_classes)
experiment(dataset=dataset, model=hgn, dw="heterogeneous_gnn_dw", mw="heterogeneous_gnn_mw", args=args)
```

Sources: [examples/simple_hgn/run.py:148-149]()

## Usage Patterns

### OAG-BERT V2 Entity Encoding

```python
# Load entity-augmented model
tokenizer, model = oagbert("oagbert-v2")

# Encode academic paper with multiple entity types
paper_info = model.encode_paper(
    title=title,
    abstract=abstract,
    venue=venue,
    authors=authors,
    concepts=concepts,
    affiliations=affiliations,
    reduction="max"
)
```

Sources: [examples/oagbert/oagbert_encode_paper.py:3-19](), [tests/tasks/test_encode_paper.py:5-21]()

### Beam Search Entity Generation

```python
# Generate entity spans using beam search
candidates = model.decode_beamsearch(
    title=title,
    abstract=abstract,
    venue=venue,
    authors=authors,
    affiliations=affiliations,
    decode_span_type='FOS',
    decode_span_length=2,
    beam_width=8,
    force_forward=False
)
```

Sources: [cogdl/oag/README.md:67-77](), [tests/test_oag.py:27-30]()

### Paper Similarity Calculation

```python
# Load similarity model
tokenizer, model = oagbert("oagbert-v2-sim")

# Calculate cosine similarity between paper embeddings
sim12 = torch.mm(paper_embed_1, paper_embed_2.transpose(0, 1))
```

Sources: [examples/oagbert/calculate_paper_similarity.py:9-114](), [cogdl/oag/README.md:101-190]()

These advanced features position CogDL as a comprehensive toolkit for both traditional graph neural networks and cutting-edge academic language understanding tasks, providing researchers with sophisticated tools for complex graph and text analysis scenarios.

---

