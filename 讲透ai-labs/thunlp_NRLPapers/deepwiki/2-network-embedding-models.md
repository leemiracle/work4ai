<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/NRLPapers · page 2 Network Embedding Models · fetched 2026-11-19 -->

# Network Embedding Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document provides an overview of network embedding models categorized in the NRLPapers repository. Network embedding (also known as network representation learning) refers to techniques that map network nodes to low-dimensional vector spaces while preserving network structure and properties. These embeddings enable the application of machine learning algorithms to graph-structured data.

The scope of this document covers:
- Core concepts of network embedding models
- A taxonomy of model types based on network characteristics
- Key representative models in each category
- Technical approaches used in network embedding

For information about applications of these embeddings, see [Applications of Network Embeddings](#3).

Sources: README.md:1-26, README.md:50-52

## Overview of Network Embedding

Network embedding models transform discrete graph structures into continuous vector representations. The fundamental goal is to preserve various network properties in the embedding space so that nodes with similar structural roles or positions have similar vector representations.

### Embedding Process

```mermaid
flowchart LR
    A["Network Data"] --> B["Network Embedding Model"]
    B --> C["Node Embeddings"]
    C --> D1["Node Classification"]
    C --> D2["Link Prediction"]
    C --> D3["Community Detection"]
    C --> D4["Visualization"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Embedding Process"
        B
    end
    
    subgraph "Output"
        C
    end
    
    subgraph "Applications"
        D1
        D2
        D3
        D4
    end
```

Network embedding models generally preserve one or more of the following properties:
- First-order proximity: Direct connections between nodes
- Higher-order proximity: Multi-hop neighborhood similarities
- Structural roles: Position or function in the global network
- Community membership: Group affiliations

Sources: README.md:120-136, README.md:27-49

## Taxonomy of Network Embedding Models

The NRLPapers repository organizes network embedding models into six main categories based on the type of network structure they are designed to handle.

### Model Classification by Network Type

```mermaid
classDiagram
    NE_Model <|-- BasicModel
    NE_Model <|-- AttributedNetworkModel
    NE_Model <|-- DynamicNetworkModel
    NE_Model <|-- HeterogeneousNetworkModel
    NE_Model <|-- BipartiteNetworkModel
    NE_Model <|-- DirectedNetworkModel
    
    class NE_Model{
        +Represents nodes as vectors
        +Preserves network properties
    }
    
    class BasicModel{
        +Homogeneous networks
        +DeepWalk
        +LINE
        +node2vec
        +GraRep
        +SDNE
        +GCN
    }
    
    class AttributedNetworkModel{
        +Node features/attributes
        +TADW
        +ANRL
        +DANE
    }
    
    class DynamicNetworkModel{
        +Temporal networks
        +DyRep
        +TIMERS
        +DynamicTriad
    }
    
    class HeterogeneousNetworkModel{
        +Multiple node/edge types
        +metapath2vec
        +HIN2Vec
        +SHNE
    }
    
    class BipartiteNetworkModel{
        +Two node types
        +No edges within same type
        +BINE
        +BiNE
    }
    
    class DirectedNetworkModel{
        +Edge directionality
        +ATP
        +HOPE
        +SIDE
    }
```

Sources: README.md:10-17, README.md:50-52

### Repository Organization of Model Types

```mermaid
flowchart TD
    A["NRLPapers Repository"] --> B["README.md (Model Categorization)"]
    A --> C["nrl.bib (Bibliography References)"]
    
    B --> D1["Basic Models (README:52-316)"]
    B --> D2["Attributed Network (README:318-408)"]
    B --> D3["Dynamic Network (README:410-453)"]
    B --> D4["Heterogeneous Network (README:454-532)"]
    B --> D5["Bipartite Network (README:534-544)"]
    B --> D6["Directed Network (README:545-561)"]
    
    C --> E1["Paper References (e.g., perozzi2014deepwalk)"]
    
    E1 --> F1["Model Implementation in OpenNE"]
    
    subgraph "Model Categories"
        D1
        D2
        D3
        D4
        D5
        D6
    end
```

Sources: README.md:1-9, README.md:50-561

## Basic Models

Basic models focus on homogeneous networks where all nodes and edges are of the same type. They aim to preserve various structural properties without considering node attributes or temporal dynamics.

### Representative Basic Models

| Model | Year | Key Technique | Preserved Properties |
|-------|------|---------------|---------------------|
| DeepWalk | 2014 | Random walks + Skip-gram | Higher-order proximity |
| LINE | 2015 | Adjacency + 2-hop proximity | First & second-order proximity |
| GraRep | 2015 | Matrix factorization | Multi-step proximity |
| node2vec | 2016 | Biased random walks | Flexible neighborhood sampling |
| SDNE | 2016 | Deep autoencoder | First & second-order proximity |
| GCN | 2017 | Graph convolution | Neighborhood aggregation |

### Technical Approaches in Basic Models

```mermaid
flowchart TD
    A["Input Network"] --> B1["Random Walk Based"]
    A --> B2["Matrix Factorization Based"]
    A --> B3["Deep Learning Based"]
    A --> B4["Graph Neural Networks"]
    
    B1 --> C1["DeepWalk (Random Path Sampling)"]
    B1 --> C2["node2vec (Biased Walk Sampling)"]
    B1 --> C3["struc2vec (Structural Equivalence)"]
    
    B2 --> C4["GraRep (SVD of Proximity Matrix)"]
    B2 --> C5["HOPE (Asymmetric Proximity)"]
    
    B3 --> C6["SDNE (Autoencoder Architecture)"]
    B3 --> C7["DNGR (Stacked Denoising Autoencoder)"]
    
    B4 --> C8["GCN (Spectral Convolution)"]
    B4 --> C9["GraphSAGE (Inductive Learning)"]
```

Sources: README.md:52-316, README.md:120-122, README.md:129-131, README.md:126-128, README.md:344-346, README.md:144-148, README.md:151-157, nrl.bib:52-58, nrl.bib:68-74, nrl.bib:4-11, nrl.bib:13-19, nrl.bib:97-103, nrl.bib:29-34

## Attributed Network Models

Attributed network models extend basic models by incorporating node features or attributes alongside structural information. These models are designed for networks where nodes have associated attributes (e.g., text descriptions, user profiles).

### Attributed Network Embedding Process

```mermaid
flowchart LR
    A1["Network Structure"] --> C["Attributed Network Embedding Model"]
    A2["Node Attributes"] --> C
    C --> D["Node Embeddings"]
    
    subgraph "Input"
        A1["Topology Matrix"]
        A2["Feature Matrix"]
    end
    
    subgraph "Model Types"
        C
    end
    
    subgraph "Output"
        D
    end
```

### Representative Attributed Network Models

| Model | Year | Technique | Key Contribution |
|-------|------|-----------|-----------------|
| TADW | 2015 | Matrix factorization | Text features integration |
| TriDNR | 2016 | Multi-network embedding | Text, labels & structure |
| ANRL | 2018 | Autoencoder architecture | Attribute-enhanced embeddings |
| DANE | 2019 | Domain adaptation | Cross-network attribute learning |

Sources: README.md:318-408, README.md:347-349, README.md:350-352, README.md:334-339, README.md:579-583

## Dynamic Network Models

Dynamic network models capture temporal evolution in networks where structure changes over time. These models incorporate time as a dimension in the embedding process.

### Dynamic Network Embedding Process

```mermaid
flowchart LR
    A1["Network at t₁"] --> B["Temporal Embedding Model"]
    A2["Network at t₂"] --> B
    A3["..."] --> B
    A4["Network at tₙ"] --> B
    B --> C["Temporal Node Embeddings"]
    
    subgraph "Input Snapshots"
        A1
        A2
        A3
        A4
    end
    
    subgraph "Model"
        B
    end
    
    subgraph "Output"
        C
    end
```

### Representative Dynamic Network Models

| Model | Year | Approach | Key Contribution |
|-------|------|----------|-----------------|
| DynamicTriad | 2018 | Triadic closure modeling | Social evolution modeling |
| TIMERS | 2018 | SVD restart strategy | Efficient temporal updates |
| DyRep | 2019 | Temporal point process | Continuous-time dynamics |
| JODIE | 2019 | Coupled recurrent networks | Trajectory prediction |

Sources: README.md:410-453, README.md:418-423, README.md:424-428, README.md:430-434, README.md:451-453

## Heterogeneous Network Models

Heterogeneous network models handle networks with multiple types of nodes and/or edges. These models preserve semantic meanings across different entity types.

### Heterogeneous Network Embedding Process

```mermaid
flowchart LR
    A["Heterogeneous Network"] --> B["Meta-path Extraction"]
    B --> C["Type-aware Embedding Model"]
    C --> D["Type-specific Embeddings"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Processing"
        B
        C
    end
    
    subgraph "Output"
        D
    end
```

### Representative Heterogeneous Network Models

| Model | Year | Technique | Key Contribution |
|-------|------|-----------|-----------------|
| PTE | 2015 | Bipartite edge modeling | Text network embedding |
| metapath2vec | 2017 | Meta-path guided walks | Semantic path preservation |
| HIN2Vec | 2017 | Neural prediction model | Node and path embeddings |
| SHNE | 2019 | Neural architecture | Semantic-associated embedding |

Sources: README.md:454-532, README.md:592-594, README.md:468-471, README.md:510-512, README.md:471-473

## Bipartite Network Models

Bipartite network models focus on networks with two distinct sets of nodes, where edges only connect nodes from different sets. Examples include user-item networks in recommendation systems.

### Bipartite Network Representation

```mermaid
flowchart TD
    A["Bipartite Network"] --> B["Bipartite Embedding Model"]
    B --> C1["Type A Node Embeddings"]
    B --> C2["Type B Node Embeddings"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Process"
        B
    end
    
    subgraph "Output"
        C1
        C2
    end
```

### Representative Bipartite Network Models

The repository identifies several specific models for bipartite networks, such as BINE and BiNE, which specialize in maintaining the bipartite structure and distinct node type characteristics in the embedding space.

Sources: README.md:534-544, README.md:540-542

## Directed Network Models

Directed network models capture asymmetric relationships in networks where edges have directionality. These models preserve the asymmetric properties that are lost in undirected network embedding approaches.

### Directed Network Embedding Process

```mermaid
flowchart LR
    A["Directed Network"] --> B["Asymmetry-Preserving Model"]
    B --> C["Directional Embeddings"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Process"
        B
    end
    
    subgraph "Output"
        C
    end
```

### Representative Directed Network Models

| Model | Year | Technique | Key Contribution |
|-------|------|-----------|-----------------|
| HOPE | 2016 | Asymmetric matrix factorization | High-order proximity |
| ATP | 2016 | Asymmetric transitivity | Directed path preservation |
| SIDE | 2018 | Signed directed embedding | Sign and direction preservation |

Sources: README.md:545-561, README.md:550-552, README.md:547-551, README.md:556-558

## Technical Evolution of Embedding Approaches

Network embedding techniques have evolved through several paradigms, each building upon previous approaches while addressing their limitations.

### Evolution Timeline

```mermaid
flowchart TB
    A["Matrix Factorization (2011-2015)"] --> B["Random Walk Based (2014-2016)"]
    B --> C["Deep Learning Based (2016-2018)"]
    C --> D["Graph Neural Networks (2017-Present)"]
    
    subgraph "Earlier Approaches"
        A["Matrix Factorization<br>GraRep, HOPE"]
        B["Random Walk Based<br>DeepWalk, node2vec"]
    end
    
    subgraph "Recent Approaches"
        C["Deep Learning Based<br>SDNE, DNGR"]
        D["Graph Neural Networks<br>GCN, GraphSAGE"]
    end
```

### Technical Foundations

```mermaid
flowchart LR
    A1["Word2Vec"] --> B1["DeepWalk/node2vec/metapath2vec"]
    A2["SVD/MF"] --> B2["GraRep/HOPE"]
    A3["Autoencoders"] --> B3["SDNE/DNGR"]
    A4["Convolution"] --> B4["GCN/GraphSAGE"]
    A5["Adversarial Learning"] --> B5["GraphGAN/ARGA"]
    
    subgraph "Technical Foundation"
        A1
        A2
        A3
        A4
        A5
    end
    
    subgraph "Network Embedding Models"
        B1
        B2
        B3
        B4
        B5
    end
```

Sources: README.md:120-136, README.md:144-148, README.md:151-157, README.md:186-188, README.md:234-237, README.md:90-96, README.md:297-299

## Relationship to OpenNE Implementation

The NRLPapers repository mentions OpenNE, an open-source toolkit that implements several of the network embedding models discussed in this document.

### Implementation Relationship

```mermaid
flowchart LR
    A["NRLPapers Repository"] --> B["Model Papers/References"]
    B --> C["OpenNE Implementation"]
    C --> D["Implementation of Key Models"]
    
    D --> E1["DeepWalk"]
    D --> E2["LINE"]
    D --> E3["node2vec"]
    D --> E4["GraRep"]
    D --> E5["TADW"]
    D --> E6["GCN"]
    
    subgraph "Paper Repository"
        A
        B
    end
    
    subgraph "Code Implementation"
        C
        D
        E1
        E2
        E3
        E4
        E5
        E6
    end
```

Sources: README.md:6-7

## Summary

Network embedding models represent a diverse set of techniques for transforming graph-structured data into continuous vector spaces. The taxonomy presented in this document categorizes these models based on the network properties they are designed to handle:

1. **Basic Models**: For homogeneous networks with uniform node/edge types
2. **Attributed Network Models**: Incorporating node features and attributes
3. **Dynamic Network Models**: Handling temporal evolution of networks
4. **Heterogeneous Network Models**: Managing multiple node/edge types
5. **Bipartite Network Models**: Specialized for two-type networks
6. **Directed Network Models**: Preserving asymmetric relationships

These embeddings serve as the foundation for numerous downstream applications in areas including natural language processing, knowledge graphs, social network analysis, and recommendation systems. For details on these applications, see [Applications of Network Embeddings](#3).

Sources: README.md:18-25, README.md:585-756

---

