<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · extra page Sandboxing with nsjail · fetched 2026-11-13 -->

# Sandboxing with nsjail

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json](backend/.sqlx/query-47f34b18306f043bdbd7dc74c3c83ac80b669a910eada527c2a75f5cbf7d830d.json)
- [backend/THREAT_MODEL.md](backend/THREAT_MODEL.md)
- [backend/windmill-common/src/workspace_dependencies.rs](backend/windmill-common/src/workspace_dependencies.rs)
- [backend/windmill-worker/nsjail/download.py.config.proto](backend/windmill-worker/nsjail/download.py.config.proto)
- [backend/windmill-worker/nsjail/download.ruby.config.proto](backend/windmill-worker/nsjail/download.ruby.config.proto)
- [backend/windmill-worker/nsjail/download.rust.config.proto](backend/windmill-worker/nsjail/download.rust.config.proto)
- [backend/windmill-worker/nsjail/run.ansible.config.proto](backend/windmill-worker/nsjail/run.ansible.config.proto)
- [backend/windmill-worker/nsjail/run.bash.config.proto](backend/windmill-worker/nsjail/run.bash.config.proto)
- [backend/windmill-worker/nsjail/run.bun.config.proto](backend/windmill-worker/nsjail/run.bun.config.proto)
- [backend/windmill-worker/nsjail/run.csharp.config.proto](backend/windmill-worker/nsjail/run.csharp.config.proto)
- [backend/windmill-worker/nsjail/run.docker.config.proto](backend/windmill-worker/nsjail/run.docker.config.proto)
- [backend/windmill-worker/nsjail/run.go.config.proto](backend/windmill-worker/nsjail/run.go.config.proto)
- [backend/windmill-worker/nsjail/run.java.config.proto](backend/windmill-worker/nsjail/run.java.config.proto)
- [backend/windmill-worker/nsjail/run.nu.config.proto](backend/windmill-worker/nsjail/run.nu.config.proto)
- [backend/windmill-worker/nsjail/run.php.config.proto](backend/windmill-worker/nsjail/run.php.config.proto)
- [backend/windmill-worker/nsjail/run.powershell.config.proto](backend/windmill-worker/nsjail/run.powershell.config.proto)
- [backend/windmill-worker/nsjail/run.python3.config.proto](backend/windmill-worker/nsjail/run.python3.config.proto)
- [backend/windmill-worker/nsjail/run.r.config.proto](backend/windmill-worker/nsjail/run.r.config.proto)
- [backend/windmill-worker/nsjail/run.ruby.config.proto](backend/windmill-worker/nsjail/run.ruby.config.proto)
- [backend/windmill-worker/nsjail/run.rust.config.proto](backend/windmill-worker/nsjail/run.rust.config.proto)
- [backend/windmill-worker/src/docker_v2.rs](backend/windmill-worker/src/docker_v2.rs)
- [backend/windmill-worker/src/prepare_deps.rs](backend/windmill-worker/src/prepare_deps.rs)
- [backend/windmill-worker/src/python_versions.rs](backend/windmill-worker/src/python_versions.rs)
- [backend/windmill-worker/src/r_executor.rs](backend/windmill-worker/src/r_executor.rs)
- [debugger/Dockerfile](debugger/Dockerfile)
- [debugger/README.md](debugger/README.md)
- [debugger/dap_debug_service.ts](debugger/dap_debug_service.ts)
- [debugger/dap_websocket_server.py](debugger/dap_websocket_server.py)
- [debugger/dap_websocket_server_bun.ts](debugger/dap_websocket_server_bun.ts)
- [debugger/nsjail.debug.config.proto](debugger/nsjail.debug.config.proto)
- [debugger/test_dap_server.py](debugger/test_dap_server.py)
- [debugger/test_debug_service.ts](debugger/test_debug_service.ts)
- [docker/DockerfileExtra](docker/DockerfileExtra)
- [docker/entrypoint-extra.sh](docker/entrypoint-extra.sh)
- [docker/test_windmill_extra.ts](docker/test_windmill_extra.ts)
- [docs/docker-v2-runtime.md](docs/docker-v2-runtime.md)
- [frontend/src/lib/components/DependenciesDeploymentWarning.svelte](frontend/src/lib/components/DependenciesDeploymentWarning.svelte)
- [frontend/src/lib/components/WorkspaceDependenciesEditor.svelte](frontend/src/lib/components/WorkspaceDependenciesEditor.svelte)
- [frontend/src/lib/components/debug/dapClient.ts](frontend/src/lib/components/debug/dapClient.ts)
- [frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte](frontend/src/lib/components/workspaceSettings/WorkspaceDependenciesSettings.svelte)
- [lsp/pyls_launcher.py](lsp/pyls_launcher.py)
- [multiplayer/package-lock.json](multiplayer/package-lock.json)

</details>



## Purpose and Scope
This document explains the technical implementation of sandboxing within Windmill workers using `nsjail`. It covers the structure of language-specific `nsjail` configuration protos, the isolation guarantees and threat model, worker volumes, bind mounts, resource limits, and integration with debugging subsystems.

Sources: `backend/THREAT_MODEL.md:1-51](), [backend/windmill-worker/nsjail/run.python3.config.proto:1-180]()

---

## Threat Model and Isolation Guarantees

Windmill workers execute arbitrary user-supplied code (Python, TypeScript via Bun/Deno, Go, Bash, SQL, PowerShell, Rust, Ansible) while concurrently serving as a secure credential vault storing database passwords, cloud credentials, and OAuth tokens. Because Windmill executes arbitrary code, isolating the worker host from malicious or buggy payloads is critical.

In default configurations, `nsjail` sandboxing (`ENABLE_NSJAIL`) and network isolation (`clone_newnet`) are opt-in. Without `nsjail`, isolation relies on process-level separation (`unshare`). When `nsjail` is enabled via configuration protos, it enforces kernel-level isolation through namespaces, resource limits (`rlimit`), dropped capabilities, and strict read-only/read-write mount bindings.

```mermaid
graph TD
    subgraph "Execution Pipeline"
        A["JobPayload"] --> B["worker/src/common.rs"]
        B --> C["nsjail Binary"]
    end
    subgraph "Isolation Boundaries"
        C --> D["CloneNewUser[clone_newuser]"]
        C --> E["CloneNewNet[clone_newnet]"]
        C --> F["ResourceLimits[rlimit_as/rlimit_nofile]"]
        C --> G["MountNamespaces[mount]"]
    end
    subgraph "Host Assets"
        H["Workspace Encryption Keys"]
        I["Secret Variables"]
        J["Resource Credentials"]
    end
    C -.->|"Restricted Access"| H
    C -.->|"Restricted Access"| I
    C -.->|"Restricted Access"| J

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `backend/THREAT_MODEL.md:1-86](), [backend/windmill-worker/nsjail/run.python3.config.proto:1-180]()

---

## Nsjail Configuration Protos per Language

Windmill uses declarative Google Protocol Buffer text format configuration files (`.config.proto`) for `nsjail`. Each language executor instantiates a specific configuration template, interpolating job directories, timeouts, environment variables, and argument payloads.

### Common Configuration Structure
Configurations operate in `ONCE` mode, executing a single isolated command before tearing down the namespace container. Key configuration properties include:
- `mode: ONCE`: Terminates the sandbox when the child process exits.
- `hostname`: Identifies the sandbox type (e.g., `"python"`, `"bun"`, `"ansible"`).
- `mount_proc: true`: Mounts a fresh, restricted `/proc` instance inside the jail.
- `skip_setsid: true`: Bypasses session ID creation when required by process orchestration.
- `keep_caps: false` (or `true` for download/install steps requiring elevated capability management).

```mermaid
graph TD
    subgraph "Language Executors"
        A["PythonExecutor[python_executor.rs]"] --> B["run.python3.config.proto"]
        C["BunExecutor[bun_executor.rs]"] --> D["run.bun.config.proto"]
        E["AnsibleExecutor[ansible_executor.rs]"] --> F["run.ansible.config.proto"]
    end
    subgraph "Nsjail Runtime Engine"
        B --> G["NsjailProcess"]
        D --> G
        F --> G
    end
    G --> H["Namespaced Execution Sandbox"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `backend/windmill-worker/nsjail/run.python3.config.proto:1-181](), [backend/windmill-worker/nsjail/run.bun.config.proto:1-203](), [backend/windmill-worker/nsjail/run.ansible.config.proto:1-180]()

---

## Worker Volumes, Binds, and Resource Limits

To provide necessary runtimes while blocking unauthorized host access, `nsjail` configurations establish explicit bind mounts and virtual filesystems.

### Filesystem Binds and `/etc` Protection
System directories such as `/bin`, `/lib`, `/lib64`, and `/usr` are bind-mounted read-only (`is_bind: true`). Container runtimes bind-mount `/etc/resolv.conf`, `/etc/hosts`, and `/etc/hostname` as discrete submounts over `/etc` because `nsjail`'s read-only remount of `/etc` is non-recursive:

```protobuf
mount {
    src: "/etc/resolv.conf"
    dst: "/etc/resolv.conf"
    is_bind: true
    mandatory: false
}
```
*(Source: `backend/windmill-worker/nsjail/run.python3.config.proto:110-116`)*

### Resource Limits (`rlimit`)
To prevent denial-of-service via resource exhaustion (e.g., during bytecode compilation or package downloads via `uv`), explicit limits are enforced:
- `rlimit_as`: Limits virtual address space (e.g., `8192` MB in `download.py.config.proto`).
- `rlimit_cpu`: CPU time limit in seconds (e.g., `1000`).
- `rlimit_fsize`: Maximum file size created by the process (e.g., `1000` or `1024` MB).
- `rlimit_nofile`: Maximum number of open file descriptors (typically set to `10000` to prevent `Too many open files` errors during concurrent package compilation).

Sources: `backend/windmill-worker/nsjail/download.py.config.proto:1-142](), [backend/windmill-worker/nsjail/run.python3.config.proto:1-180]()

---

## Debugger and Interactive Sandboxing

For live debugging sessions, Windmill includes a unified DAP (Debug Adapter Protocol) service (`dap_debug_service.ts`) that coordinates sandboxed debuggers (`debugpy` for Python and WebKit Inspector for Bun/TypeScript). 

When debugging is active, `nsjail` wraps the debug process using specialized configurations like `debugger/nsjail.debug.config.proto`, ensuring that interactive code evaluation remains securely confined within the worker environment while exposing authorized WebSocket endpoints.

```mermaid
graph TD
    subgraph "Client Interface"
        A["Monaco Editor"] -->|WebSocket| B["dap_debug_service.ts"]
    end
    subgraph "Debug Service Dispatcher"
        B -->|/python| C["dap_websocket_server.py[debugpy]"]
        B -->|/typescript| D["dap_websocket_server_bun.ts[WebKitInspector]"]
    end
    subgraph "Sandbox Layer"
        C --> E["nsjail.debug.config.proto"]
        D --> E
    end
    E --> F["Isolated Debug Target"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `debugger/dap_debug_service.ts:1-125](), [debugger/dap_websocket_server_bun.ts:1-31](), [docker/DockerfileExtra:89-105]()

---

