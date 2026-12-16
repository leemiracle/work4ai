<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/NREPapers · page 6 Datasets and Resources · fetched 2026-11-19 -->

# Datasets and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide to the datasets and external resources available for Neural Relation Extraction (NRE) research as cataloged in the NREPapers repository. It covers dataset categorization, access mechanisms, and the integration with practical implementation frameworks.

For information about the methodological approaches that utilize these datasets, see [Traditional Methods](#2) and [Neural Methods](#3). For details on specialized applications of these datasets, see [Specialized Applications](#5).

## Dataset Taxonomy and Access Framework

The NREPapers repository organizes NRE datasets into four primary categories based on training paradigms and extraction scope. All datasets are accessible through the OpenNRE framework for practical implementation.

### Dataset Classification System

```mermaid
graph TD
    A["NRE Dataset Ecosystem"] --> B["Sentence-Level Datasets"]
    A --> C["Distantly Supervised Datasets"] 
    A --> D["Few-Shot Datasets"]
    A --> E["Document-Level Datasets"]
    
    B --> B1["ACE 2005 Dataset"]
    B --> B2["SemEval-2010 Task 8"]
    B --> B3["TACRED"]
    
    C --> C1["NYT Dataset"]
    
    D --> D1["FewRel 1.0"]
    D --> D2["FewRel 2.0"]
    
    E --> E1["DocRED"]
    
    F["OpenNRE Framework"] --> G["JSON Format Downloads"]
    F --> H["Training/Testing Infrastructure"]
    F --> I["Model Implementation Tools"]
    
    B1 --> G
    B2 --> G
    B3 --> G
    C1 --> G
    D1 --> G
    D2 --> G
    E1 --> G
```

Sources: [README.md:14-35]()

### OpenNRE Integration Architecture

```mermaid
graph LR
    A["README.md Dataset Catalog"] --> B["OpenNRE Framework"]
    B --> C["thunlp/OpenNRE Repository"]
    
    subgraph "Dataset Access Pipeline"
        D["Dataset Links"] --> E["JSON Format Downloads"]
        E --> F["Training Framework"]
        F --> G["Model Testing"]
    end
    
    subgraph "Dataset Categories"
        H["sentence_level_datasets"]
        I["distant_supervision_datasets"] 
        J["few_shot_datasets"]
        K["document_level_datasets"]
    end
    
    C --> D
    H --> E
    I --> E
    J --> E
    K --> E
    
    subgraph "Implementation Tools"
        L["model_implementations"]
        M["evaluation_metrics"]
        N["preprocessing_utilities"]
    end
    
    G --> L
    G --> M
    G --> N
```

Sources: [README.md:6](), [README.md:16]()

## Sentence-Level Datasets

Sentence-level datasets focus on extracting relations between entities that occur within individual sentences. These datasets provide fully supervised training data with manual annotations.

| Dataset | Description | Key Characteristics | Access Link |
|---------|-------------|-------------------|-------------|
| ACE 2005 | Automatic Content Extraction dataset | Multiple relation types, entity mention classification | LDC2006T06 |
| SemEval-2010 Task 8 | Semantic relation classification | 9 relation types plus Other, directional relations | SemEval Task 8 |
| TACRED | Large-scale relation extraction dataset | 42 relation types, 106,264 examples | Stanford NLP |

### ACE 2005 Dataset

The ACE 2005 dataset represents one of the foundational resources for supervised relation extraction, providing comprehensive entity and relation annotations.

```mermaid
graph TD
    A["ACE 2005 Dataset"] --> B["Entity Types"]
    A --> C["Relation Types"]
    A --> D["Annotation Structure"]
    
    B --> B1["Person"]
    B --> B2["Organization"] 
    B --> B3["Location"]
    B --> B4["Facility"]
    B --> B5["GPE (Geo-Political Entity)"]
    
    C --> C1["Physical Relations"]
    C --> C2["Personal/Social Relations"]
    C --> C3["Employment/Membership"]
    C --> C4["Agent-Artifact Relations"]
    
    D --> D1["Document Level"]
    D --> D2["Sentence Level"]
    D --> D3["Entity Mentions"]
    D --> D4["Relation Mentions"]
```

Sources: [README.md:20]()

## Distantly Supervised Datasets

Distantly supervised datasets address the scarcity of labeled training data by automatically generating labels using existing knowledge bases, accepting some level of noise in exchange for scale.

### NYT Dataset

The New York Times dataset represents the seminal work in distant supervision, aligning Freebase relations with news article text.

| Characteristic | Value |
|----------------|-------|
| Source | New York Times articles + Freebase |
| Training Instances | ~570K |
| Relations | 53 Freebase relation types |
| Noise Level | High (distant supervision assumption) |
| Evaluation | Manual annotation subset |

Sources: [README.md:26]()

## Few-Shot Learning Datasets

Few-shot datasets enable evaluation of models' ability to learn new relations from limited examples, addressing the challenge of relation extraction in low-resource scenarios.

### FewRel Dataset Family

```mermaid
graph TD
    A["FewRel Dataset Family"] --> B["FewRel 1.0"]
    A --> C["FewRel 2.0"]
    
    B --> B1["64 Training Relations"]
    B --> B2["16 Validation Relations"] 
    B --> B3["20 Test Relations"]
    B --> B4["Wikipedia Source"]
    
    C --> C1["Domain Adaptation"]
    C --> C2["None-of-the-Above Detection"]
    C --> C3["Pubmed Biomedical Domain"]
    C --> C4["Enhanced Evaluation"]
    
    subgraph "Evaluation Protocols"
        D["N-way K-shot"]
        E["5-way 1-shot"]
        F["5-way 5-shot"] 
        G["10-way 1-shot"]
        H["10-way 5-shot"]
    end
    
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
```

Sources: [README.md:30]()

## Document-Level Datasets

Document-level datasets extend relation extraction beyond sentence boundaries, requiring models to identify relations between entities mentioned across multiple sentences within documents.

### DocRED Dataset

DocRED addresses the limitation of sentence-level extraction by providing document-level relation annotations with complex entity interactions.

| Feature | Specification |
|---------|---------------|
| Documents | 5,053 Wikipedia articles |
| Relations | 96 frequent relation types |
| Entity Mentions | Multiple per document |
| Relation Instances | 56,354 relational facts |
| Evidence Sentences | Multi-sentence reasoning required |

```mermaid
graph TD
    A["DocRED Dataset Structure"] --> B["Document Collection"]
    A --> C["Annotation Schema"]
    A --> D["Evaluation Metrics"]
    
    B --> B1["Wikipedia Articles"]
    B --> B2["Multi-paragraph Text"]
    B --> B3["Entity Coreference"]
    
    C --> C1["Entity Mentions"]
    C --> C2["Relation Labels"]
    C --> C3["Evidence Sentences"]
    C --> C4["Supporting Facts"]
    
    D --> D1["Precision/Recall/F1"]
    D --> D2["Intra-sentence Relations"]
    D --> D3["Inter-sentence Relations"]
    D --> D4["Overall Performance"]
```

Sources: [README.md:34]()

## Resource Access and Implementation

### OpenNRE Framework Integration

The primary mechanism for accessing these datasets is through the OpenNRE framework, which provides standardized data formats and evaluation protocols.

```mermaid
graph LR
    subgraph "NREPapers Repository"
        A["README.md"]
        B["Dataset Catalog"]
        C["Paper References"]
    end
    
    subgraph "OpenNRE Framework"
        D["thunlp/OpenNRE"]
        E["Dataset Downloads"]
        F["JSON Format"]
        G["Training Scripts"]
        H["Evaluation Tools"]
    end
    
    subgraph "Research Workflow"
        I["Dataset Selection"]
        J["Model Training"]
        K["Performance Evaluation"]
        L["Results Comparison"]
    end
    
    A --> D
    B --> E
    E --> F
    F --> G
    G --> H
    
    I --> E
    J --> G
    K --> H
    L --> H
```

Sources: [README.md:6](), [README.md:16]()

### Dataset Format Standardization

All datasets available through OpenNRE follow a consistent JSON format structure:

| Component | Description |
|-----------|-------------|
| `sentence` | Input text containing entity mentions |
| `head` | Head entity information and position |
| `tail` | Tail entity information and position |
| `relation` | Relation label or identifier |
| `pos1` | Position embeddings for head entity |
| `pos2` | Position embeddings for tail entity |

### Research Application Pipeline

```mermaid
graph TD
    A["Research Question"] --> B["Dataset Selection"]
    B --> C["Data Access via OpenNRE"]
    C --> D["Preprocessing"]
    D --> E["Model Implementation"]
    E --> F["Training & Evaluation"]
    F --> G["Results Analysis"]
    
    subgraph "Dataset Categories Available"
        H["Sentence-Level: ACE, SemEval, TACRED"]
        I["Distant Supervision: NYT"]
        J["Few-Shot: FewRel 1.0/2.0"]
        K["Document-Level: DocRED"]
    end
    
    B --> H
    B --> I
    B --> J
    B --> K
    
    subgraph "Implementation Resources"
        L["Neural Architectures"]
        M["Evaluation Metrics"]
        N["Baseline Models"]
    end
    
    E --> L
    F --> M
    G --> N
```

Sources: [README.md:14-35]()

## External Resource Ecosystem

### Academic Paper Integration

The dataset catalog is integrated with the comprehensive paper collection, enabling researchers to trace the evolution and application of each dataset across different methodological approaches.

| Integration Point | Description |
|------------------|-------------|
| Original Papers | Links to dataset introduction papers |
| Application Studies | Papers utilizing each dataset |
| Benchmark Results | Performance comparisons across methods |
| Methodological Evolution | How datasets enabled new approaches |

Sources: [README.md:36-215]()

---

