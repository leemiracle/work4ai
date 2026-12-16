<!-- source: DeepWiki mcp.deepwiki.com · repo vinta/awesome-python · page 2 Curated List Structure · fetched 2026-11-19 -->

# Curated List Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document explains the organization and structure of the Awesome Python curated list. It details how the list is organized into thematic groups and categories, the standardized format for resource entries, and how these elements relate to the project's data pipeline.

## Overview

The Awesome Python list is an opinionated collection of Python frameworks, libraries, software, and resources. The primary source of truth is the [README.md]() file, which is structured to be both human-readable on GitHub and machine-parseable for the [awesome-python.com](https://awesome-python.com/) website.

The list follows a hierarchical structure:
1.  **Thematic Groups**: High-level headers (e.g., **AI & ML**, **Web Development**) that group related categories.
2.  **Categories**: Specific domains (e.g., `AI and Agents`, `Web Frameworks`) containing a collection of tools.
3.  **Subcategories**: Bulleted groupings within a category for further refinement (e.g., `Orchestration`, `Data Layer`).
4.  **Entries**: Individual projects with links and descriptions.

```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        ROOT["# Awesome Python"]
        THEME["## Categories (Thematic Groups)"]
        CAT_HEAD["### Category Header (e.g. AI and Agents)"]
        CAT_DESC["_Category Description_"]
        SUB_CAT["- Subcategory (e.g. Orchestration)"]
        ENTRY["- [pypi-name](url) - Description."]
        
        ROOT --> THEME
        THEME --> CAT_HEAD
        CAT_HEAD --> CAT_DESC
        CAT_HEAD --> SUB_CAT
        SUB_CAT --> ENTRY
    end

    subgraph "Code Entity Space (build.py & models)"
        PARSER["readme_parser.py"]
        TCAT["TemplateCategory Class"]
        TENT["TemplateEntry Class"]
        
        CAT_HEAD -.->|parsed by| PARSER
        ENTRY -.->|parsed by| PARSER
        PARSER --> TCAT
        PARSER --> TENT
    end
```

Sources: [README.md:11-125](), [README.md:131-163](), [CONTRIBUTING.md:73-86]()

## Thematic Groups and Categories

The list is organized into broad thematic groups to help users navigate the extensive collection. These groups are listed in the Table of Contents and serve as the primary navigation pillars on the website.

For a detailed breakdown of these groups and the specific libraries they contain, see **[Categories and Notable Resources](#2.1)**.

| Thematic Group | Examples of Categories Included |
| :--- | :--- |
| **AI & ML** | AI and Agents, Deep Learning, Computer Vision |
| **Web Development** | Web Frameworks, Web APIs, Static Site Generators |
| **Data & Science** | Data Analysis, Science, Quantum Computing |
| **Python Toolchain** | Environment Management, Package Management |
| **DevOps** | Distributed Computing, Task Queues, Logging |

Sources: [README.md:13-125]()

## Entry Format

Every resource added to the list must follow a strict Markdown format to ensure compatibility with the build pipeline and a consistent user experience.

### Standard Entry
The standard format uses the PyPI package name as the display name to facilitate `pip install`. GitHub URLs are preferred to allow the build system to fetch star counts and activity metadata.

```markdown
- [pypi-name](https://github.com/owner/repo) - Description ending with period.
```

### Specialized Formats
- **Standard Library**: Marked with `(Python standard library)` in the description.
- **Forks**: Reference the original project in parentheses.
- **Related Lists**: Nested bullet points linking to other "Awesome" lists for that specific project.

For details on naming conventions and metadata requirements, see **[Entry Format and Sorting](#2.2)**.

Sources: [CONTRIBUTING.md:40-78]()

## Subcategory Organization

Within a category, resources are often grouped into subcategories using bullet points. This is particularly common in large categories like `AI and Agents` or `Algorithms and Design Patterns`.

```mermaid
graph TD
    subgraph "Data Hierarchy in build.py"
        CAT["Category (e.g. AI & ML)"]
        DESC["Description: 'Libraries for building...'"]
        SUB1["Subcategory: Orchestration"]
        SUB2["Subcategory: Data Layer"]
        
        CAT --> DESC
        CAT --> SUB1
        CAT --> SUB2
        
        SUB1 --> ITEM1["langchain"]
        SUB1 --> ITEM2["crewai"]
        SUB2 --> ITEM3["llama-index"]
    end
```

Sources: [README.md:131-158](), [CONTRIBUTING.md:73-78]()

## Quality and Sorting Rules

The structure is not just about formatting; it is governed by strict quality requirements. Projects must be "Python-first" (>50% code), active (commits within 12 months), and stable.

The order of entries within a category in the `README.md` is strictly alphabetical. However, the website implementation uses a tiered sorting logic based on GitHub stars (Industry Standard, Rising Star, Hidden Gem).

For information on how the automated pipeline handles these rules, see **[Entry Format and Sorting](#2.2)**.

Sources: [CONTRIBUTING.md:3-38](), [CONTRIBUTING.md:85-86]()

---

