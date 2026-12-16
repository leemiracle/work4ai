<!-- source: DeepWiki mcp.deepwiki.com · repo jbhuang0604/awesome-computer-vision · page 7 Academic Community and Genealogy · fetched 2026-11-19 -->

# Academic Community and Genealogy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [people.md](people.md)

</details>



This document covers the academic genealogy and community relationship data maintained in the awesome-computer-vision repository. The genealogy system tracks advisor-advisee relationships within the computer vision research community, providing context about knowledge transmission and institutional connections across generations of researchers.

For information about educational resources and learning materials, see [Learning Resources](#3). For research papers and publications, see [Research and Academic Resources](#6).

## Purpose and Data Sources

The academic genealogy system serves as a knowledge map of the computer vision research community, documenting the relationships between advisors and their students across major universities and research institutions. This genealogical data helps researchers understand the intellectual lineages and knowledge transfer patterns that have shaped the field.

The system draws from two primary external sources:

| Source | Description | Coverage |
|--------|-------------|----------|
| Computer Vision Genealogy Project | Specialized project tracking CV researcher relationships | Computer vision specific lineages |
| Mathematics Genealogy Project | Broader mathematical genealogy database | Mathematical foundations and cross-disciplinary connections |

**Sources:** [people.md:5-7]()

## File Structure and Organization

The genealogy data is maintained in a single markdown file with a hierarchical structure representing academic lineages:

```mermaid
graph TD
    subgraph "people.md Structure"
        HEADER["Header Section<br/>Sources and Instructions"]
        LINEAGES["Academic Lineages<br/>Hierarchical Trees"]
        NODES["Individual Researchers<br/>Name, Affiliation, Current Position"]
    end
    
    subgraph "Data Sources"
        CV_GENEALOGY["Computer Vision<br/>Genealogy Project"]
        MATH_GENEALOGY["Mathematics<br/>Genealogy Project"]
    end
    
    subgraph "External References"
        PERSONAL_PAGES["Personal Websites"]
        INSTITUTIONAL_PAGES["University Lab Pages"]
        COMPANY_PROFILES["Company Research Profiles"]
    end
    
    CV_GENEALOGY --> HEADER
    MATH_GENEALOGY --> HEADER
    HEADER --> LINEAGES
    LINEAGES --> NODES
    NODES --> PERSONAL_PAGES
    NODES --> INSTITUTIONAL_PAGES
    NODES --> COMPANY_PROFILES
```

**Sources:** [people.md:1-8]()

## Major Academic Lineages

The genealogy system organizes researchers into major academic trees rooted in foundational figures. Each lineage represents a chain of knowledge transmission through formal advisor-advisee relationships:

### Primary Academic Trees

```mermaid
graph TD
    subgraph "Kanade Lineage"
        KANADE["Takeo Kanade<br/>(CMU)"]
    end
    
    subgraph "Adelson Lineage"
        ADELSON["Edward Adelson<br/>(MIT)"]
        FREEMAN["William T. Freeman<br/>(MIT)"]
        SIMONCELLI["Eero Simoncelli<br/>(NYU)"]
        WEISS["Yair Weiss<br/>(Hebrew University)"]
        
        ADELSON --> FREEMAN
        ADELSON --> SIMONCELLI
        ADELSON --> WEISS
    end
    
    subgraph "Binford Lineage"
        BINFORD["Thomas Binford<br/>(Stanford)"]
        MALIK["Jitendra Malik<br/>(UC Berkeley)"]
        LOWE["David Lowe<br/>(UBC)"]
        BROOKS["Rodney Brooks<br/>(MIT)"]
        
        BINFORD --> MALIK
        BINFORD --> LOWE
        BINFORD --> BROOKS
    end
    
    subgraph "Rosenfeld Lineage"
        ROSENFELD["Azriel Rosenfeld<br/>(University of Maryland)"]
        AHUJA["Narendra Ahuja<br/>(UIUC)"]
        CHELLAPPA["Rama Chellappa<br/>(University of Maryland)"]
        DAVIS["Larry S. Davis<br/>(University of Maryland)"]
        
        ROSENFELD --> AHUJA
        ROSENFELD --> CHELLAPPA
        ROSENFELD --> DAVIS
    end
```

**Sources:** [people.md:10-96]()

### Industry Connections and Career Transitions

The genealogy data tracks researchers' career transitions from academia to industry, showing how academic knowledge flows into commercial applications:

```mermaid
graph LR
    subgraph "Academic Institutions"
        MIT["MIT"]
        CMU["Carnegie Mellon"]
        BERKELEY["UC Berkeley"]
        STANFORD["Stanford"]
    end
    
    subgraph "Industry Research Labs"
        GOOGLE["Google Research"]
        FACEBOOK["Facebook AI Research"]
        ADOBE["Adobe Research"]
        MICROSOFT["Microsoft Research"]
        AMAZON["Amazon"]
    end
    
    subgraph "Researcher Career Paths"
        CE_LIU["Ce Liu<br/>(MIT → Google)"]
        MICHAEL_RUB["Michael Rubinstein<br/>(MIT → Google)"]
        PIOTR_DOLLAR["Piotr Dollár<br/>(UCSD → Facebook)"]
        ELI_SHECHTMAN["Eli Shechtman<br/>(Weizmann → Adobe)"]
    end
    
    MIT --> CE_LIU
    MIT --> MICHAEL_RUB
    CE_LIU --> GOOGLE
    MICHAEL_RUB --> GOOGLE
    
    BERKELEY --> PIOTR_DOLLAR
    PIOTR_DOLLAR --> FACEBOOK
    
    ADOBE --> ELI_SHECHTMAN
```

**Sources:** [people.md:17-18](), [people.md:49](), [people.md:88]()

## Genealogy Data Structure

Each researcher entry in the genealogy follows a consistent structure linking academic relationships to current positions:

| Component | Format | Example |
|-----------|--------|---------|
| Name | Full name with links | `[Takeo Kanade](http://www.ri.cmu.edu/person.html?person_id=136)` |
| Institution | Primary affiliation | `(CMU)` |
| Hierarchy | Indentation level | `*`, `   *`, `      *` for nested levels |
| Current Position | Updated affiliation | `(Google Research)` |

**Sources:** [people.md:10-157]()

### Hierarchical Representation

The file uses markdown list indentation to represent academic hierarchy:

```markdown
* [Advisor Name](link) (Institution)
   * [Student Name](link) (Current Institution)
      * [Student's Student Name](link) (Current Institution)
```

This structure creates visual trees showing multi-generational academic relationships and knowledge transmission paths.

**Sources:** [people.md:10-157]()

## Institutional Network Analysis

The genealogy data reveals key institutional hubs and knowledge transfer patterns:

### Major Academic Centers

```mermaid
graph TB
    subgraph "Primary Hubs"
        MIT_HUB["MIT<br/>Vision & Graphics"]
        CMU_HUB["Carnegie Mellon<br/>Robotics Institute"]
        BERKELEY_HUB["UC Berkeley<br/>Computer Vision"]
        STANFORD_HUB["Stanford<br/>Graphics & Vision"]
    end
    
    subgraph "Secondary Centers"
        MARYLAND["University of Maryland<br/>UMIACS"]
        UIUC["UIUC<br/>Vision Lab"]
        WASHINGTON["University of Washington<br/>Graphics & Imaging"]
        TORONTO["University of Toronto<br/>Machine Learning"]
    end
    
    subgraph "International Centers"
        HEBREW_UNIV["Hebrew University<br/>Jerusalem"]
        WEIZMANN["Weizmann Institute<br/>Israel"]
        INRIA["INRIA<br/>France"]
        KTH["KTH<br/>Sweden"]
    end
    
    MIT_HUB -.-> MARYLAND
    BERKELEY_HUB -.-> WASHINGTON
    STANFORD_HUB -.-> TORONTO
    MIT_HUB -.-> HEBREW_UNIV
    BERKELEY_HUB -.-> WEIZMANN
```

**Sources:** [people.md:10-157]()

## Community Maintenance

The genealogy data relies on community contributions for accuracy and completeness:

### Contribution Process

The file includes explicit instructions for community participation:

> "Please feel free to send pull requests to add new links or correct wrong ones."

This collaborative approach ensures the genealogy remains current as researchers change positions and new academic relationships form.

**Sources:** [people.md:3]()

### Data Quality Considerations

The genealogy system faces several maintenance challenges:

| Challenge | Impact | Mitigation |
|-----------|---------|------------|
| Career transitions | Outdated institutional affiliations | Community updates via pull requests |
| Missing relationships | Incomplete academic trees | Cross-referencing with external genealogy projects |
| Link maintenance | Broken personal/institutional URLs | Regular validation and community reporting |

The system's reliance on external sources (Computer Vision Genealogy Project and Mathematics Genealogy Project) provides authoritative backing for relationship data while community contributions handle current position updates.

**Sources:** [people.md:5-7]()

---

