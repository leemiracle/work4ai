<!-- source: DeepWiki mcp.deepwiki.com · repo PrefectHQ/fastmcp · extra page Status Site and Backlog Dashboards · fetched 2026-11-19 -->

# Status Site and Backlog Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backlog-status.yml](.github/workflows/backlog-status.yml)
- [.github/workflows/maintenance-status.yml](.github/workflows/maintenance-status.yml)
- [scripts/backlog_status.py](scripts/backlog_status.py)
- [scripts/maintenance_status.py](scripts/maintenance_status.py)
- [scripts/public_triage.py](scripts/public_triage.py)
- [scripts/rank_issues.py](scripts/rank_issues.py)
- [status-site/README.md](status-site/README.md)
- [status-site/app.js](status-site/app.js)
- [status-site/index.html](status-site/index.html)
- [status-site/operations.css](status-site/operations.css)
- [status-site/operations.html](status-site/operations.html)
- [status-site/operations.js](status-site/operations.js)
- [status-site/style.css](status-site/style.css)
- [tests/test_backlog_status.py](tests/test_backlog_status.py)
- [tests/test_issue_ranking.py](tests/test_issue_ranking.py)
- [tests/test_maintenance_status.py](tests/test_maintenance_status.py)
- [tests/test_public_triage.py](tests/test_public_triage.py)
- [tests/test_status_refresh.cjs](tests/test_status_refresh.cjs)

</details>



## Purpose and Scope
This section documents the maintenance and backlog monitoring stack of FastMCP, residing in `scripts/`, `.github/workflows/`, and `status-site/`. This system automates the collection of GitHub repository activity, computes daily open/close outcomes, evaluates public triage leads and issue rankings, and publishes a static HTML/JS dashboard to GitHub Pages on the `status` branch.

Sources: [`status-site/README.md:1-13`](), [status-site/index.html:1-138]()

---

## 1. Backlog Status Collection Engine (`scripts/backlog_status.py`)
The backlog script queries GitHub via the `gh` CLI to build historical and live snapshots of open issues and pull requests without inferring closures from count deltas.

### Key Functions and Data Flow
- `fetch_items()`: Executes a paginated REST API call to retrieve all issues and pull requests, extracting attributes such as number, state, state reason, creation date, closure date, draft status, and pull request metadata [scripts/backlog_status.py:20-35].
- `newest_number()`: Fetches the single newest issue or pull request number to verify pagination completeness [scripts/backlog_status.py:37-50].
- `require_complete()`: Validates that the collected items contain the newest item number, raising a `RuntimeError` if pagination ended early [scripts/backlog_status.py:53-58].
- `sample()`: Computes point-in-time open counts for issues and pull requests given a specific timestamp (`at`) [scripts/backlog_status.py:78-91].
- `build()`: Aggregates historical samples, daily outcomes using `America/Chicago` timezone conversion [scripts/backlog_status.py:17], and recent event windows [scripts/backlog_status.py:94-153].

```mermaid
graph TD
    A["CLI Invocation / Main"] -->|Calls| B["scripts/backlog_status.py:newest_number"]
    A -->|Calls| C["scripts/backlog_status.py:fetch_items"]
    C -->|Paginated GH API| D[GitHub API REST]
    B -->|Check Completion| E["scripts/backlog_status.py:require_complete"]
    C -->|Parsed JSON Items| F["scripts/backlog_status.py:build"]
    F -->|Computes Daily Outcomes| G["America/Chicago Buckets"]
    F -->|Outputs JSON| H["backlog.json"]

    sub5["Sources: scripts/backlog_status.py:20-186"]
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [`scripts/backlog_status.py:20-186`]()

---

## 2. Public Triage Analysis (`scripts/public_triage.py`)
`scripts/public_triage.py` collects public review leads and inspects pull requests without relying on private judgments, model calls, or write credentials.

### Key Components and Logic
- `GitHubReadError`: Custom exception wrapping allowlisted diagnostics (timeout, invalid JSON, HTTP errors) without leaking raw stderr or credentials [scripts/public_triage.py:22-28].
- `github()`: Robust REST request helper with built-in retries, pagination slurp support, and status code extraction [scripts/public_triage.py:30-73].
- `review_binding()`: Validates triage app review markers against target PR numbers, commit SHAs, and body hashes [scripts/public_triage.py:84-101].
- `inspect_pr()`: Checks whether an open PR is eligible (non-draft, non-held), reads target branch baselines, and invokes `read_activity()` to analyze maintainer responses and review bindings [scripts/public_triage.py:113-152].

Sources: [`scripts/public_triage.py:22-179`]()

---

## 3. Issue Ranking and Scoring (`scripts/rank_issues.py`)
`scripts/rank_issues.py` prioritizes open issues for maintainer attention. 

### Scoring and Public Export Profiles
- **Private vs. Public Scoring**: Public scoring profiles exclude author reputation, cross-repository activity, and contributor-quality assessments before sorting [status-site/README.md:45].
- **Model Integration**: Scheduled main runs optionally invoke a language model (via `TYPESAFE_API_KEY`) for advanced issue assessments, strictly capped at ten assessments per run to prevent quota exhaustion [status-site/README.md:47].
- **Signals & Dismissals**: Computes penalties or boosts based on maintainer replies, assignment status, and explicit labels (e.g., `needs more info`, `duplicate`) [tests/test_issue_ranking.py:102-154].

Sources: [`status-site/README.md:45-47`][tests/test_issue_ranking.py:1-195]()

---

## 4. GitHub Actions Maintenance Workflows
Automation runs via two primary GitHub Actions workflows triggered on schedule, manual dispatch, or path updates.

### Workflow Architectures
1. **Maintenance Status (`maintenance-status.yml`)**: Runs twice daily (1 PM and 9 PM UTC) or on manual dispatch. It executes `scripts/rank_issues.py` and `scripts/maintenance_status.py`, uploading artifacts to be published on the `status` branch by a serialized publish job [.github/workflows/maintenance-status.yml:1-106].
2. **Backlog History (`backlog-status.yml`)**: Runs half-hourly (`7,37 * * * *`). It executes `scripts/backlog_status.py` and `scripts/public_triage.py`, validates dashboard refresh ordering via Node tests (`tests/test_status_refresh.cjs`), and commits updates to `backlog.json` and `triage.json` on the `status` branch [.github/workflows/backlog-status.yml:1-130].

```mermaid
graph TD
    A["Cron / Dispatch / PR"] -->|Triggers| B[".github/workflows/backlog-status.yml"]
    B -->|Build Job| C["scripts/backlog_status.py"]
    B -->|Triage Job| D["scripts/public_triage.py"]
    B -->|Test Job| E["tests/test_status_refresh.cjs"]
    C -->|Artifact: backlog.json| F["Publish Job"]
    D -->|Artifact: triage.json| G["Publish Triage Job"]
    F -->|Git Push| H["status Branch"]
    G -->|Git Push| H

    sub5["Sources: .github/workflows/backlog-status.yml:1-130"]
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [`.github/workflows/backlog-status.yml:1-130`][.github/workflows/maintenance-status.yml:1-105]()

---

## 5. Static Dashboard Frontend (`status-site/`)
The static dashboard is served directly from the `status` branch via GitHub Pages or local preview servers (`python -m http.server`) [status-site/README.md:3-33].

### Client Architecture (`status-site/app.js`)
- **Data Fetching**: Automatically detects environment. On `prefecthq.github.io`, it reads directly from raw GitHub URLs (`raw.githubusercontent.com/PrefectHQ/fastmcp/status/...`) to avoid Pages rebuild lags; otherwise, it fetches relative JSON files [status-site/app.js:2-9].
- **Keyboard and Pointer Interactions**: `interactions()` attaches pointer move, click, focus, and keydown listeners supporting arrow keys (`ArrowLeft`, `ArrowRight`, `Home`, `End`), `Enter`, and spacebar inspection of historical snapshots and activity days [status-site/app.js:110-144].
- **Freshness Control**: `tests/test_status_refresh.cjs` verifies that older successful or failed responses cannot overwrite newer refreshes, ensuring strict data monotonicity [tests/test_status_refresh.cjs:92-135].

```mermaid
graph TD
    A["status-site/index.html"] -->|Loads| B["status-site/app.js"]
    B -->|Fetches DATA_URL| C["backlog.json"]
    B -->|Fetches TRIAGE_URL| D["triage.json"]
    B -->|Renders SVG Charts| E["chartFrame / backlog / interactions"]
    E -->|User Input: Arrow Keys / Pointer| F["Readout & Detail DOM Update"]

    sub5["Sources: status-site/app.js:1-215, status-site/index.html:1-138"]
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
```
Sources: [`status-site/README.md:1-64`][status-site/app.js:1-215][status-site/index.html:1-138][tests/test_status_refresh.cjs:1-185]()

---

