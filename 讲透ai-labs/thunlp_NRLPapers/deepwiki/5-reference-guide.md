<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/NRLPapers · page 5 Reference Guide · fetched 2026-11-19 -->

# Reference Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nrl.bib](nrl.bib)
- [nrl.enl](nrl.enl)

</details>



This document provides a comprehensive explanation of the reference systems used in the NRLPapers repository. It covers the structure and organization of the bibliography files and database that catalog research papers in Network Representation Learning (NRL) and Network Embedding (NE). For information about specific NRL models, see [Network Embedding Models](#2).

## 1. Reference System Overview

The NRLPapers repository maintains a comprehensive collection of research references through two primary files:

1. `nrl.bib` - A BibTeX format bibliography file containing structured citations
2. `nrl.enl` - An EndNote Library file providing reference database functionality

These files work together to provide a complete reference system for researchers in the field of Network Representation Learning.

### Reference System Architecture

```mermaid
flowchart TB
    subgraph "Reference System"
        BIB["nrl.bib\n(BibTeX Bibliography)"]
        ENL["nrl.enl\n(EndNote Library)"]
    end
    
    subgraph "Input"
        Papers["Research Papers"]
    end
    
    subgraph "Output/Usage"
        Cat["Categorization"]
        Cite["Citations"]
        Meta["Metadata Access"]
    end
    
    Papers --> BIB
    Papers --> ENL
    BIB --> Cat
    BIB --> Cite
    ENL --> Meta
```

Sources: [nrl.bib:1-516](), [nrl.enl:1-70]()

## 2. BibTeX Bibliography (nrl.bib)

The `nrl.bib` file serves as the primary bibliography repository, using the BibTeX format to catalog research papers in a structured manner. This format is widely used in academic publishing and is compatible with various reference management tools.

### 2.1 BibTeX Entry Structure

Each entry in the BibTeX file follows this general structure:

```mermaid
classDiagram
    class "BibTeX Entry" {
        +EntryType (InProceedings, Article)
        +CitationKey (e.g., perozzi2014deepwalk)
        +Required Fields
        +Optional Fields
    }
    
    class "Required Fields" {
        +Author
        +Title
        +Booktitle/Journal
        +Year
    }
    
    class "Optional Fields" {
        +Pages
        +Volume
        +Number
        +Organization
        +URL
    }
    
    "BibTeX Entry" *-- "Required Fields"
    "BibTeX Entry" *-- "Optional Fields"
```

Sources: [nrl.bib:5-11](), [nrl.bib:52-58]()

### 2.2 Example BibTeX Entry

Below is an example of a typical entry in the `nrl.bib` file:

```
@InProceedings{perozzi2014deepwalk,
  Title                    = {Deepwalk: Online learning of social representations},
  Author                   = {Perozzi, Bryan and Al-Rfou, Rami and Skiena, Steven},
  Booktitle                = {Proceedings of KDD},
  Year                     = {2014},
  Pages                    = {701--710}
}
```

This entry represents the DeepWalk paper, which is a foundational work in network representation learning. The citation key `perozzi2014deepwalk` is constructed from the first author's last name, publication year, and a descriptive word.

Sources: [nrl.bib:52-58]()

### 2.3 Bibliography Organization

The papers in the bibliography are organized chronologically and by type. They include various categories of network embedding models:

| Paper Category | Example Papers | Years |
|----------------|----------------|-------|
| Basic Models | DeepWalk, LINE, node2vec | 2014-2016 |
| Attributed Networks | TADW, ANRL, DANE | 2015-2017 |
| Dynamic Networks | DynamicTriad, TIMERS | 2017-2018 |
| Heterogeneous Networks | metapath2vec, HIN2Vec | 2017-2018 |
| Bipartite Networks | BINE, BiNE | 2018 |
| Directed Networks | ATP, HOPE, SIDE | 2016-2018 |
| Surveys and Reviews | Hamilton et al., Goyal & Ferrara | 2017-2018 |

Sources: [nrl.bib:5-255]()

## 3. EndNote Library (nrl.enl)

The `nrl.enl` file provides an alternative reference format as an EndNote Library. This format offers additional functionality for reference management and enables integration with the EndNote software ecosystem.

### 3.1 EndNote Library Structure

```mermaid
flowchart TD
    subgraph "EndNote Library (nrl.enl)"
        Records["Reference Records"]
        Fields["Entry Fields"]
        Index["Record Indexes"]
    end
    
    Records -- "contains" --> Fields
    Records -- "organized by" --> Index
    
    subgraph "Fields"
        Auth["Author"]
        Year["Year"]
        Title["Title"]
        Venue["Conference/Journal"]
        URL["URL"]
        Add["Additional Metadata"]
    end
    
    Fields -- "includes" --> Auth
    Fields -- "includes" --> Year
    Fields -- "includes" --> Title
    Fields -- "includes" --> Venue
    Fields -- "includes" --> URL
    Fields -- "includes" --> Add
```

Sources: [nrl.enl:1-70]()

### 3.2 Reference Database Features

The EndNote Library provides several advantages as a reference database:

1. **Structured Fields**: Each reference includes structured fields for authors, title, year, publication venue, and URL
2. **Indexing**: The database includes indexes for faster searching, particularly by year
3. **Metadata**: Additional metadata about papers can be stored and retrieved
4. **Software Integration**: Direct integration with EndNote reference management software
5. **Data Exchange**: Ability to import and export references in various formats

Sources: [nrl.enl:52-70]()

## 4. Cross-Reference Between Systems

The bibliography and reference database are synchronized, containing the same set of papers but in different formats for different use cases.

### 4.1 Reference System Mapping

```mermaid
flowchart LR
    subgraph "BibTeX (nrl.bib)"
        BibEntry["@InProceedings{key,...}"]
        BibFields["Title\nAuthor\nBooktitle\nYear\nPages"]
    end
    
    subgraph "EndNote (nrl.enl)"
        ENLRecord["Reference Record"]
        ENLFields["id\nauthor\nyear\ntitle\nsecondary_title\nurl"]
    end
    
    BibEntry -- "maps to" --> ENLRecord
    BibFields -- "corresponds to" --> ENLFields
    
    subgraph "Paper Categories in README"
        BasicModels["Basic Models"]
        AttributedModels["Attributed Networks"]
        DynamicModels["Dynamic Networks"]
        HeterogeneousModels["Heterogeneous Networks"]
    end
    
    BibEntry -- "categorized as" --> BasicModels
    BibEntry -- "categorized as" --> AttributedModels
    BibEntry -- "categorized as" --> DynamicModels
    BibEntry -- "categorized as" --> HeterogeneousModels
```

Sources: [nrl.bib:1-516](), [nrl.enl:1-70]()

### 4.2 Chronological Organization

The references in both systems are also organized chronologically, reflecting the evolution of NRL methods over time:

```mermaid
flowchart LR
    %% 2014 Papers
    subgraph "2014"
        DeepWalk["DeepWalk (Perozzi et al.)"]
        Jacob["Jacob et al."]
    end
    
    %% 2015 Papers
    subgraph "2015"
        LINE["LINE (Tang et al.)"]
        GraRep["GraRep (Cao et al.)"]
        PTE["PTE (Tang et al.)"]
        TADW["TADW (Yang et al.)"]
    end
    
    %% 2016 Papers
    subgraph "2016"
        node2vec["node2vec (Grover & Leskovec)"]
        SDNE["SDNE (Wang et al.)"]
        ATP["ATP (Ou et al.)"]
    end
    
    %% 2017 Papers
    subgraph "2017"
        GCN["GCN (Kipf & Welling)"]
        metapath2vec["metapath2vec (Dong et al.)"]
        struc2vec["struc2vec (Ribeiro et al.)"]
        CANE["CANE (Tu et al.)"]
    end
    
    %% 2018 Papers
    subgraph "2018"
        SIDE["SIDE (Kim et al.)"]
        GraphGAN["GraphGAN (Wang et al.)"]
        TIMERS["TIMERS (Zhang et al.)"]
    end
    
    %% Timeline progression
    DeepWalk --> LINE
    LINE --> node2vec
    node2vec --> GCN
    GCN --> GraphGAN
```

Sources: [nrl.bib:13-466]()

## 5. Using the Reference System

### 5.1 Finding References

To find specific references in the repository:

1. **By Year**: References are organized chronologically, making it easy to find papers from a specific year
2. **By Author**: Author names can be searched in both `nrl.bib` and `nrl.enl`
3. **By Model Type**: The README.md file categorizes papers by model type, which can then be found in the bibliography
4. **By Venue**: Papers are categorized by publication venue (conference/journal)

### 5.2 Citing Papers

The BibTeX format in `nrl.bib` allows for direct citation of papers in academic documents using LaTeX. The citation keys follow the format `authorYEARkeyword`, such as `perozzi2014deepwalk` or `grover2016node2vec`.

### 5.3 Accessing Implementation Links

Some bibliography entries include URLs to implementation repositories. For example:

| Paper | Implementation URL |
|-------|-------------------|
| DeepWalk | https://github.com/phanein/deepwalk |
| node2vec | https://github.com/aditya-grover/node2vec |
| LINE | https://github.com/tangjianpku/LINE |
| TADW | https://github.com/thunlp/tadw |
| GCN | https://github.com/tkipf/gcn |

Sources: [nrl.bib:5-197](), [nrl.enl:1-70]()

## 6. Bibliography Statistics

The reference collection in the NRLPapers repository provides comprehensive coverage of the NRL field. Here are some statistics about the bibliography:

| Category | Count |
|----------|-------|
| Total Papers | ~100 |
| Publication Years | 2014-2018 |
| Publication Venues | KDD, ICLR, WWW, AAAI, IJCAI, CIKM, WSDM, etc. |
| Model Types | Basic, Attributed, Dynamic, Heterogeneous, etc. |
| Survey Papers | 4 |

Sources: [nrl.bib:1-516]()

## 7. Integration with Repository Structure

The reference system is integrated with the overall structure of the NRLPapers repository as follows:

```mermaid
flowchart TB
    subgraph "NRLPapers Repository"
        README["README.md\n(Categorization)"]
        BIB["nrl.bib\n(Bibliography)"]
        ENL["nrl.enl\n(Reference Database)"]
    end
    
    subgraph "Usage Patterns"
        Find["Find Papers by Category"]
        Cite["Cite Papers in Research"]
        Impl["Access Implementations"]
        History["Trace Evolution of NRL"]
    end
    
    README -- "lists papers in" --> BIB
    README -- "references" --> ENL
    
    BIB -- "enables" --> Find
    BIB -- "enables" --> Cite
    BIB -- "provides" --> Impl
    ENL -- "enables" --> Find
    ENL -- "supports" --> History
```

Sources: [nrl.bib:1-516](), [nrl.enl:1-70]()

## 8. Conclusion

The reference system in the NRLPapers repository provides a comprehensive catalog of research in Network Representation Learning. Through the `nrl.bib` BibTeX file and `nrl.enl` EndNote Library, researchers can easily find, cite, and track papers in this rapidly evolving field. The system is organized to facilitate access to papers by year, author, model type, and publication venue.

---

