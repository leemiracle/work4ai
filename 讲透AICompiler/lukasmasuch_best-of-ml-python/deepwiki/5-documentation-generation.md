<!-- source: DeepWiki mcp.deepwiki.com · repo lukasmasuch/best-of-ml-python · page 5 Documentation Generation · fetched 2026-11-17 -->

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/footer.md](config/footer.md)
- [config/header.md](config/header.md)
- [history/2022-06-19_changes.md](history/2022-06-19_changes.md)
- [history/2022-06-19_projects.csv](history/2022-06-19_projects.csv)
- [history/2025-10-02_changes.md](history/2025-10-02_changes.md)
- [history/2025-10-02_projects.csv](history/2025-10-02_projects.csv)
- [latest-changes.md](latest-changes.md)

</details>



This document explains how the markdown documentation files (README.md, latest-changes.md, etc.) are automatically generated from structured project data and templates. The documentation generation system transforms the project data in `projects.yaml` into human-readable markdown files with formatted project listings, statistics, and badges.

For information about the data pipeline that collects metrics before documentation generation, see [Data Collection Pipeline](#2.2). For details on how project scores are calculated, see [Quality Scoring System](#1.2).

---

## Overview

The documentation generation system operates as a **template-based markdown compiler** that takes three primary inputs and produces multiple output artifacts:

**Inputs:**
- `projects.yaml` - structured project data (920 projects)
- `config/header.md` - markdown template for README header
- `config/footer.md` - markdown template for README footer

**Outputs:**
- `README.md` - primary documentation file with all project listings
- `latest-changes.md` - trending report with up/down/added projects
- `history/YYYY-MM-DD_*.md` - timestamped change logs

The generation is orchestrated by the external `best-of-generator` tool during the weekly automated workflow. This tool merges templates with data, formats project entries, generates badges, and injects dynamic statistics.

---

## Template System Architecture

```mermaid
graph TB
    subgraph "Template Inputs"
        HEADER["config/header.md<br/>Lines 1-31"]
        FOOTER["config/footer.md<br/>Lines 1-29"]
        DATA["projects.yaml<br/>920 Projects"]
    end
    
    subgraph "Placeholders"
        PH1["{project_count}<br/>Total projects"]
        PH2["{stars_count}<br/>Total GitHub stars"]
        PH3["{category_count}<br/>Number of categories"]
    end
    
    subgraph "Generator Logic"
        PARSER["Template Parser<br/>Extract placeholders"]
        COUNTER["Statistics Counter<br/>Calculate totals"]
        FORMATTER["Markdown Formatter<br/>Generate project listings"]
        BADGE["Badge Generator<br/>Create shields.io URLs"]
    end
    
    subgraph "Output Sections"
        OUT_HEAD["README Header<br/>Title + Badges + Intro"]
        OUT_TOC["Table of Contents<br/>Category links"]
        OUT_EXPL["Explanation Section<br/>Symbol legend"]
        OUT_CAT["Category Sections<br/>Project listings"]
        OUT_FOOT["README Footer<br/>Related resources"]
    end
    
    HEADER --> PARSER
    FOOTER --> PARSER
    DATA --> COUNTER
    DATA --> FORMATTER
    
    PARSER --> PH1
    PARSER --> PH2
    PARSER --> PH3
    
    COUNTER --> PH1
    COUNTER --> PH2
    COUNTER --> PH3
    
    PH1 --> OUT_HEAD
    PH2 --> OUT_HEAD
    PH3 --> OUT_HEAD
    
    FORMATTER --> OUT_CAT
    BADGE --> OUT_CAT
    
    OUT_HEAD --> README["README.md"]
    OUT_TOC --> README
    OUT_EXPL --> README
    OUT_CAT --> README
    OUT_FOOT --> README
```

**Diagram: Template Processing Pipeline**

The template system uses **placeholder injection** to insert computed values into predefined positions. The `config/header.md` template contains three key placeholders:

Sources: [config/header.md:1-31]()

---

## Placeholder Syntax and Values

The following placeholders are defined in the header template and replaced during generation:

| Placeholder | Description | Example Value | Location |
|------------|-------------|---------------|----------|
| `{project_count}` | Total number of projects | `920` | [config/header.md:13]() |
| `{stars_count}` | Combined GitHub stars (formatted) | `5.1M` | [config/header.md:20]() |
| `{category_count}` | Number of project categories | `34` | [config/header.md:20]() |

The placeholders appear in both **badge URLs** and **descriptive text**:

```markdown
<!-- Badge with dynamic count -->
<img src="https://img.shields.io/badge/projects-{project_count}-blue.svg?color=5ac4bf">

<!-- Description with dynamic values -->
This curated list contains {project_count} awesome open-source projects 
with a total of {stars_count} stars grouped into {category_count} categories.
```

The generator scans for these curly-brace placeholders, computes their values from the project data, and performs string replacement before writing the final markdown.

Sources: [config/header.md:13-20](), [README.md:13-20]()

---

## Project Listing Generation

Each project entry in the README follows a standardized format with collapsible details sections:

```mermaid
graph LR
    subgraph "Project Entry Structure"
        SUMMARY["<details><summary><br/>Project Title + Stats<br/></summary>"]
        LINKS["Platform Links<br/>GitHub, PyPI, Conda, etc."]
        CODE["Installation Commands<br/>pip, conda, docker"]
    end
    
    YAML["projects.yaml<br/>Entry"] --> SUMMARY
    YAML --> LINKS
    YAML --> CODE
    
    SUMMARY --> MARKDOWN["Project Entry<br/>in README.md"]
    LINKS --> MARKDOWN
    CODE --> MARKDOWN
```

**Diagram: Project Entry Structure**

### Entry Format

A typical project entry includes:

1. **Summary Line** - Title, tier emoji, star count, trending indicator
2. **Platform Links** - GitHub, PyPI, Conda, Docker Hub with metrics
3. **Installation Commands** - Copy-paste commands for each platform

Example from the generated README:

```markdown
<details><summary><b><a href="https://github.com/tensorflow/tensorflow">Tensorflow</a></b> 
(🥇54 ·  ⭐ 190K) - An Open Source Machine Learning Framework for Everyone. 
<code><a href="http://bit.ly/3nYMfla">Apache-2</a></code> 
<code><img src="https://git.io/JLy1A" style="display:inline;" width="13" height="13"></code></summary>

- [GitHub](https://github.com/tensorflow/tensorflow) 
  (👨‍💻 4.9K · 🔀 75K · 📦 540K · 📋 42K - 4% open · ⏱️ 02.10.2025):
  ```
  git clone https://github.com/tensorflow/tensorflow
  ```
- [PyPi](https://pypi.org/project/tensorflow) (📦 9.4K · ⏱️ 13.08.2025):
  ```
  pip install tensorflow
  ```
</details>
```

Sources: [README.md:102-121]()

---

## Category Organization

The generator groups projects by category and creates a hierarchical structure:

```mermaid
graph TB
    subgraph "Category Processing"
        YAML_CAT["projects.yaml<br/>category field"]
        COUNTER["Count projects<br/>per category"]
        SORTER["Sort by projectrank<br/>within category"]
    end
    
    subgraph "TOC Generation"
        TOC_ENTRY["- [Category Name](#anchor)<br/>_N projects_"]
    end
    
    subgraph "Category Section"
        CAT_HEADER["## Category Name<br/>_Description_"]
        PROJ_LIST["Project 1<br/>Project 2<br/>..."]
    end
    
    YAML_CAT --> COUNTER
    COUNTER --> TOC_ENTRY
    COUNTER --> CAT_HEADER
    
    YAML_CAT --> SORTER
    SORTER --> PROJ_LIST
    
    TOC_ENTRY --> README_TOC["README.md<br/>## Contents"]
    CAT_HEADER --> README_BODY["README.md<br/>Category Sections"]
    PROJ_LIST --> README_BODY
```

**Diagram: Category Organization Flow**

The table of contents section is auto-generated by counting projects in each category:

```markdown
## Contents

- [Machine Learning Frameworks](#machine-learning-frameworks) _64 projects_
- [Data Visualization](#data-visualization) _55 projects_
- [Text Data & NLP](#text-data--nlp) _103 projects_
```

Each category section includes:
- Anchor-linked header
- Brief description
- Projects sorted by `projectrank` (descending)
- "Back to top" navigation link

Sources: [README.md:32-68]()

---

## Badge and Emoji System

The generator creates visual indicators for project quality and status:

### Tier Badges

Projects are assigned tier emojis based on their projectrank score:

| Tier | Emoji | Rank Range | Meaning |
|------|-------|------------|---------|
| Gold | 🥇 | 45-55 | Top-tier projects |
| Silver | 🥈 | 35-44 | High-quality projects |
| Bronze | 🥉 | 25-34 | Solid projects |

### Status Indicators

```mermaid
graph LR
    subgraph "Status Emojis"
        TREND_UP["📈 Trending Up"]
        TREND_DOWN["📉 Trending Down"]
        NEW["🐣 New < 6 months"]
        INACTIVE["💤 Inactive 6+ months"]
        DEAD["💀 Dead 12+ months"]
        ADDED["➕ Recently Added"]
    end
    
    subgraph "Metric Emojis"
        STARS["⭐️ Star count"]
        CONTRIBUTORS["👨‍💻 Contributors"]
        FORKS["🔀 Fork count"]
        ISSUES["📋 Issues"]
        DOWNLOADS["📥 Downloads"]
        DEPENDENTS["📦 Dependents"]
    end
```

**Diagram: Visual Indicator System**

The emoji legend is defined in the "Explanation" section:

```markdown
## Explanation
- 🥇🥈🥉  Combined project-quality score
- ⭐️  Star count from GitHub
- 🐣  New project _(less than 6 months old)_
- 💤  Inactive project _(6 months no activity)_
- 💀  Dead project _(12 months no activity)_
- 📈📉  Project is trending up or down
```

Sources: [README.md:69-93]()

---

## Trending Reports

The `latest-changes.md` file is generated to show projects with significant score changes:

```mermaid
graph TB
    subgraph "Comparison Logic"
        PREV["Previous Snapshot<br/>history/YYYY-MM-DD_projects.csv"]
        CURR["Current Data<br/>Fresh metrics"]
        DIFF["Delta Calculator<br/>Compare projectrank"]
    end
    
    subgraph "Classification"
        UP["📈 Trending Up<br/>Score increased"]
        DOWN["📉 Trending Down<br/>Score decreased"]
        ADDED["➕ Added Projects<br/>New this week"]
    end
    
    subgraph "Output"
        CHANGES["latest-changes.md"]
    end
    
    PREV --> DIFF
    CURR --> DIFF
    
    DIFF --> UP
    DIFF --> DOWN
    CURR --> ADDED
    
    UP --> CHANGES
    DOWN --> CHANGES
    ADDED --> CHANGES
```

**Diagram: Trending Report Generation**

The trending report structure:

```markdown
## 📈 Trending Up

_Projects that have a higher project-quality score compared to the last update. 
There might be a variety of reasons, such as increased downloads or code activity._

- <b><a href="...">networkx</a></b> (🥇46 ·  ⭐ 16K · 📈) - Network Analysis...
- <b><a href="...">nltk</a></b> (🥇46 ·  ⭐ 14K · 📈) - Suite of libraries...

## 📉 Trending Down

_Projects that have a lower project-quality score compared to the last update..._

## ➕ Added Projects

_Projects that were recently added to this best-of list._
```

Sources: [latest-changes.md:1-37](), [history/2025-10-02_changes.md:1-37]()

---

## Shield.io Badge Generation

The system generates dynamic badges using shields.io URLs:

### Badge Types

| Badge | Purpose | URL Pattern |
|-------|---------|-------------|
| Project Count | Show total projects | `https://img.shields.io/badge/projects-{count}-blue.svg` |
| Best-of Badge | Link to best-of.org | `http://bit.ly/3o3EHNN` |
| Release Date | Last update time | `https://img.shields.io/github/release-date/...` |
| License | Code license | `http://bit.ly/{license_code}` |

Example badge generation:

```markdown
<!-- Dynamic project count badge -->
<img src="https://img.shields.io/badge/projects-920-blue.svg?color=5ac4bf">

<!-- GitHub release date badge -->
<img src="https://img.shields.io/github/release-date/ml-tooling/best-of-ml-python?color=green&label=updated">
```

The generator substitutes placeholder values and formats URLs with proper encoding.

Sources: [README.md:12-17]()

---

## Footer Content

The footer template provides static content for the README end sections:

```mermaid
graph LR
    FOOTER["config/footer.md"] --> RELATED["Related Resources<br/>Links to datasets, tools"]
    FOOTER --> CONTRIB["Contribution Guide<br/>How to add projects"]
    FOOTER --> LICENSE["License Info<br/>CC-BY-SA-4.0"]
    
    RELATED --> README["README.md<br/>Footer"]
    CONTRIB --> README
    LICENSE --> README
```

**Diagram: Footer Structure**

The footer includes:

1. **Related Resources** - Links to Papers With Code, dataset search, etc.
2. **Contribution Guidelines** - How to open issues or submit PRs
3. **License Information** - Creative Commons attribution

```markdown
## Related Resources

- [**Papers With Code**](https://paperswithcode.com): Discover ML papers...
- [**Google Dataset Search**](https://toolbox.google.com/datasetsearch): Dataset search...

## Contribution

Contributions are encouraged and always welcome! If you like to add or update projects...

## License

[![CC0](https://mirrors.creativecommons.org/presskit/buttons/88x31/svg/by-sa.svg)]...
```

Sources: [config/footer.md:1-29]()

---

## Generation Workflow Integration

The documentation generation is triggered by the GitHub Actions workflow:

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions<br/>Workflow"
    participant Gen as "best-of-generator"
    participant Templates as "config/*.md"
    participant Data as "projects.yaml +<br/>Collected Metrics"
    participant Out as "Output Files"
    
    GHA->>Gen: Execute generator command
    Gen->>Templates: Load header.md + footer.md
    Gen->>Data: Read projects.yaml + metrics
    Gen->>Gen: Parse templates<br/>Extract placeholders
    Gen->>Gen: Count projects<br/>Calculate statistics
    Gen->>Gen: Format project entries<br/>Generate badges
    Gen->>Gen: Merge templates + data
    Gen->>Out: Write README.md
    Gen->>Out: Write latest-changes.md
    Gen->>Out: Archive to history/
    Gen->>GHA: Generation complete
```

**Diagram: Generation Workflow Sequence**

The workflow executes approximately these steps:

1. **Trigger** - Weekly schedule (Thursdays 2PM UTC)
2. **Checkout** - Clone repository with templates and data
3. **Install** - Install best-of-generator tool
4. **Generate** - Run generator with configuration
5. **Commit** - Commit updated documentation
6. **Release** - Create pull request with changes

Sources: Referenced from Diagram 3 in high-level architecture

---

## Historical Archive Format

Each generation creates timestamped archives:

### CSV Archive Format

```csv
name,github_id,category,star_count,projectrank,...
Tensorflow,tensorflow/tensorflow,ml-frameworks,194693,54,...
PyTorch,pytorch/pytorch,ml-frameworks,93658,54,...
```

The CSV contains:
- All project fields from `projects.yaml`
- Computed metrics (downloads, stars, etc.)
- Calculated `projectrank` score
- Timestamps for last update

### Markdown Archive Format

The markdown change log mirrors `latest-changes.md` but is timestamped:

```markdown
## 📈 Trending Up

- <b><a href="...">project-name</a></b> (🥇XX ·  ⭐ XXK · 📈) - Description...

## 📉 Trending Down

- <b><a href="...">project-name</a></b> (🥈XX ·  ⭐ XXK · 📉) - Description...
```

Both files use the pattern: `history/YYYY-MM-DD_projects.csv` and `history/YYYY-MM-DD_changes.md`

Sources: [history/2025-10-02_projects.csv:1-10](), [history/2025-10-02_changes.md:1-37]()

---

## Table of Contents Generation

The TOC is auto-generated by iterating through categories:

```mermaid
graph TB
    CATS["Extract unique<br/>categories from<br/>projects.yaml"] --> COUNT["Count projects<br/>per category"]
    COUNT --> SORT["Sort categories<br/>by project count<br/>or alphabetically"]
    SORT --> FORMAT["Format as markdown<br/>list with anchors"]
    FORMAT --> TOC["## Contents<br/>- [Category](#anchor) _N projects_"]
```

**Diagram: TOC Generation Logic**

The generator creates:
- Markdown anchor links using category names
- Project counts in italic
- Hierarchical indentation for nested categories (if any)

Example output:

```markdown
## Contents

- [Machine Learning Frameworks](#machine-learning-frameworks) _64 projects_
- [Data Visualization](#data-visualization) _55 projects_
- [Text Data & NLP](#text-data--nlp) _103 projects_
```

The anchor format follows GitHub's automatic heading anchor generation:
- Lowercase all text
- Replace spaces with hyphens
- Remove special characters

Sources: [README.md:32-68]()

---

## Explanation Section Generation

The "Explanation" section provides a legend for all symbols and emojis used throughout the README:

| Symbol Type | Examples | Purpose |
|-------------|----------|---------|
| Tier Emojis | 🥇🥈🥉 | Project quality ranking |
| Status Emojis | 🐣💤💀 | Project lifecycle state |
| Trend Emojis | 📈📉 | Score change direction |
| Metric Emojis | ⭐️👨‍💻🔀 | GitHub statistics |
| Framework Icons | Tensorflow, PyTorch logos | Related framework tags |

Framework icons are embedded as small inline images:

```markdown
- <img src="https://git.io/JLy1A" style="display:inline;" width="13" height="13"> Tensorflow related
- <img src="https://git.io/JLy1Q" style="display:inline;" width="13" height="13"> PyTorch related
- <img src="https://git.io/JLy1F" style="display:inline;" width="13" height="13"> Sklearn related
```

The explanation section is static content included in every generation to ensure consistency.

Sources: [README.md:69-93]()

---

## Project Entry Formatting

Each project entry follows this template structure:

```markdown
<details><summary><b><a href="{github_url}">{name}</a></b> 
({tier_emoji} · ⭐ {stars} · {trend_emoji}) - {description}. 
<code><a href="{license_url}">{license}</a></code> 
{framework_icons}</summary>

- [GitHub]({github_url}) (👨‍💻 {contributors} · 🔀 {forks} · 📦 {packages} · 
  📋 {issues} - {open_pct}% open · ⏱️ {last_commit}):
  ```
  git clone {github_url}
  ```
- [PyPi]({pypi_url}) (📦 {pypi_dependents} · ⏱️ {pypi_date}):
  ```
  pip install {pypi_id}
  ```
- [Conda]({conda_url}) (📥 {conda_downloads} · ⏱️ {conda_date}):
  ```
  conda install -c {conda_channel} {conda_id}
  ```
</details>
```

### Conditional Sections

Not all projects have all platforms. The generator includes sections only when data exists:

- GitHub section: Always present (required field)
- PyPI section: Only if `pypi_id` is defined
- Conda section: Only if `conda_id` is defined
- Docker section: Only if `dockerhub_id` is defined
- npm section: Only if `npm_id` is defined

Sources: [README.md:102-137]()

---

## Summary

The documentation generation system is a **template-driven markdown compiler** that:

1. **Parses** templates with placeholder syntax
2. **Computes** statistics from project data
3. **Formats** project entries with badges and emojis
4. **Merges** templates with computed values
5. **Outputs** README.md and change reports
6. **Archives** timestamped snapshots

The system is fully automated and runs weekly as part of the GitHub Actions workflow, ensuring the documentation stays synchronized with the latest project metrics without manual intervention.

Key files in the generation process:
- Input: `projects.yaml`, `config/header.md`, `config/footer.md`
- Output: `README.md`, `latest-changes.md`, `history/YYYY-MM-DD_*`
- Tool: External `best-of-generator` package (not in this repository)

Sources: [config/header.md](), [config/footer.md](), [README.md](), [latest-changes.md]()

---

