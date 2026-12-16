<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · extra page Isolation Sessions & Hardening · fetched 2026-11-16 -->

# Isolation Sessions & Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/execd/pkg/isolation/bwrap.go](components/execd/pkg/isolation/bwrap.go)
- [components/execd/pkg/isolation/bwrap_test.go](components/execd/pkg/isolation/bwrap_test.go)
- [components/execd/pkg/isolation/confined_view.go](components/execd/pkg/isolation/confined_view.go)
- [components/execd/pkg/isolation/confined_view_test.go](components/execd/pkg/isolation/confined_view_test.go)
- [components/execd/pkg/isolation/isolator.go](components/execd/pkg/isolation/isolator.go)
- [components/execd/pkg/isolation/merged_view.go](components/execd/pkg/isolation/merged_view.go)
- [components/execd/pkg/isolation/merged_view_linux_test.go](components/execd/pkg/isolation/merged_view_linux_test.go)
- [components/execd/pkg/isolation/merged_view_router.go](components/execd/pkg/isolation/merged_view_router.go)
- [components/execd/pkg/isolation/merged_view_router_test.go](components/execd/pkg/isolation/merged_view_router_test.go)
- [components/execd/pkg/isolation/merged_view_test.go](components/execd/pkg/isolation/merged_view_test.go)
- [components/execd/pkg/isolation/upper.go](components/execd/pkg/isolation/upper.go)
- [components/execd/pkg/isolation/upper_test.go](components/execd/pkg/isolation/upper_test.go)
- [components/execd/pkg/isolation/whiteout_linux.go](components/execd/pkg/isolation/whiteout_linux.go)
- [components/execd/pkg/isolation/whiteout_other.go](components/execd/pkg/isolation/whiteout_other.go)
- [components/execd/pkg/runtime/bwrap_test/bwrap_single_overlay_files_test.go](components/execd/pkg/runtime/bwrap_test/bwrap_single_overlay_files_test.go)
- [components/execd/pkg/runtime/bwrap_test/bwrap_tmp_files_test.go](components/execd/pkg/runtime/bwrap_test/bwrap_tmp_files_test.go)
- [components/execd/pkg/runtime/isolated_session.go](components/execd/pkg/runtime/isolated_session.go)
- [components/execd/pkg/runtime/isolated_session_binds_view_test.go](components/execd/pkg/runtime/isolated_session_binds_view_test.go)
- [components/execd/pkg/runtime/isolated_session_ctrl.go](components/execd/pkg/runtime/isolated_session_ctrl.go)
- [components/execd/pkg/runtime/isolated_session_overlays_test.go](components/execd/pkg/runtime/isolated_session_overlays_test.go)
- [components/execd/pkg/runtime/isolated_session_test.go](components/execd/pkg/runtime/isolated_session_test.go)
- [components/execd/pkg/web/controller/isolated_session.go](components/execd/pkg/web/controller/isolated_session.go)
- [components/execd/pkg/web/model/isolated_session.go](components/execd/pkg/web/model/isolated_session.go)
- [components/execd/pkg/web/model/isolated_session_test.go](components/execd/pkg/web/model/isolated_session_test.go)
- [docs/guides/isolation-sessions.md](docs/guides/isolation-sessions.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Isolated.cs)
- [sdks/sandbox/javascript/src/api/execd.ts](sdks/sandbox/javascript/src/api/execd.ts)
- [sdks/sandbox/javascript/src/models/isolated.ts](sdks/sandbox/javascript/src/models/isolated.ts)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/isolated/IsolatedModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/isolated/IsolatedModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/IsolatedSessionsAdapterTest.kt)
- [sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/create_isolated_session.py](sdks/sandbox/python/src/opensandbox/api/execd/api/isolated_execution/create_isolated_session.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/create_isolated_session_request.py](sdks/sandbox/python/src/opensandbox/api/execd/models/create_isolated_session_request.py)
- [sdks/sandbox/python/src/opensandbox/api/execd/models/isolated_run_request.py](sdks/sandbox/python/src/opensandbox/api/execd/models/isolated_run_request.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/delete_sandbox_network_policy_rules.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/delete_sandbox_network_policy_rules.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/get_sandbox_network_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/get_sandbox_network_policy.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/patch_sandbox_network_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/patch_sandbox_network_policy.py)
- [sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/replace_sandbox_network_policy.py](sdks/sandbox/python/src/opensandbox/api/lifecycle/api/sandboxes/replace_sandbox_network_policy.py)
- [sdks/sandbox/python/src/opensandbox/models/isolated.py](sdks/sandbox/python/src/opensandbox/models/isolated.py)
- [server/opensandbox_server/api/network_policy.py](server/opensandbox_server/api/network_policy.py)
- [specs/execd-api.yaml](specs/execd-api.yaml)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for Bubblewrap-based per-execution isolation within the OpenSandbox execution daemon (`execd`). It covers the `IsolatedRunner` and `isolatedSession` runtime architecture, isolation configuration and namespace construction, native session-gate/launcher helpers, capability probing mechanisms, the server-path hardening floor (OSEP-0018), userspace merged views (`MergedView`), and eBPF audit logging on Linux platforms.

Sources:
- `docs/guides/isolation-sessions.md:8-34` [docs/guides/isolation-sessions.md:8-34]()
- `components/execd/pkg/runtime/isolated_session_ctrl.go:44-71` [components/execd/pkg/runtime/isolated_session_ctrl.go:44-71]()

---

## 1. Isolated Session Runtime & Data Structures

`execd` implements lightweight, sub-container process isolation by spawning long-lived shells wrapped in Linux namespaces via Bubblewrap (`bwrap`). The core control plane structures are managed via `IsolatedRunner`, `isolatedSession`, `UpperManager`, and `MergedView`.

- `UpperManager` manages upper directories for overlay workspaces with a durable cleanup registry (`components/execd/pkg/isolation/upper.go:37-88`) [components/execd/pkg/isolation/upper.go:37-88]().
- `isolatedSession` (`components/execd/pkg/runtime/isolated_session.go:115-150`) [components/execd/pkg/runtime/isolated_session.go:115-150]() represents each concurrent isolated session, serializing concurrent runs via `runMu`, protecting filesystem operations via `operationMu`, and preserving workload identities for namespace cleanup (`components/execd/pkg/runtime/isolated_session_ctrl.go:52-71`) [components/execd/pkg/runtime/isolated_session_ctrl.go:52-71]().
- `MergedView` (`components/execd/pkg/isolation/merged_view.go:31-48`) [components/execd/pkg/isolation/merged_view.go:31-48]() provides a userspace overlay filesystem view where reads check the upper layer first and fall back to the lower layer, while writes always go to the upper layer.

### Architecture Diagram: Isolation Session Control Architecture

```mermaid
graph TD
    ControllerCreate["IsolatedSessionController.Create"] --> IsolatedRunner["IsolatedRunner"]
    IsolatedRunner --> IsolatedSession["newIsolatedSession"]
    IsolatedSession --> WrapWithLifecycle["bwrapImpl.WrapWithLifecycle"]
    WrapWithLifecycle --> BwrapLifecycle["bwrapLifecycle"]
    BwrapLifecycle --> SessionGate["session-gate.c"]
```

Sources:
- `components/execd/pkg/isolation/upper.go:37-88` [components/execd/pkg/isolation/upper.go:37-88]()
- `components/execd/pkg/runtime/isolated_session.go:115-188` [components/execd/pkg/runtime/isolated_session.go:115-188]()
- `components/execd/pkg/runtime/isolated_session_ctrl.go:52-104` [components/execd/pkg/runtime/isolated_session_ctrl.go:52-104]()
- `components/execd/pkg/isolation/merged_view.go:31-60` [components/execd/pkg/isolation/merged_view.go:31-60]()

---

## 2. Isolation Configuration & Namespace Construction

Isolation namespaces and mount configurations are set up by composing a Bubblewrap (`bwrap`) command line constructed by `buildArgvWithLifecycle` in `components/execd/pkg/isolation/bwrap.go` (lines 45–184) [components/execd/pkg/isolation/bwrap.go:45-184]().

Bubblewrap arguments unshare kernel namespaces as specified via `bwrapNamespaceSegment`: PID, UTS, IPC, user/userns, cgroup, and optionally network namespaces (`components/execd/pkg/isolation/bwrap.go:186-215`) [components/execd/pkg/isolation/bwrap.go:186-215](). The root filesystem is bound read-only (`--ro-bind / /`). An ephemeral or persistent overlay filesystem is constructed via overlay mounts representing workspace, root overlay, and additional overlays (`components/execd/pkg/isolation/bwrap.go:58-88`) [components/execd/pkg/isolation/bwrap.go:58-88]().

Other mounts include:
- `/tmp` tmpfs or host-backed bind mount (`components/execd/pkg/isolation/bwrap.go:66-72`) [components/execd/pkg/isolation/bwrap.go:66-72]()
- Explicit writable bind mounts from `ExtraWritable` and user-supplied `Binds` (`components/execd/pkg/isolation/bwrap.go:90-105`) [components/execd/pkg/isolation/bwrap.go:90-105]()
- Protected mounts of `/run`, `/dev`, and `/proc` (`components/execd/pkg/isolation/bwrap.go:119`) [components/execd/pkg/isolation/bwrap.go:119]()

The native `session-gate` helper binary is injected via file descriptors (`--block-fd` and `--json-status-fd`) to enforce a fail-closed barrier before the isolated workload starts (`components/execd/pkg/isolation/bwrap.go:135-141`) [components/execd/pkg/isolation/bwrap.go:135-141]().

### Namespace Construction Data Flow

```mermaid
graph TD
    Start["IsolatedSessionOptions"] --> Validate["validateWrapOptions"]
    Validate --> BuildArgv["buildArgvWithLifecycle"]
    BuildArgv --> NamespaceArgs["bwrapNamespaceSegment"]
    NamespaceArgs --> RootMounts["Read-only root, /tmp, overlay workspace, binds"]
    RootMounts --> GateInjection["Inject session-gate lifecycle helper"]
    GateInjection --> ExecBwrap["Exec bwrap process with argv"]
```

Sources:
- `components/execd/pkg/runtime/isolated_session.go:48-64` [components/execd/pkg/runtime/isolated_session.go:48-64]()
- `components/execd/pkg/isolation/bwrap.go:45-217` [components/execd/pkg/isolation/bwrap.go:45-217]()

---

## 3. Native Helpers & Session Gate (`session-gate.c`)

To ensure a robust, fail-closed authorization boundary before running untrusted code inside the namespace, `execd` uses a native C helper called `session-gate` (`components/execd/native/session-gate.c`) [components/execd/native/session-gate.c:1-119]().

A `SOCK_SEQPACKET` UNIX socket pair is established between `execd` (the controller) and the `session-gate` to perform handshake synchronization (`components/execd/pkg/isolation/lifecycle_linux.go:223-248`) [components/execd/pkg/isolation/lifecycle_linux.go:223-248]().

### Session Gate Handshake Protocol

```mermaid
sequenceDiagram
    participant Execd as "execd (bwrapLifecycle)"
    participant Bwrap as "bubblewrap process"
    participant Gate as "session-gate.c"

    Execd->>Bwrap: "Fork bwrap with inherited gate FD"
    Bwrap->>Gate: "Exec via /proc/self/fd/gateExecFD"
    Gate->>Execd: "Send OPENSANDBOX_SESSION_WAITING_V1"
    Execd->>Execd: "Authenticate via SCM_CREDENTIALS, validate PID and NetNS"
    Execd->>Gate: "Send OPENSANDBOX_SESSION_READY_V1"
    Gate->>Gate: "Close control and exec FDs"
    Gate->>Gate: "execvp(target shell/command)"
```

The gate helper parses the received file descriptors, closes non-needed leaks, validates socket correctness, and waits for explicit "READY" confirmation from `execd` before proceeding to execute the shell or command with credentials applied.

Sources:
- `components/execd/native/session-gate.c:1-120` [components/execd/native/session-gate.c:1-119]()
- `components/execd/pkg/isolation/lifecycle_linux.go:208-248` [components/execd/pkg/isolation/lifecycle_linux.go:208-248]()

---

## 4. Capability Probing, Hardening Floor & Execd Init (OSEP-0018)

Before starting isolated sessions, `execd` probes runtime capabilities and installation details using `NewBwrap` or `NewBwrapWithProbe` (`components/execd/pkg/isolation/bwrap_linux.go:80-110`) [components/execd/pkg/isolation/bwrap_linux.go:80-110](). The `Capabilities` structure reports if essential features are available, e.g., `setpriv`, `userns`, and profiles (`components/execd/pkg/isolation/bwrap_linux.go:120-145`) [components/execd/pkg/isolation/bwrap_linux.go:120-145]().

In accordance with OSEP-0018, `execd` acts as an init-like daemon or runner inside the container boundary, handling process management, signal forwarding, namespace encapsulation, and eBPF audit instrumentation when configured.

Sources:
- `components/execd/pkg/isolation/bwrap_linux.go:80-145` [components/execd/pkg/isolation/bwrap_linux.go:80-145]()

---

## Natural Language to Code Entities for Isolation Sessions

```mermaid
graph TD
    Controller["IsolatedSessionController"] --> Runner["IsolatedRunner"]
    Runner --> Isolator["bwrapImpl"]
    Isolator --> Upper["UpperManager"]
    Isolator --> MView["MergedView"]
    Isolator --> Lifecycle["bwrapLifecycle"]
    Lifecycle --> Gate["session-gate.c"]
```

Sources:
- `components/execd/pkg/web/controller/isolated_session.go:48-60` [components/execd/pkg/web/controller/isolated_session.go:48-60]()
- `components/execd/pkg/runtime/isolated_session_ctrl.go:52-71` [components/execd/pkg/runtime/isolated_session_ctrl.go:52-71]()
- `components/execd/pkg/isolation/bwrap_linux.go:80-172` [components/execd/pkg/isolation/bwrap_linux.go:80-172]()
- `components/execd/pkg/isolation/upper.go:37-45` [components/execd/pkg/isolation/upper.go:37-45]()
- `components/execd/pkg/isolation/merged_view.go:31-48` [components/execd/pkg/isolation/merged_view.go:31-48]()

---

## Data Model Cross-References (Go SDK & Model Layer)

| Feature | Go SDK Type | Execd Go Type(s) | API JSON Model |
|---------|-------------|------------------|----------------|
| Isolation Profile | `opensandbox.IsolatedSessionOptions` | `runtime.IsolatedSessionOptions` | JSON `profile` string |
| Workspace Overlays | `IsolatedWorkspaceSpec`, `IsolatedOverlaySpec` | `runtime.IsolatedOverlayOptions` | JSON array overlays, workspace |
| Bind Mounts | `BindMount` | `isolation.BindMount` | JSON binds array |
| Capabilities | `IsolatedCapabilities` | `isolation.Capabilities` | GET /isolated/capabilities response |

Sources:
- `components/execd/pkg/runtime/isolated_session_ctrl.go:52-71` [components/execd/pkg/runtime/isolated_session_ctrl.go:52-71]()
- `components/execd/pkg/web/model/isolated_session.go:34-73` [components/execd/pkg/web/model/isolated_session.go:34-73]()

---

## References

- `components/execd/pkg/runtime/isolated_session_ctrl.go` for session control implementation [components/execd/pkg/runtime/isolated_session_ctrl.go:1-100]()
- `components/execd/pkg/isolation/bwrap.go` for bubblewrap argument logic [components/execd/pkg/isolation/bwrap.go:1-100]()
- `components/execd/pkg/isolation/upper.go` for overlay upper manager [components/execd/pkg/isolation/upper.go:1-100]()
- `components/execd/pkg/isolation/merged_view.go` for userspace overlay merged view [components/execd/pkg/isolation/merged_view.go:1-100]()
- `components/execd/native/session-gate.c` for native session gate helper code [components/execd/native/session-gate.c:1-100]()

---

