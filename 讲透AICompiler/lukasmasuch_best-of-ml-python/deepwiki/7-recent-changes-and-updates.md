<!-- source: DeepWiki mcp.deepwiki.com · repo lukasmasuch/best-of-ml-python · page 7 Recent Changes and Updates · fetched 2026-11-17 -->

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