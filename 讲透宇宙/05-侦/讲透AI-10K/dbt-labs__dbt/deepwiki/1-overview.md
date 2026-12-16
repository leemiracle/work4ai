<!-- source: DeepWiki mcp.deepwiki.com · repo dbt-labs/dbt · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/header.tpl.md](.changes/header.tpl.md)
- [.changie.yaml](.changie.yaml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/bot-changelog.yml](.github/workflows/bot-changelog.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [crates/dbt-common/Cargo.toml](crates/dbt-common/Cargo.toml)
- [crates/dbt-common/src/constants.rs](crates/dbt-common/src/constants.rs)
- [crates/dbt-common/src/macros.rs](crates/dbt-common/src/macros.rs)
- [crates/dbt-common/src/mod.rs](crates/dbt-common/src/mod.rs)
- [crates/dbt-jinja-utils/Cargo.toml](crates/dbt-jinja-utils/Cargo.toml)
- [crates/dbt-jinja-utils/src/lib.rs](crates/dbt-jinja-utils/src/lib.rs)
- [crates/dbt-sa-cli/Cargo.toml](crates/dbt-sa-cli/Cargo.toml)
- [crates/dbt-schemas/Cargo.toml](crates/dbt-schemas/Cargo.toml)
- [crates/dbt-telemetry/src/schemas/span/mod.rs](crates/dbt-telemetry/src/schemas/span/mod.rs)
- [crates/dbt-test-utils/Cargo.toml](crates/dbt-test-utils/Cargo.toml)
- [crates/proto-rust/Cargo.toml](crates/proto-rust/Cargo.toml)
- [crates/proto-rust/README.md](crates/proto-rust/README.md)
- [crates/proto-rust/src/lib.rs](crates/proto-rust/src/lib.rs)
- [docs/roadmap/2022-05-dbt-a-core-story.md](docs/roadmap/2022-05-dbt-a-core-story.md)
- [docs/roadmap/2022-08-back-for-more.md](docs/roadmap/2022-08-back-for-more.md)
- [docs/roadmap/2023-02-back-to-basics.md](docs/roadmap/2023-02-back-to-basics.md)
- [docs/roadmap/2023-11-dbt-tng.md](docs/roadmap/2023-11-dbt-tng.md)
- [docs/roadmap/2024-12-play-on.md](docs/roadmap/2024-12-play-on.md)
- [docs/roadmap/2025-05-new-engine-same-language.md](docs/roadmap/2025-05-new-engine-same-language.md)
- [docs/roadmap/2025-12-magic-to-do.md](docs/roadmap/2025-12-magic-to-do.md)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

**dbt Fusion** (developed as `dbt-core` v2.0) is a ground-up rewrite of the dbt analytics engineering framework implemented in Rust [README.md:10-12](). Designed for extreme performance at scale, dbt Fusion eliminates Python runtime overhead, replacing it with a single self-contained binary that parses, compiles, and executes transformation projects dramatically faster while producing robust Apache Parquet artifacts alongside traditional JSON metadata [README.md:24-31](). 

This parent page introduces the repository's structural layout, workspace crate organization, and high-level execution lifecycle. For granular instructions on building the workspace or contributing changes, see [Getting Started & Contributing](#1.1). For details regarding Cargo workspace definitions, patched dependencies, and foundational utility modules, see [Workspace & Crate Layout](#1.2).

Sources:
- `README.md:10-31`
- `CONTRIBUTING.md:1-25`

---

## Architecture and Crate Map

The repository is structured as a multi-crate Cargo workspace containing over a hundred specialized crates [Cargo.toml:3-101](). These crates separate concerns cleanly between CLI entry points, project loaders, the forked MiniJinja template virtual machine, database adapter abstractions, and execution schedulers.

```mermaid
graph TD
    subgraph "CLI & Orchestration"
        Main["dbt-main"]
        Clap["dbt-clap-core"]
    end

    subgraph "Project & Parsing"
        Loader["dbt-loader"]
        Parser["dbt-parser"]
        Jinja["dbt-jinja-utils"]
    end

    subgraph "Engine & Adapters"
        Adapter["dbt-adapter-core"]
        Adbc["dbt-adbc"]
        Scheduler["dbt-scheduler"]
    end

    subgraph "Foundations"
        Common["dbt-common"]
        Schemas["dbt-schemas"]
    end

    Main --> Clap
    Main --> Loader
    Loader --> Parser
    Parser --> Jinja
    Loader --> Schemas
    Main --> Scheduler
    Scheduler --> Adapter
    Adapter --> Adbc
    Main --> Common
```
*Figure 1: High-level crate architecture bridging system entrypoints to core workspace entities.*

Sources:
- `Cargo.toml:3-101`
- `crates/dbt-common/src/mod.rs:1-42`

---

## End-to-End Execution Lifecycle

The lifecycle of a dbt Fusion invocation flows sequentially through distinct operational phases coordinated by the main binary entry point. Files on disk are discovered, resolved against remote dependencies or local lockfiles, compiled via the Jinja engine, and dispatched to a target data warehouse via Arrow Database Connectivity (ADBC) drivers.

```mermaid
graph LR
    Start([CLI Input]) --> Load["dbt-loader (Profiles & Project)"]
    Load --> Deps["dbt-deps (Hub/Git Packages)"]
    Deps --> Parse["dbt-parser (Resource Resolvers)"]
    Parse --> Compile["dbt-compilation (Jinja Render)"]
    Compile --> Schedule["dbt-scheduler (DAG & Selection)"]
    Schedule --> Execute["dbt-adapter-engine (ADBC Execution)"]
    Execute --> Artifacts["Parquet & JSON Manifests"]
```
*Figure 2: End-to-end operational lifecycle pipeline.*

1. **Loading**: Project configuration (`dbt_project.yml`) and user profiles (`profiles.yml`) are read and validated [Cargo.toml:41]().
2. **Dependency Resolution**: External package dependencies are resolved and fetched from local directories, git repositories, or the dbt package hub [Cargo.toml:74]().
3. **Parsing & Resolution**: Models, tests, snapshots, and macros are discovered on disk and resolved into a unified directed acyclic graph (DAG) node representation [Cargo.toml:39,43]().
4. **Compilation**: SQL and Jinja templates are evaluated through the customized MiniJinja execution engine [Cargo.toml:36]().
5. **Scheduling & Execution**: Executable nodes are sorted according to dependency constraints and dispatched concurrently using database abstraction drivers [Cargo.toml:59,62]().

Sources:
- `Cargo.toml:36-74`
- `crates/dbt-common/src/constants.rs:93-113`

---

## Child Pages

For more detailed information, consult the following child pages:
- [Getting Started & Contributing](#1.1) — Building the codebase with `cargo` and `nextest`, install scripts, the `changie` changelog workflow, and project initialization assets (`dbt-init`, `jaffle_shop`).
- [Workspace & Crate Layout](#1.2) — Cargo workspace configuration, patched dependency management (`ring`, `arrow-rs`, `datafusion`), `dbt-common` foundations (paths, macros, constants), and error code infrastructure.

Sources:
- `Cargo.toml:2-166`
- `CONTRIBUTING.md:1-76`

---

