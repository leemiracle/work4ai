<!-- source: DeepWiki mcp.deepwiki.com · repo replicraft/remade · page 1 Overview · fetched 2026-11-16 -->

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

