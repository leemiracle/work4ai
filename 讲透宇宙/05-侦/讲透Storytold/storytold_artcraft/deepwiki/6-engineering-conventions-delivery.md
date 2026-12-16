<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft · page 6 Engineering Conventions & Delivery · fetched 2026-11-16 -->

# Engineering Conventions & Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



This parent page provides a high-level overview of the engineering conventions, testing standards, delivery pipelines, and dependency management policies used across the ArtCraft repository. ArtCraft enforces strict code style guidelines, robust compile-time database safety via SQLx, automated CI/CD desktop publishing workflows, and structured workspace dependency controls. 

For detailed technical specifications, consult the child pages:
- [Code Style & API Conventions](#6.1) — Repository-wide rules on file layout, import grouping, naming conventions, and logging.
- [Testing Strategy](#6.2) — Database fixture rules, compile-time offline flags, serial execution locks, and testing frameworks.
- [CI/CD & Desktop Releases](#6.3) — GitHub Actions workflows, universal macOS/Windows builds, code signing, and artifact publication.
- [Dependency & Build Management](#6.4) — Cargo workspace configuration, hakari workspace-build-acceleration, vendoring, and licensing.

```mermaid
graph TD
    sub-topic-1["Code Style & Conventions"] -->|Guides| files-1["AGENTS.md"]
    sub-topic-2["Testing Strategy"] -->|Uses| files-2["crates/testing"]
    sub-topic-3["CI/CD & Delivery"] -->|Executes| files-3["script/artcraft/"]
    sub-topic-4["Build Management"] -->|Configures| files-4["Cargo.toml"]

    style sub-topic-1 fill:none
    style sub-topic-2 fill:none
    style sub-topic-3 fill:none
    style sub-topic-4 fill:none
```
Sources: [AGENTS.md:3-31]()

---

## 6.1 Code Style & API Conventions

ArtCraft enforces consistent architectural patterns across its Rust backend crates and TypeScript frontend packages. Code layout prioritizes top-to-bottom reading where constants, structs, public APIs, and helper functions follow strict ordering rules. Logging via the `log` crate is required instead of raw `println!` macros outside of tests [AGENTS.md:37-47]().

For detailed rules on file structuring, `maybe_` prefixes, error handling, import aliasing, and shared wire-format API contracts, see [Code Style & API Conventions](#6.1).

Sources: [AGENTS.md:37-60]()

---

## 6.2 Testing Strategy

Testing in the ArtCraft monorepo combines compile-time query verification, database fixtures, and shared test utilities. SQLite queries are strictly checked using compile-time checked macros rather than runtime queries [AGENTS.md:40](). Shared test fixtures and helper utilities reside within dedicated test crates to validate desktop provider integrations and database state transitions.

For details on test layout conventions, `SQLX_OFFLINE` compilation guard rules, serial test locks, and frontend testing setups, see [Testing Strategy](#6.2).

Sources: [AGENTS.md:29-40]()

---

## 6.3 CI/CD & Desktop Releases

Desktop application distribution and verification are automated via GitHub Actions and release scripts located in `script/artcraft/`. The build pipeline handles platform-specific packaging including universal macOS builds with code signing, Windows publishing routines, and SonarCloud code quality scans.

For details on release branch scripts, version bumping, and build artifact destinations, see [CI/CD & Desktop Releases](#6.3).

Sources: [AGENTS.md:28-30]()

---

## 6.4 Dependency & Build Management

The workspace is structured around a top-level Cargo workspace manifest [AGENTS.md:30] alongside an Nx-managed frontend workspace. Build times and dependency versions are optimized using workspace acceleration tooling, Dependabot configuration, and explicit vendoring rules defined in `.gitattributes`.

For details on `cargo-hakari` workspace-build-acceleration, CodeRabbit review configurations, and licensing requirements (MIT/Apache + NOTICE), see [Dependency & Build Management](#6.4).

Sources: [AGENTS.md:25-30]()

---

