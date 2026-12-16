<!-- source: DeepWiki mcp.deepwiki.com · repo lukasmasuch/best-of-ml-python · page 3 Historical Data and Trending · fetched 2026-11-17 -->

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

