<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/GNNPapers · page 3 GNN Models · fetched 2026-11-19 -->

# GNN Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of Graph Neural Network (GNN) models and their categorization within the GNNPapers repository. It explains the different types of GNN models, their evolution, and key architectural differences. For specific application domains of these models, see [GNN Applications](#4).

## Purpose and Scope

Graph Neural Networks represent a family of neural network architectures designed to work directly with graph-structured data. This page covers the main categories of GNN models documented in the repository, including basic architectures, specialized graph types, pooling methods, theoretical analysis, efficiency improvements, and explainability techniques.

Sources: [README.md:127-127]()

## Taxonomy of GNN Models

GNN models in this repository are categorized into six main groups, each focusing on different aspects of graph representation learning:

```mermaid
graph TD
    GNN["GNN Models"] --> BM["Basic Models"]
    GNN --> GT["Graph Types"]
    GNN --> PM["Pooling Methods"]
    GNN --> AN["Analysis"]
    GNN --> EF["Efficiency"]
    GNN --> EX["Explainability"]
    
    BM --> BM1["Spectral Methods"]
    BM --> BM2["Spatial Methods"]
    BM --> BM3["Attention-based Methods"]
    
    GT --> GT1["Dynamic Graphs"]
    GT --> GT2["Heterogeneous Graphs"]
    GT --> GT3["Hypergraphs"]
    
    PM --> PM1["Hierarchical Pooling"]
    PM --> PM2["Graph Coarsening"]
    PM --> PM3["Attention-based Pooling"]
    
    AN --> AN1["Expressiveness Analysis"]
    AN --> AN2["Theoretical Bounds"]
    
    EF --> EF1["Sampling Methods"]
    EF --> EF2["Scalability Techniques"]
    
    EX --> EX1["Attribution Methods"]
    EX --> EX2["Feature Visualization"]
```

Sources: [README.md:127-127](), [README.md:129-129](), [README.md:507-507](), [README.md:592-592](), [README.md:642-642](), [README.md:727-727](), [README.md:770-770]()

## Evolution of GNN Models

The development of GNN models has spanned over two decades, with significant advancements in recent years:

```mermaid
timeline
    title "Evolution of Graph Neural Network Models"
    1997 : "Supervised Neural Networks for Structures"
          : Early theoretical foundations
    2004-2005 : "Graph Processing Models"
              : Graph-based learning environments
    2009 : "The Graph Neural Network Model"
         : Formal GNN framework by Scarselli et al.
    2014-2016 : "Modern GNN Era"
              : Spectral Networks
              : Graph Convolutional Networks (GCN)
              : Gated Graph Neural Networks
    2017 : "Neural Message Passing Framework"
         : "Semi-supervised GCNs (Kipf & Welling)"
         : "GraphSAGE (inductive learning)"
    2018-2019 : "Advanced Architectures"
              : "Graph Attention Networks (GAT)"
              : "Graph Transformers"
              : "Position-aware GNNs"
    2019-2020 : "Specialized Developments"
              : "Explainability methods"
              : "Efficiency optimizations"
              : "Theoretical analysis"
```

Sources: [README.md:130-193]()

## Basic GNN Models

The foundation of the field consists of several key architectures that introduced fundamental concepts in graph representation learning. These models generally fall into three categories: spectral-based, spatial-based, and attention-based approaches.

### Spectral vs. Spatial Approaches

| Approach | Foundation | Representative Models | Key Characteristics |
|----------|------------|------------------------|---------------------|
| **Spectral** | Graph signal processing | ChebNet, GCN | Based on graph Laplacian eigenvectors, operates in frequency domain |
| **Spatial** | Message passing | GraphSAGE, MPNN | Direct aggregation from neighbors, more flexible with dynamic graphs |
| **Attention** | Self-attention | GAT, GT-GNN | Learns relative importance of neighbors, adaptive aggregation |

### Key Models and Their Innovations

1. **Graph Convolutional Networks (GCN)** - Introduced by Kipf & Welling (2017), uses localized first-order approximation of spectral graph convolutions

2. **GraphSAGE** - Developed inductive capabilities through neighborhood sampling and aggregation functions

3. **Graph Attention Networks (GAT)** - Applied self-attention mechanisms to learn relative importance between connected nodes

4. **Gated Graph Neural Networks** - Incorporated recurrent mechanisms for processing sequential graph data

Sources: [README.md:130-193](), [README.md:182-184](), [README.md:186-188](), [README.md:194-196]()

## Specialized Graph Types

Standard GNN models have been extended to handle various specialized graph structures:

```mermaid
graph LR
    GT["Specialized Graph Types"] --> DG["Dynamic Graphs"]
    GT --> HG["Heterogeneous Graphs"]
    GT --> HP["Hypergraphs"]
    GT --> MDG["Multi-Dimensional Graphs"]
    
    DG --> DY["DyRep, EvolveGCN"]
    HG --> HT["HAN, HetGNN"]
    HP --> HYP["HyperGCN, HGNN"]
    MDG --> MPX["RMGCNN, MR-GNN"]
    
    subgraph "Dynamic Graph Models"
        DY --> TME["Temporal Encoding"]
        DY --> EvoA["Evolutionary Architectures"]
    end
    
    subgraph "Heterogeneous Graph Models"
        HT --> META["Meta-path Based"]
        HT --> REL["Relation-aware"]
    end
```

### Notable Specialized Models

1. **DyRep** (ICLR 2019) - Framework for learning representations in dynamic graphs with temporal point processes

2. **Heterogeneous Graph Attention Network (HAN)** (WWW 2019) - Designed for heterogeneous graphs with different node and edge types through hierarchical attention

3. **Hypergraph Neural Networks (HGNN)** (AAAI 2019) - Extends GNN formulation to hypergraphs where edges can connect multiple nodes

4. **Graph Transformer Networks** (NeurIPS 2019) - Transforms graphs to capture global dependencies across heterogeneous nodes

Sources: [README.md:508-510](), [README.md:512-514](), [README.md:516-518](), [README.md:548-550]()

## Pooling Methods

Pooling methods enable hierarchical representation learning on graphs, analogous to the pooling operations in CNNs:

### Hierarchical Graph Representation

Graph pooling methods reduce graph size while preserving structural information, enabling:
- Multi-scale graph representation
- Hierarchical feature learning
- Graph-level representation for classification tasks

### Major Pooling Approaches

1. **Differentiable Pooling (DiffPool)** - Learns soft cluster assignments to coarsen graphs
2. **Self-Attention Graph Pooling (SAGPool)** - Uses self-attention to select important nodes
3. **Graph U-Nets** - Implements graph pooling and unpooling operations
4. **Hierarchical Graph Pooling with Structure Learning** - Combines pooling with structure optimization

Sources: [README.md:593-596](), [README.md:597-600](), [README.md:601-604](), [README.md:605-608]()

## Analysis of GNN Models

Numerous studies have analyzed theoretical properties of GNNs:

### Key Research Directions

| Analysis Dimension | Key Questions | Notable Papers |
|--------------------|---------------|----------------|
| **Expressiveness** | What can GNNs represent? | "How Powerful are GNNs?" (ICLR 2019) |
| **Depth Limitations** | Why don't deep GNNs perform well? | "Deeper Insights into GCNs" (AAAI 2018) |
| **Graph Isomorphism** | Can GNNs distinguish non-isomorphic graphs? | "Weisfeiler and Leman Go Neural" (AAAI 2019) |
| **Representation Power** | What are the limitations in node representation? | "Graph Neural Networks Exponentially Lose Expressive Power" (ICLR 2020) |

### Major Theoretical Insights

1. Standard GNNs are at most as powerful as the Weisfeiler-Leman graph isomorphism test
2. Deeper GNNs suffer from over-smoothing where node representations become indistinguishable
3. Position-aware GNNs can overcome some limitations of standard message-passing GNNs
4. The expressiveness of GNNs in counting substructures is limited by their architecture

Sources: [README.md:665-666](), [README.md:658-660](), [README.md:682-684](), [README.md:706-708]()

## Efficiency Improvements

As graphs grow in size, computational efficiency becomes critical:

### Scalability Approaches

```mermaid
graph TD
    EF["Efficiency Methods"] --> S["Sampling-based"]
    EF --> C["Clustering-based"]
    EF --> SP["Sparsification"]
    
    S --> NS["Node Sampling Methods"]
    S --> LS["Layer Sampling Methods"]
    S --> SS["Subgraph Sampling"]
    
    NS --> SG["FastGCN"]
    NS --> AS["Adaptive Sampling"]
    
    C --> CG["Cluster-GCN"]
    
    SP --> DG["Degeneracy Framework"]
    
    subgraph "Memory Optimization"
        MO["Memory-efficient Techniques"]
    end
    
    EF --> MO
    MO --> BP["Batch Processing"]
    MO --> DL["Distributed Learning"]
```

### Notable Efficiency Techniques

1. **FastGCN** (ICLR 2018) - Uses importance sampling to reduce computational complexity
2. **Cluster-GCN** (KDD 2019) - Partitions graphs into subgraphs for batch training
3. **GraphSAINT** (ICLR 2020) - Graph sampling-based inductive learning method
4. **Memory-efficient GCN** (IEEE Big Data 2020) - Techniques for distributed processing of large-scale graphs

Sources: [README.md:731-734](), [README.md:743-746](), [README.md:755-757](), [README.md:764-766]()

## Explainability in GNNs

Recent research focuses on making GNN predictions interpretable:

### Explainability Approaches

1. **GNNExplainer** (NeurIPS 2019) - Provides post-hoc explanations by identifying important subgraphs and features
2. **GCN-LRP** (IJCNN 2020) - Adapts Layer-wise Relevance Propagation for GCNs
3. **PGExplainer** (NeurIPS 2020) - Parameterized explainer for graph neural networks
4. **XGNN** (KDD 2020) - Model-level explanations of graph neural networks

### Key Challenges in GNN Explainability

- Interpreting edge importance vs. node importance
- Local explanations (node-level) vs. global explanations (graph-level)
- Balancing faithfulness of explanations with their simplicity
- Evaluating the quality of graph-based explanations

Sources: [README.md:776-778](), [README.md:783-789](), [README.md:795-802]()

## Relationships Between Model Categories

Different categories of GNN models are often used in combination to address complex problems:

```mermaid
graph TD
    BM["Basic Models"] --> GT["Graph Types"]
    BM --> PM["Pooling Methods"]
    
    subgraph "Advanced Techniques"
        AN["Analysis"]
        EF["Efficiency"]
        EX["Explainability"]
    end
    
    BM --> AN
    GT --> AN
    PM --> AN
    
    AN --> EF
    AN --> EX
    
    EF --> APP["Applications"]
    EX --> APP
    GT --> APP
    PM --> APP
```

This diagram shows how basic models form the foundation upon which specialized graph types and pooling methods are built. Theoretical analysis drives improvements in both efficiency and explainability, all of which ultimately contribute to practical applications.

Sources: [README.md:129-127](), [README.md:507-507](), [README.md:592-592](), [README.md:642-642](), [README.md:727-727](), [README.md:770-770]()

## Summary

GNN models represent a rapidly evolving research area with diverse architectures tailored to different graph structures and computational constraints. The taxonomy presented in this page provides a structured overview of the field, from basic models to specialized architectures addressing efficiency and interpretability challenges. For detailed information about specific subcategories, refer to the dedicated wiki pages for each model type.

---

