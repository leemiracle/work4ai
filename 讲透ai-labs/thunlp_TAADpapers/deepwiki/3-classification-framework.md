<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · page 3 Classification Framework · fetched 2026-11-19 -->

# Classification Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the dual-axis classification system used throughout the TAADpapers repository to categorize textual adversarial attacks. The framework provides a systematic approach to organizing research papers based on two key dimensions: the granularity of text perturbations and the level of knowledge an attack has about the target model.

For information about the specific attack categories, see [Adversarial Attack Research](#2.3). For details about the repository maintenance tools that process these classifications, see [Repository Maintenance](#4).

## Overview

The TAADpapers classification framework employs a two-dimensional taxonomy to categorize adversarial attacks on NLP systems. This systematic approach enables researchers to quickly identify relevant work based on their specific research interests and constraints.

### Dual-Axis Classification System

```mermaid
graph TB
    subgraph "Classification Framework"
        CF["Classification Framework"]
        
        subgraph "Perturbation Level Axis"
            PL["Perturbation Level"]
            SL["Sentence-level"]
            WL["Word-level"] 
            CL["Char-level"]
            ML["Multi-level"]
        end
        
        subgraph "Knowledge Level Axis"
            KL["Attack Knowledge"]
            GR["gradient/white"]
            SC["score"]
            DC["decision"]
            BL["blind"]
        end
        
        subgraph "Applied Classification"
            AC["Applied to Papers"]
            P1["Paper with 'gradient' + 'Word-level'"]
            P2["Paper with 'score' + 'Sentence-level'"]
            P3["Paper with 'blind' + 'Char-level'"]
        end
    end
    
    CF --> PL
    CF --> KL
    PL --> SL
    PL --> WL
    PL --> CL
    PL --> ML
    KL --> GR
    KL --> SC
    KL --> DC
    KL --> BL
    
    CF --> AC
    AC --> P1
    AC --> P2
    AC --> P3
```

Sources: [README.md:17-21](), [README.md:44]()

### Framework Implementation in Repository Structure

```mermaid
flowchart TD
    RM["README.md"]
    
    subgraph "Section Structure"
        S21["Section 2.1 Sentence-level Attack"]
        S22["Section 2.2 Word-level Attack"]
        S23["Section 2.3 Char-level Attack"]
        S24["Section 2.4 Multi-level Attack"]
    end
    
    subgraph "Paper Entries"
        PE1["Paper Entry with Labels"]
        PE2["gradient score blind labels"]
        PE3["Applied to individual papers"]
    end
    
    subgraph "Processing Tools"
        CPN["count_paper_number.py"]
        CNT["Paper counting by section"]
    end
    
    RM --> S21
    RM --> S22
    RM --> S23
    RM --> S24
    
    S21 --> PE1
    S22 --> PE1
    S23 --> PE1
    S24 --> PE1
    
    PE1 --> PE2
    PE2 --> PE3
    
    RM --> CPN
    CPN --> CNT
```

Sources: [README.md:15-26](), [count_paper_number.py]()

## Perturbation Level Taxonomy

The perturbation level axis categorizes attacks based on the granularity at which they modify input text. This classification is implemented through the section structure in the README.md file.

### Perturbation Categories

| Level | Section | Description | Implementation |
|-------|---------|-------------|----------------|
| Sentence-level | `2.1 Sentence-level Attack` | Modifications at sentence or phrase level | [README.md:46-64]() |
| Word-level | `2.2 Word-level Attack` | Word substitutions and modifications | [README.md:66-111]() |
| Character-level | `2.3 Char-level Attack` | Character insertions, deletions, substitutions | [README.md:113-130]() |
| Multi-level | `2.4 Multi-level Attack` | Combined or cross-granularity approaches | [README.md:132-146]() |

### Perturbation Level Distribution

```mermaid
graph LR
    subgraph "Perturbation Level Classification"
        SLA["2.1 Sentence-level Attack<br/>Lines 46-64"]
        WLA["2.2 Word-level Attack<br/>Lines 66-111"] 
        CLA["2.3 Char-level Attack<br/>Lines 113-130"]
        MLA["2.4 Multi-level Attack<br/>Lines 132-146"]
    end
    
    subgraph "Section Processing"
        CPN["count_paper_number.py"]
        SEC["Section counting logic"]
    end
    
    SLA --> CPN
    WLA --> CPN
    CLA --> CPN
    MLA --> CPN
    CPN --> SEC
```

Sources: [README.md:17-21](), [README.md:46-146]()

## Attack Knowledge Taxonomy

The knowledge level axis categorizes attacks based on the amount of information available about the target model. This classification is applied through inline labels within paper entries.

### Knowledge Level Categories

The framework defines four distinct knowledge levels:

```mermaid
graph TD
    subgraph "Attack Knowledge Levels"
        AK["Attack Knowledge Classification"]
        
        GW["gradient/white<br/>Complete model access"]
        SC["score<br/>Output scores available"]
        DC["decision<br/>Only final decisions"]
        BL["blind<br/>No model information"]
    end
    
    AK --> GW
    AK --> SC  
    AK --> DC
    AK --> BL
    
    subgraph "Information Access Level"
        HIGH["High Information"]
        MED["Medium Information"]
        LOW["Low Information"]
        NONE["No Information"]
    end
    
    GW --> HIGH
    SC --> MED
    DC --> LOW
    BL --> NONE
```

Sources: [README.md:44]()

### Knowledge Label Implementation

The knowledge labels are implemented as inline tags within paper entries:

| Label | Full Description | Information Available | Examples in Codebase |
|-------|------------------|----------------------|---------------------|
| `gradient` | White-box access | Complete model information | [README.md:48](), [README.md:51]() |
| `score` | Score-based attack | Output confidence scores | [README.md:50](), [README.md:55]() |
| `decision` | Decision-based attack | Only output decisions | [README.md:58](), [README.md:85]() |
| `blind` | Blind attack | No model information | [README.md:47](), [README.md:54]() |

Sources: [README.md:44](), [README.md:47-146]()

## Multi-Label Classification System

The framework supports multi-label classification, where papers can be assigned multiple knowledge level labels simultaneously.

### Multi-Label Examples

```mermaid
graph TB
    subgraph "Multi-Label Paper Classifications"
        P1["Paper: Adversarial Examples for Evaluating Reading Comprehension Systems"]
        P1L["Labels: score decision blind"]
        
        P2["Paper: Evaluating and Enhancing the Robustness of Neural Network-based Dependency Parsing"]
        P2L["Labels: gradient score"]
        
        P3["Paper: Deep Text Classification Can be Fooled"]
        P3L["Labels: gradient score"]
    end
    
    P1 --> P1L
    P2 --> P2L
    P3 --> P3L
    
    subgraph "Label Processing"
        LP["Label parsing in maintenance tools"]
        CC["Cross-classification counting"]
    end
    
    P1L --> LP
    P2L --> LP
    P3L --> LP
    LP --> CC
```

Sources: [README.md:63](), [README.md:95](), [README.md:108]()

## Framework Application Workflow

The classification framework is applied through a structured process in the repository maintenance workflow:

```mermaid
sequenceDiagram
    participant M as "Maintainer"
    participant R as "README.md"
    participant P as "Paper Entry"
    participant C as "count_paper_number.py"
    
    Note over M,C: Classification Application Process
    
    M->>R: "Add new paper to appropriate section"
    M->>P: "Assign perturbation level by section placement"
    M->>P: "Add knowledge level labels"
    P->>R: "Paper entry with dual-axis classification"
    
    Note over M,C: Validation Process
    
    M->>C: "Execute paper counting script"
    C->>R: "Parse section structure"
    C->>P: "Count papers by classification"
    C->>M: "Return classification statistics"
```

Sources: [README.md:1-234](), [count_paper_number.py]()

## Classification Consistency

The framework maintains consistency through standardized labeling conventions and automated validation tools:

### Label Standardization

- **Perturbation Level**: Determined by section placement in README.md structure
- **Knowledge Level**: Applied as standardized inline labels (`gradient`, `score`, `decision`, `blind`)
- **Multi-labeling**: Multiple knowledge labels separated by spaces
- **Validation**: Processed by count_paper_number.py for consistency checking

### Framework Benefits

1. **Systematic Organization**: Enables structured browsing of research papers
2. **Research Gap Identification**: Reveals under-explored attack categories
3. **Methodology Comparison**: Facilitates comparison across similar attack types
4. **Tool Integration**: Supports automated processing and analysis tools

Sources: [README.md:44](), [README.md:15-26](), [count_paper_number.py]()

---

