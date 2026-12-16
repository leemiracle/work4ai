<!-- source: DeepWiki mcp.deepwiki.com · repo jbhuang0604/awesome-computer-vision · page 6 Research and Academic Resources · fetched 2026-11-19 -->

# Research and Academic Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the academic research infrastructure within the awesome-computer-vision repository, including conference papers, survey literature, academic genealogy, and research benchmarking resources. The focus is on scholarly publications, peer-reviewed literature, and academic community resources that support computer vision research.

For educational materials like books and courses, see [Learning Resources](#3). For datasets used in research evaluation, see [Datasets and Benchmarks](#5).

## Overview

The research and academic resources in this repository serve as a comprehensive gateway to computer vision literature and academic community information. These resources are primarily organized within the Papers section and supported by academic genealogy data.

```mermaid
graph TB
    subgraph "Research Resource Organization"
        PAPERS["Papers Section<br/>[README.md:180-194]"]
        TALKS["Conference Talks<br/>[README.md:208-217]"] 
        GENEALOGY["Academic Genealogy<br/>[people.md]"]
        TUTORIALS["Academic Tutorials<br/>[README.md:198-280]"]
    end
    
    subgraph "Conference Papers Web Resources"
        CVPAPERS["CVPapers<br/>[README.md:183]"]
        SIGGRAPH["SIGGRAPH Papers<br/>[README.md:184]"]
        NIPS["NIPS Proceedings<br/>[README.md:185]"]
        CVFOUNDATION["CV Foundation<br/>[README.md:186]"]
    end
    
    subgraph "Survey and Review Literature" 
        VISIONBIB["Visionbib Surveys<br/>[README.md:191]"]
        FOUNDATIONS["Foundations & Trends<br/>[README.md:192]"]
        REFERENCE["CV Reference Guide<br/>[README.md:193]"]
    end
    
    PAPERS --> CVPAPERS
    PAPERS --> SIGGRAPH  
    PAPERS --> NIPS
    PAPERS --> CVFOUNDATION
    PAPERS --> VISIONBIB
    PAPERS --> FOUNDATIONS
    PAPERS --> REFERENCE
    
    TALKS --> PAPERS
    GENEALOGY --> PAPERS  
    TUTORIALS --> PAPERS
```

Sources: [README.md:180-194](), [README.md:5]()

## Conference Papers and Proceedings

The repository provides curated access to major computer vision and machine learning conference proceedings through web-based resources.

### Primary Conference Resources

| Resource | Coverage | Location in Code |
|----------|----------|------------------|
| CVPapers | Computer vision papers on the web | [README.md:183]() |
| SIGGRAPH Papers | Graphics papers on the web | [README.md:184]() |
| NIPS Proceedings | NIPS papers on the web | [README.md:185]() |
| Computer Vision Foundation | Open access CV papers | [README.md:186]() |

### Academic Bibliography and Indexing

The repository includes specialized bibliography resources:

- **Annotated Computer Vision Bibliography** - Keith Price (USC) comprehensive CV bibliography [README.md:187]()
- **Conference Calendar** - Computer Image Analysis and Computer Vision conference tracking [README.md:188]()

```mermaid
graph LR
    subgraph "Conference Paper Access Flow"
        USER["Researcher"]
        PAPERS_SECTION["Papers Section<br/>[README.md:180]"]
        
        subgraph "Web Resources"
            CVPAPERS_WEB["CVPapers Web Portal"]
            SIGGRAPH_WEB["SIGGRAPH Papers Portal"] 
            NIPS_WEB["NIPS Proceedings Portal"]
            CVF_WEB["CV Foundation Portal"]
        end
        
        subgraph "Bibliography Tools"
            ANNOTATED_BIB["Annotated Bibliography<br/>Keith Price USC"]
            CONF_CALENDAR["Conference Calendar<br/>USC"]
        end
    end
    
    USER --> PAPERS_SECTION
    PAPERS_SECTION --> CVPAPERS_WEB
    PAPERS_SECTION --> SIGGRAPH_WEB
    PAPERS_SECTION --> NIPS_WEB  
    PAPERS_SECTION --> CVF_WEB
    PAPERS_SECTION --> ANNOTATED_BIB
    PAPERS_SECTION --> CONF_CALENDAR
```

Sources: [README.md:182-188]()

## Survey Papers and Review Literature

Survey papers provide comprehensive reviews of computer vision subfields and are organized in a dedicated subsection.

### Survey Paper Resources

The survey paper collection includes three primary sources:

1. **Visionbib Survey Paper List** - Comprehensive survey paper database [README.md:191]()
2. **Foundations and Trends® in Computer Graphics and Vision** - Academic publication series [README.md:192]()
3. **Computer Vision: A Reference Guide** - Springer reference work [README.md:193]()

These resources serve different research needs:
- Visionbib provides broad survey coverage across CV topics
- Foundations and Trends offers in-depth technical reviews
- The Reference Guide provides structured knowledge organization

Sources: [README.md:190-193]()

## Recent Conference Talks and Presentations

The repository maintains links to recent conference presentations from major computer vision venues.

### Conference Talk Archive

Recent conference talks are organized chronologically:

```mermaid
graph TD
    subgraph "Conference Talk Timeline"
        CVPR2015["CVPR 2015<br/>[README.md:209]"] 
        ECCV2014["ECCV 2014<br/>[README.md:210]"]
        CVPR2014["CVPR 2014<br/>[README.md:211]"]
        ICCV2013["ICCV 2013<br/>[README.md:212]"]
        ICML2013["ICML 2013<br/>[README.md:213]"]
        CVPR2013["CVPR 2013<br/>[README.md:214]"]
        ECCV2012["ECCV 2012<br/>[README.md:215]"]
        ICML2012["ICML 2012<br/>[README.md:216]"]
        CVPR2012["CVPR 2012<br/>[README.md:217]"]
    end
    
    subgraph "Access Patterns"
        RECENT["Recent Conference Talks<br/>[README.md:208]"]
        VIDEO_LECTURES["Video Lecture Platforms"]
        TECH_TALKS["TechTalks.tv Integration"]
    end
    
    RECENT --> CVPR2015
    RECENT --> ECCV2014  
    RECENT --> CVPR2014
    RECENT --> ICCV2013
    RECENT --> ICML2013
    RECENT --> CVPR2013
    RECENT --> ECCV2012
    RECENT --> ICML2012
    RECENT --> CVPR2012
    
    CVPR2015 --> VIDEO_LECTURES
    ECCV2014 --> VIDEO_LECTURES
    CVPR2014 --> TECH_TALKS
    ICCV2013 --> TECH_TALKS
```

Sources: [README.md:208-217]()

## Academic Community and Genealogy Integration

The research resources are complemented by academic genealogy information that provides context about researcher relationships and knowledge transmission.

### Academic Genealogy System

The academic genealogy component is referenced in the main README and implemented in a separate file:

- **Academic Genealogy Reference** - Links to people.md for genealogy information [README.md:5]()
- **People Database** - Contains advisor-advisee relationships and institutional affiliations

```mermaid
graph TB
    subgraph "Academic Context Integration"
        README_MAIN["README.md Main File"]
        PEOPLE_DB["people.md Database"]
        
        subgraph "Research Context"
            PAPERS_REF["Papers Section<br/>[README.md:180-194]"]
            GENEALOGY_REF["Genealogy Reference<br/>[README.md:5]"]
        end
        
        subgraph "Community Information"
            ADVISOR_RELATIONSHIPS["Advisor-Advisee Relationships"]
            INSTITUTIONAL_AFFILIATIONS["Institutional Connections"] 
            RESEARCH_LINEAGES["Research Lineages"]
        end
    end
    
    README_MAIN --> GENEALOGY_REF
    GENEALOGY_REF --> PEOPLE_DB
    PEOPLE_DB --> ADVISOR_RELATIONSHIPS
    PEOPLE_DB --> INSTITUTIONAL_AFFILIATIONS  
    PEOPLE_DB --> RESEARCH_LINEAGES
    
    PAPERS_REF -.-> GENEALOGY_REF
    ADVISOR_RELATIONSHIPS -.-> PAPERS_REF
```

Sources: [README.md:5](), [README.md:180-194]()

## Research Benchmarking and Evaluation Resources

While detailed datasets are covered in [Datasets and Benchmarks](#5), the academic resources section provides evaluation frameworks and benchmark suites specifically for research assessment.

### Evaluation Frameworks

The research evaluation infrastructure includes:

- **Computer Vision Foundation Open Access** - Provides standardized evaluation protocols [README.md:186]()
- **Conference Calendar Integration** - Tracks benchmark deadlines and evaluation cycles [README.md:188]()
- **Survey Paper Guidance** - Benchmarking methodologies in survey literature [README.md:191-193]()

This creates a comprehensive ecosystem where researchers can access both the literature and the evaluation tools needed for comparative studies.

Sources: [README.md:186-188](), [README.md:191-193]()

---

