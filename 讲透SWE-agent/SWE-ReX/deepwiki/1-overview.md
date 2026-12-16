<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 1 Overview · fetched 2026-12-02 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/assets/swe-rex-logo-bg.svg](docs/assets/swe-rex-logo-bg.svg)
- [src/swerex/__init__.py](src/swerex/__init__.py)
- [src/swerex/__main__.py](src/swerex/__main__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to SWE-ReX, a runtime interface that enables AI agents to interact with sandboxed shell environments. SWE-ReX abstracts infrastructure provisioning and command execution, allowing agent code to remain unchanged whether commands run locally, in containers, or on cloud platforms.

For detailed information about specific subsystems, see:
- Installation and setup: [Installation](#1.1)
- Getting started examples: [Quick Start Guide](#1.2)
- System architecture details: [Architecture](#2)
- Individual deployment types: [Deployment System](#4)
- Runtime implementations: [Runtime System](#3)

Sources: [README.md:1-74](), [src/swerex/__init__.py:1-6]()

## What is SWE-ReX

SWE-ReX (SWE-agent Remote Execution Framework) is a Python package that provides a unified interface for executing shell commands across different infrastructure backends. The system enables AI agents to:

- Execute commands in interactive shell sessions with automatic output capture and exit code retrieval
- Use interactive command-line tools (e.g., `ipython`, `gdb`, `vim`) within sessions
- Manage multiple concurrent shell sessions per runtime instance
- Scale horizontally by running 100+ agents in parallel on cloud platforms
- Switch between local, containerized, and cloud execution without code changes

The package name is `swe-rex` on PyPI, and the remote server executable is named `swerex-remote`.

Sources: [README.md:5-23](), [src/swerex/__init__.py:4-5]()

## Core Capabilities

SWE-ReX provides three primary capabilities:

| Capability | Description | Key Component |
|------------|-------------|---------------|
| **Session Management** | Create and manage interactive bash sessions with persistent state | `BashSession` |
| **Command Execution** | Execute commands with syntax validation, output capture, and exit code handling | `LocalRuntime.run_in_session()` |
| **Infrastructure Abstraction** | Deploy to local, Docker, Modal, Fargate, Daytona, or remote backends | `DeploymentConfig` factory |

The system handles:
- Multi-line commands and heredocs
- Interactive tool integration (ipython, gdb)
- Command timeout and interruption
- File upload/download operations
- Exception propagation across network boundaries

Sources: [README.md:17-22]()

## System Architecture Overview

SWE-ReX is organized into three architectural layers that separate concerns between infrastructure provisioning, runtime management, and command execution:

```mermaid
graph TB
    subgraph "Client Layer"
        Client["AI Agent Code"]
    end
    
    subgraph "Deployment Layer"
        Factory["DeploymentConfig<br/>Factory Pattern"]
        Local["LocalDeployment"]
        Docker["DockerDeployment"]
        Cloud["Modal/Fargate/Daytona<br/>Deployments"]
        Remote["RemoteDeployment"]
    end
    
    subgraph "Runtime Layer"
        AbstractRT["AbstractRuntime<br/>Interface"]
        LocalRT["LocalRuntime"]
        RemoteRT["RemoteRuntime"]
    end
    
    subgraph "Server Layer"
        FastAPI["FastAPI Server<br/>(swerex-remote)"]
    end
    
    subgraph "Execution Layer"
        BashSess["BashSession"]
        Pexpect["pexpect.spawn"]
        Subprocess["subprocess.run"]
    end
    
    Client --> Factory
    Factory --> Local & Docker & Cloud & Remote
    
    Local --> LocalRT
    Docker --> LocalRT
    Cloud --> RemoteRT
    Remote --> RemoteRT
    
    LocalRT -.implements.-> AbstractRT
    RemoteRT -.implements.-> AbstractRT
    
    RemoteRT -->|"HTTP/JSON"| FastAPI
    FastAPI --> LocalRT
    
    LocalRT --> BashSess
    LocalRT --> Subprocess
    BashSess --> Pexpect
    
    style Factory fill:#f9f9f9
    style AbstractRT fill:#f9f9f9
    style FastAPI fill:#f9f9f9
```

**Diagram: Three-Layer Architecture**

The architecture separates:
1. **Deployment Layer**: Infrastructure provisioning (containers, VMs, remote servers)
2. **Runtime Layer**: Unified command execution interface
3. **Execution Layer**: Low-level shell interaction via `pexpect`

Sources: [src/swerex/deployment/config.py:1-100](), [src/swerex/runtime/abstract.py:1-50](), [src/swerex/server.py:1-50]()

## Component Hierarchy and Code Mapping

The following diagram maps system components to their concrete implementations in the codebase:

```mermaid
graph TB
    subgraph "src/swerex/deployment/"
        ConfigPy["config.py<br/>DeploymentConfig"]
        LocalPy["local.py<br/>LocalDeployment"]
        DockerPy["docker.py<br/>DockerDeployment"]
        ModalPy["modal_deployment.py<br/>ModalDeployment"]
        FargatePy["fargate.py<br/>FargateDeployment"]
        DaytonaPy["daytona.py<br/>DaytonaDeployment"]
        RemotePy["remote.py<br/>RemoteDeployment"]
    end
    
    subgraph "src/swerex/runtime/"
        AbstractPy["abstract.py<br/>AbstractRuntime"]
        LocalRTPy["local.py<br/>LocalRuntime"]
        RemoteRTPy["remote.py<br/>RemoteRuntime"]
        DummyPy["dummy.py<br/>DummyRuntime"]
    end
    
    subgraph "src/swerex/"
        ServerPy["server.py<br/>FastAPI app"]
        SessionPy["bash_session.py<br/>BashSession"]
    end
    
    ConfigPy --> LocalPy & DockerPy & ModalPy & FargatePy & DaytonaPy & RemotePy
    
    LocalPy --> LocalRTPy
    DockerPy --> LocalRTPy
    ModalPy --> RemoteRTPy
    FargatePy --> RemoteRTPy
    DaytonaPy --> RemoteRTPy
    RemotePy --> RemoteRTPy
    
    AbstractPy --> LocalRTPy & RemoteRTPy & DummyPy
    
    ServerPy --> LocalRTPy
    LocalRTPy --> SessionPy
    
    RemoteRTPy -.HTTP.-> ServerPy
```

**Diagram: Source File Organization**

Sources: [src/swerex/deployment/config.py:1-100](), [src/swerex/runtime/abstract.py:1-50](), [src/swerex/runtime/local.py:1-50](), [src/swerex/runtime/remote.py:1-50](), [src/swerex/bash_session.py:1-50](), [src/swerex/server.py:1-50]()

## Deployment System

The deployment system uses a factory pattern with discriminated unions to instantiate different infrastructure backends. The `DeploymentConfig` type is a union of six concrete deployment configurations:

| Deployment Type | Runtime | Use Case | Configuration Class |
|----------------|---------|----------|---------------------|
| **Local** | LocalRuntime | Development on host | `LocalDeploymentConfig` |
| **Docker** | LocalRuntime | Containerized testing | `DockerDeploymentConfig` |
| **Modal** | RemoteRuntime | Serverless cloud | `ModalDeploymentConfig` |
| **Fargate** | RemoteRuntime | AWS ECS containers | `FargateDeploymentConfig` |
| **Daytona** | RemoteRuntime | Dev workspaces | `DaytonaDeploymentConfig` |
| **Remote** | RemoteRuntime | Pre-existing servers | `RemoteDeploymentConfig` |

Each deployment handles:
- Infrastructure provisioning (`start()` method)
- Runtime creation and initialization
- Health checking (`wait_until_alive()`)
- Cleanup (`stop()` method)

Sources: [src/swerex/deployment/config.py:1-100](), [src/swerex/deployment/local.py:1-50](), [src/swerex/deployment/docker.py:1-50](), [src/swerex/deployment/modal_deployment.py:1-50]()

## Runtime Abstraction

The `AbstractRuntime` class defines a consistent interface for all runtime implementations:

```mermaid
graph LR
    subgraph "AbstractRuntime Interface"
        IsAlive["is_alive()"]
        CreateSess["create_session()"]
        RunInSess["run_in_session()"]
        CloseSess["close_session()"]
        Execute["execute()"]
        ReadFile["read_file()"]
        WriteFile["write_file()"]
        Upload["upload()"]
        Close["close()"]
    end
    
    subgraph "LocalRuntime Implementation"
        Sessions["Dict[name, BashSession]"]
        Pexpect["pexpect shell mgmt"]
        Subprocess["subprocess.run"]
    end
    
    subgraph "RemoteRuntime Implementation"
        HTTPClient["aiohttp.ClientSession"]
        Auth["X-API-Key header"]
        Idempotency["X-Request-ID"]
    end
    
    IsAlive & CreateSess & RunInSess & CloseSess & Execute & ReadFile & WriteFile & Upload & Close --> Sessions & Pexpect & Subprocess
    IsAlive & CreateSess & RunInSess & CloseSess & Execute & ReadFile & WriteFile & Upload & Close --> HTTPClient & Auth & Idempotency
```

**Diagram: Runtime Interface and Implementations**

Both `LocalRuntime` and `RemoteRuntime` implement the same nine methods, ensuring that agent code is portable across deployment types. The key difference is that `RemoteRuntime` translates method calls to HTTP requests sent to a `FastAPI` server running on the remote infrastructure.

Sources: [src/swerex/runtime/abstract.py:1-100](), [src/swerex/runtime/local.py:1-100](), [src/swerex/runtime/remote.py:1-100]()

## Execution Model

Command execution flows through multiple layers with validation and state management:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant RT as "Runtime"
    participant Sess as "BashSession"
    participant Shell as "pexpect shell"
    
    Agent->>RT: "create_session(name='default')"
    RT->>Sess: "BashSession.__init__()"
    Sess->>Shell: "spawn('/usr/bin/env bash')"
    Sess->>Shell: "Set PS1 prompt"
    Shell-->>Sess: "Ready signal"
    Sess-->>RT: "CreateBashSessionResponse"
    RT-->>Agent: "Session created"
    
    Agent->>RT: "run_in_session(command='ls -la')"
    RT->>Sess: "execute_command()"
    Sess->>Sess: "bashlex.parse() validation"
    Sess->>Shell: "sendline(command)"
    Sess->>Shell: "expect(PS1)"
    Shell-->>Sess: "Output + exit code"
    Sess-->>RT: "BashObservation"
    RT-->>Agent: "Observation object"
    
    Agent->>RT: "close_session(name='default')"
    RT->>Sess: "terminate()"
    Sess->>Shell: "close()"
```

**Diagram: Command Execution Flow**

The execution model provides:
- Syntax validation using `bashlex` before execution
- PS1 prompt-based completion detection
- Automatic exit code retrieval via `echo $?`
- Support for multi-line commands and heredocs
- Interactive tool handling with custom expect patterns

Sources: [src/swerex/bash_session.py:1-100](), [src/swerex/runtime/local.py:100-200]()

## Client-Server Architecture for Remote Execution

For cloud deployments (Modal, Fargate, Daytona), SWE-ReX uses a client-server architecture:

```mermaid
graph TB
    subgraph "Client Side (Agent Host)"
        AgentCode["AI Agent Code"]
        RemoteRT["RemoteRuntime"]
        HTTPClient["aiohttp client"]
    end
    
    subgraph "Server Side (Cloud/Remote)"
        FastAPIApp["FastAPI app<br/>uvicorn server"]
        Middleware["Auth & Idempotency<br/>Middleware"]
        Endpoints["HTTP Endpoints<br/>/create_session<br/>/run_in_session<br/>/execute<br/>/read_file<br/>/write_file<br/>/upload"]
        LocalRT["LocalRuntime"]
        Sessions["BashSession pool"]
    end
    
    AgentCode --> RemoteRT
    RemoteRT --> HTTPClient
    HTTPClient -->|"POST + JSON"| FastAPIApp
    FastAPIApp --> Middleware
    Middleware --> Endpoints
    Endpoints --> LocalRT
    LocalRT --> Sessions
```

**Diagram: Remote Execution Architecture**

The server component (`swerex-remote` executable) wraps `LocalRuntime` with HTTP endpoints, enabling:
- Authentication via `X-API-Key` header
- Idempotent request handling via `X-Request-ID`
- Exception serialization and remote propagation
- File upload via multipart/form-data

Sources: [src/swerex/server.py:1-200](), [src/swerex/runtime/remote.py:1-200](), [src/swerex/__main__.py:1-4]()

## Design Patterns

SWE-ReX employs several design patterns:

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Factory** | `DeploymentConfig` discriminated union | Type-safe deployment instantiation |
| **Abstract Interface** | `AbstractRuntime` base class | Uniform API across runtimes |
| **Proxy** | `RemoteRuntime` → HTTP → `LocalRuntime` | Transparent remote execution |
| **Session Pool** | `LocalRuntime._sessions` dict | Multiple concurrent shell sessions |
| **Exception Transfer** | `_ExceptionTransfer` model | Remote exception reconstruction |

The discriminated union pattern is used extensively for type safety:
- `DeploymentConfig` uses `type` field discriminator
- `CreateSessionRequest` uses `session_type` discriminator
- `Action` uses `action_type` discriminator
- `Observation` uses `session_type` discriminator

Sources: [src/swerex/deployment/config.py:1-100](), [src/swerex/runtime/abstract.py:1-50](), [src/swerex/exceptions.py:1-100]()

## Data Flow Example

A complete execution flow from agent to shell:

```mermaid
graph LR
    Agent["Agent calls<br/>runtime.run_in_session()"]
    Config["DeploymentConfig<br/>discriminates type"]
    Deploy["Deployment.start()<br/>provisions infra"]
    Runtime["Runtime instance<br/>(Local or Remote)"]
    Request["BashAction request<br/>Pydantic model"]
    Session["BashSession executes<br/>via pexpect"]
    Response["BashObservation<br/>with output + exit_code"]
    
    Agent --> Config
    Config --> Deploy
    Deploy --> Runtime
    Runtime --> Request
    Request --> Session
    Session --> Response
    Response --> Agent
```

**Diagram: End-to-End Data Flow**

Sources: [src/swerex/deployment/config.py:1-50](), [src/swerex/runtime/abstract.py:1-50](), [src/swerex/bash_session.py:1-50]()

## Scaling Model

SWE-ReX supports horizontal scaling for parallel agent execution:

- **Single Agent**: One deployment → one runtime → multiple sessions
- **Multiple Agents**: N deployments → N runtimes → N×M sessions total
- **Cloud Scaling**: Cloud deployments create separate sandboxes/containers per runtime instance

Example: Running 100 agents on Modal creates 100 `ModalDeployment` instances, each provisioning a Modal sandbox with a `FastAPI` server and `LocalRuntime`. Each runtime can manage multiple concurrent `BashSession` instances.

Sources: [README.md:28-36](), [src/swerex/deployment/modal_deployment.py:1-50]()

## Package Structure

The package is organized as:

```
src/swerex/
├── __init__.py           # Package version and constants
├── __main__.py           # Entry point for swerex-remote server
├── server.py             # FastAPI application
├── bash_session.py       # BashSession implementation
├── exceptions.py         # Exception hierarchy
├── deployment/           # Deployment configurations and implementations
│   ├── config.py         # DeploymentConfig union type
│   ├── local.py          # LocalDeployment
│   ├── docker.py         # DockerDeployment
│   ├── modal_deployment.py  # ModalDeployment
│   ├── fargate.py        # FargateDeployment
│   ├── daytona.py        # DaytonaDeployment
│   └── remote.py         # RemoteDeployment
└── runtime/              # Runtime implementations
    ├── abstract.py       # AbstractRuntime interface
    ├── local.py          # LocalRuntime
    ├── remote.py         # RemoteRuntime
    └── dummy.py          # DummyRuntime for testing
```

Sources: [src/swerex/__init__.py:1-6](), [src/swerex/__main__.py:1-4]()

---

