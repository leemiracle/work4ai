<!-- source: DeepWiki mcp.deepwiki.com · repo yingchengyang/Reinforcement-Learning-Papers · page 2 Repository Structure and Organization · fetched 2026-12-07 -->

# Repository Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the structural organization and taxonomic principles used in the Reinforcement Learning Papers repository. It covers the file hierarchy, content categorization system, and organizational methodologies that enable efficient navigation and discovery of RL research literature.

For information about specific RL research categories and methods, see [Reinforcement Learning Categories](#3). For guidance on using the repository effectively, see [Navigation and Usage Guide](#5).

## File Structure Overview

The repository follows a minimalist file organization approach, with the primary content centralized in a single comprehensive documentation file.

```mermaid
graph TD
    A["Repository Root"] --> B["README.md"]
    A --> C["LICENSE"]
    
    B --> D["Table of Contents"]
    B --> E["Research Categories"]
    B --> F["Conference Sections"]
    B --> G["Tutorial Resources"]
    
    E --> E1["Model-Free Online RL"]
    E --> E2["Model-Based Online RL"] 
    E --> E3["Offline RL"]
    E --> E4["Specialized Areas"]
    
    F --> F1["ICLR 2022-2025"]
    F --> F2["ICML 2022-2024"]
    F --> F3["NeurIPS 2022-2024"]
    
    style B fill:#f9f9f9
    style E fill:#e8f5e8
    style F fill:#fff3e0
```

**Core Files:**
- `README.md` - Primary knowledge repository containing all paper collections and metadata
- `LICENSE` - MIT license terms for repository usage

Sources: [README.md:1-44](), repository structure analysis

## Content Organization Principles

The repository employs a dual organizational strategy combining thematic categorization with temporal/conference-based grouping.

### Hierarchical Taxonomic Structure

```mermaid
graph TB
    A["RL Papers Collection"] --> B["Algorithmic Categories"]
    A --> C["Methodological Divisions"]
    A --> D["Temporal Organization"]
    
    B --> B1["Learning Paradigms"]
    B --> B2["Exploration Techniques"]
    B --> B3["Representation Methods"]
    
    B1 --> B1a["model-free-classic"]
    B1 --> B1b["model-based-classic"]
    B1 --> B1c["offline-current"]
    
    C --> C1["Meta-RL"]
    C --> C2["Adversarial-RL"]
    C --> C3["Genaralization-in-RL"]
    
    D --> D1["ICLR22"]
    D --> D2["ICML22"]
    D --> D3["NeurIPS22"]
    D --> D4["ICLR23-ICLR25"]
    
    style A fill:#e3f2fd
    style B fill:#f1f8e9
    style C fill:#fce4ec
    style D fill:#fff3e0
```

**HTML Anchor System:**
The repository uses HTML anchor tags for navigation between sections:
- `<a id='Model-Free-Online'></a>` for main category sections
- `<a id='model-free-classic'></a>` for subsection identification
- `<a id='ICLR22'></a>` for conference-based sections

Sources: [README.md:45-49](), [README.md:569-611]()

### Paper Metadata Structure

Each paper entry follows a standardized markdown table format with consistent column structures:

```mermaid
graph LR
    A["Paper Entry"] --> B["Title with PDF Link"]
    A --> C["Method Name"]
    A --> D["Conference/Venue"]
    A --> E["Technical Attributes"]
    A --> F["Description"]
    
    E --> E1["on/off policy"]
    E --> E2["Action Space"]
    E --> E3["Policy Type"]
    
    B --> G["External PDF Access"]
    C --> H["Algorithm Identifier"]
    D --> I["Publication Metadata"]
    
    style A fill:#f9f9f9
    style E fill:#e8f5e8
    style G fill:#ffebee
```

**Standard Table Schema:**
```
| Title | Method | Conference | on/off policy | Action Space | Policy | Description |
```

**Alternative Schema for Specialized Sections:**
```
| Title | Method | Conference | Description |
```

Sources: [README.md:52-68](), [README.md:372-386]()

## Primary Research Categories

The repository organizes RL research into distinct algorithmic and methodological categories, each with specific organizational patterns.

### Model-Free Online RL Categories

```mermaid
graph TD
    A["Model-Free-Online"] --> B["model-free-classic"]
    A --> C["exploration"]
    A --> D["Representation-RL"]
    A --> E["Unsupervised-RL"]
    A --> F["current"]
    
    B --> B1["DQN, PPO, SAC methods"]
    C --> C1["ICM, LBS, AIRS techniques"]
    D --> D1["CURL, DBC, VIP approaches"]
    E --> E1["DIAYN, DADS, CIC methods"]
    F --> F1["Recent advances and improvements"]
    
    style A fill:#e1f5fe
    style B fill:#f1f8e9
    style C fill:#fff3e0
    style D fill:#fce4ec
    style E fill:#e8f5e8
```

Sources: [README.md:45-264]()

### Model-Based RL Organization

```mermaid
graph TD
    A["Model-Based-Online"] --> B["model-based-classic"]
    A --> C["dreamer"]
    A --> D["model-based-code"]
    
    B --> B1["VAML, ME-TRPO, PETS"]
    C --> C1["World Models, PlaNet, Dreamer series"]
    D --> D1["MBRL-Lib repository links"]
    
    style A fill:#e1f5fe
    style B fill:#f1f8e9
    style C fill:#fff3e0
    style D fill:#ffebee
```

Sources: [README.md:265-363]()

## Conference-Based Temporal Organization

The repository maintains chronological tracking of recent research through dedicated conference sections.

### Conference Section Structure

```mermaid
graph TB
    A["Conference Organization"] --> B["Major ML Conferences"]
    A --> C["Paper Classification"]
    A --> D["Quality Indicators"]
    
    B --> B1["ICLR 2022-2025"]
    B --> B2["ICML 2022-2024"] 
    B --> B3["NeurIPS 2022-2024"]
    
    C --> C1["oral"]
    C --> C2["spotlight"]
    C --> C3["poster"]
    
    D --> D1["Outstanding Paper"]
    D --> D2["Best Paper"]
    D --> D3["Acceptance Type"]
    
    style A fill:#e3f2fd
    style B fill:#f1f8e9
    style C fill:#fce4ec
    style D fill:#fff8e1
```

**Conference Table Format:**
```
| Paper | Type |
| ---- | ---- |
| [Paper Title](link) | oral/spotlight/poster |
```

Sources: [README.md:569-1326]()

## External Resource Integration

The repository integrates with external academic and code resources through systematic linking patterns.

### Link Categories and Patterns

```mermaid
graph LR
    A["External Integration"] --> B["PDF Links"]
    A --> C["Code Repositories"]
    A --> D["Tutorial Resources"]
    A --> E["Conference Websites"]
    
    B --> B1["arXiv URLs"]
    B --> B2["Proceedings Links"]
    B --> B3["Alternative PDF Sources"]
    
    C --> C1["GitHub Repositories"]
    C --> C2["Implementation Links"]
    C --> C3["MBRL-Lib Framework"]
    
    D --> D1["Course Materials"]
    D --> D2["Textbook Resources"]
    D --> D3["Video Lectures"]
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff3e0
```

**CodeBase Section Example:**
- MBRL-Lib repository linking multiple algorithms (MBPO, PETS, PlaNet)
- Standardized format: `| Title | Conference | Methods | Github |`

Sources: [README.md:357-363](), [README.md:558-568]()

## Navigation and Cross-Reference System

The repository employs multiple navigation mechanisms to facilitate content discovery and cross-referencing.

### Table of Contents Structure

```mermaid
graph TD
    A["Contents Section"] --> B["Main Categories"]
    A --> C["Subsection Links"]
    A --> D["Conference Sections"]
    
    B --> B1["Model Free Online"]
    B --> B2["Model Based Online"]
    B --> B3["Offline RL"]
    B --> B4["Specialized Areas"]
    
    C --> C1["Classic Methods"]
    C --> C2["Current Methods"]
    C --> C3["Exploration Techniques"]
    
    D --> D1["Recent Conferences"]
    D --> D2["Historical Sections"]
    
    style A fill:#e3f2fd
    style B fill:#f1f8e9
    style C fill:#fce4ec
    style D fill:#fff3e0
```

**Anchor Link Patterns:**
- Section headers: `## Model Free (Online) RL`
- Anchor tags: `<a id='Model-Free-Online'></a>`
- TOC references: `* [Model Free (Online) RL](#Model-Free-Online)`

Sources: [README.md:12-44]()

## Data Quality and Curation Principles

The repository maintains high standards for paper selection and metadata accuracy through systematic curation practices.

### Quality Criteria and Selection

```mermaid
graph TB
    A["Curation Process"] --> B["Paper Selection"]
    A --> C["Metadata Standards"]
    A --> D["Link Maintenance"]
    
    B --> B1["Research Impact"]
    B --> B2["Methodological Innovation"]
    B --> B3["Conference Quality"]
    
    C --> C1["Consistent Formatting"]
    C --> C2["Complete Information"]
    C --> C3["Accurate Categorization"]
    
    D --> D1["PDF Accessibility"]
    D --> D2["Alternative Links"]
    D --> D3["Repository Updates"]
    
    style A fill:#e1f5fe
    style B fill:#f1f8e9
    style C fill:#fce4ec
    style D fill:#e8f5e8
```

**Selection Statement:**
The repository explicitly states: "Since there are tens of thousands of new papers on reinforcement learning at each conference every year, we are only able to list those we read and consider as insightful."

Sources: [README.md:4-8]()

This organizational structure creates a comprehensive knowledge management system that balances systematic categorization with temporal tracking, enabling researchers to efficiently navigate the complex landscape of reinforcement learning literature through both thematic and chronological approaches.

---

