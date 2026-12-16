<!-- source: DeepWiki mcp.deepwiki.com · repo zziz/pwc · page 2 Paper Organization System · fetched 2026-11-19 -->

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

