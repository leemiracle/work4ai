<!-- source: DeepWiki mcp.deepwiki.com · repo lukasmasuch/best-of-ml-python · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [history/2022-06-19_changes.md](history/2022-06-19_changes.md)
- [history/2022-06-19_projects.csv](history/2022-06-19_projects.csv)
- [history/2025-10-02_changes.md](history/2025-10-02_changes.md)
- [history/2025-10-02_projects.csv](history/2025-10-02_projects.csv)
- [latest-changes.md](latest-changes.md)
- [projects.yaml](projects.yaml)

</details>



This document provides an introduction to the Best-of ML Python repository, a curated list of 920 open-source machine learning Python libraries that are automatically ranked, categorized, and updated weekly. The system aggregates metrics from multiple package managers and source control platforms to calculate quality scores, detect trends, and generate comprehensive documentation.

For detailed information about specific subsystems:
- Project configuration and schema: see [Project Configuration](#1.1)
- Quality scoring algorithm: see [Quality Scoring System](#1.2)
- Category definitions: see [Categories and Taxonomy](#1.3)
- Automation implementation: see [Automation System](#2)
- Historical data structures: see [Historical Data and Trending](#3)
- Multi-platform metric collection: see [Multi-Platform Integration](#6)

## System Purpose

The Best-of ML Python repository serves as an **automated documentation platform** for the machine learning Python ecosystem. It maintains a single source of truth (`projects.yaml`) containing 920 project definitions across 34 categories, automatically enriches this data with real-time metrics from external sources (GitHub, PyPI, Conda, Docker Hub, npm, Maven), calculates composite quality scores, and generates human-readable documentation updated every Thursday at 2PM UTC.

**Sources:** [README.md:1-20](), [projects.yaml:1-19]()

## System Architecture Overview

The repository implements a **data pipeline architecture** with three primary layers:

```mermaid
graph TB
    subgraph "Input Layer"
        YAML["projects.yaml<br/>920 projects<br/>34 categories<br/>Single source of truth"]
        HEADER["config/header.md"]
        FOOTER["config/footer.md"]
    end
    
    subgraph "Processing Layer"
        GENERATOR["best-of-generator<br/>External tool<br/>Not in this repo"]
        GITHUB_API["GitHub API"]
        PYPI_API["PyPI API"]
        CONDA_API["Conda API"]
        DOCKER_API["Docker Hub API"]
        NPM_API["npm API"]
        MAVEN_API["Maven API"]
    end
    
    subgraph "Output Layer"
        README["README.md<br/>Generated weekly"]
        LATEST["latest-changes.md<br/>Trending report"]
        HISTORY["history/<br/>YYYY-MM-DD_projects.csv<br/>YYYY-MM-DD_changes.md"]
    end
    
    YAML --> GENERATOR
    HEADER --> GENERATOR
    FOOTER --> GENERATOR
    
    GENERATOR --> GITHUB_API
    GENERATOR --> PYPI_API
    GENERATOR --> CONDA_API
    GENERATOR --> DOCKER_API
    GENERATOR --> NPM_API
    GENERATOR --> MAVEN_API
    
    GENERATOR --> README
    GENERATOR --> LATEST
    GENERATOR --> HISTORY
```

**Sources:** [projects.yaml:1-152](), [README.md:1-100](), [latest-changes.md:1-37]()

## Data Model: projects.yaml

The `projects.yaml` file defines the complete project dataset with three main sections:

### Configuration Section

```mermaid
graph LR
    CONFIG["configuration:<br/>min_stars: 300<br/>require_github: True<br/>max_trending_projects: 10"]
    ALLOWED["allowed_licenses:<br/>Apache-2.0, MIT, BSD-3-Clause,<br/>BSD-2-Clause, ISC, MPL-2.0,<br/>LGPL-2.1, Unlicense"]
    TEMPLATES["markdown_header_file:<br/>config/header.md<br/>markdown_footer_file:<br/>config/footer.md"]
    HISTORY_DIR["projects_history_folder:<br/>history/"]
    
    CONFIG --> ALLOWED
    CONFIG --> TEMPLATES
    CONFIG --> HISTORY_DIR
```

**Sources:** [projects.yaml:1-18]()

### Category Definitions

The repository tracks 34 distinct categories, each with a `category` identifier, `title`, and `subtitle`:

| Category ID | Title | Number of Projects |
|-------------|-------|-------------------|
| `ml-frameworks` | Machine Learning Frameworks | 64 |
| `data-viz` | Data Visualization | 55 |
| `nlp` | Text Data & NLP | 103 |
| `image` | Image Data | 64 |
| `graph` | Graph Data | 36 |
| `hyperopt` | Hyperparameter Optimization & AutoML | 52 |
| `ml-experiments` | Workflow & Experiment Tracking | 40 |
| `model-serialisation` | Model Serialization & Deployment | 20 |
| `interpretability` | Model Interpretability | 55 |

**Sources:** [projects.yaml:20-122](), [README.md:34-67]()

### Project Entries

Each project entry follows a structured schema:

```yaml
- name: Tensorflow
  github_id: tensorflow/tensorflow
  pypi_id: tensorflow
  conda_id: conda-forge/tensorflow
  dockerhub_id: tensorflow/tensorflow
  docs_url: https://www.tensorflow.org/overview
  category: ml-frameworks
  labels: ["tensorflow"]
```

Key fields include:
- `name`: Display name
- `github_id`: Repository identifier (org/repo)
- `pypi_id`: PyPI package name
- `conda_id`: Conda channel/package
- `dockerhub_id`: Docker Hub image identifier
- `category`: Category assignment
- `labels`: Framework associations (tensorflow, pytorch, sklearn, etc.)

**Sources:** [projects.yaml:153-162](), [projects.yaml:124-151]()

## Processing Flow

```mermaid
sequenceDiagram
    participant YAML as projects.yaml
    participant GEN as best-of-generator
    participant APIs as External APIs
    participant FILES as Output Files
    
    Note over YAML: 920 project definitions
    YAML->>GEN: Read project metadata
    
    loop For each project
        GEN->>APIs: Fetch github_id metrics
        APIs-->>GEN: stars, forks, contributors
        GEN->>APIs: Fetch pypi_id metrics
        APIs-->>GEN: monthly downloads
        GEN->>APIs: Fetch conda_id metrics
        APIs-->>GEN: total downloads
        GEN->>APIs: Fetch dockerhub_id metrics
        APIs-->>GEN: pulls, stars
    end
    
    GEN->>GEN: Calculate projectrank (0-55)
    GEN->>GEN: Assign tier (🥇🥈🥉)
    GEN->>GEN: Detect trends (📈📉)
    GEN->>GEN: Inject into templates
    
    GEN->>FILES: Write README.md
    GEN->>FILES: Write latest-changes.md
    GEN->>FILES: Archive history/YYYY-MM-DD_*
```

**Sources:** [README.md:69-93](), [latest-changes.md:1-37]()

## Quality Scoring: projectrank

The system calculates a composite `projectrank` score (0-55 scale) by aggregating multiple metrics:

**Input Metrics:**
- **GitHub:** `star_count`, `fork_count`, `watchers_count`, `contributor_count`, `commit_count`, `recent_commit_count` (90 days), `open_issue_count`, `closed_issue_count`
- **Package Managers:** `pypi_monthly_downloads`, `conda_total_downloads`, `npm_monthly_downloads`
- **Artifacts:** `dockerhub_pulls`, `maven_dependent_project_count`
- **Dependencies:** `dependent_project_count` (aggregate across platforms)

**Tier Assignment:**
- 🥇 Gold: `projectrank` 45-55
- 🥈 Silver: `projectrank` 35-44
- 🥉 Bronze: `projectrank` 25-34
- Lower tiers: `projectrank` 0-24

**Sources:** [README.md:70-92](), [history/2025-10-02_projects.csv:1-10]()

## Output Artifacts

### README.md Structure

```mermaid
graph TB
    README["README.md"]
    
    README --> HEADER["Header<br/>Badges, project count<br/>Star count, update date"]
    README --> TOC["Contents<br/>34 category links"]
    README --> LEGEND["Explanation<br/>Icon meanings"]
    README --> CATS["Categories<br/>34 sections"]
    
    CATS --> CAT1["Machine Learning Frameworks<br/>64 projects"]
    CATS --> CAT2["Data Visualization<br/>55 projects"]
    CATS --> CAT3["Text Data & NLP<br/>103 projects"]
    
    CAT1 --> PROJECT["<details> blocks<br/>Per-project metrics<br/>Install commands"]
```

Each project entry displays:
- Project name with GitHub link
- Tier emoji (🥇🥈🥉)
- Star count (⭐)
- `projectrank` score
- Status indicators (🐣 new, 💤 inactive, 💀 dead, 📈📉 trending)
- Metrics: Contributors (👨‍💻), Forks (🔀), Issues (📋), Last update (⏱️), Downloads (📥), Dependents (📦)
- Framework labels with icons
- Installation commands for PyPI, Conda, Docker Hub

**Sources:** [README.md:1-700]()

### Historical Archives

The `history/` directory contains timestamped snapshots:

**CSV Files:** `YYYY-MM-DD_projects.csv`
- Complete project dataset with all metrics
- 60+ columns including: `name`, `github_id`, `star_count`, `projectrank`, `pypi_monthly_downloads`, `conda_total_downloads`, `dependent_project_count`, etc.
- Machine-readable format for analysis

**Markdown Files:** `YYYY-MM-DD_changes.md`
- Trending report with three sections:
  - 📈 Trending Up: Projects with increased `projectrank`
  - 📉 Trending Down: Projects with decreased `projectrank`
  - ➕ Added Projects: Recently added to the list

**Sources:** [history/2025-10-02_projects.csv:1-10](), [history/2025-10-02_changes.md:1-37](), [history/2022-06-19_projects.csv:1-10](), [history/2022-06-19_changes.md:1-15]()

## Automation: GitHub Actions Workflow

The system runs on a weekly schedule (Thursdays 2PM UTC) via GitHub Actions, executing the following workflow:

```mermaid
graph TB
    SCHEDULE["Schedule Trigger<br/>Thursdays 2PM UTC"]
    CHECKOUT["Checkout repository"]
    BRANCH["Create branch<br/>update/YYYY.MM.DD"]
    GENERATE["Run best-of-generator"]
    COMMIT["Auto-commit changes"]
    PR["Create Pull Request"]
    RELEASE["Draft Release"]
    
    SCHEDULE --> CHECKOUT
    CHECKOUT --> BRANCH
    BRANCH --> GENERATE
    GENERATE --> COMMIT
    COMMIT --> PR
    PR --> RELEASE
```

The workflow modifies:
- `README.md` (regenerated)
- `latest-changes.md` (trending report)
- `history/YYYY-MM-DD_projects.csv` (data snapshot)
- `history/YYYY-MM-DD_changes.md` (change log)

**Sources:** [README.md:15-16](), [projects.yaml:1-18]()

## Multi-Platform Integration

The system aggregates data from diverse distribution channels:

```mermaid
graph LR
    subgraph "Source Control"
        GITHUB["GitHub<br/>github_id field"]
    end
    
    subgraph "Python Ecosystem"
        PYPI["PyPI<br/>pypi_id field"]
        CONDA["Conda<br/>conda_id field"]
    end
    
    subgraph "Containers"
        DOCKER["Docker Hub<br/>dockerhub_id field"]
    end
    
    subgraph "JavaScript"
        NPM["npm<br/>npm_id field"]
    end
    
    subgraph "Java"
        MAVEN["Maven<br/>maven_id field"]
    end
    
    subgraph "System Packages"
        BREW["Homebrew<br/>brew_id field"]
        HELM["Helm<br/>helm_id field"]
    end
    
    GITHUB --> AGG["Metric Aggregation"]
    PYPI --> AGG
    CONDA --> AGG
    DOCKER --> AGG
    NPM --> AGG
    MAVEN --> AGG
    BREW --> AGG
    HELM --> AGG
    
    AGG --> SCORE["projectrank<br/>monthly_downloads<br/>dependent_project_count"]
```

Example multi-platform project (TensorFlow):
- `github_id`: `tensorflow/tensorflow`
- `pypi_id`: `tensorflow`
- `conda_id`: `conda-forge/tensorflow`
- `dockerhub_id`: `tensorflow/tensorflow`
- `docs_url`: https://www.tensorflow.org/overview

**Sources:** [projects.yaml:154-162](), [README.md:102-121]()

## Framework Labels

The system applies framework-specific labels to categorize ecosystem relationships:

| Label | Image | Description | Example Projects |
|-------|-------|-------------|------------------|
| `tensorflow` | https://git.io/JLy1A | TensorFlow related | Keras, Sonnet |
| `pytorch` | https://git.io/JLy1Q | PyTorch related | pytorch-lightning, Ignite |
| `sklearn` | https://git.io/JLy1F | Scikit-learn related | skorch |
| `jax` | favicon.png | Jax related | Flax, Haiku |
| `spark` | https://git.io/JLy1N | Apache Spark related | PySpark |
| `paddle` | https://git.io/JLy1M | PaddlePaddle related | PaddleOCR |
| `mxnet` | https://git.io/JLy1X | MXNet related | GluonCV |
| `jupyter` | https://git.io/JLy1E | Jupyter related | - |
| `pandas` | https://git.io/JLy1S | Pandas related | pandas-profiling |

These labels appear as icons in the generated README.md next to project entries.

**Sources:** [projects.yaml:124-151](), [README.md:84-92]()

## Data Schema Evolution

The historical CSV files demonstrate schema evolution over time. Comparing [history/2022-06-19_projects.csv:1-10]() to [history/2025-10-02_projects.csv:1-10]() reveals:

**2022 Schema Fields (59 columns):**
- Basic: `name`, `github_id`, `category`, `resource`, `github_url`, `homepage`, `license`
- GitHub: `created_at`, `updated_at`, `last_commit_pushed_at`, `commit_count`, `fork_count`, `watchers_count`, `star_count`, `contributor_count`
- Issues: `open_issue_count`, `closed_issue_count`, `pr_count`
- Package: `pypi_id`, `pypi_monthly_downloads`, `conda_id`, `conda_total_downloads`, `dockerhub_id`, `dockerhub_pulls`
- Dependencies: `dependent_project_count`, `github_dependent_project_count`, `pypi_dependent_project_count`
- Metadata: `projectrank`, `projectrank_placing`, `new_addition`, `trending`

**2025 Schema Fields (60+ columns):**
- All 2022 fields retained
- Additional platforms: `npm_id`, `npm_monthly_downloads`, `maven_id`, `helm_id`, `brew_id`, `apt_id`, `yum_id`, `snap_id`
- Enhanced timestamps: Separate `*_latest_release_published_at` fields per platform

**Sources:** [history/2022-06-19_projects.csv:1-2](), [history/2025-10-02_projects.csv:1-2]()

## Key Statistics (Current Snapshot)

As of 2025-10-02:

| Metric | Value |
|--------|-------|
| Total Projects | 920 |
| Total Categories | 34 |
| Combined GitHub Stars | 5.1M+ |
| Top Project (Stars) | Transformers (150,553 ⭐) |
| Top Project (Rank) | Tensorflow (54), Transformers (54), PyTorch (54), scikit-learn (53) |
| Update Frequency | Weekly (Thursdays 2PM UTC) |
| Oldest Historical Data | 2022-06-19 |

**Sources:** [README.md:13-20](), [history/2025-10-02_projects.csv:9-13]()

## External Dependencies

The system relies on one critical external dependency:

**best-of-generator:** Not included in this repository. This external tool performs:
- Parsing `projects.yaml`
- Fetching metrics from 6+ APIs
- Calculating `projectrank` scores
- Detecting trends via temporal comparison
- Generating markdown from templates
- Archiving historical snapshots

The generator is invoked by GitHub Actions but its implementation is maintained separately.

**Sources:** [projects.yaml:16-17](), [README.md:20]()

---

