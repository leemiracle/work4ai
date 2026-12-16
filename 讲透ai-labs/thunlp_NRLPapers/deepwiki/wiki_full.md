# Page: Network Representation Learning and Network Embedding

# Network Representation Learning and Network Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces Network Representation Learning (NRL) and Network Embedding (NE), which are techniques for learning low-dimensional vector representations of nodes in networks. These embeddings capture the structural and semantic information of the network, enabling efficient analysis and machine learning on graph-structured data. This page provides an overview of the NRLPapers repository, the fundamental concepts of network embeddings, their architecture, model types, and applications.

For detailed information about specific model implementations, see [Network Embedding Models](#2). For applications of network embeddings, see [Applications of Network Embeddings](#3).

Sources: [README.md:1-6]()

## Overview of Network Embedding

Network embedding addresses the challenge of applying machine learning to graph-structured data by transforming graph nodes into vector representations while preserving the network's structural and semantic properties. This transformation allows traditional machine learning algorithms to be applied to various graph analysis tasks.

### Network Embedding Pipeline

**Network Embedding Process**

```mermaid
flowchart LR
    A["Network Data"] --> B["Embedding Models"]
    B --> C["Node Embeddings"]
    C --> D["Downstream Applications"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Processing"
        B
    end
    
    subgraph "Output"
        C
    end
    
    subgraph "Applications"
        D
    end
```

The basic pipeline in NRL/NE involves:
1. **Input**: Graph/network data (social networks, citation networks, etc.)
2. **Processing**: Application of embedding models that learn representations 
3. **Output**: Low-dimensional vector embeddings for each node
4. **Applications**: Using embeddings for downstream tasks like node classification, link prediction, etc.

Sources: [README.md:6-26]()

### Mathematical Foundation

Network embedding methods typically optimize objective functions that preserve various network properties:

- **Structural proximity**: Nodes with similar structural roles should have similar embeddings
- **Neighborhood similarity**: Connected nodes should have similar embeddings
- **Community membership**: Nodes in the same community should have similar embeddings
- **Attribute consistency**: Nodes with similar attributes should have similar embeddings (for attributed networks)

Sources: [README.md:120-160]()

## Taxonomy of Network Embedding Models

Network embedding models can be categorized based on the type of networks they are designed to handle:

**Network Embedding Model Taxonomy**

```mermaid
classDiagram
    EmbeddingModel <|-- BasicModel
    EmbeddingModel <|-- AttributedNetworkModel
    EmbeddingModel <|-- DynamicNetworkModel
    EmbeddingModel <|-- HeterogeneousNetworkModel
    EmbeddingModel <|-- BipartiteNetworkModel
    EmbeddingModel <|-- DirectedNetworkModel
    
    class EmbeddingModel{
        +learn_embeddings()
    }
    
    class BasicModel{
        +DeepWalk
        +LINE
        +node2vec
        +GraRep
        +SDNE
        +GCN
    }
    
    class AttributedNetworkModel{
        +TADW
        +ANRL
        +DANE
    }
    
    class DynamicNetworkModel{
        +DyRep
        +TIMERS
        +DynamicTriad
    }
    
    class HeterogeneousNetworkModel{
        +metapath2vec
        +HIN2Vec
        +SHNE
    }
    
    class BipartiteNetworkModel{
        +BINE
        +BiNE
    }
    
    class DirectedNetworkModel{
        +ATP
        +HOPE
        +SIDE
    }
```

Sources: [README.md:10-17](), [README.md:50-90](), [README.md:318-411](), [README.md:414-453](), [README.md:454-532](), [README.md:534-544](), [README.md:546-561]()

### Basic Models

Basic network embedding models work with simple homogeneous, undirected networks:

| Model | Year | Approach | Key Characteristics |
|-------|------|----------|---------------------|
| DeepWalk | 2014 | Random walk + Skip-gram | Pioneering work; uses random walks and word2vec |
| LINE | 2015 | Proximity-based | Preserves both 1st and 2nd order proximities |
| GraRep | 2015 | Matrix factorization | Captures high-order proximities |
| node2vec | 2016 | Biased random walk | Balances breadth/depth-first search strategies |
| SDNE | 2016 | Deep learning | Uses autoencoders to preserve non-linear structures |
| GCN | 2017 | Graph convolution | Applies convolution operations on graphs |

Sources: [README.md:120-160]()

### Technical Foundations

**Technical Approaches in Network Embedding**

```mermaid
flowchart TB
    %% Technical foundations
    Word2Vec["Word2Vec Technique"] --> DeepWalk["DeepWalk"]
    Word2Vec --> node2vec["node2vec"]
    Word2Vec --> metapath2vec["metapath2vec"]
    
    SVD["Singular Value Decomposition"] --> GraRep["GraRep"]
    SVD --> HOPE["HOPE"]
    
    AutoEncoder["Autoencoder Architecture"] --> SDNE["SDNE"]
    AutoEncoder --> DNGR["DNGR"]
    
    GConv["Graph Convolution"] --> GCN["GCN"]
    GConv --> GraphSAGE["GraphSAGE"]
    
    GAN["Generative Adversarial Networks"] --> GraphGAN["GraphGAN"]
    GAN --> NetGAN["NetGAN"]
```

Network embedding methods build upon various machine learning techniques:

1. **Word2Vec-based methods**: Many early methods (DeepWalk, node2vec) adapt techniques from natural language processing
2. **Matrix factorization**: Methods like GraRep factorize graph matrices to obtain embeddings
3. **Deep learning**: SDNE and other approaches use neural networks to capture complex patterns
4. **Graph neural networks**: GCN and related methods apply convolution operations to graph data
5. **Adversarial learning**: More recent methods employ GAN-based approaches

Sources: [README.md:120-160](), [README.md:180-187](), [README.md:249-297]()

### Specialized Network Embedding Models

The repository includes specialized embedding models for different types of networks:

1. **Attributed Network Models**: Handle networks where nodes have attributes/features
   - Examples: TADW, ANRL, DANE

2. **Dynamic Network Models**: Process networks that evolve over time
   - Examples: DyRep, TIMERS, DynamicTriad

3. **Heterogeneous Network Models**: Work with networks containing multiple types of nodes and edges
   - Examples: metapath2vec, HIN2Vec, SHNE

4. **Bipartite Network Models**: Designed for networks with two distinct node sets
   - Examples: BINE, BiNE

5. **Directed Network Models**: Account for edge directionality
   - Examples: ATP, HOPE, SIDE

Sources: [README.md:318-561]()

## Evolution of Network Embedding Methods

**Chronological Evolution of NRL Methods**

```mermaid
flowchart LR
    %% Early methods
    DeepWalk["DeepWalk (2014)"] --> node2vec["node2vec (2016)"]
    DeepWalk --> metapath2vec["metapath2vec (2017)"]
    DeepWalk --> struc2vec["struc2vec (2017)"]
    
    LINE["LINE (2015)"] --> SDNE["SDNE (2016)"]
    
    GraRep["GraRep (2015)"]
    
    SDNE --> GCN["GCN (2017)"]
    
    node2vec --> GraphSAGE["GraphSAGE (2017)"]
    
    GCN --> GAT["GAT (2018)"]
    
    %% Categories
    subgraph "Random-Walk-Based"
        DeepWalk
        node2vec
        metapath2vec
        struc2vec
    end
    
    subgraph "Deep-Learning-Based"
        SDNE
        GCN
        GAT
        GraphSAGE
    end
    
    subgraph "Matrix-Factorization"
        GraRep
    end
```

Network embedding approaches have evolved significantly over time:

1. **2014**: DeepWalk pioneered the use of random walks and Skip-gram for network embedding
2. **2015**: LINE and GraRep introduced direct optimization of node proximity
3. **2016**: node2vec enhanced random walks with flexible neighborhood sampling strategies; SDNE introduced deep autoencoders
4. **2017**: GCN established graph neural networks as a powerful paradigm
5. **2018-present**: Advanced methods incorporating attention mechanisms, adversarial learning, and specialized architectures for different network types

Sources: [README.md:120-160](), [README.md:180-310]()

## Applications of Network Embeddings

Network embeddings enable various applications across different domains:

**Applications of Network Embedding**

```mermaid
flowchart TD
    NE["Node Embeddings"]
    
    NE --> NLP["Natural Language Processing"]
    NE --> KG["Knowledge Graph"]
    NE --> SN["Social Network"]
    NE --> GC["Graph Clustering"]
    NE --> CD["Community Detection"]
    NE --> REC["Recommendation"]
    
    NLP --> WE["Word Embedding"]
    NLP --> TC["Text Classification"]
    
    KG --> KGC["Knowledge Graph Completion"]
    KG --> KGE["Knowledge Graph Embedding"]
    
    SN --> LP["Link Prediction"]
    SN --> NC["Node Classification"]
    
    REC --> RS["Recommender Systems"]
```

### Key Application Domains

1. **Natural Language Processing**
   - Word embeddings
   - Text classification
   - Document representation

2. **Knowledge Graphs**
   - Link prediction
   - Entity classification
   - Knowledge graph completion

3. **Social Networks**
   - Community detection
   - Influence analysis
   - User behavior prediction

4. **Recommendation Systems**
   - User-item recommendation
   - Collaborative filtering enhancement
   - Context-aware recommendations

5. **Graph Clustering and Community Detection**
   - Unsupervised node clustering
   - Community structure identification
   - Network visualization

Sources: [README.md:18-25](), [README.md:587-680](), [README.md:687-697]()

## Repository Structure

**NRLPapers Repository Organization**

```mermaid
flowchart TD
    Repo["NRLPapers Repository"]
    
    Repo --> README["README.md"]
    Repo --> BIB["nrl.bib"]
    Repo --> ENL["nrl.enl"]
    
    README --> Cat["Paper Categorization"]
    README --> Mod["Model Descriptions"]
    README --> App["Application Domains"]
    
    BIB --> Ref["Research References"]
    Ref --> RPapers["Research Papers"]
    
    ENL --> DB["Reference Database"]
    DB --> Meta["Paper Metadata"]
```

The NRLPapers repository is organized as follows:

1. **README.md**: Contains the structured overview of papers
   - Survey papers
   - Models categorized by network types
   - Applications in different domains

2. **Bibliography files**: 
   - nrl.bib: BibTeX format references
   - nrl.enl: EndNote library file

3. **OpenNE toolkit**:
   - Mentioned in README but hosted in a separate repository
   - Implements several popular NE/NRL models including DeepWalk, LINE, node2vec, GraRep, TADW, and GCN

Sources: [README.md:1-9]()

## Implementation Resources

The repository mentions [OpenNE](https://github.com/thunlp/openne), an open-source toolkit for Network Embedding/Network Representation Learning. This toolkit provides a standard framework for training and testing NE/NRL models, with implementations of several popular models:

- DeepWalk
- LINE
- node2vec
- GraRep
- TADW
- GCN

For users interested in implementing or experimenting with these models, the OpenNE toolkit provides a practical starting point.

Sources: [README.md:6-7]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the overall architecture of Network Representation Learning (NRL) and Network Embedding (NE) systems. It explains the end-to-end pipeline of how network data is processed to generate vector embeddings and subsequently utilized for downstream tasks. The primary focus is on the technical components and their interactions within NRL/NE frameworks. For information about specific embedding models, see [Network Embedding Models](#2).

## Core Architecture Components

Network Representation Learning systems follow a layered architecture that transforms graph/network data into usable vector embeddings. The system consists of four primary layers:

```mermaid
flowchart TD
    subgraph "1. Input Layer"
        A["Network Data"] --> |"Preprocessing"| B["Processed Graph"]
    end
    
    subgraph "2. Model Layer"
        B --> C["NRL/NE Models"]
    end
    
    subgraph "3. Embedding Layer"
        C --> D["Vector Embeddings"]
    end
    
    subgraph "4. Application Layer"
        D --> E["Downstream Applications"]
    end
```

Sources: [README.md:1-6]()

### Input Layer

The input layer handles network data in various formats and prepares it for processing by NRL models. Networks may come in different types, each requiring specialized handling:

```mermaid
classDiagram
    class NetworkData {
        +loadFromFile()
        +preprocess()
    }
    
    NetworkData <|-- BasicNetwork
    NetworkData <|-- AttributedNetwork
    NetworkData <|-- DynamicNetwork
    NetworkData <|-- HeterogeneousNetwork
    NetworkData <|-- BipartiteNetwork
    NetworkData <|-- DirectedNetwork
    
    class BasicNetwork {
        +adjacencyMatrix
        +edgeList
    }
    
    class AttributedNetwork {
        +adjacencyMatrix
        +nodeFeatures
    }
    
    class DynamicNetwork {
        +timeStampedEdges
        +temporalAdjacencyMatrices
    }
    
    class HeterogeneousNetwork {
        +multiTypeNodes
        +multiTypeEdges
        +metapaths
    }
    
    class BipartiteNetwork {
        +twoNodeSets
        +crossEdges
    }
    
    class DirectedNetwork {
        +directedEdges
        +asymmetricAdjacencyMatrix
    }
```

Sources: [README.md:10-16](), [README.md:50-317]()

### Model Layer

The model layer consists of various algorithms that transform network data into low-dimensional vector representations. These models can be categorized based on the type of networks they handle and their underlying techniques:

```mermaid
flowchart TD
    subgraph "Input Representations"
        A1["Adjacency Matrix"]
        A2["Edge List"]
        A3["Node Features"]
        A4["Random Walks"]
    end
    
    subgraph "Model Techniques"
        B1["Matrix Factorization"]
        B2["Deep Learning"]
        B3["Random Walk-based"]
        B4["Graph Neural Networks"]
    end
    
    subgraph "NRL Models"
        C1["DeepWalk"]
        C2["LINE"]
        C3["node2vec"]
        C4["GraRep"]
        C5["SDNE"]
        C6["GCN"]
        C7["TADW"]
        C8["metapath2vec"]
    end
    
    A1 --> B1
    A1 --> B2
    A2 --> B3
    A3 --> B2
    A4 --> B3
    
    B1 --> C4
    B2 --> C5
    B2 --> C6
    B3 --> C1
    B3 --> C3
    B3 --> C8
    B4 --> C6
    B1 --> C7
    A3 --> C7
```

Sources: [README.md:120-158](), [README.md:231-236](), [README.md:347-348](), [README.md:468-470]()

### Embedding Layer

The embedding layer manages the outputs of NRL models, which are low-dimensional vector representations of nodes, edges, or subgraphs. These embeddings capture the structural and semantic information of the original network.

```mermaid
flowchart LR
    subgraph "Network Elements"
        A1["Nodes"]
        A2["Edges"]
        A3["Subgraphs"]
    end
    
    subgraph "Embedding Space"
        B["d-dimensional vectors"]
    end
    
    subgraph "Properties Preserved"
        C1["Structural Proximity"]
        C2["Community Structure"]
        C3["Node Attributes"]
        C4["Network Dynamics"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
```

Sources: [README.md:120-130](), [README.md:231-232](), [README.md:151-152](), [README.md:415-445]()

### Application Layer

The application layer leverages the generated embeddings for various downstream tasks across different domains:

```mermaid
flowchart TD
    A["Node Embeddings"] --> B1["Node Classification"]
    A --> B2["Link Prediction"]
    A --> B3["Community Detection"]
    A --> B4["Graph Clustering"]
    A --> B5["Recommendation"]
    A --> B6["Knowledge Graph Completion"]
    A --> B7["Text Classification"]
    
    subgraph "Applications by Domain"
        B1
        B2
        B3
        B4
        B5
        B6
        B7
    end
```

Sources: [README.md:17-25](), [README.md:586-747]()

## Processing Pipeline

The end-to-end processing pipeline in NRL/NE systems consists of several steps that transform raw network data into embeddings and then into application-specific outputs:

```mermaid
flowchart LR
    A["Data Collection"] --> B["Data Preprocessing"]
    B --> C["Model Selection/Training"]
    C --> D["Embedding Generation"]
    D --> E["Embedding Evaluation"]
    E --> F["Downstream Application"]
    
    subgraph "Preprocessing Steps"
        B1["Graph Construction"]
        B2["Normalization"]
        B3["Feature Extraction"]
    end
    
    subgraph "Training Strategies"
        C1["Random Walk Generation"]
        C2["Matrix Factorization"]
        C3["Neural Network Training"]
    end
    
    subgraph "Evaluation Metrics"
        E1["Reconstruction Error"]
        E2["Task-specific Performance"]
        E3["Proximity Preservation"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    
    C --> C1
    C --> C2
    C --> C3
    
    E --> E1
    E --> E2
    E --> E3
```

Sources: [README.md:6](), [README.md:50-288]()

## Technical Approaches in NRL System Architecture

The underlying technical approaches used in NRL system implementations can be categorized into several main groups:

```mermaid
classDiagram
    class TechnicalApproach {
        +trainModel()
        +generateEmbeddings()
    }
    
    TechnicalApproach <|-- RandomWalkBased
    TechnicalApproach <|-- MatrixFactorizationBased
    TechnicalApproach <|-- DeepLearningBased
    TechnicalApproach <|-- GraphNeuralNetworks
    
    class RandomWalkBased {
        +generateWalks()
        +skipGramTraining()
        +Examples: DeepWalk, node2vec, metapath2vec
    }
    
    class MatrixFactorizationBased {
        +constructMatrix()
        +factorizeMatrix()
        +Examples: GraRep, HOPE, PTE
    }
    
    class DeepLearningBased {
        +defineNeuralArchitecture()
        +trainNetwork()
        +Examples: SDNE, DNGR, DANE
    }
    
    class GraphNeuralNetworks {
        +defineConvolutions()
        +aggregateNeighborhood()
        +Examples: GCN, GraphSAGE, GAT
    }
```

Sources: [README.md:120-158](), [README.md:126-130](), [README.md:154-155](), [README.md:232-236](), [README.md:335-341](), [README.md:93-95]()

## OpenNE Framework Architecture

The NRLPapers repository provides [OpenNE](https://github.com/thunlp/openne), an open-source toolkit for NE/NRL implementation. The architecture of OpenNE follows a modular design:

```mermaid
flowchart TD
    A["OpenNE Framework"] --> B["Data Module"]
    A --> C["Model Module"]
    A --> D["Evaluation Module"]
    A --> E["Utility Module"]
    
    subgraph "Implemented Models"
        C1["DeepWalk"]
        C2["LINE"]
        C3["node2vec"]
        C4["GraRep"]
        C5["TADW"]
        C6["GCN"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    C --> C6
    
    subgraph "Data Types"
        B1["Edge List"]
        B2["Adjacency Matrix"]
        B3["Node Features"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    
    subgraph "Evaluation Tasks"
        D1["Node Classification"]
        D2["Link Prediction"]
        D3["Visualization"]
    end
    
    D --> D1
    D --> D2
    D --> D3
```

Sources: [README.md:6]()

## Embedding Learning Process

The process of learning node embeddings in NRL systems typically follows this sequence:

```mermaid
sequenceDiagram
    participant Input as Network Data
    participant Processor as Model
    participant Output as Embeddings
    participant Application as Downstream Task
    
    Input->>Processor: Provide graph structure
    Input->>Processor: Provide node attributes (if available)
    Processor->>Processor: Initialize embeddings
    
    loop Learning Process
        Processor->>Processor: Sample node pairs/contexts
        Processor->>Processor: Update embeddings
        Processor->>Processor: Compute loss
        Processor->>Processor: Backpropagate
    end
    
    Processor->>Output: Generate final embeddings
    Output->>Application: Provide embeddings for tasks
    Application->>Application: Utilize embeddings for prediction/clustering
```

Sources: [README.md:120-158](), [README.md:231-236](), [README.md:335-341]()

## Model-specific Architectures

Different categories of NRL models implement different architectures:

### Random Walk-based Models

```mermaid
flowchart LR
    subgraph "DeepWalk Architecture"
        A1["Graph"] --> A2["Random Walks"]
        A2 --> A3["Skip-gram"]
        A3 --> A4["Node Embeddings"]
    end
    
    subgraph "node2vec Architecture"
        B1["Graph"] --> B2["Biased Walks"]
        B2 --> B3["Skip-gram"]
        B3 --> B4["Node Embeddings"]
    end
    
    subgraph "metapath2vec Architecture"
        C1["Heterogeneous Graph"] --> C2["Metapath-guided Walks"]
        C2 --> C3["Skip-gram with Negative Sampling"]
        C3 --> C4["Node Embeddings"]
    end
```

Sources: [README.md:120-122](), [README.md:231-232](), [README.md:344-346](), [README.md:468-470]()

### Deep Learning-based Models

```mermaid
flowchart TD
    subgraph "SDNE Architecture"
        A1["Graph"] --> A2["Adjacency Matrix"]
        A2 --> A3["Autoencoder"]
        A3 --> A4["1st & 2nd Order Proximity Preservation"]
        A4 --> A5["Node Embeddings"]
    end
    
    subgraph "GCN Architecture"
        B1["Graph"] --> B2["Node Features"]
        B1 --> B3["Adjacency Matrix"]
        B2 --> B4["Graph Convolution Layer"]
        B3 --> B4
        B4 --> B5["Hidden Layer"]
        B5 --> B6["Output Layer"]
        B6 --> B7["Node Embeddings"]
    end
```

Sources: [README.md:144-145](), [README.md:154-155]()

### Matrix Factorization-based Models

```mermaid
flowchart LR
    subgraph "GraRep Architecture"
        A1["Graph"] --> A2["k-step Probability Matrix"]
        A2 --> A3["SVD"]
        A3 --> A4["Node Embeddings"]
    end
    
    subgraph "HOPE Architecture"
        B1["Directed Graph"] --> B2["Asymmetric Proximity Matrix"]
        B2 --> B3["Generalized SVD"]
        B3 --> B4["Node Embeddings"]
    end
```

Sources: [README.md:126-128](), [README.md:550-552]()

## Comparison of Model Architectures by Network Type

| Network Type | Representative Models | Key Architectural Features |
|--------------|----------------------|----------------------------|
| Basic Network | DeepWalk, LINE, node2vec, GraRep, SDNE, GCN | Focus on preserving structural proximity |
| Attributed Network | TADW, ANRL, DANE | Incorporate node attributes into the embedding process |
| Dynamic Network | DyRep, TIMERS, DynamicTriad | Account for temporal evolution of networks |
| Heterogeneous Network | metapath2vec, HIN2Vec, SHNE | Handle multiple types of nodes and edges |
| Bipartite Network | BINE, BiNE | Specialized for two-part graphs |
| Directed Network | ATP, HOPE, SIDE | Preserve asymmetric relationships |

Sources: [README.md:10-16](), [README.md:52-318](), [README.md:347-408](), [README.md:410-453](), [README.md:455-530](), [README.md:534-544](), [README.md:546-560]()

## Implementation in OpenNE

The OpenNE toolkit implements several key NRL models with a consistent architecture:

```mermaid
classDiagram
    class Model {
        +train()
        +generate_embeddings()
        +save_embeddings()
        +load_embeddings()
    }
    
    Model <|-- DeepWalk
    Model <|-- LINE
    Model <|-- Node2Vec
    Model <|-- GraRep
    Model <|-- TADW
    Model <|-- GCN
    
    class DeepWalk {
        +random_walk()
        +skipgram()
    }
    
    class LINE {
        +edge_sampling()
        +update_embeddings()
    }
    
    class Node2Vec {
        +biased_walk()
        +skipgram()
    }
    
    class GraRep {
        +compute_transition_matrix()
        +svd_factorize()
    }
    
    class TADW {
        +matrix_factorization()
        +incorporate_text_features()
    }
    
    class GCN {
        +graph_convolution()
        +semi_supervised_learning()
    }
```

Sources: [README.md:6](), [README.md:120-122](), [README.md:129-130](), [README.md:344-346](), [README.md:126-128](), [README.md:347-348](), [README.md:154-155]()

## Summary

Network Representation Learning systems follow a layered architecture that transforms graph data into low-dimensional vector embeddings for various downstream applications. The key architectural components include the input layer, model layer, embedding layer, and application layer. Different models implement specific technical approaches such as random walks, matrix factorization, deep learning, or graph neural networks, each with its own strengths and suitable network types.

Sources: [README.md:1-25]()

---

# Page: Network Embedding Models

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

# Page: Basic Models

# Basic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document covers the fundamental network embedding models that form the foundation of Network Representation Learning (NRL). Basic models focus on embedding the structural information of homogeneous, undirected, and unattributed networks into low-dimensional vectors. These models serve as the cornerstone approaches upon which more specialized embedding techniques are built. For specialized models that handle attributed networks, see [Attributed Network Models](#2.2), for dynamic networks, see [Dynamic Network Models](#2.3), and for heterogeneous networks, see [Heterogeneous Network Models](#2.4).

Sources: [README.md:1-6](), [README.md:50-53]()

## Overview of Basic Network Embedding

Network embedding aims to transform nodes in a graph into low-dimensional vector representations while preserving network topology structure. These embeddings can then be used as features for downstream machine learning tasks such as node classification, link prediction, and community detection.

```mermaid
flowchart LR
    subgraph "Input"
        G["Network G=(V,E)"]
    end
    
    subgraph "Embedding Process"
        EM["Basic Embedding Models"]
    end
    
    subgraph "Output"
        VR["Node Embeddings
        (Low-dimensional vectors)"]
    end
    
    subgraph "Applications"
        NC["Node Classification"]
        LP["Link Prediction"]
        CD["Community Detection"]
        RC["Recommendation"]
    end
    
    G --> EM
    EM --> VR
    VR --> NC
    VR --> LP
    VR --> CD
    VR --> RC
```

Sources: [README.md:5-6](), [README.md:120-132]()

## Categories of Basic Models

Basic network embedding models can be categorized based on their technical approaches:

```mermaid
classDiagram
    class "Network Embedding Models" {
        +learn_embeddings()
    }
    
    class "Random Walk-based" {
        +Generate walks
        +Apply word2vec
        +DeepWalk
        +node2vec
        +struc2vec
    }
    
    class "Matrix Factorization-based" {
        +Construct proximity matrix
        +Factorize matrix
        +GraRep
        +HOPE
    }
    
    class "Deep Learning-based" {
        +Neural network architecture
        +SDNE
        +DNGR
        +GCN
    }
    
    class "Edge Sampling-based" {
        +Sample edge relationships
        +Optimize proximity
        +LINE
    }
    
    "Network Embedding Models" <|-- "Random Walk-based"
    "Network Embedding Models" <|-- "Matrix Factorization-based"
    "Network Embedding Models" <|-- "Deep Learning-based"
    "Network Embedding Models" <|-- "Edge Sampling-based"
```

Sources: [README.md:120-132](), [README.md:231-237](), [README.md:125-129](), [README.md:144-155]()

## Key Basic Models

### DeepWalk (2014)

DeepWalk was the first algorithm to apply word2vec techniques from natural language processing to network embedding. It treats random walks on graphs as the equivalent of sentences and nodes as words.

**Key features:**
- Uses uniform random walks to sample node sequences
- Applies Skip-gram model on these walks to learn node embeddings
- Captures higher-order proximity information in the network

```mermaid
flowchart LR
    subgraph "DeepWalk Process"
        direction LR
        A["Input Graph"] --> B["Generate Random Walks"]
        B --> C["Apply SkipGram Model"]
        C --> D["Node Embeddings"]
    end
```

Sources: [README.md:120-121](), [nrl.bib:52-58]()

### LINE (2015)

LINE (Large-scale Information Network Embedding) explicitly preserves both first-order and second-order proximities in networks.

**Key features:**
- First-order proximity: direct connections between nodes
- Second-order proximity: nodes sharing similar neighbors
- Scales to large-scale networks with millions of nodes
- Uses edge sampling for optimization

```mermaid
flowchart TB
    subgraph "LINE Model"
        A["Network"] --> B["First-order Proximity
                           (Direct Links)"]
        A --> C["Second-order Proximity
                 (Shared Neighbors)"]
        B --> D["Optimize Joint Objective"]
        C --> D
        D --> E["Node Embeddings"]
    end
```

Sources: [README.md:129-130](), [nrl.bib:68-74]()

### node2vec (2016)

node2vec extends DeepWalk by using biased random walks that provide a balance between breadth-first and depth-first graph exploration strategies.

**Key features:**
- Introduces parameters p (return parameter) and q (in-out parameter) to control walk strategy
- Flexible exploration of neighborhoods
- Can preserve both homophily (community structure) and structural equivalence (roles in graph)

```mermaid
flowchart LR
    subgraph "node2vec Walk Strategy"
        A["Starting Node"] --> B["Current Node"]
        B -->|"p: Return Parameter"| A
        B -->|"q: In-out Parameter"| C["Explore Further"]
        B --> D["Explore Locally"]
    end
```

Sources: [README.md:344-345](), [nrl.bib:13-19]()

### GraRep (2015)

GraRep (Graph Representations with Global Structural Information) explicitly models higher-order proximities by factorizing different powers of the adjacency matrix.

**Key features:**
- Captures global structural information
- Defines different k-step relations (where k is the number of steps between nodes)
- Uses Singular Value Decomposition (SVD) for dimensionality reduction
- Combines multiple k-step representations

```mermaid
flowchart TB
    subgraph "GraRep Process"
        A["Input Graph"] --> B["Construct k-step
                               Probability Matrices"]
        B --> C["Apply Matrix Factorization
                 (SVD)"]
        C --> D["Concatenate Embeddings
                 from Different k-steps"]
        D --> E["Final Node Embeddings"]
    end
```

Sources: [README.md:126-127](), [nrl.bib:5-11]()

### SDNE (2016)

SDNE (Structural Deep Network Embedding) uses deep autoencoders to preserve both first-order and high-order network proximities.

**Key features:**
- Uses deep autoencoder architecture
- Joint optimization of first-order and second-order proximity
- Captures highly non-linear network structures
- Semi-supervised architecture

```mermaid
flowchart TB
    subgraph "SDNE Architecture"
        A["Adjacency Matrix Row"] --> B["Encoder"]
        B --> C["Bottleneck Layer
                 (Embeddings)"]
        C --> D["Decoder"]
        D --> E["Reconstructed
                 Adjacency Row"]
        
        F["First-order Proximity"] --> G["Joint Loss Function"]
        E --> G
    end
```

Sources: [README.md:144-145](), [nrl.bib:97-103]()

### GCN (2017)

GCN (Graph Convolutional Networks) adapts convolutional neural networks to graph structures for semi-supervised learning.

**Key features:**
- Directly operates on graph structure
- Layer-wise propagation rule based on spectral graph convolutions
- Can incorporate node features
- End-to-end differentiable model

```mermaid
flowchart LR
    subgraph "Graph Convolutional Network"
        A["Graph + Features"] --> B["Graph Convolution Layer 1"]
        B --> C["Graph Convolution Layer 2"]
        C --> D["Node Embeddings"]
    end
```

Sources: [README.md:153-154](), [nrl.bib:29-34]()

## Chronological Evolution of Basic Models

The field of network embedding has evolved from shallow embedding methods to more sophisticated deep learning approaches.

```mermaid
flowchart LR
    subgraph "Evolution Timeline"
        direction LR
        A["2014: DeepWalk
           (Random Walks)"] --> B["2015: LINE
                                   (1st & 2nd Order
                                   Proximities)"]
        A --> C["2015: GraRep
                 (Matrix Factorization)"]
        
        B --> D["2016: node2vec
                 (Biased Random Walks)"]
        B --> E["2016: SDNE
                 (Deep Autoencoders)"]
        
        D --> F["2017: GCN
                 (Graph Convolutions)"]
        E --> F
    end
```

Sources: [README.md:120-154](), [README.md:231-237]()

## Matrix Factorization Perspective

Many basic network embedding methods can be unified under a matrix factorization framework, as shown in [Qiu et al. (2018)](#249).

```mermaid
flowchart TB
    subgraph "Matrix Factorization Perspective"
        A["Network Data"] --> B["Construct Proximity Matrix
                               (e.g., Adjacency, Laplacian)"]
        B --> C["Factorize Matrix
                 M ≈ UV^T"]
        C --> D["U, V as Node Embeddings"]
        
        E["DeepWalk, node2vec, LINE"] --> F["Implicitly Factorize
                                             Specific Matrices"]
        F --> G["Unified Understanding"]
    end
```

Sources: [README.md:249-250]()

## Implementation in OpenNE

The Basic Models are implemented in OpenNE, an open-source toolkit for Network Embedding/Network Representation Learning.

```mermaid
flowchart TD
    subgraph "OpenNE Implementation"
        A["OpenNE Framework"] --> B["DeepWalk Implementation"]
        A --> C["LINE Implementation"]
        A --> D["node2vec Implementation"]
        A --> E["GraRep Implementation"]
        A --> F["SDNE Implementation"]
        A --> G["GCN Implementation"]
    end
```

Sources: [README.md:6]()

## Comparison of Basic Models

| Model | Year | Approach | Preserves | Complexity | Uses Node Features |
|-------|------|----------|-----------|------------|-------------------|
| DeepWalk | 2014 | Random walks + Skip-gram | Higher-order proximity | O(|V|) | No |
| LINE | 2015 | Edge sampling + Optimization | 1st & 2nd order proximity | O(|E|) | No |
| GraRep | 2015 | Matrix factorization | Global k-step proximity | O(|V|²) | No |
| node2vec | 2016 | Biased random walks + Skip-gram | Flexible neighborhood proximity | O(|V|) | No |
| SDNE | 2016 | Deep autoencoders | 1st & 2nd order proximity | O(|V|²) | No |
| GCN | 2017 | Graph convolution | Local neighborhood structure | O(|E|) | Yes |

Sources: [README.md:120-154](), [nrl.bib:52-58](), [nrl.bib:68-74](), [nrl.bib:5-11](), [nrl.bib:13-19](), [nrl.bib:97-103](), [nrl.bib:29-34]()

## Extensions and Enhancements

Several papers in the repository focus on enhancing basic models through various techniques:

- HARP: Hierarchical representation learning [README.md:189-190]()
- GraphGAN: Adversarial learning for network embedding [README.md:186-187]()
- Neural Network-based matrix factorization [README.md:249-250]()
- Graph attention mechanisms [README.md:93-94]()

Sources: [README.md:186-190](), [README.md:249-250](), [README.md:93-94]()

## Summary

Basic models form the foundation of network representation learning. They pioneered different approaches for capturing structural information in embeddings, evolving from shallow methods like DeepWalk and LINE to more sophisticated architectures like SDNE and GCN. These models have set the stage for more specialized embedding approaches for different types of networks and continue to influence the development of new techniques.

Sources: [README.md:1-6](), [README.md:120-154]()

---

# Page: Attributed Network Models

# Attributed Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document provides a technical overview of attributed network models in the context of Network Representation Learning (NRL) and Network Embedding (NE). Attributed network models extend basic network embedding approaches by incorporating node attributes alongside graph structural information. For information about basic network embedding models that only use topological information, see [Basic Models](#2.1). For models dealing with changing networks over time, see [Dynamic Network Models](#2.3).

## What are Attributed Networks?

Attributed networks (also called feature-rich networks) are graphs where nodes are associated with attribute information beyond just their connections. These attributes can include text content, user profiles, image features, or any other metadata associated with nodes.

```mermaid
flowchart LR
    subgraph "Attributed Network"
        Node1["Node 1\nAttributes: [0.2, 0.5, 0.1]"] --- Node2["Node 2\nAttributes: [0.7, 0.3, 0.9]"]
        Node1 --- Node3["Node 3\nAttributes: [0.1, 0.8, 0.4]"]
        Node2 --- Node4["Node 4\nAttributes: [0.9, 0.2, 0.3]"]
        Node3 --- Node4
    end
```

Sources: [README.md:319-408]()

## Core Challenge

The fundamental challenge in attributed network embedding is effectively combining two distinct information sources:

1. **Network Structure**: The topological information captured by links between nodes
2. **Node Attributes**: Features or properties associated with each node

Successful attributed network models must preserve both attribute similarity and structural proximity in the embedding space.

```mermaid
flowchart TD
    subgraph "Input"
        SN["Structural Network Data"]
        NA["Node Attributes"]
    end
    
    subgraph "Process"
        ANE["Attributed Network Embedding Model"]
    end
    
    subgraph "Output"
        NV["Node Vector Representations"]
    end
    
    SN --> ANE
    NA --> ANE
    ANE --> NV
```

Sources: [README.md:347-348](), [README.md:338-339]()

## Key Methods in Attributed Network Embedding

### TADW: Text-Associated DeepWalk

TADW is one of the pioneering methods for attributed network embedding, focusing on incorporating text information with network structure. It was proposed by Yang et al. in 2015 and formulates network embedding as a matrix factorization problem.

Key characteristics:
- Theoretically proves that DeepWalk implicitly factorizes a matrix
- Incorporates text features into the factorization framework
- Jointly learns representations that capture both network structure and textual content

```mermaid
flowchart LR
    subgraph "TADW Framework"
        direction LR
        DW["DeepWalk Matrix\n(Structure)"]
        TF["Text Features\n(Attributes)"]
        MF["Matrix Factorization"]
        Emb["Node Embeddings"]
        
        DW --> MF
        TF --> MF
        MF --> Emb
    end
```

Sources: [README.md:347-348](), [nrl.bib:112-117]()

### ANRL: Attributed Network Representation Learning

ANRL uses deep neural networks to learn node embeddings by jointly modeling network structure and node attributes. It employs a neighbor enhancement autoencoder to reconstruct both structural context and node attributes.

Key components:
- Neighbor-enhanced autoencoder for capturing structural information
- Attribute-encoding component for handling node features
- Joint optimization to preserve both structural and attribute proximity

```mermaid
flowchart TD
    subgraph "ANRL Architecture"
        A["Network Structure"] --> NE["Neighbor Enhancement"]
        B["Node Attributes"] --> AE["Attribute Encoder"]
        NE --> JL["Joint Learning Module"]
        AE --> JL
        JL --> E["Embedding Layer"]
        E --> D["Decoder"]
        D --> R["Reconstructed Data"]
    end
```

Sources: [README.md:338-339]()

### DANE: Deep Attributed Network Embedding

DANE leverages deep autoencoders to learn representations that preserve both attribute and structure information. It uses two separate autoencoders with a consistency constraint to ensure the learned embeddings are consistent across both information sources.

```mermaid
flowchart TD
    subgraph "DANE Framework"
        S["Structure Data"] --> SAE["Structure Autoencoder"]
        A["Attribute Data"] --> AAE["Attribute Autoencoder"]
        SAE --> SE["Structure Embedding"]
        AAE --> AE["Attribute Embedding"]
        SE --> C["Consistency Constraint"]
        AE --> C
        C --> F["Final Embedding"]
    end
```

Sources: [README.md:335-336](), [README.md:580]()

### Other Significant Approaches

#### RECT: Network Embedding with Completely-Imbalanced Labels

RECT addresses the challenge of learning embeddings when labels are completely imbalanced, meaning only a small subset of nodes have labels and these labels may be skewed.

Sources: [README.md:320-321]()

#### AANE: Accelerated Attributed Network Embedding

AANE uses a distributed optimization approach to efficiently learn embeddings for large-scale attributed networks.

Sources: [README.md:376]()

#### PRRE: Personalized Relation Ranking Embedding

PRRE learns embeddings that can capture personalized ranking relationships between nodes, considering both network structure and attributes.

Sources: [README.md:356-357]()

#### RSDNE: Relaxed Similarity and Dissimilarity

RSDNE explores embedding learning from completely-imbalanced labels using relaxed similarity and dissimilarity preservation.

Sources: [README.md:359-360]()

## Comparison of Major Attributed Network Models

| Model | Year | Primary Approach | Attribute Types | Scalability |
|-------|------|------------------|-----------------|-------------|
| TADW  | 2015 | Matrix Factorization | Text | Medium |
| DANE  | 2018 | Deep Autoencoders | Various | Medium |
| ANRL  | 2018 | Deep Neural Networks | Various | High |
| AANE  | 2017 | Distributed Optimization | Various | Very High |
| PRRE  | 2018 | Ranking-based Learning | Various | Medium |
| RECT  | 2020 | Imbalanced Label Learning | Various | Medium |

Sources: [README.md:319-408]()

## Technical Architecture of Attributed Network Models

The general architecture of attributed network embedding models follows this pattern:

```mermaid
flowchart TD
    subgraph "Input Layer"
        A["Adjacency Matrix"] 
        X["Attribute Matrix"]
    end
    
    subgraph "Embedding Layer"
        subgraph "Structure Module"
            SM1["Structure Encoder"]
            SM2["Structure Proximity Preservation"]
        end
        
        subgraph "Attribute Module"
            AM1["Attribute Encoder"]
            AM2["Attribute Similarity Preservation"]
        end
        
        subgraph "Fusion Module"
            FM["Information Fusion Mechanism"]
        end
    end
    
    subgraph "Output Layer"
        Z["Node Embedding Matrix"]
    end
    
    A --> SM1
    SM1 --> SM2
    X --> AM1
    AM1 --> AM2
    SM2 --> FM
    AM2 --> FM
    FM --> Z
```

Sources: [README.md:338-339](), [README.md:335-336]()

## Applications of Attributed Network Embedding

Attributed network embedding methods are particularly valuable for:

1. **Node Classification**: Predicting node labels using both structural position and attribute information
2. **Link Prediction**: Forecasting missing or future connections with enhanced accuracy from attribute data
3. **Anomaly Detection**: Identifying outlier nodes that deviate from normal patterns in both connections and attributes
4. **Recommendation Systems**: Generating more accurate recommendations using both network connections and item/user attributes
5. **Community Detection**: Discovering communities that share both connection patterns and attribute similarities

```mermaid
flowchart LR
    subgraph "Attributed Network Embedding"
        ANE["Node Embeddings\nwith Attribute Information"]
    end
    
    ANE --> NC["Node Classification"]
    ANE --> LP["Link Prediction"]
    ANE --> AD["Anomaly Detection"]
    ANE --> RS["Recommendation"]
    ANE --> CD["Community Detection"]
```

Sources: [README.md:362-363](), [README.md:365](), [README.md:323-324](), [README.md:675-676]()

## Challenges and Open Problems

Despite significant advances, attributed network embedding still faces several challenges:

1. **Scalability**: Many methods struggle with very large attributed networks
2. **Heterogeneous Attributes**: Handling different types of attributes (text, numerical, categorical) simultaneously
3. **Noisy Attributes**: Dealing with noise or missing values in attributes
4. **Attribute Selection**: Determining which attributes are most relevant for embedding
5. **Dynamic Attributes**: Incorporating attributes that change over time
6. **Theoretical Understanding**: Developing a deeper theoretical foundation for attribute-structure fusion

## Relationship to Other Network Embedding Approaches

Attributed network embedding bridges the gap between pure structural embedding methods and traditional feature-based machine learning:

```mermaid
flowchart LR
    BNE["Basic Network Embedding\n(Structure Only)"] --> ANE["Attributed Network Embedding\n(Structure + Attributes)"]
    ANE --> HNE["Heterogeneous Network Embedding\n(Multiple Node/Edge Types)"]
    ANE --> DNE["Dynamic Network Embedding\n(Temporal Evolution)"]
```

Sources: [README.md:10-17]()

## Implementation Considerations

When implementing attributed network embedding models, consider:

1. **Attribute Preprocessing**: Normalizing, encoding, or embedding attributes before integration
2. **Weighting Mechanism**: Determining the relative importance of structure vs. attributes
3. **Embedding Dimension**: Selecting appropriate dimension based on network size and attribute complexity
4. **Evaluation Protocol**: Using metrics that assess both structural and attribute preservation
5. **Computational Resources**: Many deep learning-based approaches require significant computational power

## Conclusion

Attributed network embedding represents an important advancement in network representation learning by incorporating rich node attribute information alongside structural patterns. These models produce more informative and discriminative embeddings for downstream machine learning tasks, especially in scenarios where both node properties and connection patterns contain valuable information.

---

# Page: Dynamic Network Models

# Dynamic Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document explains dynamic network models in the context of Network Representation Learning (NRL) and Network Embedding (NE). Unlike static network models that generate fixed embeddings (see [Basic Models](#2.1)), dynamic network models capture evolving network structures that change over time. These models are essential for applications where temporal information is critical, such as social network evolution, user behavior prediction, and temporal link prediction.

Sources: [README.md:410-453]()

## Core Concepts in Dynamic Network Models

Dynamic network models address a fundamental limitation of traditional network embedding techniques: their inability to handle networks that evolve over time. In real-world scenarios, networks are rarely static - nodes join or leave, edges form or disappear, and attributes change.

```mermaid
flowchart LR
    subgraph "Static Network Embedding"
        A["Static Network"] --> B["Embedding Model"] --> C["Fixed Embeddings"]
    end

    subgraph "Dynamic Network Embedding"
        D["Network at t₁"] --> E["Dynamic\nEmbedding Model"] --> F["Embeddings at t₁"]
        G["Network at t₂"] --> E --> H["Embeddings at t₂"]
        I["Network at t₃"] --> E --> J["Embeddings at t₃"]
    end
```

Dynamic network models typically handle temporal evolution through one of these approaches:

1. **Discrete-time models**: Capture network snapshots at different timestamps
2. **Continuous-time models**: Model network evolution as a continuous process
3. **Incremental update models**: Efficiently update embeddings when network changes

Sources: [README.md:415-430]()

## Key Dynamic Network Models

The NRLPapers repository includes several significant dynamic network embedding models:

### DynamicTriad

DynamicTriad models dynamic networks by capturing the triadic closure process - a social phenomenon where two nodes connected to a common third node are likely to form a connection.

```mermaid
flowchart TB
    subgraph "DynamicTriad Model Architecture"
        direction TB
        subgraph "Temporal Modeling"
            T["Triadic Closure Process"] --> TC["Temporal Smoothness"]
        end
        
        subgraph "Embedding Learning"
            L["Loss Function"] --> TS["Triad Structure Loss"]
            L --> TT["Temporal Transition Loss"]
        end
        
        T --> L
        
        subgraph "Output"
            TS --> DE["Dynamic Embeddings"]
            TT --> DE
        end
    end
```

DynamicTriad captures how triangles form in a network over time, leveraging this pattern to model network evolution and generate time-sensitive embeddings.

Sources: [README.md:418-420]()

### TIMERS

TIMERS (TIme-aware Method for Embeddings with Restartable SVD) is an error-bounded approach for efficiently updating network embeddings when the network structure changes, avoiding full recomputation.

```mermaid
flowchart LR
    subgraph "TIMERS Framework"
        A["Network at t₁"] --> B["Initial SVD\nComputation"]
        C["Network Change\nDetection"] --> D["Error Accumulation"]
        D -- "Error < Threshold" --> E["Incremental Update"]
        D -- "Error > Threshold" --> F["SVD Restart"]
        E --> G["Updated Embeddings"]
        F --> G
    end
```

TIMERS addresses the computational efficiency challenge in dynamic networks by intelligently deciding when to perform full recomputation versus incremental updates.

Sources: [README.md:424-426]()

### DyRep

DyRep is a representation learning framework for dynamic graphs that models two types of temporal dynamics:

1. **Communication dynamics**: Interactions between existing nodes
2. **Structural dynamics**: Evolution of the network structure itself

```mermaid
flowchart TD
    subgraph "DyRep Model"
        direction TB
        A["Temporal Point\nProcess"] --> B["Temporal Attention"]
        B --> C["Temporal Node\nEmbeddings"]
        
        subgraph "Event Types"
            D["Communication\nEvents"]
            E["Topological\nEvents"]
        end
        
        D --> A
        E --> A
    end
```

DyRep uniquely models both communication patterns and structural evolution in a unified framework, making it particularly effective for highly dynamic networks.

Sources: [README.md:430-432]()

### NetWalk

NetWalk is designed specifically for anomaly detection in dynamic networks, combining random walk-based embeddings with deep neural networks.

```mermaid
flowchart LR
    subgraph "NetWalk Architecture"
        A["Dynamic Network"] --> B["Random Walk\nGeneration"]
        B --> C["Deep Autoencoder"]
        C --> D["Dynamic Node\nEmbeddings"]
        D --> E["Anomaly Detection\nModule"]
    end
```

NetWalk continuously updates embeddings as the network evolves, making it suitable for detecting anomalous patterns in streaming network data.

Sources: [README.md:442-444]()

## Applications of Dynamic Network Models

Dynamic network models have several important applications:

### Temporal Link Prediction

Predicting future connections between nodes based on the evolution of the network, crucial for recommendation systems and social network analysis.

### User Behavior Modeling

Models like "Predicting Dynamic Embedding Trajectory in Temporal Interaction Networks" focus on predicting how users will interact with entities over time.

```mermaid
flowchart LR
    subgraph "Temporal User Behavior Modeling"
        A["User Interaction\nHistory"] --> B["Dynamic\nEmbedding Model"]
        B --> C["User Trajectory\nPrediction"]
        C --> D["Future Behavior\nPrediction"]
    end
```

Sources: [README.md:451-452]()

### Anomaly Detection in Dynamic Networks

NetWalk and similar models can identify unusual patterns in evolving networks, useful for fraud detection, network security, and system monitoring.

Sources: [README.md:442-444]()

## Challenges and Considerations

Implementing dynamic network models presents several challenges:

1. **Computational efficiency**: Updating embeddings frequently without recomputing from scratch
2. **Temporal granularity**: Determining the appropriate time scale for network evolution
3. **Evolution patterns**: Capturing different types of evolutionary patterns (gradual vs. abrupt)
4. **Model evaluation**: Assessing model performance in the context of evolving networks

## Comparison of Dynamic Network Models

| Model | Key Feature | Temporal Approach | Main Application |
|-------|-------------|-------------------|------------------|
| DynamicTriad | Triadic closure process | Discrete-time snapshots | Social network evolution |
| TIMERS | Error-bounded SVD updates | Incremental updates | Efficient embedding updates |
| DyRep | Communication and structural dynamics | Continuous-time process | Complex temporal patterns |
| NetWalk | Random walks with deep learning | Stream processing | Anomaly detection |
| DepthLGP | Out-of-sample node embedding | Inductive learning | Handling new nodes |

Sources: [README.md:415-453]()

## Implementation Considerations

When implementing dynamic network models, consider these factors:

1. **Data preprocessing**: How to prepare temporal network data (snapshots, timestamps, etc.)
2. **Update frequency**: How often to update embeddings based on network changes
3. **Memory requirements**: Storing historical embeddings or network states
4. **Evaluation protocols**: Methods for evaluating model performance over time

```mermaid
flowchart TB
    subgraph "Dynamic Network Embedding Pipeline"
        A["Temporal Network\nData Collection"] --> B["Data\nPreprocessing"]
        B --> C["Temporal Splitting"]
        C --> D["Dynamic Embedding\nModel Selection"]
        D --> E["Training and\nParameter Tuning"]
        E --> F["Embedding Update\nStrategy"]
        F --> G["Downstream\nTask Application"]
    end
```

Sources: [README.md:410-453]()

## Conclusion

Dynamic network models represent a significant advancement over static embedding approaches by capturing the temporal evolution of networks. Models like DynamicTriad, TIMERS, and DyRep address different aspects of network dynamics and are suited for various applications. As networks increasingly represent temporal phenomena, these models will continue to grow in importance for tasks requiring time-aware network representations.

---

# Page: Heterogeneous Network Models

# Heterogeneous Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



This document explains heterogeneous network models in the context of Network Representation Learning (NRL) and Network Embedding (NE). Heterogeneous networks contain multiple types of nodes and/or edges, making them more complex but more expressive than homogeneous networks. For information about basic network embedding models for homogeneous networks, see [Basic Models](#2.1). For models handling networks with evolving structures over time, see [Dynamic Network Models](#2.3).

## What are Heterogeneous Networks?

Heterogeneous networks (also called heterogeneous information networks or HINs) are networks where nodes and edges can be of different types. This is in contrast to homogeneous networks where all nodes and edges are of the same type.

### Comparison of Network Types

```mermaid
graph TD
    subgraph "Homogeneous Network"
        A1["User A"] --- B1["User B"]
        B1 --- C1["User C"]
        C1 --- D1["User D"]
        A1 --- D1
    end
    
    subgraph "Heterogeneous Network"
        A2["User"] -- "friends_with" --> B2["User"]
        B2 -- "posts" --> C2["Content"]
        A2 -- "likes" --> C2
        D2["Group"] -- "contains" --> A2
        D2 -- "contains" --> B2
        E2["Topic"] -- "relates_to" --> C2
    end
```

Sources: [README.md:454-524]()

## Key Challenges in Heterogeneous Network Embedding

Embedding heterogeneous networks presents several unique challenges:

1. **Type Diversity**: Different node and edge types have different semantic meanings and structural roles
2. **Complex Relationships**: Multiple types of relationships must be preserved in the embedding space
3. **Metapath Semantics**: Paths connecting different node types (metapaths) carry important semantic information
4. **Fusion of Information**: Need to combine structure, type, and content information effectively

## Core Heterogeneous Network Embedding Approaches

### Metapath-based Approaches

A metapath is a path that connects different types of nodes through specific types of edges, representing a composite relation. Metapath-based approaches use these paths to guide the embedding process.

#### metapath2vec

metapath2vec extends DeepWalk to heterogeneous networks by using metapath-guided random walks to capture semantic relationships between different node types.

```mermaid
graph LR
    subgraph "metapath2vec Architecture"
        A["1. Define Metapath<br>(e.g., Author-Paper-Venue-Paper-Author)"] --> B["2. Generate Metapath-guided<br>Random Walks"]
        B --> C["3. Apply Skip-gram Model<br>to Learn Node Embeddings"]
        C --> D["4. Output Vector<br>Representations"]
    end
```

Sources: [README.md:469-470]()

#### HIN2Vec

HIN2Vec learns node embeddings by capturing rich meta-path based relationships in heterogeneous networks through multi-task learning.

```mermaid
graph TD
    subgraph "HIN2Vec Architecture"
        A["Heterogeneous Network Input"] --> B["Sample Node Pairs<br>and Metapaths"]
        B --> C["Neural Network<br>Training"]
        C --> D["Multi-task Learning<br>(Predict Relationship Types)"]
        D --> E["Node & Metapath<br>Embeddings"]
    end
```

Sources: [README.md:511-512]()

### Semantic-aware Approaches

These approaches incorporate semantic content (like text or attributes) as well as structural information into the embedding process.

#### SHNE (Semantic-Associated Heterogeneous Network Embedding)

SHNE incorporates text or attribute information associated with nodes into the embedding process.

```mermaid
graph TD
    subgraph "SHNE Architecture"
        A["Heterogeneous Network"] --> B["Structural Information"]
        A --> C["Semantic Information<br>(Text, Attributes)"]
        
        B --> D["Structure Encoder"]
        C --> E["Semantic Encoder"]
        
        D --> F["Fusion Layer"]
        E --> F
        
        F --> G["Semantic-aware<br>Node Embeddings"]
    end
```

Sources: [README.md:471-472]()

### Geometric Approaches

These approaches use non-Euclidean embedding spaces to better capture hierarchical structures in heterogeneous networks.

#### Hyperbolic Heterogeneous Information Network Embedding

This approach uses hyperbolic space (rather than standard Euclidean space) to embed heterogeneous networks, which is better suited for hierarchical structures.

Sources: [README.md:459-460]()

### Relation Structure-aware Approaches

These approaches focus specifically on modeling and preserving the complex relation structures in heterogeneous networks.

## Key Models and Characteristics

| Model | Year | Key Features | Publication | Key Innovation |
|-------|------|-------------|-------------|----------------|
| metapath2vec | 2017 | Metapath-guided random walks | KDD | First to use metapaths to guide random walks |
| HIN2Vec | 2017 | Multi-task learning approach | CIKM | Joint learning of node and metapath embeddings |
| SHNE | 2019 | Semantic content incorporation | WSDM | Integration of text data with network structure |
| Hyperbolic HIN | 2019 | Non-Euclidean geometry | AAAI | Use of hyperbolic space for hierarchical structures |
| Relation Structure-Aware | 2019 | Relation structure modeling | AAAI | Focus on relation structures between nodes |
| ActiveHNE | 2019 | Active learning approach | IJCAI | Selective sampling for efficient learning |

Sources: [README.md:456-472](), [README.md:507-517]()

## General Architecture for Heterogeneous Network Embedding

Most heterogeneous network embedding methods follow this general pipeline:

```mermaid
flowchart TD
    A["Heterogeneous Network Input"] --> B["Network Analysis"]
    B --> B1["Metapath Extraction"]
    B --> B2["Type Information Processing"] 
    B --> B3["Content Feature Extraction"]
    
    B1 & B2 & B3 --> C["Embedding Generation"]
    C --> C1["Node Type-Specific Encoders"]
    C --> C2["Relation-Aware Learning"]
    
    C1 & C2 --> D["Unified Embedding Space"]
    
    D --> E["Applications"]
    E --> E1["Node Classification"]
    E --> E2["Link Prediction"]
    E --> E3["Recommendation"]
    E --> E4["Community Detection"]
```

Sources: [README.md:454-524]()

## Recent Developments and Advanced Models

### Graph Neural Networks for Heterogeneous Networks

Recent models have extended graph neural networks to heterogeneous networks:

- **HetGNN**: Heterogeneous Graph Neural Network (2019)
- **Metapath-guided Heterogeneous Graph Neural Network** (2019)

Sources: [README.md:498-500](), [README.md:504-505]()

### Adversarial Learning Approaches

Adversarial learning has been applied to heterogeneous network embedding:

- **Adversarial Learning on Heterogeneous Information Networks** (2019)

Sources: [README.md:495-496]()

### Complex Applications

Heterogeneous network models have been applied to increasingly complex real-world problems:

- **Drug Trafficker Identification in Darknet Markets** (2019)
- **Intent Recommendation Systems** (2019)
- **Personalized Citation Recommendation** (2018)

Sources: [README.md:507-508](), [README.md:504-505](), [README.md:486-487]()

## Comparison with Other Network Models

### Heterogeneous vs. Attributed Networks

While heterogeneous networks focus on different node/edge types, attributed networks focus on nodes with rich feature information. Some models address both challenges:

- **Representation Learning for Attributed Multiplex Heterogeneous Network** (2019)

Sources: [README.md:492-493]()

### Heterogeneous vs. Dynamic Networks

Heterogeneous networks focus on type diversity, while dynamic networks focus on temporal evolution. Few models address both aspects simultaneously.

## Summary

Heterogeneous network models capture the complexity of real-world networks with multiple types of nodes and relationships. Key approaches include metapath-based methods, semantic-aware embeddings, and relation structure preservation. Leading models like metapath2vec, HIN2Vec, and SHNE provide different trade-offs in terms of semantic expressiveness, scalability, and ease of use. Recent advances include integration with graph neural networks and adversarial learning techniques.

Sources: [README.md:454-524]()

---

# Page: Bipartite Network Models

# Bipartite Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document explains network representation learning models specifically designed for bipartite networks. Bipartite networks are a special class of graphs where nodes can be divided into two distinct sets, with edges only connecting nodes between different sets, never within the same set. This page covers the key models, approaches, and applications of embedding techniques for bipartite networks.

For general network embedding techniques that aren't specialized for bipartite structures, see [Basic Models](#2.1). For models handling networks with node attributes, see [Attributed Network Models](#2.2).

Sources: [README.md:14-16]()

## Introduction to Bipartite Networks

Bipartite networks (also called bipartite graphs) have a unique structure where nodes belong to one of two disjoint sets, and edges only exist between nodes of different sets. This structure naturally appears in many real-world scenarios:

- User-item interactions (e.g., users and products they purchase)
- Author-paper networks (e.g., authors and papers they write)
- Drug-target interactions (e.g., drugs and protein targets)
- Actor-movie networks (e.g., actors and movies they appear in)

The following diagram illustrates the structure of a bipartite network:

```mermaid
graph TB
    subgraph "Type A Nodes"
        A1["A1"]
        A2["A2"]
        A3["A3"]
    end
    
    subgraph "Type B Nodes"
        B1["B1"]
        B2["B2"]
        B3["B3"]
        B4["B4"]
    end
    
    A1 --- B1
    A1 --- B2
    A2 --- B2
    A2 --- B3
    A3 --- B3
    A3 --- B4
```

Bipartite networks require specialized embedding techniques due to their unique structural properties. Standard network embedding methods often fail to properly capture the inherent bipartite structure and the heterogeneity between the two node types.

Sources: [README.md:534-544]()

## Challenges in Bipartite Network Embedding

Bipartite network embedding faces several unique challenges compared to general network embedding:

1. **Structural Constraint Preservation**: Embedding methods must preserve the bipartite structure constraint where connections only exist between different node types.

2. **Heterogeneous Node Types**: The two node sets often represent fundamentally different entities with different properties and distributions.

3. **Asymmetric Relationships**: The relationships between the two node types may be asymmetric in nature.

4. **Different Embedding Spaces**: Some approaches embed the two node types into different vector spaces, requiring techniques to relate these spaces.

```mermaid
flowchart LR
    subgraph "Challenges"
        C1["Structural\nConstraints"]
        C2["Node Type\nHeterogeneity"]
        C3["Asymmetric\nRelationships"]
        C4["Embedding\nSpace Design"]
    end
    
    subgraph "Bipartite Network Embedding"
        BNE["Bipartite\nNetwork\nEmbedding"]
    end
    
    C1 --> BNE
    C2 --> BNE
    C3 --> BNE
    C4 --> BNE
```

Sources: [README.md:534-544]()

## Key Bipartite Network Embedding Models

Several models have been developed specifically for embedding bipartite networks. The NRLPapers repository highlights three significant approaches:

### Collaborative Similarity Embedding

**Paper**: "Collaborative Similarity Embedding for Recommender Systems" (WWW 2019)

This approach focuses on embedding techniques for recommender systems, where user-item interactions form a natural bipartite network. The model captures both implicit and explicit collaborative similarity signals between users and items.

### Learning Node Embeddings in Interaction Graphs

**Paper**: "Learning Node Embeddings in Interaction Graphs" (CIKM 2017)

This model specifically addresses the challenges of learning embeddings in interaction graphs (a form of bipartite networks). It captures the unique properties of interaction data where nodes of different types interact.

### Hierarchical Representation Learning for Bipartite Graphs

**Paper**: "Hierarchical Representation Learning for Bipartite Graphs" (IJCAI 2019)

This approach introduces hierarchical representation learning techniques for bipartite graphs, potentially capturing multiple levels of structure in the bipartite network.

```mermaid
graph TD
    subgraph "Bipartite Network Embedding Models"
        CSE["Collaborative Similarity\nEmbedding\n(WWW 2019)"]
        LNEIG["Learning Node Embeddings\nin Interaction Graphs\n(CIKM 2017)"]
        HRLBG["Hierarchical Representation\nLearning for Bipartite Graphs\n(IJCAI 2019)"]
    end
    
    subgraph "Input: Bipartite Network"
        UsersA["Users/Type A"]
        ItemsB["Items/Type B"]
        UsersA --- ItemsB
    end
    
    subgraph "Output: Node Embeddings"
        EmbA["Type A Node\nEmbeddings"]
        EmbB["Type B Node\nEmbeddings"]
    end
    
    UsersA --> CSE
    ItemsB --> CSE
    UsersA --> LNEIG
    ItemsB --> LNEIG
    UsersA --> HRLBG
    ItemsB --> HRLBG
    
    CSE --> EmbA
    CSE --> EmbB
    LNEIG --> EmbA
    LNEIG --> EmbB
    HRLBG --> EmbA
    HRLBG --> EmbB
```

Sources: [README.md:535-543]()

## Common Approaches in Bipartite Network Embedding

Bipartite network embedding methods generally follow several common approaches:

### 1. Direct Bipartite Embedding

These methods directly learn embeddings from the bipartite structure:

- Preserve first-order and higher-order proximities between nodes
- Maintain the bipartite structural constraints
- Often use specialized objective functions to capture bipartite properties

### 2. Graph Projection Approaches

These methods transform the bipartite graph before embedding:

- Project the bipartite graph into two unipartite graphs (one for each node type)
- Apply standard network embedding methods to each projected graph
- Combine or align the resulting embeddings

### 3. Matrix Factorization Techniques

These methods leverage the natural matrix representation of bipartite networks:

- Represent the bipartite network as an adjacency matrix
- Apply matrix factorization to obtain low-dimensional embeddings
- Often incorporate regularization to capture network properties

```mermaid
flowchart TD
    subgraph "Bipartite Network"
        BG["Bipartite Graph"]
    end
    
    subgraph "Embedding Approaches"
        direction LR
        DBE["Direct Bipartite\nEmbedding"]
        GP["Graph Projection\nApproaches"]
        MF["Matrix Factorization\nTechniques"]
    end
    
    subgraph "Embeddings"
        NE["Node Embeddings"]
    end
    
    BG --> DBE
    BG --> GP
    BG --> MF
    
    DBE --> NE
    GP --> NE
    MF --> NE
```

Sources: [README.md:534-544]()

## Applications of Bipartite Network Embeddings

Bipartite network embeddings find applications in various domains, with recommender systems being the most prominent application.

### Recommender Systems

Bipartite networks naturally model user-item interactions, making bipartite network embedding techniques valuable for recommendation tasks:

- User-item preference prediction
- Collaborative filtering
- Cold-start recommendations
- Context-aware recommendations

### Other Applications

Beyond recommender systems, bipartite network embeddings are useful for:

- Link prediction in heterogeneous networks
- Node classification in bipartite settings
- Community detection in two-mode networks
- Knowledge graph completion
- Drug-target interaction prediction

The following table summarizes key applications and their corresponding bipartite network structures:

| Application | Type A Nodes | Type B Nodes | Edge Meaning |
|-------------|-------------|-------------|--------------|
| E-commerce Recommendation | Users | Products | Purchase/Rating |
| Scientific Collaboration | Authors | Papers | Authorship |
| Drug Discovery | Drugs | Protein Targets | Interaction |
| Social Media Analysis | Users | Content | Engagement |
| Knowledge Graphs | Entities | Relations | Semantic Connection |

Sources: [README.md:535-537](), [README.md:686-697]()

## Comparison with Other Network Embedding Approaches

Bipartite network embedding models differ from other network embedding approaches in several key aspects:

### vs. Basic Models

Unlike basic models like DeepWalk, LINE, or node2vec that treat all nodes uniformly, bipartite network embeddings explicitly account for the heterogeneity between two node types and the structural constraint that edges only exist between different types.

### vs. Heterogeneous Information Network Models

While both address heterogeneity, bipartite network models specifically focus on the two-type structure with inter-type connections only. Heterogeneous information network models handle more general cases with multiple node and edge types.

### vs. Directed Network Models

Bipartite network models focus on the two-mode structure rather than edge directionality. Some bipartite models may incorporate direction as an additional feature, but the primary focus remains on the bipartite structure.

```mermaid
graph LR
    subgraph "Network Embedding Models"
        BM["Basic Models"]
        ANM["Attributed Network\nModels"]
        DNM["Dynamic Network\nModels"]
        HINM["Heterogeneous\nInformation\nNetwork Models"]
        BNM["Bipartite Network\nModels"]
        DirNM["Directed Network\nModels"]
    end
    
    subgraph "Network Types"
        HG["Homogeneous\nGraphs"]
        AG["Attributed\nGraphs"]
        DG["Dynamic\nGraphs"]
        HIG["Heterogeneous\nInformation\nGraphs"]
        BiG["Bipartite\nGraphs"]
        DiG["Directed\nGraphs"]
    end
    
    HG --- BM
    AG --- ANM
    DG --- DNM
    HIG --- HINM
    BiG --- BNM
    DiG --- DirNM
```

Sources: [README.md:10-17](), [README.md:534-544]()

## Evaluation Metrics

Bipartite network embedding models are typically evaluated using metrics appropriate for their downstream applications:

### For Recommendation Tasks
- Precision@K
- Recall@K
- Mean Average Precision (MAP)
- Normalized Discounted Cumulative Gain (NDCG)

### For Link Prediction
- Area Under ROC Curve (AUC)
- Area Under Precision-Recall Curve (AUPR)
- Precision, Recall, F1-Score

### For Node Classification
- Accuracy
- Macro/Micro F1-Score

### For Embedding Quality
- Visualization quality (t-SNE, PCA)
- Clustering metrics (when ground truth communities are available)

Sources: [README.md:534-544](), [README.md:686-697]()

## Conclusion

Bipartite network embedding models provide specialized techniques for learning representations of networks with two distinct node types connected by edges. These models are particularly valuable for applications like recommender systems, where the bipartite structure naturally captures the interaction between users and items.

The field continues to evolve with new approaches that better preserve the unique structural properties of bipartite networks while generating high-quality embeddings that are useful for downstream tasks. As research progresses, we can expect further advances in capturing the complex patterns and relationships in bipartite networks.

Sources: [README.md:534-544]()

---

# Page: Directed Network Models

# Directed Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document provides a comprehensive overview of directed network embedding models, a specialized class of network representation learning techniques that account for edge directionality in networks. While basic network embedding models (see [Basic Models](#2.1)) treat networks as undirected graphs, many real-world networks (such as citation networks, web page links, and social media follows) have inherent directionality that conveys important structural information. Directed network models capture this asymmetric information to create more accurate embeddings.

Sources: [README.md:545-561]()

## Introduction to Directed Networks

Directed networks are characterized by edges with orientation, pointing from a source node to a target node. This directionality represents asymmetric relationships that cannot be properly captured by undirected models.

```mermaid
graph TD
    A["Node A"] -->|"Follows"| B["Node B"]
    B -->|"Cites"| C["Node C"]
    D["Node D"] -->|"Links to"| A
    
    subgraph "Undirected Representation"
        E["Node A"] --- F["Node B"]
        F --- G["Node C"]
        H["Node D"] --- E
    end
    
    subgraph "Directed Representation"
        I["Node A"] -->|"Follows"| J["Node B"]
        J -->|"Cites"| K["Node C"]
        L["Node D"] -->|"Links to"| I
    end
```

Common examples of directed networks include:

| Network Type | Nodes | Directed Edges | Example |
|--------------|-------|----------------|---------|
| Citation Network | Papers | Citations | Paper A cites Paper B |
| Social Network | Users | Follows | User A follows User B |
| Web Graph | Web Pages | Hyperlinks | Page A links to Page B |
| Email Network | Email Accounts | Emails | Person A emails Person B |
| Biological Network | Proteins | Interactions | Protein A activates Protein B |

Sources: [README.md:545-561]()

## Key Challenges in Directed Network Embedding

Directed network embedding faces several specific challenges:

1. **Asymmetric Preservation**: Capturing the asymmetric nature of relationships (A→B ≠ B→A)
2. **Transitivity Modeling**: Preserving multi-hop transitive relationships (A→B→C implies relationship between A and C)
3. **Role Distinction**: Differentiating between a node's role as a source versus as a target
4. **Sign Handling**: Managing both positive and negative relationships in signed directed networks

```mermaid
graph TD
    subgraph "Challenges in Directed Network Embedding"
        A1["Asymmetric<br/>Preservation"] --> B1["Embedding<br/>Space"]
        A2["Transitivity<br/>Modeling"] --> B1
        A3["Role<br/>Distinction"] --> B1
        A4["Sign<br/>Handling"] --> B1
    end
```

Sources: [README.md:546-560]()

## Core Directed Network Embedding Models

### ATP: Asymmetric Transitivity Preservation

ATP (Asymmetric Transitivity Preservation) focuses on preserving the asymmetric transitivity property in directed networks, where relationships between nodes follow asymmetric patterns.

```mermaid
flowchart LR
    subgraph "ATP Framework"
        A["Input:<br/>Directed<br/>Network"] --> B["Asymmetric<br/>Proximity<br/>Computation"]
        B --> C["Transitivity<br/>Preservation"]
        C --> D["Embedding<br/>Optimization"]
        D --> E["Output:<br/>Node<br/>Embeddings"]
    end
```

ATP was introduced by Sun et al. (2019) and builds upon the earlier work by Ou et al. (2016). It specifically addresses the challenge of preserving directed structures in the embedding space.

Sources: [README.md:546-551]()

### HOPE: High-Order Proximity Preserved Embedding

HOPE (High-Order Proximity preserved Embedding) focuses on capturing asymmetric relationships through matrix factorization techniques. It represents each node with two embedding vectors—one for its role as a source and another for its role as a target.

```mermaid
graph TD
    subgraph "HOPE Model Architecture"
        A["Adjacency Matrix"] --> B["High-order<br/>Proximity Matrix"]
        B --> C["SVD Decomposition"]
        C --> D1["Source Embeddings"]
        C --> D2["Target Embeddings"]
    end
```

HOPE implements various high-order proximity measures, including:
- Katz Index
- Rooted PageRank
- Common Neighbors
- Adamic-Adar

Sources: [README.md:550-551](), [nrl.bib:36-42]()

### SIDE: Representation Learning in Signed Directed Networks

SIDE extends directed network embedding to signed networks, where edges can be positive or negative (e.g., trust/distrust relationships).

```mermaid
flowchart TD
    subgraph "SIDE Model"
        A["Signed Directed<br/>Network"] --> B["Balance Theory<br/>Modeling"]
        A --> C["Status Theory<br/>Modeling"]
        B --> D["Network<br/>Embedding"]
        C --> D
        D --> E["Node<br/>Representations"]
    end
```

SIDE leverages both balance theory and status theory from social psychology to model complex signed directed relationships.

Sources: [README.md:556-557](), [nrl.bib:504-508]()

### "Bridge": Enhanced Signed Directed Network Embedding

Bridge extends the signed directed network embedding approach by incorporating additional information about structural balance and node roles.

```mermaid
flowchart LR
    subgraph "Bridge Model"
        A["Input:<br/>Signed Directed<br/>Network"] --> B["Structural<br/>Balance<br/>Analysis"]
        B --> C["Role-specific<br/>Embedding<br/>Learning"]
        C --> D["Output:<br/>Enhanced<br/>Embeddings"]
    end
```

Sources: [README.md:553-554]()

## Comparison of Directed Network Embedding Models

| Model | Key Feature | Preserves | Suitable For | Complexity |
|-------|-------------|-----------|--------------|------------|
| ATP | Asymmetric transitivity | Direct & indirect connections | General directed networks | Medium |
| HOPE | High-order proximity | Multi-hop relationships | Large sparse networks | Low |
| SIDE | Signed edge handling | Balance & status theory principles | Social networks with +/- relationships | High |
| Bridge | Enhanced structural balance | Triad formation patterns | Signed networks with complex structure | High |
| Statistical Manifold | Statistical properties | Distributional patterns | Probabilistic graphs | Medium |

```mermaid
graph TD
    subgraph "Model Selection Flow"
        A["Directed Network"] --> B{"Signed Edges?"}
        B -->|"Yes"| C{"Focus on<br/>Status Theory?"}
        B -->|"No"| D{"High-Order<br/>Proximity?"}
        
        C -->|"Yes"| E["SIDE"]
        C -->|"No"| F["Bridge"]
        
        D -->|"Yes"| G["HOPE"]
        D -->|"No"| H["ATP"]
    end
```

Sources: [README.md:546-560]()

## Applications of Directed Network Embedding

Directed network embedding models have been successfully applied to various domains:

1. **Citation Analysis**: Predicting future citations between academic papers
2. **Social Network Analysis**: Understanding follower-followee relationships
3. **Web Page Ranking**: Enhancing search engine algorithms 
4. **Recommendation Systems**: Providing personalized content recommendations
5. **Knowledge Graph Completion**: Predicting missing relationships

```mermaid
flowchart TD
    subgraph "Application Pipeline"
        A["Raw Directed<br/>Network Data"] --> B["Directed Network<br/>Embedding Model"]
        B --> C["Learned Node<br/>Representations"]
        C --> D1["Link Prediction"]
        C --> D2["Node Classification"]
        C --> D3["Recommendation"]
        C --> D4["Community Detection"]
        C --> D5["Visualization"]
    end
```

Sources: [README.md:584-732]()

## Integration with Other Network Embedding Approaches

Directed network embedding models can be integrated with other network embedding approaches to handle more complex network types:

```mermaid
flowchart TD
    A["Network Data"] --> B["Network Type Analysis"]
    
    B --> C1["Directed<br/>Structure"]
    B --> C2["Node<br/>Attributes"]
    B --> C3["Temporal<br/>Dynamics"]
    B --> C4["Heterogeneous<br/>Types"]
    
    C1 --> D1["Directed Network<br/>Models"]
    C2 --> D2["Attributed Network<br/>Models"]
    C3 --> D3["Dynamic Network<br/>Models"]
    C4 --> D4["Heterogeneous<br/>Network Models"]
    
    D1 --> E["Integrated<br/>Embedding<br/>Framework"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["Downstream<br/>Applications"]
```

| Integration Approach | Combined Models | Key Benefit |
|----------------------|-----------------|------------|
| Attributed Directed | ATP + ANRL | Captures both direction and node features |
| Dynamic Directed | HOPE + DyRep | Models evolving directed relationships |
| Heterogeneous Directed | SIDE + HIN2Vec | Handles multiple node/edge types with direction |
| Bipartite Directed | ATP + BiNE | Models directed flows between partite sets |

Sources: [README.md:546-560](), [README.md:318-409](), [README.md:410-452](), [README.md:453-532]()

## Conclusion

Directed network embedding models provide specialized approaches for capturing the asymmetric relationships inherent in many real-world networks. By preserving directionality, these models enable more accurate representations for applications like link prediction, node classification, and recommendation systems in directed networks.

The field continues to evolve with new methods that combine directional awareness with other network properties like attributes, dynamics, and heterogeneity, creating more comprehensive network representations.

Sources: [README.md:545-561]()

---

# Page: Applications of Network Embeddings

# Applications of Network Embeddings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the various application domains where network embeddings have been successfully deployed. It focuses on how the vector representations learned from network data are used to solve downstream tasks across different fields. For information about the specific embedding models and techniques, see [Network Embedding Models](#2).

Network embeddings transform graph-structured data into low-dimensional vector spaces while preserving network properties. These vector representations enable the application of traditional machine learning algorithms to complex network data, opening up a wide range of applications across multiple domains.

Sources: [README.md:17-25]()

## Overview of Application Domains

Network embeddings have been applied to diverse domains, each leveraging the learned representations in domain-specific ways. The following diagram illustrates the primary application areas covered in this document:

```mermaid
flowchart TD
    NE["Node Embeddings"]
    
    NE --> NLP["Natural Language Processing"]
    NE --> KG["Knowledge Graph Applications"]
    NE --> SN["Social Network Analysis"]
    NE --> GC["Graph Clustering"]
    NE --> CD["Community Detection"]
    NE --> REC["Recommendation Systems"]
    NE --> OA["Other Applications"]
    
    NLP --> WE["Word Embedding"]
    NLP --> TC["Text Classification"]
    NLP --> QR["Question Routing"]
    
    KG --> KGC["Knowledge Graph Completion"]
    KG --> REL["Relation Modeling"]
    
    SN --> LP["Link Prediction"]
    SN --> UA["User Alignment"]
    SN --> NC["Node Classification"]
    
    CD --> CP["Community Preservation"]
    CD --> CR["Community Representation"]
    
    REC --> IR["Item Recommendation"]
    REC --> UP["User Profiling"]
    
    OA --> FIN["Financial Applications"]
    OA --> MED["Medical Applications"]
    OA --> MOL["Molecular Applications"]
```

Sources: [README.md:585-757]()

## Application Pipeline

The general pipeline for applying network embeddings to downstream tasks follows a consistent pattern across domains. This process involves converting raw network data into embeddings and then using these embeddings for specific applications:

```mermaid
flowchart LR
    subgraph "Input Data"
        RN["Raw Network\nData"]
    end
    
    subgraph "Embedding Process"
        EM["Embedding Models\n(DeepWalk, LINE, node2vec, etc.)"]
        NE["Node Embeddings\n(Low-dimensional vectors)"]
    end
    
    subgraph "Application Layer"
        CL["Classification"]
        PR["Prediction"]
        CL2["Clustering"]
        REC["Recommendation"]
        RET["Retrieval"]
    end
    
    RN --> EM
    EM --> NE
    NE --> CL
    NE --> PR
    NE --> CL2
    NE --> REC
    NE --> RET
```

Sources: [README.md:120-135](), [README.md:231-250]()

## Natural Language Processing Applications

Network embeddings have transformed how we approach natural language processing tasks by modeling text as graph structures and leveraging those representations.

### Text Representation in Networks

In NLP applications, text is typically represented as heterogeneous networks where words, documents, and other textual elements form nodes with various relationships between them.

```mermaid
flowchart TD
    subgraph "Text Network Representation"
        W1["Word_1"] --- D1["Document_1"]
        W2["Word_2"] --- D1
        W2 --- D2["Document_2"]
        W3["Word_3"] --- D2
        W1 --- W2
        W2 --- W3
    end
    
    subgraph "Embedding Space"
        E1["Embedding_1"]
        E2["Embedding_2"]
        E3["Embedding_3"]
        E4["Embedding_4"]
        E5["Embedding_5"]
    end
    
    subgraph "NLP Applications"
        TC["Text Classification"]
        SS["Semantic Search"]
        QA["Question Answering"]
    end
    
    W1 --> E1
    W2 --> E2
    W3 --> E3
    D1 --> E4
    D2 --> E5
    
    E1 --> TC
    E2 --> TC
    E3 --> TC
    E4 --> SS
    E5 --> QA
```

### Key NLP Applications

1. **Predictive Text Embedding (PTE)**: Learns representations through large-scale heterogeneous text networks for various NLP tasks.

2. **Question Routing**: Personalized question routing via heterogeneous network embedding directs questions to appropriate experts based on embedding similarity.

3. **Context-Aware Network Embedding (CANE)**: Incorporates textual content with network structure for improved document embedding.

Sources: [README.md:587-593](), [README.md:592-593](), [README.md:159-160]()

## Knowledge Graph Applications

Knowledge graphs represent entities and their relationships in a structured form. Network embeddings provide a continuous representation of this discrete structure, enabling numerous applications.

### Knowledge Graph Embedding Applications

```mermaid
flowchart TD
    subgraph "Knowledge Graph"
        E1["Entity_1"] -- "relation_1" --> E2["Entity_2"]
        E2 -- "relation_2" --> E3["Entity_3"]
        E1 -- "relation_3" --> E4["Entity_4"]
    end
    
    subgraph "Embedding Space"
        V1["Vector_1"]
        V2["Vector_2"]
        V3["Vector_3"]
        V4["Vector_4"]
        VR1["Relation_Vector_1"]
        VR2["Relation_Vector_2"]
        VR3["Relation_Vector_3"]
    end
    
    subgraph "Applications"
        KGC["Knowledge Graph\nCompletion"]
        REP["Entity\nRepresentation"]
        QA["Question\nAnswering"]
        KGE["Knowledge Graph\nAlignment"]
    end
    
    E1 --> V1
    E2 --> V2
    E3 --> V3
    E4 --> V4
    
    V1 --> KGC
    V2 --> KGC
    V3 --> REP
    V4 --> QA
    VR1 --> KGE
    VR2 --> KGE
```

### Primary Applications

1. **Knowledge Graph Completion**: Predicts missing links in knowledge graphs using learned entity and relationship embeddings.

2. **Interaction Embeddings**: Models interactions between entities for both prediction and explanation in knowledge graphs.

3. **Shared Embedding Neural Networks**: Leverages shared parameters for comprehensive knowledge graph completion.

4. **Knowledge Graph Alignment**: Aligns different knowledge graphs through embedding space mapping using techniques like multi-hop neighborhood aggregation.

Sources: [README.md:595-613](), [README.md:597-598](), [README.md:600-601](), [README.md:612-613]()

## Social Network Applications

Social networks are inherently graph-structured, making them ideal candidates for network embedding techniques. These embeddings capture complex social relationships and enable various analytical tasks.

```mermaid
flowchart TD
    subgraph "Social Network"
        U1["User_1"] -- "friend" --> U2["User_2"]
        U2 -- "follow" --> U3["User_3"]
        U1 -- "interact" --> U4["User_4"]
        U3 -- "friend" --> U4
    end
    
    subgraph "User Embeddings"
        E1["Embedding_1"]
        E2["Embedding_2"]
        E3["Embedding_3"]
        E4["Embedding_4"]
    end
    
    subgraph "Applications"
        LP["Link\nPrediction"]
        UA["User\nAlignment"]
        CP["Community\nPreservation"]
        FS["Feature\nSelection"]
    end
    
    U1 --> E1
    U2 --> E2
    U3 --> E3
    U4 --> E4
    
    E1 --> LP
    E2 --> UA
    E3 --> CP
    E4 --> FS
```

### Key Social Network Applications

1. **User Alignment Across Networks**: Methods like MASTER (Multiple social networks, Attribute and STructure Embedding for Reconciliation) and MEgo2Vec align user identities across different social networks.

2. **Relationship Embedding**: TransConv and other methods model the diverse relationships between users in social networks.

3. **User Geolocation**: Semi-supervised approaches with Graph Convolutional Networks determine geographic locations of users based on their network patterns.

4. **Multiple Conditional Representations**: MCNE provides multiple conditional network representations of users in social networks, capturing different aspects of user behavior.

5. **Signed Network Analysis**: Special embedding techniques for handling networks with both positive and negative relationships (like trust/distrust networks).

Sources: [README.md:615-646](), [README.md:617-618](), [README.md:620-621](), [README.md:623-624](), [README.md:638-639]()

## Graph Clustering

Graph clustering identifies groups of nodes with similar properties or dense connections. Network embeddings enable advanced clustering by transforming the graph structure into a vector space where traditional clustering algorithms can be applied.

```mermaid
flowchart LR
    subgraph "Graph Structure"
        G["Original\nGraph"]
    end
    
    subgraph "Embedding Process"
        NE["Node\nEmbeddings"]
    end
    
    subgraph "Clustering Methods"
        SC["Spectral\nClustering"]
        MV["Multi-view\nClustering"]
        AE["Adversarial\nClustering"]
        VE["Variational\nEmbedding"]
    end
    
    subgraph "Applications"
        HIN["Heterogeneous\nInformation Networks"]
        CONN["Connectome\nAnalysis"]
        EC["Ensemble\nClustering"]
        GVC["Graph-based\nVisual Clustering"]
    end
    
    G --> NE
    NE --> SC
    NE --> MV
    NE --> AE
    NE --> VE
    
    SC --> HIN
    MV --> CONN
    AE --> EC
    VE --> GVC
```

### Notable Graph Clustering Applications

1. **Spectral Clustering in Heterogeneous Networks**: Adapts spectral clustering methods for heterogeneous networks using embedding techniques.

2. **Multi-view Clustering for Connectome Analysis**: Combines graph embedding with multi-view clustering for analyzing brain connectome data.

3. **Adversarial Graph Embedding for Ensemble Clustering**: Uses adversarial training to improve graph embeddings for ensemble clustering tasks.

4. **Variational Graph Embedding and Clustering**: Combines variational methods with Laplacian eigenmaps for joint embedding and clustering.

Sources: [README.md:648-659](), [README.md:649-650](), [README.md:652-653](), [README.md:655-656](), [README.md:658-659]()

## Community Detection

Community detection identifies densely connected groups within networks. Network embeddings enhance community detection by capturing latent community structures in the embedding space.

```mermaid
flowchart TD
    subgraph "Network Structure"
        N["Original\nNetwork"]
    end
    
    subgraph "Embedding Methods"
        NE["Network\nEmbedding"]
        CP["Community-Preserving\nEmbedding"]
        UF["Unified Framework"]
    end
    
    subgraph "Community Detection Approaches"
        MRF["Markov Random\nField"]
        IDC["Information Diffusion\nCascades"]
        MFNE["Multi-facet Network\nEmbedding"]
        AGNN["Attributed Graph\nNeural Networks"]
    end
    
    subgraph "Applications"
        SCD["Social Community\nDetection"]
        CA["Connectome\nAnalysis"]
        NP["Network\nPartitioning"]
        EO["End-to-End\nOptimization"]
    end
    
    N --> NE
    N --> CP
    N --> UF
    
    NE --> MRF
    CP --> IDC
    UF --> MFNE
    NE --> AGNN
    
    MRF --> SCD
    IDC --> CA
    MFNE --> NP
    AGNN --> EO
```

### Primary Community Detection Applications

1. **Markov Random Field with Network Embedding**: Incorporates network embeddings into MRF for improved community detection performance.

2. **Unified Framework for Detection and Representation**: Simultaneously performs community detection and learns network representations.

3. **COSINE**: Community-Preserving Social Network Embedding from Information Diffusion Cascades captures community structures from information flow.

4. **Attributed Network Community Detection**: Leverages node attributes along with structural information for more accurate community detection.

5. **End-to-End Learning and Optimization**: Uses network embeddings for end-to-end learning and optimization on graphs for community detection.

Sources: [README.md:661-685](), [README.md:663-664](), [README.md:666-667](), [README.md:669-670](), [README.md:676-677](), [README.md:684-685]()

## Recommendation Systems

Network embeddings have significantly enhanced recommendation systems by capturing complex relationships between users and items in a continuous vector space.

```mermaid
flowchart TD
    subgraph "User-Item Graph"
        U1["User_1"] --> I1["Item_1"]
        U1 --> I2["Item_2"]
        U2["User_2"] --> I2
        U2 --> I3["Item_3"]
        U3["User_3"] --> I1
        U3 --> I3
    end
    
    subgraph "Embedding Layer"
        UE1["User_Embedding_1"]
        UE2["User_Embedding_2"]
        UE3["User_Embedding_3"]
        IE1["Item_Embedding_1"]
        IE2["Item_Embedding_2"]
        IE3["Item_Embedding_3"]
    end
    
    subgraph "Recommendation Methods"
        GCN["Graph Convolutional\nNetworks"]
        POLY["Node Polysemy\nEmbedding"]
        DGAT["Dual Graph\nAttention Networks"]
    end
    
    subgraph "Applications"
        WS["Web-Scale\nRecommendation"]
        PR["Personalized\nRecommendation"]
        SR["Social\nRecommendation"]
    end
    
    U1 --> UE1
    U2 --> UE2
    U3 --> UE3
    I1 --> IE1
    I2 --> IE2
    I3 --> IE3
    
    UE1 --> GCN
    UE2 --> POLY
    UE3 --> DGAT
    IE1 --> GCN
    IE2 --> POLY
    IE3 --> DGAT
    
    GCN --> WS
    POLY --> PR
    DGAT --> SR
```

### Key Recommendation Applications

1. **Graph Convolutional Neural Networks for Web-Scale Systems**: Scales GCN approaches to handle web-scale recommendation problems with billions of items.

2. **Node Polysemy for Network Embedding**: Explores how a single vector may not be sufficient to capture the multiple facets of user preferences, introducing polysemous embeddings.

3. **Dual Graph Attention Networks**: Uses dual attention mechanisms to model multifaceted social effects in recommendation systems.

4. **IntentGC**: A scalable graph convolution framework that fuses heterogeneous information for recommendation purposes.

Sources: [README.md:687-696](), [README.md:689-690](), [README.md:692-693](), [README.md:695-696](), [README.md:501-502]()

## Other Specialized Applications

Network embeddings have found applications in numerous specialized domains beyond the main categories discussed above.

### Financial Applications

Financial systems can be modeled as networks, with network embeddings helping to detect fraudulent activities and model financial relationships.

- **Cash-out User Detection**: Uses attributed heterogeneous information networks with hierarchical attention mechanisms to identify potentially fraudulent users in financial systems.

### Healthcare and Medicine

Network embeddings have been applied to medical data for improved diagnosis, treatment planning, and medical knowledge organization.

- **Causal Graph Building**: Constructs causal graphs from medical literature and electronic medical records using network embedding techniques.
- **Connectome Analysis**: Applies network embedding to analyze brain connectivity networks for neurological research.

### Chemical and Molecular Applications

- **MolGAN**: An implicit generative model for small molecular graphs that uses network embeddings.
- **N-Gram Graph**: Simple unsupervised representation for graphs with applications to molecules.

### Additional Application Areas

1. **Adversarial Applications**: Researching both attacks on network embeddings and defense mechanisms.

2. **Graph Matching**: Comparing structural similarities between graphs using embedding techniques.

3. **Relational Reasoning**: Leveraging network structure for reasoning about relationships between entities.

4. **Author Disambiguation**: Distinguishing between authors with similar names in academic networks.

5. **E-commerce Applications**: Deep graph embedding for ranking optimization in e-commerce platforms.

Sources: [README.md:698-762](), [README.md:700-701](), [README.md:703-704](), [README.md:706-707](), [README.md:712-716](), [README.md:718-719](), [README.md:727-728](), [README.md:730-731](), [README.md:757-758]()

## Cross-Domain Application Patterns

Despite the diversity of application domains, network embeddings exhibit common patterns and techniques across different fields.

```mermaid
flowchart TD
    NE["Network Embedding\nTechniques"]
    
    NE --> ST["Structural\nTechniques"]
    NE --> AT["Attribute\nTechniques"]
    NE --> CT["Content\nTechniques"]
    
    ST --> STA["Structural\nApplications"]
    AT --> ATA["Attribute-based\nApplications"]
    CT --> CTA["Content-based\nApplications"]
    
    STA --> LP["Link Prediction"]
    STA --> CD["Community Detection"]
    STA --> NC["Node Classification"]
    
    ATA --> ND["Node Disambiguation"]
    ATA --> UA["User Alignment"]
    ATA --> ER["Entity Resolution"]
    
    CTA --> SC["Semantic Classification"]
    CTA --> REC["Recommendation"]
    CTA --> SR["Semantic Retrieval"]
    
    LP --> SN["Social Networks"]
    LP --> KG["Knowledge Graphs"]
    
    CD --> SN
    CD --> BN["Biological Networks"]
    
    NC --> SN
    NC --> CN["Citation Networks"]
    
    ND --> AN["Author Networks"]
    ND --> EN["Entity Networks"]
    
    UA --> MSN["Multiple Social Networks"]
    
    ER --> KG
    
    SC --> TN["Text Networks"]
    
    REC --> EC["E-commerce"]
    REC --> SS["Social Systems"]
    
    SR --> KG
    SR --> TN
```

### Transfer of Techniques Across Domains

1. **Structural Preservation Techniques**: Methods that preserve structural properties of networks are applicable across domains like social networks, biological networks, and knowledge graphs.

2. **Attribute Integration**: Approaches that combine network structure with node attributes benefit applications in user profiling, document classification, and entity resolution.

3. **Cross-Domain Knowledge Transfer**: Embedding techniques developed for one domain (e.g., social networks) can often be adapted to other domains (e.g., biological networks) with minimal modifications.

4. **Multi-Modal Fusion**: Combining multiple types of information (text, structure, attributes) in the embedding process enhances performance across various applications.

Sources: [README.md:120-135](), [README.md:231-250](), [README.md:319-408](), [README.md:454-532]()

## Conclusion

Network embeddings have revolutionized how we approach graph-structured data across numerous domains. By transforming complex network structures into continuous vector spaces, these techniques enable the application of traditional machine learning approaches to graph data. The wide range of applications—from natural language processing and knowledge graphs to social network analysis and recommendation systems—demonstrates the versatility and effectiveness of network embedding approaches.

As research in this field continues to advance, we can expect to see further refinement of embedding techniques and expansion into new application domains, continuing to bridge the gap between complex network structures and powerful machine learning algorithms.

Sources: [README.md:585-762]()

---

# Page: Natural Language Processing Applications

# Natural Language Processing Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



This document explains how Network Representation Learning (NRL) and Network Embedding (NE) techniques are applied to Natural Language Processing tasks. It focuses on the intersection between graph-based approaches and text analysis, illustrating how representing textual data as networks enables novel solutions to traditional NLP challenges.

For information about general network embedding models, see [Network Embedding Models](#2). For knowledge graph specific applications, see [Knowledge Graph Applications](#3.2).

## Text as Networks: Representation Approaches

Before applying network embedding techniques to text data, natural language must first be transformed into network structures. Different representation approaches capture various linguistic relationships:

```mermaid
graph TD
    subgraph "Text Data Representations"
        Text["Text Corpus"] --> WCN["Word Co-occurrence Network"]
        Text --> WDN["Word-Document Network"]
        Text --> WLN["Word-Label Network"]
        Text --> HTN["Heterogeneous Text Network"]
    end
    
    subgraph "Embedding Applications"
        WCN --> WE["Word Embeddings"]
        WDN --> DC["Document Classification"] 
        WLN --> TC["Text Classification"]
        HTN --> PTE["Predictive Text Embedding"]
    end
```

Sources: [README.md:587-593]()

## Key NLP Applications in Network Embedding

### Predictive Text Embedding (PTE)

PTE is a seminal approach that represents text as heterogeneous networks to learn high-quality word embeddings. It models three types of relationships: word-word, word-document, and word-label.

```mermaid
graph TD
    subgraph "PTE: Heterogeneous Text Network"
        Words["Word Nodes"] 
        Docs["Document Nodes"]
        Labels["Label Nodes"]
        
        Words --"co-occurrence"--> Words
        Words --"occurrence"--> Docs
        Words --"semantic indication"--> Labels
    end
    
    subgraph "Embedding Process"
        PTE["PTE Algorithm"] --> Obj["Objective Function"]
        Obj --> SGD["Stochastic Gradient Descent"]
        SGD --> Emb["Text Embeddings"]
    end
    
    Words --> PTE
    Docs --> PTE
    Labels --> PTE
```

PTE overcomes limitations of traditional word embedding methods by incorporating document and label information, producing embeddings that better capture semantic relationships for downstream NLP tasks.

Sources: [README.md:592-593](), [nrl.bib:60-66]()

### Personalized Question Routing

Question routing in community Q&A platforms leverages heterogeneous network embedding to match questions with users who have relevant expertise:

```mermaid
graph LR
    subgraph "Heterogeneous Q&A Network"
        Users["User Nodes"]
        Questions["Question Nodes"]
        Topics["Topic Nodes"]
        
        Users --"expertise"--> Topics
        Questions --"about"--> Topics
        Users --"answers"--> Questions
    end
    
    subgraph "Embedding & Routing"
        HNE["Heterogeneous Network Embedding"]
        UEmb["User Embeddings"]
        QEmb["Question Embeddings"]
        Sim["Similarity Calculation"]
        Route["Question Routing"]
    end
    
    Users --> HNE
    Questions --> HNE
    Topics --> HNE
    
    HNE --> UEmb
    HNE --> QEmb
    
    UEmb --> Sim
    QEmb --> Sim
    
    Sim --> Route
```

This approach models the complex relationships between users, questions, and topics in a unified embedding space, allowing for more effective expert finding and question routing.

Sources: [README.md:589-590]()

### Text-Associated Network Embedding

The TADW (Text-Associated DeepWalk) technique integrates textual content with network structures:

```mermaid
graph TD
    subgraph "Input"
        Net["Network Structure"] 
        Text["Text Features"]
    end
    
    subgraph "TADW Model"
        MF["Matrix Factorization"]
        W["Network Embeddings Matrix"]
        H["Text Feature Matrix"]
        M["Integration Matrix"]
    end
    
    subgraph "Applications"
        NC["Node Classification"]
        LP["Link Prediction"]
    end
    
    Net --> MF
    Text --> MF
    
    MF --> W
    MF --> H
    MF --> M
    
    W --> NC
    H --> NC
    M --> LP
```

TADW combines network structural information with text attributes to create more informative node representations, demonstrating significant improvements in downstream tasks.

Sources: [README.md:347-348]()

## Integration with Other Network Embedding Techniques

NLP applications in the repository leverage various network embedding approaches:

| NLP Task | Network Structure | Embedding Techniques | Notable Examples |
|----------|-------------------|----------------------|------------------|
| Word Embedding | Word Co-occurrence Networks | DeepWalk, LINE, node2vec | PTE |
| Text Classification | Word-Document Networks | TADW, PTE | Yang et al. (2015) |
| Question Routing | User-Question-Topic Networks | Heterogeneous Network Embedding | Li et al. (2019) |
| Social Relation Extraction | Attributed Social Networks | TransNet, CANE | Tu et al. (2017) |

Sources: [README.md:347-348](), [README.md:352-356](), [README.md:587-593]()

## Context-Aware Network Embedding for NLP

Context-aware network embedding (CANE) addresses a key limitation of traditional network embeddings by incorporating textual context when modeling relations:

```mermaid
graph TD
    subgraph "Network with Text"
        Nodes["Network Nodes"]
        Text["Textual Content"]
        Edges["Edge Relations"]
    end
    
    subgraph "CANE Architecture"
        TE["Text Encoder"]
        SA["Self-Attention"]
        CTX["Context Embedding"]
        STR["Structural Embedding"]
        COMB["Combined Embedding"]
    end
    
    subgraph "Applications"
        RM["Relation Modeling"]
        LP["Link Prediction"]
    end
    
    Nodes --> STR
    Text --> TE
    Edges --> CTX
    
    TE --> SA
    SA --> CTX
    
    CTX --> COMB
    STR --> COMB
    
    COMB --> RM
    COMB --> LP
```

CANE creates dynamic embeddings that vary based on the context of node interactions, significantly improving performance on relation modeling tasks.

Sources: [README.md:159-160]()

## Translation-Based Network Representation for NLP

TransNet extends translation-based embedding approaches (similar to those used in knowledge graphs) to extract social relations from networks with textual content:

```mermaid
graph LR
    subgraph "Social Network with Text"
        E1["Entity 1"] 
        R["Relation"]
        E2["Entity 2"]
        T["Text Content"]
    end
    
    subgraph "TransNet Model"
        V1["Entity 1 Vector"]
        VR["Relation Vector"]
        V2["Entity 2 Vector"]
        TE["Text Encoder"]
    end
    
    subgraph "Translation Principal"
        TRANS["V1 + VR ≈ V2"]
    end
    
    E1 --> V1
    R --> VR
    E2 --> V2
    T --> TE
    
    TE --> V1
    TE --> V2
    
    V1 --> TRANS
    VR --> TRANS
    V2 --> TRANS
    
    TRANS --> RE["Relation Extraction"]
```

TransNet leverages textual content to enhance social relation extraction, modeling relations as translations in the embedding space.

Sources: [README.md:353-354](), [nrl.bib:90-95]()

## Applications and Future Directions

Network embedding approaches to NLP offer several advantages over traditional methods:

1. **Integration of Structure and Content**: Combining network topology with textual features
2. **Contextual Relationships**: Capturing complex relationships beyond simple co-occurrence
3. **Multi-modal Learning**: Unifying different types of information in a single embedding space

As research progresses, we can expect further integration of deep learning techniques with network-based representations for NLP, creating more powerful models for text understanding and generation.

Sources: [README.md:1-25](), [README.md:587-593]()

---

# Page: Knowledge Graph Applications

# Knowledge Graph Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document describes the applications of Network Representation Learning (NRL) and Network Embedding (NE) techniques in the domain of knowledge graphs. It covers how various embedding methods are used to represent knowledge graph entities and relations in continuous vector spaces, and how these embeddings support downstream tasks such as knowledge graph completion and alignment. For applications in natural language processing, see [Natural Language Processing Applications](#3.1), and for social network applications, see [Social Network Applications](#3.3).

## Introduction to Knowledge Graphs

Knowledge graphs (KGs) are structured representations of real-world facts consisting of entities (nodes) and relations (edges) that form a directed graph. They store information in the form of triples: (head entity, relation, tail entity), such as (Albert Einstein, born_in, Germany). Knowledge graphs serve as the backbone of semantic systems and are used in applications ranging from search engines to question answering systems.

```mermaid
graph LR
    subgraph "Knowledge Graph Structure"
        E1["Entity1"] -->|"Relation1"| E2["Entity2"]
        E2 -->|"Relation2"| E3["Entity3"]
        E1 -->|"Relation3"| E4["Entity4"]
        E3 -->|"Relation4"| E4
        E2 -->|"Relation5"| E5["Entity5"]
    end
```

Sources: [README.md:595-611]()

## Knowledge Graph Embedding

Knowledge graph embedding (KGE) is the process of mapping entities and relations from a knowledge graph into continuous vector spaces while preserving the graph's structural and relational information. These embeddings capture semantic relationships and enable efficient computation for various downstream tasks.

```mermaid
flowchart LR
    KG["Knowledge Graph"] --> EmbeddingModel["Embedding Model"]
    EmbeddingModel --> EntityEmbeddings["Entity Embeddings"]
    EmbeddingModel --> RelationEmbeddings["Relation Embeddings"]
    
    EntityEmbeddings --> Applications["KG Applications"]
    RelationEmbeddings --> Applications
    
    subgraph "Embedding Models"
        TranslationModels["Translation Models\n(TransE, TransR)"]
        NeuralModels["Neural Network Models\n(NTN, ConvE)"]
        QuaternionModels["Quaternion Models\n(QuatE)"]
    end
    
    subgraph "Applications"
        KGC["Knowledge Graph Completion"]
        KGA["Knowledge Graph Alignment"]
        REL["Relation Prediction"]
        QA["Question Answering"]
    end
```

Sources: [README.md:595-611]()

## Key Knowledge Graph Tasks

### Knowledge Graph Completion

Knowledge graph completion aims to predict missing links (relations) between entities in a knowledge graph. This task is crucial as real-world knowledge graphs are inherently incomplete. Network embedding approaches to KG completion typically learn entity and relation embeddings, then use scoring functions to predict the likelihood of unseen triples.

```mermaid
flowchart TB
    subgraph "Knowledge Graph Completion"
        KG["Incomplete Knowledge Graph"] --> Embed["Embedding Model"]
        Embed --> Score["Score Function"]
        Score --> Predict["Predict Missing Links"]
        Predict --> Complete["Completed Knowledge Graph"]
    end
    
    subgraph "Example"
        T1["(Einstein, born_in, ?)"] --> R1["Embedding Look-up"]
        R1 --> F1["Scoring Function"]
        F1 --> P1["Predict: Germany"]
    end
```

Sources: [README.md:602-603](), [README.md:606-607]()

### Knowledge Graph Alignment

Knowledge graph alignment aims to find equivalent entities across different knowledge graphs. This is particularly important for integrating information from multiple sources. Network embedding approaches learn representations of entities from different KGs in a shared embedding space, then align entities based on their vector similarity.

```mermaid
flowchart LR
    subgraph "KG1"
        E1["Entity1"]
        E2["Entity2"]
        E3["Entity3"]
        E1 -->|"Relation1"| E2
        E2 -->|"Relation2"| E3
    end
    
    subgraph "KG2"
        E4["Entity4"]
        E5["Entity5"]
        E6["Entity6"]
        E4 -->|"Relation3"| E5
        E5 -->|"Relation4"| E6
    end
    
    KG1 --> Embed["Joint Embedding"]
    KG2 --> Embed
    
    Embed --> Align["Entity Alignment"]
    
    Align --> Result["Aligned Entities:
    (Entity1 ≡ Entity4)
    (Entity2 ≡ Entity5)"]
```

Sources: [README.md:612-614]()

## Network Embedding Methods for Knowledge Graphs

### Translation-based Methods

Translation-based methods model relations as translations in the embedding space. For a valid triple (h, r, t), the embedding of the tail entity t should be close to the embedding of the head entity h plus the relation embedding r.

```mermaid
graph LR
    subgraph "Translation-based Model (TransE)"
        H["Head Entity Vector"] --> Add["+ "]
        R["Relation Vector"] --> Add
        Add --> Result["≈ Tail Entity Vector"]
    end
```

Sources: [README.md:595-597]()

### Neural Network-based Methods

Neural network-based methods use sophisticated architectures to model the complex interactions between entities and relations. These include convolutional networks, graph convolutional networks, and recurrent structures for capturing sequential patterns.

```mermaid
flowchart TB
    subgraph "Neural Network-based KGE"
        Input["Entity & Relation Embeddings"] --> NN["Neural Network\n(GCN, ConvE, etc.)"]
        NN --> Output["Prediction Score"]
    end
```

Sources: [README.md:609-610]()

### Quaternion-based Methods

Quaternion-based methods represent entities and relations using quaternions (four-dimensional extensions of complex numbers) to capture richer interactions and dependencies between elements in the embedding space.

```mermaid
graph TD
    subgraph "Quaternion Knowledge Graph Embedding"
        QE["Quaternion Entity Embedding\n(w, x, y, z)"] --> QO["Quaternion Operations"]
        QR["Quaternion Relation Embedding\n(w', x', y', z')"] --> QO
        QO --> Score["Scoring Function"]
    end
```

Sources: [README.md:606-607]()

## Applications of Knowledge Graph Embeddings

### Prediction and Explanation

Knowledge graph embeddings not only facilitate prediction of missing links but also provide explanations for those predictions, which is crucial for building transparent AI systems.

```mermaid
flowchart LR
    subgraph "Prediction with Explanation"
        KGE["Knowledge Graph Embeddings"] --> Pred["Triple Prediction"]
        KGE --> Exp["Explanation Generation"]
        Pred --> Result["Predicted Triple with Explanation"]
        Exp --> Result
    end
```

Sources: [README.md:595-597]()

### Multi-hop Reasoning

Knowledge graph embeddings enable reasoning over multiple hops in the graph, allowing systems to answer complex queries that require traversing multiple relations.

```mermaid
flowchart TB
    subgraph "Multi-hop Reasoning in KGs"
        Q["Query: Where did Einstein's alma mater's founder live?"] --> Embed["KG Embeddings"]
        Embed --> Path1["Einstein → alma_mater → University"]
        Path1 --> Path2["University → founded_by → Founder"]
        Path2 --> Path3["Founder → lived_in → City"]
        Path3 --> Answer["Answer: City"]
    end
```

Sources: [README.md:612-614]()

## Challenges and Advances

### Handling Complex Queries

Recent advances focus on answering complex logical queries over knowledge graphs, going beyond simple triple prediction.

```mermaid
flowchart TB
    subgraph "Complex Query Answering"
        KG["Knowledge Graph"] --> Embed["KG Embeddings"]
        Embed --> QueryEngine["Query Processing Engine"]
        Query["Complex Query\n(Logical Operations)"] --> QueryEngine
        QueryEngine --> Answer["Query Answer"]
    end
```

Sources: [README.md:595-611]()

### Integrating External Information

Modern approaches integrate textual descriptions, images, and other external information with graph structure to enhance embedding quality.

```mermaid
flowchart TB
    subgraph "Multi-modal KG Embedding"
        KG["Knowledge Graph"] --> Fusion["Multi-modal Fusion"]
        Text["Text Descriptions"] --> Fusion
        Images["Visual Information"] --> Fusion
        Fusion --> Embed["Enhanced KG Embeddings"]
    end
```

Sources: [README.md:595-611]()

## Evaluation and Benchmarks

Knowledge graph embedding methods are typically evaluated on link prediction tasks using metrics such as Mean Rank (MR), Mean Reciprocal Rank (MRR), and Hits@k.

| Dataset      | Entities | Relations | Training Triples | Validation Triples | Test Triples |
|--------------|----------|-----------|------------------|-------------------|--------------|
| FB15k        | 14,951   | 1,345     | 483,142          | 50,000            | 59,071       |
| FB15k-237    | 14,541   | 237       | 272,115          | 17,535            | 20,466       |
| WN18         | 40,943   | 18        | 141,442          | 5,000             | 5,000        |
| WN18RR       | 40,943   | 11        | 86,835           | 3,034             | 3,134        |

Sources: [README.md:595-611]()

## Connection to Other NRL Applications

Knowledge graph embeddings are closely related to other network embedding techniques and can be integrated with methods for heterogeneous networks and text embeddings.

```mermaid
flowchart LR
    subgraph "NRL/NE Ecosystem"
        KGE["Knowledge Graph Embeddings"] <--> HetNE["Heterogeneous Network Embeddings"]
        KGE <--> TextE["Text Embeddings"]
        KGE <--> SocialNE["Social Network Embeddings"]
    end
```

Sources: [README.md:595-614]()

## Conclusion

Knowledge graph embeddings represent a significant application area for network representation learning, with numerous methods proposed to capture the complex semantics of entities and relations. These embeddings enable various downstream tasks such as link prediction, entity alignment, and question answering, making knowledge graphs more accessible and useful for intelligent applications.

Sources: [README.md:595-614]()

---

# Page: Social Network Applications

# Social Network Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document details how network embeddings are applied to analyze social relationships and predict user behavior in social networks. Network embedding techniques transform the complex structure of social networks into low-dimensional vector spaces, enabling various downstream applications. For information about network embedding models themselves, see [Network Embedding Models](#2), and for other application domains such as knowledge graphs or recommendation systems, see [Knowledge Graph Applications](#3.2) and [Recommendation Systems](#3.4).

Sources: [README.md:615-646]()

## Overview of Social Network Applications

Network embedding techniques transform the high-dimensional, sparse adjacency matrix representation of social networks into low-dimensional, dense vector representations. These embeddings preserve structural properties of the network while enabling efficient computation for various social network analysis tasks.

```mermaid
flowchart TD
    SN["Social Network Data"]
    NE["Network Embedding Models"]
    V["Vector Representations"]
    
    UA["User Alignment"]
    RM["Relationship Modeling"]
    LP["Link Prediction"]
    FS["Feature Selection"]
    CD["Community Detection"]
    GEO["User Geolocation"]
    
    SN --> NE
    NE --> V
    V --> UA
    V --> RM
    V --> LP
    V --> FS
    V --> CD
    V --> GEO
    
    subgraph "Input"
        SN
    end
    
    subgraph "Embedding Process"
        NE
        V
    end
    
    subgraph "Applications"
        UA
        RM
        LP
        FS
        CD
        GEO
    end
```

Sources: [README.md:615-646]()

## Key Application Areas

### Cross-Network User Alignment

User alignment (or user identity matching) aims to identify the same user across different social networks. This is challenging due to heterogeneous network structures and varying user behaviors across platforms.

```mermaid
flowchart LR
    SN1["Network 1"]
    SN2["Network 2"]
    
    NE1["Network Embedding 1"]
    NE2["Network Embedding 2"]
    
    SIM["Similarity Computation"]
    ALIGN["User Alignment"]
    
    subgraph "MASTER Framework"
        SN1 --> NE1
        SN2 --> NE2
        NE1 --> SIM
        NE2 --> SIM
        SIM --> ALIGN
    end
    
    ATTR["Attribute Information"]
    STRUCT["Structural Information"]
    
    ATTR --> NE1
    ATTR --> NE2
    STRUCT --> NE1
    STRUCT --> NE2
```

Several approaches have been developed:

1. **MASTER**: Integrates attribute and structure embedding for user reconciliation across networks
2. **MEgo2Vec**: Embeds matched ego networks (a user's immediate connections) for alignment
3. **Adversarial Learning**: Uses weakly-supervised adversarial methods to align users when labeled data is scarce

The alignment process typically involves:
- Embedding users from different networks into a shared vector space
- Computing similarity between user embeddings
- Identifying matching user pairs based on similarity scores

Sources: [README.md:626-630](), [README.md:617-618]()

### Relationship Modeling

Relationship modeling focuses on characterizing the nature and strength of connections between users in social networks.

```mermaid
flowchart TD
    SN["Social Network Data"]
    FE["Feature Extraction"]
    RE["Relationship Embedding"]
    APPS["Applications"]
    
    SN --> FE
    FE --> RE
    RE --> APPS
    
    subgraph "TransConv Features"
        STRUCT["Structural Features"]
        ATTR["Attribute Features"]
        INTER["Interaction Features"]
    end
    
    subgraph "Applications"
        PRED["Relationship Prediction"]
        REC["Recommendation"]
        SENTI["Sentiment Analysis"]
    end
    
    FE --> STRUCT
    FE --> ATTR
    FE --> INTER
    
    STRUCT --> RE
    ATTR --> RE
    INTER --> RE
    
    RE --> PRED
    RE --> REC
    RE --> SENTI
```

Key techniques include:

1. **TransConv**: Embeds relationships by incorporating interaction context
2. **Link Semantics**: Explores semantic meanings of links for more nuanced relationship modeling
3. **Multiple Conditional Network Representations (MCNE)**: Learns multiple representations for users based on different relationship contexts

Sources: [README.md:620-623](), [README.md:635-639]()

### Link Prediction

Link prediction aims to forecast the formation of new connections between users in social networks, useful for friend recommendations and network evolution analysis.

```mermaid
flowchart LR
    G["Social Graph"]
    SUB["Subgraph Extraction"]
    EMB["Subgraph Embedding"]
    MAT["Matrix Completion"]
    PRED["Link Prediction"]
    
    G --> SUB
    SUB --> EMB
    EMB --> MAT
    MAT --> PRED
    
    subgraph "Matrix Completion"
        OBS["Observed Links"]
        MISS["Missing Links"]
    end
    
    OBS --> MAT
    MAT --> MISS
```

Techniques include:

1. **Subgraph Embedding**: Extracts local subgraphs around node pairs and learns their embeddings
2. **Matrix Completion**: Formulates link prediction as a matrix completion problem using embeddings
3. **GANs**: Uses generative adversarial networks to model the underlying distribution of connections

Sources: [README.md:632-634]()

### Community Detection

Community detection identifies groups of users with dense internal connections and sparse external connections. Network embeddings facilitate this by:

```mermaid
flowchart TD
    SN["Social Network"]
    NE["Network Embedding"]
    CLUST["Clustering in Embedding Space"]
    COMM["Community Detection"]
    
    SN --> NE
    NE --> CLUST
    CLUST --> COMM
    
    subgraph "Network Embedding + MRF"
        FEAT["Node Features"]
        STRUCT["Structural Features"]
        REL["Relationship Features"]
        MRF["Markov Random Field"]
    end
    
    FEAT --> NE
    STRUCT --> NE
    NE --> MRF
    REL --> MRF
    MRF --> COMM
```

Key approaches include:

1. **NE-MRF**: Incorporating network embedding into Markov Random Field for improved community detection
2. **COSINE**: Community-preserving social network embedding that leverages information diffusion cascades
3. **Learning with Community Structural Information**: Explicitly incorporating community structure into the embedding process

Sources: [README.md:661-670](), [README.md:644-645]()

## Technical Framework and Implementation

The implementation of social network embedding applications follows a general pipeline:

```mermaid
flowchart LR
    DATA["Social Network Data"]
    PREP["Data Preprocessing"]
    EMB["Embedding Generation"]
    TASK["Task-Specific Layer"]
    OUT["Application Output"]
    
    DATA --> PREP
    PREP --> EMB
    EMB --> TASK
    TASK --> OUT
    
    subgraph "Embedding Models"
        BASIC["Basic Models\n(DeepWalk, LINE, node2vec)"]
        ATTR["Attributed Models\n(ANRL, DANE)"]
        HET["Heterogeneous Models\n(metapath2vec)"]
        SIGN["Signed Network Models"]
    end
    
    PREP --> BASIC
    PREP --> ATTR
    PREP --> HET
    PREP --> SIGN
    
    BASIC --> EMB
    ATTR --> EMB
    HET --> EMB
    SIGN --> EMB
```

The typical workflow involves:

1. **Data Collection and Preprocessing**: Preparing social network data, handling missing values, and normalizing features
2. **Model Selection**: Choosing appropriate embedding models based on the network characteristics and task requirements
3. **Embedding Generation**: Creating low-dimensional representations of users and relationships
4. **Task-Specific Processing**: Applying specialized algorithms for specific social network applications
5. **Evaluation and Deployment**: Assessing performance and implementing the application

Sources: [README.md:617-646]()

## Special Considerations for Social Networks

### Handling Signed Networks

Social networks often contain both positive (friendship) and negative (antagonism) relationships, requiring specialized embedding techniques.

```mermaid
flowchart TD
    SN["Signed Social Network"]
    DECOMP["Network Decomposition"]
    POS["Positive Network"]
    NEG["Negative Network"]
    SIGN_EMB["Signed Network Embedding"]
    APPS["Applications"]
    
    SN --> DECOMP
    DECOMP --> POS
    DECOMP --> NEG
    POS --> SIGN_EMB
    NEG --> SIGN_EMB
    SIGN_EMB --> APPS
    
    subgraph "Feature Selection"
        FEAT_EXT["Feature Extraction"]
        UNSUP_SEL["Unsupervised Selection"]
    end
    
    SIGN_EMB --> FEAT_EXT
    FEAT_EXT --> UNSUP_SEL
    UNSUP_SEL --> APPS
```

Key techniques include:

1. **Unsupervised Feature Selection**: Selecting relevant features in signed networks without labeled data
2. **SIDE**: Representation learning specifically designed for signed directed networks
3. **"Bridge"**: Enhanced embedding approach for signed directed network representation

Sources: [README.md:640-642](), [README.md:553-557]()

### Multi-Network and Cross-Platform Analysis

Analyzing user behavior across multiple social platforms requires specialized embedding techniques:

```mermaid
flowchart TD
    SN1["Social Network 1"]
    SN2["Social Network 2"]
    ALIGN["Network Alignment"]
    JOINT["Joint Embedding Space"]
    APPS["Cross-Network Applications"]
    
    SN1 --> ALIGN
    SN2 --> ALIGN
    ALIGN --> JOINT
    JOINT --> APPS
    
    subgraph "MCNE Framework"
        COND["Conditional Embedding"]
        MULT["Multiple Representations"]
        CONST["Consistency Constraints"]
    end
    
    JOINT --> COND
    COND --> MULT
    MULT --> CONST
    CONST --> APPS
```

Key techniques include:

1. **MCNE**: Multiple conditional network representations for social networks
2. **Cross-Graph Embedding**: Joint link prediction and network alignment across multiple graphs
3. **Domain Adaptive Network Embedding (DANE)**: Transfers knowledge between different social network domains

Sources: [README.md:635-639](), [README.md:576-580]()

## Case Studies and Applications

### User Geolocation

Network embeddings can infer user locations based on their social connections and content:

```mermaid
flowchart LR
    USER["User Data"]
    GRAPH["Social Graph"]
    TEXT["Textual Content"]
    
    GCN["Graph Convolutional Network"]
    EMB["User Embeddings"]
    GEO["Geolocation Prediction"]
    
    USER --> GRAPH
    USER --> TEXT
    GRAPH --> GCN
    TEXT --> GCN
    GCN --> EMB
    EMB --> GEO
```

This approach uses semi-supervised graph convolutional networks to propagate location information through the social network structure.

Sources: [README.md:623-625]()

### Social Relationship Classification

Embedding techniques can classify the nature of social relationships:

```mermaid
flowchart TD
    USER1["User 1"]
    USER2["User 2"]
    INTERACT["Interaction Data"]
    
    EMB["Relationship Embedding"]
    CLASS["Relationship Classification"]
    
    USER1 --> INTERACT
    USER2 --> INTERACT
    INTERACT --> EMB
    EMB --> CLASS
    
    subgraph "TransConv Pipeline"
        FEAT["Feature Extraction"]
        TRANS["Transformative Convolution"]
        REL_EMB["Relation Embedding"]
    end
    
    INTERACT --> FEAT
    FEAT --> TRANS
    TRANS --> REL_EMB
    REL_EMB --> CLASS
```

TransConv embedding captures the complex nature of relationships by modeling interaction patterns between users.

Sources: [README.md:620-623]()

## Integration with Other Systems

Network embedding techniques for social networks are often integrated with other systems in the NRL framework:

```mermaid
flowchart TD
    SNE["Social Network Embeddings"]
    
    subgraph "Related Systems"
        NLP["NLP Applications"]
        KG["Knowledge Graphs"]
        REC["Recommendation Systems"]
        CD["Community Detection"]
    end
    
    SNE --> NLP
    SNE --> KG
    SNE --> REC
    SNE --> CD
    
    subgraph "Embedding Models"
        BASIC["Basic Models"]
        ATTR["Attributed Models"]
        DYN["Dynamic Models"]
        HET["Heterogeneous Models"]
    end
    
    BASIC --> SNE
    ATTR --> SNE
    DYN --> SNE
    HET --> SNE
```

Social network embedding techniques provide valuable input to other systems, including natural language processing, knowledge graphs, recommendation engines, and community detection frameworks. Similarly, they build upon various embedding models that capture different aspects of network structure and dynamics.

Sources: [README.md:8-25]()

## Summary

Network embedding techniques have become fundamental tools for social network analysis, enabling a wide range of applications from user alignment and relationship modeling to link prediction and community detection. These techniques transform complex network structures into manageable vector representations that preserve key properties of the original networks while facilitating efficient computation.

The field continues to evolve with specialized models for different types of social networks (signed, attributed, heterogeneous) and application needs, providing increasingly sophisticated solutions for analyzing and predicting social behavior.

Sources: [README.md:615-646]()

---

# Page: Recommendation Systems

# Recommendation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document explains the application of network embeddings in recommendation systems. It covers how Network Representation Learning (NRL) and Network Embedding (NE) techniques are adapted for recommendation tasks, common architectures, and key implementation approaches. For general applications of network embeddings in other domains, see [Applications of Network Embeddings](#3).

## Overview of Recommendation Systems in NRL

Recommendation systems leverage network embeddings to model interactions between users and items in a low-dimensional space. In the NRL framework, recommendation problems are typically formulated as link prediction tasks in user-item interaction networks.

```mermaid
flowchart TD
    subgraph "User-Item Network"
        U1["User 1"] --- I1["Item 1"]
        U1 --- I3["Item 3"]
        U2["User 2"] --- I1
        U2 --- I2["Item 2"]
        U3["User 3"] --- I3
        U3 --- I4["Item 4"]
    end
    
    Network["Network Representation Learning"] --> Embeddings["Low-dimensional Embeddings"]
    Embeddings --> Recommendation["Item Recommendations"]
    
    subgraph "Predicted Interactions"
        U1 -.- I2
        U1 -.- I4
        U2 -.- I3
        U3 -.- I1
    end
    
    classDef userNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef itemNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class U1,U2,U3 userNode;
    class I1,I2,I3,I4 itemNode;
```

Sources: [README.md:690-697]()

## Network Embedding Architectures for Recommendation

Various network embedding architectures have been adapted for recommendation tasks. The major approaches include Graph Convolutional Networks (GCNs), attention-based models, and frameworks designed for heterogeneous information networks.

### Graph Convolutional Networks for Recommendation

GCNs extend convolutional operations to graph-structured data, making them well-suited for recommendation systems that model user-item interactions as graphs.

```mermaid
flowchart LR
    subgraph "PinSage Architecture"
        Input["User-Item Graph"] --> Conv1["Graph Convolution 1"]
        Conv1 --> Agg1["Neighborhood Aggregation"]
        Agg1 --> Conv2["Graph Convolution 2"]
        Conv2 --> Emb["Node Embeddings"]
        Emb --> Pred["Recommendation Prediction"]
    end

    subgraph "Key Operations"
        Conv["GraphConv(v) = σ(W·AGGREGATE({h_u for u in N(v)})"]
        Agg["AGGREGATE = Importance Sampling + LSTM"]
    end
```

Sources: [README.md:690-691]()

The paper "Graph Convolutional Neural Networks for Web-Scale Recommender Systems" presents PinSage, a production system used at Pinterest that applies graph convolutions to create embeddings for pins (content items) in a web-scale setting.

### Attention-based Models for Recommendation

Attention mechanisms allow models to focus on relevant parts of user-item networks when generating recommendations.

```mermaid
flowchart TD
    subgraph "Dual Graph Attention Network"
        User["User Nodes"] --> UserEmb["User Embeddings"]
        Item["Item Nodes"] --> ItemEmb["Item Embeddings"]
        Social["Social Network"] --> SocialAttn["Social Attention Layer"]
        
        UserEmb --> SocialAttn
        SocialAttn --> EnhancedUser["Enhanced User Representation"]
        
        ItemEmb --> ItemAttn["Item Attention Layer"]
        EnhancedUser --> Recommendation["Recommendation Layer"]
        ItemAttn --> Recommendation
    end
```

Sources: [README.md:696-697]()

The "Dual Graph Attention Networks" approach incorporates social influence into recommendation systems by using attention mechanisms to capture social effects in recommendation generation.

### Heterogeneous Information Network Models

Heterogeneous Information Networks (HINs) contain multiple types of nodes and relationships, enabling more complex recommendation scenarios.

```mermaid
flowchart LR
    subgraph "IntentGC Framework"
        U["User Nodes"] --- Behavior["Behavior Edges"]
        I["Item Nodes"] --- Attribute["Attribute Edges"]
        Intent["Intent Information"] --- U
        Intent --- I
        
        HIN["Heterogeneous Network"] --> GCN["Intent-aware GCN"]
        GCN --> Embedding["User/Item Embeddings"]
        Embedding --> Recommendation["Recommendation Generation"]
    end
```

Sources: [README.md:500-502](), [README.md:505-506]()

The "IntentGC" framework fuses heterogeneous information for recommendation by incorporating user intent into graph convolution operations. Similarly, "Metapath-guided Heterogeneous Graph Neural Network" leverages meta-paths to guide the learning of representations for intent recommendation.

## Recommendation System Implementation Approaches

### Embedding Polysemy in Recommendation

Standard embedding techniques typically represent each node as a single vector. However, users and items often have multiple aspects or contexts.

```mermaid
flowchart LR
    subgraph "Traditional Embedding"
        N1["Node"] --> V1["Single Vector"]
    end
    
    subgraph "Polysemous Embedding"
        N2["Node"] --> C1["Context 1"] --> V2["Vector 1"]
        N2 --> C2["Context 2"] --> V3["Vector 2"]
        N2 --> C3["Context 3"] --> V4["Vector 3"]
    end
    
    V1 --> R1["Limited Representation"]
    V2 --> R2["Rich Contextual Recommendation"]
    V3 --> R2
    V4 --> R2
```

Sources: [README.md:691-693]()

The paper "Is a Single Vector Enough? Exploring Node Polysemy for Network Embedding" explores how polysemous representations can capture multiple aspects of users and items for more nuanced recommendations.

### Unified Embedding Models for Heterogeneous Networks

Unified embedding models aim to integrate different types of information in heterogeneous networks into a coherent embedding space.

```mermaid
flowchart TD
    subgraph "Unified Embedding Model"
        UI["User-Item Interactions"] --> Feature["Feature Extraction"]
        SI["Social Interactions"] --> Feature
        CI["Content Information"] --> Feature
        
        Feature --> Fusion["Information Fusion Layer"]
        Fusion --> Joint["Joint Embedding Space"]
        Joint --> Task["Recommendation Task"]
    end
```

Sources: [README.md:520-521]()

The paper "Unified Embedding Model over Heterogeneous Information Network for Personalized Recommendation" proposes an approach to integrate multiple information sources into a unified embedding framework.

## Applications and Use Cases

### Web-Scale Recommendation Systems

Network embeddings enable efficient recommendation in web-scale systems with billions of nodes and edges.

| Challenge | Network Embedding Solution |
|-----------|----------------------------|
| Scale | Neighborhood sampling and efficient graph convolutions |
| Real-time updates | Incremental embedding updates |
| Cold-start | Information transfer through graph structure |
| Diversity | Multi-faceted embeddings |

Sources: [README.md:690-691]()

### Social Network-Enhanced Recommendations

Social influence is a critical factor in user behavior and preferences. Network embeddings can capture these social effects.

| Social Factor | Embedding Technique |
|---------------|---------------------|
| User influence | Social attention mechanisms |
| Community structure | Community-aware embeddings |
| Trust relationships | Path-based embeddings |
| Temporal dynamics | Dynamic network embeddings |

Sources: [README.md:696-697]()

### Intent-Based Recommendations

User intent is crucial for accurate recommendations. Several frameworks incorporate intent information:

1. IntentGC: Fuses heterogeneous information and intent signals using graph convolutions
2. Metapath-guided HGNN: Uses meta-paths to guide intent-aware representation learning

Sources: [README.md:500-506]()

## Challenges and Future Directions

Network embedding approaches for recommendation systems face several challenges:

1. **Scalability**: Handling massive user-item graphs efficiently
2. **Cold-start problem**: Recommending items to new users or recommending new items
3. **Dynamic updating**: Efficiently updating embeddings as new data arrives
4. **Explainability**: Providing interpretable recommendations
5. **Evaluation**: Measuring recommendation quality beyond standard metrics
6. **Privacy concerns**: Balancing personalization with user privacy

For more information on related topics, see [Social Network Applications](#3.3) for social influence modeling and [Heterogeneous Network Models](#2.4) for heterogeneous network embedding techniques used in recommendation systems.

---

# Page: Community Detection and Graph Clustering

# Community Detection and Graph Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document explains how network embeddings facilitate community detection and graph clustering in the context of Network Representation Learning (NRL). We focus on how low-dimensional vector representations of nodes capture community structure, enabling more effective identification of densely connected subgraphs within networks. For background on network representation learning models themselves, see [Network Embedding Models](#2).

## Introduction to Community Detection and Graph Clustering

Community detection and graph clustering are fundamental tasks in network analysis that aim to identify groups of nodes with dense connections internally and sparser connections between groups. These tasks are essential for understanding the organizational principles of complex networks.

Network embedding approaches have revolutionized community detection and graph clustering by:

1. Transforming discrete graph structures into continuous vector spaces
2. Preserving both local and global community structures
3. Enabling the application of standard machine learning techniques for clustering
4. Providing a unified framework for both representation learning and community discovery

```mermaid
flowchart TD
    A["Input Network"] --> B["Network Embedding"]
    B --> C["Low-dimensional Vectors"]
    C --> D["Community Detection/Graph Clustering"]
    D --> E["Community Structure"]
    
    subgraph "Embedding Methods"
        F["Community-preserving Embeddings"]
        G["Generative Models"]
        H["Joint Learning Approaches"]
    end
    
    B --- F
    B --- G
    B --- H
```

Sources: [README.md:650-651](), [README.md:660-683]()

## Relationship Between Network Embedding and Community Detection

Network embedding and community detection are interconnected tasks that can benefit from each other:

```mermaid
flowchart LR
    subgraph "Network Embedding"
        NE1["Representation Learning"]
        NE2["Dimensionality Reduction"]
        NE3["Feature Extraction"]
    end
    
    subgraph "Community Detection"
        CD1["Group Identification"]
        CD2["Module Discovery"]
        CD3["Structure Analysis"]
    end
    
    NE1 --"Produces vectors for"--> CD1
    NE2 --"Simplifies"--> CD2
    NE3 --"Enhances"--> CD3
    
    CD1 --"Guides"--> NE1
    CD2 --"Constrains"--> NE2
    CD3 --"Informs"--> NE3
```

Sources: [README.md:664-667](), [README.md:676-682]()

## Key Approaches to Embedding-based Community Detection

### Community-Preserving Embeddings

These methods explicitly incorporate community structure into the embedding process, ensuring that the learned representations respect community boundaries.

Key models include:

1. **Community Preserving Network Embedding (CPNE)** - Preserves global structural information related to communities
2. **COSINE** - Leverages information diffusion cascades to preserve community structure
3. **Learning Network Embedding with Community Structural Information** - Incorporates community structure directly into the learning objective

```mermaid
flowchart LR
    subgraph "Input"
        A["Network Data"]
    end
    
    subgraph "Community Preserving Methods"
        B["CPNE"] --> D["Community-aware Loss"]
        C["COSINE"] --> E["Diffusion-based Objective"]
    end
    
    subgraph "Output"
        F["Community-preserving Embeddings"]
    end
    
    A --> B
    A --> C
    D --> F
    E --> F
```

Sources: [README.md:150-151](), [README.md:377-380](), [README.md:644-645]()

### Unified Frameworks

These approaches jointly learn node representations and perform community detection in a unified framework.

Notable examples:

1. **A Unified Framework for Community Detection and Network Representation Learning**
2. **vGraph** - A generative model for joint community detection and node representation learning
3. **Incorporating Network Embedding into Markov Random Field for Better Community Detection**

```mermaid
flowchart TD
    A["Graph G(V,E)"] --> B["Joint Learning Framework"]
    
    subgraph "Joint Learning Framework"
        C["Embedding Module"] <--> D["Community Detection Module"]
        C --> E["Node Embeddings"]
        D --> F["Community Structure"]
    end
    
    E --> G["Downstream Tasks"]
    F --> G
```

Sources: [README.md:306-307](), [README.md:664-665](), [README.md:666-667]()

## Graph Clustering Techniques Using Embeddings

Graph clustering methods using embeddings typically follow this general workflow:

1. Learn embeddings that preserve graph structure
2. Apply traditional clustering algorithms (e.g., k-means) to the learned embeddings
3. Map the clusters back to the original graph

### Spectral Approaches

Spectral clustering methods leverage the graph Laplacian matrix and its eigenvectors for clustering. Network embeddings can be seen as generalizations of spectral approaches.

Key developments include:

- **Spectral Clustering in Heterogeneous Information Networks**
- **Variational Graph Embedding and Clustering with Laplacian Eigenmaps**

```mermaid
flowchart LR
    A["Graph G"] --> B["Graph Laplacian L"]
    B --> C["Eigenvector Decomposition"]
    C --> D["Spectral Embeddings"]
    D --> E["Clustering (e.g., k-means)"]
    E --> F["Node Clusters"]
```

Sources: [README.md:649-650](), [README.md:658-659]()

### Multi-view and Adversarial Approaches

These advanced techniques handle multiple graph perspectives or use adversarial training for improved clustering:

1. **Multi-view Clustering with Graph Embedding for Connectome Analysis** - Integrates multiple views of the same network
2. **Adversarial Graph Embedding for Ensemble Clustering** - Uses adversarial learning to improve clustering performance

```mermaid
flowchart TD
    subgraph "Multi-view Approach"
        A1["View 1"] --> B1["Embedding 1"]
        A2["View 2"] --> B2["Embedding 2"]
        A3["View 3"] --> B3["Embedding 3"]
        B1 --> C["Integrated Embedding"]
        B2 --> C
        B3 --> C
    end
    
    subgraph "Adversarial Approach"
        D["Generator"] --> E["Embeddings"]
        E --> F["Discriminator"]
        F --> |"Feedback"| D
    end
    
    C --> G["Clustering"]
    E --> G
    G --> H["Final Clusters"]
```

Sources: [README.md:652-653](), [README.md:655-656]()

## Comparison of Traditional vs. Embedding-based Approaches

| Aspect | Traditional Methods | Embedding-based Methods |
|--------|--------------------|-----------------------|
| **Input Data** | Graph structure | Low-dimensional vectors |
| **Scalability** | Often poor for large graphs | Usually more scalable |
| **Feature Integration** | Limited capability | Naturally incorporate node/edge features |
| **Flexibility** | Specialized algorithms | Compatible with standard ML techniques |
| **Interpretability** | Often more interpretable | Can be less transparent |
| **Computational Cost** | Varies, often high for large graphs | High upfront cost, efficient inference |

Sources: [README.md:662-683]()

## Technical Implementation: Community Detection Pipeline

The general pipeline for embedding-based community detection involves several steps:

```mermaid
flowchart LR
    A["Input Graph"] --> B["Network Embedding"]
    B --> C["Embedding Vectors"]
    C --> D["Similarity Computation"]
    D --> E["Clustering Algorithm"]
    E --> F["Community Assignment"]
    F --> G["Evaluation/Validation"]
    
    subgraph "Embedding Models"
        B1["Community-aware (CPNE)"]
        B2["General (DeepWalk, node2vec)"]
        B3["Joint Models (vGraph)"]
    end
    
    B --- B1
    B --- B2
    B --- B3
```

Sources: [README.md:306-307](), [README.md:676-682]()

## Case Study: vGraph for Joint Community Detection and Embedding

vGraph exemplifies modern approaches by integrating generative models with community detection:

```mermaid
flowchart TD
    A["Input Graph"] --> B["vGraph Model"]
    
    subgraph "vGraph Architecture"
        C["Community Assignment"] --> |"Generates"| D["Edge Probability"]
        E["Node Embeddings"] --> D
        F["Community Embeddings"] --> D
    end
    
    B --> C
    B --> E
    B --> F
    
    D --> G["Reconstructed Graph"]
    G --> |"Compare"| A
    
    E --> H["Node Representations"]
    C --> I["Community Structure"]
```

Sources: [README.md:306-307]()

## Applications of Embedding-based Community Detection

Network embedding-based community detection and clustering have been successfully applied to:

1. **Social Network Analysis** - Identifying user communities and interest groups
2. **Biological Networks** - Finding functional modules in protein-protein interaction networks
3. **Recommendation Systems** - Uncovering user/item clusters for better recommendations
4. **Document Networks** - Clustering documents by topic and semantic content
5. **Brain Connectome Analysis** - Discovering functionally related brain regions

```mermaid
flowchart LR
    A["Network Embedding + Community Detection"] --> B["Social Networks"]
    A --> C["Biological Networks"]
    A --> D["Recommendation Systems"]
    A --> E["Document Networks"]
    A --> F["Brain Connectome"]
    
    B --> B1["User Communities"]
    C --> C1["Protein Modules"]
    D --> D1["User/Item Clusters"]
    E --> E1["Topic Groups"]
    F --> F1["Functional Regions"]
```

Sources: [README.md:652-653](), [README.md:644-645](), [README.md:664-665]()

## Future Directions

The field of embedding-based community detection continues to evolve with several promising directions:

1. **Dynamic community detection** - Adapting to evolving network structures
2. **Hierarchical community detection** - Identifying communities at multiple scales
3. **Integration with graph neural networks** - Leveraging powerful GNN architectures
4. **Uncertainty quantification** - Providing confidence measures for detected communities
5. **Explainable community detection** - Making the detection process more transparent

Sources: [README.md:664-683]()

## Conclusion

Network embedding techniques have significantly advanced community detection and graph clustering by transforming these tasks into operations in continuous vector spaces. This approach enables more scalable, flexible, and powerful community detection algorithms that can be seamlessly integrated with modern machine learning pipelines.

The synergy between representation learning and community detection continues to drive innovations in both fields, suggesting that further advances will emerge from their continued integration.

Sources: [README.md:664-683]()

---

# Page: Evolution of NRL Methods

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

# Page: Reference Guide

# Reference Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nrl.bib](nrl.bib)
- [nrl.enl](nrl.enl)

</details>



This document provides a comprehensive explanation of the reference systems used in the NRLPapers repository. It covers the structure and organization of the bibliography files and database that catalog research papers in Network Representation Learning (NRL) and Network Embedding (NE). For information about specific NRL models, see [Network Embedding Models](#2).

## 1. Reference System Overview

The NRLPapers repository maintains a comprehensive collection of research references through two primary files:

1. `nrl.bib` - A BibTeX format bibliography file containing structured citations
2. `nrl.enl` - An EndNote Library file providing reference database functionality

These files work together to provide a complete reference system for researchers in the field of Network Representation Learning.

### Reference System Architecture

```mermaid
flowchart TB
    subgraph "Reference System"
        BIB["nrl.bib\n(BibTeX Bibliography)"]
        ENL["nrl.enl\n(EndNote Library)"]
    end
    
    subgraph "Input"
        Papers["Research Papers"]
    end
    
    subgraph "Output/Usage"
        Cat["Categorization"]
        Cite["Citations"]
        Meta["Metadata Access"]
    end
    
    Papers --> BIB
    Papers --> ENL
    BIB --> Cat
    BIB --> Cite
    ENL --> Meta
```

Sources: [nrl.bib:1-516](), [nrl.enl:1-70]()

## 2. BibTeX Bibliography (nrl.bib)

The `nrl.bib` file serves as the primary bibliography repository, using the BibTeX format to catalog research papers in a structured manner. This format is widely used in academic publishing and is compatible with various reference management tools.

### 2.1 BibTeX Entry Structure

Each entry in the BibTeX file follows this general structure:

```mermaid
classDiagram
    class "BibTeX Entry" {
        +EntryType (InProceedings, Article)
        +CitationKey (e.g., perozzi2014deepwalk)
        +Required Fields
        +Optional Fields
    }
    
    class "Required Fields" {
        +Author
        +Title
        +Booktitle/Journal
        +Year
    }
    
    class "Optional Fields" {
        +Pages
        +Volume
        +Number
        +Organization
        +URL
    }
    
    "BibTeX Entry" *-- "Required Fields"
    "BibTeX Entry" *-- "Optional Fields"
```

Sources: [nrl.bib:5-11](), [nrl.bib:52-58]()

### 2.2 Example BibTeX Entry

Below is an example of a typical entry in the `nrl.bib` file:

```
@InProceedings{perozzi2014deepwalk,
  Title                    = {Deepwalk: Online learning of social representations},
  Author                   = {Perozzi, Bryan and Al-Rfou, Rami and Skiena, Steven},
  Booktitle                = {Proceedings of KDD},
  Year                     = {2014},
  Pages                    = {701--710}
}
```

This entry represents the DeepWalk paper, which is a foundational work in network representation learning. The citation key `perozzi2014deepwalk` is constructed from the first author's last name, publication year, and a descriptive word.

Sources: [nrl.bib:52-58]()

### 2.3 Bibliography Organization

The papers in the bibliography are organized chronologically and by type. They include various categories of network embedding models:

| Paper Category | Example Papers | Years |
|----------------|----------------|-------|
| Basic Models | DeepWalk, LINE, node2vec | 2014-2016 |
| Attributed Networks | TADW, ANRL, DANE | 2015-2017 |
| Dynamic Networks | DynamicTriad, TIMERS | 2017-2018 |
| Heterogeneous Networks | metapath2vec, HIN2Vec | 2017-2018 |
| Bipartite Networks | BINE, BiNE | 2018 |
| Directed Networks | ATP, HOPE, SIDE | 2016-2018 |
| Surveys and Reviews | Hamilton et al., Goyal & Ferrara | 2017-2018 |

Sources: [nrl.bib:5-255]()

## 3. EndNote Library (nrl.enl)

The `nrl.enl` file provides an alternative reference format as an EndNote Library. This format offers additional functionality for reference management and enables integration with the EndNote software ecosystem.

### 3.1 EndNote Library Structure

```mermaid
flowchart TD
    subgraph "EndNote Library (nrl.enl)"
        Records["Reference Records"]
        Fields["Entry Fields"]
        Index["Record Indexes"]
    end
    
    Records -- "contains" --> Fields
    Records -- "organized by" --> Index
    
    subgraph "Fields"
        Auth["Author"]
        Year["Year"]
        Title["Title"]
        Venue["Conference/Journal"]
        URL["URL"]
        Add["Additional Metadata"]
    end
    
    Fields -- "includes" --> Auth
    Fields -- "includes" --> Year
    Fields -- "includes" --> Title
    Fields -- "includes" --> Venue
    Fields -- "includes" --> URL
    Fields -- "includes" --> Add
```

Sources: [nrl.enl:1-70]()

### 3.2 Reference Database Features

The EndNote Library provides several advantages as a reference database:

1. **Structured Fields**: Each reference includes structured fields for authors, title, year, publication venue, and URL
2. **Indexing**: The database includes indexes for faster searching, particularly by year
3. **Metadata**: Additional metadata about papers can be stored and retrieved
4. **Software Integration**: Direct integration with EndNote reference management software
5. **Data Exchange**: Ability to import and export references in various formats

Sources: [nrl.enl:52-70]()

## 4. Cross-Reference Between Systems

The bibliography and reference database are synchronized, containing the same set of papers but in different formats for different use cases.

### 4.1 Reference System Mapping

```mermaid
flowchart LR
    subgraph "BibTeX (nrl.bib)"
        BibEntry["@InProceedings{key,...}"]
        BibFields["Title\nAuthor\nBooktitle\nYear\nPages"]
    end
    
    subgraph "EndNote (nrl.enl)"
        ENLRecord["Reference Record"]
        ENLFields["id\nauthor\nyear\ntitle\nsecondary_title\nurl"]
    end
    
    BibEntry -- "maps to" --> ENLRecord
    BibFields -- "corresponds to" --> ENLFields
    
    subgraph "Paper Categories in README"
        BasicModels["Basic Models"]
        AttributedModels["Attributed Networks"]
        DynamicModels["Dynamic Networks"]
        HeterogeneousModels["Heterogeneous Networks"]
    end
    
    BibEntry -- "categorized as" --> BasicModels
    BibEntry -- "categorized as" --> AttributedModels
    BibEntry -- "categorized as" --> DynamicModels
    BibEntry -- "categorized as" --> HeterogeneousModels
```

Sources: [nrl.bib:1-516](), [nrl.enl:1-70]()

### 4.2 Chronological Organization

The references in both systems are also organized chronologically, reflecting the evolution of NRL methods over time:

```mermaid
flowchart LR
    %% 2014 Papers
    subgraph "2014"
        DeepWalk["DeepWalk (Perozzi et al.)"]
        Jacob["Jacob et al."]
    end
    
    %% 2015 Papers
    subgraph "2015"
        LINE["LINE (Tang et al.)"]
        GraRep["GraRep (Cao et al.)"]
        PTE["PTE (Tang et al.)"]
        TADW["TADW (Yang et al.)"]
    end
    
    %% 2016 Papers
    subgraph "2016"
        node2vec["node2vec (Grover & Leskovec)"]
        SDNE["SDNE (Wang et al.)"]
        ATP["ATP (Ou et al.)"]
    end
    
    %% 2017 Papers
    subgraph "2017"
        GCN["GCN (Kipf & Welling)"]
        metapath2vec["metapath2vec (Dong et al.)"]
        struc2vec["struc2vec (Ribeiro et al.)"]
        CANE["CANE (Tu et al.)"]
    end
    
    %% 2018 Papers
    subgraph "2018"
        SIDE["SIDE (Kim et al.)"]
        GraphGAN["GraphGAN (Wang et al.)"]
        TIMERS["TIMERS (Zhang et al.)"]
    end
    
    %% Timeline progression
    DeepWalk --> LINE
    LINE --> node2vec
    node2vec --> GCN
    GCN --> GraphGAN
```

Sources: [nrl.bib:13-466]()

## 5. Using the Reference System

### 5.1 Finding References

To find specific references in the repository:

1. **By Year**: References are organized chronologically, making it easy to find papers from a specific year
2. **By Author**: Author names can be searched in both `nrl.bib` and `nrl.enl`
3. **By Model Type**: The README.md file categorizes papers by model type, which can then be found in the bibliography
4. **By Venue**: Papers are categorized by publication venue (conference/journal)

### 5.2 Citing Papers

The BibTeX format in `nrl.bib` allows for direct citation of papers in academic documents using LaTeX. The citation keys follow the format `authorYEARkeyword`, such as `perozzi2014deepwalk` or `grover2016node2vec`.

### 5.3 Accessing Implementation Links

Some bibliography entries include URLs to implementation repositories. For example:

| Paper | Implementation URL |
|-------|-------------------|
| DeepWalk | https://github.com/phanein/deepwalk |
| node2vec | https://github.com/aditya-grover/node2vec |
| LINE | https://github.com/tangjianpku/LINE |
| TADW | https://github.com/thunlp/tadw |
| GCN | https://github.com/tkipf/gcn |

Sources: [nrl.bib:5-197](), [nrl.enl:1-70]()

## 6. Bibliography Statistics

The reference collection in the NRLPapers repository provides comprehensive coverage of the NRL field. Here are some statistics about the bibliography:

| Category | Count |
|----------|-------|
| Total Papers | ~100 |
| Publication Years | 2014-2018 |
| Publication Venues | KDD, ICLR, WWW, AAAI, IJCAI, CIKM, WSDM, etc. |
| Model Types | Basic, Attributed, Dynamic, Heterogeneous, etc. |
| Survey Papers | 4 |

Sources: [nrl.bib:1-516]()

## 7. Integration with Repository Structure

The reference system is integrated with the overall structure of the NRLPapers repository as follows:

```mermaid
flowchart TB
    subgraph "NRLPapers Repository"
        README["README.md\n(Categorization)"]
        BIB["nrl.bib\n(Bibliography)"]
        ENL["nrl.enl\n(Reference Database)"]
    end
    
    subgraph "Usage Patterns"
        Find["Find Papers by Category"]
        Cite["Cite Papers in Research"]
        Impl["Access Implementations"]
        History["Trace Evolution of NRL"]
    end
    
    README -- "lists papers in" --> BIB
    README -- "references" --> ENL
    
    BIB -- "enables" --> Find
    BIB -- "enables" --> Cite
    BIB -- "provides" --> Impl
    ENL -- "enables" --> Find
    ENL -- "supports" --> History
```

Sources: [nrl.bib:1-516](), [nrl.enl:1-70]()

## 8. Conclusion

The reference system in the NRLPapers repository provides a comprehensive catalog of research in Network Representation Learning. Through the `nrl.bib` BibTeX file and `nrl.enl` EndNote Library, researchers can easily find, cite, and track papers in this rapidly evolving field. The system is organized to facilitate access to papers by year, author, model type, and publication venue.

---

# Page: Bibliography Organization

# Bibliography Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nrl.bib](nrl.bib)

</details>



## Purpose and Scope

This document details the organization and structure of the bibliographic references in the Network Representation Learning (NRL) Papers repository. The bibliography serves as a comprehensive collection of research papers in the field of Network Representation Learning and Network Embedding, organized in a structured format for easy reference and citation. For information about the actual reference database structure, see [Reference Database](#5.2).

## BibTeX Format Overview

The NRLPapers repository organizes its bibliography using the BibTeX format, stored in the `nrl.bib` file. This format is widely used in academic research and is compatible with LaTeX document preparation systems.

```mermaid
flowchart TD
    BIB["nrl.bib File"] --> ENTRY["BibTeX Entries"]
    ENTRY --> INPROC["@InProceedings\n(Conference Papers)"]
    ENTRY --> ART["@article\n(Journal Papers)"]
    
    INPROC --> FIELDS_CONF["Required Fields:
    - Title
    - Author
    - Booktitle
    - Year
    - Pages (optional)"]
    
    ART --> FIELDS_JOUR["Required Fields:
    - Title
    - Author
    - Journal
    - Year
    - Volume (optional)
    - Number (optional)
    - Pages (optional)"]
```

**Diagram: BibTeX Structure in nrl.bib**

Sources: [nrl.bib:1-516]()

## Citation Key Pattern

Each bibliographic entry in the repository uses a consistent citation key pattern that makes it easy to identify papers at a glance.

```mermaid
flowchart LR
    KEY["Citation Key"] --> PATTERN["[firstAuthor][year][firstWordOfTitle]"]
    
    PATTERN --> EX1["perozzi2014deepwalk"]
    PATTERN --> EX2["grover2016node2vec"]
    PATTERN --> EX3["kipf2016semi"]
    
    EX1 --> DESC1["Paper by Perozzi (2014)
    about DeepWalk"]
    
    EX2 --> DESC2["Paper by Grover (2016)
    about node2vec"]
    
    EX3 --> DESC3["Paper by Kipf (2016)
    about semi-supervised learning"]
```

**Diagram: Citation Key Pattern Examples**

Sources: [nrl.bib:52-58](), [nrl.bib:13-19](), [nrl.bib:29-34]()

## Categorical Organization

The bibliography organizes papers based on several dimensions: network types, methodologies, and publication venues. This multi-dimensional categorization facilitates finding relevant papers for specific research interests.

### Network Type Classification

```mermaid
flowchart TD
    ROOT["Network Types"] --> BASIC["Basic Networks"]
    ROOT --> ATTR["Attributed Networks"]
    ROOT --> DYN["Dynamic Networks"]
    ROOT --> HET["Heterogeneous Networks"]
    ROOT --> BIP["Bipartite Networks"]
    ROOT --> DIR["Directed Networks"]
    ROOT --> SIGN["Signed Networks"]
    
    BASIC --> B1["perozzi2014deepwalk"]
    BASIC --> B2["tang2015line"]
    BASIC --> B3["grover2016node2vec"]
    
    ATTR --> A1["yang2015network"]
    ATTR --> A2["huang2017label"]
    ATTR --> A3["huang2017accelerated"]
    
    DYN --> D1["zhou2018dynamic"]
    DYN --> D2["zhang2018timers"]
    DYN --> D3["li2017attributed"]
    
    HET --> H1["dong2017metapath"]
    HET --> H2["fu2017hin2vec"]
    HET --> H3["wang2018shine"]
    
    DIR --> DR1["ou2016asymmetric"]
    DIR --> DR2["kim2018side"]
    
    SIGN --> S1["cheng2017unsupervised"]
    SIGN --> S2["wang2017attributed"]
```

**Diagram: Network Type Classification in Bibliography**

Sources: [nrl.bib:52-58](), [nrl.bib:68-74](), [nrl.bib:13-19](), [nrl.bib:112-117](), [nrl.bib:179-183](), [nrl.bib:185-190](), [nrl.bib:384-389](), [nrl.bib:433-438](), [nrl.bib:278-284](), [nrl.bib:150-155](), [nrl.bib:286-291](), [nrl.bib:349-354](), [nrl.bib:36-42](), [nrl.bib:503-508](), [nrl.bib:164-169](), [nrl.bib:271-277]()

### Methodology Classification

The bibliography also organizes papers based on the underlying technical approaches used in NRL methods.

```mermaid
flowchart TD
    METHODS["Methodological Approaches"] --> RW["Random Walk Based"]
    METHODS --> MF["Matrix Factorization"]
    METHODS --> DL["Deep Learning"]
    METHODS --> GNN["Graph Neural Networks"]
    METHODS --> ADV["Adversarial Methods"]
    
    RW --> RW1["perozzi2014deepwalk"]
    RW --> RW2["grover2016node2vec"]
    RW --> RW3["dong2017metapath"]
    RW --> RW4["ribeiro2017struc2vec"]
    
    MF --> MF1["cao2015grarep"]
    MF --> MF2["qiu2018network"]
    
    DL --> DL1["wang2016structural"]
    DL --> DL2["cao2016deep"]
    
    GNN --> GNN1["kipf2016semi"]
    GNN --> GNN2["hamilton2017inductive"]
    
    ADV --> ADV1["dai2018adversarial"]
    ADV --> ADV2["wang2018graph"]
    ADV --> ADV3["bojchevski2018netgan"]
```

**Diagram: Methodology Classification in Bibliography**

Sources: [nrl.bib:52-58](), [nrl.bib:13-19](), [nrl.bib:150-155](), [nrl.bib:171-176](), [nrl.bib:5-11](), [nrl.bib:335-340](), [nrl.bib:97-103](), [nrl.bib:142-148](), [nrl.bib:29-34](), [nrl.bib:192-197](), [nrl.bib:370-375](), [nrl.bib:461-466](), [nrl.bib:510-515]()

## Publication Timeline

The bibliography contains papers published from 2014 to 2018, showing the evolution of Network Representation Learning research during this period.

| Year | Notable Papers | Key Advancements |
|------|----------------|------------------|
| 2014 | perozzi2014deepwalk, jacob2014learning | Introduction of random walk-based embedding |
| 2015 | tang2015line, cao2015grarep, tang2015pte, yang2015network | First-order and higher-order proximity, attributed networks |
| 2016 | grover2016node2vec, wang2016structural, cao2016deep, kipf2016semi | Biased random walks, deep learning approaches, GCNs |
| 2017 | dong2017metapath, hamilton2017inductive, ribeiro2017struc2vec | Heterogeneous networks, inductive learning, structural roles |
| 2018 | qiu2018network, wang2018graph, kim2018side, zhou2018dynamic | Unified frameworks, adversarial training, directed/signed networks, dynamic networks |

Sources: [nrl.bib:1-516]()

## Finding Papers by Model Type

The following table provides a quick reference guide to locate papers related to specific NRL model types:

| Model Type | Citation Keys |
|------------|---------------|
| Basic NRL Models | perozzi2014deepwalk, tang2015line, grover2016node2vec, cao2015grarep, wang2016structural, kipf2016semi |
| Attributed Network Models | yang2015network, huang2017label, huang2017accelerated, tu2017cane |
| Dynamic Network Models | zhou2018dynamic, zhang2018timers, li2017attributed, ma2018depth |
| Heterogeneous Network Models | dong2017metapath, fu2017hin2vec, wang2018shine, chang2015heterogeneous |
| Bipartite Network Models | gao2018bine (referenced in taxonomy but not found in provided bib file) |
| Directed Network Models | ou2016asymmetric, kim2018side |
| Signed Network Models | wang2017attributed, cheng2017unsupervised |

Sources: [nrl.bib:1-516]()

## Survey Papers

The bibliography includes comprehensive survey papers that provide overviews of the NRL/NE field:

```mermaid
flowchart TD
    SURVEYS["Survey/Review Papers"] --> HAM["hamilton2017representation"]
    SURVEYS --> GOY["goyal2017graph"]
    SURVEYS --> TU["tu2017network"]
    SURVEYS --> ZHANG["zhang2018network"]
    SURVEYS --> CAI["cai2017comprehensive"]
    
    HAM --> DESC1["Focus: Methods and Applications"]
    GOY --> DESC2["Focus: Techniques and Performance"]
    TU --> DESC3["Focus: Chinese overview of NRL"]
    ZHANG --> DESC4["Focus: Comprehensive NRL survey"]
    CAI --> DESC5["Focus: Problems and Techniques"]
```

**Diagram: Survey Papers in the Bibliography**

Sources: [nrl.bib:220-225](), [nrl.bib:226-232](), [nrl.bib:234-242](), [nrl.bib:243-249](), [nrl.bib:250-256]()

## Relationship to Repository Structure

The bibliography is closely aligned with the repository's main README organization, which categorizes papers according to network types and applications.

```mermaid
flowchart TD
    REPO["NRLPapers Repository"] --> README["README.md"]
    REPO --> BIB["nrl.bib"]
    REPO --> ENL["nrl.enl"]
    
    README --> CATEGORIES["Paper Categories by:
    - Network Type
    - Methodology
    - Application Domain"]
    
    BIB --> ENTRIES["BibTeX Entries"]
    
    CATEGORIES --> "|References|" --> ENTRIES
    
    ENTRIES --> FIND["Finding Papers:
    1. Identify category in README
    2. Locate citation key
    3. Find full reference in nrl.bib"]
```

**Diagram: Bibliography Integration with Repository Structure**

Sources: [nrl.bib:1-516]()

## Usage Guidelines

To effectively use the bibliography for research on NRL/NE:

1. **For specific models**: Search for the model name in the citation keys (e.g., `deepwalk`, `node2vec`)
2. **For network types**: Look for keywords in the citation keys or paper titles (e.g., `attributed`, `dynamic`, `heterogeneous`)
3. **For application domains**: Search for domain-specific terms (e.g., `social`, `knowledge graph`, `recommendation`)
4. **For chronological understanding**: Sort papers by year to understand methodological evolution
5. **For comprehensive overviews**: Refer to the survey papers listed in the bibliography

The bibliography can be imported into reference management software like JabRef, Mendeley, or Zotero for easier searching and categorization.

Sources: [nrl.bib:1-516]()

---

# Page: Reference Database

# Reference Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nrl.enl](nrl.enl)

</details>



The Reference Database is a comprehensive metadata storage system for Network Representation Learning (NRL) and Network Embedding (NE) research papers tracked in the NRLPapers repository. This document covers the technical details of the reference database structure, its format, content, and role within the repository's information architecture. For information about the bibliography organization, see [Bibliography Organization](#5.1).

## Overview and Purpose

The Reference Database is implemented as an EndNote Library file (`nrl.enl`) that stores structured metadata about research papers in the field of Network Representation Learning. It serves as a queryable database that complements the bibliographic references in `nrl.bib` by providing additional metadata and organization capabilities.

The database enables researchers to:
- Search for papers by author, year, venue, or topic
- Access implementation details through repository links
- Track the evolution of different NRL approaches
- Find relationships between different papers and methods

Sources: [nrl.enl:1-71]()

## EndNote Library Format

The reference database uses the EndNote Library format (`.enl`), a specialized bibliographic database format for reference management. The `nrl.enl` file contains:

- Binary data structures for metadata storage
- Table schemas for bibliographic information
- Indexing for efficient searching and filtering

This format is designed specifically for academic reference management and offers a standardized way to store comprehensive paper metadata beyond what typical BibTeX files contain.

Sources: [nrl.enl:1-2]()

## Database Schema and Fields

The database follows a standard bibliographic schema with each paper entry containing multiple metadata fields. The structure is organized around a core reference table with the following key fields:

| Field             | Description                                  | Example                                        |
|-------------------|----------------------------------------------|------------------------------------------------|
| id                | Unique identifier for the reference          | (Numeric ID)                                    |
| reference_type    | Type of publication                          | Conference Paper                                |
| author            | Paper authors                                | "Bryan Perozzi, Rami Al-Rfou, Steven Skiena"    |
| year              | Publication year                             | 2014                                            |
| title             | Paper title                                  | "DeepWalk: Online Learning of Social Representations" |
| secondary_title   | Conference/journal name                      | KDD                                             |
| url               | Link to resources (often GitHub)             | https://github.com/phanein/deepwalk             |
| abstract          | Paper abstract                               | (Paper abstract text)                            |
| keywords          | Topic keywords                               | (Related keywords)                               |

The schema includes additional fields for comprehensive bibliographic information as seen in the database structure.

Sources: [nrl.enl:52-70]()

### Database Schema Diagram

```mermaid
erDiagram
    "REFERENCE" {
        int id
        string reference_type
        string author
        int year
        string title
        string secondary_title
        string url
        string abstract
        string keywords
    }
    
    "VENUE" {
        string name
        string type
        int year
    }
    
    "IMPLEMENTATION" {
        string url
        string platform
        string language
    }
    
    "REFERENCE" ||--o{ "VENUE" : "published_in"
    "REFERENCE" ||--o{ "IMPLEMENTATION" : "has_implementation"
```

Sources: [nrl.enl:3-51]()

## Example Database Entries

The reference database contains entries for influential papers in the NRL field. Here are representative examples from the database:

| Author(s)                                      | Year | Title                                                   | Venue | GitHub Repository                      |
|------------------------------------------------|------|---------------------------------------------------------|-------|----------------------------------------|
| Bryan Perozzi, Rami Al-Rfou, Steven Skiena    | 2014 | DeepWalk: Online Learning of Social Representations     | KDD   | https://github.com/phanein/deepwalk    |
| Shaosheng Cao, Wei Lu, Qiongkai Xu            | 2015 | GraRep: Learning Graph Representations with Global Structural Information | CIKM | https://github.com/ShelsonCao/GraRep |
| Jian Tang, Meng Qu, et al.                    | 2015 | LINE: Large-scale Information Network Embedding         | WWW   | https://github.com/tangjianpku/LINE    |
| Cheng Yang, Zhiyuan Liu, et al.               | 2015 | Network Representation Learning with Rich Text Information | IJCAI | https://github.com/thunlp/tadw       |
| Thomas N. Kipf, Max Welling                   | 2017 | Semi-supervised Classification with Graph Convolutional Networks | ICLR | https://github.com/tkipf/gcn           |

Sources: [nrl.enl:3-16](), [nrl.enl:41-42]()

## Integration with Repository Architecture

The Reference Database functions as a critical component within the repository's information architecture, working alongside other components to provide a comprehensive reference system.

### Repository Component Integration

```mermaid
flowchart TD
    "README.md" --> "PaperCategories["Paper Categories by Network Type"]"
    "README.md" --> "PaperApplications["Application Domains"]"
    
    "nrl.bib" --> "BibTeX["BibTeX Citations"]"
    "nrl.enl" --> "ReferencesDB["EndNote Reference Database"]"
    
    "PaperCategories" --> "ModelLookup["Model Lookup"]"
    "PaperApplications" --> "DomainLookup["Domain Lookup"]"
    
    "ModelLookup" --> "ReferencesDB"
    "DomainLookup" --> "ReferencesDB"
    
    "ReferencesDB" --> "BibTeX"
    "ReferencesDB" --> "MetadataQueries["Metadata Queries"]"
    
    subgraph "Documentation Layer"
        "README.md"
        "PaperCategories"
        "PaperApplications"
    end
    
    subgraph "Reference Layer"
        "nrl.bib"
        "BibTeX"
        "nrl.enl"
        "ReferencesDB"
    end
    
    subgraph "Access Functions"
        "ModelLookup"
        "DomainLookup"
        "MetadataQueries"
    end
```

Sources: [nrl.enl:1-71]()

## Data Flow in the Reference System

The following diagram illustrates how data flows through the reference system, with the EndNote database serving as the central metadata repository.

```mermaid
flowchart LR
    "Papers["NRL Research Papers"]" --> "Extraction["Metadata Extraction"]"
    
    "Extraction" --> "nrl.enl["EndNote Reference Database"]"
    "Extraction" --> "nrl.bib["BibTeX References"]"
    
    "nrl.enl" --> "Categorization["Model Categorization"]"
    "Categorization" --> "README.md"
    
    "nrl.enl" --> "QuerySystem["Query System"]"
    "QuerySystem" --> "FilterByYear["Year Filter"]"
    "QuerySystem" --> "FilterByAuthor["Author Filter"]"
    "QuerySystem" --> "FilterByModel["Model Type Filter"]"
    "QuerySystem" --> "FilterByApplication["Application Filter"]"
    
    "nrl.bib" --> "Citations["Citation Generator"]"
    
    subgraph "Input Sources"
        "Papers"
    end
    
    subgraph "Storage Components"
        "nrl.enl"
        "nrl.bib"
        "README.md"
    end
    
    subgraph "Usage Interfaces"
        "QuerySystem"
        "Citations"
    end
```

Sources: [nrl.enl:1-71]()

## Usage and Applications

The EndNote Reference Database supports several key use cases for researchers:

1. **Model Discovery**: Researchers can identify relevant NRL models based on network characteristics (directed, attributed, dynamic, etc.)

2. **Implementation Access**: Direct links to GitHub repositories enable access to model implementations

3. **Literature Review**: The structured metadata facilitates comprehensive literature reviews on NRL topics

4. **Citation Generation**: Integration with the BibTeX file enables proper citation of papers

5. **Chronological Analysis**: Tracking the evolution of NRL approaches through publication years

This database serves as both a research tool and a knowledge management system, helping researchers navigate the complex landscape of Network Representation Learning literature.

Sources: [nrl.enl:3-51]()

## Summary

The Reference Database (`nrl.enl`) provides a structured metadata repository for the NRLPapers collection. As an EndNote Library file, it contains comprehensive bibliographic information about key papers in the field, including author information, publication details, and implementation resources. It works in conjunction with the BibTeX references and README categorization to form a complete reference system for Network Representation Learning research.