<!-- source: DeepWiki mcp.deepwiki.com · repo AMAI-GmbH/AI-Expert-Roadmap · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/intro.svg](images/intro.svg)
- [images/intro.xml](images/intro.xml)
- [readme.md](readme.md)

</details>



The AI Expert Roadmap is a comprehensive guide designed to help individuals navigate the path to becoming an artificial intelligence expert. This document provides a technical overview of the project structure, components, and how they interact to create a visual learning roadmap for various AI career paths.

## Purpose and Scope

The AI Expert Roadmap serves as an educational resource that maps out the knowledge domains, skills, and technologies required for different AI specializations. This wiki provides technical documentation for the project's architecture and implementation. For specific details about the individual career paths and their content, see [AI Career Roadmaps](#3).

## Repository Structure

The codebase is organized into a straightforward structure where the primary content is delivered through SVG roadmaps that are generated from source files and embedded in documentation.

```mermaid
graph TD
    subgraph "Repository_Structure"
        readme["README.md - Main Entry Point"]
        images["images/ - SVG Roadmaps"]
        contributing["contributing.md - Contribution Guide"]
    end
    
    subgraph "Roadmap_Files"
        intro["intro.svg/xml - Career Overview"]
        fundamentals["fundamentals.svg/xml - Core Concepts"]
        datascience["datascience.svg/xml - Data Science Path"]
        ml["machine_learning.svg/xml - ML Path"]
        dl["deep_learning.svg/xml - DL Path"]
        dataeng["data_engineer.svg/xml - Data Engineering"]
        bigdata["big_data_engineer.svg/xml - Big Data"]
    end
    
    readme --> images
    images --> intro
    images --> fundamentals
    images --> datascience
    images --> ml
    images --> dl
    images --> dataeng
    images --> bigdata
```

Sources: [readme.md](), [images/intro.svg](), [images/intro.xml]()

The primary files include:
- `readme.md`: The main documentation file that embeds all roadmaps and provides an introduction
- `images/`: Directory containing SVG roadmaps and their XML source files
- `contributing.md`: Documentation for contributors

## Content Architecture

The AI Expert Roadmap organizes content in a hierarchical structure, with each roadmap building upon foundational concepts and leading to specialized domains.

```mermaid
graph TD
    subgraph "Roadmap_Structure"
        intro["intro.svg - Career Entry Points"]
        fundamentals["fundamentals.svg - Required Knowledge"]
        career_paths["Specialized Career Paths"]
    end
    
    subgraph "Data_Science_Branch"
        datascience["datascience.svg - Data Scientist Path"]
        ml["machine_learning.svg - ML Specialization"]
        dl["deep_learning.svg - DL Specialization"]
    end
    
    subgraph "Engineering_Branch"
        dataeng["data_engineer.svg - Data Engineering Path"]
        bigdata["big_data_engineer.svg - Big Data Specialization"]
    end
    
    intro --> fundamentals
    fundamentals --> career_paths
    career_paths --> datascience
    career_paths --> dataeng
    datascience --> ml
    ml --> dl
    dataeng --> bigdata
```

Sources: [readme.md:16-28](), [images/intro.svg]()

The content structure follows a logical progression:
1. Introduction to AI career paths (`intro.svg`)
2. Fundamental concepts required for any path (`fundamentals.svg`)
3. Specialized paths that branch into:
   - Data Science (`datascience.svg`) → Machine Learning (`machine_learning.svg`) → Deep Learning (`deep_learning.svg`)
   - Data Engineering (`data_engineer.svg`) → Big Data Engineering (`big_data_engineer.svg`)

## Career Path Relationships

The relationships between different AI career paths are explicitly defined in the `intro.svg` file, which serves as an entry point to the roadmap.

```mermaid
graph TD
    fundamentals["Fundamentals Node"]
    ds["Data Scientist Node"]
    ml["Machine Learning Node"]
    dl["Deep Learning Node"]
    de["Data Engineer Node"]
    bde["Big Data Engineer Node"]
    
    fundamentals --> ds
    fundamentals --> de
    ds --> ml
    ml --> dl
    de --> bde
```

Sources: [images/intro.svg:33-71]()

This diagram illustrates how the career paths connect:
- The `Fundamentals` node is a prerequisite for all specializations
- From fundamentals, users can choose between `Data Scientist` or `Data Engineer` paths
- The `Data Scientist` path leads to `Machine Learning`, which can further lead to `Deep Learning`
- The `Data Engineer` path leads to `Big Data Engineer`

## SVG Generation Process

The roadmaps are maintained as XML files and converted to SVG format for visual presentation.

```mermaid
sequenceDiagram
    participant XML as "XML Source Files"
    participant Generator as "SVG Generator"
    participant SVG as "SVG Roadmaps"
    participant README as "README.md"
    participant Website as "i.am.ai Website"
    
    XML->>Generator: Define roadmap structure
    Generator->>SVG: Generate visual representation
    SVG->>README: Embed in documentation
    README->>Website: Publish interactive version
```

Sources: [images/intro.xml](), [images/intro.svg](), [readme.md:35-38]()

The process involves:
1. Creating and maintaining XML source files (e.g., `intro.xml`)
2. Converting these files to SVG format (e.g., `intro.svg`)
3. Embedding the SVGs in the `README.md` file
4. Publishing the content to the interactive website at i.am.ai/roadmap

## Interactive Features

The project provides an interactive version of the roadmaps on the i.am.ai website, which enhances the static SVGs with additional functionality.

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Clickable Nodes | Each node in the roadmap is clickable | SVG hyperlinks |
| Additional Resources | Links to learning materials | External URLs |
| Path Navigation | Easy movement between roadmaps | Cross-roadmap references |
| PDF Export | Downloadable versions of roadmaps | Server-side generation |

Sources: [readme.md:21-23]()

As noted in the readme:
> 👉 An **interactive version with links to follow** about each bullet of the list can be found at [i.am.ai/roadmap](https://i.am.ai/roadmap)

## Repository Maintenance

The project is actively maintained and welcomes community contributions.

```mermaid
graph TD
    subgraph "Contribution_Process"
        issues["GitHub Issues"]
        pr["Pull Requests"]
        review["Code Review"]
        merge["Merge to Main"]
    end
    
    subgraph "Contribution_Types"
        roadmap_updates["Roadmap Content Updates"]
        corrections["Error Corrections"]
        resources["New Learning Resources"]
        features["Feature Enhancements"]
    end
    
    roadmap_updates --> pr
    corrections --> pr
    resources --> pr
    features --> issues
    
    issues --> pr
    pr --> review
    review --> merge
```

Sources: [readme.md:89-100](), [contributing.md]()

Contributors can:
- Open pull requests with improvements to roadmaps
- Discuss ideas in GitHub issues
- Provide feedback on existing content
- Suggest new resources or technologies to include

## Wiki Navigation

This wiki provides comprehensive documentation for the AI Expert Roadmap project:

| Section | Purpose | ID |
|---------|---------|------|
| Overview | High-level introduction (current page) | 1 |
| Repository Architecture | Detailed codebase structure | 2 |
| VuePress Configuration | Website generation details | 2.1 |
| Build and Deployment Pipeline | CI/CD process explanation | 2.2 |
| AI Career Roadmaps | Career path content details | 3 |
| Development Guide | Local setup instructions | 4 |

Each section provides detailed information about specific aspects of the project, helping users understand the system and contributors navigate the codebase effectively.

## Project Goals and Philosophy

The AI Expert Roadmap aims to guide learners through the complex landscape of artificial intelligence, with an emphasis on practical skills and knowledge. As stated in the repository:

> The purpose of these roadmaps is to give you an idea about the landscape and to guide you if you are confused about what to learn next and not to encourage you to pick what is hip and trendy. You should grow some understanding of why one tool would be better suited for some cases than the other and remember hip and trendy never means best suited for the job.

Sources: [readme.md:29-31]()

This philosophy emphasizes understanding the "why" behind technology choices rather than simply following trends, providing a solid foundation for AI practitioners at all levels.

---

