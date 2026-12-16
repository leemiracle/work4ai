<!-- source: DeepWiki mcp.deepwiki.com · repo replicraft/remade · page 5 Automation, Tooling and CI · fetched 2026-11-16 -->

# Automation, Tooling and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/frontend-test.yml](.github/workflows/frontend-test.yml)
- [.github/workflows/stats.yml](.github/workflows/stats.yml)
- [biome.jsonc](biome.jsonc)
- [docs/CI.md](docs/CI.md)

</details>



## Purpose and Scope

The `remade` codebase employs a comprehensive automation, tooling, and continuous integration (CI) architecture to maintain catalog data integrity, validate pull requests, refresh repository statistics, and run automated testing suites. This page provides a high-level overview of the Python scripts, GitHub Actions workflows, quality gates, and testing frameworks that govern the repository. 

For granular technical details, implementation specifics, and execution instructions, please refer to the dedicated child pages:
- [Python Scripts (scripts/)](#5.1)
- [GitHub Metadata Refresh](#5.2)
- [CI Workflows and Link Checking](#5.3)
- [Testing Strategy](#5.4)

Sources: [docs/CI.md:1-20]()

---

## Automation and CI Architecture

The automation layer coordinates tasks across multiple runtimes, including Python 3.14 via `uv` for catalog validation and statistics collection, Node.js 24 via `pnpm` for frontend building and testing, and Rust/Wasm toolchains for the backend Cloudflare Worker. Quality gates are enforced locally via `lefthook` commit hooks and `biome` linting, and remotely via GitHub Actions workflows [docs/CI.md:7-45]().

```mermaid
graph TD
    sub5["GitHub Actions Workflows"]
        wf_checks["checks.yml"] --> py_val["validate_catalog.py"]
        wf_stats["stats.yml"] --> py_stats["refresh_github_stats.py"]
        wf_frontend["frontend-test.yml"] --> pnpm_build["pnpm build & Vitest"]
        wf_backend["backend.yml"] --> cargo_test["Cargo test & Clippy"]
        wf_review["review-submissions.yml"] --> py_rev["review_submission.py"]
    sub_tool["Local & Hook Tooling"]
        lefthook["lefthook"] --> biome["Biome linter"]
        justfile["justfile"] --> py_tasks["just py::* recipes"]
    
    Sources: [docs/CI.md:15-39](), [.github/workflows/stats.yml:1-35]()
```

---

## 5.1 Python Scripts (`scripts/`)

Core data management, validation, link checking, policy enforcement, and PR review automation are implemented as Python scripts located in the `scripts/` directory [docs/CI.md:7-16](). These scripts rely on a pinned Python environment managed by `uv`, utilizing `ruff` for linting/formatting and `ty` for static type checking [docs/CI.md:11]().

For detailed information regarding catalog loaders, link extraction, validation logic, and the `pytest` suite, see [Python Scripts (scripts/)](#5.1).

Sources: [docs/CI.md:7-14]()

---

## 5.2 GitHub Metadata Refresh

To keep software project statistics (stars, forks, last commit dates) up to date without hitting runtime API limits, the repository maintains a cached metadata snapshot at `cache/github-metadata.json` [docs/CI.md:33](). The `.github/workflows/stats.yml` workflow runs daily or upon pushes to `main`, executing `scripts/refresh_github_stats.py` with GraphQL batching and Pydantic validation [docs/CI.md:33](), [.github/workflows/stats.yml:1-85](). Incremental updates use `--added-since` to target only newly introduced repositories [docs/CI.md:34]().

For detailed information on GraphQL alias batching, GitHub App token authentication, and incremental repository selection, see [GitHub Metadata Refresh](#5.2).

Sources: [docs/CI.md:33-34](), [.github/workflows/stats.yml:1-97]()

---

## 5.3 CI Workflows and Link Checking

GitHub Actions workflows govern continuous integration across different submission and review paths [docs/CI.md:15-34](). `checks.yml` validates catalog YAML schemas and relational integrity [docs/CI.md:15](); `frontend-test.yml` builds the Astro app and runs Vitest unit tests [docs/CI.md:17](); `backend.yml` validates the Rust Cloudflare Worker [docs/CI.md:19](); and `links.yml` / `links-weekly.yml` perform dead-link detection using `Lychee` [docs/CI.md:16,32](). Additionally, `review-submissions.yml` evaluates incoming catalog suggestions and project requests [docs/CI.md:23-28]().

For detailed descriptions of workflow triggers, Lychee configurations, and Biome/Lefthook gating rules, see [CI Workflows and Link Checking](#5.3).

Sources: [docs/CI.md:15-34](), [.github/workflows/frontend-test.yml:1-70]()

---

## 5.4 Testing Strategy

The testing strategy spans multiple validation layers, ensuring correctness from raw YAML content to compiled frontend output and backend logic [docs/CI.md:11-19](). Frontend verification includes Vitest unit tests, React component tests, and Playwright end-to-end tests [docs/CI.md:38](). Catalog validation uses parametrized `pytest` suites [docs/CI.md:13](), and build outputs are verified offline against internal links using Lychee [docs/CI.md:17]().

For details on test runners, offline link checks, and browser automation suites, see [Testing Strategy](#5.4).

Sources: [docs/CI.md:11-19,38]()

---

