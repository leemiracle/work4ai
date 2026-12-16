<!-- source: DeepWiki mcp.deepwiki.com · repo replicraft/remade · page 7 Glossary · fetched 2026-11-16 -->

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