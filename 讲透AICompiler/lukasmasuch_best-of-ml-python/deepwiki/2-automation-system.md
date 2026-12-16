<!-- source: DeepWiki mcp.deepwiki.com · repo lukasmasuch/best-of-ml-python · page 2 Automation System · fetched 2026-11-17 -->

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

