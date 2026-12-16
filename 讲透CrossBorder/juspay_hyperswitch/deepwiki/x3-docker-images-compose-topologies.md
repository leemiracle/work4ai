<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · extra page Docker Images & Compose Topologies · fetched 2026-11-17 -->

# Docker Images & Compose Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [crates/connector_configs/Cargo.toml](crates/connector_configs/Cargo.toml)
- [crates/euclid/Cargo.toml](crates/euclid/Cargo.toml)
- [crates/euclid/src/dssa/analyzer.rs](crates/euclid/src/dssa/analyzer.rs)
- [crates/euclid/src/dssa/truth.rs](crates/euclid/src/dssa/truth.rs)
- [crates/euclid_wasm/Cargo.toml](crates/euclid_wasm/Cargo.toml)
- [crates/external_services/src/email.rs](crates/external_services/src/email.rs)
- [crates/external_services/src/email/no_email.rs](crates/external_services/src/email/no_email.rs)
- [crates/external_services/src/email/ses.rs](crates/external_services/src/email/ses.rs)
- [crates/external_services/src/email/smtp.rs](crates/external_services/src/email/smtp.rs)
- [crates/hyperswitch_constraint_graph/Cargo.toml](crates/hyperswitch_constraint_graph/Cargo.toml)
- [crates/hyperswitch_constraint_graph/src/builder.rs](crates/hyperswitch_constraint_graph/src/builder.rs)
- [crates/hyperswitch_constraint_graph/src/graph.rs](crates/hyperswitch_constraint_graph/src/graph.rs)
- [crates/hyperswitch_constraint_graph/src/lib.rs](crates/hyperswitch_constraint_graph/src/lib.rs)
- [crates/hyperswitch_constraint_graph/src/types.rs](crates/hyperswitch_constraint_graph/src/types.rs)
- [crates/kgraph_utils/Cargo.toml](crates/kgraph_utils/Cargo.toml)
- [crates/kgraph_utils/src/error.rs](crates/kgraph_utils/src/error.rs)
- [docker-compose-development.yml](docker-compose-development.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/migration-runner.Dockerfile](docker/migration-runner.Dockerfile)
- [docker/wasm-build.Dockerfile](docker/wasm-build.Dockerfile)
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



This page documents the containerized architecture, Dockerfiles, Docker Compose topologies, configuration parameters, feature flags, and local deployment workflows for HyperSwitch. It serves as a technical reference for running and building the application components via container engines.

## Docker Architecture

The HyperSwitch codebase utilizes multi-stage Dockerfiles and container orchestration setups to provide consistent runtime environments across local development and production. The compilation process can be parameterized via environment variables and Cargo feature flags.

### The Multi-Stage Dockerfile & Development Compilation
Production deployment images (tagged as `standalone`) handle the ahead-of-time compilation of Rust binaries. In local development topologies (`docker-compose-development.yml`), container builds leverage an inline Dockerfile or base Rust images to bootstrap the compilation workspace [docker-compose-development.yml:100-105]().

1.  **Builder Environment**: Uses `rust:latest` as the base builder image, installing necessary compilation prerequisites like `protobuf-compiler` for gRPC and schema definitions, alongside development tools such as `rustfmt` and `clippy` [docker-compose-development.yml:102-105]().
2.  **Compilation & Binaries**: Build commands compile specialized crates into distinct executable binaries:
    *   `router`: The primary API and payment orchestration server [docker-compose.yml:122-125]().
    *   `scheduler`: The background worker responsible for asynchronous job management [docker-compose.yml:151-154]().
    *   `drainer`: The data synchronization service that flushes Redis key-value streams into PostgreSQL [docker-compose.yml:193-196]().
3.  **Release Images**: Minimalist runtime containers (e.g., `hyperswitch-router:standalone`) strip away heavy build toolchains, packaging only the compiled binary and targeted config files [docker-compose.yml:123-132]().

Sources: [docker-compose.yml:122-205](), [docker-compose-development.yml:99-208]()

### Image Entrypoints and Binaries
HyperSwitch runs various service profiles from the shared codebase by invoking specific binaries with dedicated command-line arguments and runtime environments:
*   **Router Service**: Invokes `/local/bin/router` with the configuration flag `-f /local/config/docker_compose.toml` [docker-compose.yml:125]().
*   **Scheduler Producer**: Invokes `/local/bin/scheduler` with `SCHEDULER_FLOW=producer` to queue pending tasks [docker-compose.yml:151-162]().
*   **Scheduler Consumer**: Invokes `/local/bin/scheduler` with `SCHEDULER_FLOW=consumer` to execute queued jobs [docker-compose.yml:169-180]().
*   **Drainer Service**: Invokes `/local/bin/drainer -f /local/config/docker_compose.toml` to migrate cached KV data [docker-compose.yml:193-196]().

Sources: [docker-compose.yml:122-205](), [docker-compose-development.yml:99-208]()

## Configuration and Feature Flags

Container behavior is governed by configuration profiles mounted via the `-f` flag, with `config/docker_compose.toml` acting as the default template for Docker environments.

### Key Docker Environment Variables
| Setting | Description | File Citation |
|:---|:---|:---|
| `DATABASE_URL` | PostgreSQL connection endpoint | [docker-compose.yml:78]() |
| `REDIS_URL` | Redis instance endpoint for caching and stream storage | [docker-compose.yml:88]() |
| `SUPERPOSITION_URL` | Dynamic configuration service endpoint | [docker-compose.yml:104]() |
| `SCHEDULER_FLOW` | Toggles background worker roles (`producer` or `consumer`) | [docker-compose.yml:162]() |

### Build Arguments and Cargo Features
During CI pipelines and container builds, compilation features adjust module availability:
*   `vergen`: Embeds git hash and build timestamp metadata into the binary.
*   `full_kv`: Activates high-throughput key-value persistence paths and enables the `drainer` service [docker-compose.yml:202]().
*   `payouts`: Enables payout processing workflows [crates/euclid_wasm/Cargo.toml:18]().
*   `dummy_connector`: Compiles mock connectors for validation testing [crates/euclid_wasm/Cargo.toml:15]().

Sources: [docker-compose.yml:1-250](), [crates/euclid_wasm/Cargo.toml:12-20]()

## Docker Compose Topologies

HyperSwitch maintains distinct compose files (`docker-compose.yml` and `docker-compose-development.yml`) to support modular profiles via `scripts/setup.sh` [scripts/setup.sh:60-72]().

### 1. Standard Topology (Default)
Enables baseline API testing infrastructure:
*   `hyperswitch-server`: The core application server [docker-compose.yml:122]().
*   `pg`: PostgreSQL database instance configured with `hyperswitch_db` [docker-compose.yml:27-38]().
*   `redis-standalone`: Standalone Redis instance [docker-compose.yml:46-58]().
*   `superposition`: Dynamic configuration manager [docker-compose.yml:80-92]().
*   `migration_runner`: Ephemeral container executing database migrations via `just migrate` [docker-compose.yml:59-70]().

### 2. Scheduler & Background Tasks
Invoked via the `scheduler` profile, adding process trackers:
*   `hyperswitch-producer` [docker-compose.yml:151-162]()
*   `hyperswitch-consumer` [docker-compose.yml:169-180]()

### 3. Full KV & Analytics
Invoked via the `full_kv` profile:
*   `hyperswitch-drainer` [docker-compose.yml:193-205]()

### 4. Development Topology
`docker-compose-development.yml` mounts local source files into `/app`, utilizing persistent Cargo volumes (`cargo_cache`, `router_build_cache`) to speed up incremental compiles [docker-compose-development.yml:113-118]().

### System Component Interaction & Startup Sequence
```mermaid
graph TD
    subgraph "External_Dependencies"
        pg["pg (PostgreSQL)"]
        redis_standalone["redis-standalone (Redis)"]
        superposition["superposition (Config Service)"]
    end

    subgraph "Initialization"
        prestart_hook["prestart-hook (scripts/prestart_hook.sh)"]
        migration_runner["migration_runner (diesel migrate)"]
        superposition_init["superposition-init (scripts/seed_superposition.sh)"]
    end

    subgraph "Core_Services"
        hyperswitch_server["hyperswitch-server (Router)"]
        hyperswitch_web["hyperswitch-web (SDK)"]
        hyperswitch_control_center["hyperswitch-control-center (Dashboard)"]
    end

    subgraph "Background_Workers"
        hyperswitch_producer["hyperswitch-producer (Scheduler Producer)"]
        hyperswitch_consumer["hyperswitch-consumer (Scheduler Consumer)"]
        hyperswitch_drainer["hyperswitch-drainer (Drainer)"]
    end

    prestart_hook --> pg
    prestart_hook --> redis_standalone
    pg --> migration_runner
    redis_standalone --> superposition
    migration_runner --> hyperswitch_server
    superposition_init --> hyperswitch_server
    superposition --> superposition_init
    hyperswitch_server --> hyperswitch_web
    hyperswitch_server --> hyperswitch_control_center
    hyperswitch_server --> hyperswitch_consumer
    hyperswitch_consumer --> hyperswitch_producer
    hyperswitch_server --> hyperswitch_drainer
```
Sources: [docker-compose.yml:11-250](), [docker-compose-development.yml:16-208]()

## Local Setup Workflow

1.  **Pre-start Hook**: `scripts/prestart_hook.sh` checks setup flags prior to container deployment [scripts/prestart_hook.sh:1-10]().
2.  **Health Probes**: `hyperswitch-server` exposes `/health` [docker-compose.yml:145](), while background workers verify process loops [docker-compose.yml:187]().
3.  **Post-start Hook**: `scripts/poststart_hook.sh` executes after services are healthy, reporting deployment status [scripts/poststart_hook.sh:1-72]().

### Mapping Code Binaries to Runtime Containers
```mermaid
graph LR
    subgraph "Codebase_Binaries"
        router_bin["router (crates/router/src/bin/router.rs)"]
        scheduler_bin["scheduler (crates/router/src/bin/scheduler.rs)"]
        drainer_bin["drainer (crates/drainer/src/main.rs)"]
    end

    subgraph "Entrypoint_Logic"
        P_FLOW["SCHEDULER_FLOW=producer"]
        C_FLOW["SCHEDULER_FLOW=consumer"]
    end

    subgraph "Runtime_Containers"
        C_ROUTER["hyperswitch-server"]
        C_PROD["hyperswitch-producer"]
        C_CONS["hyperswitch-consumer"]
        C_DRAIN["hyperswitch-drainer"]
    end

    router_bin --> C_ROUTER
    scheduler_bin --> P_FLOW --> C_PROD
    scheduler_bin --> C_FLOW --> C_CONS
    drainer_bin --> C_DRAIN
```
Sources: [docker-compose-development.yml:106-187](), [docker-compose.yml:122-196]()

## Nix & Developer Tooling

For environments avoiding Docker, HyperSwitch offers a Nix flake configuration [docs/try_local_system.md:105-135]().

*   **Nix Shells**: Available via `nix develop`:
    *   `hyperswitch-shell`: Minimal compilation shell [docs/try_local_system.md:140-145]().
    *   `hyperswitch-dev-shell`: Includes `clippy` and OpenAPI validation tools [docs/try_local_system.md:147-152]().
    *   `hyperswitch-qa-shell`: Includes Cypress test runners [docs/try_local_system.md:154-159]().
*   **External Services**: Launched using `nix run .#ext-services` via `process-compose` [docs/try_local_system.md:115-131]().

Sources: [docs/try_local_system.md:105-160]()

---

