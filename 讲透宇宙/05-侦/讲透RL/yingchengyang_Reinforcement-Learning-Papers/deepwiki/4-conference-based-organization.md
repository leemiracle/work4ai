<!-- source: DeepWiki mcp.deepwiki.com · repo yingchengyang/Reinforcement-Learning-Papers · page 4 Conference-Based Organization · fetched 2026-12-07 -->

# Conference-Based Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section documents the temporal organization of reinforcement learning research papers by major machine learning conferences within the repository. The conference-based organization provides a chronological view of recent RL research developments, complementing the thematic categorization covered in [Reinforcement Learning Categories](#3).

## Purpose and Scope

The conference-based organization serves as a temporal research tracking system that captures cutting-edge reinforcement learning papers from premier machine learning venues. This organizational approach enables researchers to:

- Track the evolution of RL research across time periods
- Identify emerging research trends at specific conferences
- Access recent papers that may not yet be integrated into thematic categories
- Understand the publication landscape of top-tier RL research

The system currently tracks papers from three major conferences: ICLR (International Conference on Learning Representations), ICML (International Conference on Machine Learning), and NeurIPS (Conference on Neural Information Processing Systems) spanning from 2022 to 2025.

## Conference Coverage and Structure

### Temporal Conference Organization

```mermaid
graph TD
    A["Conference-Based Organization"] --> B["ICLR Coverage"]
    A --> C["ICML Coverage"]
    A --> D["NeurIPS Coverage"]
    
    B --> B1["ICLR22"]
    B --> B2["ICLR23"]
    B --> B3["ICLR24"]
    B --> B4["ICLR25"]
    
    C --> C1["ICML22"]
    C --> C2["ICML23"]
    C --> C3["ICML24"]
    
    D --> D1["NeurIPS22"]
    D --> D2["NeurIPS23"]
    D --> D3["NeurIPS24"]
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style C fill:#e8f5e8
    style D fill:#fff8e1
```

**Sources: [README.md:569-1382]()**

### Paper Classification by Presentation Type

Each conference section organizes papers according to their presentation format, reflecting the peer review quality and significance:

```mermaid
graph LR
    A["Conference Paper"] --> B["Oral Presentation"]
    A --> C["Spotlight Presentation"]  
    A --> D["Poster Presentation"]
    
    B --> B1["Highest Acceptance Bar<br/>~1-3% acceptance"]
    C --> C1["High Quality<br/>~5-10% acceptance"]
    D --> D1["Standard Acceptance<br/>~15-25% acceptance"]
    
    style B fill:#ffebee
    style C fill:#f3e5f5
    style D fill:#e8f5e8
```

**Sources: [README.md:571-572](), [README.md:614-615](), [README.md:693-694]()**

## Implementation Structure

### Conference Section Organization

The conference sections follow a consistent markdown table structure:

```mermaid
graph TD
    A["Conference Section Header"] --> B["Paper Table"]
    
    B --> C["Paper Title Column"]
    B --> D["Type Column"]
    
    C --> C1["[Paper Title](URL)"]
    C --> C2["Method Name if applicable"]
    
    D --> D1["oral"]
    D --> D2["spotlight"]
    D --> D3["poster"]
    
    style A fill:#e1f5fe
    style B fill:#fff3e0
```

**Sources: [README.md:571](), [README.md:614](), [README.md:779]()**

### Metadata Extraction Pattern

Each conference entry contains structured information:

| Field | Description | Example Location |
|-------|-------------|------------------|
| Paper Title | Full paper title with link | [README.md:573]() |
| Method Name | Algorithm/approach name | [README.md:574]() |
| Presentation Type | oral/spotlight/poster | [README.md:571]() |
| Conference Year | Temporal identifier | [README.md:569]() |

## Cross-Reference Integration

### Bidirectional Linking System

```mermaid
graph LR
    A["Thematic Categories"] --> B["Cross-Reference Links"]
    B --> C["Conference Sections"]
    
    A1["Model-Free Online RL"] -.-> C1["ICLR23 Papers"]
    A2["Meta RL"] -.-> C2["ICML22 Papers"]
    A3["Offline RL"] -.-> C3["NeurIPS23 Papers"]
    
    C1 --> D1["Temporal Context"]
    C2 --> D2["Publication Venue"]
    C3 --> D3["Peer Review Quality"]
    
    style A fill:#e8f5e8
    style C fill:#f3e5f5
    style D1 fill:#fff3e0
    style D2 fill:#fff3e0
    style D3 fill:#fff3e0
```

**Sources: [README.md:12-44](), [README.md:569-1382]()**

### Recent Research Tracking

The conference-based organization serves as a staging area for newly published research:

```mermaid
graph TD
    A["New Conference Papers"] --> B["Conference Section Entry"]
    B --> C["Quality Assessment"]
    C --> D["Integration Decision"]
    
    D --> E["Add to Thematic Category"]
    D --> F["Remain Conference-Only"]
    
    E --> G["Cross-Reference Maintenance"]
    F --> H["Future Integration Candidate"]
    
    style A fill:#e1f5fe
    style B fill:#f3e5f5
    style E fill:#e8f5e8
    style F fill:#fff8e1
```

**Sources: [README.md:8](), [README.md:569]() onwards**

## Conference-Specific Patterns

### Paper Volume Distribution

The repository demonstrates varying coverage across conferences:

| Conference | Years Covered | Typical Section Size | Paper Types |
|------------|---------------|---------------------|-------------|
| ICLR | 2022-2025 | 40-80 papers | oral, spotlight, poster |
| ICML | 2022-2024 | 60-100 papers | oral, poster |
| NeurIPS | 2022-2024 | 80-120 papers | oral, spotlight, poster |

**Sources: [README.md:569-611](), [README.md:612-690](), [README.md:691-776]()**

### Emerging Research Areas

Conference sections capture cutting-edge topics before they establish dedicated thematic categories:

- **Transformer-based RL**: [README.md:544-556]() and conference entries
- **Diffusion Models in RL**: [README.md:390-401]() with recent conference papers
- **LLM Integration**: Recent conference sections showing increased coverage

**Sources: [README.md:544](), [README.md:390](), [README.md:997-1162]()**

## Maintenance and Curation Process

### Update Workflow

```mermaid
graph TD
    A["Conference Proceedings Release"] --> B["Paper Selection Process"]
    B --> C["Quality Filtering"]
    C --> D["RL Relevance Assessment"]
    D --> E["Conference Section Update"]
    
    E --> F["Markdown Table Entry"]
    F --> G["Link Verification"]
    G --> H["Cross-Reference Check"]
    
    style A fill:#e1f5fe
    style E fill:#f3e5f5
    style H fill:#e8f5e8
```

**Sources: [README.md:6](), [README.md:569]()**

The conference-based organization provides a systematic approach to tracking the temporal evolution of reinforcement learning research, ensuring that recent developments are accessible while maintaining integration with the broader thematic taxonomy.

---

