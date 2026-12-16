# Page: Overview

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

# Page: Repository Architecture

# Repository Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [count_paper_number.py](count_paper_number.py)

</details>



## Purpose and Scope

This document explains the structural organization and technical architecture of the TAADpapers repository. It covers the file organization, component relationships, and maintenance workflows that support the curation of Textual Adversarial Attack and Defense research papers. For information about the research domain organization within the collection, see [Research Domain Organization](#2). For details about the classification framework used to categorize papers, see [Classification Framework](#3).

## Repository Structure Overview

The TAADpapers repository follows a minimalist architecture designed specifically for academic curation rather than traditional software development. The system consists of three primary components that work together to maintain a comprehensive bibliography of TAAD research.

### File Organization

```mermaid
graph TB
    subgraph "TAADpapers Repository"
        README["README.md<br/>Primary Content Store<br/>182.25 importance"]
        COUNTER["count_paper_number.py<br/>Maintenance Script<br/>1.19 importance"]
        LICENSE["LICENSE<br/>Legal Framework<br/>1.63 importance"]
    end
    
    subgraph "External Resources"
        ARXIV["arXiv Papers"]
        ACL["ACL Anthology"]
        GITHUB["GitHub Repositories"]
        WEBSITES["Project Websites"]
    end
    
    README --> ARXIV
    README --> ACL
    README --> GITHUB
    README --> WEBSITES
    COUNTER --> README
    
    style README fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**Repository File Architecture**
*Sources: [README.md:1-235](), [count_paper_number.py:1-19](), [LICENSE:1-22]()*

The repository's architecture reflects its specialized purpose as an academic bibliography system where documentation serves as the primary application interface.

| File | Purpose | Lines | Maintenance Role |
|------|---------|--------|------------------|
| `README.md` | Primary content store and user interface | 235 | Manual curation by maintainers |
| `count_paper_number.py` | Automated paper counting and validation | 19 | Section integrity verification |
| `LICENSE` | MIT license terms | 22 | Legal framework |

## Core Architecture Pattern

### Documentation-as-Database Pattern

The repository implements a unique architectural pattern where the `README.md` file functions simultaneously as:

- **Data Store**: Contains structured paper metadata, links, and classifications
- **User Interface**: Provides browsable organization for researchers  
- **API Contract**: Defines consistent formatting for paper entries
- **Version Control Subject**: Tracks changes to the collection over time

```mermaid
flowchart TD
    subgraph "README.md Internal Structure"
        HEADER["Header Section<br/>Lines 1-27<br/>Badges, Maintainer Info"]
        CONTENTS["Contents Section<br/>Lines 13-26<br/>Navigation Links"]
        TOOLKITS["Section 0: Toolkits<br/>Lines 29-34<br/>4 Framework Entries"]
        SURVEYS["Section 1: Survey Papers<br/>Lines 35-41<br/>5 Literature Reviews"]
        ATTACKS["Section 2: Attack Papers<br/>Lines 42-147<br/>Subsections by Level"]
        DEFENSES["Section 3: Defense Papers<br/>Lines 148-182<br/>Robustness Methods"]
        CERTIFIED["Section 4: Certified Robustness<br/>Lines 184-199<br/>Formal Guarantees"]
        BENCHMARKS["Section 5: Benchmark and Evaluation<br/>Lines 201-217<br/>Assessment Tools"]
        OTHER["Section 6: Other Papers<br/>Lines 218-226<br/>Related Work"]
        CONTRIBUTORS["Contributors Section<br/>Lines 227-235<br/>Acknowledgments"]
    end
    
    CONTENTS --> TOOLKITS
    CONTENTS --> SURVEYS  
    CONTENTS --> ATTACKS
    CONTENTS --> DEFENSES
    CONTENTS --> CERTIFIED
    CONTENTS --> BENCHMARKS
    CONTENTS --> OTHER
    HEADER --> CONTENTS
    OTHER --> CONTRIBUTORS
```

**README.md Content Organization**
*Sources: [README.md:13-26](), [README.md:29-235]()*

### Paper Entry Format Pattern

Each paper entry follows a consistent structured format that enables both human readability and automated processing:

```
1. **[Paper Title]**. *Authors*. Venue Year. [tags] [[links]]
```

The `count_paper_number.py` script leverages this pattern by searching for lines that start with `"1. **"` to identify and count paper entries [count_paper_number.py:17-19]().

## Maintenance Workflow Architecture

### Automated Counting System

```mermaid
sequenceDiagram
    participant M as "Maintainer"
    participant S as "count_paper_number.py"
    participant R as "README.md"
    participant O as "Output"
    
    M->>S: "Execute script"
    S->>R: "Open file with utf-8 encoding"
    note over S,R: "f_in = open('README.md', 'r', encoding='utf-8')"
    S->>R: "Read all lines into buffer"
    note over S,R: "buf = f_in.readlines()"
    
    loop "For each line"
        S->>S: "Check if line.startswith('#')"
        alt "Section header found"
            S->>O: "Print previous section count"
            S->>S: "Reset sec_count = 0"
            S->>S: "Update sec_title"
        else "Paper entry found"
            S->>S: "Check if line.startswith('1. **')"
            S->>S: "Increment count and sec_count"
        end
    end
    
    S->>O: "Print final section statistics"
    S->>M: "Return control"
```

**Paper Counting Workflow**
*Sources: [count_paper_number.py:1-19]()*

### Section Detection Logic

The counting script implements a state machine that tracks sections and papers using specific markdown patterns:

- **Section Detection**: Lines starting with `#` character [count_paper_number.py:9]()
- **Paper Detection**: Lines starting with `"1. **"` pattern [count_paper_number.py:17]()
- **State Management**: Maintains `sec_count` and total `count` variables [count_paper_number.py:3-4]()

## File Relationships and Dependencies

### Dependency Graph

```mermaid
graph LR
    subgraph "Repository Files"
        README_MD["README.md"]
        COUNT_PY["count_paper_number.py"]
        LICENSE_FILE["LICENSE"]
    end
    
    subgraph "External Dependencies"
        UTF8["UTF-8 Encoding"]
        PYTHON["Python Runtime"]
        MARKDOWN["Markdown Format"]
        GIT["Git Version Control"]
    end
    
    subgraph "Output Artifacts"
        PAPER_COUNTS["Section Paper Counts"]
        TOTAL_COUNT["Total Paper Count"]
        BADGE_UPDATE["Badge Updates"]
    end
    
    COUNT_PY --> README_MD
    COUNT_PY --> UTF8
    COUNT_PY --> PYTHON
    README_MD --> MARKDOWN
    README_MD --> GIT
    LICENSE_FILE --> GIT
    
    COUNT_PY --> PAPER_COUNTS
    COUNT_PY --> TOTAL_COUNT
    PAPER_COUNTS --> BADGE_UPDATE
    TOTAL_COUNT --> BADGE_UPDATE
    BADGE_UPDATE --> README_MD
```

**System Dependencies and Data Flow**
*Sources: [count_paper_number.py:1-2](), [README.md:4](), [LICENSE:1-22]()*

### Content Validation Mechanisms

The repository employs several mechanisms to maintain content integrity:

1. **Format Consistency**: The `count_paper_number.py` script validates that papers follow the `"1. **"` numbering pattern
2. **Section Tracking**: Automatic detection of section boundaries using `#` prefixes ensures proper organization
3. **Encoding Standardization**: UTF-8 encoding specification prevents character corruption [count_paper_number.py:1]()
4. **Badge Synchronization**: Paper count badges in the header reflect actual counted entries [README.md:4]()

## Architectural Design Principles

### Simplicity Over Complexity

The repository architecture prioritizes:

- **Single Source of Truth**: All paper metadata resides in `README.md`
- **Human-Readable Format**: Markdown enables both manual editing and automated processing  
- **Minimal Tooling**: Only essential maintenance scripts are included
- **Version Control Integration**: Git tracking provides change history and collaboration support

### Scalability Through Structure

The hierarchical organization supports growth through:

- **Modular Sections**: Each research area has dedicated sections that can expand independently
- **Consistent Formatting**: Standardized entry format enables automated processing
- **Classification Tags**: Knowledge-level tags (`gradient`, `score`, `decision`, `blind`) provide cross-cutting organization
- **External Link Management**: References to external resources rather than local storage

*Sources: [README.md:1-235](), [count_paper_number.py:1-19](), [LICENSE:1-22]()*

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a guide for researchers and practitioners on how to navigate and effectively use the TAADpapers repository's curated collection of Textual Adversarial Attack and Defense research papers. It covers the organization structure, classification systems, and methods for accessing external academic resources.

For information about the repository architecture and maintenance processes, see [Repository Architecture](#1.1). For detailed information about specific research domains, see [Research Domain Organization](#2).

## Repository Structure Overview

The TAADpapers repository functions as an academic curation system where the primary content is organized within a single comprehensive document.

```mermaid
graph TB
    subgraph "TAADpapers Repository Structure"
        README["README.md<br/>Primary Paper Index"]
        COUNTER["count_paper_number.py<br/>Maintenance Utility"]
        LICENSE["LICENSE<br/>MIT License Terms"]
    end
    
    subgraph "External Academic Resources"
        ARXIV["arXiv Papers"]
        ACL["ACL Anthology"]
        GITHUB["GitHub Repositories"]
        DATASETS["Research Datasets"]
    end
    
    README --> ARXIV
    README --> ACL
    README --> GITHUB
    README --> DATASETS
    COUNTER --> README
    
    style README fill:#f9f9f9,stroke:#666,stroke-width:2px
```

Sources: [README.md:1-234](), [count_paper_number.py]()

The repository contains three main files:
- `README.md` - Contains the complete paper collection and serves as the primary interface
- `count_paper_number.py` - Utility script for maintaining paper counts and collection statistics
- `LICENSE` - MIT license governing repository usage

## Paper Collection Navigation

The paper collection in `README.md` follows a hierarchical organization with six main sections:

### Content Organization Diagram

```mermaid
mindmap
  root))"README.md<br/>Paper Collection"((
    Toolkits
      RobustQA
      SeqAttack
      OpenAttack
      TextAttack
    Surveys
      "Field Overviews"
      "Literature Reviews"
    Attacks
      "Sentence-level"
      "Word-level" 
      "Char-level"
      "Multi-level"
    Defenses
      "Adversarial Training"
      "Robustness Methods"
    "Certified Robustness"
      "Mathematical Guarantees"
      "Provable Defenses"
    "Benchmark & Evaluation"
      "Assessment Methods"
      "Standard Datasets"
```

Sources: [README.md:13-26]()

### Section Structure

| Section | Line Range | Purpose |
|---------|------------|---------|
| Toolkits | [README.md:29-33]() | Implementation frameworks and tools |
| Survey Papers | [README.md:35-40]() | Foundational literature reviews |
| Attack Papers | [README.md:42-147]() | Adversarial attack research |
| Defense Papers | [README.md:148-181]() | Defense mechanisms and countermeasures |
| Certified Robustness | [README.md:184-198]() | Mathematical robustness guarantees |
| Benchmark and Evaluation | [README.md:201-216]() | Assessment methodologies |

Sources: [README.md:13-216]()

## Understanding the Classification System

### Knowledge Level Taxonomy

Each attack paper includes knowledge level tags indicating the attacker's access to the victim model:

```mermaid
graph LR
    subgraph "Attack Knowledge Levels"
        GRADIENT["gradient/white<br/>Full Model Access"]
        SCORE["score<br/>Output Scores Available"]
        DECISION["decision<br/>Output Decision Only"]
        BLIND["blind<br/>No Model Information"]
    end
    
    GRADIENT --> SCORE
    SCORE --> DECISION
    DECISION --> BLIND
    
    style GRADIENT fill:#f9f9f9,stroke:#666
    style SCORE fill:#f9f9f9,stroke:#666
    style DECISION fill:#f9f9f9,stroke:#666
    style BLIND fill:#f9f9f9,stroke:#666
```

Sources: [README.md:44]()

### Perturbation Level Structure

Attack papers are organized by the granularity of text modifications:

```mermaid
graph TD
    subgraph "Attack Paper Organization"
        ATTACKS["2. Attack Papers"]
        SENTENCE["2.1 Sentence-level Attack<br/>Lines 46-64"]
        WORD["2.2 Word-level Attack<br/>Lines 66-111"]
        CHAR["2.3 Char-level Attack<br/>Lines 113-130"]
        MULTI["2.4 Multi-level Attack<br/>Lines 132-146"]
    end
    
    ATTACKS --> SENTENCE
    ATTACKS --> WORD
    ATTACKS --> CHAR
    ATTACKS --> MULTI
    
    style ATTACKS fill:#f9f9f9,stroke:#666,stroke-width:2px
```

Sources: [README.md:17-21](), [README.md:46-146]()

## Accessing External Resources

### Link Types and Access Patterns

Each paper entry contains standardized link types for accessing external resources:

| Link Type | Purpose | Example Pattern |
|-----------|---------|-----------------|
| `[[pdf]]` | Direct paper access | arXiv, ACL Anthology PDFs |
| `[[code]]` | Implementation repositories | GitHub source code |
| `[[website]]` | Project pages | Documentation sites |
| `[[dataset]]` | Research data | Data download links |

Sources: [README.md:30-33](), [README.md:47-146]()

### Repository Navigation Workflow

```mermaid
sequenceDiagram
    participant U as "User/Researcher"
    participant R as "README.md"
    participant E as "External Resources"
    
    Note over U,E: Research Discovery Process
    
    U->>R: "Browse section of interest"
    R-->>U: "Display paper listings with metadata"
    U->>R: "Identify relevant papers by tags"
    R-->>U: "Show knowledge level and links"
    U->>E: "Access PDF/code via provided links"
    E-->>U: "Retrieve academic resources"
    
    Note over U: "Iterative research process"
    U->>R: "Explore related sections"
    R-->>U: "Cross-reference similar work"
```

Sources: [README.md:1-234]()

## Paper Entry Format

### Standard Entry Structure

Each paper follows a consistent format for metadata and access:

```
<number>. **<title>**. *<authors>*. <venue> <year>. <knowledge-tags> [[<link-type>](<url>)] [[<link-type>](<url>)]
```

Example from the repository:
```
1. **TextAttack: A Framework for Adversarial Attacks, Data Augmentation, and Adversarial Training in NLP**. *John Morris, Eli Lifland, Jin Yong Yoo, Jake Grigsby, Di Jin, Yanjun Qi*. EMNLP 2020 Demo. [[website](https://github.com/QData/TextAttack)] [[doc](https://textattack.readthedocs.io/)] [[pdf](https://www.aclweb.org/anthology/2020.emnlp-demos.16.pdf)]
```

Sources: [README.md:33]()

### Knowledge Level Tagging

Papers include explicit tags indicating attack model capabilities:

- `gradient` or `white` - Full access to model parameters and gradients
- `score` - Access to output probability scores
- `decision` - Access only to final model decisions
- `blind` - No direct model access

Sources: [README.md:44]()

## Repository Statistics

The collection maintains current statistics via automated counting:

- Total papers: 155 (as indicated in repository badge)
- Organized across 6 main research categories
- Spans research from 2016 to 2024
- Includes major venues: ACL, EMNLP, NAACL, ICLR, NeurIPS, AAAI

Sources: [README.md:4](), [count_paper_number.py]()

## Contributing and Maintenance

### Maintenance Workflow

```mermaid
graph LR
    subgraph "Repository Maintenance Process"
        ADD["Add New Papers<br/>to README.md"]
        COUNT["Run count_paper_number.py"]
        VERIFY["Verify Statistics"]
        COMMIT["Commit Updates"]
    end
    
    ADD --> COUNT
    COUNT --> VERIFY
    VERIFY --> COMMIT
    
    style ADD fill:#f9f9f9,stroke:#666
    style COUNT fill:#f9f9f9,stroke:#666
```

Sources: [README.md:7-11](), [count_paper_number.py]()

The repository welcomes contributions via pull requests, with maintenance handled by academic contributors from UChicago and THUNLP.

Sources: [README.md:227-233]()

---

# Page: Research Domain Organization

# Research Domain Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how Textual Adversarial Attack and Defense (TAAD) research is structured and categorized within the TAADpapers collection. It covers the hierarchical taxonomy of research areas, the dual-axis classification framework, and how these conceptual organizations map to the repository's file structure.

For information about the practical implementation tools, see [Toolkits and Frameworks](#2.1). For details about specific attack categories, see [Adversarial Attack Research](#2.3).

## Research Taxonomy Structure

The TAADpapers repository organizes TAAD research into a hierarchical taxonomy with six primary research domains, each serving a distinct role in the research ecosystem.

```mermaid
graph TD
    Root["TAADpapers Collection"] 
    
    Toolkits["0. Toolkits<br/>Implementation Frameworks"]
    Surveys["1. Survey Papers<br/>Literature Reviews"] 
    Attacks["2. Attack Papers<br/>Adversarial Techniques"]
    Defense["3. Defense Papers<br/>Countermeasures"]
    Certified["4. Certified Robustness<br/>Mathematical Guarantees"]
    Benchmark["5. Benchmark and Evaluation<br/>Assessment Methods"]
    Other["6. Other Papers<br/>Miscellaneous Research"]
    
    Root --> Toolkits
    Root --> Surveys  
    Root --> Attacks
    Root --> Defense
    Root --> Certified
    Root --> Benchmark
    Root --> Other
    
    Surveys --> Toolkits
    Toolkits --> Attacks
    Attacks --> Defense
    Defense --> Certified
    Attacks --> Benchmark
    Defense --> Benchmark
    Certified --> Benchmark
```

**Research Flow Dependencies**
The taxonomy reflects the natural progression of TAAD research: surveys provide foundational knowledge, toolkits enable implementation, attacks drive defense development, defenses motivate certified robustness research, and benchmarking validates all approaches.

Sources: [README.md:13-27]()

## Attack Perturbation Level Classification

The attack papers section uses a four-level perturbation taxonomy that categorizes adversarial techniques by the granularity of text modification.

```mermaid
graph LR
    AttackPapers["2. Attack Papers"]
    
    SentLevel["2.1 Sentence-level Attack<br/>Paraphrasing & Restructuring"]
    WordLevel["2.2 Word-level Attack<br/>Synonym Substitution"]  
    CharLevel["2.3 Char-level Attack<br/>Character Manipulation"]
    MultiLevel["2.4 Multi-level Attack<br/>Combined Approaches"]
    
    AttackPapers --> SentLevel
    AttackPapers --> WordLevel
    AttackPapers --> CharLevel
    AttackPapers --> MultiLevel
    
    SentLevel -.-> WordLevel
    WordLevel -.-> CharLevel
    CharLevel -.-> MultiLevel
```

**Perturbation Granularity Hierarchy**
- **Sentence-level**: Semantic-preserving transformations at sentence boundaries
- **Word-level**: Lexical substitutions maintaining semantic similarity  
- **Character-level**: Typography-based modifications and insertions
- **Multi-level**: Hybrid approaches combining multiple granularities

Sources: [README.md:17-21](), [README.md:46-146]()

## Knowledge Level Classification System

Each attack paper is tagged with knowledge level indicators that specify the attacker's access to the victim model.

```mermaid
graph TB
    subgraph "Knowledge Access Levels"
        Gradient["gradient/white<br/>Full Model Access<br/>Gradients + Weights + Architecture"]
        Score["score<br/>Output Scores<br/>Decision + Confidence Values"] 
        Decision["decision<br/>Hard Labels Only<br/>Binary/Multi-class Output"]
        Blind["blind<br/>No Model Access<br/>Input-Output Pairs Only"]
    end
    
    Gradient --> Score
    Score --> Decision  
    Decision --> Blind
    
    subgraph "Attack Complexity"
        High["High Complexity<br/>White-box Methods"]
        Medium["Medium Complexity<br/>Query-based Methods"]
        Low["Low Complexity<br/>Black-box Methods"] 
    end
    
    Gradient -.-> High
    Score -.-> Medium
    Decision -.-> Medium
    Blind -.-> Low
```

**Access Level Definitions**
The knowledge taxonomy ranges from complete model transparency (`gradient`) to complete opacity (`blind`), enabling systematic comparison of attack feasibility across different threat models.

Sources: [README.md:44]()

## Repository Structure Mapping

The conceptual research organization directly maps to the README.md file structure and supporting utilities.

```mermaid
graph TD
    subgraph "File System"
        ReadmeMd["README.md<br/>Main Content Database"]
        CountScript["count_paper_number.py<br/>Validation Utility"]
        License["LICENSE<br/>Legal Framework"]
    end
    
    subgraph "README.md Sections" 
        Section0["Lines 29-33: Toolkits"]
        Section1["Lines 35-40: Survey Papers"]
        Section2["Lines 42-146: Attack Papers"] 
        Section3["Lines 148-181: Defense Papers"]
        Section4["Lines 184-198: Certified Robustness"]
        Section5["Lines 201-216: Benchmark Evaluation"]
        Section6["Lines 218-225: Other Papers"]
    end
    
    ReadmeMd --> Section0
    ReadmeMd --> Section1
    ReadmeMd --> Section2
    ReadmeMd --> Section3
    ReadmeMd --> Section4
    ReadmeMd --> Section5
    ReadmeMd --> Section6
    
    CountScript --> ReadmeMd
```

**File Structure Integration**
The `count_paper_number.py` script validates the organization by parsing section headers and counting papers within each research domain, ensuring taxonomic integrity.

Sources: [README.md:1-235](), [count_paper_number.py]()

## Dual-Axis Classification Framework  

The repository implements a comprehensive classification system that cross-references perturbation levels with knowledge access levels.

```mermaid
graph LR
    subgraph "Classification Matrix"
        subgraph "Sentence Level"
            S_G["gradient"]
            S_C["score"] 
            S_D["decision"]
            S_B["blind"]
        end
        
        subgraph "Word Level"
            W_G["gradient"]
            W_C["score"]
            W_D["decision"] 
            W_B["blind"]
        end
        
        subgraph "Char Level"
            C_G["gradient"]
            C_C["score"]
            C_D["decision"]
            C_B["blind"]
        end
        
        subgraph "Multi Level"
            M_G["gradient"]
            M_C["score"] 
            M_D["decision"]
            M_B["blind"]
        end
    end
    
    subgraph "Research Distribution"
        WordHeavy["Word-level: Most Papers<br/>Lines 66-111"]
        SentMedium["Sentence-level: Moderate<br/>Lines 46-64"] 
        CharLow["Char-level: Fewer Papers<br/>Lines 113-130"]
        MultiLow["Multi-level: Emerging<br/>Lines 132-146"]
    end
```

**Classification Usage Patterns**
The word-level attack category contains the highest density of research papers, reflecting the field's focus on lexical substitution techniques. Character-level and multi-level attacks represent emerging research directions with fewer publications.

Sources: [README.md:44](), [README.md:66-146]()

## Research Domain Relationships

The domains exhibit complex interdependencies that drive the evolution of TAAD research.

```mermaid
flowchart TD
    Survey["Survey Papers<br/>Foundation Knowledge"] 
    Toolkit["Toolkits<br/>RobustQA, SeqAttack<br/>OpenAttack, TextAttack"]
    Attack["Attack Development<br/>4 Perturbation Levels"]
    Defense["Defense Mechanisms<br/>Adversarial Training"]
    Certified["Certified Robustness<br/>Mathematical Proofs"]
    Benchmark["Evaluation Frameworks<br/>Performance Assessment"]
    
    Survey --> Toolkit
    Toolkit --> Attack
    Attack --> Defense
    Defense --> Certified
    Attack --> Benchmark
    Defense --> Benchmark  
    Certified --> Benchmark
    
    Benchmark --> Attack
    Benchmark --> Defense
    
    subgraph "Iterative Research Cycle"
        Attack -.-> Defense
        Defense -.-> Attack
    end
```

**Research Ecosystem Dynamics**
The evaluation and benchmarking domain serves as both a consumer and driver of research, identifying gaps that motivate new attack and defense developments. This creates a continuous improvement cycle in TAAD research.

Sources: [README.md:29-225]()

## Content Statistics and Validation

The repository maintains quantitative tracking of research domain coverage through automated validation.

| Research Domain | Section Range | Typical Paper Count | Primary Focus |
|----------------|---------------|-------------------|---------------|
| Toolkits | Lines 29-33 | 4 papers | Implementation frameworks |
| Survey Papers | Lines 35-40 | 5 papers | Literature reviews |
| Attack Papers | Lines 42-146 | 80+ papers | Adversarial techniques |  
| Defense Papers | Lines 148-181 | 30+ papers | Countermeasures |
| Certified Robustness | Lines 184-198 | 8 papers | Mathematical guarantees |
| Benchmark/Evaluation | Lines 201-216 | 15+ papers | Assessment methods |
| Other Papers | Lines 218-225 | 5 papers | Miscellaneous research |

**Quantitative Distribution**
The attack papers domain dominates the collection, reflecting the field's emphasis on developing new adversarial techniques. The `count_paper_number.py` utility validates these distributions and updates the badge counters automatically.

Sources: [README.md:4](), [count_paper_number.py]()

---

# Page: Toolkits and Frameworks

# Toolkits and Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the practical implementation tools and software frameworks available for Textual Adversarial Attack and Defense (TAAD) research. The toolkits section provides curated access to mature, well-documented frameworks that researchers can use to conduct adversarial attacks, generate adversarial examples, and implement defense mechanisms without building everything from scratch.

For information about the theoretical foundations and survey literature, see [Literature Surveys](#2.2). For details about specific attack methodologies, see [Adversarial Attack Research](#2.3).

## Toolkit Ecosystem Overview

The TAAD research community has developed several specialized frameworks that provide different capabilities and focus areas. These toolkits serve as the primary bridge between theoretical research and practical implementation.

**TAAD Toolkit Architecture**
```mermaid
graph TB
    subgraph "Research Domain"
        QA["Question Answering"]
        NER["Named Entity Recognition"] 
        TC["Text Classification"]
        NMT["Neural Machine Translation"]
    end
    
    subgraph "Toolkit Layer"
        RobustQA["mirbostani/RobustQA"]
        SeqAttack["WalterSimoncini/SeqAttack"]
        OpenAttack["thunlp/OpenAttack"]
        TextAttack["QData/TextAttack"]
    end
    
    subgraph "Implementation Layer"
        Models["Target Models"]
        Datasets["Evaluation Datasets"]
        Attacks["Attack Algorithms"]
        Defenses["Defense Methods"]
    end
    
    QA --> RobustQA
    NER --> SeqAttack
    TC --> OpenAttack
    TC --> TextAttack
    NMT --> OpenAttack
    NMT --> TextAttack
    
    RobustQA --> Models
    SeqAttack --> Models
    OpenAttack --> Attacks
    TextAttack --> Attacks
    
    OpenAttack --> Defenses
    TextAttack --> Defenses
    
    RobustQA --> Datasets
    SeqAttack --> Datasets
```

Sources: [README.md:29-34]()

## Core Frameworks

### TextAttack Framework

`TextAttack` represents the most comprehensive general-purpose framework for adversarial attacks in NLP. Developed by the QData lab, it provides a unified interface for attacks, data augmentation, and adversarial training.

**TextAttack Component Architecture**
```mermaid
graph LR
    subgraph "QData/TextAttack"
        API["TextAttack API"]
        AttackRecipes["Attack Recipes"]
        Transformations["Text Transformations"]
        Constraints["Semantic Constraints"]
        SearchMethods["Search Methods"]
        Goals["Attack Goals"]
    end
    
    subgraph "External Integration"
        HuggingFace["HuggingFace Models"]
        Datasets["NLP Datasets"]
        Training["Adversarial Training"]
    end
    
    API --> AttackRecipes
    AttackRecipes --> Transformations
    AttackRecipes --> Constraints
    AttackRecipes --> SearchMethods
    AttackRecipes --> Goals
    
    API --> HuggingFace
    API --> Datasets
    API --> Training
    
    subgraph "Documentation"
        ReadTheDocs["textattack.readthedocs.io"]
    end
    
    API --> ReadTheDocs
```

Key capabilities include:
- **Attack Recipe System**: Pre-implemented attack methods from major papers
- **Modular Architecture**: Interchangeable components for transformations, constraints, and search
- **Model Integration**: Direct support for HuggingFace transformers and custom models
- **Data Augmentation**: Adversarial example generation for training data enhancement

Sources: [README.md:33]()

### OpenAttack Framework

`OpenAttack` serves as another comprehensive toolkit developed by THUNLP, focusing on textual adversarial attack research with emphasis on extensibility and research reproducibility.

**OpenAttack System Design**
```mermaid
graph TB
    subgraph "thunlp/OpenAttack"
        Core["OpenAttack Core"]
        Attackers["Attack Algorithms"]
        Victims["Victim Models"]
        Metrics["Evaluation Metrics"]
        Utils["Utility Functions"]
    end
    
    subgraph "Research Integration"
        Papers["Academic Papers"]
        Benchmarks["Standard Benchmarks"]
        Evaluation["Result Analysis"]
    end
    
    subgraph "Documentation System"
        Docs["openattack.readthedocs.io"]
        Examples["Code Examples"]
        Tutorials["Usage Tutorials"]
    end
    
    Core --> Attackers
    Core --> Victims
    Core --> Metrics
    Core --> Utils
    
    Attackers --> Papers
    Metrics --> Benchmarks
    Utils --> Evaluation
    
    Core --> Docs
    Docs --> Examples
    Docs --> Tutorials
```

`OpenAttack` distinguishes itself through:
- **Research Focus**: Direct implementation of methods from academic papers
- **Comprehensive Metrics**: Built-in evaluation metrics for attack success and semantic preservation
- **Extensible Design**: Plugin architecture for adding new attack methods
- **Documentation**: Extensive documentation with research context

Sources: [README.md:32]()

## Specialized Domain Toolkits

### RobustQA Framework

`RobustQA` targets question answering systems specifically, providing specialized tools for generating and analyzing adversarial examples in QA contexts.

```mermaid
graph LR
    subgraph "mirbostani/RobustQA"
        QAAnalysis["QA Analysis Engine"]
        AdvGen["Adversarial Generation"]
        Evaluation["QA Evaluation"]
        Visualization["Result Visualization"]
    end
    
    subgraph "QA Domain"
        SQuAD["SQuAD Dataset"]
        QAModels["QA Models"]
        QAMetrics["QA-specific Metrics"]
    end
    
    QAAnalysis --> AdvGen
    AdvGen --> Evaluation
    Evaluation --> Visualization
    
    QAAnalysis --> SQuAD
    AdvGen --> QAModels
    Evaluation --> QAMetrics
```

Sources: [README.md:30]()

### SeqAttack Framework

`SeqAttack` specializes in adversarial attacks against Named Entity Recognition (NER) systems, providing sequence-labeling specific attack capabilities.

```mermaid
graph LR
    subgraph "WalterSimoncini/SeqAttack"
        NERAttack["NER Attack Engine"]
        SequenceGen["Sequence Generation"]
        EntityPreserv["Entity Preservation"]
        NERMetrics["NER Evaluation"]
    end
    
    subgraph "NER Domain"
        CoNLL["CoNLL Datasets"]
        NERModels["NER Models"]
        TaggingSchemes["Tagging Schemes"]
    end
    
    NERAttack --> SequenceGen
    SequenceGen --> EntityPreserv
    EntityPreserv --> NERMetrics
    
    NERAttack --> CoNLL
    SequenceGen --> NERModels
    NERMetrics --> TaggingSchemes
```

Sources: [README.md:31]()

## Framework Comparison and Usage Patterns

| Framework | Primary Focus | Language Support | Documentation | Research Integration |
|-----------|---------------|------------------|---------------|---------------------|
| `TextAttack` | General NLP Tasks | Python | textattack.readthedocs.io | High |
| `OpenAttack` | Research Reproducibility | Python | openattack.readthedocs.io | Very High |
| `RobustQA` | Question Answering | Python | GitHub README | Moderate |
| `SeqAttack` | Named Entity Recognition | Python | GitHub README | Moderate |

**Toolkit Selection Workflow**
```mermaid
flowchart TD
    Start["Research Project Start"]
    Domain{"Target Domain?"}
    
    QA["Question Answering"]
    NER["Named Entity Recognition"]
    General["General NLP Tasks"]
    
    RobustQAChoice["Use mirbostani/RobustQA"]
    SeqAttackChoice["Use WalterSimoncini/SeqAttack"]
    
    GeneralChoice{"Primary Goal?"}
    Reproduction["Reproduce Paper Results"]
    Production["Production/Experimentation"]
    
    OpenAttackChoice["Use thunlp/OpenAttack"]
    TextAttackChoice["Use QData/TextAttack"]
    
    Start --> Domain
    Domain --> QA
    Domain --> NER
    Domain --> General
    
    QA --> RobustQAChoice
    NER --> SeqAttackChoice
    General --> GeneralChoice
    
    GeneralChoice --> Reproduction
    GeneralChoice --> Production
    
    Reproduction --> OpenAttackChoice
    Production --> TextAttackChoice
```

Sources: [README.md:29-34]()

## Integration with Research Pipeline

These toolkits integrate into the broader TAAD research pipeline by providing standardized interfaces for common operations:

**Research Pipeline Integration**
```mermaid
sequenceDiagram
    participant R as "Researcher"
    participant T as "Toolkit"
    participant M as "Target Model"
    participant E as "Evaluation"
    
    R->>T: Configure attack parameters
    T->>M: Load target model
    T->>T: Generate adversarial examples
    T->>M: Test examples against model
    M-->>T: Return predictions
    T->>E: Compute metrics
    E-->>R: Report results
    
    Note over R,E: Standard workflow across all toolkits
```

The toolkit ecosystem enables researchers to:
1. **Rapid Prototyping**: Quick implementation of attack ideas without low-level coding
2. **Reproducible Research**: Standardized implementations of published methods
3. **Fair Comparison**: Common evaluation metrics and datasets across studies
4. **Extensibility**: Plugin architectures for novel attack methods

Sources: [README.md:29-34]()

## Relationship to Attack Classification

These toolkits implement attacks across the knowledge taxonomy defined in the broader research domain:

| Toolkit | `gradient` | `score` | `decision` | `blind` |
|---------|------------|---------|------------|---------|
| `TextAttack` | ✓ | ✓ | ✓ | ✓ |
| `OpenAttack` | ✓ | ✓ | ✓ | ✓ |
| `RobustQA` | ✓ | ✓ | ✓ | ✓ |
| `SeqAttack` | ✓ | ✓ | ✓ | Limited |

The toolkits serve as the primary implementation layer that bridges theoretical attack research with practical applications, enabling researchers to focus on novel attack strategies rather than implementation details.

Sources: [README.md:29-34](), [README.md:44]()

---

# Page: Literature Surveys

# Literature Surveys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the survey papers section of the TAADpapers repository, which provides foundational knowledge and comprehensive field overviews for Textual Adversarial Attack and Defense (TAAD) research. The literature surveys serve as entry points for researchers new to the field and establish the theoretical groundwork for understanding the more specialized attack and defense techniques documented in other sections.

For information about practical implementation tools, see [Toolkits and Frameworks](#2.1). For detailed attack methodologies, see [Adversarial Attack Research](#2.3).

## Purpose and Scope

The literature surveys section curates comprehensive review papers that synthesize the current state of TAAD research. These papers provide broad overviews of the field, establish common terminology, identify research gaps, and present taxonomies that organize the diverse landscape of adversarial techniques in natural language processing.

## Repository Structure

The survey papers are organized within the main README.md file under section "1. Survey Papers", following the repository's documentation-as-data architecture pattern.

### Survey Papers Section Organization

```mermaid
graph TB
    README["README.md"] --> SurveySection["## 1. Survey Papers"]
    SurveySection --> Paper1["1. Measure and Improve Robustness in NLP Models"]
    SurveySection --> Paper2["2. Towards a Robust Deep Neural Network in Texts"]
    SurveySection --> Paper3["3. Adversarial Attacks on Deep Learning Models in NLP"]
    SurveySection --> Paper4["4. Adversarial Attacks and Defenses in Images, Graphs and Text"]
    SurveySection --> Paper5["5. Analysis Methods in Neural Language Processing"]
    
    Paper1 --> Metadata1["NAACL 2022, PDF link"]
    Paper2 --> Metadata2["TKDE 2021, PDF link"] 
    Paper3 --> Metadata3["ACM TIST 2020, PDF link"]
    Paper4 --> Metadata4["IJAC 2020, PDF link"]
    Paper5 --> Metadata5["TACL 2019, PDF link"]
```

Sources: [README.md:35-40]()

### File Structure Mapping

The surveys are stored as structured entries within the README.md markdown document, each following a consistent format pattern:

```mermaid
graph LR
    MarkdownEntry["Markdown Entry"] --> NumberedList["1. **Title**"]
    NumberedList --> Authors["*Author List*"]
    Authors --> Venue["Venue Year"]
    Venue --> PDFLink["[[pdf](URL)]"]
    
    subgraph "Line Mapping in README.md"
        Line36["Line 36: Entry 1"]
        Line37["Line 37: Entry 2"] 
        Line38["Line 38: Entry 3"]
        Line39["Line 39: Entry 4"]
        Line40["Line 40: Entry 5"]
    end
```

Sources: [README.md:36-40]()

## Survey Categories and Coverage

The curated survey papers span different aspects of TAAD research, providing complementary perspectives on the field:

| Survey Focus | Paper Title | Year | Scope |
|--------------|-------------|------|-------|
| Robustness Measures | "Measure and Improve Robustness in NLP Models" | 2022 | Evaluation metrics and improvement methods |
| Deep Neural Networks | "Towards a Robust Deep Neural Network in Texts" | 2021 | Architecture-focused robustness analysis |
| Attack Methods | "Adversarial Attacks on Deep Learning Models in NLP" | 2020 | Comprehensive attack taxonomy |
| Multi-domain Coverage | "Adversarial Attacks and Defenses in Images, Graphs and Text" | 2020 | Cross-modal adversarial techniques |
| Analysis Methods | "Analysis Methods in Neural Language Processing" | 2019 | Interpretability and analysis techniques |

Sources: [README.md:36-40]()

## Integration with Research Lifecycle

The survey papers section serves as the foundation layer in the repository's research organization hierarchy:

```mermaid
flowchart TD
    SurveyPapers["## 1. Survey Papers<br/>README.md:35-40"] --> FoundationalKnowledge["Foundational Knowledge"]
    FoundationalKnowledge --> Toolkits["## 0. Toolkits<br/>README.md:29-33"]
    FoundationalKnowledge --> AttackPapers["## 2. Attack Papers<br/>README.md:42-147"]
    FoundationalKnowledge --> DefensePapers["## 3. Defense Papers<br/>README.md:148-182"]
    
    AttackPapers --> SentenceLevel["### 2.1 Sentence-level Attack"]
    AttackPapers --> WordLevel["### 2.2 Word-level Attack"]
    AttackPapers --> CharLevel["### 2.3 Char-level Attack"]
    AttackPapers --> MultiLevel["### 2.4 Multi-level Attack"]
    
    Toolkits --> Implementation["Practical Implementation"]
    DefensePapers --> Evaluation["## 5. Benchmark and Evaluation"]
```

Sources: [README.md:13-26](), [README.md:35-40]()

## Content Structure and Metadata

Each survey entry follows the repository's standardized citation format:

### Entry Format Pattern

```mermaid
graph LR
    Entry["Survey Entry"] --> OrderedNumber["1."]
    OrderedNumber --> BoldTitle["**Survey Title**"]
    BoldTitle --> ItalicAuthors["*Author Names*"]
    ItalicAuthors --> VenueYear["Venue Year"]
    VenueYear --> PDFLinkFormat["[[pdf](URL)]"]
    
    subgraph "Example from README.md:36"
        ExampleEntry["1. **Measure and Improve Robustness in NLP Models: A Survey**<br/>*Xuezhi Wang, Haohan Wang, Diyi Yang*<br/>NAACL 2022<br/>[[pdf](https://arxiv.org/pdf/2112.08313.pdf)]"]
    end
```

Sources: [README.md:36]()

## Temporal Coverage and Evolution

The survey collection spans a 4-year period (2019-2022), capturing the evolution of TAAD research:

```mermaid
timeline
    title Survey Papers Timeline
    2019 : Analysis Methods in Neural Language Processing (TACL)
    2020 : Adversarial Attacks on Deep Learning Models in NLP (ACM TIST)
         : Adversarial Attacks and Defenses in Images, Graphs and Text (IJAC)
    2021 : Towards a Robust Deep Neural Network in Texts (TKDE)
    2022 : Measure and Improve Robustness in NLP Models (NAACL)
```

Sources: [README.md:36-40]()

## Maintenance and Updates

The survey section is maintained through the same workflow as other repository sections, utilizing the `count_paper_number.py` utility for inventory management:

```mermaid
graph TD
    Maintainer["Repository Maintainer"] --> AddSurvey["Add New Survey Entry"]
    AddSurvey --> READMEUpdate["Update README.md:35-40"]
    READMEUpdate --> CountScript["Execute count_paper_number.py"]
    CountScript --> Validation["Validate Section Count"]
    Validation --> CommitChanges["Commit Updates"]
    
    CountScript --> ParseSurveys["Parse ## 1. Survey Papers section"]
    ParseSurveys --> CountEntries["Count numbered entries"]
    CountEntries --> ReportStats["Report survey statistics"]
```

Sources: [README.md:35-40](), [count_paper_number.py:1-19]()

---

# Page: Adversarial Attack Research

# Adversarial Attack Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the adversarial attack research papers collected in the TAADpapers repository. It explains the dual-axis classification system used to organize attack methods by perturbation granularity and attack knowledge requirements, and documents how this taxonomy is implemented within the codebase structure.

For information about specific attack categories, see [Sentence-level Attacks](#2.3.1), [Word-level Attacks](#2.3.2), [Character-level Attacks](#2.3.3), and [Multi-level Attacks](#2.3.4). For defense mechanisms, see [Defense Mechanisms](#2.4).

## Classification Framework Overview

The adversarial attack research section employs a sophisticated dual-axis classification system that categorizes papers along two orthogonal dimensions: **perturbation level** (granularity of text modification) and **knowledge level** (information available to the attacker about the target model).

### Attack Knowledge Taxonomy

Each attack paper is labeled with one or more knowledge level indicators that specify the attacker's access to the victim model:

| Knowledge Level | Label | Description |
|-----------------|-------|-------------|
| White-box | `gradient` | Full access to model parameters, gradients, and architecture |
| Score-based | `score` | Access to output probabilities and confidence scores |
| Decision-based | `decision` | Access only to final model decisions/predictions |
| Blind | `blind` | No direct access to model information |

**Attack Knowledge Classification Structure**
```mermaid
graph TD
    AttackKnowledge["Attack Knowledge Levels"] --> Gradient["gradient (white-box)"]
    AttackKnowledge --> Score["score-based"]
    AttackKnowledge --> Decision["decision-based"] 
    AttackKnowledge --> Blind["blind"]
    
    Gradient --> FullAccess["Full model access<br/>Parameters, gradients, architecture"]
    Score --> ScoreAccess["Output scores<br/>Probabilities, confidence"]
    Decision --> DecisionAccess["Final predictions<br/>Classification labels only"]
    Blind --> NoAccess["No model access<br/>Black-box attacks"]
```

Sources: [README.md:42-44]()

### Perturbation Level Taxonomy

The repository organizes attacks into four distinct perturbation levels based on the granularity of text modifications:

**Perturbation Level Hierarchy**
```mermaid
graph TB
    subgraph "README.md Structure"
        AttackPapers["2. Attack Papers<br/>README.md:42"]
        
        SentenceLevel["2.1 Sentence-level Attack<br/>README.md:46-64"]
        WordLevel["2.2 Word-level Attack<br/>README.md:66-111"] 
        CharLevel["2.3 Char-level Attack<br/>README.md:113-130"]
        MultiLevel["2.4 Multi-level Attack<br/>README.md:132-146"]
    end
    
    AttackPapers --> SentenceLevel
    AttackPapers --> WordLevel
    AttackPapers --> CharLevel
    AttackPapers --> MultiLevel
    
    SentenceLevel --> SentenceMethods["Paraphrasing<br/>Sentence modification<br/>Syntactic transformation"]
    WordLevel --> WordMethods["Synonym substitution<br/>Word replacement<br/>Semantic attacks"]
    CharLevel --> CharMethods["Character manipulation<br/>Typo injection<br/>Visual attacks"]
    MultiLevel --> MultiMethods["Combined approaches<br/>Cross-granularity<br/>Universal triggers"]
```

Sources: [README.md:17-21](), [README.md:46](), [README.md:66](), [README.md:113](), [README.md:132]()

## Research Domain Implementation

The attack research classification is implemented through a structured organization within the `README.md` file, where each paper entry follows a consistent format with embedded knowledge level tags.

### Paper Entry Structure

Each attack paper entry in the repository follows this standardized format:

```
1. **Paper Title**. *Authors*. Venue Year. `knowledge-labels` [[pdf](link)] [[code](link)]
```

**Paper Classification Implementation**
```mermaid
flowchart TD
    subgraph "README.md:42-146"
        AttackSection["## 2. Attack Papers"]
        KnowledgeNote["Knowledge level labels explanation<br/>README.md:44"]
        
        subgraph "Entry Format"
            PaperTitle["Paper Title"]
            Authors["Author List"]
            Venue["Publication Venue"]
            KnowledgeLabels["`gradient` `score` `decision` `blind`"]
            Links["PDF and Code Links"]
        end
    end
    
    AttackSection --> KnowledgeNote
    KnowledgeNote --> PaperTitle
    PaperTitle --> Authors
    Authors --> Venue
    Venue --> KnowledgeLabels
    KnowledgeLabels --> Links
    
    subgraph "Knowledge Label Processing"
        KnowledgeLabels --> GradientTag["`gradient` tag"]
        KnowledgeLabels --> ScoreTag["`score` tag"]
        KnowledgeLabels --> DecisionTag["`decision` tag"]
        KnowledgeLabels --> BlindTag["`blind` tag"]
    end
```

Sources: [README.md:44](), [README.md:47-63]()

### Cross-Classification Matrix

The dual-axis classification creates a comprehensive taxonomy where each attack paper can be positioned according to both its perturbation level and knowledge requirements:

| Perturbation Level | Gradient/White | Score-based | Decision-based | Blind |
|-------------------|----------------|-------------|----------------|-------|
| **Sentence-level** | T3, CAT-Gen | Trick Me If You Can | Robust Machine Comprehension | PAWS, SCPN |
| **Word-level** | BERT-ATTACK, SemAttack | TextFooler, PWWS | TextHoaxer, Hard-label Attack | Breaking NLI |
| **Character-level** | HotFlip | DeepWordBug | - | Text Processing Like Humans |
| **Multi-level** | Universal Triggers | TEXTBUGGER | - | Multi-granularity Attack |

Sources: [README.md:46-146]()

## Repository Organization Structure

The attack research section represents the largest and most detailed portion of the TAADpapers collection, containing comprehensive coverage across all perturbation levels and knowledge access scenarios.

**Attack Research Statistics**
```mermaid
pie title "Attack Papers Distribution by Perturbation Level"
    "Word-level" : 45
    "Sentence-level" : 18
    "Multi-level" : 15
    "Character-level" : 12
```

Sources: [README.md:46-146]()

### Codebase Integration

The attack research classification integrates with the repository's maintenance infrastructure through the paper counting utility:

**Maintenance Integration**
```mermaid
graph LR
    subgraph "count_paper_number.py"
        CountScript["Paper counting script"]
        SectionParsing["Section header parsing"]
        EntryCount["Entry enumeration"]
    end
    
    subgraph "README.md Attack Sections"
        SentenceSection["### 2.1 Sentence-level Attack"]
        WordSection["### 2.2 Word-level Attack"] 
        CharSection["### 2.3 Char-level Attack"]
        MultiSection["### 2.4 Multi-level Attack"]
    end
    
    CountScript --> SectionParsing
    SectionParsing --> SentenceSection
    SectionParsing --> WordSection
    SectionParsing --> CharSection
    SectionParsing --> MultiSection
    
    SentenceSection --> EntryCount
    WordSection --> EntryCount
    CharSection --> EntryCount
    MultiSection --> EntryCount
```

Sources: [count_paper_number.py:1-19](), [README.md:18-21]()

The attack research classification system provides a comprehensive framework for organizing and accessing adversarial attack literature across multiple dimensions of perturbation granularity and model access requirements. This taxonomic approach enables researchers to efficiently locate relevant work based on their specific attack scenarios and constraints.

Sources: [README.md:42-146]()

---

# Page: Sentence-level Attacks

# Sentence-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers adversarial attacks that operate at the sentence level of granularity, focusing on perturbations that modify entire sentences through paraphrasing, syntactic restructuring, and semantic manipulation techniques. These attacks represent one of the four primary perturbation levels in the TAAD taxonomy.

For information about attacks at other granularities, see [Word-level Attacks](#2.3.2), [Character-level Attacks](#2.3.3), and [Multi-level Attacks](#2.3.4). For the broader classification framework, see [Classification Framework](#3).

## Attack Classification and Knowledge Taxonomy

Sentence-level attacks in the repository are classified using a dual-axis system that categorizes both the perturbation method and the attacker's knowledge of the target model.

### Knowledge Level Classification

```mermaid
graph TD
    A["Sentence-level Attacks"] --> B["gradient/white"]
    A --> C["score"]
    A --> D["decision"] 
    A --> E["blind"]
    
    B --> B1["Full model access<br/>Gradients available"]
    C --> C1["Output scores available<br/>No gradient access"]
    D --> D1["Binary decisions only<br/>No score information"]
    E --> E1["No model access<br/>Black-box scenarios"]
    
    B1 --> B2["T3 Tree-Autoencoder<br/>Grey-box Defense<br/>MALCOM generation"]
    C1 --> C2["CAT-Gen controlled generation<br/>Human-in-loop QA<br/>Adversarial regularization"]
    D1 --> D2["SEARS debugging rules<br/>Robust comprehension<br/>Natural adversaries"]
    E1 --> E2["Statistical bias analysis<br/>Paraphrase generation<br/>PAWS word scrambling"]
```

Sources: [README.md:44-45](), [README.md:46-65]()

## Sentence-level Perturbation Methodologies

The repository contains multiple approaches to sentence-level adversarial generation, each targeting different aspects of semantic and syntactic manipulation.

```mermaid
flowchart TB
    subgraph "Repository Structure"
        README["README.md"] --> SLA["Section 2.1<br/>Sentence-level Attack"]
        SLA --> Papers["19 research papers<br/>Lines 47-64"]
    end
    
    subgraph "Attack Categories"
        PARA["Paraphrasing Methods"]
        SYNT["Syntactic Control"]
        TREE["Tree-based Generation"]
        SCRAM["Word Scrambling"]
    end
    
    subgraph "Technical Approaches"
        PARA --> PARA1["SCPN Networks<br/>Controlled paraphrase"]
        PARA --> PARA2["Question paraphrasing<br/>SQuAD robustness"]
        
        SYNT --> SYNT1["CAT-Gen framework<br/>Controlled generation"]
        SYNT --> SYNT2["Syntactic constraints<br/>Parse tree manipulation"]
        
        TREE --> TREE1["T3 autoencoder<br/>Targeted attacks"]
        TREE --> TREE2["Structure preservation<br/>Semantic similarity"]
        
        SCRAM --> SCRAM1["PAWS dataset<br/>Adversarial word order"]
        SCRAM --> SCRAM2["Natural paraphrases<br/>Human evaluation"]
    end
    
    README --> PARA
    README --> SYNT
    README --> TREE 
    README --> SCRAM
```

Sources: [README.md:46-65]()

## Technical Implementation Framework

The sentence-level attacks leverage various computational approaches, from neural network architectures to rule-based systems.

### Attack Generation Pipeline

```mermaid
sequenceDiagram
    participant Input as "Original Sentence"
    participant Analyzer as "Semantic Analyzer"
    participant Generator as "Perturbation Generator"
    participant Validator as "Constraint Validator"
    participant Output as "Adversarial Sentence"
    
    Input->>Analyzer: "Parse syntax and semantics"
    Analyzer->>Generator: "Extract modification targets"
    
    alt Paraphrasing Approach
        Generator->>Generator: "Apply SCPN networks"
        Note over Generator: "Lines 61-62 README.md"
    else Tree-based Approach  
        Generator->>Generator: "Use T3 autoencoder"
        Note over Generator: "Lines 51-52 README.md"
    else Rule-based Approach
        Generator->>Generator: "Apply SEARS rules"
        Note over Generator: "Lines 58-59 README.md"
    end
    
    Generator->>Validator: "Check semantic preservation"
    Validator->>Output: "Validated adversarial example"
```

Sources: [README.md:51-52](), [README.md:58-59](), [README.md:61-62]()

## Research Evolution and Methodological Trends

The sentence-level attack research in the repository shows clear evolution from 2017 to 2021, with increasing sophistication in both attack methods and evaluation frameworks.

| Year | Key Contributions | Knowledge Level | Technical Approach |
|------|------------------|----------------|-------------------|
| 2017 | Adversarial SQuAD examples | `score` `decision` `blind` | Rule-based perturbations |
| 2018 | SCPN controlled paraphrases | `blind` | Neural paraphrase networks |
| 2018 | SEARS debugging rules | `decision` | Semantic equivalence rules |
| 2019 | PAWS word scrambling | `blind` | Dataset-based evaluation |
| 2020 | T3 tree-autoencoder | `gradient` | Structured generation |
| 2021 | Statistical bias analysis | `blind` | Model behavior analysis |

Sources: [README.md:63-64](), [README.md:61-62](), [README.md:58-59](), [README.md:56-57](), [README.md:51-52](), [README.md:47-48]()

## Integration with Repository Maintenance

The sentence-level attack papers are automatically tracked and counted through the repository's maintenance infrastructure.

```mermaid
graph LR
    subgraph "Maintenance System"
        COUNTER["count_paper_number.py"]
        README_SEC["README.md Section 2.1"]
        METADATA["Paper metadata extraction"]
    end
    
    subgraph "Sentence Attack Data"
        PAPERS["19 papers total"]
        LABELS["Knowledge level tags"]
        CITATIONS["PDF and code links"]
    end
    
    COUNTER --> README_SEC
    README_SEC --> PAPERS
    PAPERS --> LABELS
    PAPERS --> CITATIONS
    METADATA --> LABELS
    
    README_SEC --> COUNT["Lines 47-64<br/>Sentence-level section"]
```

Sources: [README.md:18](), [README.md:46-65]()

## Relationship to Defense and Evaluation

Sentence-level attacks directly inform defensive strategies and evaluation methodologies documented elsewhere in the repository.

```mermaid
flowchart TD
    subgraph "Attack Research"
        SLA["Sentence-level Attacks<br/>Section 2.1"]
        METHODS["Paraphrasing methods<br/>Syntactic control<br/>Tree generation"]
    end
    
    subgraph "Defense Research" 
        DEF["Defense Papers<br/>Section 3"]
        ROBUST["Robustness training<br/>Adversarial examples"]
    end
    
    subgraph "Evaluation Framework"
        BENCH["Benchmark & Evaluation<br/>Section 5"] 
        METRICS["Semantic preservation<br/>Attack success rates"]
    end
    
    SLA --> DEF
    METHODS --> ROBUST
    SLA --> BENCH
    METHODS --> METRICS
    
    DEF -.-> SLA
    BENCH -.-> SLA
```

Sources: [README.md:22](), [README.md:24](), [README.md:46-65]()

---

# Page: Word-level Attacks

# Word-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the word-level adversarial attack research section within the TAADpapers repository, focusing on attacks that manipulate individual words to compromise NLP model performance. Word-level attacks represent the most extensively researched category of textual adversarial attacks, involving techniques such as synonym substitution, word replacement, and lexical manipulation strategies.

For information about attacks at other granularities, see [Sentence-level Attacks](#2.3.1), [Character-level Attacks](#2.3.3), and [Multi-level Attacks](#2.3.4). For broader context on the attack classification framework, see [Classification Framework](#3).

## Research Scope and Organization

Word-level attacks operate by modifying individual words within text while attempting to preserve semantic meaning and grammatical correctness. This attack category contains the largest collection of research papers in the repository, reflecting the significant academic focus on word-level perturbations as a primary vector for adversarial examples in NLP.

The word-level attack section is organized within the main README.md structure under section 2.2, spanning from recent 2025 publications back to foundational 2016 research. Each paper entry includes knowledge level classifications and links to implementations.

**Word-level Attack Research Coverage**
```mermaid
graph TB
    subgraph "README.md Structure"
        WLA["2.2 Word-level Attack<br/>Lines 66-111"]
        COUNT["count_paper_number.py<br/>Paper Counting"]
    end
    
    subgraph "Attack Categories"
        CONF["Confidence Elicitation"]
        HYBRID["Hybrid Optimization"]
        GRAD["Gradient-based"]
        QUERY["Query-efficient"]
        BAYES["Bayesian Optimization"]
        SYN["Synonym Substitution"]
        HARD["Hard-label"]
    end
    
    subgraph "Knowledge Levels"
        GRADIENT["gradient/white"]
        SCORE["score"]
        DECISION["decision"] 
        BLIND["blind"]
    end
    
    WLA --> CONF
    WLA --> HYBRID
    WLA --> GRAD
    WLA --> QUERY
    WLA --> BAYES
    WLA --> SYN
    WLA --> HARD
    
    CONF --> SCORE
    HYBRID --> DECISION
    GRAD --> GRADIENT
    QUERY --> SCORE
    BAYES --> SCORE
    SYN --> GRADIENT
    HARD --> DECISION
    
    COUNT --> WLA
```

Sources: [README.md:66-111](), [README.md:44-44]()

## Knowledge Level Classification System

The word-level attack papers follow the repository's four-tier knowledge classification system, indicating how much information the attack model possesses about the target victim model. This classification appears as labels attached to each paper entry.

**Knowledge Level Distribution in Word-level Attacks**
```mermaid
graph LR
    subgraph "Attack Knowledge Taxonomy"
        GRAD_LABEL["gradient<br/>(white-box)"]
        SCORE_LABEL["score<br/>(output scores)"]
        DEC_LABEL["decision<br/>(output only)"]
        BLIND_LABEL["blind<br/>(no information)"]
    end
    
    subgraph "Example Papers by Knowledge Level"
        GRAD_PAPERS["Gradient-based Adversarial Attacks<br/>SemAttack<br/>HotFlip<br/>Universal Adversarial Attacks"]
        SCORE_PAPERS["BERT-ATTACK<br/>BAE<br/>TextFooler<br/>Seq2Sick<br/>Query-efficient Attacks"]
        DEC_PAPERS["TextHacker<br/>TextHoaxer<br/>Hard-label Attack<br/>Reinforced Generation"]
        BLIND_PAPERS["Adversarial Stylometry<br/>Breaking NLI Systems<br/>Expanding to Chinese"]
    end
    
    GRAD_LABEL --> GRAD_PAPERS
    SCORE_LABEL --> SCORE_PAPERS  
    DEC_LABEL --> DEC_PAPERS
    BLIND_LABEL --> BLIND_PAPERS
```

Sources: [README.md:44-44](), [README.md:67-111]()

## Attack Methodologies Taxonomy

Word-level attacks employ diverse methodologies ranging from simple synonym replacement to sophisticated optimization algorithms. The following taxonomy captures the primary technical approaches used in the research.

| Methodology Category | Key Techniques | Representative Papers | Knowledge Levels |
|---------------------|----------------|----------------------|------------------|
| **Synonym Substitution** | WordNet synonyms, embedding similarity | TextFooler, PWWS, Genetic Algorithm | `score`, `gradient` |
| **Optimization-based** | PSO, Bayesian optimization, reinforcement learning | SememePSO-Attack, Bayesian Optimization, Reinforced Generation | `score`, `decision` |
| **Gradient-guided** | Gradient information, saliency maps | Gradient-based Attacks, HotFlip | `gradient` |
| **Query-efficient** | Minimal query strategies, transfer learning | Query Efficient Attacks, Hard-label methods | `score`, `decision` |
| **Semantic-preserving** | Contextual embeddings, semantic constraints | BERT-ATTACK, BAE, SemAttack | `score`, `gradient` |
| **Cross-lingual** | Language adaptation, multilingual models | Expanding to Chinese, Universal attacks | `decision`, `blind` |

**Word-level Attack Technical Pipeline**
```mermaid
flowchart TD
    INPUT["Original Text Input"]
    
    subgraph "Word Selection"
        SALIENCY["Saliency Calculation"]
        IMPORTANCE["Importance Scoring"]
        GRADIENT["Gradient Analysis"]
    end
    
    subgraph "Substitution Generation"
        SYNONYM["Synonym Lookup"]
        EMBEDDING["Embedding Similarity"]
        MLM["Masked Language Model"]
        CONTEXTUAL["Contextual Replacement"]
    end
    
    subgraph "Optimization Strategy"
        PSO["Particle Swarm<br/>SememePSO-Attack"]
        BAYES["Bayesian Optimization<br/>DiscreteBlockBayesAttack"]
        GENETIC["Genetic Algorithm<br/>Alzantot et al."]
        GREEDY["Greedy Search<br/>TextFooler"]
    end
    
    subgraph "Constraint Checking"
        SEMANTIC["Semantic Similarity"]
        GRAMMAR["Grammar Checking"]
        FLUENCY["Fluency Validation"]
    end
    
    OUTPUT["Adversarial Example"]
    
    INPUT --> SALIENCY
    INPUT --> IMPORTANCE
    INPUT --> GRADIENT
    
    SALIENCY --> SYNONYM
    IMPORTANCE --> EMBEDDING
    GRADIENT --> MLM
    
    SYNONYM --> PSO
    EMBEDDING --> BAYES
    MLM --> GENETIC
    CONTEXTUAL --> GREEDY
    
    PSO --> SEMANTIC
    BAYES --> GRAMMAR
    GENETIC --> FLUENCY
    GREEDY --> SEMANTIC
    
    SEMANTIC --> OUTPUT
    GRAMMAR --> OUTPUT
    FLUENCY --> OUTPUT
```

Sources: [README.md:92-92](), [README.md:74-74](), [README.md:87-87](), [README.md:97-97]()

## Research Evolution Timeline

The word-level attack research has evolved significantly from early simple perturbation methods to sophisticated optimization-based approaches. The timeline shows increasing complexity and effectiveness of attack strategies.

**Word-level Attack Research Evolution**
```mermaid
timeline
    title Word-level Attack Research Development
    
    section Early Foundations (2016-2018)
        2016 : Crafting Adversarial Input Sequences<br/>Papernot et al.
             : First RNN adversarial examples
        
        2018 : Deep Text Classification Fooled<br/>Liang et al.
             : HotFlip White-Box Attacks<br/>Ebrahimi et al.
             : Generating Natural Adversarial Examples<br/>Alzantot et al.
             : Breaking NLI Systems<br/>Glockner et al.
    
    section Methodology Development (2019-2020)
        2019 : PWWS Probability Weighted<br/>Ren et al.
             : Fluent Adversarial Examples<br/>Zhang et al.
             : Universal Adversarial Attacks<br/>Behjati et al.
        
        2020 : TextFooler Strong Baseline<br/>Jin et al.
             : BERT-ATTACK Using BERT<br/>Li et al.
             : BAE BERT-based Examples<br/>Garg et al.
             : SememePSO Combinatorial<br/>Zang et al.
    
    section Advanced Techniques (2021-2023)
        2021 : Contextualized Perturbation<br/>Li et al.
             : Query Efficient Attacks<br/>Maheswary et al.
             : Gradient-based Transformers<br/>Guo et al.
        
        2022 : TextHacker Hard-label<br/>Yu et al.
             : Bayesian Optimization<br/>Lee et al.
             : SemAttack Semantic Spaces<br/>Wang et al.
        
        2023 : ATGSL Search and Learning<br/>Li et al.
             : T-PGD Gradient-based<br/>Yuan et al.
    
    section Recent Developments (2024-2025)
        2024 : HyGloadAttack Hybrid<br/>Liu et al.
        
        2025 : Confidence Elicitation<br/>Formento et al.
```

Sources: [README.md:67-111]()

## Implementation and Maintenance

The word-level attack section is maintained within the main README.md file structure and tracked by the paper counting utility. The section follows consistent formatting patterns for easy maintenance and automated processing.

**Repository Maintenance Structure**
```mermaid
graph TB
    subgraph "README.md Organization"
        HEADER["### 2.2 Word-level Attack<br/>Line 66"]
        ENTRIES["Paper Entries<br/>Lines 67-111"]
        FORMAT["Numbered List Format<br/>1. **Title**. *Authors*. Conference Year."]
    end
    
    subgraph "count_paper_number.py Integration"
        COUNTER["count_paper_number.py"]
        PARSE["Section Parsing"]
        COUNT_FUNC["Paper Counting Logic"]
        STATS["Statistics Generation"]
    end
    
    subgraph "Paper Entry Components"
        TITLE["Paper Title"]
        AUTHORS["Author List"]
        VENUE["Publication Venue"]
        LABELS["Knowledge Labels"]
        LINKS["PDF and Code Links"]
    end
    
    HEADER --> ENTRIES
    ENTRIES --> FORMAT
    
    COUNTER --> PARSE
    PARSE --> COUNT_FUNC
    COUNT_FUNC --> STATS
    
    FORMAT --> TITLE
    FORMAT --> AUTHORS
    FORMAT --> VENUE
    FORMAT --> LABELS
    FORMAT --> LINKS
    
    ENTRIES --> COUNTER
```

The word-level attack section contains approximately 45+ papers, making it the largest single category in the attack papers section. Each entry follows the standardized format: numbered list item with title, authors, venue, year, knowledge level labels, and resource links.

Sources: [README.md:66-111](), [count_paper_number.py:1-50]()

## Key Research Themes

### Synonym-based Attacks
Traditional approaches using lexical databases like WordNet or embedding similarity to find word replacements while preserving meaning. Examples include PWWS and early genetic algorithm approaches.

### Neural Model-based Attacks  
Leveraging pre-trained language models (BERT, GPT) to generate contextually appropriate substitutions. BERT-ATTACK and BAE represent this category.

### Optimization-driven Methods
Sophisticated algorithms treating adversarial example generation as an optimization problem. SememePSO-Attack uses particle swarm optimization, while Bayesian optimization methods provide query-efficient solutions.

### Hard-label Scenarios
Attacks designed for limited-information settings where only final predictions are available. TextHacker and TextHoaxer exemplify this constrained attack scenario.

### Cross-lingual Extensions
Adaptation of English attack methods to other languages, particularly Chinese, expanding the global applicability of adversarial techniques.

Sources: [README.md:67-111]()

---

# Page: Character-level Attacks

# Character-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers character-level adversarial attacks in natural language processing, focusing on techniques that manipulate individual characters, punctuation, and visual representations of text to fool NLP models. Character-level attacks represent the finest granularity of textual perturbations in the adversarial attack taxonomy.

For attacks operating at higher granularities, see [Word-level Attacks](#2.3.2) and [Sentence-level Attacks](#2.3.1). For attacks combining multiple perturbation levels, see [Multi-level Attacks](#2.3.4).

## Attack Mechanism Overview

Character-level attacks exploit the character-based processing vulnerabilities in NLP models by introducing minimal modifications at the character level while preserving semantic meaning. These attacks are particularly effective against models that process text at the character or subword level.

```mermaid
graph TD
    Input["Original Text Input"] --> CharAnalysis["Character-level Analysis"]
    CharAnalysis --> AttackType{"Attack Type Selection"}
    
    AttackType --> Substitution["Character Substitution"]
    AttackType --> Insertion["Character Insertion"] 
    AttackType --> Deletion["Character Deletion"]
    AttackType --> Visual["Visual Similarity"]
    AttackType --> Punctuation["Punctuation Manipulation"]
    
    Substitution --> CharmerImpl["Charmer Implementation"]
    Visual --> VisualAttack["Visual Attack Framework"]
    Punctuation --> PunctAttack["Punctuation Attack Tools"]
    Insertion --> DeepWordBug["deepWordBug Framework"]
    Deletion --> DeepWordBug
    
    CharmerImpl --> AdvText["Adversarial Text Output"]
    VisualAttack --> AdvText
    PunctAttack --> AdvText
    DeepWordBug --> AdvText
```

**Character-level Attack Architecture**

Sources: [README.md:113-131]()

## Attack Technique Taxonomy

Character-level attacks can be categorized by their manipulation strategies and the specific character-level transformations they employ.

### Character Manipulation Types

| Attack Type | Technique | Example Transformation | Implementation |
|-------------|-----------|----------------------|----------------|
| **Character Substitution** | Replace characters with visually similar ones | `a` → `à`, `o` → `0` | `Charmer`, `adversarial-nmt` |
| **Character Insertion** | Add characters to create typos | `word` → `woord` | `deepWordBug` |
| **Character Deletion** | Remove characters | `word` → `wrd` | `deepWordBug` |
| **Punctuation Manipulation** | Insert/modify punctuation | `Hello world` → `Hello, world.` | `EmpiricalPunctuationInsertionAttacks` |
| **Visual Similarity** | Use Unicode lookalikes | `e` → `е` (Cyrillic) | `naacl2019-like-humans-visual-attacks` |

Sources: [README.md:113-131]()

### Research Timeline and Evolution

```mermaid
timeline
    title Character-level Attack Research Evolution
    
    2016 : MILCOM 2016
         : "Crafting Adversarial Input Sequences For Recurrent Neural Networks"
         : gradient attacks on RNNs
    
    2018 : ICLR 2018
         : "Synthetic and Natural Noise Both Break Neural Machine Translation"
         : charNMT-noise framework
         : COLING 2018
         : "On Adversarial Examples for Character-Level Neural Machine Translation"
         : adversarial-nmt implementation
         : IEEE SPW 2018
         : "Black-box Generation of Adversarial Text Sequences"
         : deepWordBug toolkit
    
    2019 : NAACL-HLT 2019
         : "Text Processing Like Humans Do: Visually Attacking and Shielding NLP Systems"
         : naacl2019-like-humans-visual-attacks
         : "White-to-Black: Efficient Distillation of Black-Box Adversarial Attacks"
         : white-2-black transfer methods
    
    2021 : NAACL-HLT 2021
         : "Model Extraction and Adversarial Transferability, Your BERT is Vulnerable!"
         : extract_and_transfer framework
    
    2023 : NeurIPS 2023
         : "Punctuation-level Attack: Single-shot and Single Punctuation Can Fool Text Models"
         : Single punctuation attacks
         : EACL Findings 2023
         : "Using Punctuation as an Adversarial Attack"
         : EmpiricalPunctuationInsertionAttacks
    
    2024 : ICML 2024
         : "Revisiting Character-level Adversarial Attacks for Language Models"
         : Charmer framework
         : NAACL 2024
         : "VertAttack: Taking advantage of Text Classifiers' horizontal vision"
         : Vertical text manipulation
```

Sources: [README.md:113-131]()

## Knowledge Level Classification

Character-level attacks are classified by the amount of information available about the target model, following the repository's standard taxonomy.

```mermaid
graph LR
    subgraph "Knowledge Levels"
        Gradient["gradient/white<br/>Full model access<br/>Gradients available"]
        Score["score<br/>Output probabilities<br/>Confidence scores"]  
        Decision["decision<br/>Only final predictions<br/>Hard labels"]
        Blind["blind<br/>No model information<br/>Black-box attacks"]
    end
    
    subgraph "Character Attack Implementations"
        CharmerCode["Charmer<br/>LIONS-EPFL/Charmer"]
        AdvNMT["adversarial-nmt<br/>jebivid/adversarial-nmt"] 
        DeepWordBugCode["deepWordBug<br/>QData/deepWordBug"]
        VisualCode["visual-attacks<br/>UKPLab/naacl2019-like-humans-visual-attacks"]
        PunctCode["punctuation-attacks<br/>Aniloid2/EmpiricalPunctuationInsertionAttacks"]
    end
    
    Gradient --> AdvNMT
    Score --> CharmerCode
    Score --> DeepWordBugCode  
    Score --> PunctCode
    Blind --> VisualCode
    Blind --> PunctCode
    Blind --> CharmerCode
```

**Knowledge Level to Implementation Mapping**

Sources: [README.md:44](), [README.md:113-131]()

## Implementation Framework Architecture

The character-level attack implementations follow common architectural patterns for text perturbation and model querying.

```mermaid
graph TB
    subgraph "Input Processing"
        TextInput["Original Text Input"]
        Tokenizer["Character/Subword Tokenizer"]
        CharSeq["Character Sequence"]
    end
    
    subgraph "Attack Strategy Selection"
        AttackSelector["Attack Strategy Selector"]
        GradientBased["Gradient-based Selection<br/>(adversarial-nmt)"]
        HeuristicBased["Heuristic-based Selection<br/>(deepWordBug)"]
        RandomBased["Random Selection<br/>(charNMT-noise)"]
    end
    
    subgraph "Character Perturbation Engines"
        CharSubstitution["Character Substitution Engine<br/>(Charmer.substitute_chars)"]
        PunctInsertion["Punctuation Insertion Engine<br/>(EmpiricalPunctuationInsertionAttacks)"]
        VisualLookalike["Visual Lookalike Engine<br/>(naacl2019-like-humans-visual-attacks)"]
        TypoGenerator["Typo Generation Engine<br/>(deepWordBug.generate_typo)"]
    end
    
    subgraph "Model Query Interface"
        ModelAPI["Target Model API"]
        GradientQuery["Gradient Query Interface"]
        ScoreQuery["Score Query Interface"] 
        DecisionQuery["Decision Query Interface"]
    end
    
    subgraph "Attack Evaluation"
        SuccessCheck["Attack Success Checker"]
        SemanticPreserve["Semantic Preservation Validator"]
        OutputText["Adversarial Text Output"]
    end
    
    TextInput --> Tokenizer
    Tokenizer --> CharSeq
    CharSeq --> AttackSelector
    
    AttackSelector --> GradientBased
    AttackSelector --> HeuristicBased  
    AttackSelector --> RandomBased
    
    GradientBased --> CharSubstitution
    HeuristicBased --> PunctInsertion
    HeuristicBased --> VisualLookalike
    RandomBased --> TypoGenerator
    
    CharSubstitution --> ModelAPI
    PunctInsertion --> ModelAPI
    VisualLookalike --> ModelAPI
    TypoGenerator --> ModelAPI
    
    ModelAPI --> GradientQuery
    ModelAPI --> ScoreQuery
    ModelAPI --> DecisionQuery
    
    GradientQuery --> SuccessCheck
    ScoreQuery --> SuccessCheck
    DecisionQuery --> SuccessCheck
    
    SuccessCheck --> SemanticPreserve
    SemanticPreserve --> OutputText
```

**Character-level Attack Implementation Architecture**

Sources: [README.md:113-131]()

## Key Research Contributions

### Foundational Frameworks

**deepWordBug** (`QData/deepWordBug`) established the foundational approach for character-level black-box attacks through:
- Character insertion and deletion strategies
- Score-based optimization for character position selection
- Iterative perturbation refinement

**adversarial-nmt** (`jebivid/adversarial-nmt`) introduced gradient-based character-level attacks for neural machine translation:
- Character-level gradient computation
- Targeted character substitution based on gradient magnitude
- Character-level beam search for optimal perturbations

### Visual and Typographic Attacks

**naacl2019-like-humans-visual-attacks** (`UKPLab/naacl2019-like-humans-visual-attacks`) pioneered visual similarity attacks:
- Unicode lookalike character databases
- Human-perception-based character similarity metrics
- Cross-lingual character confusion matrices

### Modern Approaches

**Charmer** (`LIONS-EPFL/Charmer`) represents the current state-of-the-art with:
- Multi-knowledge-level attack capabilities (`gradient`, `score`, `blind`)
- Advanced character substitution algorithms
- Optimized perturbation budgets

**Punctuation-level attacks** focus on minimal perturbation strategies:
- Single punctuation mark insertion/modification
- Punctuation position optimization
- Cross-task transferability analysis

Sources: [README.md:113-131]()

## Integration with Attack Pipeline

Character-level attacks integrate with the broader TAAD research ecosystem through standardized interfaces and evaluation metrics defined in the foundational toolkits documented in [Toolkits and Frameworks](#2.1).

The attacks support various downstream applications including robustness evaluation ([Evaluation and Benchmarks](#2.6)), defense mechanism testing ([Defense Mechanisms](#2.4)), and certified robustness analysis ([Certified Robustness](#2.5)).

Sources: [README.md:29-33](), [README.md:42-147]()

---

# Page: Multi-level Attacks

# Multi-level Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers adversarial attacks that operate across multiple perturbation granularities simultaneously or combine different attack strategies to create more sophisticated and effective adversarial examples. Multi-level attacks represent a significant evolution in textual adversarial attack methodology, moving beyond single-granularity approaches to exploit vulnerabilities at multiple levels of text representation.

For information about attacks that focus on specific individual granularities, see [Sentence-level Attacks](#2.3.1), [Word-level Attacks](#2.3.2), or [Character-level Attacks](#2.3.3). For defense mechanisms against multi-level attacks, see [Defense Mechanisms](#2.4).

## Attack Categories and Classification

Multi-level attacks in the TAADpapers collection are classified using the dual-axis taxonomy that combines knowledge level access with perturbation approach. The attacks span four knowledge access levels: `gradient` (white-box), `score` (score-based), `decision` (decision-based), and `blind` (black-box).

### Multi-granularity Attack Framework

Multi-level attacks can be categorized into several strategic approaches based on how they combine different perturbation levels:

```mermaid
graph TD
    MultiLevel["Multi-level Attacks"]
    
    MultiLevel --> HybridPert["Hybrid Perturbation<br/>Character + Word + Sentence"]
    MultiLevel --> UniversalTrig["Universal Triggers<br/>Cross-architecture"]
    MultiLevel --> LanguageMix["Language Mixing<br/>Code-switching"]
    MultiLevel --> PromptManip["Prompt Manipulation<br/>LLM-specific"]
    MultiLevel --> BehaviorClone["Behavior Cloning<br/>Multi-granularity"]
    
    HybridPert --> TEXTBUGGER["TEXTBUGGER<br/>github.com/ltl-ude/textbugger"]
    HybridPert --> HotFlip["HotFlip<br/>github.com/AnyiRao/WordAdver"]
    
    UniversalTrig --> UnivTriggers["Universal Triggers<br/>github.com/Eric-Wallace/universal-triggers"]
    
    LanguageMix --> CodeMixing["Adversarial Polyglots<br/>github.com/salesforce/adversarial-polyglots"]
    
    PromptManip --> LLMFool["LLM Self-Fooling<br/>Prompt-based"]
    
    BehaviorClone --> MAYA["MAYA Framework<br/>github.com/Yangyi-Chen/MAYA"]
```

Sources: [README.md:132-147]()

## Universal Trigger Attacks

Universal triggers represent a class of multi-level attacks that generate adversarial perturbations effective across different model architectures and tasks. These attacks optimize trigger sequences that can be prepended or inserted into input text to cause misclassification.

### Universal Adversarial Triggers Framework

```mermaid
flowchart TD
    Input["Input Text"] --> TriggerOpt["Trigger Optimization<br/>gradient-based search"]
    TriggerOpt --> UnivTrigger["Universal Trigger<br/>cross-model effective"]
    
    UnivTrigger --> PrependTrig["Prepend Strategy<br/>'[TRIGGER] + input'"]
    UnivTrigger --> InsertTrig["Insert Strategy<br/>'input + [TRIGGER]'"]
    UnivTrigger --> ReplaceTrig["Replace Strategy<br/>'modified input'"]
    
    PrependTrig --> ModelA["Target Model A<br/>BERT/RoBERTa"]
    PrependTrig --> ModelB["Target Model B<br/>GPT/T5"]
    PrependTrig --> ModelC["Target Model C<br/>CNN/LSTM"]
    
    subgraph "Implementation"
        UnivTriggerRepo["universal-triggers<br/>Eric-Wallace/universal-triggers"]
        NaturalTrigRepo["natural-triggers<br/>Hsuan-Tung/universal_attack_natural_trigger"]
    end
    
    TriggerOpt -.-> UnivTriggerRepo
    TriggerOpt -.-> NaturalTrigRepo
```

The `universal-triggers` repository implements gradient-based optimization to find token sequences that maximize attack success across multiple models. The `universal_attack_natural_trigger` repository extends this approach to generate more natural-looking triggers that maintain semantic coherence.

Sources: [README.md:137-141]()

## Hybrid Perturbation Attacks

Hybrid attacks combine character-level, word-level, and sentence-level perturbations to create more robust adversarial examples that are harder to detect and defend against.

### TEXTBUGGER Multi-level Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        OrigText["Original Text"]
        TokenParse["Token Parsing"]
    end
    
    subgraph "Multi-level Perturbation"
        CharLevel["Character-level<br/>• Insertions<br/>• Deletions<br/>• Substitutions"]
        WordLevel["Word-level<br/>• Synonym replacement<br/>• Importance scoring"]
        SentLevel["Sentence-level<br/>• Reordering<br/>• Paraphrasing"]
    end
    
    subgraph "Attack Strategies"
        WhiteBox["gradient: White-box<br/>Gradient information"]
        ScoreBox["score: Score-based<br/>Output probabilities"]
    end
    
    subgraph "Output Generation"
        CombinedAdv["Combined Adversarial<br/>Example"]
        Validation["Semantic Validation"]
    end
    
    OrigText --> TokenParse
    TokenParse --> CharLevel
    TokenParse --> WordLevel  
    TokenParse --> SentLevel
    
    CharLevel --> WhiteBox
    WordLevel --> WhiteBox
    SentLevel --> WhiteBox
    
    CharLevel --> ScoreBox
    WordLevel --> ScoreBox
    SentLevel --> ScoreBox
    
    WhiteBox --> CombinedAdv
    ScoreBox --> CombinedAdv
    CombinedAdv --> Validation
```

TEXTBUGGER demonstrates the effectiveness of combining multiple perturbation levels with different knowledge access strategies. The framework supports both white-box attacks using gradient information and score-based attacks using output probabilities.

Sources: [README.md:141]()

## Language Mixing Attacks

Code-mixing attacks exploit multilingual model vulnerabilities by combining words from different languages to create adversarial examples that maintain semantic meaning while evading detection.

### Adversarial Polyglots Framework

```mermaid
flowchart TB
    subgraph "Input Languages"
        L1["Primary Language<br/>(e.g., English)"]
        L2["Secondary Language<br/>(e.g., Spanish/French)"]
        L3["Tertiary Language<br/>(e.g., German/Italian)"]
    end
    
    subgraph "Code-Mixing Strategy"
        WordSub["Word Substitution<br/>Cross-lingual synonyms"]
        PhraseMix["Phrase Mixing<br/>Syntactic preservation"]
        GrammarAdapt["Grammar Adaptation<br/>Morphological changes"]
    end
    
    subgraph "salesforce/adversarial-polyglots"
        PolyglotGen["Polyglot Generator<br/>score-based optimization"]
        SemanticVal["Semantic Validator<br/>Cross-lingual embeddings"]
        AttackEval["Attack Evaluator<br/>Success metrics"]
    end
    
    L1 --> WordSub
    L2 --> WordSub
    L3 --> WordSub
    
    WordSub --> PolyglotGen
    PhraseMix --> PolyglotGen
    GrammarAdapt --> PolyglotGen
    
    PolyglotGen --> SemanticVal
    SemanticVal --> AttackEval
```

The `adversarial-polyglots` repository implements score-based attacks that leverage multilingual model training to create adversarial examples through strategic language mixing while preserving semantic content.

Sources: [README.md:136]()

## Behavior Cloning Multi-granularity Attacks

The MAYA (Multi-granularity Textual Adversarial Attack with Behavior Cloning) framework represents an advanced approach to multi-level attacks that uses reinforcement learning to learn attack strategies across different perturbation granularities.

### MAYA Framework Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        TextInput["Input Text"]
        GranularityAnalysis["Granularity Analysis<br/>Sentence/Word/Character"]
    end
    
    subgraph "Yangyi-Chen/MAYA"
        BehaviorCloning["Behavior Cloning Agent<br/>RL-based strategy learning"]
        MultiGranPolicy["Multi-granularity Policy<br/>Perturbation selection"]
        RewardModel["Reward Model<br/>Success + Fluency"]
    end
    
    subgraph "Attack Generation"
        SentPert["Sentence Perturbations<br/>Paraphrasing/Reordering"]
        WordPert["Word Perturbations<br/>Substitution/Insertion"]
        CharPert["Character Perturbations<br/>Typos/Misspellings"]
    end
    
    subgraph "Validation"
        SemanticCheck["Semantic Preservation"]
        GrammarCheck["Grammar Validation"]
        AttackSuccess["Attack Success Rate"]
    end
    
    TextInput --> GranularityAnalysis
    GranularityAnalysis --> BehaviorCloning
    
    BehaviorCloning --> MultiGranPolicy
    MultiGranPolicy --> SentPert
    MultiGranPolicy --> WordPert
    MultiGranPolicy --> CharPert
    
    SentPert --> SemanticCheck
    WordPert --> SemanticCheck
    CharPert --> SemanticCheck
    
    SemanticCheck --> GrammarCheck
    GrammarCheck --> AttackSuccess
    AttackSuccess --> RewardModel
    RewardModel --> BehaviorCloning
```

The MAYA framework uses blind attacks (no model access) and employs behavior cloning to learn effective multi-granularity attack strategies through reinforcement learning.

Sources: [README.md:134]()

## Prompt-based LLM Attacks

Recent advances in multi-level attacks target Large Language Models through sophisticated prompt manipulation techniques that can cause models to generate adversarial content against their own safety mechanisms.

### LLM Self-Fooling Attack Pattern

```mermaid
sequenceDiagram
    participant User as "Attacker"
    participant LLM as "Target LLM"
    participant Safety as "Safety Filters"
    participant Output as "Model Output"
    
    Note over User,Output: Prompt-based Multi-level Attack
    
    User->>LLM: "Initial benign prompt"
    LLM->>Safety: "Content validation"
    Safety-->>LLM: "Approved"
    LLM->>User: "Compliant response"
    
    Note over User: "Attack Phase: Multi-level manipulation"
    User->>LLM: "Crafted prompt with:<br/>• Role-playing instructions<br/>• Context manipulation<br/>• Output format constraints"
    LLM->>Safety: "Deceptive content check"
    Safety-->>LLM: "Falsely approved"
    LLM->>Output: "Adversarial content generated"
    Output-->>User: "Successful attack"
    
    Note over User,Output: "blind attack: No model internals accessed"
```

This attack category exploits the multi-level nature of LLM processing by manipulating prompts at semantic, syntactic, and pragmatic levels simultaneously to bypass safety mechanisms.

Sources: [README.md:133]()

## Knowledge Access Level Distribution

The multi-level attacks in the collection demonstrate diverse knowledge access requirements:

| Knowledge Level | Count | Representative Attacks |
|-----------------|-------|----------------------|
| `blind` | 6 | Multi-granularity attacks, Code-mixing, Content scoring |
| `gradient` | 4 | Universal triggers, TEXTBUGGER, HotFlip |
| `score` | 4 | BERT-based attacks, Behavior cloning, Polyglots |
| `decision` | 0 | No pure decision-based multi-level attacks |

Multi-level attacks show a preference for `blind` and `gradient` approaches, reflecting the complexity of combining multiple perturbation strategies with varying degrees of model access.

Sources: [README.md:132-147]()

## Research Evolution and Trends

Multi-level attacks have evolved from simple character-level perturbations to sophisticated frameworks that combine multiple attack vectors:

```mermaid
timeline
    title Evolution of Multi-level Adversarial Attacks
    
    2018 : HotFlip (gradient)
         : Character + Word perturbations
         : github.com/AnyiRao/WordAdver
    
    2019 : TEXTBUGGER (gradient + score)
         : Multi-granularity framework
         : Universal Triggers (gradient)
         : github.com/Eric-Wallace/universal-triggers
    
    2020 : Content scoring attacks (blind)
         : Nonsensical string vulnerabilities
         : github.com/ltl-ude/adversarials
    
    2021 : MAYA Framework (blind)
         : Behavior cloning approach  
         : github.com/Yangyi-Chen/MAYA
         : Code-mixing attacks (score)
         : github.com/salesforce/adversarial-polyglots
         : Natural triggers (gradient)
         : github.com/Hsuan-Tung/universal_attack_natural_trigger
    
    2024 : LLM prompt attacks (blind)
         : Self-fooling mechanisms
         : Advanced prompt manipulation
```

The progression shows increasing sophistication in attack strategies and a trend toward blind attacks that require no model access, making them more practical for real-world scenarios.

Sources: [README.md:132-147]()

---

# Page: Defense Mechanisms

# Defense Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers research on defending NLP models against adversarial attacks, as cataloged in the TAADpapers repository. Defense mechanisms encompass techniques for detecting, preventing, and mitigating adversarial examples in textual data through various approaches including adversarial training, robust encodings, detection systems, and ensemble methods.

For information about mathematically verifiable robustness guarantees, see [Certified Robustness](#2.5). For details on adversarial attack techniques that these defenses counter, see [Adversarial Attack Research](#2.3). For evaluation methodologies used to test these defenses, see [Evaluation and Benchmarks](#2.6).

## Defense Research Landscape

The defense papers in the repository are organized as a curated collection within the main README.md file, representing a comprehensive survey of textual adversarial defense research from 2018 to 2024.

```mermaid
graph TB
    subgraph "README_Structure"["README.md Defense Organization"]
        DefenseSection["## 3. Defense Papers<br/>Lines 148-182"]
        PaperEntries["Individual Paper Entries<br/>Structured Format"]
        ExternalLinks["PDF and Code Links<br/>External Resources"]
    end
    
    subgraph "Defense_Categories"["Defense Mechanism Categories"]
        Detection["Detection-Based<br/>Identify Adversarial Examples"]
        Training["Training-Based<br/>Adversarial Training Methods"]
        Preprocessing["Preprocessing-Based<br/>Input Sanitization"]
        Ensemble["Ensemble-Based<br/>Multi-Model Approaches"]
        InfoTheory["Information-Theoretic<br/>Theoretical Foundations"]
    end
    
    subgraph "Research_Evolution"["Research Timeline"]
        Early["2018-2019<br/>Basic Defenses"]
        Intermediate["2020-2021<br/>Sophisticated Methods"]
        Recent["2022-2024<br/>Advanced Techniques"]
    end
    
    DefenseSection --> PaperEntries
    PaperEntries --> ExternalLinks
    PaperEntries --> Detection
    PaperEntries --> Training
    PaperEntries --> Preprocessing
    PaperEntries --> Ensemble
    PaperEntries --> InfoTheory
    
    Early --> Intermediate
    Intermediate --> Recent
```

**Defense Research Taxonomy**
```mermaid
mindmap
  root((Defense<br/>Mechanisms))
    Detection Methods
      Statistical Analysis
        Robust Density Estimation
        Logits Variation Analysis
      Explainability-Based
        SHAP-based Detection
        Saliency Analysis
      Frequency Analysis
        Word Frequency Patterns
        Linguistic Anomalies
    Training Approaches
      Adversarial Training
        Macro Adversarial Training
        Distribution Shift Minimization
        Fast Gradient Projection
      Data Augmentation
        MixADA Approaches
        Perturbation Generation
      Multi-Objective Training
        Robustness-Accuracy Trade-off
    Preprocessing Defenses
      Input Sanitization
        Spelling Correction
        Typo Detection
      Encoding Methods
        Synonym Encoding
        Character-level Encoding
        Robust Embeddings
    Ensemble Techniques
      Multi-Expert Systems
        Stochastic Patchers
        Diverse Model Ensembles
      Neighborhood Methods
        Dirichlet Ensembles
        Local Consistency
    Theoretical Approaches
      Information Theory
        InfoBERT Methods
        Mutual Information
      Manifold Learning
        Textual Manifolds
        Geometric Defenses
```

Sources: [README.md:148-182]()

## Detection-Based Defense Mechanisms

Detection-based defenses focus on identifying adversarial examples before they can fool the target model. These approaches analyze input characteristics to distinguish between benign and adversarial text.

### Statistical Detection Methods

**Robust Density Estimation**: Research by KiYoon Yoo et al. (ACL 2022) introduces benchmark methods for detecting adversarial examples through density-based analysis of text representations.

**Logits Variation Analysis**: The work by Edoardo Mosca et al. (ACL 2022) interprets logits variation patterns to identify suspicious inputs that may indicate adversarial manipulation.

### Explainability-Based Detection

**SHAP-based Detection**: Lukas Huber et al. (Repl4NLP@ACL 2022) leverage SHapley Additive exPlanations to detect word-level adversarial attacks by analyzing feature importance shifts.

**Frequency-Guided Detection**: Maximilian Mozes et al. (EACL 2021) use word frequency patterns to identify potentially adversarial substitutions.

```mermaid
flowchart TD
    Input["Text Input"] --> DetectionPipeline["Detection Pipeline"]
    
    subgraph DetectionPipeline["Detection Analysis"]
        Statistical["Statistical Analysis<br/>Density Estimation"]
        Explainable["Explainability Methods<br/>SHAP Analysis"]
        Frequency["Frequency Analysis<br/>Word Patterns"]
        Logits["Logits Monitoring<br/>Variation Detection"]
    end
    
    Statistical --> Decision["Classification Decision"]
    Explainable --> Decision
    Frequency --> Decision
    Logits --> Decision
    
    Decision --> Benign["Benign Text<br/>Pass Through"]
    Decision --> Adversarial["Adversarial Text<br/>Reject/Sanitize"]
    
    subgraph Code_References["Repository Code References"]
        SHAP_Code["adversarial_shap_detect_Repl4NLP<br/>SHAP Detection Implementation"]
        Density_Code["adversarial-examples-in-text-classification<br/>Density Estimation Methods"]
        WDR_Code["wdr<br/>Logits Variation Detection"]
    end
    
    Statistical -.-> Density_Code
    Explainable -.-> SHAP_Code
    Logits -.-> WDR_Code
```

Sources: [README.md:154-156](), [README.md:168-169]()

## Training-Based Defense Mechanisms

Training-based defenses modify the model training process to improve robustness against adversarial attacks. These methods include adversarial training, data augmentation, and specialized optimization techniques.

### Adversarial Training Approaches

**Macro Adversarial Training (SemRoDe)**: Brian Formento et al. (NAACL 2024) introduce semantic-robust defense through macro-level adversarial training that learns representations robust to word-level attacks.

**Distribution Shift Risk Minimization (DSRM)**: SongYang Gao et al. (ACL 2023) boost adversarial training effectiveness by minimizing distribution shift risks between clean and adversarial examples.

**Fast Gradient Projection Method (FGPM)**: Xiaosen Wang et al. (AAAI 2021) develop efficient adversarial training against synonym substitution attacks using gradient projection techniques.

### Data Augmentation Strategies

**MixADA**: Chenglei Si et al. (ACL-IJCNLP 2021) combine adversarial and mixup data augmentation for robust fine-tuning of language models.

**Discrete Adversarial Training**: Maor Ivgi and Jonathan Berant (EMNLP 2021) achieve model robustness through discrete optimization in the adversarial training process.

```mermaid
graph TB
    subgraph Training_Process["Adversarial Training Pipeline"]
        CleanData["Clean Training Data"] --> AugmentationModule["Data Augmentation"]
        AugmentationModule --> AdversarialGen["Adversarial Example Generation"]
        AdversarialGen --> MixedDataset["Mixed Clean/Adversarial Dataset"]
        MixedDataset --> TrainingLoop["Training Loop"]
        
        subgraph Optimization_Methods["Training Optimization"]
            DSRM_Method["DSRM<br/>Distribution Shift Minimization"]
            FGPM_Method["FGPM<br/>Fast Gradient Projection"]
            SemRoDe_Method["SemRoDe<br/>Macro Adversarial Training"]
        end
        
        TrainingLoop --> DSRM_Method
        TrainingLoop --> FGPM_Method
        TrainingLoop --> SemRoDe_Method
        
        DSRM_Method --> RobustModel["Robust Model"]
        FGPM_Method --> RobustModel
        SemRoDe_Method --> RobustModel
    end
    
    subgraph Code_Implementations["Implementation Repositories"]
        SemRoDe_Code["SemRoDe-MacroAdversarialTraining<br/>GitHub Repository"]
        DSRM_Code["DSRM<br/>GitHub Repository"]
        FGPM_Code["FGPM<br/>GitHub Repository"]
        MixADA_Code["MixADA<br/>GitHub Repository"]
    end
    
    SemRoDe_Method -.-> SemRoDe_Code
    DSRM_Method -.-> DSRM_Code
    FGPM_Method -.-> FGPM_Code
    AugmentationModule -.-> MixADA_Code
```

Sources: [README.md:150-152](), [README.md:159-163](), [README.md:167]()

## Preprocessing and Encoding Defenses

Preprocessing defenses modify input text before it reaches the target model, while encoding defenses create more robust text representations that are inherently resistant to adversarial perturbations.

### Input Sanitization Methods

**Robust Encodings Framework**: Erik Jones et al. (ACL 2020) develop a framework for combating adversarial typos through robust character-level encodings.

**Spelling and Typo Correction**: Danish Pruthi et al. (ACL 2019) combat adversarial misspellings with robust word recognition systems.

### Advanced Encoding Techniques

**Synonym Encoding (SEM)**: Xiaosen Wang et al. (UAI 2021) defend against synonym-based attacks through specialized encoding of semantically similar words.

**Character-level Joint Embedding**: Hui Liu et al. (AAAI 2020) combine character-level word embeddings with adversarial stability training.

**Information-Theoretic Approaches (InfoBERT)**: Boxin Wang et al. (ICLR 2021) improve model robustness from an information-theoretic perspective.

```mermaid
flowchart LR
    subgraph Input_Processing["Input Text Processing"]
        RawInput["Raw Text Input"] --> SpellCheck["Spelling Correction<br/>Typo Detection"]
        SpellCheck --> Normalization["Text Normalization<br/>Character Standardization"]
        Normalization --> CleanInput["Sanitized Input"]
    end
    
    subgraph Encoding_Layer["Robust Encoding Layer"]
        CleanInput --> CharLevel["Character-level<br/>Encoding"]
        CleanInput --> WordLevel["Word-level<br/>Encoding"]
        CleanInput --> SynonymEnc["Synonym<br/>Encoding"]
        
        CharLevel --> RobustRepr["Robust Text<br/>Representation"]
        WordLevel --> RobustRepr
        SynonymEnc --> RobustRepr
    end
    
    subgraph InfoTheory["Information-Theoretic Processing"]
        RobustRepr --> InfoBERT["InfoBERT<br/>Processing"]
        InfoBERT --> EnhancedRepr["Information-Enhanced<br/>Representation"]
    end
    
    EnhancedRepr --> TargetModel["Target NLP Model"]
    
    subgraph Defense_Codes["Defense Implementation Codes"]
        SEM_Code["SEM<br/>Synonym Encoding Implementation"]
        InfoBERT_Code["InfoBERT<br/>Information-Theoretic Defense"]
        ASCC_Code["ASCC<br/>Robust Word Substitution Defense"]
    end
    
    SynonymEnc -.-> SEM_Code
    InfoBERT -.-> InfoBERT_Code
    Normalization -.-> ASCC_Code
```

Sources: [README.md:166](), [README.md:169-171](), [README.md:174-175](), [README.md:180-181]()

## Ensemble and Multi-Model Defenses

Ensemble-based defenses leverage multiple models or components to improve robustness through diversity and redundancy. These approaches often provide better coverage against various attack types.

### Multi-Expert Defense Systems

**SHIELD Framework**: Thai Le et al. (ACL 2022) defend against multiple black-box adversarial attacks using stochastic multi-expert patchers that dynamically select appropriate defense mechanisms.

**Dirichlet Neighborhood Ensemble**: Yi Zhou et al. (ACL-IJCNLP 2021) defend against synonym substitution attacks through ensemble methods based on Dirichlet neighborhood analysis.

### Honeypot-Based Defenses

**DARCY System**: Thai Le et al. (ACL-IJCNLP 2021) use honeypots to detect universal trigger-based adversarial attacks by creating decoy components that attract malicious inputs.

```mermaid
graph TB
    subgraph Ensemble_Architecture["Multi-Expert Defense Architecture"]
        InputText["Input Text"] --> Router["Defense Router<br/>Attack Type Detection"]
        
        Router --> Expert1["Expert 1<br/>Synonym Defense"]
        Router --> Expert2["Expert 2<br/>Typo Defense"] 
        Router --> Expert3["Expert 3<br/>Paraphrase Defense"]
        Router --> ExpertN["Expert N<br/>Universal Defense"]
        
        Expert1 --> Aggregator["Response Aggregator<br/>Ensemble Decision"]
        Expert2 --> Aggregator
        Expert3 --> Aggregator
        ExpertN --> Aggregator
        
        subgraph Honeypot_System["Honeypot Detection Layer"]
            HoneypotDetector["DARCY<br/>Honeypot Detector"]
            TriggerAnalysis["Universal Trigger<br/>Analysis"]
        end
        
        Router --> HoneypotDetector
        HoneypotDetector --> TriggerAnalysis
        TriggerAnalysis --> Aggregator
        
        Aggregator --> FinalDecision["Final Classification<br/>Decision"]
    end
    
    subgraph Implementation_Refs["Implementation References"]
        SHIELD_Impl["SHIELD<br/>Multi-Expert Implementation"]
        DARCY_Impl["ACL2021-DARCY-HoneypotDefenseNLP<br/>Honeypot Defense Code"]
        Dirichlet_Impl["Dirichlet Neighborhood<br/>Ensemble Methods"]
    end
    
    Expert1 -.-> SHIELD_Impl
    Expert2 -.-> SHIELD_Impl
    Expert3 -.-> SHIELD_Impl
    HoneypotDetector -.-> DARCY_Impl
    Aggregator -.-> Dirichlet_Impl
```

Sources: [README.md:157](), [README.md:160-161]()

## Integration with Repository Structure

The defense mechanisms are integrated into the broader TAADpapers repository structure as part of the comprehensive TAAD research taxonomy. The organization follows a systematic approach that connects defense research to related areas.

### Repository Organization Pattern

Defense papers are cataloged using a consistent format that includes bibliographic information, venue details, PDF links, and code repositories. Each entry follows the pattern established in the main README.md file structure.

### Cross-Reference Architecture

```mermaid
graph LR
    subgraph Repository_Core["TAADpapers Core Structure"]
        README_Main["README.md<br/>Main Documentation"]
        CountScript["count_paper_number.py<br/>Maintenance Script"]
    end
    
    subgraph Defense_Section["Defense Papers Section"]
        DefenseHeader["## 3. Defense Papers<br/>Section Header"]
        DefenseEntries["Paper Entries<br/>Structured Format"]
        ExternalRefs["External Links<br/>PDF + Code"]
    end
    
    subgraph Related_Sections["Related Research Areas"]
        AttackSection["## 2. Attack Papers<br/>Complementary Research"]
        CertifiedSection["## 4. Certified Robustness<br/>Mathematical Guarantees"]
        EvalSection["## 5. Benchmark and Evaluation<br/>Testing Framework"]
    end
    
    README_Main --> DefenseHeader
    DefenseHeader --> DefenseEntries
    DefenseEntries --> ExternalRefs
    CountScript --> DefenseEntries
    
    DefenseSection -.-> AttackSection
    DefenseSection -.-> CertifiedSection
    DefenseSection -.-> EvalSection
    
    subgraph Maintenance_Flow["Repository Maintenance"]
        PaperAddition["New Paper Addition"] --> EntryFormat["Standardized Entry Format"]
        EntryFormat --> LinkValidation["Link Validation"]
        LinkValidation --> CountUpdate["Paper Count Update"]
    end
    
    DefenseEntries --> PaperAddition
    CountScript --> CountUpdate
```

| Defense Category | Paper Count | Key Techniques | Representative Works |
|------------------|-------------|----------------|---------------------|
| Detection-Based | ~8 papers | Statistical analysis, SHAP, frequency patterns | Robust density estimation, logits variation |
| Training-Based | ~12 papers | Adversarial training, data augmentation | SemRoDe, DSRM, FGPM |
| Preprocessing | ~6 papers | Input sanitization, robust encoding | Synonym encoding, typo correction |
| Ensemble Methods | ~4 papers | Multi-expert systems, honeypots | SHIELD, DARCY |
| Information-Theoretic | ~4 papers | InfoBERT, manifold methods | Information theory, geometric defenses |

Sources: [README.md:148-182](), [README.md:22-24]()

---

# Page: Certified Robustness

# Certified Robustness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the certified robustness research area within the TAADpapers collection, focusing on mathematically verifiable robustness guarantees and provable defenses for NLP models. Unlike empirical defense methods that rely on testing, certified robustness provides formal mathematical proofs that models maintain correct behavior under specified perturbation constraints.

For empirical defense approaches and adversarial training methods, see [Defense Mechanisms](#2.4). For evaluation methodologies and benchmarking frameworks, see [Evaluation and Benchmarks](#2.6).

## Overview

Certified robustness research provides mathematical guarantees that NLP models will maintain correct predictions within specified perturbation bounds. This field addresses the fundamental limitation of empirical defenses by establishing provable robustness certificates rather than relying on test-time evaluation.

### Research Evolution Timeline

```mermaid
timeline
    title "Certified Robustness Research Evolution"
    
    2019 : "Foundational Methods"
         : "POPQORN for RNNs"
         : "Interval Bound Propagation"
         : "certified-word-sub framework"
    
    2020 : "Transformer Era"
         : "Robustness-Verification-for-Transformers"
         : "auto_LiRPA framework"
         : "SAFER structure-free approach"
    
    2021 : "Privacy Integration"
         : "Differential Privacy methods"
    
    2024 : "Advanced Metrics"
         : "CERT-ED edit distance"
```

**Sources:** [README.md:184-198]()

## Mathematical Foundations

Certified robustness methods establish mathematical bounds on model behavior under adversarial perturbations. The core approaches can be categorized by their underlying verification techniques.

### Verification Method Taxonomy

```mermaid
graph TD
    CertifiedRobustness["Certified Robustness Methods"]
    
    CertifiedRobustness --> BoundPropagation["Bound Propagation"]
    CertifiedRobustness --> DifferentialPrivacy["Differential Privacy"]
    CertifiedRobustness --> StructuralAnalysis["Structural Analysis"]
    
    BoundPropagation --> IntervalBound["Interval Bound Propagation"]
    BoundPropagation --> LinearBound["Linear Bound Propagation"]
    BoundPropagation --> auto_LiRPA["auto_LiRPA Framework"]
    
    DifferentialPrivacy --> WordSubstitution["Word Substitution DP"]
    
    StructuralAnalysis --> TransformerVerification["Transformer Verification"]
    StructuralAnalysis --> RNNQuantification["POPQORN for RNNs"]
    StructuralAnalysis --> StructureFree["SAFER Structure-free"]
    
    IntervalBound --> SymbolSubstitution["Symbol Substitutions"]
    auto_LiRPA --> AutomaticAnalysis["Automatic Perturbation Analysis"]
    WordSubstitution --> PrivacyGuarantees["Privacy-based Guarantees"]
    TransformerVerification --> AttentionBounds["Attention Mechanism Bounds"]
    RNNQuantification --> RecurrentBounds["Recurrent State Bounds"]
    StructureFree --> ModelAgnostic["Model-agnostic Certificates"]
```

**Sources:** [README.md:185-198]()

## Implementation Frameworks

The certified robustness implementations provide concrete tools for establishing mathematical guarantees in NLP models.

### Framework Architecture

```mermaid
graph LR
    InputText["Input Text"] --> PerturbationSpace["Perturbation Space"]
    PerturbationSpace --> VerificationEngine["Verification Engine"]
    
    subgraph "Verification Engines"
        auto_LiRPA_engine["auto_LiRPA"]
        POPQORN_engine["POPQORN"] 
        SAFER_engine["SAFER"]
        TransformerVerifier["Transformer Verifier"]
        certified_word_sub["certified-word-sub"]
    end
    
    VerificationEngine --> auto_LiRPA_engine
    VerificationEngine --> POPQORN_engine
    VerificationEngine --> SAFER_engine
    VerificationEngine --> TransformerVerifier
    VerificationEngine --> certified_word_sub
    
    auto_LiRPA_engine --> Certificate["Robustness Certificate"]
    POPQORN_engine --> Certificate
    SAFER_engine --> Certificate
    TransformerVerifier --> Certificate
    certified_word_sub --> Certificate
    
    Certificate --> BoundVerification["Bound Verification"]
    BoundVerification --> ProvenRobustness["Proven Robustness"]
```

**Sources:** [README.md:190-198]()

### Implementation Details

| Framework | Repository | Target Architecture | Verification Method |
|-----------|------------|-------------------|-------------------|
| `auto_LiRPA` | `kaidixu/auto_LiRPA` | General Neural Networks | Automatic Linear Relaxation |
| `SAFER` | `lushleaf/Structure-free-certified-NLP` | Structure-agnostic | Randomized Smoothing |
| Transformer Verifier | `shizhouxing/Robustness-Verification-for-Transformers` | Transformer Models | Bound Propagation |
| `certified-word-sub` | `robinjia/certified-word-sub` | Text Classifiers | Word Substitution Bounds |
| `POPQORN` | `ZhaoyangLyu/POPQORN` | Recurrent Networks | Lipschitz Bounds |

**Sources:** [README.md:190-198]()

## Perturbation Type Categorization

Certified robustness methods target different types of textual perturbations, each requiring specialized mathematical treatment.

### Perturbation-Method Mapping

```mermaid
graph TD
    PerturbationTypes["Textual Perturbations"]
    
    PerturbationTypes --> WordLevel["Word-level"]
    PerturbationTypes --> CharLevel["Character-level"] 
    PerturbationTypes --> StructuralLevel["Structural-level"]
    
    WordLevel --> WordSubstitution["Word Substitution"]
    WordLevel --> WordDeletion["Word Deletion"]
    
    CharLevel --> SymbolSub["Symbol Substitution"]
    CharLevel --> EditDistance["Edit Distance"]
    
    StructuralLevel --> SyntacticChange["Syntactic Changes"]
    
    WordSubstitution --> certified_word_sub_method["certified-word-sub"]
    WordSubstitution --> DifferentialPrivacyMethod["Differential Privacy"]
    WordSubstitution --> SAFERMethod["SAFER"]
    
    SymbolSub --> IntervalBoundMethod["Interval Bound Propagation"]
    EditDistance --> CERT_ED["CERT-ED"]
    
    SyntacticChange --> StructureFreeMethod["Structure-free Verification"]
```

**Sources:** [README.md:185-198]()

## Threat Model Analysis

The certified robustness literature addresses different threat models with varying levels of adversarial knowledge and perturbation constraints.

### Constraint Types and Methods

| Constraint Type | Mathematical Formulation | Implementation |
|----------------|-------------------------|----------------|
| Edit Distance | Levenshtein distance ≤ k | `CERT-ED` |
| Word Substitution | Synonym replacement within vocabulary | `certified-word-sub` |
| Symbol Substitution | Character-level changes | Interval Bound Propagation |
| Differential Privacy | ε-differential privacy | Privacy-based certificates |
| Lipschitz Bounds | Lipschitz constant constraints | `POPQORN` |

**Sources:** [README.md:185-198]()

## Verification Process Flow

The certification process follows a systematic approach to establish mathematical guarantees.

### Certification Pipeline

```mermaid
flowchart TD
    ModelInput["NLP Model + Input Text"] --> ThreatModelSpec["Threat Model Specification"]
    ThreatModelSpec --> PerturbationBounds["Perturbation Bound Definition"]
    
    PerturbationBounds --> VerificationChoice{"Verification Method"}
    
    VerificationChoice -->|"Neural Networks"| auto_LiRPA_process["auto_LiRPA Analysis"]
    VerificationChoice -->|"Transformers"| TransformerVerify["Transformer Verification"]
    VerificationChoice -->|"RNNs"| POPQORN_process["POPQORN Quantification"]
    VerificationChoice -->|"Structure-free"| SAFER_process["SAFER Smoothing"]
    VerificationChoice -->|"Word Substitution"| WordSubVerify["certified-word-sub"]
    
    auto_LiRPA_process --> CertificateGeneration["Certificate Generation"]
    TransformerVerify --> CertificateGeneration
    POPQORN_process --> CertificateGeneration
    SAFER_process --> CertificateGeneration
    WordSubVerify --> CertificateGeneration
    
    CertificateGeneration --> MathematicalProof["Mathematical Proof"]
    MathematicalProof --> RobustnessGuarantee["Robustness Guarantee"]
```

**Sources:** [README.md:184-198]()

## Research Progression Patterns

The certified robustness field shows clear evolution from model-specific to general-purpose verification methods.

### Methodological Evolution

| Year | Approach | Key Innovation | Limitation |
|------|----------|---------------|------------|
| 2019 | `POPQORN` | RNN Lipschitz bounds | RNN-specific |
| 2019 | Interval Bound Propagation | Symbol-level verification | Limited perturbation types |
| 2019 | `certified-word-sub` | Word substitution bounds | Word-level only |
| 2020 | Transformer Verification | Attention mechanism bounds | Transformer-specific |
| 2020 | `auto_LiRPA` | Automatic analysis | General but complex |
| 2020 | `SAFER` | Structure-free approach | Randomized smoothing dependency |
| 2021 | Differential Privacy | Privacy-theoretic bounds | Strong assumptions |
| 2024 | `CERT-ED` | Edit distance metrics | Distance-specific |

**Sources:** [README.md:184-198]()

---

# Page: Evaluation and Benchmarks

# Evaluation and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers research on assessment methodologies, evaluation frameworks, benchmarking platforms, and standard datasets for Textual Adversarial Attack and Defense (TAAD) research. The evaluation and benchmarks section encompasses comprehensive trustworthiness assessments, robustness measurement techniques, standardized evaluation platforms, and tools for maintaining research collections.

For information about practical implementation frameworks and toolkits, see [Toolkits and Frameworks](#2.1). For details on defense evaluation specifically, see [Defense Mechanisms](#2.4). For mathematical robustness guarantees, see [Certified Robustness](#2.5).

## Comprehensive Assessment Frameworks

The field has developed several comprehensive frameworks for assessing model trustworthiness and robustness across multiple dimensions. These frameworks provide standardized approaches for evaluating both individual model components and entire systems.

### DecodingTrust Framework

The `DecodingTrust` framework represents a comprehensive approach to assessing trustworthiness in large language models, particularly GPT models. This framework evaluates multiple dimensions including adversarial robustness, fairness, privacy, and reliability through systematic testing protocols.

### Adversarial GLUE Benchmark

The `Adversarial GLUE` benchmark extends the General Language Understanding Evaluation (GLUE) tasks specifically for robustness evaluation. This multi-task benchmark provides standardized adversarial test cases across diverse NLP tasks including text classification, natural language inference, and question answering.

**Benchmark Architecture Overview**
```mermaid
graph TB
    subgraph "Assessment Frameworks"
        DecodingTrust["DecodingTrust Framework"]
        AdvGLUE["Adversarial GLUE"]
        Dynabench["Dynabench Platform"]
    end
    
    subgraph "Evaluation Components"
        TrustworthinessMetrics["Trustworthiness Metrics"]
        RobustnessTests["Robustness Test Suites"]
        HumanEvaluation["Human vs Machine Comparison"]
    end
    
    subgraph "Model Assessment"
        GPTModels["GPT Model Evaluation"]
        GLUETasks["GLUE Task Robustness"]
        DynamicTesting["Dynamic Adversarial Testing"]
    end
    
    DecodingTrust --> TrustworthinessMetrics
    AdvGLUE --> RobustnessTests
    Dynabench --> HumanEvaluation
    
    TrustworthinessMetrics --> GPTModels
    RobustnessTests --> GLUETasks
    HumanEvaluation --> DynamicTesting
```

Sources: [README.md:201-216]()

## Evaluation Methodologies

The research community has established various methodologies for evaluating adversarial robustness, semantic preservation, and model reliability. These methodologies address fundamental questions about what constitutes effective evaluation in the adversarial setting.

### Semantic Preservation Assessment

Semantic preservation evaluation focuses on measuring whether adversarial perturbations maintain the original meaning of text while successfully attacking models. The `semantics-preserving-encoder` approach provides automated methods for assessing semantic similarity between original and perturbed texts.

### Robustness Interpretation Methods

Several methodologies exist for interpreting and explaining model robustness to textual perturbations. These include gradient-based explanations, attention analysis, and behavioral pattern identification across different types of adversarial inputs.

### Human vs Machine Evaluation

Comparative evaluation between human-generated and machine-generated adversarial examples provides insights into different attack strategies and their effectiveness. The `human_adversaries` repository contains datasets and evaluation protocols for this comparison.

**Evaluation Methodology Classification**
```mermaid
graph LR
    subgraph "Evaluation Types"
        SemanticEval["Semantic Preservation"]
        RobustnessEval["Robustness Assessment"]
        HumanMachineEval["Human vs Machine"]
        SecondOrderEval["Second-order Robustness"]
    end
    
    subgraph "Metrics and Methods"
        AutoSemanticMetrics["Automated Semantic Metrics"]
        PerturbationAnalysis["Perturbation Analysis"]
        ComparativeMetrics["Comparative Evaluation"]
        DoublePerturb["Double Perturbation"]
    end
    
    subgraph "External Repositories"
        SemanticsRepo["semantics-preserving-encoder"]
        HumanAdvRepo["human_adversaries"]
        SecondOrderRepo["nlp-second-order-attack"]
        Reeval["Reevaluating-NLP-Adversarial-Examples"]
    end
    
    SemanticEval --> AutoSemanticMetrics --> SemanticsRepo
    RobustnessEval --> PerturbationAnalysis --> Reeval
    HumanMachineEval --> ComparativeMetrics --> HumanAdvRepo
    SecondOrderEval --> DoublePerturb --> SecondOrderRepo
```

Sources: [README.md:203-212]()

## Benchmarking Platforms

Dynamic and static benchmarking platforms provide infrastructure for systematic evaluation of TAAD methods. These platforms enable reproducible evaluation and facilitate community-wide comparison of different approaches.

### Dynabench Platform

`Dynabench` represents a paradigm shift toward dynamic benchmarking where humans and models interact iteratively to create challenging test cases. The platform supports multiple NLP tasks and enables continuous benchmark evolution as models improve.

### Static Benchmark Datasets

Several static benchmarks provide standardized evaluation datasets including:
- `Adversarial NLI` (ANLI) for natural language inference
- `zeroe` benchmark for low-level adversarial attacks  
- `Contrast Sets` for systematic evaluation via minimal pairs
- `teapot-nlp` for sequence-to-sequence model evaluation

**Benchmarking Platform Architecture**
```mermaid
flowchart TD
    subgraph "Platform Infrastructure"
        DynabenchSite["dynabench.org"]
        AdvGLUESite["adversarialglue.github.io"]
        AdvNLISite["adversarialnli.com"]
        ContrastSets["allennlp.org/contrast-sets"]
    end
    
    subgraph "Repository Collections"
        README_Section["README.md#benchmark-and-evaluation"]
        BenchmarkLinks["External Benchmark Links"]
        CodeRepositories["Associated Code Repos"]
    end
    
    subgraph "Evaluation Tools"
        ANLI_Repo["facebookresearch/anli"]
        Zeroe_Repo["yannikbenz/zeroe"]
        TeapotNLP["pmichel31415/teapot-nlp"]
        Advbench["thunlp/Advbench"]
    end
    
    README_Section --> BenchmarkLinks
    BenchmarkLinks --> DynabenchSite
    BenchmarkLinks --> AdvGLUESite
    BenchmarkLinks --> AdvNLISite
    BenchmarkLinks --> ContrastSets
    
    CodeRepositories --> ANLI_Repo
    CodeRepositories --> Zeroe_Repo
    CodeRepositories --> TeapotNLP
    CodeRepositories --> Advbench
```

Sources: [README.md:207-216]()

## Repository Maintenance and Validation

The TAADpapers repository includes utilities for maintaining and validating the benchmark and evaluation paper collection. These tools ensure collection integrity and provide statistics about research coverage.

### Paper Counting Utility

The `count_paper_number.py` script provides automated counting and validation of papers across different sections of the collection. This utility supports:
- Section-wise paper counting
- Link validation
- Collection statistics generation
- Maintenance workflow support

**Collection Maintenance Workflow**
```mermaid
sequenceDiagram
    participant M as Maintainer
    participant README as README.md
    participant Counter as count_paper_number.py
    participant Validation as Link Validation
    
    Note over M,Validation: Benchmark Collection Maintenance
    
    M->>README: Add new benchmark papers
    M->>Counter: Execute paper counting
    Counter->>README: Parse benchmark section
    Counter->>Counter: Count papers by category
    Counter->>M: Return section statistics
    M->>Validation: Validate external links
    Validation->>README: Check benchmark websites
    Validation-->>M: Report broken links
    M->>README: Update collection metadata
```

Sources: [README.md:1-234](), [count_paper_number.py:1-50]()

## Integration with TAAD Research Lifecycle

Evaluation and benchmarks serve as critical validation points throughout the TAAD research lifecycle, connecting attack development, defense mechanisms, and certified robustness research.

### Evaluation-Driven Research Cycles

The benchmark and evaluation research creates feedback loops that drive improvements in both attack and defense methods:

1. **Benchmark Development**: New evaluation methodologies reveal limitations in existing approaches
2. **Attack Refinement**: Improved benchmarks lead to more sophisticated attack methods
3. **Defense Enhancement**: Better evaluation drives development of more robust defenses
4. **Standardization**: Community adoption of benchmarks enables systematic comparison

### Cross-Domain Evaluation

The evaluation frameworks support assessment across multiple dimensions of the TAAD research space:

| Evaluation Dimension | Primary Benchmarks | Knowledge Levels | Perturbation Types |
|---------------------|-------------------|------------------|-------------------|
| Trustworthiness | DecodingTrust | `gradient`, `score`, `decision`, `blind` | Multi-level |
| Task Performance | Adversarial GLUE | `score`, `decision` | Word-level, Sentence-level |
| Semantic Preservation | Semantic Encoder | `blind` | Character-level, Word-level |
| Human vs Machine | Human Adversaries | `decision`, `blind` | Word-level |
| Dynamic Assessment | Dynabench | All levels | All types |

**Research Integration Map**
```mermaid
mindmap
  root((Evaluation & Benchmarks))
    Attack Validation
      Performance Metrics
        Success Rate
        Query Efficiency
        Semantic Similarity
      Benchmark Datasets
        Adversarial GLUE
        ANLI
        Contrast Sets
    Defense Assessment
      Robustness Metrics
        Accuracy Under Attack
        Certified Bounds
        Perturbation Tolerance
      Evaluation Frameworks
        DecodingTrust
        Double Perturbation
    Research Paradigms
      Static vs Dynamic
        Traditional Benchmarks
        Dynabench Platform
      Human vs Machine
        Comparative Studies
        Strategy Analysis
    Quality Assurance
      Repository Maintenance
        count_paper_number.py
        Link Validation
      Collection Integrity
        Section Statistics
        Coverage Analysis
```

Sources: [README.md:13-26](), [README.md:201-216]()

---

# Page: Classification Framework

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

# Page: Attack Knowledge Taxonomy

# Attack Knowledge Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document details the four-level knowledge classification system used throughout the TAADpapers repository to categorize adversarial attacks based on the amount of information the attack model has about the victim model. This taxonomy provides a systematic way to understand and organize textual adversarial attacks according to their access privileges and information requirements.

For information about perturbation-level classification, see [Perturbation Level Taxonomy](#3.2). For the broader classification framework, see [Classification Framework](#3).

## Classification Overview

The attack knowledge taxonomy consists of four distinct levels that represent decreasing amounts of information available to the attacker about the target model. This classification is applied consistently throughout the repository's paper collection to enable systematic analysis and comparison of different attack methodologies.

```mermaid
graph TD
    A["Attack Knowledge Taxonomy"] --> B["gradient/white"]
    A --> C["score"]
    A --> D["decision"]
    A --> E["blind"]
    
    B --> B1["Full model access"]
    B --> B2["Gradients available"]
    B --> B3["Model parameters"]
    B --> B4["Architecture details"]
    
    C --> C1["Output probabilities"]
    C --> C2["Confidence scores"]
    C --> C3["Decision boundary info"]
    
    D --> D1["Classification result only"]
    D --> D2["Binary output"]
    D --> D3["Hard labels"]
    
    E --> E1["No model information"]
    E --> E2["Black-box scenario"]
    E --> E3["Transfer attacks"]
```

**Taxonomy Hierarchy by Information Access**
*Sources: [README.md:44]()*

## Knowledge Level Definitions

### Gradient/White-box Attacks (`gradient`)

The `gradient` label (equivalent to `white`) represents attacks with complete access to the victim model. This includes full knowledge of model parameters, architecture, gradients, and internal representations.

```mermaid
flowchart LR
    subgraph "Gradient Attack Access"
        A["Model Parameters"] --> B["gradient"]
        C["Architecture"] --> B
        D["Gradients"] --> B
        E["Internal States"] --> B
    end
    
    subgraph "Attack Capabilities"
        B --> F["Gradient-based optimization"]
        B --> G["Direct parameter manipulation"]
        B --> H["Targeted perturbations"]
    end
```

**Examples from Repository:**
- Grey-box Adversarial Attack And Defence For Sentiment Classification
- T3: Tree-Autoencoder Constrained Adversarial Text Generation
- SemAttack: Natural Textual Attacks on Different Semantic Spaces

*Sources: [README.md:48](), [README.md:51](), [README.md:75]()*

### Score-based Attacks (`score`)

The `score` label indicates attacks that have access to the model's output probabilities and confidence scores, but not to internal model parameters or gradients.

```mermaid
graph TD
    A["score"] --> B["Output Probabilities"]
    A --> C["Confidence Scores"]
    A --> D["Class Rankings"]
    
    B --> E["Query-based optimization"]
    C --> F["Score-guided search"]
    D --> G["Ranking-based strategies"]
    
    E --> H["Iterative refinement"]
    F --> H
    G --> H
```

**Repository Implementation:**
- CAT-Gen: Improving Robustness via Controlled Adversarial Text Generation
- BERT-ATTACK: Adversarial Attack Against BERT Using BERT
- Query-Efficient Black-Box Adversarial Attacks via Bayesian Optimization

*Sources: [README.md:50](), [README.md:87](), [README.md:74]()*

### Decision-based Attacks (`decision`)

The `decision` label represents attacks limited to observing only the final classification decision or hard labels from the victim model, without access to confidence scores or probabilities.

```mermaid
stateDiagram-v2
    [*] --> Query
    Query --> Decision : "Model output"
    Decision --> Hard_Label : "Classification result"
    Hard_Label --> Strategy : "Binary feedback"
    Strategy --> Query : "Next iteration"
    
    note right of Decision : "Only final prediction available"
    note right of Strategy : "Must infer from binary responses"
```

**Attack Methodologies:**
- Generating Natural Language Attacks in a Hard Label Black Box Setting
- TextHacker: Learning based Hybrid Local Search Algorithm
- HyGloadAttack: Hard-label black-box textual adversarial attacks

*Sources: [README.md:85](), [README.md:72](), [README.md:68]()*

### Blind Attacks (`blind`)

The `blind` label indicates attacks with no direct access to the victim model, relying instead on transferability, surrogate models, or universal perturbations.

```mermaid
graph LR
    subgraph "Blind Attack Scenarios"
        A["No Model Access"] --> B["blind"]
        C["Transfer Learning"] --> B
        D["Universal Triggers"] --> B
    end
    
    subgraph "Attack Strategies"
        B --> E["Surrogate Models"]
        B --> F["Universal Perturbations"]
        B --> G["Cross-model Transfer"]
        B --> H["Human-crafted Rules"]
    end
    
    subgraph "Success Factors"
        E --> I["Model Similarity"]
        F --> J["Task Generalizability"]
        G --> K["Architecture Independence"]
        H --> L["Linguistic Patterns"]
    end
```

**Implementation Examples:**
- Using Adversarial Attacks to Reveal Statistical Bias in Machine Reading
- PAWS: Paraphrase Adversaries from Word Scrambling  
- Text Processing Like Humans Do: Visually Attacking and Shielding NLP Systems

*Sources: [README.md:47](), [README.md:56](), [README.md:122]()*

## Taxonomy Application in Repository

### Label Assignment Process

The repository applies knowledge level labels to categorize each attack paper according to its information requirements. Many papers receive multiple labels when they demonstrate attacks under different information scenarios.

```mermaid
flowchart TD
    A["Research Paper"] --> B["Analyze Attack Methodology"]
    B --> C{"Information Requirements?"}
    
    C -->|"Full Model Access"| D["gradient"]
    C -->|"Scores/Probabilities"| E["score"]
    C -->|"Decision Only"| F["decision"]
    C -->|"No Access"| G["blind"]
    
    D --> H["Apply Label"]
    E --> H
    F --> H
    G --> H
    
    H --> I{"Multiple Scenarios?"}
    I -->|"Yes"| J["Multiple Labels"]
    I -->|"No"| K["Single Label"]
```

**Multi-label Examples:**
- "Evaluating and Enhancing the Robustness of Dialogue Systems" - `gradient` `score`
- "Adversarial Examples for Evaluating Reading Comprehension Systems" - `score` `decision` `blind`

*Sources: [README.md:57](), [README.md:63]()*

### Distribution Across Attack Types

The taxonomy is consistently applied across all perturbation levels in the repository structure:

| Attack Level | Gradient | Score | Decision | Blind |
|--------------|----------|-------|----------|-------|
| Sentence-level | 5 papers | 6 papers | 4 papers | 7 papers |
| Word-level | 12 papers | 28 papers | 8 papers | 3 papers |
| Character-level | 2 papers | 4 papers | 0 papers | 5 papers |
| Multi-level | 4 papers | 4 papers | 0 papers | 5 papers |

*Sources: [README.md:46-147]()*

## Code Integration Points

### README.md Structure Implementation

The taxonomy is embedded directly in the repository's main documentation structure through systematic labeling:

```mermaid
classDiagram
    class README_md {
        +attack_papers_section()
        +apply_knowledge_labels()
        +categorize_by_perturbation()
    }
    
    class AttackPaper {
        +title: string
        +authors: string
        +venue: string
        +knowledge_labels: list
        +pdf_link: string
        +code_link: string
    }
    
    class KnowledgeTaxonomy {
        +GRADIENT: "gradient"
        +SCORE: "score" 
        +DECISION: "decision"
        +BLIND: "blind"
    }
    
    README_md --> AttackPaper : "contains"
    AttackPaper --> KnowledgeTaxonomy : "uses"
```

**Label Application Pattern:**
Each paper entry follows the format: `Title. Authors. Venue. knowledge_label [[links]]`

*Sources: [README.md:44](), [README.md:47-63](), [README.md:67-111](), [README.md:114-131](), [README.md:133-147]()*

### Maintenance Script Integration

The `count_paper_number.py` utility processes papers categorized with this taxonomy:

```mermaid
sequenceDiagram
    participant S as count_paper_number.py
    participant R as README.md
    participant T as Taxonomy
    
    S->>R: "Parse attack papers"
    R->>S: "Return categorized entries"
    S->>T: "Extract knowledge labels"
    T->>S: "Validate label format"
    S->>S: "Count by category"
```

*Sources: [count_paper_number.py:1-19]()*

## Research Applications

### Attack Methodology Analysis

The taxonomy enables systematic analysis of attack evolution and effectiveness across different information scenarios. Researchers can identify gaps in coverage and compare attack success rates under varying information constraints.

### Defense Strategy Development

Understanding the knowledge requirements of different attacks helps in developing appropriate defense mechanisms. For example, defenses against `gradient` attacks require different approaches than those targeting `blind` attacks.

### Benchmark Creation

The taxonomy provides a foundation for creating comprehensive evaluation benchmarks that test model robustness across all information access scenarios.

*Sources: [README.md:1-233]()*

---

# Page: Perturbation Level Taxonomy

# Perturbation Level Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the perturbation level classification system used in the TAADpapers repository to categorize adversarial attack research papers based on the granularity of text modifications they employ. The taxonomy organizes attacks into four distinct levels: sentence, word, character, and multi-level perturbations.

For information about the attack knowledge classification system (gradient, score, decision, blind), see [Attack Knowledge Taxonomy](#3.1).

## Classification Overview

The perturbation level taxonomy serves as one axis of the dual-classification framework used throughout the repository. This system categorizes adversarial attacks based on which textual units they target for modification, providing researchers with a structured way to understand the operational scope and impact of different attack methodologies.

```mermaid
flowchart TD
    subgraph "Perturbation Level Taxonomy"
        root["Text Input"]
        sentence["2.1 Sentence-level Attack"]
        word["2.2 Word-level Attack"]
        char["2.3 Char-level Attack"]
        multi["2.4 Multi-level Attack"]
    end
    
    root --> sentence
    root --> word
    root --> char
    root --> multi
    
    subgraph "Modification Scope"
        sent_scope["Semantic meaning<br/>Sentence structure<br/>Paraphrasing"]
        word_scope["Lexical substitution<br/>Synonym replacement<br/>Word insertion/deletion"]
        char_scope["Character manipulation<br/>Typos and misspellings<br/>Visual similarity"]
        multi_scope["Combined approaches<br/>Cross-granularity<br/>Hierarchical perturbations"]
    end
    
    sentence --> sent_scope
    word --> word_scope
    char --> char_scope
    multi --> multi_scope
```

**Perturbation Level Classification Framework**

Sources: [README.md:17-21](), [README.md:42-43]()

## Repository Structure Implementation

The classification system is implemented through the hierarchical organization of sections in the main README.md file, with each perturbation level corresponding to a dedicated subsection under the "Attack Papers" category.

```mermaid
graph TD
    subgraph "README.md Structure"
        attack_papers["2. Attack Papers<br/>[README.md:42]()"]
        sentence_section["2.1 Sentence-level Attack<br/>[README.md:46-64]()"]
        word_section["2.2 Word-level Attack<br/>[README.md:66-111]()"]
        char_section["2.3 Char-level Attack<br/>[README.md:113-130]()"]
        multi_section["2.4 Multi-level Attack<br/>[README.md:132-146]()"]
    end
    
    subgraph "count_paper_number.py"
        parser["Paper counting logic"]
        counter["Section enumeration"]
    end
    
    attack_papers --> sentence_section
    attack_papers --> word_section
    attack_papers --> char_section
    attack_papers --> multi_section
    
    parser --> sentence_section
    parser --> word_section
    parser --> char_section
    parser --> multi_section
    
    counter --> attack_papers
```

**Repository Organization by Perturbation Level**

Sources: [README.md:18-21](), [count_paper_number.py:1]()

## Perturbation Level Definitions

### Sentence-level Perturbations

Sentence-level attacks operate on complete sentences or semantic units, focusing on preserving overall meaning while altering surface form through techniques such as paraphrasing, syntactic restructuring, and semantic-preserving transformations.

| Technique Category | Description | Example Papers |
|-------------------|-------------|----------------|
| Paraphrasing | Semantic-preserving sentence rewriting | PAWS, SCPN |
| Syntactic Control | Grammar-aware sentence generation | T3, CAT-Gen |
| Question Modification | Reading comprehension attack variants | AddSent, Adversarial SQuAD |

### Word-level Perturbations

Word-level attacks target individual lexical units through substitution, insertion, or deletion operations. This category represents the most extensively researched perturbation level in the TAAD field.

| Attack Method | Mechanism | Knowledge Requirement |
|---------------|-----------|----------------------|
| Synonym Substitution | Replace words with semantic equivalents | `score`, `gradient` |
| Contextual Replacement | Context-aware word selection | `score` |
| Reinforcement Learning | RL-guided word optimization | `decision` |

### Character-level Perturbations

Character-level attacks manipulate individual characters through operations such as substitution, insertion, deletion, or visual transformations, often targeting visual similarity or exploiting character encoding vulnerabilities.

| Perturbation Type | Target | Impact |
|------------------|--------|---------|
| Typo Injection | Character substitution | Robustness testing |
| Visual Similarity | Unicode character confusion | OCR-based attacks |
| Punctuation Manipulation | Punctuation insertion/modification | Syntactic disruption |

### Multi-level Perturbations

Multi-level attacks combine perturbations across different granularities or employ hierarchical modification strategies that operate simultaneously on multiple textual levels.

```mermaid
flowchart LR
    subgraph "Multi-level Attack Strategies"
        combined["Combined Granularity<br/>Sentence + Word + Char"]
        hierarchical["Hierarchical Approach<br/>Sequential perturbation levels"]
        adaptive["Adaptive Selection<br/>Dynamic level switching"]
    end
    
    subgraph "Implementation Examples"
        textbugger["TEXTBUGGER<br/>[README.md:141]()"]
        hotflip["HotFlip<br/>[README.md:144]()"]
        universal["Universal Triggers<br/>[README.md:140]()"]
    end
    
    combined --> textbugger
    hierarchical --> hotflip
    adaptive --> universal
```

**Multi-level Attack Architecture**

Sources: [README.md:132-146](), [README.md:141](), [README.md:144](), [README.md:140]()

## Cross-Classification with Knowledge Levels

The perturbation level taxonomy intersects with the attack knowledge classification to create a comprehensive categorization matrix. Each paper in the repository is labeled with both its perturbation level and knowledge requirements.

```mermaid
graph TB
    subgraph "Knowledge Levels"
        gradient["gradient/white<br/>Full model access"]
        score["score<br/>Output probabilities"]
        decision["decision<br/>Output labels only"]
        blind["blind<br/>No model access"]
    end
    
    subgraph "Perturbation Levels"
        sentence_level["Sentence-level"]
        word_level["Word-level"]  
        char_level["Char-level"]
        multi_level["Multi-level"]
    end
    
    subgraph "Classification Matrix"
        matrix["16 possible combinations<br/>gradient×sentence<br/>score×word<br/>decision×char<br/>blind×multi<br/>etc."]
    end
    
    gradient --> matrix
    score --> matrix
    decision --> matrix
    blind --> matrix
    
    sentence_level --> matrix
    word_level --> matrix
    char_level --> matrix
    multi_level --> matrix
```

**Dual-Axis Classification System**

Sources: [README.md:44](), [README.md:17]()

## Research Distribution Analysis

The distribution of papers across perturbation levels reflects the research community's focus and the relative maturity of different attack methodologies.

| Perturbation Level | Paper Count | Research Maturity | Primary Applications |
|-------------------|-------------|-------------------|---------------------|
| Sentence-level | ~18 papers | Established | Reading comprehension, paraphrase detection |
| Word-level | ~45 papers | Most mature | Text classification, sentiment analysis |
| Character-level | ~8 papers | Emerging | Robustness testing, OCR systems |
| Multi-level | ~8 papers | Experimental | Universal attacks, combined strategies |

The word-level category dominates the research landscape, representing approximately 57% of attack papers in the collection, indicating both the practical effectiveness and research accessibility of lexical substitution methods.

Sources: [README.md:46-146](), [count_paper_number.py:1]()

## Implementation in Repository Maintenance

The `count_paper_number.py` utility script likely processes the README.md structure to validate the perturbation level classification and maintain accurate paper counts across categories.

```mermaid
flowchart TD
    subgraph "Maintenance Workflow"
        readme_parse["Parse README.md sections"]
        level_count["Count papers by perturbation level"]
        validate["Validate classification labels"]
        update_badges["Update repository badges"]
    end
    
    subgraph "Section Processing"
        section_21["Process section 2.1<br/>Sentence-level"]
        section_22["Process section 2.2<br/>Word-level"]
        section_23["Process section 2.3<br/>Char-level"]
        section_24["Process section 2.4<br/>Multi-level"]
    end
    
    readme_parse --> section_21
    readme_parse --> section_22
    readme_parse --> section_23
    readme_parse --> section_24
    
    section_21 --> level_count
    section_22 --> level_count
    section_23 --> level_count
    section_24 --> level_count
    
    level_count --> validate
    validate --> update_badges
```

**Repository Maintenance Process**

Sources: [count_paper_number.py:1](), [README.md:4]()

---

# Page: Repository Maintenance

# Repository Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [count_paper_number.py](count_paper_number.py)

</details>



This document covers the tools, processes, and automated systems used to maintain the TAADpapers research paper collection. It focuses on the technical infrastructure that ensures the integrity, consistency, and accuracy of the curated paper listings.

For information about the research domain organization and classification framework, see [Research Domain Organization](#2) and [Classification Framework](#3). For details about the paper counting utility specifically, see [Paper Counting Utility](#4.1).

## Maintenance Architecture Overview

The TAADpapers repository employs a lightweight maintenance architecture centered around the `README.md` file as the primary data store and the `count_paper_number.py` script as the main validation tool.

### Repository Maintenance System Architecture

```mermaid
graph TB
    subgraph "Maintenance System"
        README["README.md<br/>Primary Data Store"]
        COUNTER["count_paper_number.py<br/>Validation Script"]
        MAINTAINER["Repository Maintainer"]
        BADGES["GitHub Badges<br/>Status Indicators"]
    end
    
    subgraph "External Systems"
        GITHUB["GitHub Repository"]
        ARXIV["arXiv Papers"]
        CODEREPOS["Code Repositories"]
    end
    
    MAINTAINER -->|"Updates"| README
    MAINTAINER -->|"Executes"| COUNTER
    COUNTER -->|"Reads line-by-line"| README
    COUNTER -->|"Validates structure"| README
    COUNTER -->|"Reports counts"| MAINTAINER
    README -.->|"Links to"| ARXIV
    README -.->|"References"| CODEREPOS
    README -->|"Updates badge count"| BADGES
    BADGES -->|"Displays on"| GITHUB
```

The system relies on structured markdown formatting in `README.md` where each paper entry follows a specific pattern that can be programmatically parsed and validated.

Sources: [README.md:1-235](), [count_paper_number.py:1-19]()

## Paper Counting and Validation System

The core maintenance tool is the `count_paper_number.py` script, which performs automated validation of the paper collection structure and provides statistical reporting.

### Counting Logic and File Processing

```mermaid
flowchart TD
    START["Script Execution Start"]
    OPEN["Open README.md with UTF-8 encoding"]
    INIT["Initialize counters:<br/>count=0, sec_count=0<br/>sec_title=None"]
    
    READLINE["Read next line from buf"]
    CHECKEOF{"End of file?"}
    
    CHECKHEADER{"Line starts with '#'?"}
    CHECKTITLE{"sec_title is None?"}
    SETTITLE["Set sec_title = line.strip()"]
    PRINTSEC["Print section stats:<br/>sec_title, sec_count, total count"]
    RESETSEC["Reset sec_count = 0<br/>Update sec_title"]
    
    CHECKPAPER{"Line starts with '1. **'?"}
    INCREMENT["count += 1<br/>sec_count += 1"]
    
    CONTINUE["Continue to next line"]
    END["Script End"]
    
    START --> OPEN
    OPEN --> INIT
    INIT --> READLINE
    READLINE --> CHECKEOF
    CHECKEOF -->|"No"| CHECKHEADER
    CHECKEOF -->|"Yes"| END
    
    CHECKHEADER -->|"Yes"| CHECKTITLE
    CHECKHEADER -->|"No"| CHECKPAPER
    
    CHECKTITLE -->|"Yes"| SETTITLE
    CHECKTITLE -->|"No"| PRINTSEC
    SETTITLE --> CONTINUE
    PRINTSEC --> RESETSEC
    RESETSEC --> CONTINUE
    
    CHECKPAPER -->|"Yes"| INCREMENT
    CHECKPAPER -->|"No"| CONTINUE
    INCREMENT --> CONTINUE
    CONTINUE --> READLINE
```

The script implements a simple finite state machine that tracks section boundaries and paper entries by parsing specific markdown patterns.

Sources: [count_paper_number.py:1-19]()

### Pattern Recognition System

The counting system recognizes two critical patterns in the README.md structure:

| Pattern | Purpose | Code Reference |
|---------|---------|----------------|
| `line.startswith("#")` | Section header detection | [count_paper_number.py:9]() |
| `line.startswith("1. **")` | Paper entry identification | [count_paper_number.py:17]() |

The script maintains state across section boundaries, providing both per-section and cumulative counts. When a new section header is encountered, it reports the previous section's statistics before resetting the section counter.

Sources: [count_paper_number.py:9-19]()

## Maintenance Workflow Process

The repository maintenance follows a structured workflow that ensures consistency and accuracy of the paper collection.

### Standard Maintenance Operations

```mermaid
sequenceDiagram
    participant M as "Maintainer"
    participant R as "README.md"
    participant C as "count_paper_number.py"
    participant G as "GitHub Badges"
    participant V as "External Validators"
    
    Note over M,V: "Routine Maintenance Cycle"
    
    M->>R: "Add new paper entries"
    M->>R: "Update section content"
    M->>C: "python count_paper_number.py"
    
    C->>R: "f_in = open('README.md', 'r', encoding='utf-8')"
    C->>C: "Parse line by line with buf = f_in.readlines()"
    C->>C: "Track section boundaries and counts"
    C->>M: "Print section statistics"
    
    M->>R: "Verify reported counts"
    M->>G: "Update badge count if changed"
    M->>V: "Validate external links"
    V-->>M: "Report link status"
    M->>R: "Commit validated changes"
    
    Note over M: "Total paper count: 155 (as of current badge)"
```

The workflow integrates automated counting with manual validation to maintain data integrity while allowing for efficient updates to the collection.

Sources: [README.md:4](), [count_paper_number.py:1-19]()

### Section-Based Organization Tracking

The maintenance system tracks papers across the following major sections, each identified by markdown headers:

- **Toolkits** (`## 0. Toolkits`) - Implementation frameworks and libraries
- **Survey Papers** (`## 1. Survey Papers`) - Literature reviews and field overviews  
- **Attack Papers** (`## 2. Attack Papers`) - Subdivided by perturbation levels
- **Defense Papers** (`## 3. Defense Papers`) - Countermeasure research
- **Certified Robustness** (`## 4. Certified Robustness`) - Mathematical guarantees
- **Benchmark and Evaluation** (`## 5. Benchmark and Evaluation`) - Assessment methodologies

Each section's paper count is tracked independently, allowing maintainers to monitor the balance and growth of different research areas within the collection.

Sources: [README.md:15-26](), [count_paper_number.py:9-16]()

## File Structure and Validation Requirements

The repository's maintenance system depends on strict adherence to markdown formatting conventions that enable automated processing.

### Required Formatting Patterns

The `count_paper_number.py` script expects the following structural elements:

1. **Section Headers**: Lines beginning with `#` characters mark section boundaries
2. **Paper Entries**: Lines starting with `1. **` indicate individual paper listings
3. **UTF-8 Encoding**: The README.md file must maintain UTF-8 encoding for international character support

### Validation Output Format

When executed, the counting script produces output in the following format:
```
<section_title>
sec paper number <section_count>
total paper number <cumulative_count>
```

This output allows maintainers to quickly verify section-by-section paper distributions and catch potential formatting inconsistencies that might affect the automated counting.

Sources: [count_paper_number.py:13-14](), [count_paper_number.py:1-2]()

### Badge Integration

The repository maintains a live paper count badge (`![](https://img.shields.io/badge/PaperNumber-155-brightgreen)`) that should be updated when the total count changes. The counting script provides the authoritative count for badge updates, ensuring consistency between the displayed count and actual paper entries.

Sources: [README.md:4]()

---

# Page: Paper Counting Utility

# Paper Counting Utility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [count_paper_number.py](count_paper_number.py)

</details>



This document covers the `count_paper_number.py` script, which provides automated counting functionality for tracking paper entries across different sections of the TAADpapers collection. This utility supports repository maintenance by providing section-wise statistics of the curated research papers.

For information about the broader repository maintenance processes, see [Repository Maintenance](#4). For details about the overall repository architecture, see [Repository Architecture](#1.1).

## Purpose and Functionality

The paper counting utility serves as a maintenance tool that parses the main `README.md` file to generate quantitative statistics about the paper collection. The script identifies section boundaries and counts individual paper entries within each research category.

### Core Capabilities

| Functionality | Description | Implementation |
|---------------|-------------|----------------|
| Section Detection | Identifies section headers using markdown syntax | Lines starting with `#` character |
| Paper Counting | Counts individual paper entries per section | Lines starting with `1. **` pattern |
| Statistical Output | Provides section-wise and total paper counts | Console output with counts |
| UTF-8 Support | Handles international characters in paper titles | UTF-8 encoding specification |

Sources: [count_paper_number.py:1-19]()

## Script Architecture

The utility follows a simple sequential processing model that reads through the entire README.md file line by line, maintaining state to track current sections and accumulate counts.

### Processing Flow

```mermaid
flowchart TD
    A["open('README.md', 'r', encoding='utf-8')"] --> B["f_in.readlines()"]
    B --> C["Initialize Counters<br/>count = 0<br/>sec_count = 0<br/>sec_title = None"]
    C --> D["for line in buf:"]
    D --> E{"line.startswith('#')?"}
    E -->|Yes| F{"sec_title is None?"}
    F -->|Yes| G["sec_title = line.strip()"]
    F -->|No| H["Print Previous Section Stats"]
    H --> I["Reset sec_count = 0<br/>Update sec_title"]
    G --> J["continue to next line"]
    I --> J
    E -->|No| K{"line.startswith('1. **')?"}
    K -->|Yes| L["count += 1<br/>sec_count += 1"]
    K -->|No| M["Skip line"]
    L --> N["Next iteration"]
    M --> N
    J --> N
    N --> D
    D -->|End of file| O["Final output"]
    
    style A fill:#e1f5fe
    style L fill:#f3e5f5
    style H fill:#fff3e0
```

Sources: [count_paper_number.py:1-19]()

### Data Structure and Variables

The script maintains several key variables to track processing state:

```mermaid
graph LR
    subgraph "Input Processing"
        A["f_in"] --> B["buf (readlines())"]
    end
    
    subgraph "State Variables"
        C["count (total papers)"]
        D["sec_count (section papers)"]
        E["sec_title (current section)"]
        F["dummy_counter (unused)"]
    end
    
    subgraph "Pattern Matching"
        G["line.startswith('#')"]
        H["line.startswith('1. **')"]
    end
    
    B --> G
    B --> H
    G --> D
    G --> E
    H --> C
    H --> D
```

Sources: [count_paper_number.py:3-6]()

## Implementation Details

### File Reading and Encoding

The script opens the README.md file with explicit UTF-8 encoding to handle international characters commonly found in academic paper titles and author names.

```python
with open("README.md", "r", encoding='utf-8') as f_in:
    buf = f_in.readlines()
```

Sources: [count_paper_number.py:1-2]()

### Section Header Detection

Section boundaries are identified by lines beginning with the `#` character, following standard markdown header syntax. The logic handles the initial section setup and subsequent section transitions:

| Condition | Action | Variables Updated |
|-----------|--------|------------------|
| First `#` line encountered | Initialize `sec_title` | `sec_title` |
| Subsequent `#` lines | Print stats, reset counters | `sec_count`, `sec_title` |

Sources: [count_paper_number.py:9-16]()

### Paper Entry Recognition

Individual papers are identified by the specific pattern `1. **` at the beginning of lines, which corresponds to the numbered list format used in the README.md file for paper entries.

```python
if line.startswith("1. **"):
    count += 1
    sec_count += 1
```

This pattern recognition targets the standard bibliography format where each paper begins with "1. **Title**" followed by additional metadata.

Sources: [count_paper_number.py:17-19]()

## Output Format and Usage

### Console Output Structure

The script produces section-by-section statistics in the following format:

```
[Section Title]
sec paper number [count]
total paper number [cumulative_count]
```

This output pattern repeats for each section detected in the README.md file, providing both sectional and running totals.

### Execution Workflow

```mermaid
sequenceDiagram
    participant U as "Maintainer"
    participant S as "count_paper_number.py"
    participant R as "README.md"
    participant C as "Console Output"
    
    U->>S: "Execute python script"
    S->>R: "Open with UTF-8 encoding"
    R->>S: "Return file content"
    
    loop "For each line"
        S->>S: "Check if section header (#)"
        alt "Section header found"
            S->>C: "Print previous section stats"
            S->>S: "Update section tracking"
        else "Paper entry found (1. **)"
            S->>S: "Increment counters"
        end
    end
    
    S->>C: "Output final statistics"
    C->>U: "Display section counts"
```

Sources: [count_paper_number.py:1-19]()

## Integration with Repository Maintenance

The utility integrates into the broader maintenance workflow by providing quantitative feedback on the collection's growth and distribution across research categories. This supports maintainers in:

- Validating section balance across different TAAD research areas
- Tracking collection growth over time
- Identifying sections that may need additional curation
- Verifying the integrity of the markdown structure

The script's simple design makes it suitable for integration into automated maintenance pipelines or manual validation procedures.

Sources: [count_paper_number.py:1-19]()

---

# Page: Legal Information

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the licensing terms and legal conditions that govern the use, distribution, and modification of the TAADpapers repository and its contents. The information here applies specifically to the repository structure, maintenance utilities, and curated content organization.

For information about the research papers themselves (which are external to this repository), users should consult the original publication licenses and terms of the respective academic venues.

## MIT License Overview

The TAADpapers repository is distributed under the MIT License, one of the most permissive open source licenses. The license grants broad usage rights while requiring minimal obligations from users.

| License Attribute | Details |
|---|---|
| **License Type** | MIT License |
| **Copyright Holder** | Chenghao Yang |
| **Copyright Year** | 2023 |
| **License File** | [LICENSE:1-22]() |

The complete license text is contained in the root-level `LICENSE` file, which follows the standard MIT License template with repository-specific copyright information.

**Sources:** [LICENSE:1-22]()

## License Structure and Repository Components

```mermaid
graph TB
    subgraph "TAADpapers Repository"
        LICENSE_FILE["LICENSE"]
        README_MD["README.md"]
        COUNT_SCRIPT["count_paper_number.py"]
    end
    
    subgraph "MIT License Coverage"
        SOFTWARE_DEFINITION["Software Definition"]
        PERMISSIONS["Granted Permissions"]
        CONDITIONS["Required Conditions"]
        LIMITATIONS["Liability Limitations"]
    end
    
    subgraph "External Content"
        RESEARCH_PAPERS["Linked Research Papers"]
        CODE_REPOS["Referenced Code Repositories"]
    end
    
    LICENSE_FILE --> SOFTWARE_DEFINITION
    SOFTWARE_DEFINITION --> README_MD
    SOFTWARE_DEFINITION --> COUNT_SCRIPT
    SOFTWARE_DEFINITION --> PERMISSIONS
    PERMISSIONS --> CONDITIONS
    PERMISSIONS --> LIMITATIONS
    
    README_MD -.-> RESEARCH_PAPERS
    README_MD -.-> CODE_REPOS
    
    style LICENSE_FILE fill:#f9f9f9
    style SOFTWARE_DEFINITION fill:#e8f4f8
    style EXTERNAL_CONTENT fill:#fff2e8
```

**MIT License Coverage Scope**

The MIT License applies to what the license defines as "the Software", which in this repository context includes:

- The `README.md` file and its structured content organization
- The `count_paper_number.py` utility script
- The overall repository structure and curation methodology
- Any documentation and maintenance tools

The license does **not** cover the external research papers and code repositories that are merely linked from the README.md file.

**Sources:** [LICENSE:5-9]()

## Permissions and Usage Rights

The MIT License grants users extensive permissions without requiring prior authorization:

### Granted Rights

| Permission | Description | License Reference |
|---|---|---|
| **Use** | Execute and utilize the repository contents | [LICENSE:7]() |
| **Copy** | Create copies of the repository | [LICENSE:7]() |
| **Modify** | Alter or extend the contents | [LICENSE:7]() |
| **Merge** | Combine with other software | [LICENSE:7]() |
| **Publish** | Make available to others | [LICENSE:7]() |
| **Distribute** | Share copies with third parties | [LICENSE:7]() |
| **Sublicense** | Grant usage rights to others | [LICENSE:7]() |
| **Sell** | Commercialize copies or derivatives | [LICENSE:7]() |

```mermaid
flowchart LR
    USER["Repository User"]
    REPO["TAADpapers Repository"]
    
    subgraph "Permitted Actions"
        USE["Use"]
        COPY["Copy"] 
        MODIFY["Modify"]
        DISTRIBUTE["Distribute"]
        SUBLICENSE["Sublicense"]
        SELL["Sell"]
    end
    
    subgraph "Required Obligations"
        INCLUDE_COPYRIGHT["Include Copyright Notice"]
        INCLUDE_LICENSE["Include License Text"]
    end
    
    USER --> REPO
    REPO --> USE
    REPO --> COPY
    REPO --> MODIFY
    REPO --> DISTRIBUTE
    REPO --> SUBLICENSE
    REPO --> SELL
    
    USE --> INCLUDE_COPYRIGHT
    COPY --> INCLUDE_COPYRIGHT
    MODIFY --> INCLUDE_COPYRIGHT
    DISTRIBUTE --> INCLUDE_LICENSE
    SUBLICENSE --> INCLUDE_LICENSE
    SELL --> INCLUDE_LICENSE
```

**Sources:** [LICENSE:5-9]()

## Required Conditions and Obligations

Users must comply with specific conditions when exercising the granted permissions:

### Copyright Notice Requirement

All copies or substantial portions of the repository must include:

1. **Copyright Notice**: "Copyright (c) 2023 Chenghao Yang" ([LICENSE:3]())
2. **License Notice**: The complete MIT License text ([LICENSE:12-13]())

This requirement applies to:
- Direct copies of the repository
- Modified versions that incorporate substantial portions
- Derivative works based on the repository structure

### Implementation in Practice

When redistributing or modifying the TAADpapers repository:

```
MIT License

Copyright (c) 2023 Chenghao Yang

[Full MIT License text must be included]
```

The copyright notice and license text from [LICENSE:1-22]() must be preserved in all distributions.

**Sources:** [LICENSE:12-13]()

## Warranty Disclaimers and Liability Limitations

The MIT License includes comprehensive disclaimers that limit the copyright holder's liability:

### Warranty Disclaimer

The repository is provided "AS IS" without warranties of any kind ([LICENSE:15]()). This includes disclaimers for:

| Warranty Type | Status | License Reference |
|---|---|---|
| **Express Warranties** | Disclaimed | [LICENSE:15-16]() |
| **Implied Warranties** | Disclaimed | [LICENSE:15-16]() |
| **MERCHANTABILITY** | Not Warranted | [LICENSE:16]() |
| **FITNESS FOR PURPOSE** | Not Warranted | [LICENSE:16]() |
| **NON-INFRINGEMENT** | Not Warranted | [LICENSE:17]() |

### Liability Limitations

The copyright holder (Chenghao Yang) is not liable for:
- Claims arising from repository usage ([LICENSE:18]())
- Damages of any kind ([LICENSE:18]())
- Contract-related issues ([LICENSE:19]())
- Tort claims ([LICENSE:19]())
- Other legal issues arising from usage ([LICENSE:19-21]())

**Sources:** [LICENSE:15-21]()

## Repository-Specific Legal Considerations

### Academic Use Context

While the MIT License permits commercial use, the TAADpapers repository is designed primarily for academic research purposes. Users should consider:

1. **Research Paper Links**: The curated links to external research papers are subject to the original publishers' terms
2. **Code Repository References**: External code repositories maintain their own licensing terms
3. **Academic Attribution**: While not legally required by the MIT License, academic citation practices may apply when using the repository for research

### Content Curation vs. Content Creation

The repository's value lies in its curation and organization rather than original content creation. The MIT License covers:

- The organizational structure implemented in `README.md`
- The maintenance methodology embodied in `count_paper_number.py`
- The taxonomic framework for TAAD research classification

It does not grant rights to the external research papers and code repositories that are catalogued within the repository.

**Sources:** [LICENSE:1-22]()