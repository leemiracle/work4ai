<!-- source: DeepWiki mcp.deepwiki.com · repo AMAI-GmbH/AI-Expert-Roadmap · page 3 AI Career Roadmaps · fetched 2026-11-19 -->

# AI Career Roadmaps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/intro.svg](images/intro.svg)
- [images/intro.xml](images/intro.xml)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides an overview of the various artificial intelligence career paths represented in the AI Expert Roadmap project. It outlines the relationships between different AI specializations, recommended learning progressions, and how these roadmaps are structured to guide professionals at different stages of their AI career journey.

For information on the repository architecture and technical implementation, see [Repository Architecture](#2).

## Career Paths Overview

The AI Expert Roadmap project defines several interconnected career paths in the field of artificial intelligence, each with its own specialized knowledge domains and skill requirements.

```mermaid
graph TD
    intro["Introduction to AI Careers"]
    fundamentals["Fundamentals"]
    ds["Data Scientist"]
    ml["Machine Learning"]
    dl["Deep Learning"]
    de["Data Engineer"]
    bde["Big Data Engineer"]
    
    intro --> fundamentals
    fundamentals --> ds
    fundamentals --> de
    ds --> ml
    ml --> dl
    de --> bde
```

Sources: [readme.md:17-18](), [images/intro.svg:1-87]()

## Universal Requirements

Before specializing in any AI career path, the roadmap identifies several foundational skills and practices that are essential regardless of specialization:

| Requirement | Purpose |
|-------------|---------|
| Papers With Code | Staying current with AI research and implementations |
| Git Version Control | Managing code and collaborating with others |
| Semantic Versioning | Maintaining consistent version numbering |
| Keep a Changelog | Documenting changes in software development |

These universal requirements represent fundamental tools and practices that form the basis of professional work in any AI specialization.

Sources: [images/intro.svg:8-16](), [images/intro.svg:106-115]()

## Career Path Relationships

The roadmap defines a clear progression between different AI specializations, with each path building upon more fundamental knowledge domains.

```mermaid
flowchart TD
    subgraph "Foundation"
        fund["Fundamentals"]
    end
    
    subgraph "Data Science Track"
        ds["Data Scientist"]
        ml["Machine Learning"]
        dl["Deep Learning"]
    end
    
    subgraph "Data Engineering Track"
        de["Data Engineer"]
        bde["Big Data Engineer"]
    end
    
    fund --> ds
    fund --> de
    ds --> ml
    ml --> dl
    de --> bde
```

The career paths are organized into two main tracks:

1. **Data Science Track**: Progressing from Data Scientist to Machine Learning specialist to Deep Learning expert
2. **Data Engineering Track**: Advancing from Data Engineer to Big Data Engineer

Both tracks share the common foundation of fundamental AI knowledge.

Sources: [images/intro.xml:28-53](), [images/intro.svg:28-53]()

## Roadmap Structure and Implementation

Each career path is represented by a dedicated SVG roadmap file in the project repository:

| Career Path | Implementation File |
|-------------|---------------------|
| Introduction | images/intro.svg |
| Fundamentals | images/fundamentals.svg |
| Data Science | images/datascience.svg |
| Machine Learning | images/machine_learning.svg |
| Deep Learning | images/deep_learning.svg |
| Data Engineer | images/data_engineer.svg |
| Big Data Engineer | images/big_data_engineer.svg |

These SVG files are embedded in the project's README.md and also available as standalone resources. They serve as visual guides outlining the key concepts, tools, and skills required for each specialization.

```mermaid
graph TD
    readme["README.md"]
    img["images/ directory"]
    
    intro["intro.svg"]
    fund["fundamentals.svg"]
    ds["datascience.svg"]
    ml["machine_learning.svg"]
    dl["deep_learning.svg"]
    de["data_engineer.svg"]
    bde["big_data_engineer.svg"]
    
    readme --- img
    img --- intro
    img --- fund
    img --- ds
    img --- ml
    img --- dl
    img --- de
    img --- bde
```

Sources: [readme.md:33-87]()

## Individual Career Path Content

Each career path roadmap contains detailed information about:

1. **Core Knowledge Domains**: Fundamental concepts that form the theoretical basis
2. **Technical Skills**: Specific tools, languages, and frameworks
3. **Specialized Techniques**: Methods and approaches specific to each field
4. **Recommended Resources**: Learning materials and references

The roadmaps use a consistent visual language to differentiate between:
- Personal recommendations (highlighted elements)
- Available options (standard elements)

This distinction helps users prioritize their learning journey while still being aware of alternative approaches.

Sources: [images/intro.svg:18-27](), [readme.md:31-87]()

## Interactive Access

While the repository contains static SVG versions of the roadmaps, an interactive version with clickable links is available on the project website. This interactive version provides additional context and resources for each roadmap element.

Sources: [readme.md:21-23]()

## Usage Guidelines

The roadmaps are designed as navigational tools rather than prescriptive paths. As noted in the project disclaimer, users should focus on understanding why specific tools or techniques are suited for particular problems rather than simply following trends.

The roadmaps help to:
1. Identify knowledge gaps
2. Plan learning progression
3. Understand relationships between different AI domains
4. Discover key technologies and concepts in each specialization

Sources: [readme.md:29-31]()

## Progression Recommendations

Based on the roadmap structure, the recommended progression for newcomers to AI is:

1. Master the universal requirements (Git, Papers With Code, etc.)
2. Build a strong foundation with the Fundamentals roadmap
3. Choose between the Data Science or Data Engineering track based on interests and goals
4. Progress systematically through more specialized domains (Machine Learning, Deep Learning, or Big Data Engineering)

This staged approach ensures a solid understanding of core concepts before tackling more advanced specializations.

Sources: [images/intro.svg:121-146](), [images/intro.xml:121-146]()

---

