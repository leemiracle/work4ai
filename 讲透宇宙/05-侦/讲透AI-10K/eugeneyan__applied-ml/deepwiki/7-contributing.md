<!-- source: DeepWiki mcp.deepwiki.com · repo eugeneyan/applied-ml · page 7 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document outlines the process for contributing to the [applied-ml](https://github.com/eugeneyan/applied-ml) repository, a curated collection of resources on data science and machine learning in production. It covers how to submit new papers, articles, and blog posts, ensuring high-quality additions to the repository.

For information about the overall repository structure and content organization, see [Overview](#1).

## Purpose of This Guide

The applied-ml repository serves as a comprehensive resource for ML practitioners looking to understand how organizations implement machine learning in production environments. This contributing guide aims to:

1. Provide clear instructions for adding new content to the repository
2. Ensure consistency in how resources are presented
3. Maintain the high quality of the curated collection
4. Foster a collaborative environment for knowledge sharing

Sources: [README.md:1-15](), [CONTRIBUTING.md:1-11]()

## Contribution Workflow

The diagram below illustrates the standard workflow for contributing to the applied-ml repository:

```mermaid
flowchart TD
    A["Find ML Resource"]
    B["Check Repository for Duplicates"]
    C["Fork Repository"]
    D["Create Branch"]
    E["Add Resource in Markdown Format"]
    F["Commit Changes"]
    G["Create Pull Request"]
    H["Review Process"]
    I["Merged to Main Repository"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -- "Approved" --> I
    H -- "Changes Requested" --> E
```

Sources: [CONTRIBUTING.md:3-4](), [README.md:4]()

## Contribution Guidelines

### Content Requirements

When contributing to the applied-ml repository, ensure your submission meets the following criteria:

1. **Relevance**: Resources should focus on applied ML in production environments
2. **Practical Value**: Submissions should explain how ML solutions are implemented in real-world settings
3. **Technical Detail**: Content should provide sufficient technical depth for practitioners
4. **Attribution**: Properly credit the organization that created or published the resource

### Resource Format

Resources in the repository follow a specific format for consistency:

```mermaid
flowchart LR
    A["Resource Entry"]
    B["Title with Link"]
    C["Organization Tag"]
    D["Optional Year Tag"]
    
    A --> B
    A --> C
    A --> D
    
    subgraph "Example Format"
    E["- [Title of Paper, Article, Blog](url) `Organization` `Year`"]
    end
```

Sources: [README.md:8-11](), [CONTRIBUTING.md:6-9]()

### Formatting Guidelines

When adding a new resource, follow this Markdown format:

```
- [Title of Paper, Article, Blog](url) `Organization` `Year`
```

For resources with accompanying papers, use:

```
- [Title of Resource](url) ([Paper](paper_url)) `Organization` `Year`
```

For resources with code repositories, use:

```
- [Title of Resource](url) ([Paper](paper_url), [Code](code_url)) `Organization` `Year`
```

Sources: [CONTRIBUTING.md:5-9](), [README.md:50-140]()

## Resource Categories

The repository organizes resources into distinct topic areas. When contributing, place your resource in the appropriate section based on its primary focus.

```mermaid
graph TD
    A["applied-ml Repository"] --> B["Data Foundation"]
    A --> C["Core ML Techniques"]
    A --> D["ML Applications"]
    A --> E["ML Operations"]
    A --> F["Organizational"]
    
    B --> B1["Data Quality"]
    B --> B2["Data Engineering"] 
    B --> B3["Data Discovery"]
    B --> B4["Feature Stores"]
    
    C --> C1["Classification"]
    C --> C2["Regression"]
    C --> C3["Forecasting"]
    C --> C4["Recommendation"]
    C --> C5["Embeddings"]
    
    D --> D1["Search & Ranking"]
    D --> D2["NLP"]
    D --> D3["Computer Vision"] 
    D --> D4["Reinforcement Learning"]
    D --> D5["Anomaly Detection"]
    
    E --> E1["Validation & A/B Testing"]
    E --> E2["Model Management"]
    E --> E3["Efficiency"]
    E --> E4["MLOps Platforms"]
    
    F --> F1["Practices"]
    F --> F2["Team Structure"]
    F --> F3["Ethics"]
    F --> F4["Fails"]
```

Sources: [README.md:17-49]()

## How to Submit a Contribution

### Preparing Your Contribution

Before submitting a contribution:

1. **Check for duplicates**: Search the repository to ensure the resource isn't already included
2. **Format properly**: Use the correct Markdown format for your entry
3. **Select the right category**: Place your resource in the most appropriate section
4. **Verify links**: Ensure all URLs are correct and accessible

### Making a Pull Request

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub
    participant Maintainer
    
    Contributor->>GitHub: Fork repository
    Contributor->>Contributor: Make changes locally
    Contributor->>GitHub: Push changes
    Contributor->>GitHub: Create pull request
    GitHub->>Maintainer: Notify of new PR
    Maintainer->>GitHub: Review changes
    
    alt Changes Approved
        Maintainer->>GitHub: Merge PR
        GitHub->>Contributor: Notify of merged PR
    else Changes Requested
        Maintainer->>GitHub: Request changes
        GitHub->>Contributor: Notify of requested changes
        Contributor->>GitHub: Update PR
    end
```

1. **Fork the repository**: Create your own copy of the repository on GitHub
2. **Create a branch**: Make a new branch for your contribution
3. **Add your resource**: Add your entry in the appropriate section following the formatting guidelines
4. **Create a pull request**: Submit your changes for review
5. **Address feedback**: If requested, make any necessary changes to your contribution

Sources: [CONTRIBUTING.md:3-4](), [README.md:4]()

## Best Practices for Quality Contributions

### Resource Selection Criteria

When selecting resources to contribute, prioritize those that:

1. **Demonstrate practical applications**: Focus on how ML is applied in production
2. **Provide technical depth**: Include details on implementation approaches
3. **Share results or learnings**: Include information about outcomes and lessons learned
4. **Come from credible sources**: Prefer resources from established organizations or practitioners

### Repository Structure and Organization

The repository is organized into topic-based sections, with resources listed in each section. When adding a new resource, maintain this structure:

| Section | Content Type | Example |
|---------|--------------|---------|
| Data Quality | Papers, articles about ensuring data reliability | "Monitoring Data Quality at Scale with Statistical Modeling" |
| Data Engineering | Resources about data infrastructure for ML | "Zipline: Airbnb's Machine Learning Data Management Platform" |  
| Classification | Papers on classification algorithms in production | "Categorizing Products at Scale" |
| Recommendation | Resources on recommendation systems | "Amazon.com Recommendations: Item-to-Item Collaborative Filtering" |
| Validation and A/B Testing | Papers on experiment frameworks | "Overlapping Experiment Infrastructure: More, Better, Faster Experimentation" |

Sources: [README.md:51-645]()

## Contribution Review Process

After submitting a pull request, the repository maintainers will review your contribution. The review process ensures that:

1. The resource is relevant to applied ML in production
2. The formatting follows the repository guidelines
3. The resource provides value to the community
4. There are no duplicates or inappropriate content

Feedback may be provided if changes are needed. Once approved, your contribution will be merged into the main repository.

## Recognition and Attribution

Contributors are acknowledged through GitHub's contribution tracking. By submitting a pull request that gets merged, your GitHub profile will be listed among the repository contributors.

## Conclusion

Your contributions to the applied-ml repository help create a valuable resource for the ML community. By following these guidelines, you ensure that the repository maintains its high quality and usefulness for practitioners implementing machine learning in production environments.

Thank you for contributing to this repository of applied ML content!

Sources: [CONTRIBUTING.md:11](), [README.md:4]()

---

