<!-- source: DeepWiki mcp.deepwiki.com · repo firmai/financial-machine-learning · page 4 Automation with GitHub Actions · fetched 2026-11-12 -->

# Automation with GitHub Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/repo_search.yml](.github/workflows/repo_search.yml)
- [.github/workflows/repo_status.yml](.github/workflows/repo_status.yml)
- [.github/workflows/wiki_gen.yml](.github/workflows/wiki_gen.yml)
- [raw_data/process.drawio](raw_data/process.drawio)

</details>



This document describes the automated workflows that maintain the financial-machine-learning repository. These GitHub Actions workflows systematically collect data about financial machine learning repositories, update repository metadata, and generate wiki documentation. For information about the data collection system itself, see [Data Collection System](#2).

## Automation Overview

The repository employs three GitHub Actions workflows that operate on different schedules to maintain an up-to-date knowledge base:

1. **Daily repository search** - Discovers new financial machine learning repositories
2. **Weekly status updates** - Refreshes metadata for tracked repositories
3. **Wiki generation** - Updates documentation when code changes

### GitHub Actions Workflow Summary

| Workflow | File | Purpose | Trigger | Main Script |
|----------|------|---------|---------|------------|
| Repo-Search | repo_search.yml | Find new repositories | Daily at 1:00 AM | git_search.py |
| Repo-Updater | repo_status.yml | Update repository metadata | Weekly (Sunday) | git_status.py |
| Wiki-Generator | wiki_gen.yml | Generate documentation | On every push | wiki_gen.py |

Sources: [.github/workflows/repo_search.yml](), [.github/workflows/repo_status.yml](), [.github/workflows/wiki_gen.yml]()

## Automation Architecture

### GitHub Actions Workflow Architecture

```mermaid
graph TD
    A["GitHub Actions"] --> B["repo_search.yml"]
    A --> C["repo_status.yml"]
    A --> D["wiki_gen.yml"]
    
    B -->|"Daily Trigger"| E["git_search.py"]
    C -->|"Weekly Trigger"| F["git_status.py"]
    D -->|"On Push"| G["wiki_gen.py"]
    
    E -->|"Updates"| H["url_list.csv"]
    F -->|"Updates"| H
    H -->|"Input for"| G
    
    G -->|"Generates"| I["generated_wiki"]
    I -->|"Published via action"| J["GitHub Wiki"]
    
    E -->|"Commits via actions-js/push"| K["Repository"]
    F -->|"Commits via actions-js/push"| K
    G -->|"Commits via actions-js/push"| K
```

Sources: [.github/workflows/repo_search.yml](), [.github/workflows/repo_status.yml](), [.github/workflows/wiki_gen.yml]()

### Integration with Repository Systems

```mermaid
graph TD
    subgraph "AutomationLayer"
        A["GitHub Actions"]
        B["Workflow Triggers"]
        C["GIT_TOKEN secret"]
    end
    
    subgraph "DataCollectionSystem"
        D["git_search.py"]
        E["git_status.py"]
        F["url_list.csv"]
    end
    
    subgraph "WikiGenerationSystem"
        G["wiki_gen.py"]
        H["generated_wiki"]
    end
    
    subgraph "DocumentationSystem"
        I["GitHub Wiki"]
        J["README.md"]
    end
    
    A -->|"Schedules"| B
    B -->|"Triggers"| D
    B -->|"Triggers"| E
    B -->|"Triggers"| G
    
    C -->|"Provides API Access"| D
    C -->|"Provides API Access"| E
    
    D -->|"Updates"| F
    E -->|"Updates"| F
    F -->|"Input to"| G
    
    G -->|"Generates"| H
    G -->|"Updates"| J
    H -->|"Published to"| I
```

Sources: [.github/workflows/wiki_gen.yml](), [.github/workflows/repo_status.yml](), [.github/workflows/repo_search.yml]()

## Repository Data Collection Workflows

The two data collection workflows operate on different schedules to maintain the repository database:

### Repository Search Workflow (Daily)

The `repo_search.yml` workflow runs daily to discover new financial machine learning repositories:

```mermaid
sequenceDiagram
    participant Cron as "Cron Schedule"
    participant Actions as "repo_search.yml"
    participant Runner as "ubuntu-latest"
    participant Script as "git_search.py"
    participant API as "GitHub API"
    participant Repo as "Repository"
    
    Cron->>Actions: Trigger at 1:00 AM daily
    Actions->>Runner: Start job
    Runner->>Runner: Setup Python 3.7
    Runner->>Runner: Install dependencies
    Runner->>Script: Execute with GIT_TOKEN
    Script->>API: Search for repositories
    API->>Script: Return repository data
    Script->>Repo: Update url_list.csv
    Runner->>Repo: Commit via actions-js/push
```

Key configuration elements:
- **Schedule**: Daily at 1:00 AM via cron expression `0 1 * * *` [.github/workflows/repo_search.yml:4-5]()
- **Environment**: Ubuntu latest with Python 3.7 [.github/workflows/repo_search.yml:13-24]()
- **Script Execution**: Runs `git_search.py` with GitHub token for API access [.github/workflows/repo_search.yml:31-35]()
- **Persistence**: Commits changes back to the repository [.github/workflows/repo_search.yml:37-41]()

Sources: [.github/workflows/repo_search.yml]()

### Repository Status Update Workflow (Weekly)

The `repo_status.yml` workflow runs weekly to update metadata for all tracked repositories:

```mermaid
sequenceDiagram
    participant Cron as "Cron Schedule"
    participant Actions as "repo_status.yml"
    participant Runner as "ubuntu-latest"
    participant Script as "git_status.py"
    participant API as "GitHub API"
    participant Repo as "Repository"
    
    Cron->>Actions: Trigger at midnight on Sunday
    Actions->>Runner: Start job
    Runner->>Runner: Setup Python 3.7
    Runner->>Runner: Install dependencies
    Runner->>Script: Execute with GIT_TOKEN
    Script->>API: Get updated repository data
    API->>Script: Return repository metadata
    Script->>Repo: Update url_list.csv
    Runner->>Repo: Commit via actions-js/push
```

Key configuration elements:
- **Schedule**: Weekly on Sunday at midnight via cron expression `0 0 * * 0` [.github/workflows/repo_status.yml:4-5]()
- **Environment**: Ubuntu latest with Python 3.7 [.github/workflows/repo_status.yml:14-25]()
- **Script Execution**: Runs `git_status.py` with GitHub token for API access [.github/workflows/repo_status.yml:32-36]()
- **Persistence**: Commits changes back to the repository [.github/workflows/repo_status.yml:38-42]()

Sources: [.github/workflows/repo_status.yml]()

## Wiki Generation Workflow

The `wiki_gen.yml` workflow runs whenever changes are pushed to the repository, updating the documentation:

```mermaid
sequenceDiagram
    participant Push as "git push"
    participant Actions as "wiki_gen.yml"
    participant Runner as "ubuntu-latest"
    participant Script as "wiki_gen.py"
    participant Repo as "Repository"
    participant Wiki as "GitHub Wiki"
    
    Push->>Actions: Trigger workflow on push
    Actions->>Runner: Start job
    Runner->>Runner: Setup Python 3.7
    Runner->>Runner: Install dependencies
    Runner->>Script: Execute wiki_gen.py
    Script->>Repo: Read url_list.csv
    Script->>Script: Generate wiki content
    Script->>Repo: Write to generated_wiki/
    Runner->>Wiki: Upload via SwiftDocOrg/github-wiki-publish-action
    Runner->>Repo: Commit changes via actions-js/push
```

Key configuration elements:
- **Trigger**: On every push to the repository [.github/workflows/wiki_gen.yml:4]()
- **Environment**: Ubuntu latest with Python 3.7 [.github/workflows/wiki_gen.yml:12-23]()
- **Script Execution**: Runs `wiki_gen.py` to generate wiki content [.github/workflows/wiki_gen.yml:36-38]()
- **Wiki Publication**: Uses `SwiftDocOrg/github-wiki-publish-action` to publish to the GitHub Wiki [.github/workflows/wiki_gen.yml:40-45]()
- **Persistence**: Commits changes back to the repository [.github/workflows/wiki_gen.yml:53-56]()

Sources: [.github/workflows/wiki_gen.yml]()

## Authentication and Secrets

All three workflows use a GitHub Personal Access Token stored as a repository secret (`GIT_TOKEN`) for:

1. Accessing the GitHub API for repository searches and status updates
2. Committing and pushing changes back to the repository
3. Publishing content to the GitHub Wiki

The token is securely stored as a repository secret and referenced in the workflows using the GitHub Actions secrets context syntax: `${{ secrets.GIT_TOKEN }}` [.github/workflows/wiki_gen.yml:45](), [.github/workflows/wiki_gen.yml:56](), [.github/workflows/repo_status.yml:36](), [.github/workflows/repo_status.yml:41](), [.github/workflows/repo_search.yml:35](), [.github/workflows/repo_search.yml:40]()

Sources: [.github/workflows/wiki_gen.yml](), [.github/workflows/repo_status.yml](), [.github/workflows/repo_search.yml]()

## Process Flow

```mermaid
graph TD
    A["Schedule Triggers"] --> B["Data Collection Workflows"]
    C["Code Changes"] --> D["Wiki Generation Workflow"]
    
    B --> E["Update url_list.csv"]
    E --> F["Commit Changes"]
    
    D --> G["Generate Wiki Content"]
    G --> H["Publish to GitHub Wiki"]
    G --> I["Update README.md"]
    H --> J["Commit Changes"]
    I --> J
    
    F -->|"Triggers"| D
```

Sources: [.github/workflows/wiki_gen.yml](), [.github/workflows/repo_status.yml](), [.github/workflows/repo_search.yml](), [raw_data/process.drawio]()

## Workflow Dependencies

The GitHub Actions workflows have the following dependencies:

1. **External Actions**:
   - `actions/checkout@v2` - Checks out repository code
   - `actions/setup-python@v2` - Sets up Python environment
   - `SwiftDocOrg/github-wiki-publish-action@v1` - Publishes content to GitHub Wiki
   - `actions-js/push@master` - Commits and pushes changes

2. **Repository Scripts**:
   - `git_search.py` - Repository search script
   - `git_status.py` - Repository status update script
   - `wiki_gen.py` - Wiki generation script

3. **Data Files**:
   - `url_list.csv` - Central repository database file
   - `generated_wiki/*.md` - Generated wiki markdown files

Sources: [.github/workflows/wiki_gen.yml](), [.github/workflows/repo_status.yml](), [.github/workflows/repo_search.yml]()

---

