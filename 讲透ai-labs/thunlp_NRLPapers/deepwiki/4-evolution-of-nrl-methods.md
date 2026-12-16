<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/NRLPapers · page 4 Evolution of NRL Methods · fetched 2026-11-19 -->

# Evolution of NRL Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nrl.bib](nrl.bib)
- [nrl.enl](nrl.enl)

</details>



This document provides a chronological overview of how Network Representation Learning (NRL) methods have evolved over time, detailing the key innovations, relationships between different approaches, and technical foundations that have shaped the field. For information about specific model categories, see [Network Embedding Models](#2), and for applications of these methods, see [Applications of Network Embeddings](#3).

## 1. Introduction to NRL Evolution

Network Representation Learning (NRL) has developed rapidly since 2014, beginning with simple random walk-based methods and evolving into sophisticated approaches incorporating deep learning, matrix factorization, and generative models. This evolution has been driven by the need to address increasingly complex network structures and to capture different aspects of network topology more effectively.

Sources: [nrl.bib:52-58](), [nrl.bib:219-225]()

## 2. Chronological Development of NRL Methods

The development of NRL methods can be traced through several key periods, each marked by significant innovations that built upon previous approaches.

```mermaid
flowchart TB
    %% 2014 - Early Methods
    subgraph "2014 - Early Methods"
        DeepWalk["DeepWalk (Perozzi et al.)"]
        Jacob["Latent Representation for Heterogeneous Networks (Jacob et al.)"]
    end
    
    %% 2015 - Growth Period
    subgraph "2015 - Growth Period"
        LINE["LINE"]
        GraRep["GraRep"]
        PTE["PTE"]
        TADW["TADW"]
        Chang["Heterogeneous Network Embedding via Deep Architectures"]
    end
    
    %% 2016 - Diversification
    subgraph "2016 - Diversification"
        node2vec["node2vec"]
        SDNE["SDNE"]
        DNGR["DNGR"]
        mmdw["Max-Margin DeepWalk"]
        HOPE["HOPE"]
    end
    
    %% 2017 - Advanced Architectures
    subgraph "2017 - Advanced Architectures"
        GCN["GCN"]
        metapath2vec["metapath2vec"]
        struc2vec["struc2vec"]
        GraphSAGE["GraphSAGE"]
        CANE["CANE"]
    end
    
    %% 2018 - Modern Approaches
    subgraph "2018 - Modern Approaches"
        GraphGAN["GraphGAN"]
        HARP["HARP"]
        NetGAN["NetGAN"]
        TIMERS["TIMERS"]
        SIDE["SIDE"]
    end
    
    %% Evolution connections
    DeepWalk --> node2vec
    DeepWalk --> mmdw
    DeepWalk --> metapath2vec
    DeepWalk --> struc2vec
    DeepWalk --> HARP
    
    LINE --> SDNE
    LINE --> GraphGAN
    
    GraRep --> HOPE
    
    DNGR --> SDNE
    
    GCN --> GraphSAGE
```

Sources: [nrl.bib:52-58](), [nrl.bib:68-74](), [nrl.bib:5-11](), [nrl.bib:13-19](), [nrl.bib:97-103](), [nrl.bib:142-148](), [nrl.bib:29-34](), [nrl.bib:150-155](), [nrl.bib:171-176](), [nrl.bib:192-197]()

### 2.1 Early Foundations (2014)

The field of NRL began with the introduction of DeepWalk by Perozzi et al. in 2014, which applied techniques from natural language processing (specifically Word2Vec) to learn representations of nodes in networks.

#### DeepWalk: The Pioneer

DeepWalk introduced the concept of using random walks to generate "sentences" of nodes, which could then be processed using the Skip-gram model to create embeddings. This approach bridged the gap between natural language processing and network analysis.

Key innovations:
- Random walks as a sampling strategy
- Application of Word2Vec to network structures
- Online learning approach for scalability

Sources: [nrl.bib:52-58]()

## 3. Technical Approaches in NRL Evolution

The evolution of NRL methods can be categorized by their technical foundations, showing how different theoretical approaches have contributed to the field's development.

```mermaid
flowchart LR
    %% Technical foundations at the top
    Word2Vec["Word2Vec Technique"]
    MatrixFact["Matrix Factorization"]
    DeepAE["Deep Autoencoder"]
    GraphConv["Graph Convolution"]
    GAN["Generative Adversarial Networks"]
    Attention["Attention Mechanism"]
    
    %% Method categories in the middle
    RandomWalk["Random Walk Based"]
    MatrixMethods["Matrix Based"]
    DeepMethods["Deep Learning Based"]
    ConvMethods["Convolution Based"]
    GANMethods["GAN Based"]
    AttentionMethods["Attention Based"]
    
    %% Specific methods at the bottom
    DeepWalk["DeepWalk (2014)"]
    node2vec["node2vec (2016)"]
    metapath2vec["metapath2vec (2017)"]
    struc2vec["struc2vec (2017)"]
    
    GraRep["GraRep (2015)"]
    HOPE["HOPE (2016)"]
    
    SDNE["SDNE (2016)"]
    DNGR["DNGR (2016)"]
    
    GCN["GCN (2017)"]
    GraphSAGE["GraphSAGE (2017)"]
    
    GraphGAN["GraphGAN (2018)"]
    NetGAN["NetGAN (2018)"]
    
    CANE["CANE (2017)"]
    
    %% Connections from foundations to categories
    Word2Vec --> RandomWalk
    MatrixFact --> MatrixMethods
    DeepAE --> DeepMethods
    GraphConv --> ConvMethods
    GAN --> GANMethods
    Attention --> AttentionMethods
    
    %% Connections from categories to methods
    RandomWalk --> DeepWalk
    RandomWalk --> node2vec
    RandomWalk --> metapath2vec
    RandomWalk --> struc2vec
    
    MatrixMethods --> GraRep
    MatrixMethods --> HOPE
    
    DeepMethods --> SDNE
    DeepMethods --> DNGR
    
    ConvMethods --> GCN
    ConvMethods --> GraphSAGE
    
    GANMethods --> GraphGAN
    GANMethods --> NetGAN
    
    AttentionMethods --> CANE
```

Sources: [nrl.bib:52-58](), [nrl.bib:13-19](), [nrl.bib:5-11](), [nrl.bib:36-42](), [nrl.bib:97-103](), [nrl.bib:142-148](), [nrl.bib:29-34](), [nrl.bib:192-197](), [nrl.bib:461-466](), [nrl.bib:510-515](), [nrl.bib:76-81]()

### 3.1 Random Walk-based Approaches

Beginning with DeepWalk in 2014, random walk-based methods have formed a major branch of NRL development.

| Method | Year | Key Innovation | Build Upon |
|--------|------|---------------|-----------|
| DeepWalk | 2014 | First to apply Word2Vec to networks | - |
| node2vec | 2016 | Biased random walks with p,q parameters | DeepWalk |
| metapath2vec | 2017 | Meta-path guided walks for heterogeneous networks | DeepWalk |
| struc2vec | 2017 | Focus on structural equivalence | DeepWalk |

These methods all share the core idea of using random walks to capture node contexts, but each introduces innovations to address specific limitations of earlier approaches.

Sources: [nrl.bib:52-58](), [nrl.bib:13-19](), [nrl.bib:150-155](), [nrl.bib:171-176]()

### 3.2 Matrix Factorization-based Approaches

Matrix factorization approaches represent an alternative strategy that directly decomposes graph matrices.

| Method | Year | Key Innovation |
|--------|------|---------------|
| GraRep | 2015 | Uses global structural information via matrix factorization |
| HOPE | 2016 | Preserves asymmetric transitivity in directed networks |
| NetMF | 2018 | Unified framework showing equivalence between DeepWalk and matrix factorization |

The evolution of these methods shows increasing mathematical sophistication in understanding the theoretical foundations of network embeddings.

Sources: [nrl.bib:5-11](), [nrl.bib:36-42](), [nrl.bib:335-340]()

### 3.3 Deep Learning-based Approaches

Deep learning methods have enabled more complex and powerful network embeddings since 2016.

| Method | Year | Key Architecture | Contribution |
|--------|------|-----------------|--------------|
| SDNE | 2016 | Deep Autoencoder | Captures highly non-linear structures |
| DNGR | 2016 | Stacked Denoising Autoencoder | Robust to noise |
| GCN | 2017 | Graph Convolutional Network | Adapts CNN to graph data |
| GraphSAGE | 2017 | Inductive framework | Generalizes to unseen nodes |

This branch of methods represents the integration of deep learning advances into network representation learning.

Sources: [nrl.bib:97-103](), [nrl.bib:142-148](), [nrl.bib:29-34](), [nrl.bib:192-197]()

## 4. Evolution of Method Capabilities

The evolution of NRL methods has been marked by expanding capabilities to handle different types of network structures and information.

```mermaid
flowchart TD
    subgraph "Network Types"
        Homogeneous["Homogeneous Networks"]
        Heterogeneous["Heterogeneous Networks"]
        Attributed["Attributed Networks"]
        Dynamic["Dynamic Networks"]
        Signed["Signed Networks"]
    end
    
    subgraph "Early Methods (2014-2015)"
        DeepWalk2014["DeepWalk (2014)"]
        LINE2015["LINE (2015)"]
        GraRep2015["GraRep (2015)"]
    end
    
    subgraph "Intermediate Methods (2016)"
        node2vec2016["node2vec (2016)"]
        SDNE2016["SDNE (2016)"]
        HOPE2016["HOPE (2016)"]
    end
    
    subgraph "Advanced Methods (2017-2018)"
        GCN2017["GCN (2017)"]
        metapath2vec2017["metapath2vec (2017)"]
        TADW2017["TADW (2017)"]
        DynTriad2018["DynamicTriad (2018)"]
        SIDE2018["SIDE (2018)"]
    end
    
    %% Connections from network types to methods
    Homogeneous --> DeepWalk2014
    Homogeneous --> LINE2015
    Homogeneous --> GraRep2015
    Homogeneous --> node2vec2016
    Homogeneous --> SDNE2016
    Homogeneous --> GCN2017
    
    Heterogeneous --> metapath2vec2017
    
    Attributed --> TADW2017
    
    Dynamic --> DynTriad2018
    
    Signed --> SIDE2018
    
    %% Evolutionary relationships
    DeepWalk2014 --> node2vec2016
    DeepWalk2014 --> metapath2vec2017
    
    LINE2015 --> SDNE2016
    
    GraRep2015 --> HOPE2016
```

Sources: [nrl.bib:52-58](), [nrl.bib:68-74](), [nrl.bib:5-11](), [nrl.bib:13-19](), [nrl.bib:97-103](), [nrl.bib:36-42](), [nrl.bib:29-34](), [nrl.bib:150-155](), [nrl.bib:112-117](), [nrl.bib:384-389](), [nrl.bib:503-508]()

### 4.1 From Homogeneous to Heterogeneous Networks

Early methods focused on homogeneous networks (single node type, single edge type), while later approaches extended to heterogeneous networks with multiple types of nodes and edges.

| Time Period | Homogeneous Methods | Heterogeneous Methods |
|-------------|---------------------|------------------------|
| 2014-2015 | DeepWalk, LINE, GraRep | PTE |
| 2016 | node2vec, SDNE | - |
| 2017-2018 | GCN | metapath2vec, HIN2Vec, SHNE |

The key innovation in heterogeneous methods was the introduction of meta-paths to guide the embedding process, exemplified by metapath2vec.

Sources: [nrl.bib:52-58](), [nrl.bib:68-74](), [nrl.bib:5-11](), [nrl.bib:60-66](), [nrl.bib:13-19](), [nrl.bib:97-103](), [nrl.bib:29-34](), [nrl.bib:150-155](), [nrl.bib:286-291](), [nrl.bib:349-354]()

### 4.2 Incorporating Node Attributes

Another evolutionary path was the integration of node attributes into embeddings:

| Year | Method | Approach to Attributes |
|------|--------|-------------------------|
| 2015 | TADW | Matrix factorization with text features |
| 2017 | CANE | Context-aware with text attributes |
| 2017-2018 | ANRL, DANE | Attributed network representation learning |

This progression shows increasing sophistication in combining structural and attribute information.

Sources: [nrl.bib:112-117](), [nrl.bib:76-81](), [nrl.bib:179-183](), [nrl.bib:185-190]()

### 4.3 Dynamic Network Embeddings

The evolution toward handling temporal dynamics in networks represents a more recent development:

| Year | Method | Dynamic Approach |
|------|--------|------------------|
| 2018 | DynamicTriad | Modeling triadic closure process |
| 2018 | TIMERS | SVD restart on dynamic networks |
| 2018 | DepthLGP | Learning embeddings of out-of-sample nodes |

This branch shows the field's progression toward capturing network evolution over time.

Sources: [nrl.bib:384-389](), [nrl.bib:433-438](), [nrl.bib:419-424]()

## 5. Theoretical Unification and Understanding

Later developments in NRL have focused on unifying different approaches under common theoretical frameworks.

```mermaid
flowchart TB
    subgraph "Theoretical Understanding"
        UnifyMatrixRW["Matrix Factorization = Random Walks"]
        DeepEmbedding["Deep Embedding Theoretical Properties"]
        InductiveFramework["Inductive Representation Learning"]
    end
    
    subgraph "Methods"
        NetMF["NetMF (2018)"]
        HOPE["HOPE (2016)"]
        GraphSAGE["GraphSAGE (2017)"]
    end
    
    subgraph "Earlier Approaches"
        DeepWalk["DeepWalk (2014)"]
        LINE["LINE (2015)"]
        node2vec["node2vec (2016)"]
        PTE["PTE (2015)"]
    end
    
    %% Connections
    UnifyMatrixRW --> NetMF
    DeepEmbedding --> HOPE
    InductiveFramework --> GraphSAGE
    
    DeepWalk --> NetMF
    LINE --> NetMF
    node2vec --> NetMF
    PTE --> NetMF
```

Sources: [nrl.bib:335-340](), [nrl.bib:36-42](), [nrl.bib:192-197](), [nrl.bib:52-58](), [nrl.bib:68-74](), [nrl.bib:13-19](), [nrl.bib:60-66]()

### 5.1 Matrix Factorization and Random Walks: A Unified View

A significant theoretical development came in 2018 with NetMF, which showed that many random walk-based methods (DeepWalk, LINE, PTE, node2vec) could be unified under a matrix factorization framework.

Key insights:
- Random walk methods implicitly factorize a matrix related to the network structure
- This unification provides theoretical understanding of why these methods work
- Enables more principled approach to method development

Sources: [nrl.bib:335-340]()

### 5.2 Survey Papers and Theoretical Understanding

Several comprehensive surveys have also contributed to the theoretical understanding and categorization of NRL methods:

| Year | Survey | Contribution |
|------|--------|--------------|
| 2017 | Goyal & Ferrara | Graph embedding techniques, applications, and performance |
| 2017 | Hamilton et al. | Representation learning on graphs: methods and applications |
| 2017 | Tu et al. | Network representation learning overview |
| 2018 | Zhang et al. | Comprehensive survey of NRL |
| 2017 | Cai et al. | Graph embedding: problems, techniques and applications |

These surveys have helped systematize the knowledge in the field and identify common principles.

Sources: [nrl.bib:226-232](), [nrl.bib:219-225](), [nrl.bib:233-242](), [nrl.bib:243-249](), [nrl.bib:250-256]()

## 6. Future Directions

The evolution of NRL methods continues, with several emerging trends suggesting future directions:

1. **Self-supervised learning approaches**: Reducing dependence on labeled data
2. **Graph neural networks beyond GCN**: More sophisticated architectures
3. **Dynamic and temporal embedding**: Better capturing network evolution
4. **Scalability to web-scale networks**: Methods for extremely large graphs
5. **Explainable embeddings**: Interpretable representation learning

These directions build on the foundations established by early methods while addressing more complex challenges.

Sources: [nrl.bib:219-225](), [nrl.bib:243-249]()

## 7. Summary of Major Evolutionary Trends

The evolution of NRL methods demonstrates a clear progression along several dimensions:

| Dimension | Early Methods | Intermediate | Advanced |
|-----------|---------------|--------------|----------|
| **Network Type** | Homogeneous | Attributed | Heterogeneous, Dynamic, Signed |
| **Technical Approach** | Random Walks | Matrix Factorization | Deep Learning, GNNs, GANs |
| **Theoretical Understanding** | Heuristic | Algorithm-focused | Unified Mathematical Frameworks |
| **Scalability** | Small-medium | Medium-large | Web-scale |
| **Information Used** | Structure | Structure + Attributes | Structure + Attributes + Labels + Temporal |

This progression reflects the field's response to increasingly complex network analysis requirements and the incorporation of advances from machine learning more broadly.

Sources: [nrl.bib:52-58](), [nrl.bib:68-74](), [nrl.bib:29-34](), [nrl.bib:335-340](), [nrl.bib:219-225](), [nrl.bib:243-249]()

---

