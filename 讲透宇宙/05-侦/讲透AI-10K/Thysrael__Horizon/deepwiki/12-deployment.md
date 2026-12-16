<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 12 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/daily-summary.yml.disabled](.github/workflows/daily-summary.yml.disabled)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docs/extractors.md](docs/extractors.md)
- [scripts/daily-run.sh](scripts/daily-run.sh)

</details>



This page provides an overview of the mechanisms available for running Horizon on a schedule and publishing its output. Horizon supports three primary deployment modes: a **GitHub Actions workflow** for cloud-hosted execution, a **local shell script** for cron-based self-hosting, and a **Docker-based** containerized execution.

The `docs/` directory serves as the handoff point between the application layer and the static site. When the orchestrator runs, it writes summary files into `docs/`. The deployment mechanisms then publish the entire `docs/` tree to the `gh-pages` branch, which GitHub Pages renders as a Jekyll site.

---

## Deployment Architecture

The following diagram illustrates how different deployment drivers interact with the core Horizon application and the final hosting environment.

**Diagram: Deployment Drivers and the docs/ Handoff Point**

```mermaid
flowchart TD
    subgraph "Application Layer [Code Entity Space]"
        H["horizon CLI\n(src/main.py)"]
        SM["StorageManager\n(src/storage/manager.py)"]
        DOCS["docs/\nhorizon-DATE-LANG.md"]
        H --> SM
        SM -->|save_daily_summary| DOCS
    end

    subgraph "Cloud Deployment [.github/workflows/]"
        GHA["daily-summary.yml.disabled"]
        GHA -->|uv run horizon --hours 24| H
    end

    subgraph "Self-Hosted [scripts/]"
        SH["daily-run.sh"]
        SH -->|uv run horizon --hours 24| H
    end

    subgraph "Containerized [Docker]"
        DF["Dockerfile"]
        DC["docker-compose.yml"]
        DC --> DF
        DF -->|ENTRYPOINT| H
    end

    subgraph "Hosting [GitHub Pages]"
        GP["gh-pages branch"]
        SITE["https://thysrael.github.io/Horizon"]
        DOCS -.->|peaceiris/actions-gh-pages| GP
        DOCS -.->|git worktree push| GP
        GP --> SITE
    end
```

Sources: [.github/workflows/daily-summary.yml.disabled:1-60](), [scripts/daily-run.sh:1-48](), [Dockerfile:1-46](), [docker-compose.yml:1-17]()

---

## Comparison of Deployment Methods

| Attribute | GitHub Actions | Local Shell Script | Docker / Compose |
|---|---|---|---|
| **Primary File** | `daily-summary.yml.disabled` | `daily-run.sh` | `docker-compose.yml` |
| **Trigger** | `workflow_dispatch` / Cron | Host `cron` | `restart: "no"` (Manual/Cron) |
| **Default Window** | 24 Hours | 24 Hours | 24 Hours |
| **Dependency Tool** | `uv sync` | `uv sync --quiet` | `uv sync --frozen` |
| **Environment** | GitHub Ubuntu Runner | Local Linux/macOS | `python:3.11-slim` |
| **Publishing** | `peaceiris/actions-gh-pages` | `git worktree` | Manual/Volume Mount |

---

## GitHub Actions Workflow

The workflow in `.github/workflows/daily-summary.yml.disabled` is designed for zero-infrastructure deployment. It uses `astral-sh/setup-uv` to manage the environment [ .github/workflows/daily-summary.yml.disabled:25-29]() and `peaceiris/actions-gh-pages` to handle the publication of the `docs/` folder [ .github/workflows/daily-summary.yml.disabled:51-60]().

The workflow includes a `schedule` trigger (UTC based) and a `workflow_dispatch` for manual runs [ .github/workflows/daily-summary.yml.disabled:3-9](). It maps GitHub Secrets (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `HORIZON_WEBHOOK_URL`) to environment variables required by the application [ .github/workflows/daily-summary.yml.disabled:37-46]().

For details, see [GitHub Actions Workflow](#12.1).

Sources: [.github/workflows/daily-summary.yml.disabled:1-60]()

---

## Local Daily Script

The `scripts/daily-run.sh` script is intended for users running Horizon on their own servers via `cron` [ scripts/daily-run.sh:4](). It automates a four-phase pipeline:
1. **Sync**: Updates the local repository via `git pull --quiet origin main` [ scripts/daily-run.sh:17]().
2. **Environment**: Ensures dependencies are current via `uv sync --quiet` [ scripts/daily-run.sh:20]().
3. **Execution**: Runs `uv run horizon --hours 24` [ scripts/daily-run.sh:23]().
4. **Deployment**: Uses a temporary `git worktree` to push the contents of `docs/*` to the `gh-pages` branch without disrupting the current working directory [ scripts/daily-run.sh:28-45]().

For details, see [Local Daily Script](#12.2).

Sources: [scripts/daily-run.sh:1-48]()

---

## Docker Deployment

For containerized environments, Horizon provides a `Dockerfile` and a `docker-compose.yml` file. The `Dockerfile` uses `python:3.11-slim` and acquires the `uv` binary via a multi-stage copy [ Dockerfile:2-8](). It supports an `EXTRAS` build argument to install optional dependencies like `trafilatura` or `openbb` [ Dockerfile:18-30]().

The `docker-compose.yml` service mounts local `data` and `.env` files into the container [ docker-compose.yml:8-10](). It defaults to a 24-hour lookback window [ docker-compose.yml:16]().

For details, see [Docker Deployment](#12.3).

Sources: [Dockerfile:1-46](), [docker-compose.yml:1-17](), [.dockerignore:1-46]()

---

## The Handoff: `docs/` and Static Hosting

Regardless of the deployment method, the final output is written to the `docs/` directory. This directory is structured to be compatible with GitHub Pages:
* **Generated Summaries**: Markdown files are saved to `docs/` (e.g., `horizon-2023-10-27-en.md`).
* **Deployment Sync**: The `daily-run.sh` script copies `docs/*` to the `gh-pages` branch [ scripts/daily-run.sh:40]().
* **Persistence**: The GitHub Action uses `keep_files: true` to ensure historical summaries are not deleted during new deployments [ .github/workflows/daily-summary.yml.disabled:56]().

Sources: [.github/workflows/daily-summary.yml.disabled:51-60](), [scripts/daily-run.sh:39-45]()

---

