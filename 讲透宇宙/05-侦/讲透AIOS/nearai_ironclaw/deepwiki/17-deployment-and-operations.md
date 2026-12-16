<!-- source: DeepWiki mcp.deepwiki.com · repo nearai/ironclaw · page 17 Deployment and Operations · fetched 2026-11-16 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [crates/app/ironclaw_cli/src/runtime/mod.rs](crates/app/ironclaw_cli/src/runtime/mod.rs)
- [docker/reborn/entrypoint.sh](docker/reborn/entrypoint.sh)
- [docker/reborn/start-sshd.sh](docker/reborn/start-sshd.sh)
- [docs/internal/reborn/deploy-reborn-cli-docker.md](docs/internal/reborn/deploy-reborn-cli-docker.md)
- [scripts/ci/test-reborn-docker-entrypoint.sh](scripts/ci/test-reborn-docker-entrypoint.sh)
- [tests/dockerfile_runtime_home.rs](tests/dockerfile_runtime_home.rs)

</details>



This page provides a high-level overview of how IronClaw is deployed and operated, covering containerization, cloud deployment, service management, and load testing. For detailed information on each topic, please refer to the linked child pages.

## Docker and Container Deployment

IronClaw is primarily deployed using Docker containers to ensure consistency across local and cloud environments. The `Dockerfile` implements a multi-stage build for the `ironclaw` binary [Dockerfile:1-114](), embedding the WebUI v2 and Slack host features. The container creates a dedicated unprivileged user `ironclaw` and drops root privileges via `gosu` in `docker/reborn/entrypoint.sh` [Dockerfile:143-160](). Runtime state and workspace paths such as `IRONCLAW_REBORN_HOME` are dynamically initialized and chowned at startup [docker/reborn/entrypoint.sh:25-58]().

For details, see [Docker and Container Deployment](#17.1).

### Deployment Component Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Container Image Build"
        "Runtime Entrypoint"
        "SSH Bootstrap"
    end

    subgraph "Code Entity Space"
        "Dockerfile"["Dockerfile"]
        "EntrypointScript"["docker/reborn/entrypoint.sh"]
        "SshScript"["docker/reborn/start-sshd.sh"]
    end

    "Container Image Build" --- "Dockerfile"
    "Runtime Entrypoint" --- "EntrypointScript"
    "SSH Bootstrap" --- "SshScript"
```

Sources:
- [Dockerfile:1-160]()
- [docker/reborn/entrypoint.sh:1-128]()
- [docker/reborn/start-sshd.sh:1-141]()

## Cloud Deployment and Infra Runners

For cloud environments like Google Cloud Platform (GCP) and Railway, IronClaw supports dedicated configuration profiles and environment detection [docker/reborn/entrypoint.sh:11-15](). Railway deployments automatically map the platform-supplied `PORT` variable and support persistent volume mounts via `RAILWAY_VOLUME_MOUNT_PATH` [docker/reborn/entrypoint.sh:18-44](). Profiles such as `hosted-single-tenant` and `hosted-single-tenant-volume` configure PostgreSQL or volume-backed libSQL backends for production and preview workloads [docs/internal/reborn/deploy-reborn-cli-docker.md:86-137]().

For details, see [Cloud Deployment and Infra Runners](#17.2).

### Cloud Profile Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Hosted Postgres Profile"
        "Volume Seed Config"
        "CLI Runtime Entrypoint"
    end

    subgraph "Code Entity Space"
        "HostedProfile"["config.hosted-single-tenant.toml"]
        "VolumeProfile"["config.hosted-single-tenant-volume.toml"]
        "RuntimeMod"["crates/app/ironclaw_cli/src/runtime/mod.rs"]
    end

    "Hosted Postgres Profile" --- "HostedProfile"
    "Volume Seed Config" --- "VolumeProfile"
    "CLI Runtime Entrypoint" --- "RuntimeMod"
```

Sources:
- [docker/reborn/entrypoint.sh:11-44]()
- [crates/app/ironclaw_cli/src/runtime/mod.rs:1-188]()
- [docs/internal/reborn/deploy-reborn-cli-docker.md:86-137]()

## Load Testing and Performance Harnesses

The `ironclaw_stress` tool validates system stability under load and is integrated into CI pipelines. It supports suite selection (such as bottleneck finders), concurrency ramping, backend probing (`libsql` vs `postgres`), and metric collection (tracking RSS memory usage and p95 latency thresholds).

For details, see [Load Testing and Performance Harnesses](#17.3).

Sources:
- [.github/workflows/ironclaw-stress.yml:1-182]()
- [Dockerfile:38]()

## Service Management

For persistent server deployments, IronClaw supports standard service managers like `systemd` (Linux) and `launchd` (macOS). The `ironclaw service` command-line interface provides a unified mechanism for registering, checking status, and restarting background daemon processes without requiring manual unit file manipulation.

Sources:
- [deploy/ironclaw.service:1-20]()

---

