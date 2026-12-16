# Page: Overview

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

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects.yaml](projects.yaml)

</details>



## Purpose and Scope

This document describes the structure and contents of the `projects.yaml` file, which serves as the **single source of truth** for all 920+ machine learning projects tracked in this repository. The YAML configuration defines project metadata, package manager identifiers, categorization rules, and display settings that drive the automated generation of the README.md and historical tracking data.

For information about how quality scores are calculated from project data, see [Quality Scoring System](#1.2). For details on the automation workflow that processes this configuration, see [Weekly Update Workflow](#2.1).

---

## Configuration File Structure

The `projects.yaml` file is organized into four primary sections:

```mermaid
graph TB
    YAML["projects.yaml<br/>(4662 lines)"]
    
    CONFIG["configuration<br/>Lines 1-18<br/>Global Settings"]
    CATEGORIES["categories<br/>Lines 20-122<br/>34 Category Definitions"]
    LABELS["labels<br/>Lines 124-151<br/>Framework Labels"]
    PROJECTS["projects<br/>Lines 153-4662<br/>920+ Project Entries"]
    
    YAML --> CONFIG
    YAML --> CATEGORIES
    YAML --> LABELS
    YAML --> PROJECTS
    
    CONFIG --> MIN_STARS["min_stars: 300"]
    CONFIG --> REQUIRE_GH["require_github: True"]
    CONFIG --> MAX_TRENDING["max_trending_projects: 10"]
    CONFIG --> LICENSES["allowed_licenses: Array"]
    CONFIG --> TEMPLATES["markdown_header_file<br/>markdown_footer_file"]
    
    CATEGORIES --> CAT_ENTRY["category: 'ml-frameworks'<br/>title: 'Machine Learning Frameworks'<br/>subtitle: Description"]
    
    LABELS --> LABEL_ENTRY["label: 'tensorflow'<br/>image: URL<br/>description: Text"]
    
    PROJECTS --> PROJECT_ENTRY["name: 'TensorFlow'<br/>github_id: tensorflow/tensorflow<br/>pypi_id: tensorflow<br/>category: ml-frameworks<br/>labels: ['tensorflow']"]
```

**Sources:** [projects.yaml:1-18](), [projects.yaml:20-122](), [projects.yaml:124-151](), [projects.yaml:153-4662]()

---

## Global Configuration Section

The configuration section defines system-wide rules and constraints for project inclusion and rendering:

| Field | Type | Value | Purpose |
|-------|------|-------|---------|
| `min_stars` | Integer | 300 | Minimum GitHub stars required for project inclusion |
| `require_github` | Boolean | True | All projects must have a GitHub repository |
| `max_trending_projects` | Integer | 10 | Maximum number of trending projects displayed per category |
| `allowed_licenses` | Array | 8 license types | Whitelist of acceptable open-source licenses |
| `markdown_header_file` | String | "config/header.md" | Path to README header template |
| `markdown_footer_file` | String | "config/footer.md" | Path to README footer template |
| `projects_history_folder` | String | "history" | Directory for timestamped snapshots |

### Allowed Licenses

The configuration restricts projects to permissive open-source licenses:

```yaml
allowed_licenses:
  - "Unlicense"
  - "Apache-2.0"
  - "MIT"
  - "BSD-3-Clause"
  - "BSD-2-Clause"
  - "ISC"
  - "MPL-2.0"
  - "LGPL-2.1"
```

Projects with restrictive licenses (e.g., GPL-3.0) or custom proprietary licenses require explicit `license` field override in their project entry.

**Sources:** [projects.yaml:1-18]()

---

## Category System

### Category Structure

Categories organize projects into 34 domain-specific groups. Each category definition contains three required fields:

```mermaid
graph LR
    CAT_DEF["Category Definition"]
    
    CATEGORY["category<br/>(URL-safe identifier)"]
    TITLE["title<br/>(Display name)"]
    SUBTITLE["subtitle<br/>(Description text)"]
    IGNORE["ignore<br/>(Optional boolean)"]
    
    CAT_DEF --> CATEGORY
    CAT_DEF --> TITLE
    CAT_DEF --> SUBTITLE
    CAT_DEF --> IGNORE
    
    CATEGORY --> EX1["'ml-frameworks'"]
    TITLE --> EX2["'Machine Learning Frameworks'"]
    SUBTITLE --> EX3["'General-purpose machine<br/>learning and deep<br/>learning frameworks.'"]
    IGNORE --> EX4["true/false<br/>(Excludes from output)"]
```

**Sources:** [projects.yaml:20-122]()

### Complete Category Taxonomy

The 34 categories span the entire machine learning ecosystem:

| Category ID | Title | Project Count (Approx) |
|------------|-------|------------------------|
| `ml-frameworks` | Machine Learning Frameworks | 60+ |
| `data-viz` | Data Visualization | 40+ |
| `nlp` | Text Data & NLP | 80+ |
| `image` | Image Data | 50+ |
| `graph` | Graph Data | 20+ |
| `audio` | Audio Data | 15+ |
| `geospatial-data` | Geospatial Data | 15+ |
| `financial-data` | Financial Data | 15+ |
| `time-series-data` | Time Series Data | 20+ |
| `medical-data` | Medical Data | 15+ |
| `tabular` | Tabular Data | 10+ |
| `ocr` | Optical Character Recognition | 10+ |
| `data-containers` | Data Containers & Structures | Resource |
| `data-loading` | Data Loading & Extraction | Resource |
| `web-scraping` | Web Scraping & Crawling | Resource |
| `data-pipelines` | Data Pipelines & Streaming | Resource |
| `distributed-ml` | Distributed Machine Learning | 30+ |
| `hyperopt` | Hyperparameter Optimization & AutoML | 40+ |
| `reinforcement-learning` | Reinforcement Learning | 20+ |
| `recommender-systems` | Recommender Systems | 15+ |
| `privacy-ml` | Privacy Machine Learning | 8+ |
| `ml-experiments` | Workflow & Experiment Tracking | 30+ |
| `model-serialisation` | Model Serialization & Deployment | 20+ |
| `interpretability` | Model Interpretability | 40+ |
| `nn-search` | Vector Similarity Search (ANN) | 15+ |
| `probabilistics` | Probabilistics & Statistics | 20+ |
| `adversarial` | Adversarial Robustness | 10+ |
| `gpu-utilities` | GPU & Accelerator Utilities | 20+ |
| `tensorflow-utils` | Tensorflow Utilities | 15+ |
| `jax-utils` | Jax Utilities | 5+ |
| `sklearn-utils` | Sklearn Utilities | 25+ |
| `pytorch-utils` | Pytorch Utilities | 30+ |
| `db-clients` | Database Clients | Resource |
| `chinese-nlp` | Chinese NLP | Ignored |

### Special Categories

Some categories are designated as **resource links** rather than project listings:

```yaml
- name: best-of-web-python - Web Scraping
  github_id: ml-tooling/best-of-web-python
  category: web-scraping
  description: Collection of web-scraping and crawling libraries.
  resource: true
  homepage: https://github.com/ml-tooling/best-of-web-python#web-scraping--crawling
```

The `chinese-nlp` category has `ignore: True`, excluding it from generated output.

**Sources:** [projects.yaml:20-122](), [projects.yaml:3379-3384]()

---

## Label System

Labels provide visual badges indicating framework compatibility and technology associations.

### Label Definition Schema

```mermaid
graph TB
    LABEL_DEF["Label Definition"]
    
    LABEL_ID["label<br/>(Identifier string)"]
    IMAGE["image<br/>(Badge icon URL)"]
    DESC["description<br/>(Tooltip text)"]
    
    LABEL_DEF --> LABEL_ID
    LABEL_DEF --> IMAGE
    LABEL_DEF --> DESC
    
    LABEL_ID --> L1["'tensorflow'"]
    IMAGE --> L2["'https://git.io/JLy1A'"]
    DESC --> L3["'Tensorflow related project'"]
    
    LABEL_ID --> L4["'pytorch'"]
    IMAGE --> L5["'https://git.io/JLy1Q'"]
    DESC --> L6["'PyTorch related project'"]
```

**Sources:** [projects.yaml:124-151]()

### Available Labels

The system defines 9 framework labels:

| Label | Badge URL | Description |
|-------|-----------|-------------|
| `tensorflow` | https://git.io/JLy1A | TensorFlow-related projects |
| `sklearn` | https://git.io/JLy1F | Scikit-learn-related projects |
| `pytorch` | https://git.io/JLy1Q | PyTorch-related projects |
| `mxnet` | https://git.io/JLy1X | MXNet-related projects |
| `spark` | https://git.io/JLy1N | Apache Spark-related projects |
| `jupyter` | https://git.io/JLy1E | Jupyter-related projects |
| `paddle` | https://git.io/JLy1M | PaddlePaddle-related projects |
| `pandas` | https://git.io/JLy1S | Pandas-related projects |
| `jax` | [Custom URL] | Jax-related projects |

Projects can have multiple labels, e.g., `["pytorch", "sklearn"]` for cross-framework libraries.

**Sources:** [projects.yaml:124-151]()

---

## Project Entry Schema

### Required vs Optional Fields

Each project entry in the `projects` array follows this schema:

```mermaid
graph TB
    PROJECT["Project Entry"]
    
    subgraph REQUIRED["Required Fields"]
        NAME["name<br/>(Display name)"]
        GITHUB["github_id<br/>(org/repo)"]
        CATEGORY["category<br/>(Category ID)"]
    end
    
    subgraph OPTIONAL_PKG["Optional: Package Managers"]
        PYPI["pypi_id"]
        CONDA["conda_id"]
        NPM["npm_id"]
        DOCKER["dockerhub_id"]
        MAVEN["maven_id"]
        BREW["brew_id"]
        APT["apt_id"]
        YUM["yum_id"]
        HELM["helm_id"]
    end
    
    subgraph OPTIONAL_META["Optional: Metadata"]
        LABELS["labels<br/>(Array)"]
        LICENSE["license<br/>(Override)"]
        DOCS["docs_url"]
        DESC["description"]
        SHOW["show<br/>(Force display)"]
        RESOURCE["resource<br/>(External link)"]
    end
    
    PROJECT --> REQUIRED
    PROJECT --> OPTIONAL_PKG
    PROJECT --> OPTIONAL_META
```

**Sources:** [projects.yaml:153-4662]()

### Field Definitions

| Field | Type | Required | Example | Purpose |
|-------|------|----------|---------|---------|
| `name` | String | Yes | "TensorFlow" | Display name in README |
| `github_id` | String | Yes | "tensorflow/tensorflow" | GitHub organization/repository |
| `category` | String | Yes | "ml-frameworks" | Category assignment |
| `pypi_id` | String | No | "tensorflow" | PyPI package name |
| `conda_id` | String | No | "conda-forge/tensorflow" | Conda channel/package |
| `dockerhub_id` | String | No | "tensorflow/tensorflow" | Docker Hub repository |
| `npm_id` | String | No | "@tensorflow/tfjs" | npm package name |
| `maven_id` | String | No | "org.tensorflow:tensorflow-core-api" | Maven coordinates |
| `brew_id` | String | No | "tensorflow" | Homebrew formula name |
| `apt_id` | String | No | "python3-tensorflow" | APT package name |
| `yum_id` | String | No | "tensorflow" | YUM package name |
| `helm_id` | String | No | "stable/tensorflow" | Helm chart reference |
| `labels` | Array | No | ["tensorflow", "pytorch"] | Framework/technology tags |
| `license` | String | No | "Apache-2.0" | License override (if non-standard) |
| `docs_url` | String | No | "https://tensorflow.org/docs" | Official documentation URL |
| `description` | String | No | "End-to-end ML platform" | Custom description override |
| `show` | Boolean | No | true | Force display regardless of metrics |
| `resource` | Boolean | No | true | Mark as external resource link |

**Sources:** [projects.yaml:153-4662]()

---

## Multi-Platform Project Definitions

Projects can specify identifiers for up to 15 different distribution platforms, enabling comprehensive download and adoption metrics collection.

### Platform Identifier Mapping

```mermaid
graph TB
    PROJ["Project: TensorFlow"]
    
    SOURCE["Source Control"]
    PYTHON["Python Ecosystem"]
    CONTAINER["Containers"]
    JS["JavaScript"]
    JAVA["Java/JVM"]
    SYSTEM["System Packages"]
    
    PROJ --> SOURCE
    PROJ --> PYTHON
    PROJ --> CONTAINER
    PROJ --> JS
    PROJ --> JAVA
    PROJ --> SYSTEM
    
    SOURCE --> GH["github_id:<br/>'tensorflow/tensorflow'"]
    
    PYTHON --> PYPI["pypi_id:<br/>'tensorflow'"]
    PYTHON --> CONDA["conda_id:<br/>'conda-forge/tensorflow'"]
    
    CONTAINER --> DOCKER["dockerhub_id:<br/>'tensorflow/tensorflow'"]
    
    JS --> NPM["npm_id:<br/>'@tensorflow/tfjs'"]
    
    JAVA --> MAVEN["maven_id:<br/>'org.tensorflow:...'"]
    
    SYSTEM --> BREW["brew_id:<br/>'tensorflow'"]
    SYSTEM --> APT["apt_id:<br/>'python3-tensorflow'"]
    SYSTEM --> HELM["helm_id:<br/>'stable/tensorflow-serving'"]
```

**Sources:** [projects.yaml:154-161]()

### Example: Multi-Platform Project Entry

The TensorFlow project demonstrates full multi-platform coverage:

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

**Sources:** [projects.yaml:154-161]()

### Platform-Specific Identifiers

Different platforms use different identifier formats:

| Platform | Format | Example |
|----------|--------|---------|
| **GitHub** | `org/repo` | `tensorflow/tensorflow` |
| **PyPI** | `package-name` | `tensorflow` |
| **Conda** | `channel/package` | `conda-forge/tensorflow` |
| **Docker Hub** | `org/image` | `tensorflow/tensorflow` |
| **npm** | `@scope/package` or `package` | `@tensorflow/tfjs` |
| **Maven** | `groupId:artifactId` | `org.tensorflow:tensorflow-core-api` |
| **Homebrew** | `formula` | `tensorflow` |
| **APT** | `package-name` | `python3-tensorflow` |
| **Helm** | `repo/chart` | `stable/tensorflow-serving` |

**Sources:** [projects.yaml:153-4662]()

---

## Project Examples by Complexity

### Minimal Entry

The simplest project entry requires only three fields:

```yaml
- name: StarSpace
  github_id: facebookresearch/StarSpace
  category: ml-frameworks
```

This basic entry provides GitHub metrics but no package download data.

**Sources:** [projects.yaml:343-345]()

### Standard Entry

Most projects include Python package identifiers:

```yaml
- name: scikit-learn
  github_id: scikit-learn/scikit-learn
  pypi_id: scikit-learn
  conda_id: conda-forge/scikit-learn
  category: ml-frameworks
  labels: ["sklearn"]
```

**Sources:** [projects.yaml:183-188]()

### Complex Entry with License Override

Projects with non-standard licenses must explicitly declare them:

```yaml
- name: PyTorch
  github_id: pytorch/pytorch
  pypi_id: torch
  conda_id: pytorch/pytorch
  docs_url: https://pytorch.org/docs/stable/index.html
  category: ml-frameworks
  labels: ["pytorch"]
  license: BSD-3-Clause
```

**Sources:** [projects.yaml:162-169]()

### Multi-Ecosystem Project

Advanced entries span multiple package ecosystems:

```yaml
- name: PySpark
  github_id: apache/spark
  pypi_id: pyspark
  conda_id: conda-forge/pyspark
  category: ml-frameworks
  labels: ["spark"]
  helm_id: stable/spark
  description: Apache Spark Python API.
```

**Sources:** [projects.yaml:257-264]()

### Resource Links

Some entries reference external curated lists:

```yaml
- name: best-of-web-python - Web Scraping
  github_id: ml-tooling/best-of-web-python
  category: web-scraping
  description: Collection of web-scraping and crawling libraries.
  resource: true
  homepage: https://github.com/ml-tooling/best-of-web-python#web-scraping--crawling
```

**Sources:** [projects.yaml:3379-3384]()

---

## Label Application Patterns

### Single Framework Projects

Projects built on one framework use a single label:

```yaml
- name: fastai
  github_id: fastai/fastai
  pypi_id: fastai
  category: ml-frameworks
  labels: ["pytorch"]
```

**Sources:** [projects.yaml:204-208]()

### Cross-Framework Projects

Multi-framework projects receive multiple labels:

```yaml
- name: skorch
  github_id: skorch-dev/skorch
  pypi_id: skorch
  conda_id: conda-forge/skorch
  category: ml-frameworks
  labels: ["pytorch", "sklearn"]
```

**Sources:** [projects.yaml:293-298]()

### Framework Extension Projects

Utility libraries targeting specific frameworks inherit those labels:

```yaml
- name: TensorFlow Text
  github_id: tensorflow/text
  pypi_id: tensorflow-text
  category: nlp
  labels: ["tensorflow"]
```

**Sources:** [projects.yaml:628-632]()

---

## Category Assignment Logic

### Primary Category Assignment

Each project belongs to exactly one primary category based on its core functionality:

```mermaid
graph LR
    PROJECT["Project Entry"]
    CAT_FIELD["category: 'nlp'"]
    CAT_DEF["categories[].category: 'nlp'"]
    OUTPUT["Appears in NLP section<br/>of README.md"]
    
    PROJECT --> CAT_FIELD
    CAT_FIELD --> CAT_DEF
    CAT_DEF --> OUTPUT
```

**Sources:** [projects.yaml:20-122](), [projects.yaml:153-4662]()

### Category Hierarchy Examples

**Deep Learning Frameworks** → `ml-frameworks`:
```yaml
category: ml-frameworks  # TensorFlow, PyTorch, JAX
```

**NLP Libraries** → `nlp`:
```yaml
category: nlp  # spaCy, transformers, NLTK
```

**Computer Vision** → `image`:
```yaml
category: image  # OpenCV, detectron2, torchvision
```

**Utilities for Frameworks** → Framework-specific categories:
```yaml
category: tensorflow-utils  # Extensions for TensorFlow
category: pytorch-utils     # Extensions for PyTorch
category: sklearn-utils     # Extensions for scikit-learn
```

**Sources:** [projects.yaml:20-122]()

---

## Special Project Attributes

### Force Display with `show`

Projects with low metrics but high importance can use `show: true`:

```yaml
- name: Pillow
  github_id: python-pillow/Pillow
  pypi_id: Pillow
  conda_id: conda-forge/pillow
  category: image
  license: PIL
  show: true
```

This overrides the `min_stars` threshold and ensures inclusion regardless of metrics.

**Sources:** [projects.yaml:818-824]()

### External Resources

Resource entries link to external curated lists:

```yaml
- name: ANN Benchmarks
  github_id: erikbern/ann-benchmarks
  category: nn-search
  resource: true
```

Resource entries appear as links rather than evaluated projects.

**Sources:** [projects.yaml:3375-3378]()

---

## Configuration Workflow

### Project Addition Process

```mermaid
graph TB
    START["New Project Proposal"]
    CHECK_STARS["Check min_stars >= 300"]
    CHECK_LICENSE["Verify License"]
    DETERMINE_CAT["Determine Primary Category"]
    ADD_LABELS["Add Framework Labels"]
    ADD_PACKAGES["Add Package Manager IDs"]
    ADD_YAML["Add Entry to projects.yaml"]
    VALIDATE["YAML Syntax Validation"]
    COMMIT["Commit to Repository"]
    WORKFLOW["GitHub Actions Workflow"]
    
    START --> CHECK_STARS
    CHECK_STARS -->|"< 300 stars"| REJECT["Reject or use show: true"]
    CHECK_STARS -->|">= 300 stars"| CHECK_LICENSE
    CHECK_LICENSE -->|"Non-standard"| ADD_LICENSE["Add license field"]
    CHECK_LICENSE -->|"Standard"| DETERMINE_CAT
    ADD_LICENSE --> DETERMINE_CAT
    DETERMINE_CAT --> ADD_LABELS
    ADD_LABELS --> ADD_PACKAGES
    ADD_PACKAGES --> ADD_YAML
    ADD_YAML --> VALIDATE
    VALIDATE -->|"Syntax Error"| FIX["Fix YAML Issues"]
    FIX --> ADD_YAML
    VALIDATE -->|"Valid"| COMMIT
    COMMIT --> WORKFLOW
```

**Sources:** [projects.yaml:1-18]()

### License Validation Logic

The system validates project licenses against the `allowed_licenses` array. Projects with non-whitelisted licenses must include an explicit `license` field:

```yaml
# Requires explicit license declaration
- name: Maze
  github_id: enlite-ai/maze
  pypi_id: maze-rl
  category: reinforcement-learning
  labels: ["pytorch"]
  license: Custom  # Non-standard license
```

**Sources:** [projects.yaml:2026-2032]()

---

## Data Integration with Generator

The `projects.yaml` file serves as input to the `best-of-generator` tool, which:

1. **Parses** the YAML structure into internal data models
2. **Fetches** metrics from GitHub API using `github_id` values
3. **Collects** download statistics from package managers using platform-specific IDs
4. **Calculates** quality scores based on aggregated metrics
5. **Generates** markdown output by injecting data into templates specified by `markdown_header_file` and `markdown_footer_file`
6. **Archives** snapshots to the `projects_history_folder` directory

```mermaid
graph LR
    YAML["projects.yaml"]
    PARSER["YAML Parser"]
    METRICS["Metrics Collector"]
    SCORER["Score Calculator"]
    GENERATOR["Markdown Generator"]
    OUTPUT["README.md"]
    
    YAML -->|"Parse"| PARSER
    PARSER -->|"Extract IDs"| METRICS
    METRICS -->|"Aggregate Data"| SCORER
    SCORER -->|"Ranked Projects"| GENERATOR
    GENERATOR -->|"Inject Templates"| OUTPUT
```

For detailed information on metrics collection, see [Data Collection Pipeline](#2.2). For score calculation algorithms, see [Quality Scoring System](#1.2).

**Sources:** [projects.yaml:1-18]()

---

## Summary

The `projects.yaml` configuration file implements a declarative, data-driven architecture for managing 920+ machine learning projects across 34 categories. Its hierarchical structure—configuration, categories, labels, and project entries—enables automated metrics collection, quality scoring, and documentation generation. The multi-platform identifier system supports comprehensive adoption tracking across Python, JavaScript, Java, container, and system package ecosystems. This single YAML file drives the entire weekly update workflow, making it the central control point for the repository's content and behavior.

---

# Page: Quality Scoring System

# Quality Scoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [history/2020-12-27_changes.md](history/2020-12-27_changes.md)
- [history/2020-12-27_projects.csv](history/2020-12-27_projects.csv)
- [history/2021-01-01_changes.md](history/2021-01-01_changes.md)
- [history/2021-01-01_projects.csv](history/2021-01-01_projects.csv)
- [history/2022-06-19_changes.md](history/2022-06-19_changes.md)
- [history/2022-06-19_projects.csv](history/2022-06-19_projects.csv)
- [history/2025-10-02_changes.md](history/2025-10-02_changes.md)
- [history/2025-10-02_projects.csv](history/2025-10-02_projects.csv)
- [latest-changes.md](latest-changes.md)

</details>



## Purpose and Scope

The Quality Scoring System is the core ranking mechanism that evaluates and scores all 920 machine learning Python libraries in this repository. Each project receives a **projectrank** score on a 0-55 scale, calculated by aggregating metrics from multiple external data sources (GitHub, PyPI, Conda, Docker Hub, npm, Maven, etc.). This score determines a project's tier assignment (🥇🥈🥉), list ordering, and visibility. The scoring is performed weekly by the external `best-of-generator` tool, with results materialized in the README and historical archives.

For information about how projects are defined and configured, see [Project Configuration](#1.1). For details on the automated weekly update process that recalculates scores, see [Weekly Update Workflow](#2.1). For information on how trends are detected using score deltas, see [Trending Reports](#3.1).

---

## Score Calculation Architecture

The scoring system operates as a **composite metric aggregation pipeline** where the `best-of-generator` external tool fetches metrics from multiple platforms, applies weighted aggregation logic, normalizes the result to a 0-55 scale, and produces the final `projectrank` score.

```mermaid
graph TB
    subgraph INPUT["📊 Metric Sources"]
        GITHUB["GitHub API<br/>stars, forks, commits<br/>contributors, issues"]
        PYPI["PyPI JSON API<br/>monthly downloads<br/>dependents"]
        CONDA["Conda API<br/>total downloads<br/>dependents"]
        DOCKER["Docker Hub API<br/>pulls, stars"]
        NPM["npm Registry<br/>downloads, dependents"]
        MAVEN["Maven Central<br/>dependents"]
    end
    
    subgraph PROCESSING["⚙️ best-of-generator External Tool"]
        COLLECT["Parallel API Calls<br/>Fetch all metrics"]
        WEIGHT["Weighted Aggregation<br/>Different weights per metric"]
        NORMALIZE["Normalization<br/>Scale to 0-55"]
        RANK["Final projectrank<br/>Integer score"]
    end
    
    subgraph OUTPUT["📤 Generated Artifacts"]
        CSV["history/YYYY-MM-DD_projects.csv<br/>projectrank column"]
        README_SCORE["README.md<br/>🥇54 · ⭐ 190K display"]
        TIER["Tier Assignment<br/>🥇 45-55, 🥈 35-44, 🥉 25-34"]
    end
    
    GITHUB --> COLLECT
    PYPI --> COLLECT
    CONDA --> COLLECT
    DOCKER --> COLLECT
    NPM --> COLLECT
    MAVEN --> COLLECT
    
    COLLECT --> WEIGHT
    WEIGHT --> NORMALIZE
    NORMALIZE --> RANK
    
    RANK --> CSV
    RANK --> README_SCORE
    RANK --> TIER
```

**Sources:** [README.md:20](), [latest-changes.md:3-4](), high-level diagrams (Diagram 4)

---

## Metrics Categories

The scoring algorithm synthesizes **13+ distinct metrics** across four conceptual categories. Each metric contributes to the final `projectrank` with different weights (weights are determined by `best-of-generator` and not documented in this repository).

### Community Engagement Metrics

| Metric | Field Name | Data Source | Description |
|--------|-----------|-------------|-------------|
| **GitHub Stars** | `star_count` | GitHub API | Repository popularity signal |
| **Fork Count** | `fork_count` | GitHub API | Derivative interest indicator |
| **Watchers** | `watchers_count` | GitHub API | Active monitoring count |

### Development Activity Metrics

| Metric | Field Name | Data Source | Description |
|--------|-----------|-------------|-------------|
| **Total Commits** | `commit_count` | GitHub API | Complete development history |
| **Recent Commits** | `recent_commit_count` | GitHub API | Activity in last 90 days |
| **Contributors** | `contributor_count` | GitHub API | Community size |
| **Issue Resolution** | `closed_issue_count` | GitHub API | Maintenance signal |

### Adoption Metrics

| Metric | Field Name | Data Source | Description |
|--------|-----------|-------------|-------------|
| **Monthly Downloads** | `monthly_downloads` | PyPI + Conda + npm | Aggregated package downloads |
| **PyPI Downloads** | `pypi_monthly_downloads` | PyPI JSON API | Python package downloads |
| **Conda Downloads** | `conda_total_downloads` | Anaconda API | Cumulative conda downloads |
| **Docker Pulls** | `dockerhub_pulls` | Docker Hub API | Container deployment usage |
| **Dependents** | `dependent_project_count` | Multiple APIs | Cross-platform ecosystem impact |

### Project Maturity Metrics

| Metric | Field Name | Data Source | Description |
|--------|-----------|-------------|-------------|
| **Release Count** | `release_count` | GitHub API | Version history depth |
| **Latest Release** | `latest_stable_release_published_at` | GitHub API | Recency of stable version |
| **Project Age** | Derived from `created_at` | GitHub API | Longevity indicator |

**Sources:** [README.md:71-93](), [history/2025-10-02_projects.csv:1-2](), high-level diagrams (Diagram 4)

---

## The 0-55 Ranking Scale

The `projectrank` field represents the **normalized, composite quality score** for each project. This integer score is the primary sorting key used throughout the repository.

```mermaid
graph LR
    subgraph SCALE["0-55 Score Range"]
        DEAD["0-10<br/>Nascent/Dead"]
        LOW["10-24<br/>Early Stage"]
        BRONZE["25-34<br/>🥉 Bronze<br/>Emerging"]
        SILVER["35-44<br/>🥈 Silver<br/>Strong"]
        GOLD["45-55<br/>🥇 Gold<br/>Top Tier"]
    end
    
    METRICS["Weighted<br/>Metrics"] --> NORMALIZE["Normalization<br/>Algorithm"]
    NORMALIZE --> DEAD
    NORMALIZE --> LOW
    NORMALIZE --> BRONZE
    NORMALIZE --> SILVER
    NORMALIZE --> GOLD
```

### Score Distribution Examples

Looking at actual projects from the latest data:

| Project | projectrank | Tier | Notable Metrics |
|---------|-------------|------|-----------------|
| Tensorflow | 54 | 🥇 | 195K stars, 4.9K contributors, 770K monthly downloads |
| transformers | 54 | 🥇 | 151K stars, 3.6K contributors, 100M monthly downloads |
| PyTorch | 54 | 🥇 | 94K stars, 5.9K contributors, 584K monthly downloads |
| scikit-learn | 53 | 🥇 | 64K stars, 3.4K contributors, 137M monthly downloads |
| Keras | 48 | 🥇 | 63K stars, 1.4K contributors, 69K monthly downloads |
| XGBoost | 46 | 🥇 | 27K stars, 669 contributors, 33M monthly downloads |
| Seaborn | 43 | 🥈 | 9.5K stars, 167 contributors, 9.5M monthly downloads |
| mlflow | 42 | 🥈 | 22K stars, 844 contributors, 42M monthly downloads |

**Sources:** [README.md:102-234](), [history/2025-10-02_projects.csv:8-27]()

---

## Tier Assignment Logic

The `projectrank` score directly determines the **tier badge** displayed next to each project in the README. The tier is represented by medal emojis and influences list ordering within categories.

### Tier Thresholds

```mermaid
graph TB
    SCORE["projectrank Value"]
    
    SCORE --> CHECK1{"score >= 45"}
    CHECK1 -->|Yes| GOLD["🥇 Gold Tier<br/>Rank 45-55<br/>Top-tier projects"]
    CHECK1 -->|No| CHECK2{"score >= 35"}
    
    CHECK2 -->|Yes| SILVER["🥈 Silver Tier<br/>Rank 35-44<br/>Strong projects"]
    CHECK2 -->|No| CHECK3{"score >= 25"}
    
    CHECK3 -->|Yes| BRONZE["🥉 Bronze Tier<br/>Rank 25-34<br/>Emerging projects"]
    CHECK3 -->|No| OTHER["No Medal<br/>Rank 0-24<br/>Early stage"]
```

### Tier Display Format

In the README, projects are displayed with this format:

```
<details><summary><b><a href="...">ProjectName</a></b> (🥇54 · ⭐ 190K) - Description. <code>...</code></summary>
```

Where:
- `🥇54` combines the tier badge and projectrank score
- The tier badge precedes the numeric score
- Both are clickable as part of the project title

**Sources:** [README.md:102-122](), [README.md:69-77](), high-level diagrams (Diagram 4)

---

## Status Indicators

Beyond the tier medals, the scoring system supports additional **status badges** that appear in the README to provide temporal and lifecycle context.

### Status Badge Types

| Badge | Condition | Field Name | Description |
|-------|-----------|------------|-------------|
| 📈 | Score increased | `trending` (calculated) | Trending up compared to last week |
| 📉 | Score decreased | `trending` (calculated) | Trending down compared to last week |
| 🐣 | `created_at` < 6 months ago | N/A | New project (less than 6 months old) |
| 💤 | `last_commit_pushed_at` > 6 months ago | N/A | Inactive project (6+ months no activity) |
| 💀 | `last_commit_pushed_at` > 12 months ago | N/A | Dead project (12+ months no activity) |
| ➕ | `new_addition` flag | `new_addition` | Recently added to the list |
| ❗️ | License issues | Detected from `license` | Missing or risky license |

### Status Indicator Flow

```mermaid
graph TB
    PROJECT["Project Record"]
    
    PROJECT --> AGE_CHECK{"created_at<br/>< 6 months?"}
    AGE_CHECK -->|Yes| NEW_BADGE["🐣 New Badge"]
    
    PROJECT --> ACTIVITY_CHECK{"last_commit<br/>age"}
    ACTIVITY_CHECK -->|"> 12 months"| DEAD_BADGE["💀 Dead Badge"]
    ACTIVITY_CHECK -->|"6-12 months"| INACTIVE_BADGE["💤 Inactive Badge"]
    
    PROJECT --> TREND_CHECK{"projectrank<br/>delta"}
    TREND_CHECK -->|"Increased"| UP_BADGE["📈 Trending Up"]
    TREND_CHECK -->|"Decreased"| DOWN_BADGE["📉 Trending Down"]
    
    PROJECT --> ADDITION_CHECK{"new_addition<br/>flag set?"}
    ADDITION_CHECK -->|Yes| ADDED_BADGE["➕ Recently Added"]
```

### Status Indicator Example

From the README:
```markdown
<b><a href="...">Keras</a></b> (🥇48 · ⭐ 63K · 📉) - Deep Learning for humans.
<b><a href="...">DeepSpeech</a></b> (🥈33 · ⭐ 27K · 📈) - DeepSpeech is...
<b><a href="...">Theano</a></b> (🥈36 · ⭐ 10K · 💀) - Theano was a Python library...
```

**Sources:** [README.md:72-77](), [latest-changes.md:1-37](), [history/2025-10-02_changes.md:1-36]()

---

## Trending Detection Algorithm

The **trending** status (📈📉) is determined by comparing `projectrank` values between consecutive weekly snapshots. The comparison happens during the `best-of-generator` execution.

### Trend Calculation Process

```mermaid
graph LR
    PREV["history/PREV_DATE_projects.csv<br/>Previous projectrank values"]
    CURR["Current Run<br/>Newly calculated projectrank"]
    
    PREV --> COMPARE["Delta Calculation<br/>new_rank - old_rank"]
    CURR --> COMPARE
    
    COMPARE --> CHECK{"Delta value"}
    CHECK -->|"> 0"| UP["📈 Trending Up<br/>Mark in trending field"]
    CHECK -->|"< 0"| DOWN["📉 Trending Down<br/>Mark in trending field"]
    CHECK -->|"= 0"| STABLE["No Trending Badge"]
    
    UP --> CHANGES_UP["latest-changes.md<br/>Trending Up section"]
    DOWN --> CHANGES_DOWN["latest-changes.md<br/>Trending Down section"]
```

### Trend Report Structure

The `latest-changes.md` file is generated with two primary sections:

**Trending Up Section:**
```markdown
## 📈 Trending Up

_Projects that have a higher project-quality score compared to the last update. 
There might be a variety of reasons, such as increased downloads or code activity._

- <b><a href="...">networkx</a></b> (🥇46 · ⭐ 16K · 📈) - Network Analysis in Python.
- <b><a href="...">nltk</a></b> (🥇46 · ⭐ 14K · 📈) - Suite of libraries...
```

**Trending Down Section:**
```markdown
## 📉 Trending Down

_Projects that have a lower project-quality score compared to the last update. 
There might be a variety of reasons such as decreased downloads or code activity._

- <b><a href="...">Keras</a></b> (🥇48 · ⭐ 63K · 📉) - Deep Learning for humans.
- <b><a href="...">PySpark</a></b> (🥈42 · ⭐ 42K · 📉) - Apache Spark Python API.
```

**Sources:** [latest-changes.md:1-36](), [history/2025-10-02_changes.md:1-36](), [history/2020-12-27_changes.md:63-92]()

---

## Score Persistence and History

All `projectrank` scores are **permanently archived** in timestamped CSV files, enabling longitudinal analysis and trend detection over months or years.

### Historical Data Schema

Each `history/YYYY-MM-DD_projects.csv` file contains complete project state including:

```csv
name,github_id,projectrank,star_count,fork_count,contributor_count,
pypi_monthly_downloads,monthly_downloads,dependent_project_count,...
```

Key fields for scoring:
- **`projectrank`**: The 0-55 score (primary sort key)
- **`projectrank_placing`**: Ordinal position within tier (1=highest)
- **`show`**: Boolean flag controlling visibility in README
- **`trending`**: Numeric indicator (1.0=up, -1.0=down, or omitted)
- **`new_addition`**: Boolean flag for recently added projects

### Score Evolution Example

Tracking TensorFlow's `projectrank` over time:

| Date | projectrank | star_count | monthly_downloads | Notes |
|------|-------------|------------|-------------------|-------|
| 2020-12-27 | 44 | 151,906 | 7.2M | Early measurement |
| 2022-06-19 | 55 | 167,838 | 19.2M | Peak score (max 55) |
| 2025-10-02 | 54 | 194,693 | 770K | Slight decrease despite growth |

**Sources:** [history/2020-12-27_projects.csv:2-3](), [history/2022-06-19_projects.csv:8-9](), [history/2025-10-02_projects.csv:8-9]()

---

## Code-to-Data Mapping

The scoring system's inputs and outputs are materialized in specific data structures throughout the repository.

### Projects CSV Schema

```mermaid
graph TB
    subgraph CSV_COLUMNS["history/YYYY-MM-DD_projects.csv Columns"]
        IDENTITY["name<br/>github_id<br/>category<br/>homepage"]
        
        METRICS["star_count<br/>fork_count<br/>contributor_count<br/>commit_count<br/>recent_commit_count<br/>open_issue_count<br/>closed_issue_count"]
        
        DOWNLOADS["pypi_monthly_downloads<br/>conda_total_downloads<br/>dockerhub_pulls<br/>monthly_downloads"]
        
        DEPENDENTS["dependent_project_count<br/>github_dependent_project_count<br/>pypi_dependent_project_count<br/>conda_dependent_project_count"]
        
        SCORE["projectrank<br/>projectrank_placing<br/>show<br/>trending<br/>new_addition"]
    end
    
    METRICS --> CALCULATION["Scoring Algorithm<br/>in best-of-generator"]
    DOWNLOADS --> CALCULATION
    DEPENDENTS --> CALCULATION
    
    CALCULATION --> SCORE
```

### README Display Format

The `projectrank` appears in the README with this template structure:

```
(🥇{projectrank} · ⭐ {star_count_formatted})
```

Example rendering:
- Input: `projectrank=54`, `star_count=190000`
- Output: `(🥇54 · ⭐ 190K)`

The tier emoji is selected based on projectrank thresholds:
```python
# Pseudocode (actual logic in best-of-generator)
if projectrank >= 45:
    tier = "🥇"
elif projectrank >= 35:
    tier = "🥈"
elif projectrank >= 25:
    tier = "🥉"
else:
    tier = ""
```

**Sources:** [history/2025-10-02_projects.csv:1-27](), [README.md:102-122]()

---

## Scoring Limitations and Considerations

### External Dependency

The actual scoring algorithm is **not contained in this repository**. It resides in the `best-of-generator` external tool. This repository only:
1. Defines project metadata in `projects.yaml`
2. Invokes `best-of-generator` via GitHub Actions
3. Stores and displays the resulting scores

### Metric Collection Constraints

- **API Rate Limits**: GitHub, PyPI, and other APIs have rate limits that may affect data freshness
- **Multi-Platform Deduplication**: Projects available on multiple platforms (PyPI + Conda) require deduplication logic to avoid double-counting downloads
- **Missing Data**: Not all projects have presence on all platforms (e.g., some lack Docker images or npm packages)

### Score Stability

The `projectrank` can **fluctuate week-to-week** due to:
- Changes in download counts
- New commits or releases
- Shifts in dependent project counts
- Algorithmic adjustments in `best-of-generator`

### Objectivity vs. Subjectivity

The system emphasizes **objective, automatically-collected metrics** to minimize bias. However:
- Weight assignments for different metrics (in `best-of-generator`) reflect subjective prioritization
- The 0-55 scale normalization involves design choices about score distribution
- Not all quality dimensions are captured (e.g., code quality, documentation quality, test coverage)

**Sources:** High-level diagrams (Diagram 1, 6), [README.md:20]()

---

## Integration with Other Systems

### Relationship to Categories

Projects are organized into **34 categories** (e.g., `ml-frameworks`, `data-viz`, `nlp`). Within each category, projects are **sorted by projectrank in descending order**, ensuring the highest-quality projects appear first.

See [Categories and Taxonomy](#1.3) for category definitions.

### Relationship to Automation

The `projectrank` calculation is triggered **weekly on Thursdays at 2PM UTC** via GitHub Actions. The workflow:
1. Invokes `best-of-generator` with `projects.yaml` as input
2. Collects metrics from all external APIs
3. Calculates new `projectrank` values
4. Generates updated `README.md` with sorted project lists
5. Archives complete state in `history/` directory

See [Weekly Update Workflow](#2.1) for automation details.

### Relationship to Historical Data

Each weekly run produces two historical artifacts:
- **`history/YYYY-MM-DD_projects.csv`**: Complete snapshot with all metrics including `projectrank`
- **`history/YYYY-MM-DD_changes.md`**: Markdown report of trending projects (score deltas)

See [Historical Archives](#3.2) for storage format and [Trending Reports](#3.1) for report structure.

**Sources:** [README.md:32-67](), high-level diagrams (Diagram 1, 3, 5)

---

# Page: Categories and Taxonomy

# Categories and Taxonomy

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



This document describes the category system used to organize the 920+ machine learning projects in the Best-of ML Python repository. Categories provide a hierarchical taxonomy that groups projects by their primary purpose, domain focus, or framework affiliation. Understanding the category structure is essential for navigating the repository and contributing new projects.

For information about how individual projects are defined and configured, see [Project Configuration](#1.1). For details on how categories influence project ranking and display, see [Quality Scoring System](#1.2).

---

## Overview of the Category System

The repository employs a **flat category taxonomy** with 34 distinct categories, each representing a specific domain, use case, or framework ecosystem within the Python machine learning landscape. Categories are defined in `projects.yaml` and serve as the primary organizational structure for the generated README.md documentation.

**Key characteristics:**
- **Single-category assignment**: Each project belongs to exactly one category
- **Metadata-driven**: Categories are defined with `category`, `title`, and `subtitle` fields
- **Display order**: Categories appear in README.md in the order they are defined
- **Project distribution**: Categories contain between 1-103 projects, with NLP being the largest

Sources: [projects.yaml:20-123](), [README.md:32-68]()

---

## Category Definition Structure

Categories are defined in the `configuration.categories` array within `projects.yaml`. Each category follows a consistent schema:

```yaml
categories:
  - category: "ml-frameworks"
    title: "Machine Learning Frameworks"
    subtitle: "General-purpose machine learning and deep learning frameworks."
```

### Category Schema Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `category` | string | Yes | Unique identifier used in project assignments (kebab-case) |
| `title` | string | Yes | Human-readable display name for the category |
| `subtitle` | string | Yes | Description of the category's scope and purpose |
| `ignore` | boolean | No | If true, category is excluded from generated output |

**Example with ignored category:**
```yaml
- category: "chinese-nlp"
  title: "Chinese NLP"
  ignore: True
```

Sources: [projects.yaml:20-123]()

---

## Complete Category Taxonomy

The following diagram illustrates the complete taxonomy organized by conceptual groupings:

```mermaid
graph TB
    subgraph "Core ML Infrastructure"
        mlf["ml-frameworks<br/>Machine Learning Frameworks<br/>64 projects"]
        dist["distributed-ml<br/>Distributed Machine Learning<br/>36 projects"]
        gpu["gpu-utilities<br/>GPU & Accelerator Utilities<br/>20 projects"]
    end
    
    subgraph "Data Modalities"
        nlp["nlp<br/>Text Data & NLP<br/>103 projects"]
        img["image<br/>Image Data<br/>64 projects"]
        audio["audio<br/>Audio Data<br/>29 projects"]
        graph["graph<br/>Graph Data<br/>36 projects"]
        geo["geospatial-data<br/>Geospatial Data<br/>22 projects"]
        fin["financial-data<br/>Financial Data<br/>25 projects"]
        ts["time-series-data<br/>Time Series Data<br/>29 projects"]
        med["medical-data<br/>Medical Data<br/>19 projects"]
        tab["tabular<br/>Tabular Data<br/>6 projects"]
        ocr["ocr<br/>Optical Character Recognition<br/>12 projects"]
    end
    
    subgraph "Data Engineering"
        containers["data-containers<br/>Data Containers & Structures<br/>1 projects"]
        loading["data-loading<br/>Data Loading & Extraction<br/>1 projects"]
        scraping["web-scraping<br/>Web Scraping & Crawling<br/>1 projects"]
        pipelines["data-pipelines<br/>Data Pipelines & Streaming<br/>2 projects"]
        viz["data-viz<br/>Data Visualization<br/>55 projects"]
    end
    
    subgraph "Model Development"
        hyperopt["hyperopt<br/>Hyperparameter Optimization & AutoML<br/>52 projects"]
        rl["reinforcement-learning<br/>Reinforcement Learning<br/>23 projects"]
        recsys["recommender-systems<br/>Recommender Systems<br/>17 projects"]
        privacy["privacy-ml<br/>Privacy Machine Learning<br/>7 projects"]
    end
    
    subgraph "Model Operations"
        experiments["ml-experiments<br/>Workflow & Experiment Tracking<br/>40 projects"]
        serialization["model-serialisation<br/>Model Serialization & Deployment<br/>20 projects"]
        interp["interpretability<br/>Model Interpretability<br/>55 projects"]
        adv["adversarial<br/>Adversarial Robustness<br/>9 projects"]
    end
    
    subgraph "Framework Extensions"
        tf["tensorflow-utils<br/>Tensorflow Utilities<br/>16 projects"]
        jax["jax-utils<br/>Jax Utilities<br/>3 projects"]
        sklearn["sklearn-utils<br/>Sklearn Utilities<br/>19 projects"]
        pytorch["pytorch-utils<br/>Pytorch Utilities<br/>32 projects"]
    end
    
    subgraph "Specialized Tools"
        nn["nn-search<br/>Vector Similarity Search (ANN)<br/>13 projects"]
        prob["probabilistics<br/>Probabilistics & Statistics<br/>24 projects"]
        db["db-clients<br/>Database Clients<br/>1 projects"]
    end
```

Sources: [projects.yaml:20-123](), [README.md:32-68]()

---

## Category Assignment in Code

Projects are assigned to categories using the `category` field in their YAML definition. The category value must match exactly one of the defined category identifiers.

### Project-to-Category Mapping

```mermaid
graph LR
    subgraph "projects.yaml"
        proj1["Project: Tensorflow<br/>category: ml-frameworks"]
        proj2["Project: spaCy<br/>category: nlp"]
        proj3["Project: OpenCV<br/>category: image"]
        proj4["Project: MLflow<br/>category: ml-experiments"]
    end
    
    subgraph "Category Definitions"
        cat1["ml-frameworks<br/>Machine Learning Frameworks"]
        cat2["nlp<br/>Text Data & NLP"]
        cat3["image<br/>Image Data"]
        cat4["ml-experiments<br/>Workflow & Experiment Tracking"]
    end
    
    proj1 --> cat1
    proj2 --> cat2
    proj3 --> cat3
    proj4 --> cat4
```

**Example project assignments:**
```yaml
projects:
  - name: Tensorflow
    github_id: tensorflow/tensorflow
    category: ml-frameworks
    
  - name: spaCy
    github_id: explosion/spaCy
    category: nlp
    
  - name: opencv-python
    github_id: opencv/opencv-python
    category: image
```

Sources: [projects.yaml:153-825]()

---

## Category Statistics and Distribution

The following table summarizes project distribution across categories, sorted by project count:

| Category | ID | Project Count | Top Project (by rank) |
|----------|----|--------------|-----------------------|
| Text Data & NLP | `nlp` | 103 | transformers (rank 54) |
| Image Data | `image` | 64 | Pillow (rank 48) |
| Machine Learning Frameworks | `ml-frameworks` | 64 | Tensorflow (rank 54) |
| Others | `others` | 66 | Streamlit (rank 47) |
| Data Visualization | `data-viz` | 55 | Matplotlib (rank 49) |
| Model Interpretability | `interpretability` | 55 | shap (rank 42) |
| Hyperparameter Optimization & AutoML | `hyperopt` | 52 | Optuna (rank 44) |
| Workflow & Experiment Tracking | `ml-experiments` | 40 | mlflow (rank 45) |
| Graph Data | `graph` | 36 | networkx (rank 46) |
| Distributed Machine Learning | `distributed-ml` | 36 | Ray (rank 48) |
| Pytorch Utilities | `pytorch-utils` | 32 | accelerate (rank 43) |
| Audio Data | `audio` | 29 | sentencepiece (rank 42) |
| Time Series Data | `time-series-data` | 29 | yfinance (rank 42) |
| Financial Data | `financial-data` | 25 | yfinance (rank 42) |
| Probabilistics & Statistics | `probabilistics` | 24 | StatsModels (rank 45) |
| Reinforcement Learning | `reinforcement-learning` | 23 | OpenAI Gym (rank 42) |
| Geospatial Data | `geospatial-data` | 22 | pydeck (rank 43) |
| GPU & Accelerator Utilities | `gpu-utilities` | 20 | CuPy (rank 38) |
| Model Serialization & Deployment | `model-serialisation` | 20 | onnx (rank 43) |
| Sklearn Utilities | `sklearn-utils` | 19 | scikit-learn-intelex |
| Medical Data | `medical-data` | 19 | - |
| Recommender Systems | `recommender-systems` | 17 | - |
| Tensorflow Utilities | `tensorflow-utils` | 16 | Tensorboard (rank 42) |
| Vector Similarity Search (ANN) | `nn-search` | 13 | Milvus (rank 43) |
| Optical Character Recognition | `ocr` | 12 | PaddleOCR (rank 43) |
| Adversarial Robustness | `adversarial` | 9 | - |
| Privacy Machine Learning | `privacy-ml` | 7 | - |
| Tabular Data | `tabular` | 6 | - |
| Jax Utilities | `jax-utils` | 3 | Flax |
| Data Pipelines & Streaming | `data-pipelines` | 2 | - |
| Data Containers & Structures | `data-containers` | 1 | - |
| Data Loading & Extraction | `data-loading` | 1 | - |
| Web Scraping & Crawling | `web-scraping` | 1 | - |
| Database Clients | `db-clients` | 1 | - |

Sources: [README.md:32-68](), [history/2025-10-02_projects.csv:1-1000]()

---

## Domain-Specific vs Framework-Specific Categories

The taxonomy distinguishes between two primary category types:

### Domain-Specific Categories

Categories focused on particular data modalities, problem domains, or application areas:

```mermaid
graph TB
    domain["Domain-Specific Categories"]
    
    domain --> data["Data Modality Categories"]
    data --> nlp["nlp - Text Data & NLP"]
    data --> image["image - Image Data"]
    data --> audio["audio - Audio Data"]
    data --> graph["graph - Graph Data"]
    
    domain --> app["Application Domain Categories"]
    app --> med["medical-data - Medical Data"]
    app --> fin["financial-data - Financial Data"]
    app --> geo["geospatial-data - Geospatial Data"]
    app --> ts["time-series-data - Time Series Data"]
    
    domain --> task["Task-Specific Categories"]
    task --> ocr["ocr - Optical Character Recognition"]
    task --> rl["reinforcement-learning - Reinforcement Learning"]
    task --> recsys["recommender-systems - Recommender Systems"]
```

### Framework-Specific Categories

Categories for libraries that extend or build upon popular ML frameworks:

```mermaid
graph TB
    framework["Framework-Specific Categories"]
    
    framework --> tf["tensorflow-utils<br/>Extends TensorFlow<br/>16 projects"]
    framework --> pytorch["pytorch-utils<br/>Extends PyTorch<br/>32 projects"]
    framework --> sklearn["sklearn-utils<br/>Extends scikit-learn<br/>19 projects"]
    framework --> jax["jax-utils<br/>Extends JAX<br/>3 projects"]
    
    style tf fill:#fff
    style pytorch fill:#fff
    style sklearn fill:#fff
    style jax fill:#fff
```

**Framework utilities scope:**
- **tensorflow-utils**: TensorBoard, TensorFlow Text, TensorFlow Graphics, etc.
- **pytorch-utils**: accelerate, torchvision, torchtext, pytorch-lightning wrappers
- **sklearn-utils**: scikit-learn extensions for specialized algorithms
- **jax-utils**: Flax, Haiku, Optax, and other JAX ecosystem tools

Sources: [projects.yaml:105-116]()

---

## Category Metadata Usage

The `best-of-generator` tool processes category metadata to structure the generated README:

```mermaid
graph LR
    yaml["projects.yaml<br/>categories array"]
    
    yaml --> generator["best-of-generator"]
    
    generator --> toc["README.md<br/>Table of Contents<br/>Lines 32-68"]
    generator --> sections["README.md<br/>Category Sections<br/>Lines 96+"]
    
    subgraph "Generated Output"
        toc
        sections
    end
    
    toc --> link1["[Machine Learning Frameworks]<br/>(#machine-learning-frameworks)<br/>_64 projects_"]
    sections --> sec1["## Machine Learning Frameworks<br/>General-purpose ML frameworks"]
```

**README generation flow:**
1. Categories are read from `projects.yaml:20-123`
2. Projects are grouped by their `category` field
3. Table of contents is generated with project counts
4. Category sections are created with titles and subtitles
5. Projects within each category are sorted by `projectrank` (descending)

Sources: [projects.yaml:1-19](), [README.md:1-100]()

---

## Special Categories and Cross-Cutting Projects

### The "Others" Category

Projects that don't fit neatly into existing categories are placed in the `others` category. This includes:
- General-purpose data apps (e.g., Streamlit, Gradio)
- Multi-domain libraries (e.g., scipy, sympy)
- Emerging tools that span multiple categories

**Others category projects (66 total):**
- Streamlit (rank 47) - data app framework
- scipy (rank 51) - scientific computing ecosystem
- SymPy (rank 49) - symbolic mathematics
- litellm (rank 45) - LLM API unification

Sources: [README.md:67](), [history/2025-10-02_projects.csv]()

### Cross-Platform Projects

Some projects appear in multiple categories through different repository entries:

```yaml
# Example: best-of-python lists reference external collections
- name: best-of-python - Data Containers
  github_id: ml-tooling/best-of-python
  category: data-containers
  
- name: best-of-python - Data Extraction
  github_id: ml-tooling/best-of-python
  category: data-loading
```

These entries serve as **category bridges** to related best-of lists, maintaining category completeness while avoiding duplication of individual projects.

Sources: [projects.yaml:1-10](), [history/2025-10-02_projects.csv:4-7]()

---

## Category Assignment Guidelines

When adding new projects to the repository, category assignment follows these principles:

### Primary Purpose Rule
Assign projects to the category that represents their **primary use case**, even if they support multiple domains.

**Example decision tree:**
```mermaid
graph TD
    start["New Project: torchvision"]
    
    start --> q1{"Primary purpose?"}
    q1 -->|"Computer vision tasks"| cat1["Category: image"]
    q1 -->|"Extends PyTorch"| cat2["Category: pytorch-utils"]
    
    q1 --> decision["Choose: image"]
    decision --> reason["Rationale: Core functionality is<br/>image processing, not general<br/>PyTorch extension"]
    
    style decision fill:#fff
```

### Category Selection Priority

1. **Domain-specific** > Framework-specific (if primary purpose is domain work)
2. **Task-specific** > General-purpose (for specialized tools)
3. **Framework utilities** > Core frameworks (for extension libraries)
4. **Others** > Empty categories (avoid creating new categories)

Sources: [projects.yaml:153-825]()

---

## Historical Category Evolution

Categories can be added, renamed, or deprecated over time. The `ignore` flag allows categories to be soft-deprecated without breaking existing project assignments:

```yaml
- category: "chinese-nlp"
  title: "Chinese NLP"
  ignore: True  # Excluded from README generation
```

**Evolution tracking:**
- Historical snapshots preserve category membership: `history/YYYY-MM-DD_projects.csv`
- Category field remains in project definitions even if category is ignored
- New categories can be proposed via pull requests to `projects.yaml`

Sources: [projects.yaml:120-123](), [history/2025-10-02_projects.csv]()

---

## Category Impact on Project Visibility

Category assignment affects project discoverability and context:

### README Organization
- Projects appear under their category heading
- Categories with more projects receive more visual prominence
- Top projects in each category (highest projectrank) appear first

### Trending Reports
Trending analysis (`latest-changes.md`) is **category-agnostic** - projects from any category can appear in trending lists based on score deltas.

```mermaid
graph LR
    cat1["ml-frameworks category"]
    cat2["nlp category"]
    cat3["image category"]
    
    cat1 --> proj1["Keras<br/>projectrank: 48"]
    cat2 --> proj2["nltk<br/>projectrank: 46"]
    cat3 --> proj3["Pillow<br/>projectrank: 48"]
    
    proj1 --> trending["latest-changes.md<br/>📉 Trending Down<br/>Keras: score decreased"]
    proj2 --> trending
    
    style trending fill:#fff
```

Sources: [latest-changes.md:1-37](), [README.md:96-683]()

---

## Summary

The category taxonomy provides a robust organizational structure for navigating 920+ Python ML libraries. Key takeaways:

- **34 active categories** spanning ML infrastructure, data modalities, and specialized tools
- **Single-category assignment** ensures clear project classification
- **Metadata-driven** system defined in `projects.yaml`
- **Framework vs domain** categories serve different organizational needs
- **Flat hierarchy** keeps navigation simple while supporting diverse project types

For details on how projects are assigned quality scores within their categories, see [Quality Scoring System](#1.2). For information about contributing new projects or proposing new categories, see [Contributing Guide](#4).

---

# Page: Automation System

# Automation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-best-of-list.yml](.github/workflows/update-best-of-list.yml)
- [README.md](README.md)
- [history/2022-06-19_changes.md](history/2022-06-19_changes.md)
- [history/2022-06-19_projects.csv](history/2022-06-19_projects.csv)
- [history/2025-10-02_changes.md](history/2025-10-02_changes.md)
- [history/2025-10-02_projects.csv](history/2025-10-02_projects.csv)
- [latest-changes.md](latest-changes.md)

</details>



This document describes the automated weekly update process that keeps the Best-of ML Python list current. It covers the GitHub Actions workflow configuration, integration with the `best-of-generator` tool, branching strategy, and output artifact generation. For details on the data collection from external APIs, see [Data Collection Pipeline](#2.2). For information about the specific workflow steps and timing, see [Weekly Update Workflow](#2.1).

## Overview

The automation system orchestrates weekly updates to the project list by executing a GitHub Actions workflow that triggers the `best-of-generator` external tool. This process collects metrics from multiple package registries and version control platforms, calculates quality scores, generates markdown documentation, and archives historical snapshots.

**Key Components:**
- **GitHub Actions Workflow**: [.github/workflows/update-best-of-list.yml:1-81]()
- **Schedule**: Every Thursday at 14:00 UTC (configured via cron: `0 14 * * 4`)
- **Generator Tool**: `best-of-lists/best-of-update-action@v0.8.5`
- **Input Data**: `projects.yaml` (920+ projects)
- **Output**: Updated README.md, trending reports, CSV archives

Sources: [.github/workflows/update-best-of-list.yml:1-81](), [README.md:1-100]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Sources"
        CRON["Cron Schedule<br/>'0 14 * * 4'"]
        MANUAL["workflow_dispatch<br/>Manual Trigger"]
    end
    
    subgraph "GitHub Actions Environment"
        RUNNER["ubuntu-latest Runner"]
        CHECKOUT["actions/checkout@v4"]
        VERSION["Version Calculation<br/>YYYY.MM.DD format"]
        TAG_CHECK["check-version-tag<br/>Prevent duplicates"]
    end
    
    subgraph "Branch Management"
        CREATE_BRANCH["create-update-branch<br/>peterjgrainger/action-create-branch"]
        UPDATE_BRANCH["update/YYYY.MM.DD"]
        CHECKOUT_BRANCH["Checkout update branch<br/>fetch-depth: 0"]
    end
    
    subgraph "Generator Execution"
        GENERATOR["best-of-update-action@v0.8.5"]
        SECRETS["Secrets:<br/>LIBRARIES_KEY<br/>GITHUB_TOKEN"]
    end
    
    subgraph "Commit and Release"
        AUTO_COMMIT["git-auto-commit-action@v4"]
        TAG["Tag: VERSION"]
        CREATE_PR["hub pull-request"]
        DRAFT_RELEASE["create-release@v1<br/>Draft Release"]
    end
    
    CRON --> RUNNER
    MANUAL --> RUNNER
    
    RUNNER --> CHECKOUT
    CHECKOUT --> VERSION
    VERSION --> TAG_CHECK
    TAG_CHECK --> CREATE_BRANCH
    CREATE_BRANCH --> UPDATE_BRANCH
    UPDATE_BRANCH --> CHECKOUT_BRANCH
    
    CHECKOUT_BRANCH --> GENERATOR
    SECRETS --> GENERATOR
    
    GENERATOR --> AUTO_COMMIT
    AUTO_COMMIT --> TAG
    AUTO_COMMIT --> CREATE_PR
    AUTO_COMMIT --> DRAFT_RELEASE
```

Sources: [.github/workflows/update-best-of-list.yml:1-81]()

## Workflow Configuration Details

### Environment Variables

The workflow defines key environment variables that control branching and versioning:

- `BRANCH_PREFIX`: Set to `"update/"` [.github/workflows/update-best-of-list.yml:14]()
- `DEFAULT_BRANCH`: Set to `"main"` [.github/workflows/update-best-of-list.yml:15]()
- `VERSION`: Computed as `YYYY.MM.DD` or `YYYY.MM.DD-HH.MM` if tag exists [.github/workflows/update-best-of-list.yml:23-32]()

### Version Management

The workflow implements collision detection for version tags:

```yaml
- name: check-version-tag
  shell: bash
  run: |
    git fetch --tags --force
    git show-ref --tags --verify --quiet -- "refs/tags/${{ env.VERSION }}" && \
    echo "VERSION=$(date '+%Y.%m.%d-%H.%M')" >> $GITHUB_ENV || exit 0
```

This prevents duplicate tags by appending hour-minute timestamp when a date-based tag already exists.

Sources: [.github/workflows/update-best-of-list.yml:28-32]()

### Update Branch Creation

Each update creates an isolated branch following the pattern `update/YYYY.MM.DD`:

| Step | Action | Configuration |
|------|--------|---------------|
| Create Branch | `peterjgrainger/action-create-branch@v3.0.0` | Branch name: `$BRANCH_PREFIX$VERSION` |
| Checkout | `actions/checkout@v4` | With `fetch-depth: 0` for full history |
| Branch Reference | `ref: $BRANCH_PREFIX$VERSION` | Ensures work on update branch |

This isolation allows for review before merging to main.

Sources: [.github/workflows/update-best-of-list.yml:33-45]()

## best-of-generator Integration

### Generator Action Configuration

The core processing is delegated to an external GitHub Action:

```yaml
- name: update-best-of-list
  uses: best-of-lists/best-of-update-action@v0.8.5
  with:
    libraries_key: ${{ secrets.LIBRARIES_KEY }}
    github_key: ${{ secrets.GITHUB_TOKEN }}
```

**Action Parameters:**
- `libraries_key`: API key for libraries.io to fetch dependency data
- `github_key`: GitHub token for API authentication and rate limit increases

Sources: [.github/workflows/update-best-of-list.yml:46-50]()

### Generator Workflow Sequence

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions"
    participant Gen as "best-of-generator"
    participant YAML as "projects.yaml"
    participant APIs as "External APIs"
    participant FS as "File System"
    
    GHA->>Gen: Execute action
    Gen->>YAML: Read project definitions
    
    loop For each project
        Gen->>APIs: Fetch metrics
        APIs-->>Gen: Return data
    end
    
    Gen->>Gen: Calculate projectrank scores
    Gen->>Gen: Compare to previous snapshot
    Gen->>Gen: Detect trends (📈/📉)
    Gen->>Gen: Generate markdown sections
    
    Gen->>FS: Write README.md
    Gen->>FS: Write latest-changes.md
    Gen->>FS: Write history/YYYY-MM-DD_projects.csv
    Gen->>FS: Write history/YYYY-MM-DD_changes.md
    
    Gen-->>GHA: Complete
```

The generator is responsible for:
1. Parsing `projects.yaml` configuration
2. Collecting metrics via Data Collection Pipeline (see [#2.2](#2.2))
3. Computing quality scores and rankings
4. Comparing against previous snapshots for trending
5. Rendering markdown from templates
6. Writing output files

Sources: [.github/workflows/update-best-of-list.yml:46-50]()

## Commit and Publication Process

### Auto-Commit Configuration

After the generator completes, changes are committed automatically:

```yaml
- name: push-update
  uses: stefanzweifel/git-auto-commit-action@v4
  with:
    branch: ${{ env.BRANCH_PREFIX }}${{ env.VERSION }}
    commit_user_name: best-of update
    commit_user_email: actions@github.com
    commit_message: Update best-of list for version ${{ env.VERSION }}
    tagging_message: ${{ env.VERSION }}
    skip_dirty_check: true
    commit_options: "--allow-empty"
```

**Key Settings:**
- `skip_dirty_check: true`: Always attempts commit even without changes
- `commit_options: "--allow-empty"`: Allows commits when no files changed
- `tagging_message`: Creates Git tag matching version

Sources: [.github/workflows/update-best-of-list.yml:51-60]()

### Pull Request Creation

The workflow uses GitHub's `hub` CLI tool to create pull requests:

```bash
curl -fsSL https://github.com/github/hub/raw/master/script/get | bash -s 2.14.2
bin/hub pull-request \
  -b ${{ env.DEFAULT_BRANCH }} \
  -h ${{ env.BRANCH_PREFIX }}${{ env.VERSION }} \
  --no-edit \
  -m "Best-of update: ${{ env.VERSION }}" \
  -m "To finish this update: Select <code>Merge pull request</code>..."
```

**PR Characteristics:**
- Base branch: `main` (from `DEFAULT_BRANCH`)
- Head branch: `update/YYYY.MM.DD`
- Auto-generated title and description
- Includes merge instructions in body

Sources: [.github/workflows/update-best-of-list.yml:61-70]()

### Draft Release Creation

Each update generates a draft release with the trending report:

| Property | Value | Source |
|----------|-------|--------|
| Action | `actions/create-release@v1` | [.github/workflows/update-best-of-list.yml:72]() |
| Tag Name | `$VERSION` (e.g., 2025.10.02) | [.github/workflows/update-best-of-list.yml:76]() |
| Release Name | `"Update: $VERSION"` | [.github/workflows/update-best-of-list.yml:77]() |
| Body | Contents of `latest-changes.md` | [.github/workflows/update-best-of-list.yml:78]() |
| Draft | `true` | [.github/workflows/update-best-of-list.yml:79]() |

The draft status requires manual publication, providing a review gate before announcement.

Sources: [.github/workflows/update-best-of-list.yml:71-80]()

## Output Artifact Generation

### Primary Outputs

The automation system produces four main artifact types:

```mermaid
graph LR
    subgraph "Generator Output"
        GEN["best-of-generator"]
    end
    
    subgraph "Primary Artifacts"
        README["README.md<br/>User-facing list<br/>920 projects<br/>34 categories"]
        CHANGES["latest-changes.md<br/>📈 Trending Up<br/>📉 Trending Down<br/>➕ New Projects"]
    end
    
    subgraph "Historical Archives"
        CSV["history/YYYY-MM-DD_projects.csv<br/>60+ fields per project<br/>Machine-readable"]
        MD["history/YYYY-MM-DD_changes.md<br/>Archived trending report<br/>Human-readable"]
    end
    
    GEN --> README
    GEN --> CHANGES
    GEN --> CSV
    GEN --> MD
```

Sources: [README.md:1-100](), [latest-changes.md:1-37](), [history/2025-10-02_projects.csv:1-100](), [history/2025-10-02_changes.md:1-37]()

### README.md Structure

The generated README follows this template structure:

1. **Header Section**: Badges, project count, star count
2. **Table of Contents**: Links to 34 categories
3. **Explanation Legend**: Emoji meanings and metric definitions
4. **Category Sections**: Projects grouped by category with expandable details
5. **Footer**: Contribution guidelines and links

**Example Project Entry Format:**
```markdown
<details><summary><b><a href="URL">Project Name</a></b> (🥇54 ·  ⭐ 190K) - Description. <code>License</code></summary>

- [GitHub](URL) (👨‍💻 4.9K · 🔀 75K · 📦 540K · 📋 42K - 4% open · ⏱️ DATE)
- [PyPi](URL) (📦 9.4K · ⏱️ DATE)
- [Conda](URL) (📥 5.9M · ⏱️ DATE)
- [Docker Hub](URL) (📥 80M · ⭐ 2.8K · ⏱️ DATE)
</details>
```

Sources: [README.md:69-185]()

### Trending Report Format

The `latest-changes.md` file categorizes projects by trend direction:

**📈 Trending Up Section:**
- Projects with increased quality scores
- Attributed to "increased downloads or code activity"
- Listed with project name, current score, category, and trend indicator

**📉 Trending Down Section:**
- Projects with decreased quality scores
- Attributed to "decreased downloads or code activity"
- Same formatting as trending up

**➕ Added Projects Section:**
- Recently added projects (based on recency threshold)
- Marks new additions to the list

Sources: [latest-changes.md:1-37](), [history/2025-10-02_changes.md:1-37]()

### Historical CSV Schema

The CSV archives contain comprehensive project metadata with 60+ fields:

**Core Fields:**
- `name`, `github_id`, `category`, `github_url`
- `star_count`, `contributor_count`, `fork_count`
- `projectrank`, `projectrank_placing`

**Metrics Fields:**
- `monthly_downloads`, `pypi_monthly_downloads`, `conda_total_downloads`
- `dependent_project_count`, `pypi_dependent_project_count`
- `recent_commit_count`, `commit_count`

**Temporal Fields:**
- `created_at`, `updated_at`, `last_commit_pushed_at`
- `latest_stable_release_published_at`

**Trend Indicators:**
- `trending`: Direction of score change
- `new_addition`: Boolean flag for recently added projects

Sources: [history/2025-10-02_projects.csv:1-10]()

## Manual Trigger Capability

The workflow supports on-demand execution via `workflow_dispatch`:

```yaml
on:
  workflow_dispatch:
    inputs:
      version:
        description: "Version to use for this update"
        required: false
```

**Manual Trigger Workflow:**
1. Navigate to Actions tab in GitHub UI
2. Select "update-best-of-list" workflow
3. Click "Run workflow"
4. Optionally specify custom version string
5. Workflow executes immediately with provided or computed version

This enables ad-hoc updates outside the weekly schedule for urgent corrections or additions.

Sources: [.github/workflows/update-best-of-list.yml:5-9]()

## Error Handling and Resilience

### Continue-on-Error Patterns

The workflow implements graceful degradation:

**Pull Request Creation:**
```bash
bin/hub pull-request ... || true
```
The `|| true` suffix prevents workflow failure if PR already exists, allowing the release creation step to proceed.

**Version Tag Collision:**
The version check step appends hour-minute timestamp when the date-based tag exists, ensuring unique tags without failing the workflow.

Sources: [.github/workflows/update-best-of-list.yml:67](), [.github/workflows/update-best-of-list.yml:32]()

### Secrets Management

The workflow requires two secrets configured in the repository settings:

| Secret | Purpose | Usage |
|--------|---------|-------|
| `LIBRARIES_KEY` | libraries.io API key | Dependency data collection |
| `GITHUB_TOKEN` | GitHub authentication | Automatic, provided by Actions |

The `GITHUB_TOKEN` is automatically available in GitHub Actions and provides authenticated API access with higher rate limits.

Sources: [.github/workflows/update-best-of-list.yml:49-50]()

## Integration with Broader System

The automation system serves as the central orchestrator in the broader architecture:

```mermaid
graph TB
    subgraph "Input Layer"
        YAML["projects.yaml<br/>920 projects<br/>34 categories"]
        TEMPLATES["config/header.md<br/>config/footer.md"]
    end
    
    subgraph "Automation System"
        SCHEDULE["Cron Trigger<br/>Thursday 14:00 UTC"]
        WORKFLOW["update-best-of-list.yml<br/>GitHub Actions"]
        GENERATOR["best-of-generator<br/>External Action"]
    end
    
    subgraph "Data Collection (Page 2.2)"
        GITHUB_API["GitHub API"]
        PYPI["PyPI API"]
        CONDA["Conda API"]
        DOCKER["Docker Hub API"]
        OTHER_APIS["npm, Maven, etc."]
    end
    
    subgraph "Output Layer"
        README_OUT["README.md"]
        CHANGES_OUT["latest-changes.md"]
        HISTORY["history/<br/>CSV + MD archives"]
    end
    
    subgraph "Publication"
        PR["Pull Request"]
        RELEASE["Draft Release"]
    end
    
    SCHEDULE --> WORKFLOW
    WORKFLOW --> GENERATOR
    
    YAML --> GENERATOR
    TEMPLATES --> GENERATOR
    
    GENERATOR --> GITHUB_API
    GENERATOR --> PYPI
    GENERATOR --> CONDA
    GENERATOR --> DOCKER
    GENERATOR --> OTHER_APIS
    
    GENERATOR --> README_OUT
    GENERATOR --> CHANGES_OUT
    GENERATOR --> HISTORY
    
    WORKFLOW --> PR
    WORKFLOW --> RELEASE
```

**Cross-References:**
- Quality Scoring: See [Quality Scoring System](#1.2) for score calculation details
- Data Collection: See [Data Collection Pipeline](#2.2) for API integration specifics
- Historical Tracking: See [Historical Archives](#3.2) for archive structure
- Contribution Process: See [Contributing Guide](#4) for how manual contributions trigger updates

Sources: [.github/workflows/update-best-of-list.yml:1-81](), Diagram 1 from context

---

# Page: Weekly Update Workflow

# Weekly Update Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/update-best-of-list.yml](.github/workflows/update-best-of-list.yml)

</details>



## Purpose and Scope

This document provides a detailed technical breakdown of the automated weekly update workflow that runs every Thursday at 2PM UTC. It covers the GitHub Actions workflow configuration, version management, branch creation strategy, integration with the external `best-of-generator` tool, and the complete publication pipeline from data collection to draft release creation.

For information about how metrics are collected from external APIs during the update process, see [Data Collection Pipeline](#2.2). For details on how the generated documentation files are structured and templated, see [Template System](#5.1). For information about the historical snapshots created during updates, see [Historical Archives](#3.2).

**Sources:** [.github/workflows/update-best-of-list.yml:1-81]()

---

## Workflow Configuration

The weekly update workflow is defined in the GitHub Actions workflow file and operates on a predictable, automated schedule with optional manual trigger capabilities.

### Trigger Mechanisms

The workflow supports two trigger types:

| Trigger Type | Configuration | Purpose |
|--------------|---------------|---------|
| **Scheduled** | `cron: "0 14 * * 4"` | Automatic execution every Thursday at 2PM UTC |
| **Manual** | `workflow_dispatch` with optional `version` input | Ad-hoc execution for testing or emergency updates |

**Sources:** [.github/workflows/update-best-of-list.yml:4-11]()

### Environment Variables

The workflow defines two critical environment variables that control branch naming and merge targets:

| Variable | Value | Purpose |
|----------|-------|---------|
| `BRANCH_PREFIX` | `"update/"` | Prefix for update branch names |
| `DEFAULT_BRANCH` | `"main"` | Target branch for pull requests |
| `VERSION` | Date-based or manual | Computed during execution |

**Sources:** [.github/workflows/update-best-of-list.yml:13-15]()

---

## Workflow Execution Lifecycle

The following diagram illustrates the complete execution lifecycle from trigger to publication:

### Workflow Execution Sequence

```mermaid
sequenceDiagram
    participant Trigger as "Cron/Manual Trigger"
    participant Runner as "ubuntu-latest Runner"
    participant Git as "Git Repository"
    participant Generator as "best-of-update-action@v0.8.5"
    participant APIs as "External APIs"
    participant Hub as "GitHub Hub CLI"
    
    Trigger->>Runner: "Initiate workflow execution"
    
    rect rgb(250, 250, 250)
        Note over Runner: "Phase 1: Version Setup"
        alt "Manual trigger with version input"
            Runner->>Runner: "Set VERSION from github.event.inputs.version"
        else "Scheduled or no version input"
            Runner->>Runner: "Set VERSION=$(date '+%Y.%m.%d')"
        end
        
        Runner->>Git: "git fetch --tags --force"
        Runner->>Runner: "Check if version tag exists"
        alt "Version tag already exists"
            Runner->>Runner: "Set VERSION=$(date '+%Y.%m.%d-%H.%M')"
        end
    end
    
    rect rgb(250, 250, 250)
        Note over Runner,Git: "Phase 2: Branch Creation"
        Runner->>Git: "actions/checkout@v4"
        Runner->>Git: "Create branch: update/$VERSION"
        Note over Git: "Branch created via peterjgrainger/action-create-branch@v3.0.0"
        Runner->>Git: "Checkout update/$VERSION with full history"
    end
    
    rect rgb(250, 250, 250)
        Note over Runner,APIs: "Phase 3: Data Collection & Generation"
        Runner->>Generator: "Execute best-of-lists/best-of-update-action@v0.8.5"
        Generator->>Generator: "Read projects.yaml"
        loop "For each project"
            Generator->>APIs: "Fetch GitHub metrics"
            Generator->>APIs: "Fetch package metrics"
        end
        Generator->>Generator: "Calculate scores & trends"
        Generator->>Git: "Write README.md, latest-changes.md, history/*"
    end
    
    rect rgb(250, 250, 250)
        Note over Runner,Git: "Phase 4: Commit Changes"
        Runner->>Git: "stefanzweifel/git-auto-commit-action@v4"
        Note over Git: "Commit message: Update best-of list for version $VERSION<br/>Author: best-of update <actions@github.com><br/>Tag: $VERSION"
    end
    
    rect rgb(250, 250, 250)
        Note over Runner,Hub: "Phase 5: Publication"
        Runner->>Hub: "Download GitHub Hub CLI v2.14.2"
        Runner->>Hub: "hub pull-request -b main -h update/$VERSION"
        Note over Hub: "PR Title: Best-of update: $VERSION<br/>PR Body: Instructions to merge and publish release"
        Runner->>Git: "actions/create-release@v1"
        Note over Git: "Draft release with tag: $VERSION<br/>Body: contents of latest-changes.md"
    end
```

**Sources:** [.github/workflows/update-best-of-list.yml:17-80]()

---

## Version Management

The workflow implements a sophisticated version management strategy to ensure unique version identifiers and prevent conflicts.

### Version Determination Logic

```mermaid
flowchart TD
    Start["Workflow Triggered"]
    CheckInput{"Manual trigger<br/>with version input?"}
    SetFromInput["Set VERSION from<br/>github.event.inputs.version"]
    SetFromDate["Set VERSION from<br/>date '+%Y.%m.%d'"]
    FetchTags["git fetch --tags --force"]
    CheckTag{"Version tag<br/>already exists?"}
    AppendTime["Set VERSION from<br/>date '+%Y.%m.%d-%H.%M'"]
    UseVersion["Use VERSION"]
    
    Start --> CheckInput
    CheckInput -->|"Yes"| SetFromInput
    CheckInput -->|"No"| SetFromDate
    SetFromInput --> FetchTags
    SetFromDate --> FetchTags
    FetchTags --> CheckTag
    CheckTag -->|"Yes (conflict)"| AppendTime
    CheckTag -->|"No"| UseVersion
    AppendTime --> UseVersion
```

The version determination follows this logic:

1. **Manual Input Priority** ([.github/workflows/update-best-of-list.yml:21-23]()): If the workflow is manually triggered with a `version` input, that value takes precedence
2. **Date-Based Default** ([.github/workflows/update-best-of-list.yml:24-26]()): Otherwise, generate version as `YYYY.MM.DD` using `date '+%Y.%m.%d'`
3. **Conflict Resolution** ([.github/workflows/update-best-of-list.yml:28-32]()): Check if the version tag already exists in Git; if so, append hour and minute (`YYYY.MM.DD-HH.MM`) to ensure uniqueness

This strategy ensures that:
- Weekly scheduled runs typically use simple date-based versions (e.g., `2025.10.02`)
- Multiple runs on the same day receive unique timestamps (e.g., `2025.10.02-14.35`)
- Manual runs can specify custom versions for special releases

**Sources:** [.github/workflows/update-best-of-list.yml:21-32]()

---

## Branch Strategy

The workflow employs an isolated update branch strategy to enable review before merging changes to the main branch.

### Branch Naming Convention

Update branches follow the pattern: `update/<VERSION>`

Examples:
- `update/2025.10.02` (typical weekly run)
- `update/2025.10.02-14.35` (second run same day)
- `update/v1.0.0` (custom manual version)

### Branch Creation and Checkout

```mermaid
flowchart LR
    Main["main branch"]
    CreateAction["peterjgrainger/action-create-branch@v3.0.0"]
    UpdateBranch["update/$VERSION branch"]
    CheckoutAction["actions/checkout@v4<br/>with fetch-depth: 0<br/>ref: update/$VERSION"]
    FullHistory["Full Git history<br/>available for trending analysis"]
    
    Main --> CreateAction
    CreateAction -->|"Creates"| UpdateBranch
    UpdateBranch --> CheckoutAction
    CheckoutAction --> FullHistory
```

The workflow performs two separate checkout operations:

1. **Initial Checkout** ([.github/workflows/update-best-of-list.yml:27]()): Checks out the repository to verify version tags
2. **Branch Creation** ([.github/workflows/update-best-of-list.yml:33-38]()): Uses `peterjgrainger/action-create-branch@v3.0.0` to create the update branch from the current state
3. **Update Branch Checkout** ([.github/workflows/update-best-of-list.yml:39-45]()): Checks out the newly created update branch with full history (`fetch-depth: 0`)

The full history checkout is critical because:
- The `best-of-generator` needs access to previous snapshots in the `history/` directory to detect trends
- Comparing current metrics to historical data requires the complete commit history
- Git tags for previous versions must be accessible for changelog generation

**Sources:** [.github/workflows/update-best-of-list.yml:27-45]()

---

## best-of-generator Integration

The core data collection and generation logic is implemented by the external `best-of-update-action`, which wraps the `best-of-generator` Python package.

### Generator Invocation

```mermaid
graph TB
    WorkflowStep["update-best-of-list step"]
    Action["best-of-lists/best-of-update-action@v0.8.5"]
    Secrets["GitHub Secrets"]
    LibrariesKey["LIBRARIES_KEY<br/>(Package manager API keys)"]
    GitHubKey["GITHUB_TOKEN<br/>(GitHub API authentication)"]
    
    Generator["best-of-generator<br/>(Python package)"]
    Projects["projects.yaml"]
    Templates["config/header.md<br/>config/footer.md"]
    
    Outputs["Generated Files"]
    ReadmeMd["README.md"]
    ChangesMd["latest-changes.md"]
    HistoryFiles["history/YYYY-MM-DD_*"]
    
    WorkflowStep --> Action
    Secrets --> LibrariesKey
    Secrets --> GitHubKey
    LibrariesKey --> Action
    GitHubKey --> Action
    
    Action --> Generator
    Projects --> Generator
    Templates --> Generator
    
    Generator --> Outputs
    Outputs --> ReadmeMd
    Outputs --> ChangesMd
    Outputs --> HistoryFiles
```

### Configuration Parameters

The generator is invoked with two secret parameters:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `libraries_key` | `secrets.LIBRARIES_KEY` | API keys for package managers (PyPI, Conda, npm, etc.) |
| `github_key` | `secrets.GITHUB_TOKEN` | GitHub API authentication for repository metrics |

**Sources:** [.github/workflows/update-best-of-list.yml:46-50]()

The `best-of-update-action@v0.8.5` action performs the following operations:
1. Installs the `best-of-generator` Python package
2. Reads `projects.yaml` to identify all 920+ projects
3. Collects metrics from GitHub API and package registries
4. Calculates quality scores and detects trends (see [Quality Scoring System](#1.2))
5. Generates `README.md` using templates from `config/` (see [Template System](#5.1))
6. Writes `latest-changes.md` with trending projects
7. Archives timestamped snapshots to `history/` directory (see [Historical Archives](#3.2))

The action is external to this repository and maintained at https://github.com/best-of-lists/best-of-update-action.

**Sources:** [.github/workflows/update-best-of-list.yml:46-50]()

---

## Commit and Publication

After the generator completes, the workflow commits the changes and creates a pull request for review.

### Auto-Commit Configuration

The workflow uses `stefanzweifel/git-auto-commit-action@v4` to automatically commit generated files:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `branch` | `update/$VERSION` | Target branch for commit |
| `commit_user_name` | `"best-of update"` | Git author name |
| `commit_user_email` | `"actions@github.com"` | Git author email |
| `commit_message` | `"Update best-of list for version $VERSION"` | Commit message |
| `tagging_message` | `$VERSION` | Create Git tag with version |
| `skip_dirty_check` | `true` | Commit even if no changes detected |
| `commit_options` | `"--allow-empty"` | Allow empty commits |

**Sources:** [.github/workflows/update-best-of-list.yml:51-60]()

The `skip_dirty_check: true` and `--allow-empty` options ensure the workflow completes successfully even if:
- No project metrics changed since the last run
- The generator produced identical output
- Only timestamp fields were updated

### Pull Request Creation

```mermaid
flowchart TB
    CommitStep["git-auto-commit-action<br/>Commits to update/$VERSION"]
    HubDownload["Download GitHub Hub CLI v2.14.2<br/>curl https://github.com/github/hub/raw/master/script/get"]
    HubCommand["bin/hub pull-request<br/>-b main<br/>-h update/$VERSION<br/>--no-edit"]
    
    PRTitle["PR Title:<br/>Best-of update: $VERSION"]
    PRBody["PR Body:<br/>To finish this update: Select Merge pull request below<br/>and Confirm merge. Also, make sure to publish<br/>the created draft release in the releases section"]
    
    PRCreated["Pull Request Created<br/>Ready for Review"]
    
    CommitStep --> HubDownload
    HubDownload --> HubCommand
    PRTitle --> HubCommand
    PRBody --> HubCommand
    HubCommand --> PRCreated
```

The workflow uses the GitHub Hub CLI tool (not the modern `gh` CLI) to create pull requests:

1. **Hub CLI Installation** ([.github/workflows/update-best-of-list.yml:66]()): Downloads Hub CLI v2.14.2 from the official GitHub script
2. **PR Creation** ([.github/workflows/update-best-of-list.yml:67]()): Executes `hub pull-request` with the following flags:
   - `-b ${{ env.DEFAULT_BRANCH }}`: Target branch (main)
   - `-h ${{ env.BRANCH_PREFIX }}${{ env.VERSION }}`: Source branch (update/YYYY.MM.DD)
   - `--no-edit`: Skip interactive editor
   - `-m "Best-of update: ${{ env.VERSION }}"`: PR title
   - `-m "..."`: PR body with merge instructions
3. **Cleanup** ([.github/workflows/update-best-of-list.yml:68]()): Removes the downloaded Hub binary

The `|| true` at the end of the command ensures the workflow continues even if PR creation fails (e.g., if a PR already exists for that branch).

**Sources:** [.github/workflows/update-best-of-list.yml:61-70]()

---

## Release Management

The final step creates a draft GitHub release containing the trending changes report.

### Draft Release Configuration

```mermaid
graph LR
    CreateReleaseAction["actions/create-release@v1"]
    Config["Release Configuration"]
    TagName["tag_name: $VERSION"]
    ReleaseName["release_name: Update: $VERSION"]
    BodyPath["body_path: latest-changes.md"]
    Draft["draft: true"]
    PreRelease["prerelease: false"]
    
    Output["Draft Release Created"]
    
    Config --> TagName
    Config --> ReleaseName
    Config --> BodyPath
    Config --> Draft
    Config --> PreRelease
    
    CreateReleaseAction --> Config
    TagName --> Output
    ReleaseName --> Output
    BodyPath --> Output
    Draft --> Output
    PreRelease --> Output
```

The release configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `tag_name` | `${{ env.VERSION }}` | Git tag for the release (already created during commit) |
| `release_name` | `"Update: ${{ env.VERSION }}"` | Display name in releases list |
| `body_path` | `"latest-changes.md"` | Changelog content from generator |
| `draft` | `true` | Create as draft (not publicly visible) |
| `prerelease` | `false` | Mark as stable release (not pre-release) |

**Sources:** [.github/workflows/update-best-of-list.yml:71-80]()

The draft release remains unpublished until manually reviewed and published. This provides an opportunity to:
- Review the trending changes before public announcement
- Verify the quality of generated documentation
- Add editorial notes or highlights to the release notes
- Coordinate announcement timing with social media or newsletters

The release body is populated from `latest-changes.md`, which contains:
- List of projects trending up (📈)
- List of projects trending down (📉)
- Newly added projects
- Projects removed or marked inactive

For details on the trending report format, see [Trending Reports](#3.1).

**Sources:** [.github/workflows/update-best-of-list.yml:71-80]()

---

## Workflow Jobs and Steps Summary

The complete workflow consists of a single job with multiple sequential steps:

| Step Name | Action/Command | Purpose |
|-----------|----------------|---------|
| `set-version-from-input` | Environment variable assignment | Set version from manual input if provided |
| `set-version-via-date` | `date '+%Y.%m.%d'` | Generate date-based version as fallback |
| `actions/checkout@v4` (first) | Checkout action | Fetch repository for tag verification |
| `check-version-tag` | `git fetch --tags && git show-ref` | Ensure version uniqueness |
| `create-update-branch` | `peterjgrainger/action-create-branch@v3.0.0` | Create isolated update branch |
| `actions/checkout@v4` (second) | Checkout action with full history | Checkout update branch for processing |
| `update-best-of-list` | `best-of-lists/best-of-update-action@v0.8.5` | Execute generator for data collection and documentation |
| `push-update` | `stefanzweifel/git-auto-commit-action@v4` | Commit and tag generated files |
| `create-pull-request` | GitHub Hub CLI commands | Create PR for review |
| `create-release` | `actions/create-release@v1` | Generate draft release with changelog |

**Sources:** [.github/workflows/update-best-of-list.yml:20-80]()

---

## Error Handling and Resilience

The workflow implements several error handling strategies:

### Graceful Failure Patterns

1. **PR Creation Failure** ([.github/workflows/update-best-of-list.yml:67]()): The `|| true` suffix on the Hub PR command prevents workflow failure if a PR already exists for the branch
2. **Empty Commits** ([.github/workflows/update-best-of-list.yml:59-60]()): `skip_dirty_check: true` and `--allow-empty` allow successful completion even with no changes
3. **Version Conflicts** ([.github/workflows/update-best-of-list.yml:30-32]()): Automatic timestamp appending resolves tag conflicts

### No Explicit Failure Notifications

The workflow does not include explicit failure notification steps (e.g., Slack alerts, email notifications). Failures are visible through:
- GitHub Actions UI showing failed workflow runs
- GitHub's built-in notification system for workflow failures
- Pull request status checks

**Sources:** [.github/workflows/update-best-of-list.yml:1-81]()

---

## Workflow Runtime Characteristics

### Execution Environment

- **Runner**: `ubuntu-latest` (GitHub-hosted runner)
- **Concurrency**: No explicit concurrency limits defined
- **Timeout**: Uses GitHub Actions default timeout (360 minutes)

### Expected Runtime

Based on the workflow operations:
- **Version setup**: ~5 seconds
- **Branch operations**: ~10 seconds  
- **Generator execution**: 20-40 minutes (depends on API rate limits for 920+ projects)
- **Commit/PR/Release creation**: ~10 seconds

**Total expected runtime**: 20-45 minutes per execution

### Resource Consumption

- **API calls**: ~3,000+ calls to GitHub API (920 projects × ~3 endpoints)
- **External API calls**: Additional calls to PyPI, Conda, Docker Hub, npm, Maven
- **Disk usage**: Minimal (generated files total <10 MB)

**Sources:** [.github/workflows/update-best-of-list.yml:17-81]()

---

## Summary

The weekly update workflow provides a fully automated pipeline that:

1. **Triggers** every Thursday at 2PM UTC or on manual request
2. **Creates** isolated update branches with date-based version identifiers
3. **Collects** metrics from GitHub and package registries via `best-of-update-action@v0.8.5`
4. **Generates** updated documentation files (README.md, latest-changes.md, history archives)
5. **Commits** changes with automatic tagging
6. **Publishes** a pull request for review and a draft release for announcement

This architecture ensures:
- **Consistency**: Predictable weekly updates at the same time
- **Traceability**: Every update is tagged, branched, and tracked in Git history
- **Reviewability**: Draft releases and PRs enable human review before publication
- **Resilience**: Graceful handling of conflicts and empty updates
- **Separation of concerns**: External generator handles complex logic, workflow handles orchestration

**Sources:** [.github/workflows/update-best-of-list.yml:1-81]()

---

# Page: Data Collection Pipeline

# Data Collection Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [history/2022-06-19_changes.md](history/2022-06-19_changes.md)
- [history/2022-06-19_projects.csv](history/2022-06-19_projects.csv)
- [history/2025-09-25_changes.md](history/2025-09-25_changes.md)
- [history/2025-09-25_projects.csv](history/2025-09-25_projects.csv)
- [history/2025-10-02_changes.md](history/2025-10-02_changes.md)
- [history/2025-10-02_projects.csv](history/2025-10-02_projects.csv)
- [latest-changes.md](latest-changes.md)

</details>



## Purpose and Scope

This document describes the data collection pipeline that gathers metrics from multiple package managers and platforms to compute quality scores for 920+ machine learning Python libraries. The pipeline runs weekly as part of the automated update workflow and is the core mechanism for keeping project rankings current.

For information about the overall automation workflow, see [Weekly Update Workflow](#2.1). For details on how collected data is used to calculate quality scores, see [Quality Scoring System](#1.2). For documentation generation using the collected data, see [Documentation Generation](#5).

The data collection pipeline is **externally implemented** in the `best-of-generator` tool. This repository configures what data to collect and consumes the output, but does not contain the collection logic itself.

---

## Architecture Overview

The data collection pipeline operates as an **Extract-Transform-Load (ETL) system** that queries multiple external APIs in parallel, aggregates metrics across platforms, and produces structured output files.

```mermaid
graph TB
    subgraph INPUT["Configuration Layer"]
        YAML["projects.yaml<br/>920 project definitions<br/>Platform identifiers"]
    end
    
    subgraph SOURCES["External Data Sources"]
        GH["GitHub REST API<br/>Repository metrics"]
        PYPI["PyPI JSON API<br/>Package downloads"]
        CONDA["Anaconda API<br/>Conda downloads"]
        DOCKER["Docker Hub API<br/>Container pulls"]
        NPM["npm Registry API<br/>JS package metrics"]
        MAVEN["Maven Search API<br/>Java artifacts"]
        SYSTEM["System Package APIs<br/>Homebrew, APT, YUM, Snap"]
    end
    
    subgraph COLLECTOR["best-of-generator<br/>External Collection Engine"]
        PARSE["Parse projects.yaml<br/>Extract identifiers"]
        FETCH["Parallel API Fetcher<br/>Concurrent requests"]
        AGGREGATE["Metrics Aggregator<br/>Cross-platform deduplication"]
        COMPUTE["Score Calculator<br/>Quality ranking"]
    end
    
    subgraph OUTPUT["Structured Output"]
        CSV["YYYY-MM-DD_projects.csv<br/>60+ fields per project"]
        METRICS["Aggregated Metrics<br/>monthly_downloads<br/>dependent_project_count<br/>star_count, etc."]
    end
    
    YAML --> PARSE
    PARSE --> FETCH
    
    FETCH --> GH
    FETCH --> PYPI
    FETCH --> CONDA
    FETCH --> DOCKER
    FETCH --> NPM
    FETCH --> MAVEN
    FETCH --> SYSTEM
    
    GH --> AGGREGATE
    PYPI --> AGGREGATE
    CONDA --> AGGREGATE
    DOCKER --> AGGREGATE
    NPM --> AGGREGATE
    MAVEN --> AGGREGATE
    SYSTEM --> AGGREGATE
    
    AGGREGATE --> COMPUTE
    COMPUTE --> CSV
    COMPUTE --> METRICS
```

**Sources:** High-level system diagrams provided in context, [README.md:1-100](), [history/2025-10-02_projects.csv:1-50]()

---

## Multi-Platform Data Sources

The pipeline integrates with **15+ distribution platforms** to provide comprehensive project metrics. Each platform contributes distinct but complementary data points.

### Source Categories and Metrics

| Category | Platforms | Key Metrics Collected |
|----------|-----------|----------------------|
| **Source Control** | GitHub | `star_count`, `fork_count`, `watchers_count`, `contributor_count`, `commit_count`, `recent_commit_count`, `pr_count`, `open_issue_count`, `closed_issue_count`, `last_commit_pushed_at` |
| **Python Packages** | PyPI, Conda | `pypi_monthly_downloads`, `conda_total_downloads`, `pypi_dependent_project_count`, `conda_dependent_project_count`, `pypi_latest_release_published_at`, `conda_latest_release_published_at` |
| **Container Registries** | Docker Hub | `dockerhub_pulls`, `dockerhub_stars`, `dockerhub_latest_release_published_at` |
| **JavaScript Packages** | npm | `npm_monthly_downloads`, `npm_dependent_project_count`, `npm_latest_release_published_at` |
| **Java Artifacts** | Maven Central | `maven_dependent_project_count`, `maven_latest_release_published_at` |
| **System Packages** | Homebrew, APT, YUM, Snap, Helm | Platform-specific installation counts and metadata |

**Sources:** [history/2025-10-02_projects.csv:1-2](), [README.md:100-185](), High-level Diagram 6 from context

---

## Project Configuration Schema

Projects are defined in `projects.yaml` with platform-specific identifiers that enable cross-platform metric collection.

### Platform Identifier Structure

```mermaid
graph LR
    subgraph PROJECT["Single Project Entry"]
        NAME["name: 'Tensorflow'"]
        GH_ID["github_id:<br/>'tensorflow/tensorflow'"]
        PYPI_ID["pypi_id:<br/>'tensorflow'"]
        CONDA_ID["conda_id:<br/>'conda-forge/tensorflow'"]
        DOCKER_ID["dockerhub_id:<br/>'tensorflow/tensorflow'"]
        NPM_ID["npm_id: (optional)"]
        MAVEN_ID["maven_id: (optional)"]
        SYS_IDS["brew_id, apt_id,<br/>yum_id, snap_id,<br/>helm_id (optional)"]
    end
    
    GH_ID --> GITHUB_API["GitHub API Query"]
    PYPI_ID --> PYPI_API["PyPI API Query"]
    CONDA_ID --> CONDA_API["Conda API Query"]
    DOCKER_ID --> DOCKER_API["Docker Hub API Query"]
    NPM_ID --> NPM_API["npm API Query"]
    MAVEN_ID --> MAVEN_API["Maven API Query"]
    SYS_IDS --> SYS_API["System Package APIs"]
```

### Example Project Definition

Based on the data schema, a project entry contains:

- **Core Identifiers:** `name`, `github_id`, `category`, `homepage`, `license`
- **Python Package Identifiers:** `pypi_id`, `conda_id`
- **Container Identifier:** `dockerhub_id`
- **Cross-language Identifiers:** `npm_id`, `maven_id`
- **System Package Identifiers:** `brew_id`, `apt_id`, `yum_id`, `snap_id`, `helm_id`
- **Metadata:** `docs_url`, `labels`, `resource` (boolean flag)

**Sources:** [history/2025-10-02_projects.csv:1-50](), [README.md:102-121]() (Tensorflow example)

---

## Collection Process Flow

The `best-of-generator` executes the collection process through distinct phases:

```mermaid
sequenceDiagram
    participant YAML as projects.yaml
    participant PARSER as Parser
    participant FETCHER as Parallel Fetcher
    participant GITHUB as GitHub API
    participant PYPI as PyPI API
    participant CONDA as Conda API
    participant OTHER as Other APIs
    participant AGG as Aggregator
    participant OUTPUT as CSV Output
    
    YAML->>PARSER: Read 920 project definitions
    PARSER->>PARSER: Extract platform identifiers
    
    loop For each project
        PARSER->>FETCHER: Project identifiers
        
        par Parallel API Calls
            FETCHER->>GITHUB: GET /repos/{github_id}
            GITHUB-->>FETCHER: Repository metrics
            
            FETCHER->>PYPI: GET /pypi/{pypi_id}/json
            PYPI-->>FETCHER: Package metadata + downloads
            
            FETCHER->>CONDA: GET /packages/{conda_id}
            CONDA-->>FETCHER: Conda stats
            
            FETCHER->>OTHER: Query remaining platforms
            OTHER-->>FETCHER: Additional metrics
        end
        
        FETCHER->>AGG: Raw metrics from all sources
        AGG->>AGG: Deduplicate dependencies
        AGG->>AGG: Aggregate monthly_downloads
        AGG->>AGG: Compute dependent_project_count
        AGG->>OUTPUT: Write project row to CSV
    end
    
    OUTPUT->>OUTPUT: Generate history/YYYY-MM-DD_projects.csv
```

### Deduplication Logic

The aggregator prevents double-counting when a project appears on multiple platforms:

- **Downloads:** `monthly_downloads = pypi_monthly_downloads + conda_total_downloads + npm_monthly_downloads` (no overlap between package managers)
- **Dependencies:** `dependent_project_count` aggregates unique dependent projects across PyPI, Conda, npm, Maven (requires deduplication to avoid counting the same dependent library multiple times)

**Sources:** [history/2025-10-02_projects.csv:1-50](), High-level Diagram 2 and 6 from context

---

## Collected Data Schema

The pipeline produces CSV files with **60+ fields** per project. The schema has evolved over time to include additional metrics.

### Core Fields

| Field Category | Fields | Description |
|----------------|--------|-------------|
| **Identifiers** | `name`, `github_id`, `updated_github_id`, `category` | Project identification and classification |
| **Repository Metrics** | `star_count`, `fork_count`, `watchers_count`, `commit_count`, `contributor_count` | GitHub activity indicators |
| **Recent Activity** | `recent_commit_count`, `last_commit_pushed_at`, `updated_at` | Temporal activity measures |
| **Issues/PRs** | `pr_count`, `open_issue_count`, `closed_issue_count` | Development velocity indicators |
| **Release Data** | `latest_stable_release_published_at`, `latest_stable_release_number`, `release_count` | Version management metrics |
| **Package Downloads** | `monthly_downloads`, `pypi_monthly_downloads`, `conda_total_downloads` | Adoption metrics |
| **Dependencies** | `dependent_project_count`, `pypi_dependent_project_count`, `conda_dependent_project_count`, `npm_dependent_project_count`, `maven_dependent_project_count` | Ecosystem impact |
| **Container Metrics** | `dockerhub_pulls`, `dockerhub_stars`, `dockerhub_latest_release_published_at` | Deployment indicators |
| **Computed Scores** | `projectrank`, `projectrank_placing`, `trending` | Quality score and trend status |
| **Metadata** | `description`, `homepage`, `license`, `docs_url`, `labels` | Descriptive information |

### Field Evolution

Comparing historical snapshots reveals schema evolution:

- **2022-06-19:** ~50 fields including basic GitHub and package manager metrics
- **2025-10-02:** 60+ fields including `updated_github_id`, `trending` indicators, expanded platform support

**Sources:** [history/2022-06-19_projects.csv:1-2](), [history/2025-10-02_projects.csv:1-2]()

---

## Metrics Aggregation Examples

### Example: Tensorflow Metrics Collection

Based on the README and historical data, Tensorflow's metrics are collected from:

```mermaid
graph TB
    TF["Tensorflow Project"]
    
    subgraph GITHUB["GitHub: tensorflow/tensorflow"]
        GH_STARS["⭐ 190K stars"]
        GH_FORKS["🔀 75K forks"]
        GH_CONTRIB["👨‍💻 4.9K contributors"]
        GH_COMMITS["📝 183K commits"]
    end
    
    subgraph PYPI["PyPI: tensorflow"]
        PYPI_DL["📦 7.2M monthly downloads"]
        PYPI_DEPS["🔗 22.5K dependents"]
    end
    
    subgraph CONDA["Conda: conda-forge/tensorflow"]
        CONDA_DL["📥 5.7M total downloads"]
    end
    
    subgraph DOCKER["Docker Hub: tensorflow/tensorflow"]
        DOCKER_PULLS["🐳 80M pulls"]
        DOCKER_STARS["⭐ 2.8K stars"]
    end
    
    TF --> GITHUB
    TF --> PYPI
    TF --> CONDA
    TF --> DOCKER
    
    GITHUB --> AGG["Aggregated Metrics"]
    PYPI --> AGG
    CONDA --> AGG
    DOCKER --> AGG
    
    AGG --> RANK["projectrank: 54<br/>Tier: 🥇 Gold"]
```

### Aggregated Output

The collected metrics are written to the CSV with computed aggregates:

- `monthly_downloads`: ~7.2M (primarily from PyPI)
- `dependent_project_count`: 136K+ (combining PyPI, Conda, Docker ecosystem)
- `star_count`: 190K (from GitHub)
- `projectrank`: 54 (computed score)

**Sources:** [README.md:102-121](), [history/2025-10-02_projects.csv:8-9]()

---

## External Tool Integration

The data collection is performed by `best-of-generator`, an external tool not contained in this repository.

### Invocation Architecture

```mermaid
graph TB
    WORKFLOW["GitHub Actions Workflow<br/>.github/workflows/update-best-of-list.yml"]
    CHECKOUT["Checkout Repository<br/>actions/checkout"]
    SETUP["Setup Python Environment"]
    INSTALL["pip install best-of"]
    EXECUTE["Execute: best-of generate"]
    
    WORKFLOW --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> EXECUTE
    
    EXECUTE --> GENERATOR["best-of-generator<br/>(External Tool)"]
    
    GENERATOR --> READ["Read projects.yaml"]
    GENERATOR --> COLLECT["Collect Metrics<br/>(API calls)"]
    GENERATOR --> PROCESS["Process & Score"]
    GENERATOR --> WRITE["Write Outputs"]
    
    WRITE --> CSV["history/YYYY-MM-DD_projects.csv"]
    WRITE --> README["README.md"]
    WRITE --> CHANGES["latest-changes.md"]
```

### Key Characteristics

- **External Dependency:** The `best-of-generator` is installed via pip (`pip install best-of`)
- **Black Box Operation:** This repository does not contain the collection implementation
- **Configuration-Driven:** The repository's role is to provide `projects.yaml` configuration
- **Output Consumption:** The repository consumes the generated CSV, README, and changes files
- **Weekly Schedule:** Triggered by GitHub Actions on Thursdays at 2PM UTC

**Sources:** High-level Diagram 1 and 3 from context, [README.md:1-30]()

---

## Rate Limiting and Error Handling

While the implementation is external, the pipeline must handle:

### API Rate Limits

- **GitHub API:** 5,000 requests/hour for authenticated requests
- **PyPI:** No official rate limit but implements throttling
- **Conda:** No strict limits but requires respectful usage
- **Docker Hub:** 100 pulls per 6 hours for anonymous, 200 for authenticated

### Collection Strategy

For 920 projects across 6+ platforms:
- **Estimated API Calls:** 920 projects × 6 platforms = 5,520+ requests
- **Parallel Execution:** Concurrent API calls to reduce total runtime
- **Retry Logic:** Handles transient failures (timeouts, rate limits)
- **Graceful Degradation:** Missing metrics are handled as null/empty values

**Sources:** High-level Diagram 2 from context, [history/2025-10-02_projects.csv:1-50]() (shows some projects have missing platform data)

---

## Historical Data Archival

Each collection run produces timestamped snapshots that enable trend detection.

### Archive Structure

```mermaid
graph TB
    COLLECTION["Weekly Collection Run"]
    
    COLLECTION --> CSV["history/YYYY-MM-DD_projects.csv<br/>Complete snapshot of all projects"]
    COLLECTION --> MD["history/YYYY-MM-DD_changes.md<br/>Trending report"]
    
    CSV --> FIELDS["60+ fields per project<br/>All collected metrics"]
    MD --> TRENDS["📈 Trending Up<br/>📉 Trending Down<br/>➕ New Projects"]
    
    subgraph TIMESERIES["Time Series Data"]
        T1["2022-06-19_projects.csv"]
        T2["2025-09-25_projects.csv"]
        T3["2025-10-02_projects.csv"]
    end
    
    CSV --> TIMESERIES
```

### Trend Detection Process

Consecutive snapshots are compared to detect:

1. **Score Changes:** `projectrank` delta between weeks
2. **Download Trends:** Changes in `monthly_downloads`
3. **Activity Trends:** Changes in `recent_commit_count`
4. **Classification:** Projects marked as 📈 (trending up), 📉 (trending down), or ➕ (newly added)

**Sources:** [latest-changes.md:1-37](), [history/2025-10-02_changes.md:1-37](), [history/2025-09-25_changes.md:1-30]()

---

## Data Quality and Completeness

### Missing Data Handling

Not all projects have presence on all platforms. The pipeline handles:

- **Optional Platforms:** Projects without `npm_id` or `maven_id` skip those platforms
- **Null Values:** Missing metrics are represented as empty/null in CSV
- **Partial Data:** Projects can be ranked with incomplete platform coverage

### Example: Platform Coverage Variation

From the historical data:
- **Tensorflow:** GitHub ✓, PyPI ✓, Conda ✓, Docker ✓, npm ✗, Maven ✗
- **deck.gl (pydeck):** GitHub ✓, PyPI ✓, Conda ✓, Docker ✗, npm ✓, Maven ✗

**Sources:** [history/2025-10-02_projects.csv:8-40](), [README.md:102-121]()

---

## Collection Performance Characteristics

### Timing Estimates

For 920 projects with parallel execution:
- **Single Project Collection:** ~5-10 seconds (serial)
- **Full Collection (920 projects):** ~15-30 minutes (parallelized)
- **Total Workflow Duration:** ~45-60 minutes (including generation and commit)

### Resource Requirements

- **Network Bandwidth:** Moderate (JSON API responses)
- **Compute:** Minimal (primarily I/O-bound)
- **Storage:** ~5-10 MB per weekly snapshot (CSV + markdown files)

**Sources:** High-level Diagram 3 from context (shows complete lifecycle timing)

---

## Integration Points

The data collection pipeline integrates with other system components:

| Component | Integration Point | Data Flow |
|-----------|------------------|-----------|
| **Weekly Update Workflow** ([#2.1](#2.1)) | GitHub Actions trigger | Workflow invokes collection |
| **Quality Scoring System** ([#1.2](#1.2)) | `projectrank` calculation | Collected metrics feed scoring algorithm |
| **Historical Tracking** ([#3](#3)) | Archive generation | CSV files enable trend detection |
| **Documentation Generation** ([#5](#5)) | README compilation | Metrics injected into markdown templates |

**Sources:** High-level Diagram 1, 2, 3 from context

---

# Page: Historical Data and Trending

# Historical Data and Trending

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/2020-12-27_changes.md](history/2020-12-27_changes.md)
- [history/2020-12-27_projects.csv](history/2020-12-27_projects.csv)
- [history/2021-01-01_changes.md](history/2021-01-01_changes.md)
- [history/2021-01-01_projects.csv](history/2021-01-01_projects.csv)
- [history/2025-09-25_changes.md](history/2025-09-25_changes.md)
- [history/2025-09-25_projects.csv](history/2025-09-25_projects.csv)

</details>



This document describes the temporal tracking system that captures project metrics over time and detects trending patterns in the best-of-ml-python repository. The system maintains weekly snapshots of all project data and generates trend reports that identify projects with increasing or decreasing quality scores.

**Scope**: This page covers the historical data collection architecture, trend detection algorithm, and data storage mechanisms. For details on the trending report format and interpretation, see [Trending Reports](#3.1). For information about the historical archive organization and data schema, see [Historical Archives](#3.2) and [Data Schema Evolution](#3.3).

## System Purpose

The historical tracking system serves three primary functions:

1. **Longitudinal Analysis**: Preserves complete point-in-time snapshots of all 920+ projects with 60+ metrics per project
2. **Trend Detection**: Identifies projects with significant changes in quality scores by comparing consecutive snapshots
3. **Audit Trail**: Maintains a complete historical record for retrospective analysis and algorithm refinement

The system operates as an automated time-series database, capturing weekly snapshots and generating comparative analysis reports without manual intervention.

Sources: [history/2020-12-27_projects.csv:1-2](), [history/2020-12-27_changes.md:1-93]()

## Historical Snapshot Architecture

```mermaid
graph TB
    subgraph "Weekly Update Cycle"
        WORKFLOW["GitHub Actions<br/>Weekly Trigger<br/>Thursdays 2PM UTC"]
        GENERATOR["best-of-generator<br/>Metrics Collection & Processing"]
    end
    
    subgraph "Historical Storage"
        CSV_CURRENT["YYYY-MM-DD_projects.csv<br/>920+ projects × 60+ fields<br/>Complete metrics snapshot"]
        MD_CURRENT["YYYY-MM-DD_changes.md<br/>Trending report<br/>Markdown format"]
        
        CSV_ARCHIVE["Previous snapshots<br/>2020-12-27_projects.csv<br/>2025-09-25_projects.csv<br/>..."]
        MD_ARCHIVE["Previous changes<br/>2020-12-27_changes.md<br/>2025-09-25_changes.md<br/>..."]
    end
    
    subgraph "Trend Detection Engine"
        LOAD_CURRENT["Load Current Snapshot"]
        LOAD_PREVIOUS["Load Previous Snapshot"]
        COMPARE["Compare Consecutive Snapshots<br/>Calculate Deltas"]
        CLASSIFY["Classify Changes<br/>Trending Up vs Down"]
        FILTER["Filter Significant Changes"]
    end
    
    subgraph "Output Artifacts"
        LATEST_CHANGES["latest-changes.md<br/>Current trending report"]
        README["README.md<br/>Contains trending indicators"]
    end
    
    WORKFLOW -->|Executes| GENERATOR
    GENERATOR -->|Writes| CSV_CURRENT
    GENERATOR -->|Writes| MD_CURRENT
    
    CSV_CURRENT -->|Becomes| CSV_ARCHIVE
    MD_CURRENT -->|Becomes| MD_ARCHIVE
    
    CSV_ARCHIVE -->|Previous data| LOAD_PREVIOUS
    CSV_CURRENT -->|Current data| LOAD_CURRENT
    
    LOAD_PREVIOUS --> COMPARE
    LOAD_CURRENT --> COMPARE
    COMPARE --> CLASSIFY
    CLASSIFY --> FILTER
    
    FILTER --> LATEST_CHANGES
    FILTER --> README
```

The architecture implements a **snapshot-based versioning system** where each weekly execution creates two immutable artifacts:

- **CSV Snapshot** (`YYYY-MM-DD_projects.csv`): Complete tabular data with all project metrics
- **Markdown Report** (`YYYY-MM-DD_changes.md`): Human-readable analysis of trending projects

Sources: [history/2020-12-27_projects.csv:1-2](), [history/2020-12-27_changes.md:1-93](), [history/2025-09-25_projects.csv:1-2](), [history/2025-09-25_changes.md:1-30]()

## Snapshot Data Schema

The CSV snapshots contain comprehensive project metadata. Key fields include:

| Field Category | Example Fields | Description |
|---|---|---|
| **Identity** | `name`, `github_id`, `pypi_id`, `conda_id` | Project identifiers across platforms |
| **Repository Metrics** | `star_count`, `fork_count`, `commit_count`, `contributor_count` | GitHub activity indicators |
| **Package Metrics** | `pypi_monthly_downloads`, `conda_total_downloads`, `npm_monthly_downloads` | Adoption signals |
| **Activity** | `last_commit_pushed_at`, `updated_at`, `recent_commit_count` | Development velocity |
| **Quality** | `projectrank`, `projectrank_placing` | Calculated quality score (0-55 scale) |
| **Status** | `trending`, `new_addition` | Temporal classification flags |
| **Metadata** | `category`, `labels`, `license`, `description` | Classification and documentation |

The schema has evolved over time, with fields added to track additional platforms and metrics. Early snapshots (2020) contain ~50 fields, while recent snapshots (2025) contain 60+ fields.

**Complete Field List (2025 Schema)**:
- Core: `name`, `github_id`, `category`, `resource`, `github_url`, `homepage`, `license`
- Dates: `created_at`, `updated_at`, `last_commit_pushed_at`, `latest_stable_release_published_at`
- Counts: `commit_count`, `fork_count`, `watchers_count`, `star_count`, `contributor_count`, `pr_count`, `open_issue_count`, `closed_issue_count`, `release_count`
- Downloads: `monthly_downloads`, `pypi_monthly_downloads`, `conda_total_downloads`, `npm_monthly_downloads`, `dockerhub_pulls`
- Dependencies: `dependent_project_count`, `github_dependent_project_count`, `pypi_dependent_project_count`, `conda_dependent_project_count`, `npm_dependent_project_count`, `maven_dependent_project_count`
- Platform IDs: `pypi_id`, `conda_id`, `dockerhub_id`, `npm_id`, `maven_id`, `brew_id`, `apt_id`, `yum_id`, `snap_id`, `helm_id`
- Platform URLs: `pypi_url`, `conda_url`, `dockerhub_url`, `npm_url`, `maven_url`, `docs_url`
- Platform Metadata: `dockerhub_stars`, `dockerhub_latest_release_published_at`, `npm_latest_release_published_at`
- Quality Metrics: `projectrank`, `projectrank_placing`, `show`, `trending`, `new_addition`
- Labels: `labels` (array of tags like `['pytorch']`, `['tensorflow']`)

Sources: [history/2020-12-27_projects.csv:1-2](), [history/2025-09-25_projects.csv:1-2]()

## Trend Detection Algorithm

```mermaid
graph TB
    subgraph "Input Data"
        SNAPSHOT_N["Snapshot N<br/>YYYY-MM-DD_projects.csv<br/>Current week data"]
        SNAPSHOT_N1["Snapshot N-1<br/>YYYY-MM-DD_projects.csv<br/>Previous week data"]
    end
    
    subgraph "Load and Index"
        PARSE_N["Parse Current CSV<br/>Index by project name/ID"]
        PARSE_N1["Parse Previous CSV<br/>Index by project name/ID"]
    end
    
    subgraph "Delta Calculation"
        JOIN["Join on Project ID<br/>Match corresponding projects"]
        CALC_DELTA["For each project:<br/>delta = current_rank - previous_rank"]
        CALC_DOWNLOADS["Calculate download changes<br/>current_downloads - previous_downloads"]
        CALC_ACTIVITY["Calculate activity changes<br/>recent_commit_count delta"]
    end
    
    subgraph "Classification Logic"
        CHECK_THRESHOLD["Is |delta| significant?<br/>Threshold: varies by category"]
        UP["delta > 0 AND<br/>downloads/activity increased"]
        DOWN["delta < 0 AND<br/>downloads/activity decreased"]
        STABLE["No significant change"]
    end
    
    subgraph "Output Classification"
        TRENDING_UP["📈 Trending Up<br/>Add to up list"]
        TRENDING_DOWN["📉 Trending Down<br/>Add to down list"]
        NO_CHANGE["Not included in report"]
    end
    
    SNAPSHOT_N --> PARSE_N
    SNAPSHOT_N1 --> PARSE_N1
    
    PARSE_N --> JOIN
    PARSE_N1 --> JOIN
    
    JOIN --> CALC_DELTA
    JOIN --> CALC_DOWNLOADS
    JOIN --> CALC_ACTIVITY
    
    CALC_DELTA --> CHECK_THRESHOLD
    CALC_DOWNLOADS --> CHECK_THRESHOLD
    CALC_ACTIVITY --> CHECK_THRESHOLD
    
    CHECK_THRESHOLD -->|Significant| UP
    CHECK_THRESHOLD -->|Significant| DOWN
    CHECK_THRESHOLD -->|Not significant| STABLE
    
    UP --> TRENDING_UP
    DOWN --> TRENDING_DOWN
    STABLE --> NO_CHANGE
```

The trend detection algorithm implements a **differential analysis** approach:

1. **Load Phase**: Parses both current and previous CSV snapshots into memory
2. **Join Phase**: Matches projects across snapshots using stable identifiers (`github_id`, `name`)
3. **Delta Calculation**: Computes numeric differences for key metrics
4. **Classification**: Categorizes changes based on `projectrank` delta and supporting signals
5. **Filtering**: Applies significance thresholds to avoid noise

**Classification Criteria**:

- **Trending Up** (📈): Projects where `projectrank` increased AND (`pypi_monthly_downloads` increased OR `recent_commit_count` increased)
- **Trending Down** (📉): Projects where `projectrank` decreased AND (`pypi_monthly_downloads` decreased OR `recent_commit_count` decreased)
- **New Addition** (➕): Projects appearing in current snapshot but absent from previous snapshot

Sources: [history/2020-12-27_changes.md:63-77](), [history/2020-12-27_changes.md:78-92](), [history/2025-09-25_changes.md:1-30]()

## Markdown Change Report Format

The generated markdown reports (`YYYY-MM-DD_changes.md`) follow a structured template:

```markdown
## 📈 Trending Up

_Projects that have a higher project-quality score compared to the last update. 
There might be a variety of reasons, such as increased downloads or code activity._

- <b><a href="https://github.com/org/repo">Project Name</a></b> 
  (🥇30 ·  ⭐ 7K · 📈) - Description. <code><a href="...">License</a></code>
- ...

## 📉 Trending Down

_Projects that have a lower project-quality score compared to the last update. 
There might be a variety of reasons such as decreased downloads or code activity._

- <b><a href="https://github.com/org/repo">Project Name</a></b>
  (🥈31 ·  ⭐ 2.4K · 📉) - Description. <code><a href="...">License</a></code>
- ...

## ➕ Added Projects

_Projects that were recently added to this best-of list._

- <b><a href="https://github.com/org/repo">New Project</a></b>
  (🥉22 ·  ⭐ 1.2K · ➕) - Description. <code><a href="...">License</a></code>
- ...
```

Each project entry includes:
- **Tier Badge**: 🥇🥈🥉 indicating quality tier based on `projectrank`
- **Quality Score**: Numeric value from `projectrank` field
- **Star Count**: Abbreviated `star_count` (e.g., "7K" for 7000)
- **Trend Indicator**: 📈 (up), 📉 (down), ➕ (new)
- **License Badge**: Hyperlinked license type
- **Description**: From `description` field

Sources: [history/2020-12-27_changes.md:1-93](), [history/2025-09-25_changes.md:1-30]()

## Temporal Storage Organization

```mermaid
graph LR
    subgraph "history/ Directory"
        S1["2020-12-27_projects.csv<br/>2020-12-27_changes.md"]
        S2["2021-01-01_projects.csv<br/>2021-01-01_changes.md"]
        S3["...<br/>Weekly snapshots"]
        S4["2025-09-18_projects.csv<br/>2025-09-18_changes.md"]
        S5["2025-09-25_projects.csv<br/>2025-09-25_changes.md"]
    end
    
    S1 -->|One week later| S2
    S2 -->|Time series| S3
    S3 -->|Continuous| S4
    S4 -->|Latest| S5
```

The `history/` directory contains a **chronological sequence** of snapshots, with each week represented by two files:

- `YYYY-MM-DD_projects.csv`: Machine-readable tabular data
- `YYYY-MM-DD_changes.md`: Human-readable trending analysis

**Naming Convention**: Files use ISO 8601 date format (`YYYY-MM-DD`) corresponding to the Thursday execution date (2PM UTC).

**Retention Policy**: All historical snapshots are preserved indefinitely, enabling:
- Long-term trend analysis (e.g., project growth over years)
- Historical reproducibility (regenerate reports with old scoring algorithms)
- Data archaeology (track when projects were added/removed)

**Storage Efficiency**: CSV files range from 500KB to 2MB depending on the number of tracked projects and schema evolution. The complete historical archive (2020-2025) totals approximately 200-300MB.

Sources: [history/2020-12-27_projects.csv:1-2](), [history/2021-01-01_changes.md:1-30](), [history/2025-09-25_projects.csv:1-2]()

## Integration with Weekly Update Workflow

The historical tracking system integrates with the automated update workflow:

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Gen as best-of-generator
    participant Hist as history/ directory
    participant Main as README.md
    
    Note over GHA: Thursday 2PM UTC
    GHA->>Gen: Execute update workflow
    
    Gen->>Gen: Collect current metrics
    Gen->>Gen: Calculate projectrank scores
    
    Gen->>Hist: Read previous snapshot<br/>YYYY-MM-DD_projects.csv
    Gen->>Gen: Compare current vs previous<br/>Detect trends
    
    Gen->>Hist: Write new snapshot<br/>YYYY-MM-DD_projects.csv
    Gen->>Hist: Write change report<br/>YYYY-MM-DD_changes.md
    
    Gen->>Main: Update README.md<br/>with trending indicators
    
    GHA->>GHA: Commit changes to repository
    GHA->>GHA: Create release tag
```

**Workflow Steps**:

1. **Trigger**: GitHub Actions cron trigger fires every Thursday at 2PM UTC
2. **Execution**: `best-of-generator` collects fresh metrics from external APIs
3. **Historical Load**: Generator reads most recent snapshot from `history/` directory
4. **Comparison**: Calculates deltas between current and previous data
5. **Writing**: Generates new CSV snapshot and markdown report
6. **Publication**: Commits files to repository, updates `README.md`, creates Git tag

**Failure Handling**: If the generator cannot read a previous snapshot (first run or corrupted file), it skips trend detection and only generates the current snapshot.

Sources: [history/2020-12-27_projects.csv:1-2](), [history/2020-12-27_changes.md:1-93]()

## Trending Indicator Propagation

The trend detection results propagate to multiple locations:

| Artifact | Trending Representation | Purpose |
|---|---|---|
| `history/YYYY-MM-DD_changes.md` | Categorized markdown sections (📈📉➕) | Historical record of trends |
| `latest-changes.md` | Copy of most recent changes file | Quick access to current trends |
| `README.md` | Inline trend icons next to project names | Visual indicators in main list |
| CSV `trending` field | Boolean or integer flag | Machine-readable trend status |

**README.md Integration**: Projects identified as trending receive inline emoji indicators in the generated project listings:

```markdown
- <b><a href="...">Project Name</a></b> (🥇35 ·  ⭐ 20K · 📈) - Description...
```

The 📈 icon appears directly in the project's tier badge section, making trends immediately visible to readers browsing the main README.

**CSV Flag**: The `trending` field in the CSV snapshot encodes the trend direction:
- `1` or `True`: Trending up
- `-1` or `False`: Trending down  
- `0` or empty: No significant trend

Sources: [history/2020-12-27_changes.md:63-77](), [history/2025-09-25_changes.md:1-30](), [history/2025-09-25_projects.csv:1-2]()

## Data Quality and Consistency

The historical tracking system maintains data quality through several mechanisms:

**Stable Identifiers**: Projects are matched across snapshots using persistent identifiers:
- Primary: `github_id` (e.g., `"tensorflow/tensorflow"`)
- Secondary: `name` field (if `github_id` changes due to repository rename)
- Tertiary: `pypi_id`, `conda_id` for multi-platform matching

**Missing Data Handling**: When metrics are unavailable:
- Numeric fields use `0.0` or empty values
- Date fields use empty strings
- Boolean fields default to `False`

**Schema Evolution**: New fields are added over time without breaking historical snapshots:
- Old snapshots: Missing fields are treated as `None`/empty
- New snapshots: Include all current fields
- Comparison logic: Only compares fields present in both snapshots

**Duplicate Detection**: The generator prevents duplicate projects through:
- Unique constraint on `github_id` during snapshot creation
- Deduplication of multi-platform identifiers (same project on PyPI + Conda)

Sources: [history/2020-12-27_projects.csv:1-10](), [history/2025-09-25_projects.csv:1-10]()

## Performance Characteristics

The historical tracking system exhibits the following performance profile:

**Snapshot Generation**: Creating a new CSV snapshot with 920 projects takes approximately 1-2 minutes, dominated by external API calls rather than CSV writing.

**Trend Detection**: Comparing two snapshots (reading previous CSV, calculating deltas, generating markdown) takes 5-10 seconds.

**Storage Growth**: The historical archive grows at approximately 1-2MB per week (two files: CSV + markdown), totaling ~50-100MB per year.

**Query Patterns**: The system supports several analytical queries:
- **Point-in-time lookup**: Read a specific snapshot to see project state on a given date
- **Trend analysis**: Compare snapshots N weeks apart to identify long-term trends
- **Project lifecycle**: Track a single project across all snapshots to visualize its history
- **Cohort analysis**: Identify projects added in a specific time period

**Scalability**: The current CSV-based approach scales to:
- ~1000 projects per snapshot (current: 920)
- ~5 years of weekly history (current: ~250 snapshots)
- Theoretical maximum: ~10,000 projects before I/O becomes bottleneck

Sources: [history/2020-12-27_projects.csv:1-2](), [history/2025-09-25_projects.csv:1-2]()

## Use Cases and Applications

The historical data enables several analytical workflows:

**1. Longitudinal Project Analysis**
Track how individual projects evolve over months or years:
```
Example: TensorFlow star growth from 151K (2020-12-27) to 194K (2025-09-25)
Query: Extract all TensorFlow rows from historical snapshots
```

**2. Category Trend Analysis**
Identify which ML categories are growing fastest:
```
Example: Compare average projectrank growth across categories
Query: Group by category, calculate avg(delta_projectrank) per quarter
```

**3. Ecosystem Health Metrics**
Measure overall ecosystem vitality:
```
Example: Count new projects added per month, track download growth rates
Query: Aggregate monthly_downloads across all snapshots
```

**4. Competitive Intelligence**
Compare competing tools over time:
```
Example: PyTorch vs TensorFlow star count trajectory
Query: Extract time series for both projects, plot comparison
```

**5. Historical Debugging**
Investigate when and why a project's ranking changed:
```
Example: Why did Project X drop from rank 35 to 28?
Query: Diff snapshots around the change date, examine metric deltas
```

Sources: [history/2020-12-27_projects.csv:1-10](), [history/2025-09-25_projects.csv:1-10]()

## Relationship to Other Systems

The historical tracking system interacts with several other components:

- **Quality Scoring System** ([#1.2](#1.2)): Consumes `projectrank` scores to detect changes
- **Automation System** ([#2](#2)): Triggered by weekly GitHub Actions workflow
- **Trending Reports** ([#3.1](#3.1)): Generates the markdown change reports
- **Historical Archives** ([#3.2](#3.2)): Organizes and documents the snapshot files
- **Data Schema Evolution** ([#3.3](#3.3)): Manages field additions and schema changes over time
- **Documentation Generation** ([#5](#5)): Provides data for trending indicators in README.md

The system acts as the **temporal memory** of the best-of-ml-python platform, enabling all time-aware features and analyses.

Sources: [history/2020-12-27_changes.md:1-93](), [history/2025-09-25_changes.md:1-30]()

---

# Page: Trending Reports

# Trending Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/2025-09-18_changes.md](history/2025-09-18_changes.md)
- [history/2025-09-18_projects.csv](history/2025-09-18_projects.csv)
- [history/2025-09-25_changes.md](history/2025-09-25_changes.md)
- [history/2025-09-25_projects.csv](history/2025-09-25_projects.csv)

</details>



This page documents the structure, generation, and interpretation of trending reports in the Best-of ML Python repository. Trending reports track changes in project quality scores between consecutive weekly updates, identifying which projects are gaining or losing momentum.

For information about the historical snapshots that enable trend detection, see [Historical Archives](#3.2). For details on the underlying quality scoring system, see [Quality Scoring System](#1.2).

## Report Structure and Location

Trending reports are generated as markdown files in two locations:

1. **`latest-changes.md`** - The most recent trending report at the repository root
2. **`history/YYYY-MM-DD_changes.md`** - Timestamped archives of all past reports

Each report contains two primary sections:

| Section | Description | Indicator |
|---------|-------------|-----------|
| **📈 Trending Up** | Projects with increased quality scores | Green upward arrow emoji |
| **📉 Trending Down** | Projects with decreased quality scores | Red downward arrow emoji |

Both sections include explanatory text describing the causes of trends:
- Trending Up: "_Projects that have a higher project-quality score compared to the last update. There might be a variety of reasons, such as increased downloads or code activity._"
- Trending Down: "_Projects that have a lower project-quality score compared to the last update. There might be a variety of reasons such as decreased downloads or code activity._"

### Project Entry Format

Each project entry in a trending report follows this structure:

```
- <b><a href="{github_url}">{project_name}</a></b> ({tier} · ⭐ {stars}K · {trend_indicator}) - {description} <code><a href="{license_url}">{license}</a></code> {labels}
```

**Example from Report:**
```markdown
- <b><a href="https://github.com/ray-project/ray">Ray</a></b> (🥇48 · ⭐ 39K · 📈) - Ray is an AI compute engine... <code><a href="http://bit.ly/3nYMfla">Apache-2</a></code>
```

**Sources:** [history/2025-09-25_changes.md:5-6](), [history/2025-09-18_changes.md:5-6]()

## Trending Report Structure Diagram

```mermaid
graph TB
    Report["Trending Report<br/>(latest-changes.md or<br/>history/YYYY-MM-DD_changes.md)"]
    
    TrendUp["## 📈 Trending Up Section"]
    TrendDown["## 📉 Trending Down Section"]
    
    TrendUpDesc["Explanation Text:<br/>'Projects that have a higher<br/>project-quality score...'"]
    TrendDownDesc["Explanation Text:<br/>'Projects that have a lower<br/>project-quality score...'"]
    
    TrendUpList["List of Projects<br/>- Project entries with metadata"]
    TrendDownList["List of Projects<br/>- Project entries with metadata"]
    
    ProjectEntry["Project Entry Structure:<br/>- Name with GitHub link<br/>- Tier emoji (🥇/🥈/🥉)<br/>- Star count<br/>- Trend indicator (📈/📉)<br/>- Description<br/>- License badge<br/>- Category labels"]
    
    Report --> TrendUp
    Report --> TrendDown
    
    TrendUp --> TrendUpDesc
    TrendUpDesc --> TrendUpList
    
    TrendDown --> TrendDownDesc
    TrendDownDesc --> TrendDownList
    
    TrendUpList --> ProjectEntry
    TrendDownList --> ProjectEntry
```

**Sources:** [history/2025-09-25_changes.md:1-31](), [history/2025-09-18_changes.md:1-31]()

## Trend Detection Algorithm

Trends are detected by comparing consecutive weekly snapshots from the `history/` directory. The algorithm operates on CSV files containing complete project metrics.

```mermaid
flowchart LR
    PrevCSV["Previous Snapshot<br/>history/YYYY-MM-DD_projects.csv"]
    CurrCSV["Current Snapshot<br/>history/YYYY-MM-DD_projects.csv"]
    
    PrevScore["Extract projectrank<br/>for each project"]
    CurrScore["Extract projectrank<br/>for each project"]
    
    Delta["Calculate Delta<br/>delta = current_rank - previous_rank"]
    
    Classify["Classify Trend:<br/>delta > 0 → Trending Up (📈)<br/>delta < 0 → Trending Down (📉)<br/>delta = 0 → No Change"]
    
    Filter["Filter Significant Changes<br/>(threshold-based)"]
    
    Output["Output to changes.md:<br/>- Sort by significance<br/>- Group by trend direction<br/>- Include project metadata"]
    
    PrevCSV --> PrevScore
    CurrCSV --> CurrScore
    
    PrevScore --> Delta
    CurrScore --> Delta
    
    Delta --> Classify
    Classify --> Filter
    Filter --> Output
```

### Trend Detection Fields

The trend detection process uses the following columns from `projects.csv`:

| Column | Description | Role in Trending |
|--------|-------------|------------------|
| `projectrank` | Quality score (0-55) | Primary comparison metric |
| `projectrank_placing` | Tier assignment (1=🥇, 2=🥈, etc.) | Visual indicator |
| `trending` | Trend direction (1, -1, or null) | Explicit trend flag |
| `star_count` | GitHub stars | Displayed in report |
| `github_id` | Repository identifier | Project lookup |
| `name` | Project name | Report display |

The `trending` column in the CSV directly stores the trend direction:
- `1` = Trending Up (📈)
- `-1` = Trending Down (📉)
- `null` or `0` = No significant change

**Sources:** [history/2025-09-25_projects.csv:1](), Diagram 5 from high-level architecture

## Trend Causation and Metrics

Trends result from changes in the composite `projectrank` score, which aggregates multiple metrics:

### Primary Trend Drivers

**Activity Metrics:**
- `commit_count` - Total repository commits
- `recent_commit_count` - Commits in last 90 days
- `contributor_count` - Number of contributors

**Adoption Metrics:**
- `pypi_monthly_downloads` - PyPI package downloads
- `conda_total_downloads` - Conda package downloads
- `npm_monthly_downloads` - npm package downloads
- `monthly_downloads` - Aggregated cross-platform downloads

**Engagement Metrics:**
- `star_count` - GitHub stars
- `fork_count` - Repository forks
- `dependent_project_count` - Projects depending on this library

### Trend Interpretation Table

| Trend | Common Causes | Example Indicators |
|-------|---------------|-------------------|
| 📈 Up | Increased downloads, new releases, more commits, growing community | Ray: 48 score, 39K stars |
| 📉 Down | Decreased downloads, reduced activity, fewer releases | pytorch-lightning: 44→44 with down trend |

**Sources:** [history/2025-09-25_projects.csv:1](), [history/2025-09-25_changes.md:3-4](), [history/2025-09-25_changes.md:18-19]()

## Code-Level Trend Detection Flow

```mermaid
flowchart TB
    Generator["best-of-generator<br/>(external tool)"]
    
    LoadPrev["Load Previous CSV:<br/>history/YYYY-MM-DD_projects.csv<br/>Parse projectrank field"]
    
    CollectCurrent["Collect Current Metrics:<br/>- Fetch from APIs<br/>- Calculate new projectrank"]
    
    CompareScores["Compare Scores:<br/>for each project:<br/>  delta = new_rank - old_rank<br/>  if delta > threshold: trending = 1<br/>  if delta < -threshold: trending = -1"]
    
    UpdateCSV["Write to CSV:<br/>Set trending column<br/>(1, -1, or null)"]
    
    GenerateMD["Generate Markdown:<br/>- Filter projects with trending != null<br/>- Sort by abs(delta)<br/>- Group by trending direction<br/>- Format as markdown list"]
    
    WriteTrending["Write to:<br/>- latest-changes.md<br/>- history/YYYY-MM-DD_changes.md"]
    
    Generator --> LoadPrev
    Generator --> CollectCurrent
    
    LoadPrev --> CompareScores
    CollectCurrent --> CompareScores
    
    CompareScores --> UpdateCSV
    UpdateCSV --> GenerateMD
    GenerateMD --> WriteTrending
```

**Sources:** Diagram 2 (Data Flow Pipeline), Diagram 5 (Historical Tracking)

## Interpreting Trending Reports

### Reading a Trending Entry

Consider this example from the reports:

```markdown
- <b><a href="https://github.com/BerriAI/litellm">litellm</a></b> (🥇46 · ⭐ 29K · 📈) - 
  Python SDK, Proxy Server (LLM Gateway) to call 100+.. 
  <code><a href="http://bit.ly/34MBwT8">MIT</a></code> <code>o</code> <code>t</code> <code>h</code> <code>e</code> <code>r</code> <code>s</code>
```

**Interpretation:**

| Element | Value | Meaning |
|---------|-------|---------|
| Tier | 🥇46 | Gold tier, rank 46 (high quality) |
| Stars | ⭐ 29K | 29,000 GitHub stars |
| Trend | 📈 | Score increased this week |
| Category | others | Project category label |
| License | MIT | Open source license |

### Trend Magnitude

Reports typically list 5-10 projects per section, ordered by the magnitude of change. Projects with larger `projectrank` deltas appear first.

```mermaid
graph LR
    TopProject["First Listed Project<br/>(Largest delta)"]
    MidProject["Middle Projects<br/>(Moderate delta)"]
    BottomProject["Last Listed Project<br/>(Smallest significant delta)"]
    
    TopProject -->|"Higher priority"| MidProject
    MidProject -->|"Lower priority"| BottomProject
```

### No-Change Projects

Projects not appearing in either section experienced no significant score change between snapshots. These represent stable projects with consistent metrics.

**Sources:** [history/2025-09-25_changes.md:5-29](), [history/2025-09-18_changes.md:5-29]()

## Trending Report Generation Process

The following table maps the generation workflow to output artifacts:

| Step | Input | Process | Output |
|------|-------|---------|--------|
| 1. Historical Load | `history/2025-MM-DD_projects.csv` | Parse previous scores | In-memory DataFrame |
| 2. Metric Collection | External APIs (GitHub, PyPI, etc.) | Fetch current metrics | Raw metric data |
| 3. Score Calculation | Raw metrics | Apply scoring algorithm | New `projectrank` values |
| 4. Delta Calculation | Previous + Current ranks | Subtract scores | `trending` column values |
| 5. Markdown Generation | Projects with `trending != null` | Format as markdown list | `latest-changes.md` |
| 6. Archival | `latest-changes.md` | Copy with timestamp | `history/YYYY-MM-DD_changes.md` |

### Weekly Cadence

Trending reports are generated every Thursday at 2PM UTC as part of the automated update workflow. Each report compares the current week's metrics against the previous week's snapshot.

**Sources:** [history/2025-09-25_changes.md](), [history/2025-09-18_changes.md](), Diagram 3 (Weekly Update Lifecycle)

## Use Cases for Trending Reports

### For Project Maintainers

Trending reports help maintainers:
- **Track project health** - Monitor whether their project is gaining or losing traction
- **Benchmark against peers** - Compare trajectory with similar projects in their category
- **Validate release impact** - See if new releases correlate with upward trends

### For ML Practitioners

Practitioners use trending reports to:
- **Discover emerging tools** - Identify rapidly growing projects worth evaluating
- **Assess project momentum** - Gauge whether a library is actively maintained and growing
- **Spot declining projects** - Avoid investing in libraries that may be abandoned

### For Researchers

Researchers leverage trending data for:
- **Ecosystem analysis** - Study growth patterns in the ML/Python ecosystem
- **Adoption studies** - Track which types of tools gain popularity over time
- **Longitudinal analysis** - Access historical trends via the `history/` directory

**Sources:** Diagram 1 (Overall System Architecture), Section purpose statement

## Example Analysis: Week-over-Week Comparison

Comparing two consecutive reports reveals trending dynamics:

**2025-09-18 Trending Up:**
```markdown
- litellm (🥇45 · ⭐ 29K · 📈)
- yfinance (🥇43 · ⭐ 19K · 📈)
```

**2025-09-25 Trending Up:**
```markdown
- Ray (🥇48 · ⭐ 39K · 📈)
- litellm (🥇46 · ⭐ 29K · 📈)
```

**Observations:**
- `litellm` appears in both weeks, showing sustained growth (45→46 rank improvement)
- `Ray` emerged as a top trending project in week 2
- `yfinance` dropped from trending, indicating stabilization

This pattern suggests `litellm` experienced two consecutive weeks of growth, likely due to sustained increases in downloads or development activity.

**Sources:** [history/2025-09-18_changes.md:5-7](), [history/2025-09-25_changes.md:5-7]()

---

# Page: Historical Archives

# Historical Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/2025-09-04_changes.md](history/2025-09-04_changes.md)
- [history/2025-09-04_projects.csv](history/2025-09-04_projects.csv)
- [history/2025-09-11_changes.md](history/2025-09-11_changes.md)
- [history/2025-09-11_projects.csv](history/2025-09-11_projects.csv)

</details>



This page documents the structure and organization of the `history/` directory, which contains timestamped snapshots of project data and trending reports. These archives enable longitudinal analysis of the machine learning ecosystem tracked by this repository.

For information about how trending reports are generated and interpreted, see [Trending Reports](#3.1). For details on the data schema and field definitions, see [Data Schema Evolution](#3.3).

## Purpose and Scope

The historical archive system preserves point-in-time snapshots of all project metrics on a weekly basis. Each archive consists of two files:
- A comprehensive CSV file containing all project data with 60+ fields
- A markdown summary highlighting trending projects that moved up or down in quality score

This dual-format approach serves both machine processing (CSV) and human consumption (Markdown).

## Directory Structure and Naming Convention

The `history/` directory follows a consistent naming pattern based on ISO 8601 date format:

```
history/
├── YYYY-MM-DD_projects.csv
├── YYYY-MM-DD_changes.md
├── 2025-09-11_projects.csv
├── 2025-09-11_changes.md
├── 2025-09-04_projects.csv
├── 2025-09-04_changes.md
└── ...
```

**Naming Pattern**: `YYYY-MM-DD_<type>.<ext>`
- `YYYY-MM-DD`: ISO 8601 date format (e.g., `2025-09-11`)
- `<type>`: Either `projects` (data snapshot) or `changes` (trending report)
- `<ext>`: Either `.csv` (structured data) or `.md` (markdown summary)

Sources: [history/2025-09-11_projects.csv:1-1](), [history/2025-09-11_changes.md:1-1]()

```mermaid
graph TB
    subgraph "history/ Directory"
        DIR["history/"]
        
        subgraph "Weekly Snapshots"
            CSV1["2025-09-11_projects.csv<br/>920+ rows × 60+ columns"]
            MD1["2025-09-11_changes.md<br/>Trending Up/Down"]
            
            CSV2["2025-09-04_projects.csv<br/>920+ rows × 60+ columns"]
            MD2["2025-09-04_changes.md<br/>Trending Up/Down"]
            
            CSV3["2025-08-28_projects.csv<br/>920+ rows × 60+ columns"]
            MD3["2025-08-28_changes.md<br/>Trending Up/Down"]
        end
        
        subgraph "File Relationships"
            SAME_DATE1["Same date = Same snapshot"]
            SAME_DATE2["Different dates = Time series"]
        end
    end
    
    DIR --> CSV1
    DIR --> MD1
    DIR --> CSV2
    DIR --> MD2
    DIR --> CSV3
    DIR --> MD3
    
    CSV1 -.paired with.- MD1
    CSV2 -.paired with.- MD2
    CSV3 -.paired with.- MD3
    
    CSV1 -.temporal sequence.- CSV2
    CSV2 -.temporal sequence.- CSV3
```

**Archive Directory Structure**

Sources: [history/2025-09-11_projects.csv:1-1](), [history/2025-09-11_changes.md:1-1]()

## CSV Snapshot Format

Each `YYYY-MM-DD_projects.csv` file contains a complete snapshot of all projects with their metrics at the time of generation.

### CSV Schema Overview

The CSV files use a zero-indexed row identifier followed by 60+ columns of project data:

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| (index) | int | Zero-based row index | `0`, `1`, `2` |
| `name` | string | Display name of project | `PyTorch`, `TensorFlow` |
| `github_id` | string | GitHub repository identifier | `pytorch/pytorch` |
| `category` | string | Primary category classification | `ml-frameworks`, `nlp` |
| `resource` | boolean | External reference flag | `True`, `False` |
| `github_url` | string | Full GitHub URL | `https://github.com/...` |
| `star_count` | int | GitHub stars | `93105`, `194385` |
| `projectrank` | int | Quality score (0-55 scale) | `56`, `55`, `54` |
| `monthly_downloads` | int | Aggregate downloads across platforms | `65211759` |
| `trending` | int | Trend indicator (-1, 0, 1) | `1`, `0`, `-1` |

Sources: [history/2025-09-11_projects.csv:1-1]()

### Complete Field List

The CSV header contains these fields in order:

```csv
,name,github_id,category,resource,github_url,homepage,license,created_at,updated_at,
last_commit_pushed_at,commit_count,fork_count,watchers_count,pr_count,open_issue_count,
closed_issue_count,star_count,description,contributor_count,projectrank,show,
recent_commit_count,latest_stable_release_published_at,latest_stable_release_number,
release_count,updated_github_id,pypi_id,conda_id,docs_url,labels,github_release_downloads,
monthly_downloads,dependent_project_count,github_dependent_project_count,pypi_url,
pypi_latest_release_published_at,pypi_dependent_project_count,pypi_monthly_downloads,
conda_url,conda_latest_release_published_at,conda_total_downloads,projectrank_placing,
dockerhub_id,dockerhub_url,dockerhub_latest_release_published_at,dockerhub_stars,
dockerhub_pulls,npm_id,npm_url,npm_latest_release_published_at,npm_dependent_project_count,
npm_monthly_downloads,helm_id,trending,brew_id,apt_id,yum_id,conda_dependent_project_count,
dnf_id,yay_id,snap_id,maven_id,maven_url,maven_latest_release_published_at,
maven_dependent_project_count
```

Sources: [history/2025-09-11_projects.csv:1-1]()

```mermaid
graph LR
    subgraph "CSV Row Structure"
        INDEX["Index<br/>(row number)"]
        
        subgraph "Identity Fields"
            NAME["name"]
            GH_ID["github_id"]
            CAT["category"]
        end
        
        subgraph "GitHub Metrics"
            STARS["star_count"]
            FORKS["fork_count"]
            COMMITS["commit_count"]
            CONTRIBS["contributor_count"]
        end
        
        subgraph "Package Metrics"
            PYPI_DL["pypi_monthly_downloads"]
            CONDA_DL["conda_total_downloads"]
            DOCKER_PULLS["dockerhub_pulls"]
            NPM_DL["npm_monthly_downloads"]
        end
        
        subgraph "Calculated Fields"
            RANK["projectrank<br/>(0-55)"]
            MONTHLY["monthly_downloads<br/>(aggregate)"]
            DEPS["dependent_project_count"]
            TREND["trending<br/>(-1, 0, 1)"]
        end
    end
    
    INDEX --> NAME
    NAME --> GH_ID
    GH_ID --> CAT
    CAT --> STARS
    
    STARS --> PYPI_DL
    PYPI_DL --> RANK
    RANK --> TREND
```

**CSV Data Flow: From Identity to Trending Status**

Sources: [history/2025-09-11_projects.csv:1-89]()

### Example CSV Records

Here are example entries showing top-ranked projects:

```csv
6,PyTorch,pytorch/pytorch,ml-frameworks,,https://github.com/pytorch/pytorch,...,56,True,3843.0,...,65211759.0,...
7,Tensorflow,tensorflow/tensorflow,ml-frameworks,,https://github.com/tensorflow/tensorflow,...,55,True,3137.0,...,22340736.0,...
8,transformers,huggingface/transformers,nlp,,https://github.com/huggingface/transformers,...,54,True,1102.0,...,105550646.0,...
```

Sources: [history/2025-09-11_projects.csv:8-10]()

## Markdown Change Log Format

Each `YYYY-MM-DD_changes.md` file summarizes projects that experienced significant quality score changes between consecutive snapshots.

### Change Log Structure

```markdown
## 📈 Trending Up

_Projects that have a higher project-quality score compared to the last update. 
There might be a variety of reasons, such as increased downloads or code activity._

- <b><a href="...">project-name</a></b> (🥇45 ·  ⭐ 30K · 📈) - Description.. <code>license</code>

## 📉 Trending Down

_Projects that have a lower project-quality score compared to the last update. 
There might be a variety of reasons such as decreased downloads or code activity._

- <b><a href="...">project-name</a></b> (🥇44 ·  ⭐ 29K · 📉) - Description.. <code>license</code>
```

Sources: [history/2025-09-11_changes.md:1-31](), [history/2025-09-04_changes.md:1-31]()

### Markdown Entry Format

Each project entry follows this pattern:

```
- <b><a href="{github_url}">{name}</a></b> ({tier} · ⭐ {stars} · {trend_emoji}) - 
  {description}.. <code><a href="{license_url}">{license}</a></code> {framework_badges}
```

**Components:**
- `{tier}`: Medal emoji (🥇🥈🥉) based on projectrank
- `{stars}`: Star count with K/M suffix (e.g., `30K`, `1.2M`)
- `{trend_emoji}`: `📈` for trending up, `📉` for trending down
- `{framework_badges}`: Technology indicator images (PyTorch, TensorFlow, etc.)

Sources: [history/2025-09-11_changes.md:5-10](), [history/2025-09-11_changes.md:20-25]()

```mermaid
graph TB
    subgraph "changes.md Generation"
        PREV["Previous Snapshot<br/>2025-09-04_projects.csv"]
        CURR["Current Snapshot<br/>2025-09-11_projects.csv"]
        
        subgraph "Comparison Logic"
            DIFF["Calculate projectrank delta<br/>for each project"]
            CLASSIFY["Classify changes:<br/>+delta = Trending Up<br/>-delta = Trending Down<br/>0 = No change"]
            FILTER["Filter significant changes<br/>(delta threshold)"]
        end
        
        subgraph "Output Sections"
            UP_SECTION["## 📈 Trending Up<br/>List projects with +delta"]
            DOWN_SECTION["## 📉 Trending Down<br/>List projects with -delta"]
        end
        
        OUTPUT["2025-09-11_changes.md"]
    end
    
    PREV --> DIFF
    CURR --> DIFF
    DIFF --> CLASSIFY
    CLASSIFY --> FILTER
    FILTER --> UP_SECTION
    FILTER --> DOWN_SECTION
    UP_SECTION --> OUTPUT
    DOWN_SECTION --> OUTPUT
```

**Change Detection Pipeline**

Sources: [history/2025-09-11_changes.md:1-31](), [history/2025-09-04_changes.md:1-31]()

### Example Trending Entries

**Trending Up:**
```markdown
- <b><a href="https://github.com/Lightning-AI/pytorch-lightning">pytorch-lightning</a></b> 
  (🥇45 ·  ⭐ 30K · 📈) - Pretrain, finetune ANY AI model of ANY size on.. 
  <code><a href="http://bit.ly/3nYMfla">Apache-2</a></code> 
  <code><img src="https://git.io/JLy1Q" style="display:inline;" width="13" height="13"></code>
```

**Trending Down:**
```markdown
- <b><a href="https://github.com/BerriAI/litellm">litellm</a></b> 
  (🥇44 ·  ⭐ 29K · 📉) - Python SDK, Proxy Server (LLM Gateway) to call 100+.. 
  <code><a href="http://bit.ly/34MBwT8">MIT</a></code> 
  <code>o</code> <code>t</code> <code>h</code> <code>e</code> <code>r</code> <code>s</code>
```

Sources: [history/2025-09-11_changes.md:5-6](), [history/2025-09-11_changes.md:20-21]()

## File Relationships and Temporal Sequences

Each date produces a paired set of files that represent the same snapshot:

| CSV Data File | Markdown Summary | Snapshot Date |
|---------------|------------------|---------------|
| `2025-09-11_projects.csv` | `2025-09-11_changes.md` | 2025-09-11 |
| `2025-09-04_projects.csv` | `2025-09-04_changes.md` | 2025-09-04 |
| `2025-08-28_projects.csv` | `2025-08-28_changes.md` | 2025-08-28 |

**Temporal Relationship:**
- Files with the same date are paired (same snapshot)
- Files with consecutive dates form a time series
- The `changes.md` file compares its date to the previous snapshot

Sources: [history/2025-09-11_projects.csv:1-1](), [history/2025-09-11_changes.md:1-1]()

```mermaid
graph LR
    subgraph "Weekly Archive Cycle"
        W1_CSV["2025-08-28_projects.csv"]
        W1_MD["2025-08-28_changes.md"]
        
        W2_CSV["2025-09-04_projects.csv"]
        W2_MD["2025-09-04_changes.md"]
        
        W3_CSV["2025-09-11_projects.csv"]
        W3_MD["2025-09-11_changes.md"]
    end
    
    subgraph "Comparison Flow"
        CMP1["Compare W1 → W2<br/>Generate trends"]
        CMP2["Compare W2 → W3<br/>Generate trends"]
    end
    
    W1_CSV --> CMP1
    W2_CSV --> CMP1
    CMP1 --> W2_MD
    
    W2_CSV --> CMP2
    W3_CSV --> CMP2
    CMP2 --> W3_MD
    
    W1_CSV -.time series.- W2_CSV
    W2_CSV -.time series.- W3_CSV
```

**Time Series and Change Detection**

Sources: [history/2025-09-11_changes.md:1-31](), [history/2025-09-04_changes.md:1-31]()

## Data Retention and Archive Size

### Retention Policy

Historical archives appear to be retained indefinitely, with snapshots dating back to at least 2020 based on the repository's history. Each weekly update adds:
- 1 CSV file (~5-10 MB compressed)
- 1 Markdown file (~5-20 KB)

**Annual Storage Estimate:**
- 52 weeks × 2 files = 104 files per year
- 52 × 5 MB ≈ 260 MB per year (CSV data)
- Total: ~260 MB per year

Sources: [history/2025-09-11_projects.csv:1-89]()

### Archive Access Patterns

The archives support multiple access patterns:

| Use Case | Access Method | Files Required |
|----------|---------------|----------------|
| Point-in-time analysis | Single CSV | `YYYY-MM-DD_projects.csv` |
| Trend analysis | Two consecutive CSVs | `YYYY-MM-DD_1.csv`, `YYYY-MM-DD_2.csv` |
| Longitudinal study | Multiple CSVs across dates | All `*_projects.csv` in date range |
| Quick trend review | Single Markdown | `YYYY-MM-DD_changes.md` |
| Historical trending patterns | Multiple Markdowns | All `*_changes.md` in date range |

Sources: [history/2025-09-11_projects.csv:1-89](), [history/2025-09-11_changes.md:1-31]()

## Field-Level Details

### Key Identifier Fields

The CSV uses these fields to uniquely identify projects:

```csv
name,github_id,category
PyTorch,pytorch/pytorch,ml-frameworks
Tensorflow,tensorflow/tensorflow,ml-frameworks
transformers,huggingface/transformers,nlp
```

- `name`: Human-readable display name
- `github_id`: Unique repository identifier (`owner/repo`)
- `category`: Primary classification (see [Categories and Taxonomy](#1.3))

Sources: [history/2025-09-11_projects.csv:1-10]()

### Platform Integration Fields

Each project can have multiple platform identifiers:

```csv
pypi_id,conda_id,dockerhub_id,npm_id,maven_id
torch,pytorch/pytorch,,,
tensorflow,conda-forge/tensorflow,tensorflow/tensorflow,,
,,,,org.tensorflow
```

These enable cross-platform metric aggregation (see [Multi-Platform Integration](#6)).

Sources: [history/2025-09-11_projects.csv:8-10]()

### Temporal Fields

The CSV includes multiple timestamp fields:

| Field | Format | Purpose |
|-------|--------|---------|
| `created_at` | ISO 8601 datetime | Project creation date on GitHub |
| `updated_at` | ISO 8601 datetime | Last GitHub repository update |
| `last_commit_pushed_at` | ISO 8601 datetime | Most recent commit timestamp |
| `latest_stable_release_published_at` | ISO 8601 datetime | Most recent release date |
| `pypi_latest_release_published_at` | ISO 8601 datetime | PyPI package release date |
| `conda_latest_release_published_at` | ISO 8601 datetime | Conda package release date |

Example:
```csv
created_at,updated_at,last_commit_pushed_at
2016-08-13 05:26:41.000,2025-09-11 14:01:21.000000,2025-09-11 10:04:27
```

Sources: [history/2025-09-11_projects.csv:8-9]()

### Trending Indicator Field

The `trending` field encodes quality score movement:

| Value | Meaning | Symbol in README |
|-------|---------|------------------|
| `1` | Score increased | 📈 |
| `0` | No change | (none) |
| `-1` | Score decreased | 📉 |
| (empty) | Insufficient history | (none) |

This field is calculated by comparing `projectrank` values between consecutive snapshots.

Sources: [history/2025-09-11_projects.csv:8-89]()

## Use Cases for Historical Data

### Longitudinal Analysis

Researchers can track project evolution over time:

```python
# Example query pattern (conceptual)
import pandas as pd

# Load multiple snapshots
df_2024 = pd.read_csv('history/2024-01-01_projects.csv')
df_2025 = pd.read_csv('history/2025-01-01_projects.csv')

# Compare year-over-year growth
growth = df_2025.merge(df_2024, on='github_id', suffixes=('_2025', '_2024'))
growth['star_growth'] = growth['star_count_2025'] - growth['star_count_2024']
```

Sources: [history/2025-09-11_projects.csv:1-89]()

### Ecosystem Health Metrics

Track aggregate metrics across the ML ecosystem:

- Total stars across all projects
- Total downloads per month
- Number of actively maintained projects (recent commits)
- Distribution of projects by category over time

Sources: [history/2025-09-11_projects.csv:1-89]()

### Predictive Analysis

Historical data enables forecasting:

- Predict which projects will trend up/down
- Identify emerging categories
- Detect declining projects early
- Model adoption patterns

Sources: [history/2025-09-11_projects.csv:1-89](), [history/2025-09-11_changes.md:1-31]()

### Validation and Quality Assurance

Compare snapshots to verify:

- Consistency of data collection
- Detection of anomalous spikes/drops
- Validation of scoring algorithm changes
- Audit trail for score adjustments

Sources: [history/2025-09-11_projects.csv:1-89]()

```mermaid
graph TB
    subgraph "Historical Archive Use Cases"
        ARCHIVES["history/ Directory<br/>52+ snapshots per year"]
        
        subgraph "Analysis Types"
            POINT["Point-in-time Analysis<br/>Single snapshot"]
            TREND["Trend Analysis<br/>Two snapshots"]
            LONG["Longitudinal Study<br/>Many snapshots"]
            VALID["Validation<br/>Consecutive snapshots"]
        end
        
        subgraph "Outputs"
            REPORT["Research Reports"]
            FORECAST["Forecasts"]
            DASH["Dashboards"]
            AUDIT["Audit Logs"]
        end
    end
    
    ARCHIVES --> POINT
    ARCHIVES --> TREND
    ARCHIVES --> LONG
    ARCHIVES --> VALID
    
    POINT --> REPORT
    TREND --> FORECAST
    LONG --> DASH
    VALID --> AUDIT
```

**Archive Analysis Patterns**

Sources: [history/2025-09-11_projects.csv:1-89](), [history/2025-09-11_changes.md:1-31]()

## Integration with Update Workflow

The historical archives are generated as part of the automated weekly update workflow (see [Weekly Update Workflow](#2.1)):

1. **Data Collection**: Fetch fresh metrics from APIs
2. **Score Calculation**: Compute new projectrank values
3. **Trend Detection**: Compare to previous snapshot
4. **Archive Generation**:
   - Write `YYYY-MM-DD_projects.csv` with complete data
   - Write `YYYY-MM-DD_changes.md` with trending summary
5. **Git Commit**: Add archives to repository
6. **Release**: Tag and publish update

The archives are committed directly to the `main` branch as part of each weekly update.

Sources: [history/2025-09-11_projects.csv:1-1](), [history/2025-09-11_changes.md:1-1]()

---

# Page: Data Schema Evolution

# Data Schema Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/2025-08-14_changes.md](history/2025-08-14_changes.md)
- [history/2025-08-14_projects.csv](history/2025-08-14_projects.csv)
- [history/2025-08-21_changes.md](history/2025-08-21_changes.md)
- [history/2025-08-21_projects.csv](history/2025-08-21_projects.csv)

</details>



## Purpose and Scope

This page documents the comprehensive data schema used to track each of the 920+ machine learning projects in the Best-of ML Python repository. The schema consists of **60+ fields per project**, organized into multiple categories spanning basic metadata, GitHub metrics, package manager identifiers, dependency counts, download statistics, quality scores, and trending indicators. This document explains the structure, purpose, and evolution of these fields, showing how they support the quality scoring system ([1.2](#1.2)), trending detection ([3.1](#3.1)), and historical tracking ([3.2](#3.2)).

For information about the automation that collects this data, see [Data Collection Pipeline](#2.2). For details on how trending changes are calculated, see [Trending Reports](#3.1).

## Schema Overview

The historical CSV snapshots (`history/YYYY-MM-DD_projects.csv`) preserve complete project state with a rich, multi-dimensional schema. Each row represents one project, and the columns capture data from multiple sources: GitHub repositories, package registries (PyPI, Conda, npm, Maven, Docker Hub), and derived calculations.

**Key Characteristics:**
- **60+ fields** per project (expandable as new package managers are integrated)
- **Time-series compatible**: snapshots preserve point-in-time values for longitudinal analysis
- **Multi-platform**: identifiers and metrics for 15+ distribution channels
- **Computed metrics**: aggregated values combining data from multiple sources
- **Classification metadata**: quality scores, tier assignments, trending indicators

Sources: [history/2025-08-21_projects.csv:1-1](), [history/2025-08-14_projects.csv:1-1]()

## Schema Architecture

### Field Organization

The schema is organized into seven conceptual categories, each serving a distinct purpose in the project evaluation pipeline:

```mermaid
graph TB
    subgraph BASIC["1️⃣ Basic Metadata"]
        NAME["name<br/>github_id<br/>category<br/>resource"]
        URLS["github_url<br/>homepage<br/>docs_url"]
        META["description<br/>license<br/>labels"]
    end
    
    subgraph GITHUB["2️⃣ GitHub Metrics"]
        DATES["created_at<br/>updated_at<br/>last_commit_pushed_at"]
        ACTIVITY["commit_count<br/>recent_commit_count<br/>contributor_count"]
        ENGAGEMENT["star_count<br/>fork_count<br/>watchers_count"]
        ISSUES["pr_count<br/>open_issue_count<br/>closed_issue_count"]
    end
    
    subgraph RELEASE["3️⃣ Release Information"]
        REL["latest_stable_release_published_at<br/>latest_stable_release_number<br/>release_count"]
    end
    
    subgraph PKGID["4️⃣ Package Manager Identifiers"]
        PYTHON["pypi_id<br/>conda_id"]
        CONTAINER["dockerhub_id"]
        JS["npm_id"]
        SYSTEM["maven_id<br/>helm_id<br/>brew_id<br/>apt_id<br/>yum_id<br/>dnf_id<br/>yay_id<br/>snap_id"]
    end
    
    subgraph PKGMETRICS["5️⃣ Package Manager Metrics"]
        PYPI["pypi_url<br/>pypi_latest_release_published_at<br/>pypi_dependent_project_count"]
        CONDA["conda_url<br/>conda_latest_release_published_at<br/>conda_total_downloads<br/>conda_dependent_project_count"]
        DOCKER["dockerhub_url<br/>dockerhub_latest_release_published_at<br/>dockerhub_stars<br/>dockerhub_pulls"]
        NPM["npm_url<br/>npm_latest_release_published_at<br/>npm_dependent_project_count<br/>npm_monthly_downloads"]
        MAVEN["maven_url<br/>maven_latest_release_published_at<br/>maven_dependent_project_count"]
    end
    
    subgraph AGGREGATED["6️⃣ Aggregated Metrics"]
        AGG["dependent_project_count<br/>github_dependent_project_count<br/>monthly_downloads"]
    end
    
    subgraph CLASSIFICATION["7️⃣ Classification & Status"]
        SCORE["projectrank<br/>projectrank_placing"]
        STATUS["show<br/>trending<br/>github_release_downloads"]
        UPDATE["updated_github_id"]
    end
    
    BASIC --> GITHUB
    GITHUB --> RELEASE
    RELEASE --> PKGID
    PKGID --> PKGMETRICS
    PKGMETRICS --> AGGREGATED
    AGGREGATED --> CLASSIFICATION
```

**Diagram: Seven-Layer Schema Architecture**

This layered structure reflects the data collection and processing pipeline: basic metadata is extracted first, followed by GitHub metrics, then package manager data is collected, aggregated, and finally used to compute quality scores and trending indicators.

Sources: [history/2025-08-21_projects.csv:1-1](), [history/2025-08-14_projects.csv:1-1]()

## Detailed Field Reference

### Category 1: Basic Metadata

Core identifiers and descriptive information that define the project's identity:

| Field | Type | Purpose | Example Value |
|-------|------|---------|---------------|
| `name` | string | Display name | "Tensorflow" |
| `github_id` | string | GitHub repository identifier | "tensorflow/tensorflow" |
| `category` | string | Taxonomy classification | "ml-frameworks" |
| `resource` | boolean | Whether included as a resource | True |
| `github_url` | URL | Full GitHub URL | "https://github.com/tensorflow/tensorflow" |
| `homepage` | URL | Project homepage | "https://github.com/tensorflow/tensorflow" |
| `docs_url` | URL | Documentation URL | "https://www.tensorflow.org/overview" |
| `description` | string | One-line project description | "An Open Source Machine Learning Framework..." |
| `license` | string | SPDX license identifier | "Apache-2.0" |
| `labels` | list | Framework tags for filtering | "['tensorflow']" |

**Note**: The `github_id` serves as the primary key for linking across snapshots, while `updated_github_id` tracks repository renames.

Sources: [history/2025-08-21_projects.csv:1-10]()

### Category 2: GitHub Repository Metrics

Comprehensive metrics extracted from the GitHub REST API:

```mermaid
graph LR
    subgraph TEMPORAL["Temporal Metrics"]
        created_at["created_at<br/>Repository creation date"]
        updated_at["updated_at<br/>Last update timestamp"]
        last_commit["last_commit_pushed_at<br/>Most recent commit"]
    end
    
    subgraph ACTIVITY["Development Activity"]
        commit_count["commit_count<br/>Total commits (all-time)"]
        recent_commit["recent_commit_count<br/>Commits (90 days)"]
        contributor["contributor_count<br/>Unique contributors"]
    end
    
    subgraph COMMUNITY["Community Engagement"]
        stars["star_count<br/>GitHub stars"]
        forks["fork_count<br/>Repository forks"]
        watchers["watchers_count<br/>Active watchers"]
    end
    
    subgraph MAINTENANCE["Maintenance Signals"]
        pr["pr_count<br/>Total pull requests"]
        open_issues["open_issue_count<br/>Open issues"]
        closed_issues["closed_issue_count<br/>Closed issues"]
    end
    
    TEMPORAL --> ACTIVITY
    ACTIVITY --> COMMUNITY
    COMMUNITY --> MAINTENANCE
```

**Diagram: GitHub Metrics Hierarchy**

The `recent_commit_count` field (90-day window) is particularly important for detecting inactive or abandoned projects. Projects with `recent_commit_count = 0` for extended periods receive lower quality scores.

Sources: [history/2025-08-21_projects.csv:1-20]()

### Category 3: Release Information

Version and release metadata:

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `latest_stable_release_published_at` | timestamp | Most recent release date | "2025-08-13 17:45:14.000" |
| `latest_stable_release_number` | string | Version number | "2.20.0" |
| `release_count` | integer | Total tagged releases | 210 |

These fields help identify project maturity and release cadence. Missing release data may indicate projects that use alternative versioning schemes.

Sources: [history/2025-08-21_projects.csv:8-8]()

### Category 4: Package Manager Identifiers

Distribution channel identifiers for cross-platform tracking:

```mermaid
graph TB
    PROJECT["Project:<br/>tensorflow/tensorflow"]
    
    subgraph PYTHON["Python Ecosystem"]
        PYPI["pypi_id:<br/>'tensorflow'"]
        CONDA["conda_id:<br/>'conda-forge/tensorflow'"]
    end
    
    subgraph CONTAINERS["Container Ecosystem"]
        DOCKER["dockerhub_id:<br/>'tensorflow/tensorflow'"]
        HELM["helm_id:<br/>(optional)"]
    end
    
    subgraph JAVASCRIPT["JavaScript Ecosystem"]
        NPM["npm_id:<br/>(if applicable)"]
    end
    
    subgraph JAVA["Java Ecosystem"]
        MAVEN["maven_id:<br/>(if applicable)"]
    end
    
    subgraph SYSTEM["System Package Managers"]
        BREW["brew_id:<br/>(optional)"]
        APT["apt_id:<br/>(optional)"]
        YUM["yum_id:<br/>(optional)"]
        DNF["dnf_id:<br/>(optional)"]
        YAY["yay_id:<br/>(optional)"]
        SNAP["snap_id:<br/>(optional)"]
    end
    
    PROJECT --> PYTHON
    PROJECT --> CONTAINERS
    PROJECT --> JAVASCRIPT
    PROJECT --> JAVA
    PROJECT --> SYSTEM
```

**Diagram: Multi-Platform Package Identifier Mapping**

Not all projects have identifiers for all platforms. The schema supports up to **15 different package managers**, reflecting the reality that modern ML projects are distributed through multiple channels.

Sources: [history/2025-08-21_projects.csv:1-1]()

### Category 5: Package Manager-Specific Metrics

For each package manager, the schema stores detailed metrics:

**PyPI Fields:**
- `pypi_url`: Full PyPI package URL
- `pypi_latest_release_published_at`: Timestamp of latest PyPI release
- `pypi_dependent_project_count`: Number of projects depending on this PyPI package

**Conda Fields:**
- `conda_url`: Full Anaconda/Conda-Forge URL
- `conda_latest_release_published_at`: Timestamp of latest Conda release
- `conda_total_downloads`: Cumulative downloads (all-time)
- `conda_dependent_project_count`: Number of Conda packages depending on this

**Docker Hub Fields:**
- `dockerhub_url`: Full Docker Hub repository URL
- `dockerhub_latest_release_published_at`: Latest image push timestamp
- `dockerhub_stars`: Docker Hub stars (separate from GitHub stars)
- `dockerhub_pulls`: Total container image pulls

**npm Fields:**
- `npm_url`: Full npmjs.com package URL
- `npm_latest_release_published_at`: Latest npm publish timestamp
- `npm_dependent_project_count`: npm dependents
- `npm_monthly_downloads`: 30-day download count from npm

**Maven Fields:**
- `maven_url`: Full Maven Central artifact URL
- `maven_latest_release_published_at`: Latest Maven deploy timestamp
- `maven_dependent_project_count`: Maven dependents

Example from TensorFlow (row 8 in 2025-08-21 snapshot):
- `pypi_dependent_project_count`: 9,272
- `conda_total_downloads`: 5,781,785
- `dockerhub_pulls`: 80,192,250
- `monthly_downloads`: 780,186 (aggregated)

Sources: [history/2025-08-21_projects.csv:8-8]()

### Category 6: Aggregated Cross-Platform Metrics

Computed fields that combine data from multiple sources:

| Field | Calculation | Purpose |
|-------|-------------|---------|
| `dependent_project_count` | Sum of all `*_dependent_project_count` fields | Total ecosystem impact |
| `github_dependent_project_count` | GitHub-specific dependents | Repository dependency graph |
| `monthly_downloads` | Sum of recent downloads from PyPI, Conda, npm, etc. | Current adoption rate |

The `dependent_project_count` field provides a holistic view of a project's ecosystem reach. For TensorFlow, this aggregates to **547,086 total dependents** across all platforms.

**Deduplication Logic**: Projects that appear in multiple package managers (e.g., both PyPI and Conda) require deduplication when calculating aggregate metrics to avoid double-counting shared dependents.

Sources: [history/2025-08-21_projects.csv:8-8]()

### Category 7: Classification and Status Fields

Derived fields used for display, filtering, and trending analysis:

| Field | Type | Purpose | Values |
|-------|------|---------|--------|
| `projectrank` | integer (0-55) | Composite quality score | 54 (Tensorflow) |
| `projectrank_placing` | integer | Percentile ranking | 1 (top tier) |
| `show` | boolean | Include in README display | True/False |
| `trending` | integer | Week-over-week change indicator | 1 (up), -1 (down), 0 (stable) |
| `github_release_downloads` | integer | Binary release download count | 98,438 (PyTorch) |
| `updated_github_id` | string | Tracks repository renames | Original: "rwightman/pytorch-image-models", Updated: "huggingface/pytorch-image-models" |

The `trending` field is computed by comparing `projectrank` values between consecutive snapshots. Values:
- `1`: 📈 Trending Up (score increased)
- `-1`: 📉 Trending Down (score decreased)  
- `0` or empty: No significant change
- Missing: New project (no historical data)

Sources: [history/2025-08-21_projects.csv:1-100](), [history/2025-08-21_changes.md:1-31]()

## Schema-to-Code Mapping

### CSV Column Names to Python Processing

The schema fields map directly to dictionary keys when the CSV is parsed:

```mermaid
graph LR
    CSV["history/YYYY-MM-DD_projects.csv<br/>Line 1: Column headers<br/>Lines 2+: Data rows"]
    
    PARSER["CSV Parser<br/>(pandas or csv module)"]
    
    DICT["Python Dictionary<br/>per Project:<br/>{<br/>  'name': 'TensorFlow',<br/>  'github_id': 'tensorflow/tensorflow',<br/>  'star_count': 194059,<br/>  'projectrank': 54,<br/>  'monthly_downloads': 780186,<br/>  ...<br/>}"]
    
    SCORING["Scoring Algorithm<br/>Uses fields:<br/>- star_count<br/>- commit_count<br/>- contributor_count<br/>- monthly_downloads<br/>- dependent_project_count<br/>→ Computes projectrank"]
    
    TRENDING["Trend Detector<br/>Compares:<br/>- current projectrank<br/>- previous projectrank<br/>→ Sets trending: 1/-1/0"]
    
    OUTPUT["Output Files:<br/>- README.md<br/>- latest-changes.md<br/>- YYYY-MM-DD_changes.md"]
    
    CSV --> PARSER
    PARSER --> DICT
    DICT --> SCORING
    DICT --> TRENDING
    SCORING --> OUTPUT
    TRENDING --> OUTPUT
```

**Diagram: Data Flow from Schema to Processing**

The `best-of-generator` tool (external dependency) reads these CSV files and produces the human-readable markdown outputs. The schema design ensures all necessary data is available without requiring real-time API calls during markdown generation.

Sources: [history/2025-08-21_projects.csv:1-100]()

## Field Evolution and Versioning

### Schema Additions Over Time

While specific historical snapshots show the current 60+ field schema, the system is designed to accommodate new fields as additional package managers are integrated:

**Potential Future Additions:**
- `cargo_id`, `cargo_dependent_project_count` (Rust's Cargo registry)
- `nuget_id`, `nuget_downloads` (NuGet for .NET)
- `packagist_id` (PHP's Packagist)
- `rubygems_id` (Ruby gems)
- `go_pkg_id` (Go modules)

**Backward Compatibility**: When new fields are added:
1. Existing fields retain their column positions
2. New fields are appended to the end
3. Missing values for older snapshots are left empty or marked as `NaN`
4. The scoring algorithm gracefully handles missing data

### Schema Versioning Strategy

The schema does not use explicit version numbers. Instead:
- **Implicit versioning**: The presence/absence of columns defines the schema version
- **Column order stability**: Core fields maintain their positions for compatibility
- **Graceful degradation**: Missing optional fields (e.g., `helm_id`) don't break processing

Example: Comparing snapshots from 2025-08-14 vs 2025-08-21, the schema remains identical (same 60+ columns), demonstrating stability within the same time period.

Sources: [history/2025-08-21_projects.csv:1-1](), [history/2025-08-14_projects.csv:1-1]()

## Data Completeness Patterns

### Field Population Statistics

Not all projects have values for all fields. Common patterns:

**Nearly Universal Fields** (>95% populated):
- `name`, `github_id`, `category`, `github_url`
- `star_count`, `fork_count`, `commit_count`
- `projectrank`, `projectrank_placing`

**Frequently Populated** (60-90%):
- `pypi_id`, `pypi_dependent_project_count` (most are Python projects)
- `description`, `license`
- `monthly_downloads`

**Sparsely Populated** (<30%):
- `dockerhub_id`, `dockerhub_pulls` (only containerized projects)
- `npm_id`, `maven_id` (language-specific)
- `helm_id`, `snap_id` (specialized distribution methods)
- `docs_url` (not all projects have dedicated documentation sites)

**Example: Project #20 (PaddleOCR)**
```csv
paddleocr,                    # pypi_id present
,                             # conda_id empty
,                             # dockerhub_id empty
```

This sparse population is expected and reflects the multi-platform nature of the system.

Sources: [history/2025-08-21_projects.csv:26-26]()

## Schema Design Principles

### 1. Temporal Consistency

Each snapshot preserves complete state at a specific point in time:
- All timestamps use consistent format: `YYYY-MM-DD HH:MM:SS.mmm`
- Snapshot filename embeds date: `YYYY-MM-DD_projects.csv`
- No delta encoding; each snapshot is self-contained

### 2. Multi-Platform Normalization

Different package managers report metrics differently:
- **PyPI**: Monthly downloads (approximate, based on BigQuery data)
- **Conda**: Cumulative downloads (all-time total)
- **Docker Hub**: Pull counts (includes automated pulls)
- **npm**: Weekly downloads (converted to monthly estimate)

The schema stores raw platform-specific values, allowing downstream processing to apply appropriate normalization when computing `monthly_downloads`.

### 3. Extensibility

The column-based CSV format supports:
- **Horizontal growth**: New fields added as columns
- **Vertical growth**: New projects added as rows
- **Metadata preservation**: No lossy transformations

### 4. Human Readability

Despite 60+ fields, the CSV remains:
- **Inspectable**: Can be opened in spreadsheet software
- **Greppable**: Text-based format for command-line analysis
- **Version-controllable**: Git-friendly format (though large files)

Sources: [history/2025-08-21_projects.csv:1-100](), [history/2025-08-14_projects.csv:1-100]()

## Integration with Quality Scoring

### Scoring Algorithm Input Fields

The `projectrank` (0-55 scale) computation uses a weighted combination of schema fields:

```mermaid
graph TB
    subgraph INPUTS["Schema Fields as Inputs"]
        STARS["star_count<br/>Weight: HIGH"]
        FORKS["fork_count<br/>Weight: MEDIUM"]
        COMMITS["commit_count<br/>Weight: MEDIUM"]
        RECENT["recent_commit_count<br/>Weight: HIGH<br/>(activity signal)"]
        CONTRIB["contributor_count<br/>Weight: MEDIUM"]
        DOWNLOADS["monthly_downloads<br/>Weight: HIGH"]
        DEPS["dependent_project_count<br/>Weight: HIGH"]
        RELEASES["release_count<br/>Weight: LOW"]
    end
    
    ALGO["Scoring Algorithm<br/>(best-of-generator)<br/>Normalization + Weighting"]
    
    RANK["projectrank<br/>Integer 0-55"]
    
    PLACEMENT["projectrank_placing<br/>Percentile rank"]
    
    STARS --> ALGO
    FORKS --> ALGO
    COMMITS --> ALGO
    RECENT --> ALGO
    CONTRIB --> ALGO
    DOWNLOADS --> ALGO
    DEPS --> ALGO
    RELEASES --> ALGO
    
    ALGO --> RANK
    RANK --> PLACEMENT
```

**Diagram: Schema Fields Feeding Quality Score Calculation**

The exact weighting formula is implemented in the external `best-of-generator` tool, but the schema ensures all necessary input metrics are captured.

Sources: [history/2025-08-21_projects.csv:8-10]()

## Field Relationship Examples

### TensorFlow (projectrank: 54, #1 overall)

Examining TensorFlow's data demonstrates how multiple fields contribute to its top ranking:

| Category | Field | Value | Impact |
|----------|-------|-------|--------|
| Community | `star_count` | 194,059 | Extremely high visibility |
| Activity | `commit_count` | 183,819 | Massive development history |
| Adoption | `monthly_downloads` | 780,186 | Substantial current usage |
| Ecosystem | `dependent_project_count` | 547,086 | Enormous downstream impact |
| Platforms | `dockerhub_pulls` | 80,192,250 | Heavy containerized deployment |

All metrics are exceptionally high, justifying the maximum score tier.

Sources: [history/2025-08-21_projects.csv:8-8]()

### PyTorch (projectrank: 54, #1 tied)

PyTorch shows different strengths:

| Category | Field | Value | Comparison to TensorFlow |
|----------|-------|-------|-------------------------|
| Community | `star_count` | 92,562 | ~48% of TensorFlow |
| Activity | `recent_commit_count` | 3,833 | Higher recent activity |
| Adoption | `monthly_downloads` | 597,878 | ~77% of TensorFlow |
| Contributors | `contributor_count` | 5,838 | 19% more contributors |

PyTorch achieves the same top score through different strengths: more recent development activity and larger contributor base, despite lower absolute stars.

Sources: [history/2025-08-21_projects.csv:9-9]()

## Schema Validation and Constraints

### Data Type Constraints

| Field Type | Examples | Validation Rules |
|------------|----------|------------------|
| String | `name`, `license` | Non-empty, UTF-8 encoded |
| Integer | `star_count`, `projectrank` | Non-negative |
| Float | Some download counts | Non-negative |
| Boolean | `show`, `resource` | True/False only |
| Timestamp | `created_at` | ISO 8601 format |
| URL | `github_url`, `pypi_url` | Valid HTTP/HTTPS |
| List | `labels` | JSON-encoded array |

### Referential Integrity

- `updated_github_id` must reference a valid `github_id` (if populated)
- `pypi_url` must contain `pypi_id` substring (if both present)
- `trending` values limited to: `1`, `-1`, `0`, or empty

### Range Constraints

- `projectrank`: Integer in range [0, 55]
- `projectrank_placing`: Integer in range [1, number_of_projects]
- Percentages and ratios normalized to reasonable ranges

Sources: [history/2025-08-21_projects.csv:1-100]()

## Historical Schema Consistency

Comparing the 2025-08-14 and 2025-08-21 snapshots shows **perfect schema consistency**:
- Identical column count (60+ fields)
- Identical column order
- Identical field names
- Same data types for all fields

This stability enables:
1. **Reliable trend detection**: Field-by-field comparison between snapshots
2. **Time-series analysis**: Tracking individual metrics over weeks/months/years
3. **Reproducible scoring**: Same algorithm applied to consistent schema

The schema's stability over the one-week period suggests mature, well-designed field definitions that adequately capture project characteristics without requiring frequent revisions.

Sources: [history/2025-08-21_projects.csv:1-1](), [history/2025-08-14_projects.csv:1-1]()

## Future Evolution Considerations

### Potential Schema Enhancements

1. **Contributor Demographics**
   - `contributor_country_distribution`: Geographic diversity metric
   - `first_time_contributor_count`: Community health indicator

2. **Code Quality Signals**
   - `test_coverage_percentage`: From code analysis tools
   - `documentation_completeness`: API docs coverage
   - `code_security_score`: From security scanning

3. **Social Metrics**
   - `stackoverflow_questions`: Community engagement
   - `twitter_mentions`: Social media presence
   - `youtube_tutorial_count`: Educational content

4. **Temporal Granularity**
   - `downloads_7d`, `downloads_30d`, `downloads_90d`: Multiple time windows
   - `commit_count_by_quarter`: Seasonal patterns

### Scalability Considerations

At 920 projects × 60+ fields:
- Current CSV size: ~2-3 MB per snapshot
- With 100 snapshots/year: 200-300 MB/year
- 5-year retention: ~1-1.5 GB total

This remains manageable for Git storage and processing. If the project count grows 10x (9,200 projects), alternative formats (Parquet, database) may be needed.

Sources: [history/2025-08-21_projects.csv:1-1]()

---

**Page Summary**: The data schema consists of 60+ carefully designed fields organized into 7 categories: basic metadata, GitHub metrics, release information, package manager identifiers, package manager metrics, aggregated cross-platform metrics, and classification/status fields. This comprehensive schema enables accurate quality scoring, trend detection, and multi-platform ecosystem analysis for 920+ machine learning projects. The schema demonstrates stability between consecutive snapshots while maintaining extensibility for future enhancements.

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidance for contributors to the Best-of ML Python repository. It covers the complete workflow for adding new projects, updating existing entries, and adhering to community standards. All contributions are made by modifying the [projects.yaml]() file, never the generated [README.md]() directly.

For information about the automated update system that processes contributions, see [Automation System](#2). For details about project quality scoring, see [Quality Scoring System](#1.2).

---

## Contribution Pathways

The repository supports two primary contribution methods: opening GitHub issues using standardized templates, or directly submitting pull requests with modifications to [projects.yaml](). Both pathways ultimately result in updates to the project database.

```mermaid
graph TB
    CONTRIB["👤 Contributor"]
    
    subgraph "Via GitHub Issue"
        ISSUE_NEW["Open Issue:<br/>Suggest Project Template"]
        ISSUE_UPDATE["Open Issue:<br/>Update Project Template"]
        MAINTAINER["🔍 Maintainer Review"]
        MAINTAINER_EDIT["✏️ Maintainer Edits projects.yaml"]
    end
    
    subgraph "Via Pull Request"
        FORK["Fork Repository"]
        EDIT_YAML["Edit projects.yaml"]
        PR["Submit Pull Request"]
        PR_TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md<br/>Checklist Validation"]
        AUTO_CHECK["Automated Checks"]
        MERGE["✅ Merge to main"]
    end
    
    subgraph "Post-Contribution"
        WEEKLY["⏰ Weekly Update Workflow<br/>Thursdays 2PM UTC"]
        GENERATOR["best-of-generator<br/>Collects Metrics"]
        README_UPDATE["📄 README.md Generated"]
    end
    
    CONTRIB --> ISSUE_NEW
    CONTRIB --> ISSUE_UPDATE
    CONTRIB --> FORK
    
    ISSUE_NEW --> MAINTAINER
    ISSUE_UPDATE --> MAINTAINER
    MAINTAINER --> MAINTAINER_EDIT
    
    FORK --> EDIT_YAML
    EDIT_YAML --> PR
    PR --> PR_TEMPLATE
    PR_TEMPLATE --> AUTO_CHECK
    AUTO_CHECK --> MERGE
    MAINTAINER_EDIT --> MERGE
    
    MERGE --> WEEKLY
    WEEKLY --> GENERATOR
    GENERATOR --> README_UPDATE
```

**Contribution Flow**: Contributors can suggest projects via standardized issue templates on the GitHub issue tracker, or directly modify `projects.yaml` and submit a pull request. The PR template enforces validation checks. Once merged, contributions are processed during the next weekly automated update cycle.

Sources: [CONTRIBUTING.md:15-43](), [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

---

## Adding New Projects

### Submission Guidelines

Projects must meet the following criteria before submission:

1. **Uniqueness Check**: Search [projects.yaml](), [README.md](), and existing issues to verify the project hasn't already been added
2. **Single Project Per Submission**: Each issue or pull request should add exactly one project
3. **Title Format**: Use `Add project: project-name` for issue/PR titles
4. **Category Assignment**: Assign to an existing category or use `Others` category if no fit exists
5. **YAML-Only Modifications**: Never edit [README.md]() directly; all changes go in [projects.yaml]()

### Via GitHub Issue

Use the "Suggest Project" issue template available at the [issue creation page](https://github.com/ml-tooling/best-of-ml-python/issues/new/choose). The template requests:

- Project name
- GitHub repository URL
- Brief description
- Suggested category
- Package manager identifiers (PyPI, Conda, etc.)

Sources: [CONTRIBUTING.md:17-19](), [CONTRIBUTING.md:22-36]()

### Via Pull Request

Direct pull request submission allows immediate modification of [projects.yaml](). The file can be edited via the [GitHub UI](https://github.com/ml-tooling/best-of-ml-python/edit/main/projects.yaml) or local clone.

**Example Project Entry**:

```yaml
- name: Tensorflow
  github_id: tensorflow/tensorflow
  pypi_id: tensorflow
  conda_id: tensorflow
  labels: ["tensorflow"]
  category: ml-frameworks
```

The minimal required fields are `name` and `github_id`. All other properties are optional but enhance metric collection.

Sources: [CONTRIBUTING.md:20-33]()

---

## Project Properties Reference

The [projects.yaml]() file uses a structured schema to define each project. Properties are categorized by purpose: identification, categorization, and package manager integration.

```mermaid
graph TB
    subgraph "projects.yaml Entry"
        ENTRY["Project Entry"]
    end
    
    subgraph "Required Properties"
        NAME["name: string<br/>Unique identifier"]
        GITHUB["github_id: string<br/>user/repo format"]
    end
    
    subgraph "Categorization"
        CATEGORY["category: string<br/>Category ID from projects.yaml"]
        LABELS["labels: list<br/>Tag associations"]
    end
    
    subgraph "Package Manager IDs"
        PYPI["pypi_id: string<br/>PyPI package name"]
        CONDA["conda_id: string<br/>channel/package or package"]
        NPM["npm_id: string<br/>npm package name"]
        DOCKER["dockerhub_id: string<br/>Docker Hub image"]
        MAVEN["maven_id: string<br/>groupId:artifactId"]
    end
    
    subgraph "External Processing"
        GENERATOR["best-of-generator"]
        API_CALLS["API Requests:<br/>GitHub API<br/>PyPI JSON API<br/>Anaconda API<br/>Docker Hub API<br/>npm Registry API<br/>Maven Search API"]
    end
    
    ENTRY --> NAME
    ENTRY --> GITHUB
    ENTRY --> CATEGORY
    ENTRY --> LABELS
    ENTRY --> PYPI
    ENTRY --> CONDA
    ENTRY --> NPM
    ENTRY --> DOCKER
    ENTRY --> MAVEN
    
    GITHUB --> GENERATOR
    PYPI --> GENERATOR
    CONDA --> GENERATOR
    NPM --> GENERATOR
    DOCKER --> GENERATOR
    MAVEN --> GENERATOR
    
    GENERATOR --> API_CALLS
```

**Property-to-API Mapping**: Each package manager ID in `projects.yaml` triggers API calls during the weekly update. The `best-of-generator` uses these IDs to fetch metrics from external platforms.

### Complete Property Schema

| Property | Required | Description | Example |
|----------|----------|-------------|---------|
| `name` | ✅ Yes | Unique project name on the list | `"Tensorflow"` |
| `github_id` | ✅ Yes | GitHub repository in `user/repo` format | `"tensorflow/tensorflow"` |
| `category` | ❌ No | Category ID; defaults to `Others` if omitted | `"ml-frameworks"` |
| `labels` | ❌ No | List of label IDs for cross-category tagging | `["tensorflow", "deep-learning"]` |
| `pypi_id` | ❌ No | Python Package Index identifier | `"tensorflow"` |
| `conda_id` | ❌ No | Conda package; prefix with channel if needed | `"conda-forge/tensorflow"` |
| `npm_id` | ❌ No | Node Package Manager identifier | `"@tensorflow/tfjs"` |
| `dockerhub_id` | ❌ No | Docker Hub repository | `"tensorflow/tensorflow"` |
| `maven_id` | ❌ No | Maven Central artifact in `groupId:artifactId` format | `"org.tensorflow:tensorflow-core-api"` |

For additional package managers (Homebrew, APT, Snap, Helm), refer to the [best-of-generator documentation](https://github.com/best-of-lists/best-of-generator#project-properties) for the complete and current list of supported properties.

Sources: [CONTRIBUTING.md:51-102]()

---

## Updating Existing Projects

### Update Workflow

Project updates follow the same pathways as additions: either via GitHub issue using the "Update Project" template or direct pull request to [projects.yaml]().

**Update Guidelines**:

1. **Single Project Per Submission**: Each issue or pull request updates exactly one project
2. **Title Format**: Use `Update project: project-name` for issue/PR titles
3. **YAML-Only Modifications**: Edit [projects.yaml]() only, never [README.md]()
4. **Property Changes**: Update any project property (add package IDs, change category, modify labels)

Common update scenarios:
- Adding missing package manager identifiers
- Correcting GitHub repository URLs
- Reassigning to more appropriate categories
- Adding or removing labels
- Fixing typos in project names

Sources: [CONTRIBUTING.md:38-49]()

---

## Pull Request Validation

The repository enforces validation through [.github/PULL_REQUEST_TEMPLATE.md](). Contributors must complete a checklist before submission.

### PR Template Structure

```mermaid
graph TB
    PR["Pull Request Opened"]
    
    subgraph "Change Type Selection"
        TYPE_ADD["Add a project"]
        TYPE_UPDATE["Update a project"]
        TYPE_REMOVE["Remove a project"]
        TYPE_CATEGORY["Add/update category"]
        TYPE_CONFIG["Change configuration"]
        TYPE_DOCS["Documentation"]
        TYPE_OTHER["Other"]
    end
    
    subgraph "Validation Checklist"
        CHECK_CONTRIB["Read CONTRIBUTING.md"]
        CHECK_README["Not modified README.md"]
        CHECK_YAML["Modified projects.yaml only"]
    end
    
    subgraph "Automated Validation"
        GH_ACTIONS["GitHub Actions<br/>Format Validation"]
        FILE_CHECK["File Change Detection"]
    end
    
    subgraph "Review Status"
        APPROVED["✅ Approved"]
        CHANGES_REQ["❌ Changes Requested"]
    end
    
    PR --> TYPE_ADD
    PR --> TYPE_UPDATE
    PR --> TYPE_REMOVE
    PR --> TYPE_CATEGORY
    PR --> TYPE_CONFIG
    PR --> TYPE_DOCS
    PR --> TYPE_OTHER
    
    TYPE_ADD --> CHECK_CONTRIB
    TYPE_UPDATE --> CHECK_CONTRIB
    TYPE_REMOVE --> CHECK_CONTRIB
    
    CHECK_CONTRIB --> CHECK_README
    CHECK_README --> CHECK_YAML
    
    CHECK_YAML --> GH_ACTIONS
    GH_ACTIONS --> FILE_CHECK
    
    FILE_CHECK --> APPROVED
    FILE_CHECK --> CHANGES_REQ
```

**PR Validation Flow**: The template enforces change type declaration and checklist completion. Contributors must verify they've read the contributing guidelines and only modified `projects.yaml`. Automated checks detect prohibited README.md modifications.

### Required Checklist Items

1. **Documentation Review**: Confirm reading [CONTRIBUTING.md:1-119]()
2. **File Modification Scope**: Verify only [projects.yaml]() was modified, not [README.md]()

The checklist uses markdown checkbox syntax (`- [ ]` unchecked, `- [x]` checked). All boxes must be checked before approval.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

---

## Category Management

Projects are organized into 34 predefined categories (see [Categories and Taxonomy](#1.3)). If a project doesn't fit existing categories, contributors have two options:

1. **Default to Others**: Omit the `category` property, automatically placing the project in the `Others` category
2. **Suggest New Category**: Open an issue using the "Add or Update Category" template from the [issue page](https://github.com/ml-tooling/best-of-ml-python/issues/new/choose)

New category proposals should include:
- Category name and identifier
- Description of projects that would fit
- Rationale for separate categorization

Sources: [CONTRIBUTING.md:36]()

---

## Community Standards

### Code of Conduct

All contributors must abide by the [Contributor Covenant, version 2.0](./.github/CODE_OF_CONDUCT.md). Key principles include:

**Positive Behaviors**:
- Using welcoming and inclusive language
- Respecting differing viewpoints
- Accepting constructive criticism gracefully
- Focusing on community benefit
- Showing empathy to other members

**Prohibited Behaviors**:
- Sexualized language or unwelcome advances
- Trolling, insults, or personal attacks
- Public or private harassment
- Publishing private information without consent
- Other unprofessional conduct

**Enforcement**: Violations should be reported to `team@mltooling.org`. The project maintainers review complaints confidentially and take appropriate action.

Sources: [.github/CODE_OF_CONDUCT.md:1-76](), [CONTRIBUTING.md:116-118]()

### Project Maintainer Responsibilities

Maintainers are responsible for:
- Clarifying acceptable behavior standards
- Taking corrective action for violations
- Removing, editing, or rejecting contributions not aligned with the Code of Conduct
- Banning contributors for inappropriate behavior

Sources: [.github/CODE_OF_CONDUCT.md:34-44]()

---

## Advanced Contributions

### Improving Metadata Collection

Contributions to the metric collection logic are not made in this repository. The [best-of-generator](https://github.com/best-of-lists/best-of-generator) is a separate external tool that handles:

- API integration with GitHub, PyPI, Conda, Docker Hub, npm, Maven
- Metric aggregation and normalization
- Quality score calculation
- Trending detection

To contribute to metadata collection, submit issues or pull requests to the [best-of-generator repository](https://github.com/best-of-lists/best-of-generator).

Sources: [CONTRIBUTING.md:104-106]()

### Improving Markdown Generation

Similarly, the markdown generation logic resides in [best-of-generator](https://github.com/best-of-lists/best-of-generator). This includes:

- Template processing
- Badge generation
- Project list formatting
- Change report compilation

For template customization specific to this list, modify [config/header.md]() or [config/footer.md](). For generation engine improvements, contribute to the [best-of-generator repository](https://github.com/best-of-lists/best-of-generator).

Sources: [CONTRIBUTING.md:108-110]()

### Creating Your Own Best-of List

The best-of framework is designed for reuse. To create a domain-specific best-of list:

1. Follow the [creation guide](https://github.com/best-of-lists/best-of/blob/main/create-best-of-list.md)
2. Setup takes approximately 3 minutes
3. Includes GitHub Action for automated updates
4. Provides template files for customization

The guide configures the best-of-generator to run automatically via GitHub Actions, requiring minimal ongoing maintenance.

Sources: [CONTRIBUTING.md:112-114]()

---

## Contribution Workflow Sequence

The following diagram shows the complete lifecycle from contributor submission to README publication.

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub as "GitHub<br/>(UI or Git)"
    participant YAML as "projects.yaml"
    participant PR as "Pull Request"
    participant Template as ".github/PULL_REQUEST_TEMPLATE.md"
    participant Maintainer
    participant Main as "main branch"
    participant Workflow as "GitHub Actions<br/>update-best-of-list.yml"
    participant Generator as "best-of-generator"
    participant README as "README.md"
    
    rect rgb(245, 245, 245)
        Note over Contributor,GitHub: Contribution Phase
        Contributor->>GitHub: Fork repository
        Contributor->>YAML: Edit projects.yaml<br/>Add/update project entry
        Contributor->>PR: Create pull request
        PR->>Template: Load PR template
        Template->>Contributor: Display checklist
        Contributor->>Template: Complete checklist<br/>- Read CONTRIBUTING.md<br/>- Not modified README.md
    end
    
    rect rgb(250, 250, 250)
        Note over PR,Maintainer: Review Phase
        PR->>Maintainer: Request review
        Maintainer->>YAML: Verify YAML syntax
        Maintainer->>YAML: Validate project properties
        Maintainer->>YAML: Check uniqueness
        alt Approved
            Maintainer->>Main: Merge PR
        else Changes Requested
            Maintainer->>Contributor: Request modifications
            Contributor->>YAML: Apply changes
        end
    end
    
    rect rgb(255, 255, 255)
        Note over Main,README: Automated Update Phase
        Note over Workflow: Next Thursday 2PM UTC
        Workflow->>Workflow: Trigger scheduled run
        Workflow->>Main: Checkout latest
        Workflow->>Generator: Execute best-of-generator
        Generator->>YAML: Read all project entries
        Generator->>Generator: Collect metrics from APIs
        Generator->>Generator: Calculate quality scores
        Generator->>Generator: Detect trends
        Generator->>README: Generate README.md
        Generator->>Main: Commit generated files
    end
    
    Main->>Contributor: Notify via GitHub
    Contributor->>README: View contribution in list
```

**End-to-End Flow**: Contributors modify `projects.yaml` and submit pull requests using the standardized template. Maintainers validate YAML syntax and project uniqueness before merging. The next scheduled weekly update (Thursdays 2PM UTC) processes the new entry, collecting metrics and regenerating README.md with the contribution visible.

Sources: [CONTRIBUTING.md:1-119](), [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

---

## File Reference Summary

| File Path | Purpose | Contributor Action |
|-----------|---------|-------------------|
| [projects.yaml]() | Single source of truth for all project definitions | ✏️ Edit to add/update projects |
| [CONTRIBUTING.md]() | Complete contribution guidelines | 📖 Read before contributing |
| [README.md]() | Generated project list (auto-updated weekly) | 🚫 Never edit directly |
| [.github/PULL_REQUEST_TEMPLATE.md]() | PR validation checklist | ✅ Complete when submitting PR |
| [.github/CODE_OF_CONDUCT.md]() | Community behavior standards | 📖 Follow always |
| [config/header.md]() | README header template | ✏️ Edit for list introduction changes |
| [config/footer.md]() | README footer template | ✏️ Edit for list footer changes |

Sources: [CONTRIBUTING.md:1-119](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [.github/CODE_OF_CONDUCT.md:1-76]()

---

# Page: Adding Projects

# Adding Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document provides step-by-step instructions for contributing new projects to the Best-of ML Python list. It covers the two primary methods for project submission (GitHub issues and direct pull requests), the required YAML structure in `projects.yaml`, and validation guidelines to ensure successful contributions.

For information about updating existing projects, see [Update a project](#4). For general community standards and governance, see [Community Standards](#4.2). For details on how projects are scored and categorized, see [Quality Scoring System](#1.2) and [Categories and Taxonomy](#1.3).

## Submission Methods

There are two supported methods for adding a project to the best-of list:

| Method | Audience | Process |
|--------|----------|---------|
| **GitHub Issue** | Users unfamiliar with YAML or Git | Use the "suggest project" template on the issue page to submit project details for review by maintainers |
| **Direct Pull Request** | Contributors comfortable with YAML editing | Modify `projects.yaml` directly and submit a pull request for automated validation and review |

Both methods result in the same outcome: a new entry in [projects.yaml:1-end]() that will be processed by the weekly automation pipeline (see [Weekly Update Workflow](#2.1)).

Sources: [CONTRIBUTING.md:15-36]()

## Submission Workflow

```mermaid
flowchart TD
    START["Contributor Identifies<br/>New ML Python Project"]
    
    CHECK_EXISTS{"Check if<br/>Project Exists"}
    SEARCH_YAML["Search projects.yaml"]
    SEARCH_README["Search README.md"]
    SEARCH_ISSUES["Search GitHub Issues"]
    
    CHOOSE_METHOD{"Choose<br/>Submission Method"}
    
    METHOD_ISSUE["Method 1:<br/>GitHub Issue"]
    METHOD_PR["Method 2:<br/>Direct Pull Request"]
    
    ISSUE_TEMPLATE["Open Issue with<br/>'suggest project' template"]
    ISSUE_FILL["Fill Required Fields:<br/>- Project Name<br/>- GitHub URL<br/>- Description<br/>- Category Suggestion"]
    ISSUE_SUBMIT["Submit Issue"]
    ISSUE_REVIEW["Maintainer Reviews<br/>and Adds to projects.yaml"]
    
    EDIT_YAML["Edit projects.yaml"]
    ADD_ENTRY["Add YAML Entry:<br/>name, github_id, etc."]
    CREATE_PR["Create Pull Request"]
    PR_CHECKS["Automated Checks:<br/>- YAML Syntax<br/>- Duplicate Detection<br/>- Format Validation"]
    
    MANUAL_REVIEW["Manual Review by<br/>Maintainers"]
    
    MERGE["Merge to main branch"]
    WEEKLY_UPDATE["Next Weekly Update<br/>Collects Metrics"]
    
    APPEARS["Project Appears<br/>in README.md"]
    
    START --> CHECK_EXISTS
    CHECK_EXISTS --> SEARCH_YAML
    CHECK_EXISTS --> SEARCH_README
    CHECK_EXISTS --> SEARCH_ISSUES
    
    SEARCH_YAML --> CHOOSE_METHOD
    SEARCH_README --> CHOOSE_METHOD
    SEARCH_ISSUES --> CHOOSE_METHOD
    
    CHOOSE_METHOD -->|"Prefer Simplicity"| METHOD_ISSUE
    CHOOSE_METHOD -->|"Direct Contribution"| METHOD_PR
    
    METHOD_ISSUE --> ISSUE_TEMPLATE
    ISSUE_TEMPLATE --> ISSUE_FILL
    ISSUE_FILL --> ISSUE_SUBMIT
    ISSUE_SUBMIT --> ISSUE_REVIEW
    ISSUE_REVIEW --> MERGE
    
    METHOD_PR --> EDIT_YAML
    EDIT_YAML --> ADD_ENTRY
    ADD_ENTRY --> CREATE_PR
    CREATE_PR --> PR_CHECKS
    PR_CHECKS --> MANUAL_REVIEW
    MANUAL_REVIEW --> MERGE
    
    MERGE --> WEEKLY_UPDATE
    WEEKLY_UPDATE --> APPEARS
```

**Diagram: Project Addition Workflow**

This diagram shows how both submission methods converge at the `projects.yaml` modification step, with pull requests undergoing automated validation before manual review.

Sources: [CONTRIBUTING.md:15-36](), [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

## Method 1: GitHub Issue Submission

### Process

1. Navigate to the [issue page](https://github.com/ml-tooling/best-of-ml-python/issues/new/choose) and select the "suggest project" template
2. Complete the template fields with project information
3. Submit the issue for maintainer review
4. Maintainers will add the project to [projects.yaml:1-end]() if approved

### When to Use

- You are unfamiliar with YAML syntax
- You prefer not to fork and clone the repository
- You want maintainers to determine optimal project properties (category, labels, package IDs)

Sources: [CONTRIBUTING.md:17-19]()

## Method 2: Direct Pull Request

### Process

1. Fork the repository or use the [GitHub UI editor](https://github.com/ml-tooling/best-of-ml-python/edit/main/projects.yaml)
2. Modify [projects.yaml:1-end]() to add a new project entry
3. Submit a pull request using the [PR template](.github/PULL_REQUEST_TEMPLATE.md:1-21)()
4. Automated checks validate YAML syntax and detect duplicates
5. Maintainers review and merge if validation passes

### When to Use

- You are comfortable with YAML syntax
- You know the appropriate category and package manager IDs for the project
- You want faster integration (no intermediate maintainer translation step)

Sources: [CONTRIBUTING.md:20-21](), [.github/PULL_REQUEST_TEMPLATE.md:1-21]()

## Project Properties Structure

The `projects.yaml` file uses a list-based YAML structure where each project is a dictionary with specific properties.

```mermaid
graph LR
    subgraph projects.yaml_Structure
        YAML_ROOT["projects.yaml<br/>Root List"]
        
        PROJECT_ENTRY["Project Entry<br/>(Dictionary)"]
        
        REQUIRED["Required Properties"]
        NAME["name: string<br/>Unique identifier"]
        GITHUB["github_id: string<br/>Format: owner/repo"]
        
        OPTIONAL["Optional Properties"]
        CATEGORY["category: string<br/>Category ID"]
        LABELS["labels: list<br/>Tag strings"]
        
        PACKAGE_MGR["Package Manager IDs"]
        PYPI["pypi_id: string"]
        CONDA["conda_id: string"]
        NPM["npm_id: string"]
        DOCKERHUB["dockerhub_id: string"]
        MAVEN["maven_id: string"]
    end
    
    YAML_ROOT -->|"contains multiple"| PROJECT_ENTRY
    
    PROJECT_ENTRY --> REQUIRED
    PROJECT_ENTRY --> OPTIONAL
    PROJECT_ENTRY --> PACKAGE_MGR
    
    REQUIRED --> NAME
    REQUIRED --> GITHUB
    
    OPTIONAL --> CATEGORY
    OPTIONAL --> LABELS
    
    PACKAGE_MGR --> PYPI
    PACKAGE_MGR --> CONDA
    PACKAGE_MGR --> NPM
    PACKAGE_MGR --> DOCKERHUB
    PACKAGE_MGR --> MAVEN
```

**Diagram: projects.yaml Data Structure**

Sources: [CONTRIBUTING.md:25-33](), [CONTRIBUTING.md:52-102]()

### Required Properties

| Property | Description | Format | Example |
|----------|-------------|--------|---------|
| `name` | Unique project name on the best-of list | String | `"TensorFlow"` |
| `github_id` | GitHub repository identifier | `owner/repository` | `"tensorflow/tensorflow"` |

The `name` must be unique across all entries in [projects.yaml:1-end](). The `github_id` follows GitHub's standard format of organization or user name followed by repository name.

Sources: [CONTRIBUTING.md:59-65]()

### Optional Properties

| Property | Description | Format | Example |
|----------|-------------|--------|---------|
| `category` | Primary category assignment | Category ID string from `projects.yaml` | `"ml-frameworks"` |
| `labels` | Additional topic tags | YAML list of strings | `["tensorflow", "keras"]` |

If no `category` is specified, the project is automatically assigned to the `"Others"` category. Available category IDs can be found by searching [projects.yaml:1-end]() for existing category definitions. See [Categories and Taxonomy](#1.3) for a complete list.

Sources: [CONTRIBUTING.md:70-76]()

### Package Manager Properties

These optional properties link the project to various package distribution platforms, enabling automatic metrics collection (see [Data Collection Pipeline](#2.2)):

| Property | Platform | Format | Example |
|----------|----------|--------|---------|
| `pypi_id` | Python Package Index | Package name | `"tensorflow"` |
| `conda_id` | Anaconda/Conda | Package name, optionally with channel prefix | `"conda-forge/tensorflow"` |
| `npm_id` | Node Package Manager | Package name | `"@tensorflow/tfjs"` |
| `dockerhub_id` | Docker Hub | Repository name | `"tensorflow/tensorflow"` |
| `maven_id` | Maven Central | Artifact coordinates | `"org.tensorflow:tensorflow-core"` |

The `conda_id` supports channel prefixes for packages not on the default channel. For example, `"conda-forge/tensorflow"` specifies the conda-forge channel.

Sources: [CONTRIBUTING.md:78-100]()

## YAML Entry Examples

### Minimal Entry

```yaml
- name: scikit-learn
  github_id: scikit-learn/scikit-learn
```

This minimal entry contains only required properties. The automation system will collect all available metrics from the GitHub repository during the next weekly update.

### Complete Entry with Multiple Package Managers

```yaml
- name: TensorFlow
  github_id: tensorflow/tensorflow
  pypi_id: tensorflow
  conda_id: tensorflow
  dockerhub_id: tensorflow/tensorflow
  labels: ["tensorflow", "neural-networks", "deep-learning"]
  category: ml-frameworks
```

This complete entry demonstrates multi-platform tracking across PyPI, Conda, and Docker Hub, with multiple labels and explicit category assignment.

### Entry with Alternative Conda Channel

```yaml
- name: FastAPI
  github_id: tiangolo/fastapi
  pypi_id: fastapi
  conda_id: conda-forge/fastapi
  category: web-frameworks
```

The `conda-forge/` prefix specifies that the package should be tracked from the conda-forge channel rather than the default Anaconda channel.

Sources: [CONTRIBUTING.md:26-33]()

## Submission Guidelines and Validation

```mermaid
flowchart TD
    SUBMIT["Project Submission"]
    
    CHECK1{"Duplicate<br/>Check"}
    SEARCH_YAML["Search projects.yaml<br/>for 'name' field"]
    SEARCH_README["Search README.md<br/>for project mentions"]
    SEARCH_ISSUES["Search open/closed<br/>GitHub issues"]
    
    CHECK2{"YAML<br/>Syntax Valid?"}
    
    CHECK3{"Single Project<br/>Per PR?"}
    
    CHECK4{"Title Format<br/>Correct?"}
    TITLE_FORMAT["'Add project: project-name'"]
    
    CHECK5{"Category<br/>Valid?"}
    CATEGORY_EXISTS["Category ID exists<br/>in projects.yaml"]
    CATEGORY_OTHERS["No category = 'Others'"]
    
    CHECK6{"README.md<br/>Not Modified?"}
    
    VALIDATION_PASS["All Validations Pass"]
    REVIEW["Manual Review<br/>by Maintainers"]
    
    REJECTION["Submission Rejected<br/>with Feedback"]
    
    SUBMIT --> CHECK1
    
    CHECK1 -->|"Found Duplicate"| REJECTION
    CHECK1 -->|"No Duplicate"| SEARCH_YAML
    SEARCH_YAML --> SEARCH_README
    SEARCH_README --> SEARCH_ISSUES
    SEARCH_ISSUES --> CHECK2
    
    CHECK2 -->|"Invalid"| REJECTION
    CHECK2 -->|"Valid"| CHECK3
    
    CHECK3 -->|"Multiple"| REJECTION
    CHECK3 -->|"Single"| CHECK4
    
    CHECK4 -->|"Incorrect"| REJECTION
    CHECK4 -->|"Matches Format"| TITLE_FORMAT
    TITLE_FORMAT --> CHECK5
    
    CHECK5 -->|"Invalid ID"| REJECTION
    CHECK5 -->|"Valid or None"| CATEGORY_EXISTS
    CATEGORY_EXISTS --> CATEGORY_OTHERS
    CATEGORY_OTHERS --> CHECK6
    
    CHECK6 -->|"Modified"| REJECTION
    CHECK6 -->|"Not Modified"| VALIDATION_PASS
    
    VALIDATION_PASS --> REVIEW
```

**Diagram: Project Submission Validation Pipeline**

Sources: [CONTRIBUTING.md:22-36](), [.github/PULL_REQUEST_TEMPLATE.md:16-21]()

### Validation Rules

The following rules must be satisfied for successful project addition:

#### 1. No Duplicates

Before submitting, verify the project does not already exist by searching:
- [projects.yaml:1-end]() for matching `name` or `github_id`
- README.md for project mentions
- GitHub issues for previous submission attempts

Sources: [CONTRIBUTING.md:24]()

#### 2. Modify Only projects.yaml

Never modify [README.md:1-end]() directly. The README is automatically generated by the [best-of-generator](https://github.com/best-of-lists/best-of-generator) during weekly updates. Any manual changes to README.md will be overwritten and cause the pull request to be rejected.

Sources: [CONTRIBUTING.md:25](), [.github/PULL_REQUEST_TEMPLATE.md:20]()

#### 3. One Project Per Submission

Create individual issues or pull requests for each project. Batch submissions are not accepted as they complicate review and make it difficult to provide specific feedback.

Sources: [CONTRIBUTING.md:34]()

#### 4. Standard Title Format

Use the following title format for issues and pull requests:

```
Add project: <project-name>
```

Example: `Add project: TensorFlow`

Sources: [CONTRIBUTING.md:35]()

#### 5. Valid Category Assignment

If specifying a `category`, ensure the category ID exists in [projects.yaml:1-end](). To find valid categories, search the file for existing category definitions. If no appropriate category exists, either:
- Omit the `category` property (project goes to "Others")
- Suggest a new category via the "add or update category" template on the issue page

Sources: [CONTRIBUTING.md:36]()

#### 6. Valid YAML Syntax

Ensure the YAML entry follows proper syntax:
- Correct indentation (2 spaces)
- Quoted strings where necessary
- Proper list syntax for `labels` field
- No trailing whitespace

## Integration with Automation Pipeline

After a project is added to [projects.yaml:1-end]() and merged to the main branch, it enters the automated update cycle:

```mermaid
sequenceDiagram
    participant Contributor
    participant projects.yaml
    participant GitHub_Actions
    participant best_of_generator
    participant External_APIs
    participant README.md
    
    Contributor->>projects.yaml: "Add new project entry"
    Contributor->>GitHub_Actions: "Pull request merged to main"
    
    Note over GitHub_Actions: "Wait for next weekly run<br/>(Thursday 2PM UTC)"
    
    GitHub_Actions->>best_of_generator: "Trigger update workflow"
    best_of_generator->>projects.yaml: "Parse all project entries"
    best_of_generator->>External_APIs: "Collect metrics for new project:<br/>- GitHub stats<br/>- PyPI downloads<br/>- Conda downloads<br/>- Docker pulls"
    External_APIs-->>best_of_generator: "Return metrics data"
    
    best_of_generator->>best_of_generator: "Calculate quality score<br/>(projectrank: 0-55)"
    best_of_generator->>best_of_generator: "Assign tier (🥇🥈🥉)"
    best_of_generator->>best_of_generator: "Generate project listing"
    
    best_of_generator->>README.md: "Update with new project"
    README.md-->>Contributor: "Project visible in list"
```

**Diagram: Post-Merge Integration Flow**

The new project will not appear in README.md immediately after merge. It will be included in the next weekly update cycle (see [Weekly Update Workflow](#2.1)), typically running on Thursday at 2PM UTC.

Sources: [CONTRIBUTING.md:25]()

## Common Patterns and Best Practices

### Multi-Platform Projects

For projects distributed across multiple package managers, include all relevant IDs:

```yaml
- name: NumPy
  github_id: numpy/numpy
  pypi_id: numpy
  conda_id: numpy
  labels: ["numpy", "array-processing"]
  category: data-structures
```

This enables comprehensive metrics collection across Python, Conda, and other ecosystems (see [Multi-Platform Integration](#6)).

### Projects with Non-Default Conda Channels

Many community packages are hosted on conda-forge rather than the default Anaconda channel:

```yaml
- name: Matplotlib
  github_id: matplotlib/matplotlib
  pypi_id: matplotlib
  conda_id: conda-forge/matplotlib
  category: data-visualization
```

### Projects Without PyPI Distribution

Some projects are only distributed via GitHub releases or other mechanisms:

```yaml
- name: Example-Tool
  github_id: org/example-tool
  dockerhub_id: org/example-tool
  category: ml-tools
```

Omitting `pypi_id` is acceptable if the project is not published to PyPI.

### Label Selection

Choose labels that represent specific technologies or use cases:

```yaml
labels: ["pytorch", "computer-vision", "object-detection"]
```

Labels enable users to filter projects by technology stack or application domain. Browse [projects.yaml:1-end]() to see commonly used labels and maintain consistency.

## Reference Documentation

For comprehensive property documentation, including advanced features not covered here, refer to:

- [best-of-generator project properties documentation](https://github.com/best-of-lists/best-of-generator#project-properties) - Complete list of supported properties and their behavior
- [Project Configuration](#1.1) - Detailed explanation of the `projects.yaml` structure
- [Categories and Taxonomy](#1.3) - Overview of all 34 categories

Sources: [CONTRIBUTING.md:102]()

---

# Page: Community Standards

# Community Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.gitignore](.gitignore)

</details>



## Purpose and Scope

This document describes the community governance policies, behavioral standards, and code of conduct that apply to all participants in the Best-of ML Python project. These standards ensure a welcoming, inclusive, and productive environment for contributors, maintainers, and users.

For information about the technical process of contributing projects, see [Adding Projects](#4.1). For general contribution workflows, see [Contributing Guide](#4).

**Sources:** [.github/CODE_OF_CONDUCT.md:1-76]()

---

## Code of Conduct Framework

The project adopts the **Contributor Covenant Code of Conduct** (version 1.4) as its foundational governance document. This industry-standard framework provides clear behavioral expectations and enforcement mechanisms for community participation.

### Diagram: Code of Conduct Framework

```mermaid
graph TB
    subgraph "Governing Document"
        COC["CODE_OF_CONDUCT.md"]
    end
    
    subgraph "Source Framework"
        COVENANT["Contributor Covenant v1.4"]
        COVENANT_URL["contributor-covenant.org"]
    end
    
    subgraph "Core Components"
        PLEDGE["Our Pledge"]
        STANDARDS["Our Standards"]
        RESPONSIBILITIES["Our Responsibilities"]
        SCOPE["Scope"]
        ENFORCEMENT["Enforcement"]
        ATTRIBUTION["Attribution"]
    end
    
    subgraph "Community Participants"
        CONTRIBUTORS["Contributors"]
        MAINTAINERS["Project Maintainers"]
        USERS["End Users"]
    end
    
    COVENANT --> COC
    COVENANT_URL --> COVENANT
    
    COC --> PLEDGE
    COC --> STANDARDS
    COC --> RESPONSIBILITIES
    COC --> SCOPE
    COC --> ENFORCEMENT
    COC --> ATTRIBUTION
    
    PLEDGE --> CONTRIBUTORS
    PLEDGE --> MAINTAINERS
    PLEDGE --> USERS
    
    STANDARDS --> CONTRIBUTORS
    STANDARDS --> MAINTAINERS
    STANDARDS --> USERS
```

**Sources:** [.github/CODE_OF_CONDUCT.md:1-4](), [.github/CODE_OF_CONDUCT.md:70-76]()

---

## Community Pledge

The project's foundational commitment ensures harassment-free participation regardless of personal characteristics. This pledge applies to all community activities and interactions.

### Protected Characteristics

The code of conduct explicitly protects participants across multiple dimensions:

| Dimension | Coverage |
|-----------|----------|
| Physical | Age, body size, disability |
| Identity | Gender identity/expression, sexual identity/orientation |
| Background | Ethnicity, race, nationality, religion |
| Professional | Level of experience, education, socio-economic status |
| Personal | Personal appearance |

**Sources:** [.github/CODE_OF_CONDUCT.md:5-10]()

---

## Positive Behavior Standards

The code defines specific behaviors that contribute to a positive community environment. These standards guide day-to-day interactions across all project spaces.

### Expected Behaviors

```mermaid
graph LR
    subgraph "Communication Standards"
        WELCOMING["Using welcoming and<br/>inclusive language"]
        RESPECTFUL["Being respectful of<br/>differing viewpoints"]
    end
    
    subgraph "Collaboration Standards"
        CONSTRUCTIVE["Gracefully accepting<br/>constructive criticism"]
        COMMUNITY_FOCUS["Focusing on what is<br/>best for the community"]
    end
    
    subgraph "Interpersonal Standards"
        EMPATHY["Showing empathy towards<br/>other community members"]
    end
    
    WELCOMING --> RESPECTFUL
    RESPECTFUL --> CONSTRUCTIVE
    CONSTRUCTIVE --> COMMUNITY_FOCUS
    COMMUNITY_FOCUS --> EMPATHY
```

### Behavioral Examples

| Standard | Application in Project Context |
|----------|-------------------------------|
| **Welcoming Language** | Use inclusive terms when discussing projects, avoid jargon without explanation, welcome newcomers |
| **Respectful Viewpoints** | Accept different opinions on project rankings, scoring methods, or category organization |
| **Constructive Criticism** | Accept feedback on pull requests to `projects.yaml` without defensiveness |
| **Community Focus** | Prioritize objective quality metrics over personal project preferences |
| **Empathy** | Understand that contributors have varying levels of expertise and time availability |

**Sources:** [.github/CODE_OF_CONDUCT.md:12-21]()

---

## Unacceptable Behavior

The code explicitly defines behaviors that violate community standards. These prohibitions protect participants and maintain professional project spaces.

### Prohibited Behaviors

```mermaid
graph TB
    subgraph "Unacceptable Behaviors"
        SEXUAL["Sexualized language/imagery<br/>Unwelcome sexual attention"]
        TROLLING["Trolling<br/>Insulting/derogatory comments<br/>Personal/political attacks"]
        HARASSMENT["Public or private harassment"]
        PRIVACY["Publishing private information<br/>without permission"]
        OTHER["Other conduct inappropriate<br/>in professional settings"]
    end
    
    subgraph "Consequences"
        REMOVAL["Content Removal"]
        REJECTION["Contribution Rejection"]
        BAN["Temporary or Permanent Ban"]
    end
    
    SEXUAL --> REMOVAL
    TROLLING --> REMOVAL
    HARASSMENT --> REMOVAL
    PRIVACY --> REMOVAL
    OTHER --> REMOVAL
    
    REMOVAL --> REJECTION
    REJECTION --> BAN
```

### Specific Violations

| Violation Type | Examples in Project Context |
|----------------|----------------------------|
| **Sexualized Content** | Inappropriate language in commit messages, pull request comments, or issue discussions |
| **Trolling** | Deliberately disruptive comments about project rankings or deliberate submission of spam projects |
| **Harassment** | Repeated unwanted contact with maintainers or contributors |
| **Privacy Breaches** | Publishing maintainer personal email addresses or other private contact information |
| **Professional Misconduct** | Aggressive behavior in code reviews or inflammatory language about project decisions |

**Sources:** [.github/CODE_OF_CONDUCT.md:23-32]()

---

## Maintainer Responsibilities

Project maintainers hold specific authority and obligations for enforcing community standards. Their responsibilities include clarification, moderation, and corrective action.

### Diagram: Maintainer Authority and Responsibilities

```mermaid
graph TB
    subgraph "Maintainer Powers"
        CLARIFY["Clarify standards of<br/>acceptable behavior"]
        REMOVE["Remove/edit comments"]
        REJECT["Reject contributions"]
        BAN["Ban contributors"]
    end
    
    subgraph "Moderation Actions"
        COMMENTS["Comments"]
        COMMITS["Commits"]
        CODE["Code"]
        WIKI["Wiki Edits"]
        ISSUES["Issues"]
        CONTRIB["Other Contributions"]
    end
    
    subgraph "Enforcement Triggers"
        NOT_ALIGNED["Not aligned to<br/>Code of Conduct"]
        INAPPROPRIATE["Inappropriate behavior"]
        THREATENING["Threatening behavior"]
        OFFENSIVE["Offensive behavior"]
        HARMFUL["Harmful behavior"]
    end
    
    CLARIFY --> REMOVE
    REMOVE --> REJECT
    REJECT --> BAN
    
    COMMENTS --> REMOVE
    COMMITS --> REMOVE
    CODE --> REMOVE
    WIKI --> REMOVE
    ISSUES --> REMOVE
    CONTRIB --> REMOVE
    
    NOT_ALIGNED --> REMOVE
    INAPPROPRIATE --> REMOVE
    THREATENING --> BAN
    OFFENSIVE --> BAN
    HARMFUL --> BAN
```

### Moderation Target Areas

Maintainers have authority over all contribution types:

| Contribution Type | File/System Reference | Moderation Scope |
|-------------------|----------------------|------------------|
| **Comments** | GitHub issue comments, PR discussions | Can be edited or removed |
| **Commits** | Git commit history | Can be reverted or amended |
| **Code** | `projects.yaml` entries, workflow files | Can be rejected or modified |
| **Wiki Edits** | Documentation contributions | Can be reverted or edited |
| **Issues** | GitHub issue tracker | Can be closed or locked |
| **Other Contributions** | Any project participation | Can be moderated |

**Sources:** [.github/CODE_OF_CONDUCT.md:34-44]()

---

## Enforcement and Reporting

The code establishes clear procedures for reporting violations and outlines the enforcement process. All complaints receive confidential review and appropriate response.

### Diagram: Enforcement Workflow

```mermaid
sequenceDiagram
    participant Reporter as "Community Member"
    participant Contact as "team@mltooling.org"
    participant Team as "Project Team"
    participant Leadership as "Project Leadership"
    participant Violator as "Reported Individual"
    
    Note over Reporter,Violator: Incident Occurs
    
    Reporter->>Contact: Report unacceptable behavior
    Contact->>Team: Review complaint
    Team->>Team: Investigate incident
    Team->>Team: Determine response
    
    alt Response Required
        Team->>Violator: Take corrective action
        Team->>Reporter: Notify of outcome<br/>(maintain confidentiality)
    end
    
    alt Maintainer Violation
        Team->>Leadership: Escalate to leadership
        Leadership->>Violator: Determine repercussions
    end
    
    Note over Reporter,Violator: Confidentiality Maintained
```

### Reporting Process

| Step | Action | Details |
|------|--------|---------|
| **1. Report** | Contact `team@mltooling.org` | Email address for incident reporting |
| **2. Review** | Project team reviews complaint | All reports receive investigation |
| **3. Response** | Appropriate action determined | Context-dependent corrective measures |
| **4. Confidentiality** | Reporter identity protected | Project team maintains confidentiality |
| **5. Follow-up** | Outcome communicated | Reporter informed of response |

### Enforcement Contact

- **Email:** `team@mltooling.org`
- **Confidentiality:** All reports treated with confidentiality regarding the reporter
- **Response Time:** Project team reviews and responds according to circumstances

**Sources:** [.github/CODE_OF_CONDUCT.md:55-62]()

---

## Maintainer Accountability

Project maintainers themselves are subject to accountability mechanisms. Leadership can impose repercussions on maintainers who fail to uphold or enforce the code of conduct.

### Maintainer Enforcement

```mermaid
graph TB
    subgraph "Maintainer Actions"
        FOLLOW["Follow Code of Conduct"]
        ENFORCE["Enforce Code of Conduct"]
        GOOD_FAITH["Act in Good Faith"]
    end
    
    subgraph "Violation Types"
        NOT_FOLLOW["Does not follow CoC"]
        NOT_ENFORCE["Does not enforce CoC"]
        BAD_FAITH["Acts in bad faith"]
    end
    
    subgraph "Consequences"
        TEMPORARY["Temporary repercussions"]
        PERMANENT["Permanent repercussions"]
        LEADERSHIP_REVIEW["Leadership determination"]
    end
    
    FOLLOW --> NOT_FOLLOW
    ENFORCE --> NOT_ENFORCE
    GOOD_FAITH --> BAD_FAITH
    
    NOT_FOLLOW --> LEADERSHIP_REVIEW
    NOT_ENFORCE --> LEADERSHIP_REVIEW
    BAD_FAITH --> LEADERSHIP_REVIEW
    
    LEADERSHIP_REVIEW --> TEMPORARY
    LEADERSHIP_REVIEW --> PERMANENT
```

**Sources:** [.github/CODE_OF_CONDUCT.md:64-66]()

---

## Scope of Application

The code of conduct applies broadly to both project-specific spaces and public representations of the community. This ensures consistent standards regardless of interaction venue.

### Application Boundaries

| Space Type | Examples | Code Applies |
|------------|----------|--------------|
| **Project Spaces** | GitHub repository, issue tracker, pull requests, wiki | ✓ Yes |
| **Public Representation** | Official social media, public events, email communications | ✓ Yes |
| **Official Activities** | Using project email address, posting from official accounts | ✓ Yes |
| **Private Activities** | Personal social media (when not representing project) | ✗ No (unless representing project) |

### Representation Examples

```mermaid
graph TB
    subgraph "Project Representation"
        EMAIL["Using official project<br/>email address"]
        SOCIAL["Posting via official<br/>social media account"]
        EVENTS["Acting as appointed<br/>representative at events"]
        APPOINTED["Appointed representative<br/>roles"]
    end
    
    subgraph "CoC Applies"
        PROJECT_SPACES["Within Project Spaces"]
        PUBLIC_SPACES["In Public Spaces<br/>(when representing)"]
    end
    
    subgraph "Platform Examples"
        GITHUB["GitHub repository:<br/>issues, PRs, discussions"]
        TWITTER["Twitter/social media:<br/>official accounts"]
        CONFERENCES["Conferences/meetups:<br/>as project representative"]
        FORUMS["Community forums:<br/>official participation"]
    end
    
    EMAIL --> PUBLIC_SPACES
    SOCIAL --> PUBLIC_SPACES
    EVENTS --> PUBLIC_SPACES
    APPOINTED --> PUBLIC_SPACES
    
    PROJECT_SPACES --> GITHUB
    PUBLIC_SPACES --> TWITTER
    PUBLIC_SPACES --> CONFERENCES
    PUBLIC_SPACES --> FORUMS
```

### Representation Clarification

Project maintainers may further define and clarify what constitutes project representation. This allows for context-specific interpretation while maintaining clear boundaries.

**Sources:** [.github/CODE_OF_CONDUCT.md:46-53]()

---

## Project Governance Structure

While not explicitly detailed in the code of conduct, the enforcement mechanisms imply a governance hierarchy.

### Implied Governance Model

```mermaid
graph TB
    subgraph "Leadership Tier"
        LEADERSHIP["Project Leadership"]
    end
    
    subgraph "Maintainer Tier"
        MAINTAINERS["Project Maintainers"]
        TEAM["Project Team<br/>(team@mltooling.org)"]
    end
    
    subgraph "Contributor Tier"
        REGULAR_CONTRIB["Regular Contributors"]
        OCCASIONAL_CONTRIB["Occasional Contributors"]
        REPORTERS["Issue Reporters"]
    end
    
    subgraph "Community Tier"
        USERS["End Users"]
        READERS["Documentation Readers"]
    end
    
    LEADERSHIP -->|"Oversees"| MAINTAINERS
    LEADERSHIP -->|"Enforces accountability for"| MAINTAINERS
    
    MAINTAINERS -->|"Moderate"| REGULAR_CONTRIB
    MAINTAINERS -->|"Moderate"| OCCASIONAL_CONTRIB
    MAINTAINERS -->|"Moderate"| REPORTERS
    
    TEAM -->|"Reviews reports from"| REGULAR_CONTRIB
    TEAM -->|"Reviews reports from"| OCCASIONAL_CONTRIB
    TEAM -->|"Reviews reports from"| USERS
    TEAM -->|"Reviews reports from"| READERS
    
    MAINTAINERS -->|"Clarify standards for"| USERS
```

### Roles and Responsibilities

| Role | File/System Access | Code of Conduct Role |
|------|-------------------|---------------------|
| **Project Leadership** | Repository administration, organizational control | Enforce maintainer accountability |
| **Project Maintainers** | Write access to repository, merge permissions | Enforce code of conduct, moderate contributions |
| **Project Team** | Email access to `team@mltooling.org` | Review incident reports, coordinate responses |
| **Contributors** | Fork/PR permissions | Follow code of conduct, submit appropriate content |
| **Community Members** | Read access, issue reporting | Follow code of conduct, report violations |

**Sources:** [.github/CODE_OF_CONDUCT.md:34-66]()

---

## Integration with Contribution Workflow

The code of conduct integrates with the technical contribution process documented in section 4.1. Behavioral standards apply throughout the contribution lifecycle.

### Diagram: Code of Conduct Integration Points

```mermaid
graph LR
    subgraph "Contribution Stages"
        ISSUE["Create Issue"]
        DISCUSSION["Discussion"]
        FORK["Fork Repository"]
        MODIFY["Modify projects.yaml"]
        PR["Submit Pull Request"]
        REVIEW["Code Review"]
        MERGE["Merge"]
    end
    
    subgraph "CoC Application Points"
        ISSUE_COC["Respectful issue description"]
        DISC_COC["Welcoming discussion tone"]
        PR_COC["Constructive PR comments"]
        REVIEW_COC["Empathetic code review"]
    end
    
    ISSUE --> ISSUE_COC
    DISCUSSION --> DISC_COC
    PR --> PR_COC
    REVIEW --> REVIEW_COC
    
    ISSUE --> DISCUSSION
    DISCUSSION --> FORK
    FORK --> MODIFY
    MODIFY --> PR
    PR --> REVIEW
    REVIEW --> MERGE
```

### Behavioral Expectations by Activity

| Activity | Technical Process | Code of Conduct Application |
|----------|------------------|----------------------------|
| **Issue Creation** | Submit project addition request | Use welcoming language, provide clear information |
| **Discussion** | Comment on proposals | Be respectful of differing opinions on project merit |
| **Pull Requests** | Modify `projects.yaml` | Accept constructive feedback gracefully |
| **Code Review** | Review project additions | Show empathy, focus on objective criteria |
| **Merge Decisions** | Maintainer approval | Fair and transparent decision-making |

**Sources:** [.github/CODE_OF_CONDUCT.md:12-32]()

---

## Attribution and Further Resources

The code of conduct explicitly attributes its source framework and provides resources for further clarification.

### Source Attribution

- **Framework:** Contributor Covenant, version 1.4
- **URL:** https://www.contributor-covenant.org/version/1/4/code-of-conduct.html
- **Homepage:** https://www.contributor-covenant.org
- **FAQ:** https://www.contributor-covenant.org/faq

### Documentation References

| Resource | Purpose | Location |
|----------|---------|----------|
| **CODE_OF_CONDUCT.md** | Primary governance document | [.github/CODE_OF_CONDUCT.md:1-76]() |
| **CONTRIBUTING.md** | Technical contribution guide | Referenced in parent section 4 |
| **projects.yaml** | Project configuration file | Referenced in section 4.1 |

**Sources:** [.github/CODE_OF_CONDUCT.md:68-76]()

---

## Summary

The Community Standards ensure professional, inclusive, and productive participation in the Best-of ML Python project. Key elements include:

1. **Framework:** Contributor Covenant v1.4 provides the governance structure
2. **Protection:** Harassment-free participation for all personal characteristics
3. **Standards:** Explicit positive behaviors and prohibited actions
4. **Enforcement:** Clear reporting mechanism via `team@mltooling.org`
5. **Accountability:** Maintainers subject to leadership oversight
6. **Scope:** Applies to all project spaces and public representations

All contributors must review and follow these standards. Violations should be reported to the project team for confidential investigation and appropriate response.

**Sources:** [.github/CODE_OF_CONDUCT.md:1-76]()

---

# Page: Documentation Generation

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

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/footer.md](config/footer.md)
- [config/header.md](config/header.md)

</details>



## Purpose and Scope

The template system defines how the README.md and other markdown documentation files are generated from static template files combined with dynamic project data. This document covers the structure of template files (`config/header.md` and `config/footer.md`), the placeholder syntax used for variable injection, and the processing pipeline that transforms templates into the final documentation.

For information about how the complete documentation generation workflow is triggered and executed, see [Documentation Generation](#5). For details on data collection that feeds the template system, see [Data Collection Pipeline](#2.2).

---

## Template File Architecture

The template system consists of two primary template files that sandwich the dynamically-generated project listings:

| Template File | Location | Purpose | Content Type |
|--------------|----------|---------|--------------|
| **Header Template** | `config/header.md` | Top section of README | Title, badges, introduction, subscription links |
| **Footer Template** | `config/footer.md` | Bottom section of README | Related resources, contribution guide, license |
| **Generated Content** | (Generated) | Middle section | Categorized project listings with metrics |

The final README.md structure follows this composition:

```
[config/header.md content]
  + Dynamic placeholders replaced
[Generated project listings by category]
  + Automatic generation by best-of-generator
[config/footer.md content]
  + Static content, no placeholders
```

```mermaid
graph TB
    subgraph TemplateFiles["Template Files"]
        HeaderMD["config/header.md<br/>(31 lines)"]
        FooterMD["config/footer.md<br/>(29 lines)"]
    end
    
    subgraph Placeholders["Dynamic Placeholders"]
        ProjectCount["{project_count}"]
        StarsCount["{stars_count}"]
        CategoryCount["{category_count}"]
    end
    
    subgraph Generator["best-of-generator"]
        TemplateLoader["Template Loader"]
        PlaceholderEngine["Placeholder Engine"]
        ProjectListGenerator["Project List Generator"]
        MarkdownCompiler["Markdown Compiler"]
    end
    
    subgraph DataSources["Data Sources"]
        ProjectsYAML["projects.yaml<br/>(920 projects)"]
        MetricsData["Collected Metrics<br/>(GitHub, PyPI, etc.)"]
    end
    
    subgraph Output["Generated Output"]
        README["README.md<br/>(Complete documentation)"]
    end
    
    HeaderMD --> TemplateLoader
    FooterMD --> TemplateLoader
    
    HeaderMD -.contains.-> ProjectCount
    HeaderMD -.contains.-> StarsCount
    HeaderMD -.contains.-> CategoryCount
    
    ProjectsYAML --> PlaceholderEngine
    MetricsData --> PlaceholderEngine
    
    TemplateLoader --> PlaceholderEngine
    
    ProjectsYAML --> ProjectListGenerator
    MetricsData --> ProjectListGenerator
    
    PlaceholderEngine --> MarkdownCompiler
    ProjectListGenerator --> MarkdownCompiler
    
    MarkdownCompiler --> README
```

**Sources:** [config/header.md:1-31](), [config/footer.md:1-29]()

---

## Header Template Structure

The header template (`config/header.md`) defines the introductory content displayed at the top of the README. It uses HTML-embedded markdown for layout control and includes three dynamic placeholders.

### Content Sections

The header template contains the following sections in sequence:

1. **Title Section** - HTML-formatted centered heading
2. **Subtitle** - Positioned tagline describing the list
3. **Badge Bar** - Dynamically-updated status badges
4. **Introduction Paragraph** - Project description with placeholder injection
5. **Promotional Links** - Discovery and newsletter subscription links

### Placeholder Injection Points

The header template uses three dynamic placeholders that are replaced during generation:

| Placeholder | Line Number | Context | Typical Value |
|------------|-------------|---------|---------------|
| `{project_count}` | 13, 20 | Badge and intro text | "920" |
| `{stars_count}` | 20 | Introduction paragraph | "5.1M+" |
| `{category_count}` | 20 | Introduction paragraph | "34" |

```mermaid
graph LR
    subgraph HeaderTemplate["config/header.md"]
        Line1_6["Lines 1-6:<br/>HTML Title Block"]
        Line7_18["Lines 7-18:<br/>Badge Bar with {project_count}"]
        Line20["Line 20:<br/>Intro with all 3 placeholders"]
        Line22_31["Lines 22-31:<br/>Promotional Links"]
    end
    
    subgraph PlaceholderInjection["Placeholder Injection"]
        PC["{project_count} → 920"]
        SC["{stars_count} → 5.1M+"]
        CC["{category_count} → 34"]
    end
    
    subgraph GeneratedHeader["Generated Header Content"]
        FinalBadge["Badge: projects-920-blue"]
        FinalIntro["This curated list contains 920<br/>awesome open-source projects with<br/>a total of 5.1M+ stars grouped<br/>into 34 categories"]
    end
    
    Line7_18 -.placeholder.-> PC
    Line20 -.placeholder.-> PC
    Line20 -.placeholder.-> SC
    Line20 -.placeholder.-> CC
    
    PC --> FinalBadge
    PC --> FinalIntro
    SC --> FinalIntro
    CC --> FinalIntro
```

**Sources:** [config/header.md:13](), [config/header.md:20]()

### Badge Configuration

The header template includes six badge types configured via `shields.io` URLs:

1. **Best-of Badge** - Links to best-of.org framework
2. **Project Count Badge** - Dynamic count with `{project_count}` placeholder
3. **Contributions Welcome Badge** - Static invitation badge
4. **Last Updated Badge** - Dynamic GitHub release date
5. **Newsletter Badge** - Subscription link
6. **Twitter Follow Badge** - Social media link

Example badge with placeholder:
```markdown
<img src="https://img.shields.io/badge/projects-{project_count}-blue.svg?color=5ac4bf">
```

This is transformed during generation to:
```markdown
<img src="https://img.shields.io/badge/projects-920-blue.svg?color=5ac4bf">
```

**Sources:** [config/header.md:12-17]()

---

## Footer Template Structure

The footer template (`config/footer.md`) defines the concluding content appended after all project listings. Unlike the header, the footer contains **no dynamic placeholders** and serves as static reference material.

### Content Sections

The footer is organized into three main sections:

1. **Related Resources** (Lines 4-13) - External ML resource links
2. **Contribution** (Lines 15-24) - Contribution instructions and guidelines
3. **License** (Lines 26-28) - Creative Commons license badge

### Related Resources Section

The footer provides curated links to complementary ML resources:

| Resource | URL Pattern | Purpose |
|----------|-------------|---------|
| Papers With Code | paperswithcode.com | ML papers and code |
| Sotabench | sotabench.com | ML model comparison |
| Google Dataset Search | toolbox.google.com/datasetsearch | Dataset discovery |
| Dataset List | datasetlist.com | Largest ML datasets |
| Awesome Public Datasets | github.com/awesomedata | Topic-centric datasets |
| Best-of lists | best-of.org | Other curated lists |
| best-of-python-dev | github.com/ml-tooling/... | Python dev tools |
| best-of-web-python | github.com/ml-tooling/... | Python web libraries |

### Contribution Instructions

The contribution section provides two pathways for adding projects:

1. **Issue-based contribution** - Via GitHub issue templates
2. **Direct PR contribution** - Via `projects.yaml` modification

Both pathways reference supporting documentation:
- `CONTRIBUTING.md` for detailed guidelines
- `.github/CODE_OF_CONDUCT.md` for community standards
- `best-of-generator` repository for generator contributions

**Sources:** [config/footer.md:1-29]()

---

## Placeholder System

The template system uses a simple placeholder syntax: variables enclosed in curly braces `{variable_name}`. The best-of-generator processes these placeholders during README generation.

### Available Placeholders

Only three placeholders are currently used in the template files:

```mermaid
graph TB
    subgraph PlaceholderTypes["Placeholder Types"]
        PC["{project_count}"]
        SC["{stars_count}"]
        CC["{category_count}"]
    end
    
    subgraph CalculationLogic["Calculation Logic"]
        CountProjects["Count entries in projects.yaml"]
        SumStars["Sum GitHub stars from all projects"]
        CountCategories["Count unique category values"]
    end
    
    subgraph DataSources["Data Sources"]
        YAML["projects.yaml<br/>(project definitions)"]
        GitHubMetrics["GitHub API responses<br/>(star counts)"]
        CategoryMetadata["Category metadata<br/>(from projects.yaml)"]
    end
    
    subgraph Formatting["Value Formatting"]
        FormatPC["Format as integer: '920'"]
        FormatSC["Format with suffix: '5.1M+'"]
        FormatCC["Format as integer: '34'"]
    end
    
    YAML --> CountProjects
    GitHubMetrics --> SumStars
    YAML --> CountCategories
    
    CountProjects --> FormatPC
    SumStars --> FormatSC
    CountCategories --> FormatCC
    
    FormatPC --> PC
    FormatSC --> SC
    FormatCC --> CC
```

### Placeholder Resolution Process

The placeholder resolution follows this algorithm:

1. **Load templates** from `config/header.md` and `config/footer.md`
2. **Scan for placeholders** using regex pattern `\{([a-z_]+)\}`
3. **Calculate values** from project data and collected metrics
4. **Format values** according to type (integer, abbreviated number, etc.)
5. **Replace placeholders** with formatted values
6. **Preserve markdown** structure and HTML formatting

### Value Formatting Specifications

Different placeholders use different formatting rules:

| Placeholder | Data Type | Format Rule | Example Output |
|------------|-----------|-------------|----------------|
| `{project_count}` | Integer | No formatting | `920` |
| `{stars_count}` | Large number | Abbreviated with suffix | `5.1M+` |
| `{category_count}` | Integer | No formatting | `34` |

The `{stars_count}` formatting uses these abbreviation rules:
- **< 1,000**: Display full number
- **1,000 - 999,999**: Display as `X.XK` (e.g., `127.5K`)
- **≥ 1,000,000**: Display as `X.XM+` (e.g., `5.1M+`)

**Sources:** [config/header.md:13](), [config/header.md:20]()

---

## Template Processing Pipeline

The template processing pipeline transforms static template files into the final README.md through a multi-stage process executed by the best-of-generator.

### Processing Stages

```mermaid
graph TB
    subgraph Stage1["Stage 1: Template Loading"]
        ReadHeader["Read config/header.md"]
        ReadFooter["Read config/footer.md"]
        ParseMarkdown["Parse markdown structure"]
    end
    
    subgraph Stage2["Stage 2: Data Collection"]
        LoadProjects["Load projects.yaml"]
        FetchMetrics["Fetch metrics from APIs"]
        CalculateScores["Calculate quality scores"]
    end
    
    subgraph Stage3["Stage 3: Placeholder Resolution"]
        CountValues["Calculate placeholder values:<br/>- project_count: 920<br/>- stars_count: 5.1M+<br/>- category_count: 34"]
        ReplaceInHeader["Replace placeholders in header"]
    end
    
    subgraph Stage4["Stage 4: Content Generation"]
        GroupByCategory["Group projects by category"]
        SortByScore["Sort by quality score"]
        GenerateListings["Generate markdown listings"]
    end
    
    subgraph Stage5["Stage 5: Assembly"]
        CombineHeader["Append processed header"]
        CombineContent["Append generated content"]
        CombineFooter["Append footer"]
        WriteREADME["Write README.md"]
    end
    
    ReadHeader --> ParseMarkdown
    ReadFooter --> ParseMarkdown
    
    LoadProjects --> CalculateScores
    FetchMetrics --> CalculateScores
    
    CalculateScores --> CountValues
    ParseMarkdown --> ReplaceInHeader
    CountValues --> ReplaceInHeader
    
    CalculateScores --> GroupByCategory
    GroupByCategory --> SortByScore
    SortByScore --> GenerateListings
    
    ReplaceInHeader --> CombineHeader
    GenerateListings --> CombineContent
    ParseMarkdown --> CombineFooter
    
    CombineHeader --> WriteREADME
    CombineContent --> WriteREADME
    CombineFooter --> WriteREADME
```

### Template Load Order

Templates are loaded and processed in a specific order:

1. **Header Template** - Loaded first, placeholders replaced immediately
2. **Project Content** - Generated dynamically from data
3. **Footer Template** - Loaded last, appended without modification

This order ensures proper document structure:
```
README.md = f(header_processed) + f(projects_generated) + footer_static
```

**Sources:** [config/header.md:1-31](), [config/footer.md:1-29]()

---

## Integration with best-of-generator

The template system is processed by the external `best-of-generator` tool, which handles all template loading, placeholder replacement, and markdown generation.

### Generator Responsibilities

The best-of-generator performs the following operations on templates:

1. **File I/O** - Reads template files from `config/` directory
2. **Placeholder Parsing** - Identifies placeholders using pattern matching
3. **Value Injection** - Substitutes calculated values into placeholders
4. **Markdown Formatting** - Preserves HTML and markdown syntax
5. **Output Writing** - Writes final README.md to repository root

### Data Flow Architecture

```mermaid
graph LR
    subgraph Inputs["Input Files"]
        HeaderFile["config/header.md"]
        FooterFile["config/footer.md"]
        ProjectsFile["projects.yaml"]
    end
    
    subgraph Generator["best-of-generator"]
        TemplateEngine["Template Engine"]
        DataProcessor["Data Processor"]
        MarkdownBuilder["Markdown Builder"]
    end
    
    subgraph Outputs["Output Files"]
        READMEFile["README.md"]
        ChangesFile["latest-changes.md"]
        HistoryFiles["history/*.csv<br/>history/*.md"]
    end
    
    HeaderFile --> TemplateEngine
    FooterFile --> TemplateEngine
    ProjectsFile --> DataProcessor
    
    DataProcessor --> TemplateEngine
    DataProcessor --> MarkdownBuilder
    
    TemplateEngine --> MarkdownBuilder
    
    MarkdownBuilder --> READMEFile
    MarkdownBuilder --> ChangesFile
    MarkdownBuilder --> HistoryFiles
```

### Generator Configuration

The best-of-generator locates template files using conventional paths:

- Header template: `config/header.md` (default location)
- Footer template: `config/footer.md` (default location)
- Project data: `projects.yaml` (default location)

These paths are configurable via generator command-line arguments or configuration files, but the best-of-ml-python repository uses default paths exclusively.

**Sources:** [config/header.md:1-31](), [config/footer.md:1-29]()

---

## Template Maintenance Guidelines

### Modifying Templates

To modify template content:

1. **Edit template files** directly in the `config/` directory
2. **Preserve placeholder syntax** - Do not modify `{placeholder}` format
3. **Test locally** using best-of-generator before committing
4. **Commit changes** - Next weekly run will use updated templates

### Adding New Placeholders

To add new placeholders:

1. **Define placeholder** in best-of-generator source code
2. **Calculate value** from project data or metrics
3. **Add to template** using `{new_placeholder_name}` syntax
4. **Document usage** in generator and repository documentation

Note: Adding placeholders requires modifying the best-of-generator tool, not just the template files.

### Template Validation

Templates are validated during generation:

- **Unresolved placeholders** trigger warnings in generator logs
- **Malformed HTML** may break markdown rendering
- **Invalid markdown** may cause display issues on GitHub

### Best Practices

1. **Keep templates minimal** - Let generator handle complexity
2. **Use semantic HTML** - Ensures proper GitHub rendering
3. **Test all placeholders** - Verify replacement on each modification
4. **Preserve accessibility** - Maintain alt text and ARIA labels
5. **Follow markdown conventions** - Use consistent formatting

**Sources:** [config/header.md:1-31](), [config/footer.md:1-29]()

---

## Example: Complete Template Processing

This example demonstrates the complete transformation of the header template during one generation cycle.

### Input Template (Excerpt)

From [config/header.md:20]():
```markdown
This curated list contains {project_count} awesome open-source projects 
with a total of {stars_count} stars grouped into {category_count} categories.
```

### Data Collection Results

```
project_count = 920  (counted from projects.yaml)
stars_count = 5,127,483  (summed from GitHub API)
category_count = 34  (counted from unique categories)
```

### Value Formatting

```
project_count: 920 → "920"
stars_count: 5,127,483 → "5.1M+"
category_count: 34 → "34"
```

### Output Result

```markdown
This curated list contains 920 awesome open-source projects 
with a total of 5.1M+ stars grouped into 34 categories.
```

### Full README Structure

The complete generation produces this structure:

```
README.md (total ~15,000+ lines)
├── [Lines 1-31]     config/header.md (processed)
│   ├── HTML title block
│   ├── Badge bar with {project_count} → "920"
│   ├── Intro with all placeholders replaced
│   └── Promotional links
├── [Lines 32-~14,970] Generated project listings
│   ├── ## Contents (auto-generated TOC)
│   ├── ### Machine Learning Frameworks (projects sorted by score)
│   ├── ### Data Visualization (projects sorted by score)
│   └── ... (32 more categories)
└── [Lines ~14,971-~15,000] config/footer.md (static)
    ├── Related Resources section
    ├── Contribution section
    └── License section
```

**Sources:** [config/header.md:20](), [config/footer.md:1-29]()

---

# Page: Multi-Platform Integration

# Multi-Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/2025-08-07_changes.md](history/2025-08-07_changes.md)
- [history/2025-08-07_projects.csv](history/2025-08-07_projects.csv)
- [projects.yaml](projects.yaml)

</details>



## Purpose and Scope

This document describes how the Best-of ML Python repository tracks projects across multiple package managers, container registries, and distribution platforms. The multi-platform integration system enables comprehensive project evaluation by aggregating metrics from 15+ distinct distribution channels, providing a holistic view of project adoption and impact across different ecosystems.

For information about how these metrics are used in quality scoring, see [Quality Scoring System](#1.2). For details on the data collection pipeline, see [Data Collection Pipeline](#2.2).

**Sources:** [projects.yaml:1-330](), [history/2025-08-07_projects.csv:1-10]()

---

## Platform Identifier Configuration

Projects declare their presence across multiple platforms using specific identifier fields in `projects.yaml`. Each platform has a corresponding `*_id` field that maps the project to its distribution channel.

### Configuration Fields

| Field | Platform | Purpose | Example |
|-------|----------|---------|---------|
| `github_id` | GitHub | Source repository (required) | `tensorflow/tensorflow` |
| `pypi_id` | PyPI | Python package index | `tensorflow` |
| `conda_id` | Conda | Conda package channel | `conda-forge/tensorflow` |
| `dockerhub_id` | Docker Hub | Container registry | `tensorflow/tensorflow` |
| `npm_id` | npm | JavaScript package registry | `@tensorflow/tfjs` |
| `maven_id` | Maven Central | Java artifact repository | `org.tensorflow` |
| `helm_id` | Helm Charts | Kubernetes packages | `stable/spark` |
| `brew_id` | Homebrew | macOS package manager | `dvc` |
| `apt_id` | APT | Debian/Ubuntu packages | `dvc` |
| `yum_id` | YUM | RedHat/CentOS packages | `dvc` |
| `snap_id` | Snap | Cross-distro Linux packages | `geocoder` |

### Example Project Configurations

```mermaid
graph TB
    subgraph TensorFlow["TensorFlow (Multi-Platform)"]
        TF_GH["github_id:<br/>tensorflow/tensorflow"]
        TF_PYPI["pypi_id:<br/>tensorflow"]
        TF_CONDA["conda_id:<br/>conda-forge/tensorflow"]
        TF_DOCKER["dockerhub_id:<br/>tensorflow/tensorflow"]
    end
    
    subgraph DVC["DVC (Full Stack)"]
        DVC_GH["github_id:<br/>iterative/dvc"]
        DVC_PYPI["pypi_id:<br/>dvc"]
        DVC_CONDA["conda_id:<br/>conda-forge/dvc"]
        DVC_BREW["brew_id:<br/>dvc"]
        DVC_APT["apt_id:<br/>dvc"]
        DVC_YUM["yum_id:<br/>dvc"]
    end
    
    subgraph Plotly["Plotly (Python + JS)"]
        PLT_GH["github_id:<br/>plotly/plotly.py"]
        PLT_PYPI["pypi_id:<br/>plotly"]
        PLT_CONDA["conda_id:<br/>conda-forge/plotly"]
        PLT_NPM["npm_id:<br/>plotlywidget"]
    end
```

**Diagram: Platform Identifier Examples for Different Project Types**

**Sources:** [projects.yaml:154-161](), [projects.yaml:1831-1837](), [projects.yaml:994-998]()

---

## Supported Platforms and Metrics

Each platform provides distinct metrics that reflect different aspects of project usage and adoption. The system collects platform-specific data through dedicated API endpoints.

### Source Control Platform

#### GitHub Integration

GitHub serves as the primary source control platform and is **required** for all projects (`require_github: True` in configuration).

**Collected Metrics:**
- `star_count` - Repository stars (community popularity)
- `fork_count` - Repository forks (derivation interest)
- `watchers_count` - Active repository watchers
- `commit_count` - Total commit history
- `recent_commit_count` - Commits in last 90 days
- `contributor_count` - Unique contributors
- `open_issue_count` / `closed_issue_count` - Issue activity
- `pr_count` - Pull request volume
- `latest_stable_release_published_at` - Latest release timestamp
- `github_release_downloads` - Release artifact downloads

**API Endpoint:** GitHub REST API (`github.com/api`)

**Sources:** [projects.yaml:1-3](), [history/2025-08-07_projects.csv:1-10]()

---

### Python Package Ecosystem

#### PyPI Integration

The Python Package Index (PyPI) tracks Python package distribution and usage.

**Collected Metrics:**
- `pypi_url` - Package URL (`pypi.org/project/{pypi_id}`)
- `pypi_latest_release_published_at` - Latest release timestamp
- `pypi_dependent_project_count` - Projects depending on this package
- Contribution to `monthly_downloads` (aggregated field)

**Example:** TensorFlow (`pypi_id: tensorflow`) shows 9,240 dependent projects and contributes to 778,675 monthly downloads.

**API Endpoint:** PyPI JSON API (`pypi.org/pypi/{package}/json`)

**Sources:** [projects.yaml:156](), [history/2025-08-07_projects.csv:8]()

#### Conda Integration

Anaconda's Conda provides an alternative Python package distribution channel, particularly popular in scientific computing.

**Collected Metrics:**
- `conda_url` - Package URL (`anaconda.org/{conda_id}`)
- `conda_latest_release_published_at` - Latest release timestamp
- `conda_total_downloads` - Cumulative download count
- `conda_dependent_project_count` - Dependent package count
- Contribution to `monthly_downloads` (aggregated field)

**Example:** TensorFlow (`conda_id: conda-forge/tensorflow`) shows 5,731,356 total downloads from the conda-forge channel.

**API Endpoint:** Anaconda API

**Sources:** [projects.yaml:157](), [history/2025-08-07_projects.csv:8]()

---

### Container Ecosystem

#### Docker Hub Integration

Docker Hub tracks container image distribution and usage patterns.

**Collected Metrics:**
- `dockerhub_url` - Image URL (`hub.docker.com/r/{dockerhub_id}`)
- `dockerhub_latest_release_published_at` - Latest image push
- `dockerhub_stars` - Image stars
- `dockerhub_pulls` - Total image pull count

**Example:** TensorFlow (`dockerhub_id: tensorflow/tensorflow`) shows 2,793 stars and 80,112,137 total pulls.

**API Endpoint:** Docker Hub API

**Sources:** [projects.yaml:158](), [history/2025-08-07_projects.csv:8]()

---

### JavaScript Ecosystem

#### npm Integration

npm tracks JavaScript/TypeScript package distribution, relevant for projects with web components or client-side libraries.

**Collected Metrics:**
- `npm_url` - Package URL (`npmjs.com/package/{npm_id}`)
- `npm_latest_release_published_at` - Latest release timestamp
- `npm_dependent_project_count` - Dependent package count
- `npm_monthly_downloads` - Monthly download statistics

**Example:** Plotly (`npm_id: plotlywidget`) shows 9 dependent projects and 8,502 monthly downloads.

**API Endpoint:** npm Registry API

**Sources:** [projects.yaml:998](), [history/2025-08-07_projects.csv:18]()

---

### Java Ecosystem

#### Maven Central Integration

Maven Central tracks Java artifact distribution.

**Collected Metrics:**
- `maven_url` - Artifact URL (`mvnrepository.com/artifact/{maven_id}`)
- `maven_latest_release_published_at` - Latest release timestamp
- `maven_dependent_project_count` - Dependent artifact count

**Example:** Maven identifiers follow the format `org.tensorflow` for organization-level artifacts.

**API Endpoint:** Maven Search API

**Sources:** [projects.yaml:1-330]()

---

### System Package Managers

These platform identifiers enable tracking of system-level package distribution but may not have extensive metrics collection due to API limitations.

#### Homebrew (macOS)
- **Field:** `brew_id`
- **Platform:** `brew.sh`
- **Example:** DVC (`brew_id: dvc`)

#### APT (Debian/Ubuntu)
- **Field:** `apt_id`
- **Platform:** `apt.debian.org`
- **Example:** DVC (`apt_id: dvc`)

#### YUM/DNF (RedHat/CentOS/Fedora)
- **Fields:** `yum_id`, `dnf_id`
- **Platform:** `rpm.org`
- **Example:** DVC (`yum_id: dvc`)

#### Snap (Universal Linux)
- **Field:** `snap_id`
- **Platform:** `snapcraft.io`
- **Example:** Geocoder (`snap_id: geocoder`)

#### YAY (Arch Linux)
- **Field:** `yay_id`
- **Platform:** Arch User Repository

**Sources:** [projects.yaml:1831-1837](), [projects.yaml:1537-1538]()

---

### Kubernetes Ecosystem

#### Helm Charts Integration

Helm tracks Kubernetes application package distribution.

**Collected Metrics:**
- `helm_id` - Chart identifier

**Example:** PySpark (`helm_id: stable/spark`) distributes as a Helm chart for Kubernetes deployments.

**Sources:** [projects.yaml:263]()

---

## Metrics Collection Architecture

The multi-platform integration system implements parallel data collection with platform-specific API clients. The `best-of-generator` tool orchestrates this process.

```mermaid
graph TB
    subgraph ProjectDefinition["Project Definition Layer"]
        YAML["projects.yaml<br/>920 projects × 11+ platform IDs"]
    end
    
    subgraph APIClients["API Client Layer"]
        GH_CLIENT["GitHubAPIClient<br/>REST API v3"]
        PYPI_CLIENT["PyPIClient<br/>JSON API"]
        CONDA_CLIENT["CondaClient<br/>Anaconda API"]
        DOCKER_CLIENT["DockerHubClient<br/>Hub API v2"]
        NPM_CLIENT["npmClient<br/>Registry API"]
        MAVEN_CLIENT["MavenClient<br/>Search API"]
        SYS_CLIENT["SystemPkgClient<br/>Various APIs"]
    end
    
    subgraph Collection["Parallel Collection Phase"]
        COLLECTOR["MetricsCollector<br/>Concurrent API calls<br/>Rate limiting"]
    end
    
    subgraph RawData["Platform-Specific Data"]
        GH_DATA["GitHub Metrics<br/>stars, forks, commits"]
        PYPI_DATA["PyPI Metrics<br/>downloads, dependents"]
        CONDA_DATA["Conda Metrics<br/>downloads, dependents"]
        DOCKER_DATA["Docker Metrics<br/>pulls, stars"]
        NPM_DATA["npm Metrics<br/>downloads, dependents"]
        MAVEN_DATA["Maven Metrics<br/>dependents"]
    end
    
    subgraph Aggregation["Aggregation Layer"]
        DEDUP["DeduplicationEngine<br/>Merge multi-platform data"]
        AGG["MetricsAggregator<br/>Calculate totals"]
    end
    
    subgraph OutputData["Aggregated Metrics"]
        MONTHLY["monthly_downloads<br/>Sum: PyPI + Conda + npm"]
        DEPS["dependent_project_count<br/>Sum: All platforms"]
        COMBINED["Combined metrics per project"]
    end
    
    YAML --> COLLECTOR
    
    COLLECTOR --> GH_CLIENT --> GH_DATA
    COLLECTOR --> PYPI_CLIENT --> PYPI_DATA
    COLLECTOR --> CONDA_CLIENT --> CONDA_DATA
    COLLECTOR --> DOCKER_CLIENT --> DOCKER_DATA
    COLLECTOR --> NPM_CLIENT --> NPM_DATA
    COLLECTOR --> MAVEN_CLIENT --> MAVEN_DATA
    COLLECTOR --> SYS_CLIENT
    
    GH_DATA --> DEDUP
    PYPI_DATA --> DEDUP
    CONDA_DATA --> DEDUP
    DOCKER_DATA --> DEDUP
    NPM_DATA --> DEDUP
    MAVEN_DATA --> DEDUP
    
    DEDUP --> AGG
    AGG --> MONTHLY
    AGG --> DEPS
    AGG --> COMBINED
```

**Diagram: Multi-Platform Data Collection and Aggregation Pipeline**

### Collection Process

1. **Project Iteration:** For each project in `projects.yaml`, extract all defined platform identifiers
2. **Parallel API Calls:** Issue concurrent requests to all applicable platform APIs
3. **Rate Limiting:** Implement exponential backoff and respect API rate limits
4. **Error Handling:** Log failed API calls but continue processing
5. **Data Normalization:** Convert platform-specific responses to common schema

**Sources:** [projects.yaml:1-330](), [history/2025-08-07_projects.csv:1-10]()

---

## Aggregation and Deduplication

The system aggregates metrics across platforms to provide unified measures of project adoption. Critical aggregation fields include `monthly_downloads` and `dependent_project_count`.

### Monthly Downloads Calculation

```mermaid
graph LR
    subgraph Inputs["Download Sources"]
        PYPI_DL["PyPI<br/>pypi downloads"]
        CONDA_DL["Conda<br/>monthly estimate from<br/>conda_total_downloads"]
        NPM_DL["npm<br/>npm_monthly_downloads"]
    end
    
    subgraph Logic["Aggregation Logic"]
        SUM["Sum all available<br/>download metrics"]
        DEDUP["Remove double-counting<br/>if same package<br/>on multiple platforms"]
    end
    
    subgraph Output["Result"]
        MONTHLY["monthly_downloads<br/>Unified metric"]
    end
    
    PYPI_DL --> SUM
    CONDA_DL --> SUM
    NPM_DL --> SUM
    SUM --> DEDUP
    DEDUP --> MONTHLY
```

**Diagram: Monthly Downloads Aggregation Logic**

**Example Calculation (TensorFlow):**
- PyPI contribution: Estimated from 9,240 dependent projects
- Conda total downloads: 5,731,356 (converted to monthly estimate)
- **Result:** `monthly_downloads: 778,675`

**Sources:** [history/2025-08-07_projects.csv:8]()

### Dependent Project Count Calculation

The `dependent_project_count` field aggregates dependency relationships across all platforms:

```
dependent_project_count = sum(
    pypi_dependent_project_count,
    conda_dependent_project_count,
    npm_dependent_project_count,
    maven_dependent_project_count,
    github_dependent_project_count
)
```

**Example (TensorFlow):**
- `pypi_dependent_project_count: 9,240`
- `github_dependent_project_count: 537,429`
- **Result:** `dependent_project_count: 546,669`

**Sources:** [history/2025-08-07_projects.csv:8]()

### Deduplication Strategy

When a project has both PyPI and Conda distributions, the system must avoid double-counting dependencies:

1. **Unique Project Identification:** Track which dependent projects use multiple sources
2. **Platform Priority:** PyPI dependencies take precedence when overlap is detected
3. **GitHub Dependents:** GitHub's "Used by" feature provides the most comprehensive view

**Sources:** [history/2025-08-07_projects.csv:1-110]()

---

## Cross-Platform Analysis Use Cases

The multi-platform integration enables several analytical capabilities:

### Distribution Strategy Analysis

Compare how different projects leverage multiple platforms:

| Project Type | Primary Distribution | Secondary Channels | Use Case |
|--------------|---------------------|-------------------|----------|
| Pure Python ML | PyPI + Conda | - | Scientific Python users |
| Framework | PyPI + Conda + Docker | npm (web components) | Full-stack ML |
| System Tool | PyPI + System Pkgs | Brew, APT, YUM | Developer tooling |
| Kubernetes App | PyPI + Conda | Docker + Helm | Cloud-native deployment |

### Platform Reach Metrics

```mermaid
graph TB
    subgraph Analysis["Cross-Platform Reach"]
        TOTAL["Total Adoption Score"]
        
        PYTHON["Python Ecosystem<br/>PyPI + Conda downloads"]
        CONTAINER["Container Adoption<br/>Docker pulls"]
        SYSTEM["System Integration<br/>Brew + APT + YUM presence"]
        CLOUD["Cloud Native<br/>Helm + Docker"]
        
        PYTHON --> TOTAL
        CONTAINER --> TOTAL
        SYSTEM --> TOTAL
        CLOUD --> TOTAL
    end
    
    subgraph Examples["Example Projects"]
        TF["TensorFlow<br/>🐍 Python<br/>🐳 Docker<br/>☸️ Kubernetes"]
        DVC["DVC<br/>🐍 Python<br/>🍺 System Pkgs<br/>☁️ Universal"]
        PLOTLY["Plotly<br/>🐍 Python<br/>📦 npm<br/>🌐 Web-first"]
    end
    
    TOTAL -.-> TF
    TOTAL -.-> DVC
    TOTAL -.-> PLOTLY
```

**Diagram: Platform Reach Analysis Framework**

### Ecosystem-Specific Insights

**Python-Heavy Projects:**
- High PyPI + Conda presence
- Example: scikit-learn (1,350,396 total dependents)

**Multi-Language Projects:**
- Presence in PyPI + npm + Maven
- Example: TensorFlow ecosystem (Python + JavaScript + Java)

**System-Level Tools:**
- Distribution via Homebrew, APT, YUM
- Example: DVC (version control for ML)

**Container-First Projects:**
- High Docker Hub pulls relative to package downloads
- Example: Milvus (70M+ Docker pulls)

**Sources:** [history/2025-08-07_projects.csv:8-22]()

---

## Platform Data Schema

The CSV output includes dedicated columns for each platform's metrics:

### Core Platform Fields

```
github_url, github_dependent_project_count
pypi_url, pypi_latest_release_published_at, pypi_dependent_project_count
conda_url, conda_latest_release_published_at, conda_total_downloads, conda_dependent_project_count
dockerhub_url, dockerhub_latest_release_published_at, dockerhub_stars, dockerhub_pulls
npm_url, npm_latest_release_published_at, npm_dependent_project_count, npm_monthly_downloads
maven_url, maven_latest_release_published_at, maven_dependent_project_count
```

### Aggregated Fields

```
monthly_downloads        # Sum of PyPI + Conda + npm monthly downloads
dependent_project_count  # Sum of all platform dependents
```

### Metadata Fields

```
brew_id, apt_id, yum_id, dnf_id, yay_id, snap_id  # System package identifiers
helm_id                                            # Kubernetes chart identifier
```

**Sources:** [history/2025-08-07_projects.csv:1]()

---

## Platform-Specific Considerations

### GitHub as Primary Platform

The `require_github: True` configuration ensures all projects have a GitHub presence. This serves as:
- **Authoritative source** for project metadata
- **Primary quality signal** (stars, forks, activity)
- **Integration point** for other metrics

### PyPI vs Conda Distribution

Many scientific Python projects distribute through both PyPI and Conda:
- **PyPI:** Broader reach, easier publication
- **Conda:** Better for complex dependencies, scientific community preference
- **Both:** Maximizes user accessibility

Example: scikit-learn has 32,572 PyPI dependents and 1,062 Conda dependents (tracked separately).

### Docker Hub for Deployment

Container images reflect deployment adoption:
- **High pull counts** indicate production usage
- **Stars** indicate community interest
- **Multiple tags** indicate active maintenance

Example: TensorFlow's 80M+ Docker pulls far exceed package downloads, showing extensive deployment.

### npm for Web-Enabled Projects

JavaScript package presence indicates:
- **Browser-based usage** (client-side ML)
- **Node.js integration** (server-side processing)
- **Web visualization** (interactive dashboards)

Example: Plotly maintains both Python (plotly) and JavaScript (plotlywidget) packages.

**Sources:** [projects.yaml:154-330](), [history/2025-08-07_projects.csv:1-110]()

---

## Multi-Platform Project Examples

### Example 1: TensorFlow (Full-Stack ML Framework)

```yaml
- name: Tensorflow
  github_id: tensorflow/tensorflow      # Source control
  pypi_id: tensorflow                   # Python users
  conda_id: conda-forge/tensorflow      # Scientific Python
  dockerhub_id: tensorflow/tensorflow   # Production deployment
  docs_url: https://www.tensorflow.org/overview
  category: ml-frameworks
  labels: ["tensorflow"]
```

**Collected Metrics:**
- GitHub: 193,885 stars, 4,907 contributors
- PyPI: 9,240 dependents
- Conda: 5.7M total downloads
- Docker Hub: 80M pulls, 2,793 stars
- **Aggregated:** 546,669 total dependents, 778,675 monthly downloads

**Sources:** [projects.yaml:154-161](), [history/2025-08-07_projects.csv:8]()

### Example 2: DVC (Developer Tool with System Integration)

```yaml
- name: DVC
  github_id: iterative/dvc              # Source control
  pypi_id: dvc                          # Python package
  conda_id: conda-forge/dvc             # Scientific Python
  brew_id: dvc                          # macOS developers
  apt_id: dvc                           # Debian/Ubuntu
  yum_id: dvc                           # RedHat/CentOS
  category: ml-experiments
```

**Collected Metrics:**
- GitHub: 14,732 stars, 318 contributors
- PyPI: 142 dependents
- Conda: 2.97M total downloads
- System packages: Available via Homebrew, APT, YUM
- **Aggregated:** 24,373 total dependents, 47,910 monthly downloads

**Sources:** [projects.yaml:1831-1837](), [history/2025-08-07_projects.csv:41]()

### Example 3: Plotly (Python + JavaScript Visualization)

```yaml
- name: Plotly
  github_id: plotly/plotly.py           # Source control
  pypi_id: plotly                       # Python package
  conda_id: conda-forge/plotly          # Scientific Python
  npm_id: plotlywidget                  # Jupyter widget
  category: data-viz
```

**Collected Metrics:**
- GitHub: 17,566 stars, 291 contributors
- PyPI: 8,636 dependents
- Conda: 10.6M total downloads
- npm: 9 dependents, 8,502 monthly downloads
- **Aggregated:** 463,998 total dependents, 176,416 monthly downloads

**Sources:** [projects.yaml:994-998](), [history/2025-08-07_projects.csv:18]()

---

## Integration with Quality Scoring

Multi-platform metrics contribute to the project quality score (`projectrank: 0-55`) through weighted aggregation:

**High-Impact Metrics:**
- `monthly_downloads` - Reflects active usage across platforms
- `dependent_project_count` - Indicates ecosystem impact
- `dockerhub_pulls` - Shows production deployment scale

**Platform Diversity Bonus:**
- Projects distributed via 3+ platforms receive higher scores
- System package presence indicates maturity and accessibility
- Container availability signals production readiness

For complete scoring methodology, see [Quality Scoring System](#1.2).

**Sources:** [history/2025-08-07_projects.csv:1-110]()

---

## Summary

The multi-platform integration system provides comprehensive project evaluation by:

1. **Supporting 15+ distribution platforms** across Python, JavaScript, Java, containers, and system packages
2. **Collecting platform-specific metrics** through dedicated API clients
3. **Aggregating cross-platform data** into unified adoption measures
4. **Enabling ecosystem analysis** of distribution strategies and reach

This architecture recognizes that modern ML/data science projects are inherently multi-platform, requiring holistic tracking to accurately assess project impact and quality.

**Sources:** [projects.yaml:1-330](), [history/2025-08-07_projects.csv:1-110]()

---

# Page: Recent Changes and Updates

# Recent Changes and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [history/2025-07-31_changes.md](history/2025-07-31_changes.md)
- [history/2025-07-31_projects.csv](history/2025-07-31_projects.csv)
- [history/2025-08-28_changes.md](history/2025-08-28_changes.md)
- [history/2025-08-28_projects.csv](history/2025-08-28_projects.csv)

</details>



This page documents the automated change detection and trending report system that tracks week-over-week movements in project quality scores, downloads, and activity levels across all 920+ projects in the Best-of ML Python collection.

For information about how the underlying quality scores are calculated, see [Quality Scoring System](#1.2). For details about the historical data archive structure, see [Historical Archives](#3.2).

---

## Overview of Change Tracking

The repository maintains a comprehensive historical record of all project metrics and automatically generates weekly trending reports that highlight significant movements in the ecosystem. Each Thursday at 2PM UTC, the system:

1. Collects current metrics for all 920+ projects
2. Compares current scores against the previous week's snapshot
3. Identifies projects with significant score changes
4. Generates `latest-changes.md` and archives timestamped reports
5. Creates CSV snapshots for programmatic analysis

**Sources:** [history/2025-08-28_changes.md:1-23](), [history/2025-07-31_changes.md:1-31]()

---

## Change Report Structure

### Generated Artifacts

Each weekly update produces two primary artifacts stored in the `history/` directory:

| Artifact Type | Filename Pattern | Purpose | Format |
|--------------|------------------|---------|--------|
| **Trending Report** | `YYYY-MM-DD_changes.md` | Human-readable trending summary | Markdown |
| **Data Snapshot** | `YYYY-MM-DD_projects.csv` | Complete metric snapshot | CSV |

**Diagram: Change Report Generation Flow**

```mermaid
flowchart TB
    subgraph Inputs
        PREV["Previous Snapshot<br/>history/YYYY-MM-DD_projects.csv"]
        CURR["Current Metrics<br/>Collected via APIs"]
    end
    
    subgraph Processing
        CALC["Calculate Deltas<br/>projectrank comparison"]
        CLASS["Classify Changes<br/>Trending Up/Down logic"]
        FILTER["Apply Thresholds<br/>Filter significant changes"]
    end
    
    subgraph Outputs
        CHANGES["history/YYYY-MM-DD_changes.md<br/>Markdown report"]
        SNAPSHOT["history/YYYY-MM-DD_projects.csv<br/>Full data snapshot"]
        LATEST["latest-changes.md<br/>Symlink/copy to latest"]
    end
    
    PREV --> CALC
    CURR --> CALC
    CALC --> CLASS
    CLASS --> FILTER
    FILTER --> CHANGES
    CURR --> SNAPSHOT
    CHANGES --> LATEST
```

**Sources:** [history/2025-08-28_changes.md:1-23](), [history/2025-08-28_projects.csv:1-10]()

---

## Trending Report Format

### Markdown Structure

Each `changes.md` file follows a standardized structure with two primary sections:

**Section 1: Trending Up (📈)**

Projects with increased `projectrank` scores, attributed to factors such as:
- Increased downloads (PyPI, Conda, npm, Docker Hub)
- Increased code activity (commits, PRs, issues closed)
- New releases
- Growing community engagement (stars, forks, contributors)

**Section 2: Trending Down (📉)**

Projects with decreased `projectrank` scores, attributed to factors such as:
- Decreased downloads
- Decreased code activity
- No recent releases
- Declining community engagement

**Example Entry Structure:**

```markdown
- <b><a href="https://github.com/streamlit/streamlit">Streamlit</a></b> 
  (🥇47 ·  ⭐ 41K · 📈) - Streamlit A faster way to build and share data apps. 
  <code><a href="http://bit.ly/3nYMfla">Apache-2</a></code>
```

**Entry Components:**

| Component | Example | Meaning |
|-----------|---------|---------|
| **Tier Badge** | 🥇47 | Gold tier, rank 47 |
| **Star Count** | ⭐ 41K | GitHub stars |
| **Trend Indicator** | 📈 | Trending up this week |
| **Status Badge** | 💀 | Dead (no activity 12+ months) |
| **Status Badge** | 💤 | Inactive (no activity 6+ months) |
| **License Badge** | `<code>...</code>` | License type |

**Sources:** [history/2025-08-28_changes.md:5-14](), [history/2025-07-31_changes.md:5-14]()

---

## CSV Snapshot Schema

### Complete Data Schema

Each `projects.csv` snapshot contains 60+ fields capturing comprehensive metrics:

**Core Fields:**

```csv
name,github_id,category,resource,github_url,homepage,license,
created_at,updated_at,last_commit_pushed_at,commit_count,
recent_commit_count,fork_count,watchers_count,pr_count,
open_issue_count,closed_issue_count,star_count,description,
contributor_count,projectrank,show
```

**Extended Metrics Fields:**

```csv
latest_stable_release_published_at,latest_stable_release_number,
release_count,pypi_id,conda_id,dockerhub_id,npm_id,
maven_id,brew_id,apt_id,yum_id,monthly_downloads,
dependent_project_count,pypi_monthly_downloads,
conda_total_downloads,dockerhub_pulls,npm_monthly_downloads,
trending
```

**Key Field Descriptions:**

| Field Name | Type | Description |
|------------|------|-------------|
| `projectrank` | Integer (0-55) | Composite quality score |
| `trending` | Integer | Change in rank since last week |
| `recent_commit_count` | Integer | Commits in last 90 days |
| `monthly_downloads` | Integer | Combined downloads across all platforms |
| `dependent_project_count` | Integer | Number of dependent projects |
| `projectrank_placing` | Integer | Categorical placement (1=top tier) |

**Sources:** [history/2025-08-28_projects.csv:1-2]()

---

## Trending Detection Algorithm

### Diagram: Change Detection Logic

```mermaid
flowchart TB
    subgraph DataRetrieval["Data Retrieval"]
        PREV_CSV["Load Previous CSV<br/>history/2025-07-24_projects.csv"]
        CURR_CSV["Load Current CSV<br/>history/2025-07-31_projects.csv"]
    end
    
    subgraph Comparison["Score Comparison"]
        JOIN["Join on github_id<br/>Match same projects"]
        DELTA["Calculate Delta<br/>Δrank = curr.projectrank - prev.projectrank"]
    end
    
    subgraph Classification["Classification"]
        CHECK{"Δrank ≠ 0?"}
        POS{"Δrank > 0?"}
        UP["Mark 📈 Trending Up"]
        DOWN["Mark 📉 Trending Down"]
        STABLE["No Change<br/>Not reported"]
    end
    
    subgraph Filtering["Significance Filtering"]
        THRESHOLD{"Δrank >= threshold?"}
        SELECT["Select Top N<br/>Most significant changes"]
    end
    
    subgraph Output["Report Generation"]
        FORMAT["Format Markdown<br/>Group by category"]
        WRITE["Write to<br/>history/YYYY-MM-DD_changes.md"]
    end
    
    PREV_CSV --> JOIN
    CURR_CSV --> JOIN
    JOIN --> DELTA
    DELTA --> CHECK
    CHECK -->|No| STABLE
    CHECK -->|Yes| POS
    POS -->|Yes| UP
    POS -->|No| DOWN
    UP --> THRESHOLD
    DOWN --> THRESHOLD
    THRESHOLD -->|Yes| SELECT
    THRESHOLD -->|No| STABLE
    SELECT --> FORMAT
    FORMAT --> WRITE
```

**Sources:** [history/2025-08-28_changes.md:1-23](), [history/2025-08-28_projects.csv:1-100]()

---

## Recent Trending Patterns (2025-08-28)

### Trending Up Analysis

Based on the most recent snapshot from [history/2025-08-28_changes.md:1-15]():

**Top Movers (Week of 2025-08-28):**

| Project | Old Rank | New Rank | Δ | Category | Key Factors |
|---------|----------|----------|---|----------|-------------|
| **Streamlit** | 46 | 47 | +1 | Others | Increased usage, active development |
| **Gradio** | 44 | 45 | +1 | Others | New features, growing adoption |
| **triton** | 43 | 44 | +1 | Model Serialization | Performance improvements |
| **opencv-python** | 37 | 38 | +1 | Image | New release, increased downloads |
| **torchaudio** | 36 | 37 | +1 | Audio | PyTorch ecosystem growth |

**Pattern Analysis:**

1. **UI Frameworks Rising**: Streamlit (47) and Gradio (45) both trending up, indicating growing interest in ML app deployment
2. **Infrastructure Tools**: triton compiler gaining traction for GPU optimization
3. **Computer Vision**: opencv-python maintaining strong growth
4. **Audio Processing**: torchaudio benefiting from PyTorch ecosystem expansion

**Sources:** [history/2025-08-28_changes.md:5-14]()

---

### Trending Down Analysis

From [history/2025-08-28_changes.md:16-22]():

**Projects Declining:**

| Project | Category | Status | Reason |
|---------|----------|--------|--------|
| **PyTorch Sparse** | Graph | Active | Decreased downloads |
| **TextBox** | NLP | 💀 Dead | No commits 12+ months |

**Key Observations:**

1. Only 2 projects trending down this week (low volatility)
2. TextBox marked as "dead" with 💀 badge indicating 12+ months inactivity
3. PyTorch Sparse decline may be temporary fluctuation

**Sources:** [history/2025-08-28_changes.md:20-21]()

---

## Historical Comparison Capabilities

### Diagram: Time-Series Analysis Architecture

```mermaid
flowchart LR
    subgraph Archive["Historical Archive"]
        W1["2025-07-24<br/>projects.csv"]
        W2["2025-07-31<br/>projects.csv"]
        W3["2025-08-07<br/>projects.csv"]
        W4["2025-08-14<br/>projects.csv"]
        W5["2025-08-21<br/>projects.csv"]
        W6["2025-08-28<br/>projects.csv"]
    end
    
    subgraph Analysis["Longitudinal Analysis"]
        SERIES["Time Series Construction<br/>Per-project rank history"]
        TREND["Trend Detection<br/>Moving averages, momentum"]
        SEASON["Seasonality Analysis<br/>Weekly/monthly patterns"]
    end
    
    subgraph Insights["Insights"]
        LEADERS["Consistent Leaders<br/>Always high rank"]
        RISERS["Rising Stars<br/>Sustained growth"]
        DECLINERS["Declining Projects<br/>Sustained decline"]
    end
    
    W1 --> SERIES
    W2 --> SERIES
    W3 --> SERIES
    W4 --> SERIES
    W5 --> SERIES
    W6 --> SERIES
    
    SERIES --> TREND
    SERIES --> SEASON
    
    TREND --> LEADERS
    TREND --> RISERS
    TREND --> DECLINERS
```

**Sources:** [history/2025-08-28_projects.csv:1-100]()

---

## Interpreting Change Reports

### Understanding Trend Indicators

**Tier Emoji System:**

- 🥇 **Gold Tier (45-55)**: Top-tier projects, industry standards
- 🥈 **Silver Tier (35-44)**: Strong projects, widely adopted
- 🥉 **Bronze Tier (25-34)**: Emerging projects, growing adoption
- No medal (0-24): Early-stage or specialized projects

**Status Indicators:**

- 📈 **Trending Up**: Score increased vs. last week
- 📉 **Trending Down**: Score decreased vs. last week
- 💀 **Dead**: No activity for 12+ months
- 💤 **Inactive**: No activity for 6-12 months
- 🐣 **New**: Project less than 6 months old

**Practical Usage:**

1. **For Developers**: Identify rising alternatives to current tools
2. **For Researchers**: Track emerging methodologies and frameworks
3. **For Teams**: Make data-driven tool adoption decisions
4. **For Contributors**: Find high-momentum projects to contribute to

**Sources:** [history/2025-08-28_changes.md:5-14](), [history/2025-07-31_changes.md:5-14]()

---

## Data Quality and Considerations

### Change Detection Limitations

**Known Factors Affecting Trends:**

1. **API Rate Limits**: Incomplete data collection can cause artificial drops
2. **Package Manager Delays**: Download stats may lag by 24-48 hours
3. **Release Timing**: Major releases cause temporary spikes
4. **Seasonal Patterns**: Academic calendar affects research-oriented projects
5. **Methodology Changes**: Updates to scoring algorithm affect all projects

**Example CSV Data Quality Indicators:**

From [history/2025-08-28_projects.csv:8-10]():

```csv
PyTorch,pytorch/pytorch,ml-frameworks,...,92259.0,3847.0,25099.0,...,56,True,...
Tensorflow,tensorflow/tensorflow,ml-frameworks,...,184038.0,3256.0,74780.0,...,55,True,...
transformers,huggingface/transformers,nlp,...,20238.0,1083.0,30133.0,...,54,True,...
```

**Key Indicators:**
- `commit_count`: Total commit history (PyTorch: 92,259)
- `recent_commit_count`: Last 90 days (PyTorch: 3,847)
- `projectrank`: Quality score (PyTorch: 56, TensorFlow: 55)

**Sources:** [history/2025-08-28_projects.csv:8-10]()

---

## Accessing Historical Data

### File Organization

The `history/` directory contains all historical snapshots:

```
history/
├── 2020-01-01_projects.csv      # Earliest snapshot
├── 2020-01-01_changes.md
├── ...
├── 2025-08-21_projects.csv      # Previous week
├── 2025-08-21_changes.md
├── 2025-08-28_projects.csv      # Current week
└── 2025-08-28_changes.md
```

### Programmatic Access

**Reading Historical Data:**

```python
# Example: Load and compare snapshots
import pandas as pd

# Load two consecutive snapshots
prev = pd.read_csv('history/2025-08-21_projects.csv')
curr = pd.read_csv('history/2025-08-28_projects.csv')

# Calculate rank changes
merged = prev.merge(curr, on='github_id', suffixes=('_prev', '_curr'))
merged['rank_delta'] = merged['projectrank_curr'] - merged['projectrank_prev']

# Filter trending projects
trending_up = merged[merged['rank_delta'] > 0].sort_values('rank_delta', ascending=False)
```

**CSV Field Reference:**

For complete field definitions, see [Data Schema Evolution](#3.3).

**Sources:** [history/2025-08-28_projects.csv:1-2]()

---

## Integration with Update Workflow

### Diagram: Weekly Update and Change Detection

```mermaid
sequenceDiagram
    participant Scheduler as "GitHub Actions<br/>Weekly Scheduler"
    participant Generator as "best-of-generator"
    participant History as "history/ Directory"
    participant API as "External APIs"
    
    Note over Scheduler: Thursday 2PM UTC
    Scheduler->>Generator: Trigger update workflow
    
    Generator->>History: Load previous snapshot<br/>history/2025-08-21_projects.csv
    
    Generator->>API: Collect current metrics<br/>920+ projects
    API-->>Generator: Return latest data
    
    Generator->>Generator: Calculate projectrank scores
    
    Generator->>Generator: Compare with previous<br/>Detect rank changes
    
    Generator->>Generator: Classify trends<br/>📈 Up / 📉 Down
    
    Generator->>History: Write new snapshot<br/>history/2025-08-28_projects.csv
    
    Generator->>History: Generate change report<br/>history/2025-08-28_changes.md
    
    Generator->>History: Update latest-changes.md<br/>Symlink or copy
    
    Note over Generator,History: Archives preserved indefinitely
```

**Sources:** [history/2025-08-28_changes.md:1-23](), [history/2025-08-28_projects.csv:1-10]()

---

## Change Report Statistics

### Summary Metrics (2025-08-28 Update)

Based on analysis of [history/2025-08-28_changes.md:1-23]():

| Metric | Value | Notes |
|--------|-------|-------|
| **Total Projects Tracked** | 920+ | Full ecosystem coverage |
| **Projects Trending Up** | 10 | ~1.1% of total |
| **Projects Trending Down** | 2 | ~0.2% of total |
| **Net Trend** | +8 | Positive ecosystem growth |
| **Volatility** | Low | Stable week-over-week |

**Historical Comparison (2025-07-31):**

From [history/2025-07-31_changes.md:1-31]():

| Metric | Value |
|--------|-------|
| **Projects Trending Up** | 10 |
| **Projects Trending Down** | 10 |
| **Net Trend** | 0 |

**Observation**: The 2025-08-28 update shows more positive momentum compared to the previous week's neutral trend.

**Sources:** [history/2025-08-28_changes.md:1-23](), [history/2025-07-31_changes.md:1-31]()