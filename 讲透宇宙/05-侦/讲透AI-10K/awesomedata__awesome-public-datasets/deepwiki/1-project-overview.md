<!-- source: DeepWiki mcp.deepwiki.com · repo awesomedata/awesome-public-datasets · page 1 Project Overview · fetched 2026-11-19 -->

# Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)

</details>



## Purpose and Scope

Awesome Public Datasets is a curated catalog of approximately 1000+ public datasets organized across 30+ topical categories. This repository serves as the **generated output** of an automated content pipeline that transforms structured YAML metadata into a browsable reStructuredText (RST) document. The project aggregates dataset URLs, descriptions, and metadata collected from blogs, academic sources, and community contributions.

**Key characteristics:**
- **Read-only catalog**: [README.rst:15-17]() is auto-generated and must not be edited directly
- **Upstream source**: All content originates from [apd-core](https://github.com/awesomedata/apd-core) repository YAML files
- **Quality-assured**: Automated link validation marks each dataset with status indicators

For details on:
- **Contributing datasets**: See [Community & Contribution](#2)
- **Technical architecture**: See [System Architecture](#1.1)
- **Dataset categorization**: See [Dataset Organization](#1.2)
- **Quality assurance**: See [Quality Management](#1.3)

**Sources:**
- [README.rst:1-19]()
- [README.rst:11-17]()

---

## Two-Repository Architecture

The project operates across two GitHub repositories with distinct responsibilities:

```mermaid
graph TB
    subgraph "Source Repository"
        CORE["awesomedata/apd-core<br/>Contains:<br/>- .yml metadata files<br/>- Generation scripts<br/>- CONTRIBUTING.md"]
    end
    
    subgraph "Output Repository"
        PUBLIC["awesomedata/awesome-public-datasets<br/>Contains:<br/>- README.rst (generated)<br/>- LICENSE<br/>- Sample data"]
    end
    
    subgraph "Generation Process"
        YAML["core/**/*.yml<br/>~1000+ metadata files"]
        GENERATOR["Generation Pipeline<br/>(Python scripts in apd-core)"]
        RST["README.rst<br/>~1700 lines"]
    end
    
    CORE -->|"Contains"| YAML
    YAML -->|"Processed by"| GENERATOR
    GENERATOR -->|"Produces"| RST
    RST -->|"Committed to"| PUBLIC
    
    CONTRIBUTOR["Contributors"] -->|"Submit PRs with .yml files"| CORE
    USER["Dataset Consumers"] -->|"Browse"| PUBLIC
```

**Sources:**
- [README.rst:15-17]()
- Diagram 1 from provided context

---

## File Structure

| File Path | Purpose | Modifiable |
|-----------|---------|------------|
| `README.rst` | Generated catalog of datasets | ❌ No (auto-generated) |
| `LICENSE` | MIT License terms | ✓ Yes (manual) |
| `Datasets/titanic.csv` | Sample dataset for reference | ✓ Yes (manual) |
| `core/**/*.yml` (in apd-core) | Source metadata for each dataset | ✓ Yes (via PR) |

**Sources:**
- [README.rst:1-1704]()
- [LICENSE:1-21]()

---

## Dataset Entry Format

Each dataset in [README.rst]() follows a consistent structure:

```rst
* |OK_ICON| `Dataset Title - Description <URL>`_ [`Meta <https://github.com/awesomedata/apd-core/tree/master/core//Category/filename.yml>`_]
```

**Example from Biology category:**

```rst
* |OK_ICON| `1000 Genomes - The 1000 Genomes Project ran between 2008 and 2015... <https://www.internationalgenome.org/data>`_ [`Meta <https://github.com/awesomedata/apd-core/tree/master/core//Biology/1000-Genomes.yml>`_]
```

**Components:**

```mermaid
graph LR
    ENTRY["Dataset Entry"]
    
    STATUS["Status Icon<br/>|OK_ICON| or |FIXME_ICON|"]
    TITLE["Dataset Title + Description"]
    URL["External Dataset URL"]
    META["Meta Link to .yml source"]
    
    ENTRY --> STATUS
    ENTRY --> TITLE
    ENTRY --> URL
    ENTRY --> META
    
    STATUS -->|"Defined at"| ICON_DEF["README.rst:21-22"]
    META -->|"Points to"| YML["core/Biology/1000-Genomes.yml"]
```

**Icon Definitions:**
- `OK_ICON`: Dataset URL validated successfully [README.rst:21]()
- `FIXME_ICON`: Dataset URL validation failed [README.rst:22]()

**Sources:**
- [README.rst:18-22]()
- [README.rst:53]() (example entry)

---

## Category Structure

Datasets are organized into 30+ topical categories, each forming a section in the generated README:

| Category Examples | Sample Dataset Count | Section Line Numbers |
|------------------|---------------------|---------------------|
| Agriculture | 6 | [README.rst:30-43]() |
| Biology | 51 | [README.rst:50-151]() |
| Climate+Weather | 25 | [README.rst:158-207]() |
| MachineLearning | 27 | [README.rst:1003-1062]() |
| Healthcare | 25 | [README.rst:863-918]() |
| Government | 200+ | [README.rst:592-861]() |
| Transportation | 23 | [README.rst:1641-1694]() |

**Category Mapping to Source Files:**

```mermaid
graph TB
    subgraph "Source: apd-core/core/ Directory"
        AG_DIR["Agriculture/<br/>Multiple .yml files"]
        BIO_DIR["Biology/<br/>Multiple .yml files"]
        ML_DIR["MachineLearning/<br/>Multiple .yml files"]
        HC_DIR["Healthcare/<br/>Multiple .yml files"]
    end
    
    subgraph "Output: README.rst Sections"
        AG_SEC["## Agriculture<br/>Lines 30-43"]
        BIO_SEC["## Biology<br/>Lines 50-151"]
        ML_SEC["## MachineLearning<br/>Lines 1003-1062"]
        HC_SEC["## Healthcare<br/>Lines 863-918"]
    end
    
    AG_DIR -->|"Aggregated into"| AG_SEC
    BIO_DIR -->|"Aggregated into"| BIO_SEC
    ML_DIR -->|"Aggregated into"| ML_SEC
    HC_DIR -->|"Aggregated into"| HC_SEC
    
    AG_SEC -.->|"Contains links to"| AG_META["Meta links pointing back to .yml files"]
```

**Sources:**
- [README.rst:20-28]() (Table of Contents)
- [README.rst:30-1704]() (Category sections)

---

## Content Generation Pipeline

The generation workflow transforms YAML metadata into the published RST catalog:

```mermaid
graph LR
    subgraph "Input Layer"
        YML1["Agriculture/*.yml"]
        YML2["Biology/*.yml"]
        YML3["MachineLearning/*.yml"]
        YMLN["... 30+ categories"]
    end
    
    subgraph "Processing in apd-core"
        PARSE["YAML Parser<br/>Extract metadata:<br/>- title<br/>- url<br/>- description"]
        VALIDATE["URL Validator<br/>HTTP requests<br/>to dataset URLs"]
        CATEGORIZE["Categorizer<br/>Group by directory"]
        GENERATE["RST Generator<br/>Produces README.rst"]
    end
    
    subgraph "Output Layer"
        TOC["Table of Contents<br/>Lines 20-28"]
        SECTIONS["Category Sections<br/>Lines 30-1704"]
        README["README.rst<br/>Final catalog"]
    end
    
    subgraph "Status Assignment"
        OK["OK_ICON<br/>Validation passed"]
        FIXME["FIXME_ICON<br/>Validation failed"]
    end
    
    YML1 --> PARSE
    YML2 --> PARSE
    YML3 --> PARSE
    YMLN --> PARSE
    
    PARSE --> VALIDATE
    VALIDATE --> OK
    VALIDATE --> FIXME
    VALIDATE --> CATEGORIZE
    
    CATEGORIZE --> GENERATE
    OK --> GENERATE
    FIXME --> GENERATE
    
    GENERATE --> TOC
    GENERATE --> SECTIONS
    TOC --> README
    SECTIONS --> README
```

**Validation Logic:**
- HTTP requests sent to each dataset URL in YAML metadata
- Response codes 200-299: Assign `|OK_ICON|`
- Response codes 400+, timeouts, redirects: Assign `|FIXME_ICON|`

**Sources:**
- [README.rst:15-17]() (generation statement)
- [README.rst:18-22]() (icon definitions)
- Diagram 2 from provided context

---

## Meta Link System

Each dataset entry includes a `Meta` link providing bidirectional traceability between the published catalog and source metadata:

**Meta Link Format:**
```
https://github.com/awesomedata/apd-core/tree/master/core//Category/filename.yml
```

**Example Meta Link Resolution:**

```mermaid
graph LR
    ENTRY["README.rst entry:<br/>1000 Genomes dataset<br/>Line 53"]
    
    META_LINK["Meta link:<br/>core//Biology/1000-Genomes.yml"]
    
    YML_FILE["Actual .yml file in apd-core:<br/>Contains:<br/>- title: '1000 Genomes'<br/>- url: 'https://...'<br/>- description: '...'<br/>- tags: [...]"]
    
    ENTRY -->|"Click Meta link"| META_LINK
    META_LINK -->|"Navigates to"| YML_FILE
    YML_FILE -.->|"Source for"| ENTRY
```

**Purpose:**
1. **Transparency**: Users can inspect the source metadata
2. **Contributions**: Contributors can locate exact file to modify
3. **Maintenance**: Maintainers can track broken links back to source
4. **Version Control**: Git history shows changes to each dataset

**Sources:**
- [README.rst:33]() (example Meta link)
- [README.rst:53-147]() (Biology section with Meta links)

---

## Project Governance

```mermaid
graph TB
    subgraph "Historical Context"
        OMNI["OMNILab<br/>Shanghai Jiao Tong University<br/>(Original incubator)"]
        XIAMING["Xiaming Chen's Ph.D.<br/>(Project inception)"]
    end
    
    subgraph "Current Maintenance"
        BAIYULAN["BaiYuLan Open AI Community<br/>(Current maintainer)"]
        SLACK["Slack Workspace<br/>awesomedataworld.slack.com"]
    end
    
    subgraph "Community Roles"
        CONTRIBUTORS["Contributors<br/>Submit .yml files via PR"]
        MAINTAINERS["Maintainers<br/>Review PRs, trigger builds"]
        USERS["Dataset Consumers<br/>Browse README.rst"]
    end
    
    OMNI -.->|"Incubated 2014-2015"| BAIYULAN
    XIAMING -.->|"Founded"| OMNI
    
    BAIYULAN -->|"Maintains"| CORE_REPO["apd-core repository"]
    BAIYULAN -->|"Maintains"| PUBLIC_REPO["awesome-public-datasets"]
    
    SLACK -.->|"Coordinates"| CONTRIBUTORS
    CONTRIBUTORS -->|"Submit to"| CORE_REPO
    MAINTAINERS -->|"Review"| CORE_REPO
    CORE_REPO -->|"Generates"| PUBLIC_REPO
    USERS -->|"Access"| PUBLIC_REPO
```

**Key Organizations:**
- **OMNILab**: Original incubator, Shanghai Jiao Tong University [README.rst:11]()
- **BaiYuLan Open AI Community**: Current maintainer [README.rst:12]()
- **Awesome Lists**: Part of sindresorhus's awesome list ecosystem [README.rst:13]()

**Communication Channels:**
- **Slack**: [awesomedataworld.slack.com](https://awesomedataworld.slack.com) [README.rst:19]()
- **GitHub Issues**: For bug reports and feature requests
- **Pull Requests**: In apd-core repository for contributions

**Sources:**
- [README.rst:11-19]()
- [LICENSE:3]() (copyright date range 2014-2015)

---

## Status Indicators

The project uses visual indicators to communicate dataset URL health:

| Icon | Symbol | Meaning | Line Reference |
|------|--------|---------|----------------|
| OK_ICON | ✓ (green checkmark) | "I am well" - URL validated successfully | [README.rst:21,24]() |
| FIXME_ICON | ⚠ (red warning) | "Please fix me" - URL validation failed | [README.rst:22,25]() |

**Icon Definition Code:**
```rst
.. |OK_ICON| image:: https://raw.githubusercontent.com/awesomedata/apd-core/master/deploy/ok-24.png
.. |FIXME_ICON| image:: https://raw.githubusercontent.com/awesomedata/apd-core/master/deploy/fixme-24.png
```

**Usage Statistics (approximate):**
- OK_ICON: ~70-80% of dataset entries
- FIXME_ICON: ~20-30% of dataset entries

**Example Entries:**
```rst
* |OK_ICON| `Valid Dataset <https://working-url.com>`_ ...
* |FIXME_ICON| `Broken Dataset <https://broken-url.com>`_ ...
```

**Sources:**
- [README.rst:21-25]()
- [README.rst:33-1703]() (dataset entries with icons)

---

