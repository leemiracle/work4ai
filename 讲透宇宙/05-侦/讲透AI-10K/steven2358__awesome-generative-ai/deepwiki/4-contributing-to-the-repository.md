<!-- source: DeepWiki mcp.deepwiki.com · repo steven2358/awesome-generative-ai · page 4 Contributing to the Repository · fetched 2026-11-19 -->

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document outlines the process for contributing to the awesome-generative-ai repository, including formatting requirements, quality standards, and the criteria for inclusion in either the main list or the discoveries list. For information about the specific resources included in the repository, see [Main Generative AI Resources](#2) and [Discoveries List](#3).

## Contribution Process Overview

The awesome-generative-ai repository maintains a curated collection of generative AI resources. Contributions are managed through GitHub pull requests and are evaluated based on specific criteria that determine whether they are included in the main list or the discoveries list.

### Contribution Workflow

```mermaid
flowchart TD
    A["Identify Project to Submit"] --> B["Format Entry According to Guidelines"]
    B --> C["Create Pull Request"]
    C --> D{"Review Against Quality Standards"}
    D -->|"Meets Standards"| E{"Evaluate for Main List Inclusion"}
    D -->|"Does Not Meet Standards"| F["PR Rejected"]
    E -->|"Meets Main List Criteria"| G["Added to Main List"]
    E -->|"Does Not Meet Main List Criteria"| H["Added to Discoveries List"]
```

Sources: [CONTRIBUTING.md:11-36]()

## Formatting Requirements

When submitting a new entry, all contributions must follow these specific formatting guidelines:

- Use the format: `[ProjectName](Link) - Description.`
- Add new entries to the bottom of their respective category
- Keep descriptions concise, clear, and straightforward
- End descriptions with a period
- Ensure your text editor removes trailing whitespace

Sources: [CONTRIBUTING.md:3-9]()

## Quality Standards

All projects submitted to the repository, regardless of which list they appear on, must meet these fundamental quality standards:

| Quality Standard | Description |
|------------------|-------------|
| Widely used | The project should be useful to the community |
| Actively maintained | The project should be regularly updated (at minimum, addressing open issues) |
| Well-documented | The project should have clear documentation |

Projects that fail to meet these quality standards will have their pull requests rejected.

Sources: [CONTRIBUTING.md:11-17]()

## Inclusion Decision Process

```mermaid
flowchart TD
    A["New Project Submission"] --> B{"Meets Quality Standards?"}
    B -->|No| C["Reject PR"]
    B -->|Yes| D{"Meets Main List Criteria?"}
    D -->|Yes| E["Include in Main List"]
    D -->|No| F["Include in Discoveries List"]
    
    subgraph "Main List Criteria"
        G["High general interest (>1000 followers)"]
        H["Personally interesting to maintainer"]
    end
    
    G -.-> D
    H -.-> D
```

Sources: [CONTRIBUTING.md:19-29]()

## Main List Inclusion Criteria

For a project to be included in the main list ([README.md]), it must meet at least one of these criteria:

1. **High general interest and significant followers**: The project should have at least 1,000 followers, demonstrating popularity and potential value to a large audience.

2. **Personally interesting to the maintainer**: The project should capture the interest of the repository maintainer, which may include innovative approaches, niche applications, or unique capabilities.

If a project meets quality standards but does not fulfill either of these criteria, it will be added to the Discoveries list instead.

Sources: [CONTRIBUTING.md:19-29]()

## Discoveries List Purpose

The Discoveries list serves as an inclusive showcase for the community, featuring a wide range of fascinating Generative AI projects that may not meet the inclusion criteria for the main list but are still valuable, unique, or innovative contributions to the field.

```mermaid
graph TD
    subgraph "Repository Structure"
        ML["Main List (README.md)"]
        DL["Discoveries List (DISCOVERIES.md)"]
    end
    
    QS["Quality Standards\n- Widely used\n- Actively maintained\n- Well-documented"] --> ML
    QS --> DL
    
    MLC["Main List Criteria\n- High interest (>1000 followers)\n- Interesting to maintainer"] --> ML
    
    subgraph "Project Types"
        PT1["Popular, established projects"]
        PT2["Innovative but newer projects"]
        PT3["Niche applications"]
        PT4["Emerging technologies"]
    end
    
    PT1 --> ML
    PT2 --> DL
    PT3 --> DL
    PT4 --> DL
```

The Discoveries list is designed to be a vibrant collection that demonstrates the diversity and creativity within the Generative AI community.

Sources: [CONTRIBUTING.md:31-35]()

## Submission Process

To contribute a project to the repository:

1. Fork the repository
2. Add your entry following the formatting guidelines
3. Submit a pull request
4. The maintainer will review your submission against quality standards
5. If accepted, the project will be added to either the main list or the discoveries list based on the inclusion criteria

All submissions are processed through GitHub pull requests to the [awesome-generative-ai repository](https://github.com/steven2358/awesome-generative-ai).

Sources: [CONTRIBUTING.md:35-36]()

## Categories and Organization

You can suggest new categories or improvements to existing ones. When adding a new entry, place it at the bottom of the appropriate category.

```mermaid
graph TD
    subgraph "Generative AI Categories"
        C1["Text Generation"]
        C2["Coding Assistance"]
        C3["Image Generation"]
        C4["Video Generation"]
        C5["Audio Generation"]
        C6["Learning Resources"]
        C7["Other Categories"]
    end
    
    NE["New Entry"] --> |"Format: [ProjectName](Link) - Description."| C1
    NE --> C2
    NE --> C3
    NE --> C4
    NE --> C5
    NE --> C6
    NE --> C7
```

When suggesting a new category, ensure it aligns with the overall organization of the repository and represents a distinct type of generative AI resource.

Sources: [CONTRIBUTING.md:3-9]()

---

