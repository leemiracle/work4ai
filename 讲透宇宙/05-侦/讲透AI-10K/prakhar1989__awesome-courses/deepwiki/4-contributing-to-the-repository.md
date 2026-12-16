<!-- source: DeepWiki mcp.deepwiki.com · repo prakhar1989/awesome-courses · page 4 Contributing to the Repository · fetched 2026-11-19 -->

# Contributing to the Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document provides an overview of how community members can contribute new courses and improvements to the Awesome CS Courses repository through GitHub's pull request system. It covers the high-level contribution workflow, repository structure, and key components that contributors need to understand.

For detailed contribution rules and formatting standards, see [Contribution Guidelines](#4.1). For information about the review and approval process, see [Quality Control and Review Process](#4.2).

## Contribution Overview

The repository operates as a curated, community-driven collection where contributors submit new course entries via GitHub pull requests. The contribution system emphasizes quality over quantity, focusing on lesser-known university courses that provide free access to high-quality educational materials.

```mermaid
graph TB
    subgraph "Contributor Workflow"
        DISCOVER["Contributor Discovers Course"]
        FORK["Fork Repository"]
        EDIT["Edit README.md"]
        SUBMIT["Submit Pull Request"]
        REVIEW["Maintainer Review"]
        MERGE["Merge to Main Branch"]
    end
    
    subgraph "Repository Files"
        README["README.md<br/>Main Course Catalog"]
        CONTRIB["CONTRIBUTING.md<br/>Guidelines Document"]
    end
    
    subgraph "Quality Gates"
        ALPHA["Alphabetization Check"]
        ICONS["Icon Format Validation"]
        CONTENT["Content Quality Review"]
    end
    
    DISCOVER --> FORK
    FORK --> EDIT
    EDIT --> README
    README --> SUBMIT
    SUBMIT --> REVIEW
    REVIEW --> ALPHA
    REVIEW --> ICONS
    REVIEW --> CONTENT
    ALPHA --> MERGE
    ICONS --> MERGE
    CONTENT --> MERGE
    CONTRIB --> REVIEW
```

Sources: [CONTRIBUTING.md:1-8](), [README.md:1-450]()

## Repository Structure for Contributors

Contributors primarily interact with two files in the repository root. The main course catalog resides in `README.md`, while contribution guidelines are documented in `CONTRIBUTING.md`.

```mermaid
graph LR
    subgraph "Repository Root"
        README_FILE["README.md"]
        CONTRIB_FILE["CONTRIBUTING.md"]
    end
    
    subgraph "README.md Structure"
        TOC["Table of Contents<br/>Lines 9-22"]
        LEGEND["Legend System<br/>Lines 24-29"]
        SYSTEMS["Systems Category<br/>Lines 35-200"]
        PROGLANGS["Programming Languages<br/>Lines 202-323"]
        ALGORITHMS["Algorithms Category<br/>Lines 326-423"]
        OTHER_CATS["Other Categories<br/>Lines 424+"]
    end
    
    subgraph "Course Entry Format"
        COURSE_LINE["Course Title Line"]
        DESCRIPTION["Course Description"]
        LINKS["Resource Links"]
    end
    
    README_FILE --> TOC
    README_FILE --> LEGEND
    README_FILE --> SYSTEMS
    README_FILE --> PROGLANGS
    README_FILE --> ALGORITHMS
    README_FILE --> OTHER_CATS
    
    SYSTEMS --> COURSE_LINE
    PROGLANGS --> COURSE_LINE
    ALGORITHMS --> COURSE_LINE
    COURSE_LINE --> DESCRIPTION
    DESCRIPTION --> LINKS
```

Sources: [README.md:9-22](), [README.md:24-29](), [README.md:35-450](), [CONTRIBUTING.md:1-8]()

## Course Entry Components

Each course entry follows a standardized format within the category sections of `README.md`. The format includes course identifiers, institutional information, material type indicators, and resource links.

| Component | Purpose | Example |
|-----------|---------|---------|
| Course Code | Unique course identifier | `CS 61C`, `15-213` |
| Course Title | Descriptive course name | `**Great Ideas in Computer Architecture**` |
| Institution | University name | `*UC Berkeley*`, `*MIT*` |
| Material Icons | Available resource types | 📹 (videos), 📝 (notes), 💻 (assignments), 📚 (readings) |
| Description | Course content overview | Bullet point describing topics covered |
| Resource Links | Direct links to materials | Lecture videos, assignments, notes |

The icon system uses specific GitHub emoji URLs defined in the legend section:

```mermaid
graph TB
    subgraph "Legend System Implementation"
        LEGEND_SECTION["Legend Section<br/>README.md:24-29"]
        VIDEO_ICON["Video Icon<br/>unicode/1f4f9.png"]
        NOTES_ICON["Notes Icon<br/>unicode/1f4dd.png"] 
        ASSIGN_ICON["Assignments Icon<br/>unicode/1f4bb.png"]
        READ_ICON["Readings Icon<br/>unicode/1f4da.png"]
    end
    
    subgraph "Course Entry Usage"
        COURSE_ENTRY["Course Entry Line"]
        ICON_USAGE["Icon Implementation"]
    end
    
    LEGEND_SECTION --> VIDEO_ICON
    LEGEND_SECTION --> NOTES_ICON
    LEGEND_SECTION --> ASSIGN_ICON
    LEGEND_SECTION --> READ_ICON
    
    VIDEO_ICON --> ICON_USAGE
    NOTES_ICON --> ICON_USAGE
    ASSIGN_ICON --> ICON_USAGE
    READ_ICON --> ICON_USAGE
    
    ICON_USAGE --> COURSE_ENTRY
```

Sources: [README.md:24-29](), [README.md:37-42](), [CONTRIBUTING.md:7-8]()

## Quality Control Framework

The contribution system implements several quality control mechanisms to maintain repository standards. These controls are enforced during the pull request review process.

```mermaid
graph TD
    subgraph "Quality Control Gates"
        ALPHABETICAL["Alphabetization Requirement<br/>CONTRIBUTING.md:7"]
        ICON_FORMAT["Icon Format Consistency<br/>CONTRIBUTING.md:8"]
        CONTENT_FILTER["Content Filtering<br/>CONTRIBUTING.md:3"]
    end
    
    subgraph "Validation Checks"
        ALPHA_CHECK["Course Code Ordering<br/>CS 61C before CS 162"]
        ICON_CHECK["Proper Icon URLs<br/>GitHub emoji assets"]
        FILTER_CHECK["Non-MOOC Courses<br/>Unknown/lesser-known only"]
    end
    
    subgraph "Review Process"
        PR_SUBMIT["Pull Request Submission"]
        MAINTAINER_REVIEW["Maintainer Review"]
        APPROVAL["Approval/Rejection"]
    end
    
    ALPHABETICAL --> ALPHA_CHECK
    ICON_FORMAT --> ICON_CHECK
    CONTENT_FILTER --> FILTER_CHECK
    
    ALPHA_CHECK --> MAINTAINER_REVIEW
    ICON_CHECK --> MAINTAINER_REVIEW
    FILTER_CHECK --> MAINTAINER_REVIEW
    
    PR_SUBMIT --> MAINTAINER_REVIEW
    MAINTAINER_REVIEW --> APPROVAL
```

Sources: [CONTRIBUTING.md:3-8]()

## Contribution Workflow Integration

The contribution process integrates with GitHub's standard fork-and-pull-request workflow, with specific requirements for the Awesome CS Courses repository structure.

Contributors must:
1. Fork the repository to create a personal copy
2. Edit the appropriate category section in `README.md`
3. Maintain alphabetical ordering within categories
4. Include proper material type icons using the established format
5. Submit a pull request with the new course entry
6. Respond to maintainer feedback during review

The maintainer review process validates against the criteria defined in `CONTRIBUTING.md` and ensures consistency with the existing repository structure and formatting standards.

Sources: [CONTRIBUTING.md:1-8]()

## Next Steps

For detailed information about specific contribution requirements, formatting standards, and content guidelines, see [Contribution Guidelines](#4.1).

For information about the review process, approval criteria, and maintenance workflows, see [Quality Control and Review Process](#4.2).

---

