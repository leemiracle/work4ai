<!-- source: DeepWiki mcp.deepwiki.com · repo steven2358/awesome-generative-ai · page 3 Discoveries List · fetched 2026-11-19 -->

# Discoveries List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DISCOVERIES.md](DISCOVERIES.md)

</details>



## Overview and Purpose

The Discoveries List is a specialized showcase within the awesome-generative-ai repository that highlights emerging and innovative Generative AI projects. It serves as a secondary collection that complements the [Main Generative AI Resources](#2) list, providing space for projects that may not yet meet the criteria for main list inclusion but still demonstrate value, uniqueness, or innovation in the field.

This page explains the purpose, structure, and content of the Discoveries List, as well as how it integrates with the overall repository ecosystem. For information about contributing to the repository, including submission guidelines, see [Contributing to the Repository](#4).

Sources: [DISCOVERIES.md:1-5](), [CONTRIBUTING.md:31-35]()

## Relationship to Main Repository Structure

The Discoveries List plays a crucial role in maintaining an inclusive yet quality-focused resource collection. While the main list focuses on established, widely-recognized projects, the Discoveries List enables the repository to showcase a broader diversity of generative AI innovations.

```mermaid
flowchart TD
    subgraph "awesome-generative-ai Repository"
        README["README.md (Main List)"]
        DISCOVERIES["DISCOVERIES.md (Discoveries List)"]
        CONTRIBUTING["CONTRIBUTING.md (Contribution Guidelines)"]
        ARCHIVE["ARCHIVE.md (Archived Projects)"]
    end
    
    NewProject["New Project Submission"] --> CONTRIBUTING
    CONTRIBUTING --> DecisionProcess["Inclusion Decision Process"]
    DecisionProcess --> |"Meets main list criteria"| README
    DecisionProcess --> |"Meets quality standards\nbut not main list criteria"| DISCOVERIES
    README --> |"References"| DISCOVERIES
    DISCOVERIES --> |"Governed by"| CONTRIBUTING
```

The Discoveries List serves as an entry point for new projects, with some potentially graduating to the main list as they gain popularity or maintainer interest.

Sources: [CONTRIBUTING.md:19-29](), [DISCOVERIES.md:3-5]()

## Inclusion Criteria and Decision Process

Projects are included in the Discoveries List when they meet the general quality standards but don't yet fulfill the specific criteria for main list inclusion.

```mermaid
flowchart TD
    NewSubmission["New Project Submission"] --> QualityCheck{"Meets Quality\nStandards?"}
    
    subgraph "Quality Standards"
        Q1["Widely used and useful"]
        Q2["Actively maintained"]
        Q3["Well-documented"]
    end
    
    QualityCheck --> |"No"| Rejected["PR Rejected"]
    QualityCheck --> |"Yes"| MainListCheck{"Meets Main List\nCriteria?"}
    
    subgraph "Main List Criteria"
        C1["High interest (>1000 followers)"]
        C2["OR"]
        C3["Personally interesting to maintainer"]
    end
    
    MainListCheck --> |"Yes"| MainList["Added to Main List\n(README.md)"]
    MainListCheck --> |"No"| DiscoveriesList["Added to Discoveries List\n(DISCOVERIES.md)"]
```

This approach ensures that the repository remains inclusive while maintaining quality standards and prioritizing the most significant projects in the main list.

Sources: [CONTRIBUTING.md:11-29](), [CONTRIBUTING.md:31-35]()

## Structure and Organization

The Discoveries List follows a category-based organization similar to the main list, covering the full spectrum of generative AI technologies and applications.

```mermaid
graph TD
    Discovery["Discoveries List\n(DISCOVERIES.md)"]
    
    Discovery --> Text["Text Generation"]
    Discovery --> Code["Coding"]
    Discovery --> Agents["Agents"]
    Discovery --> Image["Image Generation"]
    Discovery --> Video["Video Generation"]
    Discovery --> Audio["Audio Generation"]
    Discovery --> Other["Other Resources"]
    Discovery --> Learning["Learning Resources"]
    Discovery --> Lists["More Lists"]
    
    Text --> T1["Models"]
    Text --> T2["Chatbots"]
    Text --> T3["Custom Interfaces"]
    Text --> T4["Search Engines"]
    Text --> T5["Writing Assistants"]
    Text --> T6["ChatGPT Extensions"]
    Text --> T7["Productivity Tools"]
    Text --> T8["Meeting Assistants"]
    Text --> T9["Academia"]
    
    Code --> C1["Coding Assistants"]
    Code --> C2["Developer Tools"]
    Code --> C3["Playgrounds"]
    Code --> C4["Local LLM Deployment"]
```

Each category contains entries following a consistent format: `[ProjectName](Link) - Description.`

Sources: [DISCOVERIES.md:7-19](), [DISCOVERIES.md:25-186]()

## Content Highlights

The Discoveries List includes a diverse range of generative AI projects across various domains. Here's a sampling of notable projects within key categories:

### Text Generation

The text generation section is the most extensive, covering various subcategories:

| Category | Example Projects |
|----------|-----------------|
| Models | SambaNova |
| Chatbots | PageLines, GPT for iPhone, AskVideo, Broken Bear |
| Writing Assistants | Yarnit, AI Story Generator, Regie.ai, Capitol AI |
| Productivity | Ready to Send, Kadoa, MagicSlides.app, MindMac |
| ChatGPT Extensions | AI Character for GPT, AI Summary Helper |

Sources: [DISCOVERIES.md:25-88]()

### Coding Tools

The Discoveries List features emerging AI-powered developer tools:

| Category | Example Projects |
|----------|-----------------|
| Coding Assistants | Safurai, AI Code Converter |
| Developer Tools | Makelog, Wilco Sierra, Vectara, GitPoet, Framer AI |
| Local LLM Deployment | Tools for running models locally |

Sources: [DISCOVERIES.md:89-112]()

### Media Generation

The Discoveries List includes numerous tools for generating various media types:

| Media Type | Example Projects |
|------------|-----------------|
| Image | AI Art Generator iOS App, ArtSmart, joliGEN, Human Generator |
| Video | Twelve Labs, invideo AI |
| Audio | Boomy, Soundraw |

Sources: [DISCOVERIES.md:119-159]()

### Learning Resources

The list also includes educational materials specific to generative AI:

- The AI-Powered Developer (book)
- Scrimba JavaScript courses on AI
- Learn AI-Assisted Python Programming (book)
- The Complete Obsolete Guide to Generative AI (book)

Sources: [DISCOVERIES.md:172-177]()

## Contributing to the Discoveries List

Anyone can contribute to the Discoveries List by submitting projects that meet the quality standards through pull requests. The process follows these steps:

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainer
    
    Contributor->>Repository: Submit PR with new project
    Note over Contributor,Repository: Follow format: [ProjectName](Link) - Description.
    Repository->>Maintainer: PR review request
    Maintainer->>Maintainer: Evaluate quality standards
    Note over Maintainer: Check if widely used, actively maintained, well-documented
    
    alt Doesn't meet quality standards
        Maintainer->>Contributor: Reject PR
    else Meets quality standards
        Maintainer->>Maintainer: Evaluate main list criteria
        alt Meets main list criteria
            Maintainer->>Repository: Add to README.md
        else Doesn't meet main list criteria
            Maintainer->>Repository: Add to DISCOVERIES.md
        end
    end
    
    Repository->>Contributor: PR resolution feedback
```

Projects should be submitted to the appropriate category within the Discoveries List and follow the established format and quality guidelines.

Sources: [CONTRIBUTING.md:1-9](), [CONTRIBUTING.md:31-36]()

## Integration with Repository Workflow

The Discoveries List plays a specific role in the repository's overall workflow and content management system:

```mermaid
graph TD
    subgraph "Repository Content Flow"
        NewSubmission["New Project\nSubmission"]
        QualityFilter["Quality Standards\nFilter"]
        MainListCriteria["Main List\nCriteria Filter"]
        MainList["Main List\n(README.md)"]
        DiscoveriesList["Discoveries List\n(DISCOVERIES.md)"]
        Archive["Archive\n(ARCHIVE.md)"]
    end
    
    NewSubmission --> QualityFilter
    QualityFilter --> |"Passes"| MainListCriteria
    QualityFilter --> |"Fails"| Rejected["Rejected"]
    
    MainListCriteria --> |"Passes"| MainList
    MainListCriteria --> |"Fails"| DiscoveriesList
    
    MainList --> |"Project discontinued"| Archive
    DiscoveriesList --> |"Gains popularity"| MainList
    DiscoveriesList --> |"Project discontinued"| Archive
```

This workflow ensures that content moves appropriately between the various lists as project status and popularity evolve over time.

Sources: [CONTRIBUTING.md:19-29](), [DISCOVERIES.md:3-5]()

## Summary

The Discoveries List serves as a vital component of the awesome-generative-ai repository ecosystem, providing:

1. An inclusive platform for emerging and niche generative AI projects
2. A pathway for new projects to gain visibility before potentially becoming established enough for the main list
3. A comprehensive resource that complements the main list with a wider range of projects
4. A structured collection organized by technology type and application domain

This secondary list ensures that the repository can maintain high quality standards for the main list while still showcasing the diversity and innovation occurring across the generative AI field.

Sources: [DISCOVERIES.md:1-5](), [CONTRIBUTING.md:31-35]()

---

