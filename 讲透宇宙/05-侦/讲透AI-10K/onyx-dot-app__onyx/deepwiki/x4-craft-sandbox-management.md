<!-- source: DeepWiki mcp.deepwiki.com · repo onyx-dot-app/onyx · extra page Craft Sandbox Management · fetched 2026-11-19 -->

# Craft Sandbox Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/feature-map/components/craft-sandboxes.md](.agents/feature-map/components/craft-sandboxes.md)
- [.gitattributes](.gitattributes)
- [backend/onyx/background/celery/tasks/build/tasks.py](backend/onyx/background/celery/tasks/build/tasks.py)
- [backend/onyx/server/features/build/AGENTS.template.md](backend/onyx/server/features/build/AGENTS.template.md)
- [backend/onyx/server/features/build/configs.py](backend/onyx/server/features/build/configs.py)
- [backend/onyx/server/features/build/db/build_session.py](backend/onyx/server/features/build/db/build_session.py)
- [backend/onyx/server/features/build/db/sandbox.py](backend/onyx/server/features/build/db/sandbox.py)
- [backend/onyx/server/features/build/sandbox/README.md](backend/onyx/server/features/build/sandbox/README.md)
- [backend/onyx/server/features/build/sandbox/base.py](backend/onyx/server/features/build/sandbox/base.py)
- [backend/onyx/server/features/build/sandbox/docker/docker_sandbox_manager.py](backend/onyx/server/features/build/sandbox/docker/docker_sandbox_manager.py)
- [backend/onyx/server/features/build/sandbox/kubernetes/kubernetes_sandbox_manager.py](backend/onyx/server/features/build/sandbox/kubernetes/kubernetes_sandbox_manager.py)
- [backend/onyx/server/features/build/sandbox/util/agent_instructions.py](backend/onyx/server/features/build/sandbox/util/agent_instructions.py)
- [backend/onyx/server/features/build/session/api.py](backend/onyx/server/features/build/session/api.py)
- [backend/onyx/server/features/build/session/manager.py](backend/onyx/server/features/build/session/manager.py)
- [backend/onyx/server/features/build/session/models.py](backend/onyx/server/features/build/session/models.py)
- [backend/onyx/server/features/build/session/resource_cleanup.py](backend/onyx/server/features/build/session/resource_cleanup.py)
- [backend/onyx/server/features/build/session/sandbox_lifecycle.py](backend/onyx/server/features/build/session/sandbox_lifecycle.py)
- [backend/tests/common/craft/cleanup_worker.py](backend/tests/common/craft/cleanup_worker.py)
- [backend/tests/common/craft/stubs.py](backend/tests/common/craft/stubs.py)
- [backend/tests/external_dependency_unit/craft/test_background_snapshots.py](backend/tests/external_dependency_unit/craft/test_background_snapshots.py)
- [backend/tests/external_dependency_unit/craft/test_idle_cleanup.py](backend/tests/external_dependency_unit/craft/test_idle_cleanup.py)
- [backend/tests/external_dependency_unit/craft/test_sandbox_lifecycle.py](backend/tests/external_dependency_unit/craft/test_sandbox_lifecycle.py)
- [backend/tests/external_dependency_unit/craft/test_session_lifecycle.py](backend/tests/external_dependency_unit/craft/test_session_lifecycle.py)
- [backend/tests/integration/tests/craft/k8s/CLEANUP_TESTS.md](backend/tests/integration/tests/craft/k8s/CLEANUP_TESTS.md)
- [backend/tests/integration/tests/craft/k8s/test_cleanup_reconciliation.py](backend/tests/integration/tests/craft/k8s/test_cleanup_reconciliation.py)
- [backend/tests/integration/tests/craft/k8s/test_cleanup_recovery.py](backend/tests/integration/tests/craft/k8s/test_cleanup_recovery.py)
- [backend/tests/unit/onyx/server/features/craft/sandbox/test_docker_manager_config.py](backend/tests/unit/onyx/server/features/craft/sandbox/test_docker_manager_config.py)
- [backend/tests/unit/onyx/server/features/craft/sandbox/test_resource_cleanup.py](backend/tests/unit/onyx/server/features/craft/sandbox/test_resource_cleanup.py)
- [cli/internal/deploy/deployfiles/embedded/data/nginx/app.conf.template](cli/internal/deploy/deployfiles/embedded/data/nginx/app.conf.template)
- [cli/internal/deploy/deployfiles/embedded/data/nginx/run-nginx.sh](cli/internal/deploy/deployfiles/embedded/data/nginx/run-nginx.sh)
- [cli/internal/deploy/deployfiles/embedded/docker_compose/docker-compose.craft.yml](cli/internal/deploy/deployfiles/embedded/docker_compose/docker-compose.craft.yml)
- [cli/internal/deploy/deployfiles/sync_test.go](cli/internal/deploy/deployfiles/sync_test.go)
- [deployment/docker_compose/docker-compose.craft.yml](deployment/docker_compose/docker-compose.craft.yml)
- [deployment/docker_compose/install.ps1](deployment/docker_compose/install.ps1)
- [deployment/docker_compose/install.sh](deployment/docker_compose/install.sh)

</details>



## Purpose and Scope
This page documents the technical architecture of the Craft feature's sandbox execution environment within Onyx. It details the container isolation mechanics, the abstract `SandboxManager` interface [`backend/onyx/server/features/build/sandbox/base.py:87-123`] and its concrete implementations for Docker [`backend/onyx/server/features/build/sandbox/docker/docker_sandbox_manager.py:1-56`] and Kubernetes [`backend/onyx/server/features/build/sandbox/kubernetes/kubernetes_sandbox_manager.py:1-35`], sandbox base image construction [`backend/onyx/server/features/build/sandbox/README.md:88-100`], `opencode` JSON configuration [`backend/onyx/server/features/build/sandbox/util/opencode_config.py:1-124`], session workspace lifecycle [`backend/onyx/server/features/build/session/manager.py:163-187`, `backend/onyx/server/features/build/session/sandbox_lifecycle.py:1-22`], and real-time streaming transports [`backend/onyx/server/features/build/sandbox/serve_transport.py:1-179`].

Sources: `backend/onyx/server/features/build/sandbox/base.py:87-123`, `backend/onyx/server/features/build/sandbox/docker/docker_sandbox_manager.py:1-56`, `backend/onyx/server/features/build/sandbox/kubernetes/kubernetes_sandbox_manager.py:1-35`, `backend/onyx/server/features/build/sandbox/util/opencode_config.py:1-124`, `backend/onyx/server/features/build/session/manager.py:163-187`, `backend/onyx/server/features/build/session/sandbox_lifecycle.py:1-22`, `backend/onyx/server/features/build/sandbox/serve_transport.py:1-179`, `backend/onyx/server/features/build/sandbox/README.md:88-100`

---

## 1. Sandbox Architecture and Manager Abstraction

Onyx implements a **user-shared sandbox model** where a single container (Docker) or pod (Kubernetes) is provisioned on a per-user basis and shared across multiple interactive build sessions [`backend/onyx/server/features/build/sandbox/base.py:9-15`]. This model balances strict resource isolation with low spin-up latency.

- **Pod/Container Isolation**: Each sandbox is a dedicated container or pod per user, hosting all user sessions under subdirectories at `/workspace/sessions/` [`backend/onyx/server/features/build/sandbox/base.py:168-184`].
- **Session Workspace Isolation**: Individual sessions get isolated subdirectories at `/workspace/sessions/$session_id/` containing the workspace outputs, script binaries, and attachments [`backend/onyx/server/features/build/sandbox/base.py:168-184`].
- **Multi-Backend Support**: Controlled by the `SANDBOX_BACKEND` environment variable [`backend/onyx/server/features/build/configs.py:14-30`]. The abstract base class `SandboxManager` provides the uniform contract for both `DockerSandboxManager` and `KubernetesSandboxManager` [`backend/onyx/server/features/build/sandbox/base.py:157`].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sandbox Manager Interface"]
        B["Docker Sandbox Manager"]
        C["Kubernetes Sandbox Manager"]
    end

    subgraph "Code Entity Space"
        D["SandboxManager\n(backend/onyx/server/features/build/sandbox/base.py)"]
        E["DockerSandboxManager\n(backend/onyx/server/features/build/sandbox/docker/docker_sandbox_manager.py)"]
        F["KubernetesSandboxManager\n(backend/onyx/server/features/build/sandbox/kubernetes/kubernetes_sandbox_manager.py)"]
    end

    A --> D
    B --> E
    C --> F
    D --> E
    D --> F
```

*Figure 1: Sandbox Manager Abstraction and Code Entities*

The `SandboxManager` interface defines methods for provisioning, termination, session workspace setup and cleanup, snapshot management, health checking, and agent communication [`backend/onyx/server/features/build/sandbox/base.py:157-185`].

Sources: `backend/onyx/server/features/build/configs.py:14-30`, `backend/onyx/server/features/build/sandbox/base.py:87-185`, `backend/onyx/server/features/build/sandbox/docker/docker_sandbox_manager.py:1-56`, `backend/onyx/server/features/build/sandbox/kubernetes/kubernetes_sandbox_manager.py:1-35`

---

## 2. Sandbox Base Image and Spin-Up Process

The sandbox environment is initialized from a curated multi-stage image containing pre-warmed toolchains [`backend/onyx/server/features/build/sandbox/README.md:88-100`].

### Image Composition and Spin-Up

- **Base Runtimes**: Built on Python 3.13-slim, Bun pinned at v1.3.14, and Node.js (`node:24-trixie-slim`) [`backend/onyx/server/features/build/sandbox/README.md:88-98`].
- **Native Init Sidecar**: On Kubernetes, pods run a restartable init sidecar container (`sidecar`) executing `sandbox_daemon/server.py` to handle signed snapshot and push control-plane operations [`backend/onyx/server/features/build/sandbox/README.md:88-98`].
- **Startup Script**: Container start triggers dependency linking via cached Bun archives (`bun install --frozen-lockfile`) and boots `opencode-serve` [`backend/onyx/server/features/build/sandbox/README.md:96-98`].

```mermaid
graph TD
    subgraph "Natural Language Space"
        API["API Request"]
        Reserve["Reserve Attempt"]
        Reconcile["Reconcile Runtime"]
        Finalize["Finalize Status"]
    end

    subgraph "Code Entity Space"
        R["ensure_sandbox_ready\n(backend/onyx/server/features/build/session/sandbox_lifecycle.py)"]
        Prov["begin_provisioning_attempt__no_commit\n(backend/onyx/server/features/build/db/sandbox.py)"]
        Man["SandboxManager.provision\n(backend/onyx/server/features/build/sandbox/base.py)"]
        Fin["finalize_provisioning_attempt__no_commit\n(backend/onyx/server/features/build/db/sandbox.py)"]
    end

    API --> R
    R --> Prov
    Prov --> Man
    Man --> Fin
```

*Figure 2: Sandbox Readiness State Machine and Lifecycle Operations*

Sources: `backend/onyx/server/features/build/sandbox/README.md:88-100`, `backend/onyx/server/features/build/session/sandbox_lifecycle.py:1-148`, `backend/onyx/server/features/build/db/sandbox.py:1-60`

---

## 3. OpenCode Configuration and Security Policies

The agent runs inside `opencode-serve`, governed by JSON configurations (`opencode.json`) constructed by utility functions [`backend/onyx/server/features/build/sandbox/util/opencode_config.py:1-154`].

- **Base Configuration**: Generated via `build_opencode_base_config` and `build_provider_opencode_config`, defining rules for file paths and execution permissions [`backend/onyx/server/features/build/sandbox/util/opencode_config.py:151-154`].
- **Command Restrictions**: High-risk shell utilities (`rm`, `ssh`, `scp`, `nc`, `base64`) are explicitly denied execution to protect against container breakout [`backend/onyx/server/features/build/sandbox/util/opencode_config.py:37-60`].
- **Egress Proxy Isolation**: Outbound traffic is locked down via firewall init scripts (`firewall-init.sh`), forcing all HTTP/HTTPS requests through the proxy where credentials and request boundaries are enforced [`/.agents/feature-map/components/craft-sandboxes.md:102-109`].

Sources: `backend/onyx/server/features/build/sandbox/util/opencode_config.py:1-154`, `.agents/feature-map/components/craft-sandboxes.md:100-110`

---

## 4. Session Lifecycle and Workspace Isolation

The `SessionManager` coordinates user sessions and delegates underlying operations to the active `SandboxManager` implementation [`backend/onyx/server/features/build/session/manager.py:167-189`].

- **State Machine**: Sandbox lifecycles follow a strict *Reserve-Reconcile-Finalize* pattern to avoid multi-statement transactions spanning external I/O [`backend/onyx/server/features/build/session/sandbox_lifecycle.py:1-22`].
- **Workspace Directories**: Created per-session under `/workspace/sessions/$session_id/` with specific paths for `outputs/`, `venv/`, `.opencode/`, and `attachments/` [`backend/onyx/server/features/build/sandbox/base.py:168-184`].
- **Snapshot Persistance**: Periodic snapshots package session `outputs/` and `attachments/` through tar streams managed by `SnapshotManager` [`backend/onyx/server/features/build/sandbox/snapshot_manager.py:1-50`].

Sources: `backend/onyx/server/features/build/session/manager.py:167-189`, `backend/onyx/server/features/build/session/sandbox_lifecycle.py:1-148`, `backend/onyx/server/features/build/sandbox/base.py:157-185`, `backend/onyx/server/features/build/sandbox/snapshot_manager.py:1-50`

---

## 5. Streaming Transports and Event Bus Mechanics

Real-time streaming between the agent runtime and the Onyx frontend relies on asynchronous event buses and distributed locks [`backend/onyx/server/features/build/sandbox/serve_transport.py:1-179`].

- **`PromptSlot`**: Implements distributed turn locking backed by Redis cache leases to guarantee exclusive sandbox prompt execution [`backend/onyx/server/features/build/sandbox/serve_transport.py:90-137`].
- **`_ServeMixin`**: A mixin incorporated into `SandboxManager` that manages connections to `opencode-serve`, session event subscriptions, and prompt slots [`backend/onyx/server/features/build/sandbox/serve_transport.py:139-179`].
- **Event Translation**: Client requests feed through `OpencodeServeClient` and `PodEventBus` to emit typed `SandboxEvent` chunks over Server-Sent Events (SSE) [`backend/onyx/server/features/build/sandbox/base.py:66-79`].

Sources: `backend/onyx/server/features/build/sandbox/base.py:66-79`, `backend/onyx/server/features/build/sandbox/serve_transport.py:1-179`

---

