<!-- source: DeepWiki mcp.deepwiki.com · repo lukasz-madon/awesome-remote-job · page 2 Content Architecture · fetched 2026-11-17 -->

# Content Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the structural organization of the curated remote work resources within the README.md file, including the navigation system, content categorization, and external resource integration patterns. The content architecture serves as the primary user interface for accessing 500+ remote work resources across 17 categories.

For information about how new resources are added to this structure, see [Contribution System](#3). For details about automated maintenance of these resources, see [Quality Assurance & Automation](#4).

## Overview

The content architecture is implemented as a single-file system where [README.md:1-592]() serves as both the primary data store and user interface. The file follows a hierarchical markdown structure with automated table of contents generation and standardized resource formatting.

```mermaid
graph TB
    subgraph "README.md Structure"
        TITLE["Title & Description<br/>Lines 1-6"]
        TOC["Table of Contents<br/>Lines 7-38"]
        CONTENT["Content Sections<br/>Lines 40-586"]
        LICENSE["License<br/>Lines 587-592"]
    end
    
    subgraph "Content Organization"
        CATEGORIES["17 Main Categories"]
        SUBCATS["4 Tool Subcategories"] 
        RESOURCES["500+ External Resources"]
    end
    
    subgraph "Navigation System"
        MDTOC["MarkdownTOC Generator"]
        ANCHORS["Anchor Links"]
        HIERARCHY["Heading Hierarchy"]
    end
    
    TITLE --> TOC
    TOC --> CONTENT
    CONTENT --> LICENSE
    
    TOC --> MDTOC
    MDTOC --> ANCHORS
    ANCHORS --> HIERARCHY
    
    CONTENT --> CATEGORIES
    CATEGORIES --> SUBCATS
    CATEGORIES --> RESOURCES
```

**Sources:** [README.md:1-592]()

## Content Hierarchy

The content follows a four-level hierarchical structure defined by markdown heading levels and list formatting:

### Heading Structure

| Level | Markdown | Purpose | Count | Example |
|-------|----------|---------|-------|---------|
| 1 | `#` | Document Title | 1 | `# Awesome Remote Job` |
| 2 | `##` | Main Categories | 17 | `## Job boards` |
| 3 | `###` | Reserved for future use | 0 | - |
| 4 | `####` | Tool Subcategories | 4 | `#### Communication` |

### Category Distribution

The 17 main categories can be grouped into functional areas:

```mermaid
graph TD
    subgraph "Job Discovery Categories"
        JB["Job boards<br/>55+ resources"]
        JBA["Job boards aggregators<br/>15+ resources"] 
        COMP["Companies with remote DNA<br/>230+ resources"]
    end
    
    subgraph "Learning & Community Categories"
        ART["Articles & Posts<br/>67+ resources"]
        VID["Videos<br/>3+ resources"]
        BOOKS["Books<br/>5+ resources"]
        HUMOR["Humor<br/>1+ resource"]
        NEWS["Newsletters<br/>6+ resources"]
        PODS["Podcasts<br/>4+ resources"]
        QA["Q&A<br/>Platform references"]
        COMM["Communities<br/>6+ resources"]
        CONF["Conferences<br/>2+ resources"]
    end
    
    subgraph "Work Infrastructure Categories"
        TOOLS["Tools<br/>40+ resources"]
        HOUSE["Housing<br/>15+ resources"]
        RELOC["Relocation Incentives<br/>5+ resources"]
        INTERVIEW["Interviewing<br/>12+ resources"]
        EVENTS["Events<br/>3+ resources"]
        LAW["Law & Finance<br/>2+ resources"]
        OTHERS["Others<br/>7+ resources"]
    end
    
    subgraph "Tool Subcategories"
        HR["HR<br/>1+ resource"]
        COMM_TOOLS["Communication<br/>22+ resources"]
        PM["Project Management<br/>12+ resources"]
        OTHER_TOOLS["Others<br/>7+ resources"]
    end
    
    TOOLS --> HR
    TOOLS --> COMM_TOOLS
    TOOLS --> PM
    TOOLS --> OTHER_TOOLS
```

**Sources:** [README.md:131-190](), [README.md:191-206](), [README.md:267-499](), [README.md:518-571]()

## Navigation System

The navigation system uses MarkdownTOC for automated table of contents generation and anchor-based linking:

### MarkdownTOC Configuration

The table of contents is generated using MarkdownTOC with specific configuration:

```markdown
<!-- MarkdownTOC depth=4 -->
<!-- /MarkdownTOC -->
```

This configuration creates a four-level deep table of contents that automatically updates when headings are modified.

### Anchor Link Pattern

Each category and subcategory generates automatic anchor links using GitHub's markdown anchor generation:

```mermaid
graph LR
    HEADING["## Job boards"]
    ANCHOR["#job-boards"]
    TOC_LINK["[Job boards](#job-boards)"]
    
    HEADING --> ANCHOR
    ANCHOR --> TOC_LINK
    
    SUBHEADING["#### Communication"]
    SUB_ANCHOR["#communication"]
    SUB_LINK["[Communication](#communication)"]
    
    SUBHEADING --> SUB_ANCHOR
    SUB_ANCHOR --> SUB_LINK
```

**Sources:** [README.md:9-38]()

## Resource Formatting Standards

Each resource entry follows a consistent formatting pattern that includes numbering, linking, and description:

### Standard Resource Format

```
1. [Resource Name](URL) - Description
```

### Specialized Formats

Some categories use enhanced formatting:

**Books with metadata:**
```
1. [Book Title](URL).
   by Author Name (Publisher), Year.
```

**Companies with technology details:**
```
1. [Company Name](URL) - Description. Technology stack details.
```

**Job boards with filters:**
```
1. [Platform Name](URL) - Description, filter -> "Remote"
```

### External Link Integration

The system maintains 500+ external links across different resource types:

```mermaid
graph TD
    RESOURCES["500+ External Resources"]
    
    subgraph "Resource Types"
        WEBSITES["Websites & Platforms"]
        GITHUB["GitHub Repositories"] 
        ARTICLES["Articles & Blog Posts"]
        TOOLS["SaaS Tools"]
        COMPANIES["Company Career Pages"]
    end
    
    subgraph "Link Patterns"
        DIRECT["Direct Links<br/>https://example.com"]
        FILTERED["Filtered Links<br/>?filter=remote"]
        ANCHORED["Anchored Links<br/>#remote-jobs"]
        GITHUB_LINKS["GitHub Links<br/>github.com/user/repo"]
    end
    
    RESOURCES --> WEBSITES
    RESOURCES --> GITHUB
    RESOURCES --> ARTICLES
    RESOURCES --> TOOLS
    RESOURCES --> COMPANIES
    
    WEBSITES --> DIRECT
    WEBSITES --> FILTERED
    WEBSITES --> ANCHORED
    GITHUB --> GITHUB_LINKS
```

**Sources:** [README.md:132-189](), [README.md:268-498](), [README.md:166-168]()

## Content Maintenance Patterns

The content architecture supports scalable maintenance through consistent formatting and external link validation:

### Numbering System

All resource lists use sequential numbering (`1.`) which automatically renumbers when items are added or removed. This eliminates manual renumbering maintenance.

### Description Standards

Resource descriptions follow category-specific conventions:

| Category | Description Pattern | Example |
|----------|-------------------|---------|
| Job Boards | Platform description + filter info | `Filter -> "Remote"` |
| Companies | Business description + tech stack | `Ruby, Rails, React` |
| Tools | Tool purpose + key features | `Time tracking with screenshots` |
| Articles | Article topic or key insight | `Tips for remote productivity` |

### External Resource Validation

The architecture supports automated link validation through:
- Standardized URL formats
- Consistent link patterns
- External dependency tracking

**Sources:** [README.md:131-189](), [README.md:267-498](), [README.md:520-571]()

---

