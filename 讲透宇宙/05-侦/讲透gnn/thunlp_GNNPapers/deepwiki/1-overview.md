<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/GNNPapers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the GNNPapers repository, a comprehensive collection of must-read academic papers on Graph Neural Networks (GNNs), contributed by Jie Zhou, Ganqu Cui, Zhengyan Zhang, and Yushi Bai.

## Purpose and Scope

The GNNPapers repository ([README.md]()) serves as a structured bibliography of significant research publications in the field of Graph Neural Networks. Its purpose is to organize the rapidly expanding literature on GNNs into coherent categories, making it easier for researchers, practitioners, and students to navigate this complex field.

The repository specifically focuses on:
- Survey and review papers that provide broad overviews of GNN research
- Papers introducing various GNN architectures, analyses, and improvements
- Papers demonstrating applications of GNNs across diverse domains

For implementation details of specific GNN models, see [GNN Models](#3), and for application-specific information, see [GNN Applications](#4).

Sources: [README.md:1-4](), [README.md:6-60]()

## Repository Organization

The repository structure follows a hierarchical organization with three main sections:

```mermaid
graph TD
    Root["GNNPapers Repository"] --> S["1. Survey Papers"]
    Root --> M["2. Models"]
    Root --> A["3. Applications"]
    
    M --> BM["2.1 Basic Models"]
    M --> GT["2.2 Graph Types"]
    M --> PM["2.3 Pooling Methods"]
    M --> AN["2.4 Analysis"]
    M --> E["2.5 Efficiency"]
    M --> EX["2.6 Explainability"]
    
    A --> P["3.1 Physics"]
    A --> CB["3.2 Chemistry & Biology"]
    A --> KG["3.3 Knowledge Graph"]
    A --> RS["3.4 Recommender Systems"]
    A --> CV["3.5 Computer Vision"]
    A --> NLP["3.6 Natural Language Processing"]
    A --> G["3.7 Generation"]
    A --> CO["3.8 Combinatorial Optimization"]
    A --> AA["3.9 Adversarial Attack"]
    A --> GC["3.10 Graph Clustering"]
    A --> GCL["3.11 Graph Classification"]
    A --> RL["3.12 Reinforcement Learning"]
    A --> TN["3.13 Traffic Network"]
    A --> FZ["3.14 Few-shot & Zero-shot Learning"]
    A --> PR["3.15 Program Representation"]
    A --> SN["3.16 Social Network"]
    A --> GM["3.17 Graph Matching"]
    A --> CN["3.18 Computer Network"]
```

Each paper is presented with:
- Title and publication venue/year
- Author list
- Link to the paper (when available)

Sources: [README.md:6-60](), [README.md:62-112]()

## Evolution of GNN Research

The repository captures the historical development of GNN research spanning over two decades, revealing how the field has evolved from early theoretical frameworks to sophisticated architectures addressing complex problems:

```mermaid
timeline
    title "Evolution of GNN Models"
    section "Early Foundations"
        "Supervised Neural Networks for Structure Classification" : 1997
        "Graphical-Based Learning Environments" : 2004
        "The Graph Neural Network Model (Scarselli et al.)" : 2009
    section "Breakthrough Period"
        "Spectral Networks and Local Convolutions" : 2014
        "Graph Convolutional Networks (GCNs)" : 2016
        "Gated Graph Sequence Neural Networks" : 2016
    section "Modern Approaches"
        "Neural Message Passing" : 2017
        "Semi-Supervised Classification with GCNs" : 2017 
        "GraphSAGE - Inductive Representation Learning" : 2017
        "Graph Attention Networks (GATs)" : 2018
        "Position-aware Graph Neural Networks" : 2019
        "Graph Transformer Networks" : 2019
```

Sources: [README.md:129-505]()

## Core GNN Components

GNNs consist of multiple interconnected components that build upon each other to form a complete learning system:

```mermaid
graph TD
    subgraph "GNN Framework Components"
        Input["Input Graph Structure"] --> GRep["Graph Representations"]
        GRep --> MPass["Message Passing Layers"]
        MPass --> Pool["Pooling Operations"]
        Pool --> Out["Output Predictions"]
        
        Analysis["Theoretical Analysis"] --> MPass
        Analysis --> Pool
        
        Eff["Efficiency Techniques"] --> MPass
        Eff --> Pool
        
        Exp["Explainability Methods"] --> Out
    end
    
    subgraph "Specialized Graph Types"
        Heterogeneous["Heterogeneous Graphs"]
        Dynamic["Dynamic/Temporal Graphs"]
        Hyper["Hypergraphs"]
        Multi["Multiplex Networks"]
    end
    
    Heterogeneous --> GRep
    Dynamic --> GRep
    Hyper --> GRep
    Multi --> GRep
```

Sources: [README.md:127-811]()

## Application Domains

The repository categorizes GNN applications into 18 distinct domains, reflecting the versatility of graph neural networks in addressing diverse problems:

| Domain | Examples | Key Papers |
|--------|----------|------------|
| Physics | Particle systems, Physical simulations | Battaglia et al. (2016), Santoro et al. (2017) |
| Chemistry & Biology | Molecular property prediction, Protein interaction | Duvenaud et al. (2015), Kearnes et al. (2016) |
| Knowledge Graphs | Entity linking, Knowledge completion | Schlichtkrull et al. (2018), Wang et al. (2018) |
| Recommender Systems | Item recommendation, User modeling | Ying et al. (2018), Wang et al. (2019) |
| Computer Vision | Scene understanding, Visual reasoning | Li et al. (2017), Qi et al. (2017) |
| Natural Language Processing | Text classification, Relation extraction | Marcheggiani et al. (2018), Yao et al. (2019) |
| Generation | Graph generation, Molecule design | You et al. (2018), De Cao & Kipf (2018) |
| Traffic Networks | Flow prediction, Route planning | Yu et al. (2018), Cui et al. (2018) |

Sources: [README.md:812-1966]()

## Relationship Between Research Categories

The following diagram illustrates how different areas of GNN research relate to and build upon each other:

```mermaid
graph TD
    subgraph "Theoretical Foundation"
        BC["Basic GNN Models"] --> GT["Graph Type Extensions"]
        BC --> PM["Pooling Methods"]
        BC --> AN["Analysis & Theory"]
        AN --> EF["Efficiency Improvements"]
        AN --> EX["Explainability Methods"]
    end
    
    subgraph "Application Areas"
        SciDom["Scientific Domains"]
        InfoSys["Information Systems"]
        MediaProc["Media Processing"]
        GenMod["Generative Models"]
        NetAnal["Network Analysis"]
        Learning["Learning Paradigms"]
    end
    
    BC --> SciDom
    BC --> InfoSys
    BC --> MediaProc
    BC --> GenMod
    BC --> NetAnal
    BC --> Learning
    
    GT --> SciDom
    GT --> NetAnal
    
    PM --> MediaProc
    
    EF --> InfoSys
    EF --> NetAnal
    
    EX --> SciDom
    EX --> InfoSys
```

Sources: [README.md:6-60](), [README.md:127-811](), [README.md:812-1966]()

## Research Impact and Paper Distribution

The repository features papers from top conferences and journals in machine learning, artificial intelligence, and domain-specific venues:

| Conference/Journal | Paper Count | Notable Contributions |
|-------------------|-------------|------------------------|
| NeurIPS | High | GNN foundations, theoretical analyses |
| ICLR | High | Novel architectures, representation learning |
| ICML | High | Learning algorithms, optimization approaches |
| AAAI | Medium | Applications, domain-specific adaptations |
| CVPR | Medium | Vision applications, scene understanding |
| KDD | Medium | Information systems, recommendations |
| ACL/EMNLP | Medium | Natural language applications |
| Domain-specific | Low-Medium | Specialized applications (chemistry, biology, etc.) |

The repository tracks papers from seminal early works (1997) through current research, with most papers published between 2017-2022, reflecting the rapid growth and maturation of the field.

Sources: [README.md:62-1966]()

## Community Resources

This repository serves as a valuable resource for various stakeholders in the GNN research ecosystem:

- **Researchers**: Comprehensive literature review and reference collection
- **Practitioners**: Application examples across domains
- **Students**: Structured introduction to the field
- **Educators**: Teaching resource for graph-based machine learning

For those looking to implement GNNs, many papers in the repository link to available code repositories on platforms like GitHub, though implementation details are outside the scope of this collection.

Sources: [README.md:1-4](), [README.md:6-60]()

---

