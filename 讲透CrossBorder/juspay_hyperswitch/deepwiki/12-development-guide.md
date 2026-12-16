<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 12 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docker-compose-development.yml](docker-compose-development.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/migration-runner.Dockerfile](docker/migration-runner.Dockerfile)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/building_docker_images.md](docs/building_docker_images.md)
- [docs/one_click_setup.md](docs/one_click_setup.md)
- [docs/try_local_system.md](docs/try_local_system.md)
- [scripts/create_default_user.sh](scripts/create_default_user.sh)
- [scripts/migration_runner_entrypoint.sh](scripts/migration_runner_entrypoint.sh)
- [scripts/notify_scarf.sh](scripts/notify_scarf.sh)
- [scripts/poststart_hook.sh](scripts/poststart_hook.sh)
- [scripts/prestart_hook.sh](scripts/prestart_hook.sh)
- [scripts/seed_superposition.sh](scripts/seed_superposition.sh)
- [scripts/setup.sh](scripts/setup.sh)

</details>



This guide provides practical information for developers working on the Hyperswitch codebase. It covers environment setup, configuration management, common development workflows, and testing practices. This page serves as an entry point to more detailed development topics.

Sources: [docs/try_local_system.md:1-10](), [docs/CONTRIBUTING.md:1-15]()

---

## Configuration Architecture

Hyperswitch uses a layered configuration system with environment-specific TOML files. The configuration is structured to support multiple deployment environments while maintaining secure secrets management.

### Configuration File Hierarchy

```mermaid
graph TB
    subgraph "Configuration Sources (Natural Language Space)"
        ConfigExample["config.example.toml<br/>Template with all options"]
        Development["development.toml<br/>Local development"]
        DockerCompose["docker_compose.toml<br/>Docker environment"]
        Production["deployments/production.toml<br/>Production environment"]
    end
    
    subgraph "Connector Configs"
        ConnDev["connector_configs/toml/development.toml<br/>Payment method configs"]
        ConnProd["connector_configs/toml/production.toml"]
    end
    
    subgraph "Runtime Loading (Code Entity Space)"
        CmdLineConf["CmdLineConf struct<br/>--config-path argument"]
        SettingsStruct["Settings struct<br/>Parsed configuration"]
        RouterConfigs["crates/router/src/configs"]
    end
    
    ConfigExample -.->|Reference| Development
    ConfigExample -.->|Reference| DockerCompose
    
    Development --> CmdLineConf
    DockerCompose --> CmdLineConf
    Production --> CmdLineConf
    
    CmdLineConf --> SettingsStruct
    RouterConfigs --> SettingsStruct
    
    ConnDev --> SettingsStruct
    ConnProd --> SettingsStruct

    style SettingsStruct fill:none
    style ConfigExample fill:none
```
*Figure 1: Configuration file hierarchy bridging natural language definitions to runtime settings.*

Sources: [docs/try_local_system.md:47-51](), [docker-compose.yml:125-125]()

### Key Configuration Sections

Major configuration sections include server settings, database credentials, and external service integrations defined in files under the `config/` directory [docs/CONTRIBUTING.md:88-88]().

| Section | Purpose | Code Entity |
|---------|---------|-------------|
| `server` | HTTP server settings | `router::configs::settings::Server` |
| `master_database` | PostgreSQL primary database | `router::configs::settings::Database` |
| `redis` | Redis cache and session store | `redis_interface::RedisSettings` |

Sources: [docs/try_local_system.md:76-80](), [docker-compose.yml:76-78]()

---

## Development Environment Setup

Hyperswitch supports multiple setup methods including Docker, Nix, and native Rust environments. The `scripts/setup.sh` script provides a automated entry point for Docker-based environments [scripts/setup.sh:127-128]().

### Local Setup Options

```mermaid
graph TD
    Start["Start Setup"] --> Docker["Docker Compose<br/>scripts/setup.sh"]
    Start --> Native["Native Rust<br/>cargo run"]
    Start --> Nix["Nix Flakes<br/>nix develop"]

    Docker -->|"Profile: Standard"| AppCC["App Server + Control Center"]
    Docker -->|"Profile: Full"| AppMon["App + Monitoring + Schedulers"]
    
    Native --> DBSetup["PostgreSQL + Redis Setup"]
    Native --> CargoRun["cargo run --bin router"]

    Nix --> ShellDefault["hyperswitch-shell<br/>Minimal runtime"]
    Nix --> ShellDev["hyperswitch-dev-shell<br/>Tools + Clippy"]

    subgraph "Code Entities (Code Entity Space)"
        setup_sh["scripts/setup.sh"]
        router_bin["crates/router"]
        drainer_bin["crates/drainer"]
        scheduler_bin["crates/scheduler"]
        docker_yml["docker-compose.yml"]
        flake_nix["flake.nix"]
    end

    Docker --- setup_sh
    Native --- router_bin
    AppMon --- drainer_bin
    AppMon --- scheduler_bin
    Docker --- docker_yml
    Nix --- flake_nix
```
*Figure 2: Setup execution mapping to underlying service binaries and container configurations.*

Sources: [README.md:94-115](), [docs/try_local_system.md:132-160](), [docker-compose.yml:122-196]()

---

## Practical Guides & Development Tasks

For detailed step-by-step instructions on common development workflows, refer to the child pages listed below:

### [Adding a New Connector](#12.1)
Step-by-step guidance utilizing the connector generation script (`add_connector.sh`), file modifications across the `crates/router` crate, and completing the integration checklist.

Sources: [docs/CONTRIBUTING.md:89-89]()

### [Local Development Setup](#12.2)
Comprehensive instructions for local environment configuration, Docker setup topologies [docker-compose.yml:1-241](), observability stacks, and Nix flakes (`flake.nix`).
- For Docker details, see [Docker Images & Compose Topologies](#12.2.1).
- For tracing and metrics, see [Observability & Monitoring (Grafana/Loki/Tempo/OTEL)](#12.2.2).
- For developer environments, see [Nix, Devcontainer, and Developer Tooling](#12.2.3).

Sources: [docs/try_local_system.md:105-160](), [docker-compose.yml:1-10]()

### [Implementing New Payment Flows](#12.3)
Guide for extending the payment engine within `crates/router` to support novel payment operations, states, and feature traits.

Sources: [docs/CONTRIBUTING.md:101-101]()

### [Working with RouterData](#12.4)
Practical patterns for constructing, mutating, and transforming `RouterData` instances as they flow through the connector pipeline.

Sources: [docs/CONTRIBUTING.md:95-95]()

### [Subscriptions & Billing](#12.5)
Documentation covering subscription lifecycles, invoice generation, billing processor integrations, and recurring schedule processing.

Sources: [README.md:72-74]()

### [Relay API](#12.6)
Overview of the Relay API designed for handling cross-connector operations and managing relay records throughout their lifecycle.

Sources: [README.md:61-63]()

### [Payment Methods Microservice (Modular Architecture)](#12.7)
Architecture details for the standalone `payment_methods` crate, controller traits, and v1/v2 compatibility layers.

Sources: [README.md:61-63]()

### [Payment Links & Hosted Pages](#12.8)
Details on the `payment_link` crate, template rendering, and frontend status page integration for hosted payment experiences.

Sources: [README.md:88-90]()

---

## Testing & Quality Assurance

Developers should validate code changes locally before opening pull requests.

| Tool | Command | Purpose |
|------|---------|---------|
| `rustfmt` | `cargo +nightly fmt --all` | Code formatting [.github/PULL_REQUEST_TEMPLATE.md:53-53]() |
| `clippy` | `cargo clippy` | Static code analysis and linting [docker-compose-development.yml:105-105]() |
| `Nix Services` | `nix run .#ext-services` | Manage external dependencies (PostgreSQL, Redis, Superposition) [docs/try_local_system.md:122-122]() |
| `Health Check` | `curl http://localhost:8080/health` | Verify server liveness [docker-compose.yml:145-145]() |
| `Config Seed` | `scripts/seed_superposition.sh` | Initialize configuration database [scripts/seed_superposition.sh:1-12]() |

Sources: [docs/try_local_system.md:121-125](), [docker-compose.yml:144-149](), [.github/PULL_REQUEST_TEMPLATE.md:53-56](), [scripts/seed_superposition.sh:1-12]()

---

