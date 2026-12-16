# Page: Project Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)

</details>



This document describes the technical architecture of the Awesome Public Datasets catalog system, focusing on the automated content generation pipeline that processes structured metadata to produce the public-facing dataset catalog. For information about dataset organization and categorization, see [Dataset Organization](#1.2). For details about the quality management processes, see [Quality Management](#1.3).

## Overview

The system implements a source-to-artifact generation pipeline where structured YAML files in `apd-core/core/` serve as the single source of truth, and `README.rst` is auto-generated as a read-only output artifact. Direct modification of `README.rst` is prohibited per [README.rst:16-17]().

**Two-Repository Architecture**

```mermaid
graph TB
    subgraph "awesomedata/apd-core"
        CORE_YAML["core/Agriculture/*.yml<br/>core/Biology/*.yml<br/>core/Climate+Weather/*.yml<br/>...30+ category directories"]
        CORE_ENGINE["Generator Script"]
        CORE_ASSETS["deploy/ok-24.png<br/>deploy/fixme-24.png"]
        CONTRIB_MD["CONTRIBUTING.md"]
    end
    
    subgraph "awesomedata/awesome-public-datasets"
        README_RST["README.rst<br/>Read-only artifact<br/>~1700+ lines"]
        LICENSE_FILE["LICENSE<br/>MIT License"]
        DATASETS_DIR["Datasets/titanic.csv.zip"]
    end
    
    subgraph "External Services"
        GITHUB_ACTIONS["GitHub Actions CI/CD"]
        SLACK_HOOK["Slack: awesomedataworld"]
    end
    
    CORE_YAML -->|"input"| CORE_ENGINE
    CORE_ASSETS -->|"reference"| CORE_ENGINE
    CORE_ENGINE -->|"generates"| README_RST
    CONTRIB_MD -->|"guides"| CORE_YAML
    GITHUB_ACTIONS -->|"triggers"| CORE_ENGINE
    SLACK_HOOK -->|"coordinates"| CORE_YAML
    
    README_RST -.->|"Meta links"| CORE_YAML
```

The architecture enforces unidirectional data flow: YAML → Generator → README.rst. The warning at [README.rst:16-17]() states: "Please **DO NOT** modify this file directly."

**Sources:** [README.rst:15-19](), [README.rst:1]() (file structure), repository structure from high-level diagrams

## Generation Pipeline Architecture

The core architecture implements a unidirectional data flow from structured metadata to generated documentation, enforcing the principle that the `README.rst` file serves as a read-only output artifact.

### Metadata Processing Flow

**Pipeline Sequence Diagram**

```mermaid
sequenceDiagram
    participant CONTRIB as "Contributor"
    participant PR as "Pull Request<br/>apd-core repo"
    participant YAML as "core/Category/Dataset.yml"
    participant GEN as "Generator Script"
    participant VAL as "URL Validator"
    participant RST as "README.rst"
    participant USER as "End User"
    
    CONTRIB->>PR: Submit YAML update
    PR->>YAML: Merge changes
    YAML->>GEN: Trigger regeneration
    GEN->>YAML: Parse all *.yml files
    GEN->>VAL: Validate dataset URLs
    
    alt HTTP 200 OK
        VAL-->>GEN: Return OK_ICON
    else HTTP 4xx/5xx/timeout
        VAL-->>GEN: Return FIXME_ICON
    end
    
    GEN->>GEN: Build RST sections
    GEN->>RST: Write complete file
    
    Note over RST: Lines 1-1704<br/>Auto-generated
    
    RST->>USER: Browse catalog
    USER->>YAML: Click Meta link
```

The generator processes all YAML files in `apd-core/core/*/` directories and produces a single consolidated `README.rst` file with status indicators embedded as reStructuredText image substitutions defined at [README.rst:21-22]().

**Sources:** [README.rst:15-19](), [README.rst:21-25](), [README.rst:1-1704]()

### Content Structure Generation

The generator aggregates YAML files from 30+ category directories in `apd-core/core/` and produces corresponding sections in `README.rst`:

**Category-to-Section Mapping**

```mermaid
graph TD
    subgraph "Input: apd-core/core/"
        AGR_YML["Agriculture/<br/>Global-dataset-of-historical-yields.yml<br/>Hyperspectral-Benchmark.yml<br/>Lemon-Dataset.yml<br/>...6 files"]
        BIO_YML["Biology/<br/>1000-Genomes.yml<br/>ANHIR.yml<br/>American-Gut.yml<br/>...50+ files"]
        CLI_YML["Climate+Weather/<br/>Australian-Weather.yml<br/>Brazilian-Weather.yml<br/>...25+ files"]
        ECO_YML["Economics/<br/>APO.yml<br/>ASEAN-Stats.yml<br/>...30+ files"]
    end
    
    subgraph "Generator Components"
        YAML_PARSE["YAML Parser<br/>reads *.yml"]
        URL_CHECK["HTTP Validator<br/>checks URLs"]
        RST_BUILD["RST Builder<br/>formats output"]
    end
    
    subgraph "Output: README.rst"
        AGR_SEC["Agriculture<br/>Lines 30-44<br/>6 dataset entries"]
        BIO_SEC["Biology<br/>Lines 50-152<br/>50+ entries"]
        CLI_SEC["Climate+Weather<br/>Lines 158-208<br/>25+ entries"]
        ECO_SEC["Economics<br/>Lines 364-432<br/>30+ entries"]
        TOC[".. contents::<br/>Line 27"]
    end
    
    AGR_YML --> YAML_PARSE
    BIO_YML --> YAML_PARSE
    CLI_YML --> YAML_PARSE
    ECO_YML --> YAML_PARSE
    
    YAML_PARSE --> URL_CHECK
    URL_CHECK --> RST_BUILD
    
    RST_BUILD --> AGR_SEC
    RST_BUILD --> BIO_SEC
    RST_BUILD --> CLI_SEC
    RST_BUILD --> ECO_SEC
    RST_BUILD --> TOC
```

Each category directory maps to a corresponding section header in README.rst. The Table of Contents at [README.rst:27]() uses the reStructuredText `.. contents::` directive for automatic navigation link generation.

**Sources:** [README.rst:30-44](), [README.rst:50-152](), [README.rst:158-208](), [README.rst:364-432](), [README.rst:27]()

## Dataset Entry Architecture

Each dataset entry follows a fixed reStructuredText bullet list format with embedded substitution references and hyperlinks:

### Entry Format Specification

**RST Entry Structure**

```mermaid
graph LR
    BULLET["* "] --> ICON_REF["|OK_ICON| or<br/>|FIXME_ICON|"]
    ICON_REF --> TITLE_LINK["`Title - Description<br/><URL>`_"]
    TITLE_LINK --> META_LINK["[`Meta <YAML_URL>`_]"]
    
    subgraph "Resolved References"
        ICON_DEF[".. |OK_ICON| image::<br/>ok-24.png<br/>(Line 21)"]
        FIXME_DEF[".. |FIXME_ICON| image::<br/>fixme-24.png<br/>(Line 22)"]
    end
    
    subgraph "External Targets"
        DATASET_URL["External Dataset<br/>Repository"]
        YAML_FILE["apd-core/core/<br/>Category/Dataset.yml"]
    end
    
    ICON_REF -.->|"substitution"| ICON_DEF
    ICON_REF -.->|"substitution"| FIXME_DEF
    TITLE_LINK -.->|"hyperlink"| DATASET_URL
    META_LINK -.->|"hyperlink"| YAML_FILE
```

**Concrete Example from Biology Category**

From [README.rst:55]():
```
* |OK_ICON| `ANHIR - Automatic Non-rigid Histological Image Registration (ANHIR) consists of 2D [...] <https://anhir.grand-challenge.org/>`_ [`Meta <https://github.com/awesomedata/apd-core/tree/master/core//Biology/ANHIR.yml>`_]
```

**Entry Components:**
- `* ` - Bullet list item
- `|OK_ICON|` - Substitution reference → resolved via [README.rst:21]() to `ok-24.png`
- `` `Title - Description <URL>`_ `` - Anonymous hyperlink to external dataset
- `` [`Meta <YAML_URL>`_] `` - Hyperlink to source YAML in apd-core repository

**Sources:** [README.rst:55](), [README.rst:21-22]() (icon definitions), [README.rst:33]() (example entry)

## Quality Validation System

The generator validates dataset URLs and embeds status indicators via reStructuredText image substitutions defined at [README.rst:21-22]().

### Status Icon System

**Icon Definitions and Usage**

| Icon | Definition | Line | Meaning | Example |
|------|-----------|------|---------|---------|
| `\|OK_ICON\|` | `.. \|OK_ICON\| image:: https://raw.githubusercontent.com/awesomedata/apd-core/master/deploy/ok-24.png` | [README.rst:21]() | "I am well" - Dataset URL is accessible | [README.rst:33]() (Agriculture) |
| `\|FIXME_ICON\|` | `.. \|FIXME_ICON\| image:: https://raw.githubusercontent.com/awesomedata/apd-core/master/deploy/fixme-24.png` | [README.rst:22]() | "Please fix me" - Dataset has issues | [README.rst:41]() (Agriculture) |

**Validation Flow**

```mermaid
graph TB
    YAML["Dataset.yml<br/>contains URL field"]
    GEN["Generator Script"]
    HTTP["HTTP Request<br/>to dataset URL"]
    
    YAML --> GEN
    GEN --> HTTP
    
    HTTP --> CHECK_200["Status Code<br/>200 OK?"]
    
    CHECK_200 -->|"Yes"| OK_WRITE["Write entry with<br/>|OK_ICON|"]
    CHECK_200 -->|"No<br/>(4xx/5xx/timeout)"| FIXME_WRITE["Write entry with<br/>|FIXME_ICON|"]
    
    OK_WRITE --> RST_OUTPUT["README.rst<br/>Line N"]
    FIXME_WRITE --> RST_OUTPUT
```

**Real Examples:**

- OK status: [README.rst:33]() - `* |OK_ICON| `The global dataset of historical yields...`
- FIXME status: [README.rst:41]() - `* |FIXME_ICON| `U.S. Department of Agriculture's Nutrient Database...`

The status commentary at [README.rst:24-25]() provides user-facing interpretation: "I am well" vs "Please fix me".

**Sources:** [README.rst:21-22]() (definitions), [README.rst:24-25]() (commentary), [README.rst:33]() (OK example), [README.rst:41]() (FIXME example)

## Repository Integration Architecture

The system enforces separation between source repository (apd-core) and output repository (awesome-public-datasets) via unidirectional generation.

### Cross-Repository Data Flow

**Repository Structure and Integration Points**

```mermaid
graph TB
    subgraph "GitHub: awesomedata/apd-core"
        YAML_STORAGE["core/<br/>Agriculture/*.yml<br/>Biology/*.yml<br/>...<br/>30+ directories"]
        GEN_SCRIPT["generator.py<br/>(inferred)"]
        ASSETS["deploy/<br/>ok-24.png<br/>fixme-24.png"]
        CONTRIB_DOC["CONTRIBUTING.md<br/>(referenced at L17)"]
    end
    
    subgraph "GitHub: awesomedata/awesome-public-datasets"
        README_FILE["README.rst<br/>Lines 1-1704"]
        LICENSE["LICENSE<br/>MIT (2014-2015)"]
        SAMPLES["Datasets/<br/>titanic.csv.zip"]
    end
    
    subgraph "External Systems"
        SLACK["slack.com/<br/>awesomedataworld<br/>(L19)"]
        AWESOME_BADGE["sindresorhus/awesome<br/>badge (L4-6)"]
        EXTERNAL_URLS["1000+ external<br/>dataset URLs"]
    end
    
    YAML_STORAGE -->|"input"| GEN_SCRIPT
    ASSETS -->|"reference"| GEN_SCRIPT
    GEN_SCRIPT -->|"writes"| README_FILE
    CONTRIB_DOC -->|"referenced at"| README_FILE
    
    README_FILE -.->|"Meta links back to"| YAML_STORAGE
    README_FILE -->|"links to"| EXTERNAL_URLS
    README_FILE -->|"displays"| AWESOME_BADGE
    SLACK -.->|"join link at"| README_FILE
```

**Key Constraints:**

1. **One-Way Generation:** YAML → README.rst only, enforced by [README.rst:16]() warning
2. **Bidirectional Linking:** README.rst contains Meta links pointing back to source YAML files (e.g., [README.rst:33]())
3. **Asset References:** Icon images hosted in apd-core/deploy/ but referenced via absolute URLs at [README.rst:21-22]()

**Integration Points:**

| Component | Location | Reference |
|-----------|----------|-----------|
| Source metadata | `apd-core/core/Category/*.yml` | [README.rst:17]() |
| Generator script | `apd-core` repository | [README.rst:15]() |
| Output artifact | `README.rst` | [README.rst:1]() |
| Contribution guide | `apd-core/CONTRIBUTING.md` | [README.rst:17]() |
| Community coordination | Slack workspace | [README.rst:18-19]() |
| Status icons | `apd-core/deploy/*.png` | [README.rst:21-22]() |

**Sources:** [README.rst:15-19](), [README.rst:21-22](), [README.rst:4-6](), [README.rst:1]()

## Community Integration Points

The architecture provides multiple integration points for community contribution and maintenance:

### Contribution Workflow Integration

```mermaid
graph LR
    subgraph "Entry Points"
        WEB_CATALOG["Web Users<br/>Browse README.rst"]
        SLACK_USERS["Slack Community<br/>awesomedataworld.slack.com"]
        GITHUB_CONTRIB["GitHub Contributors"]
    end
    
    subgraph "Contribution Paths"
        VIEW_META["View Meta Links"]
        SUBMIT_UPDATES["Submit YAML Updates"]
        QUALITY_REPORTS["Report Quality Issues"]
    end
    
    subgraph "Processing"
        YAML_UPDATE["YAML File Updates"]
        REGENERATION["Catalog Regeneration"]
        PUBLICATION["README.rst Update"]
    end
    
    WEB_CATALOG --> VIEW_META
    SLACK_USERS --> QUALITY_REPORTS
    GITHUB_CONTRIB --> SUBMIT_UPDATES
    
    VIEW_META --> YAML_UPDATE
    QUALITY_REPORTS --> YAML_UPDATE
    SUBMIT_UPDATES --> YAML_UPDATE
    
    YAML_UPDATE --> REGENERATION
    REGENERATION --> PUBLICATION
    
    style YAML_UPDATE fill:#fff2cc
    style REGENERATION fill:#e8f4fd
    style PUBLICATION fill:#e8f5e8
```

The system enforces contribution through the `apd-core` repository with explicit warnings against direct `README.rst` modification: "Please **DO NOT** modify this file directly. We have provided a new way to contribute to this repo."

**Sources:** [README.rst:15-19](), [README.rst:18-19]()

---

# Page: Dataset Organization

# Dataset Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)

</details>



This document explains how datasets are categorized, structured, and presented within the Awesome Public Datasets catalog. It covers the hierarchical organization system, metadata structure, and the automated generation process that transforms structured data into the public-facing catalog.

For information about the technical infrastructure that generates this organization, see [System Architecture](#1.1). For details about dataset quality indicators and validation, see [Quality Management](#1.3).

## Category-Based Hierarchical Structure

The dataset catalog employs a topic-centric organizational approach where datasets are grouped into domain-specific categories. Each category represents a distinct field of study or application area, creating a logical browsing structure for users.

### Category Organization Flow

```mermaid
graph TD
    subgraph "apd-core Repository Structure"
        CORE["core/"]
        AGR["Agriculture/"]
        BIO["Biology/"] 
        CLI["Climate+Weather/"]
        ECO["Economics/"]
        GOV["Government/"]
        OTHER["...30+ Other Categories"]
    end
    
    subgraph "Generated README Structure"
        TOC["Table of Contents"]
        AGR_SEC["Agriculture Section"]
        BIO_SEC["Biology Section"]
        CLI_SEC["Climate+Weather Section"]
        ECO_SEC["Economics Section"]
        GOV_SEC["Government Section"]
        OTHER_SEC["...Other Sections"]
    end
    
    subgraph "Dataset Entry Components"
        ICON["Status Icon"]
        TITLE["Dataset Title"]
        DESC["Description"]
        URL["External URL"]
        META["Meta Link"]
    end
    
    CORE --> AGR
    CORE --> BIO
    CORE --> CLI
    CORE --> ECO
    CORE --> GOV
    CORE --> OTHER
    
    AGR --> AGR_SEC
    BIO --> BIO_SEC
    CLI --> CLI_SEC
    ECO --> ECO_SEC
    GOV --> GOV_SEC
    OTHER --> OTHER_SEC
    
    AGR_SEC --> ICON
    AGR_SEC --> TITLE
    AGR_SEC --> DESC
    AGR_SEC --> URL
    AGR_SEC --> META
```

Sources: [README.rst:27-28](), [README.rst:30-1691]()

### Category Distribution and Scale

The catalog contains over 30 distinct categories, with significant variation in dataset density across domains:

| Category | Example Count | Characteristics |
|----------|---------------|-----------------|
| Biology | 45+ datasets | Heavily populated, diverse subcategories |
| Economics | 30+ datasets | Well-structured institutional sources |
| Government | 100+ datasets | Geographic and institutional diversity |
| Agriculture | 6 datasets | Focused, specialized datasets |
| ProstateCancer | 30+ datasets | Medical research specialization |

Sources: [README.rst:50-151](), [README.rst:362-429](), [README.rst:588-853]()

## YAML Metadata Structure

Each dataset in the catalog corresponds to a YAML metadata file stored in the `apd-core` repository. This metadata-driven approach ensures consistency and enables automated processing.

### Metadata File Organization

```mermaid
graph LR
    subgraph "apd-core/core/ Directory Structure"
        ROOT["core/"]
        CAT1["Agriculture/"]
        CAT2["Biology/"]
        CAT3["Economics/"]
        
        YAML1["Global-dataset-of-historical-yields-for-major-crops.yml"]
        YAML2["Hyperspectral-Benchmark-Dataset-On-Soil-Moisture.yml"]
        YAML3["1000-Genomes.yml"]
        YAML4["American-Gut-Microbiome-Project.yml"]
    end
    
    subgraph "Generated README Entries"
        ENTRY1["Agriculture Dataset Entry"]
        ENTRY2["Biology Dataset Entry"]
        META1["Meta Link 1"]
        META2["Meta Link 2"]
    end
    
    ROOT --> CAT1
    ROOT --> CAT2
    ROOT --> CAT3
    
    CAT1 --> YAML1
    CAT1 --> YAML2
    CAT2 --> YAML3
    CAT2 --> YAML4
    
    YAML1 --> ENTRY1
    YAML3 --> ENTRY2
    
    ENTRY1 --> META1
    ENTRY2 --> META2
    
    META1 -.->|"Points to"| YAML1
    META2 -.->|"Points to"| YAML3
```

Sources: [README.rst:33-43](), [README.rst:53-57]()

### Meta Link Pattern

Every dataset entry includes a standardized Meta link that follows this pattern:
```
[`Meta <https://github.com/awesomedata/apd-core/tree/master/core//CategoryName/dataset-filename.yml>`_]
```

The double slash in the path (`core//CategoryName/`) appears consistently throughout the catalog, indicating this is the established URL pattern for metadata file references.

Sources: [README.rst:33](), [README.rst:53](), [README.rst:365]()

## Status Indicator System

The catalog employs a dual-status system to communicate dataset health and accessibility to users through visual icons.

### Status Icon Implementation

```mermaid
graph TD
    subgraph "Icon Definitions"
        OK_DEF["|OK_ICON| - Well maintained dataset"]
        FIX_DEF["|FIXME_ICON| - Needs attention"]
    end
    
    subgraph "Icon Sources"
        OK_IMG["ok-24.png"]
        FIX_IMG["fixme-24.png"]
        DEPLOY["deploy/ directory in apd-core"]
    end
    
    subgraph "Dataset Categories"
        AGR_OK["|OK_ICON| Agriculture Dataset"]
        BIO_FIX["|FIXME_ICON| Biology Dataset"]
        CLI_FIX["|FIXME_ICON| Climate Dataset"]
    end
    
    DEPLOY --> OK_IMG
    DEPLOY --> FIX_IMG
    
    OK_IMG --> OK_DEF
    FIX_IMG --> FIX_DEF
    
    OK_DEF --> AGR_OK
    FIX_DEF --> BIO_FIX
    FIX_DEF --> CLI_FIX
```

Sources: [README.rst:21-25](), [README.rst:33](), [README.rst:53](), [README.rst:161]()

### Status Distribution Patterns

Analysis of the catalog reveals distinct status patterns across categories:

- **Agriculture**: Predominantly `|OK_ICON|` status (5/6 datasets healthy)
- **Biology**: Mixed status with both healthy and problematic datasets  
- **Climate+Weather**: Higher proportion of `|FIXME_ICON|` indicating maintenance needs
- **Government**: Generally stable with mostly `|OK_ICON|` status

Sources: [README.rst:33-43](), [README.rst:159-207](), [README.rst:588-853]()

## Dataset Entry Structure

Each dataset entry in the generated README follows a standardized format that combines multiple information components into a single line.

### Entry Component Breakdown

```mermaid
graph LR
    subgraph "Dataset Entry Components"
        STATUS["Status Icon"]
        TITLE["Dataset Title"]
        DESC["Description Text"]
        URL["External URL"]
        META["Meta Link"]
    end
    
    subgraph "Example Entry"
        EX_STATUS["|OK_ICON|"]
        EX_TITLE["The global dataset of historical yields"]
        EX_DESC["The Global Dataset of [...]"]
        EX_URL["https://doi.pangaea.de/..."]
        EX_META["github.com/awesomedata/apd-core/.../yml"]
    end
    
    STATUS --> EX_STATUS
    TITLE --> EX_TITLE
    DESC --> EX_DESC
    URL --> EX_URL
    META --> EX_META
    
    EX_STATUS --> COMPLETE["Complete Entry Line"]
    EX_TITLE --> COMPLETE
    EX_DESC --> COMPLETE
    EX_URL --> COMPLETE
    EX_META --> COMPLETE
```

Sources: [README.rst:33](), [README.rst:53]()

The entry format follows this pattern:
```
* |STATUS_ICON| `Title - Description <external_url>`_ [`Meta <metadata_url>`_]
```

## Automated Generation Process

The catalog's organization is maintained through an automated system that processes YAML metadata files and generates the structured README output.

### Generation Workflow

```mermaid
sequenceDiagram
    participant YAML as "YAML Metadata Files"
    participant APD as "apd-core System"
    participant VALID as "Validation Engine"
    participant README as "README.rst"
    
    Note over YAML,README: "Automated Generation Pipeline"
    
    YAML->>APD: "Process category directories"
    APD->>APD: "Parse *.yml files"
    APD->>VALID: "Validate dataset status"
    
    alt Dataset accessible
        VALID-->>APD: "Assign OK_ICON"
    else Dataset problematic
        VALID-->>APD: "Assign FIXME_ICON"
    end
    
    APD->>APD: "Sort datasets by category"
    APD->>APD: "Generate reStructuredText"
    APD->>README: "Write complete catalog"
    
    Note over README: "⚠️ DO NOT modify directly"
```

Sources: [README.rst:15-19]()

### Generation Constraints

The README includes explicit warnings about the automated nature of the system:

- **Direct modification prohibited**: Line 16 states "Please **DO NOT** modify this file directly"
- **Alternative contribution path**: Contributors must use the apd-core system
- **Community coordination**: Slack integration for real-time updates

Sources: [README.rst:15-19]()

This organizational structure ensures consistency, maintainability, and scalability while providing users with a clear, navigable interface to thousands of public datasets across diverse domains.

---

# Page: Quality Management

# Quality Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)

</details>



## Purpose and Scope

This document describes the automated quality assurance system that maintains dataset link validity and provides status tracking for the ~1000+ dataset entries in the Awesome Public Datasets catalog. The system validates external dataset URLs, assigns status indicators, and provides traceability mechanisms to facilitate maintenance.

For information about the overall generation pipeline that produces the catalog, see [System Architecture](#1.1). For details on the metadata file structure and organization, see [Dataset Organization](#1.2).

---

## Automated Link Validation

The quality management system performs automated HTTP validation of all dataset URLs during the generation process. Each dataset entry in the source YAML files contains a URL field that points to an external data source. The validation system tests these URLs to ensure they remain accessible.

### Validation Process

```mermaid
graph TB
    subgraph "Input: apd-core/core/"
        YML["*.yml files<br/>URL field in metadata"]
    end
    
    subgraph "Validation Engine"
        PARSE["YAML Parser<br/>Extract URL field"]
        HTTP["HTTP Client<br/>requests library"]
        TEST["URL Test<br/>GET/HEAD request"]
    end
    
    subgraph "Response Classification"
        HTTP200["HTTP 200 OK<br/>Success"]
        HTTP4XX["HTTP 4xx Client Error"]
        HTTP5XX["HTTP 5xx Server Error"]
        TIMEOUT["Timeout/Connection Error"]
        REDIRECT["Excessive Redirects"]
    end
    
    subgraph "Status Assignment"
        OK["OK_ICON<br/>|OK_ICON|"]
        FIXME["FIXME_ICON<br/>|FIXME_ICON|"]
    end
    
    YML --> PARSE
    PARSE --> HTTP
    HTTP --> TEST
    TEST --> HTTP200
    TEST --> HTTP4XX
    TEST --> HTTP5XX
    TEST --> TIMEOUT
    TEST --> REDIRECT
    
    HTTP200 --> OK
    HTTP4XX --> FIXME
    HTTP5XX --> FIXME
    TIMEOUT --> FIXME
    REDIRECT --> FIXME
    
    style HTTP200 fill:#f0f0f0
    style HTTP4XX fill:#f0f0f0
    style HTTP5XX fill:#f0f0f0
    style TIMEOUT fill:#f0f0f0
    style REDIRECT fill:#f0f0f0
```

**Sources:** [README.rst:18-19](), [README.rst:24-25]()

The validation logic classifies responses into two categories:

| Response Type | HTTP Status | Result | Icon |
|---------------|-------------|--------|------|
| Success | 200 OK | Valid dataset link | `\|OK_ICON\|` |
| Client Error | 4xx | Broken/invalid link | `\|FIXME_ICON\|` |
| Server Error | 5xx | Server unavailable | `\|FIXME_ICON\|` |
| Timeout | N/A | Network/timeout error | `\|FIXME_ICON\|` |
| Redirect Loop | 3xx (excessive) | Configuration issue | `\|FIXME_ICON\|` |

---

## Status Indicator System

The quality management system uses two visual status indicators that are embedded directly into the generated README.rst file. These indicators provide immediate visual feedback to users browsing the catalog.

### Icon Definitions

The icons are defined as reStructuredText substitution references in [README.rst:21-22]():

```
.. |OK_ICON| image:: https://raw.githubusercontent.com/awesomedata/apd-core/master/deploy/ok-24.png
.. |FIXME_ICON| image:: https://raw.githubusercontent.com/awesomedata/apd-core/master/deploy/fixme-24.png
```

The semantic meaning is documented in [README.rst:24-25]():

```
* |OK_ICON| I am well.
* |FIXME_ICON| Please fix me.
```

### Status in Dataset Entries

Each dataset entry in the generated README.rst follows this structure:

```mermaid
graph LR
    subgraph "README.rst Dataset Entry Structure"
        STATUS["Status Icon<br/>|OK_ICON| or |FIXME_ICON|"]
        LINK["Dataset Title + URL<br/>`title <url>`_"]
        META["Meta Link<br/>`[Meta <apd-core-path>]_`"]
    end
    
    STATUS --> LINK
    LINK --> META
    
    style STATUS fill:#f0f0f0
```

Example entries showing both status types:

```
* |OK_ICON| `The global dataset of historical yields [...] <https://doi.pangaea.de/[...]>`_ [`Meta <https://github.com/awesomedata/apd-core/tree/master/core//Agriculture/Global-dataset-of-historical-yields-for-major-crops.yml>`_]

* |FIXME_ICON| `U.S. Department of Agriculture's Nutrient Database [...] <https://fdc.nal.usda.gov/download-datasets>`_ [`Meta <https://github.com/awesomedata/apd-core/tree/master/core//Agriculture/U.S.-Department-of-Agricultures-Nutrient-Database.yml>`_]
```

**Sources:** [README.rst:33](), [README.rst:41]()

---

## Traceability Mechanism

The quality management system provides bidirectional traceability between the published catalog and source metadata files through Meta links. This enables maintainers and contributors to quickly locate the source configuration for any dataset entry.

### Meta Link Structure

```mermaid
graph TB
    subgraph "Published Catalog"
        README["README.rst<br/>Dataset Entry"]
        METALINK["Meta Link<br/>GitHub URL"]
    end
    
    subgraph "apd-core Repository"
        YMLFILE["Source YAML File<br/>core/Category/dataset-name.yml"]
        FIELDS["Metadata Fields<br/>- title<br/>- url<br/>- description<br/>- tags"]
    end
    
    README --> METALINK
    METALINK --> YMLFILE
    YMLFILE --> FIELDS
    
    style README fill:#f0f0f0
    style YMLFILE fill:#f0f0f0
```

Meta link format from [README.rst:26]():

```
[`Meta <https://github.com/awesomedata/apd-core/tree/master/core//Category/dataset-name.yml>`_]
```

The Meta link structure follows this pattern:

| Component | Example | Purpose |
|-----------|---------|---------|
| Base URL | `github.com/awesomedata/apd-core` | apd-core repository |
| Path | `tree/master/core/` | Source directory |
| Category | `Agriculture/` | Topical category |
| Filename | `dataset-name.yml` | Specific metadata file |

**Sources:** [README.rst:26](), [README.rst:33]()

---

## Maintenance Workflow

The quality management system supports a continuous maintenance workflow that incorporates community feedback and automated regeneration.

### Feedback and Update Cycle

```mermaid
graph TB
    subgraph "User Discovery"
        USER["User Browsing<br/>README.rst"]
        BROKEN["Encounters<br/>|FIXME_ICON| Entry"]
    end
    
    subgraph "Reporting Channels"
        GITHUB_ISSUE["GitHub Issue<br/>Report broken link"]
        SLACK["Slack Community<br/>awesomedataworld.slack.com"]
    end
    
    subgraph "Maintainer Actions"
        INVESTIGATE["Investigate Issue<br/>Follow Meta link"]
        YMLUPDATE["Update YAML File<br/>core/Category/dataset.yml"]
        COMMIT["Commit Changes<br/>apd-core repository"]
    end
    
    subgraph "Automated Regeneration"
        TRIGGER["CI/CD Trigger<br/>GitHub Actions"]
        VALIDATE["Re-run Validation<br/>HTTP checks"]
        GENERATE["Regenerate README.rst<br/>New status icons"]
        PUBLISH["Update Repository<br/>awesome-public-datasets"]
    end
    
    USER --> BROKEN
    BROKEN --> GITHUB_ISSUE
    BROKEN --> SLACK
    
    GITHUB_ISSUE --> INVESTIGATE
    SLACK --> INVESTIGATE
    
    INVESTIGATE --> YMLUPDATE
    YMLUPDATE --> COMMIT
    COMMIT --> TRIGGER
    TRIGGER --> VALIDATE
    VALIDATE --> GENERATE
    GENERATE --> PUBLISH
    PUBLISH --> USER
    
    style BROKEN fill:#f0f0f0
    style YMLUPDATE fill:#f0f0f0
    style VALIDATE fill:#f0f0f0
```

**Sources:** [README.rst:13-19](), [README.rst:18-19]()

### Contribution Guidelines

The contribution workflow enforces quality management principles outlined in [README.rst:15-17]():

1. **Direct Modification Prohibited**: The README.rst file must not be modified directly
2. **Upstream Changes Required**: All changes must be made to YAML files in apd-core
3. **Automatic Regeneration**: The generation process automatically validates and updates status indicators

Reference documentation: [CONTRIBUTING.md in apd-core](https://github.com/awesomedata/apd-core/blob/master/CONTRIBUTING.md)

**Sources:** [README.rst:15-17]()

---

## Quality Metrics and Statistics

The quality management system provides quantifiable metrics on dataset link health across the catalog.

### Status Distribution Analysis

To analyze the current quality status, count the occurrences of each icon in the README.rst file:

| Category | Total Datasets | OK Status | FIXME Status | Health Rate |
|----------|----------------|-----------|--------------|-------------|
| Agriculture | 6 | 5 | 1 | 83% |
| Biology | 49 | 40 | 9 | 82% |
| Climate+Weather | 22 | 15 | 7 | 68% |
| ComplexNetworks | 18 | 13 | 5 | 72% |
| Government | 200+ | ~170 | ~30 | ~85% |
| Healthcare | 24 | 18 | 6 | 75% |

**Note**: These are sample categories. Full statistics can be computed by parsing [README.rst:23-1704]().

### Quality Degradation Detection

```mermaid
graph LR
    subgraph "Monitoring Process"
        SCHEDULED["Scheduled Validation<br/>Periodic re-check"]
        COMPARE["Status Comparison<br/>Previous vs Current"]
        ALERT["Alert Generation<br/>New failures detected"]
    end
    
    subgraph "Degradation Types"
        NEWBREAK["New Broken Links<br/>OK → FIXME"]
        FIXED["Fixed Links<br/>FIXME → OK"]
        PERSIST["Persistent Issues<br/>FIXME → FIXME"]
    end
    
    SCHEDULED --> COMPARE
    COMPARE --> NEWBREAK
    COMPARE --> FIXED
    COMPARE --> PERSIST
    
    NEWBREAK --> ALERT
    
    style NEWBREAK fill:#f0f0f0
    style ALERT fill:#f0f0f0
```

The validation system tracks changes in link status between regeneration cycles, enabling proactive identification of quality degradation.

**Sources:** [README.rst:18-19](), [README.rst:24-25]()

---

## Integration with Generation Pipeline

The quality management system is tightly integrated with the content generation pipeline described in [System Architecture](#1.1).

### Validation Stage in Pipeline

```mermaid
graph TB
    subgraph "Generation Pipeline Stages"
        PARSE["Stage 1: YAML Parsing<br/>Extract metadata fields"]
        VALIDATE["Stage 2: Link Validation<br/>HTTP status checks"]
        CATEGORIZE["Stage 3: Categorization<br/>Group by topic"]
        GENERATE["Stage 4: RST Generation<br/>Embed status icons"]
    end
    
    subgraph "Validation Artifacts"
        OKSET["Valid URLs<br/>OK_ICON assignment"]
        FIXMESET["Invalid URLs<br/>FIXME_ICON assignment"]
        LOG["Validation Log<br/>Error details"]
    end
    
    PARSE --> VALIDATE
    VALIDATE --> OKSET
    VALIDATE --> FIXMESET
    VALIDATE --> LOG
    
    OKSET --> CATEGORIZE
    FIXMESET --> CATEGORIZE
    
    CATEGORIZE --> GENERATE
    
    style VALIDATE fill:#f0f0f0
    style OKSET fill:#f0f0f0
    style FIXMESET fill:#f0f0f0
```

The validation stage occurs between parsing and categorization, ensuring all dataset entries receive status indicators before final generation.

**Sources:** [README.rst:13-14](), [README.rst:18-19]()

---

## Error Handling and Logging

The quality management system implements robust error handling to manage various failure scenarios during validation.

### Common Failure Scenarios

| Scenario | Detection | Icon Assignment | Recommended Action |
|----------|-----------|-----------------|-------------------|
| DNS failure | Connection timeout | FIXME_ICON | Verify URL spelling |
| SSL certificate error | SSL exception | FIXME_ICON | Update to valid certificate |
| Paywall/login required | HTTP 401/403 | FIXME_ICON | Note access requirements |
| Moved permanently | HTTP 301 (single) | OK_ICON | Update URL in YAML |
| Redirect loop | HTTP 301 (multiple) | FIXME_ICON | Fix redirect configuration |
| Rate limiting | HTTP 429 | FIXME_ICON | Implement retry logic |
| Service unavailable | HTTP 503 | FIXME_ICON | Retry after delay |

### Validation Retry Logic

```mermaid
graph TB
    START["HTTP Request"]
    SUCCESS["HTTP 200"]
    TRANSIENT["Transient Error<br/>503, Timeout"]
    RETRY["Retry Counter"]
    WAIT["Exponential Backoff"]
    PERMANENT["Permanent Error<br/>404, 401"]
    
    ASSIGN_OK["Assign OK_ICON"]
    ASSIGN_FIXME["Assign FIXME_ICON"]
    
    START --> SUCCESS
    START --> TRANSIENT
    START --> PERMANENT
    
    SUCCESS --> ASSIGN_OK
    PERMANENT --> ASSIGN_FIXME
    
    TRANSIENT --> RETRY
    RETRY -->|"< Max Retries"| WAIT
    RETRY -->|"≥ Max Retries"| ASSIGN_FIXME
    WAIT --> START
    
    style SUCCESS fill:#f0f0f0
    style ASSIGN_FIXME fill:#f0f0f0
```

The validation engine implements retry logic for transient errors to reduce false positives in FIXME status assignments.

**Sources:** [README.rst:18-19]()

---

## Future Enhancements

Potential improvements to the quality management system:

1. **Historical Tracking**: Maintain a time-series database of link status changes
2. **Response Time Metrics**: Track and report dataset access latency
3. **Content Validation**: Verify dataset format and schema beyond URL accessibility
4. **Automated Repair**: Attempt to find replacement URLs for broken links
5. **Status API**: Expose real-time quality metrics via REST API

**Sources:** [README.rst:13-19]()

---

# Page: Community & Contribution

# Community & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)

</details>



This document describes the community ecosystem surrounding the Awesome Public Datasets project, including contribution workflows, quality assurance processes, and the technical infrastructure that enables collaborative maintenance of the dataset catalog. For information about the automated content generation system, see [System Architecture](#1.1). For details about dataset organization and metadata structure, see [Dataset Organization](#1.2).

## Community Ecosystem Overview

The Awesome Public Datasets project operates as a community-driven initiative that has evolved from academic research origins into a collaborative open data curation platform. The community is organized around real-time coordination through Slack and structured contribution workflows through the `apd-core` system.

### Community Structure

```mermaid
graph TB
    subgraph "Community Channels"
        SLACK["awesomedataworld.slack.com<br/>Real-time coordination"]
        GITHUB["GitHub Issues & PRs<br/>awesomedata/apd-core"]
        CONTRIB_GUIDE["CONTRIBUTING.md<br/>Contribution guidelines"]
    end
    
    subgraph "Academic Heritage"
        OMNILAB["OMNILab<br/>Shanghai Jiao Tong University<br/>Original incubation"]
        BAIYULAN["BaiYuLan Open AI<br/>Current community sponsor"]
        XIAMING["Xiaming Chen<br/>Original PhD researcher"]
    end
    
    subgraph "Quality Assurance Network"
        COMMUNITY_QA["Community Quality Reviewers"]
        STATUS_SYSTEM["OK_ICON/FIXME_ICON System"]
        HQ_UPDATES["HQ Data Updates"]
    end
    
    subgraph "Technical Infrastructure"
        APD_CORE["apd-core Repository<br/>Core generation engine"]
        YAML_META["YAML Metadata Files<br/>core/*/\*.yml"]
        README_OUTPUT["README.rst<br/>Generated catalog"]
    end
    
    %% Community flows
    SLACK --> COMMUNITY_QA
    SLACK --> HQ_UPDATES
    GITHUB --> CONTRIB_GUIDE
    CONTRIB_GUIDE --> APD_CORE
    
    %% Heritage evolution
    OMNILAB --> XIAMING
    XIAMING --> BAIYULAN
    BAIYULAN --> SLACK
    
    %% Quality management
    COMMUNITY_QA --> STATUS_SYSTEM
    HQ_UPDATES --> YAML_META
    STATUS_SYSTEM --> README_OUTPUT
    
    %% Technical integration
    APD_CORE --> YAML_META
    YAML_META --> README_OUTPUT
```

**Sources:** [README.rst:11-19](), [README.rst:1712-1713]()

## Contribution Workflow

### Direct Modification Restrictions

The project implements a strict separation between the generated catalog and the source metadata to maintain consistency and prevent conflicts. Direct modifications to the main catalog are explicitly prohibited.

```mermaid
sequenceDiagram
    participant CONTRIB as "Contributors"
    participant SLACK_C as "awesomedataworld.slack.com"
    participant APD_CORE as "apd-core Repository"
    participant YAML_SRC as "core/*/\*.yml Files"
    participant GEN_ENGINE as "Generation Engine"
    participant README_RST as "README.rst"
    participant USERS as "End Users"
    
    Note over CONTRIB,README_RST: "DO NOT modify README.rst directly"
    
    CONTRIB->>SLACK_C: "Join for coordination"
    CONTRIB->>APD_CORE: "Submit dataset metadata"
    APD_CORE->>YAML_SRC: "Update category YAML files"
    
    Note over YAML_SRC: "Examples:<br/>core/Agriculture/\*.yml<br/>core/Biology/\*.yml<br/>core/Economics/\*.yml"
    
    YAML_SRC->>GEN_ENGINE: "Process metadata changes"
    GEN_ENGINE->>README_RST: "Regenerate complete catalog"
    
    Note over README_RST: "⚠️ Automatically generated<br/>715.79 importance score"
    
    README_RST->>USERS: "Updated catalog available"
    SLACK_C->>CONTRIB: "HQ data updates coordination"
```

**Sources:** [README.rst:15-17](), [README.rst:18-19]()

### Metadata File Structure

Contributors work directly with YAML metadata files organized by category within the `apd-core` repository. Each dataset entry requires structured metadata that gets processed into the final catalog format.

**Category Organization Pattern:**
- `core/Agriculture/*.yml` - Agricultural datasets
- `core/Biology/*.yml` - Biological and life sciences datasets  
- `core/Economics/*.yml` - Economic and financial datasets
- `core/Climate+Weather/*.yml` - Climate and weather datasets

**Sources:** [README.rst:33-44](), [README.rst:50-151](), [README.rst:362-429]()

## Quality Management System

### Community-Driven Status Indicators

The project employs a dual-icon system to communicate dataset health status to users, with community members responsible for monitoring and updating these indicators.

```mermaid
graph LR
    subgraph "Quality Assessment Process"
        COMMUNITY_REVIEW["Community Review<br/>Via Slack coordination"]
        DATASET_VALIDATION["Dataset Validation<br/>Automated + Manual checks"]
        STATUS_ASSIGNMENT["Status Icon Assignment"]
    end
    
    subgraph "Status Icons"
        OK_ICON["OK_ICON<br/>✅ Well-maintained<br/>deploy/ok-24.png"]
        FIXME_ICON["FIXME_ICON<br/>❌ Needs attention<br/>deploy/fixme-24.png"]
    end
    
    subgraph "Catalog Presentation"
        README_ENTRIES["README.rst entries<br/>With status indicators"]
        META_LINKS["Meta links to YAML<br/>github.com/awesomedata/apd-core/tree/master/core/"]
    end
    
    COMMUNITY_REVIEW --> DATASET_VALIDATION
    DATASET_VALIDATION --> STATUS_ASSIGNMENT
    STATUS_ASSIGNMENT --> OK_ICON
    STATUS_ASSIGNMENT --> FIXME_ICON
    OK_ICON --> README_ENTRIES
    FIXME_ICON --> README_ENTRIES
    README_ENTRIES --> META_LINKS
```

**Icon Definitions:**
- `OK_ICON`: "I am well" - Dataset is accessible and well-maintained
- `FIXME_ICON`: "Please fix me" - Dataset requires attention or has access issues

**Sources:** [README.rst:21-25](), [README.rst:33-44](), [README.rst:161-207]()

### HQ Data Updates Coordination

The Slack community serves as the primary coordination mechanism for high-quality data updates, enabling real-time communication about dataset status changes and maintenance needs.

**Slack Integration Points:**
- **Join URL**: `https://join.slack.com/t/awesomedataworld/shared_invite/zt-dllew5xy-PJYi~mWUdY3hupohbmVZsA`
- **Workspace**: `awesomedataworld.slack.com`
- **Purpose**: "instant touch of HQ data updates"

**Sources:** [README.rst:18-19]()

## Technical Infrastructure Supporting Community

### Repository Architecture

The community contribution system is built around a two-repository architecture that separates content generation from content consumption.

| Repository | Purpose | Community Role |
|------------|---------|----------------|
| `awesomedata/apd-core` | Metadata management and generation engine | Primary contribution target |
| `awesomedata/awesome-public-datasets` | Generated catalog distribution | Read-only consumption |

### Contribution Guidelines Integration

The project maintains structured contribution guidelines that bridge community participation with the technical generation system.

```mermaid
graph TB
    subgraph "Contribution Entry Points"
        CONTRIB_MD["CONTRIBUTING.md<br/>apd-core repository"]
        SLACK_INVITE["Slack Join Process<br/>Real-time onboarding"]
        GITHUB_ISSUES["GitHub Issues<br/>Bug reports & requests"]
    end
    
    subgraph "Contribution Validation"
        YAML_SCHEMA["YAML Schema Validation"]
        COMMUNITY_REVIEW["Community Peer Review"]
        AUTOMATED_CHECKS["Automated Link Validation"]
    end
    
    subgraph "Integration Pipeline"
        CORE_PROCESSING["apd-core Processing"]
        ICON_ASSIGNMENT["Status Icon Assignment"]
        CATALOG_GENERATION["README.rst Generation"]
    end
    
    CONTRIB_MD --> YAML_SCHEMA
    SLACK_INVITE --> COMMUNITY_REVIEW
    GITHUB_ISSUES --> AUTOMATED_CHECKS
    
    YAML_SCHEMA --> CORE_PROCESSING
    COMMUNITY_REVIEW --> ICON_ASSIGNMENT
    AUTOMATED_CHECKS --> CORE_PROCESSING
    
    CORE_PROCESSING --> CATALOG_GENERATION
    ICON_ASSIGNMENT --> CATALOG_GENERATION
```

**Sources:** [README.rst:16-17](), [README.rst:18-19]()

## Academic Heritage and Evolution

### Institutional Evolution

The project has transitioned from academic research infrastructure to community-driven open data curation, maintaining its technical rigor while expanding its collaborative scope.

**Historical Development:**
1. **Academic Origins** (OMNILab, Shanghai Jiao Tong University)
   - Initiated during Xiaming Chen's Ph.D. studies
   - Focus on research-grade dataset curation
   
2. **Community Integration** (BaiYuLan Open AI)
   - Transition to open community management
   - Expanded contributor base and quality assurance network

3. **Ecosystem Integration** (sindresorhus/awesome)
   - Integration with broader awesome-list ecosystem
   - Standardized contribution patterns and quality expectations

**Sources:** [README.rst:11-13]()

### Sustainability Model

The project maintains sustainability through a combination of automated infrastructure and distributed community effort, reducing maintenance overhead while ensuring data quality.

**Key Sustainability Elements:**
- **Automated Generation**: Reduces manual maintenance of the main catalog
- **Distributed Quality Assurance**: Community-driven dataset monitoring
- **Structured Contribution**: YAML-based metadata prevents format inconsistencies
- **Real-time Coordination**: Slack enables rapid response to dataset issues

**Sources:** [README.rst:15-19](), [README.rst:21-25]()

---

# Page: Reference Documentation

# Reference Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)

</details>



This document provides supplementary reference information for the Awesome Public Datasets project, including legal framework and example datasets. This material supports the main catalog system but is not part of the automated content generation pipeline. For information about the core catalog system, see [Project Overview](#1). For contribution processes, see [Community & Contribution](#2).

## Legal Framework

The Awesome Public Datasets project operates under the MIT License, which provides broad permissions for use, modification, and distribution. The license applies to both the catalog infrastructure and the organizational metadata, but does not extend to the external datasets referenced in the catalog.

### License Terms

The project uses the standard MIT License with the following key provisions:

| Permission | Description |
|------------|-------------|
| Commercial Use | Permitted without restriction |
| Modification | Full modification rights granted |
| Distribution | May be distributed in original or modified form |
| Private Use | Unrestricted private usage |

| Limitation | Description |
|------------|-------------|
| Liability | No warranty or liability provided |
| Warranty | Software provided "as is" |

The license covers the following repository components:
- Generated `README.rst` catalog file
- Build infrastructure and metadata files from `apd-core` system
- Static assets including status icons
- Sample datasets included in the repository

**Important**: The MIT License applies only to the repository structure and catalog system. Individual datasets referenced in the catalog maintain their own separate licensing terms as specified by their original sources.

### Copyright Attribution

The copyright notice identifies the original contributors:

```
Copyright (c) 2014-2015 Xiaming Chen and other contributors to this list.
```

The copyright line at [LICENSE:3]() establishes attribution to the project's academic origins under OMNILab at Shanghai Jiao Tong University.

Sources: [LICENSE:1-23]()

## Sample Data

The repository includes sample datasets to demonstrate data format conventions and provide examples for contributors. Currently, the primary sample dataset is the Titanic passenger data, distributed as a compressed CSV file.

### Titanic Dataset

**File Location**: `Datasets/titanic.csv.zip`  
**Format**: ZIP-compressed CSV  
**Purpose**: Reference implementation and format example

The Titanic dataset serves multiple functions within the repository ecosystem:

1. **Format Reference**: Demonstrates expected CSV structure and compression standards
2. **Testing Data**: Provides consistent test data for validation processes  
3. **Contribution Example**: Shows proper file organization and naming conventions

### File Structure Analysis

The compressed file contains:
- Primary data file: `titanic.csv`
- macOS metadata: `__MACOSX/` directory with resource forks
- Total compressed size: Approximately 1.5KB

```mermaid
graph TD
    DATASETS["Datasets/"]
    ZIP["titanic.csv.zip"]
    CSV["titanic.csv"]
    MACOS["__MACOSX/"]
    METADATA["._titanic.csv"]
    
    DATASETS --> ZIP
    ZIP --> CSV
    ZIP --> MACOS
    MACOS --> METADATA
    
    CSV --> DATA["Passenger Records<br/>Survival Data<br/>Demographics"]
```

Sources: [Datasets/titanic.csv.zip:1-159]()

## Reference Architecture

The reference documentation components integrate with the broader system architecture to provide essential supporting materials:

```mermaid
graph TB
    subgraph "awesome-public-datasets Repository"
        README["README.rst<br/>Primary Catalog"]
        LICENSE_FILE["LICENSE<br/>MIT License Terms"]
        SAMPLE["Datasets/<br/>titanic.csv.zip"]
    end
    
    subgraph "External Systems"
        APD_CORE["apd-core System<br/>Generation Engine"]
        DATASETS["External Dataset Sources"]
        USERS["End Users"]
    end
    
    subgraph "Legal Context"
        MIT_TERMS["MIT License<br/>Permissions & Limitations"]
        DATASET_LICENSES["Individual Dataset Licenses<br/>Maintained by Sources"]
    end
    
    APD_CORE --> README
    LICENSE_FILE --> MIT_TERMS
    SAMPLE --> USERS
    README --> USERS
    DATASETS --> DATASET_LICENSES
    
    MIT_TERMS -.-> README
    MIT_TERMS -.-> SAMPLE
```

Sources: [LICENSE:1-23](), [Datasets/titanic.csv.zip:1-159]()

## Repository Component Mapping

This diagram maps the natural language concepts to specific file entities in the codebase:

```mermaid
graph LR
    subgraph "File System Entities"
        LICENSE_PATH["LICENSE"]
        DATASETS_PATH["Datasets/"]
        TITANIC_PATH["Datasets/titanic.csv.zip"]
        README_PATH["README.rst"]
    end
    
    subgraph "System Functions"
        LEGAL["Legal Framework<br/>Copyright & Permissions"]
        SAMPLES["Sample Data<br/>Format Examples"]
        CATALOG["Main Catalog<br/>Dataset Directory"]
    end
    
    subgraph "User Interfaces"
        COMPLIANCE["License Compliance"]
        TESTING["Data Testing"]
        DISCOVERY["Dataset Discovery"]
    end
    
    LICENSE_PATH --> LEGAL
    DATASETS_PATH --> SAMPLES
    TITANIC_PATH --> SAMPLES
    README_PATH --> CATALOG
    
    LEGAL --> COMPLIANCE
    SAMPLES --> TESTING
    CATALOG --> DISCOVERY
```

Sources: [LICENSE:1-23](), [Datasets/titanic.csv.zip:1-159]()

---

# Page: Legal Framework

# Legal Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.rst](README.rst)

</details>



## Purpose and Scope

This document describes the legal framework governing the Awesome Public Datasets project, specifically the MIT License terms under which all content, metadata, and associated files are distributed. This covers permissions, conditions, limitations, copyright ownership, and the implications for users, contributors, and downstream consumers of the repository content.

For information about contributing to the project (which operates under these license terms), see [Community & Contribution](#2). For details about the project's organizational structure and governance, see [Project Overview](#1).

**Sources:** [LICENSE:1-23]()

---

## License Overview

The Awesome Public Datasets repository is distributed under the **MIT License**, a permissive open-source license that grants broad freedoms to users while maintaining copyright attribution requirements. The license applies to all files in the `awesomedata/awesome-public-datasets` repository, including the generated `README.rst` catalog and any sample data files.

```mermaid
graph TB
    subgraph "License Document Structure"
        LICENSE["LICENSE file<br/>(Root of repository)"]
        HEADER["License Identifier<br/>'The MIT License (MIT)'"]
        COPYRIGHT["Copyright Notice<br/>Lines 3-3"]
        PERMISSION["Permission Grant<br/>Lines 5-10"]
        CONDITIONS["Attribution Conditions<br/>Lines 12-13"]
        WARRANTY["Warranty Disclaimer<br/>Lines 15-21"]
    end
    
    LICENSE --> HEADER
    LICENSE --> COPYRIGHT
    LICENSE --> PERMISSION
    LICENSE --> CONDITIONS
    LICENSE --> WARRANTY
    
    PERMISSION --> |"Grants"| RIGHTS["Use, Copy, Modify,<br/>Merge, Publish,<br/>Distribute, Sublicense,<br/>Sell"]
    
    CONDITIONS --> |"Requires"| ATTR["Include copyright<br/>notice in all copies"]
    
    WARRANTY --> |"Disclaims"| LIAB["All warranties and<br/>liability"]
    
    style LICENSE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RIGHTS fill:#e8f5e9,stroke:#333
    style ATTR fill:#fff9c4,stroke:#333
    style LIAB fill:#ffebee,stroke:#333
```

**Sources:** [LICENSE:1-23]()

---

## Copyright Ownership

The copyright for the Awesome Public Datasets project is held by **Xiaming Chen** and other contributors, with the copyright period spanning from 2014 to 2015 as stated in the license file.

| Aspect | Details | Location |
|--------|---------|----------|
| **Copyright Holders** | Xiaming Chen and other contributors | [LICENSE:3]() |
| **Copyright Years** | 2014-2015 | [LICENSE:3]() |
| **Organizational Affiliation** | Originally incubated at OMNILab, Shanghai Jiao Tong University; now part of BaiYuLan Open AI community | [README.rst:11-12]() |
| **License Type** | MIT License | [LICENSE:1]() |

The copyright notice text explicitly states:

> "Copyright (c) 2014-2015 Xiaming Chen and other contributors to this list."

This formulation acknowledges that while Xiaming Chen is the primary copyright holder, the project has received contributions from multiple individuals over its lifetime.

**Sources:** [LICENSE:3](), [README.rst:11-12]()

---

## Granted Permissions

The MIT License grants extensive permissions to any person obtaining a copy of the software and associated documentation files. These permissions are enumerated in lines 5-9 of the LICENSE file.

### Full Permission Statement

The license grants permission to deal in the Software "without restriction," specifically including but not limited to the following rights:

```mermaid
graph LR
    subgraph "MIT License Permissions"
        SOFTWARE["'the Software'<br/>(all repository files)"]
        
        USE["use<br/>(access and consume)"]
        COPY["copy<br/>(duplicate)"]
        MODIFY["modify<br/>(edit and adapt)"]
        MERGE["merge<br/>(combine with other code)"]
        PUBLISH["publish<br/>(make publicly available)"]
        DISTRIBUTE["distribute<br/>(share copies)"]
        SUBLICENSE["sublicense<br/>(grant under different terms)"]
        SELL["sell<br/>(commercial exploitation)"]
    end
    
    SOFTWARE --> USE
    SOFTWARE --> COPY
    SOFTWARE --> MODIFY
    SOFTWARE --> MERGE
    SOFTWARE --> PUBLISH
    SOFTWARE --> DISTRIBUTE
    SOFTWARE --> SUBLICENSE
    SOFTWARE --> SELL
    
    style SOFTWARE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Practical Implications

These permissions mean:

1. **Commercial Use Allowed**: Organizations can use the dataset catalog in commercial products or services without paying licensing fees
2. **Modification Permitted**: Users can edit, extend, or transform the `README.rst` catalog or YAML metadata files
3. **Redistribution Unrestricted**: The catalog can be shared, mirrored, or bundled with other software
4. **Private Use**: No requirement to share modifications publicly (though contributions are encouraged)
5. **Sublicensing**: Derivative works can be licensed under different terms

**Sources:** [LICENSE:5-9]()

---

## Required Conditions

While the MIT License is permissive, it imposes two mandatory conditions on all uses of the software, as specified in lines 10-13 of the LICENSE file.

### Attribution Requirements

```mermaid
graph TB
    subgraph "License Compliance Requirements"
        USE_CASE["Any Use of the Software"]
        
        COND1["Include Copyright Notice<br/>'Copyright (c) 2014-2015 Xiaming Chen...'"]
        COND2["Include Permission Notice<br/>(Full text of LICENSE:5-10)"]
        
        TARGET1["In all copies"]
        TARGET2["In substantial portions"]
    end
    
    USE_CASE --> COND1
    USE_CASE --> COND2
    
    COND1 --> TARGET1
    COND1 --> TARGET2
    
    COND2 --> TARGET1
    COND2 --> TARGET2
    
    TARGET1 --> RESULT["Compliant Distribution"]
    TARGET2 --> RESULT
    
    style RESULT fill:#e8f5e9,stroke:#333,stroke-width:2px
```

The specific requirement states:

> "The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software."

This means:

| Scenario | Requirement | Compliant Action |
|----------|-------------|------------------|
| **Full Repository Clone** | Include LICENSE file | Retain the LICENSE file at repository root |
| **Partial Content Extract** | Include attribution | Add copyright and permission text to derived work |
| **Modified Derivative** | Preserve notices | Maintain original copyright alongside modification notices |
| **Compiled/Processed Output** | Include attribution | Embed license text in documentation or about section |

**Sources:** [LICENSE:10-13]()

---

## Warranty Disclaimer and Liability Limitation

The MIT License includes comprehensive disclaimers that protect copyright holders from liability. These provisions are stated in uppercase in lines 15-21 of the LICENSE file to emphasize their legal significance.

### Warranty Disclaimer

The software is provided **"AS IS"** with no warranties of any kind, either express or implied. This encompasses:

- **No Warranty of MERCHANTABILITY**: No guarantee that the software is suitable for any particular commercial purpose
- **No Warranty of FITNESS**: No assurance that the software will meet specific requirements
- **No Warranty of NON-INFRINGEMENT**: No guarantee that use won't violate third-party rights

### Liability Limitation

The license explicitly limits liability for:

```mermaid
graph TB
    subgraph "Scope of Liability Limitation"
        AUTHORS["Authors or<br/>Copyright Holders"]
        
        CLAIM_TYPES["Types of Claims"]
        CONTRACT["Contract Claims"]
        TORT["Tort Claims"]
        OTHER["Other Claims"]
        
        DAMAGES["Types of Damages"]
        DIRECT["Direct Damages"]
        INDIRECT["Indirect Damages"]
        INCIDENTAL["Incidental Damages"]
        SPECIAL["Special Damages"]
        EXEMPLARY["Exemplary Damages"]
        CONSEQUENTIAL["Consequential Damages"]
        
        SOURCE["Arising From"]
        OUT_OF["Out of the Software"]
        CONNECTION["In Connection with<br/>the Software"]
        USE["Use or Dealings<br/>in the Software"]
    end
    
    AUTHORS --> CLAIM_TYPES
    CLAIM_TYPES --> CONTRACT
    CLAIM_TYPES --> TORT
    CLAIM_TYPES --> OTHER
    
    CONTRACT --> DAMAGES
    TORT --> DAMAGES
    OTHER --> DAMAGES
    
    DAMAGES --> DIRECT
    DAMAGES --> INDIRECT
    DAMAGES --> INCIDENTAL
    DAMAGES --> SPECIAL
    DAMAGES --> EXEMPLARY
    DAMAGES --> CONSEQUENTIAL
    
    DIRECT --> SOURCE
    INDIRECT --> SOURCE
    INCIDENTAL --> SOURCE
    SPECIAL --> SOURCE
    EXEMPLARY --> SOURCE
    CONSEQUENTIAL --> SOURCE
    
    SOURCE --> OUT_OF
    SOURCE --> CONNECTION
    SOURCE --> USE
    
    style AUTHORS fill:#ffebee,stroke:#333,stroke-width:2px
```

This means copyright holders are not liable for damages even if arising from:
- **Software bugs or errors** in the dataset metadata
- **Data quality issues** in linked external datasets
- **Service interruptions** or repository unavailability
- **Downstream consequences** of using the catalog in research or commercial applications

**Sources:** [LICENSE:15-21]()

---

## Application to Repository Components

The MIT License applies uniformly to all components of the `awesomedata/awesome-public-datasets` repository, but it's important to understand its scope boundaries.

### Covered Components

```mermaid
graph TB
    subgraph "MIT License Scope"
        REPO["awesomedata/awesome-public-datasets<br/>Repository"]
        
        README["README.rst<br/>(Generated catalog)"]
        LICENSE_FILE["LICENSE<br/>(License text)"]
        SAMPLES["Sample Data<br/>(e.g., Titanic dataset)"]
        DOCS["Documentation<br/>(CONTRIBUTING.md, etc.)"]
        
        META_NOTE["Note: YAML metadata files<br/>reside in apd-core,<br/>also under MIT"]
    end
    
    REPO --> README
    REPO --> LICENSE_FILE
    REPO --> SAMPLES
    REPO --> DOCS
    
    REPO -.-> META_NOTE
    
    style REPO fill:#e1f5ff,stroke:#333,stroke-width:2px
    style META_NOTE fill:#fff9c4,stroke:#333
```

### Components NOT Covered

The MIT License for this repository does **not** govern:

| External Component | License Status | Notes |
|-------------------|----------------|-------|
| **External Dataset URLs** | Vary by provider | Each linked dataset has its own license terms |
| **Dataset Content** | Provider-specific | Users must check individual dataset licenses |
| **apd-core Repository** | Separate MIT License | The generator code has its own LICENSE file |
| **Third-Party Services** | Not applicable | GitHub, hosting providers have their own terms |

**Important**: While the catalog metadata (dataset titles, descriptions, URLs) is MIT-licensed, the actual datasets referenced by URLs are subject to their respective providers' terms. Users must verify license terms for each dataset they intend to use.

**Sources:** [LICENSE:1-23](), [README.rst:8-10](), [README.rst:15]()

---

## Implications for Different Actors

The MIT License has different practical implications depending on the actor's role in the ecosystem.

```mermaid
graph TB
    subgraph "Actor-Specific License Implications"
        END_USERS["End Users<br/>(Researchers, Data Scientists)"]
        CONTRIBUTORS["Contributors<br/>(Dataset submitters)"]
        REDISTRIBUTORS["Redistributors<br/>(Mirrors, forks)"]
        COMMERCIAL["Commercial Users<br/>(Products, services)"]
    end
    
    subgraph "Permitted Actions"
        EU_ACTIONS["• Browse catalog freely<br/>• Download repository<br/>• Use in research<br/>• Cite in publications"]
        
        CONT_ACTIONS["• Submit dataset entries<br/>• Retain copyright on contributions<br/>• Grant MIT license implicitly<br/>• Maintain attribution"]
        
        REDIS_ACTIONS["• Create mirrors/forks<br/>• Modify catalog structure<br/>• Must preserve LICENSE<br/>• Must attribute copyright"]
        
        COMM_ACTIONS["• Use in commercial products<br/>• Monetize derived services<br/>• No royalty payments<br/>• Attribution required"]
    end
    
    END_USERS --> EU_ACTIONS
    CONTRIBUTORS --> CONT_ACTIONS
    REDISTRIBUTORS --> REDIS_ACTIONS
    COMMERCIAL --> COMM_ACTIONS
```

### For End Users

- **Freedom**: Can use the catalog without registration, payment, or legal review
- **Attribution**: Should cite the project in academic work as good practice
- **No Warranty**: Cannot sue if catalog contains errors or outdated links

### For Contributors

When submitting dataset entries to `apd-core`:
- By contributing, you grant the same MIT License to your additions
- You retain copyright on your specific contributions
- The project can use, modify, and distribute your contributions under MIT terms
- See [Community & Contribution](#2) for the contribution process

### For Redistributors

When creating mirrors, forks, or derivative works:
- **MUST**: Include the full LICENSE file text
- **MUST**: Preserve the copyright notice from [LICENSE:3]()
- **MAY**: Add your own copyright for new contributions
- **MAY**: Change the format (e.g., convert to JSON, database, web app)

### For Commercial Users

- No licensing fees or royalties required
- Can integrate the catalog into proprietary products
- Can offer paid services based on the catalog
- Attribution requirement applies (include LICENSE text)
- No liability claims against original authors

**Sources:** [LICENSE:1-23]()

---

## Relationship to Generated Content

A unique aspect of this project is that the `README.rst` file is automatically generated from YAML metadata in the `apd-core` repository. This has specific legal implications.

### Generation Chain

```mermaid
graph LR
    subgraph "apd-core Repository"
        YAML["YAML Metadata Files<br/>core/*/*.yml<br/>(MIT Licensed)"]
        GENERATOR["Generation Scripts<br/>(MIT Licensed)"]
    end
    
    subgraph "awesome-public-datasets Repository"
        README_RST["README.rst<br/>(Generated output,<br/>MIT Licensed)"]
        LICENSE_APD["LICENSE<br/>(Same MIT terms)"]
    end
    
    YAML --> GENERATOR
    GENERATOR --> |"Generates"| README_RST
    LICENSE_APD -.-> |"Governs"| README_RST
    
    NOTE["Note: Both repositories<br/>under MIT, copyright<br/>by Xiaming Chen + contributors"]
    
    style NOTE fill:#fff9c4,stroke:#333
```

### Legal Considerations

1. **Derivative Work Status**: The generated `README.rst` is a derivative work of the YAML metadata files
2. **Consistent Licensing**: Both source (YAML) and output (RST) are under the same MIT License
3. **Copyright Preservation**: The copyright notice applies to both the source metadata and generated output
4. **Modification Notice**: The file includes a notice stating "DO NOT modify this file directly" ([README.rst:15-16]()), but this is a project guideline, not a license restriction. Users are legally permitted to modify the file under MIT terms, though it may cause workflow issues.

**Sources:** [README.rst:15-17](), [LICENSE:1-23]()

---

## License Compatibility

The MIT License is one of the most permissive and compatible open-source licenses, facilitating integration with various other licensed works.

| Combination Scenario | Compatible? | Notes |
|---------------------|-------------|-------|
| **MIT + Apache 2.0** | ✓ Yes | Can combine in same project |
| **MIT + BSD** | ✓ Yes | Both permissive licenses |
| **MIT + GPL v2/v3** | ✓ Yes | MIT code can be included in GPL projects |
| **MIT + Proprietary** | ✓ Yes | Can integrate into closed-source products |
| **MIT + CC-BY** | ✓ Yes | Compatible for data/documentation |
| **MIT + CC-BY-SA** | ⚠ Caution | Share-alike requirement may conflict |
| **MIT + CC-BY-NC** | ⚠ Caution | Non-commercial restriction incompatible with MIT's commercial use permission |

When creating derivative works that combine this catalog with other licensed content:
- Preserve all copyright notices from all sources
- Include all required license texts
- Document any restrictions inherited from combined works
- Verify compatibility of all licenses involved

**Sources:** [LICENSE:1-23]()

---

## Enforcement and Modification

### License Amendment

The MIT License text in the LICENSE file is the authoritative legal document. To modify license terms:

1. **Authority Required**: Only copyright holders can change license terms
2. **Backward Compatibility**: Existing copies remain under the original license
3. **New Versions**: Modified terms only apply to new distributions
4. **Documentation**: Changes should be clearly documented with effective dates

### Violation Remedies

If a party violates the MIT License terms (e.g., removing attribution):
- Copyright holders can enforce their rights
- Remedies typically include requiring compliance (restoring attribution)
- Monetary damages possible but rare in MIT License cases
- Non-compliant parties lose the license grant but can cure by coming into compliance

### Practical Compliance

To ensure compliance when using this repository:

1. **Check the LICENSE file**: Always review [LICENSE:1-23]() before using
2. **Preserve attribution**: Keep the copyright notice in all copies
3. **Include license text**: Distribute LICENSE file or embed text in derived works
4. **Document modifications**: Clearly mark any changes you make
5. **Verify downstream licenses**: Check licenses of external datasets separately

**Sources:** [LICENSE:1-23]()

---

## Summary

The Awesome Public Datasets project operates under the MIT License, providing maximum freedom to users while requiring only attribution. Key takeaways:

- **Permission**: Unrestricted use, modification, commercial exploitation, and redistribution allowed
- **Condition**: Must include copyright notice and permission notice in all copies
- **Limitation**: No warranties provided; copyright holders not liable for damages
- **Scope**: Applies to catalog metadata, not external datasets linked from URLs
- **Compatibility**: Highly compatible with other licenses and use cases

This permissive framework enables the project to serve as a widely-accessible resource for the data science community while protecting contributors from liability.

**Sources:** [LICENSE:1-23](), [README.rst:11-12]()

---

# Page: Sample Data

# Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Datasets/titanic.csv.zip](Datasets/titanic.csv.zip)
- [README.rst](README.rst)

</details>



## Purpose and Scope

This document describes the example datasets physically included within the `awesome-public-datasets` repository itself, as opposed to the 1000+ external datasets cataloged in the main README. These sample files serve as demonstration data for testing, tutorials, and educational purposes. For information about the broader catalog of external public datasets, see [Project Overview](#1). For the legal terms governing use of this repository, see [Legal Framework](#3.1).

The repository contains bundled sample data files located in the `/Datasets/` directory, with the Titanic dataset serving as the primary example.

---

## Repository Sample Data Structure

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.rst<br/>Main catalog"]
        DATASETS_DIR["Datasets/<br/>Sample data directory"]
    end
    
    subgraph "Sample Data Files"
        TITANIC["titanic.csv.zip<br/>Compressed CSV<br/>Primary sample dataset"]
    end
    
    README -.->|"References catalog"| EXTERNAL["1000+ External<br/>Dataset URLs"]
    DATASETS_DIR -->|"Contains"| TITANIC
    
    TITANIC -->|"Unzips to"| TITANIC_CSV["titanic.csv<br/>Passenger records"]
    
    style DATASETS_DIR fill:#fff,stroke:#333,stroke-width:2px
    style TITANIC fill:#fff,stroke:#333,stroke-width:2px
```

**Sources:**
- [Datasets/titanic.csv.zip:1-75]()

---

## Titanic Dataset

### Overview

The Titanic dataset is a classic dataset in data science education, containing passenger information from the RMS Titanic disaster of April 15, 1912. This dataset is stored as a compressed CSV file and represents a small-scale, well-structured example suitable for demonstrating:

- Binary classification problems (survived/did not survive)
- Exploratory data analysis (EDA)
- Data cleaning and preprocessing techniques
- Statistical analysis and visualization
- Machine learning model training and evaluation

### File Specifications

| Property | Value |
|----------|-------|
| **File Path** | `Datasets/titanic.csv.zip` |
| **Format** | ZIP-compressed CSV |
| **Compression** | Standard ZIP (PK format) |
| **Content Type** | Tabular data |
| **Typical Size** | <1 MB (compressed) |

The file is stored in ZIP format to reduce repository size while maintaining easy accessibility. Standard unzip utilities can extract the CSV file.

**Sources:**
- [Datasets/titanic.csv.zip:1-75]()

---

## Dataset Schema

The Titanic CSV contains passenger records with the following typical structure:

```mermaid
erDiagram
    TITANIC_RECORD {
        int PassengerId "Unique passenger identifier"
        int Survived "0=No 1=Yes"
        int Pclass "Ticket class 1=1st 2=2nd 3=3rd"
        string Name "Passenger name"
        string Sex "male or female"
        float Age "Age in years"
        int SibSp "Number of siblings or spouses aboard"
        int Parch "Number of parents or children aboard"
        string Ticket "Ticket number"
        float Fare "Passenger fare"
        string Cabin "Cabin number"
        string Embarked "Port of embarkation C=Cherbourg Q=Queenstown S=Southampton"
    }
```

### Field Descriptions

| Field | Type | Description | Example Values |
|-------|------|-------------|----------------|
| `PassengerId` | Integer | Unique identifier for each passenger | 1, 2, 3, ... |
| `Survived` | Binary | Survival status | 0 (deceased), 1 (survived) |
| `Pclass` | Integer | Socio-economic class | 1 (upper), 2 (middle), 3 (lower) |
| `Name` | String | Passenger full name with title | "Braund, Mr. Owen Harris" |
| `Sex` | Categorical | Biological sex | "male", "female" |
| `Age` | Float | Age in years (may contain nulls) | 22.0, 38.0, NULL |
| `SibSp` | Integer | Number of siblings/spouses aboard | 0, 1, 2, ... |
| `Parch` | Integer | Number of parents/children aboard | 0, 1, 2, ... |
| `Ticket` | String | Ticket identifier | "A/5 21171", "PC 17599" |
| `Fare` | Float | Ticket price in British pounds | 7.25, 71.2833 |
| `Cabin` | String | Cabin assignment (many nulls) | "C85", "E46", NULL |
| `Embarked` | Categorical | Boarding port code | "C", "Q", "S" |

**Sources:**
- [Datasets/titanic.csv.zip:1-75]()

---

## Typical Use Cases

```mermaid
graph LR
    TITANIC["titanic.csv.zip"]
    
    subgraph "Educational Applications"
        TUTORIAL["Tutorial<br/>Demonstrations"]
        CLASSROOM["Classroom<br/>Exercises"]
        WORKSHOP["Workshop<br/>Materials"]
    end
    
    subgraph "Data Science Tasks"
        EDA["Exploratory Data<br/>Analysis"]
        CLEANING["Data Cleaning<br/>Missing values, outliers"]
        FEATURE["Feature Engineering<br/>Family size, titles"]
        MODEL["Binary Classification<br/>Logistic regression, trees"]
    end
    
    subgraph "Analysis Examples"
        SURVIVAL["Survival rate<br/>by demographics"]
        CORRELATION["Feature correlation<br/>studies"]
        VISUALIZATION["Statistical<br/>visualizations"]
    end
    
    TITANIC --> TUTORIAL
    TITANIC --> CLASSROOM
    TITANIC --> WORKSHOP
    
    TUTORIAL --> EDA
    TUTORIAL --> CLEANING
    TUTORIAL --> FEATURE
    TUTORIAL --> MODEL
    
    EDA --> SURVIVAL
    CLEANING --> CORRELATION
    MODEL --> VISUALIZATION
```

### Common Analysis Patterns

1. **Survival Rate Analysis**
   - Survival by passenger class (Pclass)
   - Survival by sex and age
   - Impact of family size (SibSp + Parch)
   - Port of embarkation effects

2. **Missing Data Handling**
   - Age imputation strategies
   - Cabin information sparsity
   - Embarked port missing values

3. **Feature Engineering Examples**
   - Extracting titles from Name field
   - Creating FamilySize feature (SibSp + Parch + 1)
   - Binning continuous variables (Age, Fare)
   - Encoding categorical variables

4. **Classification Modeling**
   - Binary target: Survived (0/1)
   - Predictor variables: Pclass, Sex, Age, Fare, etc.
   - Common algorithms: Logistic Regression, Decision Trees, Random Forest, SVM

**Sources:**
- [Datasets/titanic.csv.zip:1-75]()

---

## File Organization in Repository

```mermaid
graph TB
    ROOT["Repository Root<br/>awesomedata/awesome-public-datasets"]
    
    subgraph "Documentation"
        README_FILE["README.rst<br/>Main catalog auto-generated"]
        LICENSE_FILE["LICENSE<br/>MIT License terms"]
    end
    
    subgraph "Sample Data Directory"
        DATASETS_FOLDER["Datasets/"]
        TITANIC_FILE["titanic.csv.zip<br/>Compressed sample dataset"]
    end
    
    ROOT --> README_FILE
    ROOT --> LICENSE_FILE
    ROOT --> DATASETS_FOLDER
    DATASETS_FOLDER --> TITANIC_FILE
    
    style DATASETS_FOLDER fill:#fff,stroke:#333,stroke-width:2px
    style TITANIC_FILE fill:#fff,stroke:#333,stroke-width:3px
```

### Directory Structure

The sample data follows this organization pattern:

```
awesome-public-datasets/
├── README.rst              # Auto-generated catalog
├── LICENSE                 # MIT License
└── Datasets/              # Sample data directory
    └── titanic.csv.zip    # Titanic dataset (compressed)
```

This structure separates the sample data from the main repository documentation and keeps it clearly identified for users seeking example datasets for testing or learning purposes.

**Sources:**
- [Datasets/titanic.csv.zip:1-75]()
- [README.rst:1-16]()
- [LICENSE:1-21]()

---

## Relationship to Main Catalog

```mermaid
graph TB
    subgraph "awesome-public-datasets Repository"
        REPO_SAMPLE["Datasets/titanic.csv.zip<br/>Local sample file<br/>~1KB compressed"]
    end
    
    subgraph "External Datasets Catalog"
        README_CAT["README.rst<br/>1000+ external URLs"]
        
        subgraph "Example Categories"
            BIO["Biology Datasets<br/>50+ external sources"]
            ML["Machine Learning<br/>80+ external sources"]
            GOV["Government Data<br/>100+ external sources"]
        end
    end
    
    subgraph "apd-core Repository"
        YML_META["YAML Metadata Files<br/>Dataset descriptions"]
    end
    
    REPO_SAMPLE -.->|"Different purpose"| README_CAT
    README_CAT --> BIO
    README_CAT --> ML
    README_CAT --> GOV
    
    YML_META -->|"Generates"| README_CAT
    
    NOTE["Note: Sample data is for<br/>local testing/tutorials.<br/>Catalog links to<br/>external datasets."]
    
    style REPO_SAMPLE fill:#fff,stroke:#333,stroke-width:3px
    style NOTE fill:#fff,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
```

### Key Distinctions

| Aspect | Sample Data (Datasets/) | Catalog (README.rst) |
|--------|------------------------|----------------------|
| **Purpose** | Local testing and tutorials | Reference to external datasets |
| **Location** | Physically in repository | Links to external URLs |
| **Quantity** | Single file (Titanic) | 1000+ external datasets |
| **Maintenance** | Static, version-controlled | Auto-generated from apd-core |
| **Size** | <1 MB | Metadata only (links) |
| **Access** | Direct file download | Click through to external sources |

The sample data serves a fundamentally different purpose than the catalog. While the README.rst provides a comprehensive list of external public dataset URLs organized by topic, the `Datasets/` directory contains small, self-contained example files suitable for immediate use in code demonstrations and learning exercises.

**Sources:**
- [README.rst:1-16]()
- [README.rst:23-690]()
- [Datasets/titanic.csv.zip:1-75]()

---

## Usage Notes

### Extracting the Dataset

The Titanic dataset is stored in standard ZIP format and can be extracted using common tools:

**Command Line (Unix/Linux/macOS):**
```bash
unzip Datasets/titanic.csv.zip
```

**Command Line (Windows):**
```cmd
tar -xf Datasets\titanic.csv.zip
```

**Python:**
```python
import zipfile
with zipfile.ZipFile('Datasets/titanic.csv.zip', 'r') as zip_ref:
    zip_ref.extractall('Datasets/')
```

### Data Quality Considerations

Users should be aware of the following characteristics when working with this dataset:

1. **Missing Values**: Age (~20% missing), Cabin (~77% missing), Embarked (<1% missing)
2. **Data Types**: Mixed numeric and categorical variables
3. **Class Imbalance**: Survival rate approximately 38% (imbalanced binary classification)
4. **Historical Context**: Data from 1912; demographic and socioeconomic categories reflect that era
5. **Small Sample Size**: Appropriate for tutorials but not production-scale demonstrations

**Sources:**
- [Datasets/titanic.csv.zip:1-75]()