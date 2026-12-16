<!-- source: DeepWiki mcp.deepwiki.com · repo arcboxlabs/arcbox · page 8 Docker Compatibility Layer · fetched 2026-11-16 -->

# Docker Compatibility Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/arcbox-docker/README.md](app/arcbox-docker/README.md)
- [app/arcbox-docker/src/api.rs](app/arcbox-docker/src/api.rs)
- [app/arcbox-docker/src/guest_query.rs](app/arcbox-docker/src/guest_query.rs)
- [app/arcbox-docker/src/handlers/build.rs](app/arcbox-docker/src/handlers/build.rs)
- [app/arcbox-docker/src/handlers/mod.rs](app/arcbox-docker/src/handlers/mod.rs)
- [app/arcbox-docker/src/handlers/proxying.rs](app/arcbox-docker/src/handlers/proxying.rs)
- [app/arcbox-docker/src/host_reconciler.rs](app/arcbox-docker/src/host_reconciler.rs)
- [app/arcbox-docker/src/lib.rs](app/arcbox-docker/src/lib.rs)
- [app/arcbox-docker/src/proxy/connector.rs](app/arcbox-docker/src/proxy/connector.rs)
- [app/arcbox-docker/src/proxy/fallback.rs](app/arcbox-docker/src/proxy/fallback.rs)
- [app/arcbox-docker/src/proxy/forward.rs](app/arcbox-docker/src/proxy/forward.rs)
- [app/arcbox-docker/src/proxy/mod.rs](app/arcbox-docker/src/proxy/mod.rs)
- [app/arcbox-docker/src/proxy/session.rs](app/arcbox-docker/src/proxy/session.rs)
- [app/arcbox-docker/src/proxy/state.rs](app/arcbox-docker/src/proxy/state.rs)
- [app/arcbox-docker/src/proxy/upgrade.rs](app/arcbox-docker/src/proxy/upgrade.rs)
- [app/arcbox-docker/src/proxy/upload.rs](app/arcbox-docker/src/proxy/upload.rs)
- [app/arcbox-docker/src/routing.rs](app/arcbox-docker/src/routing.rs)
- [app/arcbox-docker/src/server.rs](app/arcbox-docker/src/server.rs)
- [app/arcbox-docker/tests/api_handlers_mock.rs](app/arcbox-docker/tests/api_handlers_mock.rs)
- [app/arcbox-docker/tests/api_routing.rs](app/arcbox-docker/tests/api_routing.rs)
- [app/arcbox-docker/tests/proxy_integration.rs](app/arcbox-docker/tests/proxy_integration.rs)

</details>



ArcBox provides a transparent Docker compatibility layer that allows standard Docker CLI tools, SDKs, and third-party orchestrators (like Docker Compose) to interact with the ArcBox runtime as if it were a native Docker Engine. This is achieved by hosting a Docker-compatible REST API server on a local Unix socket and proxying requests into the Linux guest VM.

## Overview

The compatibility layer acts as a "Smart Proxy." While most requests are forwarded directly to the `dockerd` instance running inside the guest VM, the layer intercepts specific lifecycle events (like container starts and image builds) to manage host-side resources such as port forwarding, DNS registration, and VM activity state [app/arcbox-docker/src/lib.rs:8-12]().

### System Architecture

The following diagram illustrates how a request from the host Docker CLI flows through the compatibility layer into the guest VM.

**Docker API Request Flow**
```mermaid
graph TD
    subgraph "Host (macOS/Linux)"
        CLI["Docker CLI / SDK"]
        UDS["~/.arcbox/docker.sock"]
        
        subgraph "arcbox-docker (API Server)"
            DAS["DockerApiServer"]
            Router["Axum Router"]
            Handler["handlers::mod"]
            Connector["VsockConnector"]
        end
    end

    subgraph "Guest VM (Linux)"
        Agent["arcbox-agent"]
        Dockerd["dockerd (Moby)"]
    end

    CLI -->|HTTP over UDS| UDS
    UDS --> DAS
    DAS --> Router
    Router --> Handler
    Handler -->|Proxy via vsock| Connector
    Connector -->|virtio-vsock| Agent
    Agent -->|UDS| Dockerd
```
Sources: [app/arcbox-docker/src/server.rs:42-51](), [app/arcbox-docker/src/api.rs:43-59](), [app/arcbox-docker/src/proxy/mod.rs:1-15](), [app/arcbox-docker/src/lib.rs:26-32]()

## The Docker API Server

The `DockerApiServer` is an Axum-based HTTP server that listens on a Unix domain socket, typically located at `~/.arcbox/docker.sock` [app/arcbox-docker/src/server.rs:34-39](). 

Key responsibilities include:
*   **API Version Normalization**: Docker clients often prefix paths with versions (e.g., `/v1.43/containers/json`). The `strip_api_version_prefix` middleware normalizes these to version-less paths for internal routing while preserving the original URI for the proxy [app/arcbox-docker/src/api.rs:69-80]().
*   **Request Handling**: Handlers are categorized into container, image, and network operations. Endpoints like `POST /build` and `POST /containers/create` are handled explicitly to manage platform translation (e.g., FEX for amd64) [app/arcbox-docker/src/api.rs:109-114](), [app/arcbox-docker/src/handlers/mod.rs:1-25]().
*   **Lifecycle & Readiness**: Before proxying, the server ensures the system VM is ready via `ensure_system_vm_ready` and verifies guest `dockerd` health with a cached `_ping` [app/arcbox-docker/src/handlers/proxying.rs:20-35]().

For details on the server implementation and endpoint mapping, see [Docker API Server (arcbox-docker)](#8.1).

## Smart Proxying & Transport

ArcBox uses a sophisticated proxying mechanism to handle different types of Docker traffic while managing VM power states:

| Proxy Type | Use Case | Implementation |
| :--- | :--- | :--- |
| **Standard Proxy** | Simple GET/POST (e.g., `docker ps`, `docker inspect`) | `proxy_to_guest_stream_pooled` [app/arcbox-docker/src/proxy/forward.rs:53-61]() |
| **Streaming Upload** | Large payloads (e.g., `docker build`, `docker load`) | `proxy_streaming_upload` with backpressure [app/arcbox-docker/src/proxy/upload.rs:1-20]() |
| **Upgrade Proxy** | Interactive sessions (e.g., `docker exec -it`, `docker attach`) | `proxy_with_upgrade` for hijacked connections [app/arcbox-docker/src/proxy/upgrade.rs:1-15]() |

### Activity Tracking
To support aggressive idle memory reclamation, the proxy uses an `ActivityHook` to take an `ActivityLease` for each request [app/arcbox-docker/src/proxy/state.rs:15-28](). This prevents the VM from being ballooned or idled while a long-running operation like a `docker pull` or `docker build` is in progress [app/arcbox-docker/src/handlers/proxying.rs:71-88]().

For details on the streaming datapath and vsock integration, see [Docker Proxy & vsock Transport](#8.2).

## Platform Routing & Translation

ArcBox supports multi-architecture workloads by routing requests to the appropriate in-guest translator.

1.  **Routing Decision**: When a container is created or an image is built, the layer inspects the `platform` query parameter or JSON body [app/arcbox-docker/src/routing.rs:126-141]().
2.  **Translator Selection**: Workloads for `linux/amd64` are routed to use the `Fex` translator (x86-64 via FEX `binfmt_misc`), while `arm64` runs natively [app/arcbox-docker/src/routing.rs:67-74]().
3.  **Admission Control**: The system fails closed if an `amd64` workload is requested but the FEX runtime is not provisioned in the guest [app/arcbox-docker/src/routing.rs:111-124]().

**Code Entity Relationship: Request Routing**
```mermaid
graph LR
    subgraph "arcbox-docker (Host)"
        API["api::api_routes"]
        RB["handlers::build::build_image"]
        RD["routing::route_build"]
        PP["handlers::proxy_upload_to_system_vm"]
    end

    subgraph "arcbox-core (Runtime)"
        VM["Runtime::ensure_system_vm_ready"]
    end

    API -->|POST /build| RB
    RB -->|extracts platform| RD
    RB -->|calls| VM
    RB -->|proxies| PP
```
Sources: [app/arcbox-docker/src/api.rs:113-114](), [app/arcbox-docker/src/handlers/build.rs:18-33](), [app/arcbox-docker/src/routing.rs:135-141]()

## Host Resource Reconciliation

The compatibility layer ensures host-side state matches the guest:
*   **Host Reconciler**: A background task watches for container exits (including natural exits or OOMs) to tear down host-side port forwards and DNS entries that didn't go through an explicit `stop` API call [app/arcbox-docker/src/host_reconciler.rs:1-20]().
*   **Restart Handling**: If the System VM restarts, the `ProxyState` detects the generation change, invalidates the cached `_ping` status, and flushes the connection pool to ensure no stale vsock sessions are reused [app/arcbox-docker/src/proxy/state.rs:113-124]().

Sources:
- [app/arcbox-docker/src/server.rs:88-117]()
- [app/arcbox-docker/src/api.rs:1-60]()
- [app/arcbox-docker/src/proxy/state.rs:31-104]()
- [app/arcbox-docker/src/routing.rs:1-109]()
- [app/arcbox-docker/src/handlers/proxying.rs:1-63]()

---

