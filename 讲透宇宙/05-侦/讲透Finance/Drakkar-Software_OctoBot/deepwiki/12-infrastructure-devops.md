<!-- source: DeepWiki mcp.deepwiki.com · repo Drakkar-Software/OctoBot · page 12 Infrastructure & DevOps · fetched 2026-11-12 -->

# Infrastructure & DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [docker-compose.https.yml](docker-compose.https.yml)
- [docker-compose.yml](docker-compose.yml)
- [docker/README.md](docker/README.md)
- [docker/docker-entrypoint.sh](docker/docker-entrypoint.sh)
- [docker/tunnel.sh](docker/tunnel.sh)
- [octobot/community/wallet_backend/errors.py](octobot/community/wallet_backend/errors.py)
- [octobot/community/wallet_backend/wallet_storage.py](octobot/community/wallet_backend/wallet_storage.py)
- [packages/README.md](packages/README.md)
- [packages/services/octobot_services/enums.py](packages/services/octobot_services/enums.py)
- [packages/sync/tests/test_integration_cap_sync.py](packages/sync/tests/test_integration_cap_sync.py)
- [packages/sync/tests/test_integration_product_signals_server.py](packages/sync/tests/test_integration_product_signals_server.py)
- [pants-plugins/python_plugins/__init__.py](pants-plugins/python_plugins/__init__.py)
- [pants.toml](pants.toml)

</details>



This section provides a high-level overview of the infrastructure, automation, and deployment mechanisms that support OctoBot. The project utilizes modern DevOps practices, including a multi-stage CI/CD pipeline, containerized deployment strategies, and a robust self-update system to ensure reliability across different environments.

## CI/CD Pipeline Overview

OctoBot's continuous integration and delivery are primarily managed through **GitHub Actions**. The pipeline is designed to handle the complexity of a multi-package repository and multi-architecture deployments.

*   **Build System**: The project uses the [Pants build system](https://www.pantsbuild.org/) to manage dependencies and package the application into wheels `[ .github/workflows/main.yml:31-35 ]()`. Configuration for Pants is defined in `pants.toml`, including backend packages for Python, Docker, and Shell `[ pants.toml:1-9 ]()`.
*   **Automated Testing**: Tests are executed across multiple packages (e.g., `octobot`, `packages/trading`, `packages/evaluators`, `packages/sync`) using `pytest` with parallel execution `[ .github/workflows/main.yml:67-92 ]()` and `[ .github/workflows/main.yml:164-185 ]()`.
*   **Artifact Generation**: The pipeline produces Python wheels via `pants package :OctoBot $(pants list --filter-target-type=package_shell_command ::)` `[ .github/workflows/main.yml:58 ]()`, multi-arch Docker images (AMD64, ARM), and packaged "tentacles" for the plugin system.
*   **Linting**: Code quality is enforced using `pylint` with specific configurations for different packages `[ .github/workflows/main.yml:130-140 ]()` and `cargo clippy` for Rust-based components `[ .github/workflows/main.yml:47-51 ]()`.

For details on workflow triggers, multi-arch builds, and release management, see [CI/CD Pipeline](#12.1).

### CI/CD Workflow to Code Association

The following diagram illustrates how the GitHub Actions workflow interacts with specific build entities and commands defined in the repository.

```mermaid
graph TD
    subgraph "GitHub Actions (.github/workflows/main.yml)"
        OnPushTags["on: push (master, dev, tags)"] --> JobBuild["job: build"]
        JobBuild --> JobTests["job: tests"]
        JobTests --> JobDocker["job: docker"]
    end

    subgraph "Code Entities & Tools"
        JobBuild -- "pants package :OctoBot" --> DistOctobotWhl["dist/octobot-*.whl"]
        JobTests -- "pytest tests -n auto" --> PackagesDir["packages/"]
        JobDocker -- "docker buildx" --> Dockerfile["Dockerfile"]
    end

    DistOctobotWhl -- "pip install" --> DockerImage["Docker Image"]
    Dockerfile -- "ENTRYPOINT" --> DockerEntrypointSh["docker-entrypoint.sh"]
    PackagesDir -- "cargo test" --> RustCrates["packages/*/crates/*/"]
```
Sources: `[ .github/workflows/main.yml:1-205 ]()`, `[ pants.toml:1-58 ]()`, `[ .github/workflows/main.yml:58 ]()`

---

## Docker Deployment

OctoBot is optimized for containerized environments, providing a streamlined way to deploy the bot with all its dependencies.

*   **Multi-Stage Build**: The `Dockerfile` uses a multi-stage approach to minimize image size. It compiles dependencies in a `base` stage using `python:3.13-slim-trixie` and copies only the necessary virtual environment to the final production image `[ Dockerfile:1-45 ]()`.
*   **Persistence**: Four main volumes are defined to ensure user data, logs, and plugins survive container restarts: `/octobot/backtesting`, `/octobot/logs`, `/octobot/tentacles`, and `/octobot/user` `[ Dockerfile:68-71 ]()`.
*   **Entrypoint Logic**: The `docker-entrypoint.sh` script handles initial configuration setup, such as injecting `OCTOBOT_CONFIG` into the `config.json` file before launching the main process `[ docker/docker-entrypoint.sh:7-9 ]()`. It also executes `tunnel.sh` for Cloudflare tunnel setup `[ docker/docker-entrypoint.sh:11 ]()`.
*   **Health Monitoring**: A built-in health check monitors the web interface on port `5001` to ensure the bot is responsive `[ Dockerfile:75-76 ]()`.
*   **Cloudflare Integration**: A `tunnel.sh` script allows for secure remote access via Cloudflare Tunnels if a `CLOUDFLARE_TOKEN` is provided `[ docker/tunnel.sh:14-25 ]()`.
*   **Container Orchestration**: Standard deployments use `docker-compose.yml` which includes a `watchtower` service for automated image updates `[ docker-compose.yml:15-21 ]()`. An alternative `docker-compose.https.yml` is provided for deployments requiring HTTPS/SSL via Traefik `[ docker-compose.https.yml:1-50 ]()`.

For details on `docker-compose` setups and storage scripts, see [Docker Deployment](#12.2).

### Docker Infrastructure Association

This diagram maps Docker infrastructure components to the files and environment variables they manage during the container lifecycle.

```mermaid
graph LR
    subgraph "Container Runtime (Dockerfile)"
        DockerEntrypointSh["docker-entrypoint.sh"] --> OctoBotCLI["OctoBot CLI"]
        Healthcheck["HEALTHCHECK"] -- "curl http://127.0.0.1:5001" --> WebInterface["Web Interface (port 5001)"]
    end

    subgraph "Storage & Config"
        EnvOctobotConfig["ENV OCTOBOT_CONFIG"] --> UserConfigJson["/octobot/user/config.json"]
        VolumeUser["VOLUME /octobot/user"] --> UserConfigJson
        VolumeTentacles["VOLUME /octobot/tentacles"] --> TentaclesDir["/octobot/tentacles"]
        VolumeBacktesting["VOLUME /octobot/backtesting"] --> BacktestingDir["/octobot/backtesting"]
        VolumeLogs["VOLUME /octobot/logs"] --> LogsDir["/octobot/logs"]
    end

    subgraph "Networking & Connectivity"
        TunnelSh["tunnel.sh"] -- "cloudflared tunnel" --> CloudflareToken["CLOUDFLARE_TOKEN"]
        Expose5001["EXPOSE 5001"] --> WebInterface
    end
```
Sources: `[ Dockerfile:68-78 ]()`, `[ docker/docker-entrypoint.sh:1-18 ]()`, `[ docker/tunnel.sh:14-26 ]()`, `[ docker-compose.yml:1-21 ]()`, `[ docker-compose.https.yml:1-50 ]()`

---

## Updater System

To maintain security and access new features, OctoBot includes a specialized update mechanism capable of updating both the core application and its "tentacles."

*   **Self-Updates**: Depending on the distribution (Binary, Python, or Docker), the bot identifies the appropriate update strategy. Docker-based updates are often handled externally by `watchtower` `[ docker-compose.yml:15-21 ]()`.
*   **Tentacle Updates**: The bot can programmatically install and update tentacles using the `OctoBot tentacles --install` command, which is utilized during CI testing and manual deployment `[ .github/workflows/main.yml:160-161 ]()`.
*   **Version Management**: The infrastructure tracks versions via environment variables like `TENTACLES_URL_TAG` and `VERSION` to ensure compatibility between the bot core and its plugins `[ Dockerfile:34-37 ]()`.

For details on the `UpdaterFactory` and specific update implementations, see [Updater System](#12.3).

---

## Testing Infrastructure

The DevOps pipeline integrates several testing layers to ensure stability:
1.  **Unit Tests**: Focused on individual packages and logic defined in `pants.toml` `[ pants.toml:22-37 ]()` and executed via `pytest` `[ .github/workflows/main.yml:164-185 ]()`.
2.  **Package-Specific CI**: The CI pipeline dynamically detects if a package contains Rust code and runs `cargo clippy` and `cargo test` accordingly `[ .github/workflows/main.yml:98-106 ]()`.
3.  **Frontend Testing**: Automatically finds and runs `npm test` for tentacle-based web interfaces `[ .github/workflows/main.yml:194-203 ]()`.
4.  **Rust Backend Tests**: Validating high-performance Rust components within the Python environment via `pytest --backend=rust` `[ .github/workflows/main.yml:188-193 ]()`.
5.  **Integration Tests**: Validates complex subsystems like `octobot_sync` using `StarfishClient` and mock servers to test end-to-end data round-trips `[ packages/sync/tests/test_integration_cap_sync.py:126-134 ]()`.

For details on the testing framework, see [Testing](#13).

Sources:
- `[ .github/workflows/main.yml:1-205 ]()`
- `[ Dockerfile:1-79 ]()`
- `[ pants.toml:1-58 ]()`
- `[ docker/docker-entrypoint.sh:1-18 ]()`
- `[ docker/tunnel.sh:1-27 ]()`
- `[ docker-compose.yml:1-21 ]()`
- `[ docker-compose.https.yml:1-50 ]()`
- `[ packages/sync/tests/test_integration_cap_sync.py:126-170 ]()`

---

