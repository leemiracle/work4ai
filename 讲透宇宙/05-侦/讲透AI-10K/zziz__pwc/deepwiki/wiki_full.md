# Page: Papers With Code (PWC) Overview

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

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/README.md](src/README.md)
- [src/asset/header.jpg](src/asset/header.jpg)

</details>



## Purpose and Scope

This document provides a detailed overview of the Papers With Code (PWC) repository structure, explaining the organization of its files, their relationships, and how they collectively function to display a curated collection of machine learning papers with code implementations. For information about contributing to the repository, see [Contributing to PWC](#4).

## High-Level Repository Organization

The PWC repository has a simple yet effective structure that separates the presentation layer from the data storage layer.

```mermaid
graph TD
    subgraph "Repository Root"
        README["README.md\nMain paper listing"]
        CONTRIB["CONTRIBUTING.md\nContribution guidelines"]
        
        subgraph "src/ Directory"
            PWC_CSV["pwc.csv\nRaw data source"]
            SRC_README["README.md\nSource documentation"]
            
            subgraph "asset/ Directory"
                HEADER["header.jpg\nRepository header image"]
            end
        end
    end
    
    PWC_CSV -->|"populates"| README
    CONTRIB -->|"guides updates to"| README
    CONTRIB -->|"guides updates to"| PWC_CSV
    SRC_README -->|"documents"| PWC_CSV
```

Sources: [README.md:1-11](), [src/README.md:1-6]()

### Key Files and Their Purposes

| File Path | Purpose |
|-----------|---------|
| `README.md` | Main presentation layer displaying all papers organized by year and sorted by GitHub stars |
| `src/pwc.csv` | Raw data storage containing structured information about papers, repositories, and metrics |
| `CONTRIBUTING.md` | Guidelines for how to contribute new papers to the collection |
| `src/README.md` | Documentation for the source directory contents |
| `src/asset/header.jpg` | Visual header for the repository |

Sources: [README.md:1-11](), [src/README.md:1-6]()

## Data Storage Layer

The core data for all papers is stored in a single CSV file which serves as the source of truth for the repository.

### PWC.csv Structure

The `pwc.csv` file in the `src` directory contains structured metadata for each paper, including:

```mermaid
erDiagram
    PWC_CSV {
        string paper_title "Title of the research paper"
        string paper_link "URL to the published paper"
        string conference "Publishing conference (NIPS, CVPR, etc.)"
        int year "Publication year"
        string repository_link "GitHub repository URL"
        int stars "GitHub star count"
        date last_update "Date of last data update"
    }
```

Sources: [src/README.md:5]()

This CSV serves as the primary data source that powers the entire repository. As noted in the source documentation, "This dataset is regularly updated" to ensure it reflects the latest paper information and GitHub metrics.

## Presentation Layer

The main interface for users is the `README.md` file, which transforms the raw CSV data into a browsable, categorized list of papers.

### README.md Organization

The `README.md` file organizes papers chronologically by year, with each paper displayed in a table format:

```mermaid
graph TD
    subgraph "README.md"
        HEADER_IMAGE["Repository Header Image"]
        NAVIGATION["Year Navigation\n(2018|2017|2016|2015|2014|2013...)"]
        
        YEAR_2018["## 2018 Section"]
        YEAR_2017["## 2017 Section"]
        YEAR_2016["## 2016 Section"]
        
        PAPER_TABLE["Paper Table\n(Title|Conf|Code|Stars)"]
        
        HEADER_IMAGE --> NAVIGATION
        NAVIGATION --> YEAR_2018 & YEAR_2017 & YEAR_2016
        YEAR_2018 --> PAPER_TABLE
    end
```

Sources: [README.md:1-16]()

### Paper Entry Format

Each paper is represented as a row in a markdown table with specific columns:

| Column | Description | Example from README.md |
|--------|-------------|------------------------|
| Title | Paper title with link to the publication | `[Video-to-Video Synthesis](https://arxiv.org/abs/1808.06601)` |
| Conf | Conference where paper was published | `NIPS` |
| Code | Link to implementation | `[code](https://github.com/NVIDIA/vid2vid)` |
| Stars | GitHub star count | `5578` |

Sources: [README.md:14-20]()

## Data Flow and Relationships

The following diagram illustrates how data flows through the PWC repository system:

```mermaid
flowchart TD
    subgraph "External Sources"
        PAPERS["Research Papers"]
        REPOS["GitHub Repositories"]
        METRICS["GitHub Star Metrics"]
    end
    
    subgraph "PWC Repository"
        CSV["src/pwc.csv"]
        README["README.md"]
        CONTRIBUTE["CONTRIBUTING.md"]
    end
    
    PAPERS -->|"paper metadata"| CSV
    REPOS -->|"code links"| CSV
    METRICS -->|"star counts"| CSV
    
    CSV -->|"transforms into"| README
    CONTRIBUTE -->|"establishes process for"| CSV
    
    USERS(["Repository Users"])
    CONTRIBUTORS(["Repository Contributors"])
    
    USERS -->|"browse papers"| README
    CONTRIBUTORS -->|"follow"| CONTRIBUTE
    CONTRIBUTORS -->|"update"| CSV
```

Sources: [README.md:1-11](), [src/README.md:1-6]()

## Update Process

The repository follows a specific workflow for updates:

1. The `src/pwc.csv` file is the source of truth that gets updated with new papers, updated star counts, or corrections
2. These updates are then propagated to the `README.md` file
3. The repository is noted as being "in continuous progress and update" with "weekly updates pushed"

Contributors can suggest additions through GitHub issues, as mentioned in the README: "Use [this](https://github.com/zziz/pwc/issues/11) thread to request us your favorite conference to be added to our watchlist and to PWC list."

Sources: [README.md:9-11]()

## Repository Maintenance

The `src` directory contains all the raw data and code used to maintain the repository. As noted in the `src/README.md` file, the implementation is a work in progress, with plans to upload more components as the project reaches version 1.0.

The maintenance primarily revolves around regularly updating the `pwc.csv` dataset to include new papers and refreshed GitHub star counts, which are then displayed in the main `README.md`.

Sources: [src/README.md:1-5]()

---

# Page: Paper Organization System

# Paper Organization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/pwc.csv](src/pwc.csv)

</details>



This document describes how machine learning papers and their code implementations are organized within the Papers With Code (PWC) repository. The system provides a structured way to browse papers by year, conference, and popularity metrics, making it easy for researchers and practitioners to discover relevant research with available code implementations.

## Chronological Organization

The primary organization method in PWC is chronological, based on publication year. This structure is implemented in the README.md file which serves as the main user interface.

### Year-Based Structure

Papers are organized into chronological sections in the README.md:

```mermaid
graph TD
    subgraph "Chronological Organization"
        README["README.md Navigation Bar"]
        README --> Y2018["2018 Section"]
        README --> Y2017["2017 Section"]
        README --> Y2016["2016 Section"] 
        README --> Y2015["2015 Section"]
        README --> Y2014["2014 Section"]
        README --> Y2013["2013 Section"]
        
        Y2018 --> T2018["Table: Title | Conf | Code | Stars"]
        Y2017 --> T2017["Table: Title | Conf | Code | Stars"]
        Y2016 --> T2016["Table: Title | Conf | Code | Stars"]
    end
```

Each year section contains a markdown table showing papers published that year, with the most popular implementations (based on GitHub stars) appearing first.

Sources: [README.md:6-13](), [README.md:13-89]()

## Conference Categorization

Papers are tagged with their publishing conference, enabling filtering by research venue. This information appears in the "Conf" column of the tables in README.md.

### Major Conferences

The principal conferences represented in the repository include:

| Conference | Description | Research Focus |
|------------|-------------|----------------|
| NIPS/NeurIPS | Neural Information Processing Systems | General machine learning |
| CVPR | Conference on Computer Vision and Pattern Recognition | Computer vision |
| ICCV | International Conference on Computer Vision | Computer vision |
| ICML | International Conference on Machine Learning | General machine learning |
| ECCV | European Conference on Computer Vision | Computer vision |

```mermaid
graph TD
    subgraph "Conference Classification System"
        PAPER["Paper Entry"]
        PAPER --> CONF["conference Field in CSV"]
        
        CONF --> NIPS["NIPS/NeurIPS"]
        CONF --> CVPR["CVPR"]
        CONF --> ICCV["ICCV"]
        CONF --> ICML["ICML"]
        CONF --> ECCV["ECCV"]
        
        NIPS --> NIPS_TYPE["Neural Processing Papers"]
        CVPR --> CVPR_TYPE["Computer Vision Papers"]
        ICCV --> ICCV_TYPE["Computer Vision Papers"]
        ICML --> ICML_TYPE["Machine Learning Papers"]
        ECCV --> ECCV_TYPE["Computer Vision Papers"]
    end
```

While papers aren't physically grouped by conference in the README.md, the "Conf" field allows users to visually filter for papers from specific venues.

Sources: [README.md:14-15](), [src/pwc.csv:2-10]()

## GitHub Star Ranking System

A distinctive feature of PWC is the ranking of papers based on their associated code repositories' popularity, measured by GitHub stars. This metric helps users identify well-maintained, widely-used implementations.

### Star-Based Sorting

Within each year section, papers are sorted by their GitHub star count in descending order:

```mermaid
graph TD
    subgraph "GitHub Star Ranking Mechanism"
        CSV["src/pwc.csv (repo_star field)"]
        CSV --> SORT["Sort by stars (descending)"]
        
        SORT --> HIGH["High Star Count (>1000)"]
        SORT --> MED["Medium Star Count (100-1000)"]
        SORT --> LOW["Lower Star Count (<100)"]
        
        HIGH --> TOP["Top positions in README table"]
        MED --> MIDDLE["Middle positions in README table"]
        LOW --> BOTTOM["Lower positions in README table"]
    end
```

For example, in the 2018 section, we can see "Video-to-Video Synthesis" with 5578 stars at the top, followed by "Deep Image Prior" with 3736 stars, showing this descending order based on popularity.

Sources: [README.md:16-100](), [src/pwc.csv:6](), [README.md:16-25]()

## Data Structure and Storage

The raw data for the paper organization system is stored in a CSV file at `src/pwc.csv`. This structured format enables efficient parsing and presentation in the README.md.

### CSV Data Schema

Each row in the CSV represents a paper with its associated metadata:

| Field | Description | Example |
|-------|-------------|---------|
| paper_title | Title of the research paper | "Video-to-Video Synthesis" |
| paper_link | URL to the paper | "https://arxiv.org/abs/1808.06601" |
| conference | Publishing conference | "NIPS" |
| year | Publication year | "2018" |
| repo_link | URL to the GitHub repository | "https://github.com/NVIDIA/vid2vid" |
| repo_star | Number of GitHub stars | "5578" |
| last_update | Date when information was updated | "2019-01-02" |

```mermaid
flowchart TD
    subgraph "PWC Data Flow Architecture"
        RAW["Raw Paper Data"]
        CSV["src/pwc.csv"]
        README["README.md"]
        
        RAW -->|"Collected & Formatted"| CSV
        CSV -->|"Parsed & Formatted"| README
        
        subgraph "CSV Schema"
            TITLE["paper_title"]
            LINK["paper_link"]
            CONF["conference"]
            YEAR["year"]
            REPO["repo_link"]
            STARS["repo_star"]
            UPDATE["last_update"]
        end
        
        CSV --- TITLE & LINK & CONF & YEAR & REPO & STARS & UPDATE
        
        subgraph "README Structure"
            YEARS["Year Sections"]
            TABLES["Markdown Tables"]
            COLUMNS["Title | Conf | Code | Stars"]
        end
        
        README --- YEARS --> TABLES --> COLUMNS
    end
```

The CSV structure directly maps to the presentation in README.md, with each row becoming a table entry in the appropriate year section.

Sources: [src/pwc.csv:1-50](), [README.md:14-50]()

## Integrated Paper Organization System

The complete paper organization system integrates the chronological, conference-based, and star-based organization methods to provide a flexible view of machine learning papers and their implementations.

```mermaid
graph TD
    subgraph "Papers With Code Organization System"
        CSV["src/pwc.csv\nRaw Data Storage"]
        
        subgraph "Organization Methods"
            YEAR_ORG["Chronological\nOrganization"]
            CONF_ORG["Conference\nCategorization"]
            STAR_ORG["GitHub Star\nRanking"]
        end
        
        README["README.md\nUser Interface"]
        
        CSV -->|"Data Source"| YEAR_ORG & CONF_ORG & STAR_ORG
        YEAR_ORG & CONF_ORG & STAR_ORG -->|"Applied to"| README
        
        USER["Researcher or\nPractitioner"]
        
        README -->|"Browsed by"| USER
        USER -->|"Accesses"| PAPER["Research Paper"]
        USER -->|"Uses"| CODE["Code Implementation"]
    end
```

Sources: [README.md:1-100](), [src/pwc.csv:1-50]()

## Paper-to-Code Mapping System

The following diagram illustrates how research papers are mapped to their code implementations in the PWC system:

```mermaid
graph TD
    subgraph "Paper-to-Code Mapping Implementation"
        PAPER["Research Paper"]
        PAPER -->|"has metadata"| PAPER_META["paper_title, paper_link, conference, year"]
        
        REPO["GitHub Repository"]
        REPO -->|"has metrics"| REPO_META["repo_link, repo_star, last_update"]
        
        CSV["src/pwc.csv Row"]
        
        PAPER_META -->|"stored in"| CSV
        REPO_META -->|"stored in"| CSV
        
        CSV -->|"rendered as"| README_ROW["README.md Table Row"]
        
        README_ROW -->|"links to paper via Title"| PAPER
        README_ROW -->|"links to code via Code column"| REPO
    end
```

This mapping system creates a direct connection between academic research and its practical implementations, allowing users to easily move from paper to code.

Sources: [README.md:16-30](), [src/pwc.csv:2-20]()

## Table Structure in README.md

Each year section in the README.md contains a markdown table with the following structure:

| Column | Content | Source Field in CSV |
|--------|---------|---------------------|
| Title | Paper title with link to paper | paper_title, paper_link |
| Conf | Publishing conference | conference |
| Code | Link to code repository | repo_link |
| Stars | GitHub star count | repo_star |

Example from the 2018 section:

```
| Title | Conf | Code | Stars |
|:--------|:--------:|:--------:|:--------:|
| [Video-to-Video Synthesis](https://arxiv.org/abs/1808.06601) | NIPS | [code](https://github.com/NVIDIA/vid2vid) | 5578 | 
| [Deep Image Prior](http://openaccess.thecvf.com/content_cvpr_2018/papers/Ulyanov_Deep_Image_Prior_CVPR_2018_paper.pdf) | CVPR | [code](https://github.com/DmitryUlyanov/deep-image-prior) | 3736 |
```

Sources: [README.md:14-21]()

## Usage and Navigation

The organization system enables multiple ways to find relevant papers and implementations:

1. **Chronological Browsing**: Navigate by year sections using the navigation bar at the top of README.md
2. **Conference Filtering**: Visually scan for papers from specific conferences using the "Conf" column
3. **Popularity-Based Exploration**: Most popular implementations (highest star count) appear first in each year section
4. **Direct Access**: Each entry provides links to both the research paper and code implementation

This multi-dimensional organization system helps users efficiently explore the landscape of machine learning research and its practical implementations based on their specific needs.

Sources: [README.md:6-10](), [README.md:14-50]()

---

# Page: Chronological Listing

# Chronological Listing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the chronological organization system used in the Papers With Code (PWC) repository to list machine learning papers by their publication year. For information about conference-based categorization, see [Conference Categorization](#2.2).

## Purpose and Structure

The chronological listing is the primary organization method for machine learning papers in the PWC repository. It groups research papers by their publication year (2018, 2017, 2016, etc.) and ranks them based on the popularity of their accompanying code implementations, measured by GitHub stars.

The chronological organization serves several purposes:
- Provides a temporal view of machine learning research evolution
- Highlights recent advancements in the field
- Allows users to quickly identify trending implementations from specific time periods
- Facilitates navigation through the extensive collection of papers

### Hierarchical Organization

```mermaid
flowchart TD
    subgraph "Chronological Structure"
        README["README.md (Main index)"]
        NAV["Year Navigation Bar"]
        Y2018["## 2018 Section"]
        Y2017["## 2017 Section"]
        Y2016["## 2016 Section"]
        YOLDER["Older Years Sections"]
        
        README --> NAV
        NAV --> Y2018
        NAV --> Y2017
        NAV --> Y2016
        NAV --> YOLDER
        
        Y2018 --> PAPERS2018["Paper Entries (Ranked by Stars)"]
        Y2017 --> PAPERS2017["Paper Entries (Ranked by Stars)"]
        Y2016 --> PAPERS2016["Paper Entries (Ranked by Stars)"]
        YOLDER --> PAPERSOLDER["Paper Entries (Ranked by Stars)"]
    end
```

Sources: [README.md:6-7](), [README.md:13-14]()

## Year Navigation System

The PWC repository implements a navigation bar at the top of the README that allows users to quickly jump to specific publication years. The navigation is implemented as Markdown links that target anchor points for each year section in the document.

```mermaid
graph LR
    subgraph "Year Navigation Implementation"
        NAV_BAR["Navigation Bar"]
        Y2018["#2018 Anchor"]
        Y2017["#2017 Anchor"]
        Y2016["#2016 Anchor"]
        Y2015["#2015 Anchor"]
        Y2014["#2014 Anchor"]
        Y2013["#2013 Anchor"]
        
        NAV_BAR --> Y2018
        NAV_BAR --> Y2017
        NAV_BAR --> Y2016
        NAV_BAR --> Y2015
        NAV_BAR --> Y2014
        NAV_BAR --> Y2013
    end
```

Sources: [README.md:6-7]()

## Paper Entry Format

Each paper in the chronological listing is represented as a row in a Markdown table with four primary columns. The information is structured consistently across all year sections.

| Column | Description | Source |
|--------|-------------|--------|
| Title | Paper title with hyperlink to the original paper | Research paper URL (arXiv, conference proceedings, etc.) |
| Conf | Abbreviated conference name (CVPR, NIPS, ICCV, ICML, etc.) | Conference where paper was published |
| Code | Link to the implementation repository | GitHub repository URL |
| Stars | Number of GitHub stars for the repository | Fetched from GitHub API |

Sources: [README.md:14-15]()

### Entry Structure Visualization

```mermaid
graph LR
    subgraph "Paper Entry Structure"
        ENTRY["Paper Entry"]
        TITLE["Paper Title + Link"]
        CONF["Conference Identifier"]
        CODE["Code Repository Link"]
        STARS["GitHub Star Count"]
        
        ENTRY --> TITLE
        ENTRY --> CONF
        ENTRY --> CODE
        ENTRY --> STARS
        
        TITLE --> PAPER["Original Research Paper"]
        CODE --> REPO["GitHub Implementation"]
        STARS --> POPULARITY["Implementation Popularity Metric"]
    end
```

Sources: [README.md:15-16](), [README.md:17-671]()

## Sorting Mechanism

Within each year section, papers are sorted by the number of GitHub stars in descending order. This ranking mechanism highlights the most popular or influential implementations first, making it easier for users to identify high-quality code repositories for each paper.

```mermaid
flowchart TD
    subgraph "Star-Based Ranking Within Year Sections"
        YEAR["Year Section (e.g., ## 2018)"]
        P1["Paper 1 (5578 stars)"]
        P2["Paper 2 (3736 stars)"]
        P3["Paper 3 (3405 stars)"]
        PN["Paper N (... stars)"]
        
        YEAR --> P1
        YEAR --> P2
        YEAR --> P3
        YEAR --> PN
        
        P1 -->|"Higher than"| P2
        P2 -->|"Higher than"| P3
        P3 -->|"Higher than"| PN
    end
```

Sources: [README.md:13-664]()

## Data Pipeline

The paper listing in PWC is maintained through a data pipeline that connects external paper sources and GitHub repositories to the chronological listing in the README.

```mermaid
flowchart LR
    subgraph "Data Sources and Flow"
        PAPERS["Research Papers"]
        GITHUB["GitHub Repositories"]
        CSV["src/pwc.csv"]
        README["README.md"]
        
        PAPERS -->|"Paper metadata"| CSV
        GITHUB -->|"Repository URL"| CSV
        GITHUB -->|"Star count"| CSV
        CSV -->|"Formatted by year"| README
    end
```

Sources: [README.md:9-12]()

## Implementation Details

The chronological listing implementation has several technical characteristics:

1. **Year Section Headers**: Each year is defined as a Markdown heading (e.g., `## 2018`) to create anchors for navigation
2. **Table Structure**: Papers are organized in Markdown tables with consistent column alignment
3. **Star Count Updates**: The repository mentions weekly updates, suggesting the star counts are refreshed on a regular schedule
4. **Hyperlinks**: Paper titles and code repositories are presented as clickable links

### Example Entry Format

A typical paper entry in the README follows this format:

```
| [Video-to-Video Synthesis](https://arxiv.org/abs/1808.06601) | NIPS | [code](https://github.com/NVIDIA/vid2vid) | 5578 |
```

This entry contains:
- Paper title "Video-to-Video Synthesis" linked to its source
- Conference identifier "NIPS"
- Code repository link to GitHub
- Star count of 5578

Sources: [README.md:16-17]()

## Year Section Coverage

The chronological listing in PWC covers multiple years, with the more recent years typically containing more papers. Based on the README navigation, the following years are included:

- 2018 (most recent year, most extensive coverage)
- 2017
- 2016
- 2015
- 2014
- 2013
- 2012 and earlier (less extensively covered)

The repository structure prioritizes recent research while still maintaining historical context through the inclusion of older influential papers.

Sources: [README.md:6-7](), [README.md:13-665]()

## Usage and Navigation

Users of the PWC repository typically interact with the chronological listing in several ways:

1. **Direct browsing**: Scrolling through papers of a specific year
2. **Year navigation**: Jumping to a specific year section using the navigation bar
3. **Implicit filtering**: Using the year sections as a temporal filter mechanism
4. **Star-based discovery**: Finding the most popular implementations for a given time period

The combination of chronological organization and popularity-based ranking within each year provides an effective curation mechanism for the large collection of machine learning papers and their implementations.

Sources: [README.md:6-7](), [README.md:9-11]()

## Updates and Maintenance

The README indicates that the PWC listing is "in continuous progress and update," with weekly updates being pushed to the repository. This ensures that the star counts remain relatively current and that new papers can be added to the appropriate year sections.

The updating process likely involves:
1. Collecting new paper information
2. Fetching updated star counts for existing repositories
3. Regenerating the README with the latest information
4. Pushing changes to the GitHub repository

Sources: [README.md:9-11]()

---

# Page: Conference Categorization

# Conference Categorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/pwc.csv](src/pwc.csv)

</details>



This document describes how research papers are categorized by academic conferences in the Papers With Code (PWC) repository. It covers the types of conferences tracked, how conference information is stored in the data layer, and how this categorization is utilized in the repository's interface. For information about chronological organization of papers, see [Chronological Listing](#2.1), and for details on star-based ranking, see [GitHub Star Ranking System](#2.3).

## Purpose of Conference Categorization

In the machine learning and computer vision research communities, conferences serve as primary venues for publishing cutting-edge work. The PWC repository uses conference affiliation as a key organizing principle to help users:

1. Identify papers from prestigious venues
2. Track research trends across specific conferences
3. Filter papers by conference when searching for implementations of particular techniques

The conference categorization system complements the chronological listing and GitHub star rankings to provide multiple ways to discover relevant research implementations.

Sources: [README.md:6-7](). [src/pwc.csv:1-2]()

## Major Conferences Tracked

The PWC repository tracks papers from several major machine learning and computer vision conferences. The primary conferences appearing in the dataset include:

| Conference | Full Name | Focus Areas |
|------------|-----------|-------------|
| NIPS/NeurIPS | Neural Information Processing Systems | General ML, deep learning, theory |
| CVPR | Conference on Computer Vision and Pattern Recognition | Computer vision, image processing |
| ICCV | International Conference on Computer Vision | Computer vision |
| ICML | International Conference on Machine Learning | General ML, algorithms |
| ECCV | European Conference on Computer Vision | Computer vision |

These conferences represent the most prestigious venues in their respective fields, with highly selective acceptance rates.

Sources: [README.md:13-460](). [src/pwc.csv:2-475]()

## Data Structure and Storage

Conference information is stored as a field in the paper metadata within the CSV data file. Here's how conference data is structured and flows through the system:

### Conference Data Flow

```mermaid
flowchart LR
    subgraph "Data Source"
        CSV["src/pwc.csv"]
        CSV_FIELDS["Paper_Title, Paper_Link, Conference, Year, Repo_Link, Stars, Last_Update"]
    end
    
    subgraph "Presentation Layer"
        README["README.md"]
        TABLE_HEADERS["Title | Conf | Code | Stars"]
        PAPER_ENTRY["Paper Entry with Conference Label"]
    end
    
    CSV -- "read during generation" --> README
    CSV_FIELDS -- "conference field" --> TABLE_HEADERS
    TABLE_HEADERS -- "formats" --> PAPER_ENTRY
    
    style CSV_FIELDS fill:#f9f9f9
    style TABLE_HEADERS fill:#f9f9f9
```

The conference field is a simple string identifier (e.g., "NIPS", "CVPR") in the CSV file, which is then displayed in the README table.

Sources: [README.md:14-16](). [src/pwc.csv:1-5]()

## Conference Distribution in the Repository

The conference distribution in the PWC repository reflects both the significance of each venue and the availability of code implementations for papers from those venues:

```mermaid
graph TD
    subgraph "PWC Paper Collection"
        ROOT["Papers with Code"]
        CVPR["CVPR Papers"]
        NIPS["NIPS/NeurIPS Papers"]
        ECCV["ECCV Papers"]
        ICCV["ICCV Papers"]
        ICML["ICML Papers"]
        
        ROOT --- CVPR
        ROOT --- NIPS
        ROOT --- ECCV
        ROOT --- ICCV
        ROOT --- ICML
        
        CVPR_PAPERS["Numerous CVPR Papers\n(Computer Vision)"]
        NIPS_PAPERS["Numerous NIPS Papers\n(General ML)"]
        ECCV_PAPERS["ECCV Papers\n(Computer Vision)"]
        ICCV_PAPERS["ICCV Papers\n(Computer Vision)"]
        ICML_PAPERS["ICML Papers\n(General ML)"]
        
        CVPR --- CVPR_PAPERS
        NIPS --- NIPS_PAPERS
        ECCV --- ECCV_PAPERS
        ICCV --- ICCV_PAPERS
        ICML --- ICML_PAPERS
    end
```

The repository tends to have more papers from CVPR and NIPS/NeurIPS, which corresponds to both the size of these conferences and the tendency for authors from these venues to release code.

Sources: [README.md:13-460](). [src/pwc.csv:2-475]()

## Implementation in the Repository

The conference categorization is implemented through two primary components:

1. **Data Storage**: In the `src/pwc.csv` file, each paper has a dedicated "conference" field that stores the conference identifier.
2. **Display**: In the README.md file, the conference information is displayed in its own column in the paper listings table.

### Technical Implementation

```mermaid
classDiagram
    class PaperEntry {
        String title
        String paper_link
        String conference
        int year
        String repo_link
        int stars
        String last_update
    }
    
    class CSVFile {
        List~PaperEntry~ entries
        void load()
        void save()
    }
    
    class READMEGenerator {
        void generateTables()
        void formatPaperEntry(PaperEntry)
    }
    
    PaperEntry "many" --o CSVFile
    CSVFile "1" --> READMEGenerator : provides data
    READMEGenerator --> "README.md" : generates
```

The conference field is a simple string in the CSV structure, with no additional normalization or relationship tables. This straightforward approach keeps the implementation simple and maintainable.

Sources: [src/pwc.csv:1-5](). [README.md:14-16]()

## Conference Field in CSV Data

The conference field in the CSV file is populated with standardized conference abbreviations:

```
paper_title,paper_link,conference,year,repo_link,repo_star,last_update
```

For example:

```
Video-to-Video Synthesis,https://arxiv.org/abs/1808.06601,NIPS,2018,https://github.com/NVIDIA/vid2vid,5578,2019-01-02
```

This straightforward representation makes it easy to filter papers by conference when processing the data.

Sources: [src/pwc.csv:1-14]()

## Display in README

The conference information is displayed in the "Conf" column of the paper listings table in the README.md file:

```
| Title | Conf | Code | Stars |
|:--------|:--------:|:--------:|:--------:|
| [Video-to-Video Synthesis](https://arxiv.org/abs/1808.06601) | NIPS | [code](https://github.com/NVIDIA/vid2vid) | 5578 |
```

This consistent representation makes it easy for users to see at a glance which conference each paper is associated with.

Sources: [README.md:14-16]()

## Use Cases and Benefits

The conference categorization in PWC provides several benefits to users:

1. **Quality Signal**: Conference affiliation serves as a signal of research quality and significance
2. **Domain Filtering**: Users can mentally filter for papers from conferences relevant to their field
3. **Trend Analysis**: Observing which conferences produce papers with popular implementations
4. **Research Navigation**: Researchers familiar with conference structures can quickly identify papers of interest

For machine learning practitioners and researchers, the conference categorization provides valuable context about each paper's origin and helps guide attention to relevant work.

Sources: [README.md:6-7](). [README.md:13-460]()

## Future Enhancement Opportunities

While the current conference categorization is straightforward, potential enhancements could include:

1. Explicit filtering mechanisms by conference
2. Conference-specific pages or sections
3. Statistics about implementation availability by conference
4. Conference impact metrics (e.g., average stars per paper by conference)

These enhancements would build on the existing categorization structure to provide more sophisticated navigation and analysis capabilities.

Sources: [README.md:9-10](). [src/pwc.csv:1-2]()

## Conclusion

The conference categorization system in PWC provides a simple but effective way to organize and contextualize machine learning papers with code implementations. By including conference information alongside paper titles and GitHub metrics, the repository helps users navigate the landscape of machine learning research and quickly identify influential work from prestigious venues.

The straightforward implementation of conference categorization – as a field in the CSV data structure and a column in the README table – makes it easy to maintain while providing valuable information to users.

---

# Page: GitHub Star Ranking System

# GitHub Star Ranking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/pwc.csv](src/pwc.csv)

</details>



The GitHub Star Ranking System is a fundamental component of the Papers With Code (PWC) repository that organizes machine learning research papers based on the popularity of their associated code implementations. By tracking and displaying GitHub star counts, this system provides a data-driven method for highlighting widely-used and potentially high-quality implementations of research papers, helping researchers and practitioners discover valuable code resources.

For information about the overall paper organization structure, see [Paper Organization System](#2).

## Data Structure and Storage

The GitHub Star Ranking System relies on a simple but effective data management approach using CSV-based storage:

```mermaid
flowchart TD
    subgraph "Data Sources"
        PAPERS["Research Papers"]
        GITHUBS["GitHub Repositories"]
        STARS["GitHub Star Metrics"]
    end
    
    subgraph "Data Storage"
        CSV["src/pwc.csv"]
        
        CSV_TITLE["paper_title"]
        CSV_LINK["paper_link"]
        CSV_CONF["conference"]
        CSV_YEAR["year"]
        CSV_REPO["repo_link"]
        CSV_STARS["repo_star"]
        CSV_UPDATE["last_update"]
        
        CSV --- CSV_TITLE & CSV_LINK & CSV_CONF & CSV_YEAR & CSV_REPO & CSV_STARS & CSV_UPDATE
    end
    
    subgraph "Presentation Layer"
        README["README.md"]
        
        README_2018["2018 Papers"]
        README_2017["2017 Papers"]
        README_2016["2016 Papers"]
        
        README --- README_2018 & README_2017 & README_2016
    end
    
    PAPERS -->|metadata| CSV
    GITHUBS -->|repository link| CSV
    STARS -->|star count| CSV
    
    CSV -->|structured data| README
```

Sources: [src/pwc.csv:1-50](), [README.md:6-100]()

The core data is stored in `src/pwc.csv`, which contains structured information about each paper and its implementation. Each row includes these key fields relevant to star ranking:

| Field | Description | Example |
|-------|-------------|---------|
| paper_title | Title of the research paper | "Video-to-Video Synthesis" |
| paper_link | URL to the paper document | "https://arxiv.org/abs/1808.06601" |
| conference | Conference where published | "NIPS" |
| year | Publication year | "2018" |
| repo_link | URL to the GitHub repository | "https://github.com/NVIDIA/vid2vid" |
| repo_star | Number of GitHub stars | "5578" |
| last_update | Date when star count was last updated | "2019-01-02" |

Sources: [src/pwc.csv:1-14]()

## Star-Based Ranking Mechanism

The repository implements a two-tier ranking mechanism:

1. **Primary Organization**: Papers are first grouped by publication year (2018, 2017, 2016, etc.)
2. **Secondary Ranking**: Within each year, papers are sorted by GitHub star count in descending order

This approach allows users to easily identify the most popular implementations within a specific publication timeframe, balancing recency with community adoption.

```mermaid
graph TD
    subgraph "Raw Data: src/pwc.csv"
        ENTRY1["Entry: Video-to-Video Synthesis, NIPS, 2018, 5578 stars"]
        ENTRY2["Entry: Deep Image Prior, CVPR, 2018, 3736 stars"]
        ENTRY3["Entry: StarGAN, CVPR, 2018, 3405 stars"]
        ENTRY4["Entry: PRNet, ECCV, 2018, 2434 stars"]
        ENTRY5["Entry: Learning to See in the Dark, CVPR, 2018, 2326 stars"]
    end
    
    subgraph "Sorting Process"
        YEAR_FILTER["1. Group by year field"]
        STAR_SORT["2. Sort by repo_star field (descending)"]
    end
    
    subgraph "README.md Display"
        YEAR_HEADER["## 2018"]
        TABLE_HEADER["| Title | Conf | Code | Stars |"]
        ROW1["| Video-to-Video Synthesis | NIPS | code | 5578 |"]
        ROW2["| Deep Image Prior | CVPR | code | 3736 |"]
        ROW3["| StarGAN | CVPR | code | 3405 |"]
        ROW4["| PRNet | ECCV | code | 2434 |"]
        ROW5["| Learning to See in the Dark | CVPR | code | 2326 |"]
    end
    
    ENTRY1 & ENTRY2 & ENTRY3 & ENTRY4 & ENTRY5 --> YEAR_FILTER
    YEAR_FILTER --> STAR_SORT
    STAR_SORT --> YEAR_HEADER
    YEAR_HEADER --> TABLE_HEADER
    TABLE_HEADER --> ROW1 --> ROW2 --> ROW3 --> ROW4 --> ROW5
```

Sources: [README.md:13-25](), [src/pwc.csv:14-24]()

## README.md Presentation Format

The system displays ranked papers in the README.md file using consistent markdown tables with a specific structure:

```
## [Year]
| Title | Conf | Code | Stars |
|:--------|:--------:|:--------:|:--------:|
| [Paper Title 1](paper_link_1) | CONF1 | [code](repo_link_1) | star_count_1 | 
| [Paper Title 2](paper_link_2) | CONF2 | [code](repo_link_2) | star_count_2 | 
...
```

Here's an example from the 2018 section showing the star ranking in action:

```
## 2018
| Title | Conf | Code | Stars |
|:--------|:--------:|:--------:|:--------:|
| [Video-to-Video Synthesis](https://arxiv.org/abs/1808.06601) | NIPS | [code](https://github.com/NVIDIA/vid2vid) | 5578 | 
| [Deep Image Prior](http://openaccess.thecvf.com/content_cvpr_2018/papers/Ulyanov_Deep_Image_Prior_CVPR_2018_paper.pdf) | CVPR | [code](https://github.com/DmitryUlyanov/deep-image-prior) | 3736 | 
| [StarGAN: Unified Generative Adversarial Networks for Multi-Domain Image-to-Image Translation](http://openaccess.thecvf.com/content_cvpr_2018/papers/Choi_StarGAN_Unified_Generative_CVPR_2018_paper.pdf) | CVPR | [code](https://github.com/yunjey/StarGAN) | 3405 | 
```

Sources: [README.md:13-19]()

## Star Data Update Process

The GitHub Star Ranking System requires periodic updates to maintain accurate rankings. The README.md indicates this with "Weekly updated pushed!" (line 11), showing an ongoing commitment to fresh data.

The update process follows this sequence:

```mermaid
sequenceDiagram
    participant PWC as "PWC Maintainers"
    participant GitHub as "GitHub API"
    participant CSV as "src/pwc.csv"
    participant README as "README.md"
    
    PWC->>GitHub: Query star counts for repositories
    GitHub->>PWC: Return current star counts
    PWC->>CSV: Update "repo_star" field
    PWC->>CSV: Update "last_update" field with current date
    PWC->>README: Regenerate tables with updated star rankings
    
    Note over PWC,README: "Weekly updated pushed!" (line 11)
```

The `last_update` field in the CSV tracks when each repository's star count was last refreshed. Most entries show the same date (e.g., "2019-01-02"), suggesting batch updates.

Sources: [README.md:11](), [src/pwc.csv:2-20]()

## Applications and Benefits

The GitHub Star Ranking System provides several key benefits:

1. **Quality Signal**: Higher star counts often correlate with better documentation, active maintenance, and community support
2. **Implementation Discovery**: Helps researchers quickly find widely-used implementations of specific papers
3. **Comparative Assessment**: Allows easy comparison of implementation popularity across different papers
4. **Research Impact Metric**: Complements traditional academic metrics (citations) with code usage popularity

For example, examining the 2018 papers reveals that "Video-to-Video Synthesis" has the most popular implementation (5578 stars), followed by "Deep Image Prior" (3736 stars) and "StarGAN" (3405 stars), giving a clear signal about community adoption.

Sources: [README.md:16-19](), [src/pwc.csv:14-18]()

## Star Thresholds and Significance

While the system doesn't explicitly define star thresholds, examining the data reveals general patterns:

| Star Range | Significance | Examples from 2018 |
|------------|--------------|-------------------|
| >5000 | Exceptional adoption | Video-to-Video Synthesis (5578) |
| 2000-5000 | Very high adoption | Deep Image Prior (3736), StarGAN (3405), PRNet (2434) |
| 1000-2000 | High adoption | Squeeze-and-Excitation Networks (1477), ENAS (1382) |
| 500-1000 | Solid adoption | Non-Local Neural Networks (992), MUNIT (1296) |
| 100-500 | Moderate adoption | Most implementations |
| <100 | Early or niche | Few implementations in main list |

This natural stratification helps users quickly assess the relative popularity of different implementations.

Sources: [README.md:16-50](), [src/pwc.csv:14-30]()

The GitHub Star Ranking System provides an elegant and effective method for organizing machine learning papers based on the community's validation through GitHub stars, serving as a bridge between academic research and practical implementation.

Sources: [README.md:6-15](), [src/pwc.csv:1-5]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/README.md](src/README.md)
- [src/pwc.csv](src/pwc.csv)

</details>



## Purpose and Scope

This document details the data management system of the Papers With Code (PWC) repository. It covers how paper data is stored, structured, and maintained. The primary focus is on the underlying data source `src/pwc.csv` and related processes that support the paper listings in the repository. For information on how the papers are organized and presented to users, see [Paper Organization System](#2).

## Data Storage Overview

The PWC repository employs a straightforward flat-file approach for data storage. All paper information is centralized in a single CSV file that serves as the data backbone of the entire system.

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Data Sources"
        PAPERS["Research Papers"]
        CODE["Code Repositories"]
        GITHUB["GitHub Star Metrics"]
    end
    
    subgraph "Data Storage"
        PWC_CSV["src/pwc.csv"]
    end
    
    subgraph "Presentation"
        README["README.md"]
        README_2018["2018 Papers"]
        README_2017["2017 Papers"]
        README_2016["2016 Papers"]
        README_OLDER["Older Papers"]
        
        README --- README_2018 & README_2017 & README_2016 & README_OLDER
    end
    
    PAPERS -->|"title, link, conference, year"| PWC_CSV
    CODE -->|"repository link"| PWC_CSV
    GITHUB -->|"star count"| PWC_CSV
    
    PWC_CSV -->|"structured data"| README
```

Sources: [src/pwc.csv:1-5](), [src/README.md:1-6]()

## CSV Data Structure

The core data storage mechanism for PWC is the file `src/pwc.csv`. This file contains a structured representation of all papers with their associated code repositories and metadata.

### Column Definition

The CSV file follows a consistent structure with seven columns:

| Column | Description | Example |
|--------|-------------|---------|
| `paper_title` | Title of the research paper | "Focal Loss for Dense Object Detection" |
| `paper_link` | URL to the published paper | "http://openaccess.thecvf.com/content_iccv_2017/html/Lin_Focal_Loss_for_ICCV_2017_paper.html" |
| `conference` | Academic conference where published | "ICCV" |
| `year` | Publication year | "2017" |
| `repo_link` | GitHub repository URL | "https://github.com/facebookresearch/Detectron" |
| `repo_star` | Number of GitHub stars | "18356" |
| `last_update` | Date when the entry was last updated | "2019-01-02" |

Sources: [src/pwc.csv:1-7]()

### Data Schema Representation

```mermaid
classDiagram
    class PaperEntry {
        String paper_title
        String paper_link
        String conference
        Int year
        String repo_link
        Int repo_star
        Date last_update
    }
    
    class PWC_CSV {
        List~PaperEntry~ entries
    }
    
    PWC_CSV "1" --> "*" PaperEntry: contains
```

Sources: [src/pwc.csv:1-458]()

## Data Collection and Management

The PWC CSV file is regularly maintained and updated to ensure it contains accurate information about papers and their associated repositories.

### Data Sources and Input Flow

```mermaid
flowchart LR
    subgraph "External Sources"
        CONF["Conference Proceedings"]
        GITHUB["GitHub Repositories"]
    end
    
    subgraph "Data Processing"
        EXTRACTION["Paper Metadata Extraction"]
        STAR_COUNT["GitHub Star Counting"]
        VALIDATION["Data Validation"]
    end
    
    subgraph "Data Storage"
        PWC_CSV["src/pwc.csv"]
    end
    
    CONF -->|"paper information"| EXTRACTION
    GITHUB -->|"repository metrics"| STAR_COUNT
    
    EXTRACTION --> VALIDATION
    STAR_COUNT --> VALIDATION
    
    VALIDATION -->|"validated entry"| PWC_CSV
```

Sources: [src/README.md:3-5](), [src/pwc.csv:1-10]()

## Data Update Process

As stated in the repository documentation, the PWC dataset is regularly updated. This process ensures that the GitHub star counts remain current and new papers are added to the collection.

### Update Workflow

```mermaid
sequenceDiagram
    participant Contributor
    participant PWC_CSV as src/pwc.csv
    participant README as README.md
    
    Contributor->>PWC_CSV: Add new paper entry
    Contributor->>PWC_CSV: Update existing entry
    
    Note over PWC_CSV: Validate data consistency
    
    PWC_CSV->>README: Generate updated listings
    
    Note over README: Papers sorted by year & stars
```

Sources: [src/README.md:4-5]()

## Data Usage

The data stored in `src/pwc.csv` is used to generate the main README.md file, which presents papers organized by year and ranked by GitHub stars.

### Data Transformation Flow

```mermaid
flowchart TD
    PWC_CSV["src/pwc.csv"]
    
    subgraph "Filtering & Grouping"
        YEAR_FILTER["Filter by Year"]
        CONF_GROUP["Group by Conference"]
    end
    
    subgraph "Sorting & Ranking"
        STAR_SORT["Sort by GitHub Stars"]
    end
    
    subgraph "Output Format"
        README["README.md Markdown Tables"]
    end
    
    PWC_CSV --> YEAR_FILTER
    YEAR_FILTER -->|"year-specific entries"| STAR_SORT
    YEAR_FILTER -->|"conference organization"| CONF_GROUP
    
    STAR_SORT --> README
    CONF_GROUP --> README
```

Sources: [src/pwc.csv:1-5]()

## Sample Data Representation

Below is a sample of how the data appears in the CSV file:

| paper_title | paper_link | conference | year | repo_link | repo_star | last_update |
|-------------|------------|------------|------|-----------|-----------|-------------|
| Focal Loss for Dense Object Detection | http://openaccess.thecvf.com/content_iccv_2017/html/Lin_Focal_Loss_for_ICCV_2017_paper.html | ICCV | 2017 | https://github.com/facebookresearch/Detectron | 18356 | 2019-01-02 |
| Deep Residual Learning for Image Recognition | http://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html | CVPR | 2016 | https://github.com/KaimingHe/deep-residual-networks | 4468 | 2019-01-02 |
| Attention is All you Need | http://papers.nips.cc/paper/7181-attention-is-all-you-need.pdf | NIPS | 2017 | https://github.com/tensorflow/tensor2tensor | 6288 | 2019-01-02 |

Sources: [src/pwc.csv:4-15]()

## Data Analysis and Metrics

The PWC dataset contains valuable information about paper and repository popularity. As of the latest update, the dataset includes:

- Papers from major ML conferences: NIPS/NeurIPS, CVPR, ICCV, ICML, ECCV
- Publication years ranging from 2013 to 2018
- GitHub star counts ranging from less than 100 to over 46,000 stars
- Regular updates tracking repository popularity over time

### GitHub Star Distribution

GitHub stars serve as a key metric for ranking implementations, indicating their popularity and potentially their quality or usefulness to the community.

```mermaid
graph TD
    subgraph "GitHub Star Distribution"
        VERY_HIGH["Very High\n>10,000 stars"]
        HIGH["High\n5,000-10,000 stars"]
        MEDIUM["Medium\n1,000-5,000 stars"]
        LOW["Low\n<1,000 stars"]
    end
```

Sources: [src/pwc.csv:2-15]()

## Conclusion

The data management system for PWC is designed to be simple yet effective. The CSV-based approach provides a lightweight solution for tracking papers and their implementations, while enabling easy contribution and maintenance. The regular updates to the dataset ensure that the GitHub star metrics remain current, providing valuable ranking information for users seeking quality implementations of machine learning papers.

Sources: [src/README.md:1-6](), [src/pwc.csv:1-5]()

---

# Page: CSV Data Structure

# CSV Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pwc.csv](src/pwc.csv)

</details>



This document describes the structure and purpose of the CSV data file in the Papers With Code (PWC) repository. The CSV file serves as the primary data storage mechanism that powers the machine learning paper listing in the repository.

## Purpose and Overview

The `src/pwc.csv` file is the central data storage component of the PWC repository. It contains structured information about machine learning research papers along with links to their associated code implementations, organized in a tabular format. This file serves as the source of truth for generating the repository's main README, which presents papers chronologically by year and ranked by GitHub stars.

For information about how the data is updated over time, see [Data Update Process](#3.2).

## CSV Schema

The data in `src/pwc.csv` follows a consistent schema with seven fields that capture essential information about each paper and its associated code implementation:

```mermaid
classDiagram
    class PWC_CSV {
        "paper_title (String)"
        "paper_link (String)"
        "conference (String)"
        "year (Integer)"
        "repo_link (String)"
        "repo_star (Integer)"
        "last_update (Date)"
    }
    note for PWC_CSV "Structure of src/pwc.csv"
```

Sources: [src/pwc.csv:1-1]()

## Field Definitions

Each column in the CSV file has a specific purpose and expected format:

| Field | Type | Description |
|-------|------|-------------|
| `paper_title` | String | The full title of the research paper |
| `paper_link` | URL (String) | URL to the research paper (typically conference websites or arXiv) |
| `conference` | String | Academic conference where the paper was published (e.g., NIPS, CVPR, ICCV) |
| `year` | Integer | Publication year of the paper |
| `repo_link` | URL (String) | URL to the code repository (typically GitHub) |
| `repo_star` | Integer | Number of GitHub stars, indicating repository popularity |
| `last_update` | Date (YYYY-MM-DD) | Date when the entry was last updated in the CSV |

Sources: [src/pwc.csv:1-1]()

## Data Flow

The CSV file serves as the foundation for the entire PWC system. It provides the data that is processed and transformed into the organized README presentation that users interact with.

```mermaid
flowchart TD
    CSV["src/pwc.csv"] -->|"Source Data"| README["README.md"]
    CONTRIB["CONTRIBUTING.md"] -->|"Update Guidelines"| CSV
    README -->|"Groups by"| YEARS["Year Sections (2018, 2017, etc.)"]
    YEARS -->|"Sorts by"| STARS["GitHub Stars (repo_star count)"]
    USERS["Researchers/Practitioners"] -->|"View"| README
```

Sources: [src/pwc.csv:1-901]()

## Example Entries

Here are examples of actual entries from the CSV file to illustrate its structure:

```
paper_title,paper_link,conference,year,repo_link,repo_star,last_update
Mask R-CNN,http://openaccess.thecvf.com/content_iccv_2017/html/He_Mask_R-CNN_ICCV_2017_paper.html,ICCV,2017,https://github.com/matterport/Mask_RCNN,9493,2019-01-02
Attention is All you Need,http://papers.nips.cc/paper/7181-attention-is-all-you-need.pdf,NIPS,2017,https://github.com/tensorflow/tensor2tensor,6288,2019-01-02
Deep Residual Learning for Image Recognition,http://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html,CVPR,2016,https://github.com/KaimingHe/deep-residual-networks,4468,2019-01-02
```

Sources: [src/pwc.csv:2-15]()

## CSV Maintenance and Formatting

The CSV file follows standard comma-separated value formatting conventions:

1. The first line contains the header with field names
2. Each subsequent line represents one paper with its associated implementation
3. Fields are separated by commas
4. String values containing commas must be enclosed in double quotes
5. Special characters in strings follow standard CSV escaping rules

When adding new entries or updating existing ones, maintaining this consistent format is essential for proper functioning of the system.

## Data Validation

While the PWC repository doesn't appear to have an automated validation system for the CSV data, entries should adhere to these rules for consistency:

1. All fields must be present for each entry
2. `year` should be a valid 4-digit year
3. `repo_star` should be a non-negative integer
4. `last_update` should follow the YYYY-MM-DD date format
5. URLs should be properly formatted and accessible

## Querying and Aggregation

The CSV data powers several views in the README:

1. **Chronological Grouping**: Papers are organized by publication year (2018, 2017, etc.)
2. **Popularity Ranking**: Within each year, papers are sorted by GitHub stars (descending)
3. **Conference Filtering**: Users can mentally filter by conference affiliation

## Related Components

The CSV data structure relates to other components in the PWC system:

1. **README.md**: The primary presentation layer, populated from CSV data
2. **CONTRIBUTING.md**: Contains guidelines for contributing new papers to the CSV
3. **GitHub Repositories**: Referenced via `repo_link` and tracked via `repo_star` count

## Adding New Entries

To add a new paper to the collection, append a new row to the CSV file with all the required information. For detailed contribution guidelines, see [Adding New Papers](#4.2).

Sources: [src/pwc.csv:1-901]()

## Updating Existing Entries

The most common update to existing entries is refreshing the `repo_star` count and `last_update` field to reflect current GitHub metrics. For more information on the update process, see [Data Update Process](#3.2).

Sources: [src/pwc.csv:1-901]()

---

# Page: Data Update Process

# Data Update Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/README.md](src/README.md)
- [src/pwc.csv](src/pwc.csv)

</details>



This document explains the procedures and workflows for maintaining and updating the paper data in the Papers With Code (PWC) repository. It covers how new papers are added, how existing paper information is verified and updated, and how GitHub metrics are refreshed. For information about the CSV data structure itself, see [CSV Data Structure](#3.1).

## Overview

The PWC repository maintains a curated collection of machine learning papers with their associated code implementations. The data update process involves both manual contributions from users and periodic updates to repository metrics.

```mermaid
flowchart TD
    subgraph "Data Sources"
        PAPER["Research Papers"]
        CODE["Code Repositories"]
        GITHUB["GitHub Star Metrics"]
    end
    
    subgraph "PWC Data Flow"
        CSV["src/pwc.csv\nPrimary Data Store"]
        README["README.md\nUser-facing Display"]
        CONTRIB["CONTRIBUTING.md\nContribution Guidelines"]
    end
    
    PAPER -->|"New paper metadata"| CSV
    CODE -->|"Repository links"| CSV
    GITHUB -->|"Star counts"| CSV
    
    CSV -->|"Structures and populates"| README
    CONTRIB -->|"Guides"| UPDATE["Update Process"]
    UPDATE -->|"Modifies"| CSV
```

Sources: [src/pwc.csv](), [CONTRIBUTING.md]()

## Contribution Methods

The PWC repository relies on community contributions to maintain and expand its database of papers. There are multiple ways users can contribute to the data.

```mermaid
flowchart LR
    subgraph "Contribution Methods"
        INSPECT["Inspect Repositories"]
        SUBMIT["Submit New Papers"]
        ISSUES["Address Open Issues"]
    end
    
    subgraph "Data Update Actions"
        ADD_CSV["Add to pwc.csv"]
        ADD_README["Update README.md"]
        EMAIL["Email Submission"]
        FIX["Fix Incorrect Data"]
    end
    
    INSPECT -->|"Verify correctness"| FIX
    SUBMIT -->|"Paper + code"| ADD_CSV
    SUBMIT -->|"Paper + code"| ADD_README
    SUBMIT -->|"Alternative method"| EMAIL
    ISSUES -->|"Solve problems"| FIX
    
    FIX --> PULL["Create Pull Request"]
    ADD_CSV --> PULL
    ADD_README --> PULL
```

Sources: [CONTRIBUTING.md:7-11]()

## Manual Update Process

Contributors can manually update the paper database through the following steps:

1. **Submission of New Papers**:
   - Add the paper and its metadata to `src/pwc.csv`
   - Add the paper to the appropriate section in `README.md`
   - Alternatively, email the submission to the maintainer

2. **Verification and Correction**:
   - Inspect existing repositories for papers
   - Verify correctness of metadata
   - Open issues for incorrect information
   - Fix issues and create pull requests

| Field | Description | Example |
|-------|-------------|---------|
| paper_title | Full title of the research paper | "Focal Loss for Dense Object Detection" |
| paper_link | Link to the paper | http://openaccess.thecvf.com/content_iccv_2017/html/Lin_Focal_Loss_for_ICCV_2017_paper.html |
| conference | Publishing conference | ICCV |
| year | Publication year | 2017 |
| repo_link | GitHub repository link | https://github.com/facebookresearch/Detectron |
| repo_star | Number of GitHub stars | 18356 |
| last_update | Date of last data update | 2019-01-02 |

Sources: [src/pwc.csv:1-5](), [CONTRIBUTING.md:3-11]()

## Data Format and Validation

When updating the `pwc.csv` file, contributors must adhere to the established CSV format. Each record in `pwc.csv` represents a single paper with its associated code repository.

```mermaid
classDiagram
    class PaperRecord {
        +String paper_title
        +String paper_link
        +String conference
        +Integer year
        +String repo_link
        +Integer repo_star
        +Date last_update
    }
    
    PaperRecord --> "1" GitHubRepository: references
    
    class GitHubRepository {
        +String repo_url
        +Integer stars
    }
```

Sources: [src/pwc.csv:1-10]()

### CSV Structure Requirements

The `pwc.csv` file follows a strict structure with seven columns:

1. `paper_title`: The complete title of the research paper
2. `paper_link`: URL to the paper (typically from conference proceedings)
3. `conference`: Short name of the publishing conference (e.g., NIPS, CVPR, ICCV)
4. `year`: Publication year (e.g., 2017, 2018)
5. `repo_link`: Link to the GitHub repository with code implementation
6. `repo_star`: Number of GitHub stars for the repository (at time of last update)
7. `last_update`: Date when the entry was last updated (format: YYYY-MM-DD)

All fields must be present and properly formatted to maintain data integrity.

Sources: [src/pwc.csv:1]()

## Periodic Updates

The repository's data, particularly the GitHub star counts, appears to be periodically updated. The `last_update` field in the CSV indicates when an entry was last refreshed.

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository as "PWC Repository"
    participant GitHub
    
    Contributor->>Repository: Add/Update paper entry
    Repository->>GitHub: Fetch repository metrics
    GitHub-->>Repository: Return star count
    Repository->>Repository: Update pwc.csv with new data
    Repository->>Repository: Update README.md
    
    Note over Repository: Update last_update field
```

Sources: [src/pwc.csv:2-10]()

## Update Workflow for Contributors

The following diagram illustrates the complete workflow for contributing to the PWC data:

```mermaid
flowchart TD
    START["Start Contribution"]
    PAPER["Identify Paper with Code"]
    CHECK["Check if Paper Exists in PWC"]
    
    subgraph "Add New Paper"
        ADD_CSV["Add Entry to src/pwc.csv"]
        ADD_README["Add to README.md"]
        FORMAT["Follow Correct Data Format"]
    end
    
    subgraph "Update Existing Paper"
        UPDATE_CSV["Update Entry in src/pwc.csv"]
        UPDATE_README["Update in README.md"]
        UPDATE_STARS["Update GitHub Stars"]
    end
    
    PULL["Create Pull Request"]
    REVIEW["Maintainer Review"]
    MERGE["Changes Merged"]
    
    START --> PAPER
    PAPER --> CHECK
    
    CHECK -->|"Paper not in PWC"| ADD_CSV
    CHECK -->|"Paper already exists"| UPDATE_CSV
    
    ADD_CSV --> ADD_README
    ADD_README --> FORMAT
    FORMAT --> PULL
    
    UPDATE_CSV --> UPDATE_README
    UPDATE_README --> UPDATE_STARS
    UPDATE_STARS --> PULL
    
    PULL --> REVIEW
    REVIEW -->|"Approved"| MERGE
    REVIEW -->|"Changes requested"| PULL
```

Sources: [CONTRIBUTING.md:1-16](), [src/README.md:1-5]()

## Future Enhancements

According to the repository documentation, there are plans to improve the data update process through the "PWC Engine" which will be gradually open-sourced in the upcoming months.

```mermaid
gantt
    title PWC Data Management Roadmap
    dateFormat  YYYY-MM-DD
    
    section Current Process
    Manual CSV Updates           :active, 2019-01-01, 180d
    
    section Future Enhancements
    PWC Engine Development       :2019-01-01, 180d
    Open Source PWC Engine       :milestone, 2019-07-01, 0d
    Automated Updates            :2019-07-01, 180d
```

Sources: [CONTRIBUTING.md:13-14](), [src/README.md:3-4]()

## Conclusion

The data update process for the PWC repository relies on community contributions for adding new papers and verifying existing information. Contributors submit updates by modifying `src/pwc.csv` and `README.md`, following the established format and guidelines in `CONTRIBUTING.md`. The current process is manual, but there are plans to enhance it with the PWC Engine in the future.

The regular maintenance of accurate data allows the PWC repository to serve as a valuable resource for researchers and practitioners looking for machine learning papers with code implementations.

---

# Page: Contributing to PWC

# Contributing to PWC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document outlines the process and guidelines for contributing to the Papers With Code (PWC) repository. PWC is a curated collection of machine learning papers with their associated code implementations, organized primarily by year and ranked by GitHub stars.

## Contribution Overview

The PWC repository accepts several types of contributions to maintain and expand its collection of machine learning papers with code implementations.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        INSPECT["Repository Inspection"]
        SUBMIT["Paper Submission"]
        ISSUES["Address Open Issues"]
        ENGINE["PWC Engine Development"]
    end
    
    CONTRIBUTOR(["Contributor"]) --> INSPECT & SUBMIT & ISSUES & ENGINE
    
    INSPECT --> VERIFY["Verify correctness of\npaper-code connections"]
    VERIFY --> ISSUE["Open issue if incorrect"]
    VERIFY --> FIX["Fix and submit PR"]
    
    SUBMIT --> CSV_UPDATE["Update pwc.csv"]
    SUBMIT --> README_UPDATE["Update README.md"]
    SUBMIT --> EMAIL["Email submission"]
    
    ISSUES --> SELECT["Select issue to fix"]
    SELECT --> SOLVE["Implement solution"]
    SOLVE --> PR["Submit Pull Request"]
    
    ENGINE --> WAIT["Wait for source code release"]
    WAIT --> CONTRIBUTE["Contribute to PWC Engine"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class VERIFY,FIX,CSV_UPDATE,README_UPDATE,EMAIL,SELECT,SOLVE,PR,WAIT,CONTRIBUTE process;
```

Sources: [CONTRIBUTING.md:1-16]()

## Contribution Methods

### 1. Repository Inspection

One of the ways to contribute is by inspecting the existing repositories linked to papers to verify their correctness.

Process:
1. Review papers and their associated code repositories in the README.md file
2. Verify that the repository is correctly linked to the paper
3. Check that GitHub star counts are accurate
4. If you find an issue:
   - Open an issue in the PWC repository
   - Or fix it directly and make a pull request

Sources: [CONTRIBUTING.md:3-5]()

### 2. Paper Submission

The primary contribution to PWC is submitting new machine learning papers along with their code implementations.

```mermaid
flowchart LR
    subgraph "Paper Submission Process"
        FIND["Find paper with code"]
        VERIFY["Verify repository validity"]
        STARS["Check GitHub stars"]
        FORMAT["Format submission data"]
        UPDATE_CSV["Update pwc.csv"]
        UPDATE_README["Update README.md"]
        EMAIL["Email submission"]
    end
    
    FIND --> VERIFY --> STARS --> FORMAT
    FORMAT --> UPDATE_CSV
    FORMAT --> UPDATE_README
    FORMAT --> EMAIL
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class FIND,VERIFY,STARS,FORMAT,UPDATE_CSV,UPDATE_README,EMAIL step;
```

A paper submission must include:
- Paper title
- Link to the paper
- Conference name (e.g., NIPS, CVPR, ICCV, ICML, ECCV)
- Publication year
- Repository link (GitHub)
- Repository star count

The submission can be made through one of these methods:
- Adding the paper information to `src/pwc.csv`
- Adding it to the appropriate section in `README.md`
- Emailing the submission to the maintainer at fvzaur@gmail.com

Sources: [CONTRIBUTING.md:7-10]()

### 3. Addressing Open Issues

PWC maintains a list of open issues that contributors can help resolve.

Process:
1. Browse the open issues in the PWC repository
2. Select an issue that you can address
3. Work on implementing a solution
4. Submit a pull request with your fix

Sources: [CONTRIBUTING.md:12]()

### 4. Contributing to PWC Engine

The PWC Engine is the underlying system for curating Papers with Code.

- The source code for the PWC Engine will be released gradually
- Contributors can help improve and extend the engine's functionality
- Watch for announcements about code releases

Sources: [CONTRIBUTING.md:13-14]()

## Data Structure

When submitting papers to PWC, it's important to understand the data structure used to organize them.

```mermaid
graph TD
    subgraph "PWC Data Organization"
        CSV["src/pwc.csv\nData Source"]
        README["README.md\nDisplay"]
        
        subgraph "CSV Fields"
            TITLE["Paper Title"]
            LINK["Paper Link"]
            CONF["Conference"]
            YEAR["Publication Year"]
            REPO["Repository Link"]
            STARS["GitHub Stars"]
            UPDATE["Last Update"]
        end
        
        subgraph "README Structure"
            YEAR_SECTIONS["Year Sections\n(2018, 2017, etc.)"]
            PAPER_ENTRIES["Paper Entries\nwith links and stars"]
            TABLES["Formatted Tables"]
        end
    end
    
    CSV --> README
    TITLE & LINK & CONF & YEAR & REPO & STARS & UPDATE --> CSV
    CSV --> YEAR_SECTIONS --> TABLES
    PAPER_ENTRIES --> TABLES
```

Sources: [README.md:1-500](), [CONTRIBUTING.md:7-10]()

## CSV Data Format

The `src/pwc.csv` file is the primary data source for the PWC repository. When submitting a new paper, you need to add a row to this file with the following format:

| Field | Description | Example |
|-------|-------------|---------|
| Paper Title | The full title of the paper | "Video-to-Video Synthesis" |
| Paper Link | URL to the paper (arXiv or conference) | https://arxiv.org/abs/1808.06601 |
| Conference | Academic conference where published | NIPS |
| Year | Publication year | 2018 |
| Repository Link | GitHub repository URL | https://github.com/NVIDIA/vid2vid |
| Stars | GitHub star count | 5578 |
| Last Update | When the entry was last updated | 2023-01-01 |

Sources: [README.md:13-20]()

## README Structure

The README.md file displays the papers in a structured format, organized by year. When adding a paper to the README, follow this format:

```
| [Paper Title](Paper Link) | Conference | [code](Repository Link) | Stars |
```

Example:
```
| [Video-to-Video Synthesis](https://arxiv.org/abs/1808.06601) | NIPS | [code](https://github.com/NVIDIA/vid2vid) | 5578 |
```

Papers are organized in tables under year headings (## 2018, ## 2017, etc.) and typically sorted by GitHub stars in descending order.

Sources: [README.md:13-20]()

## Submission Verification Process

Before submitting a paper, verify the following to ensure quality:

```mermaid
flowchart TD
    subgraph "Submission Verification Process"
        PAPER["Check Paper Validity"]
        REPO["Verify Repository"]
        STARS["Confirm Star Count"]
        CONNECTION["Verify Paper-Code Connection"]
        FORMAT["Format According to Guidelines"]
        SUBMIT["Submit Contribution"]
    end
    
    PAPER --> REPO --> STARS --> CONNECTION --> FORMAT --> SUBMIT
    
    PAPER_CHECK["Paper published in\nreputable conference"]
    CODE_CHECK["Repository contains\nlegitimate implementation"]
    STARS_CHECK["Current GitHub star count"]
    CONNECTION_CHECK["Code actually implements\npaper methods"]
    
    PAPER -.-> PAPER_CHECK
    REPO -.-> CODE_CHECK
    STARS -.-> STARS_CHECK
    CONNECTION -.-> CONNECTION_CHECK
    
    classDef check fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class PAPER_CHECK,CODE_CHECK,STARS_CHECK,CONNECTION_CHECK check;
```

Sources: [CONTRIBUTING.md:3-10](), [README.md:9-11]()

## Best Practices for Contributors

1. **Repository Verification**
   - Ensure the repository is the official implementation or a high-quality reproduction
   - Verify that the code is functional and well-documented
   - Check that the repository is actively maintained

2. **Paper Information**
   - Use the official paper title exactly as published
   - Link to the official paper publication (conference site or arXiv)
   - Include the correct conference name and year

3. **GitHub Stars**
   - Report the current star count accurately
   - Be aware that star counts will be updated periodically

4. **Communication**
   - For significant changes, open an issue first to discuss
   - Include clear descriptions in pull requests
   - Follow up on review comments

5. **PWC Format Consistency**
   - Maintain the existing formatting in README.md
   - Follow the CSV format exactly for data additions
   - Test your changes before submitting

Sources: [README.md:6-12](), [CONTRIBUTING.md:16]()

## Additional Resources

- For comments and suggestions for improving this repository, use the [dedicated issue thread](https://github.com/zziz/pwc/issues/1)
- Watch the repository for updates on the PWC Engine release
- See the [Repository Structure](#1.1) page for more details on how the codebase is organized

Sources: [CONTRIBUTING.md:16]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document outlines the specific processes and guidelines for contributing to the Papers With Code (PWC) repository. It details how to submit new papers, validate existing ones, address issues, and contribute to the repository's development. For specific instructions on adding new papers, see [Adding New Papers](#4.2).

## 1. Ways to Contribute

The PWC repository welcomes several types of contributions to maintain and expand this valuable resource for machine learning researchers and practitioners.

```mermaid
flowchart TD
    subgraph "Contribution Types"
        VERIFY["Repository Verification"]
        SUBMIT["Paper Submission"]
        ISSUES["Address Open Issues"]
        ENGINE["PWC Engine Development"]
    end

    VERIFY -->|"Open issue or fix"| ACTIONS
    SUBMIT -->|"Update files or email"| ACTIONS
    ISSUES -->|"Review and solve"| ACTIONS
    ENGINE -->|"Improve curation tools"| ACTIONS

    subgraph "Actions"
        ISSUE["Open an Issue"]
        PR["Submit Pull Request"]
        UPDATE["Update Repository Files"]
        EMAIL["Email Submission"]
    end
```

Sources: [CONTRIBUTING.md:1-16]()

## 2. Repository Verification Process

This contribution type involves inspecting existing papers and repositories to ensure their information is accurate and up-to-date.

### 2.1 Issue Identification

When you discover inaccuracies in the repository data (broken links, incorrect paper/repository associations, outdated star counts, etc.):

1. Check if an issue already exists for the problem
2. Open a new issue with a clear description if needed
3. Include the paper title, current information, and correct information

### 2.2 Issue Resolution

If you'd like to fix an identified issue:

1. Fork the repository
2. Make the necessary corrections
3. Submit a pull request with a clear description of the changes

```mermaid
sequenceDiagram
    participant Contributor
    participant Issues as "Issue Tracker"
    participant Repo as "PWC Repository"
    
    Contributor->>Repo: Inspect paper entries
    Contributor->>Contributor: Identify issue
    Contributor->>Issues: Open issue
    Note over Contributor, Issues: Describe problem in detail
    
    alt Fix issue directly
        Contributor->>Repo: Fork repository
        Contributor->>Repo: Make corrections
        Contributor->>Repo: Submit pull request
        Repo->>Issues: Close issue when merged
    else Wait for fix
        Issues->>Issues: Issue remains open
        Note over Issues: Other contributors may address
    end
```

Sources: [CONTRIBUTING.md:3-5]()

## 3. Paper Submission Process

Adding new papers with code implementations to the repository follows these steps:

### 3.1 Data Collection Requirements

Before submitting, collect the following information:
- Paper title
- Paper link (preferably to arXiv or the official publication)
- Conference/journal where published
- Publication year
- Repository link (official or most popular implementation)
- GitHub star count (at time of submission)

### 3.2 Submission Methods

There are three ways to submit papers:

1. **Direct Repository Update**:
   - Add the paper entry to `src/pwc.csv`
   - Add the paper to the appropriate year section in `README.md`
   - Submit a pull request

2. **Email Submission**:
   - Send the paper details to fvzaur@gmail.com
   - Include all the required information listed above

```mermaid
flowchart TD
    subgraph "Paper Submission Process"
        COLLECT["Collect Paper Information"]
        DECIDE{"Choose Submission Method"}
        
        UPDATE_CSV["Update src/pwc.csv"]
        UPDATE_README["Update README.md"]
        PULL_REQUEST["Submit Pull Request"]
        
        EMAIL["Email Details to\nfvzaur@gmail.com"]
    end
    
    COLLECT --> DECIDE
    
    DECIDE -->|"Method 1:\nDirect Update"| UPDATE_CSV
    UPDATE_CSV --> UPDATE_README
    UPDATE_README --> PULL_REQUEST
    
    DECIDE -->|"Method 2:\nEmail"| EMAIL
```

Sources: [CONTRIBUTING.md:7-10]()

## 4. CSV Data Format Guidelines

When adding papers to `src/pwc.csv`, follow this structure:

| Field | Description | Example |
|-------|-------------|---------|
| Title | Paper title (as published) | "Attention Is All You Need" |
| Link | URL to the paper | https://arxiv.org/abs/1706.03762 |
| Conference | Conference or journal abbreviation | NIPS |
| Year | Publication year | 2017 |
| Repository | GitHub repository URL | https://github.com/tensorflow/tensor2tensor |
| Stars | GitHub star count at submission time | 10234 |
| Date Updated | Date of last CSV update (YYYY-MM-DD) | 2023-05-01 |

### 4.1 README Entry Format

When adding to `README.md`, follow the established format:

```
- **[Paper Title](paper_link)** - Conference Year. [GitHub stars]. [Code](repository_link)
```

For example:
```
- **[Attention Is All You Need](https://arxiv.org/abs/1706.03762)** - NIPS 2017. [10234 ⭐]. [Code](https://github.com/tensorflow/tensor2tensor)
```

Place entries under the appropriate year heading, maintaining alphabetical order by paper title.

```mermaid
graph TD
    subgraph "Data Update Flow"
        CSV["src/pwc.csv"]
        README["README.md"]
        
        subgraph "CSV Fields"
            TITLE_CSV["Paper Title"]
            LINK_CSV["Paper Link"]
            CONF_CSV["Conference"]
            YEAR_CSV["Year"]
            REPO_CSV["Repository Link"]
            STARS_CSV["Stars Count"]
            DATE_CSV["Update Date"]
        end
        
        subgraph "README Format"
            YEAR_SECTION["Year Section Heading"]
            ENTRY["Paper Entry with Links"]
            
            TITLE_README["Paper Title"]
            LINK_README["Paper Link"]
            CONF_README["Conference"]
            YEAR_README["Year"]
            REPO_README["Repository Link"]
            STARS_README["Stars Count"]
        end
    end
    
    CSV --> README
    TITLE_CSV --> TITLE_README
    LINK_CSV --> LINK_README
    CONF_CSV --> CONF_README
    YEAR_CSV --> YEAR_README & YEAR_SECTION
    REPO_CSV --> REPO_README
    STARS_CSV --> STARS_README
```

Sources: [CONTRIBUTING.md:8-9]()

## 5. Addressing Open Issues

Contributing to open issues is a valuable way to help improve the repository:

1. Browse the [Issues](https://github.com/zziz/pwc/issues) section
2. Select an issue that interests you
3. Comment on the issue to indicate you're working on it
4. Submit a pull request with your solution

### 5.1 Issue Selection Guidelines

When choosing issues to address:
- Look for issues marked "good first issue" if you're new
- Check if someone else is already working on the issue
- Consider your familiarity with the paper's subject area
- Prioritize issues with higher impact (broken links, missing important papers)

```mermaid
flowchart TD
    BROWSE["Browse Open Issues"]
    SELECT["Select Issue to Address"]
    COMMENT["Comment to Indicate\nYou're Working on It"]
    IMPLEMENT["Implement Solution"]
    TEST["Test Your Changes"]
    PR["Submit Pull Request"]
    
    BROWSE --> SELECT
    SELECT --> COMMENT
    COMMENT --> IMPLEMENT
    IMPLEMENT --> TEST
    TEST --> PR
```

Sources: [CONTRIBUTING.md:12]()

## 6. Contributing to PWC Engine

The PWC Engine is the set of tools used for curating Papers with Code. While the full source code will be released gradually, contributors can prepare for future development:

### 6.1 Current Status

The PWC Engine will be open-sourced incrementally in the coming months. This will enable contributors to help improve the curation tools and processes.

### 6.2 Future Contribution Areas

Potential contribution areas may include:
- Automated star count updates
- Paper-repository linking validation
- Conference/journal metadata extraction
- Repository activity metrics collection
- Duplicate detection and merging

```mermaid
timeline
    title PWC Engine Development Timeline
    section Current
        Manual curation : Contributions via issues and PRs
    section Near Future
        Initial PWC Engine components : First source code release
    section Future
        Complete PWC Engine : Full automation tooling
        Extended features : Community-driven enhancements
```

Sources: [CONTRIBUTING.md:13-14]()

## 7. Feedback and Suggestions

For general comments and suggestions on improving the repository:

1. Use the dedicated [feedback issue](https://github.com/zziz/pwc/issues/1)
2. Be specific about your suggestion and its potential benefit
3. Consider including examples or mockups if applicable

This feedback channel helps maintain focus on the repository's primary goal of connecting machine learning papers with their code implementations.

```mermaid
flowchart LR
    IDEA["New Idea or Suggestion"]
    FEEDBACK["Visit Feedback Issue\n#1"]
    DETAIL["Provide Detailed\nExplanation"]
    DISCUSS["Community Discussion"]
    IMPLEMENT["Potential Implementation"]
    
    IDEA --> FEEDBACK
    FEEDBACK --> DETAIL
    DETAIL --> DISCUSS
    DISCUSS --> IMPLEMENT
```

Sources: [CONTRIBUTING.md:16]()

## 8. Contribution Best Practices

To ensure your contributions are effective and likely to be accepted:

### 8.1 Data Accuracy

- Verify all information before submission
- Include official repository links when available
- Double-check GitHub star counts at time of submission
- Ensure paper details match the published version

### 8.2 Pull Request Guidelines

- Create focused PRs addressing a single issue or addition
- Provide clear PR descriptions explaining the changes
- Reference related issues using the issue number (#123)
- Be responsive to feedback and review comments

### 8.3 Communication Guidelines

- Be respectful and constructive in all interactions
- Clearly describe issues and proposed solutions
- When in doubt, ask questions before making changes
- Acknowledge and respond to feedback from maintainers

These guidelines help maintain the quality and usefulness of the Papers With Code repository as a resource for the machine learning community.

Sources: [CONTRIBUTING.md:1-16]()

---

# Page: Adding New Papers

# Adding New Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [src/pwc.csv](src/pwc.csv)

</details>



This document provides a comprehensive guide on how to add new machine learning papers and their code implementations to the Papers With Code (PWC) repository. It covers the necessary steps, required information, and proper formatting for contributing new paper entries.

For information about general contribution guidelines, see [Contribution Guidelines](#4.1).

## 1. Paper Addition Process Overview

Before adding a new paper to the PWC repository, it's important to understand the overall process and where the data is stored.

```mermaid
flowchart TD
    subgraph "Prerequisites"
        A["Find Paper with Code Implementation"] --> B["Verify GitHub Repository"]
        B --> C["Collect Required Information"]
    end
    
    subgraph "Addition Methods"
        C --> D["Method 1: Update pwc.csv"]
        C --> E["Method 2: Update README.md"]
        C --> F["Method 3: Email to Maintainer"]
    end
    
    subgraph "Repository Files"
        D --> G["src/pwc.csv"]
        E --> H["README.md"]
    end
    
    F --> I["Maintainer Review"]
    I --> G
    I --> H
```

Sources: [CONTRIBUTING.md:7-10](), [src/pwc.csv:1-1]()

## 2. Required Information

Before submitting a new paper, you need to collect the following information:

| Field | Description | Example |
|-------|-------------|---------|
| Paper Title | Full title of the paper | "Deep Image Prior" |
| Paper Link | URL to the published paper | http://openaccess.thecvf.com/content_cvpr_2018/papers/Ulyanov_Deep_Image_Prior_CVPR_2018_paper.pdf |
| Conference | Conference where the paper was published | CVPR |
| Year | Publication year | 2018 |
| Repository Link | URL to the GitHub repository | https://github.com/DmitryUlyanov/deep-image-prior |
| Repository Stars | Current GitHub star count | 3736 |
| Last Update | Date of last repository update (YYYY-MM-DD) | 2019-01-02 |

Sources: [src/pwc.csv:1-1](), [README.md:14-15]()

## 3. Adding Entries to src/pwc.csv

The primary data source for the PWC repository is the CSV file located at `src/pwc.csv`. All paper entries must be added to this file.

```mermaid
graph TD
    subgraph "CSV Structure"
        A["Header Row:<br>paper_title,paper_link,conference,year,repo_link,repo_star,last_update"]
        B["Data Rows:<br>Each row represents one paper"]
    end
    
    subgraph "Example Entry"
        C["Deep Image Prior,http://openaccess.thecvf.com/content_cvpr_2018/papers/Ulyanov_Deep_Image_Prior_CVPR_2018_paper.pdf,CVPR,2018,https://github.com/DmitryUlyanov/deep-image-prior,3736,2019-01-02"]
    end
    
    A --> B
    B --> C
```

### Steps to Add an Entry to pwc.csv:

1. Open the `src/pwc.csv` file
2. Add a new row with all required information in the correct format
3. Make sure to escape any commas within field values as they might break the CSV format
4. Maintain the chronological order by year and star count if possible

Sources: [src/pwc.csv:1-312](), [CONTRIBUTING.md:8-8]()

## 4. Adding Entries to README.md

In addition to updating the CSV file, you should also add the paper to the README.md file to make it visible on the repository's main page.

The README.md file organizes papers by year in a markdown table format.

```mermaid
graph TD
    subgraph "README.md Structure"
        A["Year Section Headers<br>(## 2018, ## 2017, etc.)"]
        B["Table Headers<br>| Title | Conf | Code | Stars |"]
        C["Table Rows<br>Each row = one paper"]
    end
    
    subgraph "Example Entry"
        D["| [Deep Image Prior](http://openaccess.thecvf.com/content_cvpr_2018/papers/Ulyanov_Deep_Image_Prior_CVPR_2018_paper.pdf) | CVPR | [code](https://github.com/DmitryUlyanov/deep-image-prior) | 3736 |"]
    end
    
    A --> B
    B --> C
    C --> D
```

### Steps to Add an Entry to README.md:

1. Identify the appropriate year section (e.g., `## 2018`)
2. Add a new row to the table in the format: `| [Paper Title](paper_link) | Conference | [code](repo_link) | Stars |`
3. Position your entry appropriately based on the star count (higher star counts appear higher in the table)

Sources: [README.md:13-171](), [CONTRIBUTING.md:9-9]()

## 5. Data Flow Between Files

Understanding how the data flows between the different files in the repository helps ensure consistent contributions.

```mermaid
graph TD
    A["src/pwc.csv<br>(Primary Data Source)"] --> B["Manual/Automated Extraction"]
    B --> C["README.md<br>(Display Format)"]
    
    subgraph "Data Mapping"
        D["CSV: 'paper_title' → README: Title column"]
        E["CSV: 'paper_link' → README: Title hyperlink"]
        F["CSV: 'conference' → README: Conf column"]
        G["CSV: 'repo_link' → README: Code hyperlink"]
        H["CSV: 'repo_star' → README: Stars column"]
        I["CSV: 'year' → README: Year section"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
```

Sources: [src/pwc.csv:1-312](), [README.md:13-171]()

## 6. Email Submission Alternative

If you're not comfortable with making direct changes to the repository, you can email your submission to the maintainer:

1. Prepare all the required information as listed in [Section 2](#2-required-information)
2. Format the information clearly, following the examples shown above
3. Send the email to fvzaur@gmail.com
4. The maintainer will review and add your submission to the repository

Sources: [CONTRIBUTING.md:10-10]()

## 7. Best Practices for Submissions

To ensure your submission is accepted and processed quickly, follow these best practices:

1. **Verify Repository Links**: Ensure the GitHub repository link is active and contains code that implements the paper
2. **Accurate Star Count**: Provide the most recent GitHub star count at the time of submission
3. **Complete Information**: Fill in all fields, including the last update date
4. **Proper Formatting**: Follow the existing format in both pwc.csv and README.md files
5. **Conference Abbreviations**: Use standard conference abbreviations (CVPR, NIPS, ICCV, ECCV, ICML)
6. **Year Verification**: Double-check that the paper is placed in the correct year section
7. **Sorting**: In README.md, papers are sorted by GitHub stars in descending order within each year

Sources: [README.md:13-171](), [src/pwc.csv:1-312]()

## 8. Content Verification Process

The PWC repository maintains a high standard of quality through verification processes:

```mermaid
flowchart TD
    A["New Paper Submission"] --> B{"Community Verification"}
    B -->|"Issues Found"| C["Open Issue for Correction"]
    B -->|"Verified Correct"| D["Accepted into Repository"]
    C --> E["Fix Submission"]
    E --> F["Pull Request"]
    F --> G["Maintainer Review"]
    G --> D
```

1. **Community Verification**: The PWC community helps verify submissions
2. **Issue Reports**: If issues are found, community members can open an issue
3. **Corrections**: Issues can be fixed by making a pull request
4. **Maintainer Review**: The repository maintainer reviews all submissions and fixes

Sources: [CONTRIBUTING.md:3-5]()

## 9. Example Submission Workflow

Below is a step-by-step example of adding a fictional paper "Attention Neural Networks for Image Classification":

1. **Collect Information**:
   - Paper Title: Attention Neural Networks for Image Classification
   - Paper Link: http://example.org/papers/attention_networks.pdf
   - Conference: CVPR
   - Year: 2019
   - Repository Link: https://github.com/example/attention-networks
   - Stars: 850
   - Last Update: 2019-03-15

2. **Add to src/pwc.csv**:
   ```
   Attention Neural Networks for Image Classification,http://example.org/papers/attention_networks.pdf,CVPR,2019,https://github.com/example/attention-networks,850,2019-03-15
   ```

3. **Add to README.md** under 2019 section:
   ```
   | [Attention Neural Networks for Image Classification](http://example.org/papers/attention_networks.pdf) | CVPR | [code](https://github.com/example/attention-networks) | 850 |
   ```

4. **Submit Changes**:
   - Commit changes with a clear message like "Add Attention Neural Networks paper"
   - Create a pull request or email the information to the maintainer

Sources: [CONTRIBUTING.md:7-10](), [src/pwc.csv:1-312](), [README.md:13-171]()

---

# Page: PWC Engine

# PWC Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/README.md](src/README.md)

</details>



The PWC Engine refers to the source code and tooling that powers the Papers With Code (PWC) repository. This page documents the purpose, structure, and contribution aspects of the PWC Engine, which facilitates the curation and maintenance of machine learning papers with their code implementations.

For information about the overall repository structure, see [Repository Structure](#1.1). For details on adding new papers, see [Adding New Papers](#4.2).

## Purpose and Current Status

The PWC Engine is the backend system responsible for maintaining and updating the Papers With Code collection. According to the available documentation, the PWC Engine is currently under development and not yet fully available to the public.

```mermaid
graph TD
    subgraph "PWC Engine Status"
        PC["PWC Engine"] --> |Current Status| DEV["Under Development"]
        PC --> |Release Plan| GRAD["Gradual Release"]
        PC --> |Timeline| MONTHS["Upcoming Months"]
    end
```

Sources: [CONTRIBUTING.md:13-14](), [src/README.md:1-3]()

## Role Within PWC Ecosystem

The PWC Engine serves as the operational backbone of the Papers With Code repository, managing the relationship between raw data and the user-facing presentation.

```mermaid
flowchart TB
    subgraph "PWC Ecosystem"
        subgraph "Data Sources"
            PAPERS["Research Papers"]
            CODE["Code Repositories"]
            METRICS["GitHub Metrics"]
        end

        subgraph "PWC Engine"
            PARSER["Data Parser"]
            VALIDATOR["Link Validator"]
            UPDATER["Metrics Updater"]
            FORMATTER["README Formatter"]
        end

        subgraph "Data Storage"
            CSV["pwc.csv"]
        end

        subgraph "Presentation Layer"
            README["README.md"]
        end

        PAPERS --> PARSER
        CODE --> PARSER
        METRICS --> UPDATER
        
        PARSER --> VALIDATOR
        VALIDATOR --> CSV
        CSV --> UPDATER
        UPDATER --> CSV
        CSV --> FORMATTER
        FORMATTER --> README
    end
```

Sources: [src/README.md:1-5]()

## Expected Functionality

Based on the repository's purpose and structure, the PWC Engine is expected to provide the following functionality:

| Component | Description | Purpose |
|-----------|-------------|---------|
| Data Parser | Processes paper metadata and repository information | Standardize input data from various sources |
| Link Validator | Verifies paper links and code repository URLs | Ensure all resources are accessible and valid |
| Metrics Updater | Fetches and updates GitHub star counts and other metrics | Keep popularity metrics current |
| README Formatter | Generates the organized README display | Present papers in a consistent, readable format |
| Contribution Handler | Processes user contributions | Streamline the paper addition process |

## Contribution Process

Users can contribute to the PWC Engine development as mentioned in the contribution guidelines. This is separate from simply adding new papers to the collection.

```mermaid
flowchart TD
    subgraph "PWC Engine Contribution"
        CONTRIBUTOR["Contributor"] --> REVIEW["Review Source Code"]
        REVIEW --> IDENTIFY["Identify Areas for Improvement"]
        IDENTIFY --> |Bug Fix| FIX["Implement Fix"]
        IDENTIFY --> |Enhancement| ENHANCE["Develop Enhancement"]
        IDENTIFY --> |Feature| FEATURE["Build New Feature"]
        
        FIX & ENHANCE & FEATURE --> PR["Submit Pull Request"]
        PR --> REVIEW_PROCESS["Review Process"]
        REVIEW_PROCESS --> MERGE["Merge into PWC Engine"]
    end
```

Sources: [CONTRIBUTING.md:12-14]()

## Development Plan

According to the documentation, the PWC Engine is planned to be released gradually:

```mermaid
gantt
    title "PWC Engine Release Timeline"
    dateFormat X
    axisFormat %d
    
    section Release Plan
    Development           :0, 10
    Version 1.0           :10, 11
    Gradual Source Release :11, 20
```

The exact timeline is not specified, but it is mentioned that the source code will be "open gradually in upcoming months" after version 1.0 of the PWC project is complete.

Sources: [CONTRIBUTING.md:14](), [src/README.md:3]()

## Relationship to Data Management

The PWC Engine interacts closely with the data management system of the repository, particularly the PWC CSV file that serves as the primary data source.

```mermaid
flowchart LR
    subgraph "Data Flow in PWC"
        subgraph "PWC Engine Components"
            PARSER["Data Parser"]
            VALIDATOR["Link Validator"]
            UPDATER["Metrics Updater"]
            FORMATTER["README Formatter"]
        end
        
        subgraph "Data Storage"
            CSV["pwc.csv"]
        end
        
        subgraph "User Interface"
            README["README.md"]
        end
        
        CSV <--> PARSER
        CSV <--> VALIDATOR
        CSV <--> UPDATER
        CSV --> FORMATTER
        FORMATTER --> README
    end
```

Sources: [src/README.md:5]()

## How to Contribute

Contributors interested in improving the PWC Engine can participate in the following ways:

1. **Review Issues**: Examine open issues related to the engine's functionality
2. **Suggest Improvements**: Propose enhancements to the engine's architecture or features
3. **Contribute Code**: Once the source code becomes available, contribute directly to its development
4. **Documentation**: Help document the engine's functionality and usage

As the engine is gradually opened to the public, more specific contribution guidelines will likely become available.

Sources: [CONTRIBUTING.md:12-14]()

## Future Plans

While specific details about future plans for the PWC Engine are not provided in the available documentation, it appears that the engine will continue to be developed and expanded to support the growing collection of papers with code.

The PWC Engine represents an opportunity for the community to contribute to the infrastructure that supports machine learning research reproducibility and accessibility.