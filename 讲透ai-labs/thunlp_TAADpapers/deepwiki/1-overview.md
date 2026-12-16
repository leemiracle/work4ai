<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/TAADpapers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The TAADpapers repository serves as a comprehensive, curated collection of research papers on Textual Adversarial Attack and Defense (TAAD). This system functions as an academic bibliography and resource index, providing researchers and practitioners with organized access to the current state of adversarial attack and defense research in natural language processing.

The repository's scope encompasses research papers across multiple categories including toolkits, surveys, attack methodologies, defense mechanisms, certified robustness, and evaluation benchmarks. For detailed information about specific research areas, see [Research Domain Organization](#2). For technical documentation of the maintenance tools, see [Repository Maintenance](#4).

## Repository Architecture

The TAADpapers system operates as a documentation-centric repository where the primary content and functionality reside within a single README.md file that serves both as data store and user interface.

```mermaid
graph TB
    subgraph "TAADpapers Repository Structure"
        README["README.md<br/>Main Content Index<br/>155 Papers Catalogued"]
        COUNTER["count_paper_number.py<br/>Paper Counting Utility"]
        LICENSE["LICENSE<br/>MIT License Terms"]
    end
    
    subgraph "External Resources"
        ARXIV["arXiv Papers"]
        ACL["ACL Anthology"]
        GITHUB["GitHub Repositories"]
        DATASETS["Research Datasets"]
    end
    
    subgraph "User Interactions"
        RESEARCHER["Academic Researchers"]
        PRACTITIONER["ML Practitioners"]
        MAINTAINER["Repository Maintainer"]
    end
    
    README --> ARXIV
    README --> ACL
    README --> GITHUB
    README --> DATASETS
    
    RESEARCHER --> README
    PRACTITIONER --> README
    MAINTAINER --> COUNTER
    COUNTER --> README
    MAINTAINER --> README
```

**Repository Structure and Maintenance Workflow**

Sources: [README.md:1-233](), [count_paper_number.py]()

The system architecture centers on three primary components:

### Core Content System
The `README.md` file functions as the primary system component, containing structured academic content organized into hierarchical sections. This file maintains references to 155 papers across various TAAD research categories, with each entry including bibliographic information, external links, and classification labels.

### Automated Maintenance Tools  
The `count_paper_number.py` script provides automated verification of the collection's integrity by parsing the README content and generating statistics on paper counts across different research sections.

### Legal Framework
The `LICENSE` file establishes the MIT license terms governing the repository's usage and distribution.

```mermaid
sequenceDiagram
    participant M as "Repository Maintainer"
    participant README as "README.md"
    participant COUNTER as "count_paper_number.py"
    participant EXTERNAL as "External Resources"
    
    M->>README: "Add new paper entries"
    M->>COUNTER: "Execute paper counting"
    COUNTER->>README: "Parse content structure"
    COUNTER->>COUNTER: "Generate section statistics"
    COUNTER->>M: "Return paper counts"
    M->>README: "Verify content accuracy"
    M->>EXTERNAL: "Validate external links"
    EXTERNAL-->>M: "Confirm resource availability"
    M->>README: "Commit validated updates"
```

**Content Organization Framework**

Sources: [README.md:13-27](), [README.md:42-44]()

The repository implements a dual-axis classification system for organizing research papers:

### Primary Content Categories
1. **Toolkits** (`README.md` lines 29-33): Implementation frameworks including RobustQA, SeqAttack, OpenAttack, and TextAttack
2. **Survey Papers** (`README.md` lines 35-40): Literature reviews and field overviews
3. **Attack Papers** (`README.md` lines 42-146): Adversarial attack methodologies organized by perturbation level
4. **Defense Papers** (`README.md` lines 148-181): Defense mechanisms and robustness techniques
5. **Certified Robustness** (`README.md` lines 184-198): Mathematical robustness guarantees
6. **Benchmark and Evaluation** (`README.md` lines 201-216): Assessment methodologies and datasets

### Attack Classification Taxonomy
Each attack paper receives classification labels indicating the attacker's knowledge level about the target model:

- `gradient` (white-box): Complete model access including gradients
- `score`: Access to output scores and decisions  
- `decision`: Access only to final decisions
- `blind`: No model information available

```mermaid
graph LR
    subgraph "Attack Knowledge Levels"
        GRADIENT["gradient/white<br/>Full Model Access"]
        SCORE["score<br/>Output Scores Available"]
        DECISION["decision<br/>Decision Only"]
        BLIND["blind<br/>No Model Information"]
    end
    
    subgraph "Perturbation Granularity"
        SENTENCE["Sentence-level<br/>Paraphrasing & Modification"]
        WORD["Word-level<br/>Synonym Substitution"]
        CHAR["Character-level<br/>Typos & Character Changes"]
        MULTI["Multi-level<br/>Combined Approaches"]
    end
    
    GRADIENT -.-> SENTENCE
    GRADIENT -.-> WORD
    GRADIENT -.-> CHAR
    GRADIENT -.-> MULTI
    
    SCORE -.-> SENTENCE
    SCORE -.-> WORD
    SCORE -.-> CHAR
    SCORE -.-> MULTI
    
    DECISION -.-> SENTENCE
    DECISION -.-> WORD
    DECISION -.-> CHAR
    DECISION -.-> MULTI
    
    BLIND -.-> SENTENCE
    BLIND -.-> WORD
    BLIND -.-> CHAR
    BLIND -.-> MULTI
```

**System Maintenance and Quality Assurance**

Sources: [README.md:4](), [README.md:7-11]()

The repository employs both automated and manual maintenance processes:

### Automated Quality Control
The `count_paper_number.py` utility script provides automated verification of the collection's completeness and structural integrity. The script generates statistics reflected in the repository's badge system, currently showing 155 catalogued papers.

### Manual Curation Process
The system relies on manual curation by academic maintainers who validate new entries, verify external links, and ensure classification accuracy. The current maintainer is Chenghao Yang at UChicago, with previous contributions from THUNLP researchers.

### Version Control and Collaboration
The repository uses GitHub's collaborative features, welcoming pull requests for new paper submissions and corrections, as indicated by the "PRs-Welcome" badge system.

Sources: [README.md:4](), [README.md:227-233]()

---

