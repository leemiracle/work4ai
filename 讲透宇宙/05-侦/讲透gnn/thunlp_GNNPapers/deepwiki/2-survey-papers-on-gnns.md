<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/GNNPapers · page 2 Survey Papers on GNNs · fetched 2026-11-19 -->

# Survey Papers on GNNs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a comprehensive overview of important survey papers in the field of Graph Neural Networks (GNNs). Survey papers serve as critical entry points for understanding the landscape of GNN research, methodologies, and applications. They synthesize and summarize large bodies of work, providing valuable context and organization to this rapidly evolving field.

For information about specific GNN model architectures, please see [GNN Models](#3), and for applications of GNNs across different domains, refer to [GNN Applications](#4).

Sources: [README.md:62-125]()

## Evolution of GNN Survey Literature

The field of Graph Neural Networks has seen significant development since the early foundational models in 2009, with survey papers reflecting this progression. Early surveys focused on theoretical foundations and basic models, while more recent papers address specialized topics such as explainability, dynamic networks, and adversarial attacks.

```mermaid
timeline
    title Evolution of GNN Survey Literature
    2009 : Early Foundations
         : "The Graph Neural Network Model" (Scarselli et al.)
         : "Computational Capabilities of Graph Neural Networks" (Scarselli et al.)
    2017 : Geometric Foundations
         : "Geometric Deep Learning: Going beyond Euclidean data" (Bronstein et al.)
         : "Neural Message Passing for Quantum Chemistry" (Gilmer et al.)
    2018 : Specialized Directions
         : "Deep Learning on Graphs: A Survey" (Zhang et al.)
         : "Relational Inductive Biases, Deep Learning, and Graph Networks" (Battaglia et al.)
         : "Adversarial Attack and Defense on Graph Data: A Survey" (Sun et al.)
    2019 : Comprehensive Reviews
         : "A Comprehensive Survey on Graph Neural Networks" (Wu et al.)
    2020 : Specialized Topics
         : "Introduction to Graph Neural Networks" (Liu & Zhou)
         : "Graph Neural Networks: A Review of Methods and Applications" (Zhou et al.)
         : "Benchmarking Graph Neural Networks" (Dwivedi et al.)
         : "Bridging the Gap between Spatial and Spectral Domains" (Chen et al.)
         : "Foundations and modelling of dynamic networks" (Skarding et al.)
         : "Explainability in Graph Neural Networks: A Taxonomic Survey" (Yuan et al.)
    2022 : Advanced Topics
         : "Self-Supervised Learning of Graph Neural Networks" (Xie et al.)
```

Sources: [README.md:62-125]()

## Categories of GNN Survey Papers

GNN survey papers can be categorized based on their focus areas, providing different perspectives on the field. Understanding this categorization helps researchers and practitioners navigate to the most relevant resources for their needs.

```mermaid
graph TD
    SurveyPapers["GNN Survey Papers"]
    
    SurveyPapers --> General["General Overviews"]
    SurveyPapers --> Theoretical["Theoretical Foundations"]
    SurveyPapers --> Specialized["Specialized Topics"]
    SurveyPapers --> Applications["Applications & Domains"]
    SurveyPapers --> Benchmarking["Benchmarking & Evaluation"]
    
    General --> G1["Introduction to GNNs (Liu & Zhou, 2020)"]
    General --> G2["GNNs: Review of Methods and Applications (Zhou et al., 2020)"]
    General --> G3["Comprehensive Survey on GNNs (Wu et al., 2019)"]
    
    Theoretical --> T1["Computational Capabilities of GNNs (Scarselli et al., 2009)"]
    Theoretical --> T2["Relational Inductive Biases (Battaglia et al., 2018)"]
    Theoretical --> T3["Geometric Deep Learning (Bronstein et al., 2017)"]
    
    Specialized --> S1["Adversarial Attack and Defense (Sun et al., 2018)"]
    Specialized --> S2["Explainability in GNNs (Yuan et al., 2020)"]
    Specialized --> S3["Dynamic Networks (Skarding et al., 2020)"]
    Specialized --> S4["Self-Supervised Learning (Xie et al., 2022)"]
    
    Applications --> A1["Neural Message Passing for Quantum Chemistry (Gilmer et al., 2017)"]
    Applications --> A2["Non-local Neural Networks (Wang et al., 2018)"]
    
    Benchmarking --> B1["Benchmarking GNNs (Dwivedi et al., 2020)"]
```

Sources: [README.md:62-125]()

## Key Survey Papers and Their Contributions

The following table highlights significant survey papers in the GNN field and summarizes their core contributions:

| Paper Title | Authors | Year | Key Contributions |
|-------------|---------|------|------------------|
| Introduction to Graph Neural Networks | Liu & Zhou | 2020 | Textbook-style introduction providing fundamental concepts and systematic overview of GNNs |
| Graph Neural Networks: A Review of Methods and Applications | Zhou et al. | 2020 | Comprehensive review of GNN methods with detailed categorization of applications |
| A Comprehensive Survey on Graph Neural Networks | Wu et al. | 2019 | Structured overview of methods with emphasis on architectural advances |
| Adversarial Attack and Defense on Graph Data | Sun et al. | 2018 | First survey focusing on security aspects of GNNs |
| Deep Learning on Graphs | Zhang et al. | 2018 | Connects GNNs to the broader deep learning literature |
| Geometric Deep Learning | Bronstein et al. | 2017 | Theoretical foundations for learning on non-Euclidean domains |
| The Graph Neural Network Model | Scarselli et al. | 2009 | Original formulation and analysis of the GNN framework |
| Explainability in Graph Neural Networks | Yuan et al. | 2020 | Taxonomic survey of interpretability and explainability in GNNs |
| Benchmarking Graph Neural Networks | Dwivedi et al. | 2020 | Systematic performance comparison of GNN architectures |

Sources: [README.md:62-125]()

## Relationship Between Survey Papers and GNN Research Areas

Survey papers help contextualize different research areas in the GNN field. The following diagram illustrates how survey papers connect to specific research directions:

```mermaid
graph TD
    classDef surveyNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef researchNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    S1["General GNN Surveys"] :::surveyNode
    S2["Theoretical Surveys"] :::surveyNode
    S3["Specialized Topics Surveys"] :::surveyNode
    
    R1["Basic Models"] :::researchNode
    R2["Graph Types"] :::researchNode
    R3["Pooling Methods"] :::researchNode
    R4["Analysis"] :::researchNode
    R5["Efficiency"] :::researchNode
    R6["Explainability"] :::researchNode
    R7["Applications"] :::researchNode
    
    S1 --> R1
    S1 --> R2
    S1 --> R3
    S1 --> R7
    
    S2 --> R1
    S2 --> R4
    
    S3 --> R2
    S3 --> R4
    S3 --> R5
    S3 --> R6
    S3 --> R7
    
    subgraph "Survey Papers"
        S1
        S2
        S3
    end
    
    subgraph "Research Areas"
        R1
        R2
        R3
        R4
        R5
        R6
        R7
    end
```

Sources: [README.md:8-22](), [README.md:62-125]()

## Chronological Development of Core Concepts in GNN Surveys

The development of GNN survey literature reflects the evolution of key concepts in the field. Earlier papers focused on fundamental models and theoretical properties, while later surveys branch into specialized topics as the field matures.

```mermaid
flowchart TD
    subgraph "2009: Foundations"
        F1["GNN Model Definition (Scarselli et al.)"]
        F2["Computational Capabilities (Scarselli et al.)"]
    end
    
    subgraph "2017-2018: Theoretical Expansion"
        T1["Geometric Foundations (Bronstein et al.)"]
        T2["Message Passing Framework (Gilmer et al.)"]
        T3["Relational Inductive Biases (Battaglia et al.)"]
    end
    
    subgraph "2019-2020: Comprehensive Reviews"
        C1["Comprehensive Survey (Wu et al.)"]
        C2["Methods & Applications (Zhou et al.)"]
        C3["Introduction to GNNs (Liu & Zhou)"]
    end
    
    subgraph "2020-2022: Specialized Topics"
        S1["Dynamic Networks (Skarding et al.)"]
        S2["Explainability (Yuan et al.)"]
        S3["Benchmarking (Dwivedi et al.)"]
        S4["Self-Supervised Learning (Xie et al.)"]
    end
    
    F1 --> T1
    F1 --> T2
    F2 --> T3
    
    T1 --> C1
    T2 --> C1
    T3 --> C2
    
    C1 --> S1
    C1 --> S2
    C2 --> S3
    C3 --> S4
```

Sources: [README.md:62-125]()

## How to Use Survey Papers Effectively

### For Newcomers to GNNs

1. **Start with introductory surveys**:
   - "Introduction to Graph Neural Networks" (Liu & Zhou, 2020)
   - "Graph Neural Networks: A Review of Methods and Applications" (Zhou et al., 2020)

2. **Understand basic models**:
   - "The Graph Neural Network Model" (Scarselli et al., 2009)
   - "A Comprehensive Survey on Graph Neural Networks" (Wu et al., 2019)

3. **Explore application interests**:
   - Reference application-specific sections in comprehensive surveys
   - Then move to specialized surveys in your area of interest

### For Experienced Researchers

1. **Use specialized surveys** to get up to speed in new subareas:
   - "Explainability in Graph Neural Networks" for interpretability research
   - "Adversarial Attack and Defense on Graph Data" for security aspects

2. **Identify research gaps** by analyzing what's covered across multiple surveys

3. **Leverage benchmarking surveys** to understand performance comparisons:
   - "Benchmarking Graph Neural Networks" provides standardized evaluation

### Academic Research vs. Practical Applications

| For Academic Research | For Practical Applications |
|----------------------|----------------------------|
| Focus on theoretical foundations from specialized surveys | Begin with application-focused surveys showing real-world use cases |
| Examine open problems and research directions sections | Look for surveys discussing deployment challenges and solutions |
| Understand model limitations from analytical surveys | Focus on efficiency and scalability aspects from specialized surveys |

Sources: [README.md:62-125]()

## Conclusion

Survey papers on Graph Neural Networks provide valuable entry points to understand this complex and rapidly evolving field. They serve different purposes depending on your background, research interests, or application needs. By categorizing these papers and understanding their relationships, you can navigate the GNN literature more effectively and identify the most relevant resources for your specific goals.

For more detailed exploration of specific GNN architectures, see the [Models section](#3), and for applications across various domains, refer to the [Applications section](#4).

Sources: [README.md:62-125]()

---

