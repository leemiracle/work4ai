<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page Nix, Devcontainer, and Developer Tooling · fetched 2026-11-17 -->

# Nix, Devcontainer, and Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/data/gateway_status_map.csv](.github/data/gateway_status_map.csv)
- [.github/workflows/CI-pr.yml](.github/workflows/CI-pr.yml)
- [.github/workflows/CI-push.yml](.github/workflows/CI-push.yml)
- [.github/workflows/cypress-tests-runner.yml](.github/workflows/cypress-tests-runner.yml)
- [.github/workflows/hotfix-pr-check.yml](.github/workflows/hotfix-pr-check.yml)
- [.github/workflows/migration-check.yaml](.github/workflows/migration-check.yaml)
- [.github/workflows/postman-collection-runner.yml](.github/workflows/postman-collection-runner.yml)
- [.github/workflows/pr-convention-checks.yml](.github/workflows/pr-convention-checks.yml)
- [.github/workflows/pr-title-spell-check.yml](.github/workflows/pr-title-spell-check.yml)
- [.github/workflows/validate-openapi-spec.yml](.github/workflows/validate-openapi-spec.yml)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docker-compose-development.yml](docker-compose-development.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/migration-runner.Dockerfile](docker/migration-runner.Dockerfile)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/building_docker_images.md](docs/building_docker_images.md)
- [docs/one_click_setup.md](docs/one_click_setup.md)
- [docs/try_local_system.md](docs/try_local_system.md)
- [justfile](justfile)
- [scripts/create_default_user.sh](scripts/create_default_user.sh)
- [scripts/execute_cypress.sh](scripts/execute_cypress.sh)
- [scripts/migration_runner_entrypoint.sh](scripts/migration_runner_entrypoint.sh)
- [scripts/notify_scarf.sh](scripts/notify_scarf.sh)
- [scripts/poststart_hook.sh](scripts/poststart_hook.sh)
- [scripts/prestart_hook.sh](scripts/prestart_hook.sh)
- [scripts/seed_superposition.sh](scripts/seed_superposition.sh)
- [scripts/setup.sh](scripts/setup.sh)

</details>



This page documents the infrastructure and tooling used to standardize the HyperSwitch development environment. HyperSwitch leverages Nix for reproducible builds, Devcontainers for container-based development, a suite of Nix modules to manage Rust toolchains and background services, and a robust `justfile` command runner [docs/try_local_system.md:105-160](), [justfile:1-165]().

## Environment Standardization Strategy

HyperSwitch provides multiple entry points for developers to set up their environment, ranging from automated Docker-based setups to high-fidelity Nix-based development shells. The strategy focuses on reproducibility, ensuring that every developer and CI environment uses identical tool versions.

### High-Level Tooling Architecture

The following diagram illustrates the relationship between the various tooling components, target development environments, and their underlying code entities.

**Tooling to Environment Mapping**

```mermaid
graph TD
    subgraph "Source_Space"
        A["flake.nix"]
        B[".devcontainer/devcontainer.json"]
        C["justfile"]
        D["docker-compose.yml"]
    end

    subgraph "Developer_Environments"
        E["Nix_Shell_Local_WSL2"]
        F["VS_Code_Devcontainer"]
        G["Docker_Compose_Environment"]
    end

    A -->|"inputs.nixos-unified"| E
    B -->|"Mounts_Source"| F
    C -->|"Orchestrates_Tasks"| G
    D -->|"Defines_Services"| G
    
    subgraph "Code_Entities"
        C1["docs/try_local_system.md:105-160"]
        C2[".devcontainer/devcontainer.json"]
        C3["justfile:1-165"]
        C4["docker-compose.yml:1-150"]
    end
    
    A --- C1
    B --- C2
    C --- C3
    D --- C4
```
Sources: [docs/try_local_system.md:105-160](), [justfile:1-165](), [docker-compose.yml:1-150]()

## Nix Development Environment

HyperSwitch uses Nix flakes to provide a consistent and reproducible setup across macOS, Linux, and WSL2. The configuration is centralized in `flake.nix`, which utilizes `nixos-unified` to modularize the flake logic [docs/try_local_system.md:133-134]().

### Nix Modules and Inputs
The flake infrastructure is built on several key inputs defined in `flake.nix` [docs/try_local_system.md:105-160]():
*   **rust-flake**: Manages the Rust toolchain and builds.
*   **services-flake**: Provides definitions for running external services like PostgreSQL or Redis.
*   **process-compose-flake**: Orchestrates background processes within the Nix environment.
*   **git-hooks**: Manages pre-commit hooks via Nix.

### Development Shells
HyperSwitch offers distinct Nix shells tailored for different development and testing activities [docs/try_local_system.md:137-159]():

| Shell Name | Command | Purpose |
|:---|:---|:---|
| **Default Shell** | `nix develop` | Minimal shell for compiling and running the server. Includes `diesel-cli`, `just`, and MSRV Rust [docs/try_local_system.md:141-145](). |
| **Development Shell** | `nix develop .#dev` | Active development shell. Includes `clippy` checks, OpenAPI validation, and the latest Rust [docs/try_local_system.md:147-151](). |
| **QA Shell** | `nix develop .#qa` | Quality Assurance shell. Extends the default with tools specifically for `Cypress` tests [docs/try_local_system.md:153-159](). |

Sources: [docs/try_local_system.md:105-160]()

## Docker and Devcontainer Tooling

For developers who prefer containerized workflows, HyperSwitch provides `docker-compose` topologies and VS Code Devcontainer support.

### Development Topology
The `docker-compose` topologies define service orchestrations for databases, cache layers, and auxiliary services (such as PostgreSQL and Redis) [docker-compose.yml:27-58](), [docker-compose-development.yml:16-46](). The `migration_runner` service is responsible for applying database migrations using `diesel-cli` and `just` [docker-compose.yml:59-79](), [docker-compose-development.yml:48-65]().

**Service Orchestration Flow**

```mermaid
graph TD
    subgraph "External_Dependencies"
        PG["pg (PostgreSQL)"]
        RD["redis-standalone (Redis)"]
        SP["superposition (Configuration Service)"]
    end

    subgraph "Init_Jobs"
        MR["migration_runner"]
        SP_INIT["superposition-init"]
    end

    subgraph "Application"
        HS["hyperswitch-server"]
        HP["hyperswitch-producer"]
        HC["hyperswitch-consumer"]
        HD["hyperswitch-drainer"]
    end

    PG --> MR
    PG --> HS
    RD --> SP
    RD --> HS
    MR --> HS
    SP --> SP_INIT
    SP_INIT --> HS
    HS --> HP
    HS --> HC
    HS --> HD
    
    subgraph "Code_Entities"
        E_PG["docker-compose.yml:27-45"]
        E_RD["docker-compose.yml:46-58"]
        E_MR["docker-compose.yml:59-79"]
        E_SP["docker-compose.yml:80-92"]
        E_SP_INIT["docker-compose.yml:93-110"]
        E_HS["docker-compose.yml:122-150"]
        E_HP["docker-compose.yml:151-168"]
        E_HC["docker-compose.yml:169-192"]
        E_HD["docker-compose.yml:193-211"]
    end

    PG --- E_PG
    RD --- E_RD
    MR --- E_MR
    SP --- E_SP
    SP_INIT --- E_SP_INIT
    HS --- E_HS
    HP --- E_HP
    HC --- E_HC
    HD --- E_HD
```
Sources: [docker-compose.yml:27-211](), [docker-compose-development.yml:16-208]()

## Justfile Developer Workflow

The `justfile` defines a set of convenient commands for common development tasks, streamlining the workflow for Rust projects [justfile:1-165](). It acts as a command runner, similar to a `Makefile`, but specifically designed for project-local commands.

### Core Commands

The `justfile` provides recipes for formatting, checking, building, and running the HyperSwitch codebase.

| Command | Description |
|:---|:---|
| `just list` | Lists all available `just` commands [justfile:2-3](). |
| `just fmt` | Runs `cargo +nightly fmt --all` to format the code [justfile:7-9](). |
| `just clippy [redis_interface_backend]` | Runs `cargo clippy` with feature flags to check for common mistakes. Supports `redis-rs` (default) or `fred` backends [justfile:16-36](). |
| `just clippy_v2 [redis_interface_backend]` | Runs `cargo clippy` for v2 features, excluding v1-only features like `deja` [justfile:39-55](). |
| `just check [redis_interface_backend]` | Performs a `cargo check` with feature flags [justfile:109-125](). |
| `just check_v2 [redis_interface_backend]` | Performs a `cargo check` for v2 features [justfile:58-72](). |
| `just build` | Builds the project binaries [justfile:130-131](). |
| `just build-release` | Builds optimized release binaries [justfile:136-137](). |
| `just run` | Runs the server [justfile:142-143](). |
| `just run_v2 [redis_interface_backend]` | Runs the server with v2 features enabled [justfile:92-106](). |
| `just doc` | Generates documentation for the project [justfile:150-151](). |
| `just euclid-wasm` | Builds the `euclid_wasm` crate as a WebAssembly module [justfile:156-162](). |

### Migration Commands

The `justfile` includes commands for managing database migrations using `diesel-cli`, used in both local development and CI pipelines [justfile:1-165](), [.github/workflows/migration-check.yaml:65-87]().

**Justfile Workflow Diagram**

```mermaid
graph TD
    A[Developer_Action] --> B{just_Command};

    subgraph "Code_Checks"
        B -- "just fmt" --> C[cargo_fmt];
        B -- "just clippy" --> D[cargo_clippy_v1];
        B -- "just clippy_v2" --> E[cargo_clippy_v2];
        B -- "just check" --> F[cargo_check_v1];
        B -- "just check_v2" --> G[cargo_check_v2];
    end

    subgraph "Build_&_Run"
        B -- "just build" --> H[cargo_build];
        B -- "just build-release" --> I[cargo_build_release];
        B -- "just run" --> J[cargo_run_v1];
        B -- "just run_v2" --> K[cargo_run_v2];
    end

    subgraph "Code_Entities"
        C_Ent["justfile:7-9"]
        D_Ent["justfile:20-36"]
        H_Ent["justfile:130-131"]
    end

    C --- C_Ent
    D --- D_Ent
    H --- H_Ent
```
Sources: [justfile:1-165](), [.github/workflows/migration-check.yaml:1-87]()

## Testing Infrastructure Tools

HyperSwitch includes specialized tooling for automated testing and test execution scripts, such as parallel Cypress test execution and CI workflows [scripts/execute_cypress.sh:1-235](), [.github/workflows/cypress-tests-runner.yml:1-176]().

### Cypress Execution Scripts
The `scripts/execute_cypress.sh` script manages parallel execution of Cypress test suites across multiple connectors, handling Virtual Framebuffers (`Xvfb`), job logging, and failure collection [scripts/execute_cypress.sh:1-235](). The `cypress-tests-runner.yml` GitHub Actions workflow orchestrates these tests, including steps for installing Node.js, Cypress dependencies, and running formatting/linting checks [ .github/workflows/cypress-tests-runner.yml:70-91](). It also includes a `build-hyperswitch` job to compile the server before running Cypress tests [ .github/workflows/cypress-tests-runner.yml:144-176]().

Sources: [scripts/execute_cypress.sh:1-235](), [.github/workflows/cypress-tests-runner.yml:1-176]()

## Project Configuration & Exclusions

Standard developer environment files and project-specific exclusions are managed via `.gitignore` and `.dockerignore`.

*   **Nix Artifacts**: `result*` and Nix service data in `/data` are ignored.
*   **Environment Files**: `.env`, `.envrc`, and `.direnv` are excluded from version control to allow local overrides.
*   **Build Caches**: Cargo `target/` and `debug/` directories are ignored.
*   **IDE Configs**: JetBrains `.idea/` and VS Code `.vscode/` (except specific JSONs) are excluded.

Sources: []()

---

