<!-- source: DeepWiki mcp.deepwiki.com · repo RunaCapital/awesome-oss-alternatives · page 2 Data Model & Structure · fetched 2026-11-17 -->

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

