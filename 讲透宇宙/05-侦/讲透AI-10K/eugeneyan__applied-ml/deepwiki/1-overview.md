<!-- source: DeepWiki mcp.deepwiki.com · repo eugeneyan/applied-ml · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The applied-ml repository is a comprehensive, curated collection of resources focused on data science and machine learning in production environments. This wiki page introduces the repository's purpose, structure, and content organization to help users navigate and leverage this knowledge base effectively.

For theoretical machine learning surveys and literature reviews, see [ML Surveys](#13). For guides and interviews on applying ML, see [Team & Process](#6).

## Repository Purpose

The applied-ml repository serves as a practical reference guide for ML practitioners seeking to understand how real-world machine learning systems are implemented across industries. Unlike theoretical resources, this collection emphasizes:

- How ML problems are framed in different business contexts
- Which machine learning techniques have proven successful (and which haven't)
- The scientific reasoning and research behind effective approaches
- Measurable real-world results to help assess potential ROI

Sources: [README.md:6-11]()

## Repository Structure and Organization

### Repository Files and Directory Organization

```mermaid
graph TD
    A["applied-ml Repository"] --> B["README.md"]
    A --> C["CONTRIBUTING.md"]
    A --> D["LICENSE"]
    
    B --> E["Table of Contents"]
    E --> F["31+ ML Topics Categories"]
    F --> G["Data Components"]
    F --> H["ML Techniques"]
    F --> I["ML Applications"]
    F --> J["MLOps & Infrastructure"]
    F --> K["Team & Process"]
    
    C --> L["Contribution Guidelines"]
    D --> M["MIT License"]
```

Sources: [README.md:1-50]()

The repository consists primarily of a well-organized README.md file containing a comprehensive list of papers, articles, and blogs, categorized by topic. The resources are presented in a consistent format:

```
[Title](URL) ([Paper/Additional Link](URL)) `Company/Organization` `Year`
```

For example:
```
[Deep Reinforcement Learning for Sponsored Search Real-time Bidding](https://arxiv.org/abs/1803.00259) ([Paper](https://arxiv.org/pdf/1803.00259.pdf)) `Alibaba` `2018`
```

Sources: [README.md:415-416]()

## Content Categories

The repository organizes resources across 31+ machine learning topics that form a comprehensive view of machine learning systems in production. These can be grouped into five main categories:

### ML Topics Taxonomy

```mermaid
graph TD
    A["ML Topics in Production"] --> B["Data Foundation"]
    A --> C["Core ML Techniques"]
    A --> D["ML Applications"]
    A --> E["ML Operations"]
    A --> F["Organizational Aspects"]
    
    B --> B1["Data Quality: Lines 51-59"]
    B --> B2["Data Engineering: Lines 61-76"]
    B --> B3["Data Discovery: Lines 78-95"]
    B --> B4["Feature Stores: Lines 97-123"]
    
    C --> C1["Classification: Lines 123-142"]
    C --> C2["Regression: Lines 144-148"]
    C --> C3["Forecasting: Lines 150-164"]
    C --> C4["Embeddings: Lines 322-337"]
    C --> C5["Sequence Modeling: Lines 373-383"]
    
    D --> D1["Recommendation: Lines 166-253"]
    D --> D2["Search & Ranking: Lines 256-321"]
    D --> D3["NLP: Lines 339-371"]
    D --> D4["Computer Vision: Lines 385-412"]
    D --> D5["Reinforcement Learning: Lines 414-426"]
    D --> D6["Anomaly Detection: Lines 428-451"]
    D --> D7["Graph: Lines 453-467"]
    D --> D8["Generation: Lines 493-498"]
    
    E --> E1["Validation & AB Testing: Lines 510-560"]
    E --> E2["Model Management: Lines 562-568"]
    E --> E3["Efficiency: Lines 570-574"]
    E --> E4["MLOps Platforms: Lines 587-616"]
    
    F --> F1["Practices: Lines 617-639"]
    F --> F2["Team Structure: Lines 641-650"]
    F --> F3["Ethics: Lines 576-581"]
    F --> F4["Fails: Lines 652-659"]
```

Sources: [README.md:17-50](), [README.md:51-659]()

## ML System Lifecycle

The resources in this repository collectively illustrate the typical lifecycle of machine learning systems in production:

### Production ML System Lifecycle

```mermaid
flowchart TD
    A["Data Engineering"] -->|"Processes data"| B["Feature Stores"]
    B -->|"Provides features"| C["ML Models"]
    C -->|"Development"| D["Model Training"]
    D -->|"Evaluation"| E["Validation & A/B Testing"]
    E -->|"Deployment"| F["Model Management"]
    F -->|"Monitoring"| G["Data Quality Monitoring"]
    G -->|"Feedback"| A
    
    H["MLOps Platforms"] -->|"Orchestrates"| A
    H -->|"Manages"| B
    H -->|"Tracks"| D
    H -->|"Automates"| E
    H -->|"Monitors"| F
    
    I["Practices & Team Structure"] -->|"Guides"| H
    J["Ethics"] -->|"Informs"| I
    K["Documented Failures"] -->|"Improves"| I
```

Sources: [README.md:51-664]()

## Data Infrastructure Components

The foundation of ML systems in production is robust data infrastructure:

### Data Components Relationships

```mermaid
graph TD
    A["Data Engineering README.readmeSection:61-76"] -->|"Feeds into"| B["Data Quality README.readmeSection:51-59"]
    A -->|"Enables"| C["Data Discovery README.readmeSection:78-95"]
    A -->|"Populates"| D["Feature Stores README.readmeSection:97-123"]
    B -->|"Improves"| D
    C -->|"Facilitates access to"| D
    D -->|"Enables"| E["ML Models"]
```

Sources: [README.md:51-123]()

## Key Content Areas by Category

The repository covers a wide range of ML topics in production environments. Here's a summary of the key areas:

### 1. Data Foundation
| Topic | Focus | Lines in README |
|-------|-------|-----------------|
| Data Quality | Data validation, monitoring, verification | 51-59 |
| Data Engineering | Pipelines, processing, management | 61-76 |
| Data Discovery | Metadata, discovery, knowledge graphs | 78-95 |
| Feature Stores | Feature management, serving, distribution | 97-123 |

### 2. Core ML Techniques
| Topic | Focus | Lines in README |
|-------|-------|-----------------|
| Classification | Product categorization, intent detection | 123-142 |
| Regression | Value prediction, risk quantification | 144-148 |
| Forecasting | Time series prediction, demand modeling | 150-164 |
| Embeddings | Vector representations, similarity modeling | 322-337 |
| Sequence Modeling | Temporal patterns, sequential behaviors | 373-383 |

### 3. ML Applications
| Topic | Focus | Lines in README |
|-------|-------|-----------------|
| Recommendation | Product, content, connection recommendation | 166-253 |
| Search & Ranking | Query understanding, relevance ranking | 256-321 |
| NLP | Text generation, language understanding, translation | 339-371 |
| Computer Vision | Image recognition, object detection | 385-412 |
| Reinforcement Learning | Bidding, optimization, dynamic pricing | 414-426 |
| Anomaly Detection | Fraud detection, abuse prevention | 428-451 |
| Graph | Knowledge graphs, graph neural networks | 453-467 |
| Generation | Text, image, and other content generation | 493-498 |

### 4. ML Operations
| Topic | Focus | Lines in README |
|-------|-------|-----------------|
| Validation & A/B Testing | Experimentation, causal inference | 510-560 |
| Model Management | Monitoring, lifecycle management | 562-568 |
| Efficiency | Optimization, performance improvements | 570-574 |
| MLOps Platforms | End-to-end ML platforms, infrastructure | 587-616 |

### 5. Organizational Aspects
| Topic | Focus | Lines in README |
|-------|-------|-----------------|
| Practices | Best practices, lessons learned | 617-639 |
| Team Structure | Organization of data science teams | 641-650 |
| Ethics | Ethical considerations in ML applications | 576-581 |
| Fails | Documented failures and lessons learned | 652-659 |

Sources: [README.md:17-659]()

## Related Resources

The applied-ml repository complements other resources created by the same author:

- [ml-surveys](https://github.com/eugeneyan/ml-surveys) - A collection of literature surveys on machine learning topics
- [applyingML](https://applyingml.com) - Guides and interviews on applying machine learning in practice

Sources: [README.md:13-15]()

## How to Navigate This Wiki

This wiki provides an overview of the applied-ml repository. For detailed information on specific areas:

- See [Data Infrastructure](#2) for resources on building the data foundation
- See [Machine Learning Techniques](#3) for core ML algorithms and approaches
- See [ML Applications](#4) for domain-specific implementations
- See [MLOps & Infrastructure](#5) for operational aspects
- See [Team & Process](#6) for organizational considerations

---

