# Page: Overview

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

# Page: Getting Started & Contributing

# Getting Started & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/header.tpl.md](.changes/header.tpl.md)
- [.changie.yaml](.changie.yaml)
- [.github/workflows/backport.yml](.github/workflows/backport.yml)
- [.github/workflows/bot-changelog.yml](.github/workflows/bot-changelog.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [crates/dbt-common/assets/install.ps1](crates/dbt-common/assets/install.ps1)
- [crates/dbt-common/assets/install.sh](crates/dbt-common/assets/install.sh)
- [crates/dbt-common/assets/uninstall.ps1](crates/dbt-common/assets/uninstall.ps1)
- [crates/dbt-common/assets/uninstall.sh](crates/dbt-common/assets/uninstall.sh)
- [crates/dbt-common/src/static_analysis.rs](crates/dbt-common/src/static_analysis.rs)
- [crates/dbt-init/assets/jaffle_shop/dbt_project.yml](crates/dbt-init/assets/jaffle_shop/dbt_project.yml)
- [crates/dbt-init/assets/jaffle_shop/models/marts/customers.yml](crates/dbt-init/assets/jaffle_shop/models/marts/customers.yml)
- [crates/dbt-init/assets/jaffle_shop/models/marts/order_items.yml](crates/dbt-init/assets/jaffle_shop/models/marts/order_items.yml)
- [crates/dbt-init/assets/jaffle_shop/models/marts/orders.yml](crates/dbt-init/assets/jaffle_shop/models/marts/orders.yml)
- [crates/dbt-init/assets/jaffle_shop/models/staging/__sources.yml](crates/dbt-init/assets/jaffle_shop/models/staging/__sources.yml)
- [crates/dbt-init/assets/jaffle_shop/models/staging/stg_order_items.yml](crates/dbt-init/assets/jaffle_shop/models/staging/stg_order_items.yml)
- [crates/dbt-init/assets/jaffle_shop/models/staging/stg_orders.yml](crates/dbt-init/assets/jaffle_shop/models/staging/stg_orders.yml)
- [crates/dbt-init/assets/moms_flower_shop/dbt_project.yml](crates/dbt-init/assets/moms_flower_shop/dbt_project.yml)
- [crates/dbt-init/src/init.rs](crates/dbt-init/src/init.rs)
- [crates/dbt-init/src/yaml_utils.rs](crates/dbt-init/src/yaml_utils.rs)
- [crates/dbt-jinja/minijinja/tests/test_templates.rs](crates/dbt-jinja/minijinja/tests/test_templates.rs)
- [crates/dbt-main/src/lib.rs](crates/dbt-main/src/lib.rs)
- [crates/dbt-main/src/uninstall.rs](crates/dbt-main/src/uninstall.rs)
- [crates/dbt-main/src/update.rs](crates/dbt-main/src/update.rs)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope
This section details the developer setup, build orchestration, automated update scripts, changelog management, and project scaffolding for the dbt v2.0 Rust rewrite (`dbt-core`). It provides the technical mechanics required to build the codebase with `cargo` and `nextest`, package releases via installation scripts, manage unreleased changes with `changie`, and initialize new analytics projects using embedded assets such as `jaffle_shop`.

Sources: `README.md:10-12`, `CONTRIBUTING.md:1-3`, `pyproject.toml:1-17` [pyproject.toml:1-17]()

---

## 1. Developer Environment & Build Workflow

Building dbt-core v2.0 requires the standard Rust toolchain and the `nextest` test runner (`[CONTRIBUTING.md:17-18]()`). Because the codebase is a pure Rust workspace, there are no Python virtual environments required to compile or test the core framework (`[CONTRIBUTING.md:26-26]()`).

### Core Commands
* **Debug Build**: Compiles unoptimized binaries with debug assertions using `cargo build` (`[CONTRIBUTING.md:24-24]()`).
* **Release Build**: Compiles optimized binaries using `cargo build --release` (`[CONTRIBUTING.md:24-24]()`).
* **Test Suite Execution**: Runs tests via `cargo nextest run`, utilizing the next-generation test runner configuration (`[CONTRIBUTING.md:18-18]`, `[CONTRIBUTING.md:32-32]()`).
* **Linting & Formatting**: Enforces style and correctness via `cargo fmt` and `cargo clippy --all-targets --all-features` (`[CONTRIBUTING.md:31-33]()`).

```mermaid
graph TD
    A["DeveloperWorkstation"] -->| "cargo build" | B[CargoWorkspace]
    B -->| "Debug Binary" | C["target/debug/dbt"]
    A -->| "cargo nextest run" | D[NextestRunner]
    D -->| "Execute Tests" | E["Integration & Unit Tests"]
    A -->| "cargo clippy" | F[ClippyLinter]
    
    sub5["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
end
```
*Figure 1.1: Developer Build and Test Pipeline mapping natural language commands to cargo and nextest execution paths.*

Sources: `CONTRIBUTING.md:15-38` [CONTRIBUTING.md:15-38]()

---

## 2. Installation Scripts and Auto-Updates

Distribution and installation of self-contained binaries are managed by shell and PowerShell bootstrap scripts (`[README.md:29-29]()`). 

### Shell Bootstrap (`install.sh`)
The POSIX shell script (`[crates/dbt-common/assets/install.sh:1-33]()`) handles platform detection, `jq` dependency verification/auto-installation (`[crates/dbt-common/assets/install.sh:65-153]()`), CDN base URL resolution (`[crates/dbt-common/assets/install.sh:28-30]()`), and target staging. 

### PowerShell Bootstrap (`install.ps1`)
The Windows installer (`[crates/dbt-common/assets/install.ps1:1-40]()`) manages path updating, version validation against `versions.json` (`[crates/dbt-common/assets/install.ps1:45-45]()`), and optional Visual C++ Redistributable checks (`[crates/dbt-common/assets/install.ps1:147-166]()`).

### Update Client and Retries (`update.rs`)
Inside `dbt-main`, the `ReqwestUpdateClient` struct implements `VersionsHttpClient` and `UpdateHttpClient` (`[crates/dbt-main/src/update.rs:136-179]()`). It incorporates bounded exponential backoff with random jitter via `fetch_with_retries` (`[crates/dbt-main/src/update.rs:77-124]()`) to gracefully handle transient CDN errors during system self-updates:

```rust
async fn fetch_with_retries<T, F, Fut>(
    url: &str,
    max_attempts: u32,
    initial_backoff: Duration,
    request_timeout: Duration,
    mut fetch: F,
) -> FsResult<T>
```
*(See `[crates/dbt-main/src/update.rs:77-83]()` for implementation details).*

```mermaid
graph TD
    A["CLIUpgradeCommand"] -->| "ReqwestUpdateClient::get_text" | B["fetch_with_retries"]
    B -->| "HTTP Request" | C["CDN /versions.json"]
    C -->| "Response / Timeout" | D{Is Retryable?}
    D -->| "Yes" | E["ExponentialBackoffWithJitter"]
    E -->| "Retry" | B
    D -->| "No" | F["Return FsResult<T>"]
    
    subsystem["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
end
```
*Figure 1.2: Update Flow Architecture illustrating `ReqwestUpdateClient` interaction with `fetch_with_retries`.*

Sources: `crates/dbt-common/assets/install.sh:1-165`, `crates/dbt-common/assets/install.ps1:1-40`, `crates/dbt-main/src/update.rs:77-179` [crates/dbt-common/assets/install.sh:1-165](), [crates/dbt-common/assets/install.ps1:1-40](), [crates/dbt-main/src/update.rs:77-179]()

---

## 3. Changelog Workflow with Changie

dbt Core uses `changie` (`[CONTRIBUTING.md:61-63]()`) to manage project changelogs and unreleased entry files. Direct modifications to `CHANGELOG.md` are prohibited; changes must be recorded via structured YAML snippets in `.changes/unreleased/` (`[CONTRIBUTING.md:63-63]`, `.changie.yaml:1-5`).

### Configuration Mechanics (`.changie.yaml`)
The `.changie.yaml` file defines kinds of changes (Breaking Changes, Features, Fixes, Under the Hood, Dependencies, Security) (`[.changie.yaml:39-45]()`), custom attributes like issue tracking and author handles (`[.changie.yaml:14-23]()`), and formatting templates (`[.changie.yaml:27-37]()`).

When a contributor runs:
```shell
changie new
```
`changie` prompts for the relevant change category, writes a yaml file into the unreleased directory, and appends issue links and contributor entries during release compilation (`[CONTRIBUTING.md:67-71]`, `[.changie.yaml:1-97]()`).

Sources: `CONTRIBUTING.md:61-75`, `.changie.yaml:1-50`, `.changes/header.tpl.md:1-10` [CONTRIBUTING.md:61-75](), [.changie.yaml:1-50](), [.changes/header.tpl.md:1-9]()

---

## 4. Project Initialization and Scaffolding (`dbt-init` & `jaffle_shop`)

The `dbt-init` crate provides project scaffolding utilities (`[crates/dbt-init/src/init.rs:142-177]()`), embedding template directories directly into the compiled binary via `rust_embed` (`[crates/dbt-init/src/init.rs:15-56]()`).

### Embedded Assets
* **`jaffle_shop`**: The standard reference template containing sample models, sources, and mart configurations (`[crates/dbt-init/src/init.rs:18-19]()`).
* **`moms_flower_shop`**: An alternate sample template (`[crates/dbt-init/src/init.rs:21-23]()`).

### Scaffolding Execution Flow
The function `init_project` iterates over embedded template files, copies them to the target destination directory, substitutes placeholder tokens with user-provided project and profile names (`[crates/dbt-init/src/init.rs:142-177]()`), and automatically updates or generates VS Code extension recommendations (`[crates/dbt-init/src/init.rs:60-140]()`).

```mermaid
graph TD
    A["CliInitCommand"] -->| "init_project" | B["ProjectTemplateAsset::JaffleShop"]
    B -->| "iter & get" | C["RustEmbed Storage"]
    C -->| "EmbeddedFile Data" | D["String::from_utf8_lossy"]
    D -->| "Token Replacement" | E["fs::write target_file_path"]
    E -->| "VS Code Config" | F["create_or_update_vscode_extensions"]
    
    subgraphCode["Code Entity Space"]
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
end
```
*Figure 1.3: Project Initialization Data Flow tracing `init_project` through `ProjectTemplateAsset` and embedded asset unpacking.*

Sources: `crates/dbt-init/src/init.rs:12-177` [crates/dbt-init/src/init.rs:12-177]()

---

# Page: Workspace & Crate Layout

# Workspace & Crate Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/2.0.0-rc.2.md](.changes/2.0.0-rc.2.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [crates/dbt-adbc/deny.toml](crates/dbt-adbc/deny.toml)
- [crates/dbt-common/Cargo.toml](crates/dbt-common/Cargo.toml)
- [crates/dbt-common/src/constants.rs](crates/dbt-common/src/constants.rs)
- [crates/dbt-common/src/macros.rs](crates/dbt-common/src/macros.rs)
- [crates/dbt-common/src/mod.rs](crates/dbt-common/src/mod.rs)
- [crates/dbt-common/src/path.rs](crates/dbt-common/src/path.rs)
- [crates/dbt-error/Cargo.toml](crates/dbt-error/Cargo.toml)
- [crates/dbt-error/src/adapter_errors.rs](crates/dbt-error/src/adapter_errors.rs)
- [crates/dbt-error/src/lib.rs](crates/dbt-error/src/lib.rs)
- [crates/dbt-error/src/types.rs](crates/dbt-error/src/types.rs)
- [crates/dbt-error/src/utils.rs](crates/dbt-error/src/utils.rs)
- [crates/dbt-jinja-utils/Cargo.toml](crates/dbt-jinja-utils/Cargo.toml)
- [crates/dbt-jinja-utils/src/lib.rs](crates/dbt-jinja-utils/src/lib.rs)
- [crates/dbt-jinja/minijinja/src/error.rs](crates/dbt-jinja/minijinja/src/error.rs)
- [crates/dbt-sa-cli/Cargo.toml](crates/dbt-sa-cli/Cargo.toml)
- [crates/dbt-schemas/Cargo.toml](crates/dbt-schemas/Cargo.toml)
- [crates/dbt-tasks-sa/src/compiled_sql_cache.rs](crates/dbt-tasks-sa/src/compiled_sql_cache.rs)
- [crates/dbt-telemetry/src/schemas/span/mod.rs](crates/dbt-telemetry/src/schemas/span/mod.rs)
- [crates/dbt-test-utils/Cargo.toml](crates/dbt-test-utils/Cargo.toml)
- [crates/proto-rust/Cargo.toml](crates/proto-rust/Cargo.toml)
- [crates/proto-rust/README.md](crates/proto-rust/README.md)
- [crates/proto-rust/src/lib.rs](crates/proto-rust/src/lib.rs)

</details>



## Purpose and Scope
This page details the Cargo workspace layout of the dbt Fusion codebase (`dbt-core` v2 Rust rewrite), patched upstream dependencies, foundational utility modules provided by `dbt-common` (constants, path resolution, and macros), and the error handling architecture defined in `dbt-error`.

Sources: `[Cargo.toml:1-119](), [crates/dbt-common/Cargo.toml:1-88]()`

---

## 1. Cargo Workspace and Patched Dependencies

The root `Cargo.toml` defines a Cargo workspace using Rust edition `2024` (`[Cargo.toml:110-118]()`). It organizes the codebase into numerous source-available and modular crates covering compilation, task execution, Jinja evaluation, parsing, and database adapters.

To maintain performance, resolve compatibility issues, or apply fixes before upstream releases, the workspace patches specific crates under the `[patch.crates-io]` section (`[Cargo.toml:120-166]()`):

- **`ring`**: Patched to use a forked repository (`sdf-labs/ring`) to work around a rogue `build.rs` script in `ring 0.17.14` that forces full workspace rebuilds on every `cargo xtask` invocation (`[Cargo.toml:120-134]()`).
- **Apache DataFusion (`datafusion`, `datafusion-common`, `datafusion-expr`, `datafusion-catalog`)**: Patched to `sdf-labs/datafusion` revision `c0627e28fdd64ad1e33e3e8f3d6515c7ecb886ed` (`[Cargo.toml:140-143]()`).
- **`sqlparser`**: Patched to `sdf-labs/datafusion-sqlparser-rs` (`[Cargo.toml:147]()`).
- **Apache Arrow (`arrow`, `arrow-flight`, `arrow-array`, etc.)**: Patched to `sdf-labs/arrow-rs` revision `e4924d7d6d07bb12ba6628e595f9f58c2c02c9a1` (`[Cargo.toml:152-166]()`).

```mermaid
graph TD
    RootWorkspace["Cargo.toml [workspace]"] --> Common["crates/dbt-common"]
    RootWorkspace --> ErrorCrate["crates/dbt-error"]
    RootWorkspace --> Schemas["crates/dbt-schemas"]
    RootWorkspace --> JinjaUtils["crates/dbt-jinja-utils"]
    
    Patches["[patch.crates-io]"] --> Ring["ring (sdf-labs/ring)"]
    Patches --> DataFusion["datafusion (sdf-labs/datafusion)"]
    Patches --> Arrow["arrow-rs (sdf-labs/arrow-rs)"]
    Patches --> SqlParser["sqlparser (sdf-labs/datafusion-sqlparser-rs)"]

    style RootWorkspace fill:#fff,stroke:#000,stroke-width:1px
    style Patches fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Workspace Topology and Patched Dependencies mapped to Cargo configuration entities.*

Sources: `[Cargo.toml:1-166]()`

---

## 2. Foundation Crate: `dbt-common` Structure & Constants

The `dbt-common` crate serves as the core utility library for all workspace members. Its module structure is initialized in `crates/dbt-common/src/mod.rs`, which re-exports foundational error types, collections, and submodules (`[crates/dbt-common/src/mod.rs:1-99]()`).

Constants governing directory structures, file names, brand identities, and action display strings are centralized in `crates/dbt-common/src/constants.rs`:
- **Brand Identifiers**: `DBT_BRAND_NAME` ("`dbt`") and `DBT_SA_CLI` (`[crates/dbt-common/src/constants.rs:3-4]()`).
- **Input Paths**: `DBT_CONFIG_DIR` (`.dbt`), `DBT_PROJECT_YML` (`dbt_project.yml`), `DBT_PROFILES_YML` (`profiles.yml`), and `DBT_CATALOGS_YML` (`catalogs.yml`) (`[crates/dbt-common/src/constants.rs:12-17]()`).
- **Target Outputs**: `DBT_TARGET_DIR_NAME` (`target`), `DBT_MANIFEST_JSON` (`manifest.json`), `DBT_CATALOG_JSON` (`catalog.json`), and private intermediate directories under `DBT_PRIVATE_DIR_NAME` (`private`) (`[crates/dbt-common/src/constants.rs:41-52]()`).
- **Environment Variables**: The helper `collect_dbt_custom_envs()` scans system environment variables for keys prefixed with `DBT_ENV_CUSTOM_ENV_` (`DBT_ENV_CUSTOM_ENV_PREFIX`) and compiles them into a `BTreeMap<String, String>` (`[crates/dbt-common/src/constants.rs:135-148]()`).

Sources: `[crates/dbt-common/src/mod.rs:1-99](), [crates/dbt-common/src/constants.rs:1-160]()`

---

## 3. Path Resolution and Normalization Utilities

Path management and target layout calculations are implemented in `crates/dbt-common/src/path.rs`. Key functions handle target file mapping and self-normalization:

- `get_snapshot_write_path(...)`: Computes target compilation or run paths for snapshot nodes using a nested layout (`out_dir/package/original_file_path/name.sql`) to prevent basename collisions (`[crates/dbt-common/src/path.rs:21-31]()`).
- `get_target_write_path(...)`: Computes absolute write paths inside `target/compiled` or `target/run` corresponding to `ParsedNode.get_target_write_path` (`[crates/dbt-common/src/path.rs:54-71]()`).
- `strip_resource_paths(...)`: Strips resource-root prefixes (e.g., `models`) from a package-relative path to derive the Jinja-facing `model.path` (`[crates/dbt-common/src/path.rs:90-100]()`).
- `DbtPath`: A self-normalizing wrapper around `PathBuf` that replaces backslashes with forward-slashes and handles relative `..` components during normalization (`[crates/dbt-common/src/path.rs:107-167]()`).

Sources: `[crates/dbt-common/src/path.rs:1-167]()`

---

## 4. Macro Utilities and Code Inspection

`crates/dbt-common/src/macros.rs` provides compile-time metaprogramming and reflection macros:
- `current_function_name!()`: Evaluates type inspection to return the fully qualified path of the executing function (`[crates/dbt-common/src/macros.rs:1-15]()`).
- `current_function_short_name!()`: Strips module paths and closure suffixes (`::{{closure}}`) to return the raw function name string (`[crates/dbt-common/src/macros.rs:17-34]()`).
- `this_crate_path!()`: Resolves the absolute path of the caller crate's manifest directory via `env!("CARGO_MANIFEST_DIR")` (`[crates/dbt-common/src/macros.rs:36-42]()`).

Sources: `crates/dbt-common/src/macros.rs:1-87()`

---

## 5. Error Framework and Error Codes

The `dbt-error` crate (re-exported by `dbt-common`) defines structured error handling primitives in `crates/dbt-error/src/types.rs`:

- **`FsError`**: The core error struct containing an error code (`ErrorCode`), an optional file location (`CodeLocationWithFile`), context strings, causal error chains, backtraces, and captured Jinja call stack frames (`[crates/dbt-error/src/types.rs:126-142]()`).
- **`FsResult<T>`**: Standard `Result<T, Box<FsError>>` alias used across workspace tasks (`[crates/dbt-error/src/types.rs:20]()`).
- **`StackTraceFormatter`**: Formats `minijinja::Error` stack traces, mapping line numbers and span boundaries across macro call frames (`[crates/dbt-error/src/types.rs:24-91]()`).
- **ANTLR Syntax Error Preprocessor**: Formats raw parser exceptions by truncating expected tokens to `MAX_DISPLAY_TOKENS` (`[crates/dbt-error/src/types.rs:144-190]()`).

```mermaid
graph TD
    MinijinjaErr["minijinja::Error"] --> StackFormatter["StackTraceFormatter::new"]
    StackFormatter --> FsErr["FsError { code: ErrorCode, context, jinja_frames }"]
    ParserErr["ANTLR Parser Exception"] --> Preprocess["RE_ANTLR Regex Matcher"]
    Preprocess --> FsErr
    FsErr --> FsResult["FsResult<T> (Result<T, Box<FsError>>)"]

    style MinijinjaErr fill:#fff,stroke:#000,stroke-width:1px
    style FsErr fill:#fff,stroke:#000,stroke-width:1px
    style FsResult fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Error Processing and Formatting Pipeline mapping error sources to `FsError` and `FsResult` code entities.*

Sources: `[crates/dbt-error/src/types.rs:1-190](), [crates/dbt-common/src/mod.rs:20-25]()`

---

# Page: CLI and Execution Entrypoints

# CLI and Execution Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-clap-core/src/commands.rs](crates/dbt-clap-core/src/commands.rs)
- [crates/dbt-clap-core/src/lib.rs](crates/dbt-clap-core/src/lib.rs)
- [crates/dbt-common/src/io_args.rs](crates/dbt-common/src/io_args.rs)
- [crates/dbt-common/src/warn_error_options/legacy.rs](crates/dbt-common/src/warn_error_options/legacy.rs)
- [crates/dbt-common/src/warn_error_options/mod.rs](crates/dbt-common/src/warn_error_options/mod.rs)
- [crates/dbt-error/src/codes.rs](crates/dbt-error/src/codes.rs)
- [crates/dbt-features/Cargo.toml](crates/dbt-features/Cargo.toml)
- [crates/dbt-features/src/feature_stack.rs](crates/dbt-features/src/feature_stack.rs)
- [crates/dbt-features/src/feature_stack_builder.rs](crates/dbt-features/src/feature_stack_builder.rs)
- [crates/dbt-features/src/mod.rs](crates/dbt-features/src/mod.rs)
- [crates/dbt-main/Cargo.toml](crates/dbt-main/Cargo.toml)
- [crates/dbt-main/src/compilation.rs](crates/dbt-main/src/compilation.rs)
- [crates/dbt-main/src/dbt_lib.rs](crates/dbt-main/src/dbt_lib.rs)
- [crates/dbt-main/src/main_impl.rs](crates/dbt-main/src/main_impl.rs)
- [crates/dbt-tasks-sa/src/check.rs](crates/dbt-tasks-sa/src/check.rs)
- [crates/dbt-tasks-sa/src/check_adapter.rs](crates/dbt-tasks-sa/src/check_adapter.rs)
- [crates/dbt-tasks-sa/src/show_info.rs](crates/dbt-tasks-sa/src/show_info.rs)

</details>



This section covers the entrypoints and orchestration lifecycle for a dbt command invocation in dbt Fusion. This includes command-line argument parsing, feature flag setup, error management configuration, and phase coordination from project loading through execution dispatch. 

For deep technical details, refer to the child pages:
- [Argument Parsing and EvalArgs](#2.1)
- [Compilation Phase Orchestration](#2.2)
- [Distribution, Update and CI Release](#2.3)

---

## Big Picture: The Invocation Lifecycle

When a user executes a dbt command in the terminal, the process flows from raw arguments through CLI parsing (`dbt-clap-core`), feature stack initialization (`dbt-features`), and finally phase orchestration (`dbt-main` and `dbt-tasks-sa`). 

```mermaid
graph TD
    sub5["User Terminal"] -->|"Invocation"| sub1["CliParser [crates/dbt-clap-core/src/lib.rs:103-150]()"]
    sub1 -->|"Arguments"| sub2["FeatureStack [crates/dbt-features/src/feature_stack.rs:54-69]()"]
    sub2 -->|"Configured Environment"| sub3["CompilationPhasesExecutor [crates/dbt-main/src/compilation.rs:150-180]()"]
    sub3 -->|"Dispatched Tasks"| sub4["CoreCommand [crates/dbt-clap-core/src/commands.rs:16-105]()"]
```

Sources: `[crates/dbt-clap-core/src/lib.rs:103-150]()`, `[crates/dbt-clap-core/src/commands.rs:16-105]()`, `[crates/dbt-features/src/feature_stack.rs:54-69]()`, `[crates/dbt-main/src/compilation.rs:150-180]()`

---

## 2.1. Argument Parsing and EvalArgs

The argument parsing subsystem translates command-line flags, environment variables, and project files into strongly typed evaluation structures. The `CliParser` struct in `dbt-clap-core` handles CLI definitions, mapping inputs into `EvalArgs`, `IoArgs`, and `SystemArgs`. It also coordinates warning-to-error transformations via `WarnErrorOptions` and parses inline project variables (`vars`).

For detailed implementation notes, see [Argument Parsing and EvalArgs](#2.1).

Sources: `[crates/dbt-clap-core/src/lib.rs:103-195]()`, `[crates/dbt-common/src/warn_error_options/mod.rs:69-85]()`

---

## 2.2. Compilation Phase Orchestration

Once arguments are resolved, `CompilationPhasesExecutor` coordinates the compiler pipeline. This subsystem manages partial parsing, initializes the feature stack via `FeatureStackBuilder`, and dispatches execution targets for core commands like `run`, `build`, `compile`, and `check`.

```mermaid
graph TD
    sub1["CompilationPhasesExecutor [crates/dbt-main/src/compilation.rs:150-180]()"] -->|"Loads"| sub2["FeatureStack [crates/dbt-features/src/feature_stack.rs:54-69]()"]
    sub2 -->|"Builds"| sub3["FeatureStackBuilder [crates/dbt-features/src/feature_stack_builder.rs:79-183]()"]
    sub3 -->|"Executes"| sub4["CoreCommand [crates/dbt-clap-core/src/commands.rs:16-105]()"]
```

For detailed implementation notes, see [Compilation Phase Orchestration](#2.2).

Sources: `[crates/dbt-main/src/compilation.rs:150-180]()`, `[crates/dbt-features/src/feature_stack.rs:54-69]()`, `[crates/dbt-features/src/feature_stack_builder.rs:79-183]()`, `[crates/dbt-clap-core/src/commands.rs:16-105]()`

---

## 2.3. Distribution, Update and CI Release

The release and update components handle binary distribution checks, upgrade telemetry, Homebrew/PyPI packaging workflows, and CI release pipelines. These tasks ensure version compatibility across environments and manage automated build validations.

For detailed implementation notes, see [Distribution, Update and CI Release](#2.3).

Sources: `[crates/dbt-main/src/dbt_lib.rs:51-51]()`

---

# Page: Argument Parsing and EvalArgs

# Argument Parsing and EvalArgs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/lib.rs](crates/dbt-adapter/src/lib.rs)
- [crates/dbt-clap-core/src/commands.rs](crates/dbt-clap-core/src/commands.rs)
- [crates/dbt-clap-core/src/lib.rs](crates/dbt-clap-core/src/lib.rs)
- [crates/dbt-common/src/io_args.rs](crates/dbt-common/src/io_args.rs)
- [crates/dbt-common/src/warn_error_options/legacy.rs](crates/dbt-common/src/warn_error_options/legacy.rs)
- [crates/dbt-common/src/warn_error_options/mod.rs](crates/dbt-common/src/warn_error_options/mod.rs)
- [crates/dbt-error/src/codes.rs](crates/dbt-error/src/codes.rs)
- [crates/dbt-jinja-utils/src/serde.rs](crates/dbt-jinja-utils/src/serde.rs)
- [crates/dbt-loader/src/dbt_project_yml_loader.rs](crates/dbt-loader/src/dbt_project_yml_loader.rs)
- [crates/dbt-loader/src/load_profiles.rs](crates/dbt-loader/src/load_profiles.rs)
- [crates/dbt-loader/src/utils.rs](crates/dbt-loader/src/utils.rs)
- [crates/dbt-main/src/compilation.rs](crates/dbt-main/src/compilation.rs)
- [crates/dbt-main/src/dbt_lib.rs](crates/dbt-main/src/dbt_lib.rs)
- [crates/dbt-main/src/vars.rs](crates/dbt-main/src/vars.rs)
- [crates/dbt-parser/src/resolve/resolve_properties.rs](crates/dbt-parser/src/resolve/resolve_properties.rs)
- [crates/dbt-schemas/src/schemas/properties/properties.rs](crates/dbt-schemas/src/schemas/properties/properties.rs)
- [crates/dbt-tasks-sa/src/check.rs](crates/dbt-tasks-sa/src/check.rs)
- [crates/dbt-tasks-sa/src/check_adapter.rs](crates/dbt-tasks-sa/src/check_adapter.rs)
- [crates/dbt-tasks-sa/src/show_info.rs](crates/dbt-tasks-sa/src/show_info.rs)

</details>



This page details how dbt handles command-line arguments, focusing on the `dbt-clap-core` crate for CLI definitions and the `EvalArgs`, `IoArgs`, and `SystemArgs` structures. It also covers the implementation of warn-error options and the handling of `vars`.

## CLI Argument Parsing with `dbt-clap-core`

The `dbt-clap-core` crate is responsible for defining and parsing the command-line interface (CLI) arguments for dbt. It leverages the `clap` crate for this purpose. The main entry point for CLI parsing is the `CliParser` struct [crates/dbt-clap-core/src/lib.rs:112-130]().

The `CliParser` is initialized with a command name and version, and it uses a `CommandParser` to augment subcommands and common arguments [crates/dbt-clap-core/src/lib.rs:122-129]().

```mermaid
graph TD
    A[User executes dbt command] --> B{dbt-clap-core::CliParser};
    B -- "Parses raw arguments" --> C[clap::Command];
    C -- "Augments with subcommands and common args" --> D[dbt-clap-core::CommandParser];
    D -- "Creates Cli struct" --> E[dbt-clap-core::Cli];
    E -- "Contains parsed command and common arguments" --> F[dbt-clap-core::commands::Command];
    E -- "Contains parsed common arguments" --> G[dbt-clap-core::CommonArgs];
```
**Figure 1: High-Level CLI Argument Parsing Flow**

Sources:
* [crates/dbt-clap-core/src/lib.rs:112-130]()
* [crates/dbt-clap-core/src/lib.rs:122-129]()

### `Cli` and `CommonArgs`

The `Cli` struct [crates/dbt-clap-core/src/lib.rs:145-148]() holds the parsed command and common arguments. `CommonArgs` [crates/dbt-clap-core/src/lib.rs:144]() encapsulates arguments that are common across multiple dbt commands, such as `--project-dir`, `--profiles-dir`, `--target`, and logging-related options.

### Commands and Subcommands

The `dbt-clap-core::commands::Command` enum [crates/dbt-clap-core/src/commands.rs:10-11]() defines the various dbt commands (e.g., `run`, `test`, `compile`, `deps`). Each variant of this enum corresponds to a specific dbt command and holds its unique arguments.

```mermaid
graph TD
    Cli[dbt-clap-core::Cli] --> Command[dbt-clap-core::commands::Command];
    Cli --> CommonArgs[dbt-clap-core::CommonArgs];

    Command --> CoreCommand[dbt-clap-core::commands::CoreCommand];
    CoreCommand --> RunArgs[RunArgs];
    CoreCommand --> TestArgs[TestArgs];
    CoreCommand --> CompileArgs[CompileArgs];
    CoreCommand --> DocsServeArgs[DocsServeArgs];
    CoreCommand --> CleanArgs[CleanArgs];
    CoreCommand --> DepsArgs[DepsArgs];
    CoreCommand --> InitArgs[InitArgs];
    CoreCommand --> DebugArgs[DebugArgs];
    CoreCommand --> ListArgs[ListArgs];
    CoreCommand --> SeedArgs[SeedArgs];
    CoreCommand --> SnapshotArgs[SnapshotArgs];
    CoreCommand --> SourceArgs[SourceArgs];
    CoreCommand --> BuildArgs[BuildArgs];
    CoreCommand --> ShowArgs[ShowArgs];
    CoreCommand --> ParseArgs[ParseArgs];
    CoreCommand --> RPCArgs[RPCArgs];
    CoreCommand --> StateArgs[StateArgs];
    CoreCommand --> LoginArgs[LoginArgs];
    CoreCommand --> VersionArgs[VersionArgs];
    CoreCommand --> GenerateArgs[GenerateArgs];
    CoreCommand --> FreshnessArgs[FreshnessArgs];
    CoreCommand --> LSArgs[LSArgs];
    CoreCommand --> CloneArgs[CloneArgs];
    CoreCommand --> RetryArgs[RetryArgs];
    CoreCommand --> DocsSubcommand[DocsSubcommand];
    CoreCommand --> LoginSubcommand[LoginSubcommand];
    CoreCommand --> StateSubcommand[StateSubcommand];
    CoreCommand --> InternalCommand[InternalCommand];

    CommonArgs --> project_dir[--project-dir];
    CommonArgs --> profiles_dir[--profiles-dir];
    CommonArgs --> target[--target];
    CommonArgs --> vars[--vars];
    CommonArgs --> log_level[--log-level];
    CommonArgs --> log_format[--log-format];
    CommonArgs --> warn_error[--warn-error];
    CommonArgs --> warn_error_options[--warn-error-options];
    CommonArgs --> partial_parse[--partial-parse];
    CommonArgs --> no_version_check[--no-version-check];
    CommonArgs --> quiet[--quiet];
    CommonArgs --> use_colors[--use-colors];
    CommonArgs --> no_print[--no-print];
    CommonArgs --> write_json[--write-json];
    CommonArgs --> log_path[--log-path];
    CommonArgs --> log_file_max_bytes[--log-file-max-bytes];
    CommonArgs --> log_level_file[--log-level-file];
    CommonArgs --> log_format_file[--log-format-file];
    CommonArgs --> printer_width[--printer-width];
    CommonArgs --> invocation_id[--invocation-id];
    CommonArgs --> parent_span_id[--parent-span-id];
    CommonArgs --> send_anonymous_usage_stats[--send-anonymous-usage-stats];
    CommonArgs --> use_experimental_parser[--use-experimental-parser];
    CommonArgs --> static_parser[--static-parser];
    CommonArgs --> static_analysis[--static-analysis];
    CommonArgs --> show_all_deprecations[--show-all-deprecations];
    CommonArgs --> no_partial_parse[--no-partial-parse];
    CommonArgs --> partial_parse_file_diff[--partial-parse-file-diff];
    CommonArgs --> partial_parse_file_path[--partial-parse-file-path];
    CommonArgs --> internal_package_mode[--internal-package-mode];
    CommonArgs --> packages_install_path[--packages-install-path];
    CommonArgs --> fs_internal_packages_install_path[--fs-internal-packages-install-path];
    CommonArgs --> compute[--compute];
    CommonArgs --> time_machine_mode[--time-machine-mode];
    CommonArgs --> time_machine_path[--time-machine-path];
    CommonArgs --> time_machine_ordering[--time-machine-ordering];
    CommonArgs --> run_cache_mode[--run-cache-mode];
    CommonArgs --> task_cache_url[--task-cache-url];
    CommonArgs --> build_cache_cas_url[--build-cache-cas-url];
    CommonArgs --> build_cache_nodes_url[--build-cache-nodes-url];
    CommonArgs --> populate_cache[--populate-cache];
    CommonArgs --> cache_all_schemas[--cache-all-schemas];
    CommonArgs --> cache_selected_only[--cache-selected-only];
    CommonArgs --> log_cache_events[--log-cache-events];
    CommonArgs --> no_log_cache_events[--no-log-cache-events];
    CommonArgs --> defer[--defer];
    CommonArgs --> defer_state[--defer-state];
    CommonArgs --> favor_state[--favor-state];
    CommonArgs --> no_favor_state[--no-favor-state];
    CommonArgs --> state[--state];
    CommonArgs --> no_parallel[--no-parallel];
    CommonArgs --> fail_fast[--fail-fast];
    CommonArgs --> no_fail_fast[--no-fail-fast];
    CommonArgs --> store_failures[--store-failures];
    CommonArgs --> write_catalog[--write-catalog];
    CommonArgs --> export_to_otlp[--export-to-otlp];
    CommonArgs --> otel_file_name[--otel-file-name];
    CommonArgs --> otel_parquet_file_name[--otel-parquet-file-name];
    CommonArgs --> macro_debugging[--macro-debugging];
    CommonArgs --> introspect[--introspect];
    CommonArgs --> use_fast_test_edges[--use-fast-test-edges];
    CommonArgs --> maximum_seed_size_mib[--maximum-seed-size-mib];
    CommonArgs --> event_time_start[--event-time-start];
    CommonArgs --> event_time_end[--event-time-end];
    CommonArgs --> export_saved_queries[--export-saved-queries];
    CommonArgs --> skip_semantic_manifest_validation[--skip-semantic-manifest-validation];
    CommonArgs --> beta_use_query_cache[--beta-use-query-cache];
```
**Figure 2: `Cli` Structure and Common Arguments**

Sources:
* [crates/dbt-clap-core/src/lib.rs:145-148]()
* [crates/dbt-clap-core/src/lib.rs:144]()
* [crates/dbt-clap-core/src/commands.rs:10-11]()

## `EvalArgs`, `IoArgs`, and `SystemArgs`

After initial parsing, the raw CLI arguments are transformed into more structured data types for internal use. These are primarily `EvalArgs`, `IoArgs`, and `SystemArgs`, defined in `dbt-common/src/io_args.rs`.

### `EvalArgs`

The `EvalArgs` struct [crates/dbt-common/src/io_args.rs:1-193]() (not fully shown in provided code, but implied by usage) represents the evaluation-specific arguments. It contains parameters that influence how dbt evaluates and executes a project, such as selection criteria, `vars`, and warn-error options.

Key fields in `EvalArgs` include:
*   `vars`: A `BTreeMap<String, Value>` for user-defined variables.
*   `warn_error_options`: An instance of `WarnErrorOptions` to control warning and error behavior.
*   `indirect_selection`: Specifies how indirect selection should be handled.
*   `static_analysis`: Controls the static analysis behavior.
*   `compute`: Determines the execution backend (e.g., `Remote`, `Inline`, `Sidecar`, `Service`) [crates/dbt-common/src/io_args.rs:61-76]().

### `IoArgs`

The `IoArgs` struct [crates/dbt-common/src/io_args.rs:1-193]() (not fully shown in provided code, but implied by usage) encapsulates arguments related to input/output operations, such as project directories, profiles directories, and artifact paths.

Key fields in `IoArgs` include:
*   `project_dir`: The path to the dbt project.
*   `profiles_dir`: The path to the directory containing `profiles.yml`.
*   `target_path`: The path where dbt artifacts are written.
*   `log_path`: The directory for log files.
*   `internal_package_mode`: How internal packages are loaded (`Embedded`, `ForceWrite`, `ReadFromDisk`) [crates/dbt-common/src/io_args.rs:150-158]().

### `SystemArgs`

The `SystemArgs` struct [crates/dbt-common/src/io_args.rs:1-193]() (not fully shown in provided code, but implied by usage) holds system-level arguments that affect the overall dbt process, such as logging configuration, concurrency settings, and feature flags.

Key fields in `SystemArgs` include:
*   `log_level`: The minimum level for log messages.
*   `log_format`: The format for log output (e.g., `Text`, `Json`, `Default`, `Otel`) [crates/dbt-common/src/io_args.rs:180-186]().
*   `no_version_check`: A boolean to disable version checks.
*   `partial_parse`: Enables or disables partial parsing.

```mermaid
graph TD
    Cli[dbt-clap-core::Cli] --> CommonArgs;
    Cli --> Command[dbt-clap-core::commands::Command];

    CommonArgs --> EvalArgs[dbt-common::io_args::EvalArgs];
    CommonArgs --> IoArgs[dbt-common::io_args::IoArgs];
    CommonArgs --> SystemArgs[dbt-common::io_args::SystemArgs];

    EvalArgs --> vars[vars: BTreeMap<String, Value>];
    EvalArgs --> warn_error_options[warn_error_options: WarnErrorOptions];
    EvalArgs --> indirect_selection[indirect_selection: IndirectSelection];
    EvalArgs --> static_analysis[static_analysis: StaticAnalysisKind];
    EvalArgs --> compute[compute: ComputeArg];

    IoArgs --> project_dir[project_dir: PathBuf];
    IoArgs --> profiles_dir[profiles_dir: PathBuf];
    IoArgs --> target_path[target_path: PathBuf];
    IoArgs --> log_path[log_path: PathBuf];
    IoArgs --> internal_package_mode[internal_package_mode: InternalPackageMode];

    SystemArgs --> log_level[log_level: LogLevel];
    SystemArgs --> log_format[log_format: LogFormat];
    SystemArgs --> no_version_check[no_version_check: bool];
    SystemArgs --> partial_parse[partial_parse: bool];
```
**Figure 3: Relationship between `Cli`, `EvalArgs`, `IoArgs`, and `SystemArgs`**

Sources:
* [crates/dbt-common/src/io_args.rs:1-193]()
* [crates/dbt-common/src/io_args.rs:61-76]()
* [crates/dbt-common/src/io_args.rs:150-158]()
* [crates/dbt-common/src/io_args.rs:180-186]()

## Warn-Error Options

dbt provides flexible control over how warnings are handled, allowing them to be upgraded to errors or silenced entirely. This is managed through the `WarnErrorOptions` struct [crates/dbt-common/src/warn_error_options/mod.rs:70-85]().

The `WarnErrorOptions` struct contains three main fields:
*   `error`: A list of `WarnErrorOptionValue` that, if encountered, will be upgraded to errors.
*   `warn`: A list of `WarnErrorOptionValue` that will remain as warnings.
*   `silence`: A list of `WarnErrorOptionValue` that will be silenced.

The `WarnErrorOptionValue` enum [crates/dbt-common/src/warn_error_options/mod.rs:31-41]() allows specifying warnings by:
*   `FusionCode(u16)`: A numeric error code defined in `dbt-error/src/codes.rs` [crates/dbt-error/src/codes.rs:15-16]().
*   `LegacyGroup`: Groups of legacy warnings (e.g., `All`, `Deprecations`) [crates/dbt-common/src/warn_error_options/mod.rs:18-23]().
*   `FusionGroup`: Groups of Fusion-specific warnings (e.g., `StaticAnalysis`, `PackageParsingCompatibilityErrors`) [crates/dbt-common/src/warn_error_options/mod.rs:26-29]().
*   Specific legacy warning types (`SupportedLegacyWarnError`, `NotYetSupportedLegacyWarnError`, `WillNotSupportLegacyWarnError`) [crates/dbt-common/src/warn_error_options/legacy.rs]().

The `WarnErrorDecision` enum [crates/dbt-common/src/warn_error_options/mod.rs:91-96]() defines the possible actions for a warning: `UpgradeToError`, `Retain`, or `Silence`. These decisions are applied in a specific precedence order: `UpgradeToError` has the highest precedence, followed by `Retain`, and then `Silence`.

`WarnErrorOptions` can be populated from CLI mappings or YAML values [crates/dbt-common/src/warn_error_options/mod.rs:121-135](). It also includes validation logic to provide user-facing messages for invalid or unsupported options [crates/dbt-common/src/warn_error_options/mod.rs:141-179]().

```mermaid
graph TD
    A[User Input: --warn-error-options] --> B[dbt-common::warn_error_options::WarnErrorOptions];
    B --> C{error: Vec<WarnErrorOptionValue>};
    B --> D{warn: Vec<WarnErrorOptionValue>};
    B --> E{silence: Vec<WarnErrorOptionValue>};

    C --> F[WarnErrorOptionValue::FusionCode(u16)];
    C --> G[WarnErrorOptionValue::LegacyGroup];
    C --> H[WarnErrorOptionValue::FusionGroup];
    C --> I[WarnErrorOptionValue::SupportedLegacy];
    C --> J[WarnErrorOptionValue::NotYetSupportedLegacy];
    C --> K[WarnErrorOptionValue::WillNotSupportLegacy];
    C --> L[WarnErrorOptionValue::Unsupported(String)];

    F -- "Maps to" --> ErrorCode[dbt-error::codes::ErrorCode];
    G -- "e.g., All, Deprecations" --> LegacyWarnErrorGroupValue[dbt-common::warn_error_options::LegacyWarnErrorGroupValue];
    H -- "e.g., StaticAnalysis" --> FusionWarnErrorGroupValue[dbt-common::warn_error_options::FusionWarnErrorGroupValue];

    B -- "Validation" --> M[validation_messages: (Vec<String>, Option<String>)];
    M -- "Produces" --> N[Warnings and Errors];
```
**Figure 4: Warn-Error Options Processing**

Sources:
* [crates/dbt-common/src/warn_error_options/mod.rs:70-85]()
* [crates/dbt-common/src/warn_error_options/mod.rs:31-41]()
* [crates/dbt-error/src/codes.rs:15-16]()
* [crates/dbt-common/src/warn_error_options/mod.rs:18-23]()
* [crates/dbt-common/src/warn_error_options/mod.rs:26-29]()
* [crates/dbt-common/src/warn_error_options/legacy.rs]()
* [crates/dbt-common/src/warn_error_options/mod.rs:91-96]()
* [crates/dbt-common/src/warn_error_options/mod.rs:121-135]()
* [crates/dbt-common/src/warn_error_options/mod.rs:141-179]()

## `vars` Handling

The `vars` argument allows users to pass arbitrary key-value pairs to their dbt project, which can then be accessed within Jinja templates. These variables are part of the `EvalArgs` struct.

The `dbt-main` crate handles the validation and warning for environment variables, including those prefixed with `DBT_ENGINE_`. The `ALIASABLE_ENV_VARS` list [crates/dbt-main/src/vars.rs:16-89]() defines environment variables that can be aliased with the `DBT_ENGINE_` prefix. If `DBT_ENGINE_<SUFFIX>` is set, its value is copied to `DBT_<SUFFIX>` before CLI parsing [crates/dbt-main/src/vars.rs:193-196](). This ensures compatibility while allowing for engine-specific overrides.

The `KNOWN_UNUSED_ENGINE_ENV_VARS` [crates/dbt-main/src/vars.rs:93-119]() lists environment variables recognized by dbt-core but not supported by Fusion, for which warnings are issued if set. `USED_ENGINE_ENV_VARS` [crates/dbt-main/src/vars.rs:122-151]() are engine-specific variables used by Fusion.

The `vars` are ultimately passed into the Jinja environment for rendering. For example, in `dbt-jinja-utils/src/serde.rs`, the `MinijinjaContext` trait [crates/dbt-jinja-utils/src/serde.rs:131-135]() defines how contexts, including `vars`, can be updated with YAML span information for accurate error reporting during Jinja rendering.

Sources:
* [crates/dbt-main/src/vars.rs:16-89]()
* [crates/dbt-main/src/vars.rs:193-196]()
* [crates/dbt-main/src/vars.rs:93-119]()
* [crates/dbt-main/src/vars.rs:122-151]()
* [crates/dbt-jinja-utils/src/serde.rs:131-135]()

---

# Page: Compilation Phase Orchestration

# Compilation Phase Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/adbc-record-replay/src/naming.rs](crates/adbc-record-replay/src/naming.rs)
- [crates/dbt-adapter/src/adapter/store.rs](crates/dbt-adapter/src/adapter/store.rs)
- [crates/dbt-adapter/src/engine/record_replay.rs](crates/dbt-adapter/src/engine/record_replay.rs)
- [crates/dbt-compilation/Cargo.toml](crates/dbt-compilation/Cargo.toml)
- [crates/dbt-compilation/src/core.rs](crates/dbt-compilation/src/core.rs)
- [crates/dbt-compilation/src/lib.rs](crates/dbt-compilation/src/lib.rs)
- [crates/dbt-compilation/src/traits.rs](crates/dbt-compilation/src/traits.rs)
- [crates/dbt-features/Cargo.toml](crates/dbt-features/Cargo.toml)
- [crates/dbt-features/src/feature_stack.rs](crates/dbt-features/src/feature_stack.rs)
- [crates/dbt-features/src/feature_stack_builder.rs](crates/dbt-features/src/feature_stack_builder.rs)
- [crates/dbt-features/src/lake_compute.rs](crates/dbt-features/src/lake_compute.rs)
- [crates/dbt-features/src/mod.rs](crates/dbt-features/src/mod.rs)
- [crates/dbt-jinja-utils/src/node_resolver.rs](crates/dbt-jinja-utils/src/node_resolver.rs)
- [crates/dbt-main/Cargo.toml](crates/dbt-main/Cargo.toml)
- [crates/dbt-main/src/main_impl.rs](crates/dbt-main/src/main_impl.rs)
- [crates/dbt-main/src/partial_parse.rs](crates/dbt-main/src/partial_parse.rs)
- [crates/dbt-metadata/src/parse_state.rs](crates/dbt-metadata/src/parse_state.rs)
- [crates/dbt-metadata/src/partial_parse.rs](crates/dbt-metadata/src/partial_parse.rs)
- [crates/dbt-tasks-core/src/lake_compute_catalog_attach.rs](crates/dbt-tasks-core/src/lake_compute_catalog_attach.rs)
- [crates/dbt-tasks-core/src/lake_compute_mdls.rs](crates/dbt-tasks-core/src/lake_compute_mdls.rs)
- [crates/dbt-tasks-core/src/lake_compute_propagation.rs](crates/dbt-tasks-core/src/lake_compute_propagation.rs)
- [crates/dbt-tasks-sa/Cargo.toml](crates/dbt-tasks-sa/Cargo.toml)
- [crates/dbt-tasks-sa/src/cloneable/mod.rs](crates/dbt-tasks-sa/src/cloneable/mod.rs)
- [crates/dbt-tasks-sa/src/debug.rs](crates/dbt-tasks-sa/src/debug.rs)
- [crates/dbt-tasks-sa/src/lib.rs](crates/dbt-tasks-sa/src/lib.rs)
- [crates/dbt-tasks-sa/src/runnable/microbatch.rs](crates/dbt-tasks-sa/src/runnable/microbatch.rs)
- [crates/dbt-tasks-sa/src/visitor.rs](crates/dbt-tasks-sa/src/visitor.rs)

</details>



## Purpose and Scope

This page details the compilation pipeline orchestration, incremental parsing, feature stack initialization, and task dispatch mechanisms in dbt-core v2 (Fusion). It covers how dbt transitions from raw CLI arguments and project files on disk through project loading (`load_phase`), dependency resolution (`resolve_phase`), partial parse cache validation (`IncrementalState`), feature dependency injection (`FeatureStack`), and execution scheduling (`dbt-tasks-sa`).

---

## Compilation Pipeline Architecture

The core compilation flow is orchestrated in `crates/dbt-compilation/src/core.rs`. It divides the pipeline into distinct asynchronous phases that build up project state and compilation artifacts:

1. **`load_phase`**: Loads project configuration, `dbt_project.yml`, profiles, and installs dependencies, returning a `DbtLoadedProject` handle [crates/dbt-compilation/src/core.rs:63-119]().
2. **`resolve_phase`**: Takes the loaded project, drops unchanged nodes if a build cache is present, and runs the dependency resolver (`resolve`) to produce a `ResolverState` and `JinjaEnv` [crates/dbt-compilation/src/core.rs:121-199]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        LoadPhase["load_phase() (crates/dbt-compilation/src/core.rs:81)"]
        ResolvePhase["resolve_phase() (crates/dbt-compilation/src/core.rs:121)"]
        LoadFn["dbt_loader::load() (crates/dbt-compilation/src/core.rs:102)"]
        ResolveFn["dbt_parser::resolver::resolve() (crates/dbt-compilation/src/core.rs:177)"]
        LoadedProject["DbtLoadedProject (crates/dbt-compilation/src/core.rs:63)"]
    end

    subnlp ["System Functions"]
        NL1["Project & Profile Loading"] --> LoadPhase
        NL2["Incremental State Hydration"] --> LoadPhase
        LoadPhase --> LoadFn
        LoadFn --> LoadedProject
        LoadedProject --> ResolvePhase
        ResolvePhase --> ResolveFn
    end
```
Title: Compilation Pipeline Phases
Sources: `crates/dbt-compilation/src/core.rs:63-199`

---

## Partial Parse and Incremental State Cache

Incremental compilation and parsing cache logic reside in `crates/dbt-metadata/src/partial_parse.rs`. The cache memoizes `resolve(project_files) → ResolverState` using file paths and modification times (`mtime`) as cache keys [crates/dbt-metadata/src/partial_parse.rs:1-12]().

### `IncrementalState` Struct

The `IncrementalState` struct holds versioning (`INCREMENTAL_STATE_VERSION = 4`), profile hashes, file hashes, disabled nodes, macros, operations, and introspection call logs [crates/dbt-metadata/src/partial_parse.rs:89-127]().

```mermaid
graph TD
    Start["Start Parse Invocation"] --> CheckCache["Check IncrementalState (crates/dbt-metadata/src/partial_parse.rs:89)"]
    CheckCache --> FastPath{"No Files Changed?"}
    FastPath -- Yes --> ReusePrev["Fast-path: Reuse Previous ResolverState"]
    FastPath -- No --> IncCheck{"Only SQL Files Changed?"}
    IncCheck -- Yes --> IncResolve["Incremental: Re-resolve Changed Models"]
    IncCheck -- No --> FullParse["Full Parse: Discard Cache & Re-resolve All"]
```
Title: Partial Parse State Flow
Sources: `crates/dbt-metadata/src/partial_parse.rs:1-127`

---

## Feature Stack Orchestration

Dependency injection and modular subsystem configuration are managed through `FeatureStack` in `crates/dbt-features/src/feature_stack.rs` and initialized via `FeatureStackBuilder` in `crates/dbt-features/src/feature_stack_builder.rs`.

### `FeatureStack` Services

The `FeatureStack` struct acts as the root of the dependency graph for all platform features, ensuring proper instantiation order [crates/dbt-features/src/feature_stack.rs:32-69]():

```rust
pub struct FeatureStack {
    pub instrumentation: InstrumentationFeature,
    pub tracing: TracingFeature,
    pub cli: CliFeature,
    pub index: IndexFeature,
    pub adapter: AdapterFeature,
    pub antlr_parser: AntlrParserFeature,
    pub sidecar: SidecarFeature,
    pub metricflow: MetricflowFeature,
    pub task_runner: TaskRunnerFeature,
    pub resolver: ResolverFeature,
    pub loader: LoaderFeature,
    pub jinja: JinjaFeature,
    pub lake_compute: LakeComputeFeature,
    pub login: LoginFeature,
}
```
*Cited from [crates/dbt-features/src/feature_stack.rs:54-69]()*

```mermaid
graph TD
    subcode ["Code Entity Space"]
        Stack["FeatureStack (crates/dbt-features/src/feature_stack.rs:54)"]
        Builder["FeatureStackBuilder (crates/dbt-features/src/feature_stack_builder.rs:79)"]
        TaskRunner["TaskRunnerFeature (crates/dbt-features/src/feature_stack.rs:63)"]
        Adapter["AdapterFeature (crates/dbt-features/src/feature_stack.rs:59)"]
        Resolver["ResolverFeature (crates/dbt-features/src/feature_stack.rs:64)"]
    end

    Builder -->|"build()"| Stack
    Stack --> TaskRunner
    Stack --> Adapter
    Stack --> Resolver
```
Title: Feature Stack Architecture
Sources: `crates/dbt-features/src/feature_stack.rs:54-69`, `crates/dbt-features/src/feature_stack_builder.rs:79-183`

---

## Task Dispatch: Run, Build, and Check Execution

Once nodes are compiled and resolved, execution tasks are dispatched through `dbt-tasks-sa`. 

### Worker Slot Pooling and Execution Visitors

The task execution engine uses `WorkerSlotPool` in `crates/dbt-tasks-sa/src/visitor.rs` to assign logical worker slot IDs (`1, 2, 3, ...`) for concurrency tracking and Jinja context injection (`{{ thread_id }}`) [crates/dbt-tasks-sa/src/visitor.rs:30-61](). Failure propagation across dependencies is managed by `SkipSet` [crates/dbt-tasks-sa/src/visitor.rs:66-155]().

### Debugging and Record/Replay Engines

- **`DebugArgs`**: Configures target connection validation, backend execution flags, and lake compute check suites for `dbt debug` [crates/dbt-tasks-sa/src/debug.rs:74-110]().
- **`RecordReplayEngine`**: Manages adapter interaction recording and replay for testing via `adbc_record_replay` [crates/dbt-adapter/src/engine/record_replay.rs:38-87]().

Sources: `crates/dbt-tasks-sa/src/visitor.rs:35-155`, `crates/dbt-tasks-sa/src/debug.rs:74-110`, `crates/dbt-adapter/src/engine/record_replay.rs:38-87`

---

# Page: Distribution, Update and CI Release

# Distribution, Update and CI Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.changes/2.0.1.md](.changes/2.0.1.md)
- [.github/ISSUE_TEMPLATE/bug-report-v2.yml](.github/ISSUE_TEMPLATE/bug-report-v2.yml)
- [.github/ISSUE_TEMPLATE/bug-report-vsce.yml](.github/ISSUE_TEMPLATE/bug-report-vsce.yml)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/code-docs.yml](.github/ISSUE_TEMPLATE/code-docs.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/implementation-ticket.yml](.github/ISSUE_TEMPLATE/implementation-ticket.yml)
- [.github/ISSUE_TEMPLATE/regression-report.yml](.github/ISSUE_TEMPLATE/regression-report.yml)
- [.github/ISSUE_TEMPLATE/sql-understanding.yml](.github/ISSUE_TEMPLATE/sql-understanding.yml)
- [.github/dbt-core-pypi-banner.md](.github/dbt-core-pypi-banner.md)
- [.github/dbt-oss-pypi-banner.md](.github/dbt-oss-pypi-banner.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-public-pr-copybara.yml](.github/workflows/auto-public-pr-copybara.yml)
- [.github/workflows/cut-release-branch.yml](.github/workflows/cut-release-branch.yml)
- [.github/workflows/docs-issue.yml](.github/workflows/docs-issue.yml)
- [.github/workflows/label-adapter.yml](.github/workflows/label-adapter.yml)
- [.github/workflows/nightly-release.yml](.github/workflows/nightly-release.yml)
- [.github/workflows/publish-homebrew.yml](.github/workflows/publish-homebrew.yml)
- [.github/workflows/release-branch-tests.yml](.github/workflows/release-branch-tests.yml)
- [.github/workflows/release-v2.yml](.github/workflows/release-v2.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/schema-check.yml](.github/workflows/schema-check.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/test-repeater.yml](.github/workflows/test-repeater.yml)
- [.github/workflows/triage-labels.yml](.github/workflows/triage-labels.yml)
- [.github/workflows/update-test-durations.yml](.github/workflows/update-test-durations.yml)
- [crates/dbt-ci/Cargo.toml](crates/dbt-ci/Cargo.toml)
- [crates/dbt-ci/README.md](crates/dbt-ci/README.md)
- [crates/dbt-ci/src/args.rs](crates/dbt-ci/src/args.rs)
- [crates/dbt-ci/src/bump_cargo_version.rs](crates/dbt-ci/src/bump_cargo_version.rs)
- [crates/dbt-ci/src/homebrew/mod.rs](crates/dbt-ci/src/homebrew/mod.rs)
- [crates/dbt-ci/src/homebrew/publish.rs](crates/dbt-ci/src/homebrew/publish.rs)
- [crates/dbt-ci/src/homebrew/render.rs](crates/dbt-ci/src/homebrew/render.rs)
- [crates/dbt-ci/src/lib.rs](crates/dbt-ci/src/lib.rs)
- [crates/dbt-ci/src/main.rs](crates/dbt-ci/src/main.rs)
- [crates/dbt-ci/src/pack.rs](crates/dbt-ci/src/pack.rs)
- [crates/dbt-ci/src/publish.rs](crates/dbt-ci/src/publish.rs)
- [crates/dbt-ci/src/pyproject.rs](crates/dbt-ci/src/pyproject.rs)
- [crates/dbt-ci/src/sdist.rs](crates/dbt-ci/src/sdist.rs)
- [crates/dbt-ci/src/utils.rs](crates/dbt-ci/src/utils.rs)
- [crates/dbt-ci/templates/sdist_build_backend.py](crates/dbt-ci/templates/sdist_build_backend.py)
- [crates/dbt-dist-classify/Cargo.toml](crates/dbt-dist-classify/Cargo.toml)
- [crates/dbt-dist-classify/src/executable.rs](crates/dbt-dist-classify/src/executable.rs)
- [crates/dbt-dist-classify/src/lib.rs](crates/dbt-dist-classify/src/lib.rs)
- [crates/dbt-dist/Cargo.toml](crates/dbt-dist/Cargo.toml)
- [crates/dbt-dist/src/command.rs](crates/dbt-dist/src/command.rs)
- [crates/dbt-dist/src/confirm.rs](crates/dbt-dist/src/confirm.rs)
- [crates/dbt-dist/src/dist.rs](crates/dbt-dist/src/dist.rs)
- [crates/dbt-dist/src/lib.rs](crates/dbt-dist/src/lib.rs)
- [crates/dbt-dist/src/proc.rs](crates/dbt-dist/src/proc.rs)
- [crates/dbt-dist/src/python.rs](crates/dbt-dist/src/python.rs)
- [crates/dbt-dist/src/upgrade.rs](crates/dbt-dist/src/upgrade.rs)
- [crates/dbt-docs-server/.dockerignore](crates/dbt-docs-server/.dockerignore)
- [crates/dbt-docs-server/Dockerfile](crates/dbt-docs-server/Dockerfile)
- [crates/dbt-docs-server/README.md](crates/dbt-docs-server/README.md)
- [crates/dbt-docs-server/docker-compose.yml](crates/dbt-docs-server/docker-compose.yml)
- [crates/dbt-features/src/cli.rs](crates/dbt-features/src/cli.rs)
- [crates/dbt-main/src/version_check.rs](crates/dbt-main/src/version_check.rs)

</details>



This page details the distribution mechanisms, update/version checks, packaging, publishing, and Continuous Integration (CI) release automation for dbt-core as implemented in the current codebase. The focus areas include the `dbt-dist` crate for managing multi-installation discovery and upgrades, the `dbt-ci` crate for packaging and publishing, and GitHub workflows orchestrating release, nightly, and schema-check pipelines.

---

## Overview

dbt-core utilizes a sophisticated multi-faceted approach to distributing, updating, and releasing the CLI and related packages:

- **`dbt-dist`** package handles discovery of dbt distributions on a user's system, classification of installation types, and upgrade/uninstall command detection.
- **`dbt-ci`** provides tooling for packaging the Rust-built binaries into Python wheels, publication to PyPI, rendering and publishing Homebrew formulae, and managing release artifacts.
- **GitHub Workflows** implement automated pipelines for version bumping, changelog generation, building, packaging, testing, tagging, publishing to GitHub Releases, PyPI, Docker, and Homebrew tap.

The workflows can be manually triggered or scheduled (as with nightlies) and include safety checks to prevent releasing from inappropriate branches (e.g., no releases directly from the Rust `main` branch).

---

## 1. dbt-dist: Distribution Discovery and Upgrade Management

The `dbt-dist` crate enables discovering installed dbt distributions on a user's system and managing upgrade/uninstall commands accordingly.

### Key Concepts and Implementation

- **Distribution Discovery (`DistInfoDiscovery`)**: Offers three modes of discovery:
  - `Current`: Information about the currently running binary.
  - `AtLocation(&Path)`: Discovery for a specific executable on disk.
  - `AllInPath`: Finds all `dbt` executables on the system's PATH.

- **File Kind Classification (`FileKind`)**: Reading binary magic numbers or script shebangs to discriminate between native binaries and script launchers.

- **Path Classification (`ClassifiedPath`)**: Resolves symlinks and classifies the actual file type.

- **Channel and Distribution Resolution** (`PathDiscovery`): Uses rules based on path patterns to infer distribution channel (e.g., Homebrew tap conflicts indicating dbt Cloud CLI) and Python package manager hints.

- **Upgrade Management (`upgrade` module)**: Resolves and runs upgrade commands based on detected distribution and package manager.

### Data Flow Diagram: dbt-dist Distribution Discovery and Upgrade

```mermaid
flowchart TD
    A[DistInfoDiscovery] -->|discover| B[DistInfo]
    subgraph Discovery Modes
        A1[Current]
        A2[AtLocation(Path)]
        A3[AllInPath]
    end
    A -- uses --> A1 & A2 & A3
    B --> C[FileKind Classification]
    C --> D[ClassifiedPath]
    D --> E[PathDiscovery]
    E -->|infer| F[Distribution Info]
    F --> G[Upgrade Manager]
```

This captures detection at various levels from the calling code through file inspection to channel classification and command preparation.

Sources: `crates/dbt-dist/src/lib.rs:1-195`()

---

## 2. dbt-ci: Packaging, Homebrew and PyPI Publishing

`dbt-ci` manages the packaging of dbt-core Rust binaries into Python wheel formats, publishing to PyPI, and generating Homebrew formulae.

### Packaging Implementation

- Uses `cargo ci` subcommands for version bumping, build, test, and packaging steps.
- Supports different Python package managers and manifest formats to produce compatible distribution wheels.
- Generates a `sdist` that refers to platform-specific wheels hosted in GitHub releases for download-at-install to minimize size.
- Homebrew formulae are rendered from checksums of released tarballs and pushed to the `dbt-labs/homebrew-dbt` tap with proper validation and gating of pre-releases.

Sources: `.github/workflows/release-v2.yml:1-130`(), `crates/dbt-ci/src/homebrew/render.rs`(), `crates/dbt-ci/src/sdist.rs`()

---

## 3. GitHub Workflows for Release Automation

Several workflows automate testing, packaging, version bumping, changelog generation, publishing to PyPI, Docker, Homebrew, and nightly releases.

### 3.1 Release Workflow (`.github/workflows/release.yml`)

**Purpose:**  
Automates the steps to release a version to GitHub Release, PyPI, and Docker.

**Key Steps:**

- Checks out code at the given ref.
- Checks version consistency between sources and changelog files.
- Uses `hatch` or `setuptools` based on release version to build and package.
- Runs unit and integration tests.
- Creates the GitHub release and uploads artifacts.
- Publishes wheels to PyPI and images to Docker registries.
- Supports flags to do test runs (draft releases), nightly builds, or Docker-only publication.

**Version Detection to Switch Build Tool:**

```bash
# From release.yml
if [ $(echo "$INPUT_MAJ_MIN >= $HATCH_MAJ_MIN" | bc) -eq 1 ]; then
  use_hatch=true
else
  use_hatch=false
fi
```

### 3.2 Nightly Release Workflow (`.github/workflows/nightly-release.yml`)

Runs nightly or manually triggered releases; it sets version postfixed with the date and calls the release workflow with proper flags.

### 3.3 Release V2 Workflow (`.github/workflows/release-v2.yml`)

Dedicated to cutting dbt Core V2 releases using `cargo build` and `cargo ci pypi pack`. It manages a matrix build of binaries for multiple platforms and triggers dependent jobs to pack, tag, create GitHub release, and publish to PyPI and Homebrew taps.

### 3.4 Cut Release Branch Workflow (`.github/workflows/cut-release-branch.yml`)

Automates creating new release branches, cleaning changelog artifacts for unreleased versions, bumping versions on the main development branch (`1.latest`), and opening PRs for these automation tasks.

---

## 4. CLI Integration for Version Checks and Upgrades

Within the `crates/dbt-features/src/cli.rs` file, the CLI feature infrastructure includes support for system commands like update, uninstall, install-drivers, and distribution upgrades.

### Important Types and Functions

- `SystemCommand` enum includes:
  - `Update`
  - `Uninstall`
  - `InstallDrivers`
  - `UpgradeDistribution`

- `CliFeature` struct manages the lifecycle and supports version checks.

- The `exec_upgrade_distribution` function (called from CLI commands) triggers upgrade flows per detected distribution.

---

## Summary of Relationships and Data Flow

```mermaid
flowchart TD
    subgraph "User CLI"
        CLI[dbt CLI]
    end

    subgraph "dbt Features"
        CLI -- interp -> CMD[SystemCommand]
        CMD --> UPG[exec_upgrade_distribution]
    end

    subgraph "dbt-dist"
        DISCOVERY[DistInfoDiscovery]
        DISCOVERY --> PATH_DISCOVERY
        PATH_DISCOVERY --> CHANNEL_DETECTION
        CHANNEL_DETECTION --> UPGRADE_CMDS
    end

    subgraph "dbt-ci"
        PACKAGING[Package & Build Tooling]
        PUBLISH[Publish PyPI / Homebrew]
    end

    subgraph "GitHub Workflows"
        RELEASE[Release Workflow]
        NIGHTLY[Nightly Release Workflow]
        CUT_BRANCH[Cut Release Branch Workflow]
    end

    CLI --> DISCOVERY
    UPG --> RELEASE
    RELEASE --> PACKAGING
    PACKAGING --> PUBLISH
    NIGHTLY --> RELEASE
    CUT_BRANCH --> RELEASE
```

This diagram bridges natural language entities (User CLI, CI workflows) to primary code entities (`DistInfoDiscovery`, `SystemCommand`), detailing the interconnected flow of commands, packaging, and publishing.

---

# Detailed Sections

## 1. Distribution Discovery and Update (`dbt-dist`)

The `dbt-dist` crate focuses on enumerating possible `dbt` command instances and classifying them for upgrade actions.

### `DistInfoDiscovery` Enum

- Acts as the external entrypoint for discovering `DistInfo`:
  - `Current`: Detects about the running binary.
  - `AtLocation`: Detects a `dbt` executable at a specific path.
  - `AllInPath`: Scans the PATH for all `dbt` executables.

```rust
pub enum DistInfoDiscovery<'a> {
    Current,
    AtLocation(&'a Path),
    AllInPath,
}
```
[crates/dbt-dist/src/lib.rs:33-55]()

### File Kind Classification

Discriminates if a file is a native binary or a script:

- ELF, Mach-O, PE magic for native binaries.
- Shebang (`#!`) indicates a script.

```rust
fn sniff_file_kind(path: &Path) -> FileKind { ... }
```
[crates/dbt-dist/src/lib.rs:94-129]()

### Classification Flow

1. Resolve symlinks (`classify_path`).
2. Using magic bytes classify file.
3. Detect channel and distribution info by path pattern matching.
4. Generate uninstall and upgrade commands based on detected installation.

This supports complex environments where the user might have multiple `dbt` installs alongside virtual environments or system installations.

---

## 2. Packaging, PyPI, and Homebrew Publishing (`dbt-ci` and Workflows)

The `dbt-ci` crate orchestrates packaging Rust-built dbt binaries into various distribution targets. This includes:

- Building platform-specific wheels.
- Combining those into a single sdist pointing to GitHub Release-hosted wheels.
- Publishing sdist and wheels to PyPI with proper versioning and Python compatibility metadata.
- Rendering Homebrew formula files from SHA256 checksums.
- Publishing formulae to Homebrew taps with GPG signing.

These workflows centralize release control and minimize human error.

---

## 3. GitHub Workflows and Release Automation

### Release Workflow (`release.yml`)

- Run on dispatch with inputs for branch, version, test_run, nightly flags.
- Steps:
  - Refuse release from `main` branch (now Rust-only).
  - Detect if version mandates using Hatch or Setuptools for packaging.
  - Run tests.
  - Bump version, generate changelog (`dbt-release` actions).
  - Build and package.
  - Publish to GitHub Releases, PyPI, and Docker.

Key snippet from the workflow illustrating the Hatch/setuptools decision:

```yaml
- name: "Check if using hatch"
  id: use_hatch
  run: |
    INPUT_MAJ_MIN=$(echo "${{ inputs.version_number }}" | sed -E 's/^([0-9]+\.[0-9]+).*/\1/')
    HATCH_MAJ_MIN=$(echo "${{ env.MIN_HATCH_VERSION }}" | sed -E 's/^([0-9]+\.[0-9]+).*/\1/')
    if [ $(echo "$INPUT_MAJ_MIN >= $HATCH_MAJ_MIN" | bc) -eq 1 ]; then
      echo "use_hatch=true" >> $GITHUB_OUTPUT
    else
      echo "use_hatch=false" >> $GITHUB_OUTPUT
    fi
```
[.github/workflows/release.yml:111-124]()

### Nightly Release Workflow

- Runs on cron or manual trigger.
- Generates nightly version strings tagged with date.
- Delegates to the main release workflow with `test_run: true` and `nightly_release: true` flags.

### Release V2 Workflow

- Uses Cargo for build matrix of Rust binaries.
- Packages standalone analyzer CLI via `cargo ci pypi pack`.
- Publishes multiple distributions (`dbt-core`, `dbt-oss`, experimental parser).
- Publishes Homebrew formula from SHA256SUMS.
- Has modes for dry-run and Test PyPI-only runs.
- Supports gating based on version type (pre-release, latest).

---

## 4. CLI System Commands and Upgrade Hooks

The CLI extension defines system-level subcommands with support for upgrade and uninstall commands within the OSS CLI:

```rust
#[derive(clap::Parser)]
pub enum SystemCommand {
    Update,
    Uninstall,
    InstallDrivers,
    UpgradeDistribution(SystemUpgradeDistributionArgs),
}
```
[crates/dbt-features/src/cli.rs:110-122]()

- The `UpgradeDistribution` command triggers logic in `dbt-dist::upgrade` to locate appropriate distributions and invoke upgrades.
- The `CliFeature` struct integrates version checks and upgrade commands into the CLI's lifecycle.

---

# References

| Concept                        | Main Files                                                             |
|-------------------------------|------------------------------------------------------------------------|
| Distribution discovery         | `crates/dbt-dist/src/lib.rs:33-195`                                    |
| File kind sniffing             | `crates/dbt-dist/src/lib.rs:94-129`                                    |
| Python package manager enums   | `crates/dbt-dist/src/python.rs:16-132`                                 |
| Release workflow              | `.github/workflows/release.yml:1-180`                                  |
| Release V2 workflow           | `.github/workflows/release-v2.yml:1-130`                               |
| Nightly release workflow      | `.github/workflows/nightly-release.yml:1-98`                           |
| Cut release branch workflow  | `.github/workflows/cut-release-branch.yml:1-184`                       |
| CLI system command enums      | `crates/dbt-features/src/cli.rs:110-122`                               |
| Packaging and publishing      | `crates/dbt-ci/src/homebrew/render.rs`, `crates/dbt-ci/src/sdist.rs`   |

---

This documentation outlines the complex, automated mechanisms ensuring reliable distribution, upgrade management, and CI-driven releases for dbt-core. Understanding these components and their interaction helps maintain and extend dbt's release infrastructure.

---

# Page: Project Loading, Parsing and Resolution

# Project Loading, Parsing and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-loader/src/args.rs](crates/dbt-loader/src/args.rs)
- [crates/dbt-loader/src/clean.rs](crates/dbt-loader/src/clean.rs)
- [crates/dbt-loader/src/loader.rs](crates/dbt-loader/src/loader.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs](crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/utils.rs](crates/dbt-parser/src/resolve/resolve_tests/utils.rs)
- [crates/dbt-parser/src/resolver.rs](crates/dbt-parser/src/resolver.rs)
- [crates/dbt-schemas/src/dbt_utils.rs](crates/dbt-schemas/src/dbt_utils.rs)
- [crates/dbt-schemas/src/schemas/data_tests.rs](crates/dbt-schemas/src/schemas/data_tests.rs)
- [crates/dbt-schemas/src/schemas/project/dbt_project.rs](crates/dbt-schemas/src/schemas/project/dbt_project.rs)
- [crates/dbt-schemas/src/schemas/properties/seed_properties.rs](crates/dbt-schemas/src/schemas/properties/seed_properties.rs)
- [crates/dbt-schemas/src/schemas/properties/snapshot_properties.rs](crates/dbt-schemas/src/schemas/properties/snapshot_properties.rs)
- [crates/dbt-schemas/src/schemas/properties/source_properties.rs](crates/dbt-schemas/src/schemas/properties/source_properties.rs)
- [crates/dbt-schemas/src/schemas/relations/mod.rs](crates/dbt-schemas/src/schemas/relations/mod.rs)
- [crates/dbt-schemas/src/state.rs](crates/dbt-schemas/src/state.rs)
- [crates/dbt-skills/src/lib.rs](crates/dbt-skills/src/lib.rs)
- [crates/dbt-skills/src/providers.rs](crates/dbt-skills/src/providers.rs)

</details>



## Purpose and Scope
This page provides a high-level overview of how dbt Fusion (the Rust rewrite of dbt-core) transforms raw project files on disk into a validated, fully resolved node graph and execution manifest. This phase bridges static files—such as `dbt_project.yml`, `profiles.yml`, SQL models, CSV seeds, snapshot definitions, and YAML schema properties—into structured Rust types ready for compilation and scheduling. 

For deep technical details on each phase of this pipeline, refer to the following child pages:
- [Loader and Package Dependencies](#3.1)
- [Resource Resolvers](#3.2)
- [Semantic Layer: Metrics, Semantic Models, Exposures](#3.3)
- [Schemas and Manifest Artifacts](#3.4)

```mermaid
graph TD
    sub5 ["Natural Language Space"]
    sub5 -->| "Project Files & Configs" | sub6["Code Entity Space"]

    sub6 --> A["dbt-loader (crates/dbt-loader/src/loader.rs)"]
    A -->| "DbtState & Packages" | B["dbt-parser (crates/dbt-parser/src/resolver.rs)"]
    B -->| "Resource Resolvers" | C["dbt-schemas (crates/dbt-schemas/src/state.rs)"]
    C -->| "Resolved Node Graph" | D["Manifest Artifacts"]

    classDef default font-family:monospace;
```
*Sources: `crates/dbt-loader/src/loader.rs:1-181` [crates/dbt-loader/src/loader.rs](), `crates/dbt-parser/src/resolver.rs:88-116` [crates/dbt-parser/src/resolver.rs](), `crates/dbt-schemas/src/state.rs:43-57` [crates/dbt-schemas/src/state.rs]()*

---

## 3.1 Loader and Package Dependencies
The loading phase initiates the lifecycle by discovering project boundaries, validating profile configurations, resolving package dependencies, and constructing the initial runtime state. 

Managed by `dbt-loader`, this phase parses `dbt_project.yml` using `load_project_yml` [crates/dbt-loader/src/loader.rs:63-63]() and loads database profiles via `load_profiles` [crates/dbt-loader/src/loader.rs:67-67](). It processes resource path declarations specified by [`ResourcePathKind`](`crates/dbt-schemas/src/state.rs:43-57`)—such as model paths, macro paths, and seed paths—and interfaces with package management mechanisms (Hub, tarballs, and private package resolvers) to install dependencies into designated install paths.

For full implementation details, see [Loader and Package Dependencies](#3.1).

*Sources: `crates/dbt-loader/src/loader.rs:1-181` [crates/dbt-loader/src/loader.rs](), `crates/dbt-schemas/src/state.rs:43-57` [crates/dbt-schemas/src/state.rs]() *

---

## 3.2 Resource Resolvers
Once loading establishes the workspace context, the resolution phase takes over. Orchestrated by `resolve` in `crates/dbt-parser/src/resolver.rs` [crates/dbt-parser/src/resolver.rs:102-116](), this subsystem iterates over all project source assets and executes dedicated resolver routines for each resource type.

The resolver pipeline processes macros, models, data tests, snapshots, seeds, sources, analyses, functions, and selectors. It handles Jinja rendering contexts, infers primary keys, and builds generic data test entries using structures like [`DataTests`](`crates/dbt-schemas/src/schemas/data_tests.rs:11-15`) and [`TestUnrenderedConfigs`](`crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs:75-80`).

```mermaid
graph TD
    sub7 ["Natural Language Space"]
    sub7 -->| "Source Asset Types" | sub8["Code Entity Space"]

    sub8 --> R["resolve() (crates/dbt-parser/src/resolver.rs)"]
    R --> M["resolve_models()"]
    R --> T["resolve_data_tests()"]
    R --> S["resolve_seeds()"]
    R --> SNAP["resolve_snapshots()"]
    R --> SRC["resolve_sources()"]
    R --> MAC["resolve_macros()"]

    classDef default font-family:monospace;
```
*Sources: `crates/dbt-parser/src/resolver.rs:59-83` [crates/dbt-parser/src/resolver.rs](), `crates/dbt-schemas/src/schemas/data_tests.rs:11-15` [crates/dbt-schemas/src/schemas/data_tests.rs](), `crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs:75-80` [crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs]()*

For full implementation details, see [Resource Resolvers](#3.2).

---

## 3.3 Semantic Layer: Metrics, Semantic Models, Exposures
In addition to traditional SQL and seed assets, dbt Fusion resolves higher-order semantic constructs. These include metrics, semantic models, saved queries, and downstream exposures defined across project YAML files.

The parser extracts these definitions into semantic manifests and coordinates with metricflow asset representations, ensuring that semantic queries and metrics validate correctly against the resolved node graph before compilation begins.

For full implementation details, see [Semantic Layer: Metrics, Semantic Models, Exposures](#3.3).

*Sources: `crates/dbt-parser/src/resolver.rs:67-73` [crates/dbt-parser/src/resolver.rs](), `crates/dbt-schemas/src/schemas/project/dbt_project.rs:162-183` [crates/dbt-schemas/src/schemas/project/dbt_project.rs]()*

---

## 3.4 Schemas and Manifest Artifacts
The final output of the loading, parsing, and resolution pipeline is a unified manifest artifact along with internal node representations. Defined in `dbt-schemas`, these structures enforce strict type safety for resource configurations, column properties, and manifest versions (such as v10 through v12).

This sub-topic encompasses node and config schemas implementing traits like `InternalDbtNode`, state comparison objects, and catalog schemas necessary for downstream scheduling and execution.

For full implementation details, see [Schemas and Manifest Artifacts](#3.4).

*Sources: `crates/dbt-schemas/src/state.rs:1-40` [crates/dbt-schemas/src/state.rs](), `crates/dbt-schemas/src/schemas/project/dbt_project.rs:128-188` [crates/dbt-schemas/src/schemas/project/dbt_project.rs]()*

---

# Page: Loader and Package Dependencies

# Loader and Package Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/lib.rs](crates/dbt-adapter/src/lib.rs)
- [crates/dbt-deps/Cargo.toml](crates/dbt-deps/Cargo.toml)
- [crates/dbt-deps/src/context.rs](crates/dbt-deps/src/context.rs)
- [crates/dbt-deps/src/git_client/github.rs](crates/dbt-deps/src/git_client/github.rs)
- [crates/dbt-deps/src/git_client/mod.rs](crates/dbt-deps/src/git_client/mod.rs)
- [crates/dbt-deps/src/hub_client.rs](crates/dbt-deps/src/hub_client.rs)
- [crates/dbt-deps/src/mod.rs](crates/dbt-deps/src/mod.rs)
- [crates/dbt-deps/src/package_installer.rs](crates/dbt-deps/src/package_installer.rs)
- [crates/dbt-deps/src/package_listing.rs](crates/dbt-deps/src/package_listing.rs)
- [crates/dbt-deps/src/package_resolver.rs](crates/dbt-deps/src/package_resolver.rs)
- [crates/dbt-deps/src/private_package.rs](crates/dbt-deps/src/private_package.rs)
- [crates/dbt-deps/src/steps/compute_package_lock.rs](crates/dbt-deps/src/steps/compute_package_lock.rs)
- [crates/dbt-deps/src/steps/install_packages.rs](crates/dbt-deps/src/steps/install_packages.rs)
- [crates/dbt-deps/src/steps/load_package_lock.rs](crates/dbt-deps/src/steps/load_package_lock.rs)
- [crates/dbt-deps/src/tarball_client.rs](crates/dbt-deps/src/tarball_client.rs)
- [crates/dbt-deps/src/types.rs](crates/dbt-deps/src/types.rs)
- [crates/dbt-deps/src/utils.rs](crates/dbt-deps/src/utils.rs)
- [crates/dbt-jinja-utils/src/serde.rs](crates/dbt-jinja-utils/src/serde.rs)
- [crates/dbt-loader/src/args.rs](crates/dbt-loader/src/args.rs)
- [crates/dbt-loader/src/clean.rs](crates/dbt-loader/src/clean.rs)
- [crates/dbt-loader/src/dbt_project_yml_loader.rs](crates/dbt-loader/src/dbt_project_yml_loader.rs)
- [crates/dbt-loader/src/deps.rs](crates/dbt-loader/src/deps.rs)
- [crates/dbt-loader/src/load_profiles.rs](crates/dbt-loader/src/load_profiles.rs)
- [crates/dbt-loader/src/loader.rs](crates/dbt-loader/src/loader.rs)
- [crates/dbt-loader/src/utils.rs](crates/dbt-loader/src/utils.rs)
- [crates/dbt-main/src/vars.rs](crates/dbt-main/src/vars.rs)
- [crates/dbt-parser/src/resolve/resolve_properties.rs](crates/dbt-parser/src/resolve/resolve_properties.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs](crates/dbt-parser/src/resolve/resolve_tests/persist_generic_data_tests.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/utils.rs](crates/dbt-parser/src/resolve/resolve_tests/utils.rs)
- [crates/dbt-parser/src/resolver.rs](crates/dbt-parser/src/resolver.rs)
- [crates/dbt-schemas/src/dbt_utils.rs](crates/dbt-schemas/src/dbt_utils.rs)
- [crates/dbt-schemas/src/schemas/data_tests.rs](crates/dbt-schemas/src/schemas/data_tests.rs)
- [crates/dbt-schemas/src/schemas/packages.rs](crates/dbt-schemas/src/schemas/packages.rs)
- [crates/dbt-schemas/src/schemas/project/dbt_project.rs](crates/dbt-schemas/src/schemas/project/dbt_project.rs)
- [crates/dbt-schemas/src/schemas/properties/properties.rs](crates/dbt-schemas/src/schemas/properties/properties.rs)
- [crates/dbt-schemas/src/schemas/properties/seed_properties.rs](crates/dbt-schemas/src/schemas/properties/seed_properties.rs)
- [crates/dbt-schemas/src/schemas/properties/snapshot_properties.rs](crates/dbt-schemas/src/schemas/properties/snapshot_properties.rs)
- [crates/dbt-schemas/src/schemas/properties/source_properties.rs](crates/dbt-schemas/src/schemas/properties/source_properties.rs)
- [crates/dbt-schemas/src/schemas/relations/mod.rs](crates/dbt-schemas/src/schemas/relations/mod.rs)
- [crates/dbt-schemas/src/state.rs](crates/dbt-schemas/src/state.rs)
- [crates/dbt-skills/src/lib.rs](crates/dbt-skills/src/lib.rs)
- [crates/dbt-skills/src/providers.rs](crates/dbt-skills/src/providers.rs)

</details>



## Purpose and Scope
This page details the implementation of project loading, configuration parsing, profiles initialization, and dependency resolution in the dbt Rust rewrite (`dbt-core v2` / `dbt Fusion`). It covers the `dbt-loader` crate (`load()` and `clean` operations), `dbt_project.yml` parsing, profiles loading via `dbt-profile`, and package management via the `dbt-deps` crate (covering hub, Git, tarball, and private package installation alongside lockfile generation).

Sources: `crates/dbt-loader/src/loader.rs:1-181]`, `crates/dbt-deps/src/mod.rs:1-65]()`

---

## 1. Project Loader Architecture and `load()` / `clean()` Workflow

The loader subsystem bridges disk-based project assets and memory state. The primary entrypoint is managed by `dbt-loader`, which coordinates project scanning, manifest validation, profile resolution, and upstream dependency acquisition before parsing begins.

### The `load()` Lifecycle
The `load()` function in `dbt-loader` coordinates the initial bootstrapping phase of a dbt invocation:
1. **Directory Discovery and Validation**: Locates the project root using `IoArgs` and validates the presence of `dbt_project.yml` [crates/dbt-loader/src/loader.rs:50-68]().
2. **Profile Loading**: Resolves credentials and targets from `profiles.yml` via `load_profiles` [crates/dbt-loader/src/load_profiles.rs:31-35]().
3. **Dependency Fetching**: Invokes `get_or_install_packages` from `dbt-deps` to fetch and lock remote or local packages into `packages-install-path` [crates/dbt-deps/src/mod.rs:46-65]().
4. **File Discovery**: Traverses project paths (`model-paths`, `macro-paths`, `seed-paths`, etc.) while respecting `.dbtignore` rules and collecting file modification timestamps using `collect_file_info` [crates/dbt-loader/src/utils.rs:27-99]().

### Clean Workflow
The `clean` command purges build and target artifacts as well as downloaded package directories. It reads `clean-targets` from `dbt_project.yml` (defaulting to `target/` and `dbt_packages/`) and removes them from disk using standard filesystem operations.

```mermaid
graph TD
    Start["CLI Load Command"] --> LoadFiles["dbt_loader::load()"]
    LoadFiles --> LoadProj["load_project_yml()"]
    LoadProj --> LoadProf["load_profiles()"]
    LoadProf --> GetDeps["dbt_deps::get_or_install_packages()"]
    GetDeps --> ScanFiles["collect_file_info()"]
    ScanFiles --> InitEnv["initialize_load_jinja_environment()"]
    InitEnv --> End["ResolverState Ready"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style End fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Loader Execution Flow showing `load()` orchestration across `dbt-loader` and `dbt-deps` components.*

Sources: `crates/dbt-loader/src/loader.rs:1-181]`, `crates/dbt-loader/src/utils.rs:27-99]`, `crates/dbt-deps/src/mod.rs:46-65]()`

---

## 2. Configuration Loading: `dbt_project.yml` and Profiles

### `dbt_project.yml` Parsing
Projects are defined by `dbt_project.yml`, which deserializes into `DbtProject` or a stripped `DbtProjectSimplified` struct for early-stage evaluation [crates/dbt-schemas/src/schemas/project/dbt_project.rs:86-188]().
* **Resource Paths**: Configuration keys such as `model-paths`, `macro-paths`, `seed-paths`, `test-paths`, and `analysis-paths` dictate where the loader scans for assets.
* **Deprecated Path Checks**: The simplified parser explicitly intercepts legacy keys like `source-paths`, `log-path`, and `target-path` via `Verbatim` fields to emit errors if detected [crates/dbt-schemas/src/schemas/project/dbt_project.rs:96-102]().
* **Project Flags**: Warn-error options and feature flags are extracted from the project root and reloaded into the tracing subsystem via `resolve_and_reload_weo_from_project` [crates/dbt-loader/src/loader.rs:148-181]().

### Profiles Loading (`load_profiles`)
Profiles are loaded via `load_profiles()`, which interfaces with the `dbt-profile` crate [crates/dbt-loader/src/load_profiles.rs:31-35]().
1. **Path Resolution**: Locates `profiles.yml` searching `--profiles-dir` (exclusive), then the current working directory, and finally `~/.dbt/` [crates/dbt-loader/src/load_profiles.rs:37-40]().
2. **Environment & Jinja Rendering**: Instantiates a `ProfileEnvironment` and registers base Jinja functions (`tojson`, `fromjson`) to resolve variables inside the profile before deserializing credentials [crates/dbt-loader/src/load_profiles.rs:71-76]().
3. **Adapter Gating**: Deserializes target blocks into a typed `DbConfig` and runs `enforce_adapter_gating` against `experimental_adapters_allowed()` to ensure experimental database drivers cannot be used in production without explicit environment overrides [crates/dbt-loader/src/load_profiles.rs:94-104]().
4. **Thread Configuration**: Resolves concurrency settings through `resolve_and_set_threads`, propagating thread counts across all declared adapter connections [crates/dbt-loader/src/loader.rs:103-137]().

Sources: `crates/dbt-loader/src/loader.rs:103-181]`, `crates/dbt-loader/src/load_profiles.rs:31-104]`, `crates/dbt-schemas/src/schemas/project/dbt_project.rs:86-188]()`

---

## 3. Dependency Management and `dbt-deps`

Dependency resolution and package installation are handled by the `dbt-deps` crate, invoked via `get_or_install_packages()` [crates/dbt-deps/src/mod.rs:46-65]().

### Dependency Acquisition Pipeline
When `dbt deps` executes, the subsystem follows a strict resolution sequence:
1. **Lockfile Check**: Attempts to load and validate an existing `package-lock.yml` unless `--upgrade` or `--lock` flags bypass cached locks [crates/dbt-deps/src/mod.rs:124-139]().
2. **Package Specification Parsing**: Reads `packages.yml` or `dependencies.yml` via `load_dbt_packages()` [crates/dbt-deps/src/mod.rs:119]().
3. **Resolution & Hashing**: Computes package locks (`compute_package_lock`), resolving dependencies from the dbt Hub, Git repositories, tarball URLs, or local filesystem directories [crates/dbt-deps/src/mod.rs:153]().
4. **Concurrent Installation**: Instantiates a `PackageListing` and downloads/extracts packages into `packages_install_path` using bounded concurrency via `install_packages_concurrent()` [crates/dbt-deps/src/steps/install_packages.rs:97-145]().

```mermaid
graph TD
    EntryPoint["get_or_install_packages()"] --> CheckTimeMachine{{"Time Machine Replay?"}}
    CheckTimeMachine -->|Yes| LoadLockOnly["load_dbt_packages_lock_without_validation()"]
    CheckTimeMachine -->|No| LoadPackagesFile["load_dbt_packages()"]
    
    LoadPackagesFile --> TryCache{{"Cache valid & !upgrade?"}}
    TryCache -->|Yes| UseCache["Load cached package-lock.yml"]
    TryCache -->|No| ComputeLock["compute_package_lock()"]
    
    ComputeLock --> WriteLock["Write package-lock.yml"]
    WriteLock --> Hydrate["PackageListing::hydrate_dbt_packages_lock()"]
    Hydrate --> InstallConcurrent["install_packages_concurrent()"]
    
    InstallConcurrent --> Hub["Hub Client"]
    InstallConcurrent --> Git["Git Client"]
    InstallConcurrent --> Tarball["Tarball Client"]
    InstallConcurrent --> Private["PrivatePackageResolver"]

    style EntryPoint fill:none,stroke:#000,stroke-width:2px
    style UseCache fill:none,stroke:#000,stroke-width:2px
    style WriteLock fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Dependency resolution and package installation pipeline mapping `dbt-deps` module functions.*

### Private Packages and Secret Scrubbing
`dbt-deps` supports private package resolvers (`PrivatePackageResolver`) and scrubs sensitive environment variables or tokens from package URLs before persisting them to `package-lock.yml` [crates/dbt-deps/src/steps/install_packages.rs:14-46](). Additionally, filesystem operations are protected against concurrent process races using inter-process file leases (`lease::acquire_lease`) [crates/dbt-deps/src/mod.rs:75]().

Sources: `crates/dbt-deps/src/mod.rs:46-176]`, `crates/dbt-deps/src/steps/install_packages.rs:14-145]()`

---

# Page: Resource Resolvers

# Resource Resolvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/io_utils.rs](crates/dbt-common/src/io_utils.rs)
- [crates/dbt-parser/src/args.rs](crates/dbt-parser/src/args.rs)
- [crates/dbt-parser/src/renderer.rs](crates/dbt-parser/src/renderer.rs)
- [crates/dbt-parser/src/renderer_test.rs](crates/dbt-parser/src/renderer_test.rs)
- [crates/dbt-parser/src/resolve/resolve_analyses.rs](crates/dbt-parser/src/resolve/resolve_analyses.rs)
- [crates/dbt-parser/src/resolve/resolve_functions.rs](crates/dbt-parser/src/resolve/resolve_functions.rs)
- [crates/dbt-parser/src/resolve/resolve_macros.rs](crates/dbt-parser/src/resolve/resolve_macros.rs)
- [crates/dbt-parser/src/resolve/resolve_models.rs](crates/dbt-parser/src/resolve/resolve_models.rs)
- [crates/dbt-parser/src/resolve/resolve_operations.rs](crates/dbt-parser/src/resolve/resolve_operations.rs)
- [crates/dbt-parser/src/resolve/resolve_seeds.rs](crates/dbt-parser/src/resolve/resolve_seeds.rs)
- [crates/dbt-parser/src/resolve/resolve_snapshots.rs](crates/dbt-parser/src/resolve/resolve_snapshots.rs)
- [crates/dbt-parser/src/resolve/resolve_sources.rs](crates/dbt-parser/src/resolve/resolve_sources.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/resolve_data_tests.rs](crates/dbt-parser/src/resolve/resolve_tests/resolve_data_tests.rs)
- [crates/dbt-parser/src/resolve/resolve_utils.rs](crates/dbt-parser/src/resolve/resolve_utils.rs)
- [crates/dbt-parser/src/utils.rs](crates/dbt-parser/src/utils.rs)
- [crates/dbt-schemas/src/schemas/macros.rs](crates/dbt-schemas/src/schemas/macros.rs)

</details>



### Purpose and Scope

The resource resolvers component (`crates/dbt-parser/src/resolve/`) is responsible for transforming raw disk assets (SQL/Python files, CSV/Parquet data, and YAML properties files) into fully resolved, typed Dbt internal nodes (`DbtModel`, `DbtSeed`, `DbtSnapshot`, `DbtSource`, `DbtAnalysis`, `DbtFunction`, `DbtMacro`) within the dbt-fusion workspace. It handles Jinja rendering, configuration inheritance, static analysis, unique ID generation, and dependency tracking.

Sources: `[crates/dbt-parser/src/resolve/resolve_models.rs:1-26]()`, `[crates/dbt-parser/src/renderer.rs:1-54]()`

---

### 1. The Rendering Engine and Context

The core rendering engine drives the transformation of unrendered SQL and Python files into executable or compiled representations. It is anchored by `RenderCtx` and `RenderCtxInner`, which encapsulate command-line arguments, project configuration resolvers, database/schema targets, and base Jinja contexts.

```mermaid
graph TD
    subcode["Code Entity Space"]
    RC[RenderCtx] --> RCI[RenderCtxInner]
    RCI --> CR[ProjectConfigResolver]
    RCI --> JE[JinjaEnv]
    RFS[render_unresolved_sql_files] --> RC
    RFS --> SFR[SqlFileRenderResult]
    SFR --> DC[ResolvedConfig]
```
*Figure 1: Renderer Data Structures and Control Flow*

Sources: `[crates/dbt-parser/src/renderer.rs:55-103]()`, `[crates/dbt-parser/src/renderer.rs:104-136]()`

The `SqlFileRenderResult` struct returned by `render_unresolved_sql_files` tracks configuration blocks, raw and rendered code, macro dependencies, and schema patch paths:

```rust
pub struct SqlFileRenderResult<T: ResolvableConfig<T>, S> {
    pub asset: DbtAsset,
    pub status: ModelStatus,
    pub render_error_deferred: bool,
    pub sql_file_info: SqlFileInfo<T>,
    pub config: T::Resolved,
    pub raw_code: String,
    pub rendered_sql: String,
    pub macro_spans: MacroSpans,
    pub properties: Option<S>,
    pub patch_path: Option<PathBuf>,
    pub macro_dependencies: Vec<String>,
}
```
Sources: `[crates/dbt-parser/src/renderer.rs:56-82]()`

---

### 2. Model, Seed, and Analysis Resolvers

#### Model Resolution (`resolve_models`)
The `resolve_models` pipeline processes model assets, extracting unrendered configuration maps, executing static analysis on Python and SQL models, enforcing node adapter constraints, and building `DbtModel` structures. It parses `ref()` and `source()` constraints from YAML definitions using helper functions like `parse_ref_from_constraint` and `parse_source_from_constraint`.

Sources: `[crates/dbt-parser/src/resolve/resolve_models.rs:107-158]()`, `[crates/dbt-parser/src/resolve/resolve_models.rs:1-26]()`

#### Seed Resolution (`resolve_seeds`)
`resolve_seeds` iterates through CSV, Parquet, and JSON seed files in `seed_paths`. It validates file extensions, enforces delimiter rules, resolves project configurations using `ProjectConfigResolver`, and detects duplicate seed names across subdirectories.

Sources: `[crates/dbt-parser/src/resolve/resolve_seeds.rs:47-145]()`, `[crates/dbt-parser/src/resolve/resolve_seeds.rs:146-166]()`

#### Analysis Resolution (`resolve_analyses`)
`resolve_analyses` resolves compiled queries that are not materialized into tables or views. It builds a `RenderCtx` configured with `defer_render_errors_to_compile: true` and invokes `render_unresolved_sql_files` to generate `DbtAnalysis` nodes.

Sources: `[crates/dbt-parser/src/resolve/resolve_analyses.rs:43-119]()`, `[crates/dbt-parser/src/resolve/resolve_analyses.rs:120-178]()`

---

### 3. Snapshot, Source, and Test Resolvers

#### Snapshot Resolution (`resolve_snapshots`)
`resolve_snapshots` supports both SQL-defined snapshots and macro-based snapshots (`snapshot.*`). It creates output snapshot directories, synthesizes macro calls into `.sql` files when necessary, calculates checksums, and tracks disabled snapshot configurations.

Sources: `[crates/dbt-parser/src/resolve/resolve_snapshots.rs:66-133]()`, `[crates/dbt-parser/src/resolve/resolve_snapshots.rs:134-160]()`

#### Source Resolution (`resolve_sources`)
`resolve_sources` merges hierarchical freshness and configuration rules for database sources. It uses `merge_raw_time_threshold` to combine count and period thresholds across project, root, and table levels, ensuring unrendered configuration parity with dbt-core.

Sources: `[crates/dbt-parser/src/resolve/resolve_sources.rs:44-98]()`, `[crates/dbt-parser/src/resolve/resolve_sources.rs:99-147]()`

#### Data Test Resolution (`resolve_data_tests`)
Generic data tests are resolved via helper modules that synthesize test nodes and compute unique IDs using MD5 hashes of test metadata and FQN components (`compute_generic_test_unique_id`, `build_test_metadata_repr`).

Sources: `[crates/dbt-parser/src/resolve/resolve_tests/resolve_data_tests.rs:88-117]()`, `[crates/dbt-parser/src/resolve/resolve_tests/resolve_data_tests.rs:119-151]()`

---

### 4. Macro, Function, and Operation Resolvers

#### Macro Resolution (`resolve_macros`)
`resolve_macros` parses `.sql` and `.jinja` macro files, extracting macro definitions, test macros, materializations, and documentation blocks (`DbtDocsMacro`). It identifies block boundaries and registers them into a macro map keyed by unique IDs like `macro.<package>.<name>` or `doc.<package>.<name>`.

Sources: `[crates/dbt-parser/src/resolve/resolve_macros.rs:34-50]()`, `[crates/dbt-parser/src/resolve/resolve_macros.rs:107-138]()`

#### Function Resolution (`resolve_functions`)
`resolve_functions` parses user-defined database functions (JavaScript or Python languages) and handles overload-only SQL files via `CapturedOverload`, merging ref/source dependencies back into parent function nodes.

Sources: `[crates/dbt-parser/src/resolve/resolve_functions.rs:55-66]()`, `[crates/dbt-parser/src/resolve/resolve_functions.rs:68-129]()`

#### Project Config Trees (`utils.rs`)
`RawProjectConfig` manages hierarchical configuration trees parsed from `dbt_project.yml`. `merge_raw_config_mappings` and `recur_raw_project_config` handle `+`-prefixed configuration merging and adapter-specific alias canonicalization per folder level.

Sources: `[crates/dbt-parser/src/utils.rs:33-64]()`, `[crates/dbt-parser/src/utils.rs:81-128]()`

---

### 5. System Architecture to Code Entity Mapping

```mermaid
graph TD
    subcode["Code Entity Space"]
    RM[resolve_models.rs] --> RFS[renderer.rs:render_unresolved_sql_files]
    RS[resolve_seeds.rs] --> RPC[utils.rs:RawProjectConfig]
    RSS[resolve_snapshots.rs] --> ST[DbtSnapshot]
    RSRC[resolve_sources.rs] --> FTC[merge_raw_time_threshold]
    RFN[resolve_functions.rs] --> DFN[DbtFunction]
    RMAC[resolve_macros.rs] --> DMAC[DbtMacro]
```
*Figure 2: Resource Resolver Modules and Associated Code Entities*

Sources: `[crates/dbt-parser/src/resolve/resolve_models.rs:1-26]`, `[crates/dbt-parser/src/renderer.rs:1-54]`, `[crates/dbt-parser/src/resolve/resolve_seeds.rs:1-45]`, `[crates/dbt-parser/src/resolve/resolve_snapshots.rs:1-64]`, `[crates/dbt-parser/src/resolve/resolve_sources.rs:1-43]`, `[crates/dbt-parser/src/resolve/resolve_functions.rs:1-54]`, `[crates/dbt-parser/src/resolve/resolve_macros.rs:1-32]`, `[crates/dbt-parser/src/utils.rs:1-32]()`

---

# Page: Semantic Layer: Metrics, Semantic Models, Exposures

# Semantic Layer: Metrics, Semantic Models, Exposures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/load_store.rs](crates/dbt-adapter/src/load_store.rs)
- [crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs](crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs)
- [crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs](crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs)
- [crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs](crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs)
- [crates/dbt-jinja-utils/src/phases/run/mod.rs](crates/dbt-jinja-utils/src/phases/run/mod.rs)
- [crates/dbt-jinja-utils/src/phases/run/run_node_context.rs](crates/dbt-jinja-utils/src/phases/run/run_node_context.rs)
- [crates/dbt-parser/src/resolve/mod.rs](crates/dbt-parser/src/resolve/mod.rs)
- [crates/dbt-parser/src/resolve/resolve_exposures.rs](crates/dbt-parser/src/resolve/resolve_exposures.rs)
- [crates/dbt-parser/src/resolve/resolve_metrics.rs](crates/dbt-parser/src/resolve/resolve_metrics.rs)
- [crates/dbt-parser/src/resolve/resolve_saved_queries.rs](crates/dbt-parser/src/resolve/resolve_saved_queries.rs)
- [crates/dbt-parser/src/resolve/resolve_semantic_models.rs](crates/dbt-parser/src/resolve/resolve_semantic_models.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/resolve_unit_tests.rs](crates/dbt-parser/src/resolve/resolve_tests/resolve_unit_tests.rs)
- [crates/dbt-parser/src/resolve/validate_metrics.rs](crates/dbt-parser/src/resolve/validate_metrics.rs)
- [crates/dbt-schemas/src/schemas/manifest/metric.rs](crates/dbt-schemas/src/schemas/manifest/metric.rs)
- [crates/dbt-schemas/src/schemas/manifest/semantic_model.rs](crates/dbt-schemas/src/schemas/manifest/semantic_model.rs)
- [crates/dbt-schemas/src/schemas/manifest/v10.rs](crates/dbt-schemas/src/schemas/manifest/v10.rs)
- [crates/dbt-schemas/src/schemas/manifest/v11.rs](crates/dbt-schemas/src/schemas/manifest/v11.rs)
- [crates/dbt-schemas/src/schemas/manifest/v12.rs](crates/dbt-schemas/src/schemas/manifest/v12.rs)
- [crates/dbt-schemas/src/schemas/properties/metrics_properties.rs](crates/dbt-schemas/src/schemas/properties/metrics_properties.rs)
- [crates/dbt-schemas/src/schemas/semantic_layer/semantic_manifest.rs](crates/dbt-schemas/src/schemas/semantic_layer/semantic_manifest.rs)

</details>



This page details the implementation and data flow associated with the Semantic Layer in dbt Fusion (dbt-core Rust rewrite). The Semantic Layer includes resolution and representation of Metrics, Semantic Models, and Exposures, along with saved queries and the semantic manifest used for metricflow assets.

The focus here is on the resolution process of these semantic entities, how they are represented internally in the codebase, and the construction of semantic manifests which aggregate these artifacts.

---

## 1. Overview and Purpose

The Semantic Layer in dbt is responsible for providing higher-level abstractions over the data models, encapsulating business logic with **metrics**, **semantic models**, and **exposures**.

- **Metrics** are reusable business calculations with metadata describing aggregation and filters.
- **Semantic Models** annotate data models with semantic metadata that describe entities, measures, and their relations.
- **Exposures** represent the ways in which data is consumed downstream (e.g., dashboards, reports).

This layer resolves these objects from project files and combines them with configuration overlays, package dependencies, and the current project state to produce final hydrated objects. It also builds a **Semantic Manifest** which serves as a consumable artifact by metricflow and other downstream consumers.

---

## 2. Resolution Workflow and Data Flow

### 2.1. Resolution Entrypoints

The main resolution functions for each semantic artifact are found in the `crates/dbt-parser/src/resolve` directory:

- `resolve_metrics` — resolves `DbtMetric` objects from project configs and YAML declarations.
- `resolve_semantic_models` — resolves `DbtSemanticModel` with enriched semantic metadata.
- `resolve_exposures` — resolves `DbtExposure` objects representing data consumers.
- `resolve_saved_queries` (mentioned but not shown) — resolves saved query nodes.

These async functions return a pair of collections `(enabled, disabled)` mapping names to semantics objects, with disabled ones filtered out logically during use.

### 2.2. Resolution Process Steps

For each semantic resource type (metric, semantic model, exposure):

1. **Loading Configurations:**  
   Raw project YAML configurations are extracted selectively for the resource type.

2. **Property Extraction:**  
   Properties from individual resource YAML files are read and stored as `MinimalPropertiesEntry` structures.

3. **Jinja Context Setup:**  
   A Jinja environment (`JinjaEnv`) is prepared along with a resolved base context of builtins and helper functions (`ref()`, `source()`, `metric()`, etc.).  
   This uses functions like `build_resolve_model_context` to supply a scope-aware evaluation environment for the resource resolution. This scopes references and enables syntactic support for macros and hooks.

4. **Iterative Resource Parsing:**  
   Each resource's schema value (from YAML) is deserialized into a strongly typed struct (e.g., `MetricsProperties`, `ExposureProperties`) via `into_typed_with_jinja`.

5. **Combining with Config Overlays:**  
   Mixed-in configurations come from the root package, dependencies, and overlays resolved by `ProjectConfigResolver`. They are combined with resource properties to yield the final config.

6. **Building the Resource Object:**  
   Finally, resources are built into internal nodes (`DbtMetric`, `DbtSemanticModel`, `DbtExposure`) annotated with base and common attributes such as unique IDs, package info, and resolved configuration.

7. **Validation and Error Handling:**  
   Validation functions (e.g., `validate_metric`) check the correctness and prevent common logical errors, emitting warnings or errors as needed.

---

### 2.3. Data Pipelines for Semantic Artifacts

```mermaid
flowchart TD
    subgraph Semantic Layer Resolution
        direction TB
        A[YAML Files for Metrics, Semantic Models, Exposures] --> B[Load Minimal Properties Entry (MinimalPropertiesEntry)]
        B --> C[Jinja Environment & Base Context (build_resolve_model_context etc.)]
        C --> D[Typed Properties Deserialization (into_typed_with_jinja)]
        D --> E[Configuration Resolution & Overlay (ProjectConfigResolver)]
        E --> F[Typed Semantic Nodes (DbtMetric, DbtSemanticModel, DbtExposure)]
        F --> G[Validation & Error Logging (validate_metric etc.)]
        G --> H[Return enabled/disabled resource maps]
    end
    H --> I[Semantic Manifest Construction (SemanticManifest)]
    I --> J[Metricflow ASSETS & downstream consumption]
```
*Semantic Layer resolution produces hydrated semantic nodes ready for manifest construction and metricflow consumption.*

Sources:  
- `crates/dbt-parser/src/resolve/resolve_metrics.rs:43-114`  
- `crates/dbt-parser/src/resolve/resolve_semantic_models.rs:58-162`  
- `crates/dbt-parser/src/resolve/resolve_exposures.rs:40-173`  
- `crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs:59-177`  

---

## 3. Key Concepts and Code Entities

### 3.1. Semantic Nodes and Internal Representation

Internally, these semantic schemas are strongly typed Rust structs, mostly under `dbt_schemas` crate:

| Semantic Layer Node  | Struct Name           | Location                              | Description                               |
|---------------------|-----------------------|-------------------------------------|-------------------------------------------|
| Metric              | `DbtMetric`           | `dbt-schemas/src/schemas/manifest/metric.rs` | Metric definition with aggregation, filter, entity info. |
| Semantic Model      | `DbtSemanticModel`    | `dbt-schemas/src/schemas/manifest/semantic_model.rs` | Model enriched with semantic annotations like measures and entities. |
| Exposure            | `DbtExposure`         | `dbt-schemas/src/schemas/nodes/dbt_exposure.rs` (or similar) | Data consumption metadata, including depends_on clause. |
| Semantic Manifest   | `SemanticManifest`    | `dbt-schemas/src/schemas/semantic_layer/semantic_manifest.rs` | Aggregates semantic models, metrics, saved queries, and configuration into one. |

These nodes include common metadata such as:
- `__common_attr__`: holds name, package name, path, unique ID.
- `__base_attr__`: node base attributes like database and schema.
- The semantic resource-specific configs with typed fields.

### 3.2. Build Functions and Contexts

- `build_resolve_model_context` (in `dbt-jinja-utils::phases::parse::resolve_model_context`):  
  Builds a Jinja context scoped for resource resolution with well-known functions: `ref()`, `source()`, `function()`, `metric()`. These functions provide lookup and resolution capabilities exposed inside Jinja macros during resource resolution.  
  This method prepares the context for evaluating model and semantic resource properties with intricate package-scoped quoting, adapter types, and runtime config support.  
  Key signatures:

  ```rust
  pub fn build_resolve_model_context<T: ResolvableConfig<T> + Serialize + 'static>(
      config: &T,
      root_overlay_forces_enabled: bool,
      adapter_type: AdapterType,
      database: &str,
      schema: &str,
      model_name: &str,
      fqn: Vec<String>,
      package_name: &str,
      root_project_name: &str,
      package_quoting: DbtQuoting,
      runtime_config: Arc<DbtRuntimeConfig>,
      root_runtime_config: Arc<DbtRuntimeConfig>,
      sql_resources: Arc<Mutex<Vec<SqlResource<T>>>>,
      execute_exists: Arc<AtomicBool>,
      display_path: &Path,
      model_path: &Path,
      global_static_analysis: Option<StaticAnalysisKind>,
  ) -> BTreeMap<String, MinijinjaValue>;
  ```

- `resolve_metrics` (in `dbt-parser::resolve::resolve_metrics`):  
  The primary async function resolving metrics, combining properties from models, overlays, and performing validation.

- `resolve_semantic_models` (in `dbt-parser::resolve::resolve_semantic_models`):  
  Resolves semantic model nodes by integrating minimal model properties with semantic metadata.

- `resolve_exposures` (in `dbt-parser::resolve::resolve_exposures`):  
  Processes exposure YAML with dependencies and configurations, validates names, and resolves references.

---

## 4. Semantic Manifest and Asset Assembly

After resolution, semantic entities are collected into a `SemanticManifest` struct that composes all semantic models, metrics, saved queries, and project configuration into a single artifact usable by the metricflow execution engine.

- The `SemanticManifest` struct is defined as:

```rust
pub struct SemanticManifest {
    pub semantic_models: Vec<SemanticManifestSemanticModel>,
    pub metrics: Vec<SemanticManifestMetric>,
    pub project_configuration: SemanticManifestProjectConfiguration,
    pub saved_queries: Vec<SemanticManifestSavedQuery>,
}
```

- Conversion from the internal `Nodes` structure (which contains the maps of models, metrics, etc.) is done via `impl From<&Nodes>` for `SemanticManifest`.  
- During this conversion, some filtering is performed (e.g., input measures are omitted in semantic manifest metrics that are otherwise present in manifest metrics for runtime).

---

## 5. Jinja Environment and Resolution Functions

The semantic objects make heavy use of **Jinja templating**, enabling configuration values to be dynamically computed and dependent on references to other models, sources, functions, or even other semantic metrics.

- `metric()`, `ref()`, `source()`, and `function()` are exposed in the Jinja evaluation environment and implemented as Rust objects with special methods to enable name resolution and safe lookups.

- These functions are registered into the builtins map of the `Minijinja` context during resource resolution.

- Base Jinja environments for compile and run phases are configured with these semantics functions and adapter contexts.

---

## 6. Validation and Static Analysis

During resolution, static analysis directives and validation checks are applied:

- Validation functions like `validate_metric` check for logical consistency and well-formedness of metric definitions (e.g., aggregation validity, base measure presence).

- Static analysis kind flags control how strictly the analysis runs and what warnings/errors are emitted.

- Invalid or disabled metrics/exposures/semantic models are separated and recorded to maintain consistent state and error reporting.

---

## 7. Core Classes, Traits and Utilities Summary

| Code Entity                         | Role/Description                                                       | Location Cited                               |
|-----------------------------------|--------------------------------------------------------------------|----------------------------------------------|
| `DbtMetric`, `DbtSemanticModel`, `DbtExposure` | Domain structs with schema for semantic layer nodes                     | `dbt-schemas/src/schemas/manifest/metric.rs`, `semantic_model.rs`, `exposures.rs` |
| `SemanticManifest`                  | Aggregate artifact for semantic models, metrics, saved queries          | `dbt-schemas/src/schemas/semantic_layer/semantic_manifest.rs` |
| `build_resolve_model_context()`    | Builds scoped Jinja context for resolving model and semantic resources   | `dbt-jinja-utils/src/phases/parse/resolve_model_context.rs`      |
| `resolve_metrics()`                 | Main async function to resolve metric nodes                             | `dbt-parser/src/resolve/resolve_metrics.rs`                      |
| `resolve_semantic_models()`         | Resolve semantic model nodes, correlates with underlying models          | `dbt-parser/src/resolve/resolve_semantic_models.rs`              |
| `resolve_exposures()`               | Resolve exposure definitions, binding to datasets and dependencies       | `dbt-parser/src/resolve/resolve_exposures.rs`                    |
| `JinjaEnv`                        | Jinja environment wrapper with custom function registrations            | `dbt-jinja-utils/src/jinja_environment.rs` (implied)             |

---

## 8. Bridging Natural Language Concepts to Code Entities

### Diagram 1: Semantic Layer Concepts to Resolution Code Entities

```mermaid
graph TD
  NL_Metric["Metric (business calculation)"] --> RE_Metric["resolve_metrics()"]
  NL_SemModel["Semantic Model (annotated data model)"] --> RE_SemModel["resolve_semantic_models()"]
  NL_Exposure["Exposure (end-user consumption)"] --> RE_Exposure["resolve_exposures()"]

  RE_Metric --> CI_Metric["DbtMetric struct (dbt-schemas)"]
  RE_SemModel --> CI_SemModel["DbtSemanticModel struct (dbt-schemas)"]
  RE_Exposure --> CI_Exposure["DbtExposure struct (dbt-schemas)"]

  CI_Metric --> SM_Manifest["SemanticManifest.metrics"]
  CI_SemModel --> SM_Manifest["SemanticManifest.semantic_models"]
  CI_Exposure --> SM_Manifest["SemanticManifest.saved_queries + exposures"]

  subgraph SemanticManifest [Semantic Manifest Construction]
    SM_Manifest 
  end
```
*Shows how natural language concepts of Metrics, Semantic Models, and Exposures map to resolution functions and internal structs, which are then assembled into the Semantic Manifest.*

### Diagram 2: Jinja Evaluation Integration in Resolution

```mermaid
graph TD
  JinjaEnv["JinjaEnv"]
  buildCtx["build_resolve_model_context()"]
  Functions["ref(), source(), metric(), function()"]
  YAMLProps["Resource YAML Properties"]
  TypedProps["Typed resource structs (e.g. MetricsProperties)"]
  ConfigResolver["ProjectConfigResolver"]

  YAMLProps -->|Deserialize using| TypedProps
  buildCtx --> JinjaEnv
  Functions --> buildCtx
  TypedProps --> ConfigResolver
  ConfigResolver --> DbNode["DbtMetric, DbtSemanticModel, DbtExposure"]

  JinjaEnv -->|Evaluates property templates| TypedProps
```

*Shows key code entities like `build_resolve_model_context` constructing the Jinja `env` and functions that are used to render resource YAMLs into typed Rust structs, then combined with project configurations to produce final semantic nodes.*

---

## 9. Summary

- The Semantic Layer in dbt-core Rust rewrite consists of metrics, semantic models, exposures, and saved queries as first class concepts.
- Resolution combines YAML properties, project config, package overlays, and runtime state using a scoped Jinja context enriched with domain functions.
- Typed structs represent each semantic resource, enforcing schema and enabling validation at compile time.
- All semantic resources are collected into a `SemanticManifest` for downstream metricflow consumption.
- The system is modular, allowing semantic entities and resolution contexts to extend independently.

---

## 10. References to Source Code

- Model resolution context and core Jinja setup:  
  `crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs:59-177`  
- Metrics resolution main function:  
  `crates/dbt-parser/src/resolve/resolve_metrics.rs:43-114`  
- Semantic models resolution:  
  `crates/dbt-parser/src/resolve/resolve_semantic_models.rs:58-162`  
- Exposures resolution including depends_on and validation:  
  `crates/dbt-parser/src/resolve/resolve_exposures.rs:40-173`  
- Semantic manifest assembly:  
  `crates/dbt-schemas/src/schemas/semantic_layer/semantic_manifest.rs:15-65`  
- Metric struct schema and parameters:  
  `crates/dbt-schemas/src/schemas/manifest/metric.rs:20-206`  
- Jinja environment configuration for compile/run context:  
  `crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs:33-144`  

---

This concludes the detailed technical overview of the semantic layer within dbt-core Rust implementation, covering metrics, semantic models, exposures, their resolution, context setup, and manifest generation.

---

# Page: Schemas and Manifest Artifacts

# 3.4. Schemas and Manifest Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/stats.rs](crates/dbt-common/src/stats.rs)
- [crates/dbt-common/src/status_reporter.rs](crates/dbt-common/src/status_reporter.rs)
- [crates/dbt-main/src/retry.rs](crates/dbt-main/src/retry.rs)
- [crates/dbt-main/src/utils.rs](crates/dbt-main/src/utils.rs)
- [crates/dbt-schemas/src/lib.rs](crates/dbt-schemas/src/lib.rs)
- [crates/dbt-schemas/src/schemas/common.rs](crates/dbt-schemas/src/schemas/common.rs)
- [crates/dbt-schemas/src/schemas/dbt_column.rs](crates/dbt-schemas/src/schemas/dbt_column.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs](crates/dbt-schemas/src/schemas/manifest/manifest.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs](crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs)
- [crates/dbt-schemas/src/schemas/nodes.rs](crates/dbt-schemas/src/schemas/nodes.rs)
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs](crates/dbt-schemas/src/schemas/prev_state/mod.rs)
- [crates/dbt-schemas/src/schemas/project/configs/check_config.rs](crates/dbt-schemas/src/schemas/project/configs/check_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/common.rs](crates/dbt-schemas/src/schemas/project/configs/common.rs)
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/function_config.rs](crates/dbt-schemas/src/schemas/project/configs/function_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs](crates/dbt-schemas/src/schemas/project/configs/model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs](crates/dbt-schemas/src/schemas/project/configs/seed_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs](crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs](crates/dbt-schemas/src/schemas/project/configs/source_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs)
- [crates/dbt-schemas/src/schemas/properties/model_properties.rs](crates/dbt-schemas/src/schemas/properties/model_properties.rs)
- [crates/dbt-schemas/src/schemas/run_results.rs](crates/dbt-schemas/src/schemas/run_results.rs)
- [crates/dbt-schemas/src/schemas/serde.rs](crates/dbt-schemas/src/schemas/serde.rs)
- [crates/dbt-schemas/src/stats.rs](crates/dbt-schemas/src/stats.rs)
- [crates/dbt-tasks-core/src/generate_run_results.rs](crates/dbt-tasks-core/src/generate_run_results.rs)
- [crates/dbt-tasks-core/src/utils.rs](crates/dbt-tasks-core/src/utils.rs)

</details>



This page provides a high-level overview of the `dbt-schemas` crate, which defines the data structures for dbt's internal representation of projects, nodes, and artifacts. These schemas are crucial for parsing dbt projects, managing their state, and generating output artifacts like the manifest and run results.

The `dbt-schemas` crate is located at `crates/dbt-schemas/src/` and contains definitions for various components, including:
- **Nodes**: The core building blocks of a dbt project (models, tests, sources, etc.).
- **Manifest**: A comprehensive representation of the dbt project's graph and configuration.
- **Run Results**: The output of a dbt run, detailing the execution status of each node.
- **Catalogs**: Metadata about the database objects created by dbt.
- **Project Configurations**: Structures for defining configurations within `dbt_project.yml` and `schema.yml` files.

This page serves as a parent page, introducing these concepts and linking to child pages for more in-depth discussions.

## Internal dbt Nodes

dbt represents all resources within a project as "nodes." These nodes are defined by the `InternalDbtNodeWrapper` enum, which encapsulates different types of dbt resources such as models, seeds, tests, sources, and snapshots [crates/dbt-schemas/src/schemas/nodes.rs:138-150](). Each variant of this enum holds a `Box` to a specific node type (e.g., `DbtModel`, `DbtSeed`).

The `InternalDbtNodeWrapper` provides a unified interface through the `as_internal_node` method, which returns a reference to the `InternalDbtNodeAttributes` trait object [crates/dbt-schemas/src/schemas/nodes.rs:169-177](). This trait defines common attributes and behaviors shared across all node types, allowing for generic processing of dbt resources.

### Node Attributes and Configuration

All dbt nodes share common attributes defined in `ManifestCommonAttributes` and `ManifestMaterializableCommonAttributes` [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:88-141](). These include identifiers like `unique_id`, `name`, `package_name`, and `fqn`, as well as paths (`path`, `original_file_path`). Materializable nodes also include database-specific details like `database` and `schema`.

Node-specific configurations are defined in separate structs within `crates/dbt-schemas/src/schemas/project/configs/`. For example, `ProjectModelConfig` [crates/dbt-schemas/src/schemas/project/configs/model_config.rs:64-173]() defines configuration options for models, `ProjectSeedConfig` [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:48-178]() for seeds, and `ProjectSnapshotConfig` [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:52-178]() for snapshots. These configurations can include properties like `materialized`, `tags`, `grants`, and adapter-specific settings.

For a detailed breakdown of node types, their attributes, and how configurations are structured and merged, see [Node and Config Schemas](#3.4.1).

## Manifest Artifacts

The dbt manifest is a central artifact that captures the entire state of a dbt project after parsing and compilation. It includes all discovered nodes, their relationships, configurations, and metadata. The `DbtManifest` struct [crates/dbt-schemas/src/schemas/manifest/manifest.rs:115]() is the primary representation of this artifact.

The manifest includes:
- **Metadata**: Information about the dbt version, project name, and generation timestamp [crates/dbt-schemas/src/schemas/manifest/manifest.rs:69-92]().
- **Nodes**: A collection of all parsed dbt nodes (models, tests, sources, etc.) [crates/dbt-schemas/src/schemas/manifest/manifest.rs:162-173]().
- **Macros**: Definitions of dbt macros.
- **Sources**: External data sources defined in the project.
- **Exposures**: Definitions of downstream data products.
- **Semantic Models and Metrics**: Definitions for the dbt Semantic Layer.

The `build_manifest` function [crates/dbt-schemas/src/schemas/manifest/manifest.rs:128-131]() is responsible for constructing the manifest from the `ResolverState`, which holds the parsed project information.

### Manifest Versions and State Comparison

dbt supports different manifest versions (e.g., v10, v11, v12) to accommodate changes in the schema over time [crates/dbt-schemas/src/schemas/manifest/manifest.rs:113-117](). The `dbt-schemas` crate provides structures for each version.

The `StateArtifacts` struct [crates/dbt-schemas/src/schemas/prev_state/mod.rs:38-54]() is used to manage the "previous state" of a dbt project, which is essential for features like `state:modified`. It stores the manifest, run results, and source freshness results from a prior run. The `config_excluded_keys` function [crates/dbt-schemas/src/schemas/prev_state/mod.rs:83]() helps in comparing configurations by excluding certain keys that do not indicate a meaningful change.

For a detailed discussion on manifest versions, how the manifest is built, and how dbt compares the current state against a previous state, see [Manifest, Prev State and Catalogs](#3.4.2).

## Run Results

The `RunResultsArtifact` [crates/dbt-schemas/src/schemas/run_results.rs:10]() captures the outcome of a dbt command execution. It contains a list of `RunResultOutput` objects, each representing the execution status of a single dbt node [crates/dbt-schemas/src/schemas/run_results.rs:11-12]().

Each `RunResultOutput` includes:
- **`unique_id`**: The identifier of the executed node.
- **`status`**: The final status of the execution (e.g., success, error, skipped).
- **`timing`**: Details about the different phases of execution (e.g., compilation, execution) [crates/dbt-schemas/src/schemas/run_results.rs:14-15]().
- **`thread_id`**: The thread on which the node was executed.
- **`message`**: Any relevant messages from the execution.

The `generate_run_results` function [crates/dbt-tasks-core/src/generate_run_results.rs:10]() is responsible for creating this artifact at the end of a dbt run.

## Catalogs

dbt generates catalog artifacts that contain metadata about the database objects (tables, views) created or managed by dbt. The `dbt-schemas` crate defines schemas for these catalogs, including `DbtCatalogsView` [crates/dbt-schemas/src/schemas/dbt_catalogs.rs:10]() and `DbtCatalogsV2` [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs:10](). These schemas include information about tables, columns, and their properties.

For more information on catalog schemas and their role in dbt, see [Manifest, Prev State and Catalogs](#3.4.2).

## Diagram: `dbt-schemas` Crate Overview

```mermaid
graph TD
    subgraph "dbt-schemas Crate"
        direction LR
        A["schemas/nodes.rs: InternalDbtNodeWrapper"] --> B["schemas/manifest/manifest_nodes.rs: ManifestNodeBaseAttributes"]
        A --> C["schemas/project/configs/model_config.rs: ProjectModelConfig"]
        A --> D["schemas/project/configs/seed_config.rs: ProjectSeedConfig"]
        A --> E["schemas/project/configs/snapshot_config.rs: ProjectSnapshotConfig"]
        A --> F["schemas/project/configs/data_test_config.rs: ProjectDataTestConfig"]
        A --> G["schemas/project/configs/source_config.rs: ProjectSourceConfig"]
        B --> H["schemas/manifest/manifest.rs: DbtManifest"]
        C --> H
        D --> H
        E --> H
        F --> H
        G --> H
        H --> I["schemas/prev_state/mod.rs: StateArtifacts"]
        H --> J["schemas/run_results.rs: RunResultsArtifact"]
        H --> K["schemas/dbt_catalogs.rs: DbtCatalogsView"]
        H --> L["schemas/dbt_catalogs_v2.rs: DbtCatalogsV2"]
        I --> M["dbt-main/src/retry.rs: retry_operation"]
        J --> N["dbt-tasks-core/src/generate_run_results.rs: generate_run_results"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#cfc,stroke:#333,stroke-width:2px
    style K fill:#ffc,stroke:#333,stroke-width:2px
    style L fill:#ffc,stroke:#333,stroke-width:2px
```
Sources:
- [crates/dbt-schemas/src/schemas/nodes.rs:138-150]()
- [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:88-141]()
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs:64-173]()
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:48-178]()
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:52-178]()
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs:41-183]()
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs:30-183]()
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs:115]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:38-54]()
- [crates/dbt-schemas/src/schemas/run_results.rs:10]()
- [crates/dbt-schemas/src/schemas/dbt_catalogs.rs:10]()
- [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs:10]()
- [crates/dbt-tasks-core/src/generate_run_results.rs:10]()
- [crates/dbt-main/src/retry.rs:10]()

## Child Pages

For more in-depth information on specific aspects of dbt schemas and artifacts, refer to the following child pages:

- **[Node and Config Schemas](#3.4.1)**: This page delves into the `InternalDbtNode` traits, the structure of per-resource configuration structs (e.g., `ProjectModelConfig`), the mechanisms for config merging, and the representation of columns and dbt types.
- **[Manifest, Prev State and Catalogs](#3.4.2)**: This page provides a detailed explanation of the `build_manifest` process, the evolution of manifest versions (v10-v12), how state artifacts are used for comparison, and the schemas for catalogs (v1/v2), including specific considerations for BigQuery partitions.

---

# Page: Node and Config Schemas

# Node and Config Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/adapters.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/adapters.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/materialized_view.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/materialized_view.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/table.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-clickhouse/macros/materializations/table.sql)
- [crates/dbt-schemas/src/dbt_types.rs](crates/dbt-schemas/src/dbt_types.rs)
- [crates/dbt-schemas/src/lib.rs](crates/dbt-schemas/src/lib.rs)
- [crates/dbt-schemas/src/schemas/common.rs](crates/dbt-schemas/src/schemas/common.rs)
- [crates/dbt-schemas/src/schemas/dbt_column.rs](crates/dbt-schemas/src/schemas/dbt_column.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs](crates/dbt-schemas/src/schemas/manifest/manifest.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs](crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs)
- [crates/dbt-schemas/src/schemas/nodes.rs](crates/dbt-schemas/src/schemas/nodes.rs)
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs](crates/dbt-schemas/src/schemas/prev_state/mod.rs)
- [crates/dbt-schemas/src/schemas/project/configs/analysis_config.rs](crates/dbt-schemas/src/schemas/project/configs/analysis_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/common.rs](crates/dbt-schemas/src/schemas/project/configs/common.rs)
- [crates/dbt-schemas/src/schemas/project/configs/config_merge.rs](crates/dbt-schemas/src/schemas/project/configs/config_merge.rs)
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/exposure_config.rs](crates/dbt-schemas/src/schemas/project/configs/exposure_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/function_config.rs](crates/dbt-schemas/src/schemas/project/configs/function_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/metric_config.rs](crates/dbt-schemas/src/schemas/project/configs/metric_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs](crates/dbt-schemas/src/schemas/project/configs/model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs](crates/dbt-schemas/src/schemas/project/configs/seed_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/semantic_model_config.rs](crates/dbt-schemas/src/schemas/project/configs/semantic_model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs](crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs](crates/dbt-schemas/src/schemas/project/configs/source_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs)
- [crates/dbt-schemas/src/schemas/properties/model_properties.rs](crates/dbt-schemas/src/schemas/properties/model_properties.rs)
- [crates/dbt-schemas/src/schemas/serde.rs](crates/dbt-schemas/src/schemas/serde.rs)

</details>



This section documents the implementation and usage of node and configuration schemas within the dbt Fusion codebase (the Rust rewrite of dbt-core). It covers the internal representation of dbt nodes, per-resource configuration structures, the merging strategy of configurations, handling of columns, and dbt-specific type abstractions.

---

## 1. Purpose and Scope

Dbt models various artifacts such as models, seeds, snapshots, tests, sources, functions, exposures, and others as nodes. Each node has associated configurations that control its behavior during compilation and execution. The schema definitions for these nodes and configurations serve multiple purposes:

- **Node Traits and Wrappers:** Provide a common interface (`InternalDbtNodeAttributes`) for accessing node properties despite their different variants.
- **Configuration Structs:** Define the shape and semantics of per-resource, type-safe configuration options, supporting rich features like serialization, deserialization, and merging.
- **Config Merging:** Enable composition and inheritance of configurations from different levels (e.g., project, resource) with conflict resolution.
- **Columns and Types:** Model columns with typed metadata, including dbt’s domain-specific column types and granularities, ensuring consistent introspection and downstream processing.

The schemas are spread across multiple modules under the `crates/dbt-schemas/src/schemas` directory, with key files including `nodes.rs` for node traits and wrappers, and various `project/configs/*.rs` files for resource-specific configuration structs.

---

## 2. Internal Representation of Dbt Nodes

### 2.1 `InternalDbtNodeWrapper` Enum

The core enum `InternalDbtNodeWrapper` (defined in `schemas/nodes.rs`) wraps different dbt resource nodes as variants:

```rust
pub enum InternalDbtNodeWrapper {
    Model(Box<DbtModel>),
    Seed(Box<DbtSeed>),
    Test(Box<DbtTest>),
    UnitTest(Box<DbtUnitTest>),
    Source(Box<DbtSource>),
    Snapshot(Box<DbtSnapshot>),
    Exposure(Box<DbtExposure>),
    Function(Box<DbtFunction>),
}
```

- The enum is tagged by the serialized `resource_type` field.
- Variant selection occurs during deserialization from JSON/YAML using `serde`.
- Each variant boxes its concrete node type struct.

### 2.2 Common Node Trait: `InternalDbtNodeAttributes`

Each node variant implements the `InternalDbtNodeAttributes` trait, which abstracts over the shared properties and behaviors like retrieving name, unique IDs, configuration data, columns, and refs. The `InternalDbtNodeWrapper` has a method to access this trait object:

```rust
impl InternalDbtNodeWrapper {
    pub fn as_internal_node(&self) -> &dyn InternalDbtNodeAttributes {
        match self {
            InternalDbtNodeWrapper::Model(model) => model.as_ref(),
            // similarly for other variants...
        }
    }
}
```

This design lets core dbt execution code interact with heterogeneous nodes via a uniform interface.

---

## 3. Configuration Structures

Dbt’s node configurations are richly typed to capture the behavior of different resource types in granular detail.

### 3.1 Per-Resource Config Structs

Each resource type has an associated `Project*Config` struct representing its configuration schema as parsed from project files or overrides. For example:

- `ProjectModelConfig` for models (`schemas/project/configs/model_config.rs`)
- `ProjectSeedConfig` for seeds (`schemas/project/configs/seed_config.rs`)
- `ProjectSnapshotConfig` for snapshots (`schemas/project/configs/snapshot_config.rs`)
- `ProjectSourceConfig` for sources (`schemas/project/configs/source_config.rs`)
- `ProjectDataTestConfig` for data tests (`schemas/project/configs/data_test_config.rs`)

Each struct is decorated with `dbt_yaml::DbtSchema` for validation, and derives serde traits for (de)serialization with `skip_serializing_none` or explicit handling of `None` values to optimize serialization size. They include fields for:

- Common attributes such as `enabled`, `tags`, `meta`.
- Warehouse-specific settings encapsulated in `WarehouseSpecificNodeConfig`.
- Hooks (`pre_hook`, `post_hook`), access controls, quoting rules.
- Various materialization and partitioning options.
- Metadata and adapter properties.

### 3.2 Example Snippet: Model Config Fields

From `ProjectModelConfig`:

```rust
pub struct ProjectModelConfig {
    pub access: Option<Access>,
    pub alias: Option<String>,
    pub materialized: Option<DbtMaterialization>,
    pub cluster_by: Option<ClusterConfig>,
    pub partition_by: Option<PartitionConfig>,
    pub columns_types: Option<BTreeMap<Spanned<String>, String>>,
    pub tags: Option<StringOrArrayOfStrings>,
    // ...more fields
}
```

This struct supports partial specification, with `Option` for each attribute to enable layered config merging.

---

## 4. Configuration Merging

Configuration merging is critical in dbt to compose configurations from multiple sources such as:

- Root project configuration
- Resource-specific overrides
- Target platform adaptations

The merging is implemented using traits and common functions in modules like `schemas/project/configs/config_merge.rs` — which define helpers like `Tags` and `TblProperties` with well-defined merge semantics (e.g., concatenation, overriding, set semantics).

Each config struct implements (or uses derived) merging logic typically by:

- Preferring explicitly set values over defaults.
- Merging collections (like tags) combinatorially, taking care to handle duplicates and ordering as appropriate.
- Merging nested structs recursively.

`WarehouseSpecificNodeConfig` is notable as it aggregates all warehouse-specific customized options into a single structure, easing unified access and merging.

---

## 5. Columns and DBT Types

The schemas for columns are defined in `schemas/dbt_column.rs`, referenced from nodes to model column metadata in dbt resources. Relevant types include:

- `DbtColumnRef` which captures column name, data type, description, and other metadata.
- Dimension types and granularities that support time-spine and other semantic operations.

Nodes carry collections of columns (`Vec<DbtColumnRef>`) serialized/deserialized consistently and are used for:

- Schema introspection
- Freshness and partition checks
- Documentation generation

---

## 6. Introspection and Safety Kinds

The `IntrospectionKind` enum provides context about the safety and origin of schema introspection within dbt nodes:

```rust
pub enum IntrospectionKind {
    None,
    Execute,
    UpstreamSchema,
    InternalSchema,
    ExternalSchema,
    This,
    Unknown,
}
```

- Indicates how safe an introspection context is (e.g., `None` is safe, `Execute` can be unsafe).
- Useful for validating configurations and runtime behavior around schema discovery.

---

## 7. Data Flow and Key API

### 7.1 Node Deserialization and Trait Access

- When dbt parses manifests or project files, nodes are deserialized into `InternalDbtNodeWrapper`.
- This wrapper delegates common attribute access via `as_internal_node()` returning a trait object.
- Trait methods give consistent unified views of node metadata (name, columns, refs, config).

### 7.2 Configuration Construction and Merging

- Project-level and resource-level config YAML files deserialize into respective `Project*Config` structs.
- Merge functions composed from `config_merge` are applied to build the final effective config for each node.
- Effective config is accessible through node attributes or resolved manifests.

---

## 8. Diagrams

### 8.1 Code Entity Relation: Node Types & Wrappers

```mermaid
classDiagram
    class InternalDbtNodeWrapper {
        <<enum>>
        +Model(Box<DbtModel>)
        +Seed(Box<DbtSeed>)
        +Test(Box<DbtTest>)
        +UnitTest(Box<DbtUnitTest>)
        +Source(Box<DbtSource>)
        +Snapshot(Box<DbtSnapshot>)
        +Exposure(Box<DbtExposure>)
        +Function(Box<DbtFunction>)
        +as_internal_node(): &InternalDbtNodeAttributes
    }

    class DbtModel {
        +as_internal_node()
    }

    class DbtSeed {
        +as_internal_node()
    }

    %% Trait for uniform node attribute access
    class InternalDbtNodeAttributes {
        <<trait>>
        +name(): &str
        +unique_id(): &str
        +columns(): &[DbtColumnRef]
        +config(): &ProjectModelConfig
    }

    InternalDbtNodeWrapper --> InternalDbtNodeAttributes : implements via variants
    DbtModel ..|> InternalDbtNodeAttributes
    DbtSeed ..|> InternalDbtNodeAttributes
```

### 8.2 Natural Language to Code Mapping: Configuration and Node Flow

```mermaid
flowchart TD
    A[User project YAML configs] --> B[Per-resource Config Structs]
    B --> C{Merge configs with inheritance}
    C --> D[Effective Node Config]
    E[dbt Manifest JSON] --> F[Deserializes to InternalDbtNodeWrapper]
    F --> G[Access node attributes via InternalDbtNodeAttributes]
    G --> H[Update with Effective Node Config]
    H --> I[Execution and Compilation Phases]

    style A fill:#f9f,stroke:#333,stroke-width:1px
    style I fill:#bbf,stroke:#333,stroke-width:1px
```

---

## 9. Summary

- `InternalDbtNodeWrapper` and `InternalDbtNodeAttributes` trait provide a polymorphic interface over heterogeneous dbt resource nodes.
- Resource configurations are defined in dedicated structs (`ProjectModelConfig`, `ProjectSeedConfig`, etc.) with precise typing and serialization support.
- Configuration merging strategy consolidates hierarchical config layers, enabling flexible user overrides.
- Columns and dbt types are formally modeled to support introspection and semantic correctness.
- Introspection kinds aid in managing schema safety contexts.
- The design supports maintainable, type-safe, and extensible node and config handling, central to dbt Fusion’s manifest handling and compilation.

---

## Sources

- `crates/dbt-schemas/src/schemas/nodes.rs:1-177`()
- `crates/dbt-schemas/src/schemas/project/configs/model_config.rs:1-173`()
- `crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:1-140`()
- `crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:1-178`()
- `crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs:1-95`()
- `crates/dbt-schemas/src/schemas/project/configs/source_config.rs:1-183`()
- `crates/dbt-schemas/src/schemas/common.rs:1-201`()
- `crates/dbt-schemas/src/lib.rs:1-179`()

---

# Page: Manifest, Prev State and Catalogs

# Manifest, Prev State and Catalogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/catalog_relation.rs](crates/dbt-adapter/src/catalog_relation.rs)
- [crates/dbt-adapter/src/catalog_relation/catalog_relation_v2.rs](crates/dbt-adapter/src/catalog_relation/catalog_relation_v2.rs)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/glue_explicit_endpoint/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/glue_explicit_endpoint/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb_user_overrides/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/horizon_duckdb_user_overrides/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/iceberg_rest_endpoint_type_glue/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/iceberg_rest_endpoint_type_glue/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/s3_tables_endpoint_type/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/s3_tables_endpoint_type/catalogs.yml)
- [crates/dbt-adapter/tests/duckdb_attach_fixtures/unity_duckdb/catalogs.yml](crates/dbt-adapter/tests/duckdb_attach_fixtures/unity_duckdb/catalogs.yml)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/file_format.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/file_format.sql)
- [crates/dbt-loader/tests/macros/relations.rs](crates/dbt-loader/tests/macros/relations.rs)
- [crates/dbt-schemas/src/lib.rs](crates/dbt-schemas/src/lib.rs)
- [crates/dbt-schemas/src/schemas/common.rs](crates/dbt-schemas/src/schemas/common.rs)
- [crates/dbt-schemas/src/schemas/dbt_catalogs.rs](crates/dbt-schemas/src/schemas/dbt_catalogs.rs)
- [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs](crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs)
- [crates/dbt-schemas/src/schemas/dbt_column.rs](crates/dbt-schemas/src/schemas/dbt_column.rs)
- [crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs](crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs](crates/dbt-schemas/src/schemas/manifest/manifest.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs](crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs)
- [crates/dbt-schemas/src/schemas/nodes.rs](crates/dbt-schemas/src/schemas/nodes.rs)
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs](crates/dbt-schemas/src/schemas/prev_state/mod.rs)
- [crates/dbt-schemas/src/schemas/project/configs/common.rs](crates/dbt-schemas/src/schemas/project/configs/common.rs)
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/function_config.rs](crates/dbt-schemas/src/schemas/project/configs/function_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs](crates/dbt-schemas/src/schemas/project/configs/model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs](crates/dbt-schemas/src/schemas/project/configs/seed_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs](crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs](crates/dbt-schemas/src/schemas/project/configs/source_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs)
- [crates/dbt-schemas/src/schemas/properties/model_properties.rs](crates/dbt-schemas/src/schemas/properties/model_properties.rs)
- [crates/dbt-schemas/src/schemas/serde.rs](crates/dbt-schemas/src/schemas/serde.rs)

</details>



This page details the structure and generation of dbt's manifest, the comparison of state artifacts for incremental builds, and the schemas used for catalogs. It covers the `build_manifest` function, manifest versions (v10-v12), state artifact comparison logic, and the schemas for `catalogs.json` (v1 and v2), including BigQuery-specific partitioning configurations.

## Manifest Generation (`build_manifest`)

The dbt manifest is a comprehensive JSON representation of a dbt project, including all models, tests, sources, macros, and other resources. It is generated during the compilation phase and serves as the blueprint for dbt's execution. The `build_manifest` function is responsible for constructing this artifact.

The `build_manifest` function takes an `invocation_id` and a `ResolverState` as input. The `ResolverState` contains the parsed and resolved nodes, operations, and project configurations.

The process involves:
1.  **Building Parent and Child Maps**: `build_parent_and_child_maps` is called to establish the relationships between nodes.
2.  **Building Group Map**: `build_group_map` organizes nodes by their assigned groups.
3.  **Building Disabled Map**: `build_disabled_map` identifies and lists disabled nodes.
4.  **Populating Metadata**: The `ManifestMetadata` struct [crates/dbt-schemas/src/schemas/manifest/manifest.rs:69-82]() is populated with information such as `dbt_schema_version`, `dbt_version`, `generated_at`, `invocation_id`, `project_name`, `adapter_type`, and `quoting`. The `dbt_schema_version` is set to "manifest" version 12 [crates/dbt-schemas/src/schemas/manifest/manifest.rs:137]().
5.  **Converting Nodes**: Each resolved node from `resolver_state.nodes` is converted into its corresponding `ManifestNode` type (e.g., `DbtModel` to `ManifestModel` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:163-168]()). Special handling exists for public models from publications, where their paths are cleared [crates/dbt-schemas/src/schemas/manifest/manifest.rs:170-172]().

The `DbtNode` enum [crates/dbt-schemas/src/schemas/manifest/manifest.rs:54-65]() represents the various types of nodes that can exist in the manifest, such as `Model`, `Test`, `Snapshot`, `Seed`, `Operation`, `Analysis`, `Function`, and `Check`.

```mermaid
graph TD
    A[Invocation ID] --> B{build_manifest(invocation_id, resolver_state)};
    C[ResolverState] --> B;
    B --> D[build_parent_and_child_maps];
    B --> E[build_group_map];
    B --> F[build_disabled_map];
    B --> G[Populate ManifestMetadata];
    G --> G1[dbt_schema_version: "manifest" v12];
    G --> G2[dbt_version];
    G --> G3[generated_at];
    G --> G4[invocation_id];
    G --> G5[project_name];
    G --> G6[adapter_type];
    G --> G7[quoting];
    B --> H{Iterate resolver_state.nodes};
    H --> I[Convert DbtModel to ManifestModel];
    I --> I1{Check if public model from publication};
    I1 -- Yes --> I2[Clear path attributes];
    I1 -- No --> I3[Keep path attributes];
    H --> J[Convert other node types];
    B --> K[DbtManifestV12];
```
**Manifest Generation Process**
Sources:
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs:128-173]()
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs:54-65]()
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs:69-82]()

### Manifest Versions (v10-v12)

dbt schemas evolve over time, and the manifest reflects these changes through versioning. The `dbt-schemas` crate provides definitions for different manifest versions. Currently, `DbtManifestV12` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:113]() is the default and latest version. Older versions like `DbtManifestV10` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:118]() and `DbtManifestV11` [crates/dbt-schemas/src/schemas/manifest/manifest.rs:119]() are also defined for backward compatibility.

The `ManifestCommonAttributes` [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:88-112]() and `ManifestMaterializableCommonAttributes` [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:115-141]() structs define the common fields across different node types within the manifest, such as `unique_id`, `name`, `package_name`, `fqn`, `path`, `description`, `tags`, and `meta`.

The `ManifestNodeBaseAttributes` [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:143-198]() provides attributes common to all materializable nodes, including `alias`, `relation_name`, `compiled_path`, `build_path`, `columns`, `depends_on`, `refs`, `sources`, `functions`, `raw_code`, `compiled_code`, `checksum`, and `language`.

## State Artifacts Comparison

dbt uses "state artifacts" to compare the current project with a previous run, enabling features like `state:modified` and `state:new` selectors. The `StateArtifacts` struct [crates/dbt-schemas/src/schemas/prev_state/mod.rs:38-54]() encapsulates the necessary information from a previous run, including nodes, run results, and source freshness results.

The `StateArtifacts` struct contains:
*   `nodes`: An `Option<Nodes>` representing the nodes from the previous manifest.
*   `run_results`: An `Option<RunResultsArtifact>` for the previous run's results.
*   `source_freshness_results`: An `Option<FreshnessResultsArtifact>` for source freshness.
*   `state_path`: The path to the state directory.
*   `target_path`: An optional target path.
*   `test_sig_index`: A `HashMap` mapping `TestSignature` to `Option<String>` (unique ID), used to identify tests.
*   `test_full_name_index`: A `HashMap` mapping full test names to unique IDs.
*   `truncated_name_to_state_uid`: A lazily populated map for truncated test names to state unique IDs.

The `OnManifestLoadFailure` enum [crates/dbt-schemas/src/schemas/prev_state/mod.rs:25-35]() defines how errors during manifest loading are handled: `Error`, `Warn`, or `Ignore`.

The `ModificationType` enum [crates/dbt-schemas/src/schemas/prev_state/mod.rs:56-65]() categorizes the type of modification detected between the current and previous state, such as `Body`, `Configs`, `Relation`, `PersistedDescriptions`, `Macros`, `Contract`, or `Any`.

Key comparison logic includes:
*   `log_state_mod_diff` [crates/dbt-schemas/src/schemas/project/configs/common.rs:31-62](): Logs differences detected during state comparison.
*   `array_of_strings_eq` [crates/dbt-schemas/src/schemas/project/configs/common.rs:66-76](): Compares `Option<StringOrArrayOfStrings>`, treating `None` and empty arrays as equal.
*   `tags_eq_vec` [crates/dbt-schemas/src/schemas/project/configs/common.rs:79-95](): Compares `Vec<String>` tags with set semantics, ignoring order and duplicates.
*   `unrendered_hook_value_eq` [crates/dbt-schemas/src/schemas/prev_state/mod.rs:132-141](): Compares unrendered hook values, handling different YAML representations.
*   `TestSignature` [crates/dbt-schemas/src/schemas/prev_state/mod.rs:67-75](): Used to uniquely identify tests for comparison, considering name, namespace, attached node, column name, and normalized kwargs.
*   `build_source_unique_id_for_state_comparison` [crates/dbt-schemas/src/schemas/prev_state/mod.rs:143-158](): Reconstructs dbt-core style source unique IDs for consistent comparison, especially for BigQuery wildcard sources.

```mermaid
graph TD
    A[Current Project] --> B{StateArtifacts};
    C[Previous Manifest (manifest.json)] --> B;
    D[Previous Run Results (run_results.json)] --> B;
    E[Previous Source Freshness (sources.json)] --> B;

    B --> F[Nodes from previous manifest];
    B --> G[Run results from previous run];
    B --> H[Source freshness from previous run];
    B --> I[Test Signature Index];
    B --> J[Test Full Name Index];
    B --> K[Truncated Name to State UID Map];

    subgraph Comparison Logic
        L[log_state_mod_diff] --> M{Detects differences};
        N[array_of_strings_eq] --> M;
        O[tags_eq_vec] --> M;
        P[unrendered_hook_value_eq] --> M;
        Q[TestSignature] --> I;
        R[build_source_unique_id_for_state_comparison] --> M;
    end

    M --> S[ModificationType];
    S --> T[State:modified / State:new selectors];
```
**State Artifacts Comparison Flow**
Sources:
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:38-54]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:25-35]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:56-65]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:31-62]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:66-76]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:79-95]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:132-141]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:67-75]()
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs:143-158]()

## Catalogs (v1/v2 Schemas)

dbt generates `catalog.json` files that contain metadata about the tables and views in the data warehouse. This metadata is used by dbt Docs and other tools. The `dbt-schemas` crate defines two versions of the catalog schema: v1 and v2.

### Catalog v1 Schema

The v1 catalog schema is defined in `dbt_catalogs.rs` [crates/dbt-schemas/src/schemas/dbt_catalogs.rs](). Key structs include:
*   `DbtCatalogsView`: The top-level structure for the catalog, containing `metadata` and `nodes`.
*   `CatalogSpecView`: Represents the specification for a catalog entry.
*   `AdapterPropsView`: Adapter-specific properties.
*   `DatabricksUnityPropsView`: Properties specific to Databricks Unity Catalog.
*   `SnowflakeBuiltInPropsView`, `SnowflakeRestPropsView`: Snowflake-specific properties.
*   `FileFormat`, `SerializationPolicy`, `TargetFileSize`, `WriteIntegrationView`: Enums and structs for file format and serialization details.

The `build_catalog` function [crates/dbt-schemas/src/schemas/legacy_catalog/catalog.rs:73]() is responsible for generating the v1 catalog. It takes a `ResolverState` and `DbtManifest` as input and constructs `DbtCatalog` objects, which include `CatalogTable` and `ColumnMetadata`.

### Catalog v2 Schema

The v2 catalog schema is defined in `dbt_catalogs_v2.rs` [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs](). A notable addition in v2 is the `TableFormat` enum [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs:10](), which allows specifying table formats like `Delta`, `Iceberg`, or `Hudi`.

### BigQuery Partitions

BigQuery-specific partitioning configurations are handled within the manifest and catalog schemas. The `BigqueryPartitionConfig` struct [crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs:10]() defines how tables are partitioned in BigQuery. This includes:
*   `field`: The field used for partitioning.
*   `data_type`: The data type of the partitioning field.
*   `time_unit`: For time-unit partitioning (e.g., `DAY`, `HOUR`).
*   `range`: For integer-range partitioning, defined by `start`, `end`, and `interval`.
*   `expiration_days`: The number of days after which partitions expire.
*   `require_partition_filter`: Whether a partition filter is required for queries.

These configurations can be specified in `model_config.rs` [crates/dbt-schemas/src/schemas/project/configs/model_config.rs:103-106](), `seed_config.rs` [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:149-150](), `snapshot_config.rs` [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:28-29](), `source_config.rs` [crates/dbt-schemas/src/schemas/project/configs/source_config.rs:55-58](), and `data_test_config.rs` [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs:158-161]() through `partition_by` and `cluster_by` fields, which are part of `WarehouseSpecificNodeConfig` [crates/dbt-schemas/src/schemas/project/configs/common.rs:103-104]().

```mermaid
graph TD
    A[dbt Project] --> B[Compilation];
    B --> C[Manifest (manifest.json)];
    B --> D[Catalog (catalog.json)];

    subgraph Manifest
        C1[DbtManifestV12] --> C2[ManifestMetadata];
        C1 --> C3[Manifest Nodes];
        C3 --> C4[ManifestModel];
        C3 --> C5[ManifestSeed];
        C3 --> C6[ManifestSnapshot];
        C3 --> C7[ManifestSource];
        C3 --> C8[ManifestDataTest];
        C3 --> C9[BigqueryPartitionConfig];
    end

    subgraph Catalog v1
        D1[DbtCatalogsView] --> D2[Metadata];
        D1 --> D3[Nodes];
        D3 --> D4[CatalogTable];
        D4 --> D5[ColumnMetadata];
        D3 --> D6[AdapterPropsView];
        D6 --> D7[DatabricksUnityPropsView];
        D6 --> D8[SnowflakeBuiltInPropsView];
    end

    subgraph Catalog v2
        D9[DbtCatalogsV2] --> D10[TableFormat];
        D10 --> D11[Delta];
        D10 --> D12[Iceberg];
        D10 --> D13[Hudi];
    end

    C9 --> E[BigQuery Partitioning];
    E --> F[field];
    E --> G[data_type];
    E --> H[time_unit];
    E --> I[range];
    I --> I1[start];
    I --> I2[end];
    I --> I3[interval];
    E --> J[expiration_days];
    E --> K[require_partition_filter];
```
**Manifest and Catalog Schemas with BigQuery Partitions**
Sources:
- [crates/dbt-schemas/src/schemas/dbt_catalogs.rs]()
- [crates/dbt-schemas/src/schemas/dbt_catalogs_v2.rs]()
- [crates/dbt-schemas/src/schemas/legacy_catalog/catalog.rs:73]()
- [crates/dbt-schemas/src/schemas/manifest/bigquery_partition.rs:10]()
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs:103-106]()
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs:149-150]()
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs:28-29]()
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs:55-58]()
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs:158-161]()
- [crates/dbt-schemas/src/schemas/project/configs/common.rs:103-104]()

---

# Page: Jinja Engine and Rendering Contexts

# Jinja Engine and Rendering Contexts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-jinja-utils/src/listener.rs](crates/dbt-jinja-utils/src/listener.rs)
- [crates/dbt-jinja-utils/src/typecheck_listener.rs](crates/dbt-jinja-utils/src/typecheck_listener.rs)
- [crates/dbt-jinja/minijinja/src/compiler/cfg.rs](crates/dbt-jinja/minijinja/src/compiler/cfg.rs)
- [crates/dbt-jinja/minijinja/src/compiler/codegen.rs](crates/dbt-jinja/minijinja/src/compiler/codegen.rs)
- [crates/dbt-jinja/minijinja/src/compiler/instructions.rs](crates/dbt-jinja/minijinja/src/compiler/instructions.rs)
- [crates/dbt-jinja/minijinja/src/environment.rs](crates/dbt-jinja/minijinja/src/environment.rs)
- [crates/dbt-jinja/minijinja/src/lib.rs](crates/dbt-jinja/minijinja/src/lib.rs)
- [crates/dbt-jinja/minijinja/src/listener.rs](crates/dbt-jinja/minijinja/src/listener.rs)
- [crates/dbt-jinja/minijinja/src/loader.rs](crates/dbt-jinja/minijinja/src/loader.rs)
- [crates/dbt-jinja/minijinja/src/template.rs](crates/dbt-jinja/minijinja/src/template.rs)
- [crates/dbt-jinja/minijinja/src/types/builtins.rs](crates/dbt-jinja/minijinja/src/types/builtins.rs)
- [crates/dbt-jinja/minijinja/src/vm/listeners.rs](crates/dbt-jinja/minijinja/src/vm/listeners.rs)
- [crates/dbt-jinja/minijinja/src/vm/mod.rs](crates/dbt-jinja/minijinja/src/vm/mod.rs)
- [crates/dbt-jinja/minijinja/src/vm/typemeta.rs](crates/dbt-jinja/minijinja/src/vm/typemeta.rs)
- [crates/dbt-jinja/minijinja/tests/test_cfg.rs](crates/dbt-jinja/minijinja/tests/test_cfg.rs)
- [crates/dbt-jinja/minijinja/tests/test_loader.rs](crates/dbt-jinja/minijinja/tests/test_loader.rs)
- [crates/dbt-jinja/minijinja/tests/test_vm.rs](crates/dbt-jinja/minijinja/tests/test_vm.rs)

</details>



This page provides a high-level overview of dbt's Jinja engine, which is built upon a forked version of the `minijinja` library. It covers the core components of the `minijinja` virtual machine (VM) and how dbt customizes Jinja contexts and built-in functions to support its compilation and execution phases. Detailed explanations of each component are provided in linked child pages.

## The `minijinja` Compiler and VM

dbt utilizes a forked version of the `minijinja` template engine, a Rust-based Jinja2 implementation. This engine is responsible for parsing Jinja templates, compiling them into bytecode, and executing that bytecode within a virtual machine.

The `minijinja` VM operates on a set of instructions generated by a code generator. These instructions represent the operations to be performed during template rendering, such as emitting raw text, looking up variables, applying filters, or calling functions [crates/dbt-jinja/minijinja/src/compiler/instructions.rs:34-260](). The VM maintains a stack-based execution model, managing values and control flow.

A key aspect of the `minijinja` engine is its ability to perform type checking. During code generation, a `CodeGenerationProfile` can be set to `TypeCheck`, which enables static analysis of the template to identify potential type mismatches or undefined variables before runtime [crates/dbt-jinja/minijinja/src/compiler/codegen.rs:66-68](). This type-checking process leverages a Control Flow Graph (CFG) to analyze the template's execution paths [crates/dbt-jinja/minijinja/src/template.rs:145-146]().

For details on the lexer, parser, Abstract Syntax Tree (AST), bytecode generation, VM state, and type checking, see [minijinja Compiler and VM](#4.1).

### `minijinja` VM Architecture

The `minijinja` VM is a stack-based machine that executes `Instruction`s.

```mermaid
graph TD
    A[Jinja Template Source] --> B{Lexer};
    B --> C{Parser};
    C --> D[AST - Abstract Syntax Tree];
    D --> E{CodeGenerator};
    E --> F[Instructions (Bytecode)];
    F --> G[VM - Virtual Machine];
    G --> H[Rendered Output];

    subgraph "minijinja Compiler"
        B -- "Tokens" --> C;
        C -- "AST Nodes" --> D;
        D -- "Code Generation Logic" --> E;
    end

    subgraph "minijinja VM"
        G -- "Executes Instructions" --> H;
        G -- "Manages Stack, Context, State" --> H;
    end

    E -- "CodeGenerationProfile::TypeCheck" --> I[TypeChecker];
    I -- "Uses CFG" --> J[Control Flow Graph];
    J -- "Analyzes Instructions" --> I;
    I -- "Reports Warnings/Errors" --> K[TypecheckingEventListener];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
```
Sources:
- [crates/dbt-jinja/minijinja/src/compiler/codegen.rs:66-68]()
- [crates/dbt-jinja/minijinja/src/compiler/instructions.rs:34-260]()
- [crates/dbt-jinja/minijinja/src/template.rs:145-146]()

## Values, Filters, and Python Compatibility

The `minijinja` engine defines a robust value and object model to represent data within templates. This includes dispatch objects that allow for dynamic method calls and attribute access, crucial for integrating with dbt's Python-based components.

`minijinja` supports a wide range of built-in filters and tests, and dbt extends this with its own custom filters and functions. The `minijinja-contrib` crate provides Python compatibility features, enabling the integration of Python modules like `datetime`, `re`, and `pytz` directly within the Jinja environment. This allows dbt to leverage existing Python logic and data structures within its templates.

For a deep dive into the value/object model, dispatch objects, filters, and Python compatibility, see [Values, Filters and Python Compatibility](#4.2).

## dbt Jinja Contexts and Builtins

dbt significantly customizes the `minijinja` environment to provide specific contexts and built-in functions tailored to its various operational phases. The `dbt-jinja-utils` crate is responsible for building these specialized Jinja environments.

dbt defines distinct rendering contexts for different phases of its operation, such as `load`, `parse`, `compile`, and `run`. Each phase context provides a specific set of global variables, functions, and filters relevant to that stage. For example, the `compile` phase context might expose functions for resolving node references, while the `run` phase context might include functions for interacting with `agate` tables.

The `dbt-jinja-utils` crate also manages the registration of dbt-specific built-in functions and the resolution of node references within templates. This allows dbt users to access project resources and perform dbt-specific operations directly within their Jinja code.

For detailed information on the environment builder, phase contexts, base functions, node resolver, and `agate` tables, see [dbt Jinja Contexts and Builtins](#4.3).

### dbt's Jinja Environment Customization

dbt extends the core `minijinja::Environment` with specialized contexts and built-ins.

```mermaid
graph TD
    A[minijinja::Environment] --> B[dbt-jinja-utils::EnvironmentBuilder];
    B --> C[Phase Contexts];
    C --> C1[Load Context];
    C --> C2[Parse Context];
    C --> C3[Compile Context];
    C --> C4[Run Context];
    B --> D[dbt-specific Builtins];
    D --> D1[Node Resolver Functions];
    D --> D2[Agate Table Integration];
    D --> D3[Custom Filters/Tests];

    subgraph "dbt-jinja-utils"
        B; C; D;
    end

    style A fill:#ace,stroke:#333,stroke-width:2px;
```
Sources:
- [crates/dbt-jinja/minijinja/src/environment.rs]()
- [crates/dbt-jinja-utils/src/listener.rs]()

---

# Page: minijinja Compiler and VM

# minijinja Compiler and VM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-jinja-utils/src/listener.rs](crates/dbt-jinja-utils/src/listener.rs)
- [crates/dbt-jinja-utils/src/typecheck_listener.rs](crates/dbt-jinja-utils/src/typecheck_listener.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/bound_method.rs](crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/bound_method.rs)
- [crates/dbt-jinja/minijinja/src/compiler/ast.rs](crates/dbt-jinja/minijinja/src/compiler/ast.rs)
- [crates/dbt-jinja/minijinja/src/compiler/cfg.rs](crates/dbt-jinja/minijinja/src/compiler/cfg.rs)
- [crates/dbt-jinja/minijinja/src/compiler/codegen.rs](crates/dbt-jinja/minijinja/src/compiler/codegen.rs)
- [crates/dbt-jinja/minijinja/src/compiler/instructions.rs](crates/dbt-jinja/minijinja/src/compiler/instructions.rs)
- [crates/dbt-jinja/minijinja/src/compiler/lexer.rs](crates/dbt-jinja/minijinja/src/compiler/lexer.rs)
- [crates/dbt-jinja/minijinja/src/compiler/parser.rs](crates/dbt-jinja/minijinja/src/compiler/parser.rs)
- [crates/dbt-jinja/minijinja/src/compiler/typecheck.rs](crates/dbt-jinja/minijinja/src/compiler/typecheck.rs)
- [crates/dbt-jinja/minijinja/src/environment.rs](crates/dbt-jinja/minijinja/src/environment.rs)
- [crates/dbt-jinja/minijinja/src/layout.rs](crates/dbt-jinja/minijinja/src/layout.rs)
- [crates/dbt-jinja/minijinja/src/lib.rs](crates/dbt-jinja/minijinja/src/lib.rs)
- [crates/dbt-jinja/minijinja/src/listener.rs](crates/dbt-jinja/minijinja/src/listener.rs)
- [crates/dbt-jinja/minijinja/src/loader.rs](crates/dbt-jinja/minijinja/src/loader.rs)
- [crates/dbt-jinja/minijinja/src/template.rs](crates/dbt-jinja/minijinja/src/template.rs)
- [crates/dbt-jinja/minijinja/src/types/adapter.rs](crates/dbt-jinja/minijinja/src/types/adapter.rs)
- [crates/dbt-jinja/minijinja/src/types/builtins.rs](crates/dbt-jinja/minijinja/src/types/builtins.rs)
- [crates/dbt-jinja/minijinja/src/types/function.rs](crates/dbt-jinja/minijinja/src/types/function.rs)
- [crates/dbt-jinja/minijinja/src/types/mod.rs](crates/dbt-jinja/minijinja/src/types/mod.rs)
- [crates/dbt-jinja/minijinja/src/types/type_erase.rs](crates/dbt-jinja/minijinja/src/types/type_erase.rs)
- [crates/dbt-jinja/minijinja/src/types/union.rs](crates/dbt-jinja/minijinja/src/types/union.rs)
- [crates/dbt-jinja/minijinja/src/types/utils.rs](crates/dbt-jinja/minijinja/src/types/utils.rs)
- [crates/dbt-jinja/minijinja/src/vm/listeners.rs](crates/dbt-jinja/minijinja/src/vm/listeners.rs)
- [crates/dbt-jinja/minijinja/src/vm/mod.rs](crates/dbt-jinja/minijinja/src/vm/mod.rs)
- [crates/dbt-jinja/minijinja/src/vm/typemeta.rs](crates/dbt-jinja/minijinja/src/vm/typemeta.rs)
- [crates/dbt-jinja/minijinja/tests/snapshots/test_parser__parser@for_loop.txt.snap](crates/dbt-jinja/minijinja/tests/snapshots/test_parser__parser@for_loop.txt.snap)
- [crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@err_bad_trailing_underscore.txt.snap](crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@err_bad_trailing_underscore.txt.snap)
- [crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@err_trailing_underscore_eol.txt.snap](crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@err_trailing_underscore_eol.txt.snap)
- [crates/dbt-jinja/minijinja/tests/test_cfg.rs](crates/dbt-jinja/minijinja/tests/test_cfg.rs)
- [crates/dbt-jinja/minijinja/tests/test_loader.rs](crates/dbt-jinja/minijinja/tests/test_loader.rs)
- [crates/dbt-jinja/minijinja/tests/test_macros.rs](crates/dbt-jinja/minijinja/tests/test_macros.rs)
- [crates/dbt-jinja/minijinja/tests/test_vm.rs](crates/dbt-jinja/minijinja/tests/test_vm.rs)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/etc/datetime.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/etc/datetime.sql)

</details>



This page dives deeply into the `minijinja` engine embedded within dbt's codebase (Rust rewrite in `dbt-jinja` crate). It focuses on the internal compiler and virtual machine (VM) architecture underlying the templating system. This includes tokenization, parsing, abstract syntax tree (AST) management, code generation to bytecode instructions, the execution engine VM with its stack, state, control flow graph (CFG), listeners, and type checking metadata. 

This detailed technical overview covers the data flow through each stage and explicates key classes, functions, and their interactions with supporting diagrams to connect the natural language concepts like "parsing" and "rendering" to concrete code artifacts.

---

## 1. Lexer, Parser, and AST Construction

The compiler front-end begins with lexical analysis and tokenization of the raw template source. This layer transforms the raw text into tokens using the `Tokenizer` with support for configurable whitespace handling and language syntax rules.

### TokenStream and Tokenizer

- Implemented in `compiler/parser.rs` (`TokenStream` struct), it wraps the `Tokenizer` to provide a streaming token interface, maintaining current and last span for error reporting.
- The `Tokenizer` emits tokens and spans that mark source text locations.
- Supports notifying listeners to observe tokenization events (useful for tooling integrations like LSP).

### Parsing Expressions and Statements

- The parser incrementally processes tokens into an algebraic data structure, mainly an Abstract Syntax Tree (AST).
- AST node types like `Expr`, `Set`, `Macro` capture various language constructs.
- Error management is robust, with detailed syntax errors enriched with source code location (`Span`) and filename info.

### Reserved Identifiers and Block Endings

- Certain identifier names (e.g., `true`, `false`, `none`, `loop`) are reserved and recognized specially.
- Endblock keywords (e.g., `endfor`, `endmacro`, `endif`) govern parsing nested block structures to properly close templating constructs.

#### Parsing Macro Example
Macros have specialized parsing paths distinguishing between defining and calling macros, supporting nested and recursive invocations.

---
**Diagram: Lexer/Parser Data Flow to AST Entity Mapping**

```mermaid
flowchart TD
    A["Template Source (str)"] -->|Tokenize| B["Tokenizer"]
    B -->|Tokens + Span| C["TokenStream"]
    C -->|Parse| D["Parser"]
    D -->|AST (Expr, Macro, Set, etc.)| E["AST Nodes"]

    subgraph Lexer_Parser
        B
        C
        D
    end
```

Sources: `crates/dbt-jinja/minijinja/src/compiler/parser.rs:129-220`(), `crates/dbt-jinja/minijinja/src/compiler/lexer.rs`(mentioned), `crates/dbt-jinja/minijinja/src/compiler/ast.rs`(related).

---

## 2. Code Generation: AST -> Bytecode Instructions

Once an AST is constructed, the compiler generates a sequence of low-level instructions for the VM to execute.

### CodeGenerator

- Found in `compiler/codegen.rs` as `CodeGenerator<'source>`.
- Converts high-level AST nodes into a linear `Instructions` sequence.
- Supports line and span tracking for error reporting.
- Maintains lists/maps to assign `LocalId`s for filters and tests for efficient lookup at runtime.
- Handles block constructs such as loops, conditionals, filters, macro calls, etc., producing jump instructions for control flow.
- Supports both rendering and type-checking profiles to generate optimized bytecode with type metadata optionally.

### Instruction Set

- Defined in `compiler/instructions.rs` as enum `Instruction<'source>`.
- Covers arithmetic ops (Add, Sub, Mul...), logical ops (Not), control flow (Jump, JumpIfFalse), stack ops (PushLoop, PopFrame), variable lookups (Lookup, StoreLocal), filters/tests application, macro handling (`BuildMacro`), and more.
- Instructions carry associated spans for precise error localization during execution.

### Control Flow Constructs

- `PendingBlock` structures manage code sections that require destination fixing later (e.g., forward jump targets within loops and branches).

---
**Diagram: AST to Bytecode Instruction Compilation**

```mermaid
classDiagram
    class CodeGenerator {
        -instructions: Instructions
        -filter_local_ids: BTreeMap<String, LocalId>
        -test_local_ids: BTreeMap<String, LocalId>
        +new()
        +add(instr: Instruction) usize
        +start_for_loop(with_loop_var: bool, recursive: bool, span: Span)
        +finish() (Instructions, BTreeMap<String, Instructions>)
    }

    class Instruction {
        <<enumeration>>
        EmitRaw
        Lookup
        Add
        JumpIfFalse
        PushLoop
        PopFrame
        BuildMacro
        ...
    }

    CodeGenerator "1" --> "*" Instruction : emits
```

Sources: `crates/dbt-jinja/minijinja/src/compiler/codegen.rs:80-209`(), `crates/dbt-jinja/minijinja/src/compiler/instructions.rs:1-260`().

---

## 3. Virtual Machine: State, Execution, and Stack

The heart of rendering is the `Vm` struct representing an interpreter of the compiled instructions.

### Vm Structure and Lifecycle

- `Vm<'env>` struct holds reference to immutable `Environment` and executes templates.
- Execution is an evaluation loop over bytecode instructions stored in `Instructions`.
- Supports stack frames (`Frame`), context (`Context`), and maintains loop state to handle constructs such as recursive loops.
- Manages a call stack, including macro call frames and variable scopes.

### Vm Components

- **Context and Frame:** These structs track the value environment per execution level, including local variables and loop contexts.
- **State:** Encapsulates run-time state and global symbol tables.
- **Loop Object:** Specialized `Loop` state object for iterating loops (track indices, flags for recursive or loop-variable-presence).
- Supports recursion detection with stack depth limits and special costs for calls like `include` or macros.

### Instructions Interpreter

- Each `Instruction` variant implements an execution path.
- Handles variables, arithmetic/logical ops, control flow jumps, filter/test application, output emission, macro calls, and more.
- Wraps calls with event listener notifications for function enter/exit tracking.
- Deals with complex Jinja behavior like `{% call %}` blocks where return values propagate through multiple stack levels as `CallerReturn`.

---
**Diagram: Execution Flow of Vm and Stack Interaction**

```mermaid
sequenceDiagram
    participant Vm
    participant Instructions
    participant FrameStack
    participant Context
    participant Listeners

    Vm->>Instructions: fetch next Instruction
    Vm->>Listeners: on_function_start()
    Vm->>FrameStack: push Frame / update Context
    Vm->>Context: variable lookup/set
    Vm->>Listeners: override_value() check
    Vm->>Vm: execute Instruction (arithmetic/flow)
    Vm->>Listeners: on_function_end()
    FrameStack-->>Vm: return from call / pop Frame
```

Sources: `crates/dbt-jinja/minijinja/src/vm/mod.rs:68-178`(), `crates/dbt-jinja/minijinja/src/vm/context.rs`(mentioned), `crates/dbt-jinja/minijinja/src/vm/loop_object.rs`(mentioned).

---

## 4. Rendering Event Listeners

Minijinja supports hooking into the rendering process through listeners:

### RenderingEventListener Trait

- Defined in `listener.rs`.
- Methods hook into macro invocation start/stop, raw template output emissions, branch overrides (`override_value`), loop iteration events, and introspection support.
- Useful for language server protocol (LSP) tooling, debugging, and capturing diagnostics during rendering.
- Listeners can request that introspective values used in tainted/stub contexts be replaced by hole markers for visual clarity.

### Listener Factories in dbt

- `dbt-jinja-utils/src/listener.rs` provides `RenderingEventListenerFactory` trait implementations that create and manage listeners lifecycle during rendering, including specialized macro span tracking and mangled reference warnings.
- Listeners maintain output position tracking (via `OutputTracker`) to associate output back to input spans.

---
**Diagram: Listener Integration in Rendering Pipeline**

```mermaid
graph LR
    TemplateRenderingProcess -->|emit events| RenderingEventListener[RenderingEventListener Trait]
    RenderingEventListener -->|observe| MacroStartEvent
    RenderingEventListener -->|observe| RawEmitEvent
    RenderingEventListener -->|override| override_value()
    RenderingEventListener -->|custom warnings| MangledRefWarningPrinter
```

Sources: `crates/dbt-jinja/minijinja/src/listener.rs:1-139`(), `crates/dbt-jinja-utils/src/listener.rs:1-178`().

---

## 5. Control Flow Graph (CFG)

Minijinja builds a control flow graph (CFG) for each compiled sequence of instructions. This facilitates:

- Analysis of branch and loop structures.
- Optimization and static analysis of macro calls and template code.
- Debugging support and visualization.

### CFG Structure

- `CFG` struct contains a vector of `BasicBlock`s.
- Each `BasicBlock` covers a continuous range of instructions and tracks predecessor and successor blocks with edge kinds (conditional, unconditional, fallthrough).
- Blocks can carry metadata like current macro and source span.
- CFG can be output in graphviz DOT format for visualization.

### Building the CFG

- The CFG builder identifies basic block leaders (entry points).
- Branch and jump instructions define edges.
- Terminators like `Jump`, `JumpIfFalse`, `Return`, and `PopFrame` mark block end points.

---
**Diagram: Control Flow Graph Example**

```mermaid
graph TD
    B0["BasicBlock B0: 0..5"] -->|JumpIfFalse| B1["BasicBlock B1: 6..10"]
    B0 -->|FallThrough| B2["BasicBlock B2: 11..15"]
    B1 -->|Jump| B3["BasicBlock B3: 16..20"]
    B2 -->|FallThrough| B3
```

Sources: `crates/dbt-jinja/minijinja/src/compiler/cfg.rs:1-205`().

---

## 6. Type Checking and Metadata (`typemeta`)

Minijinja optional type checking enhances early error detection in templates and supports tooling.

### TypeWithConstraint

- A wrapper around the core `Type` that can contain additional constraints on nested attributes or subscripts.
- Supports recursive queries for attributes and subscript operations during typechecking.

### Introspective Calls

- The system distinguishes "introspective" adapter method calls (e.g., `get_columns_in_relation`) which generate warehouse-dependent metadata.
- Typechecking marks macros transitively reaching these calls as returning tainted/stub values to prevent false assumptions about determinism.

### Typechecking Event Listener

- Hooks into the compilation and interpretation cycle to check argument compatibility, resolves function types, and warns on type mismatches or unknown attributes.
  
---
**Diagram: TypeWithConstraint and Introspective Call Workflow**

```mermaid
classDiagram
    class TypeWithConstraint {
        -inner: Type
        -constraint: BTreeMap<Part, TypeWithConstraint>
        +get_attribute(name: &str)
        +subscript(index: &TypeWithConstraint)
        +is_subtype_of(other: &TypeWithConstraint)
        +union(other: &TypeWithConstraint)
    }

    class IntrospectiveCalls {
        <<enumeration>>
        execute
        get_relation
        list_schemas
        ...
    }

    TypeWithConstraint *-- IntrospectiveCalls : "taints if transitively calls"
```

Sources: `crates/dbt-jinja/minijinja/src/vm/typemeta.rs:1-204`().

---

## 7. Summary Diagram: System Components and Code Artifacts

```mermaid
graph TD
    A[Template Source String] --> B[Lexer/Tokenizer: TokenStream (parser.rs)]
    B --> C[Parser -> AST (parser.rs)]
    C --> D[CodeGenerator -> Instructions (codegen.rs)]
    D --> E[CFG Construction (cfg.rs)]
    E --> F[Vm Executes Instructions (vm/mod.rs)]
    F --> G[RenderingEventListeners (listener.rs, dbt-jinja-utils/listener.rs)]
    F --> H[Typechecking Metadata (typemeta.rs)]

    subgraph minijinja Compiler and VM
        B
        C
        D
        E
        F
        G
        H
    end

    subgraph Natural Language Concepts
        I["Parsing"]
        J["Code Generation"]
        K["Execution / Evaluation"]
        L["Event Listening / Introspection"]
        M["Type Checking"]
    end

    I --> B
    I --> C
    J --> D
    J --> E
    K --> F
    L --> G
    M --> H
```

---

# Conclusion

The minijinja compiler and VM subsystem is a richly layered engine that transforms text template input through tokenization and parsing into an AST, generates and optimizes bytecode instructions supported by a control flow graph, and interprets those instructions in a virtual machine environment with detailed event hooks and type metadata for introspection and error reporting.

This architecture balances the high-level expressive flexibility of Jinja2-style templating with rigorous type-aware safety and detailed rendering diagnostics, integrated seamlessly into dbt’s Rust core.

---

# References

- `crates/dbt-jinja/minijinja/src/compiler/parser.rs:129-220`  
- `crates/dbt-jinja/minijinja/src/compiler/codegen.rs:80-209`  
- `crates/dbt-jinja/minijinja/src/compiler/instructions.rs:1-260`  
- `crates/dbt-jinja/minijinja/src/vm/mod.rs:68-178`  
- `crates/dbt-jinja/minijinja/src/listener.rs:1-139`  
- `crates/dbt-jinja-utils/src/listener.rs:1-178`  
- `crates/dbt-jinja/minijinja/src/compiler/cfg.rs:1-205`  
- `crates/dbt-jinja/minijinja/src/vm/typemeta.rs:1-204`

---

# Page: Values, Filters and Python Compatibility

# Values, Filters and Python Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/introspective_taint.rs](crates/dbt-adapter/src/introspective_taint.rs)
- [crates/dbt-jinja-ctx/src/objects/run.rs](crates/dbt-jinja-ctx/src/objects/run.rs)
- [crates/dbt-jinja/Cargo.lock.msrv](crates/dbt-jinja/Cargo.lock.msrv)
- [crates/dbt-jinja/minijinja-contrib/Cargo.toml](crates/dbt-jinja/minijinja-contrib/Cargo.toml)
- [crates/dbt-jinja/minijinja-contrib/src/filters/datetime.rs](crates/dbt-jinja/minijinja-contrib/src/filters/datetime.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/date.rs](crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/date.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/datetime.rs](crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/datetime.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/mod.rs](crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/mod.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/strptime.rs](crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/strptime.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/time.rs](crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/time.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/tzinfo.rs](crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/tzinfo.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/pytz.rs](crates/dbt-jinja/minijinja-contrib/src/modules/pytz.rs)
- [crates/dbt-jinja/minijinja-contrib/src/modules/re.rs](crates/dbt-jinja/minijinja-contrib/src/modules/re.rs)
- [crates/dbt-jinja/minijinja-contrib/src/pycompat.rs](crates/dbt-jinja/minijinja-contrib/src/pycompat.rs)
- [crates/dbt-jinja/minijinja-contrib/src/testing.rs](crates/dbt-jinja/minijinja-contrib/src/testing.rs)
- [crates/dbt-jinja/minijinja-contrib/tests/pycompat.rs](crates/dbt-jinja/minijinja-contrib/tests/pycompat.rs)
- [crates/dbt-jinja/minijinja/src/arg_utils.rs](crates/dbt-jinja/minijinja/src/arg_utils.rs)
- [crates/dbt-jinja/minijinja/src/dispatch_object.rs](crates/dbt-jinja/minijinja/src/dispatch_object.rs)
- [crates/dbt-jinja/minijinja/src/filters.rs](crates/dbt-jinja/minijinja/src/filters.rs)
- [crates/dbt-jinja/minijinja/src/macros.rs](crates/dbt-jinja/minijinja/src/macros.rs)
- [crates/dbt-jinja/minijinja/src/tests.rs](crates/dbt-jinja/minijinja/src/tests.rs)
- [crates/dbt-jinja/minijinja/src/utils.rs](crates/dbt-jinja/minijinja/src/utils.rs)
- [crates/dbt-jinja/minijinja/src/value/argtypes.rs](crates/dbt-jinja/minijinja/src/value/argtypes.rs)
- [crates/dbt-jinja/minijinja/src/value/deserialize.rs](crates/dbt-jinja/minijinja/src/value/deserialize.rs)
- [crates/dbt-jinja/minijinja/src/value/function_object.rs](crates/dbt-jinja/minijinja/src/value/function_object.rs)
- [crates/dbt-jinja/minijinja/src/value/introspective.rs](crates/dbt-jinja/minijinja/src/value/introspective.rs)
- [crates/dbt-jinja/minijinja/src/value/mod.rs](crates/dbt-jinja/minijinja/src/value/mod.rs)
- [crates/dbt-jinja/minijinja/src/value/object.rs](crates/dbt-jinja/minijinja/src/value/object.rs)
- [crates/dbt-jinja/minijinja/src/value/ops.rs](crates/dbt-jinja/minijinja/src/value/ops.rs)
- [crates/dbt-jinja/minijinja/src/vm/context.rs](crates/dbt-jinja/minijinja/src/vm/context.rs)
- [crates/dbt-jinja/minijinja/src/vm/macro_object.rs](crates/dbt-jinja/minijinja/src/vm/macro_object.rs)
- [crates/dbt-jinja/minijinja/src/vm/state.rs](crates/dbt-jinja/minijinja/src/vm/state.rs)
- [crates/dbt-jinja/minijinja/tests/inputs/filters.txt](crates/dbt-jinja/minijinja/tests/inputs/filters.txt)
- [crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@debug.txt.snap](crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@debug.txt.snap)
- [crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@filters.txt.snap](crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@filters.txt.snap)
- [crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@tojson.txt.snap](crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@tojson.txt.snap)
- [crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@undefined.txt.snap](crates/dbt-jinja/minijinja/tests/snapshots/test_templates__vm@undefined.txt.snap)
- [crates/dbt-jinja/minijinja/tests/test_filters.rs](crates/dbt-jinja/minijinja/tests/test_filters.rs)
- [crates/dbt-jinja/minijinja/tests/test_render.rs](crates/dbt-jinja/minijinja/tests/test_render.rs)
- [crates/dbt-jinja/minijinja/tests/test_undefined.rs](crates/dbt-jinja/minijinja/tests/test_undefined.rs)
- [crates/dbt-jinja/minijinja/tests/test_value.rs](crates/dbt-jinja/minijinja/tests/test_value.rs)

</details>



This page provides an in-depth exploration of the value and object model underlying the MiniJinja template engine used in dbt, the dispatch objects for macro resolution, the filter system, and the Python compatibility layers provided via the `minijinja-contrib` extensions. Additionally, it covers the specialized Python-compatible modules in the datetime, regex, and pytz spaces that are reimplemented to run natively in MiniJinja.

---

## 1. Value/Object Model in MiniJinja

### Overview

In MiniJinja, all data manipulated in templates is represented by a unified dynamic type called `Value`. This abstraction encapsulates standard primitives like integers, floats, booleans, strings, and containers, as well as complex or user-defined dynamic objects implementing the `Object` trait.

This dynamic typing system provides flexibility for template authors, allowing natural conversion and interaction with Rust types while enabling advanced features like lazy evaluation, trait-based polymorphism, and integration with serde serializers.

### Core Concepts and Implementations

- **Value Creation and Conversion**:  
  - `Value` instances are typically created using the `From` trait, for example from integers, booleans, or collections like maps and sequences.  
  - Lazy iteration is supported via `Value::make_iterable` which takes a closure producing an iterator for deferred enumeration.  
  - Values can also be created from serde serializable types via `Value::from_serialize`.  
  - Conversion back from `Value` to Rust types is supported with the `TryFrom` trait.

- **Dynamic Objects**:  
  Objects implementing the `Object` trait can be embedded inside a `Value`. The `Object` trait defines methods for:  
  - `repr() -> ObjectRepr`: Describes the abstraction type (map, sequence, iterable) of the object. Defaults to map.  
  - `get_value(&self, key: &Value) -> Option<Value>`: Retrieves a value associated with a key or index.  
  - `enumerate(&self) -> Enumerator`: Lists keys/indexes for iteration.  
  Typical use cases include user-defined structs or sequences, mutable data structures, or runtime computed views like loops or macros.

- **Immutability and Memory Management**:  
  Values are immutable but internally reference counted for efficiency in copying. Special care is taken to avoid cycles that can cause memory leaks.

- **Special Values**:  
  - `Value::UNDEFINED` represents an undefined or missing value that differs from `None` (Python `None`-like null value).  
  - Invalid values represent errors encountered during serialization or iteration.

### Example: Object Implementation for Struct and Sequence

```rust
use std::sync::Arc;
use minijinja::value::{Value, Object, Enumerator};

// Struct as a Map-like Object
#[derive(Debug)]
struct Point(f32, f32, f32);

impl Object for Point {
    fn get_value(self: &Arc<Self>, key: &Value) -> Option<Value> {
        match key.as_str()? {
            "x" => Some(Value::from(self.0)),
            "y" => Some(Value::from(self.1)),
            "z" => Some(Value::from(self.2)),
            _ => None,
        }
    }

    fn enumerate(self: &Arc<Self>) -> Enumerator {
        Enumerator::Str(&["x", "y", "z"])
    }
}
```

This allows template expressions like `{{ point.x }}` or iterating over keys `x, y, z`.

### Data Flow Diagram: Value Creation and Use

```mermaid
graph LR
  A[Primitive or Rust Collection] -->|From Trait| B[Value]
  B --> C[Dynamic Object?]
  C -- Yes --> D[Object Trait Impl]
  C -- No --> E[Primitive Value Representation]
  D --> F[Template Evaluation Uses Value]
  E --> F
```

---

## 2. Dispatch Objects

To handle macro dispatching, dbt implements the `DispatchObject` which encapsulates the invocation of dbt macros within the MiniJinja environment.

### Key Fields

- `macro_name`: The name of the macro to call.
- `package_name`: Optional package to dispatch in.
- `strict`: When true, dispatches strictly to the given package only.
- `auto_execute`: If true, the object executes immediately when called.
- `context`: Optional context value for macro resolution.

### Macro Dispatch Logic

- In strict mode, attempts to call the macro in the specified package directly.
- In relaxed mode, follows a layered search prioritizing adapter namespaces, package dependencies, and default fallbacks.
- Prefixes from adapter dialects are tried for adapter-dispatched macros.
- The method `call` on `DispatchObject` triggers the macro execution, handling errors and fallback attempts.

### Data Flow: DispatchObject Macro Resolution

```mermaid
flowchart TD
    Start[Invoke DispatchObject.call()]
    Start --> CheckStrict{strict?}
    CheckStrict -- true --> SearchPackage
    SearchPackage --> ExecuteIfFound[Execute macro if found]
    ExecuteIfFound -->|Success| ReturnValue
    ExecuteIfFound -->|Not Found| ReturnError
    CheckStrict -- false --> GatherPackages[Get search packages]
    GatherPackages --> forEachPackage[For each package]
    forEachPackage --> forEachPrefix[For each adapter prefix]
    forEachPrefix --> TryMacro[Try macro with prefix and package]
    TryMacro -->|Found| ReturnValue
    TryMacro -->|Not Found| ContinueLoops
    ContinueLoops --> FinallyFallback[Try fallback namespace]
    FinallyFallback -->|Found| ReturnValue
    FinallyFallback -->|Not Found| ReturnError
```

---

## 3. Filters in MiniJinja

Filters are functions applied in templates to transform or format values. MiniJinja supports user-defined filters and built-in filters, with facilities to accept Rust types directly and automatically convert them.

### Characteristics

- Filters take the special `State` parameter as the first argument to share execution state or environment insights.
- Up to 4 additional parameters, optionally with `Option<T>` for optional arguments.
- Variadic filters supported via `Rest<T>`.
- Filters return either direct values convertible into `Value` or `Result<Value, Error>` for fallible filters.

### Example Filter

```rust
fn slugify(value: String) -> String {
    value.to_lowercase().split_whitespace().collect::<Vec<_>>().join("-")
}

// Register in environment
env.add_filter("slugify", slugify);
```

Used in template:

```jinja
{{ "Hello World"|slugify }}  {# Outputs: hello-world #}
```

---

## 4. Python Compatibility Layer (`minijinja-contrib::pycompat`)

To enhance compatibility with Python-based Jinja2 templates, the `minijinja-contrib` crate provides an unknown method callback implementing common Python methods on primitive types dynamically.

### Supported Methods

Examples include but are not limited to:

- Dictionary: `get`, `items`, `keys`, `values`, `to_dict`.
- List: `count`, `index`, `union`.
- String: `capitalize`, `casefold`, `center`, `count`, `endswith`, `startswith`, `strip`, `replace`, `lower`, `upper`, and many others.

### How it works

When MiniJinja encounters a method call on a primitive that does not directly exist, it invokes the `unknown_method_callback`. The callback matches the value kind and the method name, then performs corresponding Rust implementations for those methods, improving behavior predictability when porting Jinja2 templates.

### Usage Example

```rust
let mut env = Environment::new();
env.set_unknown_method_callback(minijinja_contrib::pycompat::unknown_method_callback);
```

This enables Pythonic method usage like `"foo".upper()`, or `dict.get("key", default)` directly in templates.

---

## 5. Specialized Python-compatible Modules

### 5.1 `py_datetime` Module

This module reimplements Python’s `datetime` functionality in MiniJinja:

- `PyDateTime`, `PyDate`, `PyTime` provide `datetime.datetime`, `datetime.date`, and `datetime.time` respectively.
- Supports naive and timezone-aware datetime values (`DateTimeState` enum).
- Uses the `chrono` and `chrono_tz` crates for date/time manipulation.
- Implements constructors, methods like `now()`, `fromisoformat()`, and comparison operations.
- Supports timezone handling including fixed offsets and `pytz`-style timezones via `PytzTimezone`.

The datetime classes implement the `Object` trait enabling methods to be called inside templates.

### 5.2 `pytz` Module

Supports timezone objects compatible with `datetime` timezone objects, allowing datetime-aware operations reflecting Python’s traditional pytz usage.

### 5.3 `re` Module

Partial implementation of Python’s `re` regex module:

- Provides functions such as `compile`, `match`, `search`, `fullmatch`, `findall`, `split`, `sub`.
- Utilizes the `fancy_regex` crate to replicate Python regex features like lookbehind and lookahead.
- Provides Python-like regex flags as dispatchable objects.
- Regex patterns are wrapped as an `Object` holding compiled `Regex`.

---

## Summary Diagram: From Natural Language Concepts to Code Entities

```mermaid
graph TD
  NL1["Template Data Values"] --> Code1["minijinja::value::Value"]
  NL2["Dynamic Template Objects"] --> Code2["minijinja::value::Object trait"]
  NL3["Macro Dispatching"] --> Code3["DispatchObject (minijinja::dispatch_object.rs)"]
  NL4["Filtering of Values"] --> Code4["Filter functions (minijinja::filters.rs)"]
  NL5["Python Methods on Primitives"] --> Code5["pycompat::unknown_method_callback"]
  NL6["Python datetime support"] --> Code6["py_datetime::PyDateTime and related classes"]
  NL7["Python regex support"] --> Code7["re module wrapper with fancy_regex"]

  NL1 --> Code1
  NL2 --> Code2
  NL3 --> Code3
  NL4 --> Code4
  NL5 --> Code5
  NL6 --> Code6
  NL7 --> Code7
```

---

## References and Sources

- MiniJinja `Value` and `Object` abstractions: `crates/dbt-jinja/minijinja/src/value/mod.rs (1-178)`, `crates/dbt-jinja/minijinja/src/value/object.rs (1-190)`  
- DispatchObject macro dispatch logic: `crates/dbt-jinja/minijinja/src/dispatch_object.rs (1-154)`  
- Filter system implementation: `crates/dbt-jinja/minijinja/src/filters.rs (1-192)`  
- Python compatibility unknown methods: `crates/dbt-jinja/minijinja-contrib/src/pycompat.rs (1-205)`  
- Python datetime module reimpl: `crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/datetime.rs (1-173)`, `crates/dbt-jinja/minijinja-contrib/src/modules/py_datetime/date.rs (1-203)`  
- Python regex module partial reimpl: `crates/dbt-jinja/minijinja-contrib/src/modules/re.rs (1-205)`  
- MiniJinja VM state and `State` struct: `crates/dbt-jinja/minijinja/src/vm/state.rs (1-162)`  
- MiniJinja argument parsing (ArgParser): `crates/dbt-jinja/minijinja/src/arg_utils.rs (1-205)`  
- Tests showing usage of Values and Objects: `crates/dbt-jinja/minijinja/tests/test_value.rs (1-259)`

---

This collection of modules, abstractions, and extension crates collectively enable dbt’s template system to run Python-Jinja-compatible templates with complex value manipulation, dynamic dispatch, standard filters, and Python stdlib-like modules for datetime and regex—all implemented efficiently in Rust and integrated into the MiniJinja VM.

---

# Page: dbt Jinja Contexts and Builtins

# 4.3 dbt Jinja Contexts and Builtins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/engine/concat_batches.rs](crates/dbt-adapter/src/engine/concat_batches.rs)
- [crates/dbt-adapter/src/load_store.rs](crates/dbt-adapter/src/load_store.rs)
- [crates/dbt-agate/Cargo.toml](crates/dbt-agate/Cargo.toml)
- [crates/dbt-agate/src/column.rs](crates/dbt-agate/src/column.rs)
- [crates/dbt-agate/src/columns.rs](crates/dbt-agate/src/columns.rs)
- [crates/dbt-agate/src/converters.rs](crates/dbt-agate/src/converters.rs)
- [crates/dbt-agate/src/data_type.rs](crates/dbt-agate/src/data_type.rs)
- [crates/dbt-agate/src/decimal.rs](crates/dbt-agate/src/decimal.rs)
- [crates/dbt-agate/src/flat_record_batch.rs](crates/dbt-agate/src/flat_record_batch.rs)
- [crates/dbt-agate/src/hashers.rs](crates/dbt-agate/src/hashers.rs)
- [crates/dbt-agate/src/lib.rs](crates/dbt-agate/src/lib.rs)
- [crates/dbt-agate/src/print_table.rs](crates/dbt-agate/src/print_table.rs)
- [crates/dbt-agate/src/row.rs](crates/dbt-agate/src/row.rs)
- [crates/dbt-agate/src/rows.rs](crates/dbt-agate/src/rows.rs)
- [crates/dbt-agate/src/table.rs](crates/dbt-agate/src/table.rs)
- [crates/dbt-agate/src/table_set.rs](crates/dbt-agate/src/table_set.rs)
- [crates/dbt-agate/src/vec_of_rows.rs](crates/dbt-agate/src/vec_of_rows.rs)
- [crates/dbt-common/src/behavior_flags.rs](crates/dbt-common/src/behavior_flags.rs)
- [crates/dbt-frontend-common/src/utils.rs](crates/dbt-frontend-common/src/utils.rs)
- [crates/dbt-jinja-ctx/src/compile.rs](crates/dbt-jinja-ctx/src/compile.rs)
- [crates/dbt-jinja-ctx/src/lib.rs](crates/dbt-jinja-ctx/src/lib.rs)
- [crates/dbt-jinja-ctx/src/objects/lookup.rs](crates/dbt-jinja-ctx/src/objects/lookup.rs)
- [crates/dbt-jinja-ctx/src/objects/parse.rs](crates/dbt-jinja-ctx/src/objects/parse.rs)
- [crates/dbt-jinja-ctx/src/register.rs](crates/dbt-jinja-ctx/src/register.rs)
- [crates/dbt-jinja-ctx/src/resolve.rs](crates/dbt-jinja-ctx/src/resolve.rs)
- [crates/dbt-jinja-ctx/src/run.rs](crates/dbt-jinja-ctx/src/run.rs)
- [crates/dbt-jinja-ctx/tests/common/jinja_ctx_slt.rs](crates/dbt-jinja-ctx/tests/common/jinja_ctx_slt.rs)
- [crates/dbt-jinja-ctx/tests/compile_base.rs](crates/dbt-jinja-ctx/tests/compile_base.rs)
- [crates/dbt-jinja-ctx/tests/compile_node.rs](crates/dbt-jinja-ctx/tests/compile_node.rs)
- [crates/dbt-jinja-ctx/tests/data/jinja_ctx_slt/cross_phase_keyset.slt](crates/dbt-jinja-ctx/tests/data/jinja_ctx_slt/cross_phase_keyset.slt)
- [crates/dbt-jinja-ctx/tests/data/jinja_ctx_slt/resolve_base_basics.slt](crates/dbt-jinja-ctx/tests/data/jinja_ctx_slt/resolve_base_basics.slt)
- [crates/dbt-jinja-ctx/tests/data/jinja_ctx_slt/resolve_model_basics.slt](crates/dbt-jinja-ctx/tests/data/jinja_ctx_slt/resolve_model_basics.slt)
- [crates/dbt-jinja-ctx/tests/jinja_ctx_slt.rs](crates/dbt-jinja-ctx/tests/jinja_ctx_slt.rs)
- [crates/dbt-jinja-ctx/tests/operation.rs](crates/dbt-jinja-ctx/tests/operation.rs)
- [crates/dbt-jinja-ctx/tests/resolve_base.rs](crates/dbt-jinja-ctx/tests/resolve_base.rs)
- [crates/dbt-jinja-ctx/tests/resolve_model.rs](crates/dbt-jinja-ctx/tests/resolve_model.rs)
- [crates/dbt-jinja-ctx/tests/run_node.rs](crates/dbt-jinja-ctx/tests/run_node.rs)
- [crates/dbt-jinja-ctx/tests/snapshots/compile_base__compile_base_ctx_schema.snap](crates/dbt-jinja-ctx/tests/snapshots/compile_base__compile_base_ctx_schema.snap)
- [crates/dbt-jinja-ctx/tests/snapshots/compile_node__compile_node_ctx_schema.snap](crates/dbt-jinja-ctx/tests/snapshots/compile_node__compile_node_ctx_schema.snap)
- [crates/dbt-jinja-ctx/tests/snapshots/operation__operation_ctx_schema.snap](crates/dbt-jinja-ctx/tests/snapshots/operation__operation_ctx_schema.snap)
- [crates/dbt-jinja-ctx/tests/snapshots/resolve_base__resolve_base_ctx_schema.snap](crates/dbt-jinja-ctx/tests/snapshots/resolve_base__resolve_base_ctx_schema.snap)
- [crates/dbt-jinja-ctx/tests/snapshots/resolve_model__resolve_model_ctx_schema.snap](crates/dbt-jinja-ctx/tests/snapshots/resolve_model__resolve_model_ctx_schema.snap)
- [crates/dbt-jinja-ctx/tests/snapshots/run_node__run_node_ctx_schema.snap](crates/dbt-jinja-ctx/tests/snapshots/run_node__run_node_ctx_schema.snap)
- [crates/dbt-jinja-utils/src/environment_builder.rs](crates/dbt-jinja-utils/src/environment_builder.rs)
- [crates/dbt-jinja-utils/src/flags.rs](crates/dbt-jinja-utils/src/flags.rs)
- [crates/dbt-jinja-utils/src/functions/base.rs](crates/dbt-jinja-utils/src/functions/base.rs)
- [crates/dbt-jinja-utils/src/functions/contract_error.rs](crates/dbt-jinja-utils/src/functions/contract_error.rs)
- [crates/dbt-jinja-utils/src/invocation_args.rs](crates/dbt-jinja-utils/src/invocation_args.rs)
- [crates/dbt-jinja-utils/src/invocation_graph.rs](crates/dbt-jinja-utils/src/invocation_graph.rs)
- [crates/dbt-jinja-utils/src/jinja_environment.rs](crates/dbt-jinja-utils/src/jinja_environment.rs)
- [crates/dbt-jinja-utils/src/phases/compile/compile_config.rs](crates/dbt-jinja-utils/src/phases/compile/compile_config.rs)
- [crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs](crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs)
- [crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs](crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs)
- [crates/dbt-jinja-utils/src/phases/load/init.rs](crates/dbt-jinja-utils/src/phases/load/init.rs)
- [crates/dbt-jinja-utils/src/phases/mod.rs](crates/dbt-jinja-utils/src/phases/mod.rs)
- [crates/dbt-jinja-utils/src/phases/parse/init.rs](crates/dbt-jinja-utils/src/phases/parse/init.rs)
- [crates/dbt-jinja-utils/src/phases/parse/resolve_context.rs](crates/dbt-jinja-utils/src/phases/parse/resolve_context.rs)
- [crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs](crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs)
- [crates/dbt-jinja-utils/src/phases/run/mod.rs](crates/dbt-jinja-utils/src/phases/run/mod.rs)
- [crates/dbt-jinja-utils/src/phases/run/run_config.rs](crates/dbt-jinja-utils/src/phases/run/run_config.rs)
- [crates/dbt-jinja-utils/src/phases/run/run_node_context.rs](crates/dbt-jinja-utils/src/phases/run/run_node_context.rs)
- [crates/dbt-jinja-utils/src/typecheck.rs](crates/dbt-jinja-utils/src/typecheck.rs)
- [crates/dbt-jinja-utils/src/utils.rs](crates/dbt-jinja-utils/src/utils.rs)
- [crates/dbt-parser/src/resolve/resolve_exposures.rs](crates/dbt-parser/src/resolve/resolve_exposures.rs)
- [crates/dbt-parser/src/resolve/resolve_tests/resolve_unit_tests.rs](crates/dbt-parser/src/resolve/resolve_tests/resolve_unit_tests.rs)
- [crates/dbt-parser/src/tests.rs](crates/dbt-parser/src/tests.rs)
- [crates/dbt-schemas/src/schemas/project/configs/config_keys.rs](crates/dbt-schemas/src/schemas/project/configs/config_keys.rs)

</details>



This page documents the design and implementation of the Jinja rendering contexts and builtin function registration process across different phases within dbt’s Jinja integration. It covers how dbt builds the Jinja environment using the `dbt-jinja-utils` crate, and elaborates on the distinct contexts for the Load, Parse, Compile, and Run phases. Further, it details the registration of shared base functions, the node resolution functions exposed as Jinja builtins, and the interplay with Agate tables (dbt’s immutable table representation used in Jinja values).

---

## Purpose and Scope

dbt relies heavily on Jinja templating to allow flexible SQL generation, configurations, and macro definitions. The Jinja execution environment must be carefully controlled and extended with dbt-specific builtins and contexts to expose functionality such as `ref()`, `source()`, and access to catalog and graph metadata.

This page explores:

- The *environment building* for Jinja in dbt via `JinjaEnvBuilder`.
- The *phase-specific contexts*: how each phase—Load, Parse, Compile, and Run—builds a tailored Jinja context overlay for its operations.
- The registration and implementation of *fundamental shared functions* and *node resolver functions* as Jinja globals and callables.
- The use of *Agate tables* as immutable, efficient table representations passed into Jinja.
- The data flow of context construction and function call handling in rendering.
- Connections and abstractions built on top of Minijinja (dbt’s fork of Jinja in Rust) and the `dbt-jinja-ctx` crate.

---

## 1. Environment Building with `JinjaEnvBuilder`

At the core of dbt’s Jinja integration lies the `JinjaEnvBuilder` struct, responsible for configuring and returning a `Minijinja::Environment` instance customized for dbt’s needs.

### Key features:

- Allows setting adapter context (`Adapter`), root package name, macros, globals, extra dialects, IO args, and warning/error behaviors.
- Registers core base functions (shared across all phases) using `register_base_functions`.
- Detects if dbt is in replay mode to tweak macro definitions accordingly.
- Adds globals like `ROOT_PACKAGE_NAME` to enable macro namespace handling.
- Supports additional macro packages for multi-adapter support.

### Usage Highlights:

- The builder is used in `initialize_parse_jinja_environment` ([crates/dbt-jinja-utils/src/phases/parse/init.rs:110-177]()) to create the parse-phase environment.
- It is also a basis for environments in other phases (compile, run).

### Code Snippet for Builder Use:

```rust
let mut env = JinjaEnvBuilder::new()
    .with_root_package(root_package.clone())
    .with_adapter(adapter.clone())
    .with_globals(globals)
    .try_with_macros(MacroUnitsWrapper::new(macro_units))? // Registers macros
    .build()?;
```

**Sources:** crates/dbt-jinja-utils/src/environment_builder.rs [1-169](), crates/dbt-jinja-utils/src/phases/parse/init.rs [110-177]()

---

## 2. Phase-Specific Jinja Contexts

dbt defines distinct context-building logic for each main compilation/execution phase. Each context overlays the global environment with phase-specific functions, variables, and objects.

### 2.1 Parse Phase Context

- Constructed via `build_resolve_model_context` ([crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs]).
- Key objects in the context include:
  - `this` — a relation object representing the current model’s database relation.
  - Builtin functions: `ref`, `source`, `function`, `metric` implemented as `MinijinjaValue` objects which internally resolve via the node resolver.
  - A config object exposing node `enabled` state and related flags.
  - The node model itself, partially deserialized but wrapped for lazy evaluation.
- Passes along SQL resources for deferred SQL object tracking during parsing.
- Supports validation of references pre-compilation.

Diagram: Parse Phase Context Data Flow

```mermaid
graph TD
    A["ModelConfig & Metadata"] -->|Input| B[build_resolve_model_context]
    B --> C["'this' relation (RelationObject)"]
    B --> D["ref, source, function, metric functions (MinijinjaValue objects)"]
    B --> E[Parse Config Object]
    B --> F[Node Model Object (lazy)]
    B --> G[BTreeMap<String, MinijinjaValue> parsed context]

    subgraph Parse Phase Context
        C
        D
        E
        F
        G
    end
```

**Sources:** crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs [1-188]()

### 2.2 Compile Phase Context

- Built via `build_compile_node_context_inner` ([crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs]).
- Wraps and extends the base context with:
  - Validated `ref()`, `source()`, and `function()` callables with dependency validation enforced.
  - A lazily computed graph object accessed via `LazyFlatGraph`.
  - Result caching functions: `store_result` and `load_result`.
  - Broadcasts target package name and node being compiled.
- Maintains a DashMap to store runtime hybrid context objects.
- Supports deferred node linking and calibration of relations.

Diagram: Compile Phase Context Composition

```mermaid
graph LR
    A[Base Context (from Parse/Load)] --> B[build_compile_node_context_inner]
    B --> C["ref() with dependency validation"]
    B --> D["source() with dependency validation"]
    B --> E["function() with dependency validation"]
    B --> F[LazyFlatGraph (Graph of nodes)]
    B --> G["store_result() / load_result() functions"]
    B --> H["Node and target package info"]
```

**Sources:** crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs [129-194](), crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs [33-175]()

### 2.3 Run Phase Context

- Built in `build_run_node_context` ([crates/dbt-jinja-utils/src/phases/run/run_node_context.rs]).
- Includes:
  - `this` relation object for referencing the current node's relation.
  - Database, schema, and identifier strings for node metadata.
  - Pre-hooks and post-hooks serialized as callable lists.
  - The config object reflecting execution-time config.
  - Full resolved node metadata object exposed in Jinja.
- Handles mutable context fields that reflect the node's execution environment.
- Uses `AgateTable` for table passing in Jinja values during run (see Section 4).
  
**Sources:** crates/dbt-jinja-utils/src/phases/run/run_node_context.rs [1-187]()

---

## 3. Base Functions Registration

The core, reusable functions shared by all contexts are registered by the function `register_base_functions`, defined in `functions/base.rs`. These include:

- Python-like constants: `None`, `True`, `False` added for compatibility with dbt's Jinja templates.
- JSON/YAML serialization and deserialization functions (`fromjson`, `tojson`, `fromyaml`, `toyaml`).
- Logging and printing functions (`print`, `log`).
- Utility functions: `zip`, `set`, `try_or_compiler_error`, `local_md5`, `otel_trace_id` and others.
- Environment variable access wrappers (`env_var`).
- Warning and error handling (`exceptions` global with `warn_error_options`).
  
Example snippet from the registration sequence:

```rust
pub fn register_base_functions(env: &mut Environment, warn_error_options: WarnErrorOptions) {
    env.add_global("dbt_version", Value::from(crate::utils::DBT_VERSION));
    env.add_global("exceptions".to_owned(), Value::from_object(Exceptions { warn_error_options }));
    env.add_global("None", Value::from(()));
    env.add_global("True", Value::from(true));
    env.add_global("False", Value::from(false));

    env.add_func_func("fromjson", fromjson);
    env.add_func_func("tojson", tojson);
    env.add_function("print", print_fn());
    env.add_function("log", log_fn());
    // additional functions...
}
```

This function is called early in the environment build process to ensure these foundations are always available regardless of phase.

**Sources:** crates/dbt-jinja-utils/src/functions/base.rs [1-129]()

---

## 4. Node Resolver Functions in Jinja Contexts

Functions like `ref()`, `source()`, `function()`, and `metric()` are exposed as callable Jinja objects. They interact with the Node Resolver layer to resolve references to dbt nodes during rendering.

- Implemented as Rust structs supporting the Minijinja `Object` interface, wrapped as `MinijinjaValue::from_object`.
- Provide context-sensitive lookup of nodes by unique identifiers or reference strings.
- Validate allowed dependencies and report errors if referencing disallowed nodes.
- Configured differently depending on phase:
  - Parse Phase uses optimistic, pre-finalization config overlays.
  - Compile Phase validates references strictly.
  - Run Phase generally builds on the compiled context.

This resolver pattern is central to how dbt's Jinja environment performs semantic references inside SQL and macro code.

**Sources:** crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs [60-188](), crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs [33-175](), crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs [129-194]()

---

## 5. Agate Tables in Jinja Contexts

### Overview

- Agate tables (`dbt_agate::AgateTable`) represent immutable, efficient table data structures that can be seamlessly passed through Jinja values.
- Internally backed by Arrow `RecordBatch` and lazy row representations.
- Used primarily in run contexts where executed node results or macros yield tabular data.
- Supports various column and row operations optimized for Rust level and integrated with Jinja.

### Key Features:

- Lazy initialization of row tables (conversion to Jinja-compatible rows only on demand).
- Separation between Arrow and Jinja representations permits performant transformations.
- Provides column and row access via Jinja function interfaces.
- Exposed as `MinijinjaValue` objects that macros and runtime contexts can consume.

### Diagram: AgateTable Lifecycle and Integration with Jinja

```mermaid
graph TD
    A[Arrow RecordBatch] --> B[AgateTable Representation]
    B --> C{Lazily initialize}
    C -->|On demand| D[Jinja VecOfRows]
    D --> E[MinijinjaValue (Table) in Context]
    E --> F[Jinja Template / Macro]
```

This flow shows how agate tables transition from Arrow record batches to Jinja-usable objects in the rendering context.

**Sources:** crates/dbt-agate/src/table.rs [1-185](), crates/dbt-jinja-utils/src/phases/run/run_node_context.rs [1-187]()

---

## Data Flow and Rendering Phases Overview

To contextualize the above components, here is a high-level flow bridging natural language phase names with their principal code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Load Project and Profile"]
    B["Parse YAML and Models"]
    C["Compile SQL Models"]
    D["Run and Materialize Models"]
    end

    subgraph "Code Entity Space"
    L1["phases::load::init (Load Context)"]
    P1["phases::parse::init::initialize_parse_jinja_environment"]
    P2["phases::parse::resolve_model_context::build_resolve_model_context"]
    C1["phases::compile::compile_node_context::build_compile_node_context_inner"]
    C2["phases::compile_and_run_context::build_compile_base_ctx"]
    R1["phases::run::run_node_context::build_run_node_context"]
    B1["environment_builder::JinjaEnvBuilder"]
    F1["functions::base::register_base_functions"]
    end

    A --> L1
    B --> P1 --> P2
    P1 --> B1
    B1 --> F1
    P2 --> C1
    C1 --> C2
    C2 --> R1
```

This diagram links descriptive concepts of the dbt lifecycle phases with code location and struct/function names in the codebase.

**Sources:** crates/dbt-jinja-utils/src/environment_builder.rs [1-169](), crates/dbt-jinja-utils/src/phases/parse/init.rs [110-177](), crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs [60-188](), crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs [129-194](), crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs [33-175](), crates/dbt-jinja-utils/src/phases/run/run_node_context.rs [1-187]()

---

## Summary Table of Context Responsibilities and Key Elements

| Phase            | Context Builder Function                               | Key Exposed Variables/Functions                           | Purpose                                  |
|------------------|-------------------------------------------------------|----------------------------------------------------------|------------------------------------------|
| Load             | `phases::load::init` (briefly)                        | Partial top-level globals                                 | Load configs, init env                   |
| Parse            | `build_resolve_model_context`                         | `this`, `ref`, `source`, `function`, `metric`, `config` | Initial resolution of YAML and SQL       |
| Compile          | `build_compile_node_context_inner`                     | Validated `ref`, `source`, `function`, graph, `store_result`, `load_result` | Full dependency validation and graph    |
| Run              | `build_run_node_context`                               | `this`, `database`, `schema`, `identifier`, config, hooks, model, node | Materialize node with full runtime info  |
| Shared (all phases) | `register_base_functions`                             | `None`, `True`, `False`, `print`, `log`, `tojson` etc.  | Base Jinja builtin functions              |

---

# References

- `crates/dbt-jinja-utils/src/environment_builder.rs` lines 1-169
- `crates/dbt-jinja-utils/src/phases/parse/resolve_model_context.rs` lines 60-188
- `crates/dbt-jinja-utils/src/functions/base.rs` lines 1-129
- `crates/dbt-jinja-utils/src/phases/compile/compile_node_context.rs` lines 129-194
- `crates/dbt-jinja-utils/src/phases/compile_and_run_context.rs` lines 33-175
- `crates/dbt-jinja-utils/src/phases/run/run_node_context.rs` lines 1-187
- `crates/dbt-jinja-utils/src/phases/parse/init.rs` lines 110-177
- `crates/dbt-agate/src/table.rs` lines 1-185

---

This documentation provides a foundational technical understanding of how dbt constructs and manages Jinja contexts, exposing the key functions, objects, and data flows that empower the templating system throughout the dbt lifecycle.

---

# Page: Adapters and Database Connectivity

# Adapters and Database Connectivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/adapter/adapter_impl.rs](crates/dbt-adapter/src/adapter/adapter_impl.rs)
- [crates/dbt-adapter/src/adapter/mod.rs](crates/dbt-adapter/src/adapter/mod.rs)
- [crates/dbt-adapter/src/adapter/tests.rs](crates/dbt-adapter/src/adapter/tests.rs)
- [crates/dbt-adapter/src/cache.rs](crates/dbt-adapter/src/cache.rs)
- [crates/dbt-adapter/src/time_machine/semantic.rs](crates/dbt-adapter/src/time_machine/semantic.rs)
- [crates/dbt-loader/Cargo.toml](crates/dbt-loader/Cargo.toml)
- [crates/dbt-loader/src/load_packages.rs](crates/dbt-loader/src/load_packages.rs)
- [crates/dbt-loader/src/mod.rs](crates/dbt-loader/src/mod.rs)
- [crates/dbt-loader/tests/macro_test_harness/mod.rs](crates/dbt-loader/tests/macro_test_harness/mod.rs)
- [crates/dbt-loader/tests/macros/mod.rs](crates/dbt-loader/tests/macros/mod.rs)
- [crates/dbt-parser/Cargo.toml](crates/dbt-parser/Cargo.toml)
- [crates/dbt-parser/src/constants.rs](crates/dbt-parser/src/constants.rs)
- [crates/dbt-parser/src/lib.rs](crates/dbt-parser/src/lib.rs)

</details>



This section explains the core abstractions and mechanisms dbt uses to connect to databases, execute queries, and manage metadata. It describes dbt's adapter system, which abstracts away differences between data warehouses and their SQL dialects, and how Authentication, Relations, and Metadata introspection are integrated. This page provides a high-level overview and links to more detailed child pages explaining individual components in depth.

---

## Adapter Abstraction in dbt

dbt employs an **adapter pattern** to facilitate communication with different data warehouses and SQL engines. Each data warehouse has its own adapter implementation that maps dbt's platform-agnostic operations into warehouse-specific SQL and API calls.

The central entity is the `Adapter` struct (defined in `crates/dbt-adapter/src/adapter/mod.rs`), which internally holds two modes of operation using the enum `InnerAdapter`:

- **Parse phase adapter**: A lightweight adapter used during manifest parsing to provide stubs or shallow implementations.
- **Typed phase adapter**: The full-featured implementation used during model compilation and execution.

This separation allows dbt to optimize for correctness and performance during the compile phase versus the run phase.

The core functionalities of query execution, connection management, and relation caching are implemented primarily in the `AdapterImpl` type (`crates/dbt-adapter/src/adapter/adapter_impl.rs`). It integrates with multiple metadata adapters specialized for various warehouses (e.g., BigQuery, Snowflake, Databricks) to introspect schema information and track dataset state.

The adapter stores connection state per thread using thread-local storage to enable implicit connection management within Jinja macros without explicit connection passing.

```mermaid
flowchart TB
  subgraph NL [Natural Language]
    A[User runs dbt CLI command]
    B[Project manifest parse phase]
    C[Compile & Execute phase]
  end

  subgraph Code [Code Entities]
    ADAPTER[Adapter]
    INNERPARSE[InnerAdapter::Parse]
    INNERTYPED[InnerAdapter::Typed]
    ADAPTERIMPL[AdapterImpl]
    METADATA[MetadataAdapters (Snowflake, BigQuery, ...)]
    REL_CACHE[RelationCache]
    THREADLOCAL[Thread-local Connection]

    ADAPTER --> INNERPARSE
    ADAPTER --> INNERTYPED
    INNERTYPED --> ADAPTERIMPL
    ADAPTERIMPL --> METADATA
    ADAPTERIMPL --> REL_CACHE
    ADAPTERIMPL --> THREADLOCAL
  end

  A --> B --> C
  B -->|Uses| INNERPARSE
  C -->|Uses| INNERTYPED
  INNERTYPED -->|Delegates| METADATA
```

*Diagram: Adapter Pattern Natural Language to Code Mapping*

Sources: `crates/dbt-adapter/src/adapter/mod.rs:40-182`(), `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`()

---

## ADBC Drivers, Profiles, and Authentication

dbt uses the **ADBC (Arrow Database Connectivity)** interface to unify interactions with a variety of databases while leveraging columnar Arrow data formats.

Authentication and connection configuration are managed through **profiles** and **per-warehouse authentication intermediate representations (IRs)**. These abstractions enable consistent handling of credentials and network details independent of specific warehouses.

The `dbt-adbc` Rust crate manages driver manifests, installation, validation via checksums, and caching of connection artifacts through lease/cache directories. Authentication classes are mapped by backends, allowing for extendable support for new warehouses.

These capabilities simplify onboarding and configuration of diverse data warehouses as dbt targets.

Sources: `crates/dbt-adapter/src/adapter/mod.rs:1-99`(), `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`()

---

## Relations, Columns, and Metadata Introspection

The adapter encapsulates **Relation** objects representing database tables, views, and ephemeral entities, abstracting qualified names and type information in a warehouse-neutral way.

Metadata introspection is delegated to specialized **MetadataAdapter** implementations for each warehouse. These adapters perform schema inspection queries (e.g., SHOW TABLES), introspect columns, data types, and partitions, and detect schema changes (diffing).

The `RelationCache` stores schema and relation information locally with cache invalidation and dependency tracking to reduce repeated metadata calls.

Column builders and SQL type mappers manage translation between Arrow data types and warehouse-specific SQL types, supporting consistent type handling in macros and materializations.

```mermaid
classDiagram
  class Relation {
    <<trait>>
    +get_fully_qualified_name()
    +get_relation_type()
  }

  class MetadataAdapter {
    <<trait>>
    +list_relations()
    +get_columns()
    +get_partitions()
  }

  class RelationCache {
    +insert_relation(relation)
    +get_relation(relation)
    +evict_relation(relation)
  }

  Relation <|.. RelationObject
  AdapterImpl --> Relation
  AdapterImpl --> RelationCache
  AdapterImpl ..> MetadataAdapter
```

*Diagram: Key Interfaces for Relations and Metadata*

Sources: `crates/dbt-adapter/src/cache.rs:1-190`(), `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`()

---

## Bundled Macro Packages and Materializations

dbt embeds several **macro packages** tailored for supported warehouses inside the adapter crates. These packages contain SQL macro templates and materialization logic (e.g., for Snowflake, Databricks, BigQuery).

These macros implement reusable logic such as:

- Generating the correct DDL for tables and views
- Implementing generic tests
- Handling warehouse-specific SQL constructs

The embedded macros are pre-installed and served during project loading to reduce external dependencies and encourage uniformity.

Materializations invoke these macro packages to customize how models are materialized in each warehouse, facilitating cross-warehouse compatibility.

Sources: `crates/dbt-loader/src/load_packages.rs:29-197`()

---

## Time Machine: Record, Replay, and Validation

To enable reproducible testing and reliable snapshotting, dbt implements a **Time Machine** capability that records adapter operations semantically categorized as metadata reads, writes, cache operations, or pure computations.

The operation logs are stored in ADBC record-replay storage formats and can be replayed deterministically to validate downstream behavior or snapshot consistency.

By modeling dependency constraints between reads and writes at a semantic level, this system allows advanced validation of execution plans and data consistency over time.

Sources: `crates/dbt-adapter/src/time_machine/semantic.rs:1-180`()

---

## How These Components Fit Together

```mermaid
graph TD
  CLI["dbt CLI"]
  ManifestParse["Manifest Parse Phase"]
  CompileRun["Compile & Run Phase"]
  AdapterInterface["Adapter Interface (Adapter/AdapterImpl)"]
  MetadataAdapters["Metadata Adapters"]
  RelationCache["Relation Cache"]
  AuthProfiles["Authentication & Profiles"]
  MacroPackages["Embedded Macro Packages"]
  TimeMachine["Time Machine: Record & Replay"]

  CLI --> ManifestParse
  ManifestParse --> AdapterInterface
  CompileRun --> AdapterInterface

  AdapterInterface --> MetadataAdapters
  AdapterInterface --> RelationCache
  AdapterInterface --> AuthProfiles

  CompileRun --> MacroPackages
  AdapterInterface --> TimeMachine
```

This diagram illustrates the overall role of the adapter and its related components in the dbt lifecycle.

---

## Further Reading

This page serves as an overview. For detailed technical insights, see the corresponding child pages:

- [Adapter Core and Execution Engine](#5.1) — Deep dive into `Adapter` and `AdapterImpl` design, parse vs typed phases, query execution with retries, relation caching, and recording/replaying adapter calls.
- [ADBC Drivers, Profiles and Authentication](#5.2) — Detailed mechanisms for managing ADBC drivers, profile resolution, per-warehouse authentication IRs, and caching.
- [Relations, Columns and Metadata Introspection](#5.3) — Relation factories, SQL type systems, column builders, and per-warehouse metadata adapters.
- [Bundled Macro Packages and Materializations](#5.4) — Embedded macro assets, materialization macros, and the generic macro test harness.
- [Time Machine: Record, Replay and Validation](#5.5) — Semantic categorization of adapter operations, event recording and replay systems, and storage implementations.

---

# Summary

The adapter and database connectivity layer is foundational to dbt's architecture, abstracting heterogeneous warehouse behaviors into a unified programming model. This enables dbt to support a rich ecosystem of data warehouses, provide robust metadata introspection, support extensible macro materializations, and enable advanced testing and validation features through the Time Machine.

---

## Sources

- `crates/dbt-adapter/src/adapter/mod.rs:1-189`  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`  
- `crates/dbt-adapter/src/cache.rs:1-190`  
- `crates/dbt-adapter/src/time_machine/semantic.rs:1-180`  
- `crates/dbt-loader/src/load_packages.rs:29-197`

---

# Page: Adapter Core and Execution Engine

# Adapter Core and Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changes/unreleased/Fixes-20260914-133037.yaml](.changes/unreleased/Fixes-20260914-133037.yaml)
- [crates/adbc-record-replay/src/record.rs](crates/adbc-record-replay/src/record.rs)
- [crates/adbc-record-replay/src/replay.rs](crates/adbc-record-replay/src/replay.rs)
- [crates/adbc-record-replay/src/storage/sqlite.rs](crates/adbc-record-replay/src/storage/sqlite.rs)
- [crates/dbt-adapter-engine/Cargo.toml](crates/dbt-adapter-engine/Cargo.toml)
- [crates/dbt-adapter-engine/src/map_reduce.rs](crates/dbt-adapter-engine/src/map_reduce.rs)
- [crates/dbt-adapter-sql/src/statements.rs](crates/dbt-adapter-sql/src/statements.rs)
- [crates/dbt-adapter/Cargo.toml](crates/dbt-adapter/Cargo.toml)
- [crates/dbt-adapter/src/adapter/adapter_impl.rs](crates/dbt-adapter/src/adapter/adapter_impl.rs)
- [crates/dbt-adapter/src/adapter/mod.rs](crates/dbt-adapter/src/adapter/mod.rs)
- [crates/dbt-adapter/src/adapter/tests.rs](crates/dbt-adapter/src/adapter/tests.rs)
- [crates/dbt-adapter/src/cache.rs](crates/dbt-adapter/src/cache.rs)
- [crates/dbt-adapter/src/connection.rs](crates/dbt-adapter/src/connection.rs)
- [crates/dbt-adapter/src/engine/adapter_engine.rs](crates/dbt-adapter/src/engine/adapter_engine.rs)
- [crates/dbt-adapter/src/engine/adbc.rs](crates/dbt-adapter/src/engine/adbc.rs)
- [crates/dbt-adapter/src/engine/clickhouse.rs](crates/dbt-adapter/src/engine/clickhouse.rs)
- [crates/dbt-adapter/src/engine/mod.rs](crates/dbt-adapter/src/engine/mod.rs)
- [crates/dbt-adapter/src/mock/adapter.rs](crates/dbt-adapter/src/mock/adapter.rs)
- [crates/dbt-adapter/src/parse/adapter.rs](crates/dbt-adapter/src/parse/adapter.rs)
- [crates/dbt-adapter/src/record_batch.rs](crates/dbt-adapter/src/record_batch.rs)
- [crates/dbt-adapter/src/response.rs](crates/dbt-adapter/src/response.rs)
- [crates/dbt-adapter/src/time_machine/semantic.rs](crates/dbt-adapter/src/time_machine/semantic.rs)
- [crates/dbt-adbc/src/clickhouse.rs](crates/dbt-adbc/src/clickhouse.rs)
- [crates/dbt-adbc/src/lake_compute.rs](crates/dbt-adbc/src/lake_compute.rs)
- [crates/dbt-auth/src/clickhouse/mod.rs](crates/dbt-auth/src/clickhouse/mod.rs)
- [crates/dbt-auth/src/config.rs](crates/dbt-auth/src/config.rs)
- [crates/dbt-common/src/url.rs](crates/dbt-common/src/url.rs)
- [crates/dbt-df-providers/src/seed_io.rs](crates/dbt-df-providers/src/seed_io.rs)
- [crates/dbt-loader/Cargo.toml](crates/dbt-loader/Cargo.toml)
- [crates/dbt-loader/src/load_packages.rs](crates/dbt-loader/src/load_packages.rs)
- [crates/dbt-loader/src/mod.rs](crates/dbt-loader/src/mod.rs)
- [crates/dbt-loader/tests/macro_test_harness/mod.rs](crates/dbt-loader/tests/macro_test_harness/mod.rs)
- [crates/dbt-loader/tests/macros/mod.rs](crates/dbt-loader/tests/macros/mod.rs)
- [crates/dbt-parser/Cargo.toml](crates/dbt-parser/Cargo.toml)
- [crates/dbt-parser/src/constants.rs](crates/dbt-parser/src/constants.rs)
- [crates/dbt-parser/src/lib.rs](crates/dbt-parser/src/lib.rs)
- [crates/dbt-tasks-core/src/run_tasks_args.rs](crates/dbt-tasks-core/src/run_tasks_args.rs)
- [crates/dbt-tasks-sa/src/context.rs](crates/dbt-tasks-sa/src/context.rs)
- [crates/dbt-tasks-sa/src/run_adhoc.rs](crates/dbt-tasks-sa/src/run_adhoc.rs)
- [crates/dbt-tasks-sa/src/showable/mod.rs](crates/dbt-tasks-sa/src/showable/mod.rs)
- [crates/dbt-test-utils/src/task/check_compiled.rs](crates/dbt-test-utils/src/task/check_compiled.rs)
- [crates/dbt-test-utils/src/task/io.rs](crates/dbt-test-utils/src/task/io.rs)

</details>



This section describes the core architecture and implementation details of the Adapter layer and Execution Engine in dbt Fusion (dbt-core v2, Rust rewrite). It focuses on the `Adapter` and `AdapterImpl` abstractions, the distinction between parse and typed phases, the mock adapter for testing, the relation cache mechanism, engine implementations including query retries, comments, and the record/replay system.

---

## 1. Overview

The Adapter layer is the abstraction responsible for interfacing with various data warehouses and their drivers through a unified API. It decouples dbt's higher-level logic from the specifics of warehouse protocols.

Key concepts covered here:

- **Adapter and AdapterImpl**: Core types wrapping adapter state and database connectivity.
- **Parse vs Typed Phase**: Parse phase operates with a limited adapter that avoids DB queries; Typed phase performs real executions.
- **Mock Adapter**: For testing without hitting a real warehouse.
- **Relation Cache**: Caching of metadata about tables and relations from the warehouse.
- **Execution Engine**: Responsible for executing SQL queries, managing connections, retries, and telemetry.
- **Query Comments**: Added to queries for diagnostics.
- **Record/Replay**: Mechanism to capture and replay adapter operations for testing and validation.

---

## 2. Adapter and AdapterImpl

### Adapter

The `Adapter` struct is the main interface for adapter operations in dbt Fusion. It abstracts over two major modes via an enum `InnerAdapter`:

- `Parse(Box<ParseAdapterState>)`: Used during the *parse phase*. Returns minimal or default metadata to allow Jinja compilation without executing real queries.
- `Typed { adapter: Arc<AdapterImpl> }`: The fully typed implementation used during all other phases, carrying the actual engine and connection state.

```rust
pub struct Adapter {
    inner: InnerAdapter,
    time_machine: Option<TimeMachine>,         // For snapshot replay/testing
    cancellation_token: CancellationToken,     // Global CLI cancellation support
}
```

- `Adapter` delegates implementations to either `ParseAdapterState` or `AdapterImpl`.
- The adapter caches and manages connection state using thread-local variables (for concurrency without overhead).
- `Adapter::new_parse_phase_adapter()` constructs the parse-phase wrapper.
- `Adapter::new()` constructs the typed-phase adapter around an `Arc<AdapterImpl>`.

```mermaid
flowchart TB
    A[Adapter Outer] -->|contains| B[InnerAdapter]
    B --> C[ParseAdapterState] 
    B --> D[Arc<AdapterImpl>]

    subgraph "Parse Phase"
        C
    end
    
    subgraph "Typed Phase"
        D
    end
```

### AdapterImpl

`AdapterImpl` contains the warehouse-specific logic, implemented per adapter type (Snowflake, BigQuery, Databricks, etc.). It holds:

- Auth and configuration state.
- An execution **engine** (implementing the `AdapterEngine` trait).
- Relation cache reference.
- Quoting policy, type operations, statement splitters.
- Metadata adapters for introspection.
  
The core operations such as query execution, relation management, and locking happen in `AdapterImpl`.

Sources: [crates/dbt-adapter/src/adapter/mod.rs:104-174](), [crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158]()

---

## 3. Parse vs Typed Phase

dbt distinguishes two phases when working with adapters:

- **Parse Phase**: When parsing the project and compiling Jinja SQL templates, adapters run in a *shallow* mode (`ParseAdapterState`). It returns stubbed or default results without hitting the database. This allows fast compilation without live loads.
  - Tracks calls to `get_relation` and `get_columns_in_relation`.
  - Captures "unsafe" calls and executes but does not access a warehouse.
  - Stores observed calls to resolve dangling references.

- **Typed Phase**: Runs after parsing; real executions occur by calling through `AdapterImpl`. It performs live queries, mutations, relation introspection, and caching.

The adapter layer transparently switches between these phases. The `Adapter` enum variant efficiently dispatches calls to the correct implementation.

```mermaid
flowchart LR
    A["Compile/Parse Phase"] -->|"Adapter with ParseAdapterState"| P[ParseAdapterState]
    A -->|"Jinja calls to `get_relation`"| C[Capture calls, no DB]
    B["Run/Typed Phase"] -->|"Adapter with AdapterImpl"| D[AdapterImpl]
    B -->|"Execute SQL & Metadata introspection"| E[Warehouse Connection]
```

Sources: [crates/dbt-adapter/src/adapter/mod.rs:26-181](), [crates/dbt-adapter/src/parse/adapter.rs]()

---

## 4. Mock Adapter

The adapter can operate in a *mock mode* (`EngineMode::Mock`) where connections and query execution are stubbed out for testing or replay without a live warehouse.

- The `AdbcEngine` enum `EngineMode` controls this behavior allowing:
  - `Live`: Real execution on warehouse
  - `Mock`: Dummy stubs
- In mock mode:
  - SQL execution returns dummy results (empty record batches).
  - No real connections are established.
- Used in tests and replaying recorded runs.

This supports testing adapter logic and Jinja macros without needing an actual database.

```mermaid
flowchart TB
    E[AdbcEngine] -->|mode: Live| F[Real Connection]
    E -->|mode: Mock| G[Stub Connection]
    F --> H[Execute real SQL]
    G --> I[Return dummy results]
```

Sources: [crates/dbt-adapter/src/engine/adbc.rs:42-187](), [crates/dbt-adapter/src/adapter/tests.rs]()

---

## 5. Relation Cache

The adapter features a **relation cache** (`RelationCache`) that stores metadata about warehouse relations (i.e., tables, views) to reduce repeated metadata queries.

- The cache lives on the engine (`AdapterEngine::relation_cache()`).
- It prevents redundant network calls to the warehouse for relation metadata.
- Shared via an `Arc<RelationCache>` for concurrent safe access.
- Updated on write operations like `drop_relation`, `rename_relation`.
- Separate caches may exist for parse vs typed phases, with typed phase having access to a real, populated cache.

```mermaid
flowchart TB
    D[AdapterImpl] -->|holds| E[AdbcEngine]
    E -->|shares| F[RelationCache]
    F -->|caches| G[Relation Metadata]
    G -->|read repeatedly| E
```

Sources: [crates/dbt-adapter/src/adapter/mod.rs:27](), [crates/dbt-adapter/src/engine/adapter_engine.rs:70-140]()

---

## 6. Execution Engine

### AdapterEngine Trait

The engine is a trait abstraction `AdapterEngine` for all concrete engines that execute queries and manage connections:

```rust
pub trait AdapterEngine: Send + Sync {
    fn adapter_type(&self) -> AdapterType;

    fn backend(&self) -> Backend;

    fn quoting(&self) -> ResolvedQuoting;

    fn splitter(&self) -> &dyn StmtSplitter;

    fn type_ops(&self) -> &Arc<dyn TypeOps>;

    fn query_comment(&self) -> &QueryCommentConfig;

    fn config(&self, key: &str) -> Option<Cow<'_, str>>;

    fn get_config(&self) -> &AdapterConfig;

    fn relation_cache(&self) -> &Arc<RelationCache>;

    fn behavior(&self) -> &Arc<Behavior>;

    fn behavior_flag_overrides(&self) -> &BTreeMap<String, bool>;

    fn new_connection(&self, state: Option<&State>, node_id: Option<String>) -> AdapterResult<Box<dyn Connection>>;

    fn execute_with_options(
        &self,
        state: Option<&State>,
        ctx: &QueryCtx,
        conn: &'_ mut dyn Connection,
        sql: &str,
        options: Options,
        fetch: bool,
        token: CancellationToken,
    ) -> AdapterResult<RecordBatch>;
}
```

- Provides connection factory methods.
- Provides query execution with options.
- Allows access to configuration, quoting, caches, behaviors.
- Default methods for threading, mock mode, etc.

### AdbcEngine Implementation

`AdbcEngine` is one concrete adapter engine implementing `AdapterEngine` using ADBC drivers:

- Holds driver loading and connection pooling.
- Manages quoting and query comments.
- Supports mock engine mode.
- Tracks connection fingerprints for reuse.
- Maintains relation caches.

### Connection Management

- Uses thread-local connections managed by `ConnectionGuard`.
- Reuses connections per thread for efficient concurrency.
- Supports connection retry policies via `ConnectionRetryPolicy`.
- Allows cancellation tokens integration.

```mermaid
flowchart TD
    subgraph "Execution Pipeline"
      UI[Run Request]
      JINJA[Jinja Context/Adapter call]
      ADAPTER[Adapter -> AdapterImpl]
      ENGINE[AdapterEngine (AdbcEngine)]
      CONN[ConnectionGuard / Thread-local connection]
      DB[Warehouse Driver]
    end

    UI --> JINJA --> ADAPTER --> ENGINE --> CONN --> DB
```

Sources: [crates/dbt-adapter/src/engine/adapter_engine.rs](), [crates/dbt-adapter/src/connection.rs](), [crates/dbt-adapter/src/engine/adbc.rs]()

---

## 7. Retry and Query Comments

- The engine provides automated retry policies for transient errors using `ConnectionRetryPolicy`.
- Query comments are attached to SQL queries through a configurable `QueryCommentConfig` to help with telemetry and debugging.
- Special support exists for query labels and tags for Databricks and BigQuery.
- Execution results normalize case for schema inspection on some warehouses (e.g., Snowflake).

Sources: [crates/dbt-adapter/src/engine/adbc.rs:27-102](), [crates/dbt-adapter/src/engine/adapter_engine.rs:30-68]()

---

## 8. Record/Replay and Time Machine

- The adapter supports a **time machine** concept, optionally enabled for snapshot testing or debugging.
- It classifies adapter operations by semantic side effect categories via `SemanticCategory` enumeration:
  - `MetadataRead`: Queries that read metadata without side effects.
  - `Write`: Operations that mutate warehouse state.
  - `Cache`: Operations affecting in-memory caches.
  - `Pure`: Local computations with no side effects.
- This classification enables dependency analysis during replay.
- Operations can be recorded on a store and later replayed exactly for regression testing.
- The record/replay system lives in crates like `adbc-record-replay` for durable storage and playback.

```mermaid
flowchart LR
    Adapters--execute ops--> TimeMachine[Classification: MetadataRead, Write, Cache, Pure]
    TimeMachine--record ops--> RecordStore
    RecordStore--replay ops--> Adapter
```

Sources: [crates/dbt-adapter/src/time_machine/semantic.rs](), [crates/adbc-record-replay/src/record.rs](), [crates/adbc-record-replay/src/replay.rs]()

---

## Summary Mermaid Diagram: Natural Language to Code Entities Mapping

```mermaid
graph TB
    subgraph Adapter Layer
        A1["Adapter (adapter/mod.rs:104)"]
        A2["InnerAdapter enum (adapter/mod.rs:75)"]
        A3["AdapterImpl (adapter/adapter_impl.rs)"]
        A4["ParseAdapterState (parse/adapter.rs:26)"]
        A5["RelationCache (cache.rs)"]
        A6["TimeMachine (time_machine/semantic.rs)"]
    end

    subgraph Engine Layer
        E1["AdapterEngine Trait (engine/adapter_engine.rs:77)"]
        E2["AdbcEngine (engine/adbc.rs:55)"]
        E3["ConnectionGuard (connection.rs:120)"]
        E4["ConnectionRetryPolicy (engine/retry.rs)"]
        E5["QueryCommentConfig (engine/query_comment.rs)"]
        E6["Record/Replay (adbc-record-replay/)"]
    end

    A1 --> A2
    A2 -->|Typed phase| A3
    A2 -->|Parse phase| A4
    A3 --> E1
    E1 --> E2
    E2 --> E3
    E2 --> E4
    E2 --> E5
    A3 --> A5
    A1 --> A6
    A6 --> E6
```

---

## Detailed Dataflow Description

```mermaid
sequenceDiagram
    participant Jinja as JinjaSQL Render
    participant Adapter as Adapter
    participant Engine as AdapterEngine/AdbcEngine
    participant Conn as ConnectionGuard
    participant Warehouse as Warehouse DB

    Note over Jinja, Adapter: Parse Phase
    Jinja->>Adapter: Calls e.g. get_relation
    Adapter->>ParseAdapterState: Record call, no DB query
    ParseAdapterState-->>Jinja: Returns stub relation

    Note over Jinja, Adapter: Typed (Run) Phase
    Jinja->>Adapter: Calls execute(sql)
    Adapter->>AdapterImpl: Dispatch call
    AdapterImpl->>Engine: Request connection/init
    Engine->>Conn: Borrow or create thread-local connection
    Conn->>Warehouse: Execute query with retries & comments
    Warehouse-->>Conn: Return results (RecordBatch)
    Conn-->>Engine: Return results
    Engine-->>AdapterImpl: Return results
    AdapterImpl-->>Adapter: Return results to Jinja
```

---

# References and Sources

- Adapter main types, phase distinction and thread-local connection management: [crates/dbt-adapter/src/adapter/mod.rs:1-189](), [crates/dbt-adapter/src/connection.rs:1-182]()
- AdapterImpl core warehouse logic and metadata adapters: [crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158]()
- ParseAdapterState and parse-phase shallow adapter: [crates/dbt-adapter/src/parse/adapter.rs]()
- Adapter execution engine abstraction and AdbcEngine: [crates/dbt-adapter/src/engine/adapter_engine.rs](), [crates/dbt-adapter/src/engine/adbc.rs:40-187]()
- Mock adapter and testing utilities: [crates/dbt-adapter/src/adapter/tests.rs]()
- Semantic classification for record/replay: [crates/dbt-adapter/src/time_machine/semantic.rs]()
- Record/replay storage and operation replay: (adbc-record-replay crate, not fully shown)
- Query comments and retry integrated into engine: [crates/dbt-adapter/src/engine/adbc.rs]()

This comprehensive technical description should help maintainers, contributors, and advanced users understand the internal structure, behavior, and flow of the dbt Adapter core and execution engine components.

---

# Page: ADBC Drivers, Profiles and Authentication

# ADBC Drivers, Profiles and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/engine/retry.rs](crates/dbt-adapter/src/engine/retry.rs)
- [crates/dbt-adbc/drivers.toml](crates/dbt-adbc/drivers.toml)
- [crates/dbt-adbc/src/bigquery.rs](crates/dbt-adbc/src/bigquery.rs)
- [crates/dbt-adbc/src/bin/adbc_sync.rs](crates/dbt-adbc/src/bin/adbc_sync.rs)
- [crates/dbt-adbc/src/checksums.rs](crates/dbt-adbc/src/checksums.rs)
- [crates/dbt-adbc/src/databricks.rs](crates/dbt-adbc/src/databricks.rs)
- [crates/dbt-adbc/src/driver.rs](crates/dbt-adbc/src/driver.rs)
- [crates/dbt-adbc/src/driver_channel.rs](crates/dbt-adbc/src/driver_channel.rs)
- [crates/dbt-adbc/src/env_var.rs](crates/dbt-adbc/src/env_var.rs)
- [crates/dbt-adbc/src/install.rs](crates/dbt-adbc/src/install.rs)
- [crates/dbt-adbc/src/lib.rs](crates/dbt-adbc/src/lib.rs)
- [crates/dbt-adbc/src/snowflake.rs](crates/dbt-adbc/src/snowflake.rs)
- [crates/dbt-adbc/tests/driver/mod.rs](crates/dbt-adbc/tests/driver/mod.rs)
- [crates/dbt-auth/Cargo.toml](crates/dbt-auth/Cargo.toml)
- [crates/dbt-auth/src/bigquery/mod.rs](crates/dbt-auth/src/bigquery/mod.rs)
- [crates/dbt-auth/src/databricks/mod.rs](crates/dbt-auth/src/databricks/mod.rs)
- [crates/dbt-auth/src/duckdb/init.rs](crates/dbt-auth/src/duckdb/init.rs)
- [crates/dbt-auth/src/duckdb/mod.rs](crates/dbt-auth/src/duckdb/mod.rs)
- [crates/dbt-auth/src/lib.rs](crates/dbt-auth/src/lib.rs)
- [crates/dbt-auth/src/postgres/mod.rs](crates/dbt-auth/src/postgres/mod.rs)
- [crates/dbt-auth/src/redshift/mod.rs](crates/dbt-auth/src/redshift/mod.rs)
- [crates/dbt-auth/src/redshift/token_service.rs](crates/dbt-auth/src/redshift/token_service.rs)
- [crates/dbt-auth/src/salesforce/mod.rs](crates/dbt-auth/src/salesforce/mod.rs)
- [crates/dbt-auth/src/sidecar.rs](crates/dbt-auth/src/sidecar.rs)
- [crates/dbt-auth/src/snowflake/mod.rs](crates/dbt-auth/src/snowflake/mod.rs)
- [crates/dbt-init/Cargo.toml](crates/dbt-init/Cargo.toml)
- [crates/dbt-init/src/adapter_config.rs](crates/dbt-init/src/adapter_config.rs)
- [crates/dbt-init/src/dbt_cloud_client.rs](crates/dbt-init/src/dbt_cloud_client.rs)
- [crates/dbt-jinja-filters/Cargo.toml](crates/dbt-jinja-filters/Cargo.toml)
- [crates/dbt-jinja-filters/src/lib.rs](crates/dbt-jinja-filters/src/lib.rs)
- [crates/dbt-lease/Cargo.toml](crates/dbt-lease/Cargo.toml)
- [crates/dbt-lease/src/cache_dir.rs](crates/dbt-lease/src/cache_dir.rs)
- [crates/dbt-lease/src/lease.rs](crates/dbt-lease/src/lease.rs)
- [crates/dbt-lease/src/lib.rs](crates/dbt-lease/src/lib.rs)
- [crates/dbt-loader/tests/macros/multi_adapter.rs](crates/dbt-loader/tests/macros/multi_adapter.rs)
- [crates/dbt-profile-schemas/Cargo.toml](crates/dbt-profile-schemas/Cargo.toml)
- [crates/dbt-profile-schemas/src/bigquery_config.rs](crates/dbt-profile-schemas/src/bigquery_config.rs)
- [crates/dbt-profile-schemas/src/clickhouse_config.rs](crates/dbt-profile-schemas/src/clickhouse_config.rs)
- [crates/dbt-profile-schemas/src/common.rs](crates/dbt-profile-schemas/src/common.rs)
- [crates/dbt-profile-schemas/src/databricks_config.rs](crates/dbt-profile-schemas/src/databricks_config.rs)
- [crates/dbt-profile-schemas/src/exasol_config.rs](crates/dbt-profile-schemas/src/exasol_config.rs)
- [crates/dbt-profile-schemas/src/fabric_config.rs](crates/dbt-profile-schemas/src/fabric_config.rs)
- [crates/dbt-profile-schemas/src/headless.rs](crates/dbt-profile-schemas/src/headless.rs)
- [crates/dbt-profile/Cargo.toml](crates/dbt-profile/Cargo.toml)
- [crates/dbt-profile/src/adapters.rs](crates/dbt-profile/src/adapters.rs)
- [crates/dbt-profile/src/error.rs](crates/dbt-profile/src/error.rs)
- [crates/dbt-profile/src/jinja.rs](crates/dbt-profile/src/jinja.rs)
- [crates/dbt-profile/src/lib.rs](crates/dbt-profile/src/lib.rs)
- [crates/dbt-profile/src/resolve.rs](crates/dbt-profile/src/resolve.rs)
- [crates/dbt-profile/tests/resolve_test.rs](crates/dbt-profile/tests/resolve_test.rs)
- [crates/dbt-schemas/src/schemas/profiles.rs](crates/dbt-schemas/src/schemas/profiles.rs)

</details>



This page provides a comprehensive technical overview of how dbt manages ADBC (Arrow Database Connectivity) drivers, profile configurations, and authentication mechanisms. It details the lifecycle from driver manifests, checksums, and installation through to profile resolution, per-warehouse authentication intermediate representations (IRs), and caching/lease directory usage. The focus is on the internal Rust crates and code entities supporting these functions, drawing heavily from `dbt-adbc`, `dbt-schemas`, `dbt-auth`, and `dbt-profile` crates.

---

## 1. Driver Management: Manifests, Checksums and Installation

### Driver Manifest and Versioning

The `dbt-adbc` crate is the core Rust codebase managing the ADBC driver interactions for various backends. It supports multiple backends such as Snowflake, BigQuery, Databricks, Redshift, DuckDB, and others. Each backend driver is versioned distinctly, with versions represented as strings like `"0.21.0.dev+dbt0.21.18"` for Snowflake or `"1.5.4"` for DuckDB.

These versions are declared as constants within `crates/dbt-adbc/src/lib.rs` (lines 73–89), ensuring consistent use across the system.

```rust
pub const SNOWFLAKE_DRIVER_VERSION: &str = "0.21.0.dev+dbt0.21.18";
pub const BIGQUERY_DRIVER_VERSION: &str = "0.21.0.dev+dbt0.21.18";
// ... other drivers and versions
```

### CDN-hosted Driver Manifests

Driver binaries are hosted on a CDN. The manifest listing all backend driver versions currently hosted is found in `crates/dbt-adbc/drivers.toml`. This manifest enumerates each driver by backend name and version tag, supporting driver installation tooling.

Example snippet from `drivers.toml`:

```toml
drivers = [
  "bigquery-0.21.0.dev+dbt0.21.8",
  "bigquery-0.21.0.dev+dbt0.21.9",
  "databricks-0.21.0+dbt0.21.6",
  "redshift-0.21.0.dev+dbt0.18.8",
  "duckdb-1.5.4",
  "snowflake-0.21.0.dev+dbt0.21.18",
  # and so forth...
]
```

### Checksum Verification

To ensure the integrity of downloaded drivers, cryptographic checksums (SHA-256) for each driver build-version and platform are maintained in a generated static data file `crates/dbt-adbc/src/checksums.rs`. This file is marked `DO NOT EDIT` and generated by a dedicated binary `adbc-sync`.

Its structure is a large array associating `(backend, target_os, arch, version)` tuples with their checksum strings. This supports the driver's installation and verification pipeline by matching the driver requested against the stored checksum.

### Installation Pipeline

The actual installation of drivers in the running environment is handled by functions like `pre_install_all_drivers` and `pre_install_driver` in `crates/dbt-adbc/src/install.rs`, which pull from the manifest and checksums to download, verify, and unpack the appropriate driver binaries.

---

## 2. Profile Configuration and DbConfig Structure

### Profile Representation

Profiles in dbt are represented concretely in the `crates/dbt-schemas/src/schemas/profiles.rs` file. The central struct is `DbConfig` which is a tagged enum that encompasses supported warehouse types providing typed structs per warehouse.

```rust
#[derive(Debug, Clone, PartialEq, Serialize, UntaggedEnumDeserialize, DbtSchema)]
#[serde(tag = "type")]
#[serde(rename_all = "lowercase")]
pub enum DbConfig {
    Redshift(Box<RedshiftDbConfig>),
    Snowflake(Box<SnowflakeDbConfig>),
    Postgres(Box<PostgresDbConfig>),
    Bigquery(Box<BigqueryDbConfig>),
    Databricks(Box<DatabricksDbConfig>),
    DuckDB(Box<DuckDbConfig>),
    // ... other warehouse configurations
}
```

Each variant carries a boxed configuration struct specialized for that database's connection parameters and authentication data.

### Profile YAML Parsing

The library leverages `dbt_yaml` for deserialization with the struct `DbtProfiles` wrapping a hashmap of profile names to `DbConfig` instances:

```rust
#[derive(Debug, Deserialize, Clone, PartialEq, DbtSchema)]
pub struct DbtProfiles {
    pub __profiles__: HashMap<ProfileName, DbConfig>,
}
```

Profiles loaded from YAML files are parsed into this structure, supporting validation and type-safe access later.

### Unique Identifiers for Adapters

`DbConfig` provides helper methods such as `get_unique_field` which returns an identifying field per adapter (e.g., account for Snowflake, host for Postgres), and `get_adapter_unique_id` which returns an md5 hash of this unique field. This ID is used mainly for telemetry without leaking PII.

### Example: Snowflake Config Fields

The Snowflake config includes fields like `account`, `user`, `database`, `warehouse`, `role`, and connection tuning settings. Likewise, Redshift, BigQuery etc. have their own typed config structs.

---

## 3. Per-Warehouse Authentication IRs and Auth Trait

### Authentication Trait and Design

`dbt-auth` is the crate responsible for authentication logic across multiple data warehouses. It defines a common trait `Auth`:

```rust
pub trait Auth: Send + Sync {
    fn backend(&self) -> Backend;
    fn configure(&self, config: &AdapterConfig) -> Result<database::Builder, AuthError>;
}
```

This trait abstracts transforming an untyped adapter config (`AdapterConfig`)—which wraps YAML mapping—into a typed `database::Builder` for the ADBC driver with authentication credentials applied.

### Auth Factory

The factory function `auth_for_backend` constructs the appropriate backend-specific authenticator by matching the `Backend` enum:

```rust
pub fn auth_for_backend(backend: Backend) -> Box<dyn Auth> {
    match backend {
        Backend::Snowflake => Box::new(snowflake::SnowflakeAuth::new(...)),
        Backend::Postgres => Box::new(postgres::PostgresAuth::new(...)),
        Backend::BigQuery => Box::new(bigquery::BigqueryAuth::new(...)),
        // ... other backends
        _ => unimplemented!("generic backend authentication"),
    }
}
```

This modular architecture allows each backend crate (e.g., `dbt-auth/src/snowflake/mod.rs`) to encapsulate its authentication logic.

### Authentication Intermediate Representations (IR)

Each backend authentication module defines an internal enum representing authentication methods and parameters for that warehouse. For example, Snowflake's IR enum:

```rust
enum SnowflakeAuthIR<'a> {
    Warehouse { user: &'a str, password: &'a str },
    KeypairPath { user: &'a str, path: &'a str, passphrase: Option<&'a str> },
    NativeOauth { client_id: &'a str, client_secret: &'a str, refresh_token: &'a str },
    // ...
}
```

Similarly, Databricks has:

```rust
enum DatabricksAuthIR<'a> {
    OAuthM2M { client_id: &'a str, client_secret: &'a str },
    Token { token: &'a str },
    // ...
}
```

These IR types enable expressive, type-safe transformations from profile config to driver `database::Builder`, delegating details like token-based, key-pair or workload-identity authentication cleanly.

### Application of Auth IR to Database Builder

The IR enums have `apply()` methods which mutate a `database::Builder` by inserting appropriate named options for authentication credentials understood by the ADBC drivers.

Example for applying Databricks Token auth:

```rust
impl<'a> DatabricksAuthIR<'a> {
    pub fn apply(self, mut builder: DatabaseBuilder, _warning_printer: &dyn AuthWarningPrinter) -> Result<DatabaseBuilder, AuthError> {
        match self {
            Self::Token { token } => {
                builder.with_named_option(databricks::TOKEN, token)?;
                builder.with_named_option(databricks::AUTH_TYPE, databricks::auth_type::PAT)?;
            }
            // ... other variants
        }
        Ok(builder)
    }
}
```

This abstraction decouples the authentication detail from the raw config parsing.

### Auth Parsing and Validation

Per-backend modules implement parsing logic transforming the `AdapterConfig` mapping into their IR by validation of required keys, checking mutually exclusive parameters, and erroring if config is invalid.

---

## 4. DBT Profile Resolution and Profile Engine

The resolution of dbt profiles (finding the right profile, merging target info, and yielding a final connection configuration) is handled primarily in the `dbt-profile` crate. It works with the typed schema in `dbt-schemas` and yield runtime configuration.

Database adapter backends query the resolved profile entries to drive `Auth` implementation construction and then instantiate database connections.

The profile resolution also supports:

- Merging credentials from dbt Cloud user credentials with local profile connection configs.
- Handling multiple targets and default target selection.
- Validation of connection keys to avoid secrets leakage.

---

## 5. Directory Leases and Cache Handling

While not detailed extensively in the shown code, lease and cache directories are implemented in the `dbt-lease` crate. These directories are used for caching connection leases, driver installations, and possibly temporary credential storage during runs.

---

## 6. Summary Diagram: From User Profile YAML to Authenticated Database Connection

```mermaid
flowchart TD
   A["User Profile YAML"]
   B["Parsed to DbtProfiles (HashMap<ProfileName, DbConfig>)"]
   C["Select Profile + Target => DbConfig (e.g. SnowflakeDbConfig)"]
   D["AdapterConfig (Mapping of YAML values)"]
   E["Auth Factory: auth_for_backend(Backend)"]
   F["Auth impl (e.g. SnowflakeAuth)"]
   G["Invoke Auth::configure(AdapterConfig)"]
   H["Parse to Auth IR (e.g. SnowflakeAuthIR)"]
   I["Auth IR::apply() to database::Builder"]
   J["database::Builder with credentials and options"]
   K["ADBC Driver Connection Created"]

   A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

This diagram illustrates the data flow starting from the raw user profile YAML through parsing into typed structures, per-database authentication decision, and finally configuring the database builder used to create the connection.

---

## 7. Summary Diagram: Core Code Entities and Their Roles

```mermaid
classDiagram
    class DbtProfiles {
      <<struct>>
      +HashMap<String, DbConfig> __profiles__
    }

    class DbConfig {
      <<enum>>
      +RedshiftDbConfig redshiftConfig
      +SnowflakeDbConfig snowflakeConfig
      +...
      +fn get_unique_field() -> Option<&str>
      +fn get_adapter_unique_id() -> Option<String>
    }

    class Auth {
      <<trait>>
      +backend() -> Backend
      +configure(AdapterConfig) -> Result<database::Builder, AuthError>
    }

    class AdapterConfig {
      <<struct>>
      +Mapping of YAML config keys and values
    }

    class SnowflakeAuth {
      <<struct>>
      +implements Auth
      +fn configure(&self, &AdapterConfig) -> Result<database::Builder, AuthError>
    }

    class SnowflakeAuthIR {
      <<enum>>
      +Warehouse { user, password }
      +KeypairPath { user, path, passphrase }
      +NativeOauth { client_id, client_secret, refresh_token }
      +fn apply(self, DatabaseBuilder) -> DatabaseBuilder
    }

    class database__Builder {
      <<struct>>
      +backend: Backend
      +other: Vec<(String,String)>
      +with_named_option(key: &str, value: &str) -> Result<_,_>
      +with_parse_uri(uri: &str) -> Result<_,_>
    }

    DbtProfiles --> DbConfig : holds
    DbConfig ..> AdapterConfig : to configure
    AdapterConfig --> Auth : input to
    Auth <|-- SnowflakeAuth : implements
    SnowflakeAuth ..> SnowflakeAuthIR : parses to
    SnowflakeAuthIR --> database__Builder : applies to
```

This class diagram clarifies how profiles, backend configurations, and authentication objects relate and work together to produce a configured database builder suitable for connection.

---

# Conclusion

The ADBC Drivers, Profiles, and Authentication layer encompasses:

- **Driver Management**: versioned manifests on CDN, checksum verification, and installation logic centralized in `dbt-adbc`.
- **Typed Profiles and Configs**: detailed profile schemas modeled with `DbConfig` variants per warehouse.
- **Authentication Abstraction**: backend-specific auth logic encapsulated in `dbt-auth` implementing the standard trait, using auth IRs for parsing and applying credentials safely.
- **Runtime Profile Resolution**: bridging from user YAML to resolved connection parameters consumed by authentication and connection setup.
- **Lease/Cache Directory Use**: external to these crates, but critical for managing driver files, locks, and caching.

This design cleanly separates responsibilities, enforces type safety, and provides modularity for adding new database backends or authentication schemes.

---

### Sources

- `crates/dbt-adbc/src/lib.rs:1-92`  
- `crates/dbt-adbc/drivers.toml:1-80`  
- `crates/dbt-adbc/src/checksums.rs:1-168`  
- `crates/dbt-schemas/src/schemas/profiles.rs:1-193`  
- `crates/dbt-auth/src/lib.rs:1-170`  
- `crates/dbt-auth/src/snowflake/mod.rs:1-191`  
- `crates/dbt-auth/src/databricks/mod.rs:1-153`  
- `crates/dbt-auth/src/bigquery/mod.rs:1-173`  
- `crates/dbt-auth/src/redshift/mod.rs:1-187`  
- `crates/dbt-auth/src/duckdb/mod.rs:1-162`  
- `crates/dbt-profile/src/lib.rs` (conceptual understanding)

---

# Page: Relations, Columns and Metadata Introspection

# Relations, Columns and Metadata Introspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter-core/src/lib.rs](crates/dbt-adapter-core/src/lib.rs)
- [crates/dbt-adapter/src/adapter/adapter_factory.rs](crates/dbt-adapter/src/adapter/adapter_factory.rs)
- [crates/dbt-adapter/src/column/column_builder.rs](crates/dbt-adapter/src/column/column_builder.rs)
- [crates/dbt-adapter/src/column/types.rs](crates/dbt-adapter/src/column/types.rs)
- [crates/dbt-adapter/src/metadata/bigquery/mod.rs](crates/dbt-adapter/src/metadata/bigquery/mod.rs)
- [crates/dbt-adapter/src/metadata/clickhouse/mod.rs](crates/dbt-adapter/src/metadata/clickhouse/mod.rs)
- [crates/dbt-adapter/src/metadata/databricks/mod.rs](crates/dbt-adapter/src/metadata/databricks/mod.rs)
- [crates/dbt-adapter/src/metadata/duckdb/mod.rs](crates/dbt-adapter/src/metadata/duckdb/mod.rs)
- [crates/dbt-adapter/src/metadata/exasol/mod.rs](crates/dbt-adapter/src/metadata/exasol/mod.rs)
- [crates/dbt-adapter/src/metadata/fabric/mod.rs](crates/dbt-adapter/src/metadata/fabric/mod.rs)
- [crates/dbt-adapter/src/metadata/get_relation.rs](crates/dbt-adapter/src/metadata/get_relation.rs)
- [crates/dbt-adapter/src/metadata/metadata_adapter.rs](crates/dbt-adapter/src/metadata/metadata_adapter.rs)
- [crates/dbt-adapter/src/metadata/mod.rs](crates/dbt-adapter/src/metadata/mod.rs)
- [crates/dbt-adapter/src/metadata/postgres/mod.rs](crates/dbt-adapter/src/metadata/postgres/mod.rs)
- [crates/dbt-adapter/src/metadata/redshift/mod.rs](crates/dbt-adapter/src/metadata/redshift/mod.rs)
- [crates/dbt-adapter/src/metadata/salesforce/mod.rs](crates/dbt-adapter/src/metadata/salesforce/mod.rs)
- [crates/dbt-adapter/src/metadata/snowflake/mod.rs](crates/dbt-adapter/src/metadata/snowflake/mod.rs)
- [crates/dbt-adapter/src/relation/config_v2.rs](crates/dbt-adapter/src/relation/config_v2.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/column_comments.rs](crates/dbt-adapter/src/relation/databricks/config/components/column_comments.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/column_masks.rs](crates/dbt-adapter/src/relation/databricks/config/components/column_masks.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/column_tags.rs](crates/dbt-adapter/src/relation/databricks/config/components/column_tags.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/constraints.rs](crates/dbt-adapter/src/relation/databricks/config/components/constraints.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/liquid_clustering.rs](crates/dbt-adapter/src/relation/databricks/config/components/liquid_clustering.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/partition_by.rs](crates/dbt-adapter/src/relation/databricks/config/components/partition_by.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/query.rs](crates/dbt-adapter/src/relation/databricks/config/components/query.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/refresh.rs](crates/dbt-adapter/src/relation/databricks/config/components/refresh.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/relation_comment.rs](crates/dbt-adapter/src/relation/databricks/config/components/relation_comment.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/relation_tags.rs](crates/dbt-adapter/src/relation/databricks/config/components/relation_tags.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/tbl_properties.rs](crates/dbt-adapter/src/relation/databricks/config/components/tbl_properties.rs)
- [crates/dbt-adapter/src/relation/databricks/config/relation_types/incremental_table.rs](crates/dbt-adapter/src/relation/databricks/config/relation_types/incremental_table.rs)
- [crates/dbt-adapter/src/relation/databricks/config/relation_types/materialized_view.rs](crates/dbt-adapter/src/relation/databricks/config/relation_types/materialized_view.rs)
- [crates/dbt-adapter/src/relation/databricks/config/relation_types/streaming_table.rs](crates/dbt-adapter/src/relation/databricks/config/relation_types/streaming_table.rs)
- [crates/dbt-adapter/src/relation/databricks/config/relation_types/view.rs](crates/dbt-adapter/src/relation/databricks/config/relation_types/view.rs)
- [crates/dbt-adapter/src/relation/databricks/config/test_helpers.rs](crates/dbt-adapter/src/relation/databricks/config/test_helpers.rs)
- [crates/dbt-adapter/src/relation/factory.rs](crates/dbt-adapter/src/relation/factory.rs)
- [crates/dbt-adapter/src/relation/mod.rs](crates/dbt-adapter/src/relation/mod.rs)
- [crates/dbt-adapter/src/relation/relation_impl.rs](crates/dbt-adapter/src/relation/relation_impl.rs)
- [crates/dbt-adapter/src/relation/relation_object.rs](crates/dbt-adapter/src/relation/relation_object.rs)
- [crates/dbt-adapter/src/relation/test_helpers.rs](crates/dbt-adapter/src/relation/test_helpers.rs)
- [crates/dbt-adapter/src/sql/diff.rs](crates/dbt-adapter/src/sql/diff.rs)
- [crates/dbt-adapter/src/sql/tokenizer.rs](crates/dbt-adapter/src/sql/tokenizer.rs)
- [crates/dbt-adapter/src/sql_types.rs](crates/dbt-adapter/src/sql_types.rs)
- [crates/dbt-common/src/adapter.rs](crates/dbt-common/src/adapter.rs)
- [crates/dbt-common/src/serde_utils.rs](crates/dbt-common/src/serde_utils.rs)
- [crates/dbt-common/src/string_utils.rs](crates/dbt-common/src/string_utils.rs)
- [crates/dbt-init/src/profile_setup.rs](crates/dbt-init/src/profile_setup.rs)
- [crates/dbt-schemas/src/schemas/relations/base.rs](crates/dbt-schemas/src/schemas/relations/base.rs)
- [crates/dbt-state/src/view_traversal.rs](crates/dbt-state/src/view_traversal.rs)

</details>



This section covers the implementation and mechanics of relation objects/factories, SQL type handling, column builders, per-warehouse metadata adapters, and schema diffing in the dbt Rust codebase. These components enable dbt to understand database objects' metadata, support multiple data warehouses with differing behaviors, and perform schema introspection and validation during compilation and execution phases.

---

## 1. Overview

### Purpose and Scope

Relations represent database entities like tables, views, or materialized views. They are abstracted to allow a unified interface for different warehouses. This page details:

- Relation object interfaces and concrete implementations.
- Relation factories for dynamic creation and casting.
- SQL type system interfaces and implementations per warehouse.
- Column descriptors and column builder patterns.
- Metadata adapters per warehouse to introspect catalog, columns, UDFs.
- Schema diffing and metadata normalization utilities to detect changes.

These mechanics underpin dbt's ability to introspect and manipulate warehouse objects reliably and generically.

---

## 2. Relation Objects and Factories

### Relation Representation

- Relations are represented primarily by the `BaseRelation` trait (from `dbt_schemas::schemas::relations::base`):
  - It defines behavior for relations, such as obtaining database/schema/identifier, quoting policies, relation type, and rendering.
  - Supports cloning via `to_owned()` to `Arc<dyn BaseRelation>`.
- Key structs:
  - `Relation` struct is a core concrete implementation representing a canonical relation object.
  - `RelationObject` wraps an `Arc<dyn BaseRelation>` for use in the Jinja rendering environment (Jinja objects).
- Quoting policy (`Policy` aka `ResolvedQuoting`) governs how each component (database, schema, identifier) is quoted or normalized.

### RelationFactory and StaticBaseRelation

- `RelationStatic` (in `relation_impl.rs`) implements `StaticBaseRelation`:
  - Provides static methods to construct new relations dynamically with custom quoting and relation types.
  - Facilitates `Relation::new()` with various parameters like temporary status, relation type, quoting, and table format.
- Relation creation via Jinja uses `RelationStatic::create()` method to parse and validate relation parameters.

### RelationObject

- Acts as a smart wrapper for a relation implementing `BaseRelation`.
- Supports filtering by run filters (microbatch execution time filtering).
- Implements Jinja `Object` to provide relation methods (e.g., `create_from`, `replace_path`).
- Provides debugging and validation helpers.
- Enriches relations with warehouse-specific metadata like constraints (Databricks example).

---

### Relations Lifecycle in dbt

- Relations are created dynamically during compilation and execution when nodes resolve model identifiers, sources, or refs.
- Metadata adapters populate relations with runtime metadata fetched from the warehouse.
- Relations allow adapter-agnostic referencing and schema comparison by dbt internals.

---

### Mermaid Diagram: Relation Object Lifecycle and Interfaces

```mermaid
classDiagram
    class BaseRelation {
        <<trait>>
        +database() : Option<&str>
        +schema() : Option<&str>
        +identifier() : Option<&str>
        +quote_policy() : Policy
        +to_owned() : Arc<BaseRelation>
        +create_from() : Result<Arc<BaseRelation>, MinijinjaError>
    }
    class Relation {
        -adapter_type: AdapterType
        -database: Option<String>
        -schema: Option<String>
        -identifier: Option<String>
        -relation_type: Option<RelationType>
        -quoting: ResolvedQuoting
        +new(...)
        +validate()
    }
    class RelationObject {
        -relation: Arc<BaseRelation>
        -run_filter: Option<RunFilter>
        -event_time: Option<String>
        +new(...)
        +with_filter(run_filter, event_time)
        +into_value() : Value
        +is_parse_time()
        +call_method(name, args) : Result<Value, minijinja::Error>
    }
    class RelationStatic {
        -adapter_type: AdapterType
        -quoting: ResolvedQuoting
        +try_new(...)
        +create(args) : Result<Value, minijinja::Error>
    }

    BaseRelation <|.. Relation
    RelationObject o-- BaseRelation : encapsulates
    RelationStatic ..> Relation : factory for
    RelationObject ..> RelationStatic : calls factory to create relations
```

Sources: `crates/dbt-adapter/src/relation/relation_impl.rs:1-158`(), `crates/dbt-adapter/src/relation/relation_object.rs:1-199`(), `crates/dbt-schemas/src/schemas/relations/base.rs:1-219`().

---

## 3. SQL Types and Column Descriptions

### SQL Type Abstraction (`TypeOps`)

- The `TypeOps` trait abstracts:
  - SQL type rendering from arrow `DataType`s.
  - Parsing SQL type strings back into Arrow data types.
  - Comparing and canonicalizing SQL types.
  - A warehouse-specific implementation interprets and emits SQL types for that dialect.

- The default implementation (`DefaultTypeOps`) delegates to warehouse-specific logic for rendering and parsing types.

### Usage and Integration

- `TypeOps` implementations are used when:
  - Creating new columns from seed or schema introspection.
  - Validating types during schema diffs.
  - Serializing column metadata to SQL.
- `TypeOpsFactory` permits creation of `TypeOps` instances per adapter type.

---

## 4. Column Builders and Metadata

### Column Metadata Representation

- Columns are represented using `ColumnMetadata` structs from `dbt_schemas::schemas::legacy_catalog`.
- Each column has a name, SQL type, nullability, and optional metadata like comments, tags.

### Column Builder Pattern

- A column builder abstracts the incremental construction of column metadata:
  - Supports parsing SQL column descriptions,
  - Enriching columns with additional metadata fetched from the warehouse.
- Column builders leverage the SQL type system to interpret type strings and map to Arrow types.

---

## 5. Per-Warehouse Metadata Adapters

### MetadataAdapter Trait

- Defines an interface for metadata introspection operations:
  - Listing relations, columns, user-defined functions (UDFs).
  - Constructing schemas from query results.
  - Handling freshness overrides and errors.

### Warehouse-specific Modules

- Each adapter provider implements introspection specifics in modules under `metadata/`:
  - `bigquery/mod.rs`
  - `databricks/mod.rs`
  - `snowflake/mod.rs`
  - Others for Redshift, Postgres, DuckDB, etc.
- Methods fetch metadata using warehouse-specific SQL or ADBC calls.

### Relation Listing & Fetching

- Listing relations involves querying `INFORMATION_SCHEMA` or equivalent warehouse catalog.
- Relation objects are constructed with the metadata and adapter-specific relation types.
- Get relation functions for each adapter (e.g., `bigquery_get_relation`) fetch and parse single relations.

---

## 6. Schema Diffing and Metadata Normalization

- `sql/diff.rs` implements SQL canonicalization and comparison to allow tolerant schema diffs.
- Canonicalizers normalize SQL fragments to ignore irrelevant differences (e.g., quotes, whitespace, version literals).
- Schema diffing uses normalized types and relation metadata to detect meaningful changes.

---

## 7. Data Flow Summary

1. **Relation Creation**: During parsing or execution, relations are created using factories (`RelationStatic`) and wrapped in `RelationObject` for Jinja exposure.

2. **Metadata Fetching**: Metadata adapter for the warehouse (`MetadataAdapter`) queries the database catalogs for relation and column information.

3. **Type Handling**: `TypeOps` converts between Arrow types, SQL strings, and internal representations to unify disparate warehouse types.

4. **Column Building**: Columns are built or updated incrementally using column builders based on fetched metadata and type info.

5. **Schema Diffing**: SQL diffing compares old and new metadata to determine schema changes informing materialization logic.

---

## Mermaid Diagram: Metadata Query and Relation Construction Flow

```mermaid
flowchart TD
    subgraph Metadata Adapter [MetadataAdapter trait per Warehouse]
        A1[list_relations()]
        A2[get_relation()]
        A3[build_columns_from_get_columns()]
    end

    subgraph Warehouse [Warehouse Catalog]
        W1[INFORMATION_SCHEMA.Tables or Equivalent]
        W2[Column Metadata Queries]
    end

    subgraph Adapter Engine
        E1[ADBC Connection]
        E2[SQL Execution]
    end

    subgraph Relation[Relation Construction]
        R1[Relation::new()]
        R2[RelationObject::new()]
    end

    subgraph SQLTypes [SQL Type System (TypeOps)]
        T1[Format Arrow DataType to SQL]
        T2[Parse SQL to Arrow DataType]
    end

    W1 -- metadata query --> E2
    W2 -- column query --> E2
    E2 -- query results --> A1
    E2 -- query results --> A3
    A1 --> R1
    A3 --> T2
    T1 -- sql strings --> R1
    R1 --> R2
```

Sources: `crates/dbt-adapter/src/metadata/metadata_adapter.rs:1-180`(), `crates/dbt-adapter/src/metadata/bigquery/mod.rs:1-192`(), `crates/dbt-adapter/src/metadata/get_relation.rs:1-91`(), `crates/dbt-adapter/src/sql_types.rs:1-187`().

---

## 8. Key Functions and Classes

| Component                       | Location                                    | Role                                                                                         |
|--------------------------------|---------------------------------------------|----------------------------------------------------------------------------------------------|
| `BaseRelation` trait            | `dbt-schemas/src/schemas/relations/base.rs` | Defines generic relation interface with quoting, identifiers, and metadata retrieval.        |
| `Relation` struct               | `crates/dbt-adapter/src/relation/relation_impl.rs` | Core concrete relation implementation; holds database, schema, identifier, type info.         |
| `RelationObject`                | `crates/dbt-adapter/src/relation/relation_object.rs` | Jinja wrapper for relations; provides runtime methods and filtering support.                  |
| `RelationStatic`                | `crates/dbt-adapter/src/relation/relation_impl.rs` | Factory for standardized relation creation with validation.                                  |
| `TypeOps` trait                | `crates/dbt-adapter/src/sql_types.rs`          | Abstracts SQL type mapping and parsing per adapter type.                                     |
| `MetadataAdapter` trait         | `crates/dbt-adapter/src/metadata/metadata_adapter.rs` | Interface for adapter-specific metadata introspection queries and handling.                   |
| `get_relation()`                | `crates/dbt-adapter/src/metadata/get_relation.rs` | Dispatches to adapter-specific relation metadata fetchers.                                   |
| `list_relations()` (BigQuery)  | `crates/dbt-adapter/src/metadata/bigquery/mod.rs` | Lists relations in BigQuery catalog via ADBC or INFORMATION_SCHEMA queries.                   |
| `list_relations()` (Databricks)| `crates/dbt-adapter/src/metadata/databricks/mod.rs` | Lists tables and views in Databricks, normalizing relation attributes.                        |
| SQL Diffing Helpers             | `crates/dbt-adapter/src/sql/diff.rs`                 | Functions to canonicalize and compare SQL strings for normalization of metadata differences. |

---

## 9. Summary

This portion of the dbt codebase provides the foundational abstractions and implementation for handling database relations, their columns, and associated metadata in a manner that is abstracted over multiple data warehouse platforms. It enables dbt to perform schema introspection robustly and with nuanced normalization of SQL and metadata differences.

---

# Additional Mermaid Diagram: Relations in Natural Language vs Code Entities

```mermaid
flowchart TD
    NL1["Natural Language: Table/View/Materialized View"]
    NL2["Database Metadata: Schema, Catalog, Columns, Relation Type"]
    NL3["Jinja Macro Context: ref(), source() returns RelationObject"]
    
    CE1["BaseRelation trait (Rust Trait)"]
    CE2["Relation struct: holds catalog/schema/id and metadata"]
    CE3["RelationObject struct: wraps Relation for Jinja"]
    CE4["RelationStatic: Relation factory and creaetion methods"]
    CE5["MetadataAdapter trait: Fetches metadata from warehouse"]
    CE6["SQL Types: TypeOps trait and implementations"]
    
    NL1 --> CE2
    NL2 --> CE5
    CE5 --> CE2
    NL3 --> CE3
    CE3 --> CE2
    CE2 --> CE1
    CE4 --> CE2
    CE5 --> CE6
    CE2 --> CE6
```

Sources: `crates/dbt-adapter/src/relation/relation_object.rs:1-199`(), `crates/dbt-adapter/src/metadata/metadata_adapter.rs:1-180`(), `crates/dbt-adapter/src/relation/relation_impl.rs:1-158`(), `crates/dbt-adapter/src/sql_types.rs:1-187`(), `crates/dbt-adapter/src/schemas/relations/base.rs:1-219`()

---

# References

- Relation base trait and policy: `crates/dbt-schemas/src/schemas/relations/base.rs:1-219`()
- Relation struct and factory: `crates/dbt-adapter/src/relation/relation_impl.rs:1-158`()
- RelationObject Jinja wrapper: `crates/dbt-adapter/src/relation/relation_object.rs:1-199`()
- Metadata adapter interface and general utils: `crates/dbt-adapter/src/metadata/metadata_adapter.rs:1-180`()
- Warehouse metadata adapters (BigQuery, Databricks):
  - BigQuery: `crates/dbt-adapter/src/metadata/bigquery/mod.rs:1-192`()
  - Databricks: `crates/dbt-adapter/src/metadata/databricks/mod.rs:1-178`()
- SQL Type abstraction and operations: `crates/dbt-adapter/src/sql_types.rs:1-187`()
- Get relation dispatch: `crates/dbt-adapter/src/metadata/get_relation.rs:1-91`()
- SQL canonicalization and diffing: `crates/dbt-adapter/src/sql/diff.rs:1-111`()

---

This completes the technical documentation on Relations, Columns, and Metadata Introspection in the dbt Rust codebase.

---

# Page: Bundled Macro Packages and Materializations

# Bundled Macro Packages and Materializations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/metadata/databricks/dbr_capabilities.rs](crates/dbt-adapter/src/metadata/databricks/dbr_capabilities.rs)
- [crates/dbt-adapter/src/metadata/databricks/describe_json.rs](crates/dbt-adapter/src/metadata/databricks/describe_json.rs)
- [crates/dbt-adapter/src/relation/databricks/mod.rs](crates/dbt-adapter/src/relation/databricks/mod.rs)
- [crates/dbt-adapter/src/relation/snowflake/config/components/copy_grants.rs](crates/dbt-adapter/src/relation/snowflake/config/components/copy_grants.rs)
- [crates/dbt-adapter/src/relation/snowflake/config/components/mod.rs](crates/dbt-adapter/src/relation/snowflake/config/components/mod.rs)
- [crates/dbt-adapter/src/relation/snowflake/config/components/refresh_warehouse.rs](crates/dbt-adapter/src/relation/snowflake/config/components/refresh_warehouse.rs)
- [crates/dbt-adapter/src/relation/snowflake/config/components/snowflake_warehouse.rs](crates/dbt-adapter/src/relation/snowflake/config/components/snowflake_warehouse.rs)
- [crates/dbt-adapter/src/relation/snowflake/config/mod.rs](crates/dbt-adapter/src/relation/snowflake/config/mod.rs)
- [crates/dbt-adapter/src/relation/snowflake/config/relation_types/dynamic_table.rs](crates/dbt-adapter/src/relation/snowflake/config/relation_types/dynamic_table.rs)
- [crates/dbt-adapter/src/relation/snowflake/config/test_helpers.rs](crates/dbt-adapter/src/relation/snowflake/config/test_helpers.rs)
- [crates/dbt-loader/src/dbt_macro_assets/README.md](crates/dbt-loader/src/dbt_macro_assets/README.md)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/apply_grants.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/apply_grants.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/indexes.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/indexes.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/persist_docs.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/persist_docs.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/etc/statement.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/etc/statement.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/etc/statement_with_options.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/etc/statement_with_options.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/generic_test_sql/aggregated_not_null.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/generic_test_sql/aggregated_not_null.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/generic_test_sql/aggregated_unique.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/generic_test_sql/aggregated_unique.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/models/clone/clone.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/models/clone/clone.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/models/incremental/column_helpers.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/models/incremental/column_helpers.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/models/incremental/on_schema_change.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/models/incremental/on_schema_change.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/seeds/seed.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/seeds/seed.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/aggregated_test.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/aggregated_test.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/helpers.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/helpers.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/test.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/test.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/unit.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/tests/unit.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/tests/generic/builtin.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/tests/generic/builtin.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/adapters.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/adapters.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/get_custom_name/get_custom_schema.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/get_custom_name/get_custom_schema.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/materializations/seed.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/materializations/seed.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/columns.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/columns.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/metadata.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/metadata.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/persist_docs.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/persist_docs.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/relation.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/adapters/relation.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/clone/clone.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/clone/clone.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/clone/strategies.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/clone/strategies.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/incremental.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/incremental.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/strategies.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/strategies.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/materialized_view.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/materialized_view.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/seeds/seeds.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/seeds/seeds.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/snapshot.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/snapshot.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/streaming_table.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/streaming_table.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/table.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/table.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/view.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/view.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/components/column_tags.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/components/column_tags.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/liquid_clustering.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/liquid_clustering.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/materialized_view/alter.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/materialized_view/alter.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/materialized_view/create.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/materialized_view/create.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/render_type.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/render_type.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/replace.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/replace.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/streaming_table/alter.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/streaming_table/alter.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/streaming_table/create.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/streaming_table/create.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/streaming_table/refresh.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/streaming_table/refresh.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/table/alter.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/table/alter.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/table/create.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/table/create.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/view/alter.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/view/alter.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/view/create.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/view/create.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/view/rename.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/relations/view/rename.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-duckdb/macros/materializations/incremental.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-duckdb/macros/materializations/incremental.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-duckdb/macros/materializations/on_schema_change.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-duckdb/macros/materializations/on_schema_change.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/adapters.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/adapters.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/materializations/view.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/materializations/view.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/relations/materialized_view/drop.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/relations/materialized_view/drop.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/relations/table/drop.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/relations/table/drop.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/relations/view/drop.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-redshift/macros/relations/view/drop.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/adapters.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/adapters.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/generic_test_sql/aggregated_not_null.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/generic_test_sql/aggregated_not_null.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/generic_test_sql/aggregated_unique.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/generic_test_sql/aggregated_unique.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/materializations/incremental.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/materializations/incremental.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/materializations/seed.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/materializations/seed.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/alter.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/alter.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/create.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/create.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/replace.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/replace.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/table/create.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/table/create.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-spark/macros/adapters.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-spark/macros/adapters.sql)
- [crates/dbt-loader/tests/macros/aggregated_tests.rs](crates/dbt-loader/tests/macros/aggregated_tests.rs)
- [crates/dbt-loader/tests/macros/bigquery.rs](crates/dbt-loader/tests/macros/bigquery.rs)
- [crates/dbt-loader/tests/macros/databricks_metadata.rs](crates/dbt-loader/tests/macros/databricks_metadata.rs)
- [crates/dbt-loader/tests/macros/delete_insert.rs](crates/dbt-loader/tests/macros/delete_insert.rs)
- [crates/dbt-loader/tests/macros/persist_docs.rs](crates/dbt-loader/tests/macros/persist_docs.rs)
- [crates/dbt-loader/tests/macros/snowflake.rs](crates/dbt-loader/tests/macros/snowflake.rs)
- [crates/dbt-loader/tests/macros/spark.rs](crates/dbt-loader/tests/macros/spark.rs)
- [crates/dbt-loader/tests/materializations/dynamic_table.rs](crates/dbt-loader/tests/materializations/dynamic_table.rs)
- [crates/dbt-loader/tests/materializations/incremental.rs](crates/dbt-loader/tests/materializations/incremental.rs)
- [crates/dbt-loader/tests/materializations/incremental/databricks/append.rs](crates/dbt-loader/tests/materializations/incremental/databricks/append.rs)
- [crates/dbt-loader/tests/materializations/materialized_view.rs](crates/dbt-loader/tests/materializations/materialized_view.rs)
- [crates/dbt-loader/tests/materializations/view.rs](crates/dbt-loader/tests/materializations/view.rs)

</details>



This section details the embedded macro packages and materializations bundled within dbt for various adapters including `snowflake`, `databricks`, and `bigquery`. It covers core macro assets such as SQL snippets for table creation, adapter-specific materialization macros, generic tests (like aggregated uniqueness), and the macro test harness infrastructure enabling automated validation and testing of these macros.

---

## Purpose and Scope

Within dbt-core v2 (the Rust rewrite under dbt Fusion), numerous macro packages are bundled directly with the loader and adapter crates. These macros implement foundational functionalities and materialization logic that are critical for model creation, incremental processing, and test assertions in supported data warehouse platforms.

This page presents an in-depth technical overview of:

- The embedded macro packages for `snowflake`, `databricks`, and `bigquery`, focusing on key macro implementations involved in relation creation.
- Materialization macros specific to adapters, especially the elaborate incremental and table materializations for Databricks.
- Generic test macros, for example, the `aggregated_unique` test applicable generally.
- How the macro test harness facilitates testing of materialization macros using Rust test modules.

---

## Key Macro Packages and Their Implementation

The bundled macros contain logic to abstract common database operations such as creating tables (including temporary, transient, and dynamic tables), views, and handling complex properties like clustering, partitioning, tagging, and grants.

### Snowflake Adapter Macros

- Macros in `crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/table/create.sql` implement table creation DDL across various flavors:

  - `snowflake__create_table_as` (lines 1-31) dispatches to:
    - `snowflake__create_table_temporary_sql` (lines 64-89) for temporary tables.
    - `snowflake__create_table_info_schema_sql` (lines 92-177) for info schema catalog tables, supporting clustering, copy grants, row access policies, table tags, and contracts.
    - `snowflake__create_table_built_in_sql` for Iceberg catalog tables (implementation partially visible at line 180).
  
  - The macros support both SQL and Python model languages, with error handling for unsupported combinations.

- Dynamic tables in Snowflake have specialized macros, e.g., `snowflake__get_create_dynamic_table_as_sql` and variants for info schema vs built-in dynamic tables, configurable with options including transient, scheduler settings, warehouse assignments, clustering, row access policies, etc. [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/create.sql:1-108]()

- Adapters macros also include DDL helpers for alter commands, listing schemas, columns introspection, and comment management for tables and columns. These macros typically access metadata through `adapter` dispatch calls and expose utility functions such as `snowflake__get_columns_in_relation` [crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/adapters.sql:1-178]().

### Databricks Adapter Materializations

- Dbtable and incremental materializations are implemented in `crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/incremental.sql` and `table.sql`.

- The `incremental` materialization supports sophisticated versions distinguished by a behavior flag `use_materialization_v2`:

  - When enabled, it uses staging and intermediate relations to safely create or replace tables with pre- and post-hooks integration.
  - Supports incremental strategies like merge, append, delete+insert, and replace where.
  - Handles full refresh scenarios by dropping and recreating target tables.
  - Configuration options like `partition_by`, `grants`, and `on_schema_change` are respected.
  - It supports both SQL and Python model languages, with explicit multi-statement execution and staging table usage for Python. [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/incremental.sql:1-137]()

- The `table` materialization applies similar safe create and recreate logic. It attempts safe relation replacement if possible, else drops and recreates. It uses hooks, tagging, table properties, constraints, optimizations (via `optimize` macro), and language-specific treatment for Python models. [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/table.sql:1-87]()

- Incremental strategies (`merge`, `append`, `delete_insert`, etc.) are implemented in a separate macro file `strategies.sql` under the databricks package, providing dispatchable sub-logic for the incremental materialization [crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/strategies.sql:1-142]().

### BigQuery Adapter Macros

- The bigquery macros implement similar functionality for table creation:

  - `bigquery__create_table_as` supports `sql` and `python` languages and integrates partitioning, clustering, SQL headers, contract enforcement, and Iceberg catalog-specific options.
  - `bigquery__create_view_as` handles views with optional comment enforcement.
  - Schema drop and schema listing macros remain compatible across major dbt versions, with some divergence for XDBC compatibility and stable replay hashes.
  - Column comments and documentation persistence are managed carefully in relation to nesting via structs.
  [crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/adapters.sql:1-145]()

### Generic Test Macros

- A generic aggregated uniqueness test macro is provided in the `dbt-adapters` package for a generic test harness to assert uniqueness across columns by aggregating duplicates with failure counts.

  - The test macro delegates to an adapter dispatch function.
  - It supports skipping columns dynamically.
  - Emits a union-all query returning duplicated values by column, or an empty no-results query if no duplicates are found.
  [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/generic_test_sql/aggregated_unique.sql:1-61]()

---

## Macro Test Harness

To ensure correctness, macro packages are tested using Rust test modules with embedded Jinja rendering test harnesses.

- The `crates/dbt-loader/tests/materializations/incremental.rs` file sets up a `MacroTestHarness` instance configured to load all macros and mock dependent functions, behavior flags, and adapter types (e.g., Databricks).
- It defines helper functions to build incremental model context and configuration objects (`incremental_config_with`, `incremental_ctx_with_config`).
- The main test function renders the incremental materialization macro calls using Jinja in test contexts and asserts correctness of the executed SQL.
- This harness supports validating variations including with contracts enforced, different strategies, full refreshes, and language variants.
- The harness extensively mocks functions like `clean_sql`, `drop_relation`, `optimize`, and applies log capturing to verify internal logic paths.
  [crates/dbt-loader/tests/materializations/incremental.rs:1-186]()

---

## Data Flow and Execution

### Macro Execution Flow (General)

1. **Model Configuration**: Models are parsed with configurations specifying adapter, materialization, language (`sql` or `python`), and other properties like partitioning, clustering, contracts, and grants.

2. **Macro Dispatch**: The system dispatches to adapter-specific macros via Jinja adapter dispatch patterns. For example, `adapter.dispatch('create_table_as', adapter_name)`.

3. **Relation Construction**: Macros often call `adapter.build_catalog_relation(config.model)` to get an enriched object describing table properties relevant to catalog type, format, and other metadata.

4. **DDL Generation**: Using model configs and catalog info, the macro builds appropriate DDL commands such as `CREATE TABLE AS`, `CREATE VIEW AS`, `CREATE DYNAMIC TABLE`, including clustering and partitioning clauses.

5. **Materialization Logic**: For incremental runs, materializations handle creating intermediate and staging tables, deciding whether to drop or replace relations safely, merging or inserting based on strategy.

6. **Pre/Post Hooks**: Hooks are run before and after the main DDL statements to support additional user or system tasks.

7. **Permissions and Tags**: Functions apply grants, tags, and documentation comments either inline or through subsequent commands.

8. **Execution**: The compiled final SQL or script is executed on the target warehouse.

### Diagram: From Natural Language Macro Invocation to Adapter Macro Execution

```mermaid
flowchart TB
  subgraph "Natural Language Space"
    A["User defines a model with config:\nmaterialized='incremental'\nadapter='databricks'\nlanguage='sql'"]
    B["dbt Run\nmacro invocation:\n{{ materialization_incremental() }}"]
  end

  subgraph "Code Entity Space"
    C["Macro resolver\ncalls adapter.dispatch('materialization_incremental', 'databricks')"]
    D["Load macro:\ndbt-databricks/materializations/incremental/incremental.sql"]
    E["Build existing relations and targets via adapter API"]
    F["Determine incremental strategy and handle\nfull refresh, replace, or incremental merge"]
    G["Generate SQL blocks:\nCREATE INTERMEDIATE TABLE\nMERGE or INSERT statements"]
    H["Run pre-hooks and post-hooks"]
    I["Apply grants and optimize"]
  end

  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  G --> H
  H --> I
```

Sources:  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/incremental.sql:1-137`  
- `crates/dbt-loader/tests/materializations/incremental.rs:1-186`  

---

## Detailed Example: Databricks Incremental Materialization

- The `incremental` materialization macro for Databricks starts by logging its execution.
- It retrieves the catalog relation metadata to understand the underlying file format, partitioning, and existing relation state.
- It forks logic based on the `use_materialization_v2` flag:

  - **V2:** Creates intermediate and staging relations, runs pre-hooks, and executes safe table replacement if allowed; else drops and recreates.
  - **Legacy:** Directly drops and recreates target tables or uses incremental SQL build statements.

- It adapts its SQL building mechanism based on language (`sql` or `python`).
- For incremental merges, the macro assembles statements returned from incremental strategy macros, which provide SQL for merge, append, replace where, or delete+insert operations.
- Grants and table optimizations are applied after main execution.
- For Python models, intermediate staging tables are dropped post-build.
- Finally, post-hooks run and the materialization returns relation metadata.

Sources:  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/incremental.sql:1-137`  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/strategies.sql:1-142`  

---

## Macro Dispatch and Adapter Abstraction

The modular design of macros uses adapter dispatch extensively. Adapter-specific implementations override generic behavior allowing sharable test macros or materializations to invoke generic logic or specialized object methods.

Illustrated in the generic `aggregated_unique` test:

```jinja
-- Adapted from aggregated_unique.sql
{% test aggregated_unique(model, column_names) %}
    {% set macro = adapter.dispatch('test_aggregated_unique', 'dbt') %}
    {{ macro(model, column_names) }}
{% endtest %}
```

The adapter then provides its own version via `default__test_aggregated_unique` or specialized dispatches.

Sources:  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/generic_test_sql/aggregated_unique.sql:1-62`  

---

## Diagram: Macro Package Structure Bridging Natural Language and Code

```mermaid
graph TD

subgraph NaturalLanguage
  M1["Materialization: incremental"]
  M2["Materialization: table"]
  T1["Test: aggregated_unique"]
end

subgraph BundledMacroPackages
  DB_incr["dbt-databricks/materializations/incremental/incremental.sql"]
  DB_table["dbt-databricks/materializations/table.sql"]
  DB_strategy["dbt-databricks/materializations/incremental/strategies.sql"]

  SF_table_create["dbt-snowflake/macros/relations/table/create.sql"]
  SF_dynamic_table["dbt-snowflake/macros/relations/dynamic_table/create.sql"]

  BQ_adapters["dbt-bigquery/macros/adapters.sql"]
  AD_generic_test["dbt-adapters/macros/generic_test_sql/aggregated_unique.sql"]
end

subgraph TestHarness
  TH_incr["tests/materializations/incremental.rs"]
end

M1 -->|calls| DB_incr
M1 -->|uses strategies| DB_strategy
M2 -->|calls| DB_table
T1 -->|calls| AD_generic_test
DB_incr -->|depends on| TH_incr
TH_incr -->|mocks & tests| DB_incr

SF_table_create -.-> SF_dynamic_table
SF_table_create -.-> BQ_adapters
DB_incr -.-> SF_table_create
BQ_adapters -.-> DB_incr

```

Sources:  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/incremental.sql`  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/table.sql`  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-databricks/macros/materializations/incremental/strategies.sql`  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/table/create.sql`  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-snowflake/macros/relations/dynamic_table/create.sql`  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-bigquery/macros/adapters.sql`  
- `crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/generic_test_sql/aggregated_unique.sql`  
- `crates/dbt-loader/tests/materializations/incremental.rs`  

---

## Summary

The bundled macro packages integrated into dbt-core v2 encapsulate rich, adapter-specific SQL logic and abstractions. They allow dbt models to materialize robustly across diverse data warehouses—handling scalable incremental updates, safe table replacements, complex clustering and partitioning, and thorough test coverage via generic tests.

This architectural choice:

- Facilitates maintainability by centralizing adapter-specific DDL and materialization logic in self-contained macro files.
- Leverages the powerful adapter dispatch mechanism for extensibility.
- Ensures correctness through embedded Rust test modules with macro execution harnesses.
- Caters for modern warehouse nuances, e.g., Iceberg dynamic tables on Snowflake, Delta/Iceberg formats on Databricks, and partitioning nuances in BigQuery.

Understanding these macro packages and their flow is key for advanced users customizing or extending dbt on supported platforms.

---

# End of Section 5.4

---

# Page: Time Machine: Record, Replay and Validation

# 5.5 Time Machine: Record, Replay and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/adbc-record-replay/src/naming.rs](crates/adbc-record-replay/src/naming.rs)
- [crates/dbt-adapter/src/adapter/store.rs](crates/dbt-adapter/src/adapter/store.rs)
- [crates/dbt-adapter/src/engine/record_replay.rs](crates/dbt-adapter/src/engine/record_replay.rs)
- [crates/dbt-adapter/src/relation/databricks/config/components/mod.rs](crates/dbt-adapter/src/relation/databricks/config/components/mod.rs)
- [crates/dbt-adapter/src/relation/databricks/config/relation_types/mod.rs](crates/dbt-adapter/src/relation/databricks/config/relation_types/mod.rs)
- [crates/dbt-adapter/src/time_machine/engine.rs](crates/dbt-adapter/src/time_machine/engine.rs)
- [crates/dbt-adapter/src/time_machine/event.rs](crates/dbt-adapter/src/time_machine/event.rs)
- [crates/dbt-adapter/src/time_machine/event_recorder.rs](crates/dbt-adapter/src/time_machine/event_recorder.rs)
- [crates/dbt-adapter/src/time_machine/event_replay.rs](crates/dbt-adapter/src/time_machine/event_replay.rs)
- [crates/dbt-adapter/src/time_machine/metadata.rs](crates/dbt-adapter/src/time_machine/metadata.rs)
- [crates/dbt-adapter/src/time_machine/mod.rs](crates/dbt-adapter/src/time_machine/mod.rs)
- [crates/dbt-adapter/src/time_machine/serde.rs](crates/dbt-adapter/src/time_machine/serde.rs)
- [crates/dbt-adapter/src/time_machine/serializable.rs](crates/dbt-adapter/src/time_machine/serializable.rs)
- [crates/dbt-adapter/src/time_machine/serializable_impls.rs](crates/dbt-adapter/src/time_machine/serializable_impls.rs)
- [crates/dbt-adapter/src/time_machine/validation.rs](crates/dbt-adapter/src/time_machine/validation.rs)
- [crates/dbt-compilation/Cargo.toml](crates/dbt-compilation/Cargo.toml)
- [crates/dbt-compilation/src/core.rs](crates/dbt-compilation/src/core.rs)
- [crates/dbt-compilation/src/lib.rs](crates/dbt-compilation/src/lib.rs)
- [crates/dbt-compilation/src/traits.rs](crates/dbt-compilation/src/traits.rs)
- [crates/dbt-features/src/lake_compute.rs](crates/dbt-features/src/lake_compute.rs)
- [crates/dbt-state/src/metadata_cache.rs](crates/dbt-state/src/metadata_cache.rs)
- [crates/dbt-tasks-core/src/lake_compute_catalog_attach.rs](crates/dbt-tasks-core/src/lake_compute_catalog_attach.rs)
- [crates/dbt-tasks-core/src/lake_compute_mdls.rs](crates/dbt-tasks-core/src/lake_compute_mdls.rs)
- [crates/dbt-tasks-core/src/lake_compute_propagation.rs](crates/dbt-tasks-core/src/lake_compute_propagation.rs)
- [crates/dbt-tasks-sa/src/debug.rs](crates/dbt-tasks-sa/src/debug.rs)

</details>



This page provides a detailed technical overview of the *Time Machine* subsystem in the dbt Fusion codebase. It covers the semantic categorization of adapter operations, event recording and replay infrastructure, serializable implementations for recorded objects, and the `adbc-record-replay` storage layer integration. The goal is to explain how dbt captures adapter events during execution, replays them for compatibility testing, and validates the replay correctness, with a focus on the implementation, data flows, and key entities.

---

## Purpose and Scope

The Time Machine subsystem enables:

- Cross-version compatibility testing by recording adapter method calls during a run.
- Replay of these calls deterministically on subsequent runs to verify behavior consistency.
- Semantic validation that tolerates certain known deviations while detecting regressions.
- Efficient storage and retrieval of recorded events with the help of the `adbc-record-replay` crate.

This machinery operates at both synchronous adapter call level and asynchronous metadata calls, and is tightly integrated with the adapter engine abstraction and query execution layers.

---

## 1. Semantic Categorization of Adapter Operations

At the heart of the Time Machine system is the classification of adapter calls into semantic categories, which inform ordering and replay strategies:

- **`MetadataRead`**: Reads from the database without mutating its state (e.g., SELECT, SHOW).
- **`Write`**: Calls that mutate database state, including DDL/DML operations.
- **`Cache`**: Internal cache/invalidation or bookkeeping calls without DB I/O.
- **`Pure`**: Local computations with no external side effects.

### Implementation

The events emitted by the adapter are annotated with a `SemanticCategory` enum value. This semantic tagging helps in replay logic to determine the order and grouping of events to ensure correctness and permit relaxed replay order in certain modes.

For example, queries that look like reads but use the same call signature as writes (e.g., `execute(...)`) are detected by examining if the SQL matches common read-only patterns (`SELECT`, `SHOW`, `EXPLAIN`, `DESCRIBE`). This detection is done by the helper function `is_read_only_sql` in the replay module.

#### Relevant code entities

- Enum `SemanticCategory` (defined in `time_machine/semantic.rs`)
- `is_read_only_sql(sql: &str) -> bool` function (in `time_machine/event_replay.rs`) determines if SQL is read-only.
- `AdapterCallEvent.semantic_category: SemanticCategory` tagging (in `time_machine/event.rs`) per call.
  
```mermaid
flowchart LR
  A["Adapter::call_method"] --> B["Wrap call info as AdapterCallEvent"]
  B --> C[Assign SemanticCategory]
  C --> D["Event is recorded or replayed"]
  D --> E[Replay enforces ordering by category (Write vs MetadataRead)]
  
  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#ccf,stroke:#333,stroke-width:1px
  style C fill:#cfc,stroke:#333,stroke-width:1px
  style D fill:#fcf,stroke:#333,stroke-width:1px
  style E fill:#cff,stroke:#333,stroke-width:1px
```

**Sources**: `crates/dbt-adapter/src/time_machine/event_replay.rs:48-87`, `crates/dbt-adapter/src/time_machine/event.rs:65-88`, `crates/dbt-adapter/src/time_machine/semantic.rs` (relevant semantic categorization)

---

## 2. Event Recording and Replay Infrastructure

The Time Machine records events representing adapter method calls (sync and async), then can replay them deterministically to compare outcomes.

### Recording

- Uses an `EventRecorder` which asynchronously writes events to compressed NDJSON files.
- Events include adapter calls (`AdapterCallEvent`), metadata calls (`MetadataCallEvent`), SAO skips, cache invalidations, and remote adhoc queries.
- The recorder is a global singleton initialized once per invocation.
- Events are emitted concurrently via an MPSC channel to a background writer task to minimize overhead.

### Replay

- The `EventReplayer` loads the recording files and offers a query interface to get recorded results for calls based on node ID, method name, and arguments.
- Replay supports two modes:
  - **Strict**: Calls must match events in exact recorded order.
  - **Semantic**: Write calls act as ordering barriers, but read calls can be matched flexibly within segments — accommodating minor reorders.

### Unified Engine

The `TimeMachine` enum abstracts these modes, supporting:

- Recording mode wraps an `Arc<EventRecorder>`.
- Replay mode wraps an `Arc<EventReplayer>`.
- Calls to `try_replay(...)` attempt to return recorded results if in replay mode.
- Calls to `record_call(...)` record events only in recording mode.

### Key API

```rust
pub enum TimeMachine {
    Record(Arc<EventRecorder>),
    Replay(Arc<EventReplayer>),
}

impl TimeMachine {
    pub fn try_replay(...) -> Option<Result<Value, ReplayCallError>> { ... }
    pub fn record_call(...) { ... }
}
```

---

### Data Flow Diagram: Recording and Replay Flow in Code

```mermaid
flowchart TD
  subgraph Recording
    A[Adapter call] --> B[TimeMachine::record_call]
    B --> C[EventRecorder]
    C --> D[Background writer task]
    D --> E[Writes events.ndjson.gz + index.json + header.json]
  end
  
  subgraph Replay
    F[Adapter call during replay] --> G[TimeMachine::try_replay]
    G --> H[EventReplayer lookup]
    H --> I{Match result?}
    I -- Yes --> J[Return recorded Value]
    I -- No --> K[Return error or delegate]
  end
```

### File structure on disk:

```
{invocation_id}/
  header.json
  events.ndjson.gz
  index.json
```

---

**Sources**:  
- `crates/dbt-adapter/src/time_machine/mod.rs:1-182` (overview, global session, recorder/replayer singleton)  
- `crates/dbt-adapter/src/time_machine/engine.rs:1-195` (TimeMachine enum, EventReplayer, record/replay methods)  
- `crates/dbt-adapter/src/time_machine/event.rs:11-88` (event schema definitions)  
- `crates/dbt-adapter/src/time_machine/event_recorder.rs` (recording internals, not shown)  

---

## 3. Record/Replay Storage with `adbc-record-replay`

The Time Machine leverages the `adbc-record-replay` crate to enable recording and replay of adapter calls at the connection layer.

- The `RecordReplayEngine` struct wraps a backing adapter engine and intercepts connection creation.
- It supports two modes: Recording and Replay.
- In Replay mode, queries are served from stored recordings instead of executing against the database.
- In Recording mode, queries are passed through to the underlying engine and recorded.
- Each invocation is assigned a unique generation ID to isolate sessions and invalidate caches accordingly.

### Highlights from implementation

- `RecordReplayEngine::record(inner, recordings_path)` configures record mode.
- `RecordReplayEngine::replay(inner, recordings_path, query_comment)` configures replay mode.
- Both reset recording counters on instantiation to maintain consistency.
- `new_connection(...)` returns a wrapped `RecordConnection` or `ReplayConnection` accordingly.
- Internally uses `adbc_record_replay::RecordConnection` and `ReplayConnection`.

```rust
enum Mode {
  Record,
  Replay,
}

pub struct RecordReplayEngine {
  inner: Arc<dyn AdapterEngine>,
  recordings_path: PathBuf,
  config: adbc_record_replay::SharedConfig,
  mode: Mode,
  generation: u64,
}

impl AdapterEngine for RecordReplayEngine {
  fn new_connection(...) -> AdapterResult<Box<dyn Connection>> {
    match self.mode {
      Mode::Replay => Ok(Box::new(ReplayConnection::new(...))),
      Mode::Record => {
        let inner_conn = self.inner.new_connection(...)?;
        Ok(Box::new(RecordConnection::new(..., inner_conn)))
      }
    }
  }
}
```

---

### Diagram: `RecordReplayEngine` Lifecycle and Connection Wrapping

```mermaid
flowchart TD
  A([RecordReplayEngine]) -- depends on --> B[Arc<dyn AdapterEngine>]

  subgraph Modes
    direction TB
    C[Record Mode]
    D[Replay Mode]
  end

  A -->|Mode: Record| C
  A -->|Mode: Replay| D

  C --> E["new_connection()"]
  E --> F["RecordConnection::new(path, inner_connection, config)"]
  F --> G[Database]

  D --> H["new_connection()"]
  H --> I["ReplayConnection::new(path, config, generation)"]
  I --> J[Replay from event data on disk]
```

**Sources**:  
- `crates/dbt-adapter/src/engine/record_replay.rs:1-209`

---

## 4. Serializable Implementations: TimeMachineSerializable Trait

To persist and reconstruct complex adapter types during record/replay, the system uses the `TimeMachineSerializable` trait defining how to convert objects to/from JSON.

- This trait supports special adapter types like `AgateTable`, `AdapterResponse`, `RelationObject`, and others.
- Serialization ensures efficient binary encoding using Arrow IPC base64 for large tables.
- The deserialization context (`ReplayCallContext`) carries adapter type and quoting metadata to reconstruct objects accurately.
- Defensive deserialization strips metadata fields like `__type__` when necessary.

### Example: AgateTable Serialization

- Serialized as either:
  - A base64-encoded Arrow IPC stream: `{"__format__": "arrow_ipc_base64", "__ipc__": "<base64>"}`.
  - Metadata only (row and column count, column names) if IPC fails.

### Example: RelationObject Serialization

- Converts fields like adapter type, database, schema, identifier, table/view flags, and quoting policy into JSON.
- On deserialization, adapter type fallback to context if not present.
- Uses adapter-specific default quoting policies when absent.

---

### Code snippet structure:

```rust
impl TimeMachineSerializable for dbt_agate::AgateTable {
  const TYPE_ID: &'static str = "AgateTable";

  fn to_time_machine_json(&self) -> serde_json::Value { ... }
  fn from_time_machine_json(json: &serde_json::Value, _ctx: &ReplayCallContext) -> Option<Value> { ... }
}

impl TimeMachineSerializable for RelationObject {
  const TYPE_ID: &'static str = "RelationObject";

  fn to_time_machine_json(&self) -> serde_json::Value { ... }
  fn from_time_machine_json(json: &serde_json::Value, ctx: &ReplayCallContext) -> Option<Value> { ... }
}
```

---

### Diagram: Serialization Round-trip for Adapter Objects

```mermaid
flowchart LR
  subgraph Serialization
    A[Adapter object in Rust: AgateTable, RelationObject]
    A --> B[TimeMachineSerializable::to_time_machine_json()]
    B --> C[serde_json::Value with type metadata]
    C --> D[Write to event JSON]
  end

  subgraph Deserialization
    E[Read serde_json::Value from JSON]
    E --> F[ReplayCallContext with adapter_type and quoting]
    F --> G[TimeMachineSerializable::from_time_machine_json()]
    G --> H[Reconstructed minijinja::Value object]
  end
```

**Sources**:  
- `crates/dbt-adapter/src/time_machine/serializable_impls.rs:1-186`  
- `crates/dbt-adapter/src/time_machine/serde.rs:1-189`  

---

## 5. Validation: SQL Diffing and Known Deviations

To ensure that replayed adapter events match recorded ones, the Time Machine includes a validation engine with advanced SQL diffing utilities:

### Key Features

- Extracts the SQL string from calls for comparison.
- Supports SQL sanitizers implementing the `SqlSanitizer` trait, which normalize dynamic content like UUIDs, timestamps, comments, to avoid false failures.
- Recognizes and skips *known deviations* which are patterns of legitimate differences expected between recording and replay (e.g., environment-dependent values).
- Provides detailed mismatch reasons like method name mismatch, SQL content mismatch, missing SQL in incoming or recorded arguments, and non-SQL argument differences.
- Uses line-based diffing (`similar` crate) to show clear textual diffs on mismatch.

### Core types

- `IncomingEvent` representing the replayed call arguments.
- `SqlEvent` wrapping extracted and sanitized SQL and other arguments.
- `ValidationResult` enum representing match, skip, or mismatch.
- `KnownDeviation` trait for defining recognized deviations with reasons.

---

### Validation flow (conceptual):

```mermaid
flowchart TD
  A[IncomingEvent] --> B[Extract SQL + sanitize via SqlSanitizers]
  C[Recorded AdapterCallEvent] --> D[Extract SQL + sanitize via SqlSanitizers]

  B --> E[Compare sanitized SQL and other args]
  D --> E

  E --> F{KnownDeviation check?}
  F -->|Matched| G[Skip validation]
  F -->|None| H{SQL or args differ?}
  H -->|No| I[Match]
  H -->|Yes| J[Mismatch with diff details]
```

---

**Sources**:  
- `crates/dbt-adapter/src/time_machine/validation.rs:1-206`  

---

## 6. Summary Diagram: Bridging Natural Language Concepts and Code Entities

```mermaid
flowchart TB
  subgraph Natural Language Concepts
    A1["Adapter call"] --> A2["Event categorization (MetadataRead, Write, Cache, Pure)"]
    A3["Event recording to disk"]
    A4["Replay with strict/semantic matching"]
    A5["SQL diff and validation"]
  end

  subgraph Code Entities
    B1[Adapter::call_method (Rust Interface)]
    B2[SemanticCategory enum]
    B3[EventRecorder, EventReplayer structs]
    B4[RecordReplayEngine (adbc_record_replay wrapper)]
    B5[TimeMachineSerializable trait (AgateTable, RelationObject)]
    B6[SqlSanitizer, KnownDeviation traits]
    B7[time_machine::engine::TimeMachine enum]
  end

  A1 --> B1
  A2 --> B2
  A3 --> B3
  A4 --> B7
  A4 --> B4
  A5 --> B6

  style A1 fill:#eee,stroke:#bbb
  style B1 fill:#ccf,stroke:#333
  style A3 fill:#eee,stroke:#bbb
  style B3 fill:#ccf,stroke:#333
```

---

## 7. Integration in Adapter Lifecycle

The Time Machine is integrated at multiple levels of the adapter stack:

- **Adapter Core**: Adapter implementations can instantiate a `TimeMachine` in record or replay mode and wrap their engine accordingly.
- **Compilation**: The loaded `DbtLoadedProject` eventually initializes adapter engines that might have record/replay engines embedded.
- **Metadata calls** are wrapped via helper functions that use the global recorder or replayer singleton.
- **Debugging and Testing**: The record and replay functionality serves as a foundation for reproducible test sessions and cross-version validation.

---

## Reference Links

| Concept                               | Code Reference                                   |
|-------------------------------------|-------------------------------------------------|
| Semantic Categories                  | `crates/dbt-adapter/src/time_machine/semantic.rs` (not shown, inferred)   |
| Event Definitions                   | `crates/dbt-adapter/src/time_machine/event.rs:1-88`                     |
| Event Recorder                      | `crates/dbt-adapter/src/time_machine/event_recorder.rs` (not shown)     |
| Event Replayer                     | `crates/dbt-adapter/src/time_machine/event_replay.rs:1-195`             |
| TimeMachine Engine Enum             | `crates/dbt-adapter/src/time_machine/engine.rs:1-195`                   |
| RecordReplayEngine & ADBC integration | `crates/dbt-adapter/src/engine/record_replay.rs:1-209`                  |
| Serializable Implementations        | `crates/dbt-adapter/src/time_machine/serializable_impls.rs:1-186`       |
| Serialization / Deserialization     | `crates/dbt-adapter/src/time_machine/serde.rs:1-189`                    |
| Validation Engine                   | `crates/dbt-adapter/src/time_machine/validation.rs:1-206`               |
| Global Recording Session Management | `crates/dbt-adapter/src/time_machine/mod.rs:1-182`                      |

---

# Summary

The Time Machine subsystem in dbt Fusion provides a robust, extensible platform for capturing and replaying adapter-level interactions. By classifying operations semantically, sanitizing inputs, and validating via diffing with known exception patterns, it enables precise and flexible compatibility testing across dbt-core versions. Its design closely integrates with the adapter engine abstraction and relies on persistent storage and replay at the connection level via `adbc-record-replay`, ensuring high fidelity and performance. This enables testers and developers to ensure the stability of the dbt adapter layers even as the code evolves.

---

# End of Section 5.5

---

# Page: Task Scheduling and Execution

# Task Scheduling and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/tracing/dbt_metrics.rs](crates/dbt-common/src/tracing/dbt_metrics.rs)
- [crates/dbt-tasks-core/Cargo.toml](crates/dbt-tasks-core/Cargo.toml)
- [crates/dbt-tasks-core/src/context.rs](crates/dbt-tasks-core/src/context.rs)
- [crates/dbt-tasks-core/src/context_factory.rs](crates/dbt-tasks-core/src/context_factory.rs)
- [crates/dbt-tasks-core/src/lib.rs](crates/dbt-tasks-core/src/lib.rs)
- [crates/dbt-tasks-core/src/span_manager.rs](crates/dbt-tasks-core/src/span_manager.rs)
- [crates/dbt-tasks-core/src/task.rs](crates/dbt-tasks-core/src/task.rs)
- [crates/dbt-tasks-core/src/test_aggregation.rs](crates/dbt-tasks-core/src/test_aggregation.rs)
- [crates/dbt-tasks-sa/src/task_runner.rs](crates/dbt-tasks-sa/src/task_runner.rs)

</details>



This section provides a high-level overview of how dbt transforms resolved nodes into actual task executions within the warehouse environment. It covers the main concepts around scheduling, task representations, execution orchestration, and the integration points that connect the resolved node graph to runnable units of work. As a parent page, it introduces the key ideas and system parts involved, with pointers to child pages for deeper technical details.

---

## Overview

At a high level, once dbt completes the parsing and resolution stages creating the mapping of nodes representing models, tests, snapshots, seeds, and other resources, those resolved nodes become the input for scheduling and running warehouse work.

- **Scheduling** determines the sequence and dependencies of tasks based on the DAG of nodes.
- **Task execution** translates tasks into render and run phases, handling SQL compilation, adapters, hooks, and output.
- **Caching and state services** help optimize runs by checking remote run caches, state management, and defer mechanisms.
- **Metadata and freshness checks** evaluate the current status of warehouse objects and ensure data validity.

The coordination between these components happens primarily within the `dbt-tasks-core` and `dbt-tasks-sa` crates, interfacing with scheduler, adapter, and state service layer crates.

This page outlines the major modules and flow, linking to dedicated child pages that explain detailed mechanics:

- [Scheduler and Node Selection](#6.1)
- [Runnable and Renderable Tasks](#6.2)
- [Run Cache, State Service and Defer](#6.3)
- [Freshness, Index and Info Schema](#6.4)

---

## Scheduling Resolved Nodes to Tasks

Once the graph of resolved nodes (models, tests, etc.) is obtained from previous phases, the scheduling component creates an executable schedule representing the order and dependencies of dbt work.

This scheduling process takes the full DAG of resolved nodes (`ResolverState` in `dbt_schemas`) and applies selection criteria to narrow to the subset of nodes to run. It then generates a `Schedule<String>` representing nodes in dependency order.

This prepares the logical topology for execution, bridging from abstract nodes to concrete execution units where SQL queries will be compiled and dispatched.

The ready schedule triggers creation of individual Tasks (`Task` trait in `dbt-tasks-core/src/task.rs`), each encapsulating a single runnable unit. These tasks embed all information needed for execution, including SQL, config, dependencies, and node metadata.

The scheduler thus links the resolved graph and selection logic with the eventual execution engine that will render and run SQL queries in the warehouse. 

For details, see [Scheduler and Node Selection](#6.1).

---

## Runnable and Renderable Task Units

Tasks are the core abstraction representing pipeline units that execute distinct dbt node actions like model runs, tests, snapshots, or seeds.

The `Task` trait defines the interface each task implements, primarily a `run_task` async method that executes the task logic and returns status.

Tasks encapsulate phases such as:

- **Render phase**: Compile Jinja SQL templates into executable SQL strings.
- **Run phase**: Execute compiled SQL in the warehouse adapter.
- **Analyze/Compare phases**: Optional post-processing such as comparing results or static analysis.

The task runner (`dbt-tasks-sa/src/task_runner.rs`) manages task lifecycles, concurrency, and collects results.

Tasks cooperate with hooks, micro-batching, unit tests, and run-operations to provide a flexible execution model. They also emit telemetry and span tracing for observability.

This abstraction isolates rendering from execution, enabling advanced features like incremental runs, deferred execution, and run caching.

For details, see [Runnable and Renderable Tasks](#6.2).

---

## Run Cache, State Service, and Defer Integration

To optimize execution, dbt integrates a run cache system and state service that can determine whether nodes need executing or can reuse prior results.

The **run cache** lifecycle manages metadata caches, remote run cache decisions, and dev clone support to selectively skip or clone nodes.

The **state service client** is responsible for communicating with centralized dbt state services, sending requests, receiving protobufs, and applying deferred node execution.

**Defer** support enables running selected nodes remotely while deferring others, integrating with an index that registers node states and dependencies.

Together, these components enable efficient execution by leveraging remote caches, avoiding redundant queries, and supporting cloud configuration workflows.

For details, see [Run Cache, State Service and Defer](#6.3).

---

## Freshness, Index, and Info Schema Validations

Alongside task execution, dbt supports freshness checks to ensure data validity and accuracy. The freshness subsystem evaluates source freshness thresholds.

The **dbt-index-core** ingests epochs metadata and parquet files to track state snapshots of warehouse objects over time.

**Info schema** views and the **schema store** provide introspection into database metadata, including partitions and column definitions.

Metadata parquet files store detailed schema information supporting freshness and incremental validations during tasks.

For details, see [Freshness, Index and Info Schema](#6.4).

---

## Key Concepts and Code Entities

Below diagrams illustrate associations between main natural language concepts and Rust code entities for the core scheduling and execution workflow.

### Concept to Code: Scheduling and Task Creation

```mermaid
flowchart TD
    A["ResolvedNodeGraph: ResolverState"]
    B["Selector Parser & Node Selector"]
    C["Schedule<String>: dbt_dag schedule"]
    D["Task objects: dyn Task trait"]
    E["TaskRunnerCtx: Context for execution"]
    F["TaskRunner: Execute tasks"]

    A -->|Selection| B
    B -->|Scheduling| C
    C -->|Task creation| D
    D -->|Context & hooks| E
    E -->|Execute tasks async| F
```

*This shows how resolved nodes flow through selection and scheduling phases to create executable tasks managed by the task runner.*

Sources: `crates/dbt-tasks-core/src/lib.rs:21-130`, `crates/dbt-tasks-core/src/context_factory.rs:38-160`, `crates/dbt-tasks-sa/src/task_runner.rs:100-160`

---

### Concept to Code: Task Execution Lifecycle

```mermaid
flowchart TD
    T["Task - dyn Task trait (run_task fn)"]
    R["Render Phase: SQL compilation"]
    H["Hooks: pre/post task hooks"]
    W["Warehouse Exec: Adapter run SQL"]
    C["Collect Results: TaskRunnerStats & AdapterResponse"]
    M["Telemetry & Spans: dbt_tracing"]

    T --> R
    R --> H
    H --> W
    W --> C
    C --> M
```

*This diagram outlines the lifecycle of a single task from rendering SQL, running hooks, warehouse execution, collecting results, and emitting observability data.*

Sources: `crates/dbt-tasks-core/src/task.rs:120-180`, `crates/dbt-tasks-sa/src/task_runner.rs:20-100`

---

## Summary

The Task Scheduling and Execution layer is the critical bridge from dbt's resolved DAG of nodes to running real work in the data warehouse. It:

- Builds and manages a dependency-respecting schedule of nodes to run.
- Converts nodes into modular tasks implementing phases like render, run, analyze.
- Coordinates complex lifecycle features like hooks, caching, deferring, telemetry.
- Integrates with warehouse adapters and external state/runtime services.
- Supports advanced validations like freshness and schema introspection alongside.

For detailed technical exploration of these subsystems, please follow the links to the child pages:

- **[Scheduler and Node Selection](#6.1)** — DAG scheduling, selectors, node selector syntax, compilation pipeline.
- **[Runnable and Renderable Tasks](#6.2)** — RenderTask/RunTask implementations, execution of models, seeds, snapshots, tests, functions, microbatching, hooks.
- **[Run Cache, State Service and Defer](#6.3)** — Remote cache decisions, dev cloning, state client, protobuf requests, cloud config.
- **[Freshness, Index and Info Schema](#6.4)** — Freshness checks, index and metadata ingestion, info schema views, schema store.

---

## References and Sources

- [`crates/dbt-tasks-core/src/lib.rs:5-182`](https://github.com/dbt-labs/dbt/blob/main/crates/dbt-tasks-core/src/lib.rs)
- [`crates/dbt-tasks-core/src/context.rs:1-164`](https://github.com/dbt-labs/dbt/blob/main/crates/dbt-tasks-core/src/context.rs)
- [`crates/dbt-tasks-core/src/context_factory.rs:1-160`](https://github.com/dbt-labs/dbt/blob/main/crates/dbt-tasks-core/src/context_factory.rs)
- [`crates/dbt-tasks-core/src/task.rs:1-182`](https://github.com/dbt-labs/dbt/blob/main/crates/dbt-tasks-core/src/task.rs)
- [`crates/dbt-tasks-sa/src/task_runner.rs:1-190`](https://github.com/dbt-labs/dbt/blob/main/crates/dbt-tasks-sa/src/task_runner.rs)

---

# Page: Scheduler and Node Selection

# Scheduler and Node Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/node_selector.rs](crates/dbt-common/src/node_selector.rs)
- [crates/dbt-parser/src/resolve/resolve_selectors.rs](crates/dbt-parser/src/resolve/resolve_selectors.rs)
- [crates/dbt-scheduler/src/node_selector.rs](crates/dbt-scheduler/src/node_selector.rs)
- [crates/dbt-scheduler/src/schedule.rs](crates/dbt-scheduler/src/schedule.rs)
- [crates/dbt-schemas/src/schemas/selectors.rs](crates/dbt-schemas/src/schemas/selectors.rs)
- [crates/dbt-selector-parser/src/parser.rs](crates/dbt-selector-parser/src/parser.rs)
- [crates/dbt-tasks-sa/src/compilation_pipeline.rs](crates/dbt-tasks-sa/src/compilation_pipeline.rs)

</details>



This page provides an in-depth explanation of the scheduling subsystem and node selection mechanics in dbt-core v2 (the Rust rewrite known as "dbt Fusion"). It covers how DAG scheduling is implemented, how selectors are parsed and applied to the manifest, the syntax and semantics of node selectors, and the integration of these components in the compilation pipeline to produce an executable schedule of tasks.

---

## Purpose and Scope

The primary purpose of the scheduler and node selection subsystem is to translate a user’s selection criteria and the project's DAG (directed acyclic graph) of nodes into a precise, dependency-respecting execution schedule. This involves:

- Parsing user-provided selectors or selector YAML files to understand what subset of nodes to operate on.
- Filtering and resolving graph nodes according to this selection, including dependency expansion.
- Scheduling the final set of nodes in topological order considering dependencies.
- Integrating with the compilation pipeline to generate a runnable schedule.

This page elaborates on the implementation, key data flows, and core functions/classes that realize this behavior in dbt Fusion.

---

## 1. DAG Scheduling in dbt Fusion

Scheduling turns a set of resolved nodes and selector criteria into an ordered DAG execution plan that respects dependencies and exclusions. The scheduling process is implemented mainly in the crate `dbt-scheduler` in the module `schedule.rs`.

### Core Scheduling Flow

- The function `build_schedule` is the external entrypoint: it receives the nodes, previous state (for incremental selections), resolved selectors, cancellation token, and adapter type. It delegates to `build_schedule_with_state_selector_results` which performs the actual work.

- `build_schedule_with_state_selector_results` first derives node dependencies by calling `derive_deps`, which constructs a `BTreeMap<String, BTreeSet<String>>` mapping each node ID to the set of IDs it depends on. This ensures all referenced dependencies exist and detects missing nodes.

- After dependency derivation, column-level selectors (unsupported at runtime) are converted to node-level fully-qualified names (FQN) selector format to maintain consistent selection semantics.

- The main scheduling happens in `schedule_graph`, which uses the dependency graph, nodes, previous state, and resolved selectors to produce a `Schedule<String>`. This encapsulates the selected nodes and their subgraph respecting include/exclude set operations, indirect selection (parents/children expansion), and cycle detection.

```mermaid
flowchart TD
  A["build_schedule(args, nodes, previous_state, selectors)"]
    --> B["build_schedule_with_state_selector_results(...)"]
    --> C["derive_deps(nodes)"]
    --> D["convert_column_selectors_to_fqn(include/exclude)"]
    --> E["schedule_graph(deps, nodes, prev_state, selectors)"]
    --> F["Schedule<String>"]
```

**Sources:** `crates/dbt-scheduler/src/schedule.rs:55-138` and related lines in the same file.

### Dependency Derivation (`derive_deps`)

- Iterates all nodes and builds the dependency map using each node's `depends_on.nodes`.
- Validates existence of these dependencies; if missing, returns detailed errors with references to locations where the dependency is declared.
- Ensures all nodes are accounted for and dependencies form a valid graph (checking for cycles happens downstream in `schedule_graph`).

---

## 2. Node Selection and Selectors

Node selection defines which nodes in the dbt manifest graph should be included or excluded based on user input via the CLI or selectors.yml files.

### Selector Syntax and Grammar

- Selectors use `SelectExpression` grammar supporting expressions like `AND`, `OR`, atomic criteria such as `tag:foo`, `config.materialized:view`, or `state:modified`.
- Methods such as `Fqn`, `Tag`, `Config`, etc., define how a node attribute is matched.
- Modifiers include graph traversal extensions like parents/children with configurable depth, `@` to include children’s parents, and indirect selection modes like `Eager` or `Buildable`.

Definitions for these grammar components reside in `dbt_common/src/node_selector.rs`, defining enums such as:

```rust
enum IndirectSelection {
    Eager,
    Buildable,
    Cautious,
    Empty,
}

enum MethodName {
    Access,
    Config,
    Exposure,
    File,
    Function,
    Fqn,
    Group,
    Metric,
    Package,
    Path,
    ResourceType,
    State,
    Tag,
    // Column and selector special cases omitted for brevity
}
```

Selectors can be combined with `AND`, `OR`, and `Exclude` nodes for expressive filtering.

### Selector Parsing from YAML

- Selectors are often authored in `selectors.yml` files, which are loaded and lazily Jinja-rendered during resolution.
- The parsing of YAML selectors into the internal `SelectExpression` grammar happens via the `SelectorParser` in `dbt-selector-parser/src/parser.rs`.
- The parser handles union/intersection (`OR`/`AND`) of selectors, excludes, nested selectors, default selectors, and method atom expressions.
- Selector definitions are strongly typed through `dbt-schemas/src/schemas/selectors.rs`.

### Runtime Selector Resolution

- `resolve_selectors_from_yaml` loads selector definitions and resolves them into `SelectorEntry` structures with parsed expressions.
- `resolve_final_selectors` merges CLI flags, selector names, and indirect selection modes to compute a final `ResolvedSelector` struct.
- Column selectors in include/exclude are converted to node-level fully qualified names (`convert_column_selectors_to_fqn`) because runtime column selectors aren't supported.

```mermaid
graph TD
  A[selectors.yml YAML]
    --> B[SelectorFile struct (dbt-schemas)]
    --> C[SelectorParser::parse_named]
    --> D[SelectExpression AST]
    --> E[ResolvedSelector]
```

**Sources:**  
- `crates/dbt-parser/src/resolve/resolve_selectors.rs:21-135`  
- `crates/dbt-selector-parser/src/parser.rs: 1-172`  
- `crates/dbt-schemas/src/schemas/selectors.rs:1-212`  
- `crates/dbt-common/src/node_selector.rs:1-223`

---

## 3. Applying Selectors to Nodes

Selector expressions are evaluated to filter nodes based on include/exclude criteria.

- `filter_select` takes nodes and a `SelectExpression`, then returns the set of node IDs matching.
- The function `select_expression_include_node` recursively descends through selector expression trees to decide if a node matches or not, based on each criterion and its method.
- For selectors that use `state:` method (e.g., selecting only modified nodes), the evaluation considers a previous state artifact or an externally computed state selector result.
- Overrides to selection apply when multiple selectors and indirect expansions are composed.

```mermaid
graph TD
  SelectorExpr --evaluated by--> filter_select()
  filter_select --> matched_nodes

  subgraph Selectors
    SE[SelectExpression]
    Criteria[SelectionCriteria]
  end

  subgraph Nodes
    NodeAttributes
  end

  SE --> Criteria
  Criteria -->|Matches| NodeAttributes
  NodeAttributes -->|Included in| matched_nodes
```

**Sources:** `crates/dbt-scheduler/src/node_selector.rs:68-161`

---

## 4. Integration in Compilation Pipeline

Node selection and scheduling are integrated as part of the compilation pipeline (phase 3):

- In `dbt-tasks-sa/src/compilation_pipeline.rs`, the `CompilationPipeline::schedule_phase` function executes scheduling.
- It collects selectors from the resolved state (from previous parsing/resolution phases).
- If an inline model exists, selection is overridden to only include that model.
- Additional inline selectors (atomic select expressions) can be merged with existing includes.
- It calls the `state_selector_results` async function to determine the pre-computed state-based selections.
- Then it calls `build_schedule_with_state_selector_results` to produce the final schedule.
- After scheduling, it validates that all selected nodes run on adapters declared in the target profile.
- If running in sidecar or service mode, it modifies the schedule to set compute boundaries.

```mermaid
flowchart TD
  A[ResolvedState selectors and nodes]
    --> B[Apply inline model selection override?]
    --> C[Append additional inline selectors (atoms)?]
    --> D[state_selector_results(...) async]
    --> E[build_schedule_with_state_selector_results(...)]
    --> F[validate adapters]
    --> G[modify_schedule_for_sidecar_compute_boundaries?]
    --> H[Schedule generated]
```

**Sources:** `crates/dbt-tasks-sa/src/compilation_pipeline.rs:42-124`

---

## Summary Mermaid Diagrams to Bridge Concepts to Code

### Natural Language to Core Scheduler Code

```mermaid
graph TD
  NL_Selector["User selector input (--select, --selector, selectors.yml)"]
    --> Parser[SelectorParser.parse_named / parse_definition]
    --> AST["SelectExpression (AND/OR/Atom tree)"]
    --> Resolve[resolve_final_selectors, resolve_selectors_from_yaml]
    --> ResolvedSelector["ResolvedSelector (include, exclude, definitions)"]
    --> ScheduleBuild[build_schedule_with_state_selector_results]
    --> Schedule["Schedule<String> with selected and dependency nodes"]
```

### Compilation Pipeline Incorporating Scheduling

```mermaid
graph TD
  LoadResolve["Phase 1 & 2: Load + Resolve (dbt-compilation)"]
    --> CompilationPipeline[schedule_phase()]
    --> PrepareSelectors["Prepare ResolvedSelector; handle inline models & extra selectors"]
    --> StateSelection["Evaluate state_selector_results async"]
    --> BuildSchedule["build_schedule_with_state_selector_results"]
    --> AdapterCheck["check_scheduled_adapters_are_declared"]
    --> SidecarMod["modify_schedule_for_sidecar_compute_boundaries"]
    --> ReturnSchedule["Return final Schedule<String>"]
```

---

# Detailed Concepts and Data Flows

| Concept                     | Description                                                                                                                      | Code Entities / Functions                                   |
|-----------------------------|----------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------|
| DAG Dependencies            | Node dependencies derived from node metadata before scheduling.                                                                 | `derive_deps(nodes)`                                         |
| Selector Parsing            | Load user-defined selector YAML and parse into internal AST.                                                                     | `resolve_selectors_from_yaml()`, `SelectorParser`            |
| Selector Grammar            | Select expression tree node types including `And`, `Or`, `Atom`, `Exclude`.                                                     | `SelectExpression`, `SelectionCriteria`, `IndirectSelection`|
| Selector Resolution         | Combines CLI flags, selector YAML, and indirect selection defaults into final selectors used by scheduler.                      | `resolve_final_selectors()`                                  |
| Node Filtering              | Evaluate if each node matches selector criteria including handling state selectors (`state:modified`).                           | `filter_select()`, `select_expression_include_node()`        |
| Schedule Construction       | Combine selected nodes with dependency closure, exclude nodes, indirect selection expansions, and validate the final schedule.  | `build_schedule_with_state_selector_results()`, `schedule_graph()` |
| Compilation Pipeline Phase3 | Wrapping all above steps to produce the execution schedule.                                                                       | `CompilationPipeline::schedule_phase()`                      |

---

## References to Source Files and Key Lines

- **Scheduling and dependency resolution:**  
`crates/dbt-scheduler/src/schedule.rs:55-138` (build_schedule, build_schedule_with_state_selector_results, derive_deps)  
`crates/dbt-scheduler/src/schedule.rs:199-201` (schedule_graph - core scheduling)  

- **Selector parsing and YAML resolution:**  
`crates/dbt-parser/src/resolve/resolve_selectors.rs:21-135`  
`crates/dbt-selector-parser/src/parser.rs:1-172`  
`crates/dbt-schemas/src/schemas/selectors.rs:1-212`  

- **Node Selector core grammar, filtering:**  
`crates/dbt-common/src/node_selector.rs:1-223`  
`crates/dbt-scheduler/src/node_selector.rs:68-161`  

- **Compilation pipeline integration:**  
`crates/dbt-tasks-sa/src/compilation_pipeline.rs:42-124`  

---

# Conclusion

The scheduler and node selection subsystem in dbt Fusion implements a rigorous, extensible mechanism to select and schedule dbt nodes by interpreting user selectors, resolved selector definitions, and graph dependencies. This machinery enables efficient, accurate execution plans that can be incrementally updated and precisely customized. The parsing, resolution, selection, and schedule-building steps operate in a pipeline to produce a topologically sorted schedule that respects both user intent and project DAG structure.

This page has broken down the design and critical code paths to provide a deep technical understanding of this subsystem.

---

# Appendices

### Common Data Structures

| Structure             | Description                                      | Defined In                          |
|------------------------|------------------------------------------------|-----------------------------------|
| `SelectExpression`      | Expression tree for node selection              | `dbt_common::node_selector.rs`    |
| `SelectionCriteria`     | Atomic selector with method, value, traversal   | `dbt_common::node_selector.rs`    |
| `ResolvedSelector`      | Contains final `include`, `exclude`, and defs  | `dbt_parser::resolve_selectors.rs` and `dbt_schemas` |
| `Schedule<String>`      | Resulting scheduled set of node unique IDs     | `dbt_dag::schedule` / `dbt_scheduler`      |
| `Nodes`                 | Collection of all manifest nodes keyed by unique_id | `dbt_schemas::schemas`            |

---

Thank you for reading Section 6.1 on Scheduler and Node Selection in dbt Fusion.

---

# Page: Runnable and Renderable Tasks

# 6.2 Runnable and Renderable Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/engine/query_comment.rs](crates/dbt-adapter/src/engine/query_comment.rs)
- [crates/dbt-adapter/src/engine/query_comment/databricks_invocation_id_tests.rs](crates/dbt-adapter/src/engine/query_comment/databricks_invocation_id_tests.rs)
- [crates/dbt-adapter/src/formatter.rs](crates/dbt-adapter/src/formatter.rs)
- [crates/dbt-common/src/tracing/dbt_metrics.rs](crates/dbt-common/src/tracing/dbt_metrics.rs)
- [crates/dbt-tasks-core/Cargo.toml](crates/dbt-tasks-core/Cargo.toml)
- [crates/dbt-tasks-core/src/context.rs](crates/dbt-tasks-core/src/context.rs)
- [crates/dbt-tasks-core/src/context_factory.rs](crates/dbt-tasks-core/src/context_factory.rs)
- [crates/dbt-tasks-core/src/lib.rs](crates/dbt-tasks-core/src/lib.rs)
- [crates/dbt-tasks-core/src/render_task_hooks.rs](crates/dbt-tasks-core/src/render_task_hooks.rs)
- [crates/dbt-tasks-core/src/run_cache/run_cache_dev_clone.rs](crates/dbt-tasks-core/src/run_cache/run_cache_dev_clone.rs)
- [crates/dbt-tasks-core/src/run_cache/run_cache_service.rs](crates/dbt-tasks-core/src/run_cache/run_cache_service.rs)
- [crates/dbt-tasks-core/src/run_task_hooks.rs](crates/dbt-tasks-core/src/run_task_hooks.rs)
- [crates/dbt-tasks-core/src/span_manager.rs](crates/dbt-tasks-core/src/span_manager.rs)
- [crates/dbt-tasks-core/src/task.rs](crates/dbt-tasks-core/src/task.rs)
- [crates/dbt-tasks-core/src/test_aggregation.rs](crates/dbt-tasks-core/src/test_aggregation.rs)
- [crates/dbt-tasks-sa/src/materialize.rs](crates/dbt-tasks-sa/src/materialize.rs)
- [crates/dbt-tasks-sa/src/renderable/renderable/aggregated_test.rs](crates/dbt-tasks-sa/src/renderable/renderable/aggregated_test.rs)
- [crates/dbt-tasks-sa/src/renderable/renderable/default.rs](crates/dbt-tasks-sa/src/renderable/renderable/default.rs)
- [crates/dbt-tasks-sa/src/renderable/renderable/mod.rs](crates/dbt-tasks-sa/src/renderable/renderable/mod.rs)
- [crates/dbt-tasks-sa/src/renderable/renderable/unit_test.rs](crates/dbt-tasks-sa/src/renderable/renderable/unit_test.rs)
- [crates/dbt-tasks-sa/src/renderable/unit_test_typing.rs](crates/dbt-tasks-sa/src/renderable/unit_test_typing.rs)
- [crates/dbt-tasks-sa/src/run_operation.rs](crates/dbt-tasks-sa/src/run_operation.rs)
- [crates/dbt-tasks-sa/src/runnable/function.rs](crates/dbt-tasks-sa/src/runnable/function.rs)
- [crates/dbt-tasks-sa/src/runnable/model.rs](crates/dbt-tasks-sa/src/runnable/model.rs)
- [crates/dbt-tasks-sa/src/runnable/runnable/mod.rs](crates/dbt-tasks-sa/src/runnable/runnable/mod.rs)
- [crates/dbt-tasks-sa/src/runnable/seed.rs](crates/dbt-tasks-sa/src/runnable/seed.rs)
- [crates/dbt-tasks-sa/src/runnable/snapshot.rs](crates/dbt-tasks-sa/src/runnable/snapshot.rs)
- [crates/dbt-tasks-sa/src/runnable/test.rs](crates/dbt-tasks-sa/src/runnable/test.rs)
- [crates/dbt-tasks-sa/src/task.rs](crates/dbt-tasks-sa/src/task.rs)
- [crates/dbt-tasks-sa/src/task_runner.rs](crates/dbt-tasks-sa/src/task_runner.rs)
- [crates/dbt-tasks-sa/src/utils.rs](crates/dbt-tasks-sa/src/utils.rs)

</details>



This page details how dbt manages the execution of various dbt resources through *runnable* and *renderable* tasks. Runnable tasks transform resolved nodes (models, seeds, snapshots, tests, and functions) into executed work on a data warehouse or other execution environment. Renderable tasks capture the SQL rendering phase preceding execution, supporting features like macros, ephemeral models, and hooks. We also cover specialized mechanisms like microbatch incremental processing, unit test execution, run-operation commands, and the orchestration of hooks within task lifecycle events.

---

## Overview

In the dbt Rust task execution stack, the key abstractions are:

- **RenderTask:** Manages the rendering of node SQL with Jinja and macro contexts.
- **RunTask:** Manages the execution of rendered SQL or specific node-level operations.
- **Microbatch:** Specialized incremental execution for certain models supporting batch processing.
- **Unit Tests:** Execution and outcome aggregation of test nodes against models or seeds.
- **Run-Operation:** Ad-hoc execution of arbitrary SQL/Jinja strings from the CLI.
- **Hooks:** Pre- and post-execution hooks executed around nodes or runs for user-defined side effects.

The runnable tasks are implemented primarily in the `dbt-tasks-sa` crate under `runnable/` and coordinated via `dbt-tasks-core` utilities, with rich integration of context and state management. These tasks are orchestrated through `TaskRunner` and `RunTask` types which interface with database adapters and the run-cache service for optimal execution.

---

## Runnable Tasks and RunTask Abstraction

### The `RunTask` Struct and Execution Path

`RunTask` encapsulates a single unit of execution for a node (model, seed, snapshot, test, function, etc.). It stores:
- A reference to the node metadata (`node: Arc<dyn InternalDbtNodeAttributes>`)
- A receiver for results if the execution is asynchronous (`result_receiver`)
- The execution path: `Remote`, `SideCar` (local), or `LakeCompute` (specialized compute backend)
- Hooks to be executed during the task lifecycle (`task_hooks`)

The construction and core interface are defined in [`crates/dbt-tasks-sa/src/runnable/runnable/mod.rs:80-102`]().

#### Executing a `RunTask`

`RunTask` implements the `Task` trait with the asynchronous method `run_task`. This method:

1. Awaits the task result delivered via the channel if available.
2. Reports execution progress for models using source paths.
3. Decides on involvement of run-cache service and retries.
4. Drives the actual underlying execution of node types.
5. Manages hook execution at pre/post phases.
6. Records execution status to telemetry and statistics.

Much of the execution detail including run-caching decisions and error handling is managed inside this `run_task` implementation — the core loop of node execution in dbt Rust.

---

## RenderTask: Rendering SQL Prior to Execution

Rendering transforms model or seed configurations, variables, macros, and Jinja templating into raw SQL strings ready for execution. This includes:

- Compiling ephemeral models and injecting them as CTEs.
- Evaluating macros and dependencies.
- Preparing the execution context with base variables.
- Producing annotated SQL and remaining macro span data.

While `RenderTask` is referenced within the framework, the full definition spans multiple crates, with relevant hooks found in [`dbt_tasks_core::render_task_hooks`](crates/dbt-tasks-core/src/render_task_hooks.rs) and rendering helpers in [`dbt-jinja-utils`](crates/dbt-jinja-utils). The `run_task_hooks` module coordinates task-level hooks during rendering and running phases.

---

## Execution of Specific Node Types

### Models, Seeds, Snapshots

- **Models**: Rendered SQL is executed on the target warehouse. If the model supports microbatch incremental execution (defined by materialization strategy and specific incremental flags), batches get prepared and executed in groups, supporting concurrency limits (e.g., Snowflake max 16 batches in parallel). See [`crates/dbt-tasks-sa/src/runnable/model.rs:31-181`]().

- **Seeds**: CSV or raw data file loading nodes. They may involve remote execution paths and support seed column hints remotely. Execution is managed through `execute_seed_remote`. See [`crates/dbt-tasks-sa/src/runnable/seed.rs`]() (not shown fully).

- **Snapshots**: Managed by executing snapshot-specific SQL macros, translates to historical table states evaluated incrementally. See [`crates/dbt-tasks-sa/src/runnable/snapshot.rs`](not shown).

### Tests and Unit Tests

- **Tests**: Data tests execute SQL queries against the warehouse to validate the state of models or seeds. The module manages statuses (`Passed`, `Warned`, `Failed`) with overrides from warn-error options, detailed result capturing and telemetry instrumentation. See [`crates/dbt-tasks-sa/src/runnable/test.rs`]() for task execution and test status processing.

- **Unit Tests**: Implement custom three-phase render pipelines allowing discovered upstream relations, expected schemas, and typing heuristics. Supports replay modes for test executions and proper context propagation. See [`crates/dbt-tasks-sa/src/renderable/renderable/unit_test.rs:184-187`]() for orchestration and schema inference.

### Functions

Functions, which follow the macro system closely, are executed remotely via `execute_function_remote`. See [`crates/dbt-tasks-sa/src/runnable/function.rs`](not shown).

---

## Microbatch Support for Incremental Models

Some incremental models use a *microbatch* strategy, which splits the workload by time or another dimension into multiple batches executed optionally in parallel.

- Batches are derived by analyzing model configurations and resolved time windows.
- `prepare_microbatch_batches` returns concurrency groups where batches in the same group can run in parallel, but groups run sequentially.
- Concurrency is capped per adapter (e.g., Snowflake has a 16-batch concurrency maximum).
- Microbatch execution manages SQL execution contexts and event time mappings for correct incremental updates.

This mechanism is centered around [`crates/dbt-tasks-sa/src/runnable/model.rs`](lines 31-167) and invokes batch-specific execution internals.

---

## Run-Operation Command Execution

The `run-operation` CLI command allows arbitrary SQL or Jinja code to be rendered and executed on demand.

- Input SQL/Jinja is validated for non-emptiness.
- A base context with refs, sources, and variables is constructed for evaluation.
- Ephemeral models are precompiled and injected before execution.
- The SQL is wrapped in a `{% call statement() %}` block to capture execution.
- Rendered SQL is returned for display or further processing.

This flow lives primarily in [`crates/dbt-tasks-sa/src/run_operation.rs:40-155`]().

---

## Hooks

Hooks are SQL or macro invocations attached to specific lifecycle phases of nodes or runs. They include:

- *On-run-start* hooks, executed before run tasks start.
- *On-run-end* hooks, executed after run tasks complete.
- *Pre-* and *post-* node hooks, run around each node's execution.

Hooks are implemented with flexible APIs for side effects, variable mutation, and logging, invoked via:

- `dbt_tasks_core::run_task_hooks` for run-time task-level hooks.
- `dbt_tasks_core::render_task_hooks` for rendering phase hooks.

Hooks can be selectively disabled in "infer schemas" no-op modes or remote execution modes depending on the run.

---

## Run Cache Integration and Execution Confirmation

Runnable tasks integrate tightly with the run cache service which:

- Allows skipping node execution if cached results are valid.
- Supports dev clones to speed up incremental builds by copying materialized tables.
- Confirms successful execution back to the service.
- Handles fallback logic to execute normally if the service is unavailable or disabled.

This is coordinated via types like `RunCacheServiceDecision` and APIs in `run_cache_service`. Decisions whether to skip, clone, or execute nodes are made during `RunTask` execution paths.

---

## Data Flow Diagram: Natural Language Concepts to Core Code Entities

```mermaid
graph TD
    NL["Natural Language"]
    RunableTasks["Runnable Tasks"]
    RenderableTasks["Renderable Tasks"]
    Nodes["Parsed Nodes:\nModels, Seeds, Snapshots, Tests, Functions"]
    TaskContext["TaskRunnerCtx (Execution Context)"]
    RunTaskObj["RunTask Struct"]
    RenderTaskObj["RenderTask Struct"]
    TaskHooks["Task Hooks\nPre, Post, Run Start/End"]
    RunCache["Run Cache Service\nRunCacheServiceDecision"]
    Microbatch["Microbatch Execution Logic"]
    UnitTests["Unit Test Execution Pipeline"]
    RunOperation["Run-Operation\nInline SQL Execution"]
    JinjaEnv["JinjaEnv Rendering Context"]
    DBAdapter["Adapter (DB/Engine Interface)"]
    TaskRunner["TaskRunner/Task Trait"]

    NL --> RunableTasks
    NL --> RenderableTasks
    Nodes --> RunTaskObj
    Nodes --> RenderTaskObj
    RunTaskObj --> TaskRunner
    RenderTaskObj --> JinjaEnv
    RunTaskObj --> TaskHooks
    RunTaskObj --> RunCache
    RunTaskObj --> DBAdapter
    RunTaskObj --> TaskContext
    RunTaskObj --> Microbatch
    RunTaskObj --> UnitTests
    RunTaskObj --> RunOperation
```

---

## Detailed Component Interactions and Data Flow

```mermaid
flowchart TD
    subgraph TaskRunner [TaskRunner: orchestrates execution]
        direction LR
        RunTasks[RunTasksArgs + Schedule + Context]
        RunTaskList[Vec<RunTask>]
        RunExecution[Async Execution of RunTasks]
        StatsAndEvents[Stats, Telemetry, Logs]
        RunTask -> RunExecution
        RunExecution -->|run_task()| RunCacheDecision
        RunExecution -->|run_task()| ExecuteNodeSQL
        ExecuteNodeSQL -->|calls| AdapterExecute
        RunCacheDecision -->|may skip or clone| AdapterExecute
        RunExecution -->|invoke hooks| HooksHandler
        HooksHandler -->|pre/post hooks| RunExecution
        StatsAndEvents -->|collect| RunTaskList
    end

    subgraph RenderPhase [RenderTask: compiles node SQL]
        RenderTaskObj --> JinjaEnv
        JinjaEnv --> RenderedSQL
    end

    subgraph MicrobatchExec [Special Microbatch Path]
        MicrobatchPrep[prepare_microbatch_batches()]
        MicrobatchExecTask[execute_microbatch_batch()]
        MicrobatchPrep --> MicrobatchExecTask
    end

    subgraph UnitTestExec[Unit Test Execution]
        UnitTestOrchestrator[execute_unit_test_remote()]
        UnitTestOrchestrator --> UnitTestSchemaInference
        UnitTestOrchestrator --> UnitTestRun
    end

    RunTaskList --> RunTask
    RunTask --> RenderTaskObj
    RunTask --> MicrobatchPrep
    RunTask --> UnitTestOrchestrator
    RunTask --> RunOperation
```

---

## Key Functions and Classes Summary

| Code Entity | Role / Responsibility | Location |
|-------------|-----------------------|----------|
| `RunTask` | Encapsulates execution of a single node | `dbt-tasks-sa/src/runnable/runnable/mod.rs:80-102` |
| `run_task()` (impl Task for RunTask) | Core async node execution method | `dbt-tasks-sa/src/runnable/runnable/mod.rs:104-160` |
| `try_get_microbatch_model()` | Detects microbatch-capable incremental models | `dbt-tasks-sa/src/runnable/model.rs:31-40` |
| `prepare_microbatch_batches()` | Splits model into parallel microbatches | `dbt-tasks-sa/src/runnable/model.rs:78-167` |
| `execute_microbatch_batch()` | Executes a batch of microbatch units | `dbt-tasks-sa/src/runnable/model.rs` (not fully shown) |
| `execute_unit_test_remote()` | Performs remote execution of unit tests | `dbt-tasks-sa/src/runnable/unit_test.rs` (usage in), & `test.rs` |
| `run_operation_inline_sql()` | Runs ad-hoc SQL/Jinja inline operations | `dbt-tasks-sa/src/run_operation.rs:43-155` |
| `execute_run_cache_service_clone()` | Executes dev clone operations for run cache | `dbt-tasks-core/src/run_cache/run_cache_dev_clone.rs` (partially shown) |
| `run_cache_service_before_execution()` | Prepares run cache operations | `dbt-tasks-core/src/run_cache/run_cache_service.rs` |

---

## Execution Overview

1. **Node Selection and Task Creation**: The scheduler selects nodes to run based on DAG dependencies and CLI selectors, creating `RunTask`s wrapping node metadata and hooks.

2. **Rendering**: `RunTask` triggers SQL rendering using `RenderTask` helpers and `JinjaEnv`, assembling full SQL with macros, ephemeral CTEs, and context variables.

3. **Run Cache Check**: For remote executions, the run cache service provides a decision: execute, skip, or clone.

4. **Execution**:
   - **Model/Seed/Snapshot**: Executes SQL in the warehouse. Models may use microbatch if configured.
   - **Tests**: Executes test SQL and processes results, applying warn-error rules.
   - **Unit Tests**: Runs complex unit test pipelines including schema inference and relation discovery.
   - **Functions**: Runs user-defined functions remotely.
   - **Run-Operation**: Executes arbitrary inline SQL commands.

5. **Hooks**: Hooks run before and after tasks, injecting custom logic for complex workflows.

6. **Telemetry and Status Reporting**: Throughout execution, events are emitted for tracing, and node statuses are recorded for reports.

---

## Summary

This section covers the critical runtime phase of dbt where resolved project nodes are rendered into SQL and executed as tasks against the warehouse or execution environment. The decoupling of rendering and running phases allows complex templating, batching, and caching strategies such as microbatch incremental models and run-cache integration. Unit tests and run-operations fit naturally into this task model.

Extensive hook support provides extensibility in all phases, and the run-cache service ensures optimized execution with remote caching and dev clones. This robust yet flexible design balances execution efficiency with user customization.

---

## Sources

- `crates/dbt-tasks-sa/src/runnable/runnable/mod.rs:80-160`  
- `crates/dbt-tasks-sa/src/runnable/model.rs:31-167`  
- `crates/dbt-tasks-sa/src/run_operation.rs:40-155`  
- `crates/dbt-tasks-sa/src/runnable/test.rs:1-201`  
- `crates/dbt-tasks-sa/src/renderable/renderable/unit_test.rs:184-187`  
- `crates/dbt-tasks-core/src/run_cache/run_cache_service.rs:1-167`  
- `crates/dbt-tasks-core/src/run_cache/run_cache_dev_clone.rs:1-185`  
- `crates/dbt-tasks-core/src/render_task_hooks.rs` (referenced)  
- `crates/dbt-tasks-core/src/run_task_hooks.rs` (referenced)  
- `crates/dbt-tasks-core/src/context.rs:1-164`

---

# Page: Run Cache, State Service and Defer

# Run Cache, State Service and Defer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-cloud-config/src/resolve.rs](crates/dbt-cloud-config/src/resolve.rs)
- [crates/dbt-defer/Cargo.toml](crates/dbt-defer/Cargo.toml)
- [crates/dbt-loader/src/upload_artifact_ingest.rs](crates/dbt-loader/src/upload_artifact_ingest.rs)
- [crates/dbt-schemas/src/schemas/dbt_cloud.rs](crates/dbt-schemas/src/schemas/dbt_cloud.rs)
- [crates/dbt-state/build.rs](crates/dbt-state/build.rs)
- [crates/dbt-state/proto/query_cache_protobuf/query_cache/services/clone_service.proto](crates/dbt-state/proto/query_cache_protobuf/query_cache/services/clone_service.proto)
- [crates/dbt-state/proto/query_cache_protobuf/query_cache/services/execution_service.proto](crates/dbt-state/proto/query_cache_protobuf/query_cache/services/execution_service.proto)
- [crates/dbt-state/proto/query_cache_protobuf/query_cache/services/explain_service.proto](crates/dbt-state/proto/query_cache_protobuf/query_cache/services/explain_service.proto)
- [crates/dbt-state/proto/query_cache_protobuf/query_cache/services/selector_service.proto](crates/dbt-state/proto/query_cache_protobuf/query_cache/services/selector_service.proto)
- [crates/dbt-state/proto/query_cache_protobuf/query_cache/services/sql_service.proto](crates/dbt-state/proto/query_cache_protobuf/query_cache/services/sql_service.proto)
- [crates/dbt-state/proto/query_cache_protobuf/query_cache/shared.proto](crates/dbt-state/proto/query_cache_protobuf/query_cache/shared.proto)
- [crates/dbt-state/src/request_builder.rs](crates/dbt-state/src/request_builder.rs)
- [crates/dbt-state/src/run_cache_defer.rs](crates/dbt-state/src/run_cache_defer.rs)
- [crates/dbt-state/src/service_client.rs](crates/dbt-state/src/service_client.rs)
- [crates/dbt-state/src/service_config.rs](crates/dbt-state/src/service_config.rs)
- [crates/dbt-tasks-core/src/run_cache/run_cache_dev_clone.rs](crates/dbt-tasks-core/src/run_cache/run_cache_dev_clone.rs)
- [crates/dbt-tasks-core/src/run_cache/run_cache_request.rs](crates/dbt-tasks-core/src/run_cache/run_cache_request.rs)
- [crates/dbt-tasks-core/src/run_cache/run_cache_service.rs](crates/dbt-tasks-core/src/run_cache/run_cache_service.rs)
- [crates/dbt-tasks-core/src/run_cache_lifecycle.rs](crates/dbt-tasks-core/src/run_cache_lifecycle.rs)
- [crates/dbt-tasks-sa/src/materialize.rs](crates/dbt-tasks-sa/src/materialize.rs)
- [crates/dbt-tasks-sa/src/renderable/renderable/aggregated_test.rs](crates/dbt-tasks-sa/src/renderable/renderable/aggregated_test.rs)
- [crates/dbt-tasks-sa/src/renderable/renderable/mod.rs](crates/dbt-tasks-sa/src/renderable/renderable/mod.rs)
- [crates/dbt-tasks-sa/src/runnable/function.rs](crates/dbt-tasks-sa/src/runnable/function.rs)
- [crates/dbt-tasks-sa/src/runnable/model.rs](crates/dbt-tasks-sa/src/runnable/model.rs)
- [crates/dbt-tasks-sa/src/runnable/runnable/mod.rs](crates/dbt-tasks-sa/src/runnable/runnable/mod.rs)
- [crates/dbt-tasks-sa/src/runnable/snapshot.rs](crates/dbt-tasks-sa/src/runnable/snapshot.rs)
- [crates/dbt-tasks-sa/src/runnable/test.rs](crates/dbt-tasks-sa/src/runnable/test.rs)
- [crates/dbt-tasks-sa/src/utils.rs](crates/dbt-tasks-sa/src/utils.rs)

</details>



This page provides an in-depth technical overview of the run cache system in dbt Fusion, focusing on remote run-cache decisions, the dev clone feature, the dbt-state service client and configuration, protobuf request construction, cloud configuration integration, and the defer mechanism. It explains the architecture, data flow, and key code elements involved in leveraging the dbt State service to optimize task execution, as well as the defer feature for managing node execution.

---

## 1. Overview

The run cache system in dbt Fusion enables caching of task execution results by interacting with the remote **dbt State service**. The service makes remote decisions to `skip`, `execute`, or `clone` models, snapshots, seeds, and tests based on the state of the warehouse and previous runs. This integration improves performance by avoiding unnecessary executions and supports advanced features like **dev clone** for incremental dev environments.

The integration is designed to be **fail-open**—in cases of unsupported nodes, missing metadata, service unavailability, or confirmation failures, dbt gracefully falls back to normal local execution without affecting command success.

The defer mechanism allows selective deferral of node executions, useful in multi-layered workflows.

Main components covered here:

- Run cache service client and config lifecycle
- Construction of request protobufs for remote decisions
- Dev clone feature orchestration
- Task layer run cache decisions and actions
- Defer management details

---

## 2. Run Cache Service Lifecycle and Configuration

The `RunCacheLifecycle` manages initialization and client state for the dbt State run cache remote service.

### Key Structs and Lifecycle

- **`RunCacheLifecycle`**: Core lifecycle object holding the run cache service info and metadata cache.

- **`RunCacheServiceLifecycle`**: Holds flags on whether the service is requested, configuration, and an optional shared client.

- The lifecycle is a singleton initialized once per invocation, ensuring single shared client use. Initialization is based on:

  - CLI invocation args (`RunTasksArgs`)
  - Execution mode (`Execute` variant)
  - Adapter type (warehouse type)
  - Optional cloud config

- Service client initialization includes version validation, configuration parsing, and telemetry metric incrementing.

- The lifecycle exposes:

  - `is_requested()` — whether run cache service usage was requested
  - `service_client()` — access to the underlying gRPC client, if active
  - `defer_to_target()` — configuration-based deferral target for node execution

```rust
pub struct RunCacheLifecycle {
    pub(crate) service: RunCacheServiceLifecycle,
    pub(crate) metadata: Arc<RunCacheMetadataCache>,
}
```

The lifecycle is initialized asynchronously with singleton semantics:

```rust
impl RunCacheLifecycle {
  pub async fn get_or_initialize(...) -> FsResult<Arc<RunCacheLifecycle>> { ... }
  // Other helpers...
}
```

Internal logic disables the service based on environment flags, incompatible client versions, or user config, emitting debug logs in those cases.

### Service Configuration

- `RunCacheServiceConfig` models configuration options read from environment variables or cloud config (e.g., API URL, OAuth credentials, defer target, refresh policies).

- It supports nuanced controls like enabling/disabling metadata caching, response logging, behavior on incremental clones in dev, and semantic hash behavior.

- Deferred execution target (`defer_to`) and log level are configurable, controlling the defer mechanism at the service level.

Sources:  
[`crates/dbt-tasks-core/src/run_cache_lifecycle.rs:1-191`](#)  
[`crates/dbt-state/src/service_config.rs:1-166`](#)  

---

## 3. Run Cache Service Client and Protobuf Request Construction

The run cache client communicates with the dbt State service via gRPC with protobuf messages, enabling remote execution decisions and telemetry.

### Service Client

- The client connects using gRPC with optional OAuth token authentication.

- It defines RPCs like:

  - `register_clone()`
  - `confirm_execution()`
  - `submit_enriched_sql()`
  - `submit_values()`
  - `record_executions()`
  - `resolve_deferred_relations()`

- Errors are modeled via `RunCacheServiceError`, capturing transport, auth, config, and RPC failure modes. Transient transport errors trigger retries.

### Request Builder Module

- `dbt-state::request_builder` converts normalized task-layer inputs into protobuf messages.

- It abstracts execution type logic, semantic extras injection, and cache key hashing.

- Core DTOs include:

  - `SubmitEnrichedSqlRequestInput`
  - `SeedRunCacheRequestContext`
  - `SqlRunCacheRequestContext`
  - `NodeIdentity`
  - `ExecutionTypeInput`

- Semantic extras fold materialization and configuration details as JSON strings into cache keys for correctness and caching precision.

- Model execution types are derived from node attributes:

  - View, Snapshot, Incremental with strategy, Tests, Custom materializations, Full.

### Example: Building a Model SQL Request

```rust
pub fn build_model_sql_request<'a>(
    model: &'a DbtModel,
    context: SqlRunCacheRequestContext,
    materialization_resolver: &MaterializationResolver,
    macro_resolver: impl Fn(&str) -> Option<&'a DbtMacro>,
) -> FsResult<SubmitEnrichedSqlRequest> {
    let execution_type = execution_type_from_input(...)?;
    let semantic_extras = sql_semantic_extras(...) ?;
    // Includes microbatch windows, cloning limits, and other metadata
    // Converts all to SubmitEnrichedSqlRequest protobuf
}
```

### Data Flow Diagram: From Task State to Protobuf Requests

```mermaid
flowchart TD
  A[TaskRunnerCtx & InternalDbtNodeAttributes] --> B[RunCache Request Builder]
  B --> C[Semantic Extras Extraction]
  B --> D[Execution Type Derivation]
  B --> E[Node State Hashing & Metadata Lookup]
  E --> F[DbtProjectInfo Context]
  C --> G[SubmitEnrichedSqlRequestInput Struct]
  D --> G
  F --> G
  G --> H[Protobuf SubmitEnrichedSqlRequest message]
  H --> I[RunCacheServiceClient RPC: submit_enriched_sql()]
```

Sources:  
[`crates/dbt-tasks-core/src/run_cache/run_cache_request.rs:1-156`](#)  
[`crates/dbt-state/src/request_builder.rs:1-215`](#)  
[`crates/dbt-state/src/service_client.rs:1-163`](#)  

---

## 4. Run Cache Service Task Decisions and Execution

Within task execution, the run cache system routes the execution path for nodes based on remote service decisions.

### `RunCacheServiceDecision` Enum

This enum models the possible decisions from the dbt State service for a node:

- `Execute { after_success, sao_guard }`: Run the node; after success may confirm or record execution.

- `Clone { clone }`: Perform a dev clone operation to copy a source table snapshot.

- `Skip { status, sao_stored_hash, cached_test_result }`: Skip execution because the cached output is valid.

- `Disabled`: Run cache is disabled or inapplicable.

This is implemented in `run_cache_service.rs`.

### Decision Handling in Tasks

- `RunTask` implements execution logic (`run_task`) that inspects if run cache is enabled and what decision applies.

- On `Skip`, the task emits `Reused` status and may gather cached test results.

- On `Clone`, task calls `execute_run_cache_service_clone`, runs cloning SQL via adapter, and records clone results.

- On `Execute`, task runs normally but tracks and confirms execution remotely afterwards.

- Fail-open behavior ensures any error in interaction falls back to local node execution without side effects.

### Dev Clone Integration

- Dev clone is an incremental caching feature that performs an optimized remote clone of a table.

- The function `maybe_run_dev_clone_for_node` attempts to run dev clone logic for incremental nodes that match defer-node criteria.

- Dev clone requests are assembled and sent to the service; on success, the cloned table is registered and confirmed back.

- Replay support exists for time-machine recorded dev clone decisions.

### Task Execution Path Enum

```rust
pub enum RunExecutionPath {
    Remote,
    SideCar,
    LakeCompute,
}
```

- `Remote` path uses the remote state service and run cache decision.

- Other paths denote local or alternative execution.

### Task Interaction Diagram: Run Cache Decision Flow in RunTask

```mermaid
flowchart TD
  subgraph TaskExecution
    A[RunTask::run_task] --> B{RunCacheEnabled?}
    B -- No --> C[Run node normally]
    B -- Yes --> D[Fetch RunCacheServiceDecision]
    D --> |Skip| E[Skip execution, return cached result]
    D --> |Execute| F[Run node, then confirm execution]
    D --> |Clone| G[Execute dev clone SQL, record clone]
    D --> |Disabled| C
  end
```

Sources:  
[`crates/dbt-tasks-core/src/run_cache/run_cache_service.rs:1-167`](#)  
[`crates/dbt-tasks-core/src/run_cache_dev_clone.rs:1-185`](#)  
[`crates/dbt-tasks-sa/src/runnable/runnable/mod.rs:1-160`](#)  

---

## 5. Dev Clone: Preparation, Request and Confirmation

Dev clone is a specialized mechanism to optimize incremental model execution during development by leveraging remote table cloning.

### Candidate Selection

- `dev_clone_candidate_for_node` identifies nodes suitable for dev clone (incremental models and snapshots deferred to the service).

### Request Preparation

- A dev clone request, based on `CloneRequestInput` protobuf, is prepared with:

  - Source and target table info (derived from model or snapshot metadata).
  - Execution type hints.
  - Cloning limits and freshness policies.

- Preparation includes adapter-specific details and run context.

### Execution and Confirmation

- The service client registers the clone request.

- Upon success, the clone SQL is executed remotely via adapter.

- After successful clone, the execution is confirmed via `confirm_run_cache_service_execution` to the service, marking the operation complete.

- Failures are logged, but normal execution proceeds to maintain resilience.

Sources:  
[`crates/dbt-tasks-core/src/run_cache_dev_clone.rs:31-185`](#)  

---

## 6. Defer Mechanism for Remote Execution Targeting

Defer allows nodes in the DAG to be selectively routed to a remote execution target instead of local execution.

- The defer target is configured in `RunCacheServiceConfig` under `defer_to`.

- The `RunCacheLifecycle::defer_to_target` method obtains the configured defer target for the current profile.

- Deferred nodes exist as a separate manifest snapshot (`defer_nodes`), mirrored in the task context.

- Defer handling integrates with dev clone logic to manage incremental models and snapshots.

- During replay mode (`is_replaying()`), defer decisions are replayed from recorded actions, maintaining deterministic runs.

Sources:  
[`crates/dbt-tasks-core/src/run_cache_dev_clone.rs:1-185`](#)  
[`crates/dbt-tasks-core/src/run_cache_lifecycle.rs:1-191`](#)  

---

## 7. Bridging Natural Language Concepts to Code Entities

### Run Cache System High-Level Mapping

```mermaid
graph LR
  A[Run Cache System] --> B[RunCacheLifecycle]
  B --> C[RunCacheServiceLifecycle]
  C --> D[RunCacheServiceConfig]
  A --> E[RunCacheServiceClient]
  E --> |RPC Calls| F[dbt-state protobuf services]
  A --> G[RunsTask]
  G --> H[RunCacheServiceDecision]
  H -->|Actions| I[Execute / Skip / Clone]
  I --> J[Dev Clone Logic]
  G --> K[Deferred Nodes (defer_nodes)]
  B --> L[RunCacheMetadataCache]
```

### Request Preparation and Execution Flow

```mermaid
graph LR
  A[InternalDbtNode] --> B[Request Builder (run_cache_request.rs)]
  B --> C[SubmitEnrichedSqlRequestInput]
  C --> D[dbt-state::request_builder -> protobuf]
  D --> E[RunCacheServiceClient.submit_enriched_sql()]
  E --> F[RunCacheServiceDecision]
  F --> G[Runnable Task RunTask]
  G --> H[Node Execution or Skip or Clone]
  H --> I[Execution result confirmation to service]
```

---

## 8. Summary

- The **run cache** integration in dbt Fusion enables optimized remote task execution decisions via the dbt State service client.

- Config and lifecycle management support flexible control over enabling, disabling, or deferring execution.

- Request construction is abstract and robust, translating in-memory task state and node metadata into stable protobuf requests.

- The **dev clone** feature enables advanced incremental workflow support via remote statement cloning.

- Task execution workflows integrate run cache decisions seamlessly, ensuring graceful fallback and telemetry.

- The **defer** mechanism allows controlled routing of node execution to cloud targets.

This system enhances dbt's ability to efficiently handle large, incremental pipelines while maintaining flexibility and reliability.

---

## Sources

- `crates/dbt-tasks-core/src/run_cache/run_cache_service.rs:1-167`  
- `crates/dbt-tasks-core/src/run_cache/run_cache_request.rs:1-156`  
- `crates/dbt-tasks-core/src/run_cache_dev_clone.rs:1-185`  
- `crates/dbt-tasks-core/src/run_cache_lifecycle.rs:1-191`  
- `crates/dbt-state/src/request_builder.rs:1-215`  
- `crates/dbt-state/src/service_client.rs:1-163`  
- `crates/dbt-tasks-sa/src/runnable/runnable/mod.rs:1-160`  
- `crates/dbt-state/src/service_config.rs:1-166`  
- `crates/dbt-tasks-core/src/run_cache_lifecycle.rs:1-191`

---

# Page: Freshness, Index and Info Schema

# Freshness, Index and Info Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/infer_schema_registry.rs](crates/dbt-common/src/infer_schema_registry.rs)
- [crates/dbt-common/src/user_defined_schema_registry.rs](crates/dbt-common/src/user_defined_schema_registry.rs)
- [crates/dbt-compilation/src/schema_hydration.rs](crates/dbt-compilation/src/schema_hydration.rs)
- [crates/dbt-features/src/index.rs](crates/dbt-features/src/index.rs)
- [crates/dbt-freshness/src/freshness.rs](crates/dbt-freshness/src/freshness.rs)
- [crates/dbt-index-core/Cargo.toml](crates/dbt-index-core/Cargo.toml)
- [crates/dbt-index-core/src/backend.rs](crates/dbt-index-core/src/backend.rs)
- [crates/dbt-index-core/src/db.rs](crates/dbt-index-core/src/db.rs)
- [crates/dbt-index-core/src/epoch_layers.rs](crates/dbt-index-core/src/epoch_layers.rs)
- [crates/dbt-index-core/src/error.rs](crates/dbt-index-core/src/error.rs)
- [crates/dbt-index-core/src/format/mod.rs](crates/dbt-index-core/src/format/mod.rs)
- [crates/dbt-index-core/src/info_schema/epoch.rs](crates/dbt-index-core/src/info_schema/epoch.rs)
- [crates/dbt-index-core/src/info_schema/epoch_views.rs](crates/dbt-index-core/src/info_schema/epoch_views.rs)
- [crates/dbt-index-core/src/info_schema/mod.rs](crates/dbt-index-core/src/info_schema/mod.rs)
- [crates/dbt-index-core/src/info_schema/parse_safe.rs](crates/dbt-index-core/src/info_schema/parse_safe.rs)
- [crates/dbt-index-core/src/info_schema/schema.rs](crates/dbt-index-core/src/info_schema/schema.rs)
- [crates/dbt-index-core/src/info_schema/tests.rs](crates/dbt-index-core/src/info_schema/tests.rs)
- [crates/dbt-index-core/src/info_schema/tests_copy.rs](crates/dbt-index-core/src/info_schema/tests_copy.rs)
- [crates/dbt-index-core/src/info_schema/tests_epoch.rs](crates/dbt-index-core/src/info_schema/tests_epoch.rs)
- [crates/dbt-index-core/src/info_schema/tests_parse_safe.rs](crates/dbt-index-core/src/info_schema/tests_parse_safe.rs)
- [crates/dbt-index-core/src/info_schema/views.rs](crates/dbt-index-core/src/info_schema/views.rs)
- [crates/dbt-index-core/src/ingest/ingest_state.rs](crates/dbt-index-core/src/ingest/ingest_state.rs)
- [crates/dbt-index-core/src/ingest/metadata_to_parquet.rs](crates/dbt-index-core/src/ingest/metadata_to_parquet.rs)
- [crates/dbt-index-core/src/ingest/mod.rs](crates/dbt-index-core/src/ingest/mod.rs)
- [crates/dbt-index-core/src/lib.rs](crates/dbt-index-core/src/lib.rs)
- [crates/dbt-index-core/src/parquet.rs](crates/dbt-index-core/src/parquet.rs)
- [crates/dbt-index-core/src/view_defs.rs](crates/dbt-index-core/src/view_defs.rs)
- [crates/dbt-index-core/tests/view_ddl_portability.rs](crates/dbt-index-core/tests/view_ddl_portability.rs)
- [crates/dbt-jinja-utils/src/info_schema.rs](crates/dbt-jinja-utils/src/info_schema.rs)
- [crates/dbt-main/src/freshness.rs](crates/dbt-main/src/freshness.rs)
- [crates/dbt-metadata-parquet/Cargo.toml](crates/dbt-metadata-parquet/Cargo.toml)
- [crates/dbt-metadata-parquet/src/lib.rs](crates/dbt-metadata-parquet/src/lib.rs)
- [crates/dbt-metadata-parquet/src/parse_nodes.rs](crates/dbt-metadata-parquet/src/parse_nodes.rs)
- [crates/dbt-metadata/Cargo.toml](crates/dbt-metadata/Cargo.toml)
- [crates/dbt-metadata/src/file_registry.rs](crates/dbt-metadata/src/file_registry.rs)
- [crates/dbt-metadata/src/lib.rs](crates/dbt-metadata/src/lib.rs)
- [crates/dbt-schema-store/Cargo.toml](crates/dbt-schema-store/Cargo.toml)
- [crates/dbt-schema-store/src/lib.rs](crates/dbt-schema-store/src/lib.rs)
- [crates/dbt-schema-store/src/mock_store.rs](crates/dbt-schema-store/src/mock_store.rs)
- [crates/dbt-schema-store/src/parquet_cache.rs](crates/dbt-schema-store/src/parquet_cache.rs)
- [crates/dbt-schema-store/src/store.rs](crates/dbt-schema-store/src/store.rs)
- [crates/dbt-schema-store/tests/concurrent.rs](crates/dbt-schema-store/tests/concurrent.rs)
- [crates/dbt-schema-store/tests/perf.rs](crates/dbt-schema-store/tests/perf.rs)
- [crates/dbt-schema-store/tests/schema_store_contract.rs](crates/dbt-schema-store/tests/schema_store_contract.rs)
- [crates/dbt-tasks-core/src/local_schema_builder.rs](crates/dbt-tasks-core/src/local_schema_builder.rs)
- [crates/dbt-tasks-sa/src/graph.rs](crates/dbt-tasks-sa/src/graph.rs)

</details>



This page documents the technical implementation and architecture of the freshness checks, the `dbt-index-core` epoch and parquet ingestion processes, and the information schema views including schema store and metadata parquet management in the dbt-core v2 Rust rewrite. These components support critical warehouse metadata management and querying capabilities underpinning modern dbt runtime diagnostics, observability, and tooling.

---

## 1. Purpose and Scope

- **Freshness checks** enable `dbt source freshness` and related freshness-aware features by computing and persisting source data age and status.
- **`dbt-index-core` ingestion** reads raw epoch-layer parquet metadata files emitted during dbt runs and efficiently transforms them into a unified index, optimized for fast querying and integration with analytical views and downstream systems.
- **Information schema views** expose a consistent, queryable schema of dbt artifacts like nodes, runs, tests, and freshness metadata. Views sit over the parquet datasets or epoch relations.
- **Schema Store and metadata parquet** manage persistent storage of canonical dbt node schemas and materialized metadata in parquet format, supporting schema introspection and caching at compile and runtime.

This page explains the architectural components, data flow, key Rust types and functions, and integration mechanisms for these features.

---

## 2. Freshness Checks

### 2.1 Overview

Freshness checking assesses whether source tables or models are "fresh" based on the age of their most recent data, comparing timestamps to configured thresholds for warning and error states.

Freshness state is encapsulated mostly in the `dbt-freshness` crate (`freshness.rs`). It defines:

- **`FreshnessResult`**: Contains data freshness evaluation results with max loaded timestamp, snapshotted_at timestamp, age (seconds), and `FreshnessStatus` (Pass, Warn, Error).
- **`FreshnessTimestamps`**: A `BTreeMap` keyed by node unique IDs, caching freshness results during execution.
- Freshness time interval calculations and validations are done via helper functions like `calculate_seconds` which converts count-plus-period into seconds.
- Thresholds for warnings and errors are dynamically evaluated during runtime via `evaluate_freshness_thresholds`.

The freshness check flow involves querying max load timestamps for source nodes from the warehouse, comparing to configured rules, and updating freshness status accordingly. This integration extends into the compiled manifest and cast into the telemetry system to record freshness outcomes per source.

### 2.2 Key Functions and Types

- `FreshnessResult` structure provides timestamps and status [crates/dbt-freshness/src/freshness.rs:61-81]().
- `calculate_seconds` maps `FreshnessPeriod` enums into seconds [freshness.rs:91-124]().
- `validate_freshness_rules_early` enforces config correctness early [freshness.rs:143-150]().
- `evaluate_freshness_thresholds` compares current age vs thresholds and returns status [freshness.rs:153-178]().

### 2.3 Data Flow

1. During the run or source freshness invocation, freshness nodes are identified.
2. Warehouse metadata queries extract `max_loaded_at` timestamps for each source.
3. Freshness rules (`error_after`, `warn_after`) are applied via `evaluate_freshness_thresholds`.
4. Results are cached in `FreshnessTimestamps` and surfaced in telemetry and artifacts.

---

## 3. `dbt-index-core` Epochs and Parquet Ingestion

### 3.1 Overview

`dbt-index-core` manages indexing of metadata from raw parquet files emitted in the `target/private/metadata/` directory in **epoch layers**. Epochs correspond to a single run or parse event and are aggregated into tables representing nodes, columns, runs, freshness, etc.

Ingesting these epochs involves:

- Reading parquet metadata directly via Arrow.
- Writing unified index parquet files optimized for query performance.
- Supporting both **cold ingest** (full rebuild) and **delta ingest** (incremental update) using persisted ingest state.
- Maintaining manifest state in a JSON `.fusion_state.json` file for fast delta detection.

### 3.2 Key Components and Files

- `metadata_to_parquet.rs` orchestrates reading epochs and writing index parquet files using `IndexWriter` [crates/dbt-index-core/src/ingest/metadata_to_parquet.rs:1-187]().
- `state` tracks last processed epochs, base mtimes, and keeps alive parquet tracking [metadata_to_parquet.rs:60-170]().
- Cold ingest reads all epochs and writes full index parquet files.
- Delta ingest reads changed epochs and merges changes incrementally.
- The parquet writing is performed carefully with chunking to optimize Arrow memory use.

### 3.3 Data Flow Diagram: Epoch Ingestion and Index Write

```mermaid
flowchart TD
    subgraph Ingest
        A[Read epoch parquet files from target/private/metadata/]
        B[Parse rows via Arrow PRB reader]
        C[Build in-memory tables representing nodes, columns, runs, freshness]
        D[Write unified index parquet files with IndexWriter]
        E[Persist ingest state (.fusion_state.json)]
    end
    subgraph Queries
        F[Users query via DuckDB/SQL or Rust API]
        G[Read latest unified parquet index files]
    end

    A --> B --> C --> D --> E
    D --> G
    F --> G
```

### 3.4 Implementation Details

- Metadata ingestion happens without DuckDB SQL when using the Arrow direct path (`dbt-index ingest --fusion`).
- `IndexWriter` manages writing parquet files in multiple staged tables, committing atomically or rolling back on failure.
- Persisted ingest state controls epoch numbers to decide incremental vs full load.
- The ingestion and writing are highly optimized; benchmarked ingest of ~6000 nodes in 200ms cold vs 4.5s through DuckDB.
- The `has_persisted_state()` function checks for existing state indicating a prior ingest.

---

## 4. Information Schema Views

### 4.1 Overview

The information schema exposes dbt project metadata as flattened, queryable parquet tables organized under three logical schemas:

- `dbt` — project metadata (nodes, packages, models, sources, tests)
- `dbt_rt` — runtime ephemeral results (runs, run_results, invocations)
- `dbt_internal` — internal tables not part of the public contract

This abstraction surfaces an industry-standard `INFORMATION_SCHEMA`-style catalog over dbt model metadata.

### 4.2 Declarative Schema Contracts

- Each table is defined via a `TableSpec` describing:

  - Namespace (`Ns`) and source (`Src`) of the parquet base table.
  - Filters (e.g. resource types like `model`, `seed`).
  - Full column vocabulary.

- A Rust macro `node_cols![]` declares columns common to node-derived tables.
- Tables exist as parquet files (`dbt.models.parquet`, etc.) accompanied by generated views (`views.sql`) to expose them for SQL queries.

### 4.3 Views and Querying

- The `views.sql` defines queries overlaying parquet files to provide joined, filtered, and interpreted metadata.
- There is a **parse-safe subset** of views for use during parse-time checks, omitting columns that are populated only after compile or runtime to ensure valid error detection on missing data.
- Another layer generates **epoch views** dynamically querying the raw epoch parquet files live, bypassing materialization.

### 4.4 Components and Files

- `schema.rs` defines the tables and columns for the information schema, including the union of resource types and metadata columns [crates/dbt-index-core/src/info_schema/schema.rs:1-201]().
- `epoch_views.rs` generates SQL views over raw epoch parquet files for live querying [info_schema/epoch_views.rs:1-145]().
- `parse_safe.rs` declares a curated subset of views safe for parse-time metadata checks [info_schema/parse_safe.rs:1-126]().
- `mod.rs` implements the write path producing parquet files and registering views in `dbt-index-core` [info_schema/mod.rs:1-160]().

### 4.5 DuckDB Integration and Backend

- The `Db` struct manages an in-memory DuckDB instance registering parquet files as virtual tables and exposing views.
- A backend trait `Backend` abstracts the query execution interface.
- `DuckDbViewsBackend` holds mutex-protected connections and registers the manifest views from the index directory.
- Queries are executed within this context to power GUI tools, CLI features, and observability APIs.

---

## 5. Schema Store and Metadata Parquet Storage

### 5.1 Schema Store

- The `dbt-schema-store` crate implements a filesystem-backed cache of canonical, materialized dbt node schemas and their metadata [crates/dbt-schema-store/src/store.rs:1-167]().

- It stores different classes of schemas as `LookupEntry`:

  - `Selected` — analyzed during the current invocation (compile time).
  - `Frontier` — sources or cross-project references from remote warehouse.
  - `Deferred` — nodes deferred to another manifest.
  - `External` — external tables discovered dynamically.
  - `Local` — YAML sources with local schema definitions.

- Entries are cached in memory and persisted as epoch-append Parquet files with optional TTL (time-to-live) expiration on remote ones.

- Two parquet cache directories are used:

  - `private/metadata/compile/schemas` for compile-time analyzed schemas (no TTL).
  - `private/metadata/warehouse/schemas` for warehouse-fetched remote schemas (has TTL).

- The cache implementation initializes itself by pre-loading snapshot entries from parquet, skipping stale or missing schemas.

### 5.2 Metadata Parquet

- Metadata about dbt models, runs, freshness, columns, etc. is stored as parquet files in the metadata directories.

- `dbt-metadata-parquet` crate organizes different kinds of metadata parquet files via modules like `parse_nodes`, `compile_columns`, `runtime_freshness`, `runtime_results`, etc.

- This metadata is the base for the information schema views and is ingested during indexing.

---

## 6. Natural Language to Code Entity Bridge Diagrams

### 6.1 Freshness Checks to Code Entities

```mermaid
flowchart TD
  subgraph Freshness_Checks
    direction LR
    A["Configuration: freshness rules (count, period)"] --> B["Freshness Evaluation"]
    B --> C["FreshnessResult (max_loaded_at, age, status)"]
    C --> D["FreshnessTimestamps cache"]
    B --> E["evaluate_freshness_thresholds()"]
    B --> F["validate_freshness_rules_early()"]
  end

  subgraph Key_Types
    B -.-> "FreshnessNodeRef trait"
    C -.-> "FreshnessResult struct [dbt-freshness/src/freshness.rs:61-81]"
    D -.-> "FreshnessTimestamps struct [freshness.rs:83-89]"
    E -.-> "evaluate_freshness_thresholds [freshness.rs:153-178]"
    F -.-> "validate_freshness_rules_early [freshness.rs:143-150]"
  end
```

### 6.2 Epoch Metadata Ingest and Info Schema Materialization

```mermaid
flowchart TD
  subgraph Epoch_Ingest
    A["Epoch parquet files in target/private/metadata/"] --> B["metadata_to_parquet.ingest_from_metadata_direct()"]
    B --> C["IndexWriter writes unified parquet index files"]
    C --> D["Persist IngestState (.fusion_state.json)"]
  end

  subgraph Info_Schema_Projection
    E["Index parquet files in staging dir"] --> F["write_info_schema() projects source to info schema"]
    F --> G["Generate materialized parquet files (versioned_dir)"]
    G --> H["Generate views.sql"]
  end

  subgraph DuckDb_Backend
    H --> I["Db registers views and parquet files"]
    I --> J["Backend serves queries (query_arrow, execute)"]
  end

  subgraph Code_Files
    B -.-> "[crates/dbt-index-core/src/ingest/metadata_to_parquet.rs:159-177]"
    C -.-> "[crates/dbt-index-core/src/parquet.rs:1-180]"
    D -.-> "[crates/dbt-index-core/src/ingest/metadata_to_parquet.rs:60-150]"
    F -.-> "[crates/dbt-index-core/src/info_schema/mod.rs:131-157]"
    H -.-> "[crates/dbt-index-core/src/info_schema/views.rs]"
    I -.-> "[crates/dbt-index-core/src/backend.rs:145-164]"
  end
```

---

## 7. Summary

This section of the dbt-core Rust codebase converges multiple related features for metadata freshness, indexing, storage, and querying:

- The **freshness subsystem** systematically calculates and tracks freshness status for source nodes.
- The **indexing engine** reads raw epoch parquet metadata from materialization steps and efficiently writes unified parquet snapshots.
- The **information schema** defines a declarative schema for project metadata exposed via views over parquet datasets or epoch relations.
- The **schema store** manages canonical dbt node schemas with separate backing stores for compile-time and warehouse remote origins.
- The **DuckDB-backed info schema backend** wires all the parquet files and views into a query engine accessible by CLI/UI and other tools.

Together they provide robust metadata management critical to enabling advanced dbt observability, developer productivity, and analysis at scale.

---

## References and Sources

- `crates/dbt-freshness/src/freshness.rs:1-186`  
- `crates/dbt-index-core/src/ingest/metadata_to_parquet.rs:1-187`  
- `crates/dbt-index-core/src/parquet.rs:1-180`  
- `crates/dbt-index-core/src/info_schema/schema.rs:1-201`  
- `crates/dbt-index-core/src/info_schema/epoch_views.rs:1-145`  
- `crates/dbt-index-core/src/info_schema/parse_safe.rs:1-126`  
- `crates/dbt-index-core/src/info_schema/mod.rs:1-160`  
- `crates/dbt-index-core/src/backend.rs:1-164`  
- `crates/dbt-schema-store/src/store.rs:1-167`  
- `crates/dbt-metadata-parquet/src/lib.rs:1-14`

---

# Page: Observability: Tracing, Telemetry and Events

# Observability: Tracing, Telemetry and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/tracing/README.md](crates/dbt-common/src/tracing/README.md)
- [crates/dbt-common/src/tracing/layers/mod.rs](crates/dbt-common/src/tracing/layers/mod.rs)
- [crates/dbt-common/src/tracing/layers/query_log.rs](crates/dbt-common/src/tracing/layers/query_log.rs)
- [crates/dbt-common/src/tracing/tests/mod.rs](crates/dbt-common/src/tracing/tests/mod.rs)
- [crates/dbt-telemetry/README.md](crates/dbt-telemetry/README.md)
- [crates/dbt-telemetry/src/serialize/json.rs](crates/dbt-telemetry/src/serialize/json.rs)
- [crates/dbt-tracing/AGENTS.md](crates/dbt-tracing/AGENTS.md)
- [crates/dbt-tracing/Cargo.toml](crates/dbt-tracing/Cargo.toml)
- [crates/dbt-tracing/README.md](crates/dbt-tracing/README.md)
- [crates/dbt-tracing/src/layers/jsonl_writer.rs](crates/dbt-tracing/src/layers/jsonl_writer.rs)
- [crates/dbt-tracing/src/layers/mod.rs](crates/dbt-tracing/src/layers/mod.rs)
- [crates/dbt-tracing/src/layers/otlp.rs](crates/dbt-tracing/src/layers/otlp.rs)
- [crates/dbt-tracing/src/serialize/arrow.rs](crates/dbt-tracing/src/serialize/arrow.rs)
- [crates/dbt-tracing/src/serialize/deserialize.rs](crates/dbt-tracing/src/serialize/deserialize.rs)
- [crates/dbt-tracing/src/serialize/json.rs](crates/dbt-tracing/src/serialize/json.rs)
- [crates/dbt-tracing/src/serialize/mod.rs](crates/dbt-tracing/src/serialize/mod.rs)
- [crates/dbt-tracing/src/serialize/traits.rs](crates/dbt-tracing/src/serialize/traits.rs)
- [crates/dbt-tracing/src/tests/serialize_json_tests.rs](crates/dbt-tracing/src/tests/serialize_json_tests.rs)

</details>



This section provides a high-level overview of the observability infrastructure in the dbt Fusion system (dbt-core v2, Rust rewrite). Observability here refers to the structured tracing, event logging, telemetry schema design, and event pipelines that enable rich introspection and monitoring of dbt's execution. We describe the core components and how they relate, with pointers to detailed child pages that handle the technical specifics.

---

## Scope and Purpose

Observability in dbt Fusion is built on structured telemetry: spans, logs, and events with strong typing and schema guarantees, enabling consistent processing and export to multiple backends. This section covers:

- How runtime spans and logs are created and emitted from dbt code.
- The layered architecture that processes and filters telemetry data.
- Formatters, UI layers, and file outputs for viewing and recording logs.
- Telemetry schemas defining structured event attributes.
- Event serialization formats and pipelines for export.

Detailed mechanisms such as tracing layers, terminal UI, telemetry schemas, event serialization, and vortex client integration are covered in the child pages:

- [Tracing Layers and Terminal UI](#7.1)
- [Telemetry Schemas and Vortex Events](#7.2)

---

## Architecture Overview

Observability features build on three main Rust crates:

```mermaid
graph TD
  A["dbt Code (dbt_common)"]
  B["dbt-common::tracing"]
  C["dbt-tracing"]
  D["dbt-telemetry / dbt-telemetry-private"]

  A -->|span emit helpers| B
  B -->|trace config, user-facing layers/middlewares| C
  C -->|core generic telemetry pipeline| D

  subgraph Core Libraries
    C
    D
  end

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style B fill:#ccf,stroke:#333,stroke-width:1px
  style C fill:#cfc,stroke:#333,stroke-width:1px
  style D fill:#fcf,stroke:#333,stroke-width:1px
```

- **dbt Code (`dbt_common`)** — Uses span and event helpers (`create_info_span`, `create_root_info_span`) to emit structured telemetry events during compilation, execution, and CLI phases.
- **dbt-common::tracing** — Integrates the generic telemetry library with dbt-specific needs. Owns the `FsTraceConfig`, tracing initialization, user-facing formatters, CLI log layering, dbt-specific middlewares, and convenience emit helpers.
- **dbt-tracing** — The core structured telemetry system. Defines `TelemetryDataLayer`, middleware, consumer traits, filtering, metrics, and layered output (JSONL, OTLP, Parquet, pretty print).
- **dbt-telemetry** — Contains concrete dbt/Fusion event and span schemas, code-generated protobufs, JSON and Arrow serialization, and event registries.

This layered arrangement cleanly separates generic telemetry plumbing from dbt-specific logic and event schemas, promoting reusability and clear boundaries.

Sources:  
- `crates/dbt-common/src/tracing/README.md:1-110`  
- `crates/dbt-tracing/README.md:1-90`  

---

## Emitting Spans and Logs from dbt Code

In dbt code, spans and log events are emitted using the structured telemetry helpers exposed by `dbt_common`:

```rust
use dbt_common::{create_info_span, create_root_info_span};
use dbt_telemetry::Invocation;

let root = create_root_info_span(Invocation {
    invocation_id: invocation_id.to_string(),
    parent_span_id: None,
    ..Default::default()
});

let _root_guard = root.enter();

let phase = create_info_span(PhaseExecuted::start_general(phase)).entered();
```

Additionally, common log message helpers are provided for user-facing logs with consistent locations, severity, and error code handling:

```rust
use dbt_common::tracing::dbt_emit::{
    emit_error_log_from_fs_error, emit_info_log_message, emit_warn_log_message,
};

emit_info_log_message("Parsing project");
emit_warn_log_message(code, "Deprecated config");
emit_error_log_from_fs_error(error);
```

These helpers ensure all spans and logs carry strongly-typed event attributes and integrate cleanly into the telemetry pipeline.

Sources:  
- `crates/dbt-common/src/tracing/README.md:110-150`  

---

## Telemetry Data Layer and Middleware

At the heart of the telemetry pipeline is the `TelemetryDataLayer`, the native `tracing_subscriber::Layer` that converts raw tracing spans and events into rich structured telemetry records:

- Generates globally unique span/event IDs.
- Extracts root trace context (e.g., from Invocation spans).
- Auto-injects code locations and attributes.
- Runs middleware pipeline before dispatch to consumers.
- Tracks span state for consistent filtering.

Middleware is used to:

- Downgrade or filter specific categories of logs (e.g., markdown errors).
- Apply warning/error transformations.
- Aggregate invocation-level metrics.
- Mark warning states on node spans.

This chain happens before records reach output consumers.

Middleware order example (from `FsTraceConfig::build_layers`):

1. `TelemetryMarkdownLogFilter` — downgrades markdown errors.
2. `TelemetryParsingErrorFilter` — deduplicates parsing errors.
3. `TelemetryWarnErrorOptionsMiddleware` — apply warn/error rules.
4. `TelemetryNodeWarnOutcome` — mark node spans with outcomes.
5. `TelemetryMetricAggregator` — aggregates final invocation metrics.

Sources:  
- `crates/dbt-common/src/tracing/README.md:20-110`  
- `crates/dbt-tracing/README.md:110-130`  

---

## Output Layers and Formatters

Telemetry consumers produce output from processed records. dbt contains multiple composable consumer layers:

- **Terminal UI Layer (`tui_layer`)**  
  Renders human-readable interactive or non-interactive console output with progress bars and color.

- **File Log Layer (`file_log_layer`)**  
  Writes unstructured `dbt.log` files for plain text logs.

- **JSON Compatibility Layer (`json_compat_layer`)**  
  Produces legacy-compatible JSON logs for backward compatibility.

- **Query Log Layer (`query_log`)**  
  Formats `query_log.sql`-style output from query execution spans.

- **Generic layers from `dbt-tracing`:**  
  JSONL file and stdout output, Parquet output, OTLP export.

The CLI controls these outputs via flags like `--log-format default|text|json|otel` and others for file export paths.

Sources:  
- `crates/dbt-common/src/tracing/README.md:70-90`  
- `crates/dbt-common/src/tracing/layers/mod.rs:1-8`  
- `crates/dbt-common/src/tracing/layers/query_log.rs:1-47`  

---

## Telemetry Schemas and Serialization

dbt telemetry uses rich, strongly typed event schemas defined in the `dbt-telemetry` crates. These schemas provide:

- Concrete typed attributes for spans and logs.
- Schema versioning and backward-compatible changes.
- Generated protobuf types for Rust.
- Arrow schema definitions for columnar serialization.
- JSON serialization/deserialization with full schema validation.

`dbt-tracing` provides generic serialization libraries, registry lookup traits for JSON and Arrow format, and test utilities for validating correct roundtrips.

Example core concepts:

- `AnyTelemetryEvent` — the trait representing a typed typed telemetry event with an event type string.
- `TelemetryRecord` — an envelope for span start, span end, or log records.
- `JsonRegistryLookup` and `ArrowRegistryLookup` traits provide polymorphic deserialization for events.

Sources contain extensive tests for JSON roundtrip, schema enforcement, and error handling of unknown or malformed events.

Sources:  
- `crates/dbt-tracing/src/serialize/traits.rs`  
- `crates/dbt-tracing/src/serialize/json.rs`  
- `crates/dbt-tracing/src/tests/serialize_json_tests.rs`  
- `crates/dbt-telemetry/src/serialize/json.rs`  

---

## How These Components Relate

```mermaid
flowchart TD
  subgraph "dbt Common Layer"
    direction TB
    emit_helpers["Emit helpers\n`create_info_span`,\n`dbt_emit::*`"]
    fs_trace_config["FsTraceConfig\nbuild_layers(),\ninit()"]
    dbt_formatters["User-facing Formatters\n(tui, query_log, json_compat, file_log)"]
    emit_helpers --> fs_trace_config
    fs_trace_config --> dbt_formatters
  end

  subgraph "Generic Tracing Core (dbt-tracing)"
    direction TB
    telemetry_data_layer["TelemetryDataLayer\nimplements tracing::Layer"]
    middleware_pipeline["Middleware Pipeline\nprocesses spans and logs"]
    consumer_layers["Consumer Layers\n(JSONL, Parquet, OTLP, Pretty)"]
    telemetry_data_layer --> middleware_pipeline --> consumer_layers
  end

  subgraph "Telemetry Schemas and Registries (dbt-telemetry)"
    schemas["Typed Event Schemas,\nArrow / JSON / Proto\nRegistries and Lookups"]
  end

  "dbt Common Layer" --> telemetry_data_layer
  telemetry_data_layer --> schemas
```

This diagram illustrates the layering:

- The **dbt Common Layer** adapts and assembles tracing for dbt-specific use cases.
- The **Generic Tracing Core** handles the structured telemetry pipeline with middleware and multiple output layers.
- The **Telemetry Schemas** module defines the data contract of events flowing through the system.

---

## Summary

- dbt Fusion's observability system is a multi-layered telemetry architecture.
- dbt code emits structured spans and logs using typed helpers.
- `dbt-common::tracing` configures tracing with dbt-specific middleware, formatters, and CLI layers.
- `dbt-tracing` provides the generic telemetry data pipeline, middleware traits, and consumers for exporting data.
- Typed telemetry schemas and serialization methods are centralized in `dbt-telemetry`.
- Outputs support rich terminal UI, file logs, JSON compatibility, query logs, and export formats like OTLP and Parquet.

For details on the tracing layers, UI, log formats, and metrics, see [Tracing Layers and Terminal UI](#7.1). For deep dives on schema definitions, Arrow serialization, JSON/proto formats, and vortex event pipelines, see [Telemetry Schemas and Vortex Events](#7.2).

---

# Links to Children

- **7.1. Tracing Layers and Terminal UI**  
  Technical details of CLI layer assembly in `FsTraceConfig::build_layers`, terminal UI (`tui_layer`), file and JSON logs, query_log layer, and dbt metrics.

- **7.2. Telemetry Schemas and Vortex Events**  
  Comprehensive guide on the dbt telemetry event schemas, protobuf code generation, arrow and JSON serialization, and integration with vortex telemetry pipeline.

---

# References

- `crates/dbt-common/src/tracing/README.md:1-177`  
- `crates/dbt-common/src/tracing/layers/mod.rs:1-8`  
- `crates/dbt-common/src/tracing/layers/query_log.rs:1-47`  
- `crates/dbt-tracing/README.md:1-141`  
- `crates/dbt-tracing/src/serialize/json.rs:1-219`  
- `crates/dbt-tracing/src/serialize/traits.rs:1-83`  
- `crates/dbt-tracing/src/tests/serialize_json_tests.rs:1-216`  
- `crates/dbt-telemetry/src/serialize/json.rs:1-200`

---

# Page: Tracing Layers and Terminal UI

# Tracing Layers and Terminal UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/tracing/README.md](crates/dbt-common/src/tracing/README.md)
- [crates/dbt-common/src/tracing/formatters/mod.rs](crates/dbt-common/src/tracing/formatters/mod.rs)
- [crates/dbt-common/src/tracing/formatters/node.rs](crates/dbt-common/src/tracing/formatters/node.rs)
- [crates/dbt-common/src/tracing/layers/file_log_layer.rs](crates/dbt-common/src/tracing/layers/file_log_layer.rs)
- [crates/dbt-common/src/tracing/layers/json_compat_layer.rs](crates/dbt-common/src/tracing/layers/json_compat_layer.rs)
- [crates/dbt-common/src/tracing/layers/mod.rs](crates/dbt-common/src/tracing/layers/mod.rs)
- [crates/dbt-common/src/tracing/layers/query_log.rs](crates/dbt-common/src/tracing/layers/query_log.rs)
- [crates/dbt-common/src/tracing/layers/tui_layer.rs](crates/dbt-common/src/tracing/layers/tui_layer.rs)
- [crates/dbt-common/src/tracing/tests/layers_json_compat_tests.rs](crates/dbt-common/src/tracing/tests/layers_json_compat_tests.rs)
- [crates/dbt-common/src/tracing/tests/mod.rs](crates/dbt-common/src/tracing/tests/mod.rs)
- [crates/dbt-telemetry/README.md](crates/dbt-telemetry/README.md)
- [crates/dbt-telemetry/src/attributes/registry.rs](crates/dbt-telemetry/src/attributes/registry.rs)
- [crates/dbt-telemetry/src/schemas/log/mod.rs](crates/dbt-telemetry/src/schemas/log/mod.rs)
- [crates/dbt-telemetry/src/serialize/json.rs](crates/dbt-telemetry/src/serialize/json.rs)
- [crates/dbt-tracing/AGENTS.md](crates/dbt-tracing/AGENTS.md)
- [crates/dbt-tracing/Cargo.toml](crates/dbt-tracing/Cargo.toml)
- [crates/dbt-tracing/README.md](crates/dbt-tracing/README.md)
- [crates/dbt-tracing/src/layers/jsonl_writer.rs](crates/dbt-tracing/src/layers/jsonl_writer.rs)
- [crates/dbt-tracing/src/layers/mod.rs](crates/dbt-tracing/src/layers/mod.rs)
- [crates/dbt-tracing/src/layers/otlp.rs](crates/dbt-tracing/src/layers/otlp.rs)
- [crates/dbt-tracing/src/serialize/arrow.rs](crates/dbt-tracing/src/serialize/arrow.rs)
- [crates/dbt-tracing/src/serialize/deserialize.rs](crates/dbt-tracing/src/serialize/deserialize.rs)
- [crates/dbt-tracing/src/serialize/json.rs](crates/dbt-tracing/src/serialize/json.rs)
- [crates/dbt-tracing/src/serialize/mod.rs](crates/dbt-tracing/src/serialize/mod.rs)
- [crates/dbt-tracing/src/serialize/traits.rs](crates/dbt-tracing/src/serialize/traits.rs)
- [crates/dbt-tracing/src/tests/serialize_json_tests.rs](crates/dbt-tracing/src/tests/serialize_json_tests.rs)

</details>



This section (7.1) covers the internal implementation details and data flow of dbt's tracing layers and terminal user interface components. It explains the core layers responsible for emitting logs and telemetry during command execution. Key components include the TUI layer for interactive terminal output, file logging layers, and a JSON compatibility layer supporting legacy structured formats. The section also covers formatters, query logging, dbt metrics, and progress UI.

---

## 1. Overview

dbt’s diagnostics, observability, and telemetry systems rely on layering multiple *consumer layers* that receive structured telemetry events from the core tracing infrastructure (`dbt-tracing`). These layers handle different output modalities:

- **TUI Layer** (`tui_layer`): Handles interactive console output, including progress bars, spinners, and user-friendly display of spans/events on stdout and stderr.
- **File Log Layer** (`file_log_layer`): Writes human-readable logs to a file, with timestamps and severity levels.
- **JSON Compatibility Layer** (`json_compat_layer`): Emits structured logs in a JSON format compatible with legacy dbt-core JSON log consumers.

The system also includes specialized formatters for rendering distinct event types, query logs for SQL execution information, dbt metrics instrumentation, and a progress UI that visually tracks phases and operations.

---

## 2. Data Flow and Layer Architecture

### 2.1 Telemetry Consumer Layers

Telemetry data flows from the `dbt-tracing` core, which wraps the native Rust `tracing` library, into middleware and consumer layers specific to dbt's telemetry semantics. Each layer implements the `TelemetryConsumer` trait, allowing independent filtering of spans and logs.

Diagram: **Telemetry Event Flow to Consumer Layers**

```mermaid
flowchart LR
    A[Application Code] -->|tracing spans/events| B[TelemetryDataLayer (dbt-tracing)]
    B -->|Structured Records| C[Middleware Pipeline]
    C -->|Filtered Records| D[TuiLayer (crates/dbt-common/src/tracing/layers/tui_layer.rs)]
    C -->|Filtered Records| E[FileLogLayer (crates/dbt-common/src/tracing/layers/file_log_layer.rs)]
    C -->|Filtered Records| F[JsonCompatLayer (crates/dbt-common/src/tracing/layers/json_compat_layer.rs)]
    C -->|Filtered Records| G[QueryLogLayer (crates/dbt-common/src/tracing/layers/query_log.rs)]
```

- The `TelemetryDataLayer` converts native Rust tracing spans/events into `SpanStartInfo`, `SpanEndInfo`, and `LogRecordInfo` records enriched with dbt-specific event attributes.
- Middleware apply transformations or filtering before forwarding records to consumers.
- Multiple consumer layers run in parallel, each optimized for a particular output channel.

Sources:  
- `crates/dbt-common/src/tracing/layers/tui_layer.rs:1-195`  
- `crates/dbt-common/src/tracing/layers/file_log_layer.rs:1-185`  
- `crates/dbt-common/src/tracing/layers/json_compat_layer.rs:1-196`  
- `crates/dbt-tracing/README.md:1-141`  
- `crates/dbt-common/src/tracing/README.md:1-177`

---

## 3. The TUI Layer (`tui_layer`)

### 3.1 Purpose and Responsibilities

The TUI Layer is the primary interactive user interface for dbt commands run in a terminal. It renders progress bars, spinners, and rich user-facing log messages in real time.

It consumes telemetry events and spans such as:

- `NodeProcessed`, `NodeEvaluated` for model/test execution status.
- `PhaseExecuted` for compilation and runtime phases.
- Progress messages and generic operations.
- Dependency installation events.
- User log messages for stdout/stderr.

### 3.2 Key Structures and Flow

- **TuiConfig**: Configures the layer's behavior via parameters such as verbosity, log format, and command context (`FsCommand`).
- **ProgressId Enum**: Identifies distinct progress bar categories: `Phase`, `GenericOp`, and `DepsInstall`.
- Special internal events like `TuiAllProcessingNodesGroup` aggregate processing spans to display succinct terminal output for skipped or grouped nodes.

The layer listens for span lifecycle events and log records, formats them using extensive formatter functions, and updates the terminal viewport accordingly.

Example:  
`build_tui_layer()` takes max verbosity, log format, and config, returning a boxed `ConsumerLayer` that drives the TUI output with progress UI [crates/dbt-common/src/tracing/layers/tui_layer.rs:73-89]()

### 3.3 Progress UI

The TUI Layer uses `dbt_tui_progress` to manage progress bars and spinners. Progress bars are keyed by `ProgressId` for multi-bar support and state management.

For example:
- A phase execution progress bar is keyed by `ProgressId::Phase(ExecutionPhase)`.
- Generic operations have progress keyed by string IDs.
- Dependency installation has a dedicated `DepsInstall` progress bar.

The layer updates live progress messages reflecting phase status, operation counts, or dependency installs in a user-friendly, colorized manner with ANSI terminal support.

Sources:  
- `crates/dbt-common/src/tracing/layers/tui_layer.rs:70-195, 25-70`  
- `crates/dbt-tui-progress` (referenced)  
- `crates/dbt-common/src/tracing/formatters/node.rs` for detailed formatting  

---

## 4. File Log Layer (`file_log_layer`)

### 4.1 Overview

The File Log Layer writes plain-text log output suitable for bundling inside `dbt.log` files. It annotates each log line with timestamps and severity prefixes.

### 4.2 Implementation

- Uses a background writer for efficient writing to slow IO sinks (files).
- Supports filtering on the `OUTPUT_LOG_FILE` flag to emit relevant telemetry events.
- Handles a broad set of span start/end and log record cases, including:

  - `Invocation` (dbt command invocation start)
  - `PhaseExecuted` (dbt execution phases)
  - `NodeEvaluated` and `NodeProcessed` (model and test nodes)
  - Dependency events (`DepsPackageInstalled`, `DepsAddPackage`, etc.)
  - Connection wait events
  - Generic operations

### 4.3 Formatting

It uses a rich suite of formatter helpers from `formatters/` modules to produce human-readable lines for each event/spans. Lines may include multi-line expansions for detailed errors or diffs.

The layer manages emitting headers, section delimiters, and etiquette for large lists such as selected nodes.

Example of writing lines with timestamp and severity prefix is implemented in `FileLogLayer::write_log_lines` [crates/dbt-common/src/tracing/layers/file_log_layer.rs:74-113]()

Sources:  
- `crates/dbt-common/src/tracing/layers/file_log_layer.rs:1-185`  
- `crates/dbt-common/src/tracing/formatters/mod.rs`  

---

## 5. JSON Compatibility Layer (`json_compat_layer`)

### 5.1 Purpose

This layer emits telemetry events in a JSON format that is compatible with legacy dbt-core JSON log consumers. It facilitates backward compatibility for users and tooling expecting the old JSON schema.

### 5.2 Design and Operation

- It writes directly to an IO writer or can be constructed with a background writer for performance.
- Selectively serializes a subset of event types supporting legacy tool expectations.
- Builds rich JSON objects for nodes, phases, invocations, etc., including timestamp formatting compliant with ISO 8601 (`format_timestamp_utc_zulu`).
- Some of the output fields are adapted to mimic the legacy naming and shape (e.g., `"node_path"`, `"node_status"`).
- This layer also integrates instrumentation metrics (`dbt_metrics`).

Function `build_json_compat_layer` constructs the consumer layer [crates/dbt-common/src/tracing/layers/json_compat_layer.rs:48-196]().

### 5.3 JSON Structure Example for Node Events

A JSON object for a node event packs fields like:

- `unique_id`
- `node_name`
- `resource_type`
- `materialized`
- `node_status`
- `node_started_at` and `node_finished_at` ISO strings
- `node_relation` object with `database`, `schema`, and `alias`

This is constructed by functions like `build_node_info_json`.

Sources:  
- `crates/dbt-common/src/tracing/layers/json_compat_layer.rs:1-196`  
- `crates/dbt-common/src/tracing/formatters/mod.rs`  
- `crates/dbt-common/src/tracing/formatters/node.rs`  

---

## 6. Formatters

Formatters are pure formatting functions separately implemented for outputting user-friendly representations of telemetry events. They are organized into modules under `formatters/`:

- **Node Formatter**: Render node spans and statuses with color and alignment.
- **Phase Formatter**: Format execution phase progress and results.
- **Invocation Formatter**: Format overall session invocation summaries.
- **Generic Operation Formatter**: Format generic operations and items.
- **Hook Formatter**: Format hook execution start and end.
- **Progress Formatter**: Format progress messages for visual update in the TUI.
- **Dependency Formatter**: Render installation progress of packages.
- **Query Log Formatter**: Format SQL query events for query_log.sql output.
- **Log Message Formatter**: Format generic log messages.
- Other specialized formatters include connection wait, test results, and state diffs.

Formatters support colorized output controlled by the layer configuration and are invoked by all layers as applicable.

Example:  
`format_node_evaluated_start`, `format_node_processed_end`, `format_test_failure` are found in `formatters/node.rs` [crates/dbt-common/src/tracing/formatters/node.rs:10-172]()

Sources:  
- `crates/dbt-common/src/tracing/formatters/mod.rs`  
- `crates/dbt-common/src/tracing/formatters/node.rs`  

---

## 7. Query Log Layer

The `query_log_layer` (not shown in full here) outputs detailed logs for SQL queries executed during node runs. It tracks execution times, success/failure status, and user-facing diagnostics. This layer supports integration with warehouse query auditing.

Sources:  
- `crates/dbt-common/src/tracing/layers/query_log.rs` (briefly mentioned in dependency imports)

---

## 8. dbt Metrics Integration

`dbt_metrics` (referenced in `json_compat_layer`) provide instrumentation for the invocation and internal phases, capturing performance metrics and counts for telemetry consumers and dashboards.

---

## 9. Summary Diagram: System Mapping from Natural Language Components to Code Entities

```mermaid
classDiagram
    direction TB

    class TracingLayers {
        <<module>>
        +build_tui_layer()
        +build_file_log_layer_with_background_writer()
        +build_json_compat_layer()
    }

    class TuiLayer {
        <<struct>>
        +new(max_log_verbosity, is_interactive, TuiConfig)
        +implements TelemetryConsumer
    }

    class FileLogLayer {
        <<struct>>
        +new(writer)
        +implements TelemetryConsumer
    }

    class JsonCompatLayer {
        <<struct>>
        +new(writer, invocation_id, command, command_name)
        +implements TelemetryConsumer
    }

    class Formatters {
        <<mod>>
        +node
        +phase
        +invocation
        +deps
        +progress
    }

    TracingLayers --> TuiLayer : Constructs
    TracingLayers --> FileLogLayer
    TracingLayers --> JsonCompatLayer
    TuiLayer --> Formatters : uses
    FileLogLayer --> Formatters : uses
    JsonCompatLayer --> Formatters : uses

    note for TuiLayer "Interactive Terminal UI\nwith progress bars and spinners"
    note for FileLogLayer "Plain-text file logs\nwith timestamps and severity"
    note for JsonCompatLayer "Legacy-compatible JSON log output\nfor backward compatibility"
```

Sources:  
- `crates/dbt-common/src/tracing/layers/tui_layer.rs`  
- `crates/dbt-common/src/tracing/layers/file_log_layer.rs`  
- `crates/dbt-common/src/tracing/layers/json_compat_layer.rs`  
- `crates/dbt-common/src/tracing/formatters/mod.rs`  

---

## 10. Summary Diagram: Layer Composition and Output Targets

```mermaid
flowchart TD
    subgraph CLI_Command_Execution
        direction LR
        A[TelemetryDataLayer] -->|Structured Spans & Logs| B[TuiLayer]
        A --> C[FileLogLayer]
        A --> D[JsonCompatLayer]
        A --> E[QueryLogLayer]
    end

    B -->|stdout/stderr| F[User Terminal]
    C -->|log lines| G[dbt.log file]
    D -->|JSON lines| H[Legacy JSON Log Consumers]
    E -->|query data| I[query_log.sql]
```

- `TelemetryDataLayer` is the single entrypoint for all structured telemetry.
- Multiple layers simultaneously consume and render or emit their output to different sinks.
- The TUI Layer provides dynamic, progress-rich output on the console.
- The File Log Layer writes persistent logs to file.
- The JSON Compat Layer provides compatibility for older JSON-based tools.
- The Query Log Layer streams query execution data for audit or analysis.

Sources:  
- `crates/dbt-common/src/tracing/layers/tui_layer.rs`  
- `crates/dbt-common/src/tracing/layers/file_log_layer.rs`  
- `crates/dbt-common/src/tracing/layers/json_compat_layer.rs`  
- `crates/dbt-common/src/tracing/layers/query_log.rs`  

---

# Conclusion

The tracing layers and terminal UI in dbt integrate tightly with the generic `dbt-tracing` library to provide comprehensive logging and telemetry. The TUI Layer delivers an interactive user experience with progress bars and rich formatting, the File Log Layer writes traditional log files for debugging and records, while the JSON Compatibility Layer supports legacy tooling compatibility. The architecture supports extensibility with query logging and dbt metrics telemetry, all coordinated via structured event spans and logs emitted during dbt command lifecycle execution.

---

# Sources

- `crates/dbt-common/src/tracing/layers/tui_layer.rs:1-195`  
- `crates/dbt-common/src/tracing/layers/file_log_layer.rs:1-185`  
- `crates/dbt-common/src/tracing/layers/json_compat_layer.rs:1-196`  
- `crates/dbt-common/src/tracing/formatters/node.rs:1-172`  
- `crates/dbt-common/src/tracing/formatters/mod.rs:1-19`  
- `crates/dbt-common/src/tracing/README.md:1-177`  
- `crates/dbt-tracing/README.md:1-141`

---

# Page: Telemetry Schemas and Vortex Events

# 7.2 Telemetry Schemas and Vortex Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/tracing/invocation.rs](crates/dbt-common/src/tracing/invocation.rs)
- [crates/dbt-env/src/env.rs](crates/dbt-env/src/env.rs)
- [crates/dbt-env/src/mod.rs](crates/dbt-env/src/mod.rs)
- [crates/dbt-tasks-core/src/task_spans.rs](crates/dbt-tasks-core/src/task_spans.rs)
- [crates/dbt-telemetry/Cargo.toml](crates/dbt-telemetry/Cargo.toml)
- [crates/dbt-telemetry/include/dbtlabs/proto/public/v1/events/fusion/node/node.proto](crates/dbt-telemetry/include/dbtlabs/proto/public/v1/events/fusion/node/node.proto)
- [crates/dbt-telemetry/src/attributes/context.rs](crates/dbt-telemetry/src/attributes/context.rs)
- [crates/dbt-telemetry/src/attributes/mod.rs](crates/dbt-telemetry/src/attributes/mod.rs)
- [crates/dbt-telemetry/src/gen/dbtlabs_proto_public.bin](crates/dbt-telemetry/src/gen/dbtlabs_proto_public.bin)
- [crates/dbt-telemetry/src/gen/v1.public.events.fusion.node.rs](crates/dbt-telemetry/src/gen/v1.public.events.fusion.node.rs)
- [crates/dbt-telemetry/src/gen/v1.public.events.fusion.node.serde.rs](crates/dbt-telemetry/src/gen/v1.public.events.fusion.node.serde.rs)
- [crates/dbt-telemetry/src/impls/v1_public_events_fusion_node.rs](crates/dbt-telemetry/src/impls/v1_public_events_fusion_node.rs)
- [crates/dbt-telemetry/src/schemas/log/state_mod_diff.rs](crates/dbt-telemetry/src/schemas/log/state_mod_diff.rs)
- [crates/dbt-telemetry/src/schemas/span/asset.rs](crates/dbt-telemetry/src/schemas/span/asset.rs)
- [crates/dbt-telemetry/src/schemas/span/hook.rs](crates/dbt-telemetry/src/schemas/span/hook.rs)
- [crates/dbt-telemetry/src/schemas/span/invocation.rs](crates/dbt-telemetry/src/schemas/span/invocation.rs)
- [crates/dbt-telemetry/src/schemas/span/node.rs](crates/dbt-telemetry/src/schemas/span/node.rs)
- [crates/dbt-telemetry/src/schemas/span/onboarding.rs](crates/dbt-telemetry/src/schemas/span/onboarding.rs)
- [crates/dbt-telemetry/src/schemas/span/phase.rs](crates/dbt-telemetry/src/schemas/span/phase.rs)
- [crates/dbt-telemetry/src/schemas/span/query.rs](crates/dbt-telemetry/src/schemas/span/query.rs)
- [crates/dbt-telemetry/src/serialize/arrow.rs](crates/dbt-telemetry/src/serialize/arrow.rs)
- [crates/dbt-telemetry/src/serialize/mod.rs](crates/dbt-telemetry/src/serialize/mod.rs)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/agent_interaction.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/agent_interaction.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/beacon.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/beacon.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/canvas.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/canvas.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/copilot.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/copilot.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/dbt_wizard.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/dbt_wizard.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/docs.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/docs.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/fusion.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/fusion.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/fusion_onboarding.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/fusion_onboarding.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/insights.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/insights.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/litellm_gateway.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/litellm_gateway.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/mcp.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/mcp.proto)
- [crates/proto-rust/include/dbtlabs/proto/public/v1/events/vscode.proto](crates/proto-rust/include/dbtlabs/proto/public/v1/events/vscode.proto)
- [crates/proto-rust/src/gen/dbtlabs_proto_public.bin](crates/proto-rust/src/gen/dbtlabs_proto_public.bin)
- [crates/proto-rust/src/gen/v1.public.events.fusion.rs](crates/proto-rust/src/gen/v1.public.events.fusion.rs)
- [crates/vortex-client/Cargo.toml](crates/vortex-client/Cargo.toml)
- [crates/vortex-client/src/client.rs](crates/vortex-client/src/client.rs)
- [crates/vortex-client/src/lib.rs](crates/vortex-client/src/lib.rs)
- [crates/vortex-events/Cargo.toml](crates/vortex-events/Cargo.toml)
- [crates/vortex-events/src/event_functions.rs](crates/vortex-events/src/event_functions.rs)

</details>



This section provides an in-depth technical overview of dbt's telemetry infrastructure related to schemas, event serialization, and the Vortex event pipeline. It covers the implementation and data flow of the dbt-telemetry span and log schemas, serialization formats (Arrow and JSON), Protobuf-generated Rust event types, and the Vortex client responsible for efficient event delivery.

---

## Introduction

Telemetry in dbt Fusion (the Rust rewrite of dbt-core) is designed to emit detailed structured events about the execution lifecycle, node evaluations, adapter interactions, and the runtime environment. These events enable observability and monitoring and are structured using Protobuf schemas. Events are serialized into efficient wire formats like Arrow or JSON and then sent to the Vortex ingestion client.

Key components covered here:

- **Telemetry Schemas**: Protobuf-defined message types describing event data structures, including invocation, node events, adapter info, and phases.
- **Arrow / JSON Serialization**: Intermediate representations for telemetry attributes enabling efficient columnar serialization with Arrow.
- **Proto-Rust Generated Events**: Rust structs generated from Protobuf definitions representing Fusion events.
- **Vortex Client**: Client library responsible for batching, serializing, and delivering events asynchronously to the Vortex telemetry backend.

---

## Telemetry Schemas

### Protobuf Event Definitions

Telemetry events are defined in Protobuf files under the `dbtlabs/proto/public/v1/events/fusion` namespace. These include fundamental message types such as:

- `Invocation` — emitted at start/end of a dbt command invocation, capturing user, project, and command metadata.
- `AdapterInfo` and `AdapterInfoV2` — adapter connection metadata, with V2 adding richer model-level adapter details.
- `RunModel` — represents execution results for a dbt node.
- **Node-related messages** in the `fusion.node` package (e.g., `NodeEvaluated`, `NodeProcessed`, and nested types like `NodeCacheDetail`, `TestEvaluationDetail`).
- `ExecutionPhase` enum — represents various discrete phases in the dbt execution lifecycle like `Render`, `Run`, `FreshnessAnalysis`, etc.

These event definitions form the contract for structured telemetry emitted by the runtime. Each message includes fields annotated with Protobuf tags and metadata flags, such as the toggle for Vortex enrichment and required fields.

#### Example: `Invocation` Event

The `Invocation` event includes fields like:

- `invocation_id` (UUID, unique per invocation)
- `project_id` (MD5 hash of dbt project name)
- `user_id` (UUID to identify user across invocations)
- `command` (full CLI command string)
- `progress` ("start", "end", etc.)
- `version` (dbt version)
- `distribution` (dbt distribution string)

This event initializes context and links downstream events via `invocation_id`.

*Details at:*  
`crates/proto-rust/include/dbtlabs/proto/public/v1/events/fusion.proto:93-156`  
`crates/proto-rust/src/gen/v1.public.events.fusion.rs:98-158`  

---

### Telemetry Enums and Details

Events use enumerations to categorize key aspects like node types, outcomes, reasons for skips or errors, and materializations. Example enums include:

- `NodeType` (`MODEL`, `SEED`, `TEST`, etc.)
- `NodeOutcome` (`SUCCESS`, `ERROR`, `SKIPPED`, etc.)
- `NodeErrorType` (`INTERNAL`, `EXTERNAL`, `USER`)
- `NodeCancelReason` (`USER_CANCELLED`)
- `NodeSkipReason` (`UPSTREAM`, `CACHED`, `NO_OP`, etc.)

These enums, defined in Protobuf packages like `fusion.node` and in Rust wrappers, standardize event semantics for processing and filtering telemetry data.

*Details at:*  
`crates/dbt-telemetry/src/gen/v1.public.events.fusion.node.rs:9-186`  
`crates/dbt-telemetry/src/impls/v1_public_events_fusion_node.rs:14-186`  

---

## Serialization: Arrow and JSON

### Arrow Serialization

The telemetry attributes can be serialized via Apache Arrow, a columnar in-memory format optimized for analytics. This supports efficient storage and querying of telemetry logs.

- The `ArrowAttributes` struct models common telemetry event fields for Arrow serialization.
- It supports both well-known telemetry fields (e.g., `phase`, `node_type`, `materialization`, `duration_ms`) and a flexible `json_payload` string for infrequent or dynamic attributes.
- Arrow serialization is integrated with the telemetry event trait implementations and supports round-tripping between JSON and Arrow formats.

This layered serialization facilitates fast ingestion and storage with reduced storage footprint.

*Reference:* `crates/dbt-telemetry/src/serialize/arrow.rs:1-179`

```mermaid
flowchart TB
    subgraph Serialization Formats
        Arrow[ArrowAttributes Struct]
        JSON[JSON payload field]
    end

    Event[Telemetry Event Struct] --> Arrow
    Event --> JSON
    Arrow -->|columnar data| Storage[Telemetry Storage/Parquet]
    JSON -->|dynamic or sparse data| Storage
```

Sources: `crates/dbt-telemetry/src/serialize/arrow.rs`

---

### JSON Serialization

For dynamic or less structured data, events include optional JSON payload fields to serialize nested or complex structures that don't map neatly to flat Arrow columns.

- JSON serializations are embedded within event messages as strings.
- This supports backward compatibility and flexible attribute extension without Protobuf schema changes.
- Internal payloads, such as `NodeEvaluatedJsonPayload` or `NodeProcessedJsonPayload`, handle deserialization and cleanup.

Serialization is derived via Serde, and protobuf Rust types implement `serde::Serialize`/`Deserialize`.

Sources:  
- `crates/dbt-telemetry/src/schemas/span/node.rs:78-157`  
- `crates/dbt-telemetry/src/gen/v1.public.events.fusion.node.serde.rs:1-153`  

---

## Proto-Rust Generated Events

The runtime telemetry events in dbt Fusion use Rust structs auto-generated from Protobuf definitions via `prost`. These are placed under modules like `proto_rust::v1::public::events::fusion` and its submodules.

- Each event struct (e.g. `AdapterInfo`, `AdapterInfoV2`, `Invocation`, `NodeEvaluated`) corresponds to a Protobuf message with the same semantic meaning.
- These types include fields for message IDs, foreign keys linking events, and rich typed data relevant to telemetry.
- Common context fields enable enrichment with environment and telemetry metadata via Vortex.

Accessor methods provide human-readable values for enum fields (e.g., `NodeType::as_static_ref()`) and standardized display strings.

### Example: AdapterInfo and Invocation

```rust
// Simplified structure example
pub struct AdapterInfo {
    pub event_id: String,
    pub invocation_id: String,
    pub adapter_type: String,
    pub adapter_unique_id: String,
    pub common_context: Option<...>,
}

pub struct Invocation {
    pub event_id: String,
    pub invocation_id: String,
    pub project_id: String,
    pub user_id: String,
    pub command: String,
    pub progress: String,
    pub version: String,
    pub distribution: String,
    pub common_context: Option<...>,
}
```

*Details at:*  
`crates/proto-rust/src/gen/v1.public.events.fusion.rs:1-158`  
`crates/dbt-telemetry/src/impls/v1_public_events_fusion_node.rs:1-187`

---

## Event Emission and Vortex Client

### Event Emitter Interface

The `DiscreteEventEmitter` trait abstracts event emission:

- Configurable for enabling/disabling telemetry.
- Methods to send invocation start/end events.
- Implementations include a No-op emitter (`NoopEventEmitter`) and a default emitter (`DefaultEventEmitter`).

The default event emitter initializes context from the runtime environment and logs Protobuf messages to Vortex.

```mermaid
flowchart TD
    A[Runtime System] --> B[DiscreteEventEmitter Trait]
    B --> C[DefaultEventEmitter]
    B --> D[NoopEventEmitter]
    C --> E[Emission of Protobuf Messages]
```

*Reference:*  
`crates/vortex-events/src/event_functions.rs:33-158`  

---

### Vortex Client

The Vortex client asynchronously batches and sends telemetry events to the backend API or writes to a file in dev mode.

Key aspects:

- **VortexProducerClient** configures batched event publishing parameters such as batch size, flush interval, and body size limits.
- Event batching (`Batch` struct) monitors current batch size and flush deadlines and triggers sends.
- Exponential backoff with jitter supports resilient retries on send errors.
- The client reads configuration from environment variables such as `VORTEX_BASE_URL`.

```mermaid
sequenceDiagram
    participant Host as Host Application
    participant Vortex as VortexProducerClient
    participant Backend as Vortex API Endpoint

    Host->>Vortex: log_proto(message)
    Vortex->>Vortex: add message to Batch
    Vortex-->>Backend: send batched VortexMessageBatch
    alt send fails
        Vortex->>Vortex: backoff & retry
    else send succeeds
        Vortex->>Vortex: clear batch
    end
```

*Details at:*  
`crates/vortex-client/src/client.rs:1-187`

---

### Invocation Lifecycle Events

The event emitter uses `invocation_start_event` and `invocation_end_event` functions to log the beginning and end of a dbt invocation execution.

- On start, `Invocation` and `InvocationEnv` events are logged, seeded with user and project IDs.
- On end, an `Invocation` event with `progress = "end"` and `result_type` set reflects completion status.
- Events are serialized as Protobuf via `log_proto` calls which pass to Vortex.

```mermaid
flowchart LR
    Start[Invocation Start] --> Invocation[Invocation Event struct]
    Invocation --> log_proto
    log_proto --> VortexClient[Send to Vortex]
    ...
    End[Invocation End] --> InvocationEnd[Invocation Event with progress="end"]
    InvocationEnd --> log_proto
    log_proto --> VortexClient
```

*Details at:*  
`crates/vortex-events/src/event_functions.rs:48-178`  

---

## Data Flow Summary

```mermaid
flowchart TD
    subgraph Sys[DBT Fusion Runtime]
        RunCmd[Run dbt Command]
        EventEmit[DiscreteEventEmitter]
    end

    subgraph Proto[Protobuf Event Types]
        InvocationMsg[Invocation]
        AdapterInfoMsg[AdapterInfo / AdapterInfoV2]
        NodeMsg[Node Evaluated/Processed]
    end

    subgraph Ser[Serialization]
        ArrowSer[Arrow Serialization (ArrowAttributes)]
        JSONSer[JSON Payload Serialization]
        ProtoSer[Protobuf Binary Encoding]
    end

    subgraph Client[Vortex Client]
        BatchLayer[Batch Messages]
        AsyncSend[Async Retry Send]
    end

    RunCmd --> EventEmit
    EventEmit -->|Emit events| InvocationMsg
    EventEmit -->|Emit events| AdapterInfoMsg
    EventEmit -->|Emit events| NodeMsg
    InvocationMsg & AdapterInfoMsg & NodeMsg --> ProtoSer
    ProtoSer --> Client
    Client --> BatchLayer --> AsyncSend
    AsyncSend -->|Send to Vortex API or File in DevMode| RemoteServer[Vortex Backend]
    ArrowSer & JSONSer --> ProtoSer
```

This diagram captures the end-to-end path from runtime execution to telemetry event emission and transmission.

Sources:  
- `crates/vortex-events/src/event_functions.rs`  
- `crates/proto-rust/src/gen/v1.public.events.fusion.rs`  
- `crates/dbt-telemetry/src/schemas/span/node.rs`  
- `crates/dbt-telemetry/src/serialize/arrow.rs`  
- `crates/vortex-client/src/client.rs`

---

## Key Rust Crates and Modules

| Crate/Module                 | Responsibility                                      |
|----------------------------|----------------------------------------------------|
| `dbt-telemetry`             | Defines span/log event schemas, Arrow/JSON serialization, telemetry attributes |
| `vortex-events`             | Implements event emission logic, DiscreteEventEmitter trait and its implementations |
| `proto-rust`                | Protobuf-generated structs for all Fusion telemetry events |
| `vortex-client`             | Client for asynchronous batching and delivery of telemetry events to Vortex service |
| `dbt-common`                | Provides utilities like UUID generation, environment context |
| `dbt-env`                  | Accesses environment variables for telemetry configuration |

---

## Summary

dbt Fusion's observability pipeline employs a robust, schema-driven telemetry framework built on Protobuf definitions that capture deep runtime and node-level information. Events serialize into efficient formats (Arrow, JSON, Protobuf) and are sent reliably to the Vortex telemetry ingestion service by an asynchronous, batch-capable client. This infrastructure enables advanced telemetry analytics and operational insight for dbt projects.

---

# References to Code Files and Lines

- Event emitter trait and default/noop implementations:  
  `crates/vortex-events/src/event_functions.rs:33-158`  
- Protobuf-generated Fusion event structs (Invocation, AdapterInfo, AdapterInfoV2):  
  `crates/proto-rust/src/gen/v1.public.events.fusion.rs:1-158`  
- Node-specific telemetry and enums:  
  `crates/dbt-telemetry/src/impls/v1_public_events_fusion_node.rs:1-187`  
- Telemetry event span node serialization and JSON payload handling:  
  `crates/dbt-telemetry/src/schemas/span/node.rs:1-171`  
- Arrow serialization support for telemetry attributes:  
  `crates/dbt-telemetry/src/serialize/arrow.rs:1-179`  
- Vortex client batching and sending implementation:  
  `crates/vortex-client/src/client.rs:1-187`  
- Protobuf fusion event definitions (schema reference):  
  `crates/proto-rust/include/dbtlabs/proto/public/v1/events/fusion.proto:1-158`  

---

This concludes the detailed technical presentation of the dbt Fusion telemetry schemas, serialization formats, Protobuf events, and the Vortex client pipeline for event delivery.

---

# Page: Docs Server and Web UI

# Docs Server and Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-docs-server/Cargo.toml](crates/dbt-docs-server/Cargo.toml)
- [crates/dbt-docs-server/src/export/bootstrap.rs](crates/dbt-docs-server/src/export/bootstrap.rs)
- [crates/dbt-docs-server/src/export/bootstrap_tests.rs](crates/dbt-docs-server/src/export/bootstrap_tests.rs)
- [crates/dbt-docs-server/src/export/export_tests.rs](crates/dbt-docs-server/src/export/export_tests.rs)
- [crates/dbt-docs-server/src/lib.rs](crates/dbt-docs-server/src/lib.rs)
- [crates/dbt-docs-server/src/server.rs](crates/dbt-docs-server/src/server.rs)
- [crates/dbt-docs-server/web/dist/assets/bootstrap-D0eomn9D.js](crates/dbt-docs-server/web/dist/assets/bootstrap-D0eomn9D.js)

</details>



This section provides a high-level overview of the Docs Server and Web User Interface components of dbt. It covers the architecture and responsibilities of the Rust-based docs server (`dbt-docs-server`) that serves a static site generated from parquet artifacts, as well as the React/Vite single-page application (SPA) frontend included in the distribution. The server and frontend together provide the documentation visualization and exploration experience for dbt projects.

The design emphasizes a static site model where the heavy lifting of querying the dbt artifacts happens client-side, with the server serving static files for the site and its parquet data. This parent page links to child pages that cover backend server implementation and frontend architecture in detail.

---

## Overview

The docs feature is powered by the `dbt-docs-server` crate, implemented in Rust, and complemented by a React/Vite frontend located in the `web/` directory.

- The **docs server** serves a static site built from parquet artifact files produced by dbt's `--write-index` compilation. It can serve either a generated site directory or an embedded SPA bundle baked into the binary at compile time (for example, the committed build from `web/dist/`).
- The **SPA frontend** performs all data querying and filtering in the browser itself using DuckDB-WASM to read parquet files accessed over HTTP. There is no REST API or server-side querying — all intelligence is client-side.
- The server injects build-time bootstrap data (`window.__DBT_DOCS__`) with metadata about the export environment, including dbt version, telemetry consent, distribution type, and the data directory path.
- The server can be launched with `dbt docs serve` and runs asynchronously on Tokio, handling shutdown gracefully.

The architecture supports deployment workflows with Docker and integration in dbt CLI tools.

### Diagram: High-Level Docs Server and Web UI Architecture

```mermaid
graph LR
  subgraph Backend Server - crates/dbt-docs-server
    DS[Docs Server (Rust)]
    Bootstrap[SiteBootstrap (build-time bootstrap payload)]
    StaticFiles[Static assets & parquet files]
  end

  subgraph Frontend Web UI - web/
    SPA[dbt docs SPA (React / Vite)]
    ClientQuery[Queries parquet with DuckDB-WASM]
    BootstrapJS["window.__DBT_DOCS__ bootstrap"]
  end

  DS -->|Serves| StaticFiles
  DS -->|Injects bootstrap| Bootstrap
  Bootstrap --> SPA
  StaticFiles -->|Fetched by browser| ClientQuery
  SPA --> ClientQuery
```

Sources:  
- `crates/dbt-docs-server/src/lib.rs:1-18`  
- `crates/dbt-docs-server/src/server.rs:14-81`  
- `crates/dbt-docs-server/src/export/bootstrap.rs:1-130`  

---

## Docs Server Backend

The docs server, implemented in Rust (`dbt-docs-server` crate), primarily serves static assets comprising the SPA bundle, the parquet data files (information schema), and an embedded bootstrap payload with build metadata. It intentionally has no API; all querying and logic previously performed server-side are now executed client-side via DuckDB-WASM in the browser.

- The main entrypoint is the async function `run_with_args`, which takes server arguments and providers and initializes the application state, including locating the `info_schema` data directory.  
- The server runs on Tokio's async runtime and uses the Axum web framework to set up routes and static file serving fallback.  
- It supports serving a site generated dynamically into a directory (`site_dir`), which overrides the embedded SPA bundle.  
- Graceful shutdown is handled through OS signals, bounded by a grace period (default 25 seconds).  
- The server attempts to auto-open a browser window on startup unless disabled.  
- Key modules include state handling (`AppState`), providers abstraction, and assets serving.

### Diagram: Docs Server Runtime Flow

```mermaid
flowchart TD
  A[run_with_args(args, providers)] --> B[resolve_info_schema_dir(args)]
  B --> C[Create AppState (shared Arc)]
  C --> D[serve(args, state)]
  D --> E[Create Axum Router (empty routes, static fallback)]
  E --> F{args.site_dir?}
  F -->|Yes| G[Serve site_dir files with bootstrap injection]
  F -->|No| H[Serve embedded SPA assets and data]
  G & H --> I[Bind TcpListener to host:port]
  I --> J[Log startup, optionally open browser]
  J --> K[Serve request loop with graceful shutdown]
```

Sources:  
- `crates/dbt-docs-server/src/server.rs:19-81`  

---

## Web Frontend Architecture

The frontend is a React single-page application built with Vite, committed in `web/dist/` as a static asset bundle embedded optionally into the server binary.

- The SPA fetches parquet files (e.g., `dbt.models.parquet`) directly via HTTP and uses DuckDB-WASM to query them entirely in the browser. The SPA page does not require any further network requests beyond fetching static files.  
- The app initializes using bootstrap data in the global object `window.__DBT_DOCS__`, injected server-side into `index.html`. This bootstrap carries metadata such as the data directory path, dbt version, and telemetry consent flags.  
- This architecture allows for full-featured interactive docs with lineage graphs, search, and detailed node views without any backend API.  
- The build uses the Rust embed feature to optionally embed the frontend assets into the binary, facilitating distribution without external dependencies.  
- The SPA components and routing, search, and visualizations are explained in the child page [Web Frontend Architecture](#8.2).

### Diagram: From Site Generation to Browser Querying

```mermaid
sequenceDiagram
  participant Exporter as Export Site (Rust)
  participant Server as Docs Server (Rust)
  participant Browser as User Browser (SPA)

  Exporter->>Exporter: Generate parquet artifacts (info_schema)
  Exporter->>Exporter: Generate static site + inject bootstrap
  Exporter->>Server: Provide site_dir or embed SPA bundle
  Server->>Browser: Serve static files + index.html with <script> bootstrap
  Browser->>Browser: Init SPA (React/Vite)
  Browser->>Parquet: Fetch parquet files via HTTP
  Browser->>DuckDB-WASM: Query parquet data
  Browser->>Browser: Render docs (lineage, details, search)
```

Sources:  
- `crates/dbt-docs-server/src/lib.rs:1-37`  
- `crates/dbt-docs-server/src/export/bootstrap.rs:1-130`  
- `crates/dbt-docs-server/src/export/bootstrap_tests.rs` (for bootstrap injection details)  

---

## Interrelation of Components

The docs server and frontend are designed as complementary parts:

- The **Rust server** is minimal and static-serving only, focusing on delivering the SPA and parquet data files reliably. It relies on `Providers` traits for any backend integration, but never performs queries or analysis itself.  
- The **frontend SPA** runs entirely client-side, querying parquet artifacts with DuckDB-WASM, thereby decoupling the docs UI from backend complexity and enabling rich interactivity.  
- The **export process** (`export_site`) handles transforming internal parquet artifacts and generating the site directory, including injecting bootstrap data for runtime configuration on the browser.  
- If a generated site directory (`site_dir`) is provided, the docs server serves it with priority; otherwise, it falls back on the embedded SPA bundle.

This separation allows independent development and deployment of backend and frontend, with smooth integration via filesystem artifacts.

### Diagram: Mapping Logical Concepts to Code Entities

```mermaid
classDiagram
  class DocsServeArgs {
    +Option<PathBuf> site_dir
    +String host
    +u16 port
    +bool no_open
  }
  class AppState {
    +data_dir: PathBuf
    +providers: Providers
  }
  class Providers {
    <<trait>>
  }
  class SiteBootstrap {
    +fn script_tag() -> String
    +fn inject(html: &str) -> String
  }
  class Router {
    +Axum router for HTTP serving
  }

  DocsServeArgs --> AppState: Used in
  AppState --> Providers: Holds
  AppState --> Router: State passed to
  SiteBootstrap --> index.html: Injects bootstrap script
  Router --> StaticFiles: Serves SPA and parquet files
```

Sources:  
- `crates/dbt-docs-server/src/lib.rs:22-72`  
- `crates/dbt-docs-server/src/server.rs:14-81`  
- `crates/dbt-docs-server/src/export/bootstrap.rs:36-130`  

---

For deep dives into the detailed Rust server implementation, configuration, routes, and deployment, see [Docs Server Backend](#8.1).

For an in-depth look at the frontend web application structure, routing, search, lineage visualization, and build system, see [Web Frontend Architecture](#8.2).

---

# Summary

- The docs server is a static file server embedded within the dbt CLI toolchain, built in Rust using Axum.
- It serves a static React/Vite SPA bundle and parquet artifacts that the SPA loads and queries in-browser.
- Bootstrap metadata is injected at site export time to configure runtime behavior.
- There is no backend API; all queries happen client-side using DuckDB-WASM.
- The architecture cleanly separates server concerns from the SPA client logic.
- Child pages cover backend server and frontend architecture specifics.

---

# References to source code excerpts

- Docs server main and graceful shutdown: `crates/dbt-docs-server/src/server.rs:14-81`  
- Docs server args, providers, and exports: `crates/dbt-docs-server/src/lib.rs:22-73`  
- Bootstrap payload design and injection: `crates/dbt-docs-server/src/export/bootstrap.rs:1-130`  
- Bootstrap injection tests and payload shape: `crates/dbt-docs-server/src/export/bootstrap_tests.rs`  

---

---

# Page: Docs Server Backend

# 8.1 Docs Server Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dbt-core-pypi-banner.md](.github/dbt-core-pypi-banner.md)
- [.github/dbt-oss-pypi-banner.md](.github/dbt-oss-pypi-banner.md)
- [.github/workflows/auto-public-pr-copybara.yml](.github/workflows/auto-public-pr-copybara.yml)
- [.github/workflows/publish-homebrew.yml](.github/workflows/publish-homebrew.yml)
- [.github/workflows/release-v2.yml](.github/workflows/release-v2.yml)
- [crates/dbt-ci/src/homebrew/mod.rs](crates/dbt-ci/src/homebrew/mod.rs)
- [crates/dbt-ci/src/homebrew/publish.rs](crates/dbt-ci/src/homebrew/publish.rs)
- [crates/dbt-ci/src/homebrew/render.rs](crates/dbt-ci/src/homebrew/render.rs)
- [crates/dbt-docs-server/.dockerignore](crates/dbt-docs-server/.dockerignore)
- [crates/dbt-docs-server/Cargo.toml](crates/dbt-docs-server/Cargo.toml)
- [crates/dbt-docs-server/Dockerfile](crates/dbt-docs-server/Dockerfile)
- [crates/dbt-docs-server/README.md](crates/dbt-docs-server/README.md)
- [crates/dbt-docs-server/docker-compose.yml](crates/dbt-docs-server/docker-compose.yml)
- [crates/dbt-docs-server/src/export/bootstrap.rs](crates/dbt-docs-server/src/export/bootstrap.rs)
- [crates/dbt-docs-server/src/export/bootstrap_tests.rs](crates/dbt-docs-server/src/export/bootstrap_tests.rs)
- [crates/dbt-docs-server/src/export/export_tests.rs](crates/dbt-docs-server/src/export/export_tests.rs)
- [crates/dbt-docs-server/src/lib.rs](crates/dbt-docs-server/src/lib.rs)
- [crates/dbt-docs-server/src/server.rs](crates/dbt-docs-server/src/server.rs)
- [crates/dbt-docs-server/web/dist/assets/bootstrap-D0eomn9D.js](crates/dbt-docs-server/web/dist/assets/bootstrap-D0eomn9D.js)

</details>



This page details the **dbt-docs-server backend**, a Rust HTTP server that powers the new generation of dbt documentation (`dbt docs v2`). It covers the server’s core implementation, runtime behavior, key modules such as routing and bootstrap/export, and the Docker deployment strategy for self-hosting the docs server.

---

## Purpose and Scope

The docs server backend is responsible for:

- Serving **dbt docs v2** as a **static site** generated from parquet index artifacts written by the dbt engine (`--write-index` mode).
- Running an HTTP file server that hosts the generated documentation site **locally** or in a container without any API backend. All querying against the documentation data is done client-side with DuckDB-WASM.
- Handling bootstrap and export operations related to constructing and serving the docs site.
- Being deployable as a standalone Docker container for self-hosted use cases.
  
Unlike traditional server models, this backend **does not provide an API for querying catalog or lineage data**; instead, it serves static files and assets, with all analysis pushed into the browser.

---

## 1. Core Implementation Overview

The backend is implemented primarily in Rust in the crate `dbt-docs-server`. It exposes an async function `run_with_args` which runs the HTTP server using the **Axum** framework for routing.

### Key Routes and Behavior

- The server uses **Axum’s Router** with basically no dynamic routes. The site is entirely static and client-side rendered.
- It serves:
  - The **`index.html` SPA entrypoint** (baked into a static bundle embedded at compile-time or a generated site directory).
  - Static assets such as JavaScript, CSS, and parquet data files (the actual docs data).
- The server falls back to one of two sources:
  - The **generated site directory** (`site_dir`), if specified (which overrides all embedded assets).
  - Otherwise, it serves the **embedded bundle** shipped with the binary.
- The server is **single-process**, binding to a host and port specified by the user.
- It includes a **graceful shutdown** implementation triggered by OS signals (`SIGTERM`, `CTRL-C`), with a 25-second grace period for draining requests.
- Upon launch, it attempts to open the documentation URL in the system browser unless disabled.

### Data Flow at Startup

1. **Args parsing and providers construction** is performed outside the crate, which receives an Arc-wrapped `DocsServeArgs` and `Providers` trait objects.
2. The site’s **info schema directory** (where parquet files live) is resolved based on args; this is passed into the `AppState`.
3. An Axum app is constructed like so:
   - Base `Router::new()` with no dynamic routes.
   - Fallback handler attached for all non-API requests:
     - If `site_dir` is present, files are served from that directory (local generated site).
     - Otherwise, fall back to an embedded static asset handler.
4. App state is attached for shared state access.
5. The server binds to the TCP socket and begins listening.
6. Optionally attempts to auto-launch the system browser.
7. The server runs, shutting down cleanly upon receiving a termination signal.

---

## 2. Main Components: Files and Core Functions

### 2.1 `server.rs`: Entrypoint and HTTP Server

- `run_with_args(args: Arc<DocsServeArgs>, providers: Providers) -> io::Result<()>`  
  This async function initializes the server by:
  - Resolving the info schema parquet directory using `resolve_info_schema_dir(&args)`.
  - Instantiating a shared application state `AppState`.
  - Calling `serve(args, state)` to start the HTTP listener.

- `serve` and `serve_with_shutdown`: Internal functions configuring the Axum app and running the server with graceful shutdown semantics.

- **Route logic** is very minimal:  
  The app is a router with no explicit API routes. All requests fallback to one handler that serves the static site content.

- `shutdown_signal` captures SIGTERM/CTRL-C signals and triggers graceful shutdown with 25-second max drain.

- `try_open_browser` tries platform-specific commands (`open`, `xdg-open`, or `cmd /C start`) to auto-launch the documentation URL.

---

### 2.2 `lib.rs`: Core Structures and Initialization Utilities

- `DocsServeArgs` struct holds all server configuration like binding host/port, site directory, flags to control behavior such as automatic browser opening and telemetry.

- `resolve_info_schema_dir` encapsulates the logic to determine the versioned info schema directory holding parquet artifacts. This usually resolves to `<target_path>/info_schema/v<n>/`.

- `run` async convenience function simply wraps `run_with_args` for simpler testing/usage.

- The crate exposes the server entrypoint (`run_with_args`), the export bootstrap API (`export_site`), and the providers traits for external resource interaction.

---

### 2.3 Export and Bootstrap

The crate includes modules for:

- Exporting a static site from parquet index files to a publishable directory layout.
- Injecting bootstrap JavaScript into the static site’s `index.html` to initialize the SPA and link it to the parquet data.
- These are surfaced via the `export` module (`export_site`, `ExportOptions`, `ExportSummary`, etc.).

Although not described in detail here, export is a critical backend operation that generates the site files that the server later hosts.

---

## 3. Docker Deployment

### 3.1 Dockerfile

The official `crates/dbt-docs-server/Dockerfile` builds a self-contained container image designed for self-hosting the docs server.

Key features:

- **Build Stage:**  
  - Fetches the correct released dbt Core binary from GitHub Releases during Docker build using curl.
  - Resolves the latest version with a Linux-compatible binary or pins a specific version.
  - Downloads SHA256 checksums and verifies downloaded tarball integrity.
  - Installs the dbt binary (`dbt` or `dbt-sa-cli`) into the image.

- **Runtime Stage:**
  - Uses a minimal Debian Bookworm-slim base.
  - Installs required packages for the ADBC DuckDB driver, curl, and SSL certificates.
  - Adds an unprivileged `dbt` user for security.
  - Copies the dbt binary from the build stage.
  - Configures environment variables for host binding, ports, cache directories, and logging paths.
  - Creates required writable directories for driver cache, logs, and data.
  - Runs `dbt --version` as a smoke test to verify deployment.
  - Exposes port 8580.
  - Includes a health check on `/` to verify server availability.

### 3.2 docker-compose.yml

`crates/dbt-docs-server/docker-compose.yml` provides a production-ready compose file for running the server locally or in container orchestrators.

- Mounts host project’s target directory under `/data/target` as read-only to serve parquet artifacts.
- Mounts a Docker volume for caching the ADBC DuckDB driver downloads.
- Binds port 8580 by default.
- Provides environment variable defaults (`DBT_DOCS_HOST=0.0.0.0`, `DBT_DOCS_PORT=8580`, etc.) for flexible configuration.
- Configured for automatic restarts.

---

## 4. Data Flow Diagram: Docs Server Request Handling

```mermaid
flowchart TD
  subgraph Client
    B[Web Browser]
  end

  subgraph Server["dbt-docs-server Rust backend"]
    A1[Axum Router]
    A2[Static Files Handler]
    A3[AppState with Providers]
    A4[Graceful Shutdown]
  end

  subgraph Site["Generated Docs Site or Embedded Bundle"]
    S1[index.html SPA]
    S2[assets: JS, CSS]
    S3[parquet docs data]
  end

  B --> |HTTP GET /| A1
  B --> |HTTP GET /assets/*| A1
  B --> |HTTP GET /index/*.parquet| A1
  A1 --> A2
  A1 --> A3
  A2 --> |Serve from| Site
```

**Explanation:**

- The browser requests resources via HTTP GET.
- Axum router intercepts requests; no API handlers, all requests fallback to serving static site files.
- Static file handler either serves from the generated site directory or embedded assets.
- `AppState` provides shared context and provider traits if needed.
- The server supports graceful shutdown when signaled.

Sources: `crates/dbt-docs-server/src/server.rs:14-82`, `crates/dbt-docs-server/src/lib.rs:19-73`()

---

## 5. Code Entity to Natural Language Mapping

```mermaid
graph LR
  subgraph "Rust Server Core"
    RT[run_with_args()]
    SR[serve()]
    SS[shutdown_signal()]
    TO[try_open_browser()]
    APP[AppState]
    PROV[Providers Trait]
  end

  subgraph "Static Site Components"
    SITE_DIR[site_dir Option<PathBuf>]
    EMBED_BUNDLE[Embedded SPA bundle]
    PARQUET_DATA[Parquet files in info_schema dir]
  end

  subgraph "Docker Deployment"
    DOCKERFILE[Dockerfile - fetch/releases, setup env]
    DOCKER_COMPOSE[ docker-compose.yml for container orchestration ]
  end

  RT --> SR
  SR --> APP
  RT --> SS
  RT --> TO
  APP --> PROV
  SR --> SITE_DIR
  SR --> EMBED_BUNDLE
  SITE_DIR --> PARQUET_DATA
  DOCKERFILE --> RT
  DOCKER_COMPOSE --> DOCKERFILE
```

**Explanation:**

- `run_with_args` is the main entrypoint to start the server with config args and resource providers.
- Internally calls `serve`, which builds the Axum app routing and serves files either:
  - From a generated site directory (`site_dir`), which includes parquet docs.
  - Or the embedded SPA bundle baked into the binary.
- `AppState` holds shared info schema and provider traits needed by handlers.
- Dockerfile builds and deploys the binary with embedded behavior.
- `docker-compose.yml` manages containerized deployment utilizing the Dockerfile.

Sources: `crates/dbt-docs-server/src/server.rs:14-82`, `crates/dbt-docs-server/src/lib.rs:19-73`, `crates/dbt-docs-server/Dockerfile:1-164`, `crates/dbt-docs-server/docker-compose.yml:1-41`()

---

## 6. Summary of Important Classes/Types and Functions

| Symbol                 | Description                                                                                         | Location                                 |
|------------------------|-------------------------------------------------------------------------------------------------|------------------------------------------|
| `DocsServeArgs`        | Configuration for docs server: host, port, site directory, flags                                | `crates/dbt-docs-server/src/lib.rs:22-38` |
| `run_with_args`        | Async function to start the docs server with args and providers                                  | `crates/dbt-docs-server/src/server.rs:19-28` |
| `serve` / `serve_with_shutdown` | Core server loops that bind TCP listener, build Axum app, and serve with graceful shutdown   | `crates/dbt-docs-server/src/server.rs:30-82` |
| `shutdown_signal`       | Listens for termination signals; initiates shutdown with grace period                           | `crates/dbt-docs-server/src/server.rs:89-128` |
| `try_open_browser`      | OS-specific helper to open default browser to the docs URL                                      | `crates/dbt-docs-server/src/server.rs:130-153` |
| `AppState`             | Holds shared state including the docs data directory, providers traits, and telemetry flags    | `crates/dbt-docs-server/src/state.rs` (briefly referenced) |
| `Providers`            | Trait interface for backends exposing data needed by the server (external resource interfaces) | `crates/dbt-docs-server/src/providers.rs` (briefly referenced) |
| `resolve_info_schema_dir` | Logic to identify the correct parquet info schema directory to serve                            | `crates/dbt-docs-server/src/lib.rs:61-67` |

---

## 7. How to Use and Deploy

### Local CLI

- From a project with parquet artifacts (`dbt --write-index` executed), run:

```bash
dbt docs serve
```

- This launches the Rust docs server bound to default host `127.0.0.1` and port `8580` and auto-opens browser.

- Server will serve generated static docs directly from `target/index` alongside the parquet files.

### Docker Container

- Build or pull the official Docker image that embeds the dbt binary:

```bash
docker build -t dbt-docs-server crates/dbt-docs-server
```

- Run container pointing to your project’s target directory containing the parquet artifacts:

```bash
docker run --rm -p 8580:8580 \
  -v "$PWD/target:/data/target:ro" \
  -v dbt-adbc-cache:/var/cache/dbt \
  dbt-docs-server
```

- Access docs via `http://localhost:8580`

- Use `docker-compose.yml` for more convenience and configuration.

---

## References and Sources

- `crates/dbt-docs-server/src/server.rs:1-158` — Core server logic, routing, shutdown, browser launch  
- `crates/dbt-docs-server/src/lib.rs:19-73` — CLI args struct, initialization, info schema directory resolution  
- `crates/dbt-docs-server/Dockerfile:1-164` — Official container build and runtime image recipe  
- `crates/dbt-docs-server/docker-compose.yml:1-41` — Docker Compose for local deployment  
- `crates/dbt-docs-server/README.md` (summarized for usage and workflow context)

---

# Page: Web Frontend Architecture

# 8.2 Web Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-docs-server/web/dist/assets/index-DIf1mm1e.js](crates/dbt-docs-server/web/dist/assets/index-DIf1mm1e.js)
- [crates/dbt-docs-server/web/dist/assets/index-VfmGkBLZ.css](crates/dbt-docs-server/web/dist/assets/index-VfmGkBLZ.css)
- [crates/dbt-docs-server/web/dist/assets/index-vcpAYZvc.js](crates/dbt-docs-server/web/dist/assets/index-vcpAYZvc.js)
- [crates/dbt-docs-server/web/dist/index.html](crates/dbt-docs-server/web/dist/index.html)
- [crates/dbt-docs-server/web/package.json](crates/dbt-docs-server/web/package.json)
- [crates/dbt-docs-server/web/pnpm-lock.yaml](crates/dbt-docs-server/web/pnpm-lock.yaml)
- [crates/dbt-docs-server/web/src/App.tsx](crates/dbt-docs-server/web/src/App.tsx)
- [crates/dbt-docs-server/web/src/app.css](crates/dbt-docs-server/web/src/app.css)
- [crates/dbt-docs-server/web/src/components/ColumnLineageView.test.tsx](crates/dbt-docs-server/web/src/components/ColumnLineageView.test.tsx)
- [crates/dbt-docs-server/web/src/components/ColumnLineageView.tsx](crates/dbt-docs-server/web/src/components/ColumnLineageView.tsx)
- [crates/dbt-docs-server/web/src/components/GenericFilterView.tsx](crates/dbt-docs-server/web/src/components/GenericFilterView.tsx)
- [crates/dbt-docs-server/web/src/components/LineageV2/LineageView.tsx](crates/dbt-docs-server/web/src/components/LineageV2/LineageView.tsx)
- [crates/dbt-docs-server/web/src/components/LocatePane.stories.tsx](crates/dbt-docs-server/web/src/components/LocatePane.stories.tsx)
- [crates/dbt-docs-server/web/src/components/LocatePane.test.tsx](crates/dbt-docs-server/web/src/components/LocatePane.test.tsx)
- [crates/dbt-docs-server/web/src/components/LocatePane.tsx](crates/dbt-docs-server/web/src/components/LocatePane.tsx)
- [crates/dbt-docs-server/web/src/components/NodeDetail.tsx](crates/dbt-docs-server/web/src/components/NodeDetail.tsx)
- [crates/dbt-docs-server/web/src/components/ResourceFilterTable.tsx](crates/dbt-docs-server/web/src/components/ResourceFilterTable.tsx)
- [crates/dbt-docs-server/web/src/components/SourceCollectionPage.tsx](crates/dbt-docs-server/web/src/components/SourceCollectionPage.tsx)
- [crates/dbt-docs-server/web/src/components/ui/Badge.tsx](crates/dbt-docs-server/web/src/components/ui/Badge.tsx)
- [crates/dbt-docs-server/web/src/components/ui/Button.tsx](crates/dbt-docs-server/web/src/components/ui/Button.tsx)
- [crates/dbt-docs-server/web/src/components/ui/FloatingTabs.tsx](crates/dbt-docs-server/web/src/components/ui/FloatingTabs.tsx)
- [crates/dbt-docs-server/web/src/hooks/useTheme.ts](crates/dbt-docs-server/web/src/hooks/useTheme.ts)
- [crates/dbt-docs-server/web/src/lib/configView.ts](crates/dbt-docs-server/web/src/lib/configView.ts)
- [crates/dbt-docs-server/web/src/lib/resourceType.tsx](crates/dbt-docs-server/web/src/lib/resourceType.tsx)
- [crates/dbt-docs-server/web/src/lib/vortexEnv.ts](crates/dbt-docs-server/web/src/lib/vortexEnv.ts)
- [crates/dbt-docs-server/web/src/lib/vortexProducer.ts](crates/dbt-docs-server/web/src/lib/vortexProducer.ts)
- [crates/dbt-docs-server/web/src/lib/vortexSink.test.ts](crates/dbt-docs-server/web/src/lib/vortexSink.test.ts)
- [crates/dbt-docs-server/web/src/lib/vortexSink.ts](crates/dbt-docs-server/web/src/lib/vortexSink.ts)
- [crates/dbt-docs-server/web/src/pages/Search.stories.tsx](crates/dbt-docs-server/web/src/pages/Search.stories.tsx)
- [crates/dbt-docs-server/web/src/pages/Search.test.tsx](crates/dbt-docs-server/web/src/pages/Search.test.tsx)
- [crates/dbt-docs-server/web/src/pages/Search.tsx](crates/dbt-docs-server/web/src/pages/Search.tsx)
- [crates/dbt-docs-server/web/src/shared/components/AssetHeader.tsx](crates/dbt-docs-server/web/src/shared/components/AssetHeader.tsx)
- [crates/dbt-docs-server/web/src/shared/components/AssetRelationships.tsx](crates/dbt-docs-server/web/src/shared/components/AssetRelationships.tsx)
- [crates/dbt-docs-server/web/src/shared/components/AutoExposureChip.tsx](crates/dbt-docs-server/web/src/shared/components/AutoExposureChip.tsx)
- [crates/dbt-docs-server/web/src/shared/components/ConfigDisplay.tsx](crates/dbt-docs-server/web/src/shared/components/ConfigDisplay.tsx)
- [crates/dbt-docs-server/web/src/shared/components/DataPlatformChip.stories.tsx](crates/dbt-docs-server/web/src/shared/components/DataPlatformChip.stories.tsx)
- [crates/dbt-docs-server/web/src/shared/components/DataPlatformChip.tsx](crates/dbt-docs-server/web/src/shared/components/DataPlatformChip.tsx)
- [crates/dbt-docs-server/web/src/shared/components/DetailTabs.tsx](crates/dbt-docs-server/web/src/shared/components/DetailTabs.tsx)
- [crates/dbt-docs-server/web/src/shared/components/LatestStatusSection.stories.tsx](crates/dbt-docs-server/web/src/shared/components/LatestStatusSection.stories.tsx)
- [crates/dbt-docs-server/web/src/shared/components/LatestStatusSection.tsx](crates/dbt-docs-server/web/src/shared/components/LatestStatusSection.tsx)
- [crates/dbt-docs-server/web/src/shared/components/LineageEmptyState.tsx](crates/dbt-docs-server/web/src/shared/components/LineageEmptyState.tsx)
- [crates/dbt-docs-server/web/src/shared/components/NodeStatusIconBadge.tsx](crates/dbt-docs-server/web/src/shared/components/NodeStatusIconBadge.tsx)
- [crates/dbt-docs-server/web/src/shared/components/PaginatedTable.tsx](crates/dbt-docs-server/web/src/shared/components/PaginatedTable.tsx)
- [crates/dbt-docs-server/web/src/shared/components/ResourceChip.tsx](crates/dbt-docs-server/web/src/shared/components/ResourceChip.tsx)
- [crates/dbt-docs-server/web/src/shared/components/ResourcePanelHeader.stories.tsx](crates/dbt-docs-server/web/src/shared/components/ResourcePanelHeader.stories.tsx)
- [crates/dbt-docs-server/web/src/shared/components/Spinner.tsx](crates/dbt-docs-server/web/src/shared/components/Spinner.tsx)
- [crates/dbt-docs-server/web/src/shared/components/TestResultsSection.tsx](crates/dbt-docs-server/web/src/shared/components/TestResultsSection.tsx)
- [crates/dbt-docs-server/web/src/shared/components/TrustSignalDescription.tsx](crates/dbt-docs-server/web/src/shared/components/TrustSignalDescription.tsx)
- [crates/dbt-docs-server/web/src/shared/components/TrustSignalsBadge.tsx](crates/dbt-docs-server/web/src/shared/components/TrustSignalsBadge.tsx)
- [crates/dbt-docs-server/web/src/shared/components/UpstreamSourcesSection.tsx](crates/dbt-docs-server/web/src/shared/components/UpstreamSourcesSection.tsx)
- [crates/dbt-docs-server/web/src/shared/components/constants.tsx](crates/dbt-docs-server/web/src/shared/components/constants.tsx)
- [crates/dbt-docs-server/web/src/shared/components/search/RichSearchResultItem.tsx](crates/dbt-docs-server/web/src/shared/components/search/RichSearchResultItem.tsx)
- [crates/dbt-docs-server/web/src/shared/components/search/SearchResultItem.tsx](crates/dbt-docs-server/web/src/shared/components/search/SearchResultItem.tsx)
- [crates/dbt-docs-server/web/src/shared/data-sources/duckdb/details.ts](crates/dbt-docs-server/web/src/shared/data-sources/duckdb/details.ts)
- [crates/dbt-docs-server/web/src/shared/data-sources/duckdb/index.ts](crates/dbt-docs-server/web/src/shared/data-sources/duckdb/index.ts)
- [crates/dbt-docs-server/web/src/shared/data-sources/mappers/fromWire.test.ts](crates/dbt-docs-server/web/src/shared/data-sources/mappers/fromWire.test.ts)
- [crates/dbt-docs-server/web/src/shared/data-sources/mappers/fromWire.ts](crates/dbt-docs-server/web/src/shared/data-sources/mappers/fromWire.ts)
- [crates/dbt-docs-server/web/src/shared/index.ts](crates/dbt-docs-server/web/src/shared/index.ts)
- [crates/dbt-docs-server/web/src/shared/testing/createFakeDataSource.ts](crates/dbt-docs-server/web/src/shared/testing/createFakeDataSource.ts)
- [crates/dbt-docs-server/web/src/shared/testing/storyFixtures.ts](crates/dbt-docs-server/web/src/shared/testing/storyFixtures.ts)
- [crates/dbt-docs-server/web/src/shared/typings/domain/asset.ts](crates/dbt-docs-server/web/src/shared/typings/domain/asset.ts)
- [crates/dbt-docs-server/web/src/styles/sourdough-preset.cjs](crates/dbt-docs-server/web/src/styles/sourdough-preset.cjs)
- [crates/dbt-docs-server/web/src/styles/tokens.css](crates/dbt-docs-server/web/src/styles/tokens.css)
- [crates/dbt-docs-server/web/src/styles/tokens.js](crates/dbt-docs-server/web/src/styles/tokens.js)
- [crates/dbt-docs-server/web/tailwind.config.cjs](crates/dbt-docs-server/web/tailwind.config.cjs)

</details>



This page provides an in-depth technical overview of the dbt-docs-server web frontend implemented as a React single-page application (SPA). It covers crucial parts of the architecture such as the application shell, routing, search mechanisms, lineage views for data dependencies, node detail display, data sources abstraction, styling, and build tooling. The frontend is responsible for rendering the interactive docs site that visualizes the state and structure of a dbt project.

---

## Purpose and Scope

The web frontend is bundled within the dbt binary via the `dbt-docs-server`. It is a React+TypeScript SPA leveraging many modern libraries and tools including React Router v7 for routing, TanStack React Query for data fetching/caching, React Flow (`@xyflow/react`) for lineage graph visualization, and TailwindCSS + PostCSS for styling.

The frontend consumes project metadata such as nodes, lineage, sources, and facets primarily from two data sources:

- The REST API served by `dbt-docs-server` (fetching data from Parquet files or the live Rust backend).
- DuckDB WebAssembly source used for local in-browser querying, when active.

The SPA's architecture is optimized for:

- Large-scale graph rendering and detail exploration (models, sources, tests, macros, etc.).
- Fast search/filter across all resources in a project.
- Flexible routing and previews.
- Theme switching and responsive layout.

All data flows through shared React Query hooks that encapsulate remote calls and maintain a declarative cache synchronized with URL routes and UI state.

---

## 1. Application Shell

The top-level React component is `App` located in `web/src/App.tsx`. It initializes the core app shell by composing:

- Theme support via `useTheme` hook which toggles light/dark modes driving CSS class `.light` or `.dark` on `<html>`.
- Resizable pane width for the locate/navigation sidebar.
- Queries to load project info, capabilities, distribution metadata, asset counts, nodes graph, file lists, and search facets through custom hooks (`useProject`, `useCapabilities`, `useDistribution`, `useAllNodes`, `useFiles`, `useSearchFacets`, `useAssetCounts`).
- Identity and telemetry initialization on consent via `useIdentity` and telemetry helpers.
- State for search input, filters for resources, and currently previewed node ID.
- React Router `Routes` setup to handle path-based navigation.

The shell uses a CSS grid layout to compose:

- A fixed-height topbar for branding and global search.
- A split shell grid below with a left locate pane and main content (detail/search views).
- An optional preview drawer to show node previews.

The locate pane (`LocatePane` component) handles navigation modes (assets, files, filters) and filter UI. The main content routes render filtered lists (`ResourceFilter`), detailed views (`ResourceDetails`), lineage graphs (`FullLineagePageV2`), and search results (`Search`).

```mermaid
flowchart TB
  App["App (web/src/App.tsx)"]
  Theme["useTheme: light/dark mode"]
  Queries["Data Fetching Hooks:\nuseProject, useCapabilities,\nuseAllNodes, useFiles,..."]
  LocatePane["LocatePane (Sidebar)"]
  MainContent["Routes & Pages"]
  PreviewDrawer["PreviewDrawer (optional)"]

  App --> Theme
  App --> Queries
  App --> LocatePane
  App --> MainContent
  App --> PreviewDrawer
```

The app shell is styled using Sourdough tokens and TailwindCSS (with a vendored tokens file for color variables). The base styles and layout are defined in `web/src/app.css` and the Tailwind preset in `web/src/styles/sourdough-preset.cjs`. Styles address application grid layout, topbar, locate pane resizing handle, and preview drawer behavior.

Sources:  
- `crates/dbt-docs-server/web/src/App.tsx:1-165`  
- `crates/dbt-docs-server/web/src/app.css:1-272`  
- `crates/dbt-docs-server/web/src/styles/sourdough-preset.cjs:1-238`  

---

## 2. Routing and Navigation

Routing uses React Router Dom v7 via `<Routes>` and `<Route>` with path patterns defined in `web/src/routes.ts`. Key paths supported include:

- `/`: Overview project landing page.
- `/search`: Search page.
- `/lineage`: Full lineage graph view.
- `/source/:sourceName`: Source collection page.
- `/[resourceType]/:uniqueId`: Resource detail pages (models, tests, macros, etc.).
- `/*`: 404 NotFound page for unmatched routes.

The navigation model is driven by a derived "view" object (`View` type) parsed from the current URL pathname by `viewFromPath`. This view determines whether the app is rendering a listing, a detail page, or a lineage view, and feeds into state such as selectedId, filters, and previewId.

The locate pane supports synchronized filtering and single-selection preview or full navigation to detail. When users click on a resource, the app resolves the path and resource type (using `resolveAssetArgs`) and updates routing accordingly.

```mermaid
graph TD
  URL["Browser URL (window.location)"] --> viewFromPath["viewFromPath()"]
  viewFromPath --> AppState["App State (selectedId, filters)"]
  AppState --> Routes["<Routes> in App"]
  Routes --> Overview["Overview Page"]
  Routes --> Search["Search Page"]
  Routes --> Lineage["Lineage View"]
  Routes --> ResourceDetail["Resource Detail Page"]
  Routes --> NotFound["Not Found Page"]
```

Sources:  
- `crates/dbt-docs-server/web/src/App.tsx:1-165`  
- `crates/dbt-docs-server/web/src/routes.ts` (inferred)  

---

## 3. Search Functionality

Search is integrated tightly with the locate pane and the `Search` page component (`web/src/pages/Search.tsx`). The search index is loaded from project-wide facets (`useSearchFacets`) and nodes data to derive the set of searchable resources.

Search UI employs input debouncing, facets, filter toggles, and matches across resource names, tags, and unique IDs. Matched results are rendered using rich result items with typed link routing through the SPA.

Sources:  
- `crates/dbt-docs-server/web/src/pages/Search.tsx` (partial)  
- `crates/dbt-docs-server/web/src/App.tsx:120-150`  
- `crates/dbt-docs-server/web/src/components/LocatePane.tsx:130-170`  

---

## 4. Lineage Views

dbt docs v2 supports rich lineage visualization of both node-level and column-level dependencies.

### Node Lineage

The full lineage graph is implemented in the `FullLineagePageV2` component (`web/src/components/LineageV2/FullLineagePage.tsx`) using the `@xyflow/react` (fork of React Flow) library for graph rendering and interaction.

Nodes and edges are fetched from the shared domain data source and displayed with layout computed by Dagre layout algorithms (`dagreLayout.ts`). Nodes represent models, sources, tests, macros, exposures, etc., styled with icons and colors by resource type.

### Column Lineage

The shard column lineage graph appears in `ColumnLineageMini` under the Columns tab and is implemented in `ColumnLineageView.tsx`. It uses the shared hook `useColumnLineage` to lazily fetch and cache specific column-level lineage subgraphs on demand. The view is dialed down to the subset of edges touching the selected column on a resource node.

```mermaid
flowchart LR
  FullLineagePageV2["FullLineagePageV2 (Lineage View)"]
  ReactFlow["@xyflow/react (React Flow)"]
  Dagre["dagreLayout"]
  ProjectData["Project Nodes & Edges (useAllNodes/useLineage)"]

  FullLineagePageV2 --> ReactFlow
  FullLineagePageV2 --> Dagre
  ReactFlow --> ProjectData
  Dagre --> ProjectData

  ColumnLineageMini["ColumnLineageMini (Mini Column View)"]
  useColumnLineage["useColumnLineage() hook"]
  ColumnLineageGraph["ColumnLineageGraph Data"]

  ColumnLineageMini --> useColumnLineage
  useColumnLineage --> ColumnLineageGraph
```

Sources:  
- `crates/dbt-docs-server/web/src/components/LineageV2/FullLineagePage.tsx` (not shown fully, referenced in App.tsx line 7-9)  
- `crates/dbt-docs-server/web/src/components/ColumnLineageView.tsx:1-205`  
- `crates/dbt-docs-server/web/src/App.tsx:1-165`  

---

## 5. Node Detail View

The detailed display of a single node or resource is implemented in the component `NodeDetail` (`web/src/components/NodeDetail.tsx`).

This component:

- Dynamically renders the resource icon, header, materialization, and name.
- Generates tabs for overview, code, columns, config, metrics, and more, according to resource type.
- Displays code snippets (raw and compiled SQL).
- Shows metadata, descriptions, relationships, and column metadata using shared components (`AssetHeader`, `AssetMetadata`).
- Includes lineage badges (column and node lineage) and upgrade cards if feature-gated.
- Loads data lazily through hooks like `useAssetDetail`.

The component handles rendering complex types including models, seeds, snapshots, macros, semantic models, exposures, and saved queries.

```mermaid
graph TD
  ResourceDetailPage["ResourceDetails (Page Component)"]
  NodeDetailComp["NodeDetail (web/src/components/NodeDetail.tsx)"]
  AssetHeaderComp["AssetHeader"]
  AssetMetadataComp["AssetMetadata"]
  TabViews["Tabs: General, Code, Columns, Config, etc."]
  useAssetDetail["useAssetDetail() - data fetch"]

  ResourceDetailPage --> NodeDetailComp
  NodeDetailComp --> AssetHeaderComp
  NodeDetailComp --> AssetMetadataComp
  NodeDetailComp --> TabViews
  NodeDetailComp --> useAssetDetail
```

Sources:  
- `crates/dbt-docs-server/web/src/components/NodeDetail.tsx:1-229`  
- `crates/dbt-docs-server/web/src/App.tsx:40-153`  

---

## 6. Data Sources and Domain Mapping

The frontend abstracts data fetching through centralized domain-specific hooks which fetch and cache project metadata:

- `useProject`: Loads overall project info.
- `useAllNodes`: Loads the node graph summaries.
- `useAssetDetail`: Loads detailed view for one node or resource.
- `useAssetCounts`: Loads counts of assets per type.
- `useSearchFacets`: Loads search facets data.
- `useCapabilities`: Loads user or product capabilities.
- `useDistribution`: Loads distribution info about the environment.
- `useFiles`: Loads file entries for the file tree.

Mapping raw API or DuckDB query wire names to domain types is done in `web/src/shared/data-sources/mappers/fromWire.ts`. This ensures consistent interpretation of REST or DuckDB result shapes into typed, protocol-agnostic domain types used through the app.

```mermaid
flowchart TD
  RemoteData["REST API or DuckDB Query"]
  fromWire["fromWire mappers"]
  DomainTypes["Domain Types (Asset, Project, Facets, etc.)"]
  ReactQueryHooks["useProject, useAllNodes, useAssetDetail, ..."]
  ReactUI["React Components (App, NodeDetail, LocatePane, etc.)"]

  RemoteData --> fromWire
  fromWire --> DomainTypes
  DomainTypes --> ReactQueryHooks
  ReactQueryHooks --> ReactUI
```

Sources:  
- `crates/dbt-docs-server/web/src/shared/data-sources/mappers/fromWire.ts:1-231`  
- `crates/dbt-docs-server/web/src/App.tsx:90-154`  

---

## 7. Styling and Theming

The UI styling for dbt-docs-server is built on:

- TailwindCSS with an internal preset (`web/src/styles/sourdough-preset.cjs`) which vendors colors, fonts, shadows, and design tokens from the internal @dbt-labs/sourdough design system.
- CSS variables loaded from the vendored tokens.css, providing color/custom properties for brand colors, backgrounds, text, borders, and interactive states.
- A CSS grid layout for the app shell, topbar, locate pane, and preview drawer.
- Light and Dark theme support toggled by `.light` or `.dark` classes applied to the html root.
- React Flow's built-in styles for lineage graph.

All styles are imported and managed through PostCSS and Tailwind's build pipeline configured in the Vite tooling.

Sources:  
- `crates/dbt-docs-server/web/src/app.css:1-272`  
- `crates/dbt-docs-server/web/src/styles/sourdough-preset.cjs:1-238`  
- `crates/dbt-docs-server/web/src/styles/tokens.css` (imported in app.css)  

---

## 8. Build Tooling

The frontend uses:

- **Vite** as the build tool and development server providing fast refresh, ES module support, and bundling.
- **TypeScript** with strict typing and declaration builds.
- **pnpm** as the package manager to handle dependencies and lockfile (`pnpm-lock.yaml`).
- **React 19.x** with React Router v7, TanStack React Query and React Table for state and UI.
- **TailwindCSS** and PostCSS for styles with autoprefixer.
- **Vitest** for unit and integration testing.
- **Storybook** for component-driven UI development and documentation.

The `package.json` scripts orchestrate development (`dev`), production builds (`build`), linting, testing, and storybook usage. The output is a static bundle with hashed assets under `web/dist`, which the `dbt-docs-server` Rust backend embeds and serves.

Sources:  
- `crates/dbt-docs-server/web/package.json:1-101`  
- `crates/dbt-docs-server/web/pnpm-lock.yaml:1-176`  

---

## Summary Diagram: Natural Language to Code Entity Mapping

This diagram bridges user-facing concepts to the backend frontend code entities, helping developers relate UI features to implementation.

```mermaid
graph TD
  UserInput["User sees & interacts with:"]
  UserInput --> UIApp["App shell and routing (App.tsx)"]
  UIApp --> LocatePaneComp["LocatePane (sidebar navigation/filter)"]
  UIApp --> DetailPage["ResourceDetails (detail view)"]
  UIApp --> SearchPage["Search page"]
  UIApp --> LineageView["FullLineagePageV2 (lineage)"]
  UIApp --> PreviewDrawerComp["PreviewDrawer (peek preview)"]

  DataFlow["Data Flow:"]
  DataFlow --> ReactQueryHooks["Hooks: useProject, useAllNodes, useAssetDetail, ..."]
  ReactQueryHooks --> DataMapping["Mapping: fromWire.ts"]
  DataMapping --> BackendAPI["REST API or DuckDB Backend"]

  Styling["Styling & Themes:"]
  Styling --> TailwindConfig["Tailwind / Sourdough config"]
  Styling --> CSSVars["CSS Tokens (tokens.css)"]
  Styling --> ThemeSwitch["Theme toggle (useTheme hook)"]

  Build["Build & Tooling:"]
  Build --> Vite["Vite config / bundling"]
  Build --> TS["TypeScript"]
  Build --> PNPM["pnpm dependencies"]

  UserInput -.-> DataFlow
  UserInput -.-> Styling
  UIApp -.-> Build
```

---

# Detailed Component Data Flow Mermaid Diagram

```mermaid
flowchart TD
  subgraph Routing and Navigation
    URL["Browser URL Routes"]
    viewFromPath["viewFromPath() [lib/viewFromPath.ts]"]
    CurrentView["Current View State (list/detail/lineage)"]
  end

  subgraph Data Layer
    ProjectData["Project Data (useProject)"]
    NodesData["Nodes Graph (useAllNodes)"]
    AssetDetail["Asset Detail (useAssetDetail)"]
    FacetsData["Search Facets (useSearchFacets)"]
    AssetCounts["Asset Counts (useAssetCounts)"]
  end

  subgraph UI Components
    AppComp["App (web/src/App.tsx)"]
    LocatePaneComp["LocatePane (Sidebar)"]
    DetailPageComp["ResourceDetails (NodeDetail)"]
    FullLineageComp["FullLineagePageV2"]
    SearchPageComp["Search"]
  end

  URL --> viewFromPath
  viewFromPath --> CurrentView
  CurrentView --> AppComp
  AppComp --> LocatePaneComp
  AppComp --> DetailPageComp
  AppComp --> FullLineageComp
  AppComp --> SearchPageComp

  ProjectData --> AppComp
  NodesData --> AppComp
  AssetCounts --> AppComp
  FacetsData --> AppComp
  AssetDetail --> DetailPageComp

  LocatePaneComp --> AssetCounts
  LocatePaneComp --> FacetsData
  DetailPageComp --> AssetDetail

  FullLineageComp --> NodesData

  SearchPageComp --> FacetsData
```

---

# Conclusion

The dbt-docs-server web frontend is a comprehensive React SPA designed for fast, interactive exploration of dbt project metadata. Its modular architecture leverages modern react-query-powered data-fetching hooks, declarative routing, and a layered component structure to balance performance and maintainability. Styling uses Tailwind with a custom design token preset, supporting light/dark themes. The build uses Vite and pnpm for streamlined development and packaging.

All key views – browsing, searching, node detail, and lineage – are connected through a shared data model backed by domain abstractions mapping protocol data into typed React structures. This makes the frontend powerful, extensible, and consistent as the dbt project evolves.

---

## Sources

- `crates/dbt-docs-server/web/src/App.tsx:1-165`  
- `crates/dbt-docs-server/web/src/components/NodeDetail.tsx:1-229`  
- `crates/dbt-docs-server/web/src/components/LocatePane.tsx:1-172`  
- `crates/dbt-docs-server/web/src/components/ColumnLineageView.tsx:1-205`  
- `crates/dbt-docs-server/web/src/components/LineageV2/FullLineagePage.tsx` (referenced but not fully shown)  
- `crates/dbt-docs-server/web/src/pages/Search.tsx` (referenced)  
- `crates/dbt-docs-server/web/src/shared/data-sources/mappers/fromWire.ts:1-231`  
- `crates/dbt-docs-server/web/src/app.css:1-272`  
- `crates/dbt-docs-server/web/src/styles/sourdough-preset.cjs:1-238`  
- `crates/dbt-docs-server/web/package.json:1-101`  
- `crates/dbt-docs-server/web/pnpm-lock.yaml:1-176`

---

# Page: Supporting Libraries and Testing

# Supporting Libraries and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-common/src/tracing/config.rs](crates/dbt-common/src/tracing/config.rs)
- [crates/dbt-common/src/tracing/mod.rs](crates/dbt-common/src/tracing/mod.rs)
- [crates/dbt-common/src/tracing/tracing_feature_handles.rs](crates/dbt-common/src/tracing/tracing_feature_handles.rs)
- [crates/dbt-python-core/src/lib.rs](crates/dbt-python-core/src/lib.rs)
- [crates/dbt-sa-cli/src/main.rs](crates/dbt-sa-cli/src/main.rs)
- [crates/dbt-test-utils/src/mod.rs](crates/dbt-test-utils/src/mod.rs)
- [crates/dbt-test-utils/src/task/assertions.rs](crates/dbt-test-utils/src/task/assertions.rs)
- [crates/dbt-test-utils/src/task/file_golden.rs](crates/dbt-test-utils/src/task/file_golden.rs)
- [crates/dbt-test-utils/src/task/goldie.rs](crates/dbt-test-utils/src/task/goldie.rs)
- [crates/dbt-test-utils/src/task/mod.rs](crates/dbt-test-utils/src/task/mod.rs)
- [crates/dbt-test-utils/src/task/task_seq.rs](crates/dbt-test-utils/src/task/task_seq.rs)
- [crates/dbt-test-utils/src/task/tasks.rs](crates/dbt-test-utils/src/task/tasks.rs)
- [crates/dbt-test-utils/src/task/telemetry.rs](crates/dbt-test-utils/src/task/telemetry.rs)
- [crates/dbt-test-utils/src/task/utils.rs](crates/dbt-test-utils/src/task/utils.rs)
- [crates/dbt-test-utils/src/test_env_guard.rs](crates/dbt-test-utils/src/test_env_guard.rs)
- [crates/dbt-test-utils/tests/dbt_test_utils_tests.rs](crates/dbt-test-utils/tests/dbt_test_utils_tests.rs)

</details>



This section describes the cross-cutting utility crates and the test infrastructure within the dbt Fusion (dbt-core v2, Rust rewrite) codebase. These supporting libraries provide commonly used helper functions, testing abstractions, and environment management facilities that are leveraged by other core components across the system. The testing infrastructure ensures consistent, reproducible, and isolated testing of dbt commands and features with golden file comparison, telemetry snapshot validation, and environment isolation.

The overall supporting libraries and testing functionality can be categorized into:

- SQL frontends, lexers, and dialect handling
- Runtime utilities including CSV reading, async pools, and platform authentication
- Comprehensive testing infrastructure with task sequencing, golden file snapshotting, environment guards, and telemetry assertions

This page offers a high-level overview and links to child pages which delve into each major topic in detail.

---

## 9.1 SQL Frontend, Lexers and Dialects

The SQL frontend utilities support parsing, tokenizing, and handling dialect-specific SQL peculiarities for supported warehouses. This includes:

- Dialect and identifier definitions for different SQL dialects
- Statement splitting logic to break scripts into executable chunks
- ANTLR-generated lexers built per warehouse dialect to enable syntactic validation and parsing
- Management of SQL keyword sets relevant to each dialect

These utilities allow dbt to flexibly parse SQL code with rich dialect-awareness needed for compilation, analysis, and error reporting.

For technical deep dive and API details, see the child page: [SQL Frontend, Lexers and Dialects](#9.1).

---

## 9.2 Runtime, CSV and Misc Utilities

This category bundles dbt runtime support components and assorted utility crates used broadly:

- Async runtimes with thread pools and macros for orchestrated async execution (dbt-runtime)
- CSV reading helpers to parse input files effectively (dbt-csv)
- The Python core glue layer shared across Python-based dbt distributions, exposing CLI surfaces, tracing initialization, and feature stacks (dbt-python-core)
- Platform-specific authentication mechanisms and login utilities, facilitating secure adapter interactions

These crates provide foundational supporting capabilities critical for orchestrating runtime behavior and data ingestion in dbt.

For more information on the implementation and usage, see: [Runtime, CSV and Misc Utilities](#9.2).

---

## 9.3 Testing Infrastructure and Goldie

The testing framework in dbt employs a modular task-driven design enabling complex test workflows:

- **Task Sequencing**: A `TaskSeq` struct manages ordered execution of tasks, allowing composition of custom test steps such as file writes, shell commands, or assertion checks. Tasks implement an async `Task` trait with a run method.
- **Golden File Validation (Goldie)**: Support for snapshot testing by capturing outputs (stdout, stderr, telemetry files) and comparing against stored "golden" files. This includes normalization steps to remove non-deterministic artifacts (e.g., timestamps, paths) and produce readable diff patches on mismatch.
- **Environment Guards**: `TestEnvGuard` isolates the test process environment to prevent leakage of external environment variables, allowing clean test runs and avoiding side-effects.
- **Telemetry Assertions**: Specialized tasks validate telemetry snapshots for both JSONL and Parquet formats against golden snapshots for stability and regressions.
- **CLI Command Execution Helpers**: Utility functions prepare command argument vectors with standard flags like `--log-path` and `--target-path`, ensuring consistent invocation context across tests.
- **Output Redirection Utilities**: Test helpers like `redirect_buffer_to_stdin` allow injecting data into stdin when testing interactive commands.

This robust testing infrastructure fosters maintainable, reproducible, and expressive testing of dbt commands and integrations.

For comprehensive insights into the test architecture, APIs, and workflows, see: [Testing Infrastructure and Goldie](#9.3).

---

## How These Subsystems Relate

The supporting libraries and testing infrastructure form the scaffolding underlying core system features and development lifecycles:

- SQL frontend and dialect utilities provide enriched parsing and compilation capabilities that testing tasks execute and validate.
- Runtime utilities underlie the async and CSV data handling exhibited during command executions tested by the framework.
- The testing infrastructure exercises the full command surface using task sequences, enforces output correctness via golden file comparisons, and ensures environment consistency with guards.

Together, they ensure that dbt's evolution maintains correctness, dialect fidelity, and runtime stability under rigorous automated testing.

---

## Diagram: Supporting Libraries and Testing - Natural Language to Code Entities

```mermaid
graph TB
    NLSQL["SQL Dialects and Lexers"]
    NLRuntime["Runtime & Utilities"]
    NLTesting["Testing Infrastructure"]

    CEFrontend["crates/dbt-frontend-common\n- dialects.rs\n- lexer ANTLR generated code"]
    CERuntime["crates/dbt-runtime\ncrates/dbt-csv\ncrates/dbt-python-core\n- FeatureStack\n- Async Pools\n- Python glue"]
    CETesting["crates/dbt-test-utils\n- task_seq.rs\n- goldie.rs\n- test_env_guard.rs\n- tasks.rs"]

    NLSQL --> CEFrontend
    NLRuntime --> CERuntime
    NLTesting --> CETesting
```

---

## Diagram: Testing Infrastructure - Task Sequence and Golden File Validation

```mermaid
classDiagram
    class TaskSeq {
        -name: String
        -tasks: Vec<Box<Task>>
        +new(full_test_name: String) TaskSeq
        +task(task: Box<Task>) TaskSeq
        +task_fn(func: Fn) TaskSeq
        +sh(cmd_vec: &[String]) TaskSeq
        +execute_in(project_env: &ProjectEnv) async TestResult
        +execute_in_with_stdin(project_env: &ProjectEnv, buffer: &str) async TestResult
    }

    class Task {
        <<async trait>>
        +run(project_env: &ProjectEnv, test_env: &TestEnv, task_index: usize) async TestResult
        +is_counted() bool
    }

    class ExecuteAndCompare {
        +run(...) async TestResult
    }

    class ExecuteAndCompareTelemetry {
        +run(...) async TestResult
        +with_deterministic_sort() Self
    }

    class TestEnvGuard {
        -saved_env: HashMap<String, String>
        +new_with_allowed_prefixes(...)
        +drop()
    }

    TaskSeq --> Task : "Composes multiple"
    ExecuteAndCompare ..|> Task
    ExecuteAndCompareTelemetry ..|> Task
```

---

## References

- `crates/dbt-test-utils/src/task/utils.rs` (copy_dir_non_ignored, redirect_buffer_to_stdin functions, regex normalizers)  
- `crates/dbt-test-utils/src/task/goldie.rs` (golden file normalization, patch diffing, golden file environment)  
- `crates/dbt-test-utils/src/task/task_seq.rs` (TaskSeq struct, Task trait, task orchestration)  
- `crates/dbt-test-utils/src/task/tasks.rs` (ExecuteOnly, ExecuteAndCompareTelemetry tasks)  
- `crates/dbt-test-utils/src/test_env_guard.rs` (TestEnvGuard environment isolation)  
- `crates/dbt-python-core/src/lib.rs` (CLI parsing, tracing and feature stack initialization)  
- `crates/dbt-common/src/tracing/config.rs` (Tracing configuration builder and options)  
- `crates/dbt-sa-cli/src/main.rs` (CLI startup initializing tracing and feature stack)  

Sources:  
`crates/dbt-test-utils/src/task/utils.rs:1-170`  
`crates/dbt-test-utils/src/task/goldie.rs:1-213`  
`crates/dbt-test-utils/src/task/task_seq.rs:1-190`  
`crates/dbt-test-utils/src/task/tasks.rs:1-201`  
`crates/dbt-test-utils/src/test_env_guard.rs:1-143`  
`crates/dbt-python-core/src/lib.rs:1-165`  
`crates/dbt-common/src/tracing/config.rs:1-160`  
`crates/dbt-sa-cli/src/main.rs:1-56`

---

# Page: SQL Frontend, Lexers and Dialects

# 9.1 SQL Frontend, Lexers and Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/stmt_splitter.rs](crates/dbt-adapter/src/stmt_splitter.rs)
- [crates/dbt-frontend-common/Cargo.toml](crates/dbt-frontend-common/Cargo.toml)
- [crates/dbt-frontend-common/src/dialect.rs](crates/dbt-frontend-common/src/dialect.rs)
- [crates/dbt-frontend-common/src/error/mod.rs](crates/dbt-frontend-common/src/error/mod.rs)
- [crates/dbt-frontend-common/src/error/name_candidate.rs](crates/dbt-frontend-common/src/error/name_candidate.rs)
- [crates/dbt-frontend-common/src/ident.rs](crates/dbt-frontend-common/src/ident.rs)
- [crates/dbt-frontend-common/src/span.rs](crates/dbt-frontend-common/src/span.rs)
- [crates/dbt-ident/Cargo.toml](crates/dbt-ident/Cargo.toml)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/columns.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/adapters/columns.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/snapshots/helpers.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/materializations/snapshots/helpers.sql)
- [crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/relations/table/create.sql](crates/dbt-loader/src/dbt_macro_assets/dbt-adapters/macros/relations/table/create.sql)
- [crates/dbt-loader/tests/macros/contract_wrappers.rs](crates/dbt-loader/tests/macros/contract_wrappers.rs)
- [crates/dbt-sql-keywords/src/generated/snowflake.rs](crates/dbt-sql-keywords/src/generated/snowflake.rs)
- [crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/BigqueryLexer.interp](crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/BigqueryLexer.interp)
- [crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/BigqueryLexer.tokens](crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/BigqueryLexer.tokens)
- [crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/bigquerylexer.rs](crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/bigquerylexer.rs)
- [crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/DatabricksLexer.interp](crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/DatabricksLexer.interp)
- [crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/DatabricksLexer.tokens](crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/DatabricksLexer.tokens)
- [crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/databrickslexer.rs](crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/databrickslexer.rs)
- [crates/dbt-sql/dbt-lexer-databricks/src/lib.rs](crates/dbt-sql/dbt-lexer-databricks/src/lib.rs)
- [crates/dbt-sql/dbt-lexer-duckdb/src/generated/duckdb/duckdblexer.rs](crates/dbt-sql/dbt-lexer-duckdb/src/generated/duckdb/duckdblexer.rs)
- [crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/RedshiftLexer.interp](crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/RedshiftLexer.interp)
- [crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/RedshiftLexer.tokens](crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/RedshiftLexer.tokens)
- [crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/redshiftlexer.rs](crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/redshiftlexer.rs)
- [crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/SnowflakeLexer.interp](crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/SnowflakeLexer.interp)
- [crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/SnowflakeLexer.tokens](crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/SnowflakeLexer.tokens)
- [crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/snowflakelexer.rs](crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/snowflakelexer.rs)
- [crates/dbt-sql/dbt-lexer-trino/src/generated/trino/TrinoLexer.interp](crates/dbt-sql/dbt-lexer-trino/src/generated/trino/TrinoLexer.interp)
- [crates/dbt-sql/dbt-lexer-trino/src/generated/trino/trinolexer.rs](crates/dbt-sql/dbt-lexer-trino/src/generated/trino/trinolexer.rs)
- [crates/dbt-sql/dbt-sql-utils/Cargo.toml](crates/dbt-sql/dbt-sql-utils/Cargo.toml)
- [crates/dbt-sql/dbt-sql-utils/src/input_streams.rs](crates/dbt-sql/dbt-sql-utils/src/input_streams.rs)
- [crates/dbt-sql/dbt-sql-utils/src/lib.rs](crates/dbt-sql/dbt-sql-utils/src/lib.rs)
- [crates/dbt-sql/dbt-sql-utils/src/splitter/mod.rs](crates/dbt-sql/dbt-sql-utils/src/splitter/mod.rs)
- [crates/dbt-sql/dbt-sql-utils/src/splitter/tests.rs](crates/dbt-sql/dbt-sql-utils/src/splitter/tests.rs)
- [crates/dbt-sql/dbt-sql-utils/src/tokens.rs](crates/dbt-sql/dbt-sql-utils/src/tokens.rs)

</details>



This section delves into the core components of dbt’s SQL frontend pipeline, focusing specifically on SQL dialect representations, identifier handling, statement splitting, and the lexer architecture. The key source for dialect definitions, statement splitting logic, and generated ANTLR lexers per warehouse are explained to provide comprehensive understanding of the implementation, data flow, and important classes/functions.

---

## Purpose and Scope

The dbt-frontend-common crate and related crates implement SQL dialect abstractions, identifier parsing and formatting, SQL statement splitting, and lexer generation for various warehouses. This component is vital for semantic analysis, SQL parsing, and preparing SQL for compilation or execution in databases.

This page focuses on:

- **`Dialect` enum and its operations** for representing dialects and dialect-specific identifier quoting/escaping.
- **Identifier types and handling**: FullyQualifiedName, `Qualified`, and `Identifier`.
- **SQL statement splitting**, including the trait `StmtSplitter` and its implementation.
- **Generated ANTLR lexers** per SQL dialect/warehouse with examples from Snowflake, BigQuery, Redshift, Databricks, etc.
- **SQL keyword management** derived from the lexer token symbol sets.

---

## 1. Dialects: `Dialect` Enum and Implementation

The `Dialect` enum defines the supported SQL dialects in the frontend. It provides an API for dialect-specific operations such as quoting/escaping identifiers, default column naming, and file extensions.

### Definition and Variants

The enum is declared with numerous variants representing warehouses and dialects supported by dbt, including:

- Trino (default),
- Snowflake,
- Postgresql,
- Bigquery,
- DataFusion,
- SparkSql,
- Redshift,
- Databricks,
- Duckdb, and others (Sdf, SparkLp).

```rust
#[repr(u8)]
#[derive(Copy, Clone, Default, Debug, Serialize, Deserialize, Eq, PartialEq, Ord, PartialOrd, Hash, enum_map::Enum, strum_macros::EnumIter)]
pub enum Dialect {
    Sdf,
    #[default]
    Trino,
    Snowflake,
    Postgresql,
    Bigquery,
    DataFusion,
    SparkSql,
    SparkLp,
    Redshift,
    Databricks,
    Duckdb,
}
```

- The `Default` is `Trino`.
- Dialect can be parsed from strings (case insensitive), with some aliases (`"presto"` → `Trino`, `"salesforce"` → `Postgresql`).
- Invalid dialect strings produce an internal error.

### Key Methods and Behavior

- `quote_char()`: Returns the character used to quote identifiers per dialect, e.g. `"` for Trino/Snowflake, `` ` `` for BigQuery/Databricks.
- `escape_char()`: Character used to escape quotes inside quoted identifiers.
- `escape_identifier(name: &str) -> String`: Escapes a given identifier properly for the dialect.
- `draft_suffix()`: Returns a suffix string used in naming draft objects, varies by dialect.
- `get_default_col()`: Returns the default column name per dialect.
- `extension()`: Default file extension when storing SQL for this dialect (mostly `sql`, `json` for SparkLp).

These abstractions support consistent and safe rendering of SQL across dialects.

### Dialect Matching to Warehouses

The dialect enum is used to map adapter types (warehouses) to dialects, for example:

| AdapterType    | Dialect        |
| -------------- | -------------- |
| Postgres       | Postgresql     |
| Snowflake      | Snowflake      |
| Bigquery       | Bigquery       |
| Databricks/Spark | Databricks   |
| Redshift       | Redshift       |
| DuckDB/LakeCompute | Duckdb      |
| ClickHouse     | Databricks (fallback) |
| Trino          | Trino          |

This mapping is used when splitting statements or applying dialect-specific rules in the frontend.

---

## 2. Identifier Representation and Parsing

Identifiers and fully qualified names are critical abstractions in the frontend semantic layer.

- **`Ident`/`Identifier`**: Represent an individual identifier, case-insensitive by default except those in some dialects (e.g. Snowflake).
- **`QualifiedName` / `Qualified<'a>`**: Represents partially or fully qualified database objects, wrapping variants for bare table, partial schema+table, or full catalog+schema+table names.

The `Qualified` enum supports display, debug, ordering, cloning, and case-insensitive equality. Parsing from strings uses dialect-aware logic to recognize quoted parts and separate catalog/schema/table.

### Methods Include

- Constructors: `bare()`, `partial()`, `full()`.
- Getters: `catalog()`, `schema()`, `table()`.
- `resolve(default_catalog, default_schema)`: Resolves a possibly partially qualified name into a fully qualified one using provided defaults.
- `to_owned()`: Convert to an owned `'static` identifier for storage.

The identifiers incorporate dialect rules such as case sensitivity and quoting rules to enable semantic interpretation and resolution.

---

## 3. SQL Statement Splitting: Trait and Implementation

SQL statement splitting is essential to handle multi-statement SQL scripts and delimiters properly in a dialect-aware way.

### `StmtSplitter` Trait

Located in `crates/dbt-adapter/src/stmt_splitter.rs`, this trait defines:

```rust
pub trait StmtSplitter: Send + Sync + Debug {
    fn split<'i>(&self, sql: &'i str, adapter_type: AdapterType) -> Vec<&'i str>;
    fn is_empty(&self, sql: &str, adapter_type: AdapterType) -> bool;
    fn strip_trailing_statement_terminator<'i>(&self, sql: &'i str, adapter_type: AdapterType) -> &'i str;
}
```

- `split`: Splits a SQL script into semicolon-delimited statements while respecting dialect syntax.
- `is_empty`: Determines if a SQL snippet is empty or consists solely of comments.
- `strip_trailing_statement_terminator`: Removes the final statement terminator if there's exactly one statement.

### `DefaultStmtSplitter` Implementation

- Maps `AdapterType` to the `Dialect` enum internally.
- Uses `sql_split_statements` utility from `dbt_sql_utils` with the appropriate dialect.
- `is_empty` uses dialect-specific logic to identify comment-only or blank SQL.
- Falling back to the Trino dialect lexer when unsupported adapters exist.

### Behavior Notes

- The splitter removes whitespace and delimiters around each statement.
- Empty statements (`;;;`) are preserved as empty strings in results.
- Comments are preserved and handled properly (block and line comments).
- Embedded comments inside statements do not cause splitting.

---

## 4. SQL Statement Splitting Data Flow and Usage

The main entrypoint function for splitting is typically `StmtSplitter::split`.

The high-level data flow diagram for statement splitting follows:

```mermaid
flowchart TD
    A["Input SQL String"] --> B["DefaultStmtSplitter::split"]
    B --> C{Map AdapterType to Dialect}
    C --> |Postgres| D[Dialect::Postgresql]
    C --> |Snowflake| E[Dialect::Snowflake]
    C --> |Bigquery| F[Dialect::Bigquery]
    C --> |Databricks/Spark| G[Dialect::Databricks]
    C --> |Redshift| H[Dialect::Redshift]
    C --> |Fallback| I[Dialect::Trino]
    D --> J["sql_split_statements(sql, dialect)"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K["Vec<&str>: List of SQL statements"]
```

This design cleanly separates splitting logic from dialect mapping, allowing extension and customization.

---

## 5. Generated ANTLR Lexers Per Warehouse

The parsing and tokenizing of SQL for different warehouses use **ANTLR-generated lexers** written in Rust, built from `.g4` grammar files maintained in crates like:

- `crates/dbt-sql/dbt-parser-snowflake/src/Snowflake.g4`
- `crates/dbt-sql/dbt-parser-bigquery/src/Bigquery.g4`
- `crates/dbt-sql/dbt-parser-redshift/src/Redshift.g4`
- `crates/dbt-sql/dbt-parser-databricks/src/Databricks.g4`
- `crates/dbt-sql/dbt-parser-trino/src/Trino.g4`

Each dialect or adapter has a corresponding lexer crate, for example:

| Dialect    | Lexer Crate                    | Lexer Source                  | Lexer Tokens File                |
|------------|--------------------------------|------------------------------|---------------------------------|
| Snowflake  | `dbt-lexer-snowflake`           | `snowflake/snowflakelexer.rs`| `snowflake/SnowflakeLexer.tokens`|
| Bigquery   | `dbt-lexer-bigquery`            | `bigquery/bigquerylexer.rs`  | `bigquery/BigqueryLexer.tokens`  |
| Redshift   | `dbt-lexer-redshift`            | `redshift/redshiftlexer.rs`  | `redshift/RedshiftLexer.tokens`  |
| Databricks | `dbt-lexer-databricks`          | `databricks/databrickslexer.rs` | `databricks/DatabricksLexer.tokens`|

### Lexer Role

- The lexers tokenize input SQL into tokens including keywords, literals, identifiers, operators, and delimiters.
- They are dialect aware to handle custom keywords and token rules peculiar to each warehouse.
- SQL statement splitting utilities use these lexers to accurately find statement delimiters respecting string literals and comments.

### Example: Snowflake Lexer

- The Snowflake lexer defines many Snowflake-specific keywords as token constants (e.g. `ABORT = 12`, `ALTER = 19`, `SELECT = 352`).
- It handles string escapes, quoted identifiers, and special Snowflake syntax.
- The lexer files are generated automatically from ANTLR `.g4` grammar files.

---

## 6. SQL Keywords and Token Symbols

Each lexer crate includes a `.tokens` file listing all tokens and their numeric IDs, typically with constants in Rust representing them.

The keywords cover standard SQL reserved words and dialect-specific extensions, for example:

- Common: `SELECT`, `FROM`, `WHERE`, `JOIN`, `INSERT`, `UPDATE`
- Snowflake: `SNAPSHOT`, `MATERIALIZED`, `STREAM`, `TABLESAMPLE`
- BigQuery: `STRUCT`, `ARRAY`, `SAFE_CAST`, `PROTO`
- Redshift: `DISTKEY`, `SORTKEY`, `ENCODE`, `UNLOAD`
- Databricks: `BUCKET`, `DFS`, `MAP_FROM_ENTRIES`

This keyword list is critical during tokenization and parsing for semantic recognition and error handling.

---

## 7. SQL Finding Statement Delimiters Flow

The SQL splitting logic uses ANTLR lexers under the hood to find semicolons delimiting statements. The `sql_find_statement_spans` function in `crates/dbt-sql/dbt-sql-utils/src/splitter/mod.rs` internally dispatches to the correct lexer:

```rust
match dialect {
    Dialect::Bigquery => dialect_dispatch!(dbt_lexer_bigquery, bigquerylexer),
    Dialect::Redshift => dialect_dispatch!(dbt_lexer_redshift, redshiftlexer),
    Dialect::Snowflake => dialect_dispatch!(dbt_lexer_snowflake, snowflakelexer),
    Dialect::Databricks => dialect_dispatch!(dbt_lexer_databricks, databrickslexer),
    _ => dialect_dispatch!(dbt_lexer_trino, trinolexer),
};
```

It walks the tokens to:

- Detect semicolons on the default channel.
- Detect malformed SQL with unpaired tokens (e.g. unclosed quotes).
- Return spans for statement boundaries.

---

## 8. Technical Diagram: SQL Frontend Components Connecting Natural Language Concepts to Code Entities

```mermaid
graph TD
  NL_SQL["Natural Language: SQL Query Script"] -->|Pass as &str| Splitter["Rust Trait: StmtSplitter"]
  Splitter -->|DefaultStmtSplitter| DialectMap
  DialectMap["Map AdapterType → Dialect (Enum)"]
  DialectMap --> LexerDispatcher
  LexerDispatcher["Select Lexer by Dialect"]
  
  subgraph Lexers
      SnowflakeLexer["Snowflake Lexer (ANTLR)"]
      BigQueryLexer["BigQuery Lexer (ANTLR)"]
      RedshiftLexer["Redshift Lexer (ANTLR)"]
      DatabricksLexer["Databricks Lexer (ANTLR)"]
      TrinoLexer["Trino Lexer (Default)"]
  end

  LexerDispatcher -->|Matches dialect| SnowflakeLexer
  LexerDispatcher --> BigQueryLexer
  LexerDispatcher --> RedshiftLexer
  LexerDispatcher --> DatabricksLexer
  LexerDispatcher --> TrinoLexer

  Lexers --> TokenStream["Vec<Token> with SQL Keywords & Symbols"]
  TokenStream --> StatementSpanFinder["Find Statement Semicolons Spans"]
  StatementSpanFinder --> ListOfStatements["Vec<&str> SQL Statements"]

  DialectMap -.-> IdentifierFormatter["Dialect.escape_identifier()"]
  IdentifierFormatter -.-> QualifiedName["QualifiedName parsing and formatting"]

  %% Legend
  classDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class Splitter,DialectMap,LexerDispatcher,Lexers,TokenStream,StatementSpanFinder,ListOfStatements,IdentifierFormatter,QualifiedName code;
```

This diagram bridges the natural language concept of receiving an SQL script to the internal code entities performing splitting, lexing, and identifier processing.

---

## 9. Summary

The SQL frontend in dbt is architected around clear abstractions of dialects, identifiers, and SQL statement splitting. The system leverages robust ANTLR-generated lexers tailored per warehouse dialect to tokenize statements accurately, further guided by dialect-specific rules encoded in `Dialect` and related types.

Key points:

- `Dialect` enum encodes dialect identities and behavior.
- Identifier parsing and formatting (in `Qualified`) handles fully qualified names correctly across dialects.
- `StmtSplitter` trait with `DefaultStmtSplitter` implementation executes dialect-aware splitting.
- ANTLR lexers for warehouses provide token streams with rich keyword sets used for splitting and semantic parsing.
- Utilities in `dbt_sql_utils` orchestrate lexer dispatch and delimiter span detection.

These components together enable dbt to parse, analyze, and process SQL compatible with multiple target databases consistently and robustly.

---

# References

- `crates/dbt-adapter/src/stmt_splitter.rs:1-179`  
- `crates/dbt-frontend-common/src/dialect.rs:1-213`  
- `crates/dbt-frontend-common/src/ident.rs:1-217`  
- `crates/dbt-sql/dbt-sql-utils/src/splitter/mod.rs:1-183`  
- `crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/snowflakelexer.rs:1-232`  
- `crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/bigquerylexer.rs:1-234`  
- `crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/redshiftlexer.rs:1-234`  
- `crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/databrickslexer.rs:1-233`  

Sources: crates/dbt-adapter/src/stmt_splitter.rs, crates/dbt-frontend-common/src/dialect.rs, crates/dbt-frontend-common/src/ident.rs, crates/dbt-sql/dbt-sql-utils/src/splitter/mod.rs, crates/dbt-sql/dbt-lexer-snowflake/src/generated/snowflake/snowflakelexer.rs, crates/dbt-sql/dbt-lexer-bigquery/src/generated/bigquery/bigquerylexer.rs, crates/dbt-sql/dbt-lexer-redshift/src/generated/redshift/redshiftlexer.rs, crates/dbt-sql/dbt-lexer-databricks/src/generated/databricks/databrickslexer.rs

---

# Page: Runtime, CSV and Misc Utilities

# Runtime, CSV and Misc Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/dbt-adapter/src/python/databricks/api_client.rs](crates/dbt-adapter/src/python/databricks/api_client.rs)
- [crates/dbt-adapter/src/python/databricks/mod.rs](crates/dbt-adapter/src/python/databricks/mod.rs)
- [crates/dbt-csv/Cargo.toml](crates/dbt-csv/Cargo.toml)
- [crates/dbt-csv/README.md](crates/dbt-csv/README.md)
- [crates/dbt-csv/src/lib.rs](crates/dbt-csv/src/lib.rs)
- [crates/dbt-csv/src/reader/mod.rs](crates/dbt-csv/src/reader/mod.rs)
- [crates/dbt-csv/src/reader/records.rs](crates/dbt-csv/src/reader/records.rs)
- [crates/dbt-csv/src/type_tester.rs](crates/dbt-csv/src/type_tester.rs)
- [crates/dbt-csv/test/data/custom_null_test.csv](crates/dbt-csv/test/data/custom_null_test.csv)
- [crates/dbt-csv/test/data/decimal_test.csv](crates/dbt-csv/test/data/decimal_test.csv)
- [crates/dbt-csv/test/data/dictionary_nullable_test.csv](crates/dbt-csv/test/data/dictionary_nullable_test.csv)
- [crates/dbt-csv/test/data/empty_header.csv](crates/dbt-csv/test/data/empty_header.csv)
- [crates/dbt-csv/test/data/empty_header_cr.csv](crates/dbt-csv/test/data/empty_header_cr.csv)
- [crates/dbt-csv/test/data/empty_header_crlf.csv](crates/dbt-csv/test/data/empty_header_crlf.csv)
- [crates/dbt-csv/test/data/example.csv](crates/dbt-csv/test/data/example.csv)
- [crates/dbt-csv/test/data/text_columns_test.csv](crates/dbt-csv/test/data/text_columns_test.csv)
- [crates/dbt-dist/src/version.rs](crates/dbt-dist/src/version.rs)
- [crates/dbt-login/Cargo.toml](crates/dbt-login/Cargo.toml)
- [crates/dbt-login/src/execute.rs](crates/dbt-login/src/execute.rs)
- [crates/dbt-login/src/execute_status.rs](crates/dbt-login/src/execute_status.rs)
- [crates/dbt-login/src/lib.rs](crates/dbt-login/src/lib.rs)
- [crates/dbt-login/src/state_guidance.rs](crates/dbt-login/src/state_guidance.rs)
- [crates/dbt-platform-auth/README.md](crates/dbt-platform-auth/README.md)
- [crates/dbt-platform-auth/examples/default_chain.rs](crates/dbt-platform-auth/examples/default_chain.rs)
- [crates/dbt-platform-auth/examples/interactive_chain.rs](crates/dbt-platform-auth/examples/interactive_chain.rs)
- [crates/dbt-platform-auth/src/chain.rs](crates/dbt-platform-auth/src/chain.rs)
- [crates/dbt-platform-auth/src/resolver/mod.rs](crates/dbt-platform-auth/src/resolver/mod.rs)
- [crates/dbt-platform-auth/src/resolver/oauth.rs](crates/dbt-platform-auth/src/resolver/oauth.rs)
- [crates/dbt-runtime-macros/Cargo.toml](crates/dbt-runtime-macros/Cargo.toml)
- [crates/dbt-runtime-macros/src/entry.rs](crates/dbt-runtime-macros/src/entry.rs)
- [crates/dbt-runtime-macros/src/lib.rs](crates/dbt-runtime-macros/src/lib.rs)
- [crates/dbt-runtime/Cargo.toml](crates/dbt-runtime/Cargo.toml)
- [crates/dbt-runtime/deny.toml](crates/dbt-runtime/deny.toml)
- [crates/dbt-runtime/src/blocking_task.rs](crates/dbt-runtime/src/blocking_task.rs)
- [crates/dbt-runtime/src/context/blocking.rs](crates/dbt-runtime/src/context/blocking.rs)
- [crates/dbt-runtime/src/context/current.rs](crates/dbt-runtime/src/context/current.rs)
- [crates/dbt-runtime/src/context/mod.rs](crates/dbt-runtime/src/context/mod.rs)
- [crates/dbt-runtime/src/future/mod.rs](crates/dbt-runtime/src/future/mod.rs)
- [crates/dbt-runtime/src/future/trace.rs](crates/dbt-runtime/src/future/trace.rs)
- [crates/dbt-runtime/src/handle.rs](crates/dbt-runtime/src/handle.rs)
- [crates/dbt-runtime/src/mod.rs](crates/dbt-runtime/src/mod.rs)
- [crates/dbt-runtime/src/pool.rs](crates/dbt-runtime/src/pool.rs)
- [crates/dbt-runtime/src/testing.rs](crates/dbt-runtime/src/testing.rs)
- [crates/dbt-runtime/tests/api.rs](crates/dbt-runtime/tests/api.rs)
- [crates/dbt-runtime/tests/smoke.rs](crates/dbt-runtime/tests/smoke.rs)
- [crates/dbt-schemas/src/schemas/user_settings.rs](crates/dbt-schemas/src/schemas/user_settings.rs)
- [crates/dbt-state/src/auth/browser_flow.rs](crates/dbt-state/src/auth/browser_flow.rs)
- [crates/dbt-state/src/auth/oauth.rs](crates/dbt-state/src/auth/oauth.rs)
- [crates/dbt-state/src/auth/token_store.rs](crates/dbt-state/src/auth/token_store.rs)
- [crates/dbt-state/tests/interactive_auth.rs](crates/dbt-state/tests/interactive_auth.rs)
- [crates/dbt-tasks-core/src/unit_test_schema.rs](crates/dbt-tasks-core/src/unit_test_schema.rs)

</details>



This page covers the core utility crates and modules that support asynchronous runtime task execution, CSV reading with Python/agate-compatible behavior, and miscellaneous utilities such as platform authentication and login flows. It details the implementation structures, key classes and functions, data flow, and interaction among components within the dbt codebase related to runtime management, CSV processing, and platform authentication/login mechanisms.

---

## 1. dbt Runtime: Async Pools and Macros

### Overview

The `dbt-runtime` crate provides an asynchronous runtime infrastructure focused primarily on running blocking tasks in a dedicated thread pool, modeled after Tokio's runtime but scoped to dbt's specific use case. This runtime greatly facilitates executing CPU or IO blocking work asynchronously without blocking the main async event loop.

The key aspects include:

- A **blocking task pool** implemented in `dbt-runtime::pool` where long-running or blocking operations (e.g., jinja templating, DB calls) are executed.
- Runtime handle management in `dbt-runtime::handle` that maintains access to the pool and enables setting the current runtime context.
- Macros to integrate these facilities smoothly: `#[dbt_runtime::main]`, `#[dbt_runtime::test]`, `#[dbt_runtime::worker_test]`.
- Control over thread counts, spawning mandatory vs non-mandatory tasks, shutdown semantics, and instrumentation for tracing and metrics.

The runtime is designed for reliability under heavy load and allows dynamic adjustments to thread caps. It is a critical underlying utility to support dbt's concurrent operations efficiently.

### Key Components

- **`Runtime`**: The main struct to build and control the execution handle and thread pool.
- **`Handle`**: A cloneable reference to the running `Runtime`. Allows spawning blocking tasks and adjusting the thread pool dynamically.
- **`Spawner` (in pool module)**: Manages task queue, thread lifecycle, and worker threads.
- **Public functions**:
  - `spawn_blocking`: Runs a function on the blocking pool asynchronously.
  - `spawn_mandatory_blocking`: Runs tasks that are guaranteed to execute unless shutdown is active.

### Data Flow and Behavior

1. Client code calls `spawn_blocking` or `spawn_mandatory_blocking` (via `Runtime`, `Handle`, or free functions).
2. The task is queued in `Spawner`’s task queue.
3. The pool manages worker threads. Idle threads pick tasks from the queue and execute them.
4. If all threads are busy and the cap allows, new threads spawn to handle tasks.
5. Tasks run synchronously on worker threads but report results asynchronously through `JoinHandle`.
6. The runtime supports runtime shutdown, ensuring orderly completion or cancellation of tasks.

### Example Usage Snippet

```rust
#[dbt_runtime::test]
async fn test_macro_provides_dbt_runtime_handle() {
    let handle = dbt_runtime::Handle::try_current().expect("handle should be set");
    let result = handle.spawn_blocking(|| 6 * 7).await.unwrap();
    assert_eq!(result, 42);
}
```

### Runtime Thread Pool Diagram

```mermaid
flowchart TB
    Client["Client code"]
    spawn_blocking["spawn_blocking or spawn_mandatory_blocking"]
    Spawner["Spawner (task queue, managing worker threads)"]
    WorkerPool["Worker Threads Pool"]
    TaskExecution["Execute Task Syncronously"]
    JoinHandle["Return JoinHandle (async)"]
    Shutdown["Runtime Shutdown & Cleanup"]

    Client --> spawn_blocking
    spawn_blocking --> Spawner
    Spawner -->|queues tasks| WorkerPool
    WorkerPool --> TaskExecution
    TaskExecution -->|result| JoinHandle
    Shutdown --> WorkerPool
    Shutdown --> Spawner
```

### Sources:
- `crates/dbt-runtime/src/mod.rs:1-50`()
- `crates/dbt-runtime/src/pool.rs:1-230`()
- `crates/dbt-runtime/src/handle.rs:1-192`()
- `crates/dbt-runtime/tests/smoke.rs:1-220`()
- `crates/dbt-runtime/tests/api.rs:1-81`()

---

## 2. dbt CSV Reader

### Overview

The `dbt-csv` crate provides a highly compatible CSV reader aimed at maintaining functional parity with Python's `agate` library, used internally by dbt-core. This includes sophisticated type inference consistent with Python/dbt processing.

Key features:

- Reads CSV data into Arrow's columnar in-memory structure.
- Python/agate-compatible type inference rules.
- Compatibility with flexible CSV formats used in the dbt ecosystem (e.g., allowing truncated rows).
- Null recognition consistent with dbt's Python conventions (`""`, `"null"` case-insensitive).
- Support for headers, delimiter configuration, escape, quote, and comment characters.

### Type Inference Priority

The type inference in `dbt-csv` is modeled after Python/agate behavior with the following priority order:

```
Integer > Number > Date > DateTime > ISODateTime > Boolean > Text
```

with only `"true"` and `"false"` recognized as valid boolean literals.

### Core Classes and Structures

- **`Format`**: Config object specifying CSV dialect-related options such as delimiter, quote char, header presence, and null value recognition.
- **`NullRegex`**: Implements null value detection using a regex that matches empty string or "null" (case-insensitive).
- **`Reader` and `ReaderBuilder`** (not fully shown but implied): Used to open CSV files and parse data batches.

### Usage Example

```ignore
use arrow_schema::*;
use dbt_csv::reader::{Reader, ReaderBuilder, Format};
use std::fs::File;
use std::sync::Arc;

let file = File::open("test/data/uk_cities.csv").unwrap();
let format = Format::new(b',', true);
let (schema, _) = format.infer_schema(&file, None).unwrap();

let mut csv = ReaderBuilder::new(crate::type_tester::AgateSchema::from_arrow_schema(&schema)).build(file).unwrap();
let batch = csv.next().unwrap().unwrap();
```

### Null Value Example

The null regex matches empty strings and `"null"` case-insensitive, mimicking Python agate's convention for null values.

### CSV Reader Format Configuration Diagram

```mermaid
classDiagram
    class Format {
        +bool header
        +bool disambiguate_header
        +Option<u8> delimiter
        +Option<u8> escape
        +Option<u8> quote
        +Option<u8> comment
        +NullRegex null_regex
        +bool truncated_rows
        +fn new(u8, bool, bool) Format
        +fn with_header(bool) Format
        +fn with_delimiter(u8) Format
        +fn infer_schema(reader, Option<usize>) (Schema, usize)
    }

    class NullRegex {
        -Regex regex
        +fn is_null(&str) bool
    }
```

### Data Flow Overview

1. The user configures a `Format` instance describing the CSV dialect.
2. The schema is inferred by reading a sample of records through `infer_schema`.
3. The `ReaderBuilder` uses the schema to create a `Reader` to parse CSV into Arrow record batches.
4. Records are decoded and converted using the `RecordDecoder` and other modules.
5. Null values and data types are inferred and applied per agate rules ensuring compatibility.

### Sources:
- `crates/dbt-csv/src/reader/mod.rs:1-198`()
- `crates/dbt-csv/src/reader/records.rs` (implied but not shown)()
- `crates/dbt-csv/src/type_tester.rs` (implied but not shown)()

---

## 3. Platform Authentication and Login Utilities

### Overview

Platform authentication is managed mainly by the `dbt-platform-auth` and related crates like `dbt-state` and `dbt-login`. The authentication mechanism implemented is primarily OAuth 2.0 based with interactive and passive credential resolution flows.

This subsystem provides:

- OAuth session management (caching and refreshing access tokens).
- Interactive login flows via browser redirection and local loopback server.
- Passive credential lookup using cached sessions.
- Integration with the state service that manages tokens for dbt state management.
- Login orchestration that combines platform-auth and state login flows, capturing outcome telemetry.

### Key Classes and Flow in `dbt-platform-auth`

- **`OAuthPassiveResolver`**: Non-interactive resolver that reads cached OAuth sessions from disk, validates them, checks scopes, refreshes tokens as needed, and returns credentials. It strictly avoids any user interaction or browser openings.
- **`OAuthInteractiveResolver`** (mentioned but not fully shown): Supports interactive browser-based logins, launching URLs, and listening on local ports for redirects.
- **Constants**: e.g., `LOOPBACK_PORT`, `INTERACTIVE_TIMEOUT`, `OAUTH_SCOPES` defining default OAuth parameters.
- **`Opener`**: A callback type for opening authorization URLs, usually launching a user browser.

### Key Classes and Flow in `dbt-state`

The `dbt-state` crate also contains OAuth-related logic customized for the dbt state service:

- **`CachedToken`**: Represents a token with expiration, refresh tokens, and related metadata, including the platform account id.
- **`OAuthTokenSource`**: Central struct responsible for managing token lifecycle: loading from disk cache, checking freshness, refreshing tokens using client secrets or interactive flow, and caching tokens back.
- Components like `InteractiveFlow` and `BrowserFlow` support launching interactive login flows if needed.

### Login Execution in `dbt-login`

The `dbt-login` crate implements login orchestration combining platform-auth and state login flows asynchronously:

- Uses `CancellationToken` for cooperative task cancellation.
- Coordinates launching browser tabs once both platform and state OAuth URLs are available.
- Merges OAuth scopes from environment variables and defaults.
- Collects error codes and messages from OAuth failures to report login failure causes with telemetry.
- Supports a shared flow that encodes the state OAuth URL as a query param on the platform OAuth URL.

### Authentication Data Flow Diagram

```mermaid
flowchart TD
    subgraph PassiveAuth
        CacheFile["~/.dbt/oauth_sessions.json"]
        OAuthPassiveResolver["OAuthPassiveResolver"]
    end

    subgraph InteractiveAuth
        BrowserFlow["BrowserFlow"]
        OAuthInteractiveResolver["OAuthInteractiveResolver"]
        LocalRedirectServer["Local Loopback Server"]
    end

    subgraph StateServiceAuth
        TokenStore["TokenStore (state_auth.json)"]
        OAuthTokenSource["OAuthTokenSource"]
        InteractiveFlow["InteractiveFlow"]
    end

    UserRequest["Login request"]

    UserRequest --> OAuthPassiveResolver
    OAuthPassiveResolver -- If no valid session --> OAuthInteractiveResolver
    OAuthInteractiveResolver --> BrowserFlow
    BrowserFlow --> LocalRedirectServer
    LocalRedirectServer --> OAuthInteractiveResolver
    OAuthInteractiveResolver --> Credential["OAuth Credential"]

    UserRequest --> OAuthTokenSource
    OAuthTokenSource --> TokenStore
    OAuthTokenSource --> InteractiveFlow

    OAuthTokenSource --> Credential
```

### Login Execution Flow Diagram (dbt-login `execute_login`)

```mermaid
sequenceDiagram
    participant LoginHooks
    participant dbt_login as dbt-login
    participant dbt_state_auth as StateAuth
    participant dbt_platform_auth as PlatformAuth

    dbt_login->>dbt_state_auth: start state OAuth interactive flow
    dbt_login->>dbt_platform_auth: start platform OAuth interactive flow
    dbt_state_auth-->>dbt_login: send state OAuth authorize URL via channel
    dbt_platform_auth-->>dbt_login: send platform OAuth authorize URL via channel

    dbt_login->>dbt_login: combine URLs, open browser once both received
    dbt_login->>User: print combined login URL instructions

    User->>dbt_state_auth: complete OAuth flow (redirect)
    dbt_state_auth->>dbt_login: notify login success

    User->>dbt_platform_auth: complete OAuth flow (redirect)
    dbt_platform_auth->>dbt_login: notify login success

    dbt_login->>LoginHooks: call completion callbacks
```

---

## Summary of Utilities in This Section

| Component            | Purpose                                                  | Key Files                                          |
|----------------------|----------------------------------------------------------|---------------------------------------------------|
| **dbt Runtime**      | Async runtime and blocking task thread pool              | `crates/dbt-runtime/src/*`                         |
| **dbt CSV Reader**   | Python/agate-compatible CSV reading and schema inference  | `crates/dbt-csv/src/reader/mod.rs`                 |
| **Platform Auth**    | OAuth session management, interactive and passive flows  | `crates/dbt-platform-auth/src/resolver/oauth.rs`  |
| **dbt State Auth**   | Token caching and management for dbt State service       | `crates/dbt-state/src/auth/oauth.rs` and `token_store.rs` |
| **dbt Login**        | Combining platform and state login flows with browser UI | `crates/dbt-login/src/execute.rs`                  |

---

# Conclusion

This section integrates three essential utility domains in dbt:

- The **runtime** crate provides robust task scheduling and blocking pools essential for asynchronous work in dbt.
- The **CSV reader** crate ensures dbt can read CSV files consistently with the Python reference implementation regarding type inference and null recognition.
- The **platform auth and login utilities** form the foundation for secure, interactive, and seamless user authentication with the dbt Platform and state services.

Together, they enable performant, user-friendly, and interoperable operations critical for dbt's core functionalities.

---

# References to Code Sections Cited

- Runtime: `crates/dbt-runtime/src/mod.rs:1-50, crates/dbt-runtime/src/pool.rs:1-230, crates/dbt-runtime/src/handle.rs:1-192, crates/dbt-runtime/tests/smoke.rs:1-220, crates/dbt-runtime/tests/api.rs:1-81`()
- CSV Reader: `crates/dbt-csv/src/reader/mod.rs:1-198`()
- Platform Auth: `crates/dbt-platform-auth/src/resolver/oauth.rs:1-176`()
- dbt State Auth: `crates/dbt-state/src/auth/oauth.rs:1-181, crates/dbt-state/src/auth/token_store.rs:1-185`()
- dbt Login: `crates/dbt-login/src/execute.rs:1-161`()

---

# Page: Testing Infrastructure and Goldie

# Testing Infrastructure and Goldie

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-branch-tests.yml](.github/workflows/release-branch-tests.yml)
- [.github/workflows/triage-labels.yml](.github/workflows/triage-labels.yml)
- [.gitignore](.gitignore)
- [crates/dbt-common/src/tracing/config.rs](crates/dbt-common/src/tracing/config.rs)
- [crates/dbt-common/src/tracing/mod.rs](crates/dbt-common/src/tracing/mod.rs)
- [crates/dbt-common/src/tracing/tracing_feature_handles.rs](crates/dbt-common/src/tracing/tracing_feature_handles.rs)
- [crates/dbt-python-core/src/lib.rs](crates/dbt-python-core/src/lib.rs)
- [crates/dbt-sa-cli/src/main.rs](crates/dbt-sa-cli/src/main.rs)
- [crates/dbt-test-utils/src/mod.rs](crates/dbt-test-utils/src/mod.rs)
- [crates/dbt-test-utils/src/task/assertions.rs](crates/dbt-test-utils/src/task/assertions.rs)
- [crates/dbt-test-utils/src/task/file_golden.rs](crates/dbt-test-utils/src/task/file_golden.rs)
- [crates/dbt-test-utils/src/task/goldie.rs](crates/dbt-test-utils/src/task/goldie.rs)
- [crates/dbt-test-utils/src/task/mod.rs](crates/dbt-test-utils/src/task/mod.rs)
- [crates/dbt-test-utils/src/task/task_seq.rs](crates/dbt-test-utils/src/task/task_seq.rs)
- [crates/dbt-test-utils/src/task/tasks.rs](crates/dbt-test-utils/src/task/tasks.rs)
- [crates/dbt-test-utils/src/task/telemetry.rs](crates/dbt-test-utils/src/task/telemetry.rs)
- [crates/dbt-test-utils/src/task/utils.rs](crates/dbt-test-utils/src/task/utils.rs)
- [crates/dbt-test-utils/src/test_env_guard.rs](crates/dbt-test-utils/src/test_env_guard.rs)
- [crates/dbt-test-utils/tests/dbt_test_utils_tests.rs](crates/dbt-test-utils/tests/dbt_test_utils_tests.rs)

</details>



This page documents the testing infrastructure provided by the `dbt-test-utils` crate, focusing on the design, implementation, and usage of task sequences, "goldie" snapshot comparisons, environment guards for test isolation, telemetry assertions, and CI test workflows. This infrastructure enables robust reproducible testing of dbt commands with precise output validation, controlled environment, and observability.

---

## 1. Overview

The `dbt-test-utils` crate enables the definition and execution of complex test sequences (`TaskSeq`), which simulate running dbt CLI commands or custom test operations. It integrates tightly with "goldie" snapshot files that represent expected outputs (stdout, stderr, telemetry data), allowing automated comparison between actual and golden outputs with normalization and diffing support to catch regressions.

Additional features include:

- Environment guards that clean external environment variables for deterministic tests.
- Telemetry assertions that validate OpenTelemetry outputs in JSONL/parquet formats.
- Utilities for redirecting stdin buffers, file copying, and log capturing.
- Integration with CI workflows that regularly run test suites to ensure branch health.

The core goal is to test dbt with high fidelity, asserting both functional behavior and telemetry correctness in an isolated and reproducible manner.

---

## 2. Task Sequences (`TaskSeq`)

### 2.1 Purpose and Design

`TaskSeq` is a composable sequence of test "tasks" that are executed lazily and sequentially, enabling structured test flow for dbt operations. Each task conforms to the `Task` trait and performs an operation like running a CLI command, writing a file, or capturing outputs.

### 2.2 Key Struct and Methods

- **Struct**: `TaskSeq` holds the test's descriptive `name`, full test name `full_name`, and a vector of boxed `Task` instances.

- **Creating a Sequence**: `TaskSeq::new(full_test_name: String) -> Self` initializes sequences with a normalized short name.

- **Adding Tasks**:
  - `task(Box<dyn Task>)` — add generic task.
  - `task_fn(Fn closure)` — add synchronous helper task.
  - `sh(&[impl ToString])` — add shell command task.
  - `touch(path)` — create a file touch task.
  - `write_file(path, content)` — write content to file task.
  - `rm_file(path)` — remove file task.

- **Execution**:
  - `execute_in(&ProjectEnv) -> Future` — run the task sequence in the given project environment.
  - `execute_in_with_env(&ProjectEnv, env_vars) -> Future` — execute with custom environment variables.
  - `execute_in_with_stdin(&ProjectEnv, buffer: &str) -> Future` — execute with redirected stdin.

The execution initializes a tracing subscriber once per process, and runs tasks sequentially with environment and tracing isolation.

### 2.3 Example

```rust
let mut seq = TaskSeq::new("my_test");
seq.sh(&["run"]);
seq.write_file("models/my_model.sql", "select 1;");
await seq.execute_in(&project_env);
```

### Diagram: `TaskSeq` Components and Flow

```mermaid
graph LR
    TS[TaskSeq]
    T1[Box<dyn Task>]
    T2[Box<dyn Task>]
    T3[Box<dyn Task>]
    Exec[execute_in()]

    TS --> T1
    TS --> T2
    TS --> T3
    Exec -->|calls| T1
    Exec -->|calls| T2
    Exec -->|calls| T3

    subgraph Tasks
        T1
        T2
        T3
    end
```

Sources: `crates/dbt-test-utils/src/task/task_seq.rs:59-190`()

---

## 3. Goldie: Snapshot Testing Infrastructure

### 3.1 Purpose

"Goldie" refers to the golden-file based snapshot testing framework. It captures command outputs (stdout, stderr, telemetry) and compares them against saved golden files to detect regressions.

### 3.2 Core Concepts

- **Golden Files**: Reference outputs stored under a `golden_dir` for each test.
- **Normalization**: Outputs are normalized to ensure consistency regardless of runtime variations like timestamps, paths, etc.
- **Diff Generation**: Mismatches produce unified diffs for easy inspection.
- **Update Mode**: An environment variable can trigger updating golden files to the latest output ("goldie update mode").

### 3.3 Key Types and Functions

- **`CompareEnv`**: Struct encapsulating paths for stdout/stderr actual and golden files, project directory, and target directory.

- **`create_compare_env(name, project_env, test_env, task_index) -> CompareEnv`**: builds paths for a particular task.

- **`execute_and_compare`** (async function): Takes a command vector, executes the command, captures stdout/stderr, normalizes outputs, compares them with golden files, and returns diffs if any.

- **Normalization Functions**: `postprocess_actual`, `postprocess_golden` apply regex-based normalization on outputs (e.g., schema names, timestamps, thread IDs, replay paths, OS error messages).

- **`diff_goldie`**: Produces unified diffs between normalized actual and golden outputs.

- **Output Normalizers**: Functions for specific normalization tasks are chained to clean outputs before comparison.

### 3.4 Data Flow of `execute_and_compare`

```mermaid
sequenceDiagram
    participant Test as Test Runner
    participant Exec as Command Executor
    participant FileSys as Filesystem
    participant Goldie as Goldie Comparator

    Test->>Exec: Run command, capture stdout/stderr
    Exec->>FileSys: Write stdout/stderr to temp files
    Exec-->>Test: Return output paths
    Test->>FileSys: Read actual outputs
    Test->>Goldie: Normalize actual & golden output strings
    Goldie->>Test: Diff patches (if any)
    alt patches present
        Test->>Caller: Return GoldieMismatch with patches
    else no patches
        Test->>Caller: Success
    end
```

### 3.5 Execution and Comparison Task

The `ExecuteAndCompare` task runs a command and compares output to goldie snapshots. It optionally filters command arguments, writes files with `prepare_command_vec`, and produces detailed diffs on failure.

### Diagram: Relationship between `ExecuteAndCompare` and Goldie

```mermaid
graph LR
    EC[ExecuteAndCompare Task]
    CMD["Command Vector (cmd_vec)"]
    PROC["Process Execution"]
    OUTACT["Actual stdout/stderr"]
    FILEREAD["Read Golden Files"]
    NORM["Normalization Pipeline"]
    DIFF["Unified Diff"]
    RESULT["TestResult: Success or GoldieMismatch"]

    EC --> CMD
    EC --> PROC
    PROC --> OUTACT
    FILEREAD --> NORM
    OUTACT --> NORM
    NORM --> DIFF
    DIFF --> RESULT
```

Sources: `crates/dbt-test-utils/src/task/goldie.rs:1-213`, `crates/dbt-test-utils/src/task/tasks.rs:28-201`()

---

## 4. Environment Guards for Test Isolation

### 4.1 Purpose

`TestEnvGuard` isolates tests by sanitizing environment variables to:

- Avoid interference from external environment pollution.
- Ensure reproducible runs regardless of CI or developer machine environment.
- Preserve a strict list of necessary environment variables and prefixes.

### 4.2 Design

- On creation, it snapshots the current env, removes all except approved or prefixed.
- On drop, restores the original environment.
- Note: This uses unsafe `env::remove_var` and `env::set_var` and can clash in concurrent multi-thread tests (but `cargo nextest` isolates per process).

### 4.3 Allowed Variables

- Precise variable names like `PATH`, `HOME`, `CI`, `DBT_DISABLE_VERSION_CHECK`, `GITHUB_*`.
- Prefixes like `RUST_`, `CARGO_`, `GITHUB_` are allowed.
- Windows-specific critical vars preserved as well.

### 4.4 Usage Caveats

- Avoid running multiple tests in parallel using the same env vars with different values.
- Mainly targets `cargo test` environment control.

Sources: `crates/dbt-test-utils/src/test_env_guard.rs:1-143`()

---

## 5. Telemetry Assertions

### 5.1 Overview

Testing telemetry assertions involves verifying that the OpenTelemetry outputs (JSONL and parquet files) emitted by dbt commands conform to the expected snapshots.

### 5.2 `ExecuteAndCompareTelemetry` Task

- Extends `ExecuteAndCompare` by adding flags to a command:
  - `--otel-file-name=otel.jsonl`
  - `--otel-parquet-file-name=otel.parquet`
  - `--invocation-id=424242424242` (stable id)
  - Forced `--no-parallel` for deterministic merging.

- After command execution, compares stdout, stderr, and telemetry snapshots.

- Uses a user-supplied `telemetry_deserializer` to parse parquet record batches.

- Supports optional deterministic sorting to compensate for non-deterministic span order.

### 5.3 Telemetry Comparison Flow

1. Prepare command with telemetry snapshot flags.
2. Execute and capture outputs + telemetry artifacts.
3. Load golden telemetry files.
4. Normalize and remove unstable telemetry event types.
5. Deserialize (for parquet).
6. Produce diffs on mismatch.

### Diagram: Telemetry Snapshot Task Relationship

```mermaid
graph LR
    ETCE[ExecuteAndCompareTelemetry]
    CMDVEC["Command Vector with OTEL flags"]
    CMDRUN["Run dbt command capturing telemetry"]
    GOLDEN["Golden telemetry files"]
    ACTUAL["Actual telemetry files"]
    DESER["Deserialize parquet batches"]
    NORM["Normalize telemetry records"]
    COMP["Diff compare telemetry"]
    REPORT["Test report with diffs"]

    ETCE --> CMDVEC --> CMDRUN --> ACTUAL
    GOLDEN --- COMP
    ACTUAL --> DESER --> NORM --- COMP
    COMP --> REPORT
```

Sources: `crates/dbt-test-utils/src/task/telemetry.rs:1-196`()

---

## 6. Redirecting Stdin for Tests

`redirect_buffer_to_stdin(buffer_content: &str) -> TestResult<File>` is a utility enabling tests to inject arbitrary input buffers as standard input for command execution.

- On Unix (non-Windows): Uses `libc` to replace stdin with a file-backed buffer.
- On Windows: Uses `winapi` `SetStdHandle` to redirect stdin to a temp file.
- Returns temporary file handle to keep the redirection active until dropped.

This is useful to test CLI commands that expect interactive input or stdin streaming.

Source: `crates/dbt-test-utils/src/task/utils.rs:122-167`()

---

## 7. CI Test Workflows Integration

A GitHub Actions workflow, `.github/workflows/release-branch-tests.yml`, is configured to regularly run CI tests on release branches.

- Runs multiple times daily (9:00, 13:00, 18:00 UTC).
- Manually triggerable.
- Sends alerts on failure to a Slack channel.
- Ensures branches including main and release tracks remain shippable.

This runs the Rust test suite that leverages the `dbt-test-utils` task infrastructure and goldie snapshot tests extensively.

Source: `.github/workflows/release-branch-tests.yml:1-35`()

---

## 8. Summary Diagram: From Natural Language Space to Code Entities

This diagram bridges the high-level testing terms to code entities and key modules.

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL_TS["Task Sequence"]
        NL_G["Goldie Snapshot"]
        NL_TELE["Telemetry Validation"]
        NL_ENV["Env Guard"]
        NL_CI["CI Workflow"]
    end

    subgraph Code_Entity_Space
        CE_TS["TaskSeq (task_seq.rs)"]
        CE_EXEC["ExecuteAndCompare (tasks.rs)"]
        CE_GOLDIE["execute_and_compare, diff_goldie (goldie.rs)"]
        CE_TELE["ExecuteAndCompareTelemetry (telemetry.rs)"]
        CE_ENV["TestEnvGuard (test_env_guard.rs)"]
        CE_CI["release-branch-tests.yml (GitHub Actions)"]
        CE_UTILS["redirect_buffer_to_stdin (utils.rs)"]
    end

    NL_TS --> CE_TS
    NL_G --> CE_GOLDIE
    NL_TELE --> CE_TELE
    NL_ENV --> CE_ENV
    NL_CI --> CE_CI
    NL_TS --> CE_EXEC
    CE_EXEC --> CE_GOLDIE
    CE_EXEC --> CE_UTILS
    CE_TELE --> CE_GOLDIE
```

---

## References and Further Reading

- `crates/dbt-test-utils/src/task/task_seq.rs` — TaskSeq implementation and execution.
- `crates/dbt-test-utils/src/task/goldie.rs` — Goldie snapshot comparison and normalization.
- `crates/dbt-test-utils/src/task/tasks.rs` — Execution task wrappers interfacing with goldie.
- `crates/dbt-test-utils/src/test_env_guard.rs` — Environment isolation guard.
- `crates/dbt-test-utils/src/task/telemetry.rs` — Telemetry snapshot comparison tasks.
- `.github/workflows/release-branch-tests.yml` — Scheduled CI testing workflow.
- `crates/dbt-test-utils/src/task/utils.rs` — Stdin redirection and file utilities.

---

# End of "Testing Infrastructure and Goldie" (9.3)

Sources:  
`crates/dbt-test-utils/src/task/task_seq.rs:59-190`  
`crates/dbt-test-utils/src/task/goldie.rs:1-213`  
`crates/dbt-test-utils/src/task/tasks.rs:28-201`  
`crates/dbt-test-utils/src/test_env_guard.rs:1-143`  
`crates/dbt-test-utils/src/task/telemetry.rs:1-196`  
`crates/dbt-test-utils/src/task/utils.rs:122-167`  
`.github/workflows/release-branch-tests.yml:1-35`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG-fusion.md](CHANGELOG-fusion.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [crates/dbt-adapter/src/adapter/adapter_impl.rs](crates/dbt-adapter/src/adapter/adapter_impl.rs)
- [crates/dbt-adapter/src/adapter/mod.rs](crates/dbt-adapter/src/adapter/mod.rs)
- [crates/dbt-adapter/src/adapter/tests.rs](crates/dbt-adapter/src/adapter/tests.rs)
- [crates/dbt-adapter/src/cache.rs](crates/dbt-adapter/src/cache.rs)
- [crates/dbt-adapter/src/time_machine/semantic.rs](crates/dbt-adapter/src/time_machine/semantic.rs)
- [crates/dbt-common/Cargo.toml](crates/dbt-common/Cargo.toml)
- [crates/dbt-common/src/constants.rs](crates/dbt-common/src/constants.rs)
- [crates/dbt-common/src/macros.rs](crates/dbt-common/src/macros.rs)
- [crates/dbt-common/src/mod.rs](crates/dbt-common/src/mod.rs)
- [crates/dbt-jinja-utils/Cargo.toml](crates/dbt-jinja-utils/Cargo.toml)
- [crates/dbt-jinja-utils/src/lib.rs](crates/dbt-jinja-utils/src/lib.rs)
- [crates/dbt-loader/Cargo.toml](crates/dbt-loader/Cargo.toml)
- [crates/dbt-loader/src/load_packages.rs](crates/dbt-loader/src/load_packages.rs)
- [crates/dbt-loader/src/mod.rs](crates/dbt-loader/src/mod.rs)
- [crates/dbt-loader/tests/macro_test_harness/mod.rs](crates/dbt-loader/tests/macro_test_harness/mod.rs)
- [crates/dbt-loader/tests/macros/mod.rs](crates/dbt-loader/tests/macros/mod.rs)
- [crates/dbt-parser/Cargo.toml](crates/dbt-parser/Cargo.toml)
- [crates/dbt-parser/src/constants.rs](crates/dbt-parser/src/constants.rs)
- [crates/dbt-parser/src/lib.rs](crates/dbt-parser/src/lib.rs)
- [crates/dbt-sa-cli/Cargo.toml](crates/dbt-sa-cli/Cargo.toml)
- [crates/dbt-schemas/Cargo.toml](crates/dbt-schemas/Cargo.toml)
- [crates/dbt-schemas/src/lib.rs](crates/dbt-schemas/src/lib.rs)
- [crates/dbt-schemas/src/schemas/common.rs](crates/dbt-schemas/src/schemas/common.rs)
- [crates/dbt-schemas/src/schemas/dbt_column.rs](crates/dbt-schemas/src/schemas/dbt_column.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest.rs](crates/dbt-schemas/src/schemas/manifest/manifest.rs)
- [crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs](crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs)
- [crates/dbt-schemas/src/schemas/nodes.rs](crates/dbt-schemas/src/schemas/nodes.rs)
- [crates/dbt-schemas/src/schemas/prev_state/mod.rs](crates/dbt-schemas/src/schemas/prev_state/mod.rs)
- [crates/dbt-schemas/src/schemas/project/configs/common.rs](crates/dbt-schemas/src/schemas/project/configs/common.rs)
- [crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/data_test_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/function_config.rs](crates/dbt-schemas/src/schemas/project/configs/function_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/model_config.rs](crates/dbt-schemas/src/schemas/project/configs/model_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/seed_config.rs](crates/dbt-schemas/src/schemas/project/configs/seed_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs](crates/dbt-schemas/src/schemas/project/configs/snapshot_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/source_config.rs](crates/dbt-schemas/src/schemas/project/configs/source_config.rs)
- [crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs](crates/dbt-schemas/src/schemas/project/configs/unit_test_config.rs)
- [crates/dbt-schemas/src/schemas/properties/model_properties.rs](crates/dbt-schemas/src/schemas/properties/model_properties.rs)
- [crates/dbt-schemas/src/schemas/serde.rs](crates/dbt-schemas/src/schemas/serde.rs)
- [crates/dbt-telemetry/src/schemas/span/mod.rs](crates/dbt-telemetry/src/schemas/span/mod.rs)
- [crates/dbt-test-utils/Cargo.toml](crates/dbt-test-utils/Cargo.toml)
- [crates/proto-rust/Cargo.toml](crates/proto-rust/Cargo.toml)
- [crates/proto-rust/README.md](crates/proto-rust/README.md)
- [crates/proto-rust/src/lib.rs](crates/proto-rust/src/lib.rs)

</details>



This glossary defines key terms and concepts used throughout the dbt codebase, with a focus on the Rust-based dbt Fusion engine (dbt-core v2). It explains these terms from both a conceptual and implementation perspective, linking them to relevant code entities and files. The definitions cover dbt's architectural elements, data structures, execution phases, and internal utilities. Diagrams illustrate the mappings between natural language terms and their code representations to assist in navigating the codebase.

---

## Fusion

**Definition:**  
Fusion is the code-name for the next-generation dbt Core engine, rewritten in Rust. It is a fast SQL compiler, local development framework, and analytical engine that replaces the prior Python implementation of dbt Core, aligning with dbt v2 feature goals.

**Implementation:**  
- The codebase is organized as a Cargo workspace containing multiple crates, such as `dbt-core`, `dbt-adapter`, `dbt-schemas`, and others that modularize functionality (see `Cargo.toml` lines 2-101).  
- Key components related to Fusion include crates for adapter implementations, runtime, schema definitions, Jinja template rendering, scheduling, and event telemetry.  
- Fusion introduces a Rust-based compiled manifest format, new scheduling and execution pipelines, and uses Apache Arrow and DataFusion libraries for data processing.

**Key Code Entities:**  
- `dbt-main` crate: orchestrates CLI entrypoints and command dispatch.  
- `dbt-adapter-core` & `dbt-adapter`: Adapter abstraction layers interfacing with warehouses.  
- `dbt-schemas`: Contains manifest node definitions, config schemas, and serialization.  
- `dbt-jinja-utils`: Provides the Jinja template engine extension for rendering compiled SQL.  
- `dbt-scheduler`: Manages node scheduling and execution orchestration.

**Sources:**  
- `Cargo.toml:2-101`  
- `CHANGELOG.md:4-79`  

---

## ADBC

**Definition:**  
ADBC (Arrow Database Connectivity) is a standardized data access layer built on Apache Arrow. In dbt Fusion, ADBC drivers are used to connect to different data warehouses via a consistent interface, enabling query execution, metadata introspection, and command submission.

**Implementation:**  
- The `dbt-adbc` crate contains the driver manifests and connection abstractions.  
- Adapters implement `AdapterEngine` traits using ADBC to route queries.  
- Cross-adapter features like query recording and replay are supported via `adbc-record-replay` crates.  
- Authentication and profile management also relate to ADBC driver usage (`dbt-adbc::Connection`, `AdbcEngine`).

**Key Code Entities:**  
- `AdapterImpl` in `dbt-adapter/src/adapter/adapter_impl.rs`: Central adapter implementation managing ADBC connections and query runs.  
- Trait `AdapterEngine`: Defines execution-related methods.  
- `ConnectionGuard`: Manages thread-local connections for Jinja context execution.

**Example:**  
- `execute_query_with_retry` function performs query executions with retries on transient failures.

**Sources:**  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-150`  
- `crates/dbt-adapter/src/adapter/mod.rs:1-189`  

---

## Node

**Definition:**  
A "node" in dbt represents a single resource (like a model, test, seed, snapshot, etc.) that constitutes an element of the dbt DAG (Directed Acyclic Graph). Each node corresponds to an executable unit or metadata asset processed during a dbt run.

**Implementation:**  
- Nodes are represented strongly with Rust enums and structs in the `dbt-schemas` crate under `schemas::nodes` and `schemas::manifest`.  
- Internal nodes use the `InternalDbtNodeWrapper` enum (e.g., variants for Model, Seed, Test), leveraging trait objects to expose common functionality for different node types.  
- Manifest nodes are represented by similar structs like `ManifestModel`, `ManifestSeed`, etc., which serialize to and from the on-disk manifest artifacts.

**Key Code Entities:**  
- `InternalDbtNodeWrapper` enum wraps node variants and exposes `as_internal_node()` to access patch-common traits.  
- `DbtNode` enum in manifest defines a similar tagged deserialization for runtime.  
- Traits like `InternalDbtNodeAttributes` abstract common node attribute access.  

**Example Access:**  
```rust
let node = InternalDbtNodeWrapper::Model(some_model);
let attributes = node.as_internal_node();
println!("Node name: {}", attributes.name());
```

**Sources:**  
- `crates/dbt-schemas/src/schemas/nodes.rs:53-177`  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs:50-70`  

---

## Materialization

**Definition:**  
Materialization defines *how* a dbt node is built in the data warehouse—e.g., as a table, view, incremental model, snapshot, or ephemeral query—and impacts the lifecycle and resource management of the node.

**Implementation:**  
- Materializations are enumerated under `DbtMaterialization` in `dbt-schemas/src/schemas/common.rs`.  
- Nodes hold a materialization attribute to define their build strategy (e.g., `table`, `view`, `incremental`).  
- The materialization macros and logic live in adapter macro packages (`dbt-adapter-core` and embedded SQL macros).  
- `AdapterImpl` applies materializations by compiling and sending the corresponding SQL commands through the adapter layer.

**Sources:**  
- `crates/dbt-schemas/src/schemas/common.rs:20-80`  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:60-90`  

---

## Manifest

**Definition:**  
A manifest is a structured snapshot of all relevant dbt nodes, macros, and resources in a project at a point in time. It contains fully resolved metadata and dependency graphs needed for compilation and execution phases.

**Implementation:**  
- Manifest representations live in `dbt-schemas/src/schemas/manifest`.  
- The top-level manifest enum is `DbtManifest` (currently aliasing `DbtManifestV12`) which contains metadata, node maps, groups, and disabled nodes.  
- Manifest nodes are versioned via the `v10`, `v11`, `v12` modules, aligning with schema evolution.  
- Functions like `build_manifest` assemble the manifest from resolved nodes and operations state.

**Key Code Entities:**  
- `DbtManifestV12`: The latest schema for manifests.  
- `ManifestModel`, `ManifestSnapshot`, `ManifestSeed`: Models for various node types serialized in the manifest.  
- `build_manifest`: Constructs the manifest from the resolver state.

**Sources:**  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs:1-173`  
- `crates/dbt-schemas/src/schemas/manifest/manifest_nodes.rs:1-207`  

---

## Epoch

**Definition:**  
An epoch in dbt represents a discrete snapshot of freshness or state index metadata, used to track data recency and orchestrate freshness checks.

**Implementation:**  
- Epochs are part of the `dbt-index-core` crate managing ingestion and parquet state ingestion.  
- They underpin freshness management by capturing metadata about last update times.  
- Epoch tracking facilitates efficient incremental execution and metadata validation.

**Sources:**  
- See references in `dbt-index-core` crate (implied from ToC 6.4).  

---

## Time Machine

**Definition:**  
Time Machine is a capability that records and replays adapter (warehouse) operations, enabling cross-version snapshot testing and validation. It supports capturing query executions and metadata to compare runs deterministically.

**Implementation:**  
- Implemented as the `TimeMachine` struct used inside the `Adapter` wrapper.  
- Supports recording events (queries/statements) and replaying them during tests or snapshot validation.  
- It handles serialization of adapter calls and responses for deterministic replay.

**Key Code Entities:**  
- `TimeMachine` struct in `dbt-adapter`.  
- Adapter `time_machine` option enables recording/replay.  
- Tightly integrated with `Adapter` and engine execution layers.

**Sources:**  
- `crates/dbt-adapter/src/adapter/mod.rs:90-110` (Adapter struct holding time_machine).  
- ToC 5.5 description suggests details in `dbt-adapter`.

---

## Run Cache

**Definition:**  
The run cache stores previous dbt run results remotely or locally to accelerate subsequent runs by skipping unchanged nodes and reusing past results.

**Implementation:**  
- Managed by the `dbt-state` and `dbt-defer` crates (`6.3 Run Cache, State Service and Defer` in ToC).  
- Run cache logic decides based on selectors and node state if a node needs to execute or can be skipped.  
- Supports integration with cloud storage or local caches.

**Sources:**  
- ToC section 6.3.  
- Related to `dbt-state` crate code (not shown).

---

## Dev Clone

**Definition:**  
A dev clone is an isolated development copy of a dbt project/environment enabling faster, parallel, and safe experimentation without affecting the production environment.

**Implementation:**  
- Managed as part of the scheduling and execution pipeline to create isolated clone environments.  
- Interacts with deferred execution and run cache to enforce fresh context.  
- Supported via hooks and remote services in the task scheduling crates.

**Sources:**  
- ToC section 6.3.  
- Implied integration with `dbt-defer` and `dbt-scheduler`.

---

## Taint

**Definition:**  
Taint is a system to mark certain nodes or data as dirty or out-of-date requiring rebuild. It allows propagation of change awareness through the dbt DAG to avoid invalid downstream results.

**Implementation:**  
- Taint tracking is integrated into the state service and run cache decisions.  
- Managed in `dbt-state` and scheduling crates to mark nodes needing rerun.  
- Supports selective execution and efficient incremental runs.

**Sources:**  
- ToC sections 6.3 and 6.1 (Scheduler and Run Cache).  

---

## Agent Skills

**Definition:**  
Agent skills are plugins or extensions packaged as `SKILL.md` directories used by dbt to extend its functionality especially for AI-assisted features.

**Implementation:**  
- Installed from packages and the project's `skill-paths` when packages are installed.  
- Controlled by the `ai_provider` feature flag.  
- Configured during package installation.

**Sources:**  
- `CHANGELOG.md` lines 54-57 describe addition of agent skills ([#14556]).  

---

# Natural Language to Code Entity Bridging Diagrams

```mermaid
flowchart TB
  subgraph Natural_Language_Space
    FUSION["Fusion"]
    ADBC["ADBC"]
    NODE["Node"]
    MATERIALIZATION["Materialization"]
    MANIFEST["Manifest"]
    EPOCH["Epoch"]
    TIME_MACHINE["Time Machine"]
    RUN_CACHE["Run Cache"]
    DEV_CLONE["Dev Clone"]
    TAINT["Taint"]
    AGENT_SKILLS["Agent Skills"]
  end

  subgraph Code_Entity_Space
    CRATE_CARGO["Cargo.toml workspace members"]
    ADAPTER_IMPL["AdapterImpl (crates/dbt-adapter/src/adapter/adapter_impl.rs)"]
    ADAPTER_MOD["Adapter (crates/dbt-adapter/src/adapter/mod.rs)"]
    DBT_SCHEMAS_NODES["InternalDbtNodeWrapper (dbt-schemas/src/schemas/nodes.rs)"]
    DBT_SCHEMAS_MANIFEST["DbtManifestV12 (dbt-schemas/src/schemas/manifest/manifest.rs)"]
    DBT_SCHEMAS_COMMON["DbtMaterialization enum (dbt-schemas/src/schemas/common.rs)"]
    DBT_INDEX_CORE["dbt-index-core crate (Epoch handling)"]
    TIME_MACHINE_STRUCT["TimeMachine struct inside Adapter"]
    DBT_STATE["dbt-state, dbt-defer crates (Run Cache)"]
    SCHEDULER["dbt-scheduler crate (Dev Clone, Taint)"]
    SKILL_INSTALL["AgentSkills-format SKILL.md directories, ai_provider flag"]

    FUSION --> CRATE_CARGO
    ADBC --> ADAPTER_IMPL
    ADBC --> ADAPTER_MOD
    NODE --> DBT_SCHEMAS_NODES
    MANIFEST --> DBT_SCHEMAS_MANIFEST
    MATERIALIZATION --> DBT_SCHEMAS_COMMON
    EPOCH --> DBT_INDEX_CORE
    TIME_MACHINE --> TIME_MACHINE_STRUCT
    RUN_CACHE --> DBT_STATE
    DEV_CLONE --> SCHEDULER
    TAINT --> SCHEDULER
    AGENT_SKILLS --> SKILL_INSTALL
```

**Sources:**  
- `Cargo.toml:2-101`  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-150`  
- `crates/dbt-adapter/src/adapter/mod.rs:1-189`  
- `crates/dbt-schemas/src/schemas/nodes.rs:53-177`  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs:1-173`  
- `crates/dbt-schemas/src/schemas/common.rs:10-80`  
- `CHANGELOG.md:50-70`  

---

# Detailed Workflow: Node Lifecycle from Manifest to Execution

```mermaid
flowchart TD
  subgraph LOAD_PARSE_RESOLVE
    FILES["Project files on disk (.sql, .yml)"]
    LOADER["dbt-loader crate: load(), clean()"]
    RESOLVER["Resource Resolvers: models, tests, sources, snapshots"]
    NODE_GRAPH["Resolved InternalDbtNodeWrapper Instances"]
  end

  subgraph MANIFEST_BUILD
    NODE_GRAPH --> MANIFEST_BUILDER["build_manifest (dbt-schemas/src/schemas/manifest/manifest.rs)"]
    MANIFEST["DbtManifestV12"]
  end

  subgraph SCHEDULING_EXECUTION
    MANIFEST --> SCHEDULER["dbt-scheduler: DAG Scheduling, node selection"]
    TASKS["Runnable/Renderable Tasks (dbt-tasks-core)"]
    RUNTIME["Execution Engine (dbt-runtime)"]
    WAREHOUSE["Warehouse via Adapter (dbt-adapter)"]
  end

  subgraph POST_PROCESS
    RUNTIME --> RUN_CACHE["Run Cache (dbt-state/dbt-defer)"]
    RUNTIME --> TIME_MACHINE["Time Machine (adapter recording/replay)"]
  end

  FILES --> LOADER
  LOADER --> RESOLVER 
  RESOLVER --> NODE_GRAPH
  NODE_GRAPH --> MANIFEST_BUILDER
  MANIFEST_BUILDER --> MANIFEST
  MANIFEST --> SCHEDULER
  SCHEDULER --> TASKS
  TASKS --> RUNTIME
  RUNTIME --> WAREHOUSE
```

**Explanation:**  
- Project resources are loaded and parsed to yield nodes.  
- Nodes are resolved into a graph with dependencies and configurations.  
- The manifest is built as a snapshot of the project state.  
- The scheduler selects nodes for execution and creates runnable tasks.  
- Tasks are executed via the runtime engine and adapter layer interfacing with the warehouse.  
- Post-run, the run cache and time machine manage caching and validation.

**Sources:**  
- ToC sections 3, 4, 5, 6.  
- `crates/dbt-schemas/src/schemas/manifest/manifest.rs`  
- `crates/dbt-scheduler/src/lib.rs` (implicit)  
- `crates/dbt-adapter/src/adapter/mod.rs`  

---

# Glossary Table of Terms and Their Primary Code Representations

| Term             | Description                                     | Primary Code Entities & Files                                                  |
|------------------|------------------------------------------------|-------------------------------------------------------------------------------|
| Fusion           | Rust rewrite of dbt-core v2 engine             | Workspace crates list `Cargo.toml` [Cargo.toml:2-101]()                       |
| ADBC             | Arrow Database Connectivity abstraction        | `AdapterImpl` [adapter_impl.rs:1-150](), `Adapter` [mod.rs:1-189]()           |
| Node             | dbt DAG resource, e.g., model, test, seed     | `InternalDbtNodeWrapper` [nodes.rs:53-177](), `DbtNode` [manifest.rs:50-70]() |
| Materialization  | Build strategy (table, view, incremental, etc) | `DbtMaterialization` enum [common.rs:20-80]()                                 |
| Manifest         | Snapshot of project nodes and metadata         | `DbtManifestV12` [manifest.rs:1-173]()                                        |
| Epoch            | Freshness snapshot unit                         | `dbt-index-core` crate (not shown)                                            |
| Time Machine     | Adapter event recording/replay infrastructure  | `TimeMachine` struct in `Adapter` [mod.rs:90-110]()                           |
| Run Cache        | Caching of previous runs to skip work          | `dbt-state` and `dbt-defer` crates (not shown)                               |
| Dev Clone        | Isolated development environment clone         | `dbt-scheduler` (implicit from ToC 6.3, 6.1)                                 |
| Taint            | Dirty marking for nodes requiring rebuild      | `dbt-scheduler` and `dbt-state` (implicit)                                   |
| Agent Skills     | AI-Assisted skill packages for dbt              | Installation via `ai_provider` flag [CHANGELOG.md:50-70]()                    |

---

# Explanation of Key Traits and Structs for Nodes

### `InternalDbtNodeWrapper`

A tagged enum deserializing nodes by resource type.

```rust
#[derive(Debug, Clone, Serialize, UntaggedEnumDeserialize)]
#[serde(tag = "resource_type")]
#[serde(rename_all = "snake_case")]
pub enum InternalDbtNodeWrapper {
    Model(Box<DbtModel>),
    Seed(Box<DbtSeed>),
    Test(Box<DbtTest>),
    UnitTest(Box<DbtUnitTest>),
    Source(Box<DbtSource>),
    Snapshot(Box<DbtSnapshot>),
    Exposure(Box<DbtExposure>),
    Function(Box<DbtFunction>),
}
```

Provides a method to access underlying node attributes generically via the trait `InternalDbtNodeAttributes`:

```rust
impl InternalDbtNodeWrapper {
    pub fn as_internal_node(&self) -> &dyn InternalDbtNodeAttributes {
        match self {
            InternalDbtNodeWrapper::Model(model) => model.as_ref(),
            InternalDbtNodeWrapper::Seed(seed) => seed.as_ref(),
            // similarly for other variants...
        }
    }
}
```

This abstraction is central to how dbt process nodes generically in the Rust engine.

**Source:**  
- `crates/dbt-schemas/src/schemas/nodes.rs:138-177`  

---

### `AdapterImpl`

Core warehouse interaction implementation, managing connections, query executions, and metadata introspection.

Key responsibilities:

- Executes queries with retries (`execute_query_with_retry`).  
- Manages type conversions for columns.  
- Nested adapter calls are tracked with thread-local counters.  
- Provides metadata adaptors per warehouse backend (BigQuery, Snowflake, etc).  
- Integrates time machine logic for record/replay.

**Source:**  
- `crates/dbt-adapter/src/adapter/adapter_impl.rs:1-158`  

---

# Summary

This glossary serves as a technical reference to key dbt system concepts and their concrete Rust implementations in Fusion. Understanding these terms with their code analogues aids in navigating the dbt-core v2 codebase, participating in development, and troubleshooting complex behaviors.

---

# End of Glossary (Page 10)