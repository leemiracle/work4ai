<!-- source: DeepWiki mcp.deepwiki.com · repo SubmitGame/awesome-decomp-games · page 5 Automation & Operations · fetched 2026-11-16 -->

# Automation & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/refresh.yml](.github/workflows/refresh.yml)
- [scripts/enrich.py](scripts/enrich.py)
- [scripts/fetch_portsdr.py](scripts/fetch_portsdr.py)
- [scripts/fetch_unbaked.py](scripts/fetch_unbaked.py)
- [scripts/refresh](scripts/refresh)

</details>



This page covers the operational orchestration and scheduled automation workflows of `awesome-decomp-games`. The system relies on a daily automated execution loop (`scripts/refresh`) triggered via GitHub Actions (`.github/workflows/refresh.yml`) to fetch, enrich, rate, build, capture media, and commit updated datasets, readmes, and screenshot assets back into the repository. 

For deep technical details on specific operational facets, refer to the following child pages:
- [GitHub Actions refresh.yml](#5.1) — Daily workflow: secrets, dependencies, running `scripts/refresh --commit`, committing `data/`, `README.md`, and `screenshots/`.
- [Screenshot Asset Management](#5.2) — Naming conventions (`browser-*.jpg` vs `owner-repo.jpg`), mirrors, backups, and how screenshots map to data entries.

```mermaid
graph TD
    subgraph "Automation & Operations Space"
        GHA[".github/workflows/refresh.yml"] -->|triggers| REF["scripts/refresh"]
        REF -->|sources| FS["scripts/fetch_sources.sh"]
        REF -->|enrich| EN["scripts/enrich.py"]
        REF -->|build| BLD["scripts/build.py"]
        REF -->|media| MED["scripts/media.py"]
        REF -->|browser| BRW["scripts/browser_check.py"]
        REF -->|readme| RMD["scripts/gen_readme.py"]
        REF -->|commit| GIT["git commit & push"]
    end
```
Title: Automation Pipeline Architecture

Sources: `scripts/refresh:1-29`, `.github/workflows/refresh.yml:1-22`

---

## 5.1. GitHub Actions refresh.yml

The core orchestration of daily execution is handled by a scheduled GitHub Actions workflow defined in `.github/workflows/refresh.yml`. It runs automatically via a cron schedule or via manual dispatch, executing the main orchestration script `scripts/refresh` with the `--commit` flag [scripts/refresh:20-28, .github/workflows/refresh.yml:1-22].

For full implementation details, environment secrets configuration, and dependency management (`requests`, `Pillow`, `playwright`), see [GitHub Actions refresh.yml](#5.1).

Sources: `scripts/refresh:20-28`, `.github/workflows/refresh.yml:1-22`

---

## 5.2. Screenshot Asset Management

Visual assets are a critical component of the presentation layer, validating playability and visual fidelity for games and browser ports. The pipeline captures, processes, and stores screenshots within the `screenshots/` directory, associating them with corresponding game records.

For complete coverage of naming conventions (`browser-*.jpg` versus `owner-repo.jpg`), upstream mirrors, backup mechanisms, and asset mapping rules, see [Screenshot Asset Management](#5.2).

Sources: `scripts/refresh:14-17`

---

