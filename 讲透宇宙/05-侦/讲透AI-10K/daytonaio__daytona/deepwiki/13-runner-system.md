<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 13 Runner System · fetched 2026-11-19 -->

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/src/organization/services/organization.service.ts](apps/api/src/organization/services/organization.service.ts)
- [apps/api/src/sandbox/entities/sandbox.entity.ts](apps/api/src/sandbox/entities/sandbox.entity.ts)
- [apps/api/src/sandbox/managers/backup.manager.ts](apps/api/src/sandbox/managers/backup.manager.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-archive.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-archive.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-destroy.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-destroy.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox-stop.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox-stop.action.ts)
- [apps/api/src/sandbox/managers/sandbox-actions/sandbox.action.ts](apps/api/src/sandbox/managers/sandbox-actions/sandbox.action.ts)
- [apps/api/src/sandbox/managers/sandbox.manager.ts](apps/api/src/sandbox/managers/sandbox.manager.ts)
- [apps/api/src/sandbox/managers/snapshot.manager.ts](apps/api/src/sandbox/managers/snapshot.manager.ts)
- [apps/api/src/sandbox/services/runner.service.ts](apps/api/src/sandbox/services/runner.service.ts)
- [apps/api/src/sandbox/services/sandbox.service.ts](apps/api/src/sandbox/services/sandbox.service.ts)
- [apps/api/src/sandbox/services/snapshot.service.ts](apps/api/src/sandbox/services/snapshot.service.ts)
- [apps/runner/cmd/runner/config/config.go](apps/runner/cmd/runner/config/config.go)
- [apps/runner/cmd/runner/main.go](apps/runner/cmd/runner/main.go)
- [apps/runner/pkg/common/daemon.go](apps/runner/pkg/common/daemon.go)
- [apps/runner/pkg/docker/client.go](apps/runner/pkg/docker/client.go)
- [apps/runner/pkg/docker/container_configs.go](apps/runner/pkg/docker/container_configs.go)
- [apps/runner/pkg/docker/create.go](apps/runner/pkg/docker/create.go)
- [apps/runner/pkg/docker/daemon.go](apps/runner/pkg/docker/daemon.go)
- [apps/runner/pkg/docker/daemon_version.go](apps/runner/pkg/docker/daemon_version.go)
- [apps/runner/pkg/docker/image_build.go](apps/runner/pkg/docker/image_build.go)
- [apps/runner/pkg/docker/image_exists.go](apps/runner/pkg/docker/image_exists.go)
- [apps/runner/pkg/docker/image_pull.go](apps/runner/pkg/docker/image_pull.go)
- [apps/runner/pkg/docker/monitor.go](apps/runner/pkg/docker/monitor.go)
- [apps/runner/pkg/docker/network.go](apps/runner/pkg/docker/network.go)
- [apps/runner/pkg/docker/snapshot_pull.go](apps/runner/pkg/docker/snapshot_pull.go)
- [apps/runner/pkg/docker/start.go](apps/runner/pkg/docker/start.go)
- [apps/runner/pkg/docker/volumes_cleanup.go](apps/runner/pkg/docker/volumes_cleanup.go)
- [apps/runner/pkg/docker/volumes_mountpaths.go](apps/runner/pkg/docker/volumes_mountpaths.go)
- [apps/runner/pkg/sshgateway/service.go](apps/runner/pkg/sshgateway/service.go)

</details>



The Runner System is a Go-based microservice that manages the lifecycle of sandbox containers using Docker-in-Docker. It provides a REST API for creating, starting, stopping, and destroying sandboxes, handling volume mounts via FUSE, enforcing network isolation rules, and managing container backups. The runner operates in privileged mode to manage nested containers and executes operations either synchronously (API version 0) or asynchronously via a job queue (API version 2).

For information about how the API backend interacts with runners, see [Runner Adapter Pattern](#13.5). For details on sandbox lifecycle orchestration, see [State Management and Reconciliation](#12.3).

## System Architecture

The runner service is a standalone application deployed separately from the main Daytona API. It receives requests from the API backend to manage sandbox containers on the underlying infrastructure.

### Runner Service Components

```mermaid
graph TB
    subgraph "Runner Process [main.go]"
        Main["main.go<br/>Application Entry"]
        APIServer["api.Server<br/>Gin HTTP Server<br/>Port 3003"]
        
        subgraph "Core Services"
            DockerClient["docker.DockerClient<br/>Container Management"]
            NetRules["netrules.NetRulesManager<br/>iptables Control"]
            SandboxSvc["services.SandboxService<br/>State Queries"]
            MetricsCol["metrics.Collector<br/>Resource Metrics"]
            SSHGateway["sshgateway.Service<br/>SSH Access<br/>Port 2222"]
        end
        
        subgraph "API Version 2 Components"
            Poller["poller.Service<br/>Job Polling"]
            Executor["executor.Executor<br/>Job Execution"]
            Healthcheck["healthcheck.Service<br/>Runner Health"]
        end
        
        subgraph "Background Services"
            SandboxSync["services.SandboxSyncService<br/>State Sync Loop"]
            DockerMonitor["docker.DockerMonitor<br/>Event Listener"]
        end
        
        subgraph "Storage & Cache"
            BackupCache["cache.BackupInfoCache<br/>In-memory"]
        end
    end
    
    subgraph "Docker Environment"
        DockerDaemon["Docker Daemon<br/>(dind)"]
        Containers["Sandbox Containers"]
        Volumes["Docker Volumes"]
        Networks["Docker Networks"]
    end
    
    subgraph "External Dependencies"
        DaytonaAPI["Daytona API<br/>Job Queue & State"]
        S3Storage["S3/MinIO<br/>Volume Storage"]
        Registry["Container Registry<br/>Snapshot Images"]
    end
    
    Main --> APIServer
    Main --> DockerClient
    Main --> NetRules
    Main --> SandboxSvc
    Main --> MetricsCol
    Main --> SSHGateway
    Main --> Poller
    Main --> SandboxSync
    Main --> DockerMonitor
    
    APIServer --> DockerClient
    Poller --> Executor
    Executor --> DockerClient
    
    DockerClient --> DockerDaemon
    DockerClient --> S3Storage
    DockerClient --> Registry
    NetRules --> DockerDaemon
    SSHGateway --> DockerClient
    
    DockerDaemon --> Containers
    DockerDaemon --> Volumes
    DockerDaemon --> Networks
    
    Poller -.polls.-> DaytonaAPI
    Healthcheck -.reports to.-> DaytonaAPI
```

Sources: [apps/runner/cmd/runner/main.go:37-235](), [apps/runner/pkg/docker/client.go:49-162](), [apps/runner/pkg/docker/monitor.go:19-35]()

### Deployment Model

The runner service is deployed as a Docker container with privileged access to the host Docker daemon. Configuration is provided via environment variables through the `Config` struct.

| Configuration | Environment Variable | Default | Description |
|--------------|---------------------|---------|-------------|
| API Port | `API_PORT` | `8080` | HTTP API listen port |
| API Token | `DAYTONA_RUNNER_TOKEN` | (required) | Authentication token for API requests |
| API URL | `DAYTONA_API_URL` | (required) | Daytona API endpoint for job polling (V2 only) |
| API Version | `API_VERSION` | `2` | Runner API version (0 or 2) |
| Container Runtime | `CONTAINER_RUNTIME` | - | Custom Docker runtime (e.g. sysbox-runc) |
| Build Engine | `BUILD_ENGINE` | `buildkit` | Engine for building snapshots (`buildkit` or `legacy`) |
| GPU Enabled | `GPU_ENABLED` | `false` | Enable NVIDIA GPU passthrough for sandboxes |

Sources: [apps/runner/cmd/runner/config/config.go:19-68](), [apps/runner/cmd/runner/config/config.go:144-162]()

## Dual API Version Support

The runner supports two API versions with fundamentally different execution models. Version 2 is the default.

### API Version 0: Synchronous HTTP

In V0, the Daytona API makes direct HTTP calls to the runner API endpoints. Each operation blocks until completion.

**V0 Endpoints (Examples):**
- `POST /sandboxes` - Create and start sandbox
- `POST /sandboxes/{id}/stop` - Stop sandbox
- `POST /sandboxes/{id}/destroy` - Destroy sandbox

Sources: [apps/runner/cmd/runner/config/config.go:63]()

### API Version 2: Asynchronous Job Queue

In V2, the Daytona API creates job records. The runner `poller` service fetches jobs, and the `executor` executes them asynchronously.

**Job Types handled by Executor:**
- `CREATE_SANDBOX` - Create and optionally start sandbox
- `START_SANDBOX` - Start stopped sandbox
- `STOP_SANDBOX` - Stop running sandbox
- `DESTROY_SANDBOX` - Destroy sandbox
- `BUILD_SNAPSHOT` - Build Docker image from Dockerfile

Sources: [apps/runner/pkg/runner/v2/poller/poller.go](), [apps/runner/pkg/runner/v2/executor/sandbox.go:17-31]()

## Docker Container Management

The `docker.DockerClient` wraps the Docker SDK client to provide sandbox lifecycle operations.

### Container Creation Flow

```mermaid
sequenceDiagram
    participant DC as DockerClient [client.go]
    participant Img as Image Manager [image_pull.go]
    participant API as Docker API
    participant Vol as Volume Manager [volumes_mountpaths.go]
    participant NR as NetRulesManager [netrules/manager.go]
    
    DC->>DC: Create(ctx, CreateSandboxDTO)
    alt Container doesn't exist
        DC->>Img: PullImage(snapshot)
        Img->>API: ImagePull()
        DC->>DC: validateImageArchitecture(image)
        opt Volumes configured
            DC->>Vol: getVolumesMountPathBinds(volumes)
            Vol->>Vol: FUSE mount via mount-s3
        end
        DC->>API: ContainerCreate(linux/amd64)
        opt skipStart != true
            DC->>DC: Start()
            DC->>NR: SetNetworkRules()
        end
    end
```

Sources: [apps/runner/pkg/docker/create.go:26-218](), [apps/runner/pkg/docker/container_configs.go:31-44]()

### Snapshot Building

The runner supports building snapshots using either BuildKit or a legacy engine. It can reconstruct a build context from multiple tar files stored in object storage.

```mermaid
graph LR
    Req["BuildSnapshotRequestDTO [dto/build.go]"]
    Store["Object Storage [storage/client.go]"]
    Tar["tar.Writer"]
    Engine["Build Engine<br/>(BuildKit/Legacy)"]
    
    Req -->|Context Hashes| Store
    Store -->|Tar Data| Tar
    Req -->|Dockerfile| Tar
    Tar -->|Consolidated Context| Engine
    Engine -->|Image| DockerDaemon["Docker Daemon"]
```

Sources: [apps/runner/pkg/docker/image_build.go:24-206](), [apps/runner/cmd/runner/config/config.go:157-159]()

## Volume Management and FUSE Mounts

Sandboxes can mount persistent volumes backed by S3-compatible storage. The runner uses a custom mounting utility to provide POSIX filesystem access.

**Mounting Strategy:**
- **Base path:** `/mnt` (production) or `/tmp` (development) [apps/runner/pkg/docker/volumes_mountpaths.go:24-29]().
- **FUSE Mounts:** Each volume is mounted via `ensureVolumeFuseMounted`. The runner handles parallel mounting to reduce sandbox creation time [apps/runner/pkg/docker/volumes_mountpaths.go:31-69]().
- **Readiness:** The runner polls the mount point for up to 5 seconds to ensure the FUSE filesystem is fully responsive before binding it to a container [apps/runner/pkg/docker/volumes_mountpaths.go:172-204]().

Sources: [apps/runner/pkg/docker/volumes_mountpaths.go:103-160]()

## GPU Support

The runner can host GPU-enabled sandboxes if NVIDIA GPUs are detected.
- **Detection:** Uses `nvidia-smi` at startup to detect count and type [apps/runner/pkg/docker/client.go:118-127]().
- **Allocation:** A `gpuAllocator` ensures sandboxes are pinned to specific physical cards to prevent resource contention [apps/runner/pkg/docker/create.go:138-152]().
- **Configuration:** GPU sandboxes use a fixed resource slice (16 cores, 256GB RAM) and opt out of privileged mode to allow CDI cgroup rules to function [apps/runner/pkg/docker/container_configs.go:25-29](), [apps/runner/pkg/docker/container_configs.go:167-169]().

Sources: [apps/runner/pkg/docker/client.go:159](), [apps/runner/pkg/docker/container_configs.go:210-216]()

## Code Entity Reference

| Entity | File | Purpose |
|--------|------|---------|
| `DockerClient` | [apps/runner/pkg/docker/client.go:183-206]() | Main container management interface |
| `Config` | [apps/runner/cmd/runner/config/config.go:19-68]() | Environment configuration schema |
| `SandboxSyncService` | [apps/runner/pkg/services/sandbox_sync.go]() | Syncs container states with API |
| `NetRulesManager` | [apps/runner/pkg/netrules/manager.go]() | Manages iptables and network isolation |
| `SSHGateway` | [apps/runner/pkg/sshgateway/service.go]() | Provides SSH access to sandboxes |

Sources: [apps/runner/cmd/runner/main.go:144-172](), [apps/runner/cmd/runner/main.go:194-199]()

---

### Child Pages
- [Runner Architecture](#13.1) — Runner service structure, API server, and Docker-in-Docker setup
- [Docker Container Management](#13.2) — Container lifecycle, image management, and volume mounting
- [Network Rules and Security](#13.3) — iptables configuration, network isolation, and egress control
- [Runner Selection and Health Monitoring](#13.4) — Runner availability scoring, health checks, and draining process
- [Runner Adapter Pattern](#13.5) — V0 (synchronous) and V2 (job-based) runner adapter implementations
- [Runner API Reference](#13.6) — Complete runner API documentation with endpoints and Swagger spec

---

