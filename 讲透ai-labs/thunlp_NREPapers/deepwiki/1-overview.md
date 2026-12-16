<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/NREPapers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nrepapers.bib](nrepapers.bib)

</details>



## Purpose and Scope

The NREPapers repository serves as a comprehensive **research compendium** for Neural Relation Extraction (NRE), providing organized access to essential academic literature, datasets, and implementation resources. This repository functions as a centralized knowledge hub that bridges theoretical research with practical implementation, cataloging over 200 research papers across traditional and neural approaches to relation extraction.

For detailed coverage of specific methodological approaches, see [Traditional Methods](#2), [Neural Methods](#3), and [Distant Supervision](#4). For practical implementation guidance, see [Getting Started Guide](#8).

## Repository Architecture

The repository consists of two primary documentation files that together form a complete research navigation system:

```mermaid
graph TD
    A["NREPapers Repository"] --> B["README.md<br/>Primary Interface"]
    A --> C["nrepapers.bib<br/>Citation Database"]
    
    B --> D["Paper Categorization<br/>Lines 38-215"]
    B --> E["Dataset Catalog<br/>Lines 14-35"]
    B --> F["External Resources<br/>Lines 6, 16"]
    
    C --> G["Academic Citations<br/>273 entries"]
    C --> H["Chronological Timeline<br/>2007-2018"]
    
    D --> I["Pattern-Based Methods<br/>Lines 38-47"]
    D --> J["Statistical Methods<br/>Lines 48-80"]
    D --> K["Neural Methods<br/>Lines 81-137"]
    D --> L["Distant Supervision<br/>Lines 138-175"]
    D --> M["Specialized Applications<br/>Lines 176-215"]
    
    E --> N["Sentence-Level Datasets<br/>Lines 18-23"]
    E --> O["Document-Level Datasets<br/>Lines 32-35"]
    E --> P["Few-Shot Datasets<br/>Lines 28-31"]
    
    F --> Q["OpenNRE Framework<br/>Line 6"]
    F --> R["Dataset Downloads<br/>Line 16"]
```

Sources: [README.md:1-215](), [nrepapers.bib:1-273]()

## Content Organization System

The repository organizes research content through a hierarchical taxonomy that reflects the evolution of relation extraction methodologies:

### Research Methodology Taxonomy

```mermaid
graph LR
    A["Traditional Methods"] --> A1["Pattern-Based<br/>Lines 38-47"]
    A --> A2["Statistical Methods<br/>Lines 48-80"]
    
    A2 --> A21["Feature-Based<br/>Lines 50-56"]
    A2 --> A22["Kernel-Based<br/>Lines 57-65"]
    A2 --> A23["Graphical Models<br/>Lines 66-71"]
    A2 --> A24["Embedding Models<br/>Lines 72-80"]
    
    B["Neural Methods"] --> B1["Core Architectures<br/>Lines 83-107"]
    B --> B2["Advanced Techniques<br/>Lines 108-137"]
    
    B1 --> B11["Recursive Neural Networks<br/>Lines 83-87"]
    B1 --> B12["CNNs<br/>Lines 88-94"]
    B1 --> B13["RNNs<br/>Lines 95-101"]
    B1 --> B14["Graph Neural Networks<br/>Lines 102-107"]
    
    B2 --> B21["Attention Mechanisms<br/>Lines 108-113"]
    B2 --> B22["Transformers and BERT<br/>Lines 131-137"]
    B2 --> B23["Universal Schema<br/>Lines 125-130"]
    
    C["Advanced Applications"] --> C1["Distant Supervision<br/>Lines 138-175"]
    C --> C2["Few-Shot Learning<br/>Lines 176-183"]
    C --> C3["Document-Level<br/>Lines 184-197"]
    C --> C4["Open IE<br/>Lines 198-207"]
```

Sources: [README.md:38-215]()

## Dataset Ecosystem

The repository catalogs key datasets across different training paradigms and extraction scopes:

| Dataset Type | Primary Datasets | Line References | Characteristics |
|--------------|------------------|-----------------|-----------------|
| Sentence-Level | `ACE 2005`, `SemEval-2010`, `TACRED` | [README.md:20-22]() | Supervised learning, entity pair focus |
| Distantly Supervised | `NYT Dataset` | [README.md:26]() | Large-scale, noisy labels |
| Few-Shot | `FewRel` | [README.md:30]() | Limited training examples |
| Document-Level | `DocRED` | [README.md:34]() | Multi-sentence relation extraction |

### Dataset Integration Architecture

```mermaid
graph TD
    A["Dataset Catalog<br/>README.md Lines 14-35"] --> B["OpenNRE Framework<br/>Line 16"]
    
    A --> C["ACE2005<br/>Line 20"]
    A --> D["SemEval2010<br/>Line 21"]
    A --> E["NYT<br/>Line 26"]
    A --> F["FewRel<br/>Line 30"]
    A --> G["DocRED<br/>Line 34"]
    
    B --> H["JSON Format Downloads<br/>Line 16"]
    B --> I["Preprocessing Tools"]
    B --> J["Evaluation Metrics"]
    
    C --> K["Sentence-Level RE"]
    D --> K
    E --> L["Distant Supervision"]
    F --> M["Few-Shot Learning"]
    G --> N["Document-Level RE"]
    
    H --> O["Research Implementation"]
    I --> O
    J --> O
```

Sources: [README.md:14-35]()

## Research Evolution Timeline

The bibliography provides insight into the chronological development of NRE research:

### Historical Progression

```mermaid
graph LR
    A["2007-2010<br/>Foundation Era"] --> B["2011-2013<br/>Integration Period"]
    B --> C["2014-2015<br/>Neural Revolution"]
    C --> D["2016-2017<br/>Advanced Methods"]
    D --> E["2018+<br/>Sophisticated Techniques"]
    
    A --> A1["bunescu2007learning<br/>mintz2009distant"]
    B --> B1["riedel2010modeling<br/>socher2012semantic"]
    C --> C1["zeng2014relation<br/>santos2015classifying"]
    D --> D1["lin2016neural<br/>wu2017adversarial"]
    E --> E1["feng2018reinforcement<br/>han2018fewrel"]
```

Sources: [nrepapers.bib:1-273]()

## Integration with Implementation Framework

The repository serves as a bridge between theoretical research and practical implementation through its connection to the OpenNRE framework:

```mermaid
graph TD
    A["NREPapers Research Hub"] --> B["OpenNRE Implementation"]
    
    A --> A1["Paper Recommendations<br/>README.md Lines 38-215"]
    A --> A2["Dataset Specifications<br/>README.md Lines 14-35"]
    A --> A3["Methodology Guidelines<br/>README.md Lines 8-13"]
    
    B --> B1["Model Implementations"]
    B --> B2["Dataset Loaders<br/>JSON Format"]
    B --> B3["Training Framework"]
    B --> B4["Evaluation Tools"]
    
    A1 --> C["Research-to-Code Mapping"]
    A2 --> D["Data Preprocessing"]
    A3 --> E["Method Selection"]
    
    C --> B1
    D --> B2
    E --> B3
```

Sources: [README.md:6](), [README.md:16]()

## Community Resource Structure

The repository functions as a community-maintained resource with standardized organization:

### Content Maintenance System

| Component | Function | File Location | Update Frequency |
|-----------|----------|---------------|------------------|
| Paper Lists | Curated research papers | [README.md:38-215]() | Community-driven |
| Citations | BibTeX references | [nrepapers.bib:1-273]() | Synchronized |
| Dataset Links | Resource accessibility | [README.md:14-35]() | Maintained |
| Framework Integration | Implementation bridge | [README.md:6]() | Version-tracked |

This systematic organization enables researchers to navigate from theoretical concepts to practical implementation, making the NREPapers repository an essential starting point for anyone working in neural relation extraction.

Sources: [README.md:1-215](), [nrepapers.bib:1-273]()

---

