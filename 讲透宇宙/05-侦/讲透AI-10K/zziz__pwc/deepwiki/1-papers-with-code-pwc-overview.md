<!-- source: DeepWiki mcp.deepwiki.com · repo zziz/pwc · page 1 Papers With Code (PWC) Overview · fetched 2026-11-19 -->

# Papers With Code (PWC) Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/README.md](src/README.md)

</details>



## Purpose and Scope

Papers With Code (PWC) is a curated collection of machine learning papers with their associated code implementations. The repository serves as a central resource for researchers and practitioners to discover machine learning papers along with their corresponding GitHub repositories, organized chronologically and ranked by GitHub stars to highlight popular implementations. 

For information about contributing to the repository, see [Contributing to PWC](#4). For specific details about the data structure, see [Data Management](#3).

## Repository Structure

PWC is structured as a simple yet effective system centered around two main components: the main display interface (README.md) and the underlying data source (src/pwc.csv).

```mermaid
graph TD
    subgraph "PWC Repository Structure"
        README["README.md - Main Interface"]
        PWC_CSV["src/pwc.csv - Data Source"]
        CONTRIBUTING["CONTRIBUTING.md"]
        SRC_README["src/README.md"]
        HEADER["src/asset/header.jpg"]
        
        PWC_CSV -->|"populates"| README
        CONTRIBUTING -->|"guides contributions to"| README
        CONTRIBUTING -->|"guides contributions to"| PWC_CSV
        SRC_README -->|"documents"| PWC_CSV
    end
    
    USERS(["Users/Researchers"])
    GITHUB(["GitHub Metrics"])
    
    USERS -->|"browse papers"| README
    USERS -->|"reference implementations"| README
    GITHUB -->|"provides star counts"| PWC_CSV
```

Sources: [README.md:1-11](), [src/README.md:1-6]()

### Core Components

| Component | Purpose | Description |
|-----------|---------|-------------|
| README.md | Main Display Interface | Presents papers in chronological tables organized by year with links to papers and code repositories |
| src/pwc.csv | Data Source | Contains structured data about each paper including title, conference, year, repository link, and GitHub metrics |
| CONTRIBUTING.md | Contribution Guidelines | Provides instructions for adding new papers or updating existing entries |
| src/README.md | Source Documentation | Describes the raw data and maintenance approach |

Sources: [README.md:1-11](), [src/README.md:1-6]()

## Paper Organization System

PWC organizes machine learning papers primarily by year and secondarily by GitHub stars, creating a chronological listing that highlights both recent and popular research implementations.

```mermaid
flowchart TD
    subgraph "Paper Organization"
        PAPERS["Machine Learning Papers"]
        
        PAPERS --> YEAR{"Organized by Year"}
        PAPERS --> CONF{"Categorized by Conference"}
        PAPERS --> STARS{"Ranked by GitHub Stars"}
        
        YEAR --> Y2018["2018"]
        YEAR --> Y2017["2017"]
        YEAR --> Y2016["2016"]
        YEAR --> Y2015["2015"]
        YEAR --> Y2014["2014"]
        YEAR --> YOLDER["2013 and older"]
        
        CONF --> NIPS["NIPS/NeurIPS"]
        CONF --> CVPR["CVPR"]
        CONF --> ICCV["ICCV"]
        CONF --> ICML["ICML"]
        CONF --> ECCV["ECCV"]
        
        STARS --> HIGHER["Higher ranking"]
        STARS --> LOWER["Lower ranking"]
    end
```

Sources: [README.md:6-12](), [README.md:13-450]()

### Chronological Organization

Papers are primarily organized by publication year, with the most recent years appearing first in the README. This allows users to quickly find the latest research, with sections for each year (2018, 2017, 2016, etc.).

Within each year section, papers are presented in a consistent tabular format:

| Title | Conference | Code | Stars |
|-------|------------|------|-------|
| Paper Title | Conference Name | Link to Code Repository | GitHub Star Count |

Sources: [README.md:13-16]()

### GitHub Star Ranking

One of the most distinctive features of PWC is the ranking of paper implementations by GitHub stars. This provides a community-driven metric of popularity and potentially the quality or usefulness of implementations.

For example, in the 2018 section, papers are listed with their star counts in descending order, highlighting the most popular implementations first:

```
Video-to-Video Synthesis (NIPS) - 5578 stars
Deep Image Prior (CVPR) - 3736 stars
StarGAN (CVPR) - 3405 stars
...
```

This star-based ranking helps users quickly identify widely-used implementations that may be more mature, better documented, or more actively maintained.

Sources: [README.md:16-450]()

## Data Management

The PWC repository uses a straightforward data management approach with a CSV file as the primary data store.

```mermaid
graph TD
    subgraph "Data Flow in PWC"
        RAW["Research Papers with Code"]
        CSV["src/pwc.csv"]
        README["README.md"]
        
        RAW -->|"Paper metadata\nCode repository\nGitHub metrics"| CSV
        CSV -->|"Structured data\ntransformation"| README
    end
    
    subgraph "CSV Data Structure"
        TITLE["Paper Title"]
        LINK["Paper Link"]
        CONF["Conference"]
        YEAR["Publication Year"]
        REPO["Repository Link"]
        STARS["Repository Stars"]
        UPDATE["Last Update"]
    end
    
    CSV --- TITLE & LINK & CONF & YEAR & REPO & STARS & UPDATE
```

Sources: [src/README.md:1-6](), [README.md:16-450]()

### CSV Data Structure

The `src/pwc.csv` file contains all the raw data that populates the main README.md file. As described in the src/README.md file, this dataset is regularly updated and includes all papers and their metadata.

The CSV likely contains the following fields:
- Paper title
- Link to the paper
- Conference name
- Publication year
- Link to the code repository
- GitHub star count
- Last update timestamp

This structured approach allows for easy maintenance, sorting, and filtering of the paper collection.

Sources: [src/README.md:5-6]()

## User Interaction Model

PWC is designed to facilitate easy discovery and access to machine learning papers with code implementations.

```mermaid
graph LR
    subgraph "User Types"
        RESEARCHER["ML Researcher"]
        PRACTITIONER["ML Practitioner"]
        CONTRIBUTOR["Project Contributor"]
    end
    
    subgraph "User Actions"
        BROWSE["Browse by Year"]
        FILTER["Filter by Conference"]
        SORT["Sort by GitHub Stars"]
        ACCESS["Access Code Repository"]
        READ["Read Paper"]
        SUGGEST["Suggest New Papers"]
    end
    
    subgraph "PWC Components"
        README["README.md"]
        CSV["src/pwc.csv"]
        CONTRIB["CONTRIBUTING.md"]
    end
    
    RESEARCHER -->|"uses"| BROWSE & FILTER & READ
    PRACTITIONER -->|"uses"| BROWSE & SORT & ACCESS
    CONTRIBUTOR -->|"follows"| CONTRIB
    
    BROWSE & FILTER & SORT -->|"interacts with"| README
    SUGGEST -->|"updates"| CSV
    CSV -->|"provides data for"| README
```

Sources: [README.md:6-11](), [README.md:13-450]()

### Key Features for Users

1. **Year-based Navigation**: Quick links at the top of the README.md allow users to jump to specific years
   ```
   [2018] | [2017] | [2016] | [2015] | [2014] | [2013]
   ```

2. **Tabular Paper Listings**: Consistent table format makes it easy to scan through papers

3. **Direct Links**: Links to both the original paper and the code implementation

4. **Star Metrics**: GitHub star counts provide an immediate indicator of implementation popularity

5. **Contribution Mechanism**: Users can suggest new papers through the issues section

Sources: [README.md:6-11](), [README.md:13-450]()

## Updates and Maintenance

The repository is actively maintained with regular updates, as indicated in the README:

> This work is in continuous progress and update. We are adding new PWC everyday!

The update process appears to involve:
1. Adding new papers to the src/pwc.csv file
2. Updating star counts for existing repositories
3. Regenerating or updating the README.md file with the latest data
4. Adding new conference categories as requested by users

Sources: [README.md:9-11]()

## Summary

Papers With Code (PWC) provides a valuable resource for the machine learning community by connecting research papers with their code implementations in an organized, star-ranked format. Its simple yet effective structure makes it easy for researchers and practitioners to discover and utilize state-of-the-art machine learning techniques across various conferences and years.

The chronological organization combined with popularity metrics creates a unique browsing experience that highlights both recent and widely-adopted implementations, facilitating research reproducibility and practical application of machine learning advances.

---

