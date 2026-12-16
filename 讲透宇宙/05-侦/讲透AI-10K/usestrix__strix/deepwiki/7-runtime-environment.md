<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 7 Runtime Environment · fetched 2026-11-19 -->

# Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/instructions.mdx](docs/usage/instructions.mdx)
- [strix/runtime/deferred_session.py](strix/runtime/deferred_session.py)
- [strix/runtime/session_manager.py](strix/runtime/session_manager.py)
- [tests/test_deferred_session.py](tests/test_deferred_session.py)
- [tests/test_local_sources.py](tests/test_local_sources.py)
- [tests/test_session_entries.py](tests/test_session_entries.py)

</details>



## Purpose and Scope

The Runtime Environment provides isolated, instrumented containerized sandboxes in which autonomous security agents execute tools, interact with targets, and analyze results. Strix leverages the `openai-agents` SDK runtime abstraction, augmenting it with customized client implementations, bind-mount session management, specialized Kali Linux container images, and in-container proxy sidecars [strix/runtime/__init__.py:1](), [strix/runtime/backends.py:1-55](). 

This page serves as a high-level overview of the containerized sandbox infrastructure. For deeper technical details, refer to the following child pages:
- For session creation, caching, bind mounts vs. manifest uploads, protected metadata, extra workspace files, and backend registry, see [Sandbox Session Manager](#7.1).
- For container creation, raw-socket capabilities, networks, port resolution, resource and log limits, and deletion policies, see [Docker Sandbox Client](#7.2).
- For container image tooling (`containers/Dockerfile` and `containers/docker-entrypoint.sh`), entrypoint scripts, certificate trust, and environment bootstrap, see [Sandbox Container Image](#7.3).
- For the in-container proxy sidecar startup (`caido_bootstrap` and `caido_handle`), proxy environment variables, and client lifecycle, see [Caido Proxy Sidecar](#7.4).

Sources: [strix/runtime/__init__.py:1](), [strix/runtime/backends.py:1-55]()

---

## High-Level Architecture

Strix coordinates scans by provisioning an isolated runtime container per run [strix/runtime/backends.py:20-50](). Within this environment, security tools, headless browsers (`agent-browser`), and agent processes operate under strict resource and network controls [strix/runtime/docker_client.py:69-111](). All HTTP/HTTPS communications are automatically intercepted by an in-container Caido proxy sidecar for traffic inspection and analysis [containers/docker-entrypoint.sh:20-118]().

The following diagram bridges natural language descriptions to the underlying code entities that implement the runtime environment.

**Runtime Component-to-Code Entity Mapping**

```mermaid
graph TB
    subgraph "Host Control Plane"
        SM["SessionManager"]
        BE["BackendRegistry"]
        DC["StrixDockerSandboxClient"]
    end

    subgraph "Sandbox Container Image"
        DF["DockerfileDefinition"]
        EP["EntrypointBootstrap"]
    end

    subgraph "Runtime Services"
        CS["CaidoProxySidecar"]
        AB["AgentBrowserCLI"]
    end

    SM -->|"build_bind_mounts()<br/>build_manifest_entries()"| BE
    BE -->|"_docker_backend()"| DC
    DC -->|"StrixDockerSandboxClient<br/>StrixDockerSandboxSession"| DF
    DF -->|"kalilinux/kali-rolling:latest"| EP
    EP -->|"starts proxy on port 48080"| CS
    EP -->|"configures env & certs"| AB
```

Sources: [strix/runtime/session_manager.py:54-78](), [strix/runtime/backends.py:20-55](), [strix/runtime/docker_client.py:126-173](), [containers/Dockerfile:1-38](), [containers/docker-entrypoint.sh:1-48]()

---

## 7.1 Sandbox Session Manager

The session manager (`strix/runtime/session_manager.py`) orchestrates the host-side lifecycle of scan workspaces [strix/runtime/session_manager.py:1-22](). It determines whether to provision local sources via bind mounts or manifest file uploads, protects sensitive metadata directories (such as `.git`, `.agents`, and `.codex`), and stages extra files before sandbox instantiation [strix/runtime/session_manager.py:42-178](), [tests/test_session_entries.py:34-118]().

```mermaid
graph LR
    Local["LocalSources"] -->|"build_bind_mounts()"| SM["SessionManager"]
    SM -->|"build_manifest_entries()"| BE["Manifest"]
    SM -->|"build_extra_file_archive()"| BE
```

Sources: [strix/runtime/session_manager.py:1-178](), [tests/test_session_entries.py:1-120]()

For complete details on session caching, bind mounts versus manifest uploads, protected metadata, extra workspace files, and backend registry, see [Sandbox Session Manager](#7.1).

---

## 7.2 Docker Sandbox Client

Strix implements `StrixDockerSandboxClient` and `StrixDockerSandboxSession` (`strix/runtime/docker_client.py`) to subclass and extend the `openai-agents` Docker SDK client [strix/runtime/docker_client.py:1-21](). This integration preserves the container image's entrypoint, injects raw-socket network capabilities (`NET_ADMIN`, `NET_RAW`), sets up host-gateway resolutions (`host.docker.internal`), and enforces resource constraints and container log rotation [strix/runtime/docker_client.py:1-173]().

The sequence below illustrates the instantiation flow between backend invocation and sandbox startup:

**Sandbox Provisioning Sequence**

```mermaid
sequenceDiagram
    participant Orchestrator as RunStrixScan
    participant Backend as BackendsModule
    participant Client as StrixDockerSandboxClient
    participant Docker as DockerDaemon
    
    Orchestrator->>Backend: get_backend("docker")(...)
    Backend->>Client: StrixDockerSandboxClient(...)
    Client->>Docker: client.create(options, manifest)
    Docker-->>Client: ContainerCreated
    Client->>Docker: session.start()
    Docker-->>Client: ContainerRunning
    Client-->>Orchestrator: SandboxSessionActive
```

Sources: [strix/runtime/docker_client.py:1-173](), [strix/runtime/backends.py:20-55]()

For detailed information on container creation, raw-socket capabilities, port resolution, resource caps, and deletion policies, see [Docker Sandbox Client](#7.2).

---

## 7.3 Sandbox Container Image

The container environment is defined by `containers/Dockerfile` and bootstrapped via `containers/docker-entrypoint.sh` [containers/Dockerfile:1-38](), [containers/docker-entrypoint.sh:1-48](). Built on top of `kalilinux/kali-rolling:latest`, the image pre-installs a comprehensive suite of security testing utilities (including `nuclei`, `playwright`, `ffuf`, `httpx`, `katana`, `nmap`, and `sqlmap`), configures system-wide certificate authorities, and initializes user permissions for the `pentester` user [containers/Dockerfile:1-163]().

Sources: [containers/Dockerfile:1-163](), [containers/docker-entrypoint.sh:1-131]()

For deep-dive documentation on preinstalled tooling, certificate trust bootstrapping, and environment configuration, see [Sandbox Container Image](#7.3).

---

## 7.4 Caido Proxy Sidecar

Running alongside the main agent execution loop inside the container, Caido (`caido-cli`) serves as an in-container intercepting HTTP/HTTPS proxy sidecar listening on port `48080` [strix/runtime/session_manager.py:33-35](). The entrypoint script (`containers/docker-entrypoint.sh`) starts the proxy daemon, imports the custom testing CA certificate, verifies the GraphQL API readiness via `curl`, and exports system-wide proxy environment variables (`http_proxy`, `https_proxy`, `ALL_PROXY`) so all command-line tools and browser automation transparently route traffic through Caido [containers/docker-entrypoint.sh:20-118]().

Sources: [containers/docker-entrypoint.sh:20-118](), [strix/runtime/session_manager.py:19-32]()

For specifications on proxy bootstrap (`caido_bootstrap`), handle coordination (`caido_handle`), environment variable configuration, and client lifecycle management, see [Caido Proxy Sidecar](#7.4).

---

