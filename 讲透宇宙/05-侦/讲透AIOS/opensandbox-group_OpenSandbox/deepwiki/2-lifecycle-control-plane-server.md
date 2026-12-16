<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 2 Lifecycle Control Plane (Server) · fetched 2026-11-16 -->

# Lifecycle Control Plane (Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/README.md](server/README.md)
- [server/configuration.md](server/configuration.md)
- [server/opensandbox_server/cli.py](server/opensandbox_server/cli.py)
- [server/opensandbox_server/config.py](server/opensandbox_server/config.py)
- [server/opensandbox_server/main.py](server/opensandbox_server/main.py)
- [server/opensandbox_server/middleware/auth.py](server/opensandbox_server/middleware/auth.py)
- [server/opensandbox_server/middleware/date_header.py](server/opensandbox_server/middleware/date_header.py)
- [server/tests/test_auth_middleware.py](server/tests/test_auth_middleware.py)
- [server/tests/test_config.py](server/tests/test_config.py)
- [server/tests/test_routes.py](server/tests/test_routes.py)
- [server/tests/testdata/config.toml](server/tests/testdata/config.toml)

</details>



The OpenSandbox Server is a production-grade **FastAPI** application (`opensandbox_server.main`) serving as the central orchestrator for managing sandbox lifecycles [server/opensandbox_server/main.py:16-20](). It exposes a REST API to handle sandbox provisioning, runtime control, pause/resume, and deletion, abstracting over multiple container and microVM runtimes.

This server acts as the lifecycle control plane, bridging client SDKs and CLI tools with low-level runtime backends and cluster APIs. It enforces robust authentication, multi-tenancy, state persistence, renewal policies, and background integration loops such as OSEP-0024 idle-pause sweeping (`IdlePauseSweeper`) [server/opensandbox_server/main.py:35]().

For a detailed breakdown, see the child pages: [Server Configuration & Startup](#2.1), [Lifecycle API & Schema](#2.2), [Docker Runtime Backend](#2.3), [Kubernetes Runtime Backend](#2.4), [Snapshot & Pause/Resume](#2.5), [Diagnostics & DevOps API](#2.6), and [Fast Sandbox (Fsb) Runtime & Templates](#2.7).

---

## 1. System Role & Architecture

The server functions as the lifecycle control plane responsible for mediating all lifecycle operations of sandboxes. Its main roles include:

- **Authentication & Authorization**: Uses `AuthMiddleware` (`opensandbox_server.middleware.auth.AuthMiddleware`) to validate API keys, supporting single-tenant mode and multi-tenant mode with pluggable `TenantProvider` implementations (`FileTenantProvider`, `HTTPTenantProvider`) [server/opensandbox_server/main.py:67-89]() [server/opensandbox_server/middleware/auth.py:40-77]().
- **Request Validation**: Employs Pydantic models (`AppConfig` in `opensandbox_server.config`) for rigorous schema validation of configuration and lifecycle requests [server/opensandbox_server/config.py:35-43]().
- **Lifecycle Coordination**: Orchestrates sandbox creation, updates, pause/resume, and deletion via `sandbox_service` and `snapshot_service` [server/opensandbox_server/main.py:107]().
- **Background Integrations**: Manages background worker routines such as the renew-intent consumer (`start_renew_intent_consumer`) [server/opensandbox_server/main.py:36]() and idle-pause sweeper (`start_idle_pause_sweeper`) [server/opensandbox_server/main.py:35]().

### Control Plane Component Architecture

```mermaid
graph TD
  subgraph "API_Layer [opensandbox_server.api]"
    lifecycle_py["lifecycle.py"] -- "REST endpoints" --> lifecycle_router["router"]
    devops_py["devops.py"] -- "Diagnostics API" --> devops_router["devops_router"]
    proxy_py["proxy.py"] -- "Proxy endpoints" --> proxy_router["proxy_router"]
    pool_py["pool.py"] -- "Pool management API" --> pool_router["pool_router"]
  end

  subgraph "Core_Services [opensandbox_server.services]"
    sandbox_service["SandboxService Interface"]
    docker_sandbox_service["DockerSandboxService"]
    k8s_sandbox_service["KubernetesSandboxService"]
    fsb_sandbox_service["FastSandboxService"]
    snapshot_service["SnapshotService"]
  end

  subgraph "Startup_And_Config [opensandbox_server]"
    app_config["load_config() AppConfig"]
    startup_lifespan["lifespan(app) AsyncContextManager"]
    idle_sweeper["IdlePauseSweeper"]
  end

  lifecycle_router --> sandbox_service
  pool_router --> k8s_sandbox_service
  sandbox_service --> docker_sandbox_service
  sandbox_service --> k8s_sandbox_service
  sandbox_service --> fsb_sandbox_service
  lifecycle_router --> snapshot_service
  startup_lifespan --> app_config
  startup_lifespan --> idle_sweeper
```

Sources:
- [server/opensandbox_server/main.py:34-108]()
- [server/opensandbox_server/config.py:35-43]()

---

## 2. Configuration Model & Startup Sequence

The server configuration centers on a TOML schema parsed into `AppConfig` [server/opensandbox_server/config.py:35-43](), covering server settings (`ServerConfig`), runtime backend selection (`RuntimeConfig`), networking, renewal policies, and tenant providers [server/opensandbox_server/main.py:62-89]() [server/opensandbox_server/config.py:176-203]().

At startup, FastAPI initializes via an async `lifespan` context (`lifespan(app)`), performing API key validation, tenant provider startup, tenant namespace validation for Kubernetes backends (`validate_tenant_namespaces_on_startup`), and starting background task loops like idle-pause sweeping and renew-intent processing [server/opensandbox_server/main.py:134-165]().

### Server Startup & Initialization Flow

```mermaid
graph TD
  Start["FastAPI app instance"] --> LoadConfig["load_config() AppConfig"]
  LoadConfig --> ConfigureLogging["configure_logging(app_config.log)"]
  ConfigureLogging --> ValidateTenants["validate_tenant_config(app_config)"]
  ValidateTenants --> LifespanContext["lifespan(app) AsyncContextManager"]
  
  LifespanContext --> CheckAPIKey["api_key_confirm()"]
  LifespanContext --> TenantProviderStart["tenant_provider.start()"]
  LifespanContext --> NamespaceValidation["validate_tenant_namespaces_on_startup()"]
  LifespanContext --> RuntimeCheck["validate_secure_runtime_on_startup()"]
  LifespanContext --> BackgroundWorkers["start_idle_pause_sweeper() & start_renew_intent_consumer()"]
```

Sources:
- [server/opensandbox_server/main.py:61-165]()
- [server/opensandbox_server/config.py:35-43]()

For a deep dive into configuration blocks, CLI entrypoints (`cli.py`), startup guards, middleware stacks (`AuthMiddleware`, `DateHeaderMiddleware`), and multi-tenancy (`tenants.toml`), see [Server Configuration & Startup](#2.1).

---

## 3. Lifecycle REST API & Schema

The server implements the sandbox lifecycle contract by exposing REST endpoints through FastAPI routers (`opensandbox_server.api.lifecycle`) [server/opensandbox_server/main.py:107]() and related modules.

- **Endpoints**: Covers sandbox CRUD operations, pause/resume state transitions, expiration renewal (`RenewSandboxExpirationRequest`), endpoint discovery, metadata patching, snapshots, and proxy endpoints [server/opensandbox_server/main.py:104-110]().
- **Validation**: Strict Pydantic models validate all incoming payloads [server/opensandbox_server/config.py:35-43]().
- **Middleware Stack**: Includes `AuthMiddleware`, `DateHeaderMiddleware`, `HttpMetricsMiddleware`, and `RequestIdMiddleware` [server/opensandbox_server/main.py:113-116]() [server/opensandbox_server/middleware/auth.py:40-46]() [server/opensandbox_server/middleware/date_header.py:24-26]().

For detailed endpoint specifications and Pydantic schema references, see [Lifecycle API & Schema](#2.2).

Sources:
- [server/opensandbox_server/main.py:104-116]()
- [server/opensandbox_server/middleware/auth.py:40-61]()

---

## 4. Pluggable Runtime Backends

OpenSandbox server supports pluggable runtime backends abstracted behind the `SandboxService` interface.

| Backend | Implementation Class | Typical Use Case |
| ------- | -------------------- | ---------------- |
| **Docker** | `DockerSandboxService` | Local development, single-node testing, image-backed environments. |
| **Kubernetes** | `KubernetesSandboxService` | Scalable production clusters, multi-tenant isolation, custom WorkloadProviders. |
| **Fast Sandbox (Fsb)** | `FastSandboxService` | MicroVM-backed high-density sandboxes using Firecracker, fast templates, and FastPath v2 API (`FastPathClient`). |

The runtime choice is resolved at startup from `app_config.runtime.type` [server/opensandbox_server/main.py:147-159]().

### Runtime Backend Resolution

```mermaid
graph LR
  AppConfig["AppConfig.runtime.type"]
  AppConfig -- "docker" --> DockerSandbox["DockerSandboxService"]
  AppConfig -- "kubernetes" --> K8sSandbox["KubernetesSandboxService"]
  AppConfig -- "fsb" --> FsbSandbox["FastSandboxService"]
  
  DockerSandbox --> SandboxService["SandboxService Interface"]
  K8sSandbox --> SandboxService
  FsbSandbox --> SandboxService
```

Sources:
- [server/opensandbox_server/main.py:147-159]()
- [server/opensandbox_server/config.py:35-43]()

For implementation details, see [Docker Runtime Backend](#2.3), [Kubernetes Runtime Backend](#2.4), and [Fast Sandbox (Fsb) Runtime & Templates](#2.7).

---

## 5. Snapshot System & Pause/Resume Support

The server facilitates sandbox snapshots and pause/resume functionality across runtimes:
- **Snapshot Service**: Manages capturing, storing, and restoring sandbox root filesystem snapshots and VM states (`snapshot_service`) [server/opensandbox_server/main.py:107]().
- **State Machine**: Coordinates pause and resume lifecycle transitions with generation fencing.
- **Migration Tooling**: Supports migrating records between storage backends via repository factories and CLI subcommands (`migrate-snapshots` in `opensandbox_server.cli`) [server/opensandbox_server/cli.py:113-134]().

For comprehensive coverage, see [Snapshot & Pause/Resume](#2.5).

Sources:
- [server/opensandbox_server/main.py:107]()
- [server/opensandbox_server/cli.py:113-134]()

---

## 6. Diagnostics & DevOps API

The server exposes a diagnostics and operational API under `devops_router`, supplementing lifecycle functionality with troubleshooting and observability endpoints [server/opensandbox_server/main.py:104]().
- **OpenTelemetry Metrics**: Integration hooks for OTLP metrics setup and shutdown (`setup_otel_metrics`, `shutdown_otel_metrics`) [server/opensandbox_server/main.py:111]().
- **Structured Logging**: Configured via `configure_logging()` [server/opensandbox_server/main.py:37]() to control verbosity and formats across control plane components.

For more details, refer to [Diagnostics & DevOps API](#2.6).

Sources:
- [server/opensandbox_server/main.py:37, 104, 111]()

---

## 7. Fast Sandbox (Fsb) Runtime & Templates

The fast-sandbox microVM runtime (`FastSandboxService`) integrates with Firecracker microVMs, `FastSandboxTemplateService`, golden-image templates, and checkpointing/scheduling architectures to provide high-performance isolated sandbox execution.

For details, see [Fast Sandbox (Fsb) Runtime & Templates](#2.7).

Sources:
- [server/opensandbox_server/main.py:16-20]()

---

## Links to Child Pages

- [Server Configuration & Startup](#2.1) — Configuration schema (`AppConfig`), CLI entry, startup guards, middleware stack, tenant multi-tenancy.
- [Lifecycle API & Schema](#2.2) — REST lifecycle endpoints, authentication, Pydantic schemas, proxy routes.
- [Docker Runtime Backend](#2.3) — Lifecycle service implementation for Docker including container and volume management.
- [Kubernetes Runtime Backend](#2.4) — Kubernetes sandbox lifecycle using CRDs, workload providers, pools and controllers.
- [Snapshot & Pause/Resume](#2.5) — Snapshot service, store abstractions, migration, pause/resume state machines.
- [Diagnostics & DevOps API](#2.6) — Diagnostics router, Kubernetes mixins, structured logs/events, OpenTelemetry integration.
- [Fast Sandbox (Fsb) Runtime & Templates](#2.7) — Fast sandbox microVM support using Firecracker, templates, and scheduling.

---

