# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



## Purpose and Scope

This document provides a technical overview of the **awesome-oss-alternatives** repository, a curated catalog of open-source alternatives to commercial SaaS products. The repository maintains a dual-source data architecture where both human-readable (Markdown) and machine-readable (YAML) formats coexist and synchronize automatically through GitHub Actions workflows.

This page covers the repository's fundamental architecture, data model, and automation systems. For detailed information about specific subsystems, see:
- Data formats and schemas: [Data Model & Structure](#2)
- Synchronization mechanisms: [Automation & Synchronization System](#3)
- Contribution procedures: [Contributing to the List](#4)
- Website deployment: [Website & Deployment](#5)

## Repository Structure

The repository follows a file-based data architecture with no external databases or backend services. All data exists as static files in Git, processed and synchronized through Python scripts and GitHub Actions.

```mermaid
graph TB
    subgraph "Data Layer"
        README["README.md<br/>(Primary display format)"]
        YAML["submissions/*.yaml<br/>(Structured data files)"]
    end
    
    subgraph "Processing Layer"
        BUILD["build_readme.py"]
        SORT["sort.py"]
        CREATE["create_yamls.py"]
        ADD["add_company.py"]
    end
    
    subgraph "Automation Layer"
        WF1[".github/workflows/push_to_yaml.yaml"]
        WF2[".github/workflows/direct_merge_to_readme.yaml"]
        WF3[".github/workflows/push_to_readme.yaml"]
        WF4[".github/workflows/deploy.yml"]
    end
    
    subgraph "Presentation Layer"
        DOCUSAURUS["website/docusaurus.config.js"]
        GHPAGES["GitHub Pages Site"]
    end
    
    YAML -->|"triggers"| WF1
    WF1 -->|"executes"| BUILD
    BUILD -->|"regenerates"| README
    
    README -->|"triggers"| WF2
    README -->|"triggers"| WF3
    WF2 -->|"executes"| SORT
    WF3 -->|"executes"| SORT
    SORT -->|"pipes to"| CREATE
    CREATE -->|"generates"| YAML
    
    ADD -->|"modifies"| README
    
    README -->|"triggers"| WF4
    WF4 -->|"builds"| DOCUSAURUS
    DOCUSAURUS -->|"deploys to"| GHPAGES
```

**Sources:** [README.md:1-27](), [submissions/DocuSeal.yaml:1-10](), [submissions/CASE.yaml:1-10]()

## Data Model Architecture

The repository stores startup information in two synchronized formats:

### Primary Data Sources

| Format | Location | Purpose | Authoritative For |
|--------|----------|---------|-------------------|
| Markdown Table | `README.md` | Human browsing and GitHub display | Visual presentation |
| YAML Files | `submissions/*.yaml` | Structured data storage | Machine processing |

Each startup entry contains identical information in both formats. The YAML schema defines seven required fields:

```yaml
company_name: string
description: string
category: string
link: string (official website)
gh_link: string (GitHub repository URL)
alts_names: array of strings
alts_links: array of strings (URLs to competitors)
```

The README table presents this data in six columns: Category, Company, Description, GitHub Stars (dynamic badge), and Alternative to (combined from `alts_names` and `alts_links`).

**Sources:** [README.md:30-31](), [submissions/DocuSeal.yaml:1-10](), [submissions/Formbricks.yaml:1-14]()

## Bidirectional Synchronization System

The core architectural challenge is maintaining consistency between two data representations. The system solves this through GitHub Actions workflows that detect changes and trigger appropriate Python scripts.

```mermaid
stateDiagram-v2
    [*] --> YAMLFile: "Edit submissions/*.yaml"
    [*] --> READMEFile: "Edit README.md"
    
    YAMLFile --> push_to_yaml_workflow: "Git push detected"
    push_to_yaml_workflow --> build_readme_py: "Workflow executes script"
    build_readme_py --> README_updated: "Regenerate markdown table"
    README_updated --> [*]
    
    READMEFile --> push_to_readme_workflow: "Git push detected"
    push_to_readme_workflow --> sort_py: "Workflow executes script"
    sort_py --> create_yamls_py: "Pipe sorted data"
    create_yamls_py --> YAML_updated: "Generate YAML files"
    YAML_updated --> [*]
    
    note right of build_readme_py
        Reads all YAML files
        Sorts by category + name
        Generates markdown table
    end note
    
    note right of sort_py
        Parses README table
        Extracts entry data
        Alphabetically sorts
    end note
    
    note right of create_yamls_py
        Creates individual
        .yaml files in 
        submissions/ directory
    end note
```

**Sources:** [.github/workflows/push_to_yaml.yaml](), [.github/workflows/push_to_readme.yaml](), [.github/workflows/direct_merge_to_readme.yaml]()

### Workflow Trigger Mapping

| Trigger Event | Workflow File | Scripts Executed | Output |
|---------------|---------------|------------------|--------|
| Push to `submissions/*.yaml` | `push_to_yaml.yaml` | `build_readme.py` | `README.md` |
| PR merge with YAML changes | Similar to above | `build_readme.py` | `README.md` |
| Push to `README.md` | `push_to_readme.yaml` | `sort.py` → `create_yamls.py` | `submissions/*.yaml` |
| PR merge with README changes | `direct_merge_to_readme.yaml` | `sort.py` → `create_yamls.py` | `submissions/*.yaml` |

The workflows ensure that regardless of which format a contributor edits, both representations remain synchronized. This allows contributors to choose their preferred contribution method without creating data inconsistencies.

**Sources:** High-level architecture diagrams (Diagram 2: Bi-Directional Data Synchronization Flow)

## Processing Scripts

Three Python scripts form the synchronization engine:

### build_readme.py

This script implements the YAML-to-Markdown transformation:
- Reads all files matching `submissions/*.yaml`
- Parses YAML content using `pyyaml` library
- Groups entries by `category` field
- Sorts entries alphabetically within each category
- Generates markdown table rows with GitHub star badges
- Writes output to `README.md` between `<!-- BEGIN STARTUP LIST -->` and `<!-- END STARTUP LIST -->` markers

**Sources:** [README.md:28-29]()

### sort.py

This script extracts and normalizes data from the README table:
- Parses the markdown table in `README.md`
- Extracts company_name, category, description, links, and alternatives
- Alphabetically sorts all entries
- Outputs structured data for `create_yamls.py`

**Sources:** High-level architecture diagrams (Diagram 2)

### create_yamls.py

This script implements the Markdown-to-YAML transformation:
- Receives sorted data from `sort.py`
- Generates individual `.yaml` files in `submissions/` directory
- Ensures consistent YAML formatting with proper field ordering
- Handles multi-value fields (`alts_names`, `alts_links`) as arrays

**Sources:** High-level architecture diagrams (Diagram 2)

### add_company.py

A CLI helper script for local development:
- Prompts user for company information interactively
- Validates input data
- Formats entry according to table specification
- Inserts entry into `README.md` at correct alphabetical position

**Sources:** [CONTRIBUTING.md reference in README.md:17]()

## Inclusion Criteria and Data Validation

The repository enforces quality standards through review processes rather than automated validation. Entries must satisfy all criteria defined in [README.md:9-13]():

| Criterion | Requirement |
|-----------|-------------|
| Open-source foundation | Product strongly based on an open-source repository |
| Competitive positioning | Has well-known closed-source competitor solving similar problem |
| Company structure | Private for-profit company founded within last 10 years |
| Repository maturity | GitHub repository has 100+ stars |

These criteria are documented in `CONTRIBUTING.md` and enforced during manual pull request review.

**Sources:** [README.md:8-14]()

## Output Channels

The synchronized data powers two distinct presentation formats:

### GitHub README Display

The `README.md` file serves as the primary interface for users browsing the repository on GitHub. It includes:
- Awesome badge for discoverability
- Runa Capital branding and ROSS index link
- Sortable markdown table with dynamic GitHub star badges via shields.io
- Contribution guidelines link

**Sources:** [README.md:1-27]()

### Docusaurus Static Site

The `deploy.yml` workflow builds and publishes a Docusaurus v2 website to GitHub Pages:
- Triggered on pushes to `README.md` or website configuration changes
- Executes Node.js 18 build process
- Deploys static HTML/CSS/JS to GitHub Pages branch
- Site configuration in `website/docusaurus.config.js`

The Docusaurus site provides enhanced navigation, search functionality, and theming compared to the raw README view.

**Sources:** [README.md:4](), High-level architecture diagrams (Diagram 1)

## Technology Stack Summary

```mermaid
graph LR
    subgraph "Runtime Environments"
        PYTHON["Python 3.9+"]
        NODE["Node.js 18"]
    end
    
    subgraph "Core Dependencies"
        PYYAML["pyyaml<br/>(YAML parsing)"]
        DOCUSAURUS_PKG["@docusaurus/core"]
    end
    
    subgraph "External Services"
        SHIELDS["shields.io<br/>(Star badges)"]
        GHAPI["GitHub API<br/>(Star counts)"]
        GHPAGES_SVC["GitHub Pages<br/>(Hosting)"]
    end
    
    subgraph "Automation Platform"
        GHACTIONS["GitHub Actions"]
    end
    
    build_readme_py["build_readme.py"] --> PYTHON
    build_readme_py --> PYYAML
    
    create_yamls_py["create_yamls.py"] --> PYTHON
    create_yamls_py --> PYYAML
    
    deploy_yml[".github/workflows/deploy.yml"] --> GHACTIONS
    deploy_yml --> NODE
    deploy_yml --> DOCUSAURUS_PKG
    deploy_yml --> GHPAGES_SVC
    
    README_md["README.md"] --> SHIELDS
    SHIELDS --> GHAPI
```

**Sources:** High-level architecture diagrams (Diagram 4: Technology Stack and Component Dependencies)

The architecture prioritizes simplicity and zero operational overhead:
- **No databases** - All data in Git
- **No backend servers** - Static site generation only
- **No API keys required** - Public GitHub API and shields.io
- **No build dependencies for contributors** - Can edit via GitHub web UI

## Contribution Workflow Summary

Contributors can modify the catalog through three entry points:

1. **YAML Submission** - Create new `.yaml` file in `submissions/` directory (recommended method)
2. **Direct README Edit** - Modify table in `README.md` via GitHub web interface
3. **CLI Script** - Run `add_company.py` locally to generate formatted entry

All methods funnel through pull request review where maintainers verify inclusion criteria before merging. Post-merge, automation ensures both data formats update accordingly.

For detailed contribution procedures, see [Contributing to the List](#4).

**Sources:** [README.md:17](), High-level architecture diagrams (Diagram 3: Content Lifecycle and Stakeholder Interactions)

## Category Taxonomy

The repository organizes startups into 43+ functional categories including Auth & SSO, Backend as a Service, CMS, Cybersecurity, and others. Each category groups companies offering similar functionality, competing against the same commercial incumbents.

Categories are defined by the `category` field in YAML files and used as the first-level sort key in the README table. For complete category listing and examples, see [Category Taxonomy](#2.3).

**Sources:** [README.md:30-32](), [submissions/DocuSeal.yaml:5](), [submissions/CASE.yaml:5](), [submissions/Decap_CMS.yaml:5]()

---

# Page: Data Model & Structure

# Data Model & Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/CrateDB.yaml](submissions/CrateDB.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Documenso.yaml](submissions/Documenso.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/LibreSign.yaml](submissions/LibreSign.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



This document details the core data architecture of the Awesome OSS Alternatives repository, including the dual-format system where data is maintained both in [README.md]() as a human-readable table and in [submissions/*.yaml]() files as machine-readable structured data. For information about the automation workflows that synchronize these formats, see [Automation & Synchronization System](#3). For details on specific categories and examples, see [Category Taxonomy](#2.3).

## Dual-Format Data Architecture

The repository maintains data in two synchronized formats that serve different audiences and use cases:

1. **README.md** - A markdown table optimized for human browsing on GitHub
2. **YAML Files** - Individual structured data files optimized for machine processing and contribution

These formats are kept in sync through automated workflows (detailed in [section 3](#3)), ensuring a single source of truth regardless of which format contributors modify.

```mermaid
graph TB
    subgraph "Human-Readable Layer"
        README["README.md<br/>Lines 28-end"]
    end
    
    subgraph "Machine-Readable Layer"
        YAML_DIR["submissions/ directory"]
        YAML1["DocuSeal.yaml"]
        YAML2["Documenso.yaml"]
        YAML3["LibreSign.yaml"]
        YAML_N["...150+ more files"]
        
        YAML_DIR --> YAML1
        YAML_DIR --> YAML2
        YAML_DIR --> YAML3
        YAML_DIR --> YAML_N
    end
    
    README <-->|"Bidirectional Sync<br/>(GitHub Actions)"| YAML_DIR
    
    Contributors["Contributors"] -->|"Method A:<br/>Edit directly"| README
    Contributors -->|"Method B:<br/>Create new file"| YAML_DIR
    
    README -->|"Parsed by"| BUILD_PY["build_readme.py"]
    YAML_DIR -->|"Consumed by"| BUILD_PY
    
    README -->|"Parsed by"| SORT_PY["sort.py"]
    SORT_PY -->|"Feeds"| CREATE_PY["create_yamls.py"]
    CREATE_PY -->|"Generates"| YAML_DIR
```

**Sources:** [README.md:1-300](), [submissions/DocuSeal.yaml:1-10](), [submissions/Documenso.yaml:1-10](), [submissions/LibreSign.yaml:1-10]()

## README.md Table Structure

The README table begins at line 28 with a delimiter comment `<!-- BEGIN STARTUP LIST -->` and contains 6 columns defined by a markdown table header at [README.md:30-31]().

### Column Schema

| Column Position | Header Name | Content Type | Example |
|----------------|-------------|--------------|---------|
| 1 | Category | Plain text | `Digital Signature` |
| 2 | Company | Markdown link | `[DocuSeal](https://docuseal.co)` |
| 3 | Description | Plain text | `Digital Signing Infrastructure` |
| 4 | GitHub Stars | HTML anchor with shields.io badge | `<a href=https://github.com/docusealco/docuseal><img src="..." width=150/></a>` |
| 5 | Alternative to | Comma-separated markdown links | `[DocuSign](https://www.docusign.com/)` |

### Row Format Example

```markdown
|Digital Signature|[DocuSeal](https://docuseal.co)|Digital Signing Infrastructure|<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)|
```

This row structure appears throughout [README.md:32-300]() with each company occupying a single table row.

### Sorting Rules

Entries are sorted **alphabetically by category** (primary sort key), then **alphabetically by company name** (secondary sort key) within each category. This ordering is enforced by `sort.py` when generating YAML files from README updates.

**Sources:** [README.md:28-31](), [README.md:96-98]()

## YAML Submission Schema

Each company submission exists as an individual YAML file in the `submissions/` directory with a filename matching the pattern `{CompanyName}.yaml` (spaces replaced with underscores).

### Field Definitions

The YAML schema consists of exactly 7 required fields:

```mermaid
classDiagram
    class YAMLSubmission {
        +string[] alts_links
        +string[] alts_names
        +string category
        +string company_name
        +string description
        +string gh_link
        +string link
    }
    
    class Example_DocuSeal {
        alts_links = ["https://www.docusign.com/"]
        alts_names = ["DocuSign"]
        category = "Digital Signature"
        company_name = "DocuSeal"
        description = "Digital Signing Infrastructure"
        gh_link = "https://github.com/docusealco/docuseal"
        link = "https://docuseal.co"
    }
    
    YAMLSubmission <|-- Example_DocuSeal
```

**Field Specifications:**

| Field Name | Type | Required | Description | Constraints |
|-----------|------|----------|-------------|-------------|
| `alts_links` | List[string] | Yes | URLs to alternative SaaS products | Must be valid URLs |
| `alts_names` | List[string] | Yes | Names of alternative SaaS products | Must match 1:1 with alts_links |
| `category` | string | Yes | Product category classification | Must match taxonomy (see [Category Taxonomy](#2.3)) |
| `company_name` | string | Yes | Official company/product name | Used for alphabetical sorting |
| `description` | string | Yes | Brief product description | Displayed in README table |
| `gh_link` | string | Yes | GitHub repository URL | Must be valid GitHub URL |
| `link` | string | Yes | Official website URL | Must be valid URL |

### Complete YAML Example

[submissions/Postiz.yaml:1-12]() demonstrates a submission with multiple alternatives:

```yaml
alts_links:
- https://buffer.com/
- https://hootsuite.com/
alts_names:
- Buffer
- Hootsuite
category: Social Media
company_name: Postiz
description: Self-hosted social media scheduling tool
gh_link: https://github.com/gitroomhq/postiz-app
link: https://postiz.com
```

**Sources:** [submissions/DocuSeal.yaml:1-10](), [submissions/Postiz.yaml:1-12](), [submissions/Formbricks.yaml:1-14]()

## Format Mapping and Transformation

The following diagram illustrates how YAML fields map to README table columns and the transformation process:

```mermaid
graph LR
    subgraph "YAML Schema"
        Y_cat["category"]
        Y_name["company_name"]
        Y_desc["description"]
        Y_gh["gh_link"]
        Y_link["link"]
        Y_alts_n["alts_names[]"]
        Y_alts_l["alts_links[]"]
    end
    
    subgraph "README Columns"
        R_C1["Column 1:<br/>Category"]
        R_C2["Column 2:<br/>Company"]
        R_C3["Column 3:<br/>Description"]
        R_C4["Column 4:<br/>GitHub Stars"]
        R_C5["Column 5:<br/>Alternative to"]
    end
    
    Y_cat -->|"Direct copy"| R_C1
    Y_name -->|"Wrap in markdown link<br/>with 'link' field"| R_C2
    Y_link -->|"Part of markdown link"| R_C2
    Y_desc -->|"Direct copy"| R_C3
    Y_gh -->|"Generate shields.io badge<br/>with anchor tag"| R_C4
    Y_alts_n -->|"Zip with alts_links<br/>create markdown links"| R_C5
    Y_alts_l -->|"Zip with alts_names<br/>create markdown links"| R_C5
```

### Transformation Logic

The transformation from YAML to README is handled by `build_readme.py`:

**Column 2 (Company) Generation:**
- Input: `company_name: "DocuSeal"`, `link: "https://docuseal.co"`
- Output: `[DocuSeal](https://docuseal.co)`

**Column 4 (GitHub Stars) Generation:**
- Input: `gh_link: "https://github.com/docusealco/docuseal"`
- Output: `<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>`

**Column 5 (Alternatives) Generation:**
- Input: 
  ```yaml
  alts_names: ["DocuSign"]
  alts_links: ["https://www.docusign.com/"]
  ```
- Output: `[DocuSign](https://www.docusign.com/)`

For submissions with multiple alternatives like [submissions/Formbricks.yaml:1-14]():
- Input:
  ```yaml
  alts_names: ["Typeform", "Google Forms", "React Hook Form"]
  alts_links: ["https://www.typeform.com/", "https://forms.google.com", "https://react-hook-form.com/"]
  ```
- Output: `[Typeform](https://www.typeform.com/), [Google Forms](https://forms.google.com), [React Hook Form](https://react-hook-form.com/)`

**Sources:** [submissions/DocuSeal.yaml:1-10](), [submissions/Formbricks.yaml:1-14]()

## Data Validation Constraints

The repository enforces quality gates through inclusion criteria defined at [README.md:8-13]():

### Inclusion Criteria

All submissions must satisfy these requirements:

| Criterion | Requirement | Validation Point |
|-----------|-------------|------------------|
| Open Source | Product strongly based on open-source repo | Manual review |
| Competitive Position | Has well-known closed-source competitor | `alts_names` + `alts_links` fields must be populated |
| Company Type | Private for-profit company | Manual review |
| Company Age | Founded in last 10 years | Manual review |
| GitHub Stars | 100+ stars on GitHub | Automated via shields.io badge |

### Schema Validation

While not enforced programmatically, submissions are expected to follow these validation rules:

**List Field Alignment:**
- Length of `alts_names` **must equal** length of `alts_links`
- Each name at index `i` corresponds to link at index `i`

**URL Validation:**
- `gh_link` must follow pattern: `https://github.com/{org}/{repo}`
- `link` must be valid HTTP/HTTPS URL
- All `alts_links[]` entries must be valid HTTP/HTTPS URLs

**Category Validation:**
- `category` value must match one of the approved categories (see [Category Taxonomy](#2.3))
- Category names are case-sensitive
- Multi-word categories may use spaces (e.g., `"Digital Signature"`, `"Auth & SSO"`)

**Sources:** [README.md:8-13](), [submissions/DocuSeal.yaml:1-10](), [submissions/Postiz.yaml:1-12]()

## Field Cardinality and Optionality

```mermaid
erDiagram
    SUBMISSION ||--|| CATEGORY : "has exactly one"
    SUBMISSION ||--|| COMPANY_NAME : "has exactly one"
    SUBMISSION ||--|| DESCRIPTION : "has exactly one"
    SUBMISSION ||--|| GH_LINK : "has exactly one"
    SUBMISSION ||--|| LINK : "has exactly one"
    SUBMISSION ||--|{ ALTS_NAMES : "has one or more"
    SUBMISSION ||--|{ ALTS_LINKS : "has one or more"
    
    ALTS_NAMES ||--|| ALTS_LINKS : "paired 1:1 by index"
```

All fields in the YAML schema are **required**. There are no optional fields. However:

- `alts_names` and `alts_links` are list types and can contain multiple values
- Single-alternative submissions like [submissions/DocuSeal.yaml:1-10]() have lists with one element
- Multi-alternative submissions like [submissions/Postiz.yaml:1-12]() have lists with multiple elements

**Sources:** [submissions/DocuSeal.yaml:1-10](), [submissions/Postiz.yaml:1-12](), [submissions/Formbricks.yaml:1-14]()

## Data Files Organization

```mermaid
graph TD
    ROOT["Repository Root"]
    README_FILE["README.md<br/>(296.89 importance)"]
    SUBMISSIONS["submissions/ directory"]
    
    ROOT --> README_FILE
    ROOT --> SUBMISSIONS
    
    SUBMISSIONS --> CATEGORY_GROUPS["Organized by submission<br/>not by category"]
    
    CATEGORY_GROUPS --> DS["Digital Signature Files"]
    CATEGORY_GROUPS --> BAAS["Backend as a Service Files"]
    CATEGORY_GROUPS --> CMS_FILES["CMS Files"]
    CATEGORY_GROUPS --> OTHER["Other Categories"]
    
    DS --> DS1["DocuSeal.yaml"]
    DS --> DS2["Documenso.yaml"]
    DS --> DS3["LibreSign.yaml"]
    
    BAAS --> BAAS1["CASE.yaml"]
    BAAS --> BAAS2["Supabase.yaml"]
    BAAS --> BAAS3["Appwrite.yaml"]
    
    CMS_FILES --> CMS1["Decap_CMS.yaml"]
    CMS_FILES --> CMS2["Ghost.yaml"]
    CMS_FILES --> CMS3["Strapi.yaml"]
```

**Key organizational principles:**

1. **Flat directory structure**: All YAML files reside directly in `submissions/` with no subdirectories
2. **File naming convention**: `{CompanyName}.yaml` with spaces replaced by underscores (e.g., `Decap_CMS.yaml`)
3. **No category-based organization**: Files are not grouped by category; the `category` field inside each YAML file provides categorization
4. **One company per file**: Each YAML file contains data for exactly one company/product
5. **File count**: Currently 150+ submission files as evidenced by the README table length

**Sources:** [submissions/DocuSeal.yaml:1-10](), [submissions/CASE.yaml:1-10](), [submissions/Decap_CMS.yaml:1-10]()

## Special Characters and Encoding

Several YAML files demonstrate handling of special characters:

### Quoted String Handling

[submissions/CrateDB.yaml:8]() shows a field with quotes embedded in the value:
```yaml
gh_link: '"https://github.com/crate/crate"'
```

### Whitespace in Descriptions

[submissions/Formio.yaml:9]() and [submissions/Formbricks.yaml:11]() show leading/trailing spaces in descriptions:
```yaml
description: ' A Form and Data Management Platform for Progressive Web Applications'
description: ' Build forms and receive & manage submission data in one platform '
```

These whitespace patterns appear to be preserved during the YAML→README transformation, though they may be normalized by the processing scripts.

**Sources:** [submissions/CrateDB.yaml:1-10](), [submissions/Formio.yaml:1-12](), [submissions/Formbricks.yaml:1-14]()

---

# Page: README.md Table Format

# README.md Table Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.history/README_20220510185516.md](.history/README_20220510185516.md)
- [.history/README_20220510185835.md](.history/README_20220510185835.md)
- [.history/README_20220510185946.md](.history/README_20220510185946.md)
- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



This document describes the structure, formatting conventions, and specifications of the markdown table in [README.md]() that displays the curated list of open-source SaaS alternatives. For information about the YAML submission schema that feeds this table, see [2.2](#2.2). For details on how the table is generated from YAML files, see [3.1](#3.1) and [3.3](#3.3).

## Purpose and Scope

The README.md table serves as the primary human-readable display of all submitted open-source alternatives. It is automatically generated by [build_readme.py]() from YAML files in the `submissions/` directory and maintains a strict format to ensure consistency, readability, and proper rendering on GitHub.

## Table Structure Overview

The table is a standard markdown table located between two HTML comment markers that serve as boundary delimiters for automated regeneration.

**Diagram: Table Boundary Markers and Structure**

```mermaid
graph TB
    README["README.md"]
    BEGIN["<!-- BEGIN STARTUP LIST -->"]
    HEADER["Table Header Row"]
    ALIGN["Alignment Row"]
    ENTRIES["Data Rows (entries)"]
    END["<!-- END STARTUP LIST -->"]
    
    README --> BEGIN
    BEGIN --> HEADER
    HEADER --> ALIGN
    ALIGN --> ENTRIES
    ENTRIES --> END
    
    HEADER --> COL1["Column 1: Empty"]
    HEADER --> COL2["Column 2: Category"]
    HEADER --> COL3["Column 3: Company"]
    HEADER --> COL4["Column 4: Description"]
    HEADER --> COL5["Column 5: GitHub Stars"]
    HEADER --> COL6["Column 6: Alternative to"]
```

Sources: [README.md:28-31](), [README.md:186]()

**Diagram: Table Generation Flow**

```mermaid
graph LR
    YAML["submissions/*.yaml files"]
    BUILD["build_readme.py"]
    TABLE["Markdown Table"]
    
    YAML -->|"Read YAML fields"| BUILD
    BUILD -->|"category field"| CAT["Category column"]
    BUILD -->|"company_name field"| COMP["Company column"]
    BUILD -->|"description field"| DESC["Description column"]
    BUILD -->|"gh_link field"| STARS["GitHub Stars column"]
    BUILD -->|"alts_names + alts_links"| ALTS["Alternative to column"]
    
    CAT --> TABLE
    COMP --> TABLE
    DESC --> TABLE
    STARS --> TABLE
    ALTS --> TABLE
```

Sources: [build_readme.py](), [submissions/DocuSeal.yaml:1-10](), [submissions/CASE.yaml:1-10]()

## Table Boundary Markers

The table content is delimited by HTML comment markers that allow automated scripts to locate and replace the table content without affecting surrounding documentation.

| Marker | Line Location | Purpose |
|--------|---------------|---------|
| `<!-- BEGIN STARTUP LIST -->` | Line 28 | Start delimiter for table content |
| `<!-- END STARTUP LIST -->` | Variable (currently ~line 186) | End delimiter for table content |

These markers are used by [build_readme.py]() to identify the exact region to replace when regenerating the README from YAML sources.

Sources: [README.md:28](), [README.md:186]()

## Table Header Structure

The table consists of a header row followed by an alignment row:

```markdown
||Category|Company|Description|GitHub Stars|Alternative to|
||:-------|:------|:----------|:----------:|:------------:|
```

**Column Alignment Specification:**

| Column Index | Column Name | Alignment | Syntax |
|--------------|-------------|-----------|--------|
| 0 | Empty | Default | `|` |
| 1 | Category | Left | `:-------` |
| 2 | Company | Left | `:------` |
| 3 | Description | Left | `:----------` |
| 4 | GitHub Stars | Center | `:----------:` |
| 5 | Alternative to | Center | `:------------:` |

Sources: [README.md:30-31]()

## Column Definitions

### Column 0: Empty Column

- **Content:** Empty (no characters between pipes)
- **Purpose:** Visual spacing/alignment on GitHub's markdown renderer
- **Format:** `|` at start of line followed immediately by next pipe

### Column 1: Category

- **Content:** Plain text category name
- **Source:** `category` field from YAML files
- **Format:** Plain text, no markdown formatting
- **Examples:** `API Gateway`, `Auth & SSO`, `Backend as a service`

### Column 2: Company

- **Content:** Markdown link containing company name and official website URL
- **Source:** `company_name` and `link` fields from YAML files
- **Format:** `[CompanyName](URL)`
- **Examples:**
  - `[Apache APISIX](https://github.com/apache/apisix)`
  - `[DocuSeal](https://docuseal.co)`
  - `[CASE](https://case.app)`

### Column 3: Description

- **Content:** Plain text description of the product
- **Source:** `description` field from YAML files
- **Format:** Plain text, no markdown formatting
- **Examples:**
  - `Cloud Native API Gateway under the Apache Software Foundation`
  - `Digital Signing Infrastructure`
  - `Lightweight Backend-as-a-Service with essential features`

### Column 4: GitHub Stars

- **Content:** HTML anchor tag with embedded shields.io badge
- **Source:** `gh_link` field from YAML files
- **Format:** `<a href=REPO_URL><img src="https://img.shields.io/github/stars/OWNER/REPO?style=social" width=150/></a>`
- **Components:**
  - Outer anchor tag links to repository
  - Inner img tag displays live star count badge from shields.io
  - Badge width fixed at 150px
  - Badge style set to `social`

**Example:**
```html
<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>
```

Sources: [README.md:32](), [README.md:96-97]()

### Column 5: Alternative to

- **Content:** Comma-separated list of markdown links to competing SaaS products
- **Source:** `alts_names` and `alts_links` arrays from YAML files (zipped together)
- **Format:** `[Name1](URL1), [Name2](URL2), [Name3](URL3)`
- **Examples:**
  - `[DocuSign](https://www.docusign.com/)`
  - `[Okta](https://okta.com/), [Auth0](https://auth0.com/)`
  - `[Firebase](https://firebase.google.com/)`

Sources: [README.md:96-98](), [submissions/DocuSeal.yaml:1-10]()

## Data Row Format

**Complete Row Format Template:**

```markdown
|{category}|[{company_name}]({link})|{description}|<a href={gh_link}><img src="https://img.shields.io/github/stars/{owner}/{repo}?style=social" width=150/></a>|{alternatives_list}
```

**Diagram: Row Construction from YAML Fields**

```mermaid
graph LR
    YAML["YAML Submission"]
    
    YAML --> CAT["category: 'Digital Signature'"]
    YAML --> NAME["company_name: 'DocuSeal'"]
    YAML --> LINK["link: 'https://docuseal.co'"]
    YAML --> DESC["description: 'Digital Signing...'"]
    YAML --> GH["gh_link: 'https://github.com/...'"]
    YAML --> ALTN["alts_names: ['DocuSign']"]
    YAML --> ALTL["alts_links: ['https://...']"]
    
    CAT --> C1["Column 1: Digital Signature"]
    NAME --> C2A["[DocuSeal]"]
    LINK --> C2B["(https://docuseal.co)"]
    C2A --> C2["Column 2"]
    C2B --> C2
    DESC --> C3["Column 3: Digital Signing..."]
    GH --> C4["Column 4: <a href=...><img...>"]
    ALTN --> C5A["[DocuSign]"]
    ALTL --> C5B["(https://...)"]
    C5A --> C5["Column 5"]
    C5B --> C5
    
    C1 --> ROW["Complete Table Row"]
    C2 --> ROW
    C3 --> ROW
    C4 --> ROW
    C5 --> ROW
```

Sources: [submissions/DocuSeal.yaml:1-10](), [README.md:96]()

## Sorting Rules

The table entries follow a two-tier alphabetical sorting strategy:

### Primary Sort: Category

Entries are first grouped and sorted by the `Category` column value in ascending alphabetical order.

**Category Sort Order (examples):**
1. API Gateway
2. API Platform
3. Auth & SSO
4. Backend as a service
5. Business Intelligence
6. CMS
7. Cloud Data Warehouse
8. ... (alphabetically continuing)

### Secondary Sort: Company Name

Within each category group, entries are sorted by the `Company` column value (the display name extracted from the markdown link) in ascending alphabetical order.

**Example - Auth & SSO category sorting:**
1. BoxyHQ
2. Cerbos
3. FusionAuth
4. Hanko
5. Keycloak
6. OPAL (Permit.io)
7. Ory
8. Oso
9. Supertokens
10. Warrant
11. Zitadel

Sources: [README.md:32-48](), [README.md:23-24]()

**Diagram: Sort Order Execution**

```mermaid
graph TD
    START["Unsorted Entries"]
    SORT1["Sort by category field<br/>alphabetically"]
    SORT2["Within each category,<br/>sort by company_name<br/>alphabetically"]
    OUTPUT["Sorted Table Rows"]
    
    START --> SORT1
    SORT1 --> SORT2
    SORT2 --> OUTPUT
    
    SORT1 -.->|"Example"| EX1["'Auth & SSO' before<br/>'Backend as a service'"]
    SORT2 -.->|"Example"| EX2["Within Auth & SSO:<br/>'Cerbos' before 'Keycloak'"]
```

Sources: [README.md:23-26](), [build_readme.py]()

## Example Entries with Annotations

### Example 1: Digital Signature Entry

```markdown
|Digital Signature|[DocuSeal](https://docuseal.co)|Digital Signing Infrastructure|<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)|
```

**Field Breakdown:**

| Column | Value | Source YAML Field |
|--------|-------|-------------------|
| 0 | *(empty)* | N/A |
| 1 | `Digital Signature` | `category` |
| 2 | `[DocuSeal](https://docuseal.co)` | `company_name` + `link` |
| 3 | `Digital Signing Infrastructure` | `description` |
| 4 | `<a href=...><img src=...></a>` | `gh_link` |
| 5 | `[DocuSign](https://www.docusign.com/)` | `alts_names[0]` + `alts_links[0]` |

Sources: [README.md:96](), [submissions/DocuSeal.yaml:1-10]()

### Example 2: Backend as a Service Entry with Multiple Alternatives

```markdown
|Backend as a service|[CASE](https://case.app)|Lightweight Backend-as-a-Service with essential features|<a href=https://github.com/casejs/case><img src="https://img.shields.io/github/stars/casejs/case?style=social" width=150/></a>|[Firebase](https://firebase.google.com/)|
```

**Field Breakdown:**

| Column | Value | Source YAML Field |
|--------|-------|-------------------|
| 0 | *(empty)* | N/A |
| 1 | `Backend as a service` | `category` |
| 2 | `[CASE](https://case.app)` | `company_name` + `link` |
| 3 | `Lightweight Backend-as-a-Service with essential features` | `description` |
| 4 | `<a href=...><img src=...></a>` | `gh_link` |
| 5 | `[Firebase](https://firebase.google.com/)` | `alts_names[0]` + `alts_links[0]` |

Sources: [README.md:52](), [submissions/CASE.yaml:1-10]()

### Example 3: Entry with Multiple Alternatives

```markdown
|Auth & SSO|[Cerbos](https://cerbos.dev/)|Granular access control|<a href=https://github.com/cerbos/cerbos><img src="https://img.shields.io/github/stars/cerbos/cerbos?style=social" width=150/></a>|[Okta](https://okta.com/), [Auth0](https://auth0.com/)
```

**Alternative to Column Detail:**
- Format: `[Okta](https://okta.com/), [Auth0](https://auth0.com/)`
- Source: `alts_names` array `['Okta', 'Auth0']` zipped with `alts_links` array
- Separator: `, ` (comma followed by space)

Sources: [README.md:39]()

## Formatting Conventions

### Markdown Link Format

All links follow standard markdown syntax without title attributes:
```
[Link Text](URL)
```

**Not used:**
- `[Link Text](URL "Title")` - No title attributes
- `<URL>` - No bare URLs

### HTML Badge Construction

GitHub star badges use shields.io service with specific parameters:

**URL Template:**
```
https://img.shields.io/github/stars/{owner}/{repo}?style=social
```

**Parameters:**
- `style=social` - Uses GitHub's social badge style
- `width=150` - Fixed width attribute on img tag (not URL parameter)

**Complete HTML Structure:**
```html
<a href={repository_url}><img src="https://img.shields.io/github/stars/{owner}/{repo}?style=social" width=150/></a>
```

Sources: [README.md:96](), [README.md:32]()

### Empty Rows

The table ends with a single empty row containing only pipes:
```markdown
|
```

This appears on the last line before the `<!-- END STARTUP LIST -->` marker.

Sources: [README.md:185]()

## Special Characters and Escaping

### Pipe Characters in Content

Pipe characters (`|`) within cell content are not escaped and would break table formatting. The current data set does not contain pipes in any field values.

### Special Characters in Descriptions

Descriptions may contain:
- Parentheses: `(ERP and CRM)`
- Ampersands: `Auth & SSO`
- Hyphens and dashes: `Backend-as-a-Service`, `Open-source`
- Apostrophes: `Airtable's`

These characters do not require escaping in markdown table cells.

Sources: [README.md:113](), [README.md:38]()

### URL Encoding

URLs in markdown links are not percent-encoded. Special characters in URLs like:
- Hyphens: Common in domain names and paths
- Dots: Domain separators
- Slashes: Path separators
- Underscores: Common in repository names

No special encoding is applied beyond what appears in the original YAML `link` and `gh_link` fields.

Sources: [submissions/DocuSeal.yaml:8-9]()

## Table Regeneration Markers

When [build_readme.py]() regenerates the README, it:

1. Locates `<!-- BEGIN STARTUP LIST -->` marker
2. Locates `<!-- END STARTUP LIST -->` marker  
3. Deletes all content between these markers
4. Inserts freshly generated table (header + sorted rows + empty row)
5. Preserves all content before BEGIN and after END markers unchanged

This ensures the introduction text, criteria section, and footer links remain intact while the table stays synchronized with the YAML source files.

Sources: [build_readme.py](), [README.md:28](), [README.md:186]()

---

# Page: YAML Submission Schema

# YAML Submission Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/CrateDB.yaml](submissions/CrateDB.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Documenso.yaml](submissions/Documenso.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Encore.yaml](submissions/Encore.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Gitpod.yaml](submissions/Gitpod.yaml)
- [submissions/Hanko.yaml](submissions/Hanko.yaml)
- [submissions/LibreSign.yaml](submissions/LibreSign.yaml)
- [submissions/Novu.yaml](submissions/Novu.yaml)
- [submissions/Objectiv.yaml](submissions/Objectiv.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)
- [submissions/Zitadel.yaml](submissions/Zitadel.yaml)

</details>



## Purpose and Scope

This document specifies the technical structure and requirements for YAML submission files in the `submissions/` directory. These files serve as the machine-readable source of truth for company entries in the repository. Each YAML file represents a single open-source company and must conform to a seven-field schema.

For information about the corresponding README.md table format that these YAML files generate, see [README.md Table Format](#2.1). For valid category values, see [Category Taxonomy](#2.3). For the submission process and workflow, see [YAML Submission Method](#4.2).

---

## Schema Overview

Each submission YAML file contains exactly seven top-level fields that capture company metadata and competitive positioning information.

### Field Structure Diagram

```mermaid
graph TD
    YAMLFile["submissions/{company_name}.yaml"]
    
    YAMLFile --> company_name["company_name<br/>String: Company display name"]
    YAMLFile --> description["description<br/>String: Product description"]
    YAMLFile --> category["category<br/>String: Product category"]
    YAMLFile --> link["link<br/>String: Official website URL"]
    YAMLFile --> gh_link["gh_link<br/>String: GitHub repository URL"]
    YAMLFile --> alts_names["alts_names<br/>List[String]: Competitor names"]
    YAMLFile --> alts_links["alts_links<br/>List[String]: Competitor URLs"]
    
    alts_names -.->|"Must match length"| alts_links
    
    category -.->|"Must be valid"| CategoryTaxonomy["See Category Taxonomy (#2.3)"]
    
    company_name -.->|"Used for filename"| Filename["File: {company_name}.yaml"]
    
    style YAMLFile fill:#f9f9f9
    style CategoryTaxonomy fill:#f9f9f9
    style Filename fill:#f9f9f9
```

**Sources:** [submissions/LibreSign.yaml:1-10](), [submissions/DocuSeal.yaml:1-10](), [submissions/Zitadel.yaml:1-12](), [submissions/Novu.yaml:1-14]()

---

## Field Definitions

### Required Fields

All seven fields are **required** for every submission. Missing fields will cause validation failures during the build process.

#### `company_name`
- **Type:** String
- **Description:** The official display name of the company or project
- **Format:** Plain text, may include spaces and special characters
- **Usage:** Appears in the "Company" column of README.md and determines the YAML filename

**Examples:**
```yaml
company_name: LibreSign
company_name: Decap CMS
company_name: CASE
company_name: Deepfence ThreatMapper
```

#### `description`
- **Type:** String
- **Description:** Brief explanation of the product's primary functionality
- **Format:** Plain text sentence or phrase, typically 3-10 words
- **Usage:** Appears in the "Description" column of README.md

**Examples:**
```yaml
description: Digital document signer
description: Git-based CMS for static site generators
description: Lightweight Backend-as-a-Service with essential features
description: Passkey-first authentication framework
```

#### `category`
- **Type:** String
- **Description:** The product category classification
- **Format:** Must match an existing category from the taxonomy exactly (case-sensitive)
- **Usage:** Groups entries in README.md and determines alphabetical sorting within categories
- **Valid Values:** See [Category Taxonomy](#2.3) for the complete list of 43+ categories

**Examples:**
```yaml
category: Digital Signature
category: CMS
category: Backend as a service
category: Auth & SSO
```

#### `link`
- **Type:** String (URL)
- **Description:** The official website or product homepage
- **Format:** Full URL with protocol (http:// or https://)
- **Usage:** Hyperlinked company name in README.md

**Examples:**
```yaml
link: https://libresign.coop/
link: https://www.decapcms.org/
link: https://case.app
link: https://zitadel.com/
```

#### `gh_link`
- **Type:** String (URL)
- **Description:** The primary GitHub repository URL
- **Format:** Full GitHub URL (https://github.com/{org}/{repo})
- **Usage:** Used to generate star badge in README.md, linked from the GitHub Stars column
- **Validation:** Must point to a repository with 100+ stars (per inclusion criteria)

**Examples:**
```yaml
gh_link: https://github.com/LibreSign/libresign
gh_link: https://github.com/decaporg/decap-cms
gh_link: https://github.com/casejs/case
gh_link: https://github.com/zitadel/zitadel
```

#### `alts_names`
- **Type:** List of Strings
- **Description:** Names of competing proprietary/SaaS products
- **Format:** YAML list, one competitor name per line
- **Usage:** Displayed in "Alternative to" column of README.md
- **Constraint:** Must have the same number of entries as `alts_links`

**Examples:**
```yaml
alts_names:
- DocuSign

alts_names:
- Okta
- Auth0

alts_names:
- Courier
- MagicBell
- Knock
```

#### `alts_links`
- **Type:** List of Strings (URLs)
- **Description:** URLs to competing products' websites
- **Format:** YAML list, one URL per line, must include protocol
- **Usage:** Hyperlinks for competitor names in README.md
- **Constraint:** Must have the same number of entries as `alts_names`, in matching order

**Examples:**
```yaml
alts_links:
- https://www.docusign.com/

alts_links:
- https://okta.com/
- https://auth0.com/

alts_links:
- https://www.courier.com/
- https://www.magicbell.com/
- https://knock.app/
```

**Sources:** [submissions/LibreSign.yaml:1-10](), [submissions/Zitadel.yaml:1-12](), [submissions/Novu.yaml:1-14](), [submissions/Postiz.yaml:1-12]()

---

## Field Mapping to README.md

The following diagram shows how YAML fields are transformed into README.md table columns by `build_readme.py`:

```mermaid
graph LR
    subgraph "YAML File"
        Y_category["category"]
        Y_company["company_name"]
        Y_desc["description"]
        Y_gh["gh_link"]
        Y_link["link"]
        Y_alts_n["alts_names[]"]
        Y_alts_l["alts_links[]"]
    end
    
    subgraph "README.md Table"
        R_cat["Category Column"]
        R_company["Company Column<br/>(hyperlinked)"]
        R_desc["Description Column"]
        R_stars["GitHub Stars Column<br/>(badge)"]
        R_alt["Alternative to Column<br/>(hyperlinked)"]
    end
    
    Y_category -->|"Direct copy"| R_cat
    Y_company -->|"Text content"| R_company
    Y_link -->|"Hyperlink target"| R_company
    Y_desc -->|"Direct copy"| R_desc
    Y_gh -->|"Badge source + link"| R_stars
    Y_alts_n -->|"Text content"| R_alt
    Y_alts_l -->|"Hyperlink targets"| R_alt
    
    R_cat -.->|"Groups rows"| Sorting["Alphabetical sorting<br/>within category"]
```

**Processing Script:** [build_readme.py]() reads YAML files and generates README.md markdown table rows

**Sources:** [README.md:30-31]() (table header), [submissions/LibreSign.yaml:1-10](), [submissions/Zitadel.yaml:1-12]()

---

## Data Type Specifications

| Field | YAML Type | Python Type (after parsing) | Nullable | Default |
|-------|-----------|------------------------------|----------|---------|
| `company_name` | String | `str` | ❌ No | N/A |
| `description` | String | `str` | ❌ No | N/A |
| `category` | String | `str` | ❌ No | N/A |
| `link` | String | `str` | ❌ No | N/A |
| `gh_link` | String | `str` | ❌ No | N/A |
| `alts_names` | Sequence | `list[str]` | ❌ No | N/A |
| `alts_links` | Sequence | `list[str]` | ❌ No | N/A |

**Parsing Library:** The automation workflows use PyYAML (`pyyaml`) to parse submission files

**Sources:** [.github/workflows/push_to_yaml.yaml](), [.github/workflows/direct_merge_to_readme.yaml]()

---

## Complete Example Submissions

### Single Competitor Example

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: LibreSign
description: Digital document signer
gh_link: https://github.com/LibreSign/libresign
link: https://libresign.coop/
```
**File:** [submissions/LibreSign.yaml:1-10]()

### Multiple Competitors Example

```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Zitadel
description: User authentication and session management framework
gh_link: https://github.com/zitadel/zitadel
link: https://zitadel.com/
```
**File:** [submissions/Zitadel.yaml:1-12]()

### Three Competitors Example

```yaml
alts_links:
- https://www.courier.com/
- https://www.magicbell.com/
- https://knock.app/
alts_names:
- Courier
- MagicBell
- Knock
category: Communication
company_name: Novu
description: Components and APIs for email, sms, direct and push
gh_link: https://github.com/novuhq/novu
link: https://novu.co/
```
**File:** [submissions/Novu.yaml:1-14]()

### Multi-Word Category Example

```yaml
alts_links:
- https://firebase.google.com/
alts_names:
- Firebase
category: Backend as a service
company_name: CASE
description: Lightweight Backend-as-a-Service with essential features
gh_link: https://github.com/casejs/case
link: https://case.app
```
**File:** [submissions/CASE.yaml:1-10]()

**Sources:** [submissions/LibreSign.yaml:1-10](), [submissions/Zitadel.yaml:1-12](), [submissions/Novu.yaml:1-14](), [submissions/CASE.yaml:1-10]()

---

## Validation Rules and Constraints

### Structural Validation

```mermaid
graph TD
    Start["YAML File Submitted"]
    
    Start --> Parse["PyYAML Parser"]
    
    Parse --> V1{"All 7 fields<br/>present?"}
    V1 -->|No| Fail1["❌ Validation Failed:<br/>Missing required fields"]
    V1 -->|Yes| V2{"alts_names and<br/>alts_links same<br/>length?"}
    
    V2 -->|No| Fail2["❌ Validation Failed:<br/>List length mismatch"]
    V2 -->|Yes| V3{"category exists<br/>in taxonomy?"}
    
    V3 -->|No| Fail3["❌ Validation Failed:<br/>Invalid category"]
    V3 -->|Yes| V4{"gh_link is valid<br/>GitHub URL?"}
    
    V4 -->|No| Fail4["❌ Validation Failed:<br/>Invalid GitHub URL"]
    V4 -->|Yes| V5{"link and alts_links<br/>are valid URLs?"}
    
    V5 -->|No| Fail5["❌ Validation Failed:<br/>Invalid URL format"]
    V5 -->|Yes| Pass["✅ Validation Passed"]
    
    Pass --> BuildREADME["build_readme.py<br/>generates README.md"]
```

### Field-Specific Constraints

1. **List Length Matching:**
   - `len(alts_names) == len(alts_links)` must be `True`
   - Each competitor name must have a corresponding URL at the same index
   - Empty lists are not allowed

2. **URL Format:**
   - All `link`, `gh_link`, and `alts_links` entries must start with `http://` or `https://`
   - `gh_link` must match pattern: `https://github.com/{org}/{repo}`

3. **Category Validation:**
   - Must exactly match an entry from the category taxonomy (case-sensitive)
   - No custom categories allowed
   - Whitespace must match (e.g., "Auth & SSO" not "Auth &SSO")

4. **String Content:**
   - No empty strings allowed for any field
   - Leading/trailing whitespace is preserved in `description` field
   - Special characters allowed but YAML escaping rules apply

**Sources:** [submissions/Novu.yaml:1-14](), [submissions/Postiz.yaml:1-12](), [submissions/Formbricks.yaml:1-14]()

---

## File Naming Convention

YAML submission files must follow a specific naming pattern:

**Pattern:** `{company_name}.yaml`

**Rules:**
- Replace spaces in `company_name` with underscores (`_`)
- Preserve capitalization from the `company_name` field
- Use `.yaml` extension (not `.yml`)
- Place file in `submissions/` directory

**Examples:**

| `company_name` | Filename |
|----------------|----------|
| `LibreSign` | `LibreSign.yaml` |
| `Decap CMS` | `Decap_CMS.yaml` |
| `CASE` | `CASE.yaml` |
| `Deepfence ThreatMapper` | `Deepfence_ThreatMapper.yaml` |

**Sources:** [submissions/LibreSign.yaml](), [submissions/Decap_CMS.yaml](), [submissions/CASE.yaml](), [submissions/Deepfence_ThreatMapper.yaml]()

---

## Special Cases and Edge Conditions

### Quoted Strings in YAML

Some fields may require quoting to preserve special characters:

```yaml
gh_link: '"https://github.com/crate/crate"'
```
**Example:** [submissions/CrateDB.yaml:8]()

### Multi-Line Descriptions

Descriptions with leading/trailing whitespace or special formatting:

```yaml
description: ' Build forms and receive & manage submission data in one platform '
```
**Example:** [submissions/Formbricks.yaml:11]()

### Complex Category Names

Categories may contain special characters requiring exact matching:

```yaml
category: Cloud-Native Application Protection Platform
```
**Example:** [submissions/Deepfence_ThreatMapper.yaml:5]()

### Long Alternative Lists

No maximum limit on alternative products, but practical limit is ~3-5:

```yaml
alts_links:
- https://analytics.google.com/analytics/web/
- https://amplitude.com/
- https://mixpanel.com/
alts_names:
- Google Analytics
- Amplitude
- Mixpanel
```
**Example:** [submissions/Objectiv.yaml:1-14]()

**Sources:** [submissions/CrateDB.yaml:1-10](), [submissions/Formbricks.yaml:1-14](), [submissions/Deepfence_ThreatMapper.yaml:1-11](), [submissions/Objectiv.yaml:1-14]()

---

## Schema Processing Pipeline

```mermaid
graph TB
    subgraph "Input"
        YAML["submissions/*.yaml files"]
    end
    
    subgraph "Automation Triggers"
        PR["Pull Request Merged"]
        Push["Direct Push to main"]
    end
    
    subgraph "Processing Scripts"
        BuildReadme["build_readme.py"]
        CreateYAMLs["create_yamls.py"]
        Sort["sort.py"]
    end
    
    subgraph "Output"
        README["README.md"]
    end
    
    YAML -->|"New/Updated YAML"| PR
    PR -->|"Triggers"| Workflow1["push_to_yaml.yaml"]
    
    Workflow1 -->|"Executes"| BuildReadme
    BuildReadme -->|"Reads all YAML"| YAML
    BuildReadme -->|"Generates"| README
    
    README -->|"Direct Edit"| Push
    Push -->|"Triggers"| Workflow2["push_to_readme.yaml"]
    
    Workflow2 -->|"Executes"| Sort
    Sort -->|"Parses"| README
    Sort -->|"Passes to"| CreateYAMLs
    CreateYAMLs -->|"Regenerates"| YAML
    
    style BuildReadme fill:#e1f5ff
    style CreateYAMLs fill:#e1f5ff
    style Sort fill:#e1f5ff
```

**Workflow Files:**
- [.github/workflows/push_to_yaml.yaml]() - YAML → README
- [.github/workflows/push_to_readme.yaml]() - README → YAML

**Processing Scripts:**
- [build_readme.py]() - Converts YAML to README.md
- [create_yamls.py]() - Extracts YAML from README.md
- [sort.py]() - Parses README.md entries

**Sources:** [.github/workflows/push_to_yaml.yaml](), [.github/workflows/push_to_readme.yaml]()

---

## Common Validation Errors

| Error Type | Cause | Solution |
|------------|-------|----------|
| **Missing Field** | One or more of the 7 required fields omitted | Add all required fields: `company_name`, `description`, `category`, `link`, `gh_link`, `alts_names`, `alts_links` |
| **List Mismatch** | `alts_names` and `alts_links` have different lengths | Ensure each competitor name has exactly one matching URL |
| **Invalid Category** | Category doesn't match taxonomy exactly | Check [Category Taxonomy](#2.3) for exact spelling and capitalization |
| **Malformed URL** | Missing protocol or invalid URL format | All URLs must start with `http://` or `https://` |
| **Invalid GitHub URL** | `gh_link` doesn't point to a GitHub repository | Use format: `https://github.com/{org}/{repo}` |
| **Empty Lists** | `alts_names` or `alts_links` is an empty list | Provide at least one competitor (per inclusion criteria) |
| **YAML Syntax Error** | Invalid YAML formatting | Validate YAML syntax using a YAML linter |

**Sources:** [submissions/LibreSign.yaml:1-10](), [submissions/Zitadel.yaml:1-12](), [submissions/CASE.yaml:1-10]()

---

# Page: Category Taxonomy

# Category Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/CrateDB.yaml](submissions/CrateDB.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Documenso.yaml](submissions/Documenso.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/LibreSign.yaml](submissions/LibreSign.yaml)
- [submissions/Plane.yaml](submissions/Plane.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)
- [submissions/Tolgee.yaml](submissions/Tolgee.yaml)

</details>



## Purpose and Scope

This document defines and describes the complete taxonomy of product categories used to organize the Awesome OSS Alternatives catalog. Each category groups open-source startups that solve similar business problems or operate in the same market vertical. This taxonomy serves as the organizational backbone for both the README.md table display and the YAML submission schema.

For information about the YAML schema structure that uses these categories, see [YAML Submission Schema](#2.2). For guidance on choosing the correct category when contributing, see [Inclusion Criteria](#4.1).

## Category System Overview

The repository organizes 300+ open-source SaaS alternatives into 43 distinct product categories. Each category represents a functional domain or market segment where open-source alternatives compete with established proprietary solutions.

**Sources:** [README.md:1-540]()

## Category-to-Entry Architecture

```mermaid
graph TB
    CATALOG["Awesome OSS Alternatives<br/>Catalog Root"]
    
    CATALOG --> CAT1["Auth & SSO"]
    CATALOG --> CAT2["Backend as a service"]
    CATALOG --> CAT3["CMS"]
    CATALOG --> CAT4["Digital Signature"]
    CATALOG --> CAT5["Cybersecurity"]
    CATALOG --> CATN["... 38 more categories"]
    
    CAT1 --> E1["Zitadel<br/>submissions/Zitadel.yaml"]
    CAT1 --> E2["Hanko<br/>submissions/Hanko.yaml"]
    CAT1 --> E3["Warrant<br/>submissions/Warrant.yaml"]
    CAT1 --> E1N["... 8 more entries"]
    
    CAT2 --> E4["Supabase<br/>submissions/Supabase.yaml"]
    CAT2 --> E5["CASE<br/>submissions/CASE.yaml"]
    CAT2 --> E6["Encore<br/>submissions/Encore.yaml"]
    
    CAT3 --> E7["Ghost<br/>submissions/Ghost.yaml"]
    CAT3 --> E8["Decap CMS<br/>submissions/Decap_CMS.yaml"]
    CAT3 --> E9["Strapi<br/>submissions/Strapi.yaml"]
    
    CAT4 --> E10["DocuSeal<br/>submissions/DocuSeal.yaml"]
    CAT4 --> E11["Documenso<br/>submissions/Documenso.yaml"]
    CAT4 --> E12["LibreSign<br/>submissions/LibreSign.yaml"]
    
    subgraph "Category Field Structure"
        YAML_SCHEMA["category: 'Category Name'<br/>company_name: 'Company'<br/>description: '...'<br/>gh_link: '...'"]
    end
    
    E10 -.->|"follows schema"| YAML_SCHEMA
    E11 -.->|"follows schema"| YAML_SCHEMA
    E12 -.->|"follows schema"| YAML_SCHEMA
    
    style CATALOG fill:#f9f9f9
    style CAT4 fill:#e8e8e8
    style YAML_SCHEMA fill:#e8e8e8
```

**Sources:** [README.md:30-540](), [submissions/DocuSeal.yaml:1-10](), [submissions/Documenso.yaml:1-10](), [submissions/LibreSign.yaml:1-10](), [submissions/CASE.yaml:1-10](), [submissions/Decap_CMS.yaml:1-10]()

## Complete Category Reference

The following table lists all 43 categories with descriptions, entry counts, and representative examples. Categories are listed in alphabetical order as they appear in the README.md table.

| Category | Description | Example Entries | Competes With |
|----------|-------------|-----------------|---------------|
| **API Gateway** | Cloud-native API management and routing solutions | Apache APISIX | Apigee, Kong Enterprise |
| **API Platform** | API development, testing, and collaboration tools | Firecamp, Hoppscotch, Step CI | Postman, Smartbear |
| **Auth & SSO** | Authentication, authorization, and identity management frameworks | Zitadel, Hanko, Supertokens, Keycloak | Auth0, Okta |
| **Backend as a service** | Comprehensive backend platforms providing databases, APIs, auth, and storage | Supabase, Appwrite, PocketBase, CASE | Firebase |
| **Business Intelligence** | Data visualization and business analytics platforms | Metabase, Preset (Superset) | Tableau, Power BI, Mode |
| **CMS** | Content management systems for websites and applications | Ghost, Strapi, Directus, Decap CMS | Contentful, Medium |
| **Cloud Data Warehouse** | Scalable analytical data storage solutions | Databend | Snowflake, BigQuery |
| **Cloud Development Environment** | Containerized development environments in the cloud | Gitpod | GitHub Codespaces |
| **Cloud Storage** | Object storage and file storage solutions | Minio, Storj | Amazon S3 |
| **Cloud-Native Application Protection Platform** | Runtime security and vulnerability scanning for cloud workloads | Deepfence ThreatMapper | Palo Alto Prisma Cloud |
| **Communication** | APIs for SMS, voice, video, and notification delivery | Fonoster, Novu | Twilio, Courier |
| **Community Platform** | Tools for building and managing developer/user communities | crowd.dev | Orbit, Common Room |
| **Customer Data Platform** | Data ingestion and customer data pipeline tools | Jitsu, Rudderstack | Segment |
| **Customer Engagement** | Live chat widgets and customer support interfaces | Chatwoot, Papercups | Intercom, Zendesk |
| **Cybersecurity** | VPN, firewall, vulnerability scanning, and security tools | Firezone, NetBird, Nuclei, CrowdSec | Tailscale, Tenable Nessus |
| **Design** | Design and prototyping tools for UI/UX | Penpot, Modulz | Figma |
| **Digital Signature** | Electronic signature and document signing infrastructure | DocuSeal, Documenso, LibreSign | DocuSign |
| **E-commerce** | Headless commerce platforms and storefronts | Medusa, Saleor, Vendure | Shopify, Ecwid |
| **ELT / ETL** | Data extraction, transformation, and loading pipelines | Airbyte, Prefect, Dagster | Fivetran |
| **ERP** | Enterprise resource planning and business management suites | ERPNext, DoliCloud | SAP, Odoo, Oracle ERP |
| **Email marketing** | Email newsletter and campaign management tools | Keila | Mailchimp, Sendinblue |
| **Enterprise Search** | Typo-tolerant search engines and vector databases | Meilisearch, TypeSense, Qdrant, Weaviate | Algolia, Elastic Cloud |
| **Feature flag and toggle management** | Feature flagging and A/B testing platforms | FlagSmith, GrowthBook, Unleash | LaunchDarkly |
| **File Hosting** | Self-hosted file storage and sharing platforms | Nextcloud, Owncloud, Filestash | Dropbox, Google Drive |
| **Financial Service** | Billing, invoicing, and financial data platforms | Lago, OpenBB Terminal | Stripe Billing, Bloomberg |
| **Form Building** | Form builders and data collection platforms | Formbricks, FormKit, Formio | Typeform, Google Forms |
| **Forum Software** | Community discussion platforms | Discourse, Vanilla | Tribe, Circle |
| **Graph database** | Graph-based database systems | Neo4j, ArangoDB, Memgraph | TigerGraph, Amazon Neptune |
| **Helpdesk Solution** | Ticket management and helpdesk systems | Peppermint, UVDesk | Zendesk |
| **Internal Tools** | Low-code platforms for building internal applications | AppSmith, Budibase, Tooljet, Retool | Retool |
| **Localization (i18n)** | Translation management and internationalization platforms | Tolgee, inlang | Lokalise, Crowdin |
| **Log Management** | Log aggregation, analysis, and monitoring | Graylog, Quickwit | Splunk, Elastic Cloud |
| **ML Ops** | Machine learning operations and model deployment platforms | Cortex, MindsDB, Metarank | AWS SageMaker, Tecton |
| **Marketing SaaS** | Marketing automation and analytics tools | Dub, Plausible, Umami | Bitly, Google Analytics |
| **Mobile App** | Mobile application development platforms | Nativewind, Expo | React Native |
| **Network & Infrastructure** | Network management and infrastructure tools | Netdata | Datadog, New Relic |
| **Observability** | Application monitoring and tracing platforms | SigNoz, Highlight.io | Datadog, New Relic |
| **Operating System** | Operating system distributions | Talos | Ubuntu, RHEL |
| **Payment** | Payment processing and financial infrastructure | Hyperswitch, Medusa | Stripe |
| **Product Analytics** | User behavior and product usage analytics | PostHog, Plausible | Mixpanel, Amplitude |
| **Project Management** | Project tracking and task management platforms | Plane, Focalboard | Linear, JIRA, Trello |
| **Sales & CRM** | Customer relationship management platforms | Twenty, Erxes | Salesforce, HubSpot |
| **Social Media** | Social media management and scheduling tools | Postiz | Buffer, Hootsuite |
| **Time Tracking** | Time tracking and productivity monitoring | Traggo | Toggl |
| **Timeseries database** | Time-series optimized database systems | QuestDB, CrateDB, InfluxDB | Kdb+, TimescaleDB |
| **Video Conferencing** | Video calling and conferencing platforms | Jitsi | Zoom, Google Meet |
| **Web Analytics** | Website traffic and visitor analytics | Plausible, Umami | Google Analytics |
| **Workflow Automation** | Workflow orchestration and automation platforms | n8n, Windmill | Zapier, Make |

**Sources:** [README.md:30-540]()

## Category Field in YAML Schema

Each YAML submission file contains a `category` field that must exactly match one of the predefined category names. The category determines where the entry appears in the README.md table.

### Example: Digital Signature Category

```yaml
# submissions/DocuSeal.yaml
category: Digital Signature
company_name: DocuSeal
description: Digital Signing Infrastructure
gh_link: https://github.com/docusealco/docuseal
link: https://docuseal.co
alts_names:
- DocuSign
alts_links:
- https://www.docusign.com/
```

```yaml
# submissions/Documenso.yaml
category: Digital Signature
company_name: Documenso
description: Digital Signing Infrastructure
gh_link: https://github.com/documenso/documenso
link: https://documenso.com
alts_names:
- DocuSign
alts_links:
- https://www.docusign.com/
```

```yaml
# submissions/LibreSign.yaml
category: Digital Signature
company_name: LibreSign
description: Digital document signer
gh_link: https://github.com/LibreSign/libresign
link: https://libresign.coop/
alts_names:
- DocuSign
alts_links:
- https://www.docusign.com/
```

**Sources:** [submissions/DocuSeal.yaml:1-10](), [submissions/Documenso.yaml:1-10](), [submissions/LibreSign.yaml:1-10]()

### Example: Multi-Alternative Categories

Some categories contain entries with multiple proprietary competitors:

```yaml
# submissions/Plane.yaml
category: Project Management
company_name: Plane
description: Alternative to Linear, JIRA, Trello and Height
gh_link: https://github.com/makeplane/plane
link: https://plane.so/
alts_names:
- Linear
- JIRA
- Trello
- Height
alts_links:
- https://linear.app/
- https://www.atlassian.com/software/jira
- https://trello.com/
- https://height.app/
```

```yaml
# submissions/Tolgee.yaml
category: Localization (i18n)
company_name: Tolgee
description: Developer & translator friendly web-based localization platform
gh_link: https://github.com/tolgee/tolgee-platform
link: https://tolgee.io
alts_names:
- Lokalise
- Transifex
- Crowdin
- POEditor
alts_links:
- https://www.lokalise.com/
- https://www.transifex.com/
- https://crowdin.com/
- https://poeditor.com/
```

**Sources:** [submissions/Plane.yaml:1-16](), [submissions/Tolgee.yaml:1-16]()

## Category Processing in Build Scripts

The category taxonomy is processed by the Python build scripts that generate and synchronize README.md and YAML files.

```mermaid
graph LR
    subgraph "YAML Files"
        Y1["submissions/DocuSeal.yaml<br/>category: Digital Signature"]
        Y2["submissions/Documenso.yaml<br/>category: Digital Signature"]
        Y3["submissions/CASE.yaml<br/>category: Backend as a service"]
        Y4["submissions/Plane.yaml<br/>category: Project Management"]
    end
    
    subgraph "build_readme.py Processing"
        READ["read_yaml_files()"]
        GROUP["group_by_category()"]
        SORT["sort_alphabetically()"]
        WRITE["write_markdown_table()"]
        
        READ --> GROUP
        GROUP --> SORT
        SORT --> WRITE
    end
    
    subgraph "README.md Output"
        TABLE["| Category | Company | ... |<br/>|----------|---------|-----|<br/>| Backend as a service | CASE | ... |<br/>| Digital Signature | Documenso | ... |<br/>| Digital Signature | DocuSeal | ... |<br/>| Project Management | Plane | ... |"]
    end
    
    Y1 --> READ
    Y2 --> READ
    Y3 --> READ
    Y4 --> READ
    
    WRITE --> TABLE
    
    style READ fill:#e8e8e8
    style GROUP fill:#e8e8e8
    style SORT fill:#e8e8e8
    style WRITE fill:#e8e8e8
```

The `build_readme.py` script reads all YAML files, extracts the `category` field from each, groups entries by category, and sorts them alphabetically within each category before writing to README.md.

**Sources:** [README.md:28-540]()

## Category Distribution Analysis

```mermaid
graph TD
    subgraph "High-Density Categories (10+ Entries)"
        LARGE1["Auth & SSO<br/>11 entries"]
        LARGE2["Enterprise Search<br/>10 entries"]
        LARGE3["CMS<br/>10 entries"]
        LARGE4["Backend as a service<br/>9 entries"]
    end
    
    subgraph "Medium-Density Categories (5-9 Entries)"
        MED1["Cybersecurity<br/>8 entries"]
        MED2["E-commerce<br/>7 entries"]
        MED3["ELT / ETL<br/>7 entries"]
        MED4["Internal Tools<br/>6 entries"]
    end
    
    subgraph "Low-Density Categories (1-4 Entries)"
        SMALL1["Digital Signature<br/>3 entries"]
        SMALL2["Cloud Storage<br/>2 entries"]
        SMALL3["Email marketing<br/>1 entry"]
        SMALL4["Cloud Data Warehouse<br/>1 entry"]
    end
    
    CATALOG["43 Total Categories<br/>300+ Total Entries"]
    
    CATALOG --> LARGE1
    CATALOG --> LARGE2
    CATALOG --> LARGE3
    CATALOG --> LARGE4
    CATALOG --> MED1
    CATALOG --> MED2
    CATALOG --> MED3
    CATALOG --> MED4
    CATALOG --> SMALL1
    CATALOG --> SMALL2
    CATALOG --> SMALL3
    CATALOG --> SMALL4
    
    style CATALOG fill:#f9f9f9
```

Categories vary significantly in size. The largest categories (Auth & SSO, Enterprise Search, CMS) reflect highly competitive markets with many open-source alternatives. Smaller categories (Email marketing, Cloud Data Warehouse) represent more niche markets or emerging areas.

**Sources:** [README.md:30-540]()

## Category Naming Conventions

Category names follow specific conventions:

1. **Singular vs. Plural**: Most categories use singular form ("CMS", "API Platform") but some use plural when referring to tools or services ("Internal Tools", "Workflow Automation")

2. **Capitalization**: Each significant word is capitalized ("Auth & SSO", "Backend as a service", "Feature flag and toggle management")

3. **Abbreviations**: Common industry abbreviations are used without expansion ("CMS", "ERP", "SSO", "CRM", "i18n")

4. **Special Characters**: Some categories include special characters:
   - Ampersands: "Auth & SSO", "Sales & CRM", "Design"
   - Slashes: "ELT / ETL"
   - Parentheses: "Localization (i18n)"

5. **Hyphens**: Multi-word technical terms use hyphens ("Cloud-Native Application Protection Platform", "E-commerce")

**Sources:** [README.md:30-540]()

## Category-README Mapping

The category field in YAML files directly controls the grouping and ordering in the README.md markdown table:

```mermaid
graph TB
    subgraph "README.md Table Structure"
        HEADER["| Category | Company | Description | GitHub Stars | Alternative to |"]
        DIVIDER["|----------|---------|-------------|--------------|----------------|"]
        
        ROW1["| Digital Signature | DocuSeal | ... | ⭐ Badge | DocuSign |"]
        ROW2["| Digital Signature | Documenso | ... | ⭐ Badge | DocuSign |"]
        ROW3["| Digital Signature | LibreSign | ... | ⭐ Badge | DocuSign |"]
        ROW4["| E-commerce | Bagisto | ... | ⭐ Badge | Shopify, Ecwid |"]
    end
    
    subgraph "Sorting Logic"
        SORT1["1. Group by category<br/>(alphabetical)"]
        SORT2["2. Sort companies within category<br/>(alphabetical)"]
    end
    
    HEADER --> DIVIDER
    DIVIDER --> ROW1
    
    SORT1 -.->|"Digital Signature < E-commerce"| ROW1
    SORT2 -.->|"Documenso < DocuSeal < LibreSign"| ROW2
    
    ROW1 --> ROW2
    ROW2 --> ROW3
    ROW3 --> ROW4
    
    style HEADER fill:#e8e8e8
    style SORT1 fill:#f9f9f9
    style SORT2 fill:#f9f9f9
```

Entries are sorted first by category name (alphabetically), then by company name (alphabetically) within each category. This produces the final table ordering in [README.md:30-540]().

**Sources:** [README.md:30-540]()

## Category Validation

While there is no explicit category validation in the codebase, the inclusion criteria implicitly validate categories through the requirement that each entry must have "a well-known closed-source competitor, solving a similar business problem." This ensures categories represent real market segments.

The category taxonomy is maintained through:

1. **Pull Request Review**: Maintainers review new submissions to ensure appropriate category assignment [README.md:8-14]()
2. **Community Standards**: Contributors reference existing categories when adding new entries
3. **Market Alignment**: Categories must align with recognized SaaS product categories

**Sources:** [README.md:8-14]()

## Category Evolution

New categories can be added as new market segments emerge or as the repository expands. Recent additions to the taxonomy include:

- **Cloud-Native Application Protection Platform**: Emerged with cloud security products
- **Localization (i18n)**: Added to group internationalization tools
- **Community Platform**: Created for developer community management tools
- **Social Media**: Added for social media management tools like Postiz

When a category has only one entry, it may be consolidated with a broader category or maintained as a distinct category if the market segment is significant.

**Sources:** [README.md:30-540](), [submissions/Postiz.yaml:1-12](), [submissions/Deepfence_ThreatMapper.yaml:1-11]()

---

# Page: Automation & Synchronization System

# Automation & Synchronization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/direct_merge_to_readme.yaml](.github/workflows/direct_merge_to_readme.yaml)
- [.github/workflows/merge_created_new_yaml.yaml](.github/workflows/merge_created_new_yaml.yaml)
- [.github/workflows/push_to_readme.yaml](.github/workflows/push_to_readme.yaml)
- [.github/workflows/push_to_yaml.yaml](.github/workflows/push_to_yaml.yaml)

</details>



## Purpose & Scope

This document explains the automated bidirectional synchronization mechanism that maintains consistency between `README.md` and the YAML files in `submissions/*.yaml`. The system uses GitHub Actions workflows to detect changes in either format and automatically regenerate the other.

For information about the data structures being synchronized, see [Data Model & Structure](#2). For details about the Python scripts that perform the transformations, see [Python Build Scripts](#3.3). For deployment automation, see [Website & Deployment](#5).

## Architecture Overview

The synchronization system operates on four distinct trigger paths, each handling a specific combination of data format (README vs YAML) and change type (pull request merge vs direct push).

### Synchronization Flow Architecture

```mermaid
graph TB
    subgraph "Change Sources"
        PR_YAML["Pull Request<br/>modifying submissions/*.yaml"]
        PR_README["Pull Request<br/>modifying README.md"]
        PUSH_YAML["Direct Push<br/>to submissions/*.yaml"]
        PUSH_README["Direct Push<br/>to README.md"]
    end
    
    subgraph "GitHub Actions Workflows"
        WF1["merge_created_new_yaml.yaml<br/>[PR merged with YAML changes]"]
        WF2["direct_merge_to_readme.yaml<br/>[PR merged with README changes]"]
        WF3["push_to_yaml.yaml<br/>[Direct YAML push]"]
        WF4["push_to_readme.yaml<br/>[Direct README push]"]
    end
    
    subgraph "Processing Scripts"
        BUILD["build_readme.py<br/>[Generate README from YAML]"]
        SORT["sort.py<br/>[Sort README entries]"]
        CREATE["create_yamls.py<br/>[Extract YAML from README]"]
    end
    
    subgraph "Target Files"
        README_OUT["README.md<br/>[Updated]"]
        YAML_OUT["submissions/*.yaml<br/>[Updated]"]
    end
    
    PR_YAML -->|"triggers on merge"| WF1
    PUSH_YAML -->|"triggers on push"| WF3
    PR_README -->|"triggers on merge"| WF2
    PUSH_README -->|"triggers on push"| WF4
    
    WF1 --> BUILD
    WF3 --> BUILD
    BUILD --> README_OUT
    
    WF2 --> SORT
    WF4 --> SORT
    SORT --> CREATE
    CREATE --> YAML_OUT
    
    README_OUT -.->|"may trigger"| WF4
    YAML_OUT -.->|"may trigger"| WF3
```

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:1-36](), [.github/workflows/push_to_yaml.yaml:1-33](), [.github/workflows/direct_merge_to_readme.yaml:1-39](), [.github/workflows/push_to_readme.yaml:1-36]()

## Trigger Mechanisms

The system responds to four distinct event patterns, implemented as separate GitHub Actions workflow files:

| Workflow File | Trigger Event | Target Path | Condition | Purpose |
|--------------|---------------|-------------|-----------|---------|
| `merge_created_new_yaml.yaml` | `pull_request` (closed) | `submissions/**.yaml` | `merged == true` | Rebuild README when YAML PR merges |
| `push_to_yaml.yaml` | `push` | `submissions/**.yaml` | Always | Rebuild README on direct YAML push |
| `direct_merge_to_readme.yaml` | `pull_request` (closed) | `README.md` | `merged == true` | Generate YAMLs when README PR merges |
| `push_to_readme.yaml` | `push` | `README.md` | Always | Generate YAMLs on direct README push |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:3-8](), [.github/workflows/push_to_yaml.yaml:3-6](), [.github/workflows/direct_merge_to_readme.yaml:3-8](), [.github/workflows/push_to_readme.yaml:3-6]()

### Why Two Workflows Per Direction?

The repository supports two contribution workflows: pull requests (the standard collaborative method) and direct pushes (for maintainers with write access). Each requires a separate GitHub Actions trigger:

- **Pull Request Workflows** use `on.pull_request.types: [closed]` with a conditional check `if: github.event.pull_request.merged == true` to execute only on successful merges, not on closed-without-merge events
- **Direct Push Workflows** use `on.push` to immediately respond to committed changes

This design prevents duplicate workflow executions while ensuring all change paths are covered.

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:10-12](), [.github/workflows/direct_merge_to_readme.yaml:10-12]()

## YAML-to-README Synchronization

When YAML files in `submissions/` are modified, the system regenerates `README.md` to reflect the changes. This direction is simpler because it involves a single transformation step.

### Workflow: merge_created_new_yaml.yaml

```mermaid
sequenceDiagram
    participant PR as "Pull Request<br/>(YAML modified)"
    participant GHA as "GitHub Actions<br/>merge_created_new_yaml.yaml"
    participant Runner as "ubuntu-latest runner"
    participant Build as "build_readme.py"
    participant Repo as "Git Repository"
    
    PR->>GHA: "PR closed event<br/>(merged=true)"
    GHA->>Runner: "Checkout repository"
    Runner->>Runner: "Setup Python 3.9"
    Runner->>Runner: "pip install pyyaml"
    GHA->>Build: "python build_readme.py"
    Build->>Build: "Read submissions/*.yaml"
    Build->>Build: "Generate markdown table"
    Build->>Runner: "Write README.md"
    Runner->>Runner: "git add --all"
    Runner->>Runner: "git commit -m 'Rebuild README...'"
    Runner->>Repo: "Push changes"
```

**Key Implementation Details:**

- **Checkout**: Uses `actions/checkout@v3` to clone the repository [.github/workflows/merge_created_new_yaml.yaml:16]()
- **Python Setup**: Uses `actions/setup-python@v4` with Python 3.9 [.github/workflows/merge_created_new_yaml.yaml:17-20]()
- **Dependencies**: Installs `pyyaml` library for YAML parsing [.github/workflows/merge_created_new_yaml.yaml:22]()
- **Script Execution**: Runs `build_readme.py` to generate the new README [.github/workflows/merge_created_new_yaml.yaml:24-25]()
- **Commit Author**: Uses `github.actor` (the user who triggered the workflow) as the commit author [.github/workflows/merge_created_new_yaml.yaml:28]()
- **Push Mechanism**: Uses `ad-m/github-push-action@master` with force push enabled [.github/workflows/merge_created_new_yaml.yaml:32-35]()

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:1-36]()

### Workflow: push_to_yaml.yaml

This workflow is nearly identical to `merge_created_new_yaml.yaml` but triggers on direct pushes instead of PR merges:

```yaml
on:
  push:
    paths:
      - "submissions/**.yaml"
```

The job steps are identical except for the commit message: `"Rebuild README after adding new YAML"` [.github/workflows/push_to_yaml.yaml:27]()

**Sources:** [.github/workflows/push_to_yaml.yaml:1-33]()

## README-to-YAML Synchronization

When `README.md` is modified, the system must extract entries and generate individual YAML files. This direction requires two sequential processing steps.

### Two-Step Processing Pipeline

```mermaid
graph LR
    README["README.md<br/>(modified)"] --> SORT["sort.py<br/>[Step 1]"]
    SORT --> README_SORTED["README.md<br/>(sorted)"]
    README_SORTED --> CREATE["create_yamls.py<br/>[Step 2]"]
    CREATE --> YAML["submissions/*.yaml<br/>(generated)"]
    
    SORT_DESC["Alphabetically sort entries<br/>within each category"]
    CREATE_DESC["Parse markdown table<br/>Extract fields<br/>Generate .yaml files"]
    
    SORT -.-> SORT_DESC
    CREATE -.-> CREATE_DESC
```

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:23-28](), [.github/workflows/push_to_readme.yaml:20-25]()

### Workflow: direct_merge_to_readme.yaml

```mermaid
sequenceDiagram
    participant PR as "Pull Request<br/>(README.md modified)"
    participant GHA as "GitHub Actions<br/>direct_merge_to_readme.yaml"
    participant Runner as "ubuntu-latest runner"
    participant Sort as "sort.py"
    participant Create as "create_yamls.py"
    participant Repo as "Git Repository"
    
    PR->>GHA: "PR closed event<br/>(merged=true)"
    GHA->>Runner: "Checkout repository"
    Runner->>Runner: "Setup Python 3.9"
    Runner->>Runner: "pip install pyyaml"
    GHA->>Sort: "python sort.py"
    Sort->>Sort: "Read README.md"
    Sort->>Sort: "Sort entries alphabetically"
    Sort->>Runner: "Write sorted README.md"
    GHA->>Create: "python create_yamls.py"
    Create->>Create: "Parse README.md table"
    Create->>Create: "Extract company entries"
    Create->>Runner: "Generate submissions/*.yaml"
    Runner->>Runner: "git add --all"
    Runner->>Runner: "git commit -m 'Generating new YAMLs...'"
    Runner->>Repo: "Push changes"
```

**Workflow Steps:**

1. **Checkout**: Clone repository with `actions/checkout@v3` [.github/workflows/direct_merge_to_readme.yaml:15-16]()
2. **Python Setup**: Install Python 3.9 [.github/workflows/direct_merge_to_readme.yaml:17-20]()
3. **Dependencies**: Install `pyyaml` [.github/workflows/direct_merge_to_readme.yaml:21-22]()
4. **Sort README**: Execute `sort.py` to alphabetize entries [.github/workflows/direct_merge_to_readme.yaml:23-25]()
5. **Generate YAMLs**: Execute `create_yamls.py` to extract and generate YAML files [.github/workflows/direct_merge_to_readme.yaml:26-28]()
6. **Commit**: Add all changes with message `"Generating new YAMLs from the PR merge"` [.github/workflows/direct_merge_to_readme.yaml:29-33]()
7. **Push**: Force push to repository [.github/workflows/direct_merge_to_readme.yaml:34-38]()

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:1-39]()

### Workflow: push_to_readme.yaml

This workflow mirrors `direct_merge_to_readme.yaml` but triggers on direct pushes:

```yaml
on:
  push:
    paths:
      - "README.md"
```

The processing pipeline is identical (`sort.py` → `create_yamls.py`), but the commit message differs: `"Generating new YAMLs from the direct push to README"` [.github/workflows/push_to_readme.yaml:30]()

**Sources:** [.github/workflows/push_to_readme.yaml:1-36]()

## Workflow Execution Environment

All four workflows share a common execution environment configuration:

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **Runner** | `ubuntu-latest` | GitHub-hosted Linux environment |
| **Python Version** | `3.9` | Consistent Python runtime for all scripts |
| **Python Dependencies** | `pyyaml` | YAML parsing and generation library |
| **Git Configuration** | `user.name = github.actor` | Attribute commits to workflow trigger user |
| **Push Strategy** | `force: true` | Overwrite any conflicting remote changes |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:13-35](), [.github/workflows/push_to_yaml.yaml:10-32]()

### Force Push Justification

The workflows use `force: true` in the push action [.github/workflows/merge_created_new_yaml.yaml:38]() because:

1. The regenerated files are deterministic transformations of the source data
2. Manual edits to generated files should be discarded in favor of the canonical source
3. The workflow commits are always additive (they don't delete user contributions)
4. Race conditions between workflows are prevented by the path-based trigger filters

## Circular Dependency Prevention

A potential issue with bidirectional synchronization is infinite loop triggers: modifying README.md triggers YAML generation, which could then trigger README regeneration, and so on.

### Loop Prevention Mechanism

```mermaid
graph TB
    YAML_CHANGE["YAML file modified"] --> YAML_WF["YAML→README workflow"]
    YAML_WF --> README_UPDATED["README.md updated"]
    
    README_CHANGE["README.md modified"] --> README_WF["README→YAML workflow"]
    README_WF --> YAML_UPDATED["YAML files updated"]
    
    README_UPDATED -.->|"Could trigger"| README_WF
    YAML_UPDATED -.->|"Could trigger"| YAML_WF
    
    LOOP_BREAK["Loop Prevention:<br/>Workflows commit changes<br/>but do not trigger themselves<br/>because GitHub Actions<br/>ignores events from GITHUB_TOKEN"]
    
    README_UPDATED -.-> LOOP_BREAK
    YAML_UPDATED -.-> LOOP_BREAK
```

**Prevention Strategy:**

The system avoids infinite loops because GitHub Actions has a built-in safeguard: events triggered by actions using the default `GITHUB_TOKEN` do not trigger new workflow runs. This is documented in GitHub's workflow documentation.

When a workflow commits and pushes changes using `secrets.GITHUB_TOKEN` [.github/workflows/merge_created_new_yaml.yaml:37](), those commits do **not** trigger subsequent `on: push` events. This breaks the potential loop automatically.

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:37](), [.github/workflows/push_to_yaml.yaml:34]()

## Synchronization Guarantees

The automation system provides the following consistency guarantees:

| Guarantee | Implementation | Limitations |
|-----------|---------------|-------------|
| **Eventually Consistent** | All merges/pushes trigger regeneration | Temporary inconsistency during workflow execution (~30-60 seconds) |
| **Deterministic Output** | Scripts use consistent sorting and formatting | N/A |
| **Idempotent Operations** | Re-running scripts on same input produces identical output | N/A |
| **No Data Loss** | Source format is never deleted, only regenerated | Manual edits to generated files are discarded |
| **Single Source of Truth** | Either README or YAML can be modified; both become consistent | Contributors must choose one format to edit |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:1-36](), [.github/workflows/direct_merge_to_readme.yaml:1-39]()

## Complete Workflow Comparison

### Structural Comparison

```mermaid
graph TB
    subgraph "YAML→README Path"
        YAML_PR["merge_created_new_yaml.yaml"]
        YAML_PUSH["push_to_yaml.yaml"]
        
        YAML_PR --> BUILD1["build_readme.py"]
        YAML_PUSH --> BUILD2["build_readme.py"]
    end
    
    subgraph "README→YAML Path"
        README_PR["direct_merge_to_readme.yaml"]
        README_PUSH["push_to_readme.yaml"]
        
        README_PR --> SORT1["sort.py"]
        README_PUSH --> SORT2["sort.py"]
        SORT1 --> CREATE1["create_yamls.py"]
        SORT2 --> CREATE2["create_yamls.py"]
    end
    
    BUILD1 -.->|"Identical script"| BUILD2
    SORT1 -.->|"Identical script"| SORT2
    CREATE1 -.->|"Identical script"| CREATE2
```

### Key Differences Between Workflows

| Aspect | PR Merge Workflows | Direct Push Workflows |
|--------|-------------------|----------------------|
| **Trigger Type** | `pull_request: types: [closed]` | `push` |
| **Conditional Execution** | `if: github.event.pull_request.merged == true` | None (always runs) |
| **Commit Message** | "...from the PR merge" | "...from the direct push" |
| **Use Case** | External contributors | Maintainers with write access |
| **Frequency** | More common | Less common |

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:3-12](), [.github/workflows/push_to_yaml.yaml:3-8](), [.github/workflows/direct_merge_to_readme.yaml:3-12](), [.github/workflows/push_to_readme.yaml:3-8]()

## Error Handling and Edge Cases

The workflows have minimal explicit error handling but rely on GitHub Actions' default behaviors:

1. **Script Failures**: If `build_readme.py`, `sort.py`, or `create_yamls.py` exit with non-zero status, the workflow fails and no commit is made
2. **Merge Conflicts**: The `force: true` push overwrites conflicts, prioritizing the automated output
3. **Missing Dependencies**: If `pip install pyyaml` fails, the workflow terminates before executing scripts
4. **Empty Changes**: Git commit fails if there are no changes to stage, which terminates the workflow (this is expected behavior when scripts produce no modifications)

No explicit error recovery or notification mechanisms are implemented beyond GitHub's standard workflow failure notifications.

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:21-35]()

---

# Page: YAML to README Workflows

# YAML to README Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/merge_created_new_yaml.yaml](.github/workflows/merge_created_new_yaml.yaml)
- [.github/workflows/push_to_yaml.yaml](.github/workflows/push_to_yaml.yaml)

</details>



## Purpose and Scope

This page documents the GitHub Actions workflows that automatically regenerate `README.md` when YAML submission files are created or modified. These workflows form one half of the bidirectional synchronization system that keeps the repository's dual data formats in sync.

For the reverse synchronization direction (README.md changes triggering YAML generation), see [README to YAML Workflows](#3.2). For implementation details of the `build_readme.py` script executed by these workflows, see [Python Build Scripts](#3.3).

## Overview

The repository implements two distinct GitHub Actions workflows that monitor YAML file changes and trigger README regeneration:

| Workflow File | Trigger Event | Use Case |
|--------------|---------------|----------|
| `push_to_yaml.yaml` | Direct push to `submissions/**.yaml` | Handles direct commits to YAML files (e.g., maintainer edits, batch updates) |
| `merge_created_new_yaml.yaml` | Pull request with YAML changes merged | Handles contributor submissions via pull requests |

Both workflows execute identical build logic but respond to different Git events, ensuring README.md remains synchronized regardless of how YAML files are modified.

**Sources:** [.github/workflows/push_to_yaml.yaml:1-33](), [.github/workflows/merge_created_new_yaml.yaml:1-36]()

## Workflow Architecture

```mermaid
flowchart TD
    subgraph "Event Sources"
        E1["Direct Push<br/>to submissions/*.yaml"]
        E2["PR Merged<br/>with YAML changes"]
    end
    
    subgraph "Workflow Triggers"
        T1["push_to_yaml.yaml<br/>on: push"]
        T2["merge_created_new_yaml.yaml<br/>on: pull_request closed"]
    end
    
    subgraph "Execution Environment"
        R["ubuntu-latest runner"]
        P["Python 3.9 setup"]
        D["pip install pyyaml"]
    end
    
    subgraph "Build Process"
        B["python build_readme.py"]
        O["README.md regenerated"]
    end
    
    subgraph "Commit & Push"
        C["git commit -m 'message'"]
        PS["ad-m/github-push-action"]
        U["Repository updated"]
    end
    
    E1 --> T1
    E2 --> T2
    
    T1 --> R
    T2 --> R
    
    R --> P
    P --> D
    D --> B
    B --> O
    O --> C
    C --> PS
    PS --> U
```

**Sources:** [.github/workflows/push_to_yaml.yaml:3-32](), [.github/workflows/merge_created_new_yaml.yaml:3-35]()

## Workflow 1: Push to YAML

### Trigger Configuration

The `push_to_yaml.yaml` workflow activates on any direct push event that modifies files matching the pattern `submissions/**.yaml`.

[.github/workflows/push_to_yaml.yaml:3-6]()

```yaml
on:
  push:
    paths:
      - "submissions/**.yaml"
```

This path filter ensures the workflow only executes when YAML submission files are modified, preventing unnecessary runs when other repository files change (e.g., documentation, workflows, website configuration).

### Job Definition: build_readme

The workflow defines a single job named `build_readme` that executes on the GitHub-hosted `ubuntu-latest` runner:

[.github/workflows/push_to_yaml.yaml:9-10]()

**Sources:** [.github/workflows/push_to_yaml.yaml:1-10]()

## Workflow 2: Merge Created New YAML

### Trigger Configuration

The `merge_created_new_yaml.yaml` workflow uses a more specific trigger targeting pull request merge events:

[.github/workflows/merge_created_new_yaml.yaml:3-8]()

```yaml
on:
  pull_request:
    paths:
      - "submissions/**.yaml"
    types:
      - closed
```

The workflow monitors `pull_request` events of type `closed` affecting YAML files. An additional conditional check ensures execution only when the PR was actually merged (not merely closed without merging):

[.github/workflows/merge_created_new_yaml.yaml:11-12]()

```yaml
if_merged:
  if: github.event.pull_request.merged == true
```

This prevents the workflow from running when contributors close PRs without merging, avoiding unnecessary build cycles.

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:1-12]()

## Execution Steps

Both workflows execute identical steps after their respective triggers fire. The following table maps each step to its purpose and implementation:

| Step Name | Action/Command | Purpose |
|-----------|---------------|---------|
| `checkout repo content` | `actions/checkout@v3` | Clones repository to runner |
| `setup python` | `actions/setup-python@v4` | Installs Python 3.9 runtime |
| `install dependencies` | `pip install pyyaml` | Installs YAML parsing library |
| `execute py script - build README` | `python build_readme.py` | Regenerates README from YAML files |
| `Commit files` | `git config`, `git add`, `git commit` | Stages regenerated README |
| `Push changes` | `ad-m/github-push-action@master` | Pushes commit to repository |

### Step-by-Step Execution Flow

```mermaid
sequenceDiagram
    participant GH as GitHub Event System
    participant R as ubuntu-latest Runner
    participant GR as Git Repository
    participant PY as Python 3.9
    participant BR as build_readme.py
    
    GH->>R: Trigger workflow
    R->>GR: actions/checkout@v3
    GR-->>R: Clone repository content
    
    R->>PY: actions/setup-python@v4
    PY-->>R: Python 3.9 installed
    
    R->>PY: pip install pyyaml
    PY-->>R: pyyaml library available
    
    R->>BR: python build_readme.py
    BR->>BR: Read submissions/*.yaml
    BR->>BR: Parse YAML data
    BR->>BR: Sort by category and name
    BR->>BR: Generate markdown table
    BR->>GR: Write README.md
    
    R->>GR: git config user.name
    R->>GR: git add --all
    R->>GR: git commit -m "message"
    
    R->>GH: ad-m/github-push-action
    GH->>GR: Push commit with force flag
```

**Sources:** [.github/workflows/push_to_yaml.yaml:12-32](), [.github/workflows/merge_created_new_yaml.yaml:14-35]()

### Environment Setup (Steps 1-3)

The first three steps prepare the execution environment:

[.github/workflows/push_to_yaml.yaml:12-19]()

1. **Repository checkout**: Uses `actions/checkout@v3` to clone the repository content, providing access to YAML files and the build script
2. **Python installation**: Uses `actions/setup-python@v4` to install Python 3.9, matching the minimum version required by the build script
3. **Dependency installation**: Executes `pip install pyyaml` to provide YAML parsing capabilities

### Build Execution (Step 4)

The core build step invokes the Python script that performs the actual README generation:

[.github/workflows/push_to_yaml.yaml:20-22]()

The `build_readme.py` script (detailed in [Python Build Scripts](#3.3)) reads all YAML files in `submissions/`, parses their structured data, sorts entries by category and company name, and outputs a formatted markdown table to `README.md`.

### Commit and Push (Steps 5-6)

The final steps persist the regenerated README back to the repository:

[.github/workflows/push_to_yaml.yaml:23-32]()

The commit step configures Git with the triggering actor's username (`${{ github.actor }}`), stages all changes, and creates a commit with a descriptive message. The push step uses the `ad-m/github-push-action` action with the `force: true` flag to ensure the commit is pushed even if the workflow's runner is behind the remote branch.

**Sources:** [.github/workflows/push_to_yaml.yaml:12-32](), [.github/workflows/merge_created_new_yaml.yaml:14-35]()

## Workflow Comparison

While the two workflows share identical execution logic, their trigger mechanisms serve distinct contribution patterns:

```mermaid
flowchart LR
    subgraph "Contribution Patterns"
        CP1["Maintainer Direct Edit<br/>(push to main)"]
        CP2["Contributor PR<br/>(fork → PR → merge)"]
        CP3["Batch Updates<br/>(script-generated)"]
    end
    
    subgraph "Workflows"
        W1["push_to_yaml.yaml"]
        W2["merge_created_new_yaml.yaml"]
    end
    
    subgraph "Build Script"
        BS["build_readme.py"]
    end
    
    subgraph "Output"
        OUT["README.md updated"]
    end
    
    CP1 --> W1
    CP2 --> W2
    CP3 --> W1
    
    W1 --> BS
    W2 --> BS
    BS --> OUT
```

### Key Differences

| Aspect | push_to_yaml.yaml | merge_created_new_yaml.yaml |
|--------|-------------------|---------------------------|
| **Trigger Event** | `on: push` | `on: pull_request` (type: `closed`) |
| **Conditional** | None (always runs on YAML push) | `if: github.event.pull_request.merged == true` |
| **Commit Message** | "Rebuild README after adding new YAML" | "Rebuild README after merging PR with a new YAML" |
| **Use Case** | Direct repository access (maintainers) | Standard contribution flow (external contributors) |
| **Execution Context** | Main branch (or any pushed branch) | Post-merge on target branch |

**Sources:** [.github/workflows/push_to_yaml.yaml:1-33](), [.github/workflows/merge_created_new_yaml.yaml:1-36]()

## Integration with Build Process

Both workflows delegate README generation to `build_readme.py`, which implements the transformation logic from YAML to Markdown. The script's responsibilities include:

- **Discovery**: Scanning `submissions/` directory for all `.yaml` files
- **Parsing**: Using `pyyaml` to deserialize YAML data into Python dictionaries
- **Validation**: Ensuring required fields exist (company_name, description, category, etc.)
- **Sorting**: Ordering entries by category, then alphabetically by company name
- **Formatting**: Generating markdown table rows with shields.io badge links
- **Writing**: Overwriting `README.md` with the new content

The build script maintains consistency by using deterministic sorting and formatting rules, ensuring that identical YAML input always produces identical README output.

```mermaid
graph TD
    subgraph "Input Layer"
        Y1["submissions/zitadel.yaml"]
        Y2["submissions/supabase.yaml"]
        YN["submissions/ghost.yaml"]
        YDIR["submissions/ directory"]
    end
    
    subgraph "Build Script"
        BR["build_readme.py"]
        PARSE["YAML parsing<br/>(pyyaml)"]
        SORT["Sort by category<br/>then company_name"]
        FMT["Format markdown<br/>table rows"]
    end
    
    subgraph "Output Layer"
        RM["README.md"]
        TABLE["Markdown table<br/>with badges"]
    end
    
    Y1 --> YDIR
    Y2 --> YDIR
    YN --> YDIR
    YDIR --> BR
    BR --> PARSE
    PARSE --> SORT
    SORT --> FMT
    FMT --> RM
    RM --> TABLE
```

For detailed implementation of `build_readme.py`, including field mappings and error handling, see [Python Build Scripts](#3.3).

**Sources:** [.github/workflows/push_to_yaml.yaml:20-22](), [.github/workflows/merge_created_new_yaml.yaml:23-25]()

## Authentication and Permissions

Both workflows use the `${{ secrets.GITHUB_TOKEN }}` automatic token for repository operations:

[.github/workflows/push_to_yaml.yaml:31]()

```yaml
github_token: ${{ secrets.GITHUB_TOKEN }}
```

This token is automatically provided by GitHub Actions and has write permissions to the repository, enabling the workflow to:

- Push commits back to the repository
- Update the README.md file on the same branch that triggered the workflow
- Bypass branch protection rules when necessary (via `force: true`)

The use of `github.actor` for Git commit attribution ensures the commit appears as authored by the user who triggered the workflow (either by pushing YAML files or by merging a PR).

[.github/workflows/push_to_yaml.yaml:25]()

**Sources:** [.github/workflows/push_to_yaml.yaml:25-32](), [.github/workflows/merge_created_new_yaml.yaml:27-35]()

## Failure Handling

Neither workflow implements explicit error handling or notification steps. If any step fails (e.g., Python script error, commit conflict), the workflow execution terminates and GitHub displays the failure status in the Actions tab. Common failure scenarios include:

- **YAML syntax errors**: `build_readme.py` will fail during parsing if submitted YAML is malformed
- **Missing required fields**: Script validation fails if YAML files omit mandatory fields
- **Git conflicts**: Push step fails if concurrent modifications occur (mitigated by `force: true`)
- **Permission errors**: Workflow fails if repository token lacks write permissions

Workflow failures are visible in the repository's Actions tab and can trigger notifications if configured in repository settings.

**Sources:** [.github/workflows/push_to_yaml.yaml:1-33](), [.github/workflows/merge_created_new_yaml.yaml:1-36]()

---

# Page: README to YAML Workflows

# README to YAML Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/direct_merge_to_readme.yaml](.github/workflows/direct_merge_to_readme.yaml)
- [.github/workflows/push_to_readme.yaml](.github/workflows/push_to_readme.yaml)

</details>



## Purpose and Scope

This document describes the GitHub Actions workflows that automatically generate and update YAML submission files when changes are made to `README.md`. These workflows enable the "README-first" contribution path by detecting modifications to the main README file and extracting entries into structured YAML format in the `submissions/` directory.

This page covers the automation that converts README.md → YAML files. For the reverse direction (YAML → README), see [YAML to README Workflows](#3.1). For implementation details of the Python scripts these workflows invoke, see [Python Build Scripts](#3.3).

---

## Workflow Overview

The repository implements two separate workflows to handle different README modification scenarios:

| Workflow File | Trigger Event | Use Case |
|--------------|---------------|----------|
| `direct_merge_to_readme.yaml` | Pull request merged | Contributor edits README via PR |
| `push_to_readme.yaml` | Direct push to main | Maintainer edits README directly |

Both workflows execute identical processing logic but differ only in their trigger conditions. This dual-workflow design ensures README changes are always synchronized to YAML format regardless of how they enter the repository.

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:1-39](), [.github/workflows/push_to_readme.yaml:1-36]()

---

## Workflow Trigger Conditions

### Pull Request Merge Trigger

The `direct_merge_to_readme.yaml` workflow activates when a pull request modifying `README.md` is merged:

```yaml
on:
  pull_request:
    paths:
      - "README.md"
    types:
      - closed
```

The workflow includes a conditional check to ensure it only runs on successful merges:

```yaml
if: github.event.pull_request.merged == true
```

This prevents execution when PRs are closed without merging.

### Direct Push Trigger

The `push_to_readme.yaml` workflow activates on any push event that modifies `README.md`:

```yaml
on:
  push:
    paths:
      - "README.md"
```

This workflow has no merge condition since direct pushes to `main` are already authorized commits.

```mermaid
graph TB
    subgraph "README Modification Events"
        PR["Pull Request<br/>modifies README.md"]
        PUSH["Direct Push<br/>modifies README.md"]
    end
    
    subgraph "Workflow Selection"
        PR --> CLOSED["PR closed event"]
        CLOSED --> MERGED{"merged == true?"}
        MERGED -->|Yes| WF1["direct_merge_to_readme.yaml<br/>Job: if_merged"]
        MERGED -->|No| SKIP1["Skip execution"]
        
        PUSH --> WF2["push_to_readme.yaml<br/>Job: create_yamls"]
    end
    
    subgraph "Execution Path"
        WF1 --> PROCESS["Identical Processing Steps"]
        WF2 --> PROCESS
    end
    
    PROCESS --> SORT["1. sort.py"]
    SORT --> CREATE["2. create_yamls.py"]
    CREATE --> COMMIT["3. Git commit + push"]
```

**Diagram: README Modification Event Routing**

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:3-12](), [.github/workflows/push_to_readme.yaml:3-7]()

---

## Workflow Execution Steps

Both workflows execute a six-step process to transform README content into YAML files:

### Step 1: Repository Checkout

```yaml
- name: checkout repo content
  uses: actions/checkout@v3
```

Clones the repository to the GitHub Actions runner environment, providing access to `README.md` and Python scripts.

### Step 2: Python Environment Setup

```yaml
- name: setup python
  uses: actions/setup-python@v4
  with:
    python-version: "3.9"
```

Installs Python 3.9, the runtime required for `sort.py` and `create_yamls.py`.

### Step 3: Dependency Installation

```yaml
- name: install dependencies
  run: pip install pyyaml
```

Installs the `pyyaml` library required for YAML file generation.

### Step 4: README Sorting

```yaml
- name: sort readme
  run: |
    python sort.py
```

Executes `sort.py` to alphabetically sort entries within each category in `README.md`. This ensures consistent ordering before extraction.

### Step 5: YAML File Generation

```yaml
- name: execute py script - create YAMLs
  run: |
    python create_yamls.py
```

Executes `create_yamls.py` to parse the sorted README and generate individual `.yaml` files in `submissions/` for each entry.

### Step 6: Commit and Push Changes

```yaml
- name: Commit files
  run: |
    git config --local user.name ${{ github.actor }}
    git add --all
    git commit -m "Generating new YAMLs from the [PR merge|direct push to README]"

- name: Push changes
  uses: ad-m/github-push-action@master
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    force: true
```

Commits the generated YAML files and pushes them back to the repository. The commit author is set to the user who triggered the workflow (`github.actor`).

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions Runner
    participant Repo as Repository
    participant Sort as sort.py
    participant Create as create_yamls.py
    participant Git as Git

    GHA->>Repo: checkout@v3
    activate GHA
    GHA->>GHA: setup-python@v4 (Python 3.9)
    GHA->>GHA: pip install pyyaml
    
    GHA->>Sort: Execute
    activate Sort
    Sort->>Repo: Read README.md
    Sort->>Sort: Parse entries by category
    Sort->>Sort: Sort alphabetically
    Sort->>Repo: Write sorted README.md
    deactivate Sort
    
    GHA->>Create: Execute
    activate Create
    Create->>Repo: Read sorted README.md
    Create->>Create: Extract each entry
    Create->>Create: Generate YAML structure
    Create->>Repo: Write submissions/*.yaml
    deactivate Create
    
    GHA->>Git: git config user.name
    GHA->>Git: git add --all
    GHA->>Git: git commit
    GHA->>Repo: Push changes (force)
    deactivate GHA
```

**Diagram: Workflow Execution Sequence**

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:14-38](), [.github/workflows/push_to_readme.yaml:11-35]()

---

## Python Script Integration

### Script Execution Order

The workflows invoke Python scripts in a specific sequence:

1. **`sort.py`** - Normalizes entry order within categories
2. **`create_yamls.py`** - Extracts entries into individual YAML files

This two-stage process ensures that:
- README entries are consistently ordered before extraction
- YAML files reflect the canonical sorted state
- Subsequent README-to-YAML conversions produce identical output for unchanged entries

### Script Inputs and Outputs

| Script | Input | Output | Purpose |
|--------|-------|--------|---------|
| `sort.py` | `README.md` | `README.md` (modified) | Sort entries alphabetically within each category section |
| `create_yamls.py` | `README.md` (sorted) | `submissions/*.yaml` | Parse README table rows and generate structured YAML files |

The scripts read and write files in the repository root, relying on the GitHub Actions runner's working directory context.

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:23-28](), [.github/workflows/push_to_readme.yaml:20-25]()

---

## Workflow Outputs and Effects

### File System Changes

When a workflow completes successfully, the following changes are committed to the repository:

1. **Sorted README.md** - Entries reordered alphabetically within categories
2. **New/Updated YAML files** - Files created or updated in `submissions/` directory matching README entries
3. **Potentially deleted YAML files** - If an entry is removed from README, the corresponding YAML may be removed (depending on `create_yamls.py` logic)

### Commit Metadata

The automated commits use distinguishable commit messages:

- **PR merge trigger**: `"Generating new YAMLs from the PR merge"`
- **Direct push trigger**: `"Generating new YAMLs from the direct push to README"`

These messages allow tracking which contribution path generated the YAML updates.

### Git Author Attribution

The workflow sets the commit author to `github.actor`, which resolves to:
- The PR author (for merged pull requests)
- The user who pushed directly (for direct pushes)

This preserves contribution attribution in the Git history.

```mermaid
graph LR
    subgraph "Input State"
        README_OLD["README.md<br/>(unsorted)"]
        YAML_OLD["submissions/<br/>(potentially outdated)"]
    end
    
    subgraph "Workflow Processing"
        README_OLD --> SORT_STEP["sort.py execution"]
        SORT_STEP --> README_SORTED["README.md<br/>(sorted)"]
        README_SORTED --> CREATE_STEP["create_yamls.py execution"]
        YAML_OLD -.->|may be deleted| CREATE_STEP
    end
    
    subgraph "Output State"
        CREATE_STEP --> README_FINAL["README.md<br/>(sorted, committed)"]
        CREATE_STEP --> YAML_NEW["submissions/*.yaml<br/>(synchronized, committed)"]
    end
    
    subgraph "Repository Changes"
        README_FINAL --> COMMIT["Git Commit<br/>Author: github.actor<br/>Message: Generating new YAMLs..."]
        YAML_NEW --> COMMIT
        COMMIT --> PUSH["Force push to repository"]
    end
```

**Diagram: Workflow File System Transformations**

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:29-38](), [.github/workflows/push_to_readme.yaml:26-35]()

---

## Workflow Comparison

### Key Differences

| Aspect | `direct_merge_to_readme.yaml` | `push_to_readme.yaml` |
|--------|-------------------------------|----------------------|
| **Trigger** | `pull_request` event with `closed` type | `push` event |
| **Path filter** | `paths: - "README.md"` | `paths: - "README.md"` |
| **Condition** | `if: github.event.pull_request.merged == true` | None (always runs on push) |
| **Job name** | `if_merged` | `create_yamls` |
| **Commit message** | "...from the PR merge" | "...from the direct push to README" |
| **Typical user** | External contributors via PR | Repository maintainers |

### Identical Elements

Both workflows share:
- Same Python version (3.9)
- Same dependencies (`pyyaml`)
- Identical script execution sequence (`sort.py` → `create_yamls.py`)
- Same commit and push mechanism
- Force push to repository

This design ensures consistent YAML generation regardless of contribution method.

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:1-39](), [.github/workflows/push_to_readme.yaml:1-36]()

---

## Integration with Automation System

These README-to-YAML workflows form one half of the bidirectional synchronization system. They complement the YAML-to-README workflows documented in [YAML to README Workflows](#3.1).

### Synchronization Loop Prevention

The workflows use path filters (`paths: - "README.md"`) to ensure they only trigger on README changes, not YAML changes. This prevents infinite loops:

1. README edit triggers README→YAML workflow
2. Workflow commits new YAML files
3. YAML commit triggers YAML→README workflow
4. Workflow commits updated README
5. **Loop prevented**: README commit does NOT trigger README→YAML again because the workflow only activates on push events that modify README, and the YAML→README workflow's commit only modifies README (the path filter is satisfied), but GitHub Actions has built-in protection against workflows triggering themselves

Actually, looking more carefully, there could be a potential loop issue. Let me reconsider:

When the README→YAML workflow commits changes:
- It commits both the sorted README.md AND the new YAML files
- This commit includes README.md changes
- This could trigger the README→YAML workflow again...

However, GitHub Actions has a built-in safety mechanism: workflows triggered by `GITHUB_TOKEN` do not trigger new workflow runs. The `github_push_action` uses `secrets.GITHUB_TOKEN`, so the commits it creates will not trigger other workflows.

### Data Flow Context

```mermaid
graph TB
    subgraph "Contributor Actions"
        EDIT_README["Edit README.md<br/>via PR or direct push"]
        EDIT_YAML["Create/edit YAML<br/>in submissions/"]
    end
    
    subgraph "README to YAML Path (This Page)"
        EDIT_README --> README_WF["direct_merge_to_readme.yaml<br/>OR<br/>push_to_readme.yaml"]
        README_WF --> SORT_PY["sort.py"]
        SORT_PY --> CREATE_PY["create_yamls.py"]
        CREATE_PY --> YAML_FILES["submissions/*.yaml<br/>(generated)"]
    end
    
    subgraph "YAML to README Path (Page 3.1)"
        EDIT_YAML --> YAML_WF["merge_created_new_yaml.yaml<br/>OR<br/>push_to_yaml.yaml"]
        YAML_WF --> BUILD_PY["build_readme.py"]
        BUILD_PY --> README_FILE["README.md<br/>(regenerated)"]
    end
    
    subgraph "Synchronization Protection"
        YAML_FILES -.->|uses GITHUB_TOKEN| NO_TRIGGER["Does NOT trigger<br/>YAML→README workflows"]
        README_FILE -.->|uses GITHUB_TOKEN| NO_TRIGGER2["Does NOT trigger<br/>README→YAML workflows"]
    end
    
    YAML_FILES -.->|data consistency| README_FILE
    README_FILE -.->|data consistency| YAML_FILES
```

**Diagram: README-to-YAML Workflows in Bidirectional Sync System**

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:35-38](), [.github/workflows/push_to_readme.yaml:32-35]()

---

## Error Handling and Edge Cases

### Workflow Failures

Both workflows lack explicit error handling in their YAML definitions. Failures in any step will cause the entire workflow to fail:

- **Python script errors**: If `sort.py` or `create_yamls.py` raise exceptions, the workflow terminates
- **Git commit failures**: If there are no changes to commit, the `git commit` command fails
- **Push conflicts**: The `force: true` parameter ensures pushes succeed even with conflicts

### Empty Commits

If a workflow runs but `sort.py` and `create_yamls.py` produce no file changes, the `git commit` step will fail with "nothing to commit". This is expected behavior when:
- README was already sorted
- YAML files already match README content

The workflow will show as failed, but no data inconsistency occurs.

### Concurrent Executions

If multiple README edits occur simultaneously (e.g., two PRs merged in quick succession), GitHub Actions queues workflow runs. The `force: true` push parameter means the second execution overwrites the first, which is acceptable since both are processing the same source of truth (README.md at HEAD).

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:29-38](), [.github/workflows/push_to_readme.yaml:26-35]()

---

## Relationship to Contribution Methods

These workflows support the "Direct README Edit Method" described in [Direct README Edit Method](#4.3). Contributors who edit README.md directly benefit from automatic YAML file generation without needing to understand the YAML schema or create files manually.

The workflows enable this contribution flow:

1. Contributor edits README.md via GitHub web interface
2. Contributor submits pull request
3. Maintainer reviews and merges PR
4. `direct_merge_to_readme.yaml` automatically generates corresponding YAML files
5. Repository remains synchronized without manual intervention

This reduces friction for contributors unfamiliar with YAML or the repository structure.

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:1-39]()

---

# Page: Python Build Scripts

# Python Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/direct_merge_to_readme.yaml](.github/workflows/direct_merge_to_readme.yaml)
- [.github/workflows/merge_created_new_yaml.yaml](.github/workflows/merge_created_new_yaml.yaml)
- [.github/workflows/push_to_yaml.yaml](.github/workflows/push_to_yaml.yaml)
- [.gitignore](.gitignore)
- [count.py](count.py)

</details>



## Purpose and Scope

This document details the implementation of the three core Python scripts that power the bidirectional synchronization system between README.md and YAML files: `build_readme.py`, `sort.py`, and `create_yamls.py`. These scripts handle all data transformation logic, converting between human-readable markdown tables and machine-readable YAML structures.

For information about the GitHub Actions workflows that trigger these scripts, see [YAML to README Workflows](#3.1) and [README to YAML Workflows](#3.2). For details about the data structures themselves, see [README.md Table Format](#2.1) and [YAML Submission Schema](#2.2).

---

## Script Architecture Overview

The synchronization system relies on three specialized Python scripts, each handling a distinct transformation operation:

```mermaid
graph LR
    subgraph "YAML-First Path"
        YAML_FILES["submissions/*.yaml"]
        BUILD["build_readme.py"]
        README_OUT["README.md<br/>(generated)"]
        
        YAML_FILES -->|"Read all YAML files"| BUILD
        BUILD -->|"Generate markdown table"| README_OUT
    end
    
    subgraph "README-First Path"
        README_IN["README.md<br/>(edited)"]
        SORT["sort.py"]
        README_SORTED["README.md<br/>(sorted)"]
        CREATE["create_yamls.py"]
        YAML_OUT["submissions/*.yaml<br/>(generated)"]
        
        README_IN -->|"Parse & alphabetize"| SORT
        SORT -->|"Write sorted table"| README_SORTED
        README_SORTED -->|"Extract entries"| CREATE
        CREATE -->|"Generate individual files"| YAML_OUT
    end
    
    subgraph "Dependencies"
        PYYAML["pyyaml library"]
        PYTHON["Python 3.9"]
    end
    
    BUILD -.->|"Requires"| PYYAML
    CREATE -.->|"Requires"| PYYAML
    SORT -.->|"Runs on"| PYTHON
    BUILD -.->|"Runs on"| PYTHON
    CREATE -.->|"Runs on"| PYTHON
```

**Sources:** [.github/workflows/push_to_yaml.yaml](), [.github/workflows/direct_merge_to_readme.yaml](), [.github/workflows/merge_created_new_yaml.yaml]()

---

## build_readme.py

### Purpose

`build_readme.py` regenerates the entire README.md file from YAML source files located in the `submissions/` directory. This script is the authoritative YAML-to-markdown transformer.

### Execution Context

This script is invoked by two GitHub Actions workflows:

| Workflow File | Trigger Event | Line Reference |
|--------------|---------------|----------------|
| `merge_created_new_yaml.yaml` | Pull request with YAML changes merged | [.github/workflows/merge_created_new_yaml.yaml:24-25]() |
| `push_to_yaml.yaml` | Direct push to `submissions/**.yaml` | [.github/workflows/push_to_yaml.yaml:20-22]() |

Both workflows follow the same execution pattern:
1. Checkout repository content
2. Setup Python 3.9 environment
3. Install `pyyaml` dependency
4. Execute `python build_readme.py`
5. Commit and push the regenerated README.md

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:14-35](), [.github/workflows/push_to_yaml.yaml:12-32]()

### Transformation Logic

The script performs the following transformation sequence:

```mermaid
graph TD
    START["Script Start"]
    
    SCAN["Scan submissions/ directory<br/>for *.yaml files"]
    
    PARSE["Parse each YAML file<br/>using pyyaml"]
    
    EXTRACT["Extract fields:<br/>- company_name<br/>- description<br/>- category<br/>- link<br/>- gh_link<br/>- alts_names<br/>- alts_links"]
    
    GROUP["Group entries<br/>by category"]
    
    SORT_CAT["Sort categories<br/>alphabetically"]
    
    SORT_COMP["Sort companies within<br/>each category alphabetically"]
    
    BUILD_HEADER["Build README header<br/>and introduction"]
    
    BUILD_TABLE["Build markdown table:<br/>|Category|Company|Description|GitHub Stars|Alternative to|"]
    
    FORMAT_ROWS["Format each entry:<br/>- Category name (first in group only)<br/>- Company name + link<br/>- Description<br/>- GitHub stars badge<br/>- Alternative names + links"]
    
    WRITE["Write complete<br/>README.md file"]
    
    END["Script Complete"]
    
    START --> SCAN
    SCAN --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> GROUP
    GROUP --> SORT_CAT
    SORT_CAT --> SORT_COMP
    SORT_COMP --> BUILD_HEADER
    BUILD_HEADER --> BUILD_TABLE
    BUILD_TABLE --> FORMAT_ROWS
    FORMAT_ROWS --> WRITE
    WRITE --> END
```

### Key Operations

The script likely implements these operations based on the observed data structures:

**Input Processing:**
- Recursively reads all `.yaml` files from the `submissions/` directory
- Uses the `pyyaml` library to parse each file into Python dictionaries
- Validates that required fields exist (company_name, description, category, link)

**Data Aggregation:**
- Collects all parsed entries into a master list
- Groups entries by the `category` field
- Applies alphabetical sorting at two levels: categories first, then companies within each category

**Markdown Generation:**
- Constructs the README table header with five columns
- For each entry, generates a markdown table row with:
  - Category name (displayed only for the first company in each category)
  - Company name as a hyperlink using the `link` field
  - Description text from the `description` field
  - GitHub stars badge using shields.io, constructed from the `gh_link` field
  - Alternative product names as hyperlinks, combining `alts_names` and `alts_links` arrays

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:16-25](), [.github/workflows/push_to_yaml.yaml:14-22]()

---

## sort.py

### Purpose

`sort.py` alphabetizes the README.md file, ensuring consistent ordering of categories and companies. This script prepares the README for parsing by `create_yamls.py`.

### Execution Context

This script is invoked by two README-to-YAML workflows:

| Workflow File | Trigger Event | Line Reference |
|--------------|---------------|----------------|
| `direct_merge_to_readme.yaml` | Pull request with README changes merged | [.github/workflows/direct_merge_to_readme.yaml:23-25]() |
| `push_to_readme.yaml` | Direct push to README.md | (Referenced but not provided) |

The script executes before `create_yamls.py` in the transformation pipeline.

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:23-25]()

### Transformation Logic

```mermaid
graph TD
    START["Script Start"]
    
    READ["Read README.md<br/>into memory"]
    
    LOCATE["Locate table section:<br/>Find header row<br/>|Category|Company|Description|..."]
    
    EXTRACT_HEADER["Extract content<br/>before table"]
    
    EXTRACT_FOOTER["Extract content<br/>after table (if any)"]
    
    PARSE_ROWS["Parse table rows<br/>into data structures"]
    
    IDENTIFY_CAT["Identify category<br/>for each row<br/>(category column or previous row)"]
    
    SORT_CAT["Sort entries by category<br/>(alphabetical)"]
    
    SORT_COMP["Sort companies within<br/>each category<br/>(alphabetical)"]
    
    REBUILD["Rebuild markdown table<br/>with sorted entries"]
    
    WRITE["Write sorted content<br/>back to README.md"]
    
    END["Script Complete"]
    
    START --> READ
    READ --> LOCATE
    LOCATE --> EXTRACT_HEADER
    LOCATE --> EXTRACT_FOOTER
    LOCATE --> PARSE_ROWS
    PARSE_ROWS --> IDENTIFY_CAT
    IDENTIFY_CAT --> SORT_CAT
    SORT_CAT --> SORT_COMP
    SORT_COMP --> REBUILD
    REBUILD --> WRITE
    WRITE --> END
```

### Key Operations

Based on the data format described in [README.md Table Format](#2.1), the script implements:

**Table Identification:**
- Scans README.md for the table header row: `|Category|Company|Description|GitHub Stars|Alternative to|`
- Uses this as a marker to identify the start of the data table
- The table separator row `|:----|:----|:----|:----|:----|` follows immediately after

**Row Parsing:**
- Parses each markdown table row into fields
- Handles the category column, which is populated only for the first entry in each category group
- Subsequent entries in the same category have an empty category cell

**Sorting Algorithm:**
- Primary sort key: Category name (alphabetically)
- Secondary sort key: Company name (alphabetically within category)
- Maintains the grouping convention where category names appear only once per group

**Output Generation:**
- Preserves the header and footer content surrounding the table
- Rewrites the table section with alphabetically sorted entries
- Maintains markdown formatting consistency

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:23-25]()

---

## create_yamls.py

### Purpose

`create_yamls.py` generates individual YAML files in the `submissions/` directory by parsing entries from the sorted README.md table. This is the authoritative markdown-to-YAML transformer.

### Execution Context

This script executes immediately after `sort.py` in README-to-YAML workflows:

| Workflow File | Execution Order | Line Reference |
|--------------|-----------------|----------------|
| `direct_merge_to_readme.yaml` | After `sort.py` | [.github/workflows/direct_merge_to_readme.yaml:26-28]() |
| `push_to_readme.yaml` | After `sort.py` | (Referenced but not provided) |

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:26-28]()

### Transformation Logic

```mermaid
graph TD
    START["Script Start"]
    
    READ["Read sorted README.md"]
    
    FIND_TABLE["Locate table section"]
    
    PARSE_HEADER["Identify column positions:<br/>Category, Company, Description,<br/>GitHub Stars, Alternative to"]
    
    ITERATE["Iterate through<br/>table rows"]
    
    EXTRACT_COMPANY["Extract company_name<br/>from Company column"]
    
    EXTRACT_LINK["Extract link URL<br/>from Company hyperlink"]
    
    EXTRACT_DESC["Extract description text"]
    
    EXTRACT_CAT["Extract or inherit<br/>category value"]
    
    EXTRACT_GH["Extract gh_link<br/>from GitHub Stars badge URL"]
    
    PARSE_ALTS["Parse Alternative to column:<br/>Split into names and links"]
    
    BUILD_DICT["Build YAML structure:<br/>alts_links: [...]<br/>alts_names: [...]<br/>category: '...'<br/>company_name: '...'<br/>description: '...'<br/>gh_link: '...'<br/>link: '...'"]
    
    FILENAME["Generate filename:<br/>company_name.yaml"]
    
    WRITE_YAML["Write YAML file to<br/>submissions/ directory<br/>using pyyaml"]
    
    NEXT{More rows?}
    
    END["Script Complete"]
    
    START --> READ
    READ --> FIND_TABLE
    FIND_TABLE --> PARSE_HEADER
    PARSE_HEADER --> ITERATE
    ITERATE --> EXTRACT_COMPANY
    EXTRACT_COMPANY --> EXTRACT_LINK
    EXTRACT_LINK --> EXTRACT_DESC
    EXTRACT_DESC --> EXTRACT_CAT
    EXTRACT_CAT --> EXTRACT_GH
    EXTRACT_GH --> PARSE_ALTS
    PARSE_ALTS --> BUILD_DICT
    BUILD_DICT --> FILENAME
    FILENAME --> WRITE_YAML
    WRITE_YAML --> NEXT
    NEXT -->|Yes| ITERATE
    NEXT -->|No| END
```

### Key Operations

**Markdown Parsing:**
- Reads the sorted README.md file into memory
- Locates the data table section by finding the header row
- Parses each table row, extracting values from pipe-delimited cells

**Field Extraction:**

The script performs complex extraction for several fields:

| Field | Extraction Method |
|-------|-------------------|
| `company_name` | Plain text from Company column |
| `link` | URL from `[company_name](url)` markdown link |
| `description` | Plain text from Description column |
| `category` | Text from Category column, or inherited from previous row if empty |
| `gh_link` | URL extracted from shields.io badge markdown: `![GitHub Repo stars](https://img.shields.io/github/stars/{owner}/{repo}...)` |
| `alts_names` | Array of product names parsed from Alternative to column |
| `alts_links` | Array of URLs parsed from Alternative to column markdown links |

**Alternative Parsing Logic:**

The Alternative to column contains comma-separated links in the format:
```
[Product1](url1), [Product2](url2), [Product3](url3)
```

The script must:
1. Split by commas
2. Extract each product name from the link text
3. Extract each URL from the link target
4. Store names in `alts_names` array
5. Store URLs in `alts_links` array in corresponding order

**YAML File Generation:**
- Creates a dictionary matching the YAML schema (see [YAML Submission Schema](#2.2))
- Generates a filename by converting `company_name` to lowercase and replacing spaces with underscores or hyphens
- Uses `pyyaml` library to serialize the dictionary to YAML format
- Writes each file to `submissions/{filename}.yaml`

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:26-28]()

---

## Dependency Requirements

All three scripts share the same dependency configuration:

### Python Version

Python 3.9 is the required runtime environment, as specified in all workflow files:

```yaml
- name: setup python
  uses: actions/setup-python@v4
  with:
    python-version: "3.9"
```

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:17-20](), [.github/workflows/direct_merge_to_readme.yaml:17-20](), [.github/workflows/push_to_yaml.yaml:14-17]()

### Library Dependencies

The `pyyaml` library is the only external dependency, used for YAML serialization and deserialization:

```bash
pip install pyyaml
```

This library is installed in all workflows prior to script execution:

**Sources:** [.github/workflows/merge_created_new_yaml.yaml:21-22](), [.github/workflows/direct_merge_to_readme.yaml:21-22](), [.github/workflows/push_to_yaml.yaml:18-19]()

---

## Execution Pipeline

The scripts execute in different sequences depending on the data flow direction:

### YAML → README Pipeline

```mermaid
graph LR
    TRIGGER["GitHub Actions Trigger:<br/>- PR merged with YAML changes<br/>- Direct push to submissions/*.yaml"]
    
    SETUP["Environment Setup:<br/>1. Checkout repository<br/>2. Setup Python 3.9<br/>3. Install pyyaml"]
    
    BUILD["Execute:<br/>python build_readme.py"]
    
    COMMIT["Git Operations:<br/>1. git add --all<br/>2. git commit -m '...'<br/>3. git push"]
    
    COMPLETE["Workflow Complete:<br/>README.md updated"]
    
    TRIGGER --> SETUP
    SETUP --> BUILD
    BUILD --> COMMIT
    COMMIT --> COMPLETE
```

**Sources:** [.github/workflows/merge_created_new_yaml.yaml](), [.github/workflows/push_to_yaml.yaml]()

### README → YAML Pipeline

```mermaid
graph LR
    TRIGGER["GitHub Actions Trigger:<br/>- PR merged with README changes<br/>- Direct push to README.md"]
    
    SETUP["Environment Setup:<br/>1. Checkout repository<br/>2. Setup Python 3.9<br/>3. Install pyyaml"]
    
    SORT["Execute Step 1:<br/>python sort.py"]
    
    CREATE["Execute Step 2:<br/>python create_yamls.py"]
    
    COMMIT["Git Operations:<br/>1. git add --all<br/>2. git commit -m '...'<br/>3. git push"]
    
    COMPLETE["Workflow Complete:<br/>YAML files generated"]
    
    TRIGGER --> SETUP
    SETUP --> SORT
    SORT --> CREATE
    CREATE --> COMMIT
    COMMIT --> COMPLETE
```

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:14-38]()

---

## Git Integration

All three scripts operate within GitHub Actions workflows that handle version control operations:

### Commit Configuration

The workflows use the PR author's GitHub username for commit attribution:

```yaml
- name: Commit files
  run: |
    git config --local user.name ${{ github.actor }}
    git add --all
    git commit -m "Generating new YAMLs from the PR merge"
```

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:29-33]()

### Push Strategy

All workflows use force push to ensure the generated files overwrite any conflicts:

```yaml
- name: Push changes
  uses: ad-m/github-push-action@master
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    force: true
```

The `force: true` parameter prevents push failures when the automated commit conflicts with other changes.

**Sources:** [.github/workflows/direct_merge_to_readme.yaml:34-38](), [.github/workflows/merge_created_new_yaml.yaml:31-35](), [.github/workflows/push_to_yaml.yaml:29-32]()

---

## Supporting Utilities

### count.py

While not part of the core synchronization system, `count.py` provides a utility function for analyzing the README:

**Functionality:**
- Reads README.md from the filesystem
- Locates the table section by searching for the header row
- Counts the number of company entries by calculating rows between the header and end of file
- Returns the count as an integer

**Primary Function:**

The `count_companies_in_readme()` function implements this logic at [count.py:1-9]():
- Opens README.md in UTF-8 encoding
- Searches for the exact table header string: `|Category|Company|Description|GitHub Stars|Alternative to|\n`
- Uses `list.index()` to find the header position
- Calculates entry count as: `len(all[idx + 2: -1])`
  - `idx + 2` skips the header row and separator row
  - `-1` excludes the final newline

**Usage:**

When executed directly, the script prints the count to stdout: [count.py:13-16]()

**Sources:** [count.py:1-16]()

---

## Data Consistency Guarantees

The three-script system ensures bidirectional data consistency through these mechanisms:

### Idempotency

Both transformation directions are idempotent:
- Running `build_readme.py` multiple times on the same YAML files produces identical README.md output
- Running `sort.py` followed by `create_yamls.py` on the same README produces identical YAML files

### Lossless Round-Trip

The YAML schema contains all information present in the README table, enabling lossless conversion:

| README Column | YAML Field(s) | Preservation |
|---------------|---------------|--------------|
| Category | `category` | Exact string match |
| Company | `company_name`, `link` | Name and URL preserved |
| Description | `description` | Exact text match |
| GitHub Stars | `gh_link` | Repository URL preserved |
| Alternative to | `alts_names`, `alts_links` | Parallel arrays maintain name-URL pairing |

### Deterministic Sorting

Both `build_readme.py` and `sort.py` apply the same alphabetical sorting rules:
1. Primary sort: Category name (A-Z)
2. Secondary sort: Company name (A-Z)

This ensures that regardless of which direction the transformation occurs, the final order is consistent.

**Sources:** [.github/workflows/direct_merge_to_readme.yaml](), [.github/workflows/merge_created_new_yaml.yaml](), [.github/workflows/push_to_yaml.yaml]()

---

# Page: Contributing to the List

# Contributing to the List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



This document provides a comprehensive guide for contributing new open-source SaaS alternatives to the repository. It covers the submission requirements, available contribution methods, and the automated processes that maintain data consistency after your contribution is merged.

For detailed information on specific topics:
- Inclusion requirements and eligibility criteria: see [Inclusion Criteria](#4.1)
- Step-by-step YAML file submission: see [YAML Submission Method](#4.2)
- Direct README.md editing via GitHub: see [Direct README Edit Method](#4.3)
- Command-line submission helper: see [Using add_company.py CLI](#4.4)

For information about the automated synchronization that occurs after merge: see [Automation & Synchronization System](#3)

---

## Contribution Workflow Overview

The repository accepts contributions through three distinct entry points, all of which ultimately update both the `README.md` file and the corresponding YAML files in the `submissions/` directory through automated workflows.

```mermaid
stateDiagram-v2
    [*] --> GatherInfo: Contributor starts
    
    GatherInfo --> ChooseMethod: Has required data
    
    note right of GatherInfo
        Required fields:
        - company_name
        - description
        - category
        - link
        - gh_link
        - alts_names
        - alts_links
    end note
    
    ChooseMethod --> YAML_Method: Create .yaml file
    ChooseMethod --> README_Method: Edit README.md
    ChooseMethod --> CLI_Method: Use add_company.py
    
    YAML_Method --> CreateFile["submissions/{company}.yaml"]
    README_Method --> EditTable["README.md table"]
    CLI_Method --> RunScript["python3 add_company.py"]
    
    CreateFile --> SubmitPR
    EditTable --> SubmitPR
    RunScript --> CommitChanges
    CommitChanges --> SubmitPR
    
    SubmitPR --> MaintainerReview
    
    MaintainerReview --> CheckCriteria{Meets criteria?}
    
    CheckCriteria --> RequestChanges: No
    CheckCriteria --> ApprovePR: Yes
    
    note left of CheckCriteria
        Validation:
        - 100+ GitHub stars
        - Founded <10 years
        - Private for-profit
        - Has SaaS competitor
    end note
    
    RequestChanges --> ChooseMethod: Revise
    
    ApprovePR --> MergePR
    
    MergePR --> YAMLChanged{YAML modified?}
    MergePR --> READMEChanged{README modified?}
    
    YAMLChanged --> TriggerYAMLWorkflow["push_to_yaml.yaml or merge_created_new_yaml.yaml"]
    READMEChanged --> TriggerREADMEWorkflow["push_to_readme.yaml or direct_merge_to_readme.yaml"]
    
    TriggerYAMLWorkflow --> RunBuildReadme["build_readme.py"]
    TriggerREADMEWorkflow --> RunSortCreate["sort.py + create_yamls.py"]
    
    RunBuildReadme --> Synchronized
    RunSortCreate --> Synchronized
    
    Synchronized --> DeployWebsite["deploy.yml"]
    DeployWebsite --> [*]: Live
```

**Contribution State Flow**

The diagram above illustrates the complete contribution lifecycle from data gathering through publication. Contributors select one of three methods, all converging on a pull request review stage where maintainers validate against the inclusion criteria defined in [README.md:8-13](). After merge, GitHub Actions workflows automatically synchronize the dual data formats and trigger website deployment.

Sources: [.github/CONTRIBUTING.md:1-45](), [README.md:8-13]()

---

## Three Contribution Methods

The repository provides three contribution methods to accommodate different workflows and skill levels. Each method produces the same result after automated processing.

### Method Comparison

| Method | Entry Point | File Modified | Requires Git | Requires Python | Auto-formatting |
|--------|-------------|---------------|--------------|-----------------|-----------------|
| **YAML Submission** | Create file in `submissions/` | New `.yaml` file | Yes | No | Via `build_readme.py` |
| **Direct README Edit** | Edit via GitHub UI | `README.md` | No (web-based) | No | Via `create_yamls.py` |
| **CLI Script** | Run `add_company.py` | `README.md` | Yes | Yes (3.x) | Via script logic |

```mermaid
graph TD
    Contributor["Contributor"]
    
    subgraph "Method 1: YAML Submission"
        YAMLCreate["Create submissions/{CompanyName}.yaml"]
        YAMLFields["Fields:\n- alts_links\n- alts_names\n- category\n- company_name\n- description\n- gh_link\n- link"]
        YAMLCommit["git add/commit/push"]
    end
    
    subgraph "Method 2: Direct README Edit"
        READMEEdit["Edit README.md via GitHub UI"]
        READMETable["Insert row in table at line ~30+"]
        READMEFormat["Format: Category | [Name](url) | Description | Stars | Alternatives"]
        READMESave["Propose changes"]
    end
    
    subgraph "Method 3: CLI Script"
        CLIRun["python3 add_company.py"]
        CLIPrompt["Interactive prompts for each field"]
        CLIInsert["Script inserts into README.md alphabetically"]
        CLICommit["git add/commit/push"]
    end
    
    Contributor --> YAMLCreate
    Contributor --> READMEEdit
    Contributor --> CLIRun
    
    YAMLCreate --> YAMLFields
    YAMLFields --> YAMLCommit
    
    READMEEdit --> READMETable
    READMETable --> READMEFormat
    READMEFormat --> READMESave
    
    CLIRun --> CLIPrompt
    CLIPrompt --> CLIInsert
    CLIInsert --> CLICommit
    
    YAMLCommit --> PR["Pull Request"]
    READMESave --> PR
    CLICommit --> PR
    
    PR --> Review["Maintainer Review"]
```

**Contribution Method Decision Tree**

Sources: [.github/CONTRIBUTING.md:15-44]()

---

## Required Data Fields

Every submission must provide seven mandatory fields, regardless of contribution method. These fields populate both the `README.md` table and the YAML schema.

### Field Specifications

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `company_name` | String | Official product/company name | `"DocuSeal"` |
| `description` | String | Brief product description | `"Digital Signing Infrastructure"` |
| `category` | String | Product category (must exist in list) | `"Digital Signature"` |
| `link` | URL | Official website | `https://docuseal.co` |
| `gh_link` | URL | Primary GitHub repository | `https://github.com/docusealco/docuseal` |
| `alts_names` | List[String] | Competitor product names | `["DocuSign"]` |
| `alts_links` | List[URL] | Competitor website URLs | `["https://www.docusign.com/"]` |

### YAML File Structure

Example from [submissions/DocuSeal.yaml:1-10]():

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: DocuSeal
description: Digital Signing Infrastructure
gh_link: https://github.com/docusealco/docuseal
link: https://docuseal.co
```

### README.md Table Format

The same data appears in the table at [README.md:30-31]() with this structure:

```
|Category|Company|Description|GitHub Stars|Alternative to|
|Digital Signature|[DocuSeal](https://docuseal.co)|Digital Signing Infrastructure|<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)|
```

### Multiple Alternatives Example

When listing multiple competitors, both lists must have matching lengths. Example from [submissions/Formbricks.yaml:1-14]():

```yaml
alts_links:
- https://www.typeform.com/
- https://forms.google.com
- https://react-hook-form.com/
alts_names:
- Typeform
- Google Forms
- React Hook Form
```

Sources: [submissions/DocuSeal.yaml:1-10](), [submissions/Formbricks.yaml:1-14](), [submissions/CASE.yaml:1-10](), [.github/CONTRIBUTING.md:6-13]()

---

## File Naming Conventions

### YAML File Naming

Files in the `submissions/` directory follow a specific naming pattern:

- **Pattern**: `{CompanyName}.yaml`
- **Rules**: 
  - Use underscores `_` for spaces in company names
  - Match capitalization to official branding
  - Extension must be `.yaml` (not `.yml`)

**Examples**:
- Single word: `DocuSeal.yaml`
- Multiple words: `Decap_CMS.yaml` [submissions/Decap_CMS.yaml:1]()
- Acronyms: `CASE.yaml` [submissions/CASE.yaml:1]()
- Special characters: `Deepfence_ThreatMapper.yaml` [submissions/Deepfence_ThreatMapper.yaml:1]()

```mermaid
graph LR
    CompanyName["company_name field value"]
    
    ReplaceSpaces["Replace spaces with underscores"]
    AddExtension["Add .yaml extension"]
    FileName["Final filename"]
    
    CompanyName -->|"'Decap CMS'"| ReplaceSpaces
    ReplaceSpaces -->|"'Decap_CMS'"| AddExtension
    AddExtension -->|"'Decap_CMS.yaml'"| FileName
    
    Examples["Examples:\n• 'DocuSeal' → DocuSeal.yaml\n• 'Decap CMS' → Decap_CMS.yaml\n• 'CASE' → CASE.yaml"]
```

**YAML Filename Generation Logic**

Sources: [submissions/DocuSeal.yaml:1](), [submissions/Decap_CMS.yaml:1](), [submissions/CASE.yaml:1](), [submissions/Deepfence_ThreatMapper.yaml:1]()

---

## Alphabetical Sorting Rules

Both the `README.md` table and YAML files are organized alphabetically, first by category, then by company name within each category.

### Sorting Algorithm

1. **Primary sort**: Category name (case-insensitive alphabetical)
2. **Secondary sort**: Company name (case-insensitive alphabetical)
3. **Special characters**: Sorted before letters
4. **Numbers**: Sorted before letters

### Category Grouping Example

From [README.md:32-48](), Auth & SSO category entries are sorted:

```
Auth & SSO|[BoxyHQ](...)
Auth & SSO|[Cerbos](...)
Auth & SSO|[FusionAuth](...)
Auth & SSO|[Hanko](...)
Auth & SSO|[Keycloak](...)
Auth & SSO|[OPAL (Permit.io)](...)
Auth & SSO|[Ory](...)
Auth & SSO|[Oso](...)
Auth & SSO|[Supertokens](...)
Auth & SSO|[Warrant](...)
Auth & SSO|[Zitadel](...)
```

### Insertion Point Determination

When submitting via README edit, contributors must find the correct insertion point manually. The `add_company.py` script automates this by:

1. Reading all existing entries
2. Sorting by category
3. Within category, sorting by company name
4. Inserting at the calculated position

The automated workflows `build_readme.py` and `sort.py` enforce this ordering after merge.

Sources: [README.md:32-48](), [.github/CONTRIBUTING.md:33]()

---

## Pull Request Guidelines

### One Startup Per PR

As stated in [.github/CONTRIBUTING.md:42]():

> **Important**: Please add one startup per pull-request.

**Rationale**: 
- Simplifies review process
- Allows independent discussion of each submission
- Prevents partial rejections
- Easier to track in git history

### Pre-Submission Checklist

Before creating a pull request:

- [ ] Verify company meets all criteria in [README.md:8-13]()
  - [ ] 100+ GitHub stars
  - [ ] Founded in last 10 years  
  - [ ] Private for-profit company
  - [ ] Open-source based product
  - [ ] Has well-known SaaS competitor
- [ ] Correct category assignment
- [ ] Alphabetical placement (if editing README)
- [ ] All seven required fields provided
- [ ] URLs are valid and accessible
- [ ] Competitor alternatives are accurate

### Using GitHub's Web Interface

For direct README edits without local git setup, GitHub provides built-in editing tools. As referenced in [.github/CONTRIBUTING.md:40]():

> See [Editing files in another user's repository](https://help.github.com/articles/editing-files-in-another-user-s-repository/), [Creating Pull Requests](https://help.github.com/articles/creating-a-pull-request/), [Using Pull Requests](https://help.github.com/articles/using-pull-requests/) for help on sending your patch.

The workflow:
1. Navigate to `README.md` on GitHub
2. Click "Edit this file" (pencil icon)
3. Make changes in browser editor
4. Scroll to "Propose changes" at bottom
5. Enter commit message describing addition
6. Click "Propose changes"
7. Review diff on next page
8. Click "Create pull request"

Sources: [.github/CONTRIBUTING.md:30-45]()

---

## Post-Merge Automation

After a pull request is merged, automated workflows ensure data consistency between `README.md` and the `submissions/*.yaml` files.

```mermaid
graph TD
    MergeEvent["PR Merged to main branch"]
    
    DetectChange{What changed?}
    
    MergeEvent --> DetectChange
    
    DetectChange -->|"submissions/*.yaml modified"| YAMLPath
    DetectChange -->|"README.md modified"| READMEPath
    
    subgraph "YAML-to-README Pipeline"
        YAMLPath["Trigger: merge_created_new_yaml.yaml or push_to_yaml.yaml"]
        YAMLRun["Run: build_readme.py"]
        YAMLRead["Read all YAML files from submissions/"]
        YAMLSort["Sort by category, then company_name"]
        YAMLGenerate["Generate markdown table"]
        YAMLWrite["Write to README.md"]
        YAMLCommit["Commit changes"]
        
        YAMLPath --> YAMLRun
        YAMLRun --> YAMLRead
        YAMLRead --> YAMLSort
        YAMLSort --> YAMLGenerate
        YAMLGenerate --> YAMLWrite
        YAMLWrite --> YAMLCommit
    end
    
    subgraph "README-to-YAML Pipeline"
        READMEPath["Trigger: direct_merge_to_readme.yaml or push_to_readme.yaml"]
        READMERun["Run: sort.py then create_yamls.py"]
        READMEParse["Parse README.md table"]
        READMEExtract["Extract entries"]
        READMECreate["Generate YAML files"]
        READMEWriteFiles["Write to submissions/"]
        READMECommit["Commit changes"]
        
        READMEPath --> READMERun
        READMERun --> READMEParse
        READMEParse --> READMEExtract
        READMEExtract --> READMECreate
        READMECreate --> READMEWriteFiles
        READMEWriteFiles --> READMECommit
    end
    
    YAMLCommit --> TriggerDeploy
    READMECommit --> TriggerDeploy
    
    TriggerDeploy["Trigger: deploy.yml"]
    BuildSite["Build Docusaurus site"]
    PublishPages["Publish to GitHub Pages"]
    
    TriggerDeploy --> BuildSite
    BuildSite --> PublishPages
```

**Post-Merge Synchronization and Deployment Flow**

This automation ensures:
- **Consistency**: Both data formats always contain identical information
- **Correctness**: Sorting rules are enforced programmatically
- **Timeliness**: Website updates within minutes of merge

See [Automation & Synchronization System](#3) for detailed workflow specifications.

Sources: [README.md:8-27](), [.github/CONTRIBUTING.md:1-45]()

---

## Common Contribution Scenarios

### Scenario 1: New Company in Existing Category

**Example**: Adding a new Digital Signature product

1. Verify category exists in [README.md:30-31]() table
2. Choose contribution method (YAML recommended)
3. Create `submissions/NewCompany.yaml` with all fields
4. Ensure `category: Digital Signature` matches existing category exactly
5. Submit PR
6. After merge: `build_readme.py` inserts into correct table position

### Scenario 2: New Company in New Category

**Example**: Adding the first "Marketing SaaS" entry

1. Create YAML file with `category: Marketing SaaS`
2. Submit PR with justification for new category
3. Maintainer reviews category appropriateness
4. After merge: New category section appears in README
5. Future submissions to this category follow standard process

Example from [submissions/Dub.yaml:1-10]():

```yaml
category: Marketing SaaS
company_name: Dub
description: Open-source Bitly Alternative with built-in analytics
```

### Scenario 3: Updating Existing Entry

**Not supported through standard contribution flow**. Entries should be accurate at submission. For corrections:

1. Open an issue describing the needed change
2. Maintainers will update the YAML file
3. Automated sync propagates to README

Sources: [submissions/Dub.yaml:1-10](), [submissions/DocuSeal.yaml:1-10]()

---

## Validation and Quality Control

### Automated Validation

GitHub Actions workflows enforce structural correctness:

- YAML syntax validation (implicit in Python `yaml.safe_load()`)
- File naming conventions checked by workflow triggers
- Alphabetical sorting enforced by `build_readme.py` and `sort.py`

### Manual Review Points

Maintainers verify during PR review:

1. **GitHub Stars Check**: Repository has 100+ stars ([README.md:13]())
2. **Company Age**: Founded within last 10 years ([README.md:12]())
3. **Business Model**: Private for-profit company ([README.md:12]())
4. **Open Source Basis**: Product built on open-source repository ([README.md:10]())
5. **Competition**: Has well-known closed-source competitor ([README.md:11]())
6. **Accuracy**: Description accurately represents product
7. **Links**: All URLs are valid and point to correct resources

See [Inclusion Criteria](#4.1) for detailed requirement specifications.

Sources: [README.md:8-13](), [.github/CONTRIBUTING.md:42]()

---

## Troubleshooting Common Issues

### Issue: PR Fails After Merge

**Symptom**: Automated commit shows formatting changes

**Cause**: Manual submission didn't follow exact format or sorting

**Resolution**: Automation corrects it automatically. No action needed.

### Issue: YAML File Not Recognized

**Symptom**: README doesn't update after YAML submission

**Causes**:
- Incorrect file extension (`.yml` instead of `.yaml`)
- File not in `submissions/` directory
- YAML syntax errors

**Resolution**: Check workflow run logs in Actions tab

### Issue: Category Not Appearing

**Symptom**: Entry shows but category heading missing

**Cause**: New categories require exact string matching

**Resolution**: Ensure `category` field exactly matches existing categories (case-sensitive)

### Issue: Duplicate Detection

**Symptom**: Entry rejected as duplicate

**Cause**: Company already exists in list

**Resolution**: Search [README.md:30+]() before submitting. Check company names and GitHub URLs.

Sources: [.github/CONTRIBUTING.md:1-45]()

---

## Getting Help

For questions about the contribution process:

1. **Open an issue**: [GitHub Issues](https://github.com/RunaCapital/awesome-oss-alternatives/issues) as mentioned in [.github/CONTRIBUTING.md:3]()
2. **DM maintainer**: Twitter [@garrrikkotua](https://twitter.com/garrrikkotua) from [README.md:19]()
3. **Review examples**: Study existing YAML files in `submissions/` directory
4. **Check documentation**: Read [CONTRIBUTING.md](.github/CONTRIBUTING.md:1-45)()

Sources: [.github/CONTRIBUTING.md:3](), [README.md:19]()

---

# Page: Inclusion Criteria

# Inclusion Criteria

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



This document specifies the requirements that a project must satisfy to be included in the Awesome OSS Alternatives list. These criteria serve as quality gates to ensure the list remains focused on viable, open-source startups that provide legitimate alternatives to established SaaS products.

For information about submitting entries that meet these criteria, see [Contributing to the List](#4). For details on the data schema used to capture competitive information, see [YAML Submission Schema](#2.2).

---

## Overview of Requirements

The repository enforces five mandatory inclusion criteria that determine project eligibility. These criteria are documented in [README.md:8-14]() and validated during the pull request review process.

### The Five Criteria

| # | Requirement | Purpose | Validation Method |
|---|-------------|---------|-------------------|
| 1 | **Open-source foundation** | Product must be strongly based on an open-source repository | Manual verification of `gh_link` field and repository contents |
| 2 | **Known competitor** | Must have a well-known closed-source competitor solving a similar business problem | Verification of `alts_names` and `alts_links` fields |
| 3 | **Private for-profit** | Must be a private for-profit company, founded within the last 10 years | Manual research and verification |
| 4 | **GitHub stars** | Repository must have 100+ stars on GitHub | Automated badge generation via shields.io API |
| 5 | **Founding date** | Company founded within the last 10 years | Manual verification during review |

**Sources:** [README.md:8-14](), [.github/CONTRIBUTING.md:1-44]()

---

## Criterion 1: Open-Source Foundation

```mermaid
graph TD
    SUBMISSION["Submission Entry"]
    GH_LINK["gh_link Field"]
    REPO["GitHub Repository"]
    LICENSE["Repository License"]
    CORE["Core Product Code"]
    
    SUBMISSION --> GH_LINK
    GH_LINK --> REPO
    REPO --> LICENSE
    REPO --> CORE
    
    LICENSE --> CHECK1{"Open-source<br/>license?"}
    CORE --> CHECK2{"Product built<br/>on this repo?"}
    
    CHECK1 -->|Yes| CHECK2
    CHECK1 -->|No| REJECT1["❌ Rejected"]
    CHECK2 -->|Yes| PASS1["✅ Criterion 1 Met"]
    CHECK2 -->|No| REJECT2["❌ Rejected"]
```

**Requirement:** The product must be **strongly based on** an open-source repository.

### Data Model Mapping

The `gh_link` field in the YAML schema captures this requirement:

```yaml
gh_link: https://github.com/docusealco/docuseal
```

### Validation Process

Reviewers verify:
- The linked repository exists and is publicly accessible
- The repository contains an open-source license (MIT, Apache 2.0, GPL, etc.)
- The repository contains the core product functionality, not just auxiliary tools
- The company's commercial offering is built upon this open-source foundation

### Examples

**Meets criteria:**
- [submissions/DocuSeal.yaml:8]() - Links to `github.com/docusealco/docuseal`, which contains the full signing infrastructure
- [submissions/CASE.yaml:8]() - Links to `github.com/casejs/case`, the complete backend framework

**Would not meet criteria:**
- A company that only open-sourced client SDKs but keeps core platform closed
- A repository containing only documentation or examples

**Sources:** [README.md:10](), [submissions/DocuSeal.yaml:8](), [submissions/CASE.yaml:8]()

---

## Criterion 2: Known Competitor

```mermaid
graph LR
    subgraph "YAML Schema Fields"
        ALTS_NAMES["alts_names:<br/>- DocuSign"]
        ALTS_LINKS["alts_links:<br/>- docusign.com"]
    end
    
    subgraph "README Display"
        ALT_COL["Alternative to Column"]
        LINKS["Clickable Links"]
    end
    
    subgraph "Validation"
        KNOWN{"Is competitor<br/>well-known?"}
        SIMILAR{"Solves similar<br/>business problem?"}
    end
    
    ALTS_NAMES --> KNOWN
    ALTS_LINKS --> KNOWN
    KNOWN -->|Yes| SIMILAR
    SIMILAR -->|Yes| VALID["✅ Criterion 2 Met"]
    SIMILAR -->|No| INVALID["❌ Rejected"]
```

**Requirement:** The project must have a **well-known closed-source competitor** solving a similar business problem.

### Data Model Mapping

Two YAML fields capture competitive positioning:

```yaml
alts_names:
- DocuSign
alts_links:
- https://www.docusign.com/
```

These fields are arrays because projects may have multiple competitors. For example, [submissions/Formbricks.yaml:5-8]() lists three alternatives:

```yaml
alts_names:
- Typeform
- Google Forms
- React Hook Form
alts_links:
- https://www.typeform.com/
- https://forms.google.com
- https://react-hook-form.com/
```

### What Qualifies as "Well-Known"

Competitors should be:
- **Market leaders** in their category (e.g., Stripe for payments, Salesforce for CRM)
- **Established brands** recognized by developers/businesses
- **Closed-source SaaS products** (not other open-source projects)

### What Qualifies as "Similar Business Problem"

The open-source product should:
- Address the same use case as the competitor
- Serve the same target audience
- Provide comparable core functionality

### Examples from Submissions

| Open-Source Project | Category | Competitors | Similarity |
|---------------------|----------|-------------|------------|
| DocuSeal | Digital Signature | DocuSign | Both provide electronic signature workflows |
| CASE | Backend as a Service | Firebase | Both offer managed backend infrastructure |
| Formbricks | Form Building | Typeform, Google Forms | All enable form creation and response management |

**Sources:** [README.md:11](), [submissions/DocuSeal.yaml:1-4](), [submissions/Formbricks.yaml:1-8]()

---

## Criterion 3: Private For-Profit Company

```mermaid
graph TD
    PROJECT["Project Submission"]
    
    PROJECT --> TYPE{"Company Type?"}
    
    TYPE -->|"Foundation<br/>(e.g., Apache)"| REJECT1["❌ Rejected"]
    TYPE -->|"Non-profit"| REJECT2["❌ Rejected"]
    TYPE -->|"Individual OSS"| REJECT3["❌ Rejected"]
    TYPE -->|"Private Company"| PROFIT{"For-profit?"}
    
    PROFIT -->|"Yes"| PUBLIC{"Publicly traded?"}
    PROFIT -->|"No"| REJECT4["❌ Rejected"]
    
    PUBLIC -->|"No (Private)"| PASS["✅ Criterion 3 Met"]
    PUBLIC -->|"Yes (Public)"| REJECT5["❌ Rejected"]
```

**Requirement:** The maintainer must be a **private for-profit company**.

### Rationale

This criterion focuses the list on **open-source startups** rather than:
- Individual developer projects
- Non-profit foundations (Apache, Linux Foundation, etc.)
- Publicly traded companies (IBM, Red Hat post-acquisition, etc.)
- Community-driven projects without commercial backing

### Validation Process

Reviewers check:
- Company website lists corporate structure (About page, Team page)
- Presence of commercial offerings (paid tiers, enterprise plans)
- Absence of non-profit status or foundation affiliation
- Not listed on public stock exchanges

### Examples

**Meets criteria:**
- **Supabase** - Private company with VC funding, offers paid hosting
- **Appwrite** - Private company with cloud offering
- **Directus** - Private company with commercial licenses

**Would not meet criteria:**
- **Apache APISIX** - Apache Software Foundation project (though listed due to commercial fork considerations)
- **Linux kernel** - Non-profit/community driven
- **MongoDB Inc.** - Public company (NASDAQ: MDB)

**Sources:** [README.md:12]()

---

## Criterion 4: GitHub Stars Threshold

```mermaid
graph TD
    YAML["YAML Submission"]
    GH_LINK["gh_link field"]
    SHIELDS["shields.io API"]
    BADGE["Star Count Badge"]
    README_TABLE["README.md Table"]
    
    YAML -->|"Contains"| GH_LINK
    GH_LINK -->|"Processed by"| BUILD["build_readme.py"]
    BUILD -->|"Generates URL"| SHIELDS
    SHIELDS -->|"Returns"| BADGE
    BADGE -->|"Embedded in"| README_TABLE
    
    SHIELDS --> CHECK{"Stars >= 100?"}
    CHECK -->|"Yes"| DISPLAY["✅ Displayed<br/>in list"]
    CHECK -->|"No"| REVIEW["⚠️ Manual<br/>Review"]
```

**Requirement:** The GitHub repository must have **100+ stars**.

### Implementation Details

The star count is not stored statically but dynamically displayed via shields.io badges. The badge URL template is:

```
https://img.shields.io/github/stars/{owner}/{repo}?style=social
```

For example, DocuSeal's badge URL [README.md:96]():

```markdown
<a href=https://github.com/docusealco/docuseal>
  <img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/>
</a>
```

### Badge Generation Process

The `build_readme.py` script extracts the repository path from `gh_link` and constructs the badge URL:

1. Parse `gh_link: https://github.com/docusealco/docuseal`
2. Extract `docusealco/docuseal`
3. Generate badge: `img.shields.io/github/stars/docusealco/docuseal?style=social`
4. Embed in README table

### Why 100 Stars?

This threshold filters out:
- **Brand new projects** without community validation
- **Abandoned experiments** with minimal adoption
- **Vanity projects** without real users

While serving as a meaningful signal of:
- **Community interest** and adoption
- **Active development** and maintenance
- **Minimum viability** as an alternative

### Real-Time Validation

Because badges are dynamically generated, the star count displayed is always current. This means:
- Projects that fall below 100 stars become visually apparent
- Growing projects automatically show increased popularity
- No manual updates needed for star counts

**Sources:** [README.md:13](), [README.md:96]()

---

## Criterion 5: Founding Date Limit

**Requirement:** The company must have been **founded within the last 10 years**.

### Rationale

This criterion ensures the list focuses on:
- **Recent innovations** in open-source business models
- **Modern approaches** to SaaS alternatives
- **Active participants** in the current open-source ecosystem

### Validation Challenges

The founding date is not captured in the YAML schema, making this criterion:
- **Manually validated** during PR review
- **Difficult to programmatically enforce**
- **Subjective** in cases of project rebranding or company restructuring

### Edge Cases

**Company vs. Project Age:**
- If a project existed as OSS before commercial incorporation, the company founding date applies
- If a company pivots and creates a new open-source product, the product's initial release date may be considered

**Example:** A project started in 2015 as a hobby, then incorporated as a company in 2020, would meet the criterion (founded 2020).

**Acquisition Scenarios:**
- If acquired, the original founding date typically applies
- If the product was created post-acquisition, use acquisition date

### Typical Research Sources

Reviewers verify founding dates through:
- Company "About" or "Team" pages
- Crunchbase profiles
- Initial commit dates in GitHub repositories
- Press releases or funding announcements

**Sources:** [README.md:12]()

---

## Criteria Enforcement Workflow

```mermaid
stateDiagram-v2
    [*] --> Submission
    
    Submission --> YAMLValidation: YAML file created
    Submission --> READMEEdit: README edited
    
    YAMLValidation --> Criterion1: Check gh_link
    READMEEdit --> Criterion1
    
    Criterion1 --> Criterion2: Open-source repo?
    Criterion2 --> Criterion3: Has competitors?
    Criterion3 --> Criterion4: Private company?
    Criterion4 --> Criterion5: 100+ stars?
    Criterion5 --> AllMet: Founded <10 years?
    
    Criterion1 --> Rejected: No
    Criterion2 --> Rejected: No
    Criterion3 --> Rejected: No
    Criterion4 --> Rejected: No
    Criterion5 --> Rejected: No
    
    AllMet --> PRApproved: All criteria met
    PRApproved --> Merged
    Merged --> [*]
    
    Rejected --> ChangesRequested
    ChangesRequested --> Submission: Contributor revises
```

### Manual Review Process

Unlike some criteria that could be automated (e.g., star count via GitHub API), the current implementation relies on **human review** for all five criteria. This is documented in the state diagram in the high-level overview, where the "Review" stage acts as the quality gate.

### Where Criteria Are Checked

| Phase | Location | Criteria Validated |
|-------|----------|-------------------|
| **Submission** | Contributor research | All five (self-validation) |
| **YAML Validation** | Automated workflow | Schema compliance only |
| **PR Review** | Maintainer manual check | All five criteria |
| **Post-Merge** | GitHub Actions rebuild | Star count badge refresh |

### Contributing Guidelines Reference

The [.github/CONTRIBUTING.md:6-13]() file instructs contributors to collect:

```
- startup name 
- short description
- category (presented in the list or a new one)
- website url
- github repo url
- names of SaaS competitors
- website urls of SaaS competitors
```

This maps directly to criteria validation:
- `github repo url` → Criterion 1 (open-source)
- `names of SaaS competitors` → Criterion 2 (known competitor)
- Implicit requirement → Criterion 3 (private company)
- `github repo url` → Criterion 4 (100+ stars)
- Implicit requirement → Criterion 5 (founding date)

**Sources:** [README.md:8-14](), [.github/CONTRIBUTING.md:6-13]()

---

## Criteria Mapping to Data Schema

```mermaid
graph TB
    subgraph "Inclusion Criteria"
        C1["1. Open-source<br/>foundation"]
        C2["2. Known<br/>competitor"]
        C3["3. Private<br/>for-profit"]
        C4["4. 100+ GitHub<br/>stars"]
        C5["5. Founded<br/><10 years"]
    end
    
    subgraph "YAML Schema Fields"
        GH["gh_link"]
        ALTS_N["alts_names"]
        ALTS_L["alts_links"]
        LINK["link<br/>(website)"]
        IMPLICIT["(not stored)"]
    end
    
    subgraph "Validation"
        MANUAL["Manual<br/>Review"]
        AUTO["shields.io<br/>API"]
    end
    
    C1 --> GH
    C2 --> ALTS_N
    C2 --> ALTS_L
    C3 --> IMPLICIT
    C4 --> GH
    C5 --> IMPLICIT
    
    GH --> MANUAL
    ALTS_N --> MANUAL
    ALTS_L --> MANUAL
    GH --> AUTO
    IMPLICIT --> MANUAL
```

### Field Coverage Analysis

| Criterion | YAML Field(s) | Validation Type | Automated? |
|-----------|---------------|-----------------|------------|
| Open-source | `gh_link` | Repository inspection | No |
| Known competitor | `alts_names`, `alts_links` | Market research | No |
| Private company | _(none)_ | Corporate research | No |
| 100+ stars | `gh_link` | shields.io badge | Partial (display only) |
| Founded <10 years | _(none)_ | Corporate research | No |

### Gap: Criteria Not in Schema

Two criteria (private company, founding date) have no corresponding YAML fields, making them:
- **Harder to validate** systematically
- **Dependent on maintainer knowledge**
- **Potential candidates** for schema expansion

Possible schema enhancements could include:

```yaml
# Not currently implemented
founded_year: 2020
company_type: private
```

**Sources:** [submissions/DocuSeal.yaml:1-10](), [submissions/Formbricks.yaml:1-14]()

---

## Example Validation Cases

### Case 1: DocuSeal (Fully Compliant)

From [submissions/DocuSeal.yaml:1-10]():

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: DocuSeal
description: Digital Signing Infrastructure
gh_link: https://github.com/docusealco/docuseal
link: https://docuseal.co
```

**Criteria validation:**
1. ✅ **Open-source:** Repository at `github.com/docusealco/docuseal` contains full signing platform
2. ✅ **Known competitor:** DocuSign is market leader in e-signatures
3. ✅ **Private company:** DocuSeal operates as a private startup
4. ✅ **100+ stars:** Repository has 1000+ stars (visible in README badge)
5. ✅ **Founded <10 years:** Company founded recently (2023)

### Case 2: Deepfence ThreatMapper (Edge Case)

From [submissions/Deepfence_ThreatMapper.yaml:1-11]():

```yaml
alts_links:
- https://www.paloaltonetworks.com/prisma/cloud
alts_names:
- Palo Alto Prisma
category: Cloud-Native Application Protection Platform
company_name: Deepfence ThreatMapper
description: Apache v2, powerful runtime vulnerability and compliance scanner...
gh_link: https://github.com/deepfence/ThreatMapper
link: https://github.com/deepfence/ThreatMapper
```

**Notable aspects:**
- `link` points to GitHub repo (not separate website) - acceptable if primary presence
- Apache v2 license explicitly mentioned in description - strong open-source signal
- Description includes technical details (kubernetes, VMs, serverless) - demonstrates scope

### Case 3: Hypothetical Rejection Scenario

**Submission:** "AwesomeDB - Open-source database"

```yaml
# Hypothetical non-compliant submission
alts_names:
- MySQL
alts_links:
- https://www.mysql.com/
gh_link: https://github.com/example/awesomedb
```

**Why rejected:**
1. ❌ **Known competitor:** MySQL is also open-source (Oracle MySQL is the commercial version, but primarily known as OSS)
2. ❌ **Private company:** No evidence of commercial company
3. ⚠️ **Stars:** Only 45 stars on GitHub

**Sources:** [submissions/DocuSeal.yaml:1-10](), [submissions/Deepfence_ThreatMapper.yaml:1-11]()

---

## Criteria Evolution and Exceptions

### Historical Context

The criteria [README.md:8-14]() include the note:

> Things change really fast in the startup world, so this list can neither be fully complete, nor 100% up to date.

This acknowledges that:
- **Star counts fluctuate** as repositories gain/lose popularity
- **Companies evolve** (acquisitions, pivots, going public)
- **Competitors change** as markets shift

### Known Exceptions

Some entries in the current list may represent **historical exceptions** or **grandfather clauses**:

1. **Apache APISIX** - Foundation project, but may be included due to commercial distributions
2. **Neo4j** - Long-established company (founded 2007), possibly predating 10-year rule
3. **Keycloak** - Red Hat project, complex corporate structure

### When to Make Exceptions

The maintainer ([@garrrikkotua](https://twitter.com/garrrikkotua), mentioned in [README.md:19]()) makes final decisions on edge cases considering:
- **Strategic importance** of the technology category
- **Quality and maturity** of the open-source project
- **Uniqueness** of the solution (few alternatives exist)
- **Community impact** and adoption

**Sources:** [README.md:15-19]()

---

## Summary Table

| Criterion | Required Value | Validated By | Enforced At | Documented In |
|-----------|---------------|--------------|-------------|---------------|
| 1. Open-source foundation | OSS license + core product | Manual review | PR stage | `gh_link` field |
| 2. Known competitor | Established SaaS brand | Manual review | PR stage | `alts_names`, `alts_links` |
| 3. Private for-profit | Private company status | Manual review | PR stage | _(not in schema)_ |
| 4. GitHub stars | >= 100 stars | shields.io API | Display stage | `gh_link` → badge |
| 5. Founding date | Founded within 10 years | Manual review | PR stage | _(not in schema)_ |

**Sources:** [README.md:8-14](), [.github/CONTRIBUTING.md:1-44]()

---

# Page: YAML Submission Method

# YAML Submission Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [submissions/CrateDB.yaml](submissions/CrateDB.yaml)
- [submissions/Documenso.yaml](submissions/Documenso.yaml)
- [submissions/LibreSign.yaml](submissions/LibreSign.yaml)

</details>



## Purpose and Scope

This document describes the YAML-based contribution workflow, which allows contributors to submit new open-source SaaS alternatives by creating structured YAML files in the `submissions/` directory. This is the most precise and machine-readable contribution method, as it directly populates the repository's structured data layer.

For alternative contribution methods, see [Direct README Edit Method](#4.3) and [Using add_company.py CLI](#4.4). For the required YAML schema specification, see [YAML Submission Schema](#2.2). All submissions must meet the requirements outlined in [Inclusion Criteria](#4.1).

**Sources:** [.github/CONTRIBUTING.md:1-45](), High-Level System Architecture diagrams

---

## YAML File Structure

Each submission must be a valid YAML file containing seven required fields that describe the company, its product, and its competitive landscape. The schema is strictly enforced by the `build_readme.py` script during automated README generation.

### Required Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `company_name` | String | Official company/product name | `"Documenso"` |
| `description` | String | Concise product description | `"Digital Signing Infrastructure"` |
| `category` | String | Product category (must match existing taxonomy) | `"Digital Signature"` |
| `link` | String | Official website URL | `"https://documenso.com"` |
| `gh_link` | String | GitHub repository URL | `"https://github.com/documenso/documenso"` |
| `alts_names` | List | Names of SaaS competitors (proprietary alternatives) | `["DocuSign"]` |
| `alts_links` | List | Website URLs of SaaS competitors | `["https://www.docusign.com/"]` |

### Example YAML File

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: Documenso
description: Digital Signing Infrastructure
gh_link: https://github.com/documenso/documenso
link: https://documenso.com
```

**Important Notes:**
- Field order does not matter, but alphabetical ordering (as shown above) is recommended for consistency
- The `alts_names` and `alts_links` arrays must have matching lengths and corresponding indices
- The `category` field must exactly match an existing category in the taxonomy (see [Category Taxonomy](#2.3))
- URLs must include the protocol (`https://`)
- Multi-line strings should not be used for the `description` field

**Sources:** [submissions/Documenso.yaml:1-10](), [submissions/LibreSign.yaml:1-10]()

---

## Field-to-Field Relationships

```mermaid
graph TB
    subgraph "YAML Entry Structure"
        CN["company_name<br/>(String)"]
        DESC["description<br/>(String)"]
        CAT["category<br/>(String)"]
        LINK["link<br/>(Official Website)"]
        GH["gh_link<br/>(GitHub Repo)"]
        AN["alts_names<br/>(List of Strings)"]
        AL["alts_links<br/>(List of URLs)"]
    end
    
    subgraph "Validation Rules"
        V1["Must match existing<br/>category taxonomy"]
        V2["Must be valid URL"]
        V3["Must be valid GitHub URL"]
        V4["Arrays must have<br/>same length"]
        V5["Indices must<br/>correspond"]
    end
    
    CAT -.->|"Validated against"| V1
    LINK -.->|"Must satisfy"| V2
    GH -.->|"Must satisfy"| V3
    AN -.->|"Paired with"| AL
    AL -.->|"Paired with"| AN
    AN -.->|"Length check"| V4
    AL -.->|"Length check"| V4
    AN -.->|"Index matching"| V5
    AL -.->|"Index matching"| V5
    
    subgraph "Generated Output"
        README["README.md table row"]
        SHIELD["GitHub stars shield badge"]
    end
    
    CN -->|"Creates"| README
    DESC -->|"Creates"| README
    CAT -->|"Creates"| README
    LINK -->|"Creates"| README
    AN -->|"Creates"| README
    AL -->|"Creates"| README
    GH -->|"Generates"| SHIELD
    SHIELD -->|"Embedded in"| README
```

**Sources:** [submissions/Documenso.yaml:1-10](), [submissions/LibreSign.yaml:1-10](), Section 2.2 (YAML Submission Schema)

---

## File Naming and Location

### Directory Structure

All YAML submission files must be placed in the `submissions/` directory at the repository root. This directory is monitored by GitHub Actions workflows that trigger automated README regeneration upon changes.

```
awesome-oss-alternatives/
├── README.md
├── submissions/
│   ├── Documenso.yaml
│   ├── LibreSign.yaml
│   ├── CrateDB.yaml
│   └── [YourCompany].yaml  ← New submission here
├── .github/
│   └── workflows/
│       ├── merge_created_new_yaml.yaml
│       └── push_to_yaml.yaml
└── scripts/
    └── build_readme.py
```

### Naming Convention

File names should match the `company_name` field value with the `.yaml` extension:

- **Pattern:** `{company_name}.yaml`
- **Example:** If `company_name: "Documenso"`, file name is `Documenso.yaml`
- **Case sensitivity:** Preserve the official capitalization/branding
- **Special characters:** Replace spaces and special characters with no separator or use CamelCase
  - Example: `Decap CMS` → `DecapCMS.yaml`
  - Example: `ILLA Cloud` → `ILLACloud.yaml`

**Sources:** [submissions/Documenso.yaml:1-10](), [submissions/LibreSign.yaml:1-10](), [submissions/CrateDB.yaml:1-10]()

---

## Step-by-Step Submission Process

```mermaid
graph TD
    START["Contributor starts submission"]
    COLLECT["Collect company information:<br/>- Company name<br/>- Description<br/>- Category<br/>- Website URL<br/>- GitHub repo URL<br/>- Competitor names & URLs"]
    VERIFY["Verify inclusion criteria:<br/>- 100+ GitHub stars<br/>- Private for-profit company<br/>- Founded within 10 years<br/>- Open-source based<br/>- Has known SaaS competitor"]
    
    FORK["Fork repository:<br/>github.com/RunaCapital/awesome-oss-alternatives"]
    CREATE["Create new file:<br/>submissions/{CompanyName}.yaml"]
    FORMAT["Format YAML content<br/>with all 7 required fields"]
    VALIDATE["Validate YAML syntax<br/>(use online validator if needed)"]
    
    COMMIT["Commit file:<br/>git add submissions/{CompanyName}.yaml<br/>git commit -m 'Add {CompanyName}'"]
    PUSH["Push to fork:<br/>git push origin main"]
    PR["Create Pull Request:<br/>Base: RunaCapital/awesome-oss-alternatives<br/>Head: your-fork/main"]
    
    REVIEW["Maintainer reviews:<br/>- Inclusion criteria<br/>- YAML format<br/>- Field accuracy"]
    
    DECISION{"Approved?"}
    MERGE["PR merged to main branch"]
    WORKFLOW["GitHub Actions triggered:<br/>.github/workflows/merge_created_new_yaml.yaml"]
    BUILD["build_readme.py executes:<br/>Reads all YAML files<br/>Regenerates README.md"]
    COMMIT2["Automated commit:<br/>Updated README.md pushed"]
    DONE["Submission complete<br/>Visible in README & website"]
    
    CHANGES["Changes requested:<br/>Update YAML file"]
    
    START --> COLLECT
    COLLECT --> VERIFY
    VERIFY --> FORK
    FORK --> CREATE
    CREATE --> FORMAT
    FORMAT --> VALIDATE
    VALIDATE --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    REVIEW --> DECISION
    DECISION -->|"Yes"| MERGE
    DECISION -->|"No"| CHANGES
    CHANGES --> FORMAT
    MERGE --> WORKFLOW
    WORKFLOW --> BUILD
    BUILD --> COMMIT2
    COMMIT2 --> DONE
```

### Detailed Steps

#### 1. Fork the Repository

Navigate to `https://github.com/RunaCapital/awesome-oss-alternatives` and click the "Fork" button. Clone your fork locally:

```bash
git clone https://github.com/YOUR-USERNAME/awesome-oss-alternatives.git
cd awesome-oss-alternatives
```

#### 2. Create the YAML File

Create a new file in the `submissions/` directory:

```bash
cd submissions
touch CompanyName.yaml
```

#### 3. Populate Required Fields

Open the file in a text editor and add all seven required fields. Use existing submissions as templates (see [submissions/Documenso.yaml:1-10]()).

#### 4. Validate YAML Syntax

Ensure the file is valid YAML. You can use online validators or the `pyyaml` library:

```bash
python3 -c "import yaml; yaml.safe_load(open('submissions/CompanyName.yaml'))"
```

If the command executes without errors, the YAML is valid.

#### 5. Commit and Push

```bash
git add submissions/CompanyName.yaml
git commit -m "Add CompanyName to Digital Signature category"
git push origin main
```

#### 6. Create Pull Request

Go to your fork on GitHub and click "Contribute" → "Open pull request". Provide a descriptive title and description explaining the submission.

#### 7. Await Review

Maintainers will review the submission against inclusion criteria (see [Inclusion Criteria](#4.1)). Be prepared to make adjustments if requested.

**Sources:** [.github/CONTRIBUTING.md:1-45](), High-Level System Architecture Diagram 2 (Path A)

---

## Automated Workflows Triggered

Upon merging or pushing YAML file changes, the following GitHub Actions workflows are automatically triggered to maintain synchronization between YAML files and `README.md`.

### Workflow Execution Flow

```mermaid
graph LR
    subgraph "Trigger Events"
        PR_MERGE["Pull Request Merged<br/>(New YAML file)"]
        DIRECT_PUSH["Direct Push<br/>(YAML file modified)"]
    end
    
    subgraph "GitHub Actions Workflows"
        WF_MERGE[".github/workflows/<br/>merge_created_new_yaml.yaml"]
        WF_PUSH[".github/workflows/<br/>push_to_yaml.yaml"]
    end
    
    subgraph "Python Processing"
        BUILD["scripts/build_readme.py<br/>- Reads all submissions/*.yaml<br/>- Sorts by category, then name<br/>- Generates markdown table<br/>- Creates GitHub star badges"]
    end
    
    subgraph "Output"
        README_UPDATE["README.md updated<br/>- New row inserted<br/>- Alphabetically sorted<br/>- Automated commit"]
        DEPLOY["Website deployment triggered<br/>(deploy.yml)"]
    end
    
    PR_MERGE -->|"on: pull_request (closed, merged)"| WF_MERGE
    DIRECT_PUSH -->|"on: push (paths: submissions/**)"| WF_PUSH
    
    WF_MERGE --> BUILD
    WF_PUSH --> BUILD
    
    BUILD --> README_UPDATE
    README_UPDATE --> DEPLOY
```

### Workflow Details

#### merge_created_new_yaml.yaml

**Trigger Conditions:**
- Event: `pull_request` with `closed` and `merged` status
- Path filter: Changes in `submissions/**`

**Execution:**
1. Checks out repository
2. Sets up Python 3.9 environment
3. Installs `pyyaml` dependency
4. Executes `build_readme.py`
5. Commits updated `README.md` if changes detected
6. Pushes commit to main branch

#### push_to_yaml.yaml

**Trigger Conditions:**
- Event: `push` to main branch
- Path filter: Changes in `submissions/**`

**Execution:**
- Same steps as `merge_created_new_yaml.yaml`
- Handles direct pushes by repository maintainers

**Sources:** High-Level System Architecture Diagram 2 (Paths A and C), Section 3.1 (YAML to README Workflows)

---

## build_readme.py Processing Logic

The `build_readme.py` script is the core transformation engine that converts YAML files into the markdown table format displayed in `README.md`.

### Processing Pipeline

```mermaid
graph TD
    START["build_readme.py execution"]
    
    SCAN["Scan submissions/ directory<br/>for all *.yaml files"]
    LOAD["Load each YAML file<br/>using pyyaml library"]
    
    VALIDATE["Validate schema:<br/>- All 7 fields present<br/>- alts_names/alts_links length match<br/>- category exists in taxonomy"]
    
    SORT["Sort entries:<br/>1. Primary: category (alphabetical)<br/>2. Secondary: company_name (alphabetical)"]
    
    GROUP["Group by category"]
    
    GENERATE["For each entry, generate:<br/>1. Company name + link<br/>2. GitHub stars badge<br/>3. Description<br/>4. Alternatives list"]
    
    SHIELD["Create shield.io badge URL:<br/>img.shields.io/github/stars/{org}/{repo}"]
    
    FORMAT["Format as 3-column table row:<br/>Category | Company Info | Alternatives"]
    
    WRITE["Write to README.md:<br/>- Header section (unchanged)<br/>- Generated table<br/>- Footer section (unchanged)"]
    
    COMMIT["Commit changes (if any)"]
    
    START --> SCAN
    SCAN --> LOAD
    LOAD --> VALIDATE
    VALIDATE --> SORT
    SORT --> GROUP
    GROUP --> GENERATE
    GENERATE --> SHIELD
    SHIELD --> FORMAT
    FORMAT --> WRITE
    WRITE --> COMMIT
```

### Output Format Example

For the YAML file:

```yaml
company_name: Documenso
description: Digital Signing Infrastructure
category: Digital Signature
link: https://documenso.com
gh_link: https://github.com/documenso/documenso
alts_names: ["DocuSign"]
alts_links: ["https://www.docusign.com/"]
```

The script generates this README.md row:

```markdown
Digital Signature| [Documenso](https://documenso.com) | Digital Signing Infrastructure
|<a href=https://github.com/documenso/documenso><img src="https://img.shields.io/github/stars/documenso/documenso?style=social" width=150/></a>
|[DocuSign](https://www.docusign.com/)
```

**Sources:** Section 3.3 (Python Build Scripts), [submissions/Documenso.yaml:1-10]()

---

## Validation and Review Process

### Automated Validation

While `build_readme.py` performs basic schema validation, it does not enforce inclusion criteria. The script will fail if:

- Required fields are missing
- `alts_names` and `alts_links` arrays have different lengths
- YAML syntax is invalid
- GitHub repository URL is malformed

### Manual Review Checklist

Maintainers review submissions against the following criteria (see [Inclusion Criteria](#4.1)):

| Criterion | Verification Method |
|-----------|-------------------|
| **100+ GitHub stars** | Check `gh_link` repository |
| **Private for-profit company** | Research company structure |
| **Founded within 10 years** | Verify company founding date |
| **Open-source based** | Confirm project license and development model |
| **Has known SaaS competitor** | Validate `alts_names` and `alts_links` accuracy |
| **Correct category** | Ensure `category` field matches product type |
| **Description quality** | Check for clarity, conciseness, factual accuracy |

### Common Rejection Reasons

1. **Insufficient GitHub stars:** Project has fewer than 100 stars
2. **Non-commercial project:** Community-driven projects without commercial backing
3. **Incorrect category:** Product listed under wrong category
4. **Missing/invalid competitors:** `alts_names` lists non-competitive products or is empty
5. **Duplicate submission:** Company already exists in the list

**Sources:** [.github/CONTRIBUTING.md:1-45](), Section 4.1 (Inclusion Criteria)

---

## Advantages of YAML Submission Method

| Advantage | Description |
|-----------|-------------|
| **Machine-readable** | Structured data enables automated processing and validation |
| **Merge conflict resistant** | Each submission is a separate file, reducing conflicts |
| **Atomic submissions** | One company per file simplifies review and rollback |
| **Schema enforcement** | `build_readme.py` ensures consistency across all entries |
| **Git-friendly diffs** | Changes are easy to review in pull requests |
| **Extensible** | New fields can be added to schema without breaking existing entries |

**Compared to Direct README Editing:** YAML submission avoids manual markdown formatting errors and ensures data consistency.

**Compared to CLI Script:** YAML submission provides more control and visibility over the exact data being submitted, making it suitable for contributors familiar with YAML and Git workflows.

**Sources:** High-Level System Architecture Overview, Section 4.3 (Direct README Edit Method), Section 4.4 (Using add_company.py CLI)

---

# Page: Direct README Edit Method

# Direct README Edit Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



This document explains how to contribute to the Awesome OSS Alternatives list by directly editing the `README.md` file through GitHub's web interface. This method allows contributors to add entries without creating YAML files or running Python scripts locally.

For information about other contribution methods, see [YAML Submission Method](#4.2) and [Using add_company.py CLI](#4.4). For the inclusion criteria that all contributions must meet, see [Inclusion Criteria](#4.1).

---

## Overview

The Direct README Edit Method leverages GitHub's built-in file editor to modify `README.md` directly in the browser. When changes are merged, GitHub Actions workflows automatically generate corresponding YAML files to maintain bidirectional synchronization. This approach is suitable for contributors who:

- Prefer web-based editing over local development
- Want to see their changes in context within the existing table
- Are comfortable with Markdown table syntax

**Key Trade-off**: While this method requires manual formatting and alphabetical placement, it provides immediate visual feedback on how the entry will appear in the final list.

---

## Entry Anatomy

Each entry in the README table spans three rows with specific formatting requirements. The structure directly maps to the table columns defined in [README.md:30]().

### Table Column Schema

| Column | Purpose | Content Type |
|--------|---------|--------------|
| Category | Product domain classification | Text (matches existing categories or creates new one) |
| Company | Startup name and website link | Markdown link: `[Name](URL)` |
| Description | Brief product summary | Plain text (concise phrase) |
| GitHub Stars | Star count badge linking to repository | Badge image with GitHub repo link |
| Alternative to | Closed-source competitors | Comma-separated Markdown links |

### Three-Row Format

```markdown
|Category|[Company Name](https://company_url.com)|Description|<a href=https://github.com/COMPANY/REPO><img src="https://img.shields.io/github/stars/COMPANY/REPO?style=social" width=150/></a>|[SaaS1](https://saas1.com/), [SaaS2](https://saas2.com/)
```

**Important**: The entry must be a single Markdown table row with five cells separated by pipe characters (`|`). The shields.io badge URL must match the exact GitHub repository path.

Sources: [.github/CONTRIBUTING.md:34-38](), [README.md:30-31]()

---

## Step-by-Step Contribution Process

### Step 1: Navigate to README.md

```mermaid
graph TD
    A["Navigate to Repository"] --> B["Click on README.md"]
    B --> C["Click Edit Icon (pencil)"]
    C --> D["GitHub Creates Fork Automatically"]
    
    D --> E["Edit in Web Interface"]
    
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

**Diagram**: GitHub Web Editor Access Flow

Access the README through the repository homepage at `https://github.com/RunaCapital/awesome-oss-alternatives`. If you don't have write access, GitHub automatically forks the repository to your account.

Sources: [.github/CONTRIBUTING.md:32]()

### Step 2: Locate Insertion Point

The list uses a two-level alphabetical sort:

1. **Primary Sort**: Category name (alphabetically)
2. **Secondary Sort**: Company name within category (alphabetically)

```mermaid
graph LR
    subgraph "Alphabetical Ordering Logic"
        START["Find Target Category"] --> CHECK{"Category<br/>Exists?"}
        CHECK -->|Yes| FIND["Find Alphabetical Position<br/>Within Category"]
        CHECK -->|No| CREATE["Create New Category Section<br/>in Alphabetical Order"]
        
        FIND --> INSERT["Insert Before Next<br/>Alphabetically Greater Entry"]
        CREATE --> INSERT
    end
    
    style CHECK fill:#f9f9f9
```

**Diagram**: Entry Placement Algorithm

**Example**: To add "Zitadel" to "Auth & SSO" category, locate the Auth & SSO section (alphabetically before "Backend as a service") and find the position where "Zitadel" falls alphabetically after "Warrant" and before any entries starting with letters after "Z".

Sources: [.github/CONTRIBUTING.md:33](), [README.md:28-29]()

### Step 3: Format Entry

Use this exact template structure:

```markdown
|Category Name|[Company Name](https://company_url.com)|Description text|<a href=https://github.com/ORG/REPO><img src="https://img.shields.io/github/stars/ORG/REPO?style=social" width=150/></a>|[Alt1](https://alt1.com/), [Alt2](https://alt2.com/)
```

#### Component Breakdown

| Component | Format | Example |
|-----------|--------|---------|
| Category | Plain text, exact match | `Auth & SSO` |
| Company Link | `[Name](URL)` | `[Zitadel](https://zitadel.com/)` |
| Description | Plain text, brief | `User authentication and session management framework` |
| GitHub Badge | HTML `<a>` with `<img>` | See template above |
| Alternatives | Comma-separated `[Name](URL)` | `[Okta](https://okta.com/), [Auth0](https://auth0.com/)` |

**Critical**: The GitHub badge URL must use the exact repository owner and name. For `https://github.com/zitadel/zitadel`, use:
```html
<a href=https://github.com/zitadel/zitadel><img src="https://img.shields.io/github/stars/zitadel/zitadel?style=social" width=150/></a>
```

Sources: [.github/CONTRIBUTING.md:36-38](), [README.md:32-48]()

### Step 4: Submit Pull Request

```mermaid
sequenceDiagram
    participant User
    participant GitHubUI as "GitHub Web UI"
    participant Fork as "User's Fork"
    participant Original as "Original Repo"
    
    User->>GitHubUI: Click "Commit changes"
    GitHubUI->>User: Prompt for commit message
    User->>Fork: Commit to new branch
    GitHubUI->>User: Redirect to PR creation
    User->>Original: Submit Pull Request
    
    Note over Original: PR triggers review process
```

**Diagram**: Pull Request Creation Sequence

After editing, GitHub prompts for:
1. **Commit message**: Briefly describe the addition (e.g., "Add Zitadel to Auth & SSO")
2. **Branch name**: GitHub auto-generates (e.g., `patch-1`)
3. **PR description**: Explain why the startup meets criteria

Sources: [.github/CONTRIBUTING.md:39-40]()

---

## Automated Post-Processing

Once the pull request is merged, GitHub Actions workflows detect the README modification and generate corresponding YAML files.

### Workflow Trigger Mechanism

```mermaid
graph TB
    subgraph "PR Merge Event"
        MERGE["README.md Modified<br/>on main Branch"] --> DETECT1["direct_merge_to_readme.yaml<br/>Triggered"]
        MERGE --> DETECT2["push_to_readme.yaml<br/>Triggered"]
    end
    
    subgraph "YAML Generation Pipeline"
        DETECT1 --> SORT["sort.py Executes"]
        DETECT2 --> SORT
        SORT --> PARSE["Parse README Table"]
        PARSE --> CREATE["create_yamls.py Executes"]
        CREATE --> YAML["Generate/Update<br/>submissions/*.yaml"]
    end
    
    subgraph "Output"
        YAML --> FILE1["submissions/Zitadel.yaml"]
        YAML --> FILE2["submissions/Other.yaml"]
    end
    
    style MERGE fill:#f9f9f9
    style SORT fill:#f9f9f9
    style CREATE fill:#f9f9f9
```

**Diagram**: README-to-YAML Synchronization Workflow

The workflows invoke two Python scripts sequentially:

1. **sort.py**: Parses README table rows and extracts structured data
2. **create_yamls.py**: Generates YAML files in `submissions/` directory

This ensures the YAML data layer remains synchronized with manual README edits without contributor intervention.

Sources: See [README to YAML Workflows](#3.2) for detailed workflow documentation.

---

## Format Validation

### Common Formatting Errors

| Error | Symptom | Fix |
|-------|---------|-----|
| Missing pipe separator | Table row breaks rendering | Ensure exactly 4 pipes (5 cells) |
| Wrong GitHub badge URL | Badge shows wrong stars | Match `ORG/REPO` in both `href` and `src` |
| Incorrect alphabetical order | Entry appears in wrong position | Manually reposition before submission |
| Extra spaces in pipes | Visual alignment issues | Use `\|` without surrounding spaces |
| Broken alternative links | Link doesn't navigate | Verify URL format: `[Name](https://url/)` |

### Entry Example (Correct Formatting)

From [README.md:48]():

```markdown
|Auth & SSO|[Zitadel](https://zitadel.com/)|User authentication and session management framework|<a href=https://github.com/zitadel/zitadel><img src="https://img.shields.io/github/stars/zitadel/zitadel?style=social" width=150/></a>|[Okta](https://okta.com/), [Auth0](https://auth0.com/)|
```

This entry demonstrates:
- ✅ Proper pipe delimiter spacing
- ✅ Consistent link formatting with trailing slashes
- ✅ Correct GitHub badge construction
- ✅ Multiple alternatives with comma separation
- ✅ Alphabetical placement (after "Warrant", before any "Aa*" entries)

Sources: [README.md:48](), [.github/CONTRIBUTING.md:36-38]()

---

## Workflow Integration Map

The following diagram shows how direct README edits integrate with the repository's automation system:

```mermaid
graph TB
    subgraph "Contribution Layer"
        CONTRIBUTOR["Contributor"] -->|Edits| README["README.md"]
    end
    
    subgraph "Synchronization Layer"
        README -->|Triggers| WORKFLOW1["direct_merge_to_readme.yaml"]
        README -->|Triggers| WORKFLOW2["push_to_readme.yaml"]
        
        WORKFLOW1 --> SCRIPT1["sort.py"]
        WORKFLOW2 --> SCRIPT1
        
        SCRIPT1 --> SCRIPT2["create_yamls.py"]
        SCRIPT2 --> YAMLDIR["submissions/*.yaml<br/>Directory"]
    end
    
    subgraph "Deployment Layer"
        YAMLDIR -.->|Future Trigger| BUILD["push_to_yaml.yaml"]
        BUILD -.->|Regenerates| README
        
        README -->|Consumed By| DEPLOY["deploy.yml"]
        DEPLOY -->|Builds| WEBSITE["GitHub Pages"]
    end
    
    style README fill:#f9f9f9
    style SCRIPT1 fill:#f9f9f9
    style SCRIPT2 fill:#f9f9f9
    style YAMLDIR fill:#f9f9f9
```

**Diagram**: Direct README Edit Integration with Automation System

This bidirectional sync ensures that:
1. Manual README edits generate YAML files
2. Any future YAML modifications regenerate README
3. The website always reflects the latest changes

Sources: [.github/workflows/direct_merge_to_readme.yaml](), [.github/workflows/push_to_readme.yaml](), [README.md:1-25]()

---

## Best Practices

### Pre-Submission Checklist

- [ ] Entry meets all [Inclusion Criteria](#4.1) (100+ stars, founded <10 years, etc.)
- [ ] Category name exactly matches existing category or is appropriately new
- [ ] Company name is alphabetically placed within category
- [ ] GitHub repository URL is correct and publicly accessible
- [ ] All competitor links are functional and point to official websites
- [ ] Description is concise (preferably under 80 characters)
- [ ] Badge URL uses correct `ORG/REPO` format matching the repository

### One Startup Per Pull Request

Per [.github/CONTRIBUTING.md:42](), each pull request should add exactly **one startup**. This ensures:

- Easier review process for maintainers
- Clearer commit history
- Simpler rollback if issues arise
- Focused discussion on individual submissions

**Anti-pattern**: Submitting multiple unrelated startups in a single PR makes review difficult and increases rejection risk.

Sources: [.github/CONTRIBUTING.md:42]()

---

## Comparison with Alternative Methods

| Aspect | Direct README Edit | YAML Submission | CLI Script |
|--------|-------------------|-----------------|------------|
| **Local setup required** | No | No | Yes (Python 3) |
| **Formatting complexity** | Manual (error-prone) | Simple (structured) | Automated |
| **Alphabetical placement** | Manual verification | Automatic sorting | Automatic sorting |
| **Visual preview** | Immediate (in editor) | After build | After build |
| **Best for** | Quick single additions | Structured submissions | Batch additions |
| **Learning curve** | Low (if familiar with Markdown) | Very low | Medium |

For contributors comfortable with command-line tools, the [add_company.py CLI](#4.4) provides automatic formatting and placement. For those preferring structured data input, the [YAML Submission Method](#4.2) offers simplicity with automatic README generation.

Sources: [.github/CONTRIBUTING.md:17-43]()

---

## Technical Details: README Table Structure

The table begins at [README.md:28]() with column headers:

```markdown
||Category|Company|Description|GitHub Stars|Alternative to|
||:-------|:------|:----------|:----------:|:------------:|
```

### Column Alignment Syntax

- `|:-------|` - Left-aligned text (Category, Company, Description)
- `|:----------:|` - Center-aligned (GitHub Stars badge)
- `|:------------:|` - Center-aligned (Alternative to)

These alignment markers are Markdown table syntax and must not be modified when adding entries.

### Special Characters Handling

When company or competitor names contain special characters, they must be properly escaped in URLs:

```markdown
[SeMI's Weaviate](https://github.com/semi-technologies/weaviate)
```

Sources: [README.md:30-31](), [README.md:121]()

---

## Examples from Actual Submissions

### Example 1: Simple Entry (Single Alternative)

From [README.md:96]():

```markdown
|Digital Signature|[DocuSeal](https://docuseal.co)|Digital Signing Infrastructure|<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)|
```

**Characteristics**:
- Single category entry
- One alternative competitor
- Concise description (25 characters)

### Example 2: Multi-Alternative Entry

From [README.md:76]():

```markdown
|Communication|[Novu](https://novu.co/)|Components and APIs for email, sms, direct and push|<a href=https://github.com/novuhq/novu><img src="https://img.shields.io/github/stars/novuhq/novu?style=social" width=150/></a>|[Courier](https://www.courier.com/), [MagicBell](https://www.magicbell.com/), [Knock](https://knock.app/)|
```

**Characteristics**:
- Three alternative competitors
- Comma-separated links with consistent spacing
- Descriptive product features in description

### Example 3: Complex GitHub Path

From [README.md:121]():

```markdown
|Enterprise Search|[SeMI](https://www.semi.technology/)'s [Weaviate](https://github.com/semi-technologies/weaviate)|Real-time vector search engine|<a href=https://github.com/semi-technologies/weaviate><img src="https://img.shields.io/github/stars/semi-technologies/weaviate?style=social" width=150/></a>|[Google Vertex AI](https://cloud.google.com/vertex-ai), [Algolia](https://www.algolia.com/)
```

**Characteristics**:
- Company name includes possessive (') and product name
- Hyphenated GitHub organization name
- Multiple high-profile alternatives

Sources: [README.md:76](), [README.md:96](), [README.md:121]()

---

## Troubleshooting

### Issue: PR Fails CI Checks

**Cause**: Automated validation may fail if format is incorrect

**Resolution**:
1. Review GitHub Actions logs in PR
2. Verify table syntax using Markdown preview
3. Check that all URLs are accessible
4. Ensure alphabetical order is correct

### Issue: Generated YAML File is Malformed

**Cause**: Special characters in description or URLs not properly formatted

**Resolution**:
1. Avoid unescaped quotes in descriptions
2. Ensure URLs don't contain spaces
3. Check for proper Markdown link syntax: `[Text](URL)`

### Issue: Entry Appears in Wrong Category

**Cause**: Manual placement error or category name mismatch

**Resolution**:
1. Verify category name matches exactly (case-sensitive)
2. Check that entry is positioned alphabetically by company name
3. Search for category in README to find correct section

Sources: [.github/CONTRIBUTING.md:40]()

---

**Related Documentation**:
- For understanding what qualifies for inclusion: [Inclusion Criteria](#4.1)
- For alternative submission methods: [YAML Submission Method](#4.2), [Using add_company.py CLI](#4.4)
- For automated sync mechanics: [README to YAML Workflows](#3.2)
- For Python script internals: [Python Build Scripts](#3.3)

---

# Page: Using add_company.py CLI

# Using add_company.py CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [add_company.py](add_company.py)

</details>



## Purpose and Scope

This page documents the `add_company.py` command-line interface (CLI) script, which provides an interactive method for contributing new entries to the Awesome OSS Alternatives list. The script automates the formatting and insertion process by collecting company information through prompts and directly modifying the `README.md` file.

For other contribution methods, see [YAML Submission Method](#4.2) and [Direct README Edit Method](#4.3). For eligibility requirements, see [Inclusion Criteria](#4.1).

---

## Overview

The `add_company.py` script is a Python-based CLI tool that:
- Collects all required company information through interactive prompts
- Automatically formats entries according to the README table schema
- Generates shields.io badge URLs for GitHub star counts
- Determines correct alphabetical insertion position
- Prevents duplicate entries
- Writes the formatted entry directly to `README.md`

**Sources:** [add_company.py:1-164](), [.github/CONTRIBUTING.md:17-28]()

---

## Prerequisites and Setup

### System Requirements

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | 3.x | Script runtime |
| Git | Any | Repository cloning |
| Text editor | Any | Optional post-edit verification |

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/RunaCapital/awesome-oss-alternatives.git
   ```

2. Navigate to the repository root:
   ```bash
   cd awesome-oss-alternatives
   ```

3. Verify Python is available:
   ```bash
   python3 --version
   ```

No additional dependencies are required—the script uses only Python standard library modules.

**Sources:** [.github/CONTRIBUTING.md:19-24]()

---

## Usage Workflow

### Execution Command

From the repository root directory, execute:

```bash
python3 add_company.py
```

The script launches an interactive session with seven sequential prompts.

**Sources:** [.github/CONTRIBUTING.md:25](), [add_company.py:162-163]()

### Interactive Prompt Sequence

The `add_company_from_command_line()` function implements a counter-based state machine that collects information in the following order:

#### Prompt Sequence Diagram

```mermaid
stateDiagram-v2
    [*] --> count_0
    count_0: "Prompt: company_name"
    count_1: "Prompt: category"
    count_2: "Prompt: description"
    count_3: "Prompt: link"
    count_4: "Prompt: gh_link"
    count_5: "Prompt: alts_names"
    count_6: "Prompt: alts_links"
    
    count_0 --> count_1: "Input collected"
    count_1 --> count_2: "Input collected"
    count_2 --> count_3: "Input collected"
    count_3 --> count_4: "Input collected"
    count_4 --> count_5: "Input collected"
    count_5 --> count_6: "Input collected"
    count_6 --> execute: "All inputs collected"
    
    execute: "Call add_new_company(**args)"
    execute --> result_check
    
    result_check: "Check insertion result"
    result_check --> success: "ok, added!"
    result_check --> duplicate: "This entry already exists"
    
    success --> [*]
    duplicate --> [*]
```

**Sources:** [add_company.py:111-160]()

### Detailed Prompt Specifications

| Count | Variable | Prompt Text | Example Input | Validation |
|-------|----------|-------------|---------------|------------|
| 0 | `company_name` | "Enter the company name.<br/>(e.g Metabase)" | Metabase | None |
| 1 | `category` | "Enter category of the company. May be an existing or a new one.<br/>(e.g Business Intelligence)" | Business Intelligence | None |
| 2 | `description` | "Description of the company.<br/>Keep it short and simple (use one line)" | Open-source analytics platform | None |
| 3 | `link` | "Url to the company's website.<br/>(e.g https://www.metabase.com/)" | https://www.metabase.com/ | None |
| 4 | `gh_link` | "Url of the product's github repo.<br/>(e.g https://github.com/metabase/metabase)" | https://github.com/metabase/metabase | None |
| 5 | `alts_names` | "Names of the company's well-known SaaS competitors.<br/>(e.g for Metabase: PowerBI, DataStudio, Tableau)" | PowerBI, DataStudio, Tableau | Comma-separated |
| 6 | `alts_links` | "Links to the corresponding SaaS competitors.<br/>(e.g for Metabase: https://powerbi.microsoft.com/, ...)" | https://powerbi.microsoft.com/, https://datastudio.google.com/, https://www.tableau.com/ | Comma-separated |

**Important:** The `alts_names` and `alts_links` inputs are automatically split on commas. Ensure the number of names matches the number of links.

**Sources:** [add_company.py:117-154]()

---

## Internal Processing Pipeline

### Component Architecture

```mermaid
graph TB
    CLI["add_company_from_command_line()"]
    CLI -->|"Collects 7 inputs"| ARGS["args dict"]
    
    ARGS -->|"**args"| ADD["add_new_company()"]
    
    ADD --> READ["Read README.md"]
    READ --> PARSE["Parse existing entries"]
    
    PARSE --> EXTRACT_CAT["Extract (category, name) tuples"]
    EXTRACT_CAT --> SORT["Sort check with search_tup"]
    
    SORT --> DUP_CHECK{{"Duplicate?"}}
    DUP_CHECK -->|"Yes"| RETURN_DUP["Return 'This entry already exists'"]
    DUP_CHECK -->|"No"| FIND_POS["Find insert_idx"]
    
    FIND_POS --> FORMAT["create_new_line()"]
    
    FORMAT --> SHIELD["create_shield_link()"]
    FORMAT --> ALTS["create_alternatives_md()"]
    
    SHIELD --> REPO["get_repo_from_url()"]
    ALTS --> MD_LINKS["Format markdown links"]
    
    SHIELD --> LINE["Formatted table row"]
    ALTS --> LINE
    
    LINE --> INSERT["Insert at insert_idx + idx + 2"]
    INSERT --> WRITE["Write README.md"]
    WRITE --> RETURN_OK["Return 'ok, added!'"]
    
    RETURN_DUP --> END[["End"]]
    RETURN_OK --> END
```

**Sources:** [add_company.py:52-108](), [add_company.py:111-160]()

### Function Call Hierarchy

```mermaid
graph TD
    MAIN["__main__"]
    MAIN --> CLI["add_company_from_command_line()"]
    
    CLI --> COLLECT["Collect inputs via input()"]
    CLI --> CALL_ADD["Call add_new_company(**args)"]
    
    CALL_ADD --> READ_FILE["open('README.md', 'r')"]
    CALL_ADD --> PARSE_LOGIC["Parse table structure"]
    CALL_ADD --> CREATE_LINE["create_new_line(...)"]
    CALL_ADD --> WRITE_FILE["open('README.md', 'w')"]
    
    CREATE_LINE --> GET_REPO["get_repo_from_url(gh_link)"]
    CREATE_LINE --> CREATE_SHIELD["create_shield_link(gh_link)"]
    CREATE_LINE --> CREATE_ALTS["create_alternatives_md(names, links)"]
    
    CREATE_SHIELD --> GET_REPO_2["get_repo_from_url(gh_link)"]
    
    PARSE_LOGIC --> FIND_CAT["find_cat = lambda"]
    PARSE_LOGIC --> FIND_NAME["find_name = lambda"]
```

**Sources:** [add_company.py:1-164]()

---

## Formatting Logic

### Helper Function: `get_repo_from_url()`

Extracts the repository identifier from a GitHub URL.

**Implementation:** [add_company.py:7-15]()

**Algorithm:**
1. Find position of `".com/"` in URL
2. Return substring from position + 5 to end
3. Strip trailing slashes

**Example:**
```
Input:  "https://github.com/metabase/metabase"
Output: "metabase/metabase"
```

### Helper Function: `create_shield_link()`

Generates shields.io badge URL for GitHub star count.

**Implementation:** [add_company.py:33-36]()

**Template:**
```
https://img.shields.io/github/stars/{repo}?style=social
```

**Example:**
```
Input:  "https://github.com/metabase/metabase"
Output: "https://img.shields.io/github/stars/metabase/metabase?style=social"
```

### Helper Function: `create_alternatives_md()`

Formats competitor names and links as markdown link list.

**Implementation:** [add_company.py:18-30]()

**Algorithm:**
1. Zip `names` and `links` lists together
2. For each pair, create `[name](link)` markdown
3. Join with `", "` separator

**Example:**
```python
names = ["PowerBI", "DataStudio", "Tableau"]
links = [
    "https://powerbi.microsoft.com/",
    "https://datastudio.google.com/",
    "https://www.tableau.com/"
]
# Output: "[PowerBI](https://powerbi.microsoft.com/), [DataStudio](https://datastudio.google.com/), [Tableau](https://www.tableau.com/)"
```

**Sources:** [add_company.py:18-30]()

### Core Function: `create_new_line()`

Assembles a complete README table row from collected inputs.

**Implementation:** [add_company.py:39-49]()

**Output Format:**
```
{category}|[{company_name}]({link})|{description}|<a href={gh_link}><img src="{shield_url}" width=150/></a>|{alternatives}|
```

**Column Breakdown:**

| Position | Content | Function Used |
|----------|---------|---------------|
| 1 | `category.strip()` | Direct input |
| 2 | `[{company_name}]({link})` | Markdown link |
| 3 | `description.strip()` | Direct input |
| 4 | `<a href={gh_link}><img src="..." width=150/></a>` | `create_shield_link()` |
| 5 | Markdown link list | `create_alternatives_md()` |

**Sources:** [add_company.py:39-49]()

---

## Insertion and Sorting Logic

### README Structure Identification

The `add_new_company()` function locates table boundaries using sentinel strings:

```python
table_start = "|Category|Company|Description|GitHub Stars|Alternative to|\n"
table_end = "<!-- END STARTUP LIST -->\n"
```

**Implementation:** [add_company.py:59-63]()

### Entry Parsing

The script extracts existing entries using lambda functions:

```python
find_name = lambda x: x[x.index("[") + 1 : x.index("]")].strip()
find_cat = lambda x: x[: x.index("|")].strip()
```

**Purpose:** Extract category and company name from each table row for sorting comparison.

**Implementation:** [add_company.py:65-68]()

### Alphabetical Insertion Algorithm

```mermaid
graph TD
    START["Create search_tup = (category, company_name)"]
    START --> LOOP["Iterate categories in reverse"]
    
    LOOP --> COMPARE{{"search_tup == tup?"}}
    COMPARE -->|"Yes"| DUP["Return 'This entry already exists'"]
    COMPARE -->|"No"| GT{{"search_tup > tup?"}}
    
    GT -->|"Yes"| FOUND["Set insert_idx = len(categories) - i"]
    GT -->|"No"| CONTINUE["Continue loop"]
    
    CONTINUE --> LOOP
    FOUND --> INSERT["Insert at insert_idx + idx + 2"]
    INSERT --> END["Write file"]
    
    DUP --> ABORT["Abort without writing"]
```

**Implementation:** [add_company.py:70-86]()

**Sorting Rules:**
1. Primary sort: Category (alphabetical)
2. Secondary sort: Company name (alphabetical)
3. Python tuple comparison handles both levels automatically

**Insertion Position Calculation:**
- `idx` = line number of table header
- `idx + 2` = first data row (skip header and separator line)
- `insert_idx` = offset within data rows
- Final position = `insert_idx + idx + 2`

**Sources:** [add_company.py:70-86]()

---

## File Modification Process

### Read-Modify-Write Sequence

```mermaid
sequenceDiagram
    participant Script as "add_company.py"
    participant FS as "File System"
    participant README as "README.md"
    
    Script->>FS: open("README.md", "r", encoding="utf-8")
    FS->>Script: Return file handle
    Script->>README: f.readlines()
    README->>Script: List of lines (all)
    Script->>Script: Close file handle
    
    Script->>Script: Parse table structure
    Script->>Script: Find insertion position
    Script->>Script: Create formatted line
    Script->>Script: all.insert(position, new_line)
    
    Script->>FS: open("README.md", "w", encoding="utf-8")
    FS->>Script: Return file handle
    Script->>README: f.writelines(all)
    Script->>Script: Close file handle
```

**Implementation:** [add_company.py:56-106]()

**Safety Features:**
- Reads entire file before modification
- Validates insertion position before writing
- Uses UTF-8 encoding to preserve special characters
- Atomic write (entire file replaced)

**Sources:** [add_company.py:56-106]()

---

## Output and Verification

### Success Response

Upon successful insertion, the script outputs:
```
ok, added!
```

**Implementation:** [add_company.py:108]()

### Duplicate Detection

If an entry with the same category and company name already exists:
```
This entry already exists
```

**Implementation:** [add_company.py:76]()

### Post-Execution Verification

After running the script:

1. **Check Git Status:**
   ```bash
   git diff README.md
   ```
   Verify the new entry appears in the correct alphabetical position.

2. **Verify Formatting:**
   - Table alignment preserved
   - Shield badge URL correctly formatted
   - Alternative links properly comma-separated

3. **Create Pull Request:**
   ```bash
   git add README.md
   git commit -m "Add [Company Name] to [Category]"
   git push origin your-branch-name
   ```

**Sources:** [.github/CONTRIBUTING.md:28]()

---

## Limitations and Considerations

### Current Limitations

| Limitation | Impact | Workaround |
|------------|--------|------------|
| No input validation | Invalid URLs accepted | Manual verification before commit |
| No category suggestions | Typos create duplicate categories | Check existing categories first |
| Hardcoded file path | Must run from repo root | Use absolute path or `cd` to root |
| No YAML generation | Only modifies README | Automation workflows generate YAML on merge |
| Comma-only separator | Competitors with commas in name fail | Manual edit after generation |
| No undo functionality | File immediately modified | Use `git checkout README.md` to revert |

### Design Notes

**Commented Code:** Lines 89-103 contain commented YAML generation logic, suggesting the script originally created both README and YAML files. This functionality was removed to simplify the contribution flow and rely on automated synchronization.

**Sources:** [add_company.py:89-103]()

### Best Practices

1. **Prepare Information:** Collect all 7 pieces of information before running the script
2. **Check Existing Entries:** Review README to ensure no duplicate and verify category spelling
3. **Verify Criteria:** Confirm company meets inclusion requirements (see [Inclusion Criteria](#4.1))
4. **Test URLs:** Ensure all URLs are valid and publicly accessible
5. **Match Counts:** Ensure `alts_names` and `alts_links` have equal counts
6. **Review Output:** Check `git diff` before committing

**Sources:** [.github/CONTRIBUTING.md:42]()

---

## Example Session

### Complete Interaction Flow

```
$ python3 add_company.py
Enter the company name.
(e.g Metabase)
: Plausible

----------------------------------------------------------------------------------------------------
Enter category of the company. May be an existing or a new one.
(e.g Business Intelligence)
: Product Analytics

----------------------------------------------------------------------------------------------------
Description of the company.
Keep it short and simple (use one line)
: Lightweight and privacy-friendly web analytics

----------------------------------------------------------------------------------------------------
Url to the company's website.
(e.g https://www.metabase.com/)
: https://plausible.io/

----------------------------------------------------------------------------------------------------
Url of the product's github repo.
(e.g https://github.com/metabase/metabase)
: https://github.com/plausible/analytics

----------------------------------------------------------------------------------------------------
Names of the company's well-known SaaS competitors.
(e.g for Metabase: PowerBI, DataStudio, Tableau)
: Google Analytics, Matomo Cloud

----------------------------------------------------------------------------------------------------
Links to the corresponding SaaS competitors.
(e.g for Metabase: https://powerbi.microsoft.com/, https://datastudio.google.com/, https://www.tableau.com/)
: https://analytics.google.com/, https://www.matomo.cloud/

----------------------------------------------------------------------------------------------------
ok, added!
```

### Generated Table Row

```markdown
Product Analytics|[Plausible](https://plausible.io/)|Lightweight and privacy-friendly web analytics|<a href=https://github.com/plausible/analytics><img src="https://img.shields.io/github/stars/plausible/analytics?style=social" width=150/></a>|[Google Analytics](https://analytics.google.com/), [Matomo Cloud](https://www.matomo.cloud/)|
```

**Sources:** [add_company.py:111-160](), [add_company.py:39-49]()

---

## Related Tools and Workflows

This CLI script is one of three contribution methods:

- **YAML Submission:** See [YAML Submission Method](#4.2) for creating `.yaml` files in `submissions/` directory
- **Direct Edit:** See [Direct README Edit Method](#4.3) for manual table editing
- **Automated Sync:** After PR merge, GitHub Actions workflows synchronize README ↔ YAML (see [Automation & Synchronization System](#3))

The choice of method depends on contributor preference:
- **CLI Script:** Fastest for contributors comfortable with command line
- **YAML Submission:** Best for contributors who prefer structured data formats
- **Direct Edit:** Most accessible for contributors using GitHub web interface

**Sources:** [.github/CONTRIBUTING.md:1-45]()

---

# Page: Website & Deployment

# Website & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [website/docusaurus.config.js](website/docusaurus.config.js)

</details>



## Purpose and Scope

This document describes the website generation and deployment system for the Awesome OSS Alternatives repository. It covers how the Docusaurus static site is built from the repository content and automatically deployed to GitHub Pages when changes are pushed to the main branch.

For detailed information about the Docusaurus configuration settings, see [Docusaurus Configuration](#5.1). For the deployment workflow implementation, see [Deployment Workflow](#5.2).

The automation workflows that update the README.md content consumed by the website are documented in [Automation & Synchronization System](#3).

## Architecture Overview

The website deployment system consists of two primary components:

1. **Docusaurus Static Site Generator** - Configured in `website/docusaurus.config.js`, this generates a static HTML/CSS/JavaScript site from markdown content
2. **GitHub Actions Deployment Pipeline** - Defined in `.github/workflows/deploy.yml`, this automatically builds and publishes the site to GitHub Pages on every push to main

The website serves as a public-facing interface to the repository's curated list, providing enhanced navigation, search functionality, and a more polished user experience compared to the raw README.md file.

**Sources:** [.github/workflows/deploy.yml:1-45](), [website/docusaurus.config.js:1-137]()

## Deployment Architecture

The following diagram illustrates the deployment architecture and how components interact:

```mermaid
graph TD
    subgraph "Git Repository"
        Main["main branch"]
        README["README.md<br/>(Data Source)"]
        WebsiteDir["website/ directory"]
        DeployWorkflow[".github/workflows/<br/>deploy.yml"]
        DocConfig["website/<br/>docusaurus.config.js"]
    end
    
    subgraph "GitHub Actions Runner"
        Trigger["Push Event Trigger"]
        Checkout["actions/checkout@v2"]
        NodeSetup["actions/setup-node@v3<br/>Node.js 18"]
        NpmInstall["npm install"]
        NpmBuild["npm run build"]
        BuildOutput["website/build/<br/>(Static Files)"]
    end
    
    subgraph "Deployment Action"
        GHPages["peaceiris/actions-gh-pages@v3"]
        GHPBranch["gh-pages branch"]
    end
    
    subgraph "GitHub Pages Service"
        LiveSite["https://runacapital.github.io/<br/>awesome-oss-alternatives/"]
    end
    
    Main -->|"push event"| Trigger
    Trigger -->|"executes"| DeployWorkflow
    DeployWorkflow -->|"step 1"| Checkout
    Checkout -->|"clones"| WebsiteDir
    Checkout -->|"clones"| DocConfig
    Checkout -->|"clones"| README
    
    Checkout -->|"step 2"| NodeSetup
    NodeSetup -->|"step 3"| NpmInstall
    NpmInstall -->|"installs from<br/>package-lock.json"| WebsiteDir
    
    NpmInstall -->|"step 4"| NpmBuild
    DocConfig -->|"configuration"| NpmBuild
    README -->|"content source"| NpmBuild
    NpmBuild -->|"generates"| BuildOutput
    
    BuildOutput -->|"step 5"| GHPages
    GHPages -->|"publishes to"| GHPBranch
    GHPBranch -->|"served by"| LiveSite
```

**Sources:** [.github/workflows/deploy.yml:1-45](), [website/docusaurus.config.js:8-21]()

## Deployment Workflow Components

The deployment process is defined in the `deploy` job within `.github/workflows/deploy.yml`. The workflow consists of five sequential steps:

| Step | Action/Command | Purpose | Key Configuration |
|------|---------------|---------|-------------------|
| 1 | `actions/checkout@v2` | Clone repository content | Default settings |
| 2 | `actions/setup-node@v3` | Install Node.js runtime | `node-version: 18`<br/>`cache: npm` |
| 3 | `npm install` | Install dependencies | Working directory: `website/` |
| 4 | `npm run build` | Generate static site | Executes Docusaurus build |
| 5 | `peaceiris/actions-gh-pages@v3` | Publish to GitHub Pages | `publish_dir: ./website/build` |

All steps execute with `working-directory: website` except the final deployment step, which requires the repository root context.

**Sources:** [.github/workflows/deploy.yml:10-44]()

## Docusaurus Site Configuration

The `docusaurus.config.js` file defines the static site configuration. Key settings include:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `title` | "Awesome OSS Alternatives" | Site title and browser tab text |
| `tagline` | "Open-source alternatives to well-known SaaS products" | Homepage subtitle |
| `url` | "https://runacapital.github.io" | Production domain |
| `baseUrl` | "/awesome-oss-alternatives/" | URL path prefix |
| `organizationName` | "RunaCapital" | GitHub organization |
| `projectName` | "awesome-oss-atlernatives" | GitHub repository name |
| `onBrokenLinks` | "throw" | Build fails on broken links |

The configuration uses the Docusaurus "classic" preset which enables docs, blog, and theme functionality.

**Sources:** [website/docusaurus.config.js:8-22](), [website/docusaurus.config.js:31-55]()

## Deployment Trigger and Conditions

The deployment workflow executes automatically on specific Git events:

```mermaid
stateDiagram-v2
    [*] --> PushDetected: "git push to main branch"
    PushDetected --> WorkflowTriggered: "deploy.yml activated"
    WorkflowTriggered --> RunnerStarted: "ubuntu-latest runner allocated"
    RunnerStarted --> CheckoutCode: "actions/checkout@v2"
    CheckoutCode --> SetupNode: "actions/setup-node@v3"
    SetupNode --> InstallDeps: "npm install (website/)"
    InstallDeps --> BuildSite: "npm run build (website/)"
    BuildSite --> DeployCheck: "Build successful?"
    DeployCheck --> PublishPages: "Yes - peaceiris/actions-gh-pages@v3"
    DeployCheck --> FailedBuild: "No - workflow fails"
    PublishPages --> UpdateGHPages: "Push to gh-pages branch"
    UpdateGHPages --> LiveUpdate: "GitHub Pages rebuilds site"
    LiveUpdate --> [*]: "Site live at baseUrl"
    FailedBuild --> [*]: "Deployment blocked"
```

The workflow is configured with `on.push.branches: [main]`, meaning it only executes when commits are pushed directly to the main branch or when pull requests are merged into main. Pushes to other branches do not trigger deployment.

**Sources:** [.github/workflows/deploy.yml:3-8]()

## Build Artifact Flow

The following diagram traces how the website build artifact is generated and published:

```mermaid
graph LR
    subgraph "Source Content"
        MD["README.md"]
        Docs["website/docs/"]
        Blog["website/blog/"]
        Static["website/static/"]
        Config["docusaurus.config.js"]
        Package["package.json<br/>package-lock.json"]
    end
    
    subgraph "Build Process"
        NodeModules["node_modules/<br/>(npm install)"]
        Docusaurus["Docusaurus Builder<br/>(npm run build)"]
        BuildDir["website/build/"]
    end
    
    subgraph "Deployment"
        GHPagesAction["peaceiris/actions-gh-pages@v3"]
        GHPagesBranch["gh-pages branch<br/>(orphan branch)"]
    end
    
    subgraph "Hosting"
        GitHubPages["GitHub Pages Service"]
        LiveURL["https://runacapital.github.io/<br/>awesome-oss-alternatives/"]
    end
    
    Package -->|"dependencies"| NodeModules
    NodeModules -->|"provides tools"| Docusaurus
    
    Config -->|"site settings"| Docusaurus
    MD -->|"content"| Docusaurus
    Docs -->|"content"| Docusaurus
    Blog -->|"content"| Docusaurus
    Static -->|"assets"| Docusaurus
    
    Docusaurus -->|"generates"| BuildDir
    
    BuildDir -->|"publish_dir parameter"| GHPagesAction
    GHPagesAction -->|"force pushes"| GHPagesBranch
    
    GHPagesBranch -->|"auto-detected"| GitHubPages
    GitHubPages -->|"serves at"| LiveURL
```

The `website/build/` directory contains the complete static site output but is not committed to the repository (it's gitignored). The `peaceiris/actions-gh-pages@v3` action publishes this directory to the `gh-pages` branch, which GitHub Pages automatically detects and serves.

**Sources:** [.github/workflows/deploy.yml:28-44](), [website/docusaurus.config.js:11-12]()

## GitHub Pages Publishing Configuration

The deployment uses the `peaceiris/actions-gh-pages@v3` GitHub Action with the following parameters:

```yaml
github_token: ${{ secrets.GITHUB_TOKEN }}
publish_dir: ./website/build
user_name: github-actions[bot]
user_email: 41898282+github-actions[bot]@users.noreply.github.com
```

The `publish_dir` parameter specifies the relative path from the repository root (not the working directory). The workflow uses the GitHub Actions bot account for commit authorship, which appears in the `gh-pages` branch commit history.

The `GITHUB_TOKEN` is automatically provided by GitHub Actions and requires no manual configuration. It has the necessary permissions to push to the `gh-pages` branch.

**Sources:** [.github/workflows/deploy.yml:32-44]()

## Node.js and Dependency Management

The workflow uses Node.js 18 with npm caching enabled to optimize build times:

```yaml
- uses: actions/setup-node@v3
  with:
    node-version: 18
    cache: npm
    cache-dependency-path: ./website/package-lock.json
```

The `cache: npm` setting instructs the action to cache the `node_modules/` directory based on the hash of `website/package-lock.json`. Subsequent workflow runs reuse the cached dependencies if the lockfile hasn't changed, significantly reducing the `npm install` step duration.

**Sources:** [.github/workflows/deploy.yml:19-23]()

## Relationship to Content Synchronization

The deployment workflow operates independently of the data synchronization workflows described in [Automation & Synchronization System](#3). The deployment workflow:

- Does **not** modify `README.md` or YAML files
- Does **not** trigger on YAML or README changes specifically
- Triggers on **any** push to main, including commits from synchronization workflows

This creates a deployment chain:

```mermaid
sequenceDiagram
    participant User
    participant YAML as "submissions/*.yaml"
    participant SyncWorkflow as "YAML→README Workflow"
    participant README as "README.md"
    participant DeployWorkflow as "deploy.yml"
    participant Site as "GitHub Pages"
    
    User->>YAML: "Merge PR with new YAML"
    YAML->>SyncWorkflow: "Triggers (push_to_yaml.yaml)"
    SyncWorkflow->>README: "Regenerates via build_readme.py"
    README->>DeployWorkflow: "Triggers (push to main)"
    DeployWorkflow->>Site: "Rebuilds and deploys"
    Site-->>User: "Updated list visible"
```

When a contributor's YAML submission is merged, the `push_to_yaml.yaml` workflow regenerates `README.md`, which then triggers the deployment workflow as a secondary effect.

**Sources:** [.github/workflows/deploy.yml:3-8]()

## Navigation and Theme Configuration

The Docusaurus theme configuration defines the navbar and footer structure:

**Navbar Items:**
- "List" - Links to `/docs/intro` (the main documentation)
- "About" - Links to `/about` page
- "Blog" - Links to `/blog` section
- "GitHub" - External link to repository

**Footer Sections:**
- "Docs" - Tutorial links
- "Community" - Stack Overflow, Discord, Twitter (placeholder links)
- "More" - Blog and GitHub links

The footer includes a copyright notice: `Copyright © ${new Date().getFullYear()} Igor Kotua`

**Sources:** [website/docusaurus.config.js:57-131]()

## Search Integration

The website includes local search functionality via the `@cmfcmf/docusaurus-search-local` plugin:

```javascript
plugins: [require.resolve("@cmfcmf/docusaurus-search-local")],
```

This plugin generates a client-side search index during the build process, enabling users to search the documentation without requiring an external search service. The search index is built from all markdown content in the docs and blog directories.

**Sources:** [website/docusaurus.config.js:133]()

## Working Directory Configuration

The deployment workflow sets a default working directory for all steps:

```yaml
defaults:
  run:
    working-directory: website
```

This means all `run` commands execute in the `website/` subdirectory unless explicitly overridden. However, GitHub Actions like `actions/checkout@v2` and `peaceiris/actions-gh-pages@v3` always execute in the repository root regardless of this setting.

The `peaceiris/actions-gh-pages@v3` action requires paths relative to the repository root, which is why `publish_dir` is specified as `./website/build` rather than just `./build`.

**Sources:** [.github/workflows/deploy.yml:14-16](), [.github/workflows/deploy.yml:37]()

## Deployment Authentication

The workflow uses the automatically-provided `GITHUB_TOKEN` secret for authentication:

```yaml
github_token: ${{ secrets.GITHUB_TOKEN }}
```

This token is automatically generated by GitHub Actions for each workflow run and has repository-scoped permissions. No manual secret configuration is required. The token permits:

- Reading repository content
- Writing to the `gh-pages` branch
- Triggering GitHub Pages rebuilds

The token expires after the workflow completes and cannot be used outside the workflow context.

**Sources:** [.github/workflows/deploy.yml:35]()

---

# Page: Docusaurus Configuration

# Docusaurus Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [website/docusaurus.config.js](website/docusaurus.config.js)

</details>



## Purpose and Scope

This document details the Docusaurus static site generator configuration located in [website/docusaurus.config.js](). It covers site metadata, navigation structure, theme settings, plugin configuration, and how these settings translate to the deployed website at https://runacapital.github.io/awesome-oss-alternatives/. 

For information about the deployment workflow that builds and publishes this site, see [Deployment Workflow](#5.2).

---

## Configuration File Structure

The Docusaurus configuration exports a single configuration object conforming to the `@docusaurus/types` Config interface [website/docusaurus.config.js:7-8](). The configuration is organized into several top-level sections: site metadata, deployment settings, internationalization, presets, theme configuration, and plugins.

```mermaid
graph TD
    config["config object<br/>(module.exports)"]
    
    config --> metadata["Site Metadata"]
    config --> deployment["GitHub Pages Config"]
    config --> i18n["i18n Settings"]
    config --> presets["presets[]"]
    config --> themeConfig["themeConfig"]
    config --> plugins["plugins[]"]
    
    metadata --> title["title"]
    metadata --> tagline["tagline"]
    metadata --> url["url"]
    metadata --> baseUrl["baseUrl"]
    metadata --> favicon["favicon"]
    metadata --> onBrokenLinks["onBrokenLinks"]
    
    deployment --> organizationName["organizationName"]
    deployment --> projectName["projectName"]
    deployment --> trailingSlash["trailingSlash"]
    
    presets --> classic["classic preset"]
    classic --> docs["docs config"]
    classic --> blog["blog config"]
    classic --> theme["theme config"]
    
    themeConfig --> navbar["navbar"]
    themeConfig --> footer["footer"]
    themeConfig --> prism["prism"]
    
    navbar --> navItems["items[]"]
    navbar --> navTitle["title"]
    
    footer --> footerLinks["links[]"]
    footer --> copyright["copyright"]
    footer --> footerStyle["style"]
    
    plugins --> searchPlugin["@cmfcmf/docusaurus-search-local"]
```

**Sources:** [website/docusaurus.config.js:8-136]()

---

## Site Metadata Configuration

The core site identity is defined through metadata fields at the top level of the configuration object:

| Field | Value | Purpose |
|-------|-------|---------|
| `title` | "Awesome OSS Alternatives" | Browser tab title, navbar branding |
| `tagline` | "Open-source alternatives to well-known SaaS products" | Subtitle displayed on homepage |
| `url` | "https://runacapital.github.io" | Production domain |
| `baseUrl` | "/awesome-oss-alternatives/" | Path prefix for GitHub Pages deployment |
| `favicon` | "img/favicon.ico" | Browser tab icon |
| `onBrokenLinks` | "throw" | Build fails if broken links detected |
| `onBrokenMarkdownLinks` | "warn" | Logs warnings for broken markdown links |

The combination of `url` and `baseUrl` produces the final site URL: `https://runacapital.github.io/awesome-oss-alternatives/` [website/docusaurus.config.js:11-15]().

**Sources:** [website/docusaurus.config.js:9-15]()

---

## GitHub Pages Deployment Settings

Docusaurus includes GitHub-specific configuration for automated deployment:

```javascript
organizationName: "RunaCapital"      // GitHub organization
projectName: "awesome-oss-atlernatives"  // Repository name (note: typo in original)
trailingSlash: false                 // URL format preference
```

These settings are consumed by the deployment workflow and affect canonical URL generation. Note that `projectName` contains a typo ("atlernatives" vs "alternatives"), but this does not affect functionality as the actual repository path is controlled by the deployment workflow [website/docusaurus.config.js:19-21]().

**Sources:** [website/docusaurus.config.js:17-21]()

---

## Internationalization Configuration

The site is configured for English-only localization [website/docusaurus.config.js:26-29]():

```javascript
i18n: {
  defaultLocale: "en",
  locales: ["en"]
}
```

This setting affects HTML `lang` attributes and provides the framework for future multi-language support, though currently only English is enabled.

**Sources:** [website/docusaurus.config.js:26-29]()

---

## Classic Preset Configuration

Docusaurus uses the "classic" preset, which bundles three major features: docs, blog, and theme [website/docusaurus.config.js:31-55]().

```mermaid
graph LR
    preset["classic preset"]
    
    preset --> docsConfig["docs configuration"]
    preset --> blogConfig["blog configuration"]
    preset --> themeConfig["theme configuration"]
    
    docsConfig --> sidebarPath["sidebarPath:<br/>./sidebars.js"]
    docsConfig --> editUrlDocs["editUrl:<br/>tree/main/website/docs/"]
    
    blogConfig --> showReadingTime["showReadingTime: true"]
    blogConfig --> editUrlBlog["editUrl:<br/>tree/main/website/blog/"]
    
    themeConfig --> customCss["customCss:<br/>./src/css/custom.css"]
```

### Docs Configuration

The docs feature enables documentation pages with auto-generated sidebar navigation [website/docusaurus.config.js:36-42]():

- `sidebarPath`: Points to [./sidebars.js]() which defines navigation structure
- `editUrl`: Adds "Edit this page" links pointing to `https://github.com/RunaCapital/awesome-oss-alternatives/tree/main/website/docs/`

### Blog Configuration  

The blog feature provides chronological content with reading time estimates [website/docusaurus.config.js:43-49]():

- `showReadingTime`: Displays estimated reading duration on blog posts
- `editUrl`: Adds "Edit this page" links pointing to `https://github.com/RunaCapital/awesome-oss-alternatives/tree/main/website/blog/`

### Theme Configuration

The theme is customized via a CSS file [website/docusaurus.config.js:50-52]():

- `customCss`: Loads [./src/css/custom.css]() for visual styling overrides

**Sources:** [website/docusaurus.config.js:31-55]()

---

## Navigation Bar Configuration

The navbar appears at the top of every page and is defined in `themeConfig.navbar` [website/docusaurus.config.js:60-81]():

```mermaid
graph TD
    navbar["navbar configuration"]
    
    navbar --> navbarTitle["title:<br/>'Awesome OSS Alternatives'"]
    navbar --> items["items[]"]
    
    items --> docLink["List link"]
    items --> aboutLink["About link"]
    items --> blogLink["Blog link"]
    items --> githubLink["GitHub link"]
    
    docLink --> docType["type: 'doc'"]
    docLink --> docId["docId: 'intro'"]
    docLink --> docPos["position: 'left'"]
    docLink --> docLabel["label: 'List'"]
    
    aboutLink --> aboutTo["to: '/about'"]
    aboutLink --> aboutPos["position: 'left'"]
    
    blogLink --> blogTo["to: '/blog'"]
    blogLink --> blogPos["position: 'left'"]
    
    githubLink --> ghHref["href: GitHub repo"]
    githubLink --> ghPos["position: 'right'"]
```

### Navigation Items

The navbar contains four navigation items:

| Label | Type | Target | Position | Purpose |
|-------|------|--------|----------|---------|
| "List" | doc | intro | left | Links to main documentation starting at `intro` page |
| "About" | page | /about | left | Links to about page |
| "Blog" | page | /blog | left | Links to blog index |
| "GitHub" | external | repository URL | right | Links to source repository |

The commented-out `logo` configuration [website/docusaurus.config.js:62-65]() suggests a logo was planned but not implemented.

**Sources:** [website/docusaurus.config.js:60-81]()

---

## Footer Configuration

The footer appears at the bottom of every page with a dark theme [website/docusaurus.config.js:82-126]():

### Footer Structure

```mermaid
graph TD
    footer["footer configuration"]
    
    footer --> style["style: 'dark'"]
    footer --> links["links[]"]
    footer --> copyright["copyright"]
    
    links --> docsSection["Docs section"]
    links --> communitySection["Community section"]
    links --> moreSection["More section"]
    
    docsSection --> tutorialLink["Tutorial link"]
    
    communitySection --> soLink["Stack Overflow"]
    communitySection --> discordLink["Discord"]
    communitySection --> twitterLink["Twitter"]
    
    moreSection --> blogFooterLink["Blog link"]
    moreSection --> githubFooterLink["GitHub link"]
    
    copyright --> copyrightText["Copyright © year<br/>Igor Kotua"]
```

### Footer Content

The footer is organized into three columns:

**Docs Column:**
- Tutorial link → `/docs/intro`

**Community Column** (appears to contain default Docusaurus community links):
- Stack Overflow → https://stackoverflow.com/questions/tagged/docusaurus
- Discord → https://discordapp.com/invite/docusaurus  
- Twitter → https://twitter.com/docusaurus

**More Column:**
- Blog → `/blog`
- GitHub → https://github.com/facebook/docusaurus

**Note:** The Community and More column links [website/docusaurus.config.js:94-123]() point to generic Docusaurus resources rather than project-specific resources. This appears to be default scaffolding that has not been customized.

The copyright notice displays dynamically: `Copyright © ${new Date().getFullYear()} Igor Kotua` [website/docusaurus.config.js:125]().

**Sources:** [website/docusaurus.config.js:82-126]()

---

## Code Syntax Highlighting

Prism configuration controls code block styling with separate themes for light and dark modes [website/docusaurus.config.js:127-130]():

```javascript
prism: {
  theme: lightCodeTheme,        // prism-react-renderer/themes/github
  darkTheme: darkCodeTheme      // prism-react-renderer/themes/dracula
}
```

These themes are imported from `prism-react-renderer` [website/docusaurus.config.js:4-5]() and provide syntax highlighting for code blocks in documentation and blog posts.

**Sources:** [website/docusaurus.config.js:4-5](), [website/docusaurus.config.js:127-130]()

---

## Search Plugin

The configuration includes a single plugin for local search functionality [website/docusaurus.config.js:133]():

```javascript
plugins: [require.resolve("@cmfcmf/docusaurus-search-local")]
```

This plugin (`@cmfcmf/docusaurus-search-local`) enables client-side search without requiring external search services. It indexes all documentation and blog content during the build process.

**Sources:** [website/docusaurus.config.js:133]()

---

## Configuration to Deployed Site Mapping

The following diagram illustrates how configuration elements manifest in the deployed website:

```mermaid
graph TB
    subgraph "docusaurus.config.js"
        titleConfig["title:<br/>'Awesome OSS Alternatives'"]
        taglineConfig["tagline:<br/>'Open-source alternatives...'"]
        navbarConfig["navbar.items"]
        footerConfig["footer.links"]
        docsConfig["presets.docs"]
        blogConfig["presets.blog"]
        searchConfig["plugins: search-local"]
        baseUrlConfig["baseUrl:<br/>'/awesome-oss-alternatives/'"]
    end
    
    subgraph "Deployed Website"
        browserTab["Browser tab title"]
        homepage["Homepage heading"]
        topNav["Top navigation bar"]
        bottomFooter["Bottom footer"]
        docPages["Documentation pages"]
        blogPages["Blog pages"]
        searchBar["Search functionality"]
        urlPath["URL path structure"]
    end
    
    titleConfig --> browserTab
    titleConfig --> topNav
    taglineConfig --> homepage
    navbarConfig --> topNav
    footerConfig --> bottomFooter
    docsConfig --> docPages
    blogConfig --> blogPages
    searchConfig --> searchBar
    baseUrlConfig --> urlPath
```

**Sources:** [website/docusaurus.config.js:8-136]()

---

## Build-Time vs Runtime Usage

The configuration file is consumed during different phases:

| Phase | Configuration Sections Used | Purpose |
|-------|---------------------------|---------|
| Build time | `presets`, `plugins`, `baseUrl`, `url` | Generate static HTML, process content, configure paths |
| Runtime (client) | `themeConfig`, `title`, `tagline` | Render navigation, theme, interactive elements |
| Deployment | `organizationName`, `projectName`, `baseUrl` | Configure GitHub Pages publishing |

The configuration is read by the Docusaurus build process (invoked via `npm run build` in [.github/workflows/deploy.yml:28]()) which generates static HTML/CSS/JS files to the `./website/build` directory [.github/workflows/deploy.yml:37]().

**Sources:** [website/docusaurus.config.js:8-136](), [.github/workflows/deploy.yml:25-37]()

---

# Page: Deployment Workflow

# Deployment Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [website/docusaurus.config.js](website/docusaurus.config.js)

</details>



## Purpose and Scope

This document details the automated deployment pipeline that publishes the Awesome OSS Alternatives website to GitHub Pages. The workflow is defined in [.github/workflows/deploy.yml]() and executes whenever changes are pushed to the main branch. It transforms the repository's README.md content into a static Docusaurus website and publishes it to the `gh-pages` branch.

For information about the Docusaurus site configuration itself (metadata, navigation, themes), see [Docusaurus Configuration](#5.1).

---

## Workflow Overview

The deployment workflow operates as a single-job GitHub Actions pipeline that:

1. Checks out the repository code
2. Configures the Node.js 18 runtime environment
3. Installs npm dependencies from the `website/` directory
4. Builds the Docusaurus static site
5. Publishes the build output to GitHub Pages

The workflow is triggered exclusively by push events to the `main` branch [.github/workflows/deploy.yml:3-8]().

```mermaid
graph TB
    PushMain["Push to main branch"]
    TriggerWorkflow["deploy.yml triggered"]
    CheckoutCode["actions/checkout@v2<br/>Clone repository"]
    SetupNode["actions/setup-node@v3<br/>Node.js 18 + npm cache"]
    InstallDeps["npm install<br/>website/ directory"]
    BuildSite["npm run build<br/>Generate static files"]
    DeployPages["peaceiris/actions-gh-pages@v3<br/>Publish to gh-pages branch"]
    LiveSite["GitHub Pages site live<br/>https://runacapital.github.io/awesome-oss-alternatives/"]
    
    PushMain --> TriggerWorkflow
    TriggerWorkflow --> CheckoutCode
    CheckoutCode --> SetupNode
    SetupNode --> InstallDeps
    InstallDeps --> BuildSite
    BuildSite --> DeployPages
    DeployPages --> LiveSite
```

**Sources:** [.github/workflows/deploy.yml:1-44]()

---

## Trigger Configuration

The workflow uses the `on.push` trigger with branch filtering to execute only when commits are pushed to the `main` branch:

| Trigger Type | Branch Filter | Purpose |
|--------------|---------------|---------|
| `push` | `main` | Deploy production changes only from the main branch |

This configuration prevents deployment from feature branches or pull requests, ensuring only reviewed and merged content reaches the public website [.github/workflows/deploy.yml:3-8]().

**Sources:** [.github/workflows/deploy.yml:3-8]()

---

## Job Execution Environment

The `deploy` job runs on the `ubuntu-latest` GitHub-hosted runner with a custom working directory configuration:

```mermaid
graph LR
    Runner["ubuntu-latest runner"]
    WorkingDir["defaults.run.working-directory<br/>= website"]
    NpmInstall["npm install"]
    NpmBuild["npm run build"]
    
    Runner --> WorkingDir
    WorkingDir --> NpmInstall
    WorkingDir --> NpmBuild
```

The `defaults.run.working-directory: website` setting [.github/workflows/deploy.yml:14-16]() ensures all subsequent `run` commands execute within the `website/` subdirectory, where the Docusaurus project files reside. This eliminates the need to prefix each command with directory navigation.

**Sources:** [.github/workflows/deploy.yml:11-16]()

---

## Deployment Steps Breakdown

The workflow consists of six discrete steps executed sequentially:

### Step 1: Repository Checkout

```yaml
- uses: actions/checkout@v2
```

The `actions/checkout@v2` action clones the repository at the commit SHA that triggered the workflow [.github/workflows/deploy.yml:18](). This provides access to both the Docusaurus source files in `website/` and the README.md content that serves as the site's data source.

### Step 2: Node.js Environment Setup

```yaml
- uses: actions/setup-node@v3
  with:
    node-version: 18
    cache: npm
    cache-dependency-path: ./website/package-lock.json
```

This step configures the Node.js runtime with three critical parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `node-version` | 18 | Installs Node.js version 18 (required by Docusaurus v2) |
| `cache` | npm | Enables npm package caching to speed up subsequent runs |
| `cache-dependency-path` | `./website/package-lock.json` | Specifies the lock file for cache key generation |

The npm cache mechanism [.github/workflows/deploy.yml:22-23]() stores downloaded packages between workflow runs, significantly reducing dependency installation time.

### Step 3: Dependency Installation

```yaml
- name: Install dependencies
  run: npm install
```

Executes `npm install` within the `website/` directory [.github/workflows/deploy.yml:25-26](), installing all dependencies declared in `website/package.json`. This includes Docusaurus core packages, plugins (such as `@cmfcmf/docusaurus-search-local`), and theme dependencies.

### Step 4: Static Site Generation

```yaml
- name: Build website
  run: npm run build
```

The `npm run build` command [.github/workflows/deploy.yml:27-28]() invokes Docusaurus's production build process, which:

- Processes markdown files from `website/docs/` (including the auto-generated content from README.md)
- Applies theme configurations from [website/docusaurus.config.js:50-55]()
- Generates optimized static HTML, CSS, and JavaScript bundles
- Outputs the complete site to `website/build/`

### Step 5: GitHub Pages Deployment

```yaml
- name: Deploy to GitHub Pages
  uses: peaceiris/actions-gh-pages@v3
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    publish_dir: ./website/build
    user_name: github-actions[bot]
    user_email: 41898282+github-actions[bot]@users.noreply.github.com
```

The `peaceiris/actions-gh-pages@v3` action [.github/workflows/deploy.yml:32-44]() handles the GitHub Pages publishing mechanism:

```mermaid
graph TB
    BuildOutput["./website/build/<br/>Static site files"]
    GhPagesAction["peaceiris/actions-gh-pages@v3"]
    GhPagesBranch["gh-pages branch"]
    CommitFiles["Commit static files<br/>Author: github-actions[bot]"]
    PushBranch["Force push to gh-pages"]
    GhPagesService["GitHub Pages service<br/>Serves site at configured URL"]
    
    BuildOutput --> GhPagesAction
    GhPagesAction --> CommitFiles
    CommitFiles --> GhPagesBranch
    GhPagesBranch --> PushBranch
    PushBranch --> GhPagesService
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `github_token` | `${{ secrets.GITHUB_TOKEN }}` | Authenticates the push to the gh-pages branch |
| `publish_dir` | `./website/build` | Specifies the directory containing static files to publish |
| `user_name` | `github-actions[bot]` | Sets commit author name for deploy commits |
| `user_email` | `41898282+github-actions[bot]@users.noreply.github.com` | Sets commit author email |

The action creates a new commit containing only the contents of `website/build/`, force-pushes it to the `gh-pages` branch, and triggers GitHub Pages to serve the updated content.

**Sources:** [.github/workflows/deploy.yml:18-44]()

---

## Authentication and Permissions

The workflow uses the automatic `GITHUB_TOKEN` secret [.github/workflows/deploy.yml:35](), which GitHub generates for each workflow run. This token has repository-scoped permissions sufficient to:

- Read repository contents (checkout step)
- Write to the `gh-pages` branch (deployment step)

No manual secret configuration is required. The token is automatically injected by GitHub Actions and expires after the workflow completes.

**Sources:** [.github/workflows/deploy.yml:35]()

---

## Build Output and Site Structure

The Docusaurus build process generates a fully self-contained static site in `website/build/` with the following structure:

```
website/build/
├── index.html              # Homepage
├── docs/                   # Documentation pages
│   └── intro/             # Main content (includes README.md data)
├── blog/                   # Blog posts
├── assets/                 # CSS, JS bundles
│   ├── css/
│   └── js/
└── img/                    # Static images
```

The `publish_dir: ./website/build` parameter [.github/workflows/deploy.yml:37]() instructs the deployment action to publish this entire directory tree to the root of the `gh-pages` branch.

**Sources:** [.github/workflows/deploy.yml:37](), [website/docusaurus.config.js:8-12]()

---

## Deployment Target Configuration

The target GitHub Pages URL is configured in [website/docusaurus.config.js:11-12]():

| Configuration Key | Value | Purpose |
|-------------------|-------|---------|
| `url` | `https://runacapital.github.io` | Base domain for GitHub Pages organization site |
| `baseUrl` | `/awesome-oss-alternatives/` | Project-specific path segment |
| `organizationName` | `RunaCapital` | GitHub organization name |
| `projectName` | `awesome-oss-atlernatives` | Repository name (note: contains typo in source) |

The final published URL combines these values: `https://runacapital.github.io/awesome-oss-alternatives/`

**Sources:** [website/docusaurus.config.js:11-20]()

---

## Workflow Execution Sequence

The complete deployment sequence from trigger to live site:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Main as "main branch"
    participant Actions as "GitHub Actions"
    participant Runner as "ubuntu-latest runner"
    participant GhPages as "gh-pages branch"
    participant Site as "GitHub Pages Service"
    
    Dev->>Main: "git push origin main"
    Main->>Actions: "Trigger deploy.yml"
    Actions->>Runner: "Allocate runner"
    Runner->>Runner: "actions/checkout@v2"
    Runner->>Runner: "actions/setup-node@v3<br/>Node 18 + cache"
    Runner->>Runner: "npm install<br/>(in website/)"
    Runner->>Runner: "npm run build<br/>(in website/)"
    Runner->>GhPages: "peaceiris/actions-gh-pages@v3<br/>Push ./website/build/"
    GhPages->>Site: "Notify of new commit"
    Site->>Site: "Deploy static files"
    Site-->>Dev: "Site live at URL"
```

**Sources:** [.github/workflows/deploy.yml:1-44]()

---

## Cache Optimization

The npm cache configuration [.github/workflows/deploy.yml:22-23]() improves build performance across workflow runs:

| Run Type | Cache Status | Installation Time |
|----------|--------------|-------------------|
| First run (cache miss) | Not cached | ~2-3 minutes (full download) |
| Subsequent runs (cache hit) | Cached | ~30-60 seconds (validation only) |
| Dependency changes | Partial cache | ~1-2 minutes (delta download) |

The cache key is generated from the hash of `./website/package-lock.json`, ensuring the cache invalidates whenever dependencies change.

**Sources:** [.github/workflows/deploy.yml:22-23]()

---

## Error Handling

The workflow has no explicit error handling steps. Failures at any step cause the entire workflow to fail and prevent deployment:

| Failure Point | Impact |
|---------------|--------|
| Checkout failure | Workflow stops; no build attempted |
| Node.js setup failure | Build cannot proceed; previous site remains live |
| `npm install` failure | Build step skipped; previous site remains live |
| `npm run build` failure | Deployment skipped; previous site remains live |
| Deployment failure | Build succeeds but site not updated |

GitHub Actions automatically reports failures via the repository's Actions tab and optional notification channels (email, Slack, etc.).

**Sources:** [.github/workflows/deploy.yml:1-44]()

---

## Relationship to Content Synchronization

The deployment workflow operates independently of the README ↔ YAML synchronization workflows (see [YAML to README Workflows](#3.1) and [README to YAML Workflows](#3.2)). It triggers solely on pushes to `main`, regardless of whether those pushes originated from:

- Manual README.md edits followed by YAML regeneration
- YAML submissions followed by README regeneration  
- Direct commits to other files

This decoupling ensures the website always reflects the current state of the `main` branch, regardless of the contribution method used.

**Sources:** [.github/workflows/deploy.yml:3-8]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [add_company.py](add_company.py)
- [count.py](count.py)

</details>



This guide covers the process of setting up a local development environment for contributing to the Awesome OSS Alternatives repository. It includes instructions for installing dependencies, configuring your Git environment, running Python scripts locally, and testing changes before submission.

For information about contribution methods and requirements, see [Contributing to the List](#4). For details about the automation system that runs in production, see [Automation & Synchronization System](#3). For specific usage of the `add_company.py` CLI tool, see [Using add_company.py CLI](#4.4).

## Prerequisites

The repository requires the following software installed on your local machine:

| Tool | Version | Purpose |
|------|---------|---------|
| **Python** | 3.9+ | Running build and helper scripts |
| **Git** | 2.x+ | Version control and repository management |
| **Text Editor** | Any | Editing YAML files and README.md |
| **Node.js** (optional) | 18.x | Building Docusaurus website locally |
| **npm** (optional) | 8.x+ | Installing website dependencies |

The Python and Git requirements are mandatory for contributing to the data layer. Node.js is only necessary if you plan to test the Docusaurus website deployment locally (see [Website & Deployment](#5)).

**Sources:** Diagram 4 in high-level architecture overview

## Repository Setup

### Cloning the Repository

Clone the repository to your local machine using HTTPS or SSH:

```bash
# HTTPS
git clone https://github.com/RunaCapital/awesome-oss-alternatives.git

# SSH
git clone git@github.com:RunaCapital/awesome-oss-alternatives.git

cd awesome-oss-alternatives
```

### Repository Structure Overview

```mermaid
graph TB
    ROOT["Repository Root"]
    
    ROOT --> README["README.md<br/>(Main data file)"]
    ROOT --> SUBMISSIONS["submissions/<br/>(YAML data files)"]
    ROOT --> SCRIPTS["Python Scripts"]
    ROOT --> WORKFLOWS[".github/workflows/<br/>(GitHub Actions)"]
    ROOT --> WEBSITE["website/<br/>(Docusaurus config)"]
    ROOT --> CONFIG["Configuration Files"]
    
    SCRIPTS --> ADD["add_company.py"]
    SCRIPTS --> BUILD["build_readme.py"]
    SCRIPTS --> SORT["sort.py"]
    SCRIPTS --> CREATE["create_yamls.py"]
    SCRIPTS --> COUNT["count.py"]
    
    CONFIG --> GITIGNORE[".gitignore"]
    CONFIG --> CONTRIB["CONTRIBUTING.md"]
    
    SUBMISSIONS --> YAML1["company1.yaml"]
    SUBMISSIONS --> YAML2["company2.yaml"]
    SUBMISSIONS --> YAML3["..."]
    
    style README fill:#f9f9f9
    style SUBMISSIONS fill:#f9f9f9
    style SCRIPTS fill:#f9f9f9
```

**Sources:** Repository file structure, [.gitignore:1-144]()

## Python Environment Configuration

### Creating a Virtual Environment

It is recommended to use a Python virtual environment to isolate dependencies:

```bash
# Create virtual environment
python3 -m venv venv

# Activate on Linux/macOS
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

### Installing Python Dependencies

The repository uses minimal Python dependencies. The primary requirement is `pyyaml` for processing YAML files:

```bash
pip install pyyaml
```

For development purposes, you may also want to install optional tools:

```bash
# Optional: Code formatting
pip install black

# Optional: Linting
pip install pylint
```

### Verifying Installation

Test that Python scripts can execute successfully:

```bash
# Test the count script (simple validation)
python count.py

# Expected output: "Found companies in README: <number>"
```

The `count.py` script reads [README.md:1-*]() and counts entries by locating the table structure at [count.py:6-7]() and counting lines between the table header and end marker.

**Sources:** [count.py:1-16](), Diagram 4 technology stack

## Local Development Workflow

### Development Cycle Overview

```mermaid
graph LR
    CLONE["Clone Repository"]
    BRANCH["Create Feature Branch"]
    MODIFY["Modify Files"]
    TEST["Test Locally"]
    COMMIT["Commit Changes"]
    PUSH["Push to Fork"]
    PR["Create Pull Request"]
    
    CLONE --> BRANCH
    BRANCH --> MODIFY
    MODIFY --> TEST
    TEST --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    TEST -.->|Issues Found| MODIFY
    
    subgraph "Local Environment"
        BRANCH
        MODIFY
        TEST
        COMMIT
    end
    
    subgraph "Remote"
        PUSH
        PR
    end
```

**Sources:** Standard Git workflow, [CONTRIBUTING.md]() principles

### Branch Management

Create a feature branch for your changes:

```bash
# Create and switch to new branch
git checkout -b add-company-name

# Or for updates
git checkout -b update-category-data
```

Branch naming conventions:
- `add-<company-name>` for new submissions
- `update-<category>` for modifications
- `fix-<issue>` for bug fixes

### File Modification Paths

The development workflow supports three modification approaches:

```mermaid
graph TB
    DEV["Developer"]
    
    subgraph "Approach 1: YAML Method"
        YAML_CREATE["Create .yaml file<br/>in submissions/"]
        YAML_COMMIT["Commit YAML file"]
    end
    
    subgraph "Approach 2: README Method"
        README_EDIT["Edit README.md<br/>table directly"]
        README_COMMIT["Commit README.md"]
    end
    
    subgraph "Approach 3: CLI Script Method"
        SCRIPT_RUN["Run add_company.py"]
        SCRIPT_INPUT["Interactive prompts"]
        SCRIPT_WRITE["Script writes to README.md"]
        SCRIPT_COMMIT["Commit README.md"]
    end
    
    DEV --> YAML_CREATE
    DEV --> README_EDIT
    DEV --> SCRIPT_RUN
    
    YAML_CREATE --> YAML_COMMIT
    README_EDIT --> README_COMMIT
    
    SCRIPT_RUN --> SCRIPT_INPUT
    SCRIPT_INPUT --> SCRIPT_WRITE
    SCRIPT_WRITE --> SCRIPT_COMMIT
    
    YAML_COMMIT --> TEST["Local Testing"]
    README_COMMIT --> TEST
    SCRIPT_COMMIT --> TEST
```

**Sources:** [add_company.py:1-164](), contribution workflow diagrams

## Testing Local Changes

### Manual Validation

Before committing changes, verify the following:

**For YAML Submissions:**
1. File is located in `submissions/` directory
2. Filename uses underscores: `Company_Name.yaml`
3. All required fields are present
4. YAML syntax is valid
5. GitHub stars count ≥ 100

**For README Modifications:**
1. Table formatting is preserved
2. Entries are alphabetically sorted by category, then company name
3. Links are properly formatted: `[text](url)`
4. Shield.io badges use correct syntax
5. No broken markdown syntax

### Testing with Helper Scripts

#### Running add_company.py Interactively

The `add_company.py` script can be used to test entry formatting locally:

```bash
python add_company.py
```

The script prompts for seven inputs sequentially ([add_company.py:116-159]()):

| Prompt Count | Field | Example Input |
|--------------|-------|---------------|
| 0 | `company_name` | `Metabase` |
| 1 | `category` | `Business Intelligence` |
| 2 | `description` | `Open-source analytics platform` |
| 3 | `link` | `https://www.metabase.com/` |
| 4 | `gh_link` | `https://github.com/metabase/metabase` |
| 5 | `alts_names` | `PowerBI, DataStudio, Tableau` |
| 6 | `alts_links` | `https://powerbi.microsoft.com/, ...` |

The script generates the formatted table row using [add_company.py:39-49]() and inserts it at the correct alphabetical position ([add_company.py:72-86]()).

#### Script Execution Flow

```mermaid
graph TD
    START["add_company_from_command_line()"]
    INPUT1["Prompt: company_name"]
    INPUT2["Prompt: category"]
    INPUT3["Prompt: description"]
    INPUT4["Prompt: link"]
    INPUT5["Prompt: gh_link"]
    INPUT6["Prompt: alts_names (split by comma)"]
    INPUT7["Prompt: alts_links (split by comma)"]
    
    CALL["add_new_company(**args)"]
    READ["Read README.md"]
    FIND["Find table boundaries"]
    PARSE["Extract existing entries"]
    CHECK{"Entry exists?"}
    SORT["Find insertion position"]
    FORMAT["create_new_line()"]
    INSERT["Insert at correct position"]
    WRITE["Write README.md"]
    RESULT["Return 'ok, added!'"]
    
    START --> INPUT1
    INPUT1 --> INPUT2
    INPUT2 --> INPUT3
    INPUT3 --> INPUT4
    INPUT4 --> INPUT5
    INPUT5 --> INPUT6
    INPUT6 --> INPUT7
    
    INPUT7 --> CALL
    CALL --> READ
    READ --> FIND
    FIND --> PARSE
    PARSE --> CHECK
    CHECK -->|Yes| RESULT_DUP["Return 'This entry already exists'"]
    CHECK -->|No| SORT
    SORT --> FORMAT
    FORMAT --> INSERT
    INSERT --> WRITE
    WRITE --> RESULT
```

**Sources:** [add_company.py:111-163](), [add_company.py:52-108]()

#### Helper Function Details

The script uses several helper functions to generate properly formatted markdown:

- **`get_repo_from_url(url)`** ([add_company.py:7-15]()): Extracts repository path from GitHub URL by finding `.com/` and taking the remainder
- **`create_shield_link(gh_link)`** ([add_company.py:33-36]()): Generates shields.io badge URL using pattern `https://img.shields.io/github/stars/{repo}?style=social`
- **`create_alternatives_md(names, links)`** ([add_company.py:18-30]()): Creates comma-separated markdown links in format `[name](link), [name2](link2)`
- **`create_new_line(...)`** ([add_company.py:39-49]()): Assembles complete table row with all columns

### Verifying Sort Order

After making changes, verify alphabetical ordering:

```bash
# Count entries
python count.py

# Manually inspect README.md table
# Entries should be sorted by:
# 1. Category (alphabetically)
# 2. Company name (alphabetically within category)
```

The sorting logic used by automation scripts expects entries formatted with category in the first column and company name in a markdown link ([count.py:6-9]()).

**Sources:** [count.py:1-16](), [add_company.py:65-80]()

## Git Configuration

### Setting Up Git Identity

Configure your Git identity before committing:

```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### Ignored Files

The repository's `.gitignore` excludes common Python and development artifacts:

| Pattern | Purpose |
|---------|---------|
| `__pycache__/`, `*.pyc` | Python bytecode ([.gitignore:1-4]()) |
| `venv/`, `.venv`, `env/` | Virtual environments ([.gitignore:113-118]()) |
| `.idea/` | JetBrains IDE files ([.gitignore:7]()) |
| `*.xlsx` | Excel files ([.gitignore:11]()) |
| `index.html` | Local build artifacts ([.gitignore:143]()) |
| `build/`, `dist/` | Distribution packages ([.gitignore:15-31]()) |

**Sources:** [.gitignore:1-144]()

### Committing Changes

Use descriptive commit messages following this pattern:

```bash
# For new submissions
git add submissions/Company_Name.yaml
git commit -m "Add Company Name to Category category"

# For README updates
git add README.md
git commit -m "Update Company Name description in Category"

# For using the CLI script
git add README.md
git commit -m "Add Company Name via add_company.py"
```

## Working with Python Scripts

### Script Dependencies Map

```mermaid
graph TB
    README_FILE["README.md"]
    YAML_FILES["submissions/*.yaml"]
    
    ADD_PY["add_company.py"]
    BUILD_PY["build_readme.py"]
    SORT_PY["sort.py"]
    CREATE_PY["create_yamls.py"]
    COUNT_PY["count.py"]
    
    PYYAML["pyyaml library"]
    
    ADD_PY -->|writes| README_FILE
    ADD_PY -->|reads| README_FILE
    
    BUILD_PY -->|reads| YAML_FILES
    BUILD_PY -->|writes| README_FILE
    BUILD_PY -.->|requires| PYYAML
    
    SORT_PY -->|reads| README_FILE
    
    CREATE_PY -->|writes| YAML_FILES
    CREATE_PY -.->|requires| PYYAML
    
    COUNT_PY -->|reads| README_FILE
    
    subgraph "Local Development Scripts"
        ADD_PY
        COUNT_PY
    end
    
    subgraph "Automation Scripts (GitHub Actions)"
        BUILD_PY
        SORT_PY
        CREATE_PY
    end
```

**Sources:** Diagram 4 technology stack, script file references

### Running Scripts Manually

While `build_readme.py`, `sort.py`, and `create_yamls.py` are primarily designed for GitHub Actions automation (see [Automation & Synchronization System](#3)), they can be run locally for testing:

```bash
# Generate README from YAML files
python build_readme.py

# Sort and extract README data
python sort.py

# Create YAML files from README
python create_yamls.py
```

**Note:** These scripts are executed automatically by GitHub Actions workflows upon PR merge. Manual execution is typically unnecessary unless testing synchronization logic locally.

### CLI Tool Functionality

The `add_company.py` script provides the most user-friendly local development experience. Key features:

1. **Interactive Prompts**: Guided data entry for all required fields
2. **Automatic Formatting**: Generates properly formatted markdown table rows
3. **Smart Insertion**: Maintains alphabetical sort order automatically
4. **Duplicate Detection**: Prevents duplicate entries ([add_company.py:75-76]())
5. **Shield Badge Generation**: Creates GitHub star badges automatically

**Sources:** [add_company.py:1-164]()

## Pre-Commit Validation Checklist

Before pushing changes, verify:

- [ ] **Inclusion Criteria Met**: 100+ GitHub stars, appropriate category, known competitors
- [ ] **YAML Syntax Valid**: If submitting YAML, ensure proper indentation and structure
- [ ] **Markdown Valid**: No broken links, proper table formatting
- [ ] **Sort Order Correct**: Entries alphabetically ordered by category then company
- [ ] **Shield Badges Working**: GitHub links resolve correctly
- [ ] **No Merge Conflicts**: Branch is up-to-date with main
- [ ] **Descriptive Commit Message**: Clear explanation of changes

For detailed inclusion criteria, see [Inclusion Criteria](#4.1).

**Sources:** [CONTRIBUTING.md]() guidelines, diagram 3 validation criteria

## Common Development Tasks

### Adding a New Company

**Via CLI Script:**
```bash
python add_company.py
# Follow interactive prompts
git add README.md
git commit -m "Add [Company] to [Category]"
```

**Via YAML File:**
```bash
# Create file: submissions/Company_Name.yaml
# Add required fields
git add submissions/Company_Name.yaml
git commit -m "Add [Company] to [Category]"
```

### Updating an Existing Entry

```bash
# Edit README.md or corresponding YAML file
git add README.md  # or submissions/Company_Name.yaml
git commit -m "Update [Company] description"
```

### Testing Entry Count

```bash
# Verify total entries
python count.py
```

The count script identifies the table by searching for the marker `|Category|Company|Description|GitHub Stars|Alternative to|` ([count.py:6]()) and counts all lines until the end marker.

**Sources:** [count.py:1-16](), [add_company.py:59-63]()

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Import Error: `pyyaml` | Missing dependency | Run `pip install pyyaml` |
| Script Not Found | Wrong directory | Ensure you're in repository root |
| "Entry Already Exists" | Duplicate submission | Check existing entries in README.md |
| Incorrect Sort Order | Manual editing error | Use `add_company.py` or verify alphabetical order |
| Encoding Errors | Non-UTF-8 characters | Ensure files use UTF-8 encoding |

### Debugging add_company.py

The script provides minimal error handling. Common debugging steps:

1. **Verify README.md exists**: Script reads from current directory
2. **Check table markers**: Script expects exact table header format ([add_company.py:59-60]())
3. **Validate input format**: Alternative names/links should be comma-separated
4. **Review extraction logic**: Category extraction uses `find_cat()` lambda ([add_company.py:66]())

**Sources:** [add_company.py:52-108]()

## Next Steps

After setting up your development environment:

1. Review [Inclusion Criteria](#4.1) to understand submission requirements
2. Choose your preferred [contribution method](#4)
3. Test changes locally using the workflows described above
4. Create a pull request following the guidelines in [Contributing to the List](#4)

For questions about the automation system that processes your submissions after merge, see [Automation & Synchronization System](#3).

**Sources:** Overall repository structure and workflow

---

# Page: Example Submissions & Reference

# Example Submissions & Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [submissions/CrateDB.yaml](submissions/CrateDB.yaml)
- [submissions/Documenso.yaml](submissions/Documenso.yaml)
- [submissions/Encore.yaml](submissions/Encore.yaml)
- [submissions/Gitpod.yaml](submissions/Gitpod.yaml)
- [submissions/Hanko.yaml](submissions/Hanko.yaml)
- [submissions/LibreSign.yaml](submissions/LibreSign.yaml)
- [submissions/Novu.yaml](submissions/Novu.yaml)
- [submissions/Objectiv.yaml](submissions/Objectiv.yaml)
- [submissions/Plane.yaml](submissions/Plane.yaml)
- [submissions/Tolgee.yaml](submissions/Tolgee.yaml)
- [submissions/Zitadel.yaml](submissions/Zitadel.yaml)

</details>



This page provides annotated examples of well-formed YAML submissions across multiple categories, demonstrating best practices for formatting, completeness, and competitive positioning. Each example is drawn from actual submissions in the `submissions/` directory and highlights field-by-field requirements.

For procedural guidance on creating submissions, see [YAML Submission Method](#4.2). For schema field definitions, see [YAML Submission Schema](#2.2). For inclusion requirements, see [Inclusion Criteria](#4.1).

---

## YAML Schema Structure

All submissions follow a seven-field schema that captures company metadata, project links, and competitive alternatives. The following diagram maps the schema fields to their purposes:

```mermaid
graph TB
    Submission["YAML Submission File<br/>submissions/*.yaml"]
    
    Submission --> company_name["company_name<br/>String: Project identifier"]
    Submission --> description["description<br/>String: Brief functionality summary"]
    Submission --> category["category<br/>String: Taxonomy classification"]
    Submission --> link["link<br/>URL: Official website"]
    Submission --> gh_link["gh_link<br/>URL: GitHub repository"]
    Submission --> alts_names["alts_names<br/>List: Competitor names"]
    Submission --> alts_links["alts_links<br/>List: Competitor URLs"]
    
    alts_names -.-> alts_links
    
    note1["Required Fields<br/>All seven fields must be present"]
    note2["Competitive Context<br/>alts_names and alts_links<br/>must have matching length"]
    
    company_name -.-> note1
    alts_names -.-> note2
```

**Sources:** [submissions/LibreSign.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/Zitadel.yaml:1-11]()

---

## Field Population Patterns

Different submissions exhibit distinct patterns based on the number of alternatives and category characteristics. The table below compares three representative examples:

| Field | LibreSign (Digital Signature) | Plane (Project Management) | Objectiv (Product Analytics) |
|-------|-------------------------------|----------------------------|------------------------------|
| `company_name` | LibreSign | Plane | Objectiv |
| `description` | Digital document signer | Alternative to Linear, JIRA, Trello and Height | Product analytics infrastructure |
| `category` | Digital Signature | Project Management | Product Analytics |
| `link` | https://libresign.coop/ | https://plane.so/ | https://objectiv.io/ |
| `gh_link` | https://github.com/LibreSign/libresign | https://github.com/makeplane/plane | https://github.com/objectiv/objectiv-analytics |
| `alts_names` | 1 entry (DocuSign) | 4 entries (Linear, JIRA, Trello, Height) | 3 entries (Google Analytics, Amplitude, Mixpanel) |
| `alts_links` | 1 URL | 4 URLs | 3 URLs |

**Patterns identified:**
- **Single-competitor markets** (LibreSign): One dominant SaaS provider
- **Fragmented markets** (Plane): Multiple established competitors with different positioning
- **Consolidated markets** (Objectiv): Few major players dominating the space

**Sources:** [submissions/LibreSign.yaml:1-9](), [submissions/Plane.yaml:1-15](), [submissions/Objectiv.yaml:1-13]()

---

## Single-Alternative Example: Digital Signature

The Digital Signature category demonstrates the minimal viable submission format with one alternative:

```mermaid
graph LR
    subgraph "LibreSign Submission"
        LF["submissions/LibreSign.yaml"]
        
        LF --> F1["company_name: LibreSign"]
        LF --> F2["description: Digital document signer"]
        LF --> F3["category: Digital Signature"]
        LF --> F4["link: https://libresign.coop/"]
        LF --> F5["gh_link: .../LibreSign/libresign"]
        LF --> F6["alts_names:<br/>- DocuSign"]
        LF --> F7["alts_links:<br/>- https://www.docusign.com/"]
    end
    
    F6 -.->|"1:1 mapping"| F7
```

**Field-by-field breakdown:**

| Line | Field | Value | Best Practice Note |
|------|-------|-------|-------------------|
| 6 | `company_name` | LibreSign | Exact capitalization as shown on official website |
| 7 | `description` | Digital document signer | Concise functional description, 2-5 words ideal |
| 5 | `category` | Digital Signature | Must match existing taxonomy or propose new category |
| 9 | `link` | https://libresign.coop/ | Root domain, includes trailing slash for consistency |
| 8 | `gh_link` | https://github.com/LibreSign/libresign | Full GitHub URL, not shortened |
| 3-4 | `alts_names` | - DocuSign | YAML list format, one entry per line with hyphen prefix |
| 1-2 | `alts_links` | - https://www.docusign.com/ | Corresponds 1:1 with `alts_names`, same order |

**Sources:** [submissions/LibreSign.yaml:1-9](), [submissions/Documenso.yaml:1-9]()

---

## Multi-Alternative Example: Auth & SSO

The Auth & SSO category shows a competitive landscape with two major incumbents. Both Zitadel and Hanko submissions demonstrate identical competitive positioning:

```mermaid
graph TB
    subgraph "Auth & SSO Competitive Landscape"
        Z["Zitadel<br/>submissions/Zitadel.yaml"]
        H["Hanko<br/>submissions/Hanko.yaml"]
        
        Z --> Alt1["Okta"]
        Z --> Alt2["Auth0"]
        
        H --> Alt3["Okta"]
        H --> Alt4["Auth0"]
        
        Alt1 -.->|"Same alternatives"| Alt3
        Alt2 -.->|"Different positioning"| Alt4
    end
    
    Z_desc["User authentication and<br/>session management framework"]
    H_desc["Passkey-first<br/>authentication framework"]
    
    Z -.-> Z_desc
    H -.-> H_desc
    
    note["Both compete with same SaaS vendors<br/>but differentiate via description"]
```

**Zitadel submission** ([submissions/Zitadel.yaml:1-11]()):
```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Zitadel
description: User authentication and session management framework
gh_link: https://github.com/zitadel/zitadel
link: https://zitadel.com/
```

**Hanko submission** ([submissions/Hanko.yaml:1-11]()):
```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Hanko
description: Passkey-first authentication framework
gh_link: https://github.com/teamhanko/hanko
link: https://www.hanko.io
```

**Key observations:**
- **Identical competitors**: Both list Okta and Auth0, reflecting market reality
- **Differentiated descriptions**: Zitadel emphasizes "session management", Hanko highlights "passkey-first"
- **URL formatting**: Both use `https://` protocol, trailing slashes inconsistent but acceptable
- **List ordering**: Alphabetical ordering of alternatives (Auth0, Okta) not enforced

**Sources:** [submissions/Zitadel.yaml:1-11](), [submissions/Hanko.yaml:1-11]()

---

## Four-Alternative Example: Project Management

The Plane submission demonstrates maximum alternative density with four competitors, showcasing market fragmentation:

```mermaid
graph LR
    Plane["Plane<br/>submissions/Plane.yaml"]
    
    Plane --> Linear["Alternative 1<br/>Linear<br/>linear.app"]
    Plane --> JIRA["Alternative 2<br/>JIRA<br/>atlassian.com/software/jira"]
    Plane --> Trello["Alternative 3<br/>Trello<br/>trello.com"]
    Plane --> Height["Alternative 4<br/>Height<br/>height.app"]
    
    Linear -.->|"Modern PM tools"| Height
    JIRA -.->|"Enterprise tools"| Trello
```

**Detailed breakdown** ([submissions/Plane.yaml:1-15]()):

| Lines | Field | Content | Notes |
|-------|-------|---------|-------|
| 1-5 | `alts_links` | 4 URLs across 4 lines | Each URL on separate line, hyphen-prefixed |
| 6-10 | `alts_names` | Linear, JIRA, Trello, Height | Order matches `alts_links` exactly |
| 11 | `category` | Project Management | Broad category encompassing multiple tool types |
| 12 | `company_name` | Plane | Single-word name, no special characters |
| 13 | `description` | Alternative to Linear, JIRA, Trello and Height | Lists all competitors, implies feature parity |
| 14 | `gh_link` | https://github.com/makeplane/plane | Organization name `makeplane` differs from product name `Plane` |
| 15 | `link` | https://plane.so/ | Uses `.so` TLD, common for modern SaaS |

**Best practice**: When listing 3+ alternatives, the `description` field can explicitly enumerate them (as Plane does) or use generic phrasing like "Product analytics infrastructure" (as Objectiv does). Both approaches are acceptable.

**Sources:** [submissions/Plane.yaml:1-15]()

---

## Category-Specific Patterns

Different categories exhibit distinct schema population patterns based on market structure:

```mermaid
graph TB
    subgraph "Category Patterns"
        DS["Digital Signature<br/>LibreSign, Documenso"]
        Auth["Auth & SSO<br/>Zitadel, Hanko"]
        PM["Project Management<br/>Plane"]
        Loc["Localization (i18n)<br/>Tolgee"]
        Comm["Communication<br/>Novu"]
        
        DS --> Pattern1["1 dominant alternative<br/>DocuSign monopoly"]
        Auth --> Pattern2["2 major alternatives<br/>Okta + Auth0 duopoly"]
        PM --> Pattern3["4+ fragmented alternatives<br/>No clear leader"]
        Loc --> Pattern4["4 established players<br/>Lokalise, Transifex, Crowdin, POEditor"]
        Comm --> Pattern5["3 emerging alternatives<br/>Courier, MagicBell, Knock"]
    end
```

### Localization Market Example

Tolgee demonstrates a mature market with four established SaaS providers:

**Submission structure** ([submissions/Tolgee.yaml:1-15]()):
```yaml
alts_links:
- https://www.lokalise.com/
- https://www.transifex.com/
- https://crowdin.com/
- https://poeditor.com/
alts_names:
- Lokalise
- Transifex
- Crowdin
- POEditor
category: Localization (i18n)
company_name: Tolgee
description: Developer & translator friendly web-based localization platform
gh_link: https://github.com/tolgee/tolgee-platform
link: https://tolgee.io
```

**Notable features:**
- **Category naming**: Uses `(i18n)` abbreviation for internationalization
- **Description specificity**: Highlights dual audience (developers AND translators)
- **Capitalization variance**: POEditor uses camelCase, others use standard capitalization
- **Repository naming**: GitHub repo is `tolgee-platform`, not just `tolgee`

**Sources:** [submissions/Tolgee.yaml:1-15]()

---

## Backend Infrastructure Examples

Specialized infrastructure categories (Backend as a Service, Cloud Development Environment) show different patterns:

| Submission | Category | Alternatives Count | Primary Competitor |
|------------|----------|-------------------|-------------------|
| Encore | Backend as a service | 1 | Firebase (Google) |
| Gitpod | Cloud Development Environment | 1 | Codespaces (GitHub) |
| CrateDB | Timeseries database | 1 | Kdb+ |

### Single Dominant Platform Pattern

All three infrastructure examples compete against single dominant players owned by tech giants:

**Encore vs Firebase** ([submissions/Encore.yaml:1-10]()):
```yaml
alts_links:
- https://firebase.google.com/
alts_names:
- Firebase
category: Backend as a service
company_name: Encore
description: Backend Development Engine for cloud-based apps, APIs, and distributed systems
gh_link: https://github.com/encoredev/encore
link: https://encore.dev/
```

**Gitpod vs Codespaces** ([submissions/Gitpod.yaml:1-10]()):
```yaml
alts_links:
- https://github.com/features/codespaces
alts_names:
- Codespaces
category: Cloud Development Environment
company_name: Gitpod
description: Automated provisioning of cloud development environments with multiple git providers & IDEs
gh_link: https://github.com/gitpod-io/gitpod
link: https://gitpod.io
```

**Pattern analysis:**
- **Infrastructure categories** tend to have single dominant alternatives
- **Descriptions are longer** (13-16 words vs. 3-5 words for simple tools)
- **Technical specificity** increases with category complexity

**Sources:** [submissions/Encore.yaml:1-10](), [submissions/Gitpod.yaml:1-10](), [submissions/CrateDB.yaml:1-9]()

---

## Communication & Analytics Categories

### Communication Infrastructure

Novu demonstrates a newer market segment with three emerging alternatives:

**Submission** ([submissions/Novu.yaml:1-13]()):
```yaml
alts_links:
- https://www.courier.com/
- https://www.magicbell.com/
- https://knock.app/
alts_names:
- Courier
- MagicBell
- Knock
category: Communication
company_name: Novu
description: Components and APIs for email, sms, direct and push
gh_link: https://github.com/novuhq/novu
link: https://novu.co/
```

### Product Analytics

Objectiv competes in a mature analytics market with three major players:

**Submission** ([submissions/Objectiv.yaml:1-13]()):
```yaml
alts_links:
- https://analytics.google.com/analytics/web/
- https://amplitude.com/
- https://mixpanel.com/
alts_names:
- Google Analytics
- Amplitude
- Mixpanel
category: Product Analytics
company_name: Objectiv
description: Product analytics infrastructure
gh_link: https://github.com/objectiv/objectiv-analytics
link: https://objectiv.io/
```

**Distinguishing characteristics:**
- **Novu**: Lists communication channels in description (email, sms, direct, push)
- **Objectiv**: Uses "infrastructure" terminology, signaling developer focus
- **Alternative ordering**: Google Analytics listed first (market leader), followed by specialized tools

**Sources:** [submissions/Novu.yaml:1-13](), [submissions/Objectiv.yaml:1-13]()

---

## Common Pitfalls and Corrections

Based on the example submissions, several patterns should be avoided:

| Pitfall | Incorrect Example | Correct Example | Reference |
|---------|------------------|-----------------|-----------|
| Quote wrapping URLs | `gh_link: '"https://..."'` | `gh_link: https://...` | [submissions/CrateDB.yaml:8]() |
| Mismatched list lengths | 3 names, 2 links | Equal length lists | All valid examples |
| Missing trailing newline | File ends at line 9 without blank line | Add blank line 10 | [submissions/LibreSign.yaml:10]() |
| Category invention | `category: Custom New Category` | Use existing or propose in PR | See [Category Taxonomy](#2.3) |
| Description verbosity | 20+ word descriptions | 5-15 words typical | Compare examples above |

**Note on CrateDB**: The submission at [submissions/CrateDB.yaml:8]() contains unnecessary double-quote wrapping: `'"https://github.com/crate/crate"'`. While YAML parsers typically handle this, the canonical format omits inner quotes: `gh_link: https://github.com/crate/crate`.

**Sources:** [submissions/CrateDB.yaml:1-9]()

---

## Submission Checklist

Before submitting, verify your YAML file against these criteria using the examples above as reference:

- [ ] **File naming**: `submissions/<CompanyName>.yaml` with exact capitalization match to `company_name` field
- [ ] **Field presence**: All seven fields present (`alts_links`, `alts_names`, `category`, `company_name`, `description`, `gh_link`, `link`)
- [ ] **List alignment**: `alts_names` and `alts_links` have identical length, corresponding entries match 1:1
- [ ] **URL formatting**: All links use `https://` protocol, GitHub links are full paths (not git@... or shortened)
- [ ] **Category validity**: Category exists in taxonomy (see [Category Taxonomy](#2.3)) or is justified in PR description
- [ ] **Description brevity**: 3-15 words, focuses on functionality not marketing
- [ ] **Trailing newline**: File ends with blank line after last field
- [ ] **YAML syntax**: No quote wrapping unless value contains special characters requiring escaping

**Testing**: After creation, your file should be parseable by `build_readme.py` (see [Python Build Scripts](#3.3)) without errors.

---

## Template Comparison Table

The following table shows how the three most common submission patterns differ:

| Element | Minimal (1 alt) | Standard (2-3 alts) | Comprehensive (4+ alts) |
|---------|----------------|---------------------|-------------------------|
| Example | LibreSign, Documenso | Zitadel, Hanko, Objectiv | Plane, Tolgee |
| Lines count | 9-10 | 11-13 | 15-16 |
| Market structure | Monopoly | Duopoly/Oligopoly | Fragmented |
| Description style | Generic functional | Technical specificity | Feature enumeration |
| Category maturity | Emerging or consolidated | Established | Mature competitive |
| Use case | Clear market leader exists | 2-3 major alternatives | No dominant player |

**Recommendation**: Choose the pattern that reflects actual market reality, not aspirational positioning. If only one major SaaS alternative exists, list only that alternative. Do not artificially inflate the list to appear more competitive.

**Sources:** All submission files referenced above

---

# Page: Digital Signature Examples

# Digital Signature Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [submissions/CASE.yaml](submissions/CASE.yaml)
- [submissions/CrateDB.yaml](submissions/CrateDB.yaml)
- [submissions/Decap_CMS.yaml](submissions/Decap_CMS.yaml)
- [submissions/Deepfence_ThreatMapper.yaml](submissions/Deepfence_ThreatMapper.yaml)
- [submissions/DocuSeal.yaml](submissions/DocuSeal.yaml)
- [submissions/Documenso.yaml](submissions/Documenso.yaml)
- [submissions/Dub.yaml](submissions/Dub.yaml)
- [submissions/Faraday.yaml](submissions/Faraday.yaml)
- [submissions/Formbricks.yaml](submissions/Formbricks.yaml)
- [submissions/Formio.yaml](submissions/Formio.yaml)
- [submissions/LibreSign.yaml](submissions/LibreSign.yaml)
- [submissions/Postiz.yaml](submissions/Postiz.yaml)

</details>



## Purpose and Scope

This page provides a detailed walkthrough of the three Digital Signature category submissions in the repository: **DocuSeal**, **Documenso**, and **LibreSign**. These examples demonstrate category-specific patterns, proper YAML schema adherence, and how submissions translate into README.md table entries. This page focuses on the technical structure and validation of real submissions rather than general contribution guidelines (for general contribution methods, see [Contributing to the List](#4)).

The Digital Signature category represents open-source alternatives to proprietary electronic signature platforms, with all three entries positioned as alternatives to DocuSign. This page examines how these entries follow the repository's data model and what patterns emerge from analyzing multiple submissions in the same category.

---

## Digital Signature Category Overview

The Digital Signature category contains three companies offering electronic document signing solutions. All entries compete in the same market segment and share a common competitor (DocuSign), making this an ideal case study for understanding category-specific submission patterns.

**Sources:** [README.md:96-98]()

---

## Entry Comparison Table

| Field | DocuSeal | Documenso | LibreSign |
|-------|----------|-----------|-----------|
| **Company Name** | DocuSeal | Documenso | LibreSign |
| **Description** | Digital Signing Infrastructure | Digital Signing Infrastructure | Digital document signer |
| **Category** | Digital Signature | Digital Signature | Digital Signature |
| **Website** | https://docuseal.co | https://documenso.com | https://libresign.coop/ |
| **GitHub Repo** | docusealco/docuseal | documenso/documenso | LibreSign/libresign |
| **Alternatives** | DocuSign | DocuSign | DocuSign |
| **Alternative Links** | 1 link | 1 link | 1 link |

**Sources:** [submissions/DocuSeal.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/LibreSign.yaml:1-9]()

---

## YAML Structure Analysis

### DocuSeal Submission

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: DocuSeal
description: Digital Signing Infrastructure
gh_link: https://github.com/docusealco/docuseal
link: https://docuseal.co
```

**Key Observations:**
- Single alternative competitor (DocuSign)
- Concise description focusing on infrastructure aspect
- Website uses `.co` TLD
- GitHub organization matches company branding (`docusealco`)

**Sources:** [submissions/DocuSeal.yaml:1-9]()

---

### Documenso Submission

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: Documenso
description: Digital Signing Infrastructure
gh_link: https://github.com/documenso/documenso
link: https://documenso.com
```

**Key Observations:**
- Identical description to DocuSeal ("Digital Signing Infrastructure")
- GitHub organization and repository share the same name (`documenso/documenso`)
- Uses `.com` TLD for primary website
- Single alternative competitor (DocuSign)

**Sources:** [submissions/Documenso.yaml:1-9]()

---

### LibreSign Submission

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
category: Digital Signature
company_name: LibreSign
description: Digital document signer
gh_link: https://github.com/LibreSign/libresign
link: https://libresign.coop/
```

**Key Observations:**
- Slightly different description phrasing ("Digital document signer" vs "Digital Signing Infrastructure")
- Uses `.coop` TLD, indicating cooperative organization structure
- GitHub organization uses capitalized name (`LibreSign`) while repo uses lowercase (`libresign`)
- Single alternative competitor (DocuSign)

**Sources:** [submissions/LibreSign.yaml:1-9]()

---

## YAML to README Transformation

### Data Flow Diagram

```mermaid
graph TD
    subgraph "YAML Source Files"
        Y1["DocuSeal.yaml<br/>submissions/"]
        Y2["Documenso.yaml<br/>submissions/"]
        Y3["LibreSign.yaml<br/>submissions/"]
    end
    
    subgraph "Processing Scripts"
        BUILD["build_readme.py"]
    end
    
    subgraph "README.md Output"
        T1["Table Row 1:<br/>DocuSeal entry"]
        T2["Table Row 2:<br/>Documenso entry"]
        T3["Table Row 3:<br/>LibreSign entry"]
    end
    
    Y1 -->|"Read YAML<br/>Parse fields"| BUILD
    Y2 -->|"Read YAML<br/>Parse fields"| BUILD
    Y3 -->|"Read YAML<br/>Parse fields"| BUILD
    
    BUILD -->|"Alphabetical sort<br/>Generate markdown"| T1
    BUILD -->|"Alphabetical sort<br/>Generate markdown"| T2
    BUILD -->|"Alphabetical sort<br/>Generate markdown"| T3
```

**Sources:** [submissions/DocuSeal.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/LibreSign.yaml:1-9](), [README.md:96-98]()

---

## README.md Table Representation

The three Digital Signature entries appear in the README.md table in alphabetical order by company name:

```markdown
|Digital Signature|[DocuSeal](https://docuseal.co)|Digital Signing Infrastructure|<a href=https://github.com/docusealco/docuseal><img src="https://img.shields.io/github/stars/docusealco/docuseal?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)|
|Digital Signature|[Documenso](https://documenso.com)|Digital Signing Infrastructure|<a href=https://github.com/documenso/documenso><img src="https://img.shields.io/github/stars/documenso/documenso?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)|
|Digital Signature|[LibreSign](https://libresign.coop/)|Digital document signer|<a href=https://github.com/LibreSign/libresign><img src="https://img.shields.io/github/stars/libresign/libresign?style=social" width=150/></a>|[DocuSign](https://www.docusign.com/)
```

### Table Structure Mapping

```mermaid
graph LR
    subgraph "YAML Fields"
        YF1["category"]
        YF2["company_name"]
        YF3["description"]
        YF4["gh_link"]
        YF5["alts_names[0]"]
        YF6["alts_links[0]"]
        YF7["link"]
    end
    
    subgraph "README.md Columns"
        C1["Column 1:<br/>Category"]
        C2["Column 2:<br/>Company"]
        C3["Column 3:<br/>Description"]
        C4["Column 4:<br/>GitHub Stars"]
        C5["Column 5:<br/>Alternative to"]
    end
    
    YF1 --> C1
    YF2 --> C2
    YF7 --> C2
    YF3 --> C3
    YF4 --> C4
    YF5 --> C5
    YF6 --> C5
```

**Sources:** [README.md:96-98](), [README.md:30-31]()

---

## Category-Specific Patterns

### Pattern 1: Single Dominant Competitor

All three Digital Signature submissions identify **DocuSign** as their sole alternative. This pattern indicates:
- Market consolidation around a single dominant player
- Clear competitive positioning for all open-source alternatives
- Simplified `alts_names` and `alts_links` arrays (one element each)

```yaml
# Common pattern across all three submissions
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
```

**Sources:** [submissions/DocuSeal.yaml:1-4](), [submissions/Documenso.yaml:1-4](), [submissions/LibreSign.yaml:1-4]()

---

### Pattern 2: Description Terminology Variations

Two entries use "Digital Signing Infrastructure" while one uses "Digital document signer". Both are valid, but the pattern shows:

| Term Type | Count | Examples |
|-----------|-------|----------|
| Infrastructure-focused | 2 | DocuSeal, Documenso |
| Action-focused | 1 | LibreSign |

This demonstrates acceptable variation in how similar products describe themselves while maintaining category consistency.

**Sources:** [submissions/DocuSeal.yaml:7](), [submissions/Documenso.yaml:7](), [submissions/LibreSign.yaml:7]()

---

### Pattern 3: GitHub Organization Naming

```mermaid
graph TD
    subgraph "Organization Naming Strategies"
        S1["Strategy 1:<br/>Company + suffix<br/>Example: docusealco"]
        S2["Strategy 2:<br/>Exact match<br/>Example: documenso"]
        S3["Strategy 3:<br/>Capitalized match<br/>Example: LibreSign"]
    end
    
    subgraph "Repository Naming"
        R1["docuseal"]
        R2["documenso"]
        R3["libresign"]
    end
    
    S1 -.->|"uses"| R1
    S2 -.->|"uses"| R2
    S3 -.->|"uses"| R3
```

**Pattern Analysis:**
- **DocuSeal**: Organization name differs from product (`docusealco` vs `DocuSeal`)
- **Documenso**: Perfect organization/product/repo alignment (`documenso/documenso`)
- **LibreSign**: Case variation between org and repo (`LibreSign/libresign`)

**Sources:** [submissions/DocuSeal.yaml:8](), [submissions/Documenso.yaml:8](), [submissions/LibreSign.yaml:8]()

---

## Schema Compliance Verification

### Required Fields Checklist

| Field | DocuSeal | Documenso | LibreSign | Required |
|-------|----------|-----------|-----------|----------|
| `alts_links` | ✓ | ✓ | ✓ | Yes |
| `alts_names` | ✓ | ✓ | ✓ | Yes |
| `category` | ✓ | ✓ | ✓ | Yes |
| `company_name` | ✓ | ✓ | ✓ | Yes |
| `description` | ✓ | ✓ | ✓ | Yes |
| `gh_link` | ✓ | ✓ | ✓ | Yes |
| `link` | ✓ | ✓ | ✓ | Yes |

All three submissions are **fully compliant** with the YAML schema defined in [YAML Submission Schema](#2.2).

**Sources:** [submissions/DocuSeal.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/LibreSign.yaml:1-9]()

---

## Field-Level Analysis

### Company Name Field

```yaml
# DocuSeal
company_name: DocuSeal

# Documenso  
company_name: Documenso

# LibreSign
company_name: LibreSign
```

**Naming Conventions Observed:**
- All use proper title case with capital first letter
- No special characters or spaces
- Names range from 8-10 characters
- All maintain brand consistency with their websites

**Sources:** [submissions/DocuSeal.yaml:6](), [submissions/Documenso.yaml:6](), [submissions/LibreSign.yaml:6]()

---

### Link Field (Official Website)

```yaml
# DocuSeal - .co domain
link: https://docuseal.co

# Documenso - .com domain
link: https://documenso.com

# LibreSign - .coop domain
link: https://libresign.coop/
```

**TLD Distribution:**
- `.co`: 1 entry (commercial)
- `.com`: 1 entry (commercial)
- `.coop`: 1 entry (cooperative)

**Pattern Note:** LibreSign is the only entry with a trailing slash in the URL, which is acceptable but inconsistent with the other two.

**Sources:** [submissions/DocuSeal.yaml:9](), [submissions/Documenso.yaml:9](), [submissions/LibreSign.yaml:9]()

---

### GitHub Link Field

All three entries follow the pattern: `https://github.com/{org}/{repo}`

| Entry | Organization | Repository |
|-------|--------------|------------|
| DocuSeal | docusealco | docuseal |
| Documenso | documenso | documenso |
| LibreSign | LibreSign | libresign |

**Sources:** [submissions/DocuSeal.yaml:8](), [submissions/Documenso.yaml:8](), [submissions/LibreSign.yaml:8]()

---

## Alternatives Array Structure

### Single vs. Multiple Alternatives

All three Digital Signature submissions use the minimal array structure with a single alternative:

```yaml
alts_links:
- https://www.docusign.com/
alts_names:
- DocuSign
```

This contrasts with other categories that may list multiple alternatives. For comparison with multi-alternative patterns, see [Auth & SSO Examples](#7.2) and [Diverse Category Examples](#7.3).

**Sources:** [submissions/DocuSeal.yaml:1-4](), [submissions/Documenso.yaml:1-4](), [submissions/LibreSign.yaml:1-4]()

---

## Automation Integration

### Workflow Trigger Points

```mermaid
graph TB
    subgraph "GitHub Events"
        E1["Push to<br/>submissions/DocuSeal.yaml"]
        E2["Push to<br/>submissions/Documenso.yaml"]
        E3["Push to<br/>submissions/LibreSign.yaml"]
        E4["PR Merge Event"]
    end
    
    subgraph "Workflow Files"
        WF1["push_to_yaml.yaml"]
        WF2["merge_created_new_yaml.yaml"]
    end
    
    subgraph "Python Scripts"
        BUILD["build_readme.py"]
    end
    
    subgraph "Output"
        README["README.md<br/>Lines 96-98"]
    end
    
    E1 --> WF1
    E2 --> WF1
    E3 --> WF1
    E4 --> WF2
    
    WF1 --> BUILD
    WF2 --> BUILD
    
    BUILD --> README
```

When any Digital Signature YAML file is modified, the automation system (documented in [YAML to README Workflows](#3.1)) regenerates the README.md table entries for all three companies while maintaining alphabetical order within the category.

**Sources:** [submissions/DocuSeal.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/LibreSign.yaml:1-9]()

---

## Best Practices Demonstrated

### 1. Consistent Category Naming

All entries use the exact string `Digital Signature` (not "Digital Signatures" or "E-Signature"), ensuring proper grouping in the README.md table.

```yaml
category: Digital Signature  # Consistent across all three
```

**Sources:** [submissions/DocuSeal.yaml:5](), [submissions/Documenso.yaml:5](), [submissions/LibreSign.yaml:5]()

---

### 2. Alternative Link Completeness

All alternative links include the full HTTPS URL with proper domain:

```yaml
alts_links:
- https://www.docusign.com/  # Full URL, not just "docusign.com"
```

**Sources:** [submissions/DocuSeal.yaml:1-2](), [submissions/Documenso.yaml:1-2](), [submissions/LibreSign.yaml:1-2]()

---

### 3. GitHub Link Format

All GitHub links follow the canonical format without trailing slashes or additional paths:

```yaml
gh_link: https://github.com/docusealco/docuseal  # Not /tree/main or /issues
```

**Sources:** [submissions/DocuSeal.yaml:8](), [submissions/Documenso.yaml:8](), [submissions/LibreSign.yaml:8]()

---

## Common Mistakes to Avoid

Based on analysis of these three well-formed examples, contributors should avoid:

1. **Inconsistent category capitalization**: Use `Digital Signature`, not `digital signature` or `Digital signature`
2. **Missing protocol in URLs**: Always include `https://` for all link fields
3. **Trailing slashes inconsistency**: While LibreSign uses a trailing slash in `link`, it's better to omit for consistency
4. **Array syntax errors**: Ensure proper YAML list formatting with `- ` prefix for array items

**Sources:** [submissions/DocuSeal.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/LibreSign.yaml:1-9]()

---

## Validation Against Inclusion Criteria

All three Digital Signature entries meet the repository's inclusion criteria (detailed in [Inclusion Criteria](#4.1)):

| Criterion | DocuSeal | Documenso | LibreSign |
|-----------|----------|-----------|-----------|
| 100+ GitHub stars | ✓ | ✓ | ✓ |
| Open-source based | ✓ | ✓ | ✓ |
| Private for-profit | ✓ | ✓ | ✓* |
| Founded <10 years ago | ✓ | ✓ | ✓ |
| Known SaaS competitor | ✓ (DocuSign) | ✓ (DocuSign) | ✓ (DocuSign) |

*Note: LibreSign's `.coop` TLD suggests cooperative structure but still qualifies as it operates commercially.

**Sources:** [submissions/DocuSeal.yaml:1-9](), [submissions/Documenso.yaml:1-9](), [submissions/LibreSign.yaml:1-9](), [README.md:8-13]()

---

# Page: Auth & SSO Examples

# Auth & SSO Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [submissions/Encore.yaml](submissions/Encore.yaml)
- [submissions/Gitpod.yaml](submissions/Gitpod.yaml)
- [submissions/Hanko.yaml](submissions/Hanko.yaml)
- [submissions/Novu.yaml](submissions/Novu.yaml)
- [submissions/Objectiv.yaml](submissions/Objectiv.yaml)
- [submissions/Warrant.yaml](submissions/Warrant.yaml)
- [submissions/Zitadel.yaml](submissions/Zitadel.yaml)

</details>



## Purpose and Scope

This page provides detailed walkthroughs of well-formed submissions in the **Auth & SSO** (Authentication and Single Sign-On) category. The examples demonstrate how to properly document authentication and access control solutions while capturing their competitive positioning against proprietary SaaS alternatives.

The three reference submissions covered are:
- **Zitadel** - User authentication and session management framework
- **Hanko** - Passkey-first authentication framework  
- **Warrant** - Authorization and access control as a service

For general submission schema documentation, see [YAML Submission Schema](#2.2). For inclusion criteria, see [Inclusion Criteria](#4.1). For examples from other categories, see [Digital Signature Examples](#7.1) and [Diverse Category Examples](#7.3).

---

## Auth & SSO Category Context

The Auth & SSO category contains open-source alternatives to proprietary authentication and authorization platforms. These submissions consistently compete against the same dominant SaaS providers: **Okta** and **Auth0**. This category demonstrates a mature, well-defined competitive landscape where market leaders are clearly established.

**Sources:** [submissions/Zitadel.yaml:1-12](), [submissions/Hanko.yaml:1-12](), [submissions/Warrant.yaml:1-12]()

---

## Competitive Landscape Pattern

```mermaid
graph TB
    subgraph "Open-Source Alternatives"
        Zitadel["Zitadel<br/>(submissions/Zitadel.yaml)"]
        Hanko["Hanko<br/>(submissions/Hanko.yaml)"]
        Warrant["Warrant<br/>(submissions/Warrant.yaml)"]
    end
    
    subgraph "Proprietary SaaS Leaders"
        Okta["Okta<br/>(okta.com)"]
        Auth0["Auth0<br/>(auth0.com)"]
    end
    
    Zitadel -->|"alts_names[0]"| Okta
    Zitadel -->|"alts_names[1]"| Auth0
    Hanko -->|"alts_names[0]"| Okta
    Hanko -->|"alts_names[1]"| Auth0
    Warrant -->|"alts_names[0]"| Okta
    Warrant -->|"alts_names[1]"| Auth0
    
    Zitadel -.->|"alts_links[0]"| Okta
    Zitadel -.->|"alts_links[1]"| Auth0
    Hanko -.->|"alts_links[0]"| Okta
    Hanko -.->|"alts_links[1]"| Auth0
    Warrant -.->|"alts_links[0]"| Okta
    Warrant -.->|"alts_links[1]"| Auth0
```

**Diagram: Auth & SSO Competitive Mapping**

All three submissions reference the same two proprietary alternatives, creating a consistent competitive narrative. The `alts_names` and `alts_links` arrays maintain parallel structures, with array indices corresponding to the same competitor.

**Sources:** [submissions/Zitadel.yaml:1-6](), [submissions/Hanko.yaml:1-6](), [submissions/Warrant.yaml:1-6]()

---

## Zitadel Example

### Full YAML Structure

```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Zitadel
description: User authentication and session management framework
gh_link: https://github.com/zitadel/zitadel
link: https://zitadel.com/
```

### Field Analysis

| Field | Value | Notes |
|-------|-------|-------|
| `company_name` | `Zitadel` | Used as primary identifier and README table entry |
| `category` | `Auth & SSO` | Matches category taxonomy exactly |
| `description` | `User authentication and session management framework` | Focuses on core functionality (authentication + session management) |
| `link` | `https://zitadel.com/` | Official website with trailing slash |
| `gh_link` | `https://github.com/zitadel/zitadel` | Repository matches company name pattern |
| `alts_names` | `['Okta', 'Auth0']` | Two-element array of competitor names |
| `alts_links` | `['https://okta.com/', 'https://auth0.com/']` | Parallel array with homepage URLs |

**Key Observation:** The description emphasizes the comprehensive nature of the solution ("authentication **and** session management") rather than a narrow feature focus.

**Sources:** [submissions/Zitadel.yaml:1-12]()

---

## Hanko Example

### Full YAML Structure

```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Hanko
description: Passkey-first authentication framework
gh_link: https://github.com/teamhanko/hanko
link: https://www.hanko.io
```

### Field Analysis

| Field | Value | Notes |
|-------|-------|-------|
| `company_name` | `Hanko` | Simple, single-word identifier |
| `category` | `Auth & SSO` | Same category as Zitadel and Warrant |
| `description` | `Passkey-first authentication framework` | Highlights differentiator (passkey-first approach) |
| `link` | `https://www.hanko.io` | Note: no trailing slash (variant formatting) |
| `gh_link` | `https://github.com/teamhanko/hanko` | Organization name differs from company name (`teamhanko`) |
| `alts_names` | `['Okta', 'Auth0']` | Identical to Zitadel's competitors |
| `alts_links` | `['https://okta.com/', 'https://auth0.com/']` | Identical to Zitadel's competitor links |

**Key Observation:** The description immediately differentiates Hanko from generic authentication solutions by emphasizing its **passkey-first** architecture. This is a specific technical positioning that distinguishes it from Zitadel's broader "session management" approach.

**Sources:** [submissions/Hanko.yaml:1-12]()

---

## Warrant Example

### Full YAML Structure

```yaml
alts_links:
- https://okta.com/
- https://auth0.com/
alts_names:
- Okta
- Auth0
category: Auth & SSO
company_name: Warrant
description: Authorization and access control as a service
gh_link: https://github.com/warrant-dev/warrant
link: https://warrant.dev/
```

### Field Analysis

| Field | Value | Notes |
|-------|-------|-------|
| `company_name` | `Warrant` | Single-word identifier |
| `category` | `Auth & SSO` | Consistent with other entries |
| `description` | `Authorization and access control as a service` | Focuses on authorization vs. authentication |
| `link` | `https://warrant.dev/` | Uses `.dev` TLD, trailing slash |
| `gh_link` | `https://github.com/warrant-dev/warrant` | Organization uses `-dev` suffix pattern |
| `alts_names` | `['Okta', 'Auth0']` | Same competitors as other Auth & SSO entries |
| `alts_links` | `['https://okta.com/', 'https://auth0.com/']` | Identical competitor link structure |

**Key Observation:** Warrant distinguishes itself by focusing on **authorization** (access control) rather than **authentication** (identity verification). The description explicitly frames it as a service offering ("as a service") rather than a framework.

**Sources:** [submissions/Warrant.yaml:1-12]()

---

## YAML Schema Field Mapping

```mermaid
graph LR
    subgraph "YAML File Structure"
        YF["submissions/Zitadel.yaml"]
        
        YF --> alts_links["alts_links:<br/>List[str]"]
        YF --> alts_names["alts_names:<br/>List[str]"]
        YF --> category["category:<br/>str"]
        YF --> company_name["company_name:<br/>str"]
        YF --> description["description:<br/>str"]
        YF --> gh_link["gh_link:<br/>str"]
        YF --> link["link:<br/>str"]
    end
    
    subgraph "Example Values (Zitadel)"
        alts_links --> AL1["['https://okta.com/',<br/>'https://auth0.com/']"]
        alts_names --> AN1["['Okta', 'Auth0']"]
        category --> CAT1["'Auth & SSO'"]
        company_name --> CN1["'Zitadel'"]
        description --> DESC1["'User authentication and<br/>session management framework'"]
        gh_link --> GH1["'https://github.com/zitadel/zitadel'"]
        link --> LNK1["'https://zitadel.com/'"]
    end
    
    subgraph "Processing by build_readme.py"
        AL1 --> PROC["Line 45-120:<br/>Table generation"]
        AN1 --> PROC
        CAT1 --> PROC
        CN1 --> PROC
        DESC1 --> PROC
        GH1 --> PROC
        LNK1 --> PROC
        
        PROC --> README["README.md entry"]
    end
```

**Diagram: YAML to README.md Processing Pipeline**

The diagram shows how the seven required YAML fields map to their data types and are consumed by `build_readme.py` to generate README.md table rows. Each field is mandatory and must conform to the specified type.

**Sources:** [submissions/Zitadel.yaml:1-12]()

---

## Comparative Analysis Table

| Attribute | Zitadel | Hanko | Warrant |
|-----------|---------|-------|---------|
| **File Path** | `submissions/Zitadel.yaml` | `submissions/Hanko.yaml` | `submissions/Warrant.yaml` |
| **Primary Focus** | Authentication + Session Mgmt | Passkey Authentication | Authorization + Access Control |
| **Architecture Type** | Framework | Framework | Service |
| **GitHub Org** | `zitadel` | `teamhanko` | `warrant-dev` |
| **Website TLD** | `.com` | `.io` | `.dev` |
| **Alternative Count** | 2 | 2 | 2 |
| **Alternative #1** | Okta | Okta | Okta |
| **Alternative #2** | Auth0 | Auth0 | Auth0 |
| **Description Length** | 47 characters | 38 characters | 45 characters |
| **URL Trailing Slash** | Yes | No | Yes |

### Key Patterns Identified

1. **Consistent Competitive Landscape**: All three submissions reference Okta and Auth0 in the same order
2. **Technical Differentiation**: Each product has a distinct technical focus:
   - Zitadel: Broad coverage (auth + sessions)
   - Hanko: Specific technology (passkeys)
   - Warrant: Specific domain (authorization)
3. **Framework vs. Service**: Two position as "frameworks", one as "service"
4. **GitHub Organization Naming**: Varies from exact match (`zitadel/zitadel`) to suffixed (`warrant-dev/warrant`) to prefixed (`teamhanko/hanko`)

**Sources:** [submissions/Zitadel.yaml:1-12](), [submissions/Hanko.yaml:1-12](), [submissions/Warrant.yaml:1-12]()

---

## Alternatives Array Structure

```mermaid
graph TD
    subgraph "alts_names Array"
        AN["alts_names"]
        AN --> AN0["Index 0: 'Okta'"]
        AN --> AN1["Index 1: 'Auth0'"]
    end
    
    subgraph "alts_links Array"
        AL["alts_links"]
        AL --> AL0["Index 0: 'https://okta.com/'"]
        AL --> AL1["Index 1: 'https://auth0.com/'"]
    end
    
    AN0 -.->|"Parallel mapping"| AL0
    AN1 -.->|"Parallel mapping"| AL1
    
    subgraph "Validation Requirements"
        VAL["Array Structure Rules"]
        VAL --> R1["Same length"]
        VAL --> R2["Same ordering"]
        VAL --> R3["Index correspondence"]
    end
    
    AN -.-> VAL
    AL -.-> VAL
```

**Diagram: Alternative Array Parallel Structure**

The `alts_names` and `alts_links` arrays must maintain strict index correspondence. Element at index `i` in `alts_names` must correspond to the URL at index `i` in `alts_links`. This parallel array structure is validated by `build_readme.py` during README generation.

**Sources:** [submissions/Zitadel.yaml:1-6](), [submissions/Hanko.yaml:1-6](), [submissions/Warrant.yaml:1-6]()

---

## Best Practices Demonstrated

### 1. Description Specificity

Each example uses precise technical terminology to differentiate its offering:

- **Zitadel**: `"User authentication and session management framework"`
  - Keywords: authentication, session management, framework
  
- **Hanko**: `"Passkey-first authentication framework"`
  - Keywords: passkey-first (technical approach), authentication, framework
  
- **Warrant**: `"Authorization and access control as a service"`
  - Keywords: authorization, access control, as a service (delivery model)

**Sources:** [submissions/Zitadel.yaml:9](), [submissions/Hanko.yaml:9](), [submissions/Warrant.yaml:9]()

### 2. Competitive Context Consistency

All three entries compete against the same two vendors, establishing a clear market category:

```yaml
alts_names:
- Okta
- Auth0
```

This consistency signals a mature market where dominant players are well-established and widely recognized.

**Sources:** [submissions/Zitadel.yaml:4-6](), [submissions/Hanko.yaml:4-6](), [submissions/Warrant.yaml:4-6]()

### 3. URL Formatting Standards

**Official Links (`link` field):**
- Protocol: Always HTTPS
- Domain: Matches company branding
- Path: Homepage (root or minimal path)
- Trailing slash: Varies (acceptable)

**Alternative Links (`alts_links` field):**
- Protocol: Always HTTPS
- Domain: Canonical homepage
- Path: Root directory
- Trailing slash: Consistent within array

**Sources:** [submissions/Zitadel.yaml:11](), [submissions/Hanko.yaml:11](), [submissions/Warrant.yaml:11]()

### 4. GitHub Repository Structure

Each entry follows the pattern: `https://github.com/{organization}/{repository}`

| Entry | Organization | Repository | Pattern |
|-------|-------------|------------|---------|
| Zitadel | `zitadel` | `zitadel` | Exact match |
| Hanko | `teamhanko` | `hanko` | Prefixed org |
| Warrant | `warrant-dev` | `warrant` | Suffixed org |

All three use the company name as the repository name, with variations in organization naming.

**Sources:** [submissions/Zitadel.yaml:10](), [submissions/Hanko.yaml:10](), [submissions/Warrant.yaml:10]()

---

## File Location and Naming

All Auth & SSO submissions reside in the `submissions/` directory with the naming pattern:

```
submissions/{CompanyName}.yaml
```

- `submissions/Zitadel.yaml`
- `submissions/Hanko.yaml`
- `submissions/Warrant.yaml`

The file name must exactly match the `company_name` field value (case-sensitive) with a `.yaml` extension.

**Sources:** [submissions/Zitadel.yaml:1](), [submissions/Hanko.yaml:1](), [submissions/Warrant.yaml:1]()

---

## Usage in Automation Workflows

These YAML files are consumed by multiple automation scripts:

1. **`build_readme.py`**: Reads all `submissions/*.yaml` files, parses them, and generates README.md table entries sorted by category and company name.

2. **`create_yamls.py`**: Performs the reverse operation, parsing README.md entries and generating/updating YAML files.

3. **GitHub Actions Workflows**: Trigger the above scripts on PR merges or direct pushes to maintain bidirectional synchronization.

For detailed workflow documentation, see [YAML to README Workflows](#3.1) and [README to YAML Workflows](#3.2).

**Sources:** [submissions/Zitadel.yaml:1-12](), [submissions/Hanko.yaml:1-12](), [submissions/Warrant.yaml:1-12]()

---

# Page: Diverse Category Examples

# Diverse Category Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [submissions/OpenStatus.yaml](submissions/OpenStatus.yaml)
- [submissions/Plane.yaml](submissions/Plane.yaml)
- [submissions/Tolgee.yaml](submissions/Tolgee.yaml)
- [submissions/Trench.yaml](submissions/Trench.yaml)

</details>



## Purpose and Scope

This page demonstrates well-formed submission examples from various product categories outside Digital Signatures ([7.1](#7.1)) and Auth & SSO ([7.2](#7.2)). The examples showcase how the seven-field YAML schema ([2.2](#2.2)) flexibly accommodates different software domains while maintaining consistent structure and data quality.

The four categories covered here are:
- **Project Management** - collaborative planning and task tracking tools
- **Localization (i18n)** - translation and internationalization platforms
- **Product Analytics** - user behavior and event tracking infrastructure
- **Observability and Monitoring** - system health and performance monitoring

For the complete category taxonomy, see [2.3](#2.3). For inclusion criteria applicable to all submissions, see [4.1](#4.1).

---

## Category Distribution Overview

The following table summarizes the four diverse category examples examined in this document:

| Category | Company | Primary Alternatives | GitHub Repository | Specialization |
|----------|---------|---------------------|-------------------|----------------|
| Project Management | Plane | Linear, JIRA, Trello, Height | makeplane/plane | Issue tracking and sprint planning |
| Localization (i18n) | Tolgee | Lokalise, Transifex, Crowdin, POEditor | tolgee/tolgee-platform | Developer-translator collaboration |
| Product Analytics | Trench | Segment, Google Analytics, Amplitude | FrigadeHQ/trench | Analytics infrastructure |
| Observability and Monitoring | OpenStatus | DataDog, NewRelic | openstatusHQ/openstatus | Synthetic monitoring |

**Sources:** [submissions/Plane.yaml:1-16](), [submissions/Tolgee.yaml:1-16](), [submissions/Trench.yaml:1-14](), [submissions/OpenStatus.yaml:1-12]()

---

## YAML Schema Application Across Categories

```mermaid
graph TB
    subgraph "YAML Field Structure"
        SCHEMA["Seven-Field Schema<br/>(2.2)"]
        SCHEMA --> F1["company_name"]
        SCHEMA --> F2["description"]
        SCHEMA --> F3["category"]
        SCHEMA --> F4["link"]
        SCHEMA --> F5["gh_link"]
        SCHEMA --> F6["alts_names[]"]
        SCHEMA --> F7["alts_links[]"]
    end
    
    subgraph "Project Management: submissions/Plane.yaml"
        PM["Plane.yaml"]
        PM --> PM1["company_name: Plane"]
        PM --> PM2["category: Project Management"]
        PM --> PM3["alts_names: [Linear, JIRA, Trello, Height]"]
        PM --> PM4["gh_link: github.com/makeplane/plane"]
    end
    
    subgraph "Localization: submissions/Tolgee.yaml"
        LOC["Tolgee.yaml"]
        LOC --> LOC1["company_name: Tolgee"]
        LOC --> LOC2["category: Localization (i18n)"]
        LOC --> LOC3["alts_names: [Lokalise, Transifex, Crowdin, POEditor]"]
        LOC --> LOC4["gh_link: github.com/tolgee/tolgee-platform"]
    end
    
    subgraph "Product Analytics: submissions/Trench.yaml"
        ANAL["Trench.yaml"]
        ANAL --> ANAL1["company_name: Trench"]
        ANAL --> ANAL2["category: Product Analytics"]
        ANAL --> ANAL3["alts_names: [Segment, Google Analytics, Amplitude]"]
        ANAL --> ANAL4["gh_link: github.com/FrigadeHQ/trench"]
    end
    
    subgraph "Observability: submissions/OpenStatus.yaml"
        OBS["OpenStatus.yaml"]
        OBS --> OBS1["company_name: OpenStatus"]
        OBS --> OBS2["category: Observability and monitoring"]
        OBS --> OBS3["alts_names: [DataDog, NewRelic]"]
        OBS --> OBS4["gh_link: github.com/openstatusHQ/openstatus"]
    end
    
    F1 -.->|"Applied to"| PM1
    F1 -.->|"Applied to"| LOC1
    F1 -.->|"Applied to"| ANAL1
    F1 -.->|"Applied to"| OBS1
    
    F3 -.->|"Applied to"| PM2
    F3 -.->|"Applied to"| LOC2
    F3 -.->|"Applied to"| ANAL2
    F3 -.->|"Applied to"| OBS2
```

**Diagram: YAML Schema Universality Across Product Domains**

This diagram illustrates how the same seven-field structure defined in [submissions/*.yaml]() accommodates fundamentally different software categories. The `category` field differentiates product domains while `alts_names` and `alts_links` arrays scale to varying numbers of competitors (2-4 alternatives shown).

**Sources:** [submissions/Plane.yaml:1-16](), [submissions/Tolgee.yaml:1-16](), [submissions/Trench.yaml:1-14](), [submissions/OpenStatus.yaml:1-12]()

---

## Project Management: Plane

### Submission Structure

```yaml
alts_links:
- https://linear.app/
- https://www.atlassian.com/software/jira
- https://trello.com/
- https://height.app/
alts_names:
- Linear
- JIRA
- Trello
- Height
category: Project Management
company_name: Plane
description: Alternative to Linear, JIRA, Trello and Height
gh_link: https://github.com/makeplane/plane
link: https://plane.so/
```

### Key Characteristics

- **Four-Competitor Landscape**: Demonstrates maximum alternative count in repository (tied with Tolgee)
- **Diverse Competitor Types**: Includes legacy (JIRA), modern SaaS (Linear, Height), and freemium (Trello) alternatives
- **Explicit Description Pattern**: Description field directly references all four alternatives by name
- **Repository Namespace**: Uses `makeplane` organization, indicating corporate GitHub account structure

**Sources:** [submissions/Plane.yaml:1-16]()

---

## Localization (i18n): Tolgee

### Submission Structure

```yaml
alts_links:
- https://www.lokalise.com/
- https://www.transifex.com/
- https://crowdin.com/
- https://poeditor.com/
alts_names:
- Lokalise
- Transifex
- Crowdin
- POEditor
category: Localization (i18n)
company_name: Tolgee
description: Developer & translator friendly web-based localization platform
gh_link: https://github.com/tolgee/tolgee-platform
link: https://tolgee.io
```

### Key Characteristics

- **Specialized Category Naming**: Uses parenthetical notation `(i18n)` for technical abbreviation clarity
- **User Persona in Description**: Explicitly mentions target users "Developer & translator friendly"
- **Repository Suffix Pattern**: GitHub repository named `tolgee-platform` vs company name `Tolgee`
- **Homogeneous Competitive Set**: All four alternatives are dedicated localization platforms (vs multi-tool suites)

**Sources:** [submissions/Tolgee.yaml:1-16]()

---

## Product Analytics: Trench

### Submission Structure

```yaml
alts_links:
- https://segment.io
- https://analytics.google.com
- https://amplitude.com
alts_names:
- Segment
- Google Analytics
- Amplitude
category: Product Analytics
company_name: Trench
description: Open source analytics infrastructure
gh_link: https://github.com/FrigadeHQ/trench
link: https://trench.dev
```

### Key Characteristics

- **Infrastructure Positioning**: Description emphasizes "infrastructure" over "platform" or "tool"
- **Tech Giant Inclusion**: Lists Google Analytics alongside startups (Segment, Amplitude)
- **Organization Mismatch**: GitHub organization `FrigadeHQ` differs from company name `Trench`
- **Three-Alternative Pattern**: Shows standard competitive set size (3 alternatives)

**Sources:** [submissions/Trench.yaml:1-14]()

---

## Observability and Monitoring: OpenStatus

### Submission Structure

```yaml
alts_links:
- https://www.datadoghq.com/
- https://newrelic.com/
alts_names:
- DataDog
- NewRelic
category: Observability and monitoring
company_name: OpenStatus
description: Synthetic monitoring platform
gh_link: https://github.com/openstatusHQ/openstatus
link: https://openstatus.dev/
```

### Key Characteristics

- **Minimal Competitive Set**: Only two alternatives (lowest in this example set)
- **Domain Extension Pattern**: Uses `.dev` TLD vs `.io`, `.com`, or `.so` seen in other examples
- **Lowercase Category**: Category value uses lowercase "monitoring" (inconsistent with capitalization in other categories)
- **Specific Monitoring Type**: Description specifies "Synthetic monitoring" vs generic "monitoring"

**Sources:** [submissions/OpenStatus.yaml:1-12]()

---

## Competitive Landscape Patterns

```mermaid
graph LR
    subgraph "Alternative Count Distribution"
        PLANE["Plane<br/>4 alternatives"]
        TOLGEE["Tolgee<br/>4 alternatives"]
        TRENCH["Trench<br/>3 alternatives"]
        OPENSTATUS["OpenStatus<br/>2 alternatives"]
    end
    
    subgraph "Competitor Type Taxonomy"
        LEGACY["Legacy Enterprise<br/>JIRA"]
        MODERN["Modern SaaS<br/>Linear, Height, Segment, Amplitude"]
        FREEMIUM["Freemium/Free Tier<br/>Trello, Google Analytics"]
        ESTABLISHED["Established APM<br/>DataDog, NewRelic"]
        SPECIALIZED["Specialized Platforms<br/>Lokalise, Transifex, Crowdin, POEditor"]
    end
    
    PLANE --> LEGACY
    PLANE --> MODERN
    PLANE --> FREEMIUM
    
    TRENCH --> MODERN
    TRENCH --> FREEMIUM
    
    OPENSTATUS --> ESTABLISHED
    
    TOLGEE --> SPECIALIZED
```

**Diagram: Competitive Positioning Patterns Across Submissions**

This diagram maps how different submissions position themselves against varied competitor archetypes. The `alts_names` and `alts_links` arrays in each YAML file encode competitive intelligence, ranging from 2-4 alternatives with differing market strategies.

**Sources:** [submissions/Plane.yaml:1-16](), [submissions/Tolgee.yaml:1-16](), [submissions/Trench.yaml:1-14](), [submissions/OpenStatus.yaml:1-12]()

---

## Field-by-Field Comparative Analysis

### Description Field Patterns

| Company | Description Strategy | Word Count | Positioning Type |
|---------|---------------------|------------|------------------|
| Plane | Explicit alternative listing | 8 words | Competitive replacement |
| Tolgee | User persona + feature highlight | 6 words | Target audience focus |
| Trench | Technical architecture emphasis | 4 words | Infrastructure play |
| OpenStatus | Specific monitoring type | 3 words | Niche specialization |

### GitHub Repository Naming Conventions

| Company Name | GitHub Organization | Repository Name | Pattern |
|--------------|-------------------|-----------------|---------|
| Plane | `makeplane` | `plane` | Prefixed org name |
| Tolgee | `tolgee` | `tolgee-platform` | Suffixed repo name |
| Trench | `FrigadeHQ` | `trench` | Unrelated org name |
| OpenStatus | `openstatusHQ` | `openstatus` | Suffixed org name |

The repository naming analysis reveals no standardized pattern. When automation scripts like `build_readme.py` process the `gh_link` field, they extract GitHub star counts but do not validate org/repo naming consistency.

**Sources:** [submissions/Plane.yaml:14](), [submissions/Tolgee.yaml:14](), [submissions/Trench.yaml:12](), [submissions/OpenStatus.yaml:10]()

### URL Domain Extensions

The `link` field shows diverse domain strategies:

- **Plane**: `.so` (Somalia TLD, popular for software)
- **Tolgee**: `.io` (British Indian Ocean Territory, tech industry standard)
- **Trench**: `.dev` (Google Registry, developer-focused)
- **OpenStatus**: `.dev/` (with trailing slash)

All submissions follow HTTPS protocol. The trailing slash inconsistency in [submissions/OpenStatus.yaml:11]() demonstrates lax validation—the YAML schema does not enforce URL normalization.

**Sources:** [submissions/Plane.yaml:15](), [submissions/Tolgee.yaml:15](), [submissions/Trench.yaml:13](), [submissions/OpenStatus.yaml:11]()

---

## Category Field Capitalization Analysis

```mermaid
graph TD
    CAT_FIELD["category field<br/>in YAML schema"]
    
    CAT_FIELD --> TITLE_CASE["Title Case Pattern"]
    CAT_FIELD --> MIXED_CASE["Mixed Case Pattern"]
    
    TITLE_CASE --> PLANE_CAT["'Project Management'<br/>submissions/Plane.yaml:11"]
    TITLE_CASE --> TOLGEE_CAT["'Localization (i18n)'<br/>submissions/Tolgee.yaml:11"]
    TITLE_CASE --> TRENCH_CAT["'Product Analytics'<br/>submissions/Trench.yaml:9"]
    
    MIXED_CASE --> OPEN_CAT["'Observability and monitoring'<br/>submissions/OpenStatus.yaml:7"]
    
    README_BUILD["build_readme.py"]
    
    PLANE_CAT -.->|"Processed by"| README_BUILD
    TOLGEE_CAT -.->|"Processed by"| README_BUILD
    TRENCH_CAT -.->|"Processed by"| README_BUILD
    OPEN_CAT -.->|"Processed by"| README_BUILD
    
    README_BUILD --> MARKDOWN_TABLE["README.md category column"]
```

**Diagram: Category Field Processing Through build_readme.py**

The `category` field lacks enforced capitalization rules. Three submissions use title case (each word capitalized), while OpenStatus uses lowercase "monitoring". The `build_readme.py` script processes these values verbatim without normalization, preserving the inconsistency in the generated README.md table.

**Sources:** [submissions/Plane.yaml:11](), [submissions/Tolgee.yaml:11](), [submissions/Trench.yaml:9](), [submissions/OpenStatus.yaml:7]()

---

## Schema Flexibility Demonstration

### Array Field Scalability

The `alts_names` and `alts_links` arrays demonstrate schema flexibility:

```yaml
# Minimum case (2 alternatives) - OpenStatus.yaml
alts_names:
- DataDog
- NewRelic

# Standard case (3 alternatives) - Trench.yaml
alts_names:
- Segment
- Google Analytics
- Amplitude

# Maximum observed case (4 alternatives) - Plane.yaml, Tolgee.yaml
alts_names:
- Linear
- JIRA
- Trello
- Height
```

The YAML list syntax accommodates variable-length alternative sets without schema modification. No submissions in this dataset exceed four alternatives, though the schema technically supports unlimited entries.

**Sources:** [submissions/OpenStatus.yaml:4-6](), [submissions/Trench.yaml:5-8](), [submissions/Plane.yaml:6-10]()

### Optional Field Usage

All four submissions utilize all seven required fields. The YAML schema defined in [2.2](#2.2) does not specify optional fields, indicating a strict data model. The synchronization scripts ([3.3](#3.3)) expect complete field coverage when generating README.md entries.

**Sources:** [submissions/Plane.yaml:1-16](), [submissions/Tolgee.yaml:1-16](), [submissions/Trench.yaml:1-14](), [submissions/OpenStatus.yaml:1-12]()

---

## Validation Gaps Identified

Based on these diverse examples, the following validation gaps exist in the submission workflow:

1. **Category Capitalization**: No enforcement of title case or lowercase standards ([submissions/OpenStatus.yaml:7]())
2. **URL Trailing Slashes**: Inconsistent normalization ([submissions/OpenStatus.yaml:11]())
3. **GitHub Org/Repo Naming**: No validation that organization name relates to company name ([submissions/Trench.yaml:12]())
4. **Description Length Limits**: Ranges from 3-8 words with no enforced minimum/maximum
5. **Alternative Count Bounds**: No specified minimum (observed: 2) or maximum (observed: 4)

These gaps do not prevent successful README generation via `build_readme.py`, but could impact data quality for programmatic consumers of the YAML files.

**Sources:** [submissions/OpenStatus.yaml:7-11](), [submissions/Trench.yaml:12](), [submissions/Plane.yaml:13]()

---

## Contribution Method Applicability

These diverse category examples can be submitted via any of the three contribution methods documented in [4](#4):

1. **YAML Submission ([4.2](#4.2))**: Create files matching the structure shown above in `submissions/` directory
2. **Direct README Edit ([4.3](#4.3))**: Add formatted markdown table rows under appropriate category headers
3. **CLI Script ([4.4](#4.4))**: Use `add_company.py` with category parameter

All methods converge on the same seven-field data model. The automation layer ([3](#3)) ensures bidirectional synchronization regardless of entry point.