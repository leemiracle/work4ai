# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [POLICY.md](POLICY.md)
- [README.md](README.md)
- [apps/frontend/remade-wiki/src/layouts/Layout.astro](apps/frontend/remade-wiki/src/layouts/Layout.astro)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CATALOG.md](docs/CATALOG.md)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/PLAN.md](docs/PLAN.md)
- [docs/PROJECT_REQUESTS.md](docs/PROJECT_REQUESTS.md)
- [docs/images/homepage.png](docs/images/homepage.png)

</details>



Remade (`remade.wiki`) is a community-curated, statically generated reference directory of independently developed, open-source software reimplementations [README.md:1-14](). Its primary focus is indexing software whose original implementation is proprietary or otherwise not released as open source, providing users with a reliable way to discover faithful alternatives, track compatibility, and follow unfulfilled project requests [POLICY.md:9-17]().

---

## High-Level Architecture

The Remade codebase is structured as a monorepo combining a static Astro-based frontend, a stateless/stateful Rust Cloudflare Worker backend for authentication and community interactions, a Git-backed YAML content catalog, and Python-based automation and validation tools [docs/ARCHITECTURE.md:12-14]().

### System Architecture Diagram

The following diagram maps high-level system components to their concrete code entities and execution environments:

```mermaid
graph TD
    Client["User Browser"] -->|Static Assets & Pages| Astro["Astro Frontend apps/frontend/remade-wiki/"]
    Client -->|OAuth / API requests| Worker["Rust Worker apps/backend/remade-api/"]
    Worker -->|State persistence| D1["Cloudflare D1 Database"]
    Git["Git Catalog apps/frontend/remade-wiki/src/content/catalog/"] -->|Build input| Loader["Valibot Loaders apps/frontend/remade-wiki/src/lib/catalog.ts"]
    Loader -->|Validated records| Astro
    Python["Python Tooling scripts/"] -->|CI Validation & Metadata| Git
```

Sources: `docs/ARCHITECTURE.md:12-20`, `apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77`

### Data Pipeline and Build Flow

Catalog entries are submitted via pull requests, validated statically, enriched with cached GitHub repository metrics, and compiled into fully static HTML files and a Pagefind search index [docs/ARCHITECTURE.md:22-50]().

```mermaid
graph TD
    PR["Pull Request YAML"] -->|Validation Check| Script["Python Scripts scripts/validate_catalog.py"]
    Script -->|Merge to main| GitStore["Git Repository"]
    GitStore -->|Build Input| Schemas["Valibot Schemas apps/frontend/remade-wiki/src/lib/schemas.ts"]
    Schemas -->|Parsed Data| AstroBuild["Astro Static Build"]
    Cache["cache/github-metadata.json"] -->|Repository Stats| AstroBuild
    AstroBuild -->|Static Output| Output["Static Routes src/pages/ & /data/catalog.json"]
```

Sources: `docs/CATALOG.md:20-23`, `docs/ARCHITECTURE.md:22-50`

---

## Repository Layout and Sub-Projects

The repository is organized into distinct sub-projects managed via a root `pnpm` workspace [docs/ARCHITECTURE.md:12-14]():

- **`apps/frontend/remade-wiki/`**: The Astro static site, React components, Tailwind styling, and catalog content [docs/ARCHITECTURE.md:12-14]().
- **`apps/backend/remade-api/`**: The Rust Cloudflare Worker handling GitHub/Discord OAuth flows, sessions, and request upvotes/builder counters [AGENTS.md:39]().
- **`scripts/`**: Python automation scripts for catalog validation, link-checking orchestration, and GitHub metadata harvesting [docs/ARCHITECTURE.md:12-14]().
- **`cache/`**: Contains `github-metadata.json`, serving as a build-time cache for stargazers, forks, and repository states [docs/ARCHITECTURE.md:12-14]().

For detailed instructions on setting up the monorepo, running local development commands, and understanding workspace tooling like `justfile` and Biome, see [Getting Started and Repo Layout](#1.1).

Sources: `docs/ARCHITECTURE.md:12-20`, `AGENTS.md:17-39`

---

## Contributing and Governance

Remade relies on strict editorial rules and transparent pull-request workflows to maintain data integrity [POLICY.md:9-17](). Contributions must satisfy independence guidelines, licensing requirements, and accurate documentation standards [POLICY.md:9-17]().

For detailed workflows on submitting catalog entries, configuring agent rules via `AGENTS.md`, adhering to `POLICY.md` eligibility boundaries, and navigating review cycles, see [Contributing and Policy](#1.2).

Sources: `POLICY.md:9-17`, `CONTRIBUTING.md:1-15`

---

# Page: Getting Started and Repo Layout

# Getting Started and Repo Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [justfile](justfile)
- [lefthook.yml](lefthook.yml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/pyproject.toml](scripts/pyproject.toml)
- [scripts/tests/conftest.py](scripts/tests/conftest.py)
- [scripts/tests/test_review_submission.py](scripts/tests/test_review_submission.py)
- [scripts/uv.lock](scripts/uv.lock)

</details>



## Purpose and Scope
This page details the monorepo architecture, workspace topology, task execution recipes, quality gates, and local development setup for the Remade project (`remade.wiki`). It covers how the codebase is partitioned across frontend, backend, validation tooling, and documentation directories, alongside the tooling configuration (`pnpm`, `just`, `lefthook`, `Biome`, and `uv`) required to build, test, and maintain the platform.

Sources: [package.json:1-30](), [pnpm-workspace.yaml:1-7](), [justfile:1-58]()

---

## Monorepo Layout and Directory Structure

The repository is organized as a monorepo that houses the static Astro wiki frontend, the Rust Cloudflare Worker authentication and API backend, Python catalog validation scripts, documentation, and cached artifacts.

```mermaid
graph TD
        Root["RepositoryRoot"] --> Frontend["apps/frontend/remade-wiki"]
        Root --> Backend["apps/backend/remade-api"]
        Root --> Scripts["scripts"]
        Root --> Workspace["pnpm-workspace.yaml"]
        Root --> TaskRunner["justfile"]
        Root --> Hooks["lefthook.yml"]

        Frontend --> AstroSrc["src/content/catalog"]
        Backend --> RustSrc["src/auth.rs, session.rs"]
        Scripts --> PySrc["catalog.py, validate_catalog.py"]

        subgraph CodeEntitySpace
            Frontend
            Backend
            Scripts
            Workspace
            TaskRunner
            Hooks
        end
    ```

*   `apps/frontend/remade-wiki`: The Astro-based static documentation wiki, featuring React islands, Tailwind styling, and Pagefind search indexing.
*   `apps/backend/remade-api`: A Rust-based Cloudflare Worker handling OAuth flows, session storage, and request upvotes backed by Cloudflare D1.
*   `scripts/`: Python tooling (managed via `uv`) responsible for catalog validation, link checking, GitHub metadata synchronization, and PR submission reviews.
*   `docs/`: Additional architecture notes, audit reports, and curation guidelines.
*   `cache/`: Generated metadata and build artifacts excluded from version control.

Sources: [.gitignore:1-48](), [pnpm-workspace.yaml:1-3](), [justfile:5-6]()

---

## Workspace Management and Package Execution

Package management across JavaScript components is governed by `pnpm` workspaces [pnpm-workspace.yaml:1-3](). The root `package.json` declares private monorepo status [package.json:2-3](), sets the required `pnpm` package manager version to `12.10.1` [package.json:5](), and enforces Node.js `>=22.12.0` [package.json:7]().

Root-level scripts filter execution down to workspace packages, such as starting the frontend development server or running test suites [package.json:9-22](). The workspace configuration explicitly includes the frontend application while declaring build permissions for dependencies like `esbuild`, `lefthook`, and `workerd` [pnpm-workspace.yaml:1-7]().

Sources: [package.json:1-30](), [pnpm-workspace.yaml:1-7]()

---

## Task Runner Recipes (`justfile`)

The repository uses `just` as a command runner. The root `justfile` acts as a facade, exposing recipes that wrap root-level package scripts and delegating sub-namespaces to modular `justfile` files located in `scripts/justfile` and `apps/backend/remade-api/justfile` [justfile:5-6]().

```mermaid
graph TD
        UserInvocation["just dev"] --> RootJust["justfile:dev"]
        RootInvocation["just test"] --> RootTest["justfile:test"]
        PythonMod["scripts/justfile"] --> PyTools["catalog.py and validation scripts"]
        BackendMod["apps/backend/remade-api/justfile"] --> RustWorker["Wasm build and wrangler deploy"]

        RootJust -->|Calls| PnpmDev["pnpm dev"]
        RootTest -->|Calls| PnpmTest["pnpm test"]

        subgraph CodeEntitySpace
            RootJust
            RootTest
            PythonMod
            BackendMod
            PnpmDev
            PnpmTest
        end
    ```

Key recipes available at the repository root include:
*   `just dev *args`: Starts the Astro development server via `pnpm dev` [justfile:12-14]().
*   `just build *args`: Builds the static site bundle and generates the Pagefind search index [justfile:16-18]().
*   `just test`: Executes all frontend test suites including unit, component, E2E, and auth integration [justfile:36-38]().
*   `just hooks-install`: Installs or refreshes local git commit hooks via Lefthook [justfile:56-58]().

Sources: [justfile:1-58]()

---

## Quality Gates, Formatting, and Git Hooks

Code quality, formatting, and type-safety are enforced via automated pre-commit hooks configured in `lefthook.yml` [lefthook.yml:1-18](). When developers commit changes, Lefthook executes parallel linters across staged files, automatically staging any formatting fixes [lefthook.yml:1-15]().

1.  **Frontend Staged Checks**: Runs `@biomejs/biome` with auto-write enabled across matching JavaScript, TypeScript, JSON, CSS, HTML, and Astro files [lefthook.yml:6-9]().
2.  **Python Staged Checks**: Executes `ruff check --fix` and `ruff format` on files within `scripts/` [lefthook.yml:11-14]().
3.  **Python Type Checking**: Runs `ty check --project scripts` to verify static typing constraints [lefthook.yml:16-18]().

The Biome formatter and linter configurations ensure uniform code style across component structures without requiring manual formatting sweeps.

Sources: [lefthook.yml:1-18](), [scripts/pyproject.toml:35-43]()

---

## Local Development Commands

To set up and run the local development environment, execute the following workflow:

| Task | Command | Description |
| :--- | :--- | :--- |
| **Install Dependencies** | `pnpm install` | Installs root and workspace Node dependencies. |
| **Setup Hooks** | `just hooks-install` | Configures Lefthook pre-commit git hooks [justfile:56-58](). |
| **Run Dev Server** | `just dev` | Launches the Astro local development server [justfile:12-14](). |
| **Build Site** | `just build` | Generates the static production distribution and search index [justfile:16-18](). |
| **Run Tests** | `just test` | Executes frontend Vitest and component test suites [justfile:36-38](). |

Sources: [package.json:9-22](), [justfile:1-58]()

---

# Page: Contributing and Policy

# Contributing and Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/catalog-suggestion.yml](.github/ISSUE_TEMPLATE/catalog-suggestion.yml)
- [.github/ISSUE_TEMPLATE/project-request.yml](.github/ISSUE_TEMPLATE/project-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [POLICY.md](POLICY.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CATALOG.md](docs/CATALOG.md)
- [docs/PLAN.md](docs/PLAN.md)
- [scripts/check_pr_policy.py](scripts/check_pr_policy.py)
- [scripts/review_submission.py](scripts/review_submission.py)
- [scripts/validate_catalog.py](scripts/validate_catalog.py)

</details>



## Purpose and Scope
This page defines the contribution lifecycle, submission policies, automated verification scripts, and governance rules for the Remade repository. It covers the engineering standards outlined in `AGENTS.md`, the eligibility requirements in `POLICY.md`, issue/PR template structures, repository ownership controls via `.github/CODEOWNERS`, and the programmatic validation workflow executed by Python scripts in `scripts/`.

Sources: `[AGENTS.md:1-16](), [POLICY.md:1-10](), [.github/CODEOWNERS:1-3]()`

---

## 1. AGENTS.md Conventions and Engineering Rules

The fast-start guide for coding agents and contributors is maintained in `AGENTS.md`. It mandates engineering standards, commit conventions, and architectural boundaries across the monorepo.

Contributors and automated agents must adhere to strict guidelines:
- **Commit Structure:** Split changes into small, logical, conventional commits. Keep feature or schema changes coupled with necessary data migrations, tests, and documentation `[AGENTS.md:30-32]()`.
- **Git Pull Discipline:** For the first local commit in a batch, run `git pull --ff-only && git add <explicit file paths> && git commit -m "<message>"`. Subsequent commits use direct staging and commits without pulling `[AGENTS.md:33]()`.
- **Stack:** Astro + React + strict TypeScript + Tailwind CSS, generating static HTML assets `[AGENTS.md:34]()`.
- **Dependency Management:** Use `pnpm` exclusively. Commit `pnpm-lock.yaml` and specify an exact `packageManager` field in `package.json` `[AGENTS.md:35]()`.
- **Publishing Workflow:** Approved pull requests represent the publishing mechanism. Merge equals publish; close equals decline `[AGENTS.md:39]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ContributorPullRequest"] --> B["PolicyCheck"]
        B --> C["MaintainerReview"]
    end
    subgraph "CodeEntitySpace"
        C --> D["scripts/check_pr_policy.py"]
        D --> E["scripts/validate_catalog.py"]
        E --> F["apps/frontend/remade-wiki/src/content/catalog/"]
    end
    style A bold
    style F bold
```
*Diagram 1: Natural Language to Code Entity Space Mapping for Contribution Workflow*

Sources: `[AGENTS.md:30-47]()`

---

## 2. POLICY.md Inclusion Rules and Submission Standards

`POLICY.md` establishes the criteria for project inclusion, supporting tools, and unfulfilled software requests.

A qualifying submission must satisfy all of the following conditions:
1. **Identifiable Original:** Targets a specific software product, interface, protocol, or subsystem with a credible reference URL `[POLICY.md:13]()`.
2. **Independent Implementation:** Authoritatively independently authored without leaked, stolen, or unauthorized source code, binaries, or copyrighted assets `[POLICY.md:14]()`.
3. **Faithful Reimplementation Goal:** Aims to reproduce observable behavior, compatibility, file formats, or interfaces `[POLICY.md:15]()`.
4. **Public Source and Licensing:** Publicly accessible, normally under an open-source license. Unlicensed projects are recorded as `license: Unlicensed` but are not represented as open source `[POLICY.md:16]()`.
5. **Current Catalog Scope:** Focuses on reimplementations of software whose original implementation is proprietary (not open source). Open-source rewrites require explicit maintainer approval and a source comment noting the exception `[POLICY.md:17]()`.
6. **Honest Documentation:** Accurate description of scope and limitations without inflated claims or unverified clean-room processes `[POLICY.md:18]()`.

### Supporting Tools and Project Requests
Add-ons such as launchers, integrations, and workflow helpers live under `apps/frontend/remade-wiki/src/content/catalog/tools/`. They must reference indexed projects or suites but do not count as reimplementations or fulfill Project Requests `[POLICY.md:37-41]()`. Project Requests (`requests/`) specify unfulfilled software targets and are purged upon indexing a matching project `[POLICY.md:51-54]()`.

Sources: `[POLICY.md:9-54](), [CONTRIBUTING.md:35-38]()`

---

## 3. Pull Request Templates, Issue Forms, and CODEOWNERS

Submissions are guided by structured templates and repository ownership boundaries.

### Pull Request & Issue Templates
- **Pull Request Template (`.github/PULL_REQUEST_TEMPLATE.md`):** Requires contributors to check contribution types, summarize changes, verify factual accuracy, and explicitly acknowledge the `POLICY.md` guidelines `[.github/PULL_REQUEST_TEMPLATE.md:1-30]()`.
- **Project Request Form (`.github/ISSUE_TEMPLATE/project-request.yml`):** Gathers software name, description, and reasoning for unfulfilled reimplementations without requiring code repositories `[.github/ISSUE_TEMPLATE/project-request.yml:1-44]()`.
- **Catalog Suggestion Form:** Validates repository URLs and basic metadata before maintainer ingestion `[CONTRIBUTING.md:17-20]()`.

### CODEOWNERS
Repository governance is managed through `.github/CODEOWNERS`:
- Global default review falls on `@PixelSoftwareStudios` `[.github/CODEOWNERS:1-2]()`.
- Editorial control over featured manifests (`apps/frontend/remade-wiki/src/content/catalog/featured.yaml`) is assigned to `@replicraft/maintainers` `[.github/CODEOWNERS:3]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CatalogSuggestionIssue"] --> B["ProjectRequestIssue"]
        B --> C["PullRequestSubmission"]
    end
    subgraph "CodeEntitySpace"
        C --> D[".github/PULL_REQUEST_TEMPLATE.md"]
        D --> E[".github/CODEOWNERS"]
        E --> F["apps/frontend/remade-wiki/src/content/catalog/featured.yaml"]
    end
    style A bold
    style F bold
```
*Diagram 2: Governance Structure Mapping from Issues to Code Entities*

Sources: `[.github/CODEOWNERS:1-3](), [.github/PULL_REQUEST_TEMPLATE.md:1-30](), [.github/ISSUE_TEMPLATE/project-request.yml:1-44]()`

---

## 4. Submission Review and Validation Flow

Automated validation scripts enforce data integrity and policy adherence across all pull requests prior to merging.

### Key Python Validation Modules
- **`scripts/check_pr_policy.py`:** Parses `GITHUB_EVENT_PATH` JSON payloads to verify that the mandatory markdown checkbox confirming `POLICY.md` adherence is checked `[scripts/check_pr_policy.py:13-26]().`
- **`scripts/validate_catalog.py`:** Invokes `collect()` from `scripts/catalog.py` to validate schemas, unique slugs, URLs, vendor integrity, and duplicate restrictions across all YAML collections `[scripts/validate_catalog.py:10-21]()`.
- **`scripts/review_submission.py`:** Parses structured GitHub Issue Forms (`catalog-suggestion`, `project-request`), normalizes repository URLs via `normalized_repo_url()`, and performs security checks against untrusted issue bodies `[scripts/review_submission.py:47-92]()`.

Sources: `[scripts/check_pr_policy.py:1-30](), [scripts/validate_catalog.py:1-25](), [scripts/review_submission.py:1-92]()`

---

# Page: Catalog Data Model

# Catalog Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [POLICY.md](POLICY.md)
- [apps/frontend/remade-wiki/src/content/catalog/originals.yaml](apps/frontend/remade-wiki/src/content/catalog/originals.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/etchedpixels/fuzix.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/etchedpixels/fuzix.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/exonerv-pec/exomyth.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/exonerv-pec/exomyth.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/fdos/freedos.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/fdos/freedos.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/gavindi/lookout.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/gavindi/lookout.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/sadacraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/sadacraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/rafaelmendes1407/crabcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/rafaelmendes1407/crabcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/metriccraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/metriccraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/intuit/turbotax.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/intuit/turbotax.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/synology/synology-dsm.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/synology/synology-dsm.yaml)
- [apps/frontend/remade-wiki/src/lib/catalog-export.ts](apps/frontend/remade-wiki/src/lib/catalog-export.ts)
- [apps/frontend/remade-wiki/src/lib/schemas.ts](apps/frontend/remade-wiki/src/lib/schemas.ts)
- [apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts](apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts)
- [apps/frontend/remade-wiki/tests/unit/discord.test.ts](apps/frontend/remade-wiki/tests/unit/discord.test.ts)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CATALOG.md](docs/CATALOG.md)
- [docs/PLAN.md](docs/PLAN.md)
- [docs/audits/2026-11-02-zomello.json](docs/audits/2026-11-02-zomello.json)
- [docs/examples/catalog/projects/project.yaml](docs/examples/catalog/projects/project.yaml)
- [docs/examples/catalog/requests/request.yaml](docs/examples/catalog/requests/request.yaml)
- [scripts/tests/test_discord.py](scripts/tests/test_discord.py)

</details>



## Purpose and Scope

The Remade catalog data model defines the canonical structure, relationships, and validation rules for all indexed software records, target originals, supporting tools, suites, community requests, and editorial features. The entire catalog is stored as plain YAML text files within the repository (`apps/frontend/remade-wiki/src/content/catalog/`) [docs/CATALOG.md:6-12], functioning as the single source of truth for the statically generated Astro frontend [docs/ARCHITECTURE.md:2]. 

This page provides a high-level overview of how record types reference one another and coordinate during static compilation. For granular schemas, real-world examples, validation rules, and export contracts, refer to the child pages:
- [Originals and Project Records](#2.1)
- [Tools and Suites](#2.2)
- [Project Requests](#2.3)
- [Schema Validation and Catalog Export](#2.4)

---

## High-Level Catalog Architecture

The content catalog connects multiple distinct entities: **Originals** (proprietary targets), **Projects** (independent reimplementations), **Tools** (add-ons and extensions), **Suites** (grouped project collections), **Requests** (unfulfilled targets), and **Featured** manifests [docs/CATALOG.md:6-12]. 

```mermaid
graph TD
    subgraph "Catalog Source Space"
        O["originals.yaml"] -->|Target Slug| P["projects/<user>/<slug>.yaml"]
        V["vendors.yaml"] -->|Vendor Slug| O
        F["featured.yaml"] -->|Order Index| P
        S["suites.yaml / Inline"] -->|Groups| T["tools/<user>/<slug>.yaml"]
        R["requests/<vendor>/<slug>.yaml"] -->|Unfulfilled Target| O
    end

    subgraph "Code Entity Space"
        O -->|Validated by| OS["originalSchema apps/frontend/remade-wiki/src/lib/schemas.ts:145-152"]
        P -->|Validated by| PS["projectSchema apps/frontend/remade-wiki/src/lib/schemas.ts:153-192"]
        T -->|Validated by| TS["toolSchema apps/frontend/remade-wiki/src/lib/schemas.ts:209-227"]
        R -->|Validated by| RS["requestSchema apps/frontend/remade-wiki/src/lib/schemas.ts:228-244"]
    end
```
*Figure 1: Catalog entity relationships mapping content files to Valibot code schemas.*

**Sources:** `docs/CATALOG.md:6-12`, `apps/frontend/remade-wiki/src/lib/schemas.ts:145-244`

---

## 2.1 Originals and Project Records

Original software definitions reside in a shared canonical file (`originals.yaml`) [docs/CATALOG.md:7], establishing stable slugs, vendors [docs/CATALOG.md:42], categories, and brand aliases. Independent reimplementations are organized under author-namespaced folders (`projects/<github-user>/<slug>.yaml`) [docs/CATALOG.md:10] and reference one or more target originals via their `originals` array [docs/CATALOG.md:18]. 

For comprehensive schema definitions, vendor attribution rules, and real examples from standalone projects and the craft suite, see [Originals and Project Records](#2.1).

**Sources:** `docs/CATALOG.md:7-18`, `docs/CATALOG.md:42`

---

## 2.2 Tools and Suites

Supporting tools (`tools/<github-user>/<slug>.yaml`) [docs/CATALOG.md:11] extend or integrate with indexed projects rather than acting as full reimplementations [POLICY.md:39]. Suites group multiple projects together to simplify cross-referencing and tool targeting [docs/ARCHITECTURE.md:51]. 

For details on tool-to-project resolution rules, suite hierarchies, and Android builder/launcher specifications, see [Tools and Suites](#2.2).

**Sources:** `docs/CATALOG.md:11`, `docs/ARCHITECTURE.md:51`, `POLICY.md:39`

---

## 2.3 Project Requests

Community requests for unfulfilled software are tracked under `requests/<vendor>/<original-slug>.yaml` [docs/CATALOG.md:12]. These records document desired behavior, rationale, and naming suggestions without implying existing implementations [POLICY.md:53]. When an eligible project is indexed for a requested target, the corresponding request is fulfilled and removed [CONTRIBUTING.md:31].

For request categories, fulfillment lifecycle rules, and folder structure guidelines, see [Project Requests](#2.3).

**Sources:** `docs/CATALOG.md:12`, `POLICY.md:53`, `CONTRIBUTING.md:31`

---

## 2.4 Schema Validation and Catalog Export

Catalog integrity is enforced at build-time using strict Valibot schemas defined in `apps/frontend/remade-wiki/src/lib/schemas.ts` [apps/frontend/remade-wiki/src/lib/schemas.ts:1-260] and custom Python validation scripts [docs/CATALOG.md:22]. Validated records are loaded, checked for cross-reference consistency, enriched with Git history (such as added dates), and exported into public JSON endpoints (`/data/catalog.json` and `/data/requests.json`) [docs/ARCHITECTURE.md:39-40].

```mermaid
graph TD
    subgraph "Validation & Export Pipeline"
        YAML["YAML Content Files apps/frontend/remade-wiki/src/content/catalog/"] -->|Loaded by| Loader["Catalog Loader apps/frontend/remade-wiki/src/lib/catalog.ts"]
        Loader -->|Checked by| Validator["Valibot schemas apps/frontend/remade-wiki/src/lib/schemas.ts:1-260"]
        Validator -->|Integrity OK| Builder["Static Astro Build apps/frontend/remade-wiki/"]
        Builder -->|Exports| JSON["Public Exports /data/catalog.json & /data/requests.json"]
    end
```
*Figure 2: Validation flow from raw catalog files through Valibot schemas to public JSON artifacts.*

For details on Valibot schema constraints, catalog loaders, and JSON export schemas (v2), see [Schema Validation and Catalog Export](#2.4).

**Sources:** `apps/frontend/remade-wiki/src/lib/schemas.ts:1-260`, `docs/CATALOG.md:22`, `docs/ARCHITECTURE.md:39-40`

---

# Page: Originals and Project Records

# Originals and Project Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/content/catalog/projects/asad-albadi/pixelcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/asad-albadi/pixelcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/calla-ji/materialcreator.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/calla-ji/materialcreator.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/charles-hood/diagramcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/charles-hood/diagramcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/crisprintsstuff/oxybrush.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/crisprintsstuff/oxybrush.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/cutwire-studios/drift.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/cutwire-studios/drift.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/debpalash/voicestudio.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/debpalash/voicestudio.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/eklonofficial/vice.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/eklonofficial/vice.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/emmertex/lightcraft-classic.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/emmertex/lightcraft-classic.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/epell-development/radiomaster.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/epell-development/radiomaster.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/hasanmajid/open-note.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/hasanmajid/open-note.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/hungry-detective/downloadcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/hungry-detective/downloadcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/jxck-s/dashcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/jxck-s/dashcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/marshallnickolauson/screencraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/marshallnickolauson/screencraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/mikeverx/breezecad.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/mikeverx/breezecad.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/mitcad/mitcad.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/mitcad/mitcad.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/matcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/matcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/pireel/pireel.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/pireel/pireel.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/rational-boxes/reviera.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/rational-boxes/reviera.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/cadcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/cadcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/deckcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/deckcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/designcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/designcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/effectcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/effectcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/figcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/figcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/filmcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/filmcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/gridcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/gridcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/pdfcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/pdfcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/photocraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/photocraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/soundcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/soundcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/vectorcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/vectorcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/wordcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/wordcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/vineetpadia/openrevu.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/vineetpadia/openrevu.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/webadderallorg/recordly.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/webadderallorg/recordly.yaml)

</details>



## Purpose and Scope

This page documents the data structures and schema definitions for software originals and open-source project records within the `remade.wiki` catalog. The content layer relies on structured YAML files located under the content directory (`apps/frontend/remade-wiki/src/content/catalog/`). Specifically, `originals.yaml` defines the proprietary software targets being reimplemented, while individual files under `projects/<user>/<slug>.yaml` catalog open-source reimplementations, detailing their repository links, target originals, platform support, status tiers, compatibility ratings, and UI screenshots.

---

## 1. The `originals.yaml` Schema

The `originals.yaml` file acts as the primary registry for proprietary software applications, defining the baseline targets that open-source projects aim to reimplement. Each entry maps a proprietary tool to a standardized metadata block.

The schema for entries within `originals.yaml` requires the following fields:
* `slug`: A unique URL-safe identifier for the original software (e.g., `marvelous-designer`, `autodesk-fusion`).
* `vendor`: The corporate entity or creator of the proprietary software (e.g., `Autodesk`, `Adobe`).
* `category`: The functional domain of the software (e.g., `creative`, `engineering`, `productivity`).
* `aliases`: An optional array of alternative names or abbreviations used in the industry.

These definitions are parsed and validated by schema validation routines defined in code to ensure referential integrity when project records reference them via their slugs.

Sources:
- `apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:1-20` ()

---

## 2. Project Records Schema (`projects/<user>/<slug>.yaml`)

Project records live in nested directories corresponding to their GitHub maintainer username and project slug: `projects/<user>/<slug>.yaml`. Each file fully describes an open-source reimplementation effort.

### Core Schema Fields
* `slug`: URL-safe identifier matching the filename (`clothcraft`, `solidcraft`, `lightcraft`).
* `name`: Human-readable display name of the project (`ClothCraft`, `SolidCraft`, `LightCraft`).
* `authors`: Array of maintainer or organization handles (`[erythrofr]`, `[storytold]`).
* `repository`: Canonical URL to the source code repository (e.g., `https://github.com/erythrofr/ClothCraft`).
* `browser_url`: Optional web deployment or playground link (e.g., `https://playground.daijro.dev/head/clothcraft/`).
* `originals`: Array of target original slugs this project reimplements (referencing entries in `originals.yaml`).
* `category`: Broad functional classification matching the original's domain (`creative`, `engineering`, `productivity`).
* `languages`: Implementation languages used (`[Rust]`).
* `platforms`: Supported operating systems and environments (`[Windows, Web, Linux, macOS, FreeBSD]`).
* `status`: Development maturity tier (e.g., `alpha`, `experimental`, `beta`, `stable`).
* `compatibility`: Functional parity tier relative to the target (e.g., `targeting`, `partial`, `full`).
* `summary`: One-sentence summary string describing the tool's focus.
* `description`: Detailed paragraph outlining features, architecture, and workflow scope.
* `license`: Licensing terms (`MIT`, `MIT OR Apache-2.0`).
* `docs`: URL to documentation or README.
* `limitations`: Explicit text detailing known gaps, unverified claims, or missing features.
* `screenshots`: Array of screenshot objects containing `src` (image URL) and `alt` (description string).

```mermaid
graph TD
    A["ProjectsYamlDirectory"] --> B["ProjectFileValidation"]
    B --> C["ValibotSchemaParsers"]
    C --> D["SlugUniquenessCheck"]
    C --> E["OriginalsReferenceCheck"]
    
    subgraph "Project Record Fields"
        F["repository"]
        G["originals"]
        H["platforms"]
        I["status"]
        J["compatibility"]
        K["screenshots"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    C --> K
```

Sources:
- `apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:1-20` ()
- `apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:1-25` ()
- `apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml:1-27` ()

---

## 3. Real Examples from Craft-Suite and Standalone Projects

The catalog includes both standalone community prototypes and coordinated suites of applications (such as the ArtCraft suite).

### Standalone Creative Prototype: ClothCraft
`ClothCraft` is an independent garment-editor and cloth-simulation prototype developed by `erythrofr`. It targets `marvelous-designer` and `clo3d`.
* **Repository**: `https://github.com/erythrofr/ClothCraft` [apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:4-4]()
* **Originals**: `[marvelous-designer, clo3d]` [apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:6-6]()
* **Platforms**: `[Windows, Web]` [apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:9-9]()
* **Status / Compatibility**: `alpha` / `targeting` [apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:10-11]()
* **Screenshots**: Includes workspace previews hosted on GitHub raw content [apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:17-19]()

### Standalone Engineering Project: SolidCraft
`SolidCraft` is a Rust-based parametric CAD application by `tangency-labs` targeting `autodesk-fusion`.
* **Repository**: `https://github.com/tangency-labs/solidcraft` [apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:5-5]()
* **Originals**: `[autodesk-fusion]` [apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:7-7]()
* **Platforms**: `[Linux, macOS, Windows, FreeBSD, Web]` [apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:10-10]()
* **Status / Compatibility**: `alpha` / `partial` [apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:11-12]()
* **Screenshots**: Features sample plate and surface blending examples [apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:20-24]()

### Suite Member (ArtCraft): LightCraft
`LightCraft` is part of the ArtCraft suite (`storytold`), providing Lightroom-style photo management and non-destructive RAW development.
* **Repository**: `https://github.com/storytold/lightcraft` [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml:5-5]()
* **Originals**: `[adobe-lightroom]` [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml:7-7]()
* **Platforms**: `[Linux, macOS, Windows, FreeBSD, Web]` [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml:10-10]()
* **Status / Compatibility**: `alpha` / `partial` [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml:11-12]()

```mermaid
graph TD
    A["originals.yaml"] --> B["OriginalSlugRegistry"]
    B --> C["ProjectYamlFiles"]
    
    subgraph "Catalog Entries"
        D["erythrofr/clothcraft.yaml"] --> C
        E["tangency-labs/solidcraft.yaml"] --> C
        F["storytold/lightcraft.yaml"] --> C
    end
    
    C --> G["AstroContentCollectionLoader"]
    G --> H["RuntimeTypeDefinitions"]
```

Sources:
- `apps/frontend/remade-wiki/src/content/catalog/projects/erythrofr/clothcraft.yaml:1-20` ()
- `apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:1-25` ()
- `apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml:1-27` ()

---

## 4. Catalog Processing and Data Flow

Project YAML files are ingested by the Astro frontend content layer. During build time, schema validation routines enforce structure and catch missing fields, broken original slug references, or invalid platform enumerations.

The loading sequence normalizes authors, maps string arrays for programming languages and platforms, validates license strings, and structures screenshot entries into renderable tuples for downstream UI components.

Sources:
- `apps/frontend/remade-wiki/src/content/catalog/projects/storytold/lightcraft.yaml:1-27` ()
- `apps/frontend/remade-wiki/src/content/catalog/projects/tangency-labs/solidcraft.yaml:1-25` ()

---

# Page: Tools and Suites

# Tools and Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/components/catalog/DirectoryCard.tsx](apps/frontend/remade-wiki/src/components/catalog/DirectoryCard.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/SuiteCard.tsx](apps/frontend/remade-wiki/src/components/catalog/SuiteCard.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/ToolTargetLinks.tsx](apps/frontend/remade-wiki/src/components/catalog/ToolTargetLinks.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/ToolTargets.tsx](apps/frontend/remade-wiki/src/components/catalog/ToolTargets.tsx)
- [apps/frontend/remade-wiki/src/content/catalog/projects/pijellypin/materialcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/pijellypin/materialcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/anicraft-artcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/anicraft-artcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/materialcraft-artcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/materialcraft-artcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/storytold/texturecraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/storytold/texturecraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/suites/artcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/suites/artcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/filmcraft-android.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/filmcraft-android.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/lightcraft-android.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/lightcraft-android.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/pdfcraft-android.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/pdfcraft-android.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/daijro/openplayground.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/daijro/openplayground.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/megathelegend/crafthub.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/megathelegend/crafthub.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/morte2437/photocraft-android.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/morte2437/photocraft-android.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/mostafaxs1/artcraft-android-builder.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/mostafaxs1/artcraft-android-builder.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/mypenc/wordcraft-android.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/mypenc/wordcraft-android.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/sirmmo/craft-vba.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/sirmmo/craft-vba.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/smyrgeorge/artcraft-toolbox.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/smyrgeorge/artcraft-toolbox.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/vbasky/craft-icons.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/vbasky/craft-icons.yaml)
- [apps/frontend/remade-wiki/src/lib/directory.ts](apps/frontend/remade-wiki/src/lib/directory.ts)
- [apps/frontend/remade-wiki/src/styles/global.css](apps/frontend/remade-wiki/src/styles/global.css)
- [apps/frontend/remade-wiki/tests/react/tools.test.tsx](apps/frontend/remade-wiki/tests/react/tools.test.tsx)

</details>



## Purpose and Scope

This page covers the catalog data model and runtime presentation logic for supporting tools and suite groupings within the Remade directory. Supporting tools (such as build scripts, native launchers, add-ins, asset collections, and web-assembly playgrounds) complement the core project records by packaging, hosting, or expanding reimplemented software. Suites (such as the ArtCraft Suite) group multiple related projects together. This section details the underlying YAML schemas, suite aggregation rules, the target resolution pipeline (`toolTargets`), and platform-specific builders and launchers (including Android packaging systems and containerized deployment hubs).

Sources: `apps/frontend/remade-wiki/src/content/catalog/tools/daijro/openplayground.yaml:1-13`, `apps/frontend/remade-wiki/src/content/catalog/suites/artcraft.yaml:1-5`, `apps/frontend/remade-wiki/tests/react/tools.test.tsx:1-102`

---

## Tool and Suite Schema and Records

Tool and suite records are maintained as static YAML documents inside the Astro frontend content directory (`apps/frontend/remade-wiki/src/content/catalog/`). 

### Tool Records
A tool record defines an auxiliary software utility that interfaces with one or more projects or suites. Key fields include:
- `slug`: Unique identifier matching its file path hierarchy.
- `name`: Display name of the tool.
- `authors`: List of GitHub or maintainer handles.
- `repository`: Canonical source control URL.
- `url`: Documentation, release, or web interface URL.
- `languages`: Implementation programming languages.
- `projects`: Optional array of project slugs targeted or supported by the tool.
- `suites`: Optional array of suite slugs supported by the tool.
- `platforms`: Supported operating systems or deployment environments (e.g., `Web`, `Windows`, `Linux`, `macOS`).
- `status`: Development maturity (e.g., `experimental`, `alpha`).
- `license`: Declared licensing terms.
- `summary` and `description`: Short and detailed narrative explaining the tool's architecture and scope.
- `limitations`: Known constraints, missing features, or platform quirks.

Example tools range from wide-scope WebAssembly hosts like OpenPlayground (`apps/frontend/remade-wiki/src/content/catalog/tools/daijro/openplayground.yaml:1-13`) to narrow-scope plugins like `craft-vba` (`apps/frontend/remade-wiki/src/content/catalog/tools/sirmmo/craft-vba.yaml:1-13`) and icon sets (`apps/frontend/remade-wiki/src/content/catalog/tools/vbasky/craft-icons.yaml:1-12`).

### Suite Records
Suite records define collections of related projects under a single umbrella ecosystem. The primary example is `artcraft.yaml`, which groups creative and productivity applications (`apps/frontend/remade-wiki/src/content/catalog/suites/artcraft.yaml:1-5`).

```mermaid
graph TD
    YAMLFiles[""YAML Catalog Files""] --> ToolsDir[""src/content/catalog/tools/""]
    YAMLFiles --> SuitesDir[""src/content/catalog/suites/""]
    ToolsDir --> OpenPlayground[""openplayground.yaml""]
    ToolsDir --> Toolbox[""artcraft-toolbox.yaml""]
    SuitesDir --> ArtCraftSuite[""artcraft.yaml""]
    OpenPlayground -->|References| ArtCraftSuite
    Toolbox -->|References Projects| ProjectsList[""photocraft, vectorcraft, etc.""]

    subgraph DataSpace ["Data Entity Space"]
        ToolsDir
        SuitesDir
        OpenPlayground
        Toolbox
        ArtCraftSuite
    end
```

Sources: `apps/frontend/remade-wiki/src/content/catalog/tools/daijro/openplayground.yaml:1-13`, `apps/frontend/remade-wiki/src/content/catalog/suites/artcraft.yaml:1-5`, `apps/frontend/remade-wiki/src/content/catalog/tools/sirmmo/craft-vba.yaml:1-13`, `apps/frontend/remade-wiki/src/content/catalog/tools/vbasky/craft-icons.yaml:1-12`

---

## Suite Grouping & ArtCraft Suite

Suites act as logical boundaries that aggregate multiple independent reimplementations into cohesive ecosystems. The ArtCraft Suite ecosystem comprises over a dozen creative applications sharing design languages, plugin models, and platform adapters (`apps/frontend/remade-wiki/src/content/catalog/suites/artcraft.yaml:1-5`).

Tools can target an entire suite simultaneously rather than enumerating every individual project. For example, `openplayground.yaml` specifies `suites: [artcraft]` alongside a broad list of individual projects (`apps/frontend/remade-wiki/src/content/catalog/tools/daijro/openplayground.yaml:8-12`). Similarly, package managers and launchers like `artcraft-toolbox` (`apps/frontend/remade-wiki/src/content/catalog/tools/smyrgeorge/artcraft-toolbox.yaml:1-12`) and `crafthub` (`apps/frontend/remade-wiki/src/content/catalog/tools/megathelegend/crafthub.yaml:1-32`) operate across the suite catalog.

Sources: `apps/frontend/remade-wiki/src/content/catalog/suites/artcraft.yaml:1-5`, `apps/frontend/remade-wiki/src/content/catalog/tools/daijro/openplayground.yaml:8-12`, `apps/frontend/remade-wiki/src/content/catalog/tools/smyrgeorge/artcraft-toolbox.yaml:1-12`, `apps/frontend/remade-wiki/src/content/catalog/tools/megathelegend/crafthub.yaml:1-32`

---

## Target Resolution & Presentation Logic

When rendering tool pages and entry cards, the frontend must resolve whether a tool points to individual projects, entire suites, or both. This resolution is performed by utility functions in `src/lib/suites.ts`, exposed via `toolTargets` and consumed by UI components and test suites (`apps/frontend/remade-wiki/tests/react/tools.test.tsx:8-161`).

### Resolution Data Flow

```mermaid
sequenceDiagram
    participant UI as "ToolPage.tsx"
    participant Lib as "src/lib/suites.ts"
    participant Catalog as "catalog.yaml"

    UI->>Lib: toolTargets(tool, catalog.suites)
    Lib->>Catalog: Read tool.suites & tool.projects
    alt Tool references suite
        Lib->>Catalog: Expand suite.projects list
        Lib->>Lib: De-duplicate project associations
    end
    Lib-->>UI: Return resolved { suites, projects } targets
    UI->>UI: Render SuiteCard and Project Target Links
```

When a tool references a suite (e.g., OpenPlayground referencing the `artcraft` suite), the resolution logic groups those projects under the suite card rather than displaying dozens of duplicate individual project cards [apps/frontend/remade-wiki/tests/react/tools.test.tsx:159-196]().

Sources: `apps/frontend/remade-wiki/tests/react/tools.test.tsx:8-196`, `apps/frontend/remade-wiki/src/lib/directory.ts:1-1`

---

## Android Builders, Launchers, and Containers

Supporting tools frequently bridge desktop-first Rust reimplementations to alternate platforms or hosting environments. Three primary classes of integration tools exist in the catalog:

### 1. Android Packaging Builders
Tools such as `artcraft-android-builder` encapsulate shell and Python scripts to cross-compile and package ARM64 Android APKs from existing source repositories and platform adapters (`apps/frontend/remade-wiki/src/content/catalog/tools/mostafaxs1/artcraft-android-builder.yaml:1-11`). They handle:
- Release and debug build orchestration.
- App metadata overrides and per-app build outputs.
- Soft-keyboard integration and shared Android file associations.

### 2. Self-Hosted Deployment Hubs
Containerized launchers like `crafthub` provide Docker-ready environments to self-host web builds of suite apps, offering version rollback, automatic updates, and optional OIDC single sign-on (`apps/frontend/remade-wiki/src/content/catalog/tools/megathelegend/crafthub.yaml:1-33`).

### 3. Native Suite Managers
Desktop suite managers like `artcraft-toolbox` provide native graphical and headless CLI interfaces to install, update, launch, and roll back applications using per-app release feeds and signature verification (`apps/frontend/remade-wiki/src/content/catalog/tools/smyrgeorge/artcraft-toolbox.yaml:1-14`).

Sources: `apps/frontend/remade-wiki/src/content/catalog/tools/mostafaxs1/artcraft-android-builder.yaml:1-11`, `apps/frontend/remade-wiki/src/content/catalog/tools/megathelegend/crafthub.yaml:1-33`, `apps/frontend/remade-wiki/src/content/catalog/tools/smyrgeorge/artcraft-toolbox.yaml:1-14`

---

# Page: Project Requests

# Project Requests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/content/catalog/requests/adobe/adobe-fuse.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/adobe/adobe-fuse.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/adobe/adobe-muse.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/adobe/adobe-muse.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/adobe/freehand-mx.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/adobe/freehand-mx.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/apple/hypercard.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/apple/hypercard.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/apple/xcode.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/apple/xcode.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/asus/asus-armoury-crate.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/asus/asus-armoury-crate.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/autodesk/autodesk-advance-steel.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/autodesk/autodesk-advance-steel.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/cadence/cadence-eda.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/cadence/cadence-eda.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/change-vision/astah-professional.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/change-vision/astah-professional.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/corel/paint-shop-pro.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/corel/paint-shop-pro.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/corsair/corsair-icue.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/corsair/corsair-icue.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/dassault-systemes/catia.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/dassault-systemes/catia.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/electronic-arts/deluxe-paint.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/electronic-arts/deluxe-paint.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/exitlag/exitlag.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/exitlag/exitlag.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/foster-kent/motionmixes.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/foster-kent/motionmixes.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/gitkraken/gitkraken.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/gitkraken/gitkraken.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/ibm/ibm-rational-application-developer.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/ibm/ibm-rational-application-developer.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/ibm/ibm-rational-rose.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/ibm/ibm-rational-rose.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/ibm/lotus-organizer.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/ibm/lotus-organizer.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/intel/intel-arc-control.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/intel/intel-arc-control.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/intel/intel-graphics-command-center.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/intel/intel-graphics-command-center.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/lagofast/lagofast.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/lagofast/lagofast.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/microsoft/xbox-accessories.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/microsoft/xbox-accessories.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/mobatek/mobaxterm.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/mobatek/mobaxterm.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/nvidia/nvidia-app.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/nvidia/nvidia-app.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/plasticity/plasticity.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/plasticity/plasticity.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/postman/postman.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/postman/postman.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/premiumsoft/navicat-premium.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/premiumsoft/navicat-premium.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/ptc/ptc-creo.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/ptc/ptc-creo.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/razer/razer-synapse.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/razer/razer-synapse.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/redgate/dotnet-reflector.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/redgate/dotnet-reflector.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/siemens/siemens-nx.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/siemens/siemens-nx.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/siemens/siemens-solid-edge.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/siemens/siemens-solid-edge.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/vectorworks/vectorworks.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/vectorworks/vectorworks.yaml)
- [apps/frontend/remade-wiki/src/layouts/Layout.astro](apps/frontend/remade-wiki/src/layouts/Layout.astro)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/PROJECT_REQUESTS.md](docs/PROJECT_REQUESTS.md)

</details>



## Purpose and Scope

Project Requests record software, hardware interfaces, and tools that community members want faithfully reimplemented, but for which Remade currently holds no qualifying indexed implementation. A request is strictly a cataloged proposal or target for future development; it is **not** a project listing, official announcement, challenge bounty, sign of legal permission, nor a formal engineering assignment. 

Project requests are stored as YAML files under `apps/frontend/remade-wiki/src/content/catalog/requests/<vendor>/<original-slug>.yaml` and are statically rendered into the Astro frontend catalog at `/requests` and individual `/software/[slug]` pages [docs/PROJECT_REQUESTS.md:1-37]().

Sources: `docs/PROJECT_REQUESTS.md:1-37`

---

## Request Schema and Categories

Each request record maps to a canonical original defined in `originals.yaml`. The schema requires an `original` slug reference and a short descriptive `reason`, and supports optional fields such as `summary` and `suggested_names` [docs/PROJECT_REQUESTS.md:37]().

### Schema Structure

```yaml
original: plasticity
summary: "Wanted: Plasticity's direct NURBS and solid modeling workflows..."
reason: Reproduce Plasticity's direct NURBS and solid modeling workflows...
suggested_names: [SurfaceCraft]
```

### Request Categories

Requests span several domain categories reflecting unfulfilled industry software:
- **CAD & Engineering**: Professional tools like Plasticity (`apps/frontend/remade-wiki/src/content/catalog/requests/plasticity/plasticity.yaml:1-4]`), Autodesk Advance Steel (`apps/frontend/remade-wiki/src/content/catalog/requests/autodesk/autodesk-advance-steel.yaml:1-4]`), Vectorworks (`apps/frontend/remade-wiki/src/content/catalog/requests/vectorworks/vectorworks.yaml:1-4]`), and Siemens Solid Edge (`apps/frontend/remade-wiki/src/content/catalog/requests/siemens/siemens-solid-edge.yaml:1-4]`).
- **Gaming Peripherals & Utility**: Configuration and management layers like Xbox Accessories (`apps/frontend/remade-wiki/src/content/catalog/requests/microsoft/xbox-accessories.yaml:1-4]`) and Nvidia App (`apps/frontend/remade-wiki/src/content/catalog/requests/nvidia/nvidia-app.yaml:1-4]`).
- **Developer Tools**: Editors, database clients, and extensions.
- **Legacy Software**: Discontinued or vintage applications preserved for nostalgic or interoperable workflows.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["CADRequest"] --> B["PlasticityOriginal"]
      C["PeripheralRequest"] --> D["XboxAccessoriesOriginal"]
    end
    subgraph "Code Entity Space"
      E["requests/plasticity/plasticity.yaml"] --> F["originals.yaml"]
      G["requests/microsoft/xbox-accessories.yaml"] --> F
    end
    A --> E
    C --> G
    style A stroke:#333,stroke-width:2px
    style E stroke:#333,stroke-width:2px
```

Sources: `docs/PROJECT_REQUESTS.md:37()`, `apps/frontend/remade-wiki/src/content/catalog/requests/plasticity/plasticity.yaml:1-4()`, `apps/frontend/remade-wiki/src/content/catalog/requests/autodesk/autodesk-advance-steel.yaml:1-4()`, `apps/frontend/remade-wiki/src/content/catalog/requests/microsoft/xbox-accessories.yaml:1-4()`

---

## Request Lifecycle and Fulfillment Rules

The lifecycle of a project request spans from community submission to catalog publication and eventual fulfillment by a qualifying project implementation [docs/PROJECT_REQUESTS.md:15-27]().

1. **Proposal**: Contributors open an issue via `.github/ISSUE_TEMPLATE/project-request.yml` or directly submit a PR introducing `requests/<vendor>/<original-slug>.yaml` [docs/PROJECT_REQUESTS.md:15]().
2. **Validation**: Catalog schema validators and PR checks verify that the referenced `original` exists in `originals.yaml` and that no qualifying project implementation currently exists across any target in the project's `originals` array [docs/PROJECT_REQUESTS.md:21-24]().
3. **Publication**: Once merged by maintainers, the static site generator includes the request on the `/requests` directory, the homepage preview, and the corresponding `/software/[slug]` page [docs/PROJECT_REQUESTS.md:30-37]().
4. **Fulfillment**: When the first qualifying project implementation is accepted into the catalog (`projects/<user>/<slug>.yaml`), the corresponding request record must be removed in the same pull request. The software page transitions from displaying the request notice to rendering the active project implementation [docs/PROJECT_REQUESTS.md:25]().

```mermaid
graph TD
    subgraph "Lifecycle Flow"
      Issue["GitHubIssueTemplate"] -->|Submit PR| YAML["RequestYAMLFile"]
      YAML -->|Validation Check| Valid{"Project Exists?"}
      Valid -->|Yes| Reject["ValidatorReject"]
      Valid -->|No| Publish["CatalogPublication"]
      Publish -->|Project Accepted| Fulfillment["RemoveRequestRecord"]
    end
    style Issue stroke:#333,stroke-width:2px
    style YAML stroke:#333,stroke-width:2px
    style Publish stroke:#333,stroke-width:2px
```

Sources: `docs/PROJECT_REQUESTS.md:15-27()`

---

## Request Activity and Engagement API

Signed-in visitors can interact with requests by casting upvotes or registering builder intent (`I’m building this`) [docs/PROJECT_REQUESTS.md:17](). These indications are stored in backend D1 database tables (`request_upvotes` and `request_builders`) linked to the provider-independent Remade user ID [docs/PROJECT_REQUESTS.md:43]().

### Technical Architecture

- **Frontend Integration**: Pages fetch bulk activity state via `/api/v1/requests/activity` to render counters without polling or unauthenticated `/auth/me` calls [docs/PROJECT_REQUESTS.md:43]().
- **Worker Cache & Validation**: The backend Worker (`remade-api`) utilizes a pre-generated `request-slugs.txt` snapshot (via `build.rs`) cached in the Cloudflare Cache API. If an unknown ID is queried, the Worker fetches canonical filenames directly from the public GitHub repository tree (`replicraft/remade`) with a 2 MiB bound and 10-second timeout [docs/PROJECT_REQUESTS.md:47-49]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      Client["FrontendClientUI"] -->|ToggleUpvote| API["RequestsAPIEndpoint"]
    end
    subgraph "Code Entity Space"
      Client -->|"/api/v1/requests/activity"| Worker["requests.rs"]
      Worker -->|Query| DB["D1DatabaseTable"]
      Worker -->|Fallback Tree Sync| GitHub["replicraft/remade"]
    end
    style Client stroke:#333,stroke-width:2px
    style Worker stroke:#333,stroke-width:2px
    style DB stroke:#333,stroke-width:2px
```

Sources: `docs/PROJECT_REQUESTS.md:39-50()`

---

# Page: Schema Validation and Catalog Export

# Schema Validation and Catalog Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/astro.config.mjs](apps/frontend/remade-wiki/astro.config.mjs)
- [apps/frontend/remade-wiki/public/_headers](apps/frontend/remade-wiki/public/_headers)
- [apps/frontend/remade-wiki/public/_redirects](apps/frontend/remade-wiki/public/_redirects)
- [apps/frontend/remade-wiki/public/llms.txt](apps/frontend/remade-wiki/public/llms.txt)
- [apps/frontend/remade-wiki/src/content/catalog/featured.yaml](apps/frontend/remade-wiki/src/content/catalog/featured.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/pierruno-labs/filecraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/pierruno-labs/filecraft.yaml)
- [apps/frontend/remade-wiki/src/lib/catalog-export.ts](apps/frontend/remade-wiki/src/lib/catalog-export.ts)
- [apps/frontend/remade-wiki/src/lib/catalog-history.ts](apps/frontend/remade-wiki/src/lib/catalog-history.ts)
- [apps/frontend/remade-wiki/src/lib/catalog.ts](apps/frontend/remade-wiki/src/lib/catalog.ts)
- [apps/frontend/remade-wiki/src/lib/schemas.ts](apps/frontend/remade-wiki/src/lib/schemas.ts)
- [apps/frontend/remade-wiki/tests/unit/badges.test.ts](apps/frontend/remade-wiki/tests/unit/badges.test.ts)
- [apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts](apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts)
- [apps/frontend/remade-wiki/tests/unit/catalog-history.test.ts](apps/frontend/remade-wiki/tests/unit/catalog-history.test.ts)
- [apps/frontend/remade-wiki/tests/unit/discord.test.ts](apps/frontend/remade-wiki/tests/unit/discord.test.ts)
- [docs/examples/catalog/projects/project.yaml](docs/examples/catalog/projects/project.yaml)
- [docs/examples/catalog/requests/request.yaml](docs/examples/catalog/requests/request.yaml)
- [scripts/tests/test_discord.py](scripts/tests/test_discord.py)

</details>



## Purpose and Scope
This page details the structural validation, loading, temporal tracking, and public export pipeline for Remade's YAML content catalog. It covers Valibot schema definitions in `src/lib/schemas.ts`, recursive catalog loaders in `src/lib/catalog.ts`, cross-reference integrity validation, git-derived addition timestamp tracking in `src/lib/catalog-history.ts`, and public schema v2 JSON serialization via `src/lib/catalog-export.ts`.

Sources: `apps/frontend/remade-wiki/src/lib/schemas.ts:1-260`(), `apps/frontend/remade-wiki/src/lib/catalog.ts:1-177`(), `apps/frontend/remade-wiki/src/lib/catalog-export.ts:1-195`()

---

## Valibot Schema Architecture (`src/lib/schemas.ts`)
The catalog content is strictly validated at runtime using [Valibot](https://valibot.dev/), ensuring that YAML source files conform to precise typing and security standards before rendering or export.

### Primitive and Security Validation Helpers
Common field types enforce length limits, whitespace rules, and safety checks against injection or malformed input:
- `text(min, max)`: Trims strings, verifies character length bounds, and rejects any string containing `<` or `>` characters [apps/frontend/remade-wiki/src/lib/schemas.ts:9-16]().
- `slug`: Enforces lowercase alphanumeric segments separated by single hyphens (`/^[a-z0-9]+(?:-[a-z0-9]+)*$/`) [apps/frontend/remade-wiki/src/lib/schemas.ts:17]().
- `summary`: Enforces a single-line plain-text constraint of 1–144 characters with no carriage returns, newlines, or HTML angle brackets [apps/frontend/remade-wiki/src/lib/schemas.ts:18-28]().
- `publicHttps`: Validates that a string is a well-formed public HTTPS URL without userinfo credentials, ports, whitespace, or loopback/local hostnames (`localhost`, `.local`, `.test`) [apps/frontend/remade-wiki/src/lib/schemas.ts:30-48]().
- `repository`: Ensures canonical repository roots, restricting GitHub URLs to two path segments (`owner/repo`) without trailing `.git` extensions [apps/frontend/remade-wiki/src/lib/schemas.ts:86-101]().
- `discordServer` / `discordThread`: Validates community invite links or project-owned `/discord` redirects and specific Discord message/thread channel structures [apps/frontend/remade-wiki/src/lib/schemas.ts:54-80]().

### Core Entity Schemas
Catalog records are defined as strict objects using `v.strictObject()`, prohibiting unlisted frontmatter properties:
- `vendorSchema`: Validates vendor records containing a `slug`, 2–100 character `name`, and optional `aliases` [apps/frontend/remade-wiki/src/lib/schemas.ts:139-143]().
- `originalSchema`: Validates target original applications (`slug`, optional `vendor`, `name`, HTTPS `url`, category picklist, and `aliases`) [apps/frontend/remade-wiki/src/lib/schemas.ts:145-152]().
- `projectSchema`: Validates implementation entries including repository, unique `originals` arrays, supported `platforms`, `status`, `compatibility`, `summary`, and optional `screenshots` [apps/frontend/remade-wiki/src/lib/schemas.ts:153-192]().
- `toolSchema`: Validates supporting tools, allowing references to multiple `projects` or `suites` [apps/frontend/remade-wiki/src/lib/schemas.ts:209-227]().
- `suiteSchema`: Groups related projects under a common suite descriptor [apps/frontend/remade-wiki/src/lib/schemas.ts:202-207]().
- `requestSchema`: Captures unfulfilled software requests containing an `original` slug, `summary`, `reason`, and `suggested_names` [apps/frontend/remade-wiki/src/lib/schemas.ts:228-244]().

```mermaid
graph TD
    A["originals.yaml"] --> B["originalSchema"]
    C["projects/**/*.yaml"] --> D["projectSchema"]
    E["tools/**/*.yaml"] --> F["toolSchema"]
    G["suites/**/*.yaml"] --> H["suiteSchema"]
    I["requests/**/*.yaml"] --> J["requestSchema"]
    K["vendors.yaml"] --> L["vendorSchema"]
    M["featured.yaml"] --> N["featuredSchema"]

    B --> O["loadCatalog()"]
    D --> O
    F --> O
    H --> O
    J --> O
    L --> O
    N --> O
```
*Figure 1: Catalog loading and Valibot schema validation flow mapping raw YAML files to typed runtime structures.*

Sources: `apps/frontend/remade-wiki/src/lib/schemas.ts:1-260`()

---

## Catalog Loader and Relationship Integrity (`src/lib/catalog.ts`)
The `loadCatalog()` function asynchronously reads the repository's content directory (`src/content/catalog/`), parses YAML payloads, enforces filename-to-slug consistency, and performs referential integrity checks.

### Key Loading Functions
- `files(directory)`: Recursively traverses directory trees to collect all `.yaml` files in deterministic sorted order [apps/frontend/remade-wiki/src/lib/catalog.ts:30-43]().
- `records(folder, schema, key, validateFiles)`: Reads every YAML file in a folder, parses it against the provided Valibot schema, and asserts that the filename matches the record's primary identifier (`slug` or `original`) [apps/frontend/remade-wiki/src/lib/schemas.ts:45-71]().
- `loadCatalog()`: Coordinates parallel loading of vendors, originals, projects, tools, requests, featured lists, suites, and git-derived addition dates [apps/frontend/remade-wiki/src/lib/catalog.ts:73-98]().

### Referential Integrity Checks
Once records are parsed into memory, `validateRelationships(source)` ensures that all foreign keys (such as project references to original software slugs, tool references to projects, and suite member lists) point to valid, existing records [apps/frontend/remade-wiki/src/lib/catalog.ts:109]().

Sources: `apps/frontend/remade-wiki/src/lib/catalog.ts:1-177`()

---

## Catalog History and Git-Derived Dates (`src/lib/catalog-history.ts`)
To present accurate timelines for when projects and requests entered the directory, Remade uses git history inspection to determine the earliest commit timestamp for each catalog file.

### Temporal Tracking Mechanics
- `loadAdditionDates(repositoryRoot)`: Queries git log to map catalog file paths to their initial introduction timestamp [apps/frontend/remade-wiki/src/lib/catalog.ts:93]() [apps/frontend/remade-wiki/tests/unit/catalog-history.test.ts:8-27]().
- `catalogAdditionAt(additionDates, type, slug, previousSlugs)`: Retrieves the creation date for an entry, supporting fallback checks against historical slug renames and redirects (e.g., preserving FileCraft's original addition date when it was renamed from Pounce) [apps/frontend/remade-wiki/src/lib/catalog-history.ts:1-51]().

Sources: `apps/frontend/remade-wiki/src/lib/catalog-history.ts:1-57`(), `apps/frontend/remade-wiki/src/lib/catalog.ts:93`()

---

## Public API Data Exports (`src/lib/catalog-export.ts`)
Remade generates static public feeds at `/data/catalog.json` and `/data/requests.json` adhering to **Schema Version 2**. These files allow external consumers and agentic systems to consume verified directory data.

### Export Transformation Pipeline
- `catalogExport(input, site)`: Restricts internal fields using explicit public Valibot allowlists (`publicProject`, `publicTool`, `publicOriginal`, `publicVendor`, `publicSuite`), sorts entries alphabetically by slug, resolves absolute screenshot URLs, and injects `pageUrl` properties [apps/frontend/remade-wiki/src/lib/catalog-export.ts:106-156]().
- `requestsExport(input, site)`: Builds the request feed, enriching each request record with its corresponding original software metadata object (`software`) [apps/frontend/remade-wiki/src/lib/catalog-export.ts:158-184]().
- `jsonResponse(data)`: Serializes payload objects with UTF-8 encoding, public 1-hour caching headers (`Cache-Control: public, max-age=3600`), and cross-origin resource sharing headers (`Access-Control-Allow-Origin: *`) [apps/frontend/remade-wiki/src/lib/catalog-export.ts:186-194]().

### Security and Privacy Stripping
To maintain privacy and prevent leakage of internal editorial notes or communication channels (such as community server links), the export transformation explicitly strips restricted fields like `discord_server` and `discord_thread` from public JSON payloads [apps/frontend/remade-wiki/tests/unit/discord.test.ts:70-117]() [apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts:11-73]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
    YAML["Raw YAML Files (src/content/catalog/)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    LOAD["loadCatalog() in src/lib/catalog.ts"]
    VAL["Valibot Schemas in src/lib/schemas.ts"]
    EXP["catalogExport() & requestsExport() in src/lib/catalog-export.ts"]
    RESP["jsonResponse() -> /data/catalog.json"]
    end

    YAML --> LOAD
    LOAD --> VAL
    VAL --> EXP
    EXP --> RESP
```
*Figure 2: Data export workflow bridging raw catalog sources to public schema v2 JSON HTTP endpoints.*

Sources: `apps/frontend/remade-wiki/src/lib/catalog-export.ts:1-195`(), `apps/frontend/remade-wiki/tests/unit/discord.test.ts:70-117`(), `apps/frontend/remade-wiki/tests/unit/catalog-export.test.ts:11-73`()

---

# Page: Frontend (Astro Wiki)

# Frontend (Astro Wiki)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx](apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx)
- [apps/frontend/remade-wiki/src/layouts/Layout.astro](apps/frontend/remade-wiki/src/layouts/Layout.astro)
- [apps/frontend/remade-wiki/src/pages/index.astro](apps/frontend/remade-wiki/src/pages/index.astro)
- [apps/frontend/remade-wiki/src/pages/software/[slug].astro](apps/frontend/remade-wiki/src/pages/software/[slug].astro)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/PROJECT_REQUESTS.md](docs/PROJECT_REQUESTS.md)

</details>



## Purpose and Scope

The Remade frontend (`apps/frontend/remade-wiki`) is a statically generated site built with [Astro](https://astro.build/) that serves the community-curated software reimplementation catalog. It combines static HTML generation for optimal performance and SEO with selective client-side React islands for interactive features such as directory searching, filtering, authentication state management, and request activity tracking. Styling is managed via Tailwind utility classes governed by strict brand tokens defined in `docs/DESIGN.md`. 

This page provides a high-level overview of the Astro frontend architecture. For comprehensive details, refer to the respective child pages linked below.

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77`](), [`docs/DESIGN.md:1-32`](), [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`]()

---

### Frontend Architecture Overview

```mermaid
graph TD
    sub-topic-root["Frontend Architecture"]
    layout["Layout.astro"]
    header["Header.tsx"]
    auth-menu["AuthMenu.tsx"]
    pages["Astro Pages (index.astro, [slug].astro)"]
    comp-pages["React Page Components (HomePage.tsx, SoftwarePage.tsx)"]
    store["Request Activity Store (request-activity-store.ts)"]

    sub-topic-root --> layout
    layout --> header
    header --> auth-menu
    sub-topic-root --> pages
    pages --> comp-pages
    comp-pages --> store
```
*Figure 3.1: High-level relationship between Astro layout wrappers, server-rendered routes, static content loading, and client-side React components.*

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77`](), [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`](), [`apps/frontend/remade-wiki/src/pages/software/[slug].astro:1-34`]()

---

## 3.1 Pages, Routing and Layout

Astro handles static routing and document generation. The core document shell is encapsulated in `Layout.astro`, establishing metadata, open graph tags, responsive viewports, skip links, and global stylesheet imports. The application maps routes like `/`, `/explore`, `/software/[slug]`, `/projects`, `/tools`, `/suites`, `/authors`, `/vendor`, and `/requests` directly from the file system. Client-side enhancements such as Pagefind search integration and keyboard shortcuts (e.g., `Cmd+K` or `Ctrl+K`) are injected into the global layout script block.

For detailed routing maps, layout configurations, and search setups, see [Pages, Routing and Layout](#3.1).

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:1-97`](), [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`](), [`apps/frontend/remade-wiki/src/pages/software/[slug].astro:1-34`]()

---

## 3.2 Catalog UI Components

The catalog UI is partitioned into specialized page wrappers (`ProjectPage`, `ToolPage`, `SuitePage`, `SoftwarePage`, `AuthorPage`, and `VendorPage`) and modular UI building blocks (`EntryCard`, `RequestCard`, `DirectoryCard`). Components adhere to strict design specifications regarding typography, summaries, layout spacing, screenshots, status badges, and pagination controls. Unbounded directory lists leverage progressive enhancement to render full static content without JavaScript while hydrating interactive paginated views dynamically.

For detailed component breakdown, layout rules, and card specifications, see [Catalog UI Components](#3.2).

Sources: [`docs/DESIGN.md:29-55`](), [`docs/PROJECT_REQUESTS.md:1-40`]()

---

## 3.3 Directory, Search and Filtering

Directory building logic (`directory.ts`, `explore.ts`, `browse.ts`) normalizes raw YAML catalog records into searchable, filterable items. Visitors can filter records by category, programming language, platform, or search queries. Pagination defaults to 24 items per page. The search system supports instant client-side querying and query parameter synchronization. Additionally, request draft storage and validation utilities manage unfulfilled software proposals.

For full exploration logic, normalization rules, and filtering options, see [Directory, Search and Filtering](#3.3).

Sources: [`apps/frontend/remade-wiki/src/pages/index.astro:1-30`](), [`docs/PROJECT_REQUESTS.md:13-17`]()

---

## 3.4 Request Activity and Auth UI

Client-side authentication is managed through a lightweight reactive store working alongside components like `AuthMenu`, `AuthProvider`, and `UserDropdown`. Visitors can upvote software requests or toggle builder engagement indicators (`I’m building this`). Request activity relies on bulk fetching endpoints (`/api/v1/requests/activity`) with fallback retries, ensuring that anonymous or failed requests degrade gracefully without breaking static site functionality.

For comprehensive auth flows, store state implementation, and engagement contracts, see [Request Activity and Auth UI](#3.4).

Sources: [`docs/DESIGN.md:33-35`](), [`docs/PROJECT_REQUESTS.md:39-50`](), [`apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx:1-100`]()

---

## 3.5 Legal Pages and Disclaimers

Legal publication validation (`legal.ts`) governs dynamic route generation for terms of service, privacy policies, and project disclaimers via `[legal].astro` routes. Development-only legal previews use the `AgreementPreview` component to render compliance texts and disclaimers safely during local iterations.

For complete schema requirements, content specifications, and validation rules, see [Legal Pages and Disclaimers](#3.5).

Sources: [`apps/frontend/remade-wiki/src/layouts/Layout.astro:75`]()

---

# Page: Pages, Routing and Layout

# Pages, Routing and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/astro.config.mjs](apps/frontend/remade-wiki/astro.config.mjs)
- [apps/frontend/remade-wiki/public/_redirects](apps/frontend/remade-wiki/public/_redirects)
- [apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx](apps/frontend/remade-wiki/src/components/requests/RequestActions.tsx)
- [apps/frontend/remade-wiki/src/content/catalog/featured.yaml](apps/frontend/remade-wiki/src/content/catalog/featured.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/pierruno-labs/filecraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/pierruno-labs/filecraft.yaml)
- [apps/frontend/remade-wiki/src/layouts/Layout.astro](apps/frontend/remade-wiki/src/layouts/Layout.astro)
- [apps/frontend/remade-wiki/src/lib/catalog-history.ts](apps/frontend/remade-wiki/src/lib/catalog-history.ts)
- [apps/frontend/remade-wiki/src/lib/catalog.ts](apps/frontend/remade-wiki/src/lib/catalog.ts)
- [apps/frontend/remade-wiki/src/pages/index.astro](apps/frontend/remade-wiki/src/pages/index.astro)
- [apps/frontend/remade-wiki/src/pages/software/[slug].astro](apps/frontend/remade-wiki/src/pages/software/[slug].astro)
- [apps/frontend/remade-wiki/tests/unit/badges.test.ts](apps/frontend/remade-wiki/tests/unit/badges.test.ts)
- [apps/frontend/remade-wiki/tests/unit/catalog-history.test.ts](apps/frontend/remade-wiki/tests/unit/catalog-history.test.ts)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/PROJECT_REQUESTS.md](docs/PROJECT_REQUESTS.md)

</details>



## Purpose and Scope

This document specifies the document shell implementation, routing architecture, configuration rules, and search integration for the Remade frontend (`apps/frontend/remade-wiki`). The site is built as a static application using Astro, combining server-rendered shell templates with targeted React hydration islands. It covers the root layout wrapper (`Layout.astro`), the static route map across catalog domains, redirect configurations in `astro.config.mjs` and `_redirects`, and static search indexing via Pagefind.

Sources: `apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77()`, `apps/frontend/remade-wiki/astro.config.mjs:1-32()`, `apps/frontend/remade-wiki/public/_redirects:1-10()`

---

## 1. Document Shell (`Layout.astro`)

The master layout component [apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77]() defines the HTML document structure, global metadata, accessibility links, headers, footers, and client-side script initializers. 

### Shell Structure and Data Flow

`Layout` accepts configuration props (`title`, `description`, `index`, `noindex`) and builds canonical URLs using Astro's runtime properties. It injects GitHub star counts fetched from the daily metadata cache via `loadMetadata()` into the header component [apps/frontend/remade-wiki/src/layouts/Layout.astro:22-23]().

```mermaid
graph TD
  A["Astro Request"] --> B["Layout.astro"]
  B --> C["loadMetadata()"]
  B --> D["Header Component"]
  B --> E["AuthMenu (Hydrated Island)"]
  B --> F["Main Content Slot"]
  B --> G["Footer & Legal Nav"]
  
  subgraph "Code Entities"
    B["apps/frontend/remade-wiki/src/layouts/Layout.astro"]
    C["apps/frontend/remade-wiki/src/lib/catalog.ts"]
    D["apps/frontend/remade-wiki/src/components/navigation/Header.tsx"]
    E["apps/frontend/remade-wiki/src/components/auth/AuthMenu.tsx"]
    G["apps/frontend/remade-wiki/src/components/navigation/Footer.tsx"]
  end
```

Sources: `apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77()`, `apps/frontend/remade-wiki/src/lib/catalog.ts:189-216()`

### Accessibility and Client Scripts

- **Skip Link**: Includes a top-positioned skip anchor (`Skip to content`) that focuses the `#main` region on activation [apps/frontend/remade-wiki/src/layouts/Layout.astro:56-61]().
- **Pagefind Hooks**: The `<main>` container dynamically applies `data-pagefind-body` when `index` is true, or `data-pagefind-ignore` otherwise, controlling whether Pagefind indexes the page [apps/frontend/remade-wiki/src/layouts/Layout.astro:67-72]().
- **Client Bootstrap**: Client-side scripts execute immediately after document load to initialize interactive behaviors, including paginated lists, pagination jump menus, tool target hover states, and global keyboard shortcuts (`Ctrl+K` or `Cmd+K` to focus `#site-search`) [apps/frontend/remade-wiki/src/layouts/Layout.astro:78-96]().

Sources: `apps/frontend/remade-wiki/src/layouts/Layout.astro:56-96()`

---

## 2. Route Map and Page Architecture

Astro maps files inside `src/pages/` directly to static output routes. The site structure supports catalog browsing, detail views for projects, tools, suites, authors, vendors, and community requests.

### Route Inventory

| Natural Language Route | File System Path | Purpose |
|---|---|---|
| `/` | `src/pages/index.astro` | Homepage featuring search, featured software, categories, recent items, and request previews [apps/frontend/remade-wiki/src/pages/index.astro:1-29]() |
| `/explore` | `src/pages/explore.astro` | Directory search and filtering interface for all catalog records |
| `/software/[slug]` | `src/pages/software/[slug].astro` | Unified software view showing original specifications and qualifying project reimplementations |
| `/projects` | `src/pages/projects/index.astro` | Paginated listing of all reimplementation projects |
| `/tools` | `src/pages/tools/index.astro` | Directory of supporting development tools and utilities |
| `/suites` | `src/pages/suites/index.astro` | Grouped suite views (e.g., ArtCraft Suite) |
| `/authors` | `src/pages/authors/index.astro` | Author and organization index |
| `/vendor` | `src/pages/vendor/index.astro` | Vendor categorization index |
| `/requests` | `src/pages/requests/index.astro` | Community software requests and upvote listings |

```mermaid
graph TD
  Root["Astro Router"] --> Index["src/pages/index.astro"]
  Root --> Explore["src/pages/explore.astro"]
  Root --> Software["src/pages/software/[slug].astro"]
  Root --> Projects["src/pages/projects/index.astro"]
  Root --> Tools["src/pages/tools/index.astro"]
  Root --> Suites["src/pages/suites/index.astro"]
  Root --> Authors["src/pages/authors/index.astro"]
  Root --> Vendor["src/pages/vendor/index.astro"]
  Root --> Requests["src/pages/requests/index.astro"]

  subgraph "Page Entities"
    Index
    Explore
    Software
    Projects
    Tools
    Suites
    Authors
    Vendor
    Requests
  end
```

Sources: `apps/frontend/remade-wiki/src/pages/index.astro:1-29()`, `apps/frontend/remade-wiki/src/layouts/Layout.astro:1-77()`

---

## 3. Redirects and Configuration (`astro.config.mjs`)

Site-wide generation rules, plugins, and built-in redirects are configured in `astro.config.mjs`.

### Configuration Details

- **Output Mode**: Configured for static HTML generation (`output: "static"`) [apps/frontend/remade-wiki/astro.config.mjs:5-7]().
- **Integrations**: Integrates `@astrojs/react` for UI islands, `@astrojs/sitemap` (filtering out draft request creation pages), and `@tailwindcss/vite` [apps/frontend/remade-wiki/astro.config.mjs:27-31]().
- **Redirects**: Maps renamed project slugs and author transfers using 302 redirects [apps/frontend/remade-wiki/astro.config.mjs:9-26](). For instance:
  - `/projects/pounce` $\rightarrow$ `/projects/filecraft/`
  - `/projects/animationcraft` $\rightarrow$ `/projects/flare-animate/`
  - `/projects/solvecraft` $\rightarrow$ `/projects/solidcraft/`
  - `/authors/bherbruck` $\rightarrow$ `/authors/tangency-labs/`

These configurations are duplicated in `apps/frontend/remade-wiki/public/_redirects` to support hosting environments like Netlify or Cloudflare Pages [apps/frontend/remade-wiki/public/_redirects:1-10()].

Sources: `apps/frontend/remade-wiki/astro.config.mjs:1-32()`, `apps/frontend/remade-wiki/public/_redirects:1-10()`

---

## 4. Pagefind Search Integration

Pagefind generates a static search index from the built output files during the build process, enabling client-side full-text search without an external backend server.

### Indexing and Scope Control

- **Body Tagging**: The master shell layout selectively marks content nodes with `data-pagefind-body` when the `index` prop is enabled, ensuring only substantive catalog documentation, software guides, and project descriptions enter the index [apps/frontend/remade-wiki/src/layouts/Layout.astro:67-72]().
- **Exclusions**: Navigation headers, footers, legal boilerplate, and administrative controls are marked with `data-pagefind-ignore` or excluded via structural nesting.
- **Search Execution**: Client-side directory components query the generated Pagefind index bundle to retrieve matching records instantly during exploration.

Sources: `apps/frontend/remade-wiki/src/layouts/Layout.astro:67-72()`

---

# Page: Catalog UI Components

# Catalog UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/components/catalog/Authors.tsx](apps/frontend/remade-wiki/src/components/catalog/Authors.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/CardDescription.tsx](apps/frontend/remade-wiki/src/components/catalog/CardDescription.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/DiscordLinks.tsx](apps/frontend/remade-wiki/src/components/catalog/DiscordLinks.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx](apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/RepositoryMirrors.tsx](apps/frontend/remade-wiki/src/components/catalog/RepositoryMirrors.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/RequestCard.tsx](apps/frontend/remade-wiki/src/components/catalog/RequestCard.tsx)
- [apps/frontend/remade-wiki/src/components/navigation/Footer.tsx](apps/frontend/remade-wiki/src/components/navigation/Footer.tsx)
- [apps/frontend/remade-wiki/src/components/navigation/PaginatedList.tsx](apps/frontend/remade-wiki/src/components/navigation/PaginatedList.tsx)
- [apps/frontend/remade-wiki/src/components/navigation/PaginationControls.tsx](apps/frontend/remade-wiki/src/components/navigation/PaginationControls.tsx)
- [apps/frontend/remade-wiki/src/components/pages/AuthorPage.tsx](apps/frontend/remade-wiki/src/components/pages/AuthorPage.tsx)
- [apps/frontend/remade-wiki/src/components/pages/DirectoryPage.tsx](apps/frontend/remade-wiki/src/components/pages/DirectoryPage.tsx)
- [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx](apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx)
- [apps/frontend/remade-wiki/src/components/pages/SoftwarePage.tsx](apps/frontend/remade-wiki/src/components/pages/SoftwarePage.tsx)
- [apps/frontend/remade-wiki/src/components/pages/SuitePage.tsx](apps/frontend/remade-wiki/src/components/pages/SuitePage.tsx)
- [apps/frontend/remade-wiki/src/components/pages/ToolPage.tsx](apps/frontend/remade-wiki/src/components/pages/ToolPage.tsx)
- [apps/frontend/remade-wiki/src/components/pages/VendorPage.tsx](apps/frontend/remade-wiki/src/components/pages/VendorPage.tsx)
- [apps/frontend/remade-wiki/src/components/pages/VendorsPage.tsx](apps/frontend/remade-wiki/src/components/pages/VendorsPage.tsx)
- [apps/frontend/remade-wiki/src/content/catalog/projects/replicraft/paintcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/replicraft/paintcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/therichronicles/earthcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/therichronicles/earthcraft.yaml)
- [apps/frontend/remade-wiki/src/pages/vendor/index.astro](apps/frontend/remade-wiki/src/pages/vendor/index.astro)

</details>



This page documents the frontend React components and architecture powering the catalog views, detail pages, card abstractions, metadata renderers, and pagination systems within `apps/frontend/remade-wiki` [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:1-252](). These components render statically or hydrate as client-side interactive islands using data loaded from the YAML catalog.

---

## 1. Detail Page Components

Detail pages are top-level React components instantiated by Astro page routes. They receive parsed catalog entities (`Project`, `Tool`, `Original`, `Request`, `Vendor`) and global catalog context (`CatalogData`, `Metadata`), rendering layout shells, metadata definition lists, related links, and child lists.

### ProjectPage (`ProjectPage.tsx`)
`ProjectPage` renders full specifications for an open-source reimplementation project [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:23-224](). It processes:
- **Header & Navigation**: Back button, category tags, project title (`h1` with `data-pagefind-meta="title"`), and inline author lists [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:49-76]().
- **Action URLs**: Direct source repository links, optional official websites, browser-based playgrounds (`browser_url`), documentation URLs, and Discord community links [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:92-137]().
- **Screenshots Gallery**: Rendered via `ProjectScreenshots` [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:40-45]().
- **Compatibility & Scope**: Definition lists (`dl`) displaying development status, compatibility tiers, programming languages, platforms, license, and known limitations [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:146-192]().
- **Supporting Tools & Related Projects**: Filtered child lists rendered through `PaginatedList` and `EntryCard` [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:198-223]().

### SoftwarePage (`SoftwarePage.tsx`)
`SoftwarePage` handles original proprietary software entries (`Original`) [apps/frontend/remade-wiki/src/components/pages/SoftwarePage.tsx:13-192](). It switches rendering paths depending on whether a project request or active implementations exist:
- If unfulfilled, it renders request rationales, suggested names, and contribution links [apps/frontend/remade-wiki/src/components/pages/SoftwarePage.tsx:88-145]().
- If implementations exist, it renders a comparison matrix (`ProjectComparison`) alongside a paginated grid of `EntryCard` elements [apps/frontend/remade-wiki/src/components/pages/SoftwarePage.tsx:146-178]().

### ToolPage (`ToolPage.tsx`)
`ToolPage` renders supporting tools that augment projects or suites [apps/frontend/remade-wiki/src/components/pages/ToolPage.tsx:27-184](). It calculates target relationships via `toolTargets` [apps/frontend/remade-wiki/src/components/pages/ToolPage.tsx:29-29]() and displays a "Works with" paginated list [apps/frontend/remade-wiki/src/components/pages/ToolPage.tsx:100-123]().

### AuthorPage (`AuthorPage.tsx`) and VendorsPage (`VendorsPage.tsx`)
- `AuthorPage` indexes all projects and tools credited to a specific GitHub user/organization handle by filtering `catalog.entries` [apps/frontend/remade-wiki/src/components/pages/AuthorPage.tsx:13-80]().
- `VendorsPage` groups software by vendor and implements a real-time client-side search filter that updates item visibility and dispatches pagination recalculation events [apps/frontend/remade-wiki/src/components/pages/VendorsPage.tsx:4-66](), [apps/frontend/remade-wiki/src/pages/vendor/index.astro:1-54]().

```mermaid
graph TD
    A["CatalogDataLoad"] --> B["ProjectPage.tsx"]
    A --> C["SoftwarePage.tsx"]
    A --> D["ToolPage.tsx"]
    A --> E["AuthorPage.tsx"]
    A --> F["VendorsPage.tsx"]
    B --> G["EntryCard.tsx"]
    C --> G
    D --> G
    E --> G
    F --> H["PaginatedList.tsx"]
```
*Sources: [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:1-252](), [apps/frontend/remade-wiki/src/components/pages/SoftwarePage.tsx:1-192](), [apps/frontend/remade-wiki/src/components/pages/ToolPage.tsx:1-184](), [apps/frontend/remade-wiki/src/components/pages/AuthorPage.tsx:1-80](), [apps/frontend/remade-wiki/src/components/pages/VendorsPage.tsx:1-66]()*

---

## 2. Card Components

Catalog items are presented in consistent grid cards that wrap links using absolute positioning trickery (`after:absolute after:inset-0`) for accessible full-card click targets.

### EntryCard (`EntryCard.tsx`)
`EntryCard` handles rendering for both `project` and `tool` record kinds [apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx:25-117]().

| Prop | Type | Description |
| :--- | :--- | :--- |
| `entry` | `Entry` | The union type representing a project or tool. |
| `originals` | `Original[]` | Global list of original software for resolving replacement links. |
| `projects` | `Project[]` | Global list of projects for tool target resolution. |
| `metadata` | `Metadata` | GitHub stars, update timestamps, and metadata metrics. |
| `suites` | `Suite[]` | Suite groupings for suite membership badges. |

Key internal layout sections:
1. **Badges**: Status badge, language badges, and GitHub star counts (with formatted tooltips showing fetch dates) [apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx:37-63]().
2. **Title**: Accessible heading linked via full-card overlay [apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx:65-72]().
3. **Target Resolution**: "Replaces: [Originals]" for projects, or "Tool for: [Targets]" for tools [apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx:74-95]().
4. **Summary & Authors**: Truncated summary description and author list [apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx:112-114]().

### RequestCard (`RequestCard.tsx`)
`RequestCard` renders unfulfilled software requests [apps/frontend/remade-wiki/src/components/catalog/RequestCard.tsx:11-45](). It displays the original software name linked to its software page, request summary, suggested names, and interactive action slots (such as upvote counters or builder engagement triggers).

```mermaid
graph TD
    sub5["DirectoryPage.tsx"] --> sub6["EntryCard.tsx"]
    sub5 --> sub7["RequestCard.tsx"]
    sub6 --> sub8["Authors.tsx"]
    sub6 --> sub9["OriginalLinks.tsx"]
    sub6 --> sub10["ToolTargets.tsx"]
    sub7 --> sub11["CardDescription.tsx"]
```
*Sources: [apps/frontend/remade-wiki/src/components/catalog/EntryCard.tsx:1-117](), [apps/frontend/remade-wiki/src/components/catalog/RequestCard.tsx:1-45](), [apps/frontend/remade-wiki/src/components/pages/DirectoryPage.tsx:1-360]()*

---

## 3. Metadata, Authors, and Media Sub-components

Smaller compositional blocks format specific data fields across cards and detail pages:
- **Authors (`Authors.tsx`)**: Renders comma-separated list of author handles, mapping them to author route profiles (`/authors/[user]/`). Supports inline modes [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:75-76]().
- **Screenshots (`ProjectScreenshots.tsx`)**: Generates interactive lightbox or gallery previews from project screenshot declarations [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:40-45]().
- **Badges (`BadgeShareSection.tsx`)**: Provides badge markdown and embed snippets for repositories.

Sources: [apps/frontend/remade-wiki/src/components/pages/ProjectPage.tsx:1-252]()

---

## 4. Pagination Controls and Paginated Lists

To handle large collections without client-side performance degradation, lists use a pagination system split into list wrappers and control bars.

### PaginatedList and PaginationControls
- `PaginatedList` acts as a container that listens to filter and pagination events, showing or hiding child elements based on DOM datasets [apps/frontend/remade-wiki/src/components/pages/VendorsPage.tsx:34-39]().
- `PaginationControls` renders page jump buttons, previous/next arrows, and range indicators.
- In `DirectoryPage`, results are sliced in memory based on `pageSize`, current page state, and active URL search parameters (`q`, `category`, `language`, `platform`, `status`, `sort`) [apps/frontend/remade-wiki/src/components/pages/DirectoryPage.tsx:179-212]().

```mermaid
graph TD
    sub12["DirectoryPage.tsx"] --> sub13["ExploreFilters.tsx"]
    sub12 --> sub14["PaginationControls.tsx"]
    sub12 --> sub15["DirectoryCard.tsx"]
    sub14 --> sub16["URLSearchParams"]
```
*Sources: [apps/frontend/remade-wiki/src/components/pages/DirectoryPage.tsx:1-360]()*

---

# Page: Directory, Search and Filtering

# Directory, Search and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/components/catalog/DirectoryCard.tsx](apps/frontend/remade-wiki/src/components/catalog/DirectoryCard.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/SuiteCard.tsx](apps/frontend/remade-wiki/src/components/catalog/SuiteCard.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/ToolTargetLinks.tsx](apps/frontend/remade-wiki/src/components/catalog/ToolTargetLinks.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/ToolTargets.tsx](apps/frontend/remade-wiki/src/components/catalog/ToolTargets.tsx)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/lemon-studio.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/lemon-studio.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/arranger.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/arranger.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/hero.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/hero.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/mixer.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/mixer.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/piano-roll.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/piano-roll.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/suhina-daw/suhina.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/suhina-daw/suhina.yaml)
- [apps/frontend/remade-wiki/src/lib/directory.ts](apps/frontend/remade-wiki/src/lib/directory.ts)
- [apps/frontend/remade-wiki/src/styles/global.css](apps/frontend/remade-wiki/src/styles/global.css)
- [apps/frontend/remade-wiki/tests/react/tools.test.tsx](apps/frontend/remade-wiki/tests/react/tools.test.tsx)
- [apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts](apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts)
- [apps/frontend/remade-wiki/tests/unit/suites.test.ts](apps/frontend/remade-wiki/tests/unit/suites.test.ts)

</details>



This page details the implementation of directory record building, query normalization, search indexing, multi-faceted filtering, pagination, and request draft validation across the frontend libraries `apps/frontend/remade-wiki/src/lib/directory.ts`, `browse.ts`, `explore.ts`, and `request-draft.ts`.

---

## 1. Unified Directory Record Building

The frontend unifies projects, supporting tools, and unfulfilled software requests into a single standard structure called `DirectoryRecord`. This is constructed via `directoryRecords()` in `apps/frontend/remade-wiki/src/lib/directory.ts`.

The `DirectoryRecord` interface extends browse entry definitions to harmonize metadata like status, compatibility, language flags, and source repository stars:

```typescript
export interface DirectoryRecord extends BrowseEntry {
	id: string;
	kind: "project" | "tool" | "request";
	href: string;
	summary: string;
	description: string;
	target: string;
	aliases: string[];
	authors: string[];
	suites: { name: string; href: string }[];
	vendor: string;
	targets: { name: string; href: string }[];
	discord_server?: string;
	discord_thread?: string;
	originals?: { name: string; href: string }[];
	suggestedNames?: string[];
	fetchedAt?: string;
}
```
*Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:12-30`*

When catalog data is loaded, `directoryRecords` maps over both `catalog.entries` (projects and tools) and `catalog.requests`, resolving relationships such as vendor mapping, original software targets, suite memberships, and GitHub metadata cache timestamps (`fetchedAt`).

Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:48-156`

---

## 2. Query Normalization and Search Indexing

To handle messy user input, international characters, and whitespace discrepancies during search, query normalization is executed prior to evaluation.

```typescript
export const normalizeQuery = (value: string) =>
	value.normalize("NFKC").toLocaleLowerCase().trim().replace(/\s+/g, " ");
```
*Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:157-158`*

`normalizeQuery` applies Unicode NFKC normalization, converts text to lowercase, trims edges, and collapses multiple whitespace characters into single spaces.

### Search Scoring and Filtering

`searchDirectory()` uses a scoring function to rank exact name or alias matches above prefix matches, and prefix matches above substring matches:

```typescript
export function searchDirectory<T extends SearchRecord>(
	records: T[],
	query: string,
): T[] {
	const normalized = normalizeQuery(query);
	const terms = normalized.split(" ").filter(Boolean);
	if (!terms.length) return [];
	const score = (record: SearchRecord) =>
		[record.name, record.target, ...record.aliases].some(
			(name) => normalizeQuery(name) === normalized,
		)
			? 0
			: normalizeQuery(record.name).startsWith(normalized)
				? 1
				: 2;
	return records
		.filter((record) =>
			terms.every((term) => normalizeQuery(record.search).includes(term)),
		)
		.sort(
			(a, b) =>
				score(a) - score(b) ||
				a.name.localeCompare(b.name) ||
				a.id.localeCompare(b.id),
		);
}
```
*Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:159-184`*

Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:157-184`

---

## 3. Filtering, Sorting, and Pagination

Directory results can be queried and filtered by category, implementation language, platform, maturity status, and sort keys. This is managed by `directoryResults()`:

```typescript
export function directoryResults(
	records: DirectoryRecord[],
	filters: Record<string, string>,
	kind: "project" | "request",
) {
	return records
		.filter((record) =>
			kind === "request"
				? record.kind === "request" &&
					filterRequest(...)
				: record.kind !== "request" && filterEntries(record, filters),
		)
		.sort((a, b) =>
			kind === "request"
				? compareRequests(...)
				: compareEntries(a, b, filters.sort),
		);
}
```
*Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:185-221`*

### Pagination Layout

Pagination is fixed at a page size of **24** items per view (`pageSize = 24`) [apps/frontend/remade-wiki/src/lib/directory.ts:12](). Canonical page URIs are generated dynamically:
- Projects use `/explore/` or `/explore/page/{n}/` [apps/frontend/remade-wiki/src/lib/directory.ts:222-225]().
- Requests use `/requests/` [apps/frontend/remade-wiki/src/lib/directory.ts:222-225]().

Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:185-225`

---

## 4. Request Draft Storage and Validation

The request submission workflow relies on client-side storage, schema validation, and consent tracking for community policies. This is tested and specified in `apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts` and managed via `request-draft.ts`.

Key mechanisms include:
- **`validateDraft`**: Ensures required fields (such as `software_name` and explicit `policy_acknowledged: true`) are valid, rejecting unsafe URLs (e.g. `javascript:` schemes).
- **`saveDraft` / `restoreDraft`**: Persists form state to `localStorage` along with a timestamp and a `draftLifetime` window, handling policy version updates by resetting consent if the policy hash changes.

Sources: `apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts:97-177`

---

## 5. Architectural Data Flow Diagrams

The following diagrams illustrate the mapping between natural language user interactions and code entities, as well as the record-building pipeline.

```mermaid
graph TD
  UserQuery["User Input Query String"] --> NormalizeQuery["normalizeQuery() in directory.ts"]
  NormalizeQuery --> SplitTerms["Split & Filter Terms"]
  SplitTerms --> SearchFilter["searchDirectory() filtering records.search"]
  SearchFilter --> ScoreCalc["score() evaluation: Exact=0, Prefix=1, Substring=2"]
  ScoreCalc --> SortedResults["Sorted SearchRecord[] Array"]

  sub-graph-code["Code Entities"]
    NormalizeQuery
    searchDirectory
  end

  Sources: apps/frontend/remade-wiki/src/lib/directory.ts:157-184
```
*Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:157-184`*

```mermaid
graph TD
  CatalogData["CatalogData Source Files"] --> DirRecords["directoryRecords() in directory.ts"]
  DirRecords --> MapEntries["catalog.entries map"]
  DirRecords --> MapRequests["catalog.requests map"]
  MapEntries --> BuildBrowse["browseData() from explore.ts"]
  MapEntries --> TargetRes["toolTargets() / supportedProjectSlugs() from suites.ts"]
  MapRequests --> ReqMapping["Map to DirectoryRecord kind=request"]
  BuildBrowse --> UnifiedRecord["Unified DirectoryRecord[]"]
  TargetRes --> UnifiedRecord
  ReqMapping --> UnifiedRecord
  UnifiedRecord --> DirectoryResults["directoryResults() filter & sort"]
  DirectoryResults --> PaginatedUI["UI Components (DirectoryCard.tsx)"]

  Sources: apps/frontend/remade-wiki/src/lib/directory.ts:48-156, apps/frontend/remade-wiki/src/lib/directory.ts:185-221
```
*Sources: `apps/frontend/remade-wiki/src/lib/directory.ts:48-156`, `apps/frontend/remade-wiki/src/lib/directory.ts:185-221`*

---

# Page: Request Activity and Auth UI

# Request Activity and Auth UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/backend/remade-api/src/requests.rs](apps/backend/remade-api/src/requests.rs)
- [apps/backend/remade-api/src/session.rs](apps/backend/remade-api/src/session.rs)
- [apps/frontend/remade-wiki/.env.example](apps/frontend/remade-wiki/.env.example)
- [apps/frontend/remade-wiki/package.json](apps/frontend/remade-wiki/package.json)
- [apps/frontend/remade-wiki/src/components/auth/AuthMenu.tsx](apps/frontend/remade-wiki/src/components/auth/AuthMenu.tsx)
- [apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx](apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx)
- [apps/frontend/remade-wiki/src/components/auth/LoginButton.tsx](apps/frontend/remade-wiki/src/components/auth/LoginButton.tsx)
- [apps/frontend/remade-wiki/src/components/auth/UserDropdown.tsx](apps/frontend/remade-wiki/src/components/auth/UserDropdown.tsx)
- [apps/frontend/remade-wiki/src/components/requests/RequestActivityProvider.tsx](apps/frontend/remade-wiki/src/components/requests/RequestActivityProvider.tsx)
- [apps/frontend/remade-wiki/src/components/requests/RequestEngagement.tsx](apps/frontend/remade-wiki/src/components/requests/RequestEngagement.tsx)
- [apps/frontend/remade-wiki/src/components/requests/RequestPreview.tsx](apps/frontend/remade-wiki/src/components/requests/RequestPreview.tsx)
- [apps/frontend/remade-wiki/src/lib/auth-notifications.ts](apps/frontend/remade-wiki/src/lib/auth-notifications.ts)
- [apps/frontend/remade-wiki/src/lib/auth.ts](apps/frontend/remade-wiki/src/lib/auth.ts)
- [apps/frontend/remade-wiki/src/stores/auth-store.ts](apps/frontend/remade-wiki/src/stores/auth-store.ts)
- [apps/frontend/remade-wiki/src/stores/request-activity-store.ts](apps/frontend/remade-wiki/src/stores/request-activity-store.ts)
- [apps/frontend/remade-wiki/tests/react/auth-menu.test.tsx](apps/frontend/remade-wiki/tests/react/auth-menu.test.tsx)
- [apps/frontend/remade-wiki/tests/unit/auth.test.ts](apps/frontend/remade-wiki/tests/unit/auth.test.ts)
- [apps/frontend/remade-wiki/tests/unit/request-activity-store.test.ts](apps/frontend/remade-wiki/tests/unit/request-activity-store.test.ts)

</details>



## Purpose and Scope
This document details the frontend client-side authentication architecture, state management stores, authentication UI components (`AuthMenu`, `AuthProvider`, `UserDropdown`, `LoginButton`), request engagement components (`RequestActions`, `RequestEngagement`, `RequestPreview`), and request-activity bulk fetching with fallback error retries. It covers how the Astro frontend interfaces with the Rust Cloudflare Worker backend (`remade-api`) to handle user identity resolution, login hints, and community upvote/builder engagement metrics.

Sources: [apps/frontend/remade-wiki/src/lib/auth.ts:1-86](), [apps/frontend/remade-wiki/src/stores/auth-store.ts:1-81](), [apps/frontend/remade-wiki/src/stores/request-activity-store.ts:1-104]()

---

## Client-Side Authentication and Store
The authentication layer relies on secure HTTP-only cookies, a non-secret client-visible hint (`remade_login_hint=1`), and a Zustand state store (`createAuthStore`). 

### Core Authentication Utilities
* `apiUrl`: Resolves the base URL from `PUBLIC_REMADE_API_BASE_URL` or defaults to `https://api.remade.wiki/api/v1` [apps/frontend/remade-wiki/src/lib/auth.ts:3-5]().
* `usesActivityPreview()`: Determines whether local preview mode is active during development when no API URL is set [apps/frontend/remade-wiki/src/lib/auth.ts:9-11]().
* `accountSchema`: A Valibot schema validating the user's UUIDv7 identifier, display name, avatar URL, and OAuth identities (`github` or `discord`) [apps/frontend/remade-wiki/src/lib/auth.ts:13-23]().
* `hasLoginHint()`: Inspects document cookies to quickly detect the `remade_login_hint=1` cookie before executing authoritative fetch requests [apps/frontend/remade-wiki/src/lib/auth.ts:31-35]().
* `clearLoginHint()`: Clears the login hint cookie across the root and domain paths on sign-out or 401 Unauthorized responses [apps/frontend/remade-wiki/src/lib/auth.ts:37-51]().
* `resolveAccount()`: Fetches session data from `${apiUrl}/auth/me` with `credentials: "include"` [apps/frontend/remade-wiki/src/lib/auth.ts:53-71]().
* `logout()`: Posts to `${apiUrl}/auth/logout` and clears local hint indicators [apps/frontend/remade-wiki/src/lib/auth.ts:73-86]().

### Authentication Store (`AuthStore`)
Managed via Zustand in `createAuthStore()`, tracking `status` (`"checking"`, `"signed-in"`, `"signed-out"`, `"unavailable"`), current `account`, and execution flags [apps/frontend/remade-wiki/src/stores/auth-store.ts:13-21]().
* `initialize()`: Checks `hasLoginHint()`. If absent, immediately marks the session as `"signed-out"`. Otherwise, invokes `resolveAccount()`, dispatches a custom `remade-auth-changed` DOM event, and triggers login announcements [apps/frontend/remade-wiki/src/stores/auth-store.ts:38-61]().
* `signOut()`: Invokes `logout()`, synchronizes state to `null`, dispatches `remade-auth-changed`, and displays a success toast [apps/frontend/remade-wiki/src/stores/auth-store.ts:62-79]().

```mermaid
title "Auth Resolution and State Synchronization Flow"
graph TD
    subGraphAuthLib["apps/frontend/remade-wiki/src/lib/auth.ts"]
        B1["hasLoginHint(document.cookie)"] --> B2{"Hint Present?"}
        B2 -- "No" --> B3["Status: signed-out"]
        B2 -- "Yes" --> B4["resolveAccount(signal)"]
        B4 --> B5["Valibot Parse accountSchema"]
    end
    subGraphAuthStore["apps/frontend/remade-wiki/src/stores/auth-store.ts"]
        A1["createAuthStore.initialize()"] --> B1
        B5 --> A2["Set status: signed-in / signed-out"]
        A2 --> A3["Dispatch remade-auth-changed Event"]
    end
```
Sources: [apps/frontend/remade-wiki/src/lib/auth.ts:1-86](), [apps/frontend/remade-wiki/src/stores/auth-store.ts:1-81]()

---

## Auth UI Components
The user interface integrates React components to display the authentication state, handle dropdown menus, and render login controls.
* `AuthProvider`: Initializes the auth store context and runs initialization routines upon mounting.
* `AuthMenu`: Combines `LoginButton` and `UserDropdown` to render the correct header view depending on whether the session is checked, signed-in, or signed-out.
* `UserDropdown`: Renders user profile information, provider identity handles, and triggers sign-out workflows.
* `LoginButton`: Redirects users to GitHub or Discord OAuth flows.

```mermaid
title "Auth Component Hierarchy"
graph TD
    UI1["AuthProvider.tsx"] --> UI2["AuthMenu.tsx"]
    UI2 --> UI3["LoginButton.tsx"]
    UI2 --> UI4["UserDropdown.tsx"]
    UI4 --> UI5["signOut() in auth-store.ts"]
```
Sources: [apps/frontend/remade-wiki/tests/react/auth-menu.test.tsx:1-56](), [apps/frontend/remade-wiki/src/stores/auth-store.ts:1-93]()

---

## Request Activity State and Bulk Fetching
Request metrics (upvotes, builders, user engagement status) are managed via `createRequestActivityStore` and fetched in bulk through `readRequestActivity`.

### Request Activity Store (`RequestActivityStore`)
Defined in `apps/frontend/remade-wiki/src/stores/request-activity-store.ts`, managing upvote/builder counters and mutation states:
* `load(signal)`: Fetches authoritative activity records from the backend API, accepting a list of original request IDs for bulk resolution [apps/frontend/remade-wiki/src/stores/request-activity-store.ts:33-59]().
* `change(original, action)`: Dispatches an upvote/unvote/build/unbuild mutation via `changeRequestActivity()`. If unauthenticated, triggers `promptLoginToVote()` [apps/frontend/remade-wiki/src/stores/request-activity-store.ts:60-91]().

### Backend Activity Endpoint (`remade-api`)
Implemented in `apps/backend/remade-api/src/requests.rs`, aggregating counts from Cloudflare D1 SQL tables (`request_upvotes`, `request_builders`) [apps/backend/remade-api/src/requests.rs:34-83]().
* `activity()`: Parses query parameters, checks user authentication status using `session::user_id()`, executes a unified SQL query grouping upvotes and builders, and returns an array of `Activity` items mapped against catalog snapshots [apps/backend/remade-api/src/requests.rs:34-83]().
* `change()`: Validates request slugs and executes parameterized `INSERT ... ON CONFLICT DO NOTHING` or `DELETE` statements depending on the requested action (`upvote`, `unvote`, `build`, `unbuild`) [apps/backend/remade-api/src/requests.rs:85-118]().

```mermaid
title "Request Activity Bulk Fetching and Mutation Flow"
graph TD
    Store["createRequestActivityStore.load()"] -->|Fetch| ApiLib["readRequestActivity()"]
    ApiLib -->|GET /api/v1/requests| RustWorker["requests.rs: activity()"]
    RustWorker --> D1["Cloudflare D1 DB"]
    D1 -->|request_upvotes / request_builders| RustWorker
    RustWorker -->|JSON Payload| Store
    Store -->|State Update| UI["RequestActivityProvider"]
```
Sources: [apps/backend/remade-api/src/requests.rs:1-118](), [apps/frontend/remade-wiki/src/stores/request-activity-store.ts:1-104]()

---

## Request Engagement Components
Request engagement UI is structured around provider boundaries and action buttons.
* `RequestActivityProvider`: Wraps child nodes with `RequestActivityContext`, instantiating the request activity store filtered by target original IDs, and listens to `remade-auth-changed` events to reload engagement state [apps/frontend/remade-wiki/src/components/requests/RequestActivityProvider.tsx:1-35]().
* `ActivityNotice`: Renders status messages when request counters are unavailable or writes fail [apps/frontend/remade-wiki/src/components/requests/RequestActivityProvider.tsx:37-49]().
* `RequestEngagement`: Standalone wrapper providing activity context for a single request original [apps/frontend/remade-wiki/src/components/requests/RequestEngagement.tsx:1-10]().
* `RequestPreview`: Bulk renders request directory cards wrapped inside a `RequestActivityProvider` [apps/frontend/remade-wiki/src/components/requests/RequestPreview.tsx:1-24]().

Sources: [apps/frontend/remade-wiki/src/components/requests/RequestActivityProvider.tsx:1-49](), [apps/frontend/remade-wiki/src/components/requests/RequestPreview.tsx:1-24](), [apps/frontend/remade-wiki/src/components/requests/RequestEngagement.tsx:1-10]()

---

# Page: Legal Pages and Disclaimers

# Legal Pages and Disclaimers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx](apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx)
- [apps/frontend/remade-wiki/src/components/legal/LegalDocumentPage.tsx](apps/frontend/remade-wiki/src/components/legal/LegalDocumentPage.tsx)
- [apps/frontend/remade-wiki/src/content/DISCLAIMER.md](apps/frontend/remade-wiki/src/content/DISCLAIMER.md)
- [apps/frontend/remade-wiki/src/content/legal/privacy.md](apps/frontend/remade-wiki/src/content/legal/privacy.md)
- [apps/frontend/remade-wiki/src/content/legal/terms.md](apps/frontend/remade-wiki/src/content/legal/terms.md)
- [apps/frontend/remade-wiki/src/lib/legal.ts](apps/frontend/remade-wiki/src/lib/legal.ts)
- [apps/frontend/remade-wiki/src/pages/[legal].astro](apps/frontend/remade-wiki/src/pages/[legal].astro)
- [apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro](apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro)
- [apps/frontend/remade-wiki/src/pages/requests/new.astro](apps/frontend/remade-wiki/src/pages/requests/new.astro)
- [apps/frontend/remade-wiki/tests/e2e/site.spec.ts](apps/frontend/remade-wiki/tests/e2e/site.spec.ts)
- [apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx](apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx)
- [apps/frontend/remade-wiki/tests/unit/legal.test.ts](apps/frontend/remade-wiki/tests/unit/legal.test.ts)
- [docs/LEGAL.md](docs/LEGAL.md)

</details>



This section details the technical architecture, validation rules, routing logic, and component implementations for Remade's legal documentation (`terms.md`, `privacy.md`, and `DISCLAIMER.md`), publication validation (`src/lib/legal.ts`), Astro dynamic routing (`src/pages/[legal].astro`), development-only previews (`src/pages/legal-preview/[...preview].astro`), and the interactive agreement preview component (`src/components/legal/AgreementPreview.tsx`).

---

## Legal Content Architecture and Validation (`src/lib/legal.ts`)

Publication of legal pages in Remade is treated as a reviewed content update controlled by explicit metadata and content checks rather than environment-variable switches [docs/LEGAL.md:9](). The data structures and pure validation functions are defined in `apps/frontend/remade-wiki/src/lib/legal.ts`.

The module exports the `LegalSlug` union type (`"terms" | "privacy"`), the `LegalDocument` object schema, and the primary `legalDocuments` manifest [apps/frontend/remade-wiki/src/lib/legal.ts:1-27](). Each document record contains a slug, a title, a status (`"draft" | "published"`), an ISO date string (`lastUpdated`), and a boolean flag (`operatorApproved`) [apps/frontend/remade-wiki/src/lib/legal.ts:3-9]().

### Core Validation Functions

- `formatLegalDate(date: string)`: Formats an ISO date string into a localized long date (e.g., "October 27, 2026") using `Intl.DateTimeFormat` with UTC timezone [apps/frontend/remade-wiki/src/lib/legal.ts:29-36]().
- `unresolvedLegalFields(text: string)`: Scans Markdown source text for bracketed placeholder patterns like `[[FIELD_NAME]]`, deduplicates matches using a `Set`, and returns a sorted array of unique unresolved field names [apps/frontend/remade-wiki/src/lib/legal.ts:38-44]().
- `legalPublicationIssues(document: LegalDocument, source: string)`: Assesses whether a document is eligible for production publication by asserting:
  - `document.status === "published"` [apps/frontend/remade-wiki/src/lib/legal.ts:51]()
  - `document.operatorApproved === true` [apps/frontend/remade-wiki/src/lib/legal.ts:52]()
  - A valid ISO `lastUpdated` date format (`YYYY-MM-DD`) matching the source file's `**Last Updated:**` header (checked via regex and `formatLegalDate`) [apps/frontend/remade-wiki/src/lib/legal.ts:53-64]()
  - Zero remaining unresolved placeholders [apps/frontend/remade-wiki/src/lib/legal.ts:66-67]()
  - Absence of draft warning flags (`DRAFT FOR REVIEW`) [apps/frontend/remade-wiki/src/lib/legal.ts:68-69]()
- `legalRoutes(development: boolean, sources: Record<LegalSlug, string>, documents)`: Filters or validates documents for route generation. If a document is marked `published`, it runs `legalPublicationIssues`, throwing an `Error` if any check fails [apps/frontend/remade-wiki/src/lib/legal.ts:73-87](). Draft documents are filtered out unless `development` is `true` [apps/frontend/remade-wiki/src/lib/legal.ts:83-85]().
- `legalNavigation(development: boolean, documents)`: Filters navigation links based on the development flag, surfacing drafts only in development environments [apps/frontend/remade-wiki/src/lib/legal.ts:89-96]().

```mermaid
title "Legal Publication Validation Data Flow"
graph TD
  A["legalDocuments"] --> B["legalRoutes(development, sources)"]
  C["terms.md / privacy.md"] --> D["unresolvedLegalFields(source)"]
  C --> E["Last Updated Header Parse"]
  B --> F{"document.status == published?"}
  F -- Yes --> G["legalPublicationIssues(document, source)"]
  G --> H{"Issues Detected?"}
  H -- Yes --> I["throw new Error(...)"]
  H -- No --> J["Emit Production Route"]
  F -- No --> K{"development == true?"}
  K -- Yes --> L["Emit Dev Route"]
  K -- No --> M["Omit Route"]

  classDef default font-family:monospace;
```

**Sources:** `apps/frontend/remade-wiki/src/lib/legal.ts:1-97]`, `docs/LEGAL.md:1-11]`

---

## Astro Route Generation and Rendering (`[legal].astro`)

Dynamic routing for legal documents is handled by `apps/frontend/remade-wiki/src/pages/[legal].astro`. This route leverages Astro's SSG capabilities combined with raw content imports from Markdown files.

### Static Path Generation

In `getStaticPaths()`, raw contents from `terms.md` and `privacy.md` are passed to `legalRoutes()`, evaluating `import.meta.env.DEV` to determine whether draft documents should generate static pages [apps/frontend/remade-wiki/src/pages/[legal].astro:8-14]():

```typescript
export function getStaticPaths() {
	const sources = { terms: terms.rawContent(), privacy: privacy.rawContent() };
	return legalRoutes(import.meta.env.DEV, sources).map((document) => ({
		params: { legal: document.slug },
		props: { document },
	}));
}
```

### Component Rendering Pipeline

The page extracts Astro props (`document`), resolves the corresponding Markdown module (`terms` or `privacy`), extracts `Content` and `getHeadings()`, and detects draft status [apps/frontend/remade-wiki/src/pages/[legal].astro:16-19](). It then wraps the output in `Layout.astro` and renders `LegalDocumentPage.tsx`, passing metadata, headings, and unresolved fields [apps/frontend/remade-wiki/src/pages/[legal].astro:22-35]().

```mermaid
title "Astro Legal Route Generation and Rendering Pipeline"
graph TD
  A["[legal].astro getStaticPaths()"] --> B["terms.rawContent() / privacy.rawContent()"]
  B --> C["legalRoutes(import.meta.env.DEV, sources)"]
  C --> D["Map to Static Paths /params & /props"]
  D --> E["Layout.astro Document Shell"]
  E --> F["LegalDocumentPage.tsx Component"]
  F --> G["<Content /> Rendered Markdown"]
  F --> H["Markdown Headings & unresolvedLegalFields()"]

  classDef default font-family:monospace;
```

Additionally, the page defines scoped print media styles (`@media print`) that strip unnecessary headers, footers, and auth components, format tables, and enforce high-contrast rules for printed copies [apps/frontend/remade-wiki/src/pages/[legal].astro:37-86]().

**Sources:** `apps/frontend/remade-wiki/src/pages/[legal].astro:1-87]`

---

## Development-Only Previews and `AgreementPreview.tsx`

To preview account-agreement UX without establishing a live database migration or mandatory account-agreement gate, Remade implements a development-only route at `apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro` [docs/LEGAL.md:12-16]().

### Route Guard and Preview Layout

`getStaticPaths()` returns `[{ params: { preview: undefined } }]` strictly when `import.meta.env.DEV` is `true`, and an empty array otherwise [apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro:6-8](). The page displays document lists, metadata statuses, and mounts the interactive `AgreementPreview` component with client-side hydration (`client:load`) [apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro:20-41]().

### `AgreementPreview` Component Logic

The `AgreementPreview` React component (`apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx`) maintains local React state:
- `agreed`: boolean tracking whether the terms and privacy checkbox is checked [apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx:4]()
- `continued`: boolean tracking whether the user clicked the continue button [apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx:5]()

```mermaid
title "AgreementPreview Interaction State Machine"
graph TD
  A["Initial Render: agreed=false, continued=false"] --> B["Checkbox Unchecked"]
  B --> C["Continue Button Disabled"]
  B --> D["User Clicks Checkbox"]
  D --> E["agreed=true"]
  E --> F["Continue Button Enabled"]
  F --> G["User Clicks Continue"]
  G --> H["continued=true"]
  H --> I["Render status role='status': No agreement recorded"]
  D --> J["User Unchecks Checkbox"]
  J --> K["agreed=false, continued=false"]
  K --> B

  classDef default font-family:monospace;
```

Crucially, submitting the form performs no network requests, stores no cookies, modifies no persistent storage, and triggers no OAuth authentication flow; it purely demonstrates the interaction mechanics [apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx:21-78](), [docs/LEGAL.md:14]().

**Sources:** `apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro:1-49]`, `apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx:1-80]`, `docs/LEGAL.md:12-16]`

---

## Static Content and `DISCLAIMER.md`

Remade maintains key static legal notices in Markdown files located under `src/content/`:
- `apps/frontend/remade-wiki/src/content/DISCLAIMER.md`: Serves as the primary public-facing disclaimer covering independent development, clean-room software precedents (*Sega v. Accolade*, *Sony v. Connectix*, *Google v. Oracle*), third-party project disclaimers, trademark notices, account data handling summaries, and intellectual property reporting contacts (`admin@remade.wiki`) [apps/frontend/remade-wiki/src/content/DISCLAIMER.md:1-56]().
- `apps/frontend/remade-wiki/src/content/legal/terms.md`: Comprehensive Terms of Service governing `remade.wiki`, `api.remade.wiki`, and Remade Launcher services operated by Replicraft [apps/frontend/remade-wiki/src/content/legal/terms.md:1-56]().
- `apps/frontend/remade-wiki/src/content/legal/privacy.md`: Detailed Privacy Policy describing data collection categories (account info, request activity, public contributions, technical logs), cookies/storage handling, legal bases, and service provider disclosures [apps/frontend/remade-wiki/src/content/legal/privacy.md:1-136]().

### Key Operator Decisions Incorporated
- **Operator Legal Name**: Replicraft [docs/LEGAL.md:20]().
- **Governing Law**: State of California, preserving mandatory consumer protections [docs/LEGAL.md:21]().
- **Dispute Resolution**: Good-faith informal efforts followed by state or federal courts in San Francisco County [docs/LEGAL.md:22]().
- **Minimum Account Age**: 13 years old, respecting higher applicable provider requirements [docs/LEGAL.md:23]().
- **Metadata Standard**: `LastUpdated` header with no separate version or effective date fields [docs/LEGAL.md:24]().

**Sources:** `apps/frontend/remade-wiki/src/content/DISCLAIMER.md:1-57]`, `apps/frontend/remade-wiki/src/content/legal/terms.md:1-56]`, `apps/frontend/remade-wiki/src/content/legal/privacy.md:1-136]`, `docs/LEGAL.md:18-25]`

---

## Testing Strategy

Legal pages, route generation, and interactive previews are verified across unit, React browser, and end-to-end testing suites.

### Unit Tests (`legal.test.ts`)
Vitest unit tests in `apps/frontend/remade-wiki/tests/unit/legal.test.ts` assert:
- Draft routes and footer links are omitted from production configurations but present in development [apps/frontend/remade-wiki/tests/unit/legal.test.ts:28-36]().
- Matching approved metadata and absence of placeholders permit route emission [apps/frontend/remade-wiki/tests/unit/legal.test.ts:38-41]().
- Invalid dates, missing approval flags, remaining placeholders (`[[OPERATOR_LEGAL_NAME]]`), or draft warning text throw publication errors [apps/frontend/remade-wiki/tests/unit/legal.test.ts:43-66]().
- Real published documents load successfully, contain zero unresolved fields, and reflect the October 27, 2026 update date [apps/frontend/remade-wiki/tests/unit/legal.test.ts:74-98]().

### React Browser Tests (`agreement-preview.test.tsx`)
Vitest browser tests in `apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx` verify that `AgreementPreview` starts with an unchecked box and a disabled continue button, correctly links to `/terms/` and `/privacy/`, requires checkbox interaction to enable submission, and renders status text confirming no agreement was recorded [apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx:5-28]().

### End-to-End Tests (`site.spec.ts`)
Playwright E2E tests in `apps/frontend/remade-wiki/tests/e2e/site.spec.ts` validate public legal routes, sitemap integration, and anonymous navigation boundaries [apps/frontend/remade-wiki/tests/e2e/site.spec.ts:155-220]().

**Sources:** `apps/frontend/remade-wiki/tests/unit/legal.test.ts:1-100]`, `apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx:1-29]`, `apps/frontend/remade-wiki/tests/e2e/site.spec.ts:155-220]`

---

# Page: Backend Auth Worker (remade-api)

# Backend Auth Worker (remade-api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backend.yml](.github/workflows/backend.yml)
- [apps/backend/remade-api/migrations/0006_create_identity_emails.sql](apps/backend/remade-api/migrations/0006_create_identity_emails.sql)
- [apps/backend/remade-api/scripts/build.sh](apps/backend/remade-api/scripts/build.sh)
- [apps/backend/remade-api/scripts/deploy.sh](apps/backend/remade-api/scripts/deploy.sh)
- [apps/backend/remade-api/src/email.rs](apps/backend/remade-api/src/email.rs)
- [apps/backend/remade-api/src/lib.rs](apps/backend/remade-api/src/lib.rs)
- [apps/frontend/remade-wiki/src/lib/request-activity.ts](apps/frontend/remade-wiki/src/lib/request-activity.ts)
- [apps/frontend/remade-wiki/tests/auth/worker.test.ts](apps/frontend/remade-wiki/tests/auth/worker.test.ts)
- [apps/frontend/remade-wiki/tests/unit/request-activity.test.ts](apps/frontend/remade-wiki/tests/unit/request-activity.test.ts)
- [docs/AUTH.md](docs/AUTH.md)

</details>



The `remade-api` package is a Rust-based Cloudflare Worker that provides backend services for the static Remade wiki frontend [docs/AUTH.md:1-3](). It handles authentication (GitHub and Discord OAuth), session management, secure cookies, and community request engagement APIs (upvotes and builder indications) backed by a Cloudflare D1 database [docs/AUTH.md:1-3](). 

Sources: [docs/AUTH.md:1-3]()

```mermaid
graph TD
    Client["Frontend Astro Wiki"] -->|"HTTP Fetch"| WorkerEntry["lib.rs fetch()"]
    WorkerEntry -->|"Route Dispatch"| Router["lib.rs route()"]
    Router --> AuthMod["auth.rs"]
    Router --> SessionMod["session.rs"]
    Router --> RequestsMod["requests.rs"]
    Router --> CatalogMod["request_catalog.rs"]
    AuthMod --> DB["db.rs (Cloudflare D1)"]
    SessionMod --> DB
    RequestsMod --> DB
    CatalogMod --> DB
```
Sources: [apps/backend/remade-api/src/lib.rs:17-155](), [apps/backend/remade-api/src/lib.rs:1-11]()

## 4.1 Authentication and Sessions

The worker handles authentication via external identity providers (GitHub and Discord) utilizing the OAuth 2.0 authorization code flow with PKCE S256 security hardening [docs/AUTH.md:17](). Users are identified internally using independent `UUIDv7` tokens, separating system identities from provider-specific numeric or string IDs [docs/AUTH.md:3](). Session tokens are cryptographically hashed before storage, and account linking relies on verified email fingerprinting (`email.rs`) to prevent duplicate accounts across providers [docs/AUTH.md:3](), [apps/backend/remade-api/src/email.rs:12-36](). 

For full technical details, schema definitions, and security measures implemented in `auth.rs`, `session.rs`, `security.rs`, and `email.rs`, see [Authentication and Sessions](#4.1).

Sources: [docs/AUTH.md:1-17](), [apps/backend/remade-api/src/email.rs:12-36]()

## 4.2 Requests API and D1 Database

The request engagement system exposes endpoints through `requests.rs` and `request_catalog.rs` to allow authenticated users to upvote software requests or register as builders [docs/AUTH.md:3](), [apps/backend/remade-api/src/lib.rs:75-76](). State changes are recorded in SQLite tables inside Cloudflare D1 [docs/AUTH.md:3](). The backend synchronizes its valid request IDs against catalog snapshots (`request-slugs.txt`) fetched from GitHub repository trees to ensure request integrity [apps/frontend/remade-wiki/tests/auth/worker.test.ts:112-129](). The frontend communicates with these endpoints using structured JSON contracts validated via Valibot [apps/frontend/remade-wiki/src/lib/request-activity.ts:1-13]().

For detailed endpoint contracts, migration scripts, and D1 table structures, see [Requests API and D1 Database](#4.2).

Sources: [apps/backend/remade-api/src/lib.rs:75-76](), [apps/frontend/remade-wiki/src/lib/request-activity.ts:1-65](), [apps/frontend/remade-wiki/tests/auth/worker.test.ts:112-129]()

## 4.3 Worker Configuration and Deployment

Configuration management is handled by `config.rs`, which parses environment variables, API origins, and secret keys [apps/backend/remade-api/src/lib.rs:19-26](). The local development environment utilizes Miniflare and `.dev.vars` files, while production deployments use Wrangler configuration templates generated via `configure-wrangler.mjs` [apps/frontend/remade-wiki/tests/auth/worker.test.ts:60-106](), [apps/backend/remade-api/scripts/deploy.sh:10](). The build pipeline compiles Rust source code to WebAssembly (`wasm32-unknown-unknown`) using `worker-build` inside `build.sh` [apps/backend/remade-api/scripts/build.sh:1-25](), governed by CI workflows in GitHub Actions [`.github/workflows/backend.yml:1-81]()`.

For step-by-step operator setup, Wrangler configurations, and build/deploy scripts, see [Worker Configuration and Deployment](#4.3).

Sources: [.github/workflows/backend.yml:1-80](), [apps/backend/remade-api/scripts/build.sh:1-25](), [apps/backend/remade-api/scripts/deploy.sh:1-13](), [apps/frontend/remade-wiki/tests/auth/worker.test.ts:60-106]()

```mermaid
sequenceDiagram
    participant User as "Browser Client"
    participant Worker as "lib.rs fetch()"
    participant AuthRoute as "auth.rs callback()"
    participant SessionStore as "session.rs"
    participant Database as "db.rs (Cloudflare D1)"

    User->>Worker: "GET /api/v1/auth/github/callback?code=..."
    Worker->>AuthRoute: "route()" dispatches request
    AuthRoute->>AuthRoute: "Verify PKCE & exchange code"
    AuthRoute->>Database: "Upsert user_identities & users"
    AuthRoute->>SessionStore: "Create session & hash token"
    SessionStore->>Database: "INSERT INTO user_sessions"
    AuthRoute->>User: "Set-Cookie: remade_session=... & Redirect 302"
```
Sources: [apps/backend/remade-api/src/lib.rs:66-155](), [docs/AUTH.md:3]()

---

# Page: Authentication and Sessions

# Authentication and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backend.yml](.github/workflows/backend.yml)
- [apps/backend/remade-api/migrations/0006_create_identity_emails.sql](apps/backend/remade-api/migrations/0006_create_identity_emails.sql)
- [apps/backend/remade-api/scripts/build.sh](apps/backend/remade-api/scripts/build.sh)
- [apps/backend/remade-api/scripts/deploy.sh](apps/backend/remade-api/scripts/deploy.sh)
- [apps/backend/remade-api/src/email.rs](apps/backend/remade-api/src/email.rs)
- [apps/backend/remade-api/src/session.rs](apps/backend/remade-api/src/session.rs)
- [apps/frontend/remade-wiki/src/components/auth/AuthMenu.tsx](apps/frontend/remade-wiki/src/components/auth/AuthMenu.tsx)
- [apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx](apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx)
- [apps/frontend/remade-wiki/src/components/auth/LoginButton.tsx](apps/frontend/remade-wiki/src/components/auth/LoginButton.tsx)
- [apps/frontend/remade-wiki/src/components/auth/UserDropdown.tsx](apps/frontend/remade-wiki/src/components/auth/UserDropdown.tsx)
- [apps/frontend/remade-wiki/src/lib/auth-notifications.ts](apps/frontend/remade-wiki/src/lib/auth-notifications.ts)
- [apps/frontend/remade-wiki/src/stores/auth-store.ts](apps/frontend/remade-wiki/src/stores/auth-store.ts)
- [docs/AUTH.md](docs/AUTH.md)

</details>



The purpose and scope of this section cover the implementation of authentication, OAuth flows (GitHub and Discord), PKCE protection, UUIDv7 user generation, session token hashing, account linking, identity email fingerprinting, and security hardening located in `apps/backend/remade-api/src/` (`auth.rs`, `session.rs`, `security.rs`, `email.rs`) and corresponding frontend synchronization layers [docs/AUTH.md:1-7]().

---

## 1. OAuth Integration and PKCE Flows

Remade supports two authentication providers: GitHub and Discord. Both workflows integrate via Cloudflare Worker API endpoints hosted at `https://api.remade.wiki/api/v1/auth/` [docs/AUTH.md:1-3]().

- **Discord**: Implements the authorization code flow with PKCE S256 and requests `identify email` scopes [docs/AUTH.md:17](). Callbacks validate the exact `https://discord.com` issuer using authorization-server metadata before exchanging codes [docs/AUTH.md:17]().
- **GitHub**: Requests `user:email` scopes to read verified private and secondary addresses via `/user/emails` [docs/AUTH.md:17](). Callbacks enforce the `https://github.com/login/oauth` issuer [docs/AUTH.md:19]().

Tokens are discarded immediately after retrieving user profile information; refresh tokens are never persisted [docs/AUTH.md:17]().

```mermaid
graph TD
    A["UserAction"] --> B["LoginButton.tsx"]
    B --> C["auth.rs:login_endpoint"]
    C --> D["Discord/GitHub OAuth API"]
    D --> E["auth.rs:callback_endpoint"]
    E --> F["security.rs:verify_pkce"]
    F --> G["email.rs:fingerprint_email"]
    G --> H["D1Database:users"]

    sub-graph-sources
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    end
```
*Diagram 1: OAuth Authentication and PKCE verification flow mapping frontend components to backend handlers in `auth.rs` and `security.rs`.*

**Sources:**
- `docs/AUTH.md` [docs/AUTH.md:1-37]()
- `apps/backend/remade-api/src/session.rs` [apps/backend/remade-api/src/session.rs:1-81]()

---

## 2. Identity Management, UUIDv7, and Account Linking

Authentication cleanly separates user identity from request engagement metrics. Users are identified independently of their vendor IDs using **UUIDv7** identifiers generated by Remade [docs/AUTH.md:3](). 

Multiple external identities (e.g., a GitHub account and a Discord account) can link to a single Remade user entity [docs/AUTH.md:3](). Duplicate-account checking relies on verified email address fingerprints [docs/AUTH.md:17]() rather than plaintext storage.

Migration `0006_create_identity_emails.sql` introduces the `identity_emails` table and a strict SQLite trigger to prevent distinct users from claiming the same verified email hash [docs/AUTH.md:33](), [apps/backend/remade-api/migrations/0006_create_identity_emails.sql:1-21]().

```mermaid
graph TD
    A["user_identities"] -->|references| B["users (UUIDv7)"]
    A -->|1:N| C["identity_emails"]
    C -->|enforces| D["identity_emails_same_user"]
    
    sub-graph-sources
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    end
```
*Diagram 2: Database relationship structure enforcing secure account linking and email uniqueness via triggers.*

**Sources:**
- `docs/AUTH.md` [docs/AUTH.md:1-37]()
- `apps/backend/remade-api/migrations/0006_create_identity_emails.sql` [apps/backend/remade-api/migrations/0006_create_identity_emails.sql:1-21]()

---

## 3. Session Tokens, Hashing, and Security Hardening

Session handling in `session.rs` and `security.rs` isolates raw tokens from database records. 

- **Token Generation**: `session::create` generates a secure random token using `security::token()` [apps/backend/remade-api/src/session.rs:36-50]().
- **Hashing**: Raw session tokens are never stored directly in the database. Instead, `session::fingerprint` and `session::user_id` compare `token_hash(&raw_token)` against stored `token_hash` column values [apps/backend/remade-api/src/session.rs:15-34]().
- **Cookie Security**: HTTP-only session cookies are configured via `Config` settings with explicit expiration parameters (`SESSION_SECONDS`) [apps/backend/remade-api/src/session.rs:73-81]().
- **Logout Execution**: `session::logout` clears session entries from the D1 database table `user_sessions` and invalidates the browser cookie by setting its max-age to `0` [apps/backend/remade-api/src/session.rs:65-81]().

**Sources:**
- `apps/backend/remade-api/src/session.rs` [apps/backend/remade-api/src/session.rs:1-81]()

---

## 4. Frontend State Synchronization and Notifications

The frontend manages authentication state via a provider-scoped Zustand store (`src/stores/auth-store.ts`) paired with React context wrappers (`AuthProvider.tsx`) [apps/frontend/remade-wiki/src/stores/auth-store.ts:1-93](), [apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx:1-24]().

- **Login Hints**: The client checks `hasLoginHint(document.cookie)` before executing expensive account resolution queries against the backend API [apps/frontend/remade-wiki/src/stores/auth-store.ts:38-43]().
- **Event Synchronization**: Separate authentication islands communicate state updates across the DOM using validated custom events carrying `remade-auth-changed` payloads [docs/AUTH.md:7](), [apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx:9-21]().
- **Notifications**: Successful logins trigger toast notifications via `Sonner` through `announceLogin`, guarded by short-lived session-storage markers to prevent duplicate alerts on page reloads [docs/AUTH.md:7-9](), [apps/frontend/remade-wiki/src/lib/auth-notifications.ts:30-59]().

**Sources:**
- `docs/AUTH.md` [docs/AUTH.md:1-37]()
- `apps/frontend/remade-wiki/src/stores/auth-store.ts` [apps/frontend/remade-wiki/src/stores/auth-store.ts:1-93]()
- `apps/frontend/remade-wiki/src/lib/auth-notifications.ts` [apps/frontend/remade-wiki/src/lib/auth-notifications.ts:1-59]()
- `apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx` [apps/frontend/remade-wiki/src/components/auth/AuthProvider.tsx:1-24]()

---

# Page: Requests API and D1 Database

# Requests API and D1 Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/backend/remade-api/src/lib.rs](apps/backend/remade-api/src/lib.rs)
- [apps/backend/remade-api/src/requests.rs](apps/backend/remade-api/src/requests.rs)
- [apps/frontend/remade-wiki/src/components/requests/RequestActivityProvider.tsx](apps/frontend/remade-wiki/src/components/requests/RequestActivityProvider.tsx)
- [apps/frontend/remade-wiki/src/components/requests/RequestEngagement.tsx](apps/frontend/remade-wiki/src/components/requests/RequestEngagement.tsx)
- [apps/frontend/remade-wiki/src/components/requests/RequestPreview.tsx](apps/frontend/remade-wiki/src/components/requests/RequestPreview.tsx)
- [apps/frontend/remade-wiki/src/lib/request-activity.ts](apps/frontend/remade-wiki/src/lib/request-activity.ts)
- [apps/frontend/remade-wiki/src/stores/request-activity-store.ts](apps/frontend/remade-wiki/src/stores/request-activity-store.ts)
- [apps/frontend/remade-wiki/tests/auth/worker.test.ts](apps/frontend/remade-wiki/tests/auth/worker.test.ts)
- [apps/frontend/remade-wiki/tests/unit/request-activity-store.test.ts](apps/frontend/remade-wiki/tests/unit/request-activity-store.test.ts)
- [apps/frontend/remade-wiki/tests/unit/request-activity.test.ts](apps/frontend/remade-wiki/tests/unit/request-activity.test.ts)

</details>



## Purpose and Scope

This page covers the implementation of the requests API (`requests.rs` and `request_catalog.rs`), the Cloudflare D1 database schema for upvotes and builders, the `request-slugs.txt` cache synchronization mechanism, and the frontend client contract (`request-activity.ts` and `request-activity-store.ts`).

Sources: `apps/backend/remade-api/src/lib.rs:1-164]`, `apps/backend/remade-api/src/requests.rs:1-119]()`

---

## 1. Request Routing and API Endpoints

The Cloudflare Worker routes API requests through `apps/backend/remade-api/src/lib.rs` [apps/backend/remade-api/src/lib.rs:66-78](). Requests targeting `/api/v1/requests/activity` are routed to `requests::activity`, while action endpoints matching specific slugs and actions (`upvote`, `unvote`, `build`, `unbuild`) are dispatched to `requests::change` [apps/backend/remade-api/src/lib.rs:75-76]().

The module `apps/backend/remade-api/src/requests.rs` implements two primary handlers:
- `activity`: Aggregates total upvotes and builder counts across catalog requests, incorporating the current user's selection state (`upvoted` and `building`) via Cloudflare D1 queries [apps/backend/remade-api/src/requests.rs:34-83]().
- `change`: Executes database mutations (`INSERT ON CONFLICT DO NOTHING` or `DELETE`) for user engagement actions [apps/backend/remade-api/src/requests.rs:85-118]().

```mermaid
graph TD
    A["ClientRequest"] --> B["route() in lib.rs"]
    B -->|"GET /api/v1/requests/activity"| C["requests::activity()"]
    B -->|"POST /api/v1/requests/:slug/:action"| D["requests::change()"]
    C --> E["D1Database"]
    D --> E
```
Title: "Request Routing and Endpoint Dispatch"
Sources: `apps/backend/remade-api/src/lib.rs:66-78]`, `apps/backend/remade-api/src/requests.rs:34-118]()`

---

## 2. Catalog Validation and Slug Snapshots

To prevent arbitrary or malformed strings from being inserted into the D1 database, engagement routes validate request slugs against the catalog via `request_catalog` helpers [apps/backend/remade-api/src/requests.rs:7-13](). 

The backend relies on a cached snapshot of valid request slugs (`request-slugs.txt`) generated from the repository's YAML catalog files. Before processing upvotes or retrieving activity metrics, the worker verifies request existence via `request_catalog::contains` [apps/backend/remade-api/src/requests.rs:41-43, 93-95]() or references the cached snapshot lines [apps/backend/remade-api/src/requests.rs:56-62]().

```mermaid
graph TD
    A["IncomingSlug"] --> B["request_catalog::valid_slug()"]
    B -->|"Valid Format"| C["request_catalog::contains()"]
    C -->|"Exists in Snapshot"| D["Execute D1 Query"]
    C -->|"Missing"| E["HTTP 404 Not Found"]
```
Title: "Catalog Validation Flow for Request Slugs"
Sources: `apps/backend/remade-api/src/requests.rs:5-14]`, `apps/backend/remade-api/src/requests.rs:41-47]`, `apps/backend/remade-api/src/requests.rs:93-99]()`

---

## 3. Cloudflare D1 Database Schema and Migrations

The engagement system persists user votes and builder statuses in Cloudflare D1 using two core tables: `request_upvotes` and `request_builders`. 

- `request_upvotes`: Tracks which users have upvoted specific request slugs.
- `request_builders`: Tracks which users are actively building/reimplementing specific requests.

Both tables enforce uniqueness per user and original slug to prevent duplicate engagement entries, utilizing `ON CONFLICT DO NOTHING` clauses during insertions [apps/backend/remade-api/src/requests.rs:103, 107]().

```mermaid
erDiagram
    request_upvotes {
        text original
        text user_id
    }
    request_builders {
        text original
        text user_id
    }
```
Title: "D1 Database Engagement Tables"
Sources: `apps/backend/remade-api/src/requests.rs:52-55]`, `apps/backend/remade-api/src/requests.rs:101-116]()`

---

## 4. Frontend Client Contract and Store

The frontend interacts with the requests API via `apps/frontend/remade-wiki/src/lib/request-activity.ts` and manages local state using `apps/frontend/remade-wiki/src/stores/request-activity-store.ts`.

- `readRequestActivity`: Fetches activity payloads from the API, validating responses using Valibot schemas (`activitySchema` and `payloadSchema`) [apps/frontend/remade-wiki/src/lib/request-activity.ts:5-12]() and verifying synchronization across requested IDs [apps/frontend/remade-wiki/src/lib/request-activity.ts:33-44]().
- `changeRequestActivity`: Issues POST requests to mutate engagement state (`upvote`, `unvote`, `build`, `unbuild`) [apps/frontend/remade-wiki/src/lib/request-activity.ts:46-65]().
- `createRequestActivityStore`: Provides a Zustand store handling asynchronous loading, optimistic or authoritative count updates, and unauthorized state triggers [apps/frontend/remade-wiki/src/stores/request-activity-store.ts:23-93]().

```mermaid
graph TD
    A["RequestActivityProvider"] --> B["createRequestActivityStore()"]
    B --> C["readRequestActivity()"]
    C -->|"Fetch API"| D["/api/v1/requests/activity"]
    B --> E["changeRequestActivity()"]
    E -->|"POST API"| F["/api/v1/requests/:slug/:action"]
```
Title: "Frontend Request Activity State and Client Contract"
Sources: `apps/frontend/remade-wiki/src/lib/request-activity.ts:1-65]`, `apps/frontend/remade-wiki/src/stores/request-activity-store.ts:23-93]()`

---

## 5. End-to-End Data Flow and Interaction

The complete end-to-end lifecycle of a request engagement action bridges the Astro frontend client components, the Rust Cloudflare Worker endpoints, and the Cloudflare D1 storage layer.

```mermaid
sequenceDiagram
    participant UI as "RequestActions"
    participant Store as "createRequestActivityStore()"
    participant Worker as "requests::change()"
    participant D1 as "D1Database"

    UI->>Store: "change(original, action)"
    Store->>Worker: "POST /api/v1/requests/:slug/:action"
    Worker->>Worker: "action_path() and session::user_id()"
    Worker->>Worker: "request_catalog::contains()"
    Worker->>D1: "INSERT/DELETE query"
    D1-->>Worker: "Mutation Result"
    Worker-->>Store: "HTTP 204 No Content"
    Store->>Worker: "GET /api/v1/requests/activity"
    Worker->>D1: "SELECT ... GROUP BY original"
    D1-->>Worker: "Aggregated Rows"
    Worker-->>Store: "JSON Payload"
    Store-->>UI: "Updated Activity State"
```
Title: "End-to-End Engagement Flow from Code Entity Space"
Sources: `apps/backend/remade-api/src/requests.rs:1-119]`, `apps/frontend/remade-wiki/src/lib/request-activity.ts:1-65]`, `apps/frontend/remade-wiki/src/stores/request-activity-store.ts:23-93]()`

---

# Page: Worker Configuration and Deployment

# Worker Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backend.yml](.github/workflows/backend.yml)
- [apps/backend/remade-api/.dev.vars.example](apps/backend/remade-api/.dev.vars.example)
- [apps/backend/remade-api/.env.example](apps/backend/remade-api/.env.example)
- [apps/backend/remade-api/configure-wrangler.mjs](apps/backend/remade-api/configure-wrangler.mjs)
- [apps/backend/remade-api/migrations/0006_create_identity_emails.sql](apps/backend/remade-api/migrations/0006_create_identity_emails.sql)
- [apps/backend/remade-api/scripts/build.sh](apps/backend/remade-api/scripts/build.sh)
- [apps/backend/remade-api/scripts/deploy.sh](apps/backend/remade-api/scripts/deploy.sh)
- [apps/backend/remade-api/src/auth.rs](apps/backend/remade-api/src/auth.rs)
- [apps/backend/remade-api/src/config.rs](apps/backend/remade-api/src/config.rs)
- [apps/backend/remade-api/src/db.rs](apps/backend/remade-api/src/db.rs)
- [apps/backend/remade-api/src/email.rs](apps/backend/remade-api/src/email.rs)
- [apps/backend/remade-api/src/security.rs](apps/backend/remade-api/src/security.rs)
- [apps/backend/remade-api/wrangler.toml](apps/backend/remade-api/wrangler.toml)
- [docs/AUTH.md](docs/AUTH.md)

</details>



This page covers the technical configuration, environment variable parsing, wrangler project structure, and the Wasm build and deployment pipelines for `remade-api`, the Rust Cloudflare Worker handling authentication and request metadata in `apps/backend/remade-api/` [docs/AUTH.md:3]().

---

## Configuration and Environment Management (`config.rs` & `wrangler.toml`)

The Worker's runtime configuration is centralized in `apps/backend/remade-api/src/config.rs`, which parses and validates environment bindings injected by Cloudflare Workers at runtime [apps/backend/remade-api/src/config.rs:11-26](). 

The `Config` struct defines three core properties:
- `frontend`: The normalized origin URL of the frontend wiki (`https://remade.wiki` or `http://localhost:4321`).
- `api`: The normalized origin URL of the API worker (`https://api.remade.wiki` or `http://localhost:8787`).
- `local`: A boolean flag determining whether cookies and cookie flags (`Secure`, `Domain`, `__Host-` prefixes) drop into development or strict production modes [apps/backend/remade-api/src/config.rs:5-9]().

```rust
pub struct Config {
    pub frontend: String,
    pub api: String,
    pub local: bool,
}
```

### Parsing and Origin Validation

`Config::load` reads the `FRONTEND_ORIGIN` and `API_ORIGIN` environment bindings from Cloudflare's `Env` object [apps/backend/remade-api/src/config.rs:12-26](). It delegates to `Config::parse`, which ensures that:
1. Both URLs parse successfully using the `url` crate [apps/backend/remade-api/src/config.rs:28-30]().
2. Both URLs represent pure origins (no paths, query strings, fragments, usernames, or passwords) [apps/backend/remade-api/src/config.rs:31-40]().
3. Either both origins are local (`http://localhost`) or both match production standards (`https://remade.wiki` and `https://api.remade.wiki`) [apps/backend/remade-api/src/config.rs:41-55]().

```rust
pub fn parse(frontend: &str, api: &str) -> Result<Self> {
    let frontend_url = Url::parse(frontend).map_err(|_| unavailable())?;
    let api_url = Url::parse(api).map_err(|_| unavailable())?;
    // ... validates origin structure, scheme, and domain ...
}
```

### Cookie Security and Prefix Mapping

Depending on whether `local` is active, `Config` selects strict cookie names and security policies [apps/backend/remade-api/src/config.rs:58-102]():
- **Session Cookie Name**: Returns `remade_session_dev` in local dev or `__Host-remade_session` in production [apps/backend/remade-api/src/config.rs:62-68]().
- **OAuth Flow Cookie Name**: Maps provider flows to `__Host-remade_oauth` or `__Host-remade_discord_oauth` in production [apps/backend/remade-api/src/config.rs:70-77]().
- **Cookie Attributes**: Enforces `HttpOnly`, `SameSite=Lax`, and conditional `Secure` / `Domain=remade.wiki` flags [apps/backend/remade-api/src/config.rs:79-101]().

### Wrangler Project Settings (`wrangler.toml`)

The base Cloudflare Workers configuration file `apps/backend/remade-api/wrangler.toml` defines worker metadata, custom domain routing, local development ports, and default development variables [apps/backend/remade-api/wrangler.toml:1-26]():

```toml
name = "remade-api"
main = "build/index.js"
compatibility_date = "2026-10-06"
routes = [{ pattern = "api.remade.wiki", custom_domain = true }]
workers_dev = false
send_metrics = false

[dev]
host = "localhost:8787"
port = 8787
local_protocol = "http"
upstream_protocol = "http"

[vars]
FRONTEND_ORIGIN = "https://remade.wiki"
API_ORIGIN = "https://api.remade.wiki"

[[d1_databases]]
binding = "DB"
database_name = "remade-db"
database_id = "00000000-0000-0000-0000-000000000000"
migrations_dir = "migrations"
```

Sources: [apps/backend/remade-api/src/config.rs:1-149](), [apps/backend/remade-api/wrangler.toml:1-26]()

---

## Build-Time Configuration Generation (`configure-wrangler.mjs`)

Because production deployments require secure, provisioned Cloudflare D1 database IDs and OAuth client IDs, Remade uses a build-time configuration generation script: `apps/backend/remade-api/configure-wrangler.mjs` [apps/backend/remade-api/configure-wrangler.mjs:1-57]().

```mermaid
graph TD
    sub:Env["Environment Variables"] -->|GITHUB_CLIENT_ID| script["configure-wrangler.mjs"]
    sub:Env -->|DISCORD_CLIENT_ID| script
    sub:Env -->|D1_DATABASE_NAME| script
    sub:Env -->|D1_DATABASE_ID| script
    tmpl["wrangler.toml"] -->|Template Substitution| script
    script -->|Generates| out["wrangler.generated.toml"]

    style script fill:#fff,stroke:#000,stroke-width:2px
    style out fill:#fff,stroke:#000,stroke-width:2px
```
Sources: [apps/backend/remade-api/configure-wrangler.mjs:1-57]()

### Validation Rules in `configure-wrangler.mjs`

The script enforces strict regex validation on all injected variables before writing the output configuration [apps/backend/remade-api/configure-wrangler.mjs:3-37]():
- `GITHUB_CLIENT_ID`: Must contain only alphanumeric characters, underscores, or hyphens [apps/backend/remade-api/configure-wrangler.mjs:18-20]().
- `DISCORD_CLIENT_ID` (optional): Must be a valid numeric Discord application ID [apps/backend/remade-api/configure-wrangler.mjs:22-24]().
- `D1_DATABASE_NAME`: Must consist of valid SQL identifier characters [apps/backend/remade-api/configure-wrangler.mjs:26-30]().
- `D1_DATABASE_ID`: Must be a valid non-zero UUID [apps/backend/remade-api/configure-wrangler.mjs:32-37]().

The resulting file, `wrangler.generated.toml`, is used for all remote database migrations and worker deployments [apps/backend/remade-api/scripts/deploy.sh:12-13]().

Sources: [apps/backend/remade-api/configure-wrangler.mjs:1-57]()

---

## Wasm Build and Deployment Pipelines (`build.sh` & `deploy.sh`)

The backend compilation and release pipeline relies on two shell scripts located in `apps/backend/remade-api/scripts/` [apps/backend/remade-api/scripts/build.sh:1-25](), [apps/backend/remade-api/scripts/deploy.sh:1-13]().

### Wasm Build Pipeline (`build.sh`)

`apps/backend/remade-api/scripts/build.sh` manages toolchain alignment and WebAssembly compilation [apps/backend/remade-api/scripts/build.sh:1-25]():
1. Verifies the monorepo root dependencies via pnpm [apps/backend/remade-api/scripts/build.sh:8]()
2. Automatically installs `rustup` if missing [apps/backend/remade-api/scripts/build.sh:12-17]()
3. Reads the exact compiler channel pinned in `rust-toolchain.toml` and installs the `wasm32-unknown-unknown` target [apps/backend/remade-api/scripts/build.sh:20-23]()
4. Installs `worker-build` version `0.8.7` with `--locked` [apps/backend/remade-api/scripts/build.sh:24]()
5. Executes `worker-build --release` to emit the Cloudflare Worker bundle under `apps/backend/remade-api/build/` [apps/backend/remade-api/scripts/build.sh:25]()

```mermaid
graph TD
    rust[rust-toolchain.toml] -->|Extract Channel| sh["scripts/build.sh"]
    sh -->|rustup toolchain install| toolchain[Rust Compiler]
    toolchain -->|cargo install --locked worker-build| wb["worker-build 0.8.7"]
    wb -->|worker-build --release| output["build/index.js & Wasm Bundle"]

    style sh fill:#fff,stroke:#000,stroke-width:2px
    style output fill:#fff,stroke:#000,stroke-width:2px
```
Sources: [apps/backend/remade-api/scripts/build.sh:1-25]()

### Deployment Script (`deploy.sh`)

`apps/backend/remade-api/scripts/deploy.sh` coordinates production deployment steps [apps/backend/remade-api/scripts/deploy.sh:1-13]():
1. Invokes Node.js with `configure-wrangler.mjs` using environment variables or `.env` to generate `wrangler.generated.toml` [apps/backend/remade-api/scripts/deploy.sh:10]()
2. Applies pending D1 database migrations remotely via Wrangler against `wrangler.generated.toml` [apps/backend/remade-api/scripts/deploy.sh:12]()
3. Executes `wrangler deploy` to publish the worker to Cloudflare's edge network [apps/backend/remade-api/scripts/deploy.sh:13]()

Sources: [apps/backend/remade-api/scripts/deploy.sh:1-13]()

---

## Local Development and `.dev.vars`

For local integration testing against Cloudflare D1 and OAuth providers, operators use `.dev.vars` (ignored by git) based on `apps/backend/remade-api/.dev.vars.example` [apps/backend/remade-api/.dev.vars.example:1-9]().

| Variable Name | Description | Example Value |
| :--- | :--- | :--- |
| `GITHUB_CLIENT_ID` | OAuth app Client ID for local dev | `YOUR_DEVELOPMENT_OAUTH_APP_CLIENT_ID` |
| `GITHUB_CLIENT_SECRET` | OAuth app Client Secret | `YOUR_DEVELOPMENT_OAUTH_APP_CLIENT_SECRET` |
| `DISCORD_CLIENT_ID` | Optional Discord App ID | `YOUR_DEVELOPMENT_DISCORD_APPLICATION_ID` |
| `DISCORD_CLIENT_SECRET` | Optional Discord Client Secret | `YOUR_DEVELOPMENT_DISCORD_CLIENT_SECRET` |
| `FRONTEND_ORIGIN` | Local Astro dev server origin | `http://localhost:4321` |
| `API_ORIGIN` | Local Worker dev server origin | `http://localhost:8787` |

Sources: [apps/backend/remade-api/.dev.vars.example:1-9](), [docs/AUTH.md:34]()

---

## CI Validation Pipeline (`backend.yml`)

GitHub Actions validates backend changes on every pull request and push via `.github/workflows/backend.yml` [.github/workflows/backend.yml:1-80](). The workflow includes:
- **Change detection**: Determines whether backend code or workspace files changed [.github/workflows/backend.yml:22-34]()
- **Rust Caching**: Caches cargo registry, git dbs, and `worker-build` binaries [.github/workflows/backend.yml:44-57]()
- **Toolchain Setup**: Installs Rust `1.99.0` with components `rustfmt`, `clippy`, and target `wasm32-unknown-unknown` [.github/workflows/backend.yml:58-60]()
- **Quality Gates**: Runs `cargo fmt --check`, `cargo clippy --locked`, and `cargo test --locked` [.github/workflows/backend.yml:61-68]()
- **Wasm Compilation**: Tests the build pipeline via `bash scripts/build.sh` [.github/workflows/backend.yml:69-72]()
- **Database Migrations**: Applies local D1 migrations to verify schema integrity [.github/workflows/backend.yml:77-80]()

Sources: [.github/workflows/backend.yml:1-80]()

---

# Page: Automation, Tooling and CI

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

# Page: Python Scripts (scripts/)

# Python Scripts (scripts/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/examples/catalog/tools/tool.yaml](docs/examples/catalog/tools/tool.yaml)
- [scripts/catalog.py](scripts/catalog.py)
- [scripts/catalog_links.py](scripts/catalog_links.py)
- [scripts/check_pr_policy.py](scripts/check_pr_policy.py)
- [scripts/pyproject.toml](scripts/pyproject.toml)
- [scripts/review_submission.py](scripts/review_submission.py)
- [scripts/tests/conftest.py](scripts/tests/conftest.py)
- [scripts/tests/test_catalog.py](scripts/tests/test_catalog.py)
- [scripts/tests/test_catalog_links.py](scripts/tests/test_catalog_links.py)
- [scripts/tests/test_review_submission.py](scripts/tests/test_review_submission.py)
- [scripts/uv.lock](scripts/uv.lock)
- [scripts/validate_catalog.py](scripts/validate_catalog.py)

</details>



The `scripts/` directory houses the Python-based tooling, validation engines, automation scripts, and test suites that maintain the integrity of Remade's catalog data, validate pull requests, extract links for downstream checkers, and process GitHub Issue Form submissions. This tooling operates within a Python 3.14 environment managed by `uv` and enforces strict static analysis and type checking via `ruff` and `ty`.

Sources: `scripts/pyproject.toml:1-44` [scripts/pyproject.toml:1-43]()

---

## 1. Tooling Environment and Dependencies

The Python environment is defined by `scripts/pyproject.toml` and locked via `scripts/uv.lock`. The project specifies a Python version requirement `>=3.14,<3.15` and sets `package = false`, treating the directory as an execution workspace rather than an installable library package.

### Core Dependencies and Development Groups

- **`pydantic>=2.14.0`**: Used for schema modeling and structured data validation [scripts/pyproject.toml:7-7]().
- **`PyYAML==6.0.3`**: Parses YAML catalog files (`originals.yaml`, projects, tools, requests) [scripts/pyproject.toml:8-8]().
- **`requests==2.32.5`**: Handles HTTP operations in submission reviews and metadata retrieval [scripts/pyproject.toml:9-9]().
- **`typer==0.26.3`**: Powers command-line interfaces across validation and link extraction scripts [scripts/pyproject.toml:10-10]().
- **`validators==0.35.0`**: Validates URL structures and public HTTPS constraints [scripts/pyproject.toml:11-11]().

The development dependency group (`dev`) includes `pytest>=9.1.1` for unit testing, `ruff>=0.17.0` for linting and formatting, `ty>=0.0.86` for type checking, and typing stubs (`types-pyyaml`, `types-requests`) [scripts/pyproject.toml:22-29]().

```mermaid
graph TD
    A["pyproject.toml"] --> B["uv.lock"]
    B --> C["Core Dependencies"]
    B --> D["Dev Dependencies"]
    C --> C1["pydantic"]
    C --> C2["PyYAML"]
    C --> C3["requests"]
    C --> C4["typer"]
    C --> C5["validators"]
    D --> D1["pytest"]
    D --> D2["ruff"]
    D --> D3["ty"]
```
*Figure 1: Python tooling dependency hierarchy.*

Sources: `scripts/pyproject.toml:1-44` [scripts/pyproject.toml:1-43](), `scripts/uv.lock:1-51` [scripts/uv.lock:1-51]()

---

## 2. Catalog Ingestion and Validation Engine (`catalog.py`)

`scripts/catalog.py` serves as the core validation engine for all YAML-based catalog entities. It prevents duplicate keys, enforces strict type and range constraints on fields, validates public HTTPS URLs, and cross-references original software targets against project implementations and requests.

### Key Classes and Functions

- **`DuplicateKeySafeLoader`**: Subclasses `yaml.SafeLoader` to detect and reject duplicate YAML mapping keys via `no_duplicate_keys` [scripts/catalog.py:36-52]().
- **`load_yaml(path)`**: Reads a YAML file using `DuplicateKeySafeLoader` [scripts/catalog.py:55-56]().
- **`is_slug(v)` / `is_text(v)` / `is_summary(v)`**: Validates slug formatting, string lengths, text boundaries (disallowing `<` and `>`), and summary line limits (max 144 characters, no newlines) [scripts/catalog.py:59-77]().
- **`is_https(v)`**: Ensures URLs use the HTTPS scheme, exclude local/private IP spaces, and contain valid public hostnames [scripts/catalog.py:80-106]().
- **`fields(obj, required, optional, location, errors)`**: Verifies that required mapping keys are present and no unknown keys exist [scripts/catalog.py:109-120]().
- **`collect(root)`**: Traverses the catalog directory structure (`originals.yaml`, `vendors.yaml`, `projects/`, `tools/`, `requests/`, `featured.yaml`), returning aggregated records and error lists [scripts/catalog.py:130-190]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Catalog YAML Files"]
    end
    subgraph Code Entity Space
        B["load_yaml(path)"] --> C["DuplicateKeySafeLoader"]
        C --> D["fields(...)"]
        D --> E["is_https(v)"]
        D --> F["is_slug(v)"]
        E & F --> G["collect(root)"]
    end
    A --> B
```
*Figure 2: Bridging catalog files to validation functions.*

Sources: `scripts/catalog.py:1-190` [scripts/catalog.py:1-190](), `scripts/tests/conftest.py:1-67` [scripts/tests/conftest.py:1-66]()

---

## 3. Link Extraction and Lychee Integration (`catalog_links.py`)

`scripts/catalog_links.py` extracts explicit, validated catalog URLs to feed downstream link checkers like `Lychee`. It supports two execution modes: scanning all catalog files (`--all`) or filtering only URLs added in modified entries (`--changed-from`) via git diff analysis [scripts/catalog_links.py:1-138]().

### Key Functions

- **`url_values(path)`**: Yields all high-value URLs (`url`, `repository`, `docs`, `website`, `browser_url`, `discord_server`, `discord_thread`, mirrors, screenshot sources) from a catalog record [scripts/catalog.py:15-46]().
- **`added_urls(paths, revision)`**: Computes the set difference between current URLs and those present at a base git revision, ensuring link checking targets only newly added or modified URLs [scripts/catalog_links.py:47-70]().
- **`paths_for_mode(*, all_files, changed_from)`**: Resolves target file paths depending on CLI flags [scripts/catalog_links.py:73-115]().
- **`main()`**: Typer application entry point [scripts/catalog_links.py:118-138]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Catalog Diff & Files"]
    end
    subgraph Code Entity Space
        B["paths_for_mode(...)"] --> C["url_values(path)"]
        C --> D["added_urls(...)"]
        D --> E["Typer main() CLI"]
    end
    A --> B
```
*Figure 3: Link extraction flow mapping CLI arguments to URL sets.*

Sources: `scripts/catalog_links.py:1-139` [scripts/catalog_links.py:1-138](), `scripts/tests/test_catalog_links.py:1-139` [scripts/tests/test_catalog_links.py:1-138]()

---

## 4. Issue Form Review & Submission Automation (`review_submission.py`)

`scripts/review_submission.py` evaluates GitHub Issue Form submissions for catalog suggestions and project requests. It parses structured issue bodies, normalizes repository URLs, validates constraints, and generates comprehensive Markdown review reports [scripts/review_submission.py:1-188]().

### Key Functions

- **`parse_issue_form(body)`**: Splits GitHub Issue Form markdown into keyed dictionary fields based on `###` headings [scripts/review_submission.py:47-63]().
- **`normalized_repo_url(value)`**: Sanitizes and standardizes repository URLs by removing trailing slashes, `.git` suffixes, and query parameters [scripts/review_submission.py:66-80]().
- **`url_check(url, label)`**: Validates public HTTPS constraints and length bounds [scripts/review_submission.py:83-89]().
- **`analyze(event, catalog_root, gh_token)`**: Coordinates rule checks against the catalog index, verifying duplicates, description lengths, and Git provider validity [scripts/review_submission.py:92-188]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["GitHub Issue Body"]
    end
    subgraph Code Entity Space
        B["parse_issue_form(body)"] --> C["normalized_repo_url(repo)"]
        C --> D["url_check(url, label)"]
        D --> E["analyze(event)"]
        E --> F["Report Markdown Output"]
    end
    A --> B
```
*Figure 4: Issue form review pipeline data flow.*

Sources: `scripts/review_submission.py:1-188` [scripts/review_submission.py:1-188](), `scripts/tests/test_review_submission.py:1-173` [scripts/tests/test_review_submission.py:1-173]()

---

## 5. Policy Compliance & PR Guardrails (`check_pr_policy.py`)

`scripts/check_pr_policy.py` runs inside GitHub Actions to ensure that pull request authors explicitly acknowledge Remade's contribution guidelines [scripts/check_pr_policy.py:1-30]().

### Implementation Details

The script reads the pull request payload from `GITHUB_EVENT_PATH`, extracts the PR body, and searches for the mandatory acknowledgment checkbox using a regular expression [scripts/check_pr_policy.py:15-22]().

```python
accepted = re.search(
    r"^-\s*\[[xX]\]\s+I have read and will adhere to\s+\[POLICY\.md\]", body, re.M
)
```
*Reference: `scripts/check_pr_policy.py:20-22` [scripts/check_pr_policy.py:20-22]()*

If the checkbox pattern is absent, the script logs an error and exits with code `1`, halting the PR workflow [scripts/check_pr_policy.py:23-25]().

Sources: `scripts/check_pr_policy.py:1-31` [scripts/check_pr_policy.py:1-30]()

---

## 6. Test Suite Architecture

The Python test suite resides in `scripts/tests/` and is executed via `pytest` [scripts/pyproject.toml:31-33](). Key test modules include:

- **`test_catalog.py`**: Validates project statuses, original cross-references, mirror arrays, author directory loading, and duplicate detection [scripts/tests/test_catalog.py:1-175]().
- **`test_catalog_links.py`**: Tests URL extraction logic across modified originals, project mirrors, tools, vendor requests, and screenshots [scripts/tests/test_catalog_links.py:1-138]().
- **`test_review_submission.py`**: Tests deterministic issue form parsing, duplicate detection, and repository URL normalization [scripts/tests/test_review_submission.py:1-173]().
- **`conftest.py`**: Provides pytest fixtures (`catalog_root`, `original_catalog`, `project_catalog`, `tool_factory`) for isolated filesystem testing [scripts/tests/conftest.py:1-66]().

Sources: `scripts/tests/test_catalog.py:1-175` [scripts/tests/test_catalog.py:1-175](), `scripts/tests/test_catalog_links.py:1-139` [scripts/tests/test_catalog_links.py:1-138](), `scripts/tests/test_review_submission.py:1-173` [scripts/tests/test_review_submission.py:1-173](), `scripts/tests/conftest.py:1-67` [scripts/tests/conftest.py:1-66]()

---

# Page: GitHub Metadata Refresh

# GitHub Metadata Refresh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/frontend-test.yml](.github/workflows/frontend-test.yml)
- [.github/workflows/stats.yml](.github/workflows/stats.yml)
- [apps/frontend/remade-wiki/src/components/navigation/Header.tsx](apps/frontend/remade-wiki/src/components/navigation/Header.tsx)
- [biome.jsonc](biome.jsonc)
- [cache/github-metadata.json](cache/github-metadata.json)
- [docs/CI.md](docs/CI.md)
- [scripts/refresh_github_stats.py](scripts/refresh_github_stats.py)
- [scripts/tests/test_refresh_github_stats.py](scripts/tests/test_refresh_github_stats.py)

</details>



This page details the implementation, data flow, and operational mechanics of the GitHub metadata refresh pipeline (`scripts/refresh_github_stats.py`), its integration with the GitHub Actions daily workflow (`.github/workflows/stats.yml`), Pydantic validation boundaries, and incremental selection strategies.

Sources: [scripts/refresh_github_stats.py:1-238](), [.github/workflows/stats.yml:1-99](), [docs/CI.md:30-35]()

---

## 1. Workflow Triggering and GitHub App Authentication

The metadata refresh mechanism operates via a dedicated GitHub Actions workflow (`.github/workflows/stats.yml`). The workflow triggers under three conditions: pushes to `main` affecting project or tool catalog files, a daily cron schedule (`41 7 * * *`), or manual workflow dispatch [nes:.github/workflows/stats.yml:3-11]().

To securely read from and push metadata snapshots back to the default branch without risking token leakage or permission escalation on pull requests, the workflow executes exclusively on `main` using an organization-owned GitHub App installation token [.github/workflows/stats.yml:22-65](), [docs/CI.md:33-34]().

```mermaid
graph TD
    A["WorkflowTrigger"] --> B{"Event Type?"}
    B -- "push" --> C["scripts/refresh_github_stats.py --added-since BASE_SHA --list-only"]
    B -- "schedule / dispatch" --> D["scripts/refresh_github_stats.py --list-only"]
    C --> E{"Has Repositories?"}
    D --> E
    E -- "true" --> F["actions/create-github-app-token"]
    F --> G["Checkout with App Token"]
    G --> H["scripts/refresh_github_stats.py --batch-size 25"]
    H --> I["Git Commit & Push cache/github-metadata.json"]
    E -- "false" --> J["Skip Job"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Workflow execution flow bridging `.github/workflows/stats.yml` orchestration to `scripts/refresh_github_stats.py` CLI execution.*

Sources: [.github/workflows/stats.yml:1-97](), [docs/CI.md:30-35]()

---

## 2. Incremental Repository Selection (`--added-since`)

To minimize GitHub API cost and execution duration, pushes to `main` perform incremental metadata collection. Instead of querying every catalog repository, `scripts/refresh_github_stats.py` extracts repository identifiers introduced since the previous commit (`BASE_SHA`) [scripts/refresh_github_stats.py:134-160](), [.github/workflows/stats.yml:45-49]().

The function `repositories_at_revision()` executes a `git ls-tree` and `git show` pipeline to parse historical project and tool YAML files at the given revision, filtering out non-repository changes or legacy directories without invoking any network requests [scripts/refresh_github_stats.py:49-90]().

| Parameter / Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--batch-size` | `int` | `25` | Number of repositories queried per GraphQL batch (range: 1–50) [scripts/refresh_github_stats.py:133]() |
| `--added-since` | `str \| None` | `None` | Restricts metadata collection to repositories absent from the specified Git commit SHA [scripts/refresh_github_stats.py:134-136]() |
| `--list-only` | `bool` | `False` | Prints selected repository identities (`owner/repo`) without querying the GitHub API [scripts/refresh_github_stats.py:137-139]() |

```mermaid
graph TD
    A["main()"] --> B{"added_since provided?"}
    B -- "Yes" --> C["repositories_at_revision(revision)"]
    C --> D["git ls-tree -r -z apps/frontend/remade-wiki/src/content/catalog/projects/"]
    D --> E["git show revision:path"]
    E --> F["DuplicateKeySafeLoader parse YAML"]
    F --> G["Extract GH_REPO match"]
    G --> H["Filter current catalog repositories"]
    B -- "No" --> I["Include all catalog repositories + replicraft/remade"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Incremental selection data flow inside `scripts/refresh_github_stats.py`.*

Sources: [scripts/refresh_github_stats.py:49-160](), [.github/workflows/stats.yml:45-49]()

---

## 3. GraphQL Batch Query Construction and Execution

GitHub metadata retrieval leverages GraphQL aliases (`p0`, `p1`, etc.) to pack multiple repository queries into a single HTTP POST request, maximizing rate-limit efficiency [scripts/refresh_github_stats.py:98-106]().

* **Batching:** `batches()` chunks the sorted list of target repositories into groups of size `batch_size` (default: 25) [scripts/refresh_github_stats.py:93-96, 180]().
* **Query Generation:** `graphql_query()` constructs aliased repository selections requesting stargazer counts, fork counts, archival status, primary language name, and SPDX license info [scripts/refresh_github_stats.py:98-106]().
* **Robust HTTP Client:** `call_graphql()` communicates with `https://api.github.com/graphql` using a custom user agent (`remade-wiki-metadata/1.0`), automatic retry logic with exponential backoff for transient server or rate-limit errors (status codes `429`, `500`, `502`, `503`, `504`), and a 25-second timeout [scripts/refresh_github_stats.py:108-128]().

Sources: [scripts/refresh_github_stats.py:93-130]()

---

## 4. Pydantic Validation and Cache Persistence

To prevent corrupt, incomplete, or malformed API responses from poisoning the local metadata store, `scripts/refresh_github_stats.py` enforces strict type checking using Pydantic [scripts/refresh_github_stats.py:15-48]().

```mermaid
graph TD
    A["call_graphql() Response Data"] --> B["Iterate Aliased Entries p0, p1..."]
    B --> C["RepositoryMetadata.model_validate()"]
    C --> D{"Validation Success?"}
    D -- "Yes" --> E["Update in-memory cache record"]
    D -- "No" --> F["Preserve previous successful cache entry for repo"]
    E --> G["Write cache/github-metadata.json"]
    F --> G

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 3: Data validation and fault-isolation flow utilizing `RepositoryMetadata`.*

### Validation Models
* `LanguageInfo`: Validates primary language name strings in strict mode [scripts/refresh_github_stats.py:24-28]().
* `LicenseInfo`: Validates SPDX identifiers via alias mapping (`spdxId`) [scripts/refresh_github_stats.py:30-34]().
* `RepositoryMetadata`: Enforces non-negative integer bounds (`ge=0`) on `stargazerCount` and `forkCount`, boolean validation on `isArchived`, and optional handling for pushed timestamps and license/language structures [scripts/refresh_github_stats.py:36-47]().

If a repository query fails validation or encounters network failure, the refresh script logs a warning, increments the failure count, and **preserves the previous successful cache entry** for that specific repository while updating all healthy repositories [scripts/refresh_github_stats.py:183-188](), [docs/CI.md:11]().

The persistent output structure is stored at `cache/github-metadata.json`:
```json
{
  "repositories": {
    "aalzard/subcraft": {
      "fetchedAt": "2026-11-11T15:37:28Z",
      "forks": 50,
      "isArchived": false,
      "licenseSpdx": "Apache-2.0",
      "primaryLanguage": "Rust",
      "pushedAt": "2026-11-11T14:50:52Z",
      "stars": 396
    }
  }
}
```
Sources: [cache/github-metadata.json:1-11](), [scripts/refresh_github_stats.py:24-48, 180-189](), [docs/CI.md:11]()

---

## 5. Testing and Test Coverage

The Python test suite for the metadata refresh module is implemented in `scripts/tests/test_refresh_github_stats.py` and executed via `pytest` under `uv` [docs/CI.md:13]().

Key test scenarios include:
* `test_push_queries_only_new_repository_and_preserves_cache`: Validates incremental `--added-since` behavior and retention of existing cache entries [scripts/tests/test_refresh_github_stats.py:46-77]().
* `test_selection_does_not_need_token_or_query_api`: Confirms `--list-only` operates offline without requiring `GH_METADATA_APP_TOKEN` [scripts/tests/test_refresh_github_stats.py:79-90]().
* `test_invalid_api_record_preserves_cache_and_other_repositories_refresh`: Ensures Pydantic `ValidationError` handling isolates malformed payloads without halting batch processing or destroying valid cached records [scripts/tests/test_refresh_github_stats.py:181-197]().
* `test_previous_catalog_rejects_invalid_revision`: Verifies parameter sanitization against path traversal and malformed commit SHAs in `repositories_at_revision()` [scripts/tests/test_refresh_github_stats.py:162-166]().

Sources: [scripts/tests/test_refresh_github_stats.py:1-197](), [docs/CI.md:13]()

---

# Page: CI Workflows and Link Checking

# CI Workflows and Link Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [.github/workflows/frontend-test.yml](.github/workflows/frontend-test.yml)
- [.github/workflows/links-weekly.yml](.github/workflows/links-weekly.yml)
- [.github/workflows/links.yml](.github/workflows/links.yml)
- [.github/workflows/review-submissions.yml](.github/workflows/review-submissions.yml)
- [.github/workflows/stats.yml](.github/workflows/stats.yml)
- [.lycheeignore](.lycheeignore)
- [biome.jsonc](biome.jsonc)
- [docs/CI.md](docs/CI.md)
- [lychee.toml](lychee.toml)
- [scripts/.python-version](scripts/.python-version)

</details>



The purpose of this page is to document the continuous integration (CI) workflows, automation scripts, link-checking mechanics, and quality gates (`checks.yml`, `frontend-test.yml`, `backend.yml`, `links.yml`, `links-weekly.yml`, and `review-submissions.yml`) that protect the repository against regressions, malformed records, and broken links, alongside Biome and Lefthook gating.

---

## 1. Overview of CI Architecture and Security Boundaries

Catalog CI is entirely independent of site deployment [docs/CI.md:3](); GitHub Actions never deploys the Auth Worker or applies production database migrations [docs/CI.md:3](). All PR workflows execute in a read-only context on untrusted forks using `pull_request` (never `pull_request_target`), ensuring that submitted repository code is never executed during validation [docs/CI.md:18]().

```mermaid
graph TD
    PR["Pull Request / Push"] --> Checks["checks.yml<br/>(Catalog Integrity & Python Tests)"]
    PR --> Frontend["frontend-test.yml<br/>(Astro Build & Unit Tests + Offline Lychee)"]
    PR --> Backend["backend.yml<br/>(Auth Worker Validation & Clippy)"]
    PR --> Links["links.yml<br/>(Differential Lychee Link Check)"]
    Sub["Issue Open / Edit"] --> Review["review-submissions.yml<br/>(catalog-suggestion & project-request bot)"]
    Weekly["Scheduled Sunday Cron"] --> WeeklyLinks["links-weekly.yml<br/>(Full Catalog Link Audit)"]
    Daily["Scheduled Daily / Push to main"] --> Stats["stats.yml<br/>(GitHub Metadata Refresh & App Token Push)"]

    style PR fill:none,stroke:#000,stroke-width:2px
    style Sub fill:none,stroke:#000,stroke-width:2px
    style Weekly fill:none,stroke:#000,stroke-width:2px
    style Daily fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/CI.md:1-45](), [.github/workflows/stats.yml:1-99](), [.github/workflows/links.yml:1-85](), [.github/workflows/review-submissions.yml:1-68](), [.github/workflows/checks.yml:1-41](), [.github/workflows/frontend-test.yml:1-70](), [.github/workflows/links-weekly.yml:1-77]()*

---

## 2. Catalog Integrity and Python Checks (`checks.yml`)

The `checks.yml` workflow enforces validation on all YAML records (projects, supporting tools, suites, originals, requests, and featured manifests) and runs Python tests via `uv` [docs/CI.md:15](), [.github/workflows/checks.yml:1-41]().

```mermaid
graph TD
    Trigger[".github/workflows/checks.yml"] --> Setup[Setup uv 0.13.0 & Python 3.14]
    Setup --> Ruff[Ruff Linting & Formatting Check]
    Setup --> Ty[Ty Static Type Check]
    Setup --> Val["python scripts/validate_catalog.py"]
    Setup --> Policy["python scripts/check_pr_policy.py"]
    Setup --> Test["pytest scripts/tests -v"]

    Val --> ValibotRules["Check Duplicate Repos/Slugs, Invalid Discord Links, Unknown Suite Members, Fulfilled Requests"]

    style Trigger fill:none,stroke:#000,stroke-width:2px
    style ValibotRules fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/CI.md:11-15](), [.github/workflows/checks.yml:1-42]*

### Key Verification Steps
* **Ruff and Ty**: Linting, formatting verification (`scripts/pyproject.toml`), and static type checks (`ty check`) run before validation [docs/CI.md:11](), [.github/workflows/checks.yml:29-34]().
* **Catalog Validation**: `scripts/validate_catalog.py` catches duplicate repositories, duplicate slugs, invalid Discord community links, unknown suite members, dangling tool project/suite references, and fulfilled requests (note: supporting tools never fulfill requests) [docs/CI.md:15](), [.github/workflows/checks.yml:35-36]().
* **PR Policy Check**: `scripts/check_pr_policy.py` confirms that PR checkboxes and policy acknowledgments are correctly set in the pull request description [docs/CI.md:15](), [.github/workflows/checks.yml:37-39]().
* **Pytest Suite**: Discovers and runs tests in `scripts/tests/` using temporary fixtures and mocked HTTP calls [docs/CI.md:13](), [.github/workflows/checks.yml:40-41]().

*Sources: [docs/CI.md:11-15](), [.github/workflows/checks.yml:1-42]*

---

## 3. Frontend App Build, Unit Tests, and Offline Link Checking (`frontend-test.yml`)

The `frontend-test.yml` workflow manages Astro compilation, unit tests, advisory Biome linting, and offline link verification against built artifacts [docs/CI.md:17](), [.github/workflows/frontend-test.yml:1-70]().

```mermaid
graph TD
    Start["frontend-test.yml"] --> CheckChanges["Check changed paths (apps/frontend, package.json, workspace, cache)"]
    CheckChanges -->|Changed| SetupNode["pnpm install & Node 24 Setup"]
    CheckChanges -->|Unchanged| Skip["Skip expensive build/test steps"]
    SetupNode --> Biome["pnpm exec biome check (Advisory / continue-on-error)"]
    SetupNode --> Check["pnpm check (Frontend Types)"]
    SetupNode --> Unit["pnpm test:unit (Vitest)"]
    SetupNode --> Build["pnpm build (Astro Production Build)"]
    Build --> LycheeOffline["lycheeverse/lychee-action (--offline --root-dir apps/frontend/remade-wiki/dist)"]
    LycheeOffline --> Artifact["Upload internal-link-report.md artifact"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style LycheeOffline fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/CI.md:17](), [.github/workflows/frontend-test.yml:1-71]*

### Optimization and Path Filtering
To prevent wasted runner cycles, `frontend-test.yml` evaluates git diff hashes against `BASE_SHA`. If changes are restricted to non-frontend files (such as unrelated documentation or isolated scripts), compilation steps are skipped while preserving the required check status [docs/CI.md:17](), [.github/workflows/frontend-test.yml:22-34](). When changes are detected, it executes Biome linting (advisory), type checking (`pnpm check`), Vitest unit tests (`pnpm test:unit`), and production static builds [docs/CI.md:17](), [.github/workflows/frontend-test.yml:44-53]().

*Sources: [docs/CI.md:17](), [.github/workflows/frontend-test.yml:22-53]*

---

## 4. Link Checking Pipelines (`links.yml` & `links-weekly.yml`)

Lychee powers link validation across PRs and scheduled weekly audits using `lychee.toml` configuration [docs/CI.md:16, 32](), [.github/workflows/links.yml:1-85](), [.github/workflows/links-weekly.yml:1-77](), [lychee.toml:1-14]().

```mermaid
graph TD
    SubWorkflow["links.yml (PRs / Pushes)"] --> GenPRUrls["scripts/catalog_links.py --changed-from BASE_SHA"]
    WeeklyWorkflow["links-weekly.yml (Sundays 08:17 UTC)"] --> GenAllUrls["scripts/catalog_links.py --all"]
    
    GenPRUrls --> Cache["Action Cache (.lycheecache)"]
    GenAllUrls --> Cache
    
    Cache --> LycheeGeneral["Lychee General URLs (--config lychee.toml --cache)"]
    Cache --> LycheeGitHub["Lychee GitHub URLs Strict Check (--cache=false --accept 200..=299)"]
    
    LycheeGeneral --> Report["Save lychee/*-report.md Artifacts"]
    LycheeGitHub --> Report

    style SubWorkflow fill:none,stroke:#000,stroke-width:2px
    style WeeklyWorkflow fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/CI.md:16, 32](), [.github/workflows/links.yml:30-85](), [.github/workflows/links-weekly.yml:29-77](), [lychee.toml:1-15]*

### Differential Link Checking Mechanics
* **PR Link Checking (`links.yml`)**: Subtracts pre-existing URLs in edited files (including `originals.yaml`) using the base revision via `scripts/catalog_links.py --changed-from` [docs/CI.md:16](), [.github/workflows/links.yml:37](). Failures are advisory and do not block the pipeline (setup or configuration failures still fail) [docs/CI.md:16](), [.github/workflows/links.yml:56]().
* **GitHub Strict Validation**: GitHub endpoints are scanned with caching disabled (`--cache=false`) and strict acceptance ranges (`--accept '200..=299'`) to bypass transient rate limits or bot-blocking behavior [docs/CI.md:16](), [.github/workflows/links.yml:66-74](), [lychee.toml:3-5]().
* **Weekly Full Audit (`links-weekly.yml`)**: Scans the entire catalog every Sunday at 08:17 UTC without requiring a frontend build, generating advisory maintenance reports [docs/CI.md:32](), [.github/workflows/links-weekly.yml:1-77]().

*Sources: [docs/CI.md:16, 32](), [.github/workflows/links.yml:30-77](), [.github/workflows/links-weekly.yml:29-70]()*

---

## 5. Submission Review Automation (`review-submissions.yml`)

When a GitHub Issue labeled `catalog-suggestion` or `project-request` is opened, edited, reopened, or labeled, `review-submissions.yml` triggers `scripts/review_submission.py` to validate the issue body and inspect submitted links [docs/CI.md:23](), [.github/workflows/review-submissions.yml:1-68]().

```mermaid
graph TD
    IssueEvent["Issue Opened / Edited / Labeled"] --> Filter{Contains label?}
    Filter -->|catalog-suggestion / project-request| RunReview["uv run python scripts/review_submission.py prepare"]
    RunReview --> GenURLs[Extract Submission URLs]
    GenURLs --> LycheeCheck["Lychee Check Submission URLs"]
    LycheeCheck --> Publish["python scripts/review_submission.py publish"]
    Publish --> BotComment["Post/Update Single CI Comment with Warnings on Top"]

    style IssueEvent fill:none,stroke:#000,stroke-width:2px
    style BotComment fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/CI.md:23-28](), [.github/workflows/review-submissions.yml:1-69]*

### Key Behaviors of the Review Bot
* **Single Managed Comment**: The bot maintains a single CI-style comment, updating its previously marked comment on subsequent edits rather than spamming the issue thread [docs/CI.md:24](), [.github/workflows/review-submissions.yml:63-68]().
* **Warning Priority**: Warnings appear at the top of the comment, ahead of successful findings [docs/CI.md:25](). Unrecognized Git hosts trigger the exact disclaimer: `This does not link to a recognized Git provider. Proceed with caution.` [docs/CI.md:25]()
* **Validation Rules**: Catalog suggestions require a repository URL. Project requests require separate software descriptions and justification explaining what current open-source alternatives lack [docs/CI.md:26]().

*Sources: [docs/CI.md:23-28](), [.github/workflows/review-submissions.yml:1-69]*

---

## 6. Metadata Refresh and GitHub App Authentication (`stats.yml`)

The `stats.yml` workflow refreshes repository statistics daily or when project/tool YAML files change on `main` [docs/CI.md:33-34](), [.github/workflows/stats.yml:1-99]().

```mermaid
graph TD
    TriggerEvent["Push to main / Daily Cron / workflow_dispatch"] --> SelectRepos["refresh_github_stats.py --added-since BASE_SHA"]
    SelectRepos --> CheckHasRepos{Repositories found?}
    CheckHasRepos -->|True| CreateToken["actions/create-github-app-token<br/>(REMADE_GH_APP_CLIENT_ID / PRIVATE_KEY)"]
    CreateToken --> QueryGraphQL["refresh_github_stats.py --batch-size 25 (GraphQL Aliases)"]
    QueryGraphQL --> DiffCheck{git diff cache/github-metadata.json?}
    DiffCheck -->|Modified| CommitPush["Commit & push cache/github-metadata.json as github-actions[bot]"]
    CheckHasRepos -->|False| Skip[Skip Token Creation & Push]

    style TriggerEvent fill:none,stroke:#000,stroke-width:2px
    style QueryGraphQL fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/CI.md:33-34](), [.github/workflows/stats.yml:1-100]*

### Incremental Fetching and App Tokens
* **Incremental Selection**: On pushes, `refresh_github_stats.py` inspects repositories added since `BASE_SHA`, querying only newly introduced repositories and bypassing unchanged entries [docs/CI.md:34](), [.github/workflows/stats.yml:45-49]().
* **Organization-Owned App Token**: Uses `actions/create-github-app-token` with repository-scoped client IDs and private keys to authenticate commits back to `main` with contents-write permissions [docs/CI.md:33](), [.github/workflows/stats.yml:58-73]() [stats.yml:63-64].

*Sources: [docs/CI.md:33-34](), [.github/workflows/stats.yml:38-97]*

---

## 7. Biome, Lefthook, and Local Task Gating

Quality gates are enforced locally and mirrored in CI through Biome and Lefthook [docs/CI.md:38-44](), [biome.jsonc:1-53]().

```mermaid
graph TD
    Commit["git commit"] --> Lefthook["Lefthook Git Hooks (prepare script)"]
    Lefthook --> BiomeLint["Biome Linting & Formatting Check (biome.jsonc)"]
    Lefthook --> PythonLint["Ruff & Ty Python Gating"]
    
    Justfile["Root justfile / scripts/justfile"] --> Recipes["just dev / just build / just py::lint / just py::validate-catalog"]

    style Commit fill:none,stroke:#000,stroke-width:2px
    style Recipes fill:none,stroke:#000,stroke-width:2px
```
*Sources: [docs/CI.md:38-44](), [biome.jsonc:1-53]*

### Configuration Summary
* **Biome Config (`biome.jsonc`)**: Configured with tab indentations, recommended linter presets, organize imports assist actions, and sorted attribute rules [biome.jsonc:1-53]().
* **Lefthook**: Installed automatically via the `prepare` script in `package.json` during `pnpm install`, running pre-commit checks and hooks [docs/CI.md:44]().
* **Justfile Recipes**: The root `justfile` and `scripts/justfile` provide uniform entry points (`just py::lint`, `just py::validate-catalog`, `just py::metadata-refresh`) for developers and CI pipelines [docs/CI.md:38]().

*Sources: [docs/CI.md:36-44](), [biome.jsonc:1-53]*

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/components/catalog/DirectoryCard.tsx](apps/frontend/remade-wiki/src/components/catalog/DirectoryCard.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/SuiteCard.tsx](apps/frontend/remade-wiki/src/components/catalog/SuiteCard.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/ToolTargetLinks.tsx](apps/frontend/remade-wiki/src/components/catalog/ToolTargetLinks.tsx)
- [apps/frontend/remade-wiki/src/components/catalog/ToolTargets.tsx](apps/frontend/remade-wiki/src/components/catalog/ToolTargets.tsx)
- [apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx](apps/frontend/remade-wiki/src/components/legal/AgreementPreview.tsx)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/lemon-studio.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/lemon-studio.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/arranger.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/arranger.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/hero.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/hero.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/mixer.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/mixer.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/piano-roll.webp](apps/frontend/remade-wiki/src/content/catalog/projects/itsalphaneon/screenshots/lemon-studio/piano-roll.webp)
- [apps/frontend/remade-wiki/src/content/catalog/projects/suhina-daw/suhina.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/suhina-daw/suhina.yaml)
- [apps/frontend/remade-wiki/src/lib/directory.ts](apps/frontend/remade-wiki/src/lib/directory.ts)
- [apps/frontend/remade-wiki/src/lib/legal.ts](apps/frontend/remade-wiki/src/lib/legal.ts)
- [apps/frontend/remade-wiki/src/pages/[legal].astro](apps/frontend/remade-wiki/src/pages/[legal].astro)
- [apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro](apps/frontend/remade-wiki/src/pages/legal-preview/[...preview].astro)
- [apps/frontend/remade-wiki/src/styles/global.css](apps/frontend/remade-wiki/src/styles/global.css)
- [apps/frontend/remade-wiki/tests/e2e/site.spec.ts](apps/frontend/remade-wiki/tests/e2e/site.spec.ts)
- [apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx](apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx)
- [apps/frontend/remade-wiki/tests/react/tools.test.tsx](apps/frontend/remade-wiki/tests/react/tools.test.tsx)
- [apps/frontend/remade-wiki/tests/unit/legal.test.ts](apps/frontend/remade-wiki/tests/unit/legal.test.ts)
- [apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts](apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts)
- [apps/frontend/remade-wiki/tests/unit/suites.test.ts](apps/frontend/remade-wiki/tests/unit/suites.test.ts)
- [docs/LEGAL.md](docs/LEGAL.md)

</details>



## Purpose and Scope

The Remade testing strategy encompasses a multi-layered verification pipeline designed to guarantee the structural integrity of the YAML catalog, the correctness of frontend rendering and search logic, and the end-to-end (E2E) functional behavior of the deployed wiki. The testing suite spans multiple environments: Vitest for frontend unit tests and React browser tests, Playwright for full-stack browser E2E tests, Python `pytest` for backend/script tooling validation, and offline link verification against generated build outputs.

---

## 1. Frontend Unit Testing with Vitest

Frontend unit tests are executed via `Vitest` and reside within `apps/frontend/remade-wiki/tests/unit/`. These tests target pure helper functions, catalog loading, schema validation using `Valibot`, legal document parsing boundaries, and directory search query normalization.

Key unit test modules include:
- `apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts`: Verifies search matching, alias resolution, draft storage expiration, and pagination helpers [apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts:1-235]().
- `apps/frontend/remade-wiki/tests/unit/suites.test.ts`: Tests suite membership derivation, tool-to-project target resolution, and schema relationship validation [apps/frontend/remade-wiki/tests/unit/suites.test.ts:1-131]().
- `apps/frontend/remade-wiki/tests/unit/legal.test.ts`: Assures that legal document publication rules reject unapproved templates, outdated "Last Updated" metadata, or unresolved placeholders [apps/frontend/remade-wiki/tests/unit/legal.test.ts:1-99]().

```mermaid
graph TD
    sub5_1["Vitest Test Runner"] --> sub5_2["refined-directory.test.ts"]
    sub5_1 --> sub5_3["suites.test.ts"]
    sub5_1 --> sub5_4["legal.test.ts"]
    
    sub5_2 --> sub5_5["searchDirectory()"]
    sub5_3 --> sub5_6["validateRelationships()"]
    sub5_4 --> sub5_7["legalPublicationIssues()"]

    sub5_5 --> sub5_8["src/lib/directory.ts"]
    sub5_6 --> sub5_9["src/lib/schemas.ts"]
    sub5_7 --> sub5_10["src/lib/legal.ts"]

    classDef default stroke:#000,fill:#fff;
```
*Title: Vitest Unit Test Mapping to Library Code Entities*  
*Sources: `apps/frontend/remade-wiki/tests/unit/refined-directory.test.ts`, `apps/frontend/remade-wiki/tests/unit/suites.test.ts`, `apps/frontend/remade-wiki/tests/unit/legal.test.ts`, `apps/frontend/remade-wiki/src/lib/directory.ts`, `apps/frontend/remade-wiki/src/lib/schemas.ts`, `apps/frontend/remade-wiki/src/lib/legal.ts`*

---

## 2. React Component and Browser Tests

React component interactions and isolated rendering are tested using `vitest-browser-react` under `apps/frontend/remade-wiki/tests/react/`. These tests execute inside a real browser environment managed by Vitest to validate client-side state transitions, accessibility, and DOM element positioning.

Key areas covered by React browser tests:
- `EntryCard` and `ToolPage` target rendering, checking badge placement and Works-with sections [apps/frontend/remade-wiki/tests/react/tools.test.tsx:1-220]().
- `AgreementPreview` interaction flow, confirming initial unchecked states, disabled submission buttons, and state warnings [apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx:1-29]().

```mermaid
graph TD
    sub6_1["vitest-browser-react"] --> sub6_2["tools.test.tsx"]
    sub6_1 --> sub6_3["agreement-preview.test.tsx"]

    sub6_2 --> sub6_4["EntryCard.tsx"]
    sub6_2 --> sub6_5["ToolPage.tsx"]
    sub6_2 --> sub6_6["RepositoryMirrors.tsx"]

    sub6_3 --> sub6_7["AgreementPreview.tsx"]

    classDef default stroke:#000,fill:#fff;
```
*Title: React Component Test Harness Binding*  
*Sources: `apps/frontend/remade-wiki/tests/react/tools.test.tsx`, `apps/frontend/remade-wiki/tests/react/agreement-preview.test.tsx`*

---

## 3. End-to-End (E2E) Testing with Playwright

System-level end-to-end behavior is verified via Playwright in `apps/frontend/remade-wiki/tests/e2e/site.spec.ts`. The test suite runs against a fully built production or preview instance of the Astro site.

The E2E test suite validates:
- Legacy URL redirections (e.g., `/projects/solvecraft/` redirecting to `/projects/solidcraft/`) [apps/frontend/remade-wiki/tests/e2e/site.spec.ts:16-25]().
- Clipboard interactions, copying canonical Markdown badges and verifying notification states [apps/frontend/remade-wiki/tests/e2e/site.spec.ts:27-54]().
- JavaScript filtering behavior against project tags [apps/frontend/remade-wiki/tests/e2e/site.spec.ts:75-99]().
- Server-side rendering (SSR) fallback behavior with JavaScript disabled [apps/frontend/remade-wiki/tests/e2e/site.spec.ts:129-153]().
- Static catalog exports and schema compliance at `/data/catalog.json` and `/data/requests.json` [apps/frontend/remade-wiki/tests/e2e/site.spec.ts:155-196]().
- Anonymous browsing flows, asserting that navigation buttons point correctly to OAuth routes without triggering unintended API calls [apps/frontend/remade-wiki/tests/e2e/site.spec.ts:197-221]().

```mermaid
graph TD
    sub7_1["Playwright Test Runner"] --> sub7_2["site.spec.ts"]

    sub7_2 --> sub7_3["Page Navigation & Redirects"]
    sub7_2 --> sub7_4["Clipboard & Badge Copy"]
    sub7_2 --> sub7_5["No-JS Render Fallbacks"]
    sub7_2 --> sub7_6["Static Export Endpoint Checks"]

    sub7_3 --> sub7_7["astro.config.mjs"]
    sub7_4 --> sub7_8["EntryCard.tsx"]
    sub7_5 --> sub7_9["[legal].astro"]
    sub7_6 --> sub7_10["catalog-export.ts"]

    classDef default stroke:#000,fill:#fff;
```
*Title: Playwright E2E Verification Flow*  
*Sources: `apps/frontend/remade-wiki/tests/e2e/site.spec.ts`, `apps/frontend/remade-wiki/astro.config.mjs`, `apps/frontend/remade-wiki/src/pages/[legal].astro`*

---

## 4. Python Pytest and Script Tooling

Python scripts located in `scripts/` maintain catalog integrity, parse GitHub metadata, and validate YAML schemas against Pydantic models. These utilities are governed by `pytest` test runners within the Python virtual environment [docs/LEGAL.md:54-56]().

| Script / Test Target | Role | Validation Scope |
| :--- | :--- | :--- |
| `scripts/validate_catalog.py` | Catalog Structure Validator | Assures all YAML records conform to schema definitions. |
| `scripts/catalog_links.py` | Reference Link Scanner | Verifies external and internal URLs in catalog entries. |
| `scripts/refresh_github_stats.py` | Metadata Aggregator | GraphQL batching and Pydantic validation for repository stats. |

Sources: `scripts/validate_catalog.py`, `scripts/catalog_links.py`, `scripts/refresh_github_stats.py`

---

## 5. Offline Link Checking and Build Verification

To prevent broken internal links or stale references across the generated static output, the build pipeline incorporates offline verification. Lychee and custom Python scanners verify all internal absolute paths, anchor tags, and asset routes against the generated HTML and JSON build artifacts inside the output cache directory.

Sources: `apps/frontend/remade-wiki/tests/e2e/site.spec.ts`

---

# Page: Catalog Audits and Curation

# Catalog Audits and Curation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/audits/2026-11-02-backlog.json](docs/audits/2026-11-02-backlog.json)
- [docs/audits/2026-11-02-catalog-links.json](docs/audits/2026-11-02-catalog-links.json)
- [docs/audits/2026-11-02-catalog.json](docs/audits/2026-11-02-catalog.json)
- [docs/audits/2026-11-02-review.md](docs/audits/2026-11-02-review.md)

</details>



The audit and curation system in Remade (`remade.wiki`) manages the long-term integrity, traceability, and validation of the open-source software catalog. Maintained under `docs/audits/`, this system combines automated data checks, external URL verification, issue backlog triage, and structured agent-driven audits to ensure catalog entries remain accurate, properly licensed, and up-to-date.

For detailed information on audit reports and agent curation skills, refer to the child pages:
- For audit data structures and metrics, see [Audit Snapshots and Reports](#6.1).
- For agent instructions and per-entry audit workflows, see [Audit Skill and Per-Entry Audits](#6.2).

```mermaid
graph TD
    A["NaturalLanguageReview"] --> B["AuditReportsDirectory"]
    B --> C["CatalogLedgerJSON"]
    B --> D["BacklogJSON"]
    B --> E["CatalogLinksJSON"]
    
    subgraph "Code Entity Space"
    C["docs/audits/2026-11-02-catalog.json"]
    D["docs/audits/2026-11-02-backlog.json"]
    E["docs/audits/2026-11-02-catalog-links.json"]
    F["docs/audits/2026-11-02-review.md"]
    end

    A --> F
```
*Sources: [docs/audits/2026-11-02-catalog.json:1-11](), [docs/audits/2026-11-02-review.md:1-5]()*, [docs/audits/2026-11-02-backlog.json:1-6]()

---

## 6.1 Audit Snapshots and Reports

Audit snapshots record point-in-time assessments of the catalog. Each audit pass generates dated ledger artifacts—such as `docs/audits/2026-11-02-catalog.json` and `docs/audits/2026-11-02-review.md`—tracking catalog coverage, schema validation status, review methodologies, and explicit maintainer holds [docs/audits/2026-11-02-catalog.json:1-54](). 

External references and URL integrity are validated across hundreds of entries, with results stored in audit link ledgers like `docs/audits/2026-11-02-catalog-links.json` [docs/audits/2026-11-02-catalog.json:29-32, docs/audits/2026-11-02-catalog-links.json:1-10](). Unresolved items (such as DNS failures or pre-release listing holds) are explicitly documented alongside resolved follow-ups [docs/audits/2026-11-02-catalog.json:55-121]().

For detailed coverage of validation metrics, schema checks, URL verification data, and maintainer dispositions, see [Audit Snapshots and Reports](#6.1).

```mermaid
graph TD
    AuditProcess["AuditSnapshotProcess"] --> CatalogLedger["docs/audits/2026-11-02-catalog.json"]
    AuditProcess --> LinkLedger["docs/audits/2026-11-02-catalog-links.json"]
    AuditProcess --> ReviewDoc["docs/audits/2026-11-02-review.md"]

    CatalogLedger --> Coverage["CoverageMetrics"]
    CatalogLedger --> Validation["SchemaValidation"]
    CatalogLedger --> Unresolved["UnresolvedHolds"]

    LinkLedger --> URLChecks["URLResponseCodes"]
    ReviewDoc --> PRDispositions["PullRequestReviews"]
```
*Sources: [docs/audits/2026-11-02-catalog.json:11-54](), [docs/audits/2026-11-02-catalog-links.json:1-20](), [docs/audits/2026-11-02-review.md:21-29]()*

---

## 6.2 Audit Skill and Per-Entry Audits

Curation workflows rely on structured backlog processing and maintainer oversight. Issue triage ledgers—such as `docs/audits/2026-11-02-backlog.json`—categorize community suggestions, questions regarding clean-room provenance (e.g., issue #120 regarding Warcraft III reimplementations), and duplicate requests [docs/audits/2026-11-02-backlog.json:6-27](). 

Per-entry audits evaluate metadata, features, and platform capabilities for individual projects (such as Zomello and UCS MailCraft), directly feeding validated updates back into the catalog YAML files [docs/audits/2026-11-02-review.md:26-28]().

For detailed guidance on agent skills, prompt configurations, issue dispositions, and per-entry audit execution, see [Audit Skill and Per-Entry Audits](#6.2).

```mermaid
graph TD
    IssueTriage["IssueBacklogTriage"] --> BacklogJSON["docs/audits/2026-11-02-backlog.json"]
    BacklogJSON --> QuestionDispositions["AwaitingAuthorOrSource"]
    BacklogJSON --> DuplicateHandling["ExistingRequestMatching"]

    PerEntryAudit["PerEntryAuditEvaluation"] --> ProjectUpdates["CatalogYAMLFiles"]
    PerEntryAudit --> MergeRecs["PullRequestDispositions"]
```
*Sources: [docs/audits/2026-11-02-backlog.json:6-46](), [docs/audits/2026-11-02-review.md:21-29]()*

---

# Page: Audit Snapshots and Reports

# Audit Snapshots and Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/content/catalog/projects/surfrpt1/procraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/surfrpt1/procraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/capcraft-android.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/capcraft-android.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/gridcraft-android.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/gridcraft-android.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/wordcraft-android-native.yaml](apps/frontend/remade-wiki/src/content/catalog/tools/artcraft-android/wordcraft-android-native.yaml)
- [docs/audits/2026-11-02-backlog.json](docs/audits/2026-11-02-backlog.json)
- [docs/audits/2026-11-02-catalog-links.json](docs/audits/2026-11-02-catalog-links.json)
- [docs/audits/2026-11-02-catalog.json](docs/audits/2026-11-02-catalog.json)
- [docs/audits/2026-11-02-review.md](docs/audits/2026-11-02-review.md)
- [docs/audits/2026-11-08-artcraft-android.json](docs/audits/2026-11-08-artcraft-android.json)
- [docs/audits/2026-11-08-catalog-links.json](docs/audits/2026-11-08-catalog-links.json)
- [docs/audits/2026-11-08-catalog.json](docs/audits/2026-11-08-catalog.json)
- [docs/audits/2026-11-08-review.md](docs/audits/2026-11-08-review.md)
- [docs/audits/2026-11-08-sources.json](docs/audits/2026-11-08-sources.json)

</details>



## Purpose and Scope

The audit system in `docs/audits/` provides a structured, reproducible verification layer for the Remade project catalog. It records timestamped documentary audits, link validations, source revision pins, coverage metrics, and issue triage backlogs. This page details the schema, fields, data flow, and interpretation of dated audit JSON and Markdown files (`docs/audits/*.json`, `docs/audits/*.md`).

Sources: `[docs/audits/2026-11-08-catalog.json:1-40](), [docs/audits/2026-11-02-review.md:1-10]()`

---

## Audit File Architecture and Data Flow

The audit pipeline parses metadata from GitHub APIs, verifies external URLs, compares repository blobs against pinned commits, and outputs persistent state snapshots. These outputs are split into machine-readable ledgers and human-readable review summaries.

```mermaid
graph TD
    subgraph "Data Sources"
        GH["GitHubGraphQLAPI"]
        Web["ExternalURLs"]
        Repo["GitRepositories"]
    end

    subgraph "Audit Artifacts"
        LC["docs/audits/YYYY-MM-DD-catalog.json"]
        LK["docs/audits/YYYY-MM-DD-catalog-links.json"]
        SC["docs/audits/YYYY-MM-DD-sources.json"]
        BK["docs/audits/YYYY-MM-DD-backlog.json"]
        RV["docs/audits/YYYY-MM-DD-review.md"]
    end

    GH -->|Metadata/Releases| LC
    Web -->|HTTP 200/Redirects| LK
    Repo -->|Commit/BlobHashes| SC
    Repo -->|IssueTriage| BK
    LC -->|LedgerSummary| RV
    LK -->|URLEvidence| LC
    SC -->|SourcePins| LC
```
*Figure 1: Audit data ingestion and artifact generation flow.*

Sources: `[docs/audits/2026-11-08-catalog.json:28-37](), [docs/audits/2026-11-08-sources.json:1-10]()`

---

## Coverage Metrics and Catalog Ledger Schema

The primary machine-readable audit ledger (`docs/audits/YYYY-MM-DD-catalog.json`) records comprehensive scope metrics and individual entry states. It captures counts for projects, tools, mirrors, repository states, and URL health.

```mermaid
graph LR
    subgraph "CatalogLedger"
        Meta["AuditMetadata"]
        Cov["CoverageMetrics"]
        Val["ValidationResults"]
        Rev["ReviewMethods"]
        Unres["UnresolvedHolds"]
        Ent["EntriesArray"]
    end

    subgraph "EntryObject"
        Slug["slug"]
        Kind["kind"]
        Path["path"]
        OrigFields["original_fields"]
        RevRev["reviewed_revision"]
        CanSrc["canonical_source"]
        Dims["dimensions"]
    end

    Ent --> EntryObject
```
*Figure 2: Structure of catalog audit ledgers (`docs/audits/2026-11-08-catalog.json`).*

The coverage object tallies inventory counts and verification passes:
* `entries_reviewed`: Total projects and tools evaluated `[docs/audits/2026-11-08-catalog.json:9-11]()`.
* `github_repositories_including_existing_mirror`: Counts canonical hosts and document mirrors `[docs/audits/2026-11-08-catalog.json:18-20]()`.
* `unique_url_checks_including_upstream_candidates_and_replaced_urls`: Total endpoints tested in the HTTP pass `[docs/audits/2026-11-08-catalog.json:21-23]()`.

Sources: `[docs/audits/2026-11-08-catalog.json:1-40]()`

---

## Validation and Review Methods

Audit reports explicitly state their validation boundaries to distinguish documentary review from runtime execution. The `methods` or `review_methods` block defines how metadata, features, documents, websites, and licenses are evaluated.

* **Metadata**: Fetches batched GraphQL repository identities, archive/disable flags, current commits, READMEs, root license files, and recent releases `[docs/audits/2026-11-08-catalog.json:29-31]()`.
* **Descriptions**: Compares changed README and supporting-document blobs against pinned previous evidence (`blob_oid`). Unchanged blobs reuse previous review findings after hash validation `[docs/audits/2026-11-08-catalog.json:31-33]()`.
* **Websites**: Bounded HTTP fetches check TLS, redirects, content types, and page titles. Public `200 OK` responses are explicitly noted as *not* proving runtime application correctness `[docs/audits/2026-11-08-catalog.json:33-35]()`.
* **Validation**: Runs catalog schema checks across originals, projects, requests, and tools. Third-party code is never executed locally during audits `[docs/audits/2026-11-08-catalog.json:34-36]()`.

Sources: `[docs/audits/2026-11-08-catalog.json:29-36](), [docs/audits/2026-11-02-catalog.json:43-54]()`

---

## Dimensions and Pinned Sources

Each entry in the catalog ledger includes a `dimensions` block evaluating specific properties against upstream sources. Additionally, `docs/audits/YYYY-MM-DD-sources.json` pins exact file revisions and blob object IDs (`blob_oid`) for full reproducibility.

```mermaid
graph TD
    subgraph "DimensionsMap"
        Id["identity"]
        Avail["availability"]
        Mat["maturity"]
        Feat["features"]
        Lic["license"]
        Plat["platforms"]
        Webs["websites"]
    end

    subgraph "SourcePins"
        Readme["README.md (blob_oid)"]
        Docs["docs/progress.md (blob_oid)"]
        License["LICENSE (blob_oid)"]
    end

    DimensionsMap --> SourcePins
```
*Figure 3: Mapping of entry dimensions to pinned source file revisions.*

Dimension result states include:
* `identity`: Verified against canonical repositories and credited authors `[docs/audits/2026-11-08-catalog.json:83-88]()`.
* `availability`: Checks archive flags, disabled states, and empty repository conditions `[docs/audits/2026-11-08-catalog.json:89-94]()`.
* `maturity`: Evaluates maintainer-reported stages (e.g., `experimental`, `beta`, `stable`, `archived`) based on release tags and roadmap documents `[docs/audits/2026-11-08-catalog.json:95-99]()`.
* `license`: Prioritizes physical repository license files (`LICENSE-MIT`, `LICENSE-APACHE`) over single-string API metadata `[docs/audits/2026-11-08-catalog.json:109-115]()`.

Sources: `[docs/audits/2026-11-08-catalog.json:80-125](), [docs/audits/2026-11-08-sources.json:1-39]()`

---

## URL Verification and Evidence

Link checks are isolated in dedicated URL evidence files (e.g., `docs/audits/YYYY-MM-DD-catalog-links.json`). Every checked URL maps to its reference usage within catalog fields (`repository`, `docs`, `browser_url`, `screenshot`, `website`).

The URL check entry schema records:
* `status`: HTTP status code (e.g., `200`, `404`) `[docs/audits/2026-11-08-catalog-links.json:8-10]()`.
* `final_url`: Tracks any redirect chains `[docs/audits/2026-11-08-catalog-links.json:9-11]()`.
* `content_type`: Mime type for screenshots or HTML pages `[docs/audits/2026-11-08-catalog-links.json:10-12]()`.
* `title`: Extracted HTML title for website verification `[docs/audits/2026-11-08-catalog-links.json:11-13]()`.
* `uses`: Array of catalog slugs and yaml fields referencing the URL `[docs/audits/2026-11-08-catalog-links.json:6-8]()`.

Sources: `[docs/audits/2026-11-08-catalog-links.json:1-30](), [docs/audits/2026-11-02-catalog-links.json:1-20]()`

---

## Unresolved Holds, Ambiguities, and Backlog Dispositions

Audits explicitly record exceptions, maintainer-directed holds, and upstream ambiguities in the `unresolved` array of the catalog ledger, as well as in structured backlog snapshot files (`docs/audits/YYYY-MM-DD-backlog.json`).

Common categories of unresolved items include:
* **Maintainer Holds**: Listings kept byte-for-byte unchanged pending specific upstream releases (e.g., Flare v0.1.0) `[docs/audits/2026-11-02-catalog.json:63-67]()`.
* **Infrastructure Failures**: Maintained entries with permanent DNS or network failures retained by explicit instruction (e.g., BeamCraft) `[docs/audits/2026-11-02-catalog.json:57-61]()`.
* **Provenance Questions**: Projects utilizing binary analysis or decompilation awaiting clean-room process clarification `[docs/audits/2026-11-02-catalog.json:75-80]()`.
* **Licensing Discrepancies**: Repositories describing intended licensing without an accompanying license file `[docs/audits/2026-11-02-catalog.json:82-86]()`.

Backlog snapshots (`docs/audits/YYYY-MM-DD-backlog.json`) track open issues with explicit review dispositions such as `awaiting-author`, `existing-request`, `source-review`, and `triage-recommended` `[docs/audits/2026-11-02-backlog.json:16-17](), [docs/audits/2026-11-02-backlog.json:85-86]()`.

Sources: `[docs/audits/2026-11-02-catalog.json:55-99](), [docs/audits/2026-11-02-backlog.json:1-50](), [docs/audits/2026-11-02-review.md:1-40]()`

---

# Page: Audit Skill and Per-Entry Audits

# Audit Skill and Per-Entry Audits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/frontend/remade-wiki/src/content/catalog/originals.yaml](apps/frontend/remade-wiki/src/content/catalog/originals.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/etchedpixels/fuzix.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/etchedpixels/fuzix.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/exonerv-pec/exomyth.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/exonerv-pec/exomyth.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/fdos/freedos.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/fdos/freedos.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/gavindi/lookout.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/gavindi/lookout.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/githuhl/corinzia.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/githuhl/corinzia.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/sadacraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/nibrasaz7/sadacraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/rafaelmendes1407/crabcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/rafaelmendes1407/crabcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/metriccraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/metriccraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/ucs-mailcraft.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/ucs-mailcraft.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml](apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/intuit/turbotax.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/intuit/turbotax.yaml)
- [apps/frontend/remade-wiki/src/content/catalog/requests/synology/synology-dsm.yaml](apps/frontend/remade-wiki/src/content/catalog/requests/synology/synology-dsm.yaml)
- [docs/audits/2026-10-18-follow-up.json](docs/audits/2026-10-18-follow-up.json)
- [docs/audits/2026-11-02-ucs-mailcraft.json](docs/audits/2026-11-02-ucs-mailcraft.json)
- [docs/audits/2026-11-02-zomello.json](docs/audits/2026-11-02-zomello.json)
- [skills/remade-catalog-audit/SKILL.md](skills/remade-catalog-audit/SKILL.md)
- [skills/remade-catalog-audit/agents/openai.yaml](skills/remade-catalog-audit/agents/openai.yaml)

</details>



## Purpose and Scope

This page documents the technical mechanics of the Remade catalog audit system, focusing on the `skills/remade-catalog-audit` skill definition, structured per-entry audit JSON ledgers (such as those for `zomello`, `ucs-mailcraft`, and `corinzia`), and the editorial workflow that translates upstream repository evidence into verified catalog modifications. 

Remade maintains catalog integrity by decoupling automated link/schema checks from deep semantic audits. While Python validation scripts check schema conformance [apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml:1-30](), the `remade-catalog-audit` skill governs how agent and maintainer workflows systematically verify software identity, maturity, license terms, and feature sets against live upstream repositories.

Sources:
- `skills/remade-catalog-audit/SKILL.md:1-111` [skills/remade-catalog-audit/SKILL.md:1-110]()
- `docs/audits/2026-11-02-zomello.json:1-83` [docs/audits/2026-11-02-zomello.json:1-83]()

---

## Audit Skill Specification (`remade-catalog-audit`)

The audit skill is defined in `skills/remade-catalog-audit/SKILL.md`. It provides agents with instructions for executing catalog-wide or targeted project reviews. The execution flow is structured around establishing baselines, collecting upstream telemetry, evaluating six core audit dimensions, and applying evidence-backed corrections.

```mermaid
graph TD
    Start["BaselineEnumeration"] --> BaselineCheck["ReadCatalogYAML"]
    BaselineCheck --> UpstreamQuery["BatchGraphQLGitHubAPI"]
    UpstreamQuery --> DimensionEval["EvaluateDimensions"]
    
    DimensionEval --> Identity["IdentityCheck"]
    DimensionEval --> Availability["AvailabilityCheck"]
    DimensionEval --> Maturity["MaturityCheck"]
    DimensionEval --> Features["FeatureScopeCheck"]
    DimensionEval --> Websites["WebsiteValidation"]
    DimensionEval --> LicensePlatforms["LicenseAndPlatformVerify"]
    
    Identity --> ApplyCorr["ApplyCorrections"]
    Availability --> ApplyCorr
    Maturity --> ApplyCorr
    Features --> ApplyCorr
    Websites --> ApplyCorr
    LicensePlatforms --> ApplyCorr
    
    ApplyCorr --> Ledger["ProduceDatedLedgerJSON"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Audit skill execution pipeline linking baseline extraction, dimensional evaluation, and ledger generation.*

### Core Evaluation Dimensions

During an audit, each catalog record is evaluated across six standardized dimensions as specified in `skills/remade-catalog-audit/SKILL.md`:

1. **Identity**: Compares canonical repository URLs against stored records, distinguishing casing changes, renames, account transfers, and forks. A transfer alone does not imply new authorship [skills/remade-catalog-audit/SKILL.md:51-53]().
2. **Availability**: Distinguishes archived, disabled, empty, and 404/unavailable repository states. Inactivity does not equate to archival [skills/remade-catalog-audit/SKILL.md:54]().
3. **Maturity**: Evaluates explicit project-level status claims, releases, and roadmaps. A version number, non-prerelease flag, or recent commit history does not automatically justify promotion from `experimental` or `alpha` to `beta` or `stable` [skills/remade-catalog-audit/SKILL.md:55]().
4. **Features**: Contrasts stored descriptions and limitations against current README documents, gap lists, and implemented parsers or integrations [skills/remade-catalog-audit/SKILL.md:56]().
5. **Websites**: Validates official URLs and documentation sites, following redirects and checking for parking pages, login screens, or generic app shells rather than relying on HTTP 200 alone [skills/remade-catalog-audit/SKILL.md:57]().
6. **License and Platforms**: Inspects actual repository license files (`LICENSE`, `LICENSE-MIT`, `LICENSE-APACHE`) rather than relying solely on auto-detected API SPDX identifiers. Distinguishes compiled, tested, and planned platforms [skills/remade-catalog-audit/SKILL.md:58]().

Sources:
- `skills/remade-catalog-audit/SKILL.md:1-111` [skills/remade-catalog-audit/SKILL.md:1-110]()

---

## Per-Entry Audit Files and Schema

Per-entry audits produce standalone JSON ledger files located in `docs/audits/`. These files capture the exact state of a project at review time, including baseline YAML metadata, upstream GitHub revisions, dimension assessment results, validation state, and unresolved holds.

### Audit Ledger Structure

A typical per-entry audit file, such as `docs/audits/2026-11-02-zomello.json`, contains the following structural components:
- **`checked_at`**: ISO timestamp of the audit execution [docs/audits/2026-11-02-zomello.json:2]()
- **`scope`**: Human-readable description of the review scope and PR context [docs/audits/2026-11-02-zomello.json:3]()
- **`baseline`**: Contains the git revision, worktree status, file path, and exact original YAML string [docs/audits/2026-11-02-zomello.json:4-9]()
- **`upstream`**: Repository URL, checked revision SHA, latest release tag, prerelease status, and publication date [docs/audits/2026-11-02-zomello.json:10-16]()
- **`dimensions`**: Status object mapping each evaluation dimension (`identity`, `availability`, `maturity`, `features`, `websites`, `license`, `platforms`, `screenshots`) to verification results and detailed notes [docs/audits/2026-11-02-zomello.json:17-50]()
- **`sources`**: List of upstream file URLs, source code paths, release tags, and documentation URLs examined during the audit [docs/audits/2026-11-02-zomello.json:51-61]()
- **`changed_fields`**: Array of catalog YAML fields modified as a result of the audit [docs/audits/2026-11-02-zomello.json:62-68]()
- **`validation`**: Test status, field length counts, duplicate checks, and execution boundaries [docs/audits/2026-11-02-zomello.json:69-78]()
- **`unresolved`**: Array of items requiring human judgment or pending upstream clarification [docs/audits/2026-11-02-zomello.json:79-82]()

Sources:
- `docs/audits/2026-11-02-zomello.json:1-83` [docs/audits/2026-11-02-zomello.json:1-83]()

---

## Case Studies: Zomello, UCS-Mailcraft, and Corinzia

Per-entry audits and follow-up ledgers document how specific project entries evolve, how feature claims are verified, and how policy conflicts are resolved.

### Zomello (`zomello.yaml`)

The audit recorded in `docs/audits/2026-11-02-zomello.json` evaluated an unpublished submission for `zomello` (PR #200) [docs/audits/2026-11-02-zomello.json:3](). 
- **Features Verified**: Inspected `src/importers.ts` to confirm actual Trello JSON and Microsoft Planner XLSX/CSV parsing logic [docs/audits/2026-11-02-zomello.json:32]().
- **Maturity & Platforms**: Retained `beta` status based on official docs and explicit maintainer declarations. Added macOS explicitly as `server-only` since native client availability was not established [docs/audits/2026-11-02-zomello.json:28,44]().
- **Catalog Integration**: Resulted in the published record at `apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml` [apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml:1-30]().

### UCS MailCraft (`ucs-mailcraft.yaml`)

The follow-up audit in `docs/audits/2026-11-02-ucs-mailcraft.json` evaluated `mailcraft` (PR #236 / PR #212) [docs/audits/2026-11-02-ucs-mailcraft.json:3]().
- **Maturity & Compatibility**: Confirmed public beta status since version 0.8.0 covering Microsoft 365 and Outlook.com accounts, with experimental support for other providers [docs/audits/2026-11-02-ucs-mailcraft.json:25]().
- **Feature Scope**: Recorded multiple rich-text compose windows, automatic replies, Work Offline, high contrast, and EWS mail-only preview support [docs/audits/2026-11-02-ucs-mailcraft.json:29]().
- **Limitations & Browser Constraints**: Corrected obsolete browser limitations by noting read-only browser JMAP support requiring CORS, alongside slow large/shared mailbox sync [docs/audits/2026-11-02-ucs-mailcraft.json:29]().
- **Catalog Record**: Encoded in `apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/ucs-mailcraft.yaml` [apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/ucs-mailcraft.yaml:1-31]().

### Corinzia and Follow-up Dispositions (`corinzia.yaml`)

The follow-up report `docs/audits/2026-10-18-follow-up.json` addresses license conflicts and structural issues across several projects:
- **Corinzia (`corinzia.yaml`)**: Identified a metadata discrepancy where `rust/Cargo.toml` declared MIT while the repository `LICENSE` file contained AGPL version 3 [docs/audits/2026-10-18-follow-up.json:37-44](). Per Remade policy, the repository license file takes precedence over package manager metadata. The catalog license was updated to `AGPL-3.0-only` and obsolete license-warning notes were removed [docs/audits/2026-10-18-follow-up.json:39]().
- **Other Dispositions**: Documented the complete removal of inaccessible repositories (`inventcraft`, `craftcrew`), website outage allowances (`beamcraft`), and corrected dependencies (`extrudo`) [docs/audits/2026-10-18-follow-up.json:6-54]().

Sources:
- `docs/audits/2026-11-02-zomello.json:1-83` [docs/audits/2026-11-02-zomello.json:1-83]()
- `docs/audits/2026-11-02-ucs-mailcraft.json:1-72` [docs/audits/2026-11-02-ucs-mailcraft.json:1-71]()
- `docs/audits/2026-10-18-follow-up.json:1-78` [docs/audits/2026-10-18-follow-up.json:1-78]()
- `apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml:1-31` [apps/frontend/remade-wiki/src/content/catalog/projects/zombeatz/zomello.yaml:1-30]()
- `apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/ucs-mailcraft.yaml:1-32` [apps/frontend/remade-wiki/src/content/catalog/projects/ucs-care-group/ucs-mailcraft.yaml:1-31]()
- `apps/frontend/remade-wiki/src/content/catalog/projects/githuhl/corinzia.yaml:1-22` [apps/frontend/remade-wiki/src/content/catalog/projects/githuhl/corinzia.yaml:1-21]()

---

## Catalog Feed and Remediation Loop

Audits act as the primary quality feedback loop feeding catalog edits. When an audit identifies drift, broken repository links, or license mismatches, it translates findings into direct modifications of project YAML files or removes abandoned entries.

```mermaid
graph TD
    AuditReport["docs/audits/AuditJSONLedger"] --> DecisionEngine["ReviewDecisions"]
    
    DecisionEngine -->|RepositoryNotFound| RemoveProject["RemoveCatalogYAMLRecord"]
    DecisionEngine -->|LicenseConflict| FixLicense["UpdateYAMLFieldsLicenseAndLimits"]
    DecisionEngine -->|FeatureUpdate| UpdateSummary["RefreshSummaryAndDescription"]
    
    RemoveProject --> CatalogFiles["apps/frontend/remade-wiki/src/content/catalog/projects"]
    FixLicense --> CatalogFiles
    UpdateSummary --> CatalogFiles
    
    CatalogFiles --> SchemaValidation["ValidateCatalogScriptPython"]
    SchemaValidation --> CIBuild["AstroAndVitestPipeline"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow bridging audit ledgers, remediation decisions, YAML record updates, and CI schema validation.*

### Remediation Rules

When translating audit findings into catalog edits, maintainers and automated agents adhere to strict boundaries:
- **Slug Stability**: Slugs and public URLs remain stable during display-name or vendor renames unless a structural change is mandated [skills/remade-catalog-audit/SKILL.md:77]().
- **Precedence of License Files**: When a package manager manifest (e.g. `Cargo.toml`) conflicts with a repository `LICENSE` file, the repository license file controls the catalog entry [docs/audits/2026-10-18-follow-up.json:39]().
- **Unresolved Holds**: Entries with ambiguous licensing, inaccessible mirrors, or unverified claims are parked in the audit ledger's `unresolved` array rather than forcing speculative catalog edits [skills/remade-catalog-audit/SKILL.md:84]().

Sources:
- `skills/remade-catalog-audit/SKILL.md:72-90` [skills/remade-catalog-audit/SKILL.md:72-90]()
- `docs/audits/2026-10-18-follow-up.json:1-78` [docs/audits/2026-10-18-follow-up.json:1-78]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/backend.yml](.github/workflows/backend.yml)
- [.github/workflows/frontend-test.yml](.github/workflows/frontend-test.yml)
- [.github/workflows/stats.yml](.github/workflows/stats.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [POLICY.md](POLICY.md)
- [apps/backend/remade-api/migrations/0006_create_identity_emails.sql](apps/backend/remade-api/migrations/0006_create_identity_emails.sql)
- [apps/backend/remade-api/scripts/build.sh](apps/backend/remade-api/scripts/build.sh)
- [apps/backend/remade-api/scripts/deploy.sh](apps/backend/remade-api/scripts/deploy.sh)
- [apps/backend/remade-api/src/email.rs](apps/backend/remade-api/src/email.rs)
- [biome.jsonc](biome.jsonc)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/AUTH.md](docs/AUTH.md)
- [docs/CATALOG.md](docs/CATALOG.md)
- [docs/CI.md](docs/CI.md)
- [docs/PLAN.md](docs/PLAN.md)
- [docs/audits/2026-11-02-backlog.json](docs/audits/2026-11-02-backlog.json)
- [docs/audits/2026-11-02-catalog-links.json](docs/audits/2026-11-02-catalog-links.json)
- [docs/audits/2026-11-02-catalog.json](docs/audits/2026-11-02-catalog.json)
- [docs/audits/2026-11-02-review.md](docs/audits/2026-11-02-review.md)

</details>



## Purpose and Scope

This wiki page defines Remade-specific terminology, technical concepts, data structures, and toolchain components used across the `https://github.com/replicraft/remade` repository. Each term includes its architectural definition, implementation details, and relevant code pointers.

---

## 1. Catalog Records and Data Model Terms

- **original**: Represents target proprietary software, interfaces, protocols, or subsystems that independent open-source reimplementations target. Defined in canonical records within `apps/frontend/remade-wiki/src/content/catalog/originals.yaml` [docs/CATALOG.md:7](). Each record contains a stable slug, vendor reference, category, and aliases [docs/CATALOG.md:29-36]().
- **project**: A community-submitted open-source reimplementation of one or more originals. Stored under `apps/frontend/remade-wiki/src/content/catalog/projects/<github-user>/<slug>.yaml` [docs/CATALOG.md:10](). Each project links to its repository, targeted originals, supported platforms, status, and compatibility claims.
- **tool**: Supporting software that adds functionality to one or more indexed projects (e.g., launcher, extension, workflow helper). Stored separately from reimplementations under `apps/frontend/remade-wiki/src/content/catalog/tools/<github-user>/<slug>.yaml` [docs/CATALOG.md:11](). Tools never fulfill project requests [docs/CI.md:15]().
- **suite**: A logical grouping of explicitly listed indexed projects and supporting tools (e.g., ArtCraft Suite). Validated alongside projects and tools, suite references expand into individual tool targets for category inheritance and backlinks while preserving compact linked badges [docs/ARCHITECTURE.md:51]().
- **request**: An unfulfilled community request for an original software product to be reimplemented, stored at `apps/frontend/remade-wiki/src/content/catalog/requests/<vendor>/<original-slug>.yaml` [docs/CATALOG.md:12](). Requests are deleted when a matching project is indexed [CONTRIBUTING.md:31]().
- **slug**: A stable, URL-friendly lowercase identifier used for originals, projects, tools, suites, vendors, and requests [docs/CATALOG.md:18](). Slugs ensure permalink stability even if human-readable display names change [docs/CATALOG.md:18]().
- **catalog schema v2**: The expanded public JSON export format (`/data/catalog.json` and `/data/requests.json`) that incorporates vendor brand identities, enhanced original mappings, and author attribution arrays [docs/CATALOG.md:54]().
- **featured manifest**: An ordered maintainer-curated list of project slugs stored in `apps/frontend/remade-wiki/src/content/catalog/featured.yaml` [docs/CATALOG.md:9](). It drives the primary featured display cards on the Astro frontend homepage [CONTRIBUTING.md:51]().

### Diagram: Catalog Entity Resolution and Code Entities

```mermaid
graph TD
    OriginalsYAML["originals.yaml\napps/frontend/remade-wiki/src/content/catalog/originals.yaml"] --> Loader["Catalog Loader\napps/frontend/remade-wiki/src/lib/catalog.ts"]
    ProjectsFolder["projects/<user>/<slug>.yaml\napps/frontend/remade-wiki/src/content/catalog/projects/"] --> Loader
    ToolsFolder["tools/<user>/<slug>.yaml\napps/frontend/remade-wiki/src/content/catalog/tools/"] --> Loader
    SchemasTS["Valibot Schemas\napps/frontend/remade-wiki/src/lib/schemas.ts"] --> Loader
    Loader --> StaticBuild["Static Astro Build\napps/frontend/remade-wiki/src/pages/"]
    StaticBuild --> PublicJSON["Export /data/catalog.json"]

    subreference["References & Validation"]
    SchemasTS --> subreference
    subreference -->|Validate| OriginalsYAML
    subreference -->|Validate| ProjectsFolder
```

Sources: [docs/CATALOG.md:5-22](), [docs/ARCHITECTURE.md:39]()

---

## 2. Status, Auditing and Metadata Terms

- **compatibility tier**: Qualitative classification indicating how faithfully a project implements an original's behavior, features, or APIs (e.g., experimental, partial, faithful).
- **status tier**: Lifecycle progression marker for indexed projects, such as `planned`, `beta`, or stable releases, enforced during schema validation [POLICY.md:16]().
- **maintainer hold**: An explicit editorial decision to freeze specific entries or fields (such as pre-release versions or temporary DNS failures) from automated overwrites or validation changes, recorded in audit ledgers [docs/audits/2026-11-02-catalog.json:50]().
- **disposition**: Triage classification assigned to issues, pull requests, or audit subjects during catalog maintenance reviews (e.g., `awaiting-author`, `source-review`, `existing-request`) [docs/audits/2026-11-02-backlog.json:16]().
- **metadata cache**: A cached build input located at `cache/github-metadata.json` that stores repository statistics (stargazers, forks, primary language, license, and push timestamps) fetched via GitHub GraphQL by trusted scheduled workflows [docs/ARCHITECTURE.md:57]().

Sources: [docs/CATALOG.md:15](), [docs/AUDITS.md](), [docs/audits/2026-11-02-catalog.json:50]()

---

## 3. Frontend and Search Technologies

- **Pagefind**: A static search engine that crawls generated Astro HTML output during build time (`apps/frontend/remade-wiki/`) to build a high-performance client-side index without hosted search services [docs/ARCHITECTURE.md:42]().
- **Valibot**: A lightweight TypeScript schema validation library used in `apps/frontend/remade-wiki/src/lib/schemas.ts` to enforce strict type safety and field validation across catalog YAML loaders [docs/CATALOG.md:22]().
- **login hint cookie**: A short-lived client-side session-storage marker or cookie indicating a returning authenticated user, allowing the frontend header to conditionally fetch session status without executing unauthenticated API calls for anonymous visitors [docs/ARCHITECTURE.md:20]().

Sources: [docs/CATALOG.md:22](), [docs/ARCHITECTURE.md:20,42]()

---

## 4. Backend and Cryptographic Primitives

- **D1**: Cloudflare's serverless SQL database (`DB`) bound to the Rust Cloudflare Worker (`apps/backend/remade-api/`), storing provider-independent user accounts, identity fingerprints, hashed session tokens, and request upvote/builder records [docs/AUTH.md:3]().
- **PKCE**: Proof Key for Code Exchange (S256), a security protocol implemented during OAuth authentication flows with Discord and GitHub in the Rust Worker to prevent authorization code interception attacks [docs/AUTH.md:17]().
- **UUIDv7**: Time-ordered unique identifier standard used to identify Remade users in the D1 database independently of external provider IDs like GitHub or Discord identifiers [docs/AUTH.md:3]().

### Diagram: Backend Authentication and Request Workflow

```mermaid
graph TD
    BrowserClient["Browser Client\napps/frontend/remade-wiki/src/components/auth/"] -->|OAuth / Login| WorkerRoute["Worker Router\napps/backend/remade-api/src/"]
    WorkerRoute --> AuthModule["Auth & PKCE\napps/backend/remade-api/src/auth.rs"]
    WorkerRoute --> SessionModule["Session Hash & Store\napps/backend/remade-api/src/session.rs"]
    WorkerRoute --> RequestModule["Requests API\napps/backend/remade-api/src/requests.rs"]
    AuthModule --> D1Database[(Cloudflare D1 DB\nuuidv7 users & sessions)]
    SessionModule --> D1Database
    RequestModule --> D1Database
    D1Database --> D1Migrations["Migrations\napps/backend/remade-api/migrations/0006_create_identity_emails.sql"]
```

Sources: [docs/AUTH.md:3-17](), [docs/CI.md:19]()

---

## 5. Automation, Build and Tooling

- **lychee**: A fast, asynchronous link checker used in CI workflows (`links.yml`, `links-weekly.yml`) to validate external and internal URLs across catalog files and static builds [docs/CI.md:16,32]().
- **uv**: An extremely fast Python package installer and resolver (`astral-sh/setup-uv`) used to manage script environments, linting, formatting, and test suites under `scripts/` [docs/CI.md:9,11]().
- **just**: A command runner (`justfile`) used at the repository root and `scripts/justfile` to define common developer recipes for testing, linting, building, and validation tasks [docs/CI.md:38]().
- **Biome**: A fast formatter and linter configured via `biome.jsonc` that enforces code style and static analysis across the JavaScript/TypeScript frontend monorepo workspace [docs/CI.md:17,38]().
- **lefthook**: A fast git hooks manager installed via `package.json` (`lefthook install`) that executes automated pre-commit quality gates and checks [docs/CI.md:44]().

Sources: [docs/CI.md:9,16,32,38,44](), [docs/ARCHITECTURE.md:14]()