<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-model-based-RL · page 3 Paper Collection System · fetched 2026-12-07 -->

# Paper Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how research papers are systematically organized, formatted, and maintained within the awesome-model-based-RL repository. The paper collection system serves as the primary content management mechanism for MBRL research papers, providing structured access to publications from major conferences and maintaining consistent formatting standards.

For information about the conceptual categorization of MBRL algorithms, see [MBRL Taxonomy](#2). For details about external resources and tutorials, see [External Resources](#4).

## Paper Organization Architecture

The paper collection system employs a hierarchical structure that organizes research papers primarily by publication venue and chronologically by year. The system maintains both classic foundational papers and recent conference publications.

### Overall Collection Structure

```mermaid
graph TD
    Papers["Papers Section"] --> Classic["Classic Model-Based RL Papers"]
    Papers --> Recent["Recent Conference Papers"]
    
    Recent --> TMLR25["TMLR 2025"]
    Recent --> ICLR25["ICLR 2025"] 
    Recent --> NeurIPS24["NeurIPS 2024"]
    Recent --> ICML24["ICML 2024"]
    Recent --> ICLR24["ICLR 2024"]
    Recent --> NeurIPS23["NeurIPS 2023"]
    Recent --> ICML23["ICML 2023"]
    Recent --> ICLR23["ICLR 2023"]
    Recent --> NeurIPS22["NeurIPS 2022"]
    Recent --> ICML22["ICML 2022"]
    Recent --> ICLR22["ICLR 2022"]
    Recent --> NeurIPS21["NeurIPS 2021"]
    Recent --> ICLR21["ICLR 2021"]
    Recent --> ICML21["ICML 2021"]
    Recent --> Other["Other Venues"]
    
    Classic --> FoundationalPapers["Foundational MBRL Papers"]
    
    UpdateLog["Update Log"] --> Recent
```

Sources: [README.md:40-60](), [README.md:93-103]()

### Paper Entry Format System

Each paper entry follows a standardized format to ensure consistency and maximize information density. The format includes metadata fields for comprehensive paper characterization.

```mermaid
graph LR
    Entry["Paper Entry"] --> Title["Title + Link"]
    Entry --> Authors["Author List"]  
    Entry --> Key["Key Insights"]
    Entry --> Review["OpenReview Scores"]
    Entry --> ExpEnv["Experiment Environments"]
    
    Title --> PaperLink["External Paper URL"]
    Authors --> AuthorNames["Comma-separated Names"]
    Key --> Problems["Key Problems"]
    Key --> Insights["Key Insights"]
    Review --> Scores["Numerical Scores"]
    ExpEnv --> Environments["Environment Names + Links"]
```

The standardized format specification defines the following structure:

- Title with paper link
- Author list (comma-separated)
- Key problems and insights
- OpenReview scores (optional)
- Experimental environments with links

Sources: [README.md:95-102]()

## Conference-Based Organization

The system organizes papers chronologically by major ML/RL conferences, with each conference section containing papers from that specific venue and year.

### Conference Section Structure

```mermaid
graph TD
    ConferenceSection["Conference Section"] --> Details["<details> Collapsible"]
    Details --> Summary["<summary> Toggle"]
    Details --> PaperList["Paper Entry List"]
    
    PaperList --> Entry1["Paper Entry 1"]
    PaperList --> Entry2["Paper Entry 2"]
    PaperList --> EntryN["Paper Entry N"]
    
    Entry1 --> Format["Standardized Format"]
    Format --> TitleLink["- [title](link)"]
    Format --> AuthorLine["  - author1, author2, author3"]
    Format --> KeyLine["  - Key: insights"]
    Format --> ReviewLine["  - OpenReview: scores"]
    Format --> EnvLine["  - ExpEnv: environments"]
```

Each conference section uses HTML `<details>` and `<summary>` tags for collapsible content organization, allowing users to focus on specific conference years.

Sources: [README.md:182-192](), [README.md:194-289](), [README.md:291-376]()

## Paper Entry Format Specification

The paper entry format provides a structured template for consistent paper representation across all conference sections.

### Entry Format Components

```mermaid
graph LR
    FormatSpec["Paper Format Specification"] --> TitleFormat["Title Format"]
    FormatSpec --> AuthorFormat["Author Format"] 
    FormatSpec --> KeyFormat["Key Format"]
    FormatSpec --> ReviewFormat["OpenReview Format"]
    FormatSpec --> EnvFormat["ExpEnv Format"]
    
    TitleFormat --> TitleSyntax["- [title](paper link) [links]"]
    AuthorFormat --> AuthorSyntax["  - author1, author2, and author3"]
    KeyFormat --> KeySyntax["  - Key: key problems and insights"]
    ReviewFormat --> ReviewSyntax["  - OpenReview: optional"]
    EnvFormat --> EnvSyntax["  - ExpEnv: experiment environments"]
```

The format specification ensures that each paper entry contains:

1. **Title Line**: Markdown link to paper with optional additional links
2. **Author Line**: Indented author list with consistent formatting
3. **Key Line**: Summary of key problems and insights
4. **OpenReview Line**: Optional review scores for applicable venues
5. **ExpEnv Line**: Experimental environments with links where available

Sources: [README.md:95-102]()

## Classic Papers Collection

The classic papers section maintains foundational MBRL research that established key concepts and approaches in the field.

### Classic Papers Organization

```mermaid
graph TD
    ClassicSection["Classic Model-Based RL Papers"] --> EarlyWork["Early Foundational Work"]
    ClassicSection --> CoreAlgorithms["Core Algorithm Papers"]
    ClassicSection --> KeyConcepts["Key Concept Papers"]
    
    EarlyWork --> Dyna["Dyna Architecture (1991)"]
    EarlyWork --> PILCO["PILCO (2011)"]
    
    CoreAlgorithms --> WorldModels["World Models (2018)"]
    CoreAlgorithms --> DreamerV1["Dreamer V1 (2019)"]
    CoreAlgorithms --> AlphaZero["AlphaZero (2020)"]
    
    KeyConcepts --> ValueExpansion["Value Expansion Methods"]
    KeyConcepts --> ModelEnsemble["Model Ensemble Approaches"]
    KeyConcepts --> PlanningMethods["Planning Methods"]
```

The classic papers section includes seminal works that defined major algorithmic families and theoretical foundations in MBRL.

Sources: [README.md:104-180]()

## Update Timeline System

The repository maintains a chronological update log that tracks additions and modifications to the paper collection.

### Update Log Structure

```mermaid
graph TD
    UpdateLog["Update Log"] --> RecentUpdates["Recent Updates"]
    UpdateLog --> HistoricalUpdates["Historical Updates"]
    
    RecentUpdates --> ICLR2025Update["[2025.02.06] ICLR 2025 update"]
    RecentUpdates --> NeurIPS2024Update["[2024.10.27] NeurIPS 2024 update"]
    RecentUpdates --> ICML2024Update["[2024.05.20] ICML 2024 update"]
    
    HistoricalUpdates --> ICLR2024Update["[2023.11.29] ICLR 2024 update"]
    HistoricalUpdates --> NeurIPS2023Update["[2023.09.29] NeurIPS 2023 update"]
    HistoricalUpdates --> InitialRelease["[2021.12.28] Initial release"]
    
    ICLR2025Update --> NewPapers["New paper list addition"]
    NeurIPS2024Update --> PaperUpdates["Paper collection updates"]
```

The update system provides transparency about when new papers are added and maintains a historical record of repository growth.

Sources: [README.md:10-32]()

## Integration with Repository Systems

The paper collection system integrates with other repository components to provide comprehensive MBRL research coverage.

### System Integration Points

```mermaid
graph TD
    PaperCollection["Paper Collection System"] --> Taxonomy["MBRL Taxonomy"]
    PaperCollection --> ExternalResources["External Resources"]
    PaperCollection --> Contributing["Contributing System"]
    
    Taxonomy --> AlgorithmCategories["Algorithm Categories"]
    Taxonomy --> ConceptualFramework["Conceptual Framework"]
    
    ExternalResources --> Tutorials["Tutorial Links"]
    ExternalResources --> Codebases["Code Repositories"]
    
    Contributing --> UpdateProcess["Update Process"]
    Contributing --> FormatGuidelines["Format Guidelines"]
    
    PaperCollection --> README["README.md Central Hub"]
    README --> TableOfContents["Table of Contents"]
    README --> NavigationLinks["Navigation Links"]
```

The paper collection serves as the primary content source while maintaining connections to taxonomical organization, external learning resources, and community contribution processes.

Sources: [README.md:35-61](), [README.md:1458-1461]()

---

