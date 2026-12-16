<!-- source: DeepWiki mcp.deepwiki.com · repo astral-sh/uv · page 15 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/uv-dev/src/generate_preview_features_reference.rs](crates/uv-dev/src/generate_preview_features_reference.rs)
- [crates/uv-preview/src/lib.rs](crates/uv-preview/src/lib.rs)
- [crates/uv-resolver/Cargo.toml](crates/uv-resolver/Cargo.toml)
- [crates/uv-resolver/src/dependency_provider.rs](crates/uv-resolver/src/dependency_provider.rs)
- [crates/uv-resolver/src/error.rs](crates/uv-resolver/src/error.rs)
- [crates/uv-resolver/src/lib.rs](crates/uv-resolver/src/lib.rs)
- [crates/uv-resolver/src/pubgrub/dependencies.rs](crates/uv-resolver/src/pubgrub/dependencies.rs)
- [crates/uv-resolver/src/pubgrub/mod.rs](crates/uv-resolver/src/pubgrub/mod.rs)
- [crates/uv-resolver/src/pubgrub/package.rs](crates/uv-resolver/src/pubgrub/package.rs)
- [crates/uv-resolver/src/pubgrub/priority.rs](crates/uv-resolver/src/pubgrub/priority.rs)
- [crates/uv-resolver/src/pubgrub/report.rs](crates/uv-resolver/src/pubgrub/report.rs)
- [crates/uv-resolver/src/resolver/availability.rs](crates/uv-resolver/src/resolver/availability.rs)
- [crates/uv-resolver/src/resolver/batch_prefetch.rs](crates/uv-resolver/src/resolver/batch_prefetch.rs)
- [crates/uv-resolver/src/resolver/mod.rs](crates/uv-resolver/src/resolver/mod.rs)
- [crates/uv-trampoline/Cargo.lock](crates/uv-trampoline/Cargo.lock)
- [crates/uv-trampoline/Cargo.toml](crates/uv-trampoline/Cargo.toml)
- [crates/uv-trampoline/build.rs](crates/uv-trampoline/build.rs)
- [crates/uv-trampoline/src/bounce.rs](crates/uv-trampoline/src/bounce.rs)
- [crates/uv-trampoline/src/diagnostics.rs](crates/uv-trampoline/src/diagnostics.rs)
- [crates/uv/tests/sync/show_settings.rs](crates/uv/tests/sync/show_settings.rs)
- [docs/concepts/preview.md](docs/concepts/preview.md)
- [docs/concepts/python-versions.md](docs/concepts/python-versions.md)
- [docs/concepts/tools.md](docs/concepts/tools.md)
- [docs/guides/install-python.md](docs/guides/install-python.md)
- [docs/guides/projects.md](docs/guides/projects.md)
- [docs/guides/scripts.md](docs/guides/scripts.md)
- [docs/guides/tools.md](docs/guides/tools.md)
- [docs/index.md](docs/index.md)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `uv` project. It provides in-depth technical context, implementation details, and code pointers for developers working on or exploring the codebase.

## Purpose and Scope

The scope of this glossary covers foundational architecture terms, package manager protocols, PEP specifications, and Rust crate entities implemented across `uv`. It serves as a single source of truth for architectural terminology.

## Core Domain Concepts

### Universal Resolution
`uv` performs *universal resolution* to compute a single unified set of dependencies that satisfy all possible Python environments the project targets. It does not resolve dependencies separately per environment but merges constraints for all environment markers and Python version requirements.

- **Implementation**: This is handled by the `Resolver` struct in `uv-resolver`. It supports variables called `UniversalMarker` and `ConflictMarker` which aid environment-marker-based constraints splitting and conflict detection.
- **Data flow**: The resolver applies constraints from each dependency, branching when fork markers are encountered to track version constraints independently per environment.
- **Key Components**:
  - `Resolver`: orchestrates SAT-solving resolution [crates/uv-resolver/src/resolver/mod.rs:120-123]().
  - `UniversalMarker`: tracks environment compatibility constraints [crates/uv-resolver/src/lib.rs:15]().
- **Code References**:
  - `Resolver`: [crates/uv-resolver/src/resolver/mod.rs:120-123]()
  - `UniversalMarker`: [crates/uv-resolver/src/lib.rs:15]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:120-123](), [crates/uv-resolver/src/lib.rs:15]()

---

### PubGrub Algorithm
`PubGrub` is the SAT-solving dependency resolution algorithm implemented in `uv` for version constraints solving.

- **Role**: It incrementally assigns versions to packages, backtracking on conflicts to find a valid dependency graph satisfying all given constraints.
- **Fork Markers**: `uv` extends PubGrub to support *fork markers* for environment markers, enabling branching the resolution state per environment.
- **Key Types**:
  - `PubGrub` crate / module: core state machine and report integration [crates/uv-resolver/src/pubgrub/report.rs:60-76]().
  - `UvDependencyProvider`: provides dependency information for packages queried by the resolver [crates/uv-resolver/src/resolver/mod.rs:47]().
- **Code References**:
  - PubGrub report generation: [crates/uv-resolver/src/pubgrub/report.rs:60-76]()
  - Dependency provider: [crates/uv-resolver/src/resolver/mod.rs:47]()

Sources: [crates/uv-resolver/src/pubgrub/report.rs:60-76](), [crates/uv-resolver/src/resolver/mod.rs:47]()

---

### Fork Markers
Fork markers represent environment conditions within dependency resolution that cause the solver to branch its state.

- **Context**: Python projects often specify dependencies that apply conditionally based on environment markers (e.g., OS, Python version). The resolver must handle multiple parallel constraint branches.
- **Implementation**: 
  - Managed using `ForkStrategy` and fork mapping structures.
  - The resolver forks constraint state when evaluating `MarkerTree` and environment requirements.
- **Effect**: This allows one lockfile to contain platform-specific constraints without splitting dependency resolution runs explicitly.
- **Code References**:
  - Resolver environment and forking options: [crates/uv-resolver/src/resolver/mod.rs:72-76]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:72-76]()

---

### Managed Python
`uv` supports *managed Python installations* separate from system Pythons.

- **Purpose**: Automatically download and manage Python interpreters from `python-build-standalone` distributions, ensuring consistent runtime environments.
- **Discovery**:
  - Searches virtual environments, managed installations, and system Python interpreters with ordering preferences.
  - Uses metadata downloaded in JSON form describing available Python versions.
- **Sysconfig Patching**: Managed Python installations are patched at `sysconfig` level to normalize paths and symbols, enabling portability and integration with `venv`.
- **Key Types**:
  - `PythonRequirement`: tracks Python version constraints [crates/uv-resolver/src/python_requirement.rs:1]() (or see re-export [crates/uv-resolver/src/lib.rs:8]()).
- **Code References**:
  - Python requirements: [crates/uv-resolver/src/python_requirement.rs:1]()

Sources: [crates/uv-resolver/src/python_requirement.rs:1]()

---

### Sysconfig Patching
The process of adjusting the Python standard `sysconfig` data within managed Python installations so paths and build-related configuration are consistent across platforms.

- **Rationale**: `python-build-standalone` Pythons embed platform-specific paths; patching enables builds and installs regardless of the host OS.
- **Implementation**:
  - The patch is applied post-extraction of the Python distribution.
  - Modifies configuration files to fix paths and metadata.
- **Code References**:
  - `uv-trampoline` and build-related configuration structures: [crates/uv-trampoline/Cargo.toml:59]()

Sources: [crates/uv-trampoline/Cargo.toml:59]()

---

### Trampolines
Trampolines are lightweight executable stubs placed in the user's PATH that forward execution to tool binaries or Python scripts without shell script overhead.

- **Purpose**: Fast, cross-platform launchers for Python tools and commands.
- **Implementation**:
  - Built via the `uv-trampoline` crate using Windows manifest embedding and lightweight binary wrappers.
- **Code Reference**:
  - `uv-trampoline` crate layout: [crates/uv-trampoline/Cargo.toml:59]()

Sources: [crates/uv-trampoline/Cargo.toml:59]()

---

### Ephemeral Environments
Temporary virtual environments automatically created to run scripts or commands with isolated dependencies.

- **Use Case**: For `uv run` or PEP 723 single-file script execution, ephemeral envs ensure dependencies are installed only for that run.
- **Lifecycle**: Created on demand in cache directories and discarded or reused as appropriate.
- **Implementation**:
  - Virtual environments created with standard venv routines and cached.
- **Code Reference**:
  - Resolver configuration and batch prefetching support: [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

Sources: [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]()

---

### Lockfile Versioning
`uv.lock` records fully resolved dependency graphs with package versions, sources, hashes, and environment compatibility.

- **Universal Resolution**: Single lockfile supports dependencies for multiple environment markers and Python versions.
- **Versioning**: Supports multiple lockfile revisions tracking features like metadata hashing and compatibility.
- **Data Structure**: Parsed/serialized via `Manifest` and resolver output structures.
- **Code Reference**:
  - Manifest definitions: [crates/uv-resolver/src/manifest.rs:1]()

Sources: [crates/uv-resolver/src/manifest.rs:1]()

---

### PEP Standards Referenced in `uv`

| PEP Number | Title | Explanation & Use in `uv` |
|---|---|---|
| 723 | Single-file scripts metadata | Enables inline dependency metadata parsing for single-file Python scripts. |
| 517 | Build system interface | `uv` supports PEP 517 for building source distributions and wheels, including the native build backend. |
| 508 | Dependency specification | Parsing and handling of `MarkerTree`, conditional dependencies, markers in requirements resolution. |
| 440 | Version identification | Parsing and matching of version specifiers like `~=`, `>=`, `<` according to PEP 440 for resolution. |
| 735 | Dependency groups | UV supports dependency groups (extras) as per PEP 735 standards in `pyproject.toml`. |
| 751 | Metadata for core Python packages | Used for packaging metadata definitions. |
| 625 | Source distribution binary formats | Supports PEP 625 standardized sdist formats via unpacking/extraction in `uv`. |

- **Code References**:
  - Version specifiers and PEP 440: [crates/uv-resolver/src/resolver/mod.rs:33-36]()
  - Dependency specifications and groups: [crates/uv-resolver/src/pubgrub/dependencies.rs:6-10]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:33-36](), [crates/uv-resolver/src/pubgrub/dependencies.rs:6-10]()

---

### Trusted Publishing
`uv` supports publishing packages with enhanced security by leveraging *trusted publishing* flows.

- **Concept**: Uses OIDC tokens from CI/CD platforms (e.g., GitHub Actions) to authenticate without static credentials.
- **Benefits**: Secure, token-based authentication with ephemeral credentials simplifies publishing automation.
- **Implementation**:
  - Authenticated with token endpoints.
  - Uploads to PyPI or alternative registries as per configured indexes.
- **Code Reference**:
  - Resolver state and error management: [crates/uv-resolver/src/error.rs:41-45]()

Sources: [crates/uv-resolver/src/error.rs:41-45]()

---

### Link Modes
`uv` supports multiple file linking modes when installing packages or files into site-packages.

- **Modes**:
  - `hardlink`: Hardlink files to reduce space, failing if unsupported.
  - `reflink`: Create copy-on-write reflinks if supported by filesystem.
  - `copy`: Physically copy files.
- **Selection**: Configurable globally or per environment to optimize performance and compatibility.
- **Code Reference**:
  - Link mode configurations in test settings: [crates/uv/tests/sync/show_settings.rs:14-17]()

Sources: [crates/uv/tests/sync/show_settings.rs:14-17]()

---

### Workspaces
`uv` supports *Cargo-style* workspace layouts.

- **Purpose**: Manage multiple interlinked Python projects/repositories under one root with unified configuration and lockfile.
- **Discovery**: Members discovered by traversing directory trees and reading `pyproject.toml` files.
- **Features**:
  - Shared dependency graph and resolution.
- **Code Reference**:
  - Workspace member tracking in resolver state: [crates/uv-resolver/src/resolver/mod.rs:148]()

Sources: [crates/uv-resolver/src/resolver/mod.rs:148]()

---

### Dependency Groups
Defined per PEP 735 and implemented in `uv` to allow grouping dependencies logically (e.g., `dev`, `test`, `docs`).

- **Allows**:
  - Selective installation of dependency subsets.
  - Managing extras and optional features.
- **Implementation**:
  - Configured in `pyproject.toml` or `uv.toml`.
  - Represented internally via requirement scopes and dependency edge sources.
- **Code Reference**:
  - Dependency source scopes: [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]()

Sources: [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]()

---

### Preview Features
Experimental or in-development features gated behind preview flags.

- **Enabling**: Via CLI flags, environment variables, or config files.
- **Global Control**: Managed by the `PreviewFeature` bitflags enum within the `uv-preview` crate.
- **Code Reference**:
  - Preview initialization and feature checking: [crates/uv-preview/src/lib.rs:50-74]()

Sources: [crates/uv-preview/src/lib.rs:50-74]()

---

## System Architecture Diagrams

### CLI to Core Resolution Stack Diagram
"CLI to Core Resolution Stack"
```mermaid
graph TD
    subgraph "CLI Layer"
        uv_cli["uv_cli"]
    end

    subgraph "Resolver Engine"
        resolver["uv_resolver::Resolver"]
        state["uv_resolver::ResolverState"]
        batch["uv_resolver::BatchPrefetcher"]
    end

    subgraph "Core Algorithms"
        pubgrub["PubGrub SAT Solver"]
        provider["uv_resolver::UvDependencyProvider"]
    end

    uv_cli --> resolver
    resolver --> state
    state --> batch
    state --> pubgrub
    pubgrub --> provider
```
Sources: [crates/uv-resolver/src/resolver/mod.rs:120-161](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:43-50]()

---

### Preview Feature Gating Flow Diagram
"Preview Feature Gating Flow"
```mermaid
graph LR
    subgraph "Configuration Input"
        env_var["Environment / CLI Flag"]
    end

    subgraph "uv-preview Crate"
        set_fn["uv_preview::set"]
        get_fn["uv_preview::get"]
        is_enabled["uv_preview::is_enabled"]
    end

    subgraph "Feature Evaluation"
        feature_flag["PreviewFeature"]
    end

    env_var --> set_fn
    set_fn --> get_fn
    get_fn --> is_enabled
    is_enabled --> feature_flag
```
Sources: [crates/uv-preview/src/lib.rs:50-136]()

---

## Summary Table of Terms

| Term | Definition | Code Reference |
|---|---|---|
| **PubGrub** | SAT-solving dependency resolver algorithm used to resolve package versions. | [crates/uv-resolver/src/pubgrub/report.rs:60-76]() |
| **Universal Resolution** | Single lockfile resolution across all environment markers and Python versions. | [crates/uv-resolver/src/lib.rs:15]() |
| **Fork Markers** | Environment markers that cause resolver to fork states, handling conditional dependencies. | [crates/uv-resolver/src/resolver/mod.rs:72-76]() |
| **Managed Python** | Automatically downloaded and managed Python installations from python-build-standalone. | [crates/uv-resolver/src/python_requirement.rs:1]() |
| **Sysconfig Patching** | Patching of sysconfig data in managed Python interpreters to support cross-platform usage. | [crates/uv-trampoline/Cargo.toml:59]() |
| **Trampolines** | Lightweight binary stubs to invoke tools quickly and portably. | [crates/uv-trampoline/Cargo.toml:59]() |
| **Ephemeral Environments** | Temporary virtual environments auto-created for script execution or `uv run`. | [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49]() |
| **Lockfile Versioning** | Versioned lockfiles storing fully resolved dependency graphs for all environments. | [crates/uv-resolver/src/manifest.rs:1]() |
| **PEP 723** | Single-file Python script inline dependency metadata standard. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 517** | Python build system interface standard supported by uv-native backend. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 508** | Dependency specification with environment markers. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 440** | Python versions and specifier parsing. | [crates/uv-resolver/src/resolver/mod.rs:33-36]() |
| **PEP 735** | Dependency groups (extras) in pyproject.toml. | [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]() |
| **Trusted Publishing** | Auth flow using OIDC tokens from CI/CD for package registry uploading without static creds. | [crates/uv-resolver/src/error.rs:41-45]() |
| **Link Modes** | File linking modes for installs: hardlink, reflink, copy. | [crates/uv/tests/sync/show_settings.rs:14-17]() |
| **Workspaces** | Cargo-style multi-package management under a single lockfile and root config. | [crates/uv-resolver/src/resolver/mod.rs:148]() |
| **Dependency Groups** | Logical groupings of dependencies for selective installation or features. | [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30]() |
| **Preview Features** | Opt-in experimental features gated by preview flags. | [crates/uv-preview/src/lib.rs:50-74]() |

Sources: [crates/uv-resolver/src/pubgrub/report.rs:60-76](), [crates/uv-resolver/src/lib.rs:15](), [crates/uv-resolver/src/resolver/mod.rs:72-148](), [crates/uv-resolver/src/python_requirement.rs:1](), [crates/uv-trampoline/Cargo.toml:59](), [crates/uv-resolver/src/resolver/batch_prefetch.rs:36-49](), [crates/uv-resolver/src/manifest.rs:1](), [crates/uv-resolver/src/pubgrub/dependencies.rs:16-30](), [crates/uv-resolver/src/error.rs:41-45](), [crates/uv/tests/sync/show_settings.rs:14-17](), [crates/uv-preview/src/lib.rs:50-74]()