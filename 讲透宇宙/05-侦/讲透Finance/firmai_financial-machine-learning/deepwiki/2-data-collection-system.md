<!-- source: DeepWiki mcp.deepwiki.com · repo firmai/financial-machine-learning · page 2 Data Collection System · fetched 2026-11-12 -->

# Data Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [git_search.py](git_search.py)
- [git_status.py](git_status.py)
- [git_util.py](git_util.py)
- [raw_data/url_list.csv](raw_data/url_list.csv)

</details>



The Data Collection System is responsible for gathering, maintaining, and updating information about GitHub repositories related to financial machine learning. It serves as the foundation for the entire financial-machine-learning repository, providing data that powers the [Wiki Generation System](#3) and [Repository Status Tracking](#2.2).

## System Overview

The Data Collection System discovers, tracks, and maintains metadata for repositories by interacting with the GitHub API. It stores this information in a central CSV file that serves as the primary data source for other subsystems. The system automates the discovery of new repositories and regularly updates metadata for existing repositories.

### System Architecture

```mermaid
graph TD
    A["URL List Data Source<br>(url_list.csv)"] --> B["Wiki Generation System"]
    A --> C["Repository Status Tracking<br>(git_status.py)"]
    
    D["Repository Search<br>(git_search.py)"] --> A
    E["GitHub API<br>(git_util.py)"] --> D
    E --> C
    
    subgraph "Data Collection System"
        A
        C
        D
        E
    end
```

Sources: [git_status.py:1-90](), [git_search.py:1-352](), [git_util.py:1-67]()

## Data Flow

The Data Collection System follows a unidirectional data flow pattern where data is retrieved from GitHub, processed, and stored in a central file:

### Data Flow Diagram

```mermaid
flowchart LR
    A["GitHub API"] --> |"find repositories"| B["search_repo_simple()<br>(git_search.py)"]
    A --> |"get repository metadata"| C["get_repo_status()<br>(git_status.py)"]
    
    B --> |"add new repositories"| D["url_list.csv"]
    C --> |"update repository metadata"| D
    
    D --> E["Wiki Generation System"]
    D --> F["Repository Status Tracking"]
```

Sources: [git_search.py:76-108](), [git_status.py:16-33]()

## Major Components

### 1. URL List Data Source

The central data store is a CSV file (`url_list.csv`) that contains all repository information. This file is both read from and written to by other components of the system.

Key columns in the URL list:
- `name`: Repository name
- `url`: GitHub URL
- `comment`: Additional information
- `category`: Classification category
- `repo_path`: Path in format "username/repo"
- `star_count`: Number of GitHub stars
- `fork_count`: Number of forks
- `contributors_count`: Number of contributors
- `created_at`: Repository creation date
- `last_update`: Last update timestamp
- `last_commit`: Last commit timestamp
- `repo_status`: "active" or "inactive" status
- `finml_added_date`: When the repository was added to the collection

Sources: [raw_data/url_list.csv:1-1]()

### 2. Repository Search

The Repository Search component, implemented in `git_search.py`, discovers new repositories on GitHub using predefined search terms for different categories of financial machine learning.

The search process:
1. The `search_new_repo_by_category_per_day` function selects which categories to search based on the day of the week
2. For each category, `search_new_repo_by_category` constructs relevant search terms
3. `search_repo_multiple_terms` executes searches using these terms
4. New repositories that meet criteria and don't already exist in the URL list are added

#### Category-Specific Search Terms

Each category has tailored search terms and star thresholds:

| Category | Example Search Terms | Min Stars Threshold |
|----------|----------------------|---------------------|
| Deep Learning And RL | "deep learning trading", "reinforcement learning finance" | 100 |
| Other Models | "machine learning trading", "machine learning finance" | 100 |
| Data Processing | "data transformation time series", "power transform trading" | 50 |
| Portfolio Selection | "portfolio optimization finance", "portfolio construction trading" | 100 |
| Factor and Risk Analysis | "risk factor finance", "style factor trading" | 5 |
| Unsupervised | "unsupervised finance", "unsupervised trading" | 10 |
| Textual | "NLP finance", "NLP trading" | 100 |
| Derivatives and Hedging | "derivatives finance", "option trading" | 100 |
| Fixed Income | "corporate bond", "fixed income finance" | 20 |
| Alternative Finance | "private equity", "commodity trading" | 50 |
| Courses | "finance courses", "data science courses" | 200 |
| Data | "financial data", "time series data" | 100 |

Sources: [git_search.py:111-297](), [git_search.py:333-348]()

### 3. Repository Status Tracking

The Repository Status Tracking component, implemented in `git_status.py`, updates metadata for repositories already in the URL list. The main function `get_repo_status` performs the following steps:

1. Loads the existing repository list using `get_repo_list()`
2. For each repository:
   - Retrieves the GitHub repository object
   - Calls `get_repo_attributes_dict` to extract metadata
   - Updates the repository's entry in the data frame
3. Saves the updated list back to `url_list.csv`

This component marks repositories as "active" if they had a commit within the last two years, or "inactive" otherwise.

Sources: [git_status.py:16-33]()

### 4. GitHub API Integration

The GitHub API Integration component, implemented in `git_util.py`, handles communication with the GitHub API. Key functions include:

- `get_github_client()`: Creates authenticated GitHub API client
- `get_repo_path(in_url)`: Extracts repository path from URL
- `get_last_commit_date(input_repo)`: Retrieves date of last commit
- `get_repo_attributes_dict(input_repo)`: Collects repository metadata

The component handles authentication using environment variables (`GIT_TOKEN` or `GIT_APP_ID` and `GIT_APP_SECRET`) and manages error handling during API interactions.

Sources: [git_util.py:6-67]()

## Process Flow

The Data Collection System operates through an automated workflow:

```mermaid
sequenceDiagram
    participant GH as "GitHub API"
    participant RS as "search_new_repo_by_category_per_day()<br>(git_search.py)"
    participant RT as "get_repo_status()<br>(git_status.py)"
    participant URL as "url_list.csv"
    
    Note over RS: Runs daily (subset of categories)
    RS->>GH: Search for repositories
    GH-->>RS: Return matching repositories
    RS->>URL: Add new repositories
    
    Note over RT: Runs weekly
    RT->>URL: Read repository list
    RT->>GH: Get repository metadata
    GH-->>RT: Return metadata
    RT->>URL: Update repository metadata
```

Sources: [git_search.py:333-348](), [git_status.py:16-33]()

## Design Considerations

### API Rate Limiting

To avoid hitting GitHub API rate limits, the system distributes searches across different days of the week. The `search_new_repo_by_category_per_day` function calculates which subset of categories to search based on the current weekday:

```
Today's weekday → Subset of categories to search → GitHub API
```

This ensures all categories are covered over the course of a week without exceeding rate limits.

Sources: [git_search.py:333-348]()

### Active vs. Inactive Classification

Repositories are classified as "active" or "inactive" based on commit history. The `get_repo_attributes_dict` function in `git_util.py` marks a repository as active if it has had a commit within the last two years, helping users focus on maintained repositories.

Sources: [git_util.py:41-67]()

### Category-Specific Thresholds

Search criteria are tuned for each category, with different minimum star thresholds. Categories with fewer repositories (like "Fixed Income") use lower thresholds to increase discovery chances, while popular categories (like "Courses") use higher thresholds to focus on quality resources.

Sources: [git_search.py:111-297]()

## Conclusion

The Data Collection System forms the foundation of the financial-machine-learning repository by systematically discovering and tracking relevant GitHub repositories. Through its automated search and status tracking processes, it maintains a comprehensive, up-to-date collection of financial machine learning resources that power the repository's other systems.

For information about how specific repository data is stored and structured, see [URL List Data Source](#2.1). For details on how repository status is tracked over time, see [Repository Status Tracking](#2.2).

---

