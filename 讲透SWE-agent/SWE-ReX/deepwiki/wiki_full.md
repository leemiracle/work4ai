# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/swe-rex-logo-bg.svg](docs/assets/swe-rex-logo-bg.svg)
- [pyproject.toml](pyproject.toml)

</details>



This page provides comprehensive instructions for installing the SWE-ReX (Software Engineering Remote Execution) framework. It covers basic installation, optional dependencies for different deployment types, system requirements, and development setup. For information about getting started with SWE-ReX after installation, see the [Quick Start Guide](#1.2).

## System Requirements

Before installing SWE-ReX, ensure your environment meets these requirements:

- Python 3.10 or higher
- pip package manager
- Optional: Docker (for Docker deployments)
- Optional: AWS account (for Fargate deployments)
- Optional: Modal account (for Modal deployments)

Sources: [pyproject.toml:12]()

## Basic Installation

SWE-ReX can be installed using pip:

```bash
pip install swe-rex
```

This installs the core package with the following dependencies:

| Dependency | Purpose |
|------------|---------|
| fastapi | API framework for the server component |
| uvicorn | ASGI server for FastAPI |
| requests | HTTP library for API interactions |
| pydantic | Data validation and settings management |
| pexpect | Shell interaction and process control |
| bashlex | Bash command parsing |
| python-multipart | Multipart form data parsing |
| rich | Enhanced terminal output |

The basic installation supports `LocalDeployment`, `RemoteDeployment`, and `DummyDeployment` classes.

Sources: [README.md:40-42](), [pyproject.toml:33-42]()

## Optional Dependencies

### Modal Support

To enable Modal cloud deployments:

```bash
pip install 'swe-rex[modal]'
```

This installs additional dependencies:
- `modal`: Modal cloud platform SDK
- `boto3`: AWS SDK for Python

The Modal option enables the use of the `ModalDeployment` class.

Sources: [README.md:43-44](), [pyproject.toml:59-62]()

### Fargate Support

To enable AWS Fargate deployments:

```bash
pip install 'swe-rex[fargate]'
```

This installs:
- `boto3`: AWS SDK for Python

The Fargate option enables the use of the `FargateDeployment` class.

Sources: [README.md:45-46](), [pyproject.toml:63-65]()

## Development Setup

For development purposes, install all dependencies:

```bash
pip install 'swe-rex[dev]'
```

This includes:
- All optional dependencies (Modal and Fargate)
- Documentation tools (mkdocs-material, mkdocstrings, etc.)
- Testing tools (pytest, pytest-cov, pytest-asyncio)
- Development tools (pre-commit)

Sources: [README.md:47-48](), [pyproject.toml:44-58]()

## Installation and Deployment Relationship

The diagram below shows how different installation options enable specific deployment types in SWE-ReX:

```mermaid
graph TD
    Basic["pip install swe-rex"] --> LocalDep["LocalDeployment"]
    Basic --> RemoteDep["RemoteDeployment"]
    Basic --> DummyDep["DummyDeployment"]
    
    Modal["pip install 'swe-rex[modal]'"] -.-> Basic
    Modal --> ModalDep["ModalDeployment"]
    
    Fargate["pip install 'swe-rex[fargate]'"] -.-> Basic
    Fargate --> FargateDep["FargateDeployment"]
    
    Docker["Docker installation"] --> DockerDep["DockerDeployment"]
    
    Dev["pip install 'swe-rex[dev]'"] -.-> Modal
    Dev -.-> Fargate
```

Sources: [README.md:40-48](), [pyproject.toml:44-65]()

## Dependency Structure

This diagram illustrates the core and optional dependencies of SWE-ReX:

```mermaid
graph TD
    swerex["swerex package"] --> fastapi["fastapi"]
    swerex --> uvicorn["uvicorn"]
    swerex --> requests["requests"]
    swerex --> pydantic["pydantic >= 2"]
    swerex --> pexpect["pexpect"]
    swerex --> bashlex["bashlex"]
    swerex --> multipart["python-multipart"]
    swerex --> rich["rich"]
    
    modal_opt["swerex[modal]"] -.-> swerex
    modal_opt --> modal["modal package"]
    modal_opt --> boto3_modal["boto3 (AWS SDK)"]
    
    fargate_opt["swerex[fargate]"] -.-> swerex
    fargate_opt --> boto3_fargate["boto3 (AWS SDK)"]
    
    dev_opt["swerex[dev]"] -.-> modal_opt
    dev_opt -.-> fargate_opt
    dev_opt --> testing["Testing Tools (pytest)"]
    dev_opt --> docs["Documentation (mkdocs)"]
    dev_opt --> precommit["pre-commit"]
```

Sources: [pyproject.toml:33-65]()

## Docker Installation

If you plan to use `DockerDeployment`, you need Docker installed on your system:

1. Install Docker for your operating system
2. Verify the installation by running:
   ```bash
   docker --version
   ```
3. Ensure the Docker daemon is running

No additional Python packages are required for Docker support beyond the base installation.

## Verifying Installation

After installation, verify that SWE-ReX is properly installed:

```python
import swerex
print(swerex.__version__)
```

You can also verify the installation by checking available deployment types:

```python
from swerex.config import get_deployment
from swerex.config.local_deployment import LocalDeploymentConfig

# Test if basic deployment works
deployment = get_deployment(LocalDeploymentConfig())
print(f"Deployment type: {type(deployment).__name__}")
deployment.start()
print(f"Deployment alive: {deployment.is_alive()}")
deployment.stop()
```

For optional dependencies, import their corresponding modules to verify installation:

```python
# Test Modal support
try:
    from swerex.config.modal_deployment import ModalDeploymentConfig
    print("Modal support installed")
except ImportError:
    print("Modal support not installed")

# Test Fargate support
try:
    from swerex.config.fargate_deployment import FargateDeploymentConfig
    print("Fargate support installed")
except ImportError:
    print("Fargate support not installed")
```

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/assets/swe-rex-logo-bg.svg](docs/assets/swe-rex-logo-bg.svg)
- [docs/examples.py](docs/examples.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This guide provides practical examples for using SWE-ReX to execute commands in sandboxed environments. It covers basic deployment creation, session management, command execution, and common usage patterns. For installation instructions, see [Installation](#1.1). For detailed architecture concepts, see [Architecture](#2).

## Basic Workflow

SWE-ReX follows a three-step workflow: deploy an environment, create sessions, and execute commands. The diagram below shows the typical execution flow:

```mermaid
sequenceDiagram
    participant User as "Your Code"
    participant Deployment as "Deployment"
    participant Runtime as "Runtime"
    participant Session as "BashSession"
    
    User->>Deployment: "deployment.start()"
    Deployment->>Runtime: "Create runtime"
    Runtime-->>User: "Ready"
    
    User->>Runtime: "create_session()"
    Runtime->>Session: "Initialize bash shell"
    Session-->>User: "Session created"
    
    loop "Execute commands"
        User->>Runtime: "run_in_session()"
        Runtime->>Session: "Execute command"
        Session-->>User: "BashObservation"
    end
    
    User->>Runtime: "close_session()"
    User->>Deployment: "deployment.stop()"
```

**Sources:** [README.md:12-23](), [docs/examples.py:1-26]()

## Your First SWE-ReX Program

The simplest way to start is with `LocalDeployment`, which runs commands directly on your host machine:

```python
import asyncio
from swerex.deployment.local import LocalDeployment
from swerex.runtime.abstract import (
    BashAction,
    CreateBashSessionRequest,
    CloseBashSessionRequest,
)

# Create and start a deployment
deployment = LocalDeployment()
await deployment.start()

# Get the runtime
runtime = deployment.runtime

# Check if runtime is alive
print(await runtime.is_alive())  # Returns IsAliveResponse

# Create a bash session
response = await runtime.create_session(CreateBashSessionRequest())
print(response)  # CreateSessionResponse with session details

# Run a command
action = BashAction(command="echo 'Hello, SWE-ReX!'")
observation = await runtime.run_in_session(action)
print(observation.output)  # "Hello, SWE-ReX!"
print(observation.exit_code)  # 0

# Close the session
await runtime.close_session(CloseBashSessionRequest())

# Stop the deployment
await deployment.stop()
```

This example demonstrates the core API: `create_session()`, `run_in_session()`, and `close_session()`. All methods are asynchronous and return typed responses.

**Sources:** [docs/examples.py:1-26](), [swerex/deployment/local.py]()

## Core Data Models

SWE-ReX uses Pydantic models for type-safe request/response handling:

```mermaid
graph TB
    subgraph "Request Models"
        CreateBashSessionRequest["CreateBashSessionRequest<br/>session_type='bash'<br/>session_name='default'<br/>startup_commands"]
        BashAction["BashAction<br/>action_type='bash'<br/>command<br/>is_interactive_command<br/>expect<br/>timeout"]
        CloseBashSessionRequest["CloseBashSessionRequest<br/>session_type='bash'<br/>session_name='default'"]
    end
    
    subgraph "Response Models"
        CreateSessionResponse["CreateSessionResponse<br/>session_name<br/>session_type"]
        BashObservation["BashObservation<br/>output<br/>exit_code<br/>session_type"]
        CloseSessionResponse["CloseSessionResponse<br/>success"]
    end
    
    CreateBashSessionRequest-->CreateSessionResponse
    BashAction-->BashObservation
    CloseBashSessionRequest-->CloseSessionResponse
```

**Sources:** [swerex/runtime/abstract.py](), [10.1](#10.1), [10.2](#10.2)

## Working with Sessions

Sessions maintain persistent shell state. You can create multiple sessions with different names:

```python
# Create a default session
await runtime.create_session(CreateBashSessionRequest())

# Create a named session
await runtime.create_session(
    CreateBashSessionRequest(session_name="python_session")
)

# Run commands in different sessions
action1 = BashAction(command="export VAR=value")
await runtime.run_in_session(action1)  # Uses 'default' session

action2 = BashAction(
    command="python",
    session_name="python_session"
)
await runtime.run_in_session(action2)

# Close specific session
await runtime.close_session(
    CloseBashSessionRequest(session_name="python_session")
)
```

Environment variables and working directories persist within a session but are isolated between sessions.

**Sources:** [swerex/runtime/local.py](), [6.1](#6.1)

## Running Commands

The `BashAction` model provides fine-grained control over command execution:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `command` | `str` | The bash command to execute |
| `session_name` | `str` | Target session (default: `"default"`) |
| `timeout` | `float \| None` | Maximum execution time in seconds |
| `is_interactive_command` | `bool` | Whether command launches interactive tool |
| `is_interactive_quit` | `bool` | Whether command exits interactive tool |
| `expect` | `list[str] \| None` | Expected prompts for interactive commands |
| `require_exit_code_correct` | `bool` | Raise exception on non-zero exit code |

```python
# Basic command with timeout
action = BashAction(
    command="sleep 2 && echo done",
    timeout=5.0
)
obs = await runtime.run_in_session(action)

# Command that may fail (don't raise on non-zero)
action = BashAction(
    command="ls /nonexistent",
    require_exit_code_correct=False
)
obs = await runtime.run_in_session(action)
print(obs.exit_code)  # Will be non-zero, but no exception raised
```

**Sources:** [swerex/runtime/abstract.py](), [6.4](#6.4)

## Interactive Commands

SWE-ReX supports interactive tools like Python, IPython, GDB, and Node.js REPL:

```python
# Enter Python REPL
action = BashAction(
    command="python",
    is_interactive_command=True,
    expect=[">>> "]
)
obs = await runtime.run_in_session(action)
print(obs.output)  # Shows Python startup message

# Run Python code
action = BashAction(
    command="print('hello world')",
    is_interactive_command=True,
    expect=[">>> "]
)
obs = await runtime.run_in_session(action)
print(obs.output)  # "hello world"

# Exit Python REPL
action = BashAction(
    command="quit()\n",
    is_interactive_quit=True
)
obs = await runtime.run_in_session(action)
```

The `expect` parameter tells SWE-ReX what prompt to wait for. The system uses `pexpect` internally to detect command completion.

**Sources:** [docs/examples.py:18-20](), [6.3](#6.3)

## File Operations

SWE-ReX provides direct file access without shell commands:

```python
from swerex.runtime.abstract import (
    ReadFileRequest,
    WriteFileRequest,
    Command,
)

# Read a file
read_req = ReadFileRequest(path="/tmp/myfile.txt")
response = await runtime.read_file(read_req)
print(response.content)  # File contents as string

# Write a file
write_req = WriteFileRequest(
    path="/tmp/output.txt",
    content="Hello from SWE-ReX"
)
response = await runtime.write_file(write_req)
print(response.success)  # True

# Execute a one-off command (not in a session)
cmd = Command(command="ls -la /tmp")
response = await runtime.execute(cmd)
print(response.output)
```

File operations are useful for injecting code, reading logs, or extracting results without parsing command output.

**Sources:** [swerex/runtime/abstract.py](), [3.3](#3.3)

## Using Different Deployments

SWE-ReX supports multiple deployment types with identical runtime APIs:

```mermaid
graph LR
    subgraph "Deployment Types"
        LD["LocalDeployment<br/>Host machine"]
        DD["DockerDeployment<br/>Container"]
        MD["ModalDeployment<br/>Cloud sandbox"]
        FD["FargateDeployment<br/>AWS ECS"]
    end
    
    subgraph "Runtime API"
        API["create_session()<br/>run_in_session()<br/>close_session()<br/>read_file()<br/>write_file()"]
    end
    
    LD-->API
    DD-->API
    MD-->API
    FD-->API
```

### Docker Deployment

```python
from swerex.deployment.docker import DockerDeployment, DockerDeploymentConfig

config = DockerDeploymentConfig(
    image="python:3.11",
    platform="linux/amd64",  # For Mac users
)

deployment = DockerDeployment(config)
await deployment.start()
runtime = deployment.runtime

# Use runtime exactly as with LocalDeployment
await runtime.create_session(CreateBashSessionRequest())
# ... commands ...
await deployment.stop()
```

### Modal Deployment

```python
from swerex.deployment.modal_deployment import ModalDeployment, ModalDeploymentConfig

config = ModalDeploymentConfig(
    image="python:3.11",
    timeout=3600,
)

deployment = ModalDeployment(config)
await deployment.start()
runtime = deployment.runtime

# Runtime is RemoteRuntime but API is identical
await runtime.create_session(CreateBashSessionRequest())
# ... commands ...
await deployment.stop()
```

The key insight: **agent code never changes** between deployment types. Only the deployment configuration changes.

**Sources:** [README.md:14-15](), [4.2](#4.2), [4.4](#4.4), [Diagram 3 in high-level architecture]

## Deployment Configuration Pattern

All deployments use a configuration-driven factory pattern:

```python
from swerex.deployment.config import get_deployment_cls
from swerex.deployment.local import LocalDeploymentConfig
from swerex.deployment.docker import DockerDeploymentConfig

# Get deployment class from config
config = LocalDeploymentConfig()
deployment_cls = get_deployment_cls(config)
deployment = deployment_cls(config)

# Or use the union type directly
from swerex.deployment.config import DeploymentConfig

def create_deployment(config: DeploymentConfig):
    deployment_cls = get_deployment_cls(config)
    return deployment_cls(config)

# Works with any config type
local_config = LocalDeploymentConfig()
docker_config = DockerDeploymentConfig(image="ubuntu:22.04")

deployment1 = create_deployment(local_config)
deployment2 = create_deployment(docker_config)
```

This pattern enables runtime selection of deployment types based on configuration files.

**Sources:** [swerex/deployment/config.py](), [4.1](#4.1)

## Error Handling

SWE-ReX raises typed exceptions for different error conditions:

```python
from swerex.exceptions import (
    NonZeroExitCode,
    CommandTimeout,
    SessionDoesNotExist,
    BashIncorrectSyntax,
)

try:
    action = BashAction(command="exit 1")
    await runtime.run_in_session(action)
except NonZeroExitCode as e:
    print(f"Command failed with exit code {e.exit_code}")
    print(f"Output: {e.output}")

try:
    action = BashAction(command="sleep 100", timeout=1.0)
    await runtime.run_in_session(action)
except CommandTimeout:
    print("Command timed out")

try:
    action = BashAction(command="if [", session_name="default")
    await runtime.run_in_session(action)
except BashIncorrectSyntax as e:
    print(f"Invalid bash syntax: {e.message}")
```

For remote deployments, exceptions are serialized and reconstructed on the client side, maintaining type information.

**Sources:** [swerex/exceptions.py](), [7.1](#7.1), [7.2](#7.2)

## Common Patterns

### Context Manager Pattern

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def runtime_with_session(deployment_config):
    deployment = get_deployment_cls(deployment_config)(deployment_config)
    await deployment.start()
    runtime = deployment.runtime
    
    await runtime.create_session(CreateBashSessionRequest())
    try:
        yield runtime
    finally:
        await runtime.close_session(CloseBashSessionRequest())
        await deployment.stop()

# Usage
async with runtime_with_session(LocalDeploymentConfig()) as runtime:
    action = BashAction(command="echo test")
    obs = await runtime.run_in_session(action)
```

### Parallel Execution

```python
import asyncio

async def run_agent(agent_id: int, config: DeploymentConfig):
    deployment = get_deployment_cls(config)(config)
    await deployment.start()
    runtime = deployment.runtime
    
    await runtime.create_session(CreateBashSessionRequest())
    # ... agent logic ...
    await deployment.stop()

# Run 10 agents in parallel
configs = [ModalDeploymentConfig(image="python:3.11") for _ in range(10)]
await asyncio.gather(*[run_agent(i, configs[i]) for i in range(10)])
```

This pattern enables massive parallelization on cloud platforms as mentioned in the README.

**Sources:** [README.md:28](), [tests/conftest.py:65-73]()

## Complete Example

Here's a complete example showing multiple patterns:

```python
import asyncio
from swerex.deployment.local import LocalDeployment, LocalDeploymentConfig
from swerex.runtime.abstract import (
    BashAction,
    CreateBashSessionRequest,
    CloseBashSessionRequest,
    WriteFileRequest,
    ReadFileRequest,
)

async def main():
    # Setup
    config = LocalDeploymentConfig()
    deployment = LocalDeployment(config)
    await deployment.start()
    runtime = deployment.runtime
    
    # Create session
    await runtime.create_session(CreateBashSessionRequest())
    
    # Write a Python script
    script = """
import sys
print("Hello from SWE-ReX!")
print("Python version:", sys.version)
"""
    await runtime.write_file(WriteFileRequest(
        path="/tmp/script.py",
        content=script
    ))
    
    # Execute the script
    action = BashAction(command="python /tmp/script.py")
    obs = await runtime.run_in_session(action)
    print(obs.output)
    
    # Interactive Python session
    await runtime.run_in_session(BashAction(
        command="python",
        is_interactive_command=True,
        expect=[">>> "]
    ))
    
    obs = await runtime.run_in_session(BashAction(
        command="import os; print(os.getcwd())",
        is_interactive_command=True,
        expect=[">>> "]
    ))
    print("Current directory:", obs.output)
    
    await runtime.run_in_session(BashAction(
        command="quit()\n",
        is_interactive_quit=True
    ))
    
    # Cleanup
    await runtime.close_session(CloseBashSessionRequest())
    await deployment.stop()

asyncio.run(main())
```

**Sources:** [docs/examples.py:1-26](), [swerex/runtime/abstract.py]()

## Next Steps

- **Configuration:** See [Configuration](#1.3) for package setup and entry points
- **Architecture:** See [Architecture](#2) for system design patterns
- **Deployment Types:** See [Deployment System](#4) for detailed deployment options
- **Runtime Details:** See [Runtime System](#3) for `LocalRuntime` and `RemoteRuntime` internals
- **Testing:** See [Testing Infrastructure](#8) for test fixtures and strategies

**Sources:** [README.md:52](), [Table of Contents in prompt]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [pyproject.toml](pyproject.toml)
- [src/swerex/__init__.py](src/swerex/__init__.py)
- [src/swerex/__main__.py](src/swerex/__main__.py)

</details>



This document covers SWE-ReX's package-level configuration, including metadata, dependencies, entry points, and development tooling. For runtime deployment configuration, see [Deployment Configuration](#4.1). For Pydantic configuration models used at runtime, see [Configuration Models](#10.3).

## Purpose and Scope

SWE-ReX is configured as a Python package through `pyproject.toml`, which defines package metadata, dependencies, build system, entry points, and development tool settings. This page documents the package structure, dependency management, and tool configurations that enable SWE-ReX's distribution and development workflow.

Sources: [pyproject.toml:1-253](), [src/swerex/__init__.py:1-6]()

## Package Metadata and Versioning

### Basic Package Information

The package is defined with the following metadata:

| Field | Value |
|-------|-------|
| Package Name | `swe-rex` |
| Python Version | `>=3.10` |
| License | MIT License |
| Authors | Kilian Lieret, Carlos E. Jimenez, John Yang |
| Homepage | https://swe-rex.com |
| Source Repository | http://github.com/SWE-agent/SWE-rex |

Sources: [pyproject.toml:6-19](), [pyproject.toml:85-89]()

### Version Management

The package version is dynamically read from `swerex.__version__` at build time:

```mermaid
graph LR
    pyproject["pyproject.toml"]
    init["src/swerex/__init__.py"]
    version["__version__ = '1.4.0'"]
    
    pyproject -->|"[tool.setuptools.dynamic]<br/>version = {attr = 'swerex.__version__'}"| init
    init -->|defines| version
```

**Version Extraction Flow**: The `setuptools` build backend extracts the version from `__version__` in [src/swerex/__init__.py:1](), as configured in [pyproject.toml:75-76](). This pattern allows version bumps to occur in a single location without editing `pyproject.toml`.

Sources: [pyproject.toml:8](), [pyproject.toml:75-76](), [src/swerex/__init__.py:1]()

### Package Constants

The `__init__.py` file defines package-level constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `__version__` | `"1.4.0"` | Package version string |
| `REMOTE_EXECUTABLE_NAME` | `"swerex-remote"` | Name of the CLI entry point |
| `PACKAGE_NAME` | `"swe-rex"` | PyPI package name |

Sources: [src/swerex/__init__.py:1-6]()

## Dependency Management

### Core Dependencies

```mermaid
graph TB
    swerex["swe-rex package"]
    
    subgraph "Web Framework"
        fastapi["fastapi"]
        uvicorn["uvicorn"]
        multipart["python-multipart"]
    end
    
    subgraph "HTTP Client"
        requests["requests"]
    end
    
    subgraph "Data Validation"
        pydantic["pydantic>=2"]
    end
    
    subgraph "Process Management"
        pexpect["pexpect"]
    end
    
    subgraph "Shell Parsing"
        bashlex["bashlex"]
    end
    
    subgraph "CLI/Output"
        rich["rich"]
    end
    
    swerex --> fastapi
    swerex --> uvicorn
    swerex --> multipart
    swerex --> requests
    swerex --> pydantic
    swerex --> pexpect
    swerex --> bashlex
    swerex --> rich
```

**Core Dependencies Purpose**:
- **fastapi** + **uvicorn**: Power the remote server (see [Server Component](#5))
- **python-multipart**: Enable file upload handling in FastAPI endpoints
- **requests**: Used by `RemoteRuntime` for HTTP communication (see [Remote Runtime](#3.2))
- **pydantic>=2**: Type validation and serialization for all data models (see [Data Models](#10))
- **pexpect**: Interactive shell process management in `BashSession` (see [Bash Session Management](#6.1))
- **bashlex**: Command syntax validation (see [Command Parsing and Validation](#6.2))
- **rich**: Terminal output formatting for CLI tools

Sources: [pyproject.toml:33-42]()

### Optional Dependencies

SWE-ReX provides optional dependency groups for different deployment targets and development:

```mermaid
graph TB
    base["swe-rex<br/>(core package)"]
    
    subgraph "Cloud Deployments"
        modal_deps["modal extra"]
        modal_pkg["modal>=1.0"]
        modal_boto["boto3"]
        
        fargate_deps["fargate extra"]
        fargate_boto["boto3"]
        
        daytona_deps["daytona extra"]
        daytona_pkg["daytona"]
        daytona_sdk["daytona-sdk >= 0.21"]
        
        modal_deps --> modal_pkg
        modal_deps --> modal_boto
        fargate_deps --> fargate_boto
        daytona_deps --> daytona_pkg
        daytona_deps --> daytona_sdk
    end
    
    subgraph "Development"
        dev_deps["dev extra"]
        testing["pytest<br/>pytest-cov<br/>pytest-asyncio"]
        docs["mike<br/>mkdocs-material<br/>mkdocstrings"]
        quality["pre-commit<br/>griffe-pydantic"]
        includes["swe-rex[modal]<br/>swe-rex[fargate]<br/>swe-rex[daytona]"]
        
        dev_deps --> testing
        dev_deps --> docs
        dev_deps --> quality
        dev_deps --> includes
    end
    
    base -.optional.-> modal_deps
    base -.optional.-> fargate_deps
    base -.optional.-> daytona_deps
    base -.optional.-> dev_deps
```

**Optional Dependency Groups**:

| Group | Install Command | Purpose |
|-------|-----------------|---------|
| `modal` | `pip install swe-rex[modal]` | Enables `ModalDeployment` for serverless execution |
| `fargate` | `pip install swe-rex[fargate]` | Enables `FargateDeployment` for AWS ECS |
| `daytona` | `pip install swe-rex[daytona]` | Enables `DaytonaDeployment` for dev workspaces |
| `dev` | `pip install swe-rex[dev]` | All development tools (testing, docs, linting, cloud) |

**Note**: The `dev` extra includes all cloud extras, as specified in [pyproject.toml:56-58](). This allows developers to test all deployment types. The `modal` extra includes `boto3` for AWS ECR registry support in Modal image building.

Sources: [pyproject.toml:44-70]()

## Entry Points

### Script Entry Point Configuration

```mermaid
graph LR
    pyproject["pyproject.toml"]
    script_config["[project.scripts]<br/>swerex-remote = 'swerex.server:main'"]
    
    main_module["src/swerex/__main__.py"]
    server_module["src/swerex/server.py"]
    main_func["main() function"]
    
    pyproject -->|defines| script_config
    script_config -->|creates executable| cli["swerex-remote CLI"]
    cli -->|calls| main_func
    
    main_module -->|imports| main_func
    server_module -->|defines| main_func
```

**Entry Point**: The package defines one console script entry point in [pyproject.toml:91-92]():

```toml
[project.scripts]
swerex-remote = "swerex.server:main"
```

This configuration creates the `swerex-remote` executable command that invokes `main()` from `swerex.server`. The constant `REMOTE_EXECUTABLE_NAME` in [src/swerex/__init__.py:4]() stores this name for reference throughout the codebase.

**Module Entry Point**: Additionally, [src/swerex/__main__.py:1-4]() provides direct module execution via `python -m swerex`, which also calls `swerex.server:main`.

Sources: [pyproject.toml:91-92](), [src/swerex/__init__.py:4](), [src/swerex/__main__.py:1-4]()

## Package Structure Configuration

### Build System

```mermaid
graph TB
    build_system["[build-system]"]
    requires["requires = ['setuptools']"]
    backend["build-backend = 'setuptools.build_meta'"]
    
    setuptools_config["[tool.setuptools]"]
    include_data["include-package-data = true"]
    packages_find["[tool.setuptools.packages.find]"]
    where["where = ['src']"]
    namespaces["namespaces = false"]
    
    build_system --> requires
    build_system --> backend
    setuptools_config --> include_data
    setuptools_config --> packages_find
    packages_find --> where
    packages_find --> namespaces
```

**Build Configuration**:
- **Build Backend**: Uses `setuptools.build_meta` as specified in [pyproject.toml:1-3]()
- **Package Location**: Packages are discovered in the `src/` directory with namespaces disabled [pyproject.toml:81-83]()
- **Package Data**: Includes package data files via [pyproject.toml:73](), with `py.typed` marker specified in [pyproject.toml:78-79]() for type hint distribution

Sources: [pyproject.toml:1-3](), [pyproject.toml:72-83]()

### Dynamic Configuration

The package uses dynamic configuration for version extraction:

```mermaid
graph LR
    dynamic["[tool.setuptools.dynamic]"]
    version_attr["version = {attr = 'swerex.__version__'}"]
    init_file["src/swerex/__init__.py"]
    version_val["__version__ = '1.4.0'"]
    
    dynamic --> version_attr
    version_attr -->|reads from| init_file
    init_file --> version_val
```

This allows the version to be defined in a single location and automatically extracted during build.

Sources: [pyproject.toml:75-76]()

## Development Tools Configuration

### Pytest Configuration

```mermaid
graph TB
    pytest["[tool.pytest.ini_options]"]
    
    markers["Test Markers"]
    slow["slow: marks tests as slow"]
    cloud["cloud: mark tests for modal/fargate/etc."]
    
    paths["testpaths = ['tests']"]
    
    async_config["Async Configuration"]
    async_mode["asyncio_mode = 'auto'"]
    async_scope["asyncio_default_fixture_loop_scope = 'function'"]
    
    other["Other Settings"]
    xfail["xfail_strict = false"]
    
    pytest --> markers
    markers --> slow
    markers --> cloud
    
    pytest --> paths
    pytest --> async_config
    async_config --> async_mode
    async_config --> async_scope
    
    pytest --> other
    other --> xfail
```

**Pytest Settings** [pyproject.toml:94-104]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `markers` | `slow`, `cloud` | Custom markers for test filtering (e.g., `-m "not slow"`) |
| `testpaths` | `["tests"]` | Test discovery directory |
| `asyncio_mode` | `"auto"` | Automatic async test detection |
| `asyncio_default_fixture_loop_scope` | `"function"` | Function-level async fixture scope |
| `xfail_strict` | `false` | Allow expected failures without strict mode |

The `slow` and `cloud` markers enable selective test execution, important for CI/CD pipelines where cloud tests may be expensive or unavailable.

Sources: [pyproject.toml:94-104]()

### Ruff Configuration

Ruff is configured for both linting and formatting:

```mermaid
graph TB
    ruff_config["[tool.ruff]"]
    
    general["General Settings"]
    line_length["line-length = 120"]
    indent["indent-width = 4"]
    target["target-version = 'py310'"]
    exclude["exclude = [.git, .venv, build, ...]"]
    
    lint["[tool.ruff.lint]"]
    select["select = [E, F, I, UP, PT, ...]"]
    ignore["ignore = [E501, E402, PT011, ...]"]
    fixable["fixable = ['ALL']"]
    
    format["[tool.ruff.format]"]
    quote["quote-style = 'double'"]
    indent_style["indent-style = 'space'"]
    
    ruff_config --> general
    general --> line_length
    general --> indent
    general --> target
    general --> exclude
    
    ruff_config --> lint
    lint --> select
    lint --> ignore
    lint --> fixable
    
    ruff_config --> format
    format --> quote
    format --> indent_style
```

**Key Ruff Settings**:

**General** [pyproject.toml:106-144]():
- Line length: 120 characters
- Target: Python 3.10+
- Excludes: Standard Python directories plus `tests/test_data` and `config/commands`

**Linting** [pyproject.toml:146-224]():
- **Enabled rules**: Pyflakes (F), pycodestyle (E), isort (I), pyupgrade (UP), pytest (PT), bugbear (B), flake8-errmsg (EM), flake8-return (RET), flake8-use-pathlib (PTH)
- **Ignored rules**: `E501` (line too long), `E402` (import not at top), `PT011`, `PT018`
- All rules are auto-fixable when `--fix` is provided

**Formatting** [pyproject.toml:233-244]():
- Double quotes for strings (Black-compatible)
- Space-based indentation
- Respects magic trailing commas
- Auto-detects line endings

Sources: [pyproject.toml:106-244]()

### Typos Configuration

```mermaid
graph LR
    typos["[tool.typos.default]"]
    identifiers["extend-identifiers"]
    words["extend-words"]
    
    aci_id["ACI = 'ACI'"]
    aci_word["aci = 'aci'"]
    
    typos --> identifiers
    typos --> words
    identifiers --> aci_id
    words --> aci_word
```

The typos checker is configured to ignore "ACI" and "aci" to prevent false positives [pyproject.toml:246-252]().

Sources: [pyproject.toml:246-252]()

## Package Data and Type Hints

The package includes a `py.typed` marker file to indicate that type hints are included and should be checked by type checkers like `mypy`:

```mermaid
graph LR
    package_data["[tool.setuptools.package-data]"]
    py_typed["'pkgname' = ['py.typed']"]
    
    package_data --> py_typed
    py_typed -.marker_file.-> distribution["Type hint distribution"]
```

This configuration in [pyproject.toml:78-79]() signals to type checkers that the package is fully typed and safe to type-check.

Sources: [pyproject.toml:78-79]()

## Summary

The SWE-ReX package configuration provides:

1. **Flexible Installation**: Core dependencies for basic functionality, with optional cloud-specific extras
2. **CLI Access**: `swerex-remote` entry point for server deployment
3. **Development-Ready**: Comprehensive tool configurations for testing, linting, and formatting
4. **Type Safety**: PEP 561-compliant type hint distribution via `py.typed`
5. **Modern Build**: Uses `pyproject.toml` with setuptools build backend

This configuration supports SWE-ReX's goal of being installable in minimal environments while providing full-featured development capabilities when needed.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



This page describes the high-level system architecture of SWE-ReX, focusing on the layered design, factory pattern, and abstraction mechanisms that enable unified interfaces across diverse execution environments.

## Three-Layer Architecture

SWE-ReX uses a three-layer architecture that separates infrastructure provisioning, execution environment management, and command processing:

**Layered System Architecture**

```mermaid
graph TB
    subgraph "Client Layer"
        CLI["CLI / Agent Code"]
    end
    
    subgraph "Deployment Layer"
        DC["DeploymentConfig Union"]
        Factory["get_deployment()"]
        LD["LocalDeployment"]
        DD["DockerDeployment"]
        MD["ModalDeployment"]
        FD["FargateDeployment"]
        DaD["DaytonaDeployment"]
        RD["RemoteDeployment"]
    end
    
    subgraph "Runtime Layer"
        LR["LocalRuntime"]
        RR["RemoteRuntime"]
        Server["FastAPI Server"]
    end
    
    subgraph "Execution Layer"
        BS["BashSession"]
        Pexpect["pexpect.spawn"]
        SubProc["subprocess.run"]
    end
    
    CLI --> DC
    DC --> Factory
    Factory --> LD
    Factory --> DD
    Factory --> MD
    Factory --> FD
    Factory --> DaD
    Factory --> RD
    
    LD --> LR
    DD --> LR
    
    MD --> RR
    FD --> RR
    DaD --> RR
    RD --> RR
    
    RR -.HTTP.-> Server
    Server --> LR
    
    LR --> BS
    LR --> SubProc
    BS --> Pexpect
```

**Layer Responsibilities:**

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Deployment** | `LocalDeployment`, `DockerDeployment`, `ModalDeployment`, `FargateDeployment`, `DaytonaDeployment`, `RemoteDeployment` | Infrastructure provisioning and lifecycle management |
| **Runtime** | `LocalRuntime`, `RemoteRuntime` | Session management, command routing, file operations |
| **Execution** | `BashSession`, `pexpect`, `subprocess` | Low-level command execution and I/O handling |

The key architectural insight is that `LocalDeployment` and `DockerDeployment` use `LocalRuntime` directly, while cloud deployments (`ModalDeployment`, `FargateDeployment`, `DaytonaDeployment`) use `RemoteRuntime` to communicate with a `LocalRuntime` instance via the FastAPI server. This enables distributed execution while maintaining API consistency.

Sources: [src/swerex/deployment/config.py:214-222](), [src/swerex/deployment/abstract.py](), [src/swerex/runtime/local.py](), [src/swerex/runtime/remote.py]()

## Factory Pattern and Configuration-Driven Instantiation

SWE-ReX uses a factory pattern with discriminated unions to instantiate deployments. The `DeploymentConfig` type is a union of configuration classes, each with a `type` discriminator field:

**DeploymentConfig Factory Pattern**

```mermaid
graph TB
    subgraph "Union Type Definition"
        DCUnion["DeploymentConfig = <br/>LocalDeploymentConfig | <br/>DockerDeploymentConfig | <br/>ModalDeploymentConfig | <br/>FargateDeploymentConfig | <br/>RemoteDeploymentConfig | <br/>DummyDeploymentConfig | <br/>DaytonaDeploymentConfig"]
    end
    
    subgraph "Configuration Classes"
        LDC["LocalDeploymentConfig<br/>type: 'local'"]
        DDC["DockerDeploymentConfig<br/>type: 'docker'"]
        MDC["ModalDeploymentConfig<br/>type: 'modal'"]
        FDC["FargateDeploymentConfig<br/>type: 'fargate'"]
        RDC["RemoteDeploymentConfig<br/>type: 'remote'"]
        DuDC["DummyDeploymentConfig<br/>type: 'dummy'"]
        DaDC["DaytonaDeploymentConfig<br/>type: 'daytona'"]
    end
    
    subgraph "Factory Method"
        Factory["get_deployment(config)"]
    end
    
    subgraph "Concrete Deployments"
        LD["LocalDeployment"]
        DD["DockerDeployment"]
        MD["ModalDeployment"]
        FD["FargateDeployment"]
        RD["RemoteDeployment"]
        DuD["DummyDeployment"]
        DaD["DaytonaDeployment"]
    end
    
    DCUnion --> LDC
    DCUnion --> DDC
    DCUnion --> MDC
    DCUnion --> FDC
    DCUnion --> RDC
    DCUnion --> DuDC
    DCUnion --> DaDC
    
    LDC --> Factory
    DDC --> Factory
    MDC --> Factory
    FDC --> Factory
    RDC --> Factory
    DuDC --> Factory
    DaDC --> Factory
    
    Factory --> LD
    Factory --> DD
    Factory --> MD
    Factory --> FD
    Factory --> RD
    Factory --> DuD
    Factory --> DaD
```

Each configuration class implements a `get_deployment()` method that returns the appropriate concrete deployment:

```python
# Pattern used in deployment/config.py:17-20
def get_deployment(self) -> AbstractDeployment:
    from swerex.deployment.local import LocalDeployment
    return LocalDeployment.from_config(self)
```

The `get_deployment()` function in [src/swerex/deployment/config.py:226-229]() delegates to the configuration's `get_deployment()` method, enabling polymorphic instantiation:

```python
def get_deployment(config: DeploymentConfig) -> AbstractDeployment:
    return config.get_deployment()
```

This pattern provides type-safe deployment creation while supporting serialization/deserialization through Pydantic's discriminated union mechanism.

Sources: [src/swerex/deployment/config.py:214-229](), [src/swerex/deployment/config.py:9-20](), [src/swerex/deployment/config.py:89-92]()

## AbstractRuntime Interface

The `AbstractRuntime` class defines nine core methods that all runtime implementations must provide. This abstraction enables polymorphic runtime usage across local and remote execution contexts.

**AbstractRuntime Method Contracts**

```mermaid
classDiagram
    class AbstractRuntime {
        <<abstract>>
        +is_alive(timeout) IsAliveResponse
        +create_session(CreateSessionRequest) CreateSessionResponse
        +run_in_session(Action) Observation
        +close_session(CloseSessionRequest) CloseSessionResponse
        +execute(Command) CommandResponse
        +read_file(ReadFileRequest) ReadFileResponse
        +write_file(WriteFileRequest) WriteFileResponse
        +upload(UploadRequest) UploadResponse
        +close() CloseResponse
    }
    
    class LocalRuntime {
        -_sessions: dict[str, BashSession]
        +is_alive(timeout) IsAliveResponse
        +create_session(CreateSessionRequest) CreateSessionResponse
        +run_in_session(Action) Observation
        +close_session(CloseSessionRequest) CloseSessionResponse
        +execute(Command) CommandResponse
        +read_file(ReadFileRequest) ReadFileResponse
        +write_file(WriteFileRequest) WriteFileResponse
        +upload(UploadRequest) UploadResponse
        +close() CloseResponse
    }
    
    class RemoteRuntime {
        -_client: aiohttp.ClientSession
        -_base_url: str
        -_auth_token: str
        +is_alive(timeout) IsAliveResponse
        +create_session(CreateSessionRequest) CreateSessionResponse
        +run_in_session(Action) Observation
        +close_session(CloseSessionRequest) CloseSessionResponse
        +execute(Command) CommandResponse
        +read_file(ReadFileRequest) ReadFileResponse
        +write_file(WriteFileRequest) WriteFileResponse
        +upload(UploadRequest) UploadResponse
        +close() CloseResponse
    }
    
    AbstractRuntime <|-- LocalRuntime
    AbstractRuntime <|-- RemoteRuntime
    
    LocalRuntime --> BashSession : manages
    RemoteRuntime --> FastAPIServer : HTTP requests
```

**Method Summary:**

| Method | Request Type | Response Type | Purpose |
|--------|-------------|---------------|---------|
| `is_alive()` | timeout parameter | `IsAliveResponse` | Health check |
| `create_session()` | `CreateBashSessionRequest` | `CreateBashSessionResponse` | Initialize new shell session |
| `run_in_session()` | `BashAction` or `BashInterruptAction` | `BashObservation` | Execute command in session |
| `close_session()` | `CloseBashSessionRequest` | `CloseBashSessionResponse` | Terminate session |
| `execute()` | `Command` | `CommandResponse` | Run subprocess command |
| `read_file()` | `ReadFileRequest` | `ReadFileResponse` | Read file contents |
| `write_file()` | `WriteFileRequest` | `WriteFileResponse` | Write file contents |
| `upload()` | `UploadRequest` | `UploadResponse` | Upload file from local to remote |
| `close()` | None | `CloseResponse` | Close runtime |

Sources: [src/swerex/runtime/abstract.py:234-288]()

## AbstractDeployment Interface

The `AbstractDeployment` class defines the lifecycle management interface for all deployment types. Each deployment manages a single runtime instance accessible via the `runtime` property.

**AbstractDeployment Contract**

| Method/Property | Return Type | Purpose |
|----------------|-------------|---------|
| `start()` | None | Provision infrastructure and initialize runtime |
| `stop()` | None | Tear down infrastructure and clean up resources |
| `is_alive()` | `IsAliveResponse` | Check deployment health (delegates to runtime) |
| `runtime` (property) | `AbstractRuntime` | Access the managed runtime instance |
| `add_hook()` | None | Register lifecycle hook for start/stop events |

The `start()` and `stop()` methods are responsible for environment setup and teardown, while the `runtime` property provides access to the command execution interface.

Sources: [src/swerex/deployment/abstract.py:10-61]()

## Deployment-to-Runtime Mapping

Each deployment type is paired with a specific runtime implementation based on whether execution is local or requires network communication:

**Deployment and Runtime Relationships**

```mermaid
graph LR
    subgraph "Direct LocalRuntime Usage"
        LD["LocalDeployment"]
        DD["DockerDeployment"]
    end
    
    subgraph "RemoteRuntime + Server"
        MD["ModalDeployment"]
        FD["FargateDeployment"]
        DaD["DaytonaDeployment"]
        RD["RemoteDeployment"]
    end
    
    subgraph "Testing"
        DuD["DummyDeployment"]
    end
    
    LD --> LR["LocalRuntime"]
    DD --> LR2["LocalRuntime"]
    
    MD --> RR["RemoteRuntime"]
    FD --> RR2["RemoteRuntime"]
    DaD --> RR3["RemoteRuntime"]
    RD --> RR4["RemoteRuntime"]
    
    RR -.HTTP.-> Server["FastAPI Server"]
    RR2 -.HTTP.-> Server2["FastAPI Server"]
    RR3 -.HTTP.-> Server3["FastAPI Server"]
    RR4 -.HTTP.-> Server4["FastAPI Server"]
    
    Server --> LR3["LocalRuntime"]
    Server2 --> LR4["LocalRuntime"]
    Server3 --> LR5["LocalRuntime"]
    Server4 --> LR6["LocalRuntime"]
    
    DuD --> DuR["DummyRuntime"]
```

| Deployment | Runtime | Execution Location | Communication |
|-----------|---------|-------------------|---------------|
| `LocalDeployment` | `LocalRuntime` | Host machine | Direct method calls |
| `DockerDeployment` | `LocalRuntime` | Docker/Podman container | Direct method calls (running in container) |
| `ModalDeployment` | `RemoteRuntime` | Modal sandbox | HTTP → FastAPI → LocalRuntime |
| `FargateDeployment` | `RemoteRuntime` | AWS Fargate task | HTTP → FastAPI → LocalRuntime |
| `DaytonaDeployment` | `RemoteRuntime` | Daytona workspace | HTTP → FastAPI → LocalRuntime |
| `RemoteDeployment` | `RemoteRuntime` | Pre-existing server | HTTP → FastAPI → LocalRuntime |
| `DummyDeployment` | `DummyRuntime` | None (mock) | Direct method calls |

Note: `DockerDeployment` uses `LocalRuntime` because the FastAPI server and LocalRuntime run inside the container, making execution "local" from the runtime's perspective. The deployment handles the Docker container lifecycle externally.

Sources: [src/swerex/deployment/local.py](), [src/swerex/deployment/docker.py](), [src/swerex/deployment/modal.py](), [src/swerex/deployment/fargate.py](), [src/swerex/deployment/daytona.py](), [src/swerex/deployment/remote.py]()

## Command Execution Flow

The following sequence diagram shows the complete command execution flow from client code through deployment, runtime, and session layers to the underlying shell process:

**End-to-End Command Execution Sequence**

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Deploy as "Deployment.start()"
    participant Runtime as "AbstractRuntime"
    participant Server as "FastAPI Server"
    participant Session as "BashSession"
    participant Shell as "pexpect.spawn('/bin/bash')"
    
    Note over Client,Shell: Deployment Phase
    Client->>Deploy: start()
    Deploy->>Deploy: Provision infrastructure
    Deploy->>Runtime: Create runtime instance
    Deploy->>Runtime: wait_until_alive()
    Runtime-->>Client: Ready
    
    Note over Client,Shell: Session Creation
    Client->>Runtime: create_session(CreateBashSessionRequest)
    alt RemoteRuntime
        Runtime->>Server: POST /create_session
        Server->>Runtime: Delegate to LocalRuntime
    end
    Runtime->>Session: Initialize BashSession
    Session->>Shell: spawn('/usr/bin/env', 'bash')
    Session->>Shell: Source startup files
    Session->>Shell: Set PS1 prompt
    Shell-->>Session: Ready
    Session-->>Runtime: CreateBashSessionResponse
    Runtime-->>Client: Session created
    
    Note over Client,Shell: Command Execution Loop
    loop Multiple Commands
        Client->>Runtime: run_in_session(BashAction)
        alt RemoteRuntime
            Runtime->>Server: POST /run_in_session
            Server->>Runtime: LocalRuntime.run_in_session()
        end
        Runtime->>Session: Execute command
        Session->>Session: Validate syntax (bashlex)
        Session->>Shell: sendline(command)
        Session->>Shell: expect(PS1 or expect_string)
        Shell-->>Session: Output
        Session->>Shell: Echo $? for exit code
        Shell-->>Session: Exit code
        Session-->>Runtime: BashObservation
        alt RemoteRuntime
            Runtime-->>Server: JSON Response
            Server-->>Runtime: HTTP Response
        end
        Runtime-->>Client: BashObservation
    end
    
    Note over Client,Shell: Cleanup
    Client->>Runtime: close_session(CloseBashSessionRequest)
    Runtime->>Session: Terminate
    Session->>Shell: close()
    Client->>Deploy: stop()
    Deploy->>Runtime: close()
```

The sequence has four phases:
1. **Deployment**: Infrastructure provisioning and runtime initialization
2. **Session Creation**: Spawn bash shell with custom PS1 prompt for output parsing
3. **Command Loop**: Validate, execute, and retrieve exit codes for commands
4. **Cleanup**: Terminate sessions and tear down infrastructure

For `RemoteRuntime` deployments, HTTP translation occurs at the Runtime→Server boundary, but agent code remains identical.

Sources: [src/swerex/runtime/local.py](), [src/swerex/runtime/remote.py](), [src/swerex/server/server.py](), [src/swerex/runtime/bash_session.py]()

## Discriminated Union Type System

SWE-ReX extensively uses Pydantic's discriminated union pattern for polymorphic request/response handling. The pattern enables type-safe serialization while supporting multiple session types (currently only Bash, but extensible).

**Type System Discriminators**

```mermaid
graph TB
    subgraph "Configuration Discriminator"
        DC["DeploymentConfig<br/>discriminated by 'type'"]
        DC --> LDC["LocalDeploymentConfig<br/>type='local'"]
        DC --> DDC["DockerDeploymentConfig<br/>type='docker'"]
        DC --> MDC["ModalDeploymentConfig<br/>type='modal'"]
        DC --> FDC["FargateDeploymentConfig<br/>type='fargate'"]
        DC --> RDC["RemoteDeploymentConfig<br/>type='remote'"]
        DC --> DaDC["DaytonaDeploymentConfig<br/>type='daytona'"]
    end
    
    subgraph "Request Discriminators"
        CSR["CreateSessionRequest<br/>discriminated by 'session_type'"]
        CSR --> CBSR["CreateBashSessionRequest<br/>session_type='bash'"]
        
        Action["Action<br/>discriminated by 'action_type'"]
        Action --> BA["BashAction<br/>action_type='bash'"]
        Action --> BIA["BashInterruptAction<br/>action_type='bash_interrupt'"]
    end
    
    subgraph "Response Discriminators"
        Obs["Observation<br/>discriminated by 'session_type'"]
        Obs --> BO["BashObservation<br/>session_type='bash'"]
        
        CreateResp["CreateSessionResponse<br/>discriminated by 'session_type'"]
        CreateResp --> CBSR2["CreateBashSessionResponse<br/>session_type='bash'"]
    end
```

The discriminator pattern is defined using Pydantic's `Field(discriminator=...)`:

```python
# Example from runtime/abstract.py:35
CreateSessionRequest = Annotated[CreateBashSessionRequest, Field(discriminator="session_type")]

# Example from runtime/abstract.py:105
Action = Annotated[BashAction | BashInterruptAction, Field(discriminator="action_type")]
```

This allows automatic deserialization based on the discriminator field value, enabling extensibility for future session types (e.g., Python REPL, ipython, gdb) without breaking existing code.

Sources: [src/swerex/runtime/abstract.py:35-36](), [src/swerex/runtime/abstract.py:105-106](), [src/swerex/runtime/abstract.py:122-123](), [src/swerex/deployment/config.py:214-222]()

## Client-Server Architecture

The FastAPI server component exposes `LocalRuntime` methods as HTTP endpoints, enabling `RemoteRuntime` to provide a transparent remote execution layer.

**Server Component Architecture**

```mermaid
graph TB
    subgraph "Client Side"
        RC["RemoteRuntime"]
        HTTP["aiohttp.ClientSession"]
    end
    
    subgraph "Server Side"
        Server["FastAPI App"]
        Auth["API Key Middleware"]
        Idem["Request ID Middleware"]
        Endpoints["Endpoint Handlers"]
        LR["LocalRuntime Instance"]
    end
    
    subgraph "Endpoints"
        EP1["POST /is_alive"]
        EP2["POST /create_session"]
        EP3["POST /run_in_session"]
        EP4["POST /close_session"]
        EP5["POST /execute"]
        EP6["POST /read_file"]
        EP7["POST /write_file"]
        EP8["POST /upload"]
        EP9["POST /close"]
    end
    
    RC --> HTTP
    HTTP --> Server
    Server --> Auth
    Auth --> Idem
    Idem --> Endpoints
    
    Endpoints --> EP1
    Endpoints --> EP2
    Endpoints --> EP3
    Endpoints --> EP4
    Endpoints --> EP5
    Endpoints --> EP6
    Endpoints --> EP7
    Endpoints --> EP8
    Endpoints --> EP9
    
    EP1 --> LR
    EP2 --> LR
    EP3 --> LR
    EP4 --> LR
    EP5 --> LR
    EP6 --> LR
    EP7 --> LR
    EP8 --> LR
    EP9 --> LR
```

Each endpoint directly maps to an `AbstractRuntime` method:

| Endpoint | Runtime Method | Request Body | Response Body |
|----------|---------------|--------------|---------------|
| `POST /is_alive` | `is_alive()` | None | `IsAliveResponse` |
| `POST /create_session` | `create_session()` | `CreateSessionRequest` | `CreateSessionResponse` |
| `POST /run_in_session` | `run_in_session()` | `Action` | `Observation` |
| `POST /close_session` | `close_session()` | `CloseSessionRequest` | `CloseSessionResponse` |
| `POST /execute` | `execute()` | `Command` | `CommandResponse` |
| `POST /read_file` | `read_file()` | `ReadFileRequest` | `ReadFileResponse` |
| `POST /write_file` | `write_file()` | `WriteFileRequest` | `WriteFileResponse` |
| `POST /upload` | `upload()` | `UploadRequest` (multipart) | `UploadResponse` |
| `POST /close` | `close()` | None | `CloseResponse` |

`RemoteRuntime` serializes requests to JSON, sends HTTP POST requests with `X-API-Key` authentication and `X-Request-ID` for idempotency, then deserializes responses. Exception handling uses `_ExceptionTransfer` to propagate server-side exceptions to the client.

Sources: [src/swerex/server/server.py](), [src/swerex/runtime/remote.py](), [src/swerex/runtime/abstract.py:224-232]()

## Error Handling

SWE-ReX includes a comprehensive error handling system with specific exceptions for different error scenarios.

Key exception types include:
- Deployment-related exceptions (e.g., `DeploymentNotStartedError`)
- Runtime-related exceptions (e.g., `NonZeroExitCodeError`)
- Session-related exceptions (e.g., `SessionNotFoundException`)

The error handling approach ensures that errors are properly propagated and can be handled appropriately by client code.

Sources: [mkdocs.yml:55-77]()

## Logging System

SWE-ReX uses a structured logging system to provide meaningful log output for debugging and monitoring.

```python
# Example of logger creation
logger = get_logger("my_component")  # Creates a logger with default emoji
logger = get_logger("my_component", emoji="🔧")  # Creates a logger with custom emoji
```

The logging system supports different log levels and formats, making it easier to understand what's happening in the system during execution.

Sources: [src/swerex/utils/log.py:1-68]()

## Summary

SWE-ReX's architecture provides a flexible, modular system for executing code in various environments. The separation between the deployment and runtime layers allows for a clean division of responsibilities and makes it easy to extend the system with new deployment types or runtime implementations.

The key architectural components—Deployment System, Runtime System, and Server Component—work together to provide a consistent interface for AI agents to execute code, regardless of where that code is actually running.

---

# Page: Runtime Abstraction

# Runtime Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)

</details>



## Purpose and Scope

This document describes the `AbstractRuntime` interface, which serves as the central abstraction layer in SWE-ReX. The runtime abstraction defines a uniform API for command execution, file operations, and session management that works identically across local and remote execution environments. This abstraction enables AI agents to interact with different deployment types (local, Docker, Modal, Fargate, etc.) through a single, consistent interface.

For details on specific runtime implementations, see [Local Runtime](#3.1) and [Remote Runtime](#3.2). For information on how deployments instantiate runtimes, see [Deployment Abstraction](#2.2).

## Overview

The runtime abstraction layer consists of three main components:

1. **AbstractRuntime** - An abstract base class defining the interface contract
2. **Request/Response Models** - Pydantic models for type-safe communication
3. **Discriminated Union Types** - Polymorphic type system for extensibility

```mermaid
graph TB
    subgraph "Abstract Layer"
        AR["AbstractRuntime<br/>(ABC)"]
        AR_Methods["• is_alive()<br/>• create_session()<br/>• run_in_session()<br/>• close_session()<br/>• execute()<br/>• read_file()<br/>• write_file()<br/>• upload()<br/>• close()"]
        AR --> AR_Methods
    end
    
    subgraph "Type System"
        ReqModels["Request Models<br/>CreateSessionRequest<br/>Action<br/>Command<br/>ReadFileRequest<br/>WriteFileRequest<br/>UploadRequest<br/>CloseSessionRequest"]
        RespModels["Response Models<br/>CreateSessionResponse<br/>Observation<br/>CommandResponse<br/>ReadFileResponse<br/>WriteFileResponse<br/>UploadResponse<br/>CloseResponse<br/>IsAliveResponse"]
    end
    
    subgraph "Concrete Implementations"
        LR["LocalRuntime"]
        RR["RemoteRuntime"]
        DR["DummyRuntime"]
    end
    
    AR -.implements.-> LR
    AR -.implements.-> RR
    AR -.implements.-> DR
    
    AR_Methods --> ReqModels
    AR_Methods --> RespModels
```

**Design Pattern: The AbstractRuntime uses the Strategy pattern**, where different runtime implementations provide alternative strategies for executing commands while maintaining the same interface. This enables runtime polymorphism—agents can be written once and deployed anywhere.

Sources: [src/swerex/runtime/abstract.py:234-289]()

## The AbstractRuntime Interface

The `AbstractRuntime` class is defined in [src/swerex/runtime/abstract.py:234-289]() as an abstract base class with nine abstract methods. All methods are asynchronous to support non-blocking I/O operations in both local and remote contexts.

### Core Methods

```mermaid
graph LR
    subgraph "Session Management"
        create["create_session()"]
        run["run_in_session()"]
        close_sess["close_session()"]
    end
    
    subgraph "Direct Execution"
        execute["execute()"]
    end
    
    subgraph "File Operations"
        read["read_file()"]
        write["write_file()"]
        upload["upload()"]
    end
    
    subgraph "Lifecycle"
        is_alive["is_alive()"]
        close_rt["close()"]
    end
    
    create --> run
    run --> close_sess
```

Sources: [src/swerex/runtime/abstract.py:234-289]()

### Method Contracts

| Method | Request Type | Response Type | Purpose |
|--------|--------------|---------------|---------|
| `is_alive()` | `timeout: float \| None` | `IsAliveResponse` | Health check for runtime availability |
| `create_session()` | `CreateSessionRequest` | `CreateSessionResponse` | Initialize a new interactive session (e.g., bash shell) |
| `run_in_session()` | `Action` | `Observation` | Execute a command within an existing session |
| `close_session()` | `CloseSessionRequest` | `CloseSessionResponse` | Terminate an interactive session |
| `execute()` | `Command` | `CommandResponse` | Run a one-off subprocess command |
| `read_file()` | `ReadFileRequest` | `ReadFileResponse` | Read file contents from the runtime environment |
| `write_file()` | `WriteFileRequest` | `WriteFileResponse` | Write string content to a file |
| `upload()` | `UploadRequest` | `UploadResponse` | Transfer a file from local to remote |
| `close()` | None | `CloseResponse` | Shutdown the runtime and cleanup resources |

**Key Design Decision**: The distinction between `run_in_session()` and `execute()` reflects two different command execution patterns:
- **Session-based execution** (`run_in_session()`): Maintains shell state across commands, supports interactive programs, and provides exit code tracking
- **Direct execution** (`execute()`): Stateless subprocess calls similar to `subprocess.run()`, useful for isolated commands

Sources: [src/swerex/runtime/abstract.py:244-289]()

## Request and Response Models

All runtime operations use Pydantic models for type validation and serialization. This design enables:
1. Type-safe API contracts
2. JSON serialization for remote communication
3. Automatic validation of request parameters
4. Self-documenting code through model schemas

### Session Management Models

The session management models support creating and managing interactive shell sessions:

```mermaid
graph TB
    subgraph "Create Session Flow"
        CBSR["CreateBashSessionRequest"]
        CBSR_Fields["• startup_source: list[str]<br/>• session: str = 'default'<br/>• session_type: 'bash'<br/>• startup_timeout: float = 1.0"]
        CBSR --> CBSR_Fields
        
        CBSR_Response["CreateBashSessionResponse"]
        CBSR_Response_Fields["• output: str<br/>• session_type: 'bash'"]
        CBSR_Response --> CBSR_Response_Fields
    end
    
    subgraph "Close Session Flow"
        ClBSR["CloseBashSessionRequest"]
        ClBSR_Fields["• session: str = 'default'<br/>• session_type: 'bash'"]
        ClBSR --> ClBSR_Fields
        
        ClBSR_Response["CloseBashSessionResponse"]
        ClBSR_Response_Fields["• session_type: 'bash'"]
        ClBSR_Response --> ClBSR_Response_Fields
    end
```

**Session Naming**: The `session` field allows multiple concurrent sessions (e.g., `"main"`, `"ipython"`, `"debugger"`). The `session_type` field enables future extensibility to non-bash session types.

**Startup Source Files**: The `startup_source` parameter in `CreateBashSessionRequest` [src/swerex/runtime/abstract.py:24-28]() allows sourcing files like `.bashrc` before commands execute. This receives special handling because these files often modify the `PS1` prompt, which SWE-ReX needs to control for reliable command completion detection.

Sources: [src/swerex/runtime/abstract.py:23-47]()

### Action Models

Actions represent commands to execute within sessions. The system uses discriminated unions to support multiple action types:

```mermaid
graph TB
    Action["Action<br/>(Discriminated Union)"]
    
    BashAction["BashAction"]
    BA_Fields["• command: str<br/>• session: str = 'default'<br/>• timeout: float | None<br/>• is_interactive_command: bool<br/>• is_interactive_quit: bool<br/>• check: 'silent' | 'raise' | 'ignore'<br/>• error_msg: str<br/>• expect: list[str]<br/>• action_type: 'bash'"]
    BashAction --> BA_Fields
    
    BashInterruptAction["BashInterruptAction"]
    BIA_Fields["• session: str = 'default'<br/>• timeout: float = 0.2<br/>• n_retry: int = 3<br/>• expect: list[str]<br/>• action_type: 'bash_interrupt'"]
    BashInterruptAction --> BIA_Fields
    
    Action --> BashAction
    Action --> BashInterruptAction
```

**Check Modes**: The `check` parameter [src/swerex/runtime/abstract.py:71-76]() controls exit code handling:
- `"raise"`: Raise `NonZeroExitCodeError` on non-zero exit codes
- `"silent"`: Extract exit code but don't raise errors
- `"ignore"`: Skip exit code extraction entirely

**Interactive Command Support**: The `is_interactive_command` flag indicates commands sent to interactive programs (e.g., sending `next` to `gdb`). When true, the system disables exit code checking since interactive programs don't terminate between commands.

Sources: [src/swerex/runtime/abstract.py:51-107]()

### Observation Models

Observations contain the results of action execution:

```mermaid
graph LR
    Observation["Observation<br/>(Discriminated Union)"]
    
    BashObservation["BashObservation"]
    BO_Fields["• output: str<br/>• exit_code: int | None<br/>• failure_reason: str<br/>• expect_string: str<br/>• session_type: 'bash'"]
    BashObservation --> BO_Fields
    
    Observation --> BashObservation
```

**Expect String Field**: The `expect_string` field [src/swerex/runtime/abstract.py:114-117]() records which pattern in the `expect` list triggered command completion. This is useful for debugging and for agents that need to know how a command terminated (e.g., did it complete normally or hit an expected error pattern?).

Sources: [src/swerex/runtime/abstract.py:109-124]()

### Command and File Operation Models

Direct command execution and file operations use simpler, non-polymorphic models:

| Model | Purpose | Key Fields |
|-------|---------|------------|
| `Command` | Subprocess execution | `command`, `timeout`, `shell`, `check`, `env`, `cwd` |
| `CommandResponse` | Subprocess results | `stdout`, `stderr`, `exit_code` |
| `ReadFileRequest` | File reading | `path`, `encoding`, `errors` |
| `ReadFileResponse` | File contents | `content` |
| `WriteFileRequest` | File writing | `path`, `content` |
| `UploadRequest` | File transfer | `source_path`, `target_path` |

**Command Model Design**: The `Command` model [src/swerex/runtime/abstract.py:143-177]() mirrors `subprocess.run()` arguments, including the `shell` parameter. The `command` field accepts either `str` (requires `shell=True`) or `list[str]` (recommended for proper escaping).

**Stream Merging**: The `merge_output_streams` flag [src/swerex/runtime/abstract.py:174-176]() combines stdout and stderr, useful when output interleaving matters for debugging.

Sources: [src/swerex/runtime/abstract.py:143-222]()

## Discriminated Union Type System

SWE-ReX uses Pydantic's discriminated unions to enable type-safe polymorphism. This pattern allows the system to support multiple session types (currently only bash, but extensible) and action types through a single interface.

### Union Type Definitions

```mermaid
graph TB
    subgraph "Request Unions"
        CSR["CreateSessionRequest"]
        CSR --> CBSR["CreateBashSessionRequest<br/>(session_type='bash')"]
        
        Action_Union["Action"]
        Action_Union --> BA["BashAction<br/>(action_type='bash')"]
        Action_Union --> BIA["BashInterruptAction<br/>(action_type='bash_interrupt')"]
        
        ClSR["CloseSessionRequest"]
        ClSR --> ClBSR["CloseBashSessionRequest<br/>(session_type='bash')"]
    end
    
    subgraph "Response Unions"
        CSResp["CreateSessionResponse"]
        CSResp --> CBSResp["CreateBashSessionResponse<br/>(session_type='bash')"]
        
        Obs["Observation"]
        Obs --> BO["BashObservation<br/>(session_type='bash')"]
        
        ClSResp["CloseSessionResponse"]
        ClSResp --> ClBSResp["CloseBashSessionResponse<br/>(session_type='bash')"]
    end
```

The discriminated union types are defined using Pydantic's `Annotated` with `Field(discriminator=...)`:

- `CreateSessionRequest` [src/swerex/runtime/abstract.py:35]() - discriminates on `session_type`
- `Action` [src/swerex/runtime/abstract.py:105]() - discriminates on `action_type`
- `Observation` [src/swerex/runtime/abstract.py:122]() - discriminates on `session_type`
- `CloseSessionRequest` [src/swerex/runtime/abstract.py:131]() - discriminates on `session_type`

**Extensibility Design**: While SWE-ReX currently only implements bash sessions, the discriminated union structure allows future addition of other session types (e.g., Python REPL, IPython, R shell) without breaking the `AbstractRuntime` interface. New session types would simply add new union variants.

Sources: [src/swerex/runtime/abstract.py:35-141]()

## Exception Transfer Mechanism

The `_ExceptionTransfer` model [src/swerex/runtime/abstract.py:224-232]() enables transparent exception propagation across the client-server boundary. This is critical for `RemoteRuntime`, where exceptions raised in the server process need to be reconstructed and re-raised in the client process.

```mermaid
graph LR
    subgraph "Server Side"
        LocalRT["LocalRuntime"]
        Exception["Exception Raised"]
        Serialize["_ExceptionTransfer<br/>Serialization"]
        LocalRT --> Exception
        Exception --> Serialize
    end
    
    subgraph "Network"
        HTTP["HTTP Response<br/>(JSON)"]
        Serialize --> HTTP
    end
    
    subgraph "Client Side"
        RemoteRT["RemoteRuntime"]
        Deserialize["_ExceptionTransfer<br/>Deserialization"]
        Reconstruct["Reconstruct Exception<br/>by class_path"]
        Reraise["Re-raise Original<br/>Exception Type"]
        
        HTTP --> RemoteRT
        RemoteRT --> Deserialize
        Deserialize --> Reconstruct
        Reconstruct --> Reraise
    end
```

### Exception Transfer Fields

| Field | Type | Purpose |
|-------|------|---------|
| `message` | `str` | Exception message text |
| `class_path` | `str` | Fully qualified class name (e.g., `"swerex.exceptions.NonZeroExitCode"`) |
| `traceback` | `str` | Full traceback string for debugging |
| `extra_info` | `dict[str, Any]` | Additional exception-specific data |

**Class Path Resolution**: The `class_path` field stores the fully qualified Python class name, allowing the client to dynamically import and instantiate the correct exception class. This preserves exception types across the network boundary, enabling proper exception handling with `except` clauses.

For detailed information on exception types and handling, see [Exception Handling](#7).

Sources: [src/swerex/runtime/abstract.py:224-232]()

## Runtime Lifecycle and Health Checking

### Health Check Response

The `IsAliveResponse` model [src/swerex/runtime/abstract.py:8-21]() provides a simple health check mechanism:

```python
class IsAliveResponse(BaseModel):
    is_alive: bool
    message: str = ""  # Error message if is_alive is False
    
    def __bool__(self) -> bool:
        return self.is_alive
```

**Truthiness Support**: The `__bool__()` method allows direct boolean evaluation: `if await runtime.is_alive():`. This enables concise health checks while still providing detailed error messages when needed.

Sources: [src/swerex/runtime/abstract.py:8-21]()

## Abstract Base Class Structure

The `AbstractRuntime` class structure [src/swerex/runtime/abstract.py:234-289]():

```mermaid
graph TB
    ABC["ABC<br/>(Python Abstract Base Class)"]
    
    AbstractRuntime["AbstractRuntime"]
    AbstractRuntime_Init["__init__(*args, **kwargs)<br/>• Initializes self.logger"]
    
    Methods["Abstract Methods<br/>(must be implemented)"]
    Methods_List["• is_alive()<br/>• create_session()<br/>• run_in_session()<br/>• close_session()<br/>• execute()<br/>• read_file()<br/>• write_file()<br/>• upload()<br/>• close()"]
    
    ABC --> AbstractRuntime
    AbstractRuntime --> AbstractRuntime_Init
    AbstractRuntime --> Methods
    Methods --> Methods_List
    
    subgraph "Implementations"
        LocalRT["LocalRuntime"]
        RemoteRT["RemoteRuntime"]
        DummyRT["DummyRuntime"]
    end
    
    AbstractRuntime -.subclass.-> LocalRT
    AbstractRuntime -.subclass.-> RemoteRT
    AbstractRuntime -.subclass.-> DummyRT
```

**Logger Initialization**: The `__init__()` method [src/swerex/runtime/abstract.py:240-241]() establishes that all concrete implementations must initialize a `self.logger` attribute. This provides consistent logging across all runtime types.

**All Methods are Async**: Every abstract method is declared with `async def`, enforcing asynchronous execution across all implementations. This design supports:
1. Non-blocking I/O for remote operations
2. Concurrent session management
3. Timeout handling without thread blocking

Sources: [src/swerex/runtime/abstract.py:234-289]()

## Polymorphic Runtime Usage Pattern

The abstraction enables identical agent code to work with any runtime implementation:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent Code"
    participant Runtime as "AbstractRuntime<br/>(LocalRuntime or RemoteRuntime)"
    participant Session as "Session Layer"
    
    Agent->>Runtime: await runtime.create_session(request)
    Runtime-->>Agent: CreateSessionResponse
    
    loop Command Execution
        Agent->>Runtime: await runtime.run_in_session(action)
        Runtime->>Session: Execute in session
        Session-->>Runtime: Result
        Runtime-->>Agent: Observation
    end
    
    Agent->>Runtime: await runtime.read_file(request)
    Runtime-->>Agent: ReadFileResponse
    
    Agent->>Runtime: await runtime.close_session(request)
    Runtime-->>Agent: CloseSessionResponse
    
    Agent->>Runtime: await runtime.close()
    Runtime-->>Agent: CloseResponse
```

**Key Abstraction Benefit**: Agent code written against `AbstractRuntime` works identically whether the runtime is:
- `LocalRuntime` executing directly on the host machine
- `LocalRuntime` inside a Docker container
- `RemoteRuntime` connected to a Modal sandbox
- `RemoteRuntime` connected to an AWS Fargate task
- `RemoteRuntime` connected to any other deployment

The deployment system (see [Deployment Abstraction](#2.2)) handles instantiating the appropriate runtime type, but agent code never needs to know which runtime it's using.

Sources: [src/swerex/runtime/abstract.py:234-289]()

## Type System Summary

The complete type hierarchy for runtime abstraction:

```mermaid
graph TB
    subgraph "Base Models"
        BaseModel["pydantic.BaseModel"]
    end
    
    subgraph "Request Types"
        BaseModel --> CreateSessionRequest
        BaseModel --> Action
        BaseModel --> Command
        BaseModel --> ReadFileRequest
        BaseModel --> WriteFileRequest
        BaseModel --> UploadRequest
        BaseModel --> CloseSessionRequest
    end
    
    subgraph "Response Types"
        BaseModel --> IsAliveResponse
        BaseModel --> CreateSessionResponse
        BaseModel --> Observation
        BaseModel --> CommandResponse
        BaseModel --> ReadFileResponse
        BaseModel --> WriteFileResponse
        BaseModel --> UploadResponse
        BaseModel --> CloseSessionResponse
        BaseModel --> CloseResponse
    end
    
    subgraph "Exception Transfer"
        BaseModel --> ExceptionTransfer["_ExceptionTransfer"]
    end
    
    subgraph "Discriminated Unions"
        CreateSessionRequest --> CreateBashSessionRequest
        Action --> BashAction
        Action --> BashInterruptAction
        Observation --> BashObservation
        CloseSessionRequest --> CloseBashSessionRequest
        CreateSessionResponse --> CreateBashSessionResponse
        CloseSessionResponse --> CloseBashSessionResponse
    end
```

**Design Rationale**: Using Pydantic models throughout provides:
1. **Type Safety**: Catch errors at request construction time
2. **Validation**: Automatic parameter validation
3. **Serialization**: JSON encoding/decoding for remote communication
4. **Documentation**: Self-documenting through model schemas
5. **IDE Support**: Full autocomplete and type checking

All models are defined in a single file [src/swerex/runtime/abstract.py]() to ensure consistency and avoid circular dependencies.

Sources: [src/swerex/runtime/abstract.py:1-289]()

---

# Page: Deployment Abstraction

# Deployment Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/__init__.py](src/swerex/deployment/__init__.py)
- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [src/swerex/deployment/daytona.py](src/swerex/deployment/daytona.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)
- [tests/test_get_deployment.py](tests/test_get_deployment.py)

</details>



## Purpose and Scope

The deployment abstraction layer provides a unified, configuration-driven interface for creating and managing different execution environments. This system uses the factory pattern to instantiate deployment types (local, containerized, or cloud-based) from declarative configuration objects, enabling AI agents to work with any infrastructure through a consistent API.

This page covers the configuration models and factory pattern used to create deployments. For details on runtime execution interfaces, see [Runtime Abstraction](#2.1). For remote execution architecture, see [Client-Server Architecture](#2.3). For implementation details of specific deployment types, see [Deployment System](#4).

## Configuration-Driven Factory Pattern

SWE-ReX uses a **discriminated union pattern** with Pydantic models to implement type-safe deployment creation. Each deployment type has a corresponding configuration class with a `type` field that acts as a discriminator. All configuration classes implement a `get_deployment()` method that returns an `AbstractDeployment` instance.

```mermaid
graph TB
    Client["Agent/CLI Client"]
    Config["DeploymentConfig<br/>(Union Type)"]
    Factory["get_deployment(config)"]
    
    Client -->|"Creates"| LocalDC["LocalDeploymentConfig<br/>type='local'"]
    Client -->|"Creates"| DockerDC["DockerDeploymentConfig<br/>type='docker'"]
    Client -->|"Creates"| ModalDC["ModalDeploymentConfig<br/>type='modal'"]
    Client -->|"Creates"| FargateDC["FargateDeploymentConfig<br/>type='fargate'"]
    Client -->|"Creates"| DaytonaDC["DaytonaDeploymentConfig<br/>type='daytona'"]
    Client -->|"Creates"| RemoteDC["RemoteDeploymentConfig<br/>type='remote'"]
    
    LocalDC -->|"Union member"| Config
    DockerDC -->|"Union member"| Config
    ModalDC -->|"Union member"| Config
    FargateDC -->|"Union member"| Config
    DaytonaDC -->|"Union member"| Config
    RemoteDC -->|"Union member"| Config
    
    Config -->|"Passed to"| Factory
    
    Factory -->|"Calls config.get_deployment()"| ConfigMethod["config.get_deployment()"]
    
    ConfigMethod -->|"Returns"| LocalD["LocalDeployment"]
    ConfigMethod -->|"Returns"| DockerD["DockerDeployment"]
    ConfigMethod -->|"Returns"| ModalD["ModalDeployment"]
    ConfigMethod -->|"Returns"| FargateD["FargateDeployment"]
    ConfigMethod -->|"Returns"| DaytonaD["DaytonaDeployment"]
    ConfigMethod -->|"Returns"| RemoteD["RemoteDeployment"]
```

**Discriminated Union Factory Pattern**: Configuration classes form a discriminated union that routes to concrete deployment implementations via polymorphic `get_deployment()` methods.

Sources: [src/swerex/deployment/config.py:214-229]()

The factory pattern implementation is remarkably simple due to the use of polymorphic methods:

```python
def get_deployment(config: DeploymentConfig) -> AbstractDeployment:
    return config.get_deployment()
```

Each configuration class implements `get_deployment()` to instantiate its corresponding deployment type, lazy-importing the implementation to avoid circular dependencies:

```python
class LocalDeploymentConfig(BaseModel):
    def get_deployment(self) -> AbstractDeployment:
        from swerex.deployment.local import LocalDeployment
        return LocalDeployment.from_config(self)
```

Sources: [src/swerex/deployment/config.py:226-229](), [src/swerex/deployment/config.py:17-20]()

## Deployment Configuration Types

SWE-ReX supports seven deployment types, each with a dedicated configuration class:

| Configuration Class | Type Discriminator | Use Case | Runtime Type | Infrastructure |
|---------------------|-------------------|----------|--------------|----------------|
| `LocalDeploymentConfig` | `"local"` | Host machine execution | `LocalRuntime` | None (direct) |
| `DockerDeploymentConfig` | `"docker"` | Container isolation | `LocalRuntime` | Docker/Podman |
| `ModalDeploymentConfig` | `"modal"` | Serverless cloud | `RemoteRuntime` | Modal Sandbox |
| `FargateDeploymentConfig` | `"fargate"` | AWS container service | `RemoteRuntime` | AWS Fargate |
| `DaytonaDeploymentConfig` | N/A | Development workspace | `RemoteRuntime` | Daytona |
| `RemoteDeploymentConfig` | `"remote"` | Pre-existing server | `RemoteRuntime` | External |
| `DummyDeploymentConfig` | `"dummy"` | Testing/mocking | `DummyRuntime` | None |

The `DeploymentConfig` type is defined as a union of all configuration classes:

```python
DeploymentConfig = (
    LocalDeploymentConfig
    | DockerDeploymentConfig
    | ModalDeploymentConfig
    | FargateDeploymentConfig
    | RemoteDeploymentConfig
    | DummyDeploymentConfig
    | DaytonaDeploymentConfig
)
```

Sources: [src/swerex/deployment/config.py:214-222]()

## Configuration Model Architecture

All configuration classes inherit from Pydantic's `BaseModel` and share common patterns:

```mermaid
classDiagram
    class BaseModel {
        <<Pydantic>>
    }
    
    class LocalDeploymentConfig {
        +type: Literal["local"]
        +model_config: ConfigDict
        +get_deployment() AbstractDeployment
    }
    
    class DockerDeploymentConfig {
        +type: Literal["docker"]
        +image: str
        +port: int | None
        +docker_args: list[str]
        +startup_timeout: float
        +pull: Literal["never", "always", "missing"]
        +platform: str | None
        +container_runtime: Literal["docker", "podman"]
        +model_config: ConfigDict
        +validate_platform_args() dict
        +get_deployment() AbstractDeployment
    }
    
    class ModalDeploymentConfig {
        +type: Literal["modal"]
        +image: str | PurePath
        +startup_timeout: float
        +runtime_timeout: float
        +deployment_timeout: float
        +modal_sandbox_kwargs: dict
        +install_pipx: bool
        +model_config: ConfigDict
        +get_deployment() AbstractDeployment
    }
    
    class FargateDeploymentConfig {
        +type: Literal["fargate"]
        +image: str
        +port: int
        +cluster_name: str
        +execution_role_prefix: str
        +task_definition_prefix: str
        +log_group: str | None
        +security_group_prefix: str
        +fargate_args: dict
        +container_timeout: float
        +runtime_timeout: float
        +model_config: ConfigDict
        +get_deployment() AbstractDeployment
    }
    
    class RemoteDeploymentConfig {
        +type: Literal["remote"]
        +auth_token: str
        +host: str
        +port: int | None
        +timeout: float
        +model_config: ConfigDict
        +get_deployment() AbstractDeployment
    }
    
    class DaytonaDeploymentConfig {
        +api_key: str
        +target: str
        +port: int
        +container_timeout: float
        +runtime_timeout: float
        +image: str
        +get_deployment() AbstractDeployment
    }
    
    BaseModel <|-- LocalDeploymentConfig
    BaseModel <|-- DockerDeploymentConfig
    BaseModel <|-- ModalDeploymentConfig
    BaseModel <|-- FargateDeploymentConfig
    BaseModel <|-- RemoteDeploymentConfig
    BaseModel <|-- DaytonaDeploymentConfig
```

**Configuration Class Hierarchy**: All configuration classes extend Pydantic `BaseModel` and implement `get_deployment()` to enable polymorphic instantiation.

Sources: [src/swerex/deployment/config.py:9-212]()

### Common Patterns

Each configuration class follows these patterns:

1. **Discriminator Field**: A `type` field with a `Literal` type annotation enables type discrimination:
   ```python
   type: Literal["docker"] = "docker"
   ```

2. **Extra Field Validation**: `model_config = ConfigDict(extra="forbid")` prevents typos by rejecting unknown fields

3. **Factory Method**: `get_deployment()` returns an `AbstractDeployment` instance via lazy import

4. **Type-Specific Fields**: Each configuration includes fields relevant to its infrastructure (e.g., `docker_args` for Docker, `modal_sandbox_kwargs` for Modal)

Sources: [src/swerex/deployment/config.py:9-222]()

## Configuration Validation

### Field Validation

Pydantic performs automatic validation on all configuration fields. Configuration classes may include custom validators using `@model_validator` decorators to enforce business logic.

For example, `DockerDeploymentConfig` validates that the `--platform` flag is not specified in both `docker_args` and the dedicated `platform` field:

```mermaid
graph LR
    Input["Configuration Data"]
    Validator["validate_platform_args()"]
    Check1{"--platform in<br/>docker_args?"}
    Check2{"platform field<br/>set?"}
    Extract["Extract platform<br/>from docker_args"]
    Error["Raise ValueError"]
    Valid["Valid Config"]
    
    Input --> Validator
    Validator --> Check1
    Check1 -->|"Yes"| Check2
    Check1 -->|"No"| Valid
    Check2 -->|"Yes"| Error
    Check2 -->|"No"| Extract
    Extract --> Valid
```

**Platform Argument Validation**: The validator extracts `--platform` from `docker_args` into the dedicated `platform` field, preventing duplicate specifications.

Sources: [src/swerex/deployment/config.py:60-87]()

The validator handles two formats:
- `--platform=linux/amd64` (single argument)
- `--platform linux/amd64` (two arguments)

And removes the platform arguments from `docker_args` after extraction.

Sources: [src/swerex/deployment/config.py:60-87]()

### Type Discrimination

The union type `DeploymentConfig` uses the `type` field for discrimination, allowing Pydantic to determine which configuration class to instantiate during deserialization:

```python
# Deserialization automatically selects the correct config class
config_dict = {"type": "docker", "image": "python:3.11"}
config = DeploymentConfig.model_validate(config_dict)
# config is now a DockerDeploymentConfig instance
```

This enables JSON-based configuration files and CLI argument parsing to create the appropriate deployment type without explicit type checking.

Sources: [src/swerex/deployment/config.py:214-222]()

## Factory Function Usage

The `get_deployment()` function provides the entry point for the factory pattern:

```mermaid
sequenceDiagram
    participant Client as "Agent/CLI"
    participant Config as "Configuration Instance"
    participant Factory as "get_deployment()"
    participant Method as "config.get_deployment()"
    participant Deployment as "Deployment Class"
    
    Client->>Config: "Create config object<br/>(e.g., DockerDeploymentConfig)"
    Client->>Factory: "get_deployment(config)"
    Factory->>Config: "Access config object"
    Factory->>Method: "Call config.get_deployment()"
    Method->>Deployment: "Lazy import deployment class"
    Method->>Deployment: "Call Deployment.from_config(config)"
    Deployment->>Deployment: "Instantiate with config fields"
    Deployment-->>Method: "Return deployment instance"
    Method-->>Factory: "Return deployment"
    Factory-->>Client: "Return AbstractDeployment"
```

**Factory Function Execution Flow**: The factory delegates to the configuration's polymorphic method, which lazy-imports and instantiates the appropriate deployment class.

Sources: [src/swerex/deployment/config.py:226-229](), [tests/test_get_deployment.py:20-47]()

Example usage from tests:

```python
# Create a configuration
config = DockerDeploymentConfig(image="python:3.11", port=8080)

# Use factory to create deployment
deployment = get_deployment(config)

# deployment is now a DockerDeployment instance
assert isinstance(deployment, DockerDeployment)
```

Sources: [tests/test_get_deployment.py:25-27]()

## Deployment Instance Creation

Each deployment class implements a `from_config()` class method that constructs the deployment from its configuration:

```mermaid
graph TB
    Config["Configuration Instance<br/>(e.g., DaytonaDeploymentConfig)"]
    GetDep["config.get_deployment()"]
    LazyImport["Lazy import:<br/>from swerex.deployment.daytona<br/>import DaytonaDeployment"]
    FromConfig["DaytonaDeployment.from_config(config)"]
    Construct["DaytonaDeployment(**config.model_dump())"]
    Instance["Deployment Instance<br/>with initialized fields"]
    
    Config --> GetDep
    GetDep --> LazyImport
    LazyImport --> FromConfig
    FromConfig --> Construct
    Construct --> Instance
    
    Instance -.->|"Has"| Runtime["_runtime: RemoteRuntime | None"]
    Instance -.->|"Has"| Sandbox["_sandbox: Sandbox | None"]
    Instance -.->|"Has"| Logger["logger: Logger"]
```

**Deployment Instantiation**: Configuration fields are unpacked into deployment constructor arguments via `model_dump()`.

Sources: [src/swerex/deployment/daytona.py:44-46]()

The `from_config()` pattern is consistent across all deployment types:

```python
@classmethod
def from_config(cls, config: DaytonaDeploymentConfig) -> Self:
    return cls(**config.model_dump())
```

This approach:
1. Uses `model_dump()` to convert Pydantic model to a dictionary
2. Unpacks the dictionary as keyword arguments to the constructor
3. Returns a fully initialized deployment instance

Sources: [src/swerex/deployment/daytona.py:44-46]()

## Module Public API

The deployment abstraction exposes a minimal public API via `src/swerex/deployment/__init__.py`:

```python
from swerex.deployment.config import get_deployment

__all__ = ["get_deployment"]
```

This design:
- Exports only the factory function as the primary interface
- Keeps configuration classes importable via `swerex.deployment.config`
- Hides deployment implementation classes (imported lazily when needed)
- Encourages configuration-driven deployment creation

Sources: [src/swerex/deployment/__init__.py:1-3]()

## Summary

The deployment abstraction layer implements a configuration-driven factory pattern using Pydantic discriminated unions. Key characteristics:

1. **Polymorphic Configuration**: Seven configuration classes unified under `DeploymentConfig` union type
2. **Type-Safe Instantiation**: `type` field discriminator enables automatic config class selection
3. **Lazy Import Pattern**: Deployment classes imported only when needed via `get_deployment()` methods
4. **Validation**: Pydantic validates fields and enforces custom business logic via validators
5. **Consistent Interface**: All configs implement `get_deployment()` returning `AbstractDeployment`
6. **Minimal API**: Single exported function `get_deployment()` provides factory interface

This architecture enables clients to specify execution environments declaratively while maintaining type safety and extensibility.

Sources: [src/swerex/deployment/config.py:1-230](), [src/swerex/deployment/__init__.py:1-3](), [tests/test_get_deployment.py:1-52]()

---

# Page: Client-Server Architecture

# Client-Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/remote.py](src/swerex/runtime/remote.py)
- [src/swerex/server.py](src/swerex/server.py)
- [tests/test_local_runtime.py](tests/test_local_runtime.py)

</details>



## Purpose and Scope

This document describes the client-server architecture that enables distributed execution in SWE-ReX. Specifically, it covers how `RemoteRuntime` communicates with the FastAPI server to provide transparent remote access to runtime functionality. This architecture allows AI agents to execute commands on remote infrastructure (Modal, Fargate, Daytona) using the same API as local execution.

For details about the `RemoteRuntime` implementation, see [Remote Runtime](#3.2). For server endpoint specifications, see [API Endpoints](#5.1). For authentication mechanisms, see [Authentication and Middleware](#5.2).

---

## Architecture Overview

The client-server architecture creates a transparent distributed execution layer. The `RemoteRuntime` class acts as a client that implements the `AbstractRuntime` interface by translating method calls into HTTP requests. The FastAPI server receives these requests and delegates them to a wrapped `LocalRuntime` instance.

```mermaid
graph TB
    subgraph "Client Side"
        Agent["AI Agent"]
        RR["RemoteRuntime"]
        HTTP_Client["aiohttp.ClientSession"]
    end
    
    subgraph "Network Boundary"
        Network["HTTP/JSON over TCP"]
    end
    
    subgraph "Server Side"
        FastAPI["FastAPI Server"]
        Middleware["Authentication & Idempotency"]
        ExcHandler["Exception Handler"]
        LR["LocalRuntime"]
        BS["BashSession"]
    end
    
    Agent --> RR
    RR --> HTTP_Client
    HTTP_Client -.HTTP POST.-> Network
    Network -.HTTP Response.-> HTTP_Client
    
    Network --> FastAPI
    FastAPI --> Middleware
    Middleware --> ExcHandler
    ExcHandler --> LR
    LR --> BS
```

**Architecture Overview: Client-Server Communication Flow**

Sources: [src/swerex/runtime/remote.py:1-266](), [src/swerex/server.py:1-222]()

---

## RemoteRuntime Client

The `RemoteRuntime` class implements `AbstractRuntime` and serves as the client-side component. It maintains an HTTP connection to a remote server and translates all runtime method calls into HTTP requests.

### Configuration and Initialization

The client is configured via `RemoteRuntimeConfig`, which specifies connection parameters:

| Configuration Field | Type | Description |
|-------------------|------|-------------|
| `host` | `str` | Server hostname or IP address |
| `port` | `int \| None` | Server port (optional) |
| `auth_token` | `str \| None` | API authentication token |
| `timeout` | `float` | Request timeout in seconds |

Sources: [src/swerex/runtime/remote.py:45-65]()

### HTTP Client Management

The `RemoteRuntime` uses `aiohttp.ClientSession` for all HTTP communication. Key implementation details:

```mermaid
graph LR
    RR["RemoteRuntime"]
    
    subgraph "Request Properties"
        URL["_api_url"]
        Headers["_headers"]
        Timeout["_get_timeout()"]
    end
    
    subgraph "Request Logic"
        Request["_request()"]
        ExcHandler["_handle_transfer_exception()"]
        RespHandler["_handle_response_errors()"]
    end
    
    RR --> URL
    RR --> Headers
    RR --> Timeout
    RR --> Request
    Request --> ExcHandler
    Request --> RespHandler
```

**RemoteRuntime Request Pipeline**

The `_headers` property constructs authentication headers:
- Sets `X-API-Key` header if `auth_token` is configured
- Returns empty dict if no authentication is needed

The `_api_url` property constructs the base URL:
- Combines `host` and `port` (if specified)
- Adds `http://` prefix if missing

Sources: [src/swerex/runtime/remote.py:66-83]()

### Request Method Implementation

The `_request()` method is the central HTTP request handler that all runtime methods delegate to:

```mermaid
sequenceDiagram
    participant Method as "Runtime Method"
    participant Request as "_request()"
    participant Session as "aiohttp.ClientSession"
    participant Server as "FastAPI Server"
    
    Method->>Request: "endpoint, payload, output_class"
    Request->>Request: "Generate UUID request_id"
    Request->>Request: "Set X-Request-ID header"
    
    loop "Retry Logic (up to num_retries)"
        Request->>Session: "Create new session"
        Session->>Server: "POST with JSON payload"
        alt "Success"
            Server-->>Session: "200 OK + JSON"
            Session-->>Request: "Response data"
            Request->>Request: "Deserialize to output_class"
            Request-->>Method: "Return typed response"
        else "Error"
            Server-->>Session: "Error response"
            Session-->>Request: "Exception"
            Request->>Request: "Exponential backoff"
        end
    end
```

**Request Method Flow with Retry Logic**

Key features:
- **Idempotency**: Each request gets a unique `X-Request-ID` header
- **Retry logic**: Exponential backoff with jitter (0.1s → 5s max delay)
- **Type safety**: Deserializes responses into Pydantic models
- **Connection cleanup**: Uses `force_close=True` on TCP connector

Sources: [src/swerex/runtime/remote.py:165-198]()

---

## FastAPI Server

The FastAPI server provides HTTP endpoints that wrap a `LocalRuntime` instance. All endpoints delegate to the underlying runtime while handling authentication, idempotency, and exception serialization.

### Server Initialization

```mermaid
graph TB
    Main["main()"]
    Parser["argparse.ArgumentParser"]
    App["FastAPI app"]
    Runtime["LocalRuntime instance"]
    Uvicorn["uvicorn.run()"]
    
    Main --> Parser
    Parser --> App
    App --> Runtime
    Main --> Uvicorn
    
    subgraph "Global State"
        AuthToken["AUTH_TOKEN"]
        RespMgr["ResponseManager"]
    end
    
    Runtime -.wrapped by.-> App
    AuthToken -.used by.-> Middleware["@app.middleware"]
    RespMgr -.used by.-> Middleware
```

**Server Component Initialization**

The server is initialized with:
- A single `LocalRuntime` instance (shared across all requests)
- `AUTH_TOKEN` global variable (set from command-line argument)
- `ResponseManager` for idempotency caching

Sources: [src/swerex/server.py:31-34](), [src/swerex/server.py:193-218]()

### Endpoint Mapping

The server exposes HTTP endpoints for all `AbstractRuntime` methods:

| HTTP Endpoint | Runtime Method | Request Model | Response Model |
|--------------|----------------|---------------|----------------|
| `GET /is_alive` | `is_alive()` | None | `IsAliveResponse` |
| `POST /create_session` | `create_session()` | `CreateSessionRequest` | `CreateSessionResponse` |
| `POST /run_in_session` | `run_in_session()` | `Action` | `Observation` |
| `POST /close_session` | `close_session()` | `CloseSessionRequest` | `CloseSessionResponse` |
| `POST /execute` | `execute()` | `Command` | `CommandResponse` |
| `POST /read_file` | `read_file()` | `ReadFileRequest` | `ReadFileResponse` |
| `POST /write_file` | `write_file()` | `WriteFileRequest` | `WriteFileResponse` |
| `POST /upload` | `upload()` | `UploadFile` (multipart) | `UploadResponse` |
| `POST /close` | `close()` | None | `CloseResponse` |

Each endpoint follows the same pattern:
1. Receive request with Pydantic model
2. Delegate to `runtime` method
3. Serialize response via `serialize_model()`

Sources: [src/swerex/server.py:122-191]()

---

## Communication Protocol

### Request Format

All POST requests (except `/upload`) use JSON payloads with the following structure:

```mermaid
graph LR
    subgraph "HTTP Request"
        Method["POST"]
        Headers["Headers"]
        Body["JSON Body"]
    end
    
    subgraph "Required Headers"
        ApiKey["X-API-Key: <token>"]
        ReqId["X-Request-ID: <uuid>"]
    end
    
    subgraph "JSON Structure"
        Model["Pydantic model.model_dump()"]
    end
    
    Method --> Headers
    Headers --> Body
    ApiKey -.included in.-> Headers
    ReqId -.included in.-> Headers
    Model -.serialized to.-> Body
```

**HTTP Request Structure**

Example request for `create_session`:
```json
{
  "session_type": "bash",
  "name": "main",
  "timeout": 10.0,
  "startup_files": [".bashrc"]
}
```

Sources: [src/swerex/runtime/remote.py:165-186]()

### Response Format

Successful responses (status 200) return JSON-serialized Pydantic models:

```json
{
  "session_id": "abc123",
  "message": "Session created successfully"
}
```

Error responses use custom status codes:
- **511**: SWE-ReX exception (includes serialized exception)
- **401**: Authentication failure
- **400-500**: Standard HTTP errors

Sources: [src/swerex/server.py:105-120]()

### File Upload Protocol

The `/upload` endpoint uses multipart form data instead of JSON:

```mermaid
sequenceDiagram
    participant Client as "RemoteRuntime"
    participant Temp as "Temp Directory"
    participant Server as "FastAPI /upload"
    participant Target as "Target Path"
    
    alt "Directory Upload"
        Client->>Temp: "Create zip archive"
        Temp-->>Client: "zip file"
        Client->>Server: "POST multipart (file + target_path + unzip=true)"
        Server->>Target: "Extract zip contents"
        Server-->>Client: "UploadResponse"
    else "File Upload"
        Client->>Server: "POST multipart (file + target_path + unzip=false)"
        Server->>Target: "Move file"
        Server-->>Client: "UploadResponse"
    end
```

**File Upload Flow**

Form fields:
- `file`: The file/archive binary data
- `target_path`: Destination path on server
- `unzip`: Boolean flag for archive extraction

Sources: [src/swerex/runtime/remote.py:223-262](), [src/swerex/server.py:162-185]()

---

## Authentication and Security

### API Key Authentication

The server implements API key authentication via middleware:

```mermaid
graph TB
    Request["Incoming Request"]
    Middleware["@app.middleware('http')"]
    Auth["authenticate()"]
    KeyCheck{"AUTH_TOKEN set?"}
    ExtractKey["api_key_header()"]
    ValidateKey{"api_key == AUTH_TOKEN?"}
    NextMiddleware["call_next()"]
    Reject["HTTPException(401)"]
    
    Request --> Middleware
    Middleware --> Auth
    Auth --> KeyCheck
    KeyCheck -->|"Yes"| ExtractKey
    KeyCheck -->|"No"| NextMiddleware
    ExtractKey --> ValidateKey
    ValidateKey -->|"Match"| NextMiddleware
    ValidateKey -->|"Mismatch"| Reject
```

**Authentication Middleware Flow**

The authentication middleware:
1. Checks if `AUTH_TOKEN` is configured
2. Extracts `X-API-Key` header from request
3. Compares with configured token
4. Rejects with 401 if mismatch

The client sets this header in `_headers` property:
```python
if self._config.auth_token:
    return {"X-API-Key": self._config.auth_token}
```

Sources: [src/swerex/server.py:67-75](), [src/swerex/runtime/remote.py:72-77]()

---

## Idempotency and Response Caching

### Request ID System

The server implements idempotency to handle retries safely:

```mermaid
graph TB
    Request["Request with X-Request-ID"]
    Middleware["handle_request_id()"]
    Cache["ResponseManager"]
    Check{"ID in cache?"}
    CachedResp["Return cached response"]
    Process["call_next()"]
    Execute["Process request"]
    Response["Generate response"]
    Store["Store in cache"]
    
    Request --> Middleware
    Middleware --> Cache
    Cache --> Check
    Check -->|"Yes"| CachedResp
    Check -->|"No"| Process
    Process --> Execute
    Execute --> Response
    Response --> Store
    Store --> CachedResp
```

**Idempotency via Request ID Caching**

The `ResponseManager` class maintains:
- `last_processed_request_id`: UUID of last request
- `last_processed_response`: Cached response object

If a request arrives with a previously seen ID, the cached response is returned immediately without re-execution. This ensures:
- **Retry safety**: Retried requests don't execute twice
- **Network resilience**: Client can safely retry on connection errors

Limitations:
- Only stores **one** response (not multi-client safe)
- Cache is in-memory (lost on server restart)

Sources: [src/swerex/server.py:42-64](), [src/swerex/server.py:77-103]()

### Client-Side Retry Logic

The client implements exponential backoff with jitter:

| Attempt | Delay Range | Max Delay |
|---------|-------------|-----------|
| 1 | 0.1s | 0.1s |
| 2 | 0.2-0.7s | 5s |
| 3 | 0.4-0.9s | 5s |
| N | Exponential + random(0-0.5s) | 5s |

Sources: [src/swerex/runtime/remote.py:172-197]()

---

## Exception Transfer Mechanism

### Serialization on Server

The server catches all exceptions and serializes them for network transfer:

```mermaid
graph TB
    Endpoint["Endpoint Handler"]
    Exception["Exception Raised"]
    Handler["@app.exception_handler"]
    Transfer["_ExceptionTransfer"]
    JSON["JSONResponse"]
    
    Endpoint -->|"raises"| Exception
    Exception --> Handler
    Handler --> Transfer
    
    subgraph "_ExceptionTransfer Fields"
        Msg["message: str(exc)"]
        Class["class_path: module.Class"]
        TB["traceback: format_exc()"]
        Extra["extra_info: getattr(exc, 'extra_info', {})"]
    end
    
    Transfer --> Msg
    Transfer --> Class
    Transfer --> TB
    Transfer --> Extra
    Transfer --> JSON
    JSON -->|"status_code: 511"| Client["Client"]
```

**Exception Serialization Process**

The `_ExceptionTransfer` model captures:
- **message**: Exception message string
- **class_path**: Fully qualified class name (`module.ClassName`)
- **traceback**: Full traceback as string
- **extra_info**: Custom exception metadata

Sources: [src/swerex/server.py:105-120]()

### Reconstruction on Client

The client reconstructs exceptions on the client side:

```mermaid
graph TB
    Response["HTTP Response"]
    Check{"status == 511?"}
    Deserialize["_ExceptionTransfer.parse()"]
    Reconstruct["_handle_transfer_exception()"]
    ParsePath["Parse class_path"]
    Import["Import module"]
    GetClass["Get exception class"]
    Create["Instantiate exception"]
    SetExtra["Set extra_info"]
    Raise["raise exception"]
    
    Response --> Check
    Check -->|"Yes"| Deserialize
    Deserialize --> Reconstruct
    Reconstruct --> ParsePath
    ParsePath --> Import
    Import --> GetClass
    GetClass --> Create
    Create --> SetExtra
    SetExtra --> Raise
    
    Check -->|"No"| OtherHandler["Other error handling"]
```

**Exception Reconstruction Process**

The reconstruction process:
1. Parses `class_path` into module and class name
2. Imports the module (if available)
3. Gets the exception class from module
4. Instantiates with original message
5. Attaches `extra_info` attribute
6. Raises the reconstructed exception

Fallback behavior:
- If module import fails → raises `SwerexException`
- If class not found → raises `SwerexException`
- Builtin exceptions use `__builtins__` module

This allows clients to catch specific exception types (e.g., `NonZeroExitCode`) even though the exception originated on a remote server.

Sources: [src/swerex/runtime/remote.py:84-116](), [src/swerex/runtime/remote.py:117-127]()

---

## Complete Request-Response Flow

The following diagram shows a complete end-to-end flow for a `run_in_session` request:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant RR as "RemoteRuntime"
    participant HTTP as "aiohttp"
    participant Server as "FastAPI"
    participant Auth as "Auth Middleware"
    participant Idem as "Idempotency Middleware"
    participant Handler as "run_in_session()"
    participant LR as "LocalRuntime"
    participant BS as "BashSession"
    
    Agent->>RR: "run_in_session(BashAction)"
    RR->>RR: "Generate request_id UUID"
    RR->>HTTP: "POST /run_in_session"
    
    Note over HTTP,Server: "HTTP Headers: X-API-Key, X-Request-ID"
    
    HTTP->>Server: "Request arrives"
    Server->>Auth: "Middleware: authenticate()"
    Auth->>Auth: "Validate X-API-Key"
    Auth->>Idem: "Pass through"
    
    Idem->>Idem: "Check request_id in cache"
    alt "Cache Hit"
        Idem-->>HTTP: "Return cached response"
    else "Cache Miss"
        Idem->>Handler: "Route to endpoint"
        Handler->>LR: "run_in_session(action)"
        LR->>BS: "Execute command in session"
        BS-->>LR: "BashObservation"
        LR-->>Handler: "Return observation"
        Handler->>Handler: "serialize_model()"
        Handler-->>Idem: "JSON response"
        Idem->>Idem: "Cache response with request_id"
        Idem-->>HTTP: "Return response"
    end
    
    HTTP-->>RR: "JSON response data"
    RR->>RR: "Deserialize to Observation"
    RR-->>Agent: "Return Observation"
```

**Complete Request-Response Flow for run_in_session**

Sources: [src/swerex/runtime/remote.py:203-206](), [src/swerex/server.py:137-140]()

---

## Connection Management

### Client Connection Lifecycle

The `RemoteRuntime` creates a new `aiohttp.ClientSession` for each request:

```python
async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(force_close=True)) as session:
    async with session.post(request_url, ...) as resp:
        # Handle response
```

Key connection settings:
- **force_close=True**: Ensures connections are closed immediately after use
- **Per-request sessions**: No connection pooling (simplifies lifecycle)

Sources: [src/swerex/runtime/remote.py:135-141](), [src/swerex/runtime/remote.py:179-186]()

### Server Runtime Lifecycle

The server maintains a single `LocalRuntime` instance throughout its lifetime:

```python
runtime = LocalRuntime()  # Global instance
```

This runtime:
- Manages multiple `BashSession` instances
- Persists across all client requests
- Is closed when server shuts down

Sources: [src/swerex/server.py:32](), [src/swerex/server.py:187-191]()

---

## Health Checking

The `/is_alive` endpoint supports health checks with robust error handling:

```mermaid
graph TB
    IsAlive["is_alive()"]
    Try["Try request"]
    Success{"status == 200?"}
    Return200["IsAliveResponse(is_alive=True)"]
    
    Exception511{"status == 511?"}
    TransferExc["Deserialize & raise exception"]
    
    OtherStatus["Other status code"]
    ReturnFalse["IsAliveResponse(is_alive=False, message)"]
    
    ClientError["aiohttp.ClientError"]
    ReturnError["IsAliveResponse(is_alive=False, traceback)"]
    
    IsAlive --> Try
    Try --> Success
    Success -->|"Yes"| Return200
    Success -->|"No"| Exception511
    Exception511 -->|"Yes"| TransferExc
    Exception511 -->|"No"| OtherStatus
    OtherStatus --> ReturnFalse
    
    Try -->|"Network error"| ClientError
    ClientError --> ReturnError
```

**Health Check Error Handling**

The `is_alive()` method:
- Returns `is_alive=True` only on successful 200 response
- Catches all exceptions and converts to `IsAliveResponse(is_alive=False)`
- Includes error details in the `message` field
- Never raises exceptions (fails gracefully)

This enables `wait_until_alive()` to poll reliably during deployment startup.

Sources: [src/swerex/runtime/remote.py:128-161]()

---

## Summary

The client-server architecture provides transparent distributed execution through:

| Component | Responsibility |
|-----------|---------------|
| `RemoteRuntime` | HTTP client implementing `AbstractRuntime` |
| FastAPI Server | HTTP server wrapping `LocalRuntime` |
| Authentication | API key validation via middleware |
| Idempotency | Request ID caching via `ResponseManager` |
| Exception Transfer | Serialization/reconstruction of exceptions |
| File Upload | Multipart form data with zip support |

This architecture enables AI agents to execute commands on remote infrastructure (Modal, Fargate, Daytona) using the same interface as local execution, supporting massively parallel agent runs across distributed sandboxes.

Sources: [src/swerex/runtime/remote.py:1-266](), [src/swerex/server.py:1-222]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)

</details>



The Runtime System is the core execution layer of SWE-ReX, responsible for managing shell sessions, executing commands, and providing file operations. It defines a common interface (`AbstractRuntime`) with two primary implementations: `LocalRuntime` for direct command execution and `RemoteRuntime` for distributed execution over HTTP.

For details on specific runtime implementations, see [Local Runtime](#3.1), [Remote Runtime](#3.2), and [Abstract Runtime Interface](#3.3). For information on how runtimes are instantiated and managed by deployments, see [Deployment System](#4).

---

## Runtime Architecture

The runtime system uses an abstract interface pattern to support both local and remote execution environments with identical APIs. All runtimes implement the `AbstractRuntime` interface, which defines nine core methods for session management, command execution, and file operations.

### Runtime Class Hierarchy

```mermaid
classDiagram
    class AbstractRuntime {
        <<abstract>>
        +is_alive(timeout) IsAliveResponse
        +create_session(request) CreateSessionResponse
        +run_in_session(action) Observation
        +close_session(request) CloseSessionResponse
        +execute(command) CommandResponse
        +read_file(request) ReadFileResponse
        +write_file(request) WriteFileResponse
        +upload(request) UploadResponse
        +close() CloseResponse
    }
    
    class LocalRuntime {
        -_config: LocalRuntimeConfig
        -_sessions: dict[str, Session]
        -logger: Logger
        +from_config(config) LocalRuntime
        +sessions: dict[str, Session]
    }
    
    class RemoteRuntime {
        -_host: str
        -_auth_token: str
        -_session: ClientSession
        -_request_id_counter: int
        -_idempotent_cache: dict
        +from_config(config) RemoteRuntimeConfig
    }
    
    class BashSession {
        -_ps1: str
        -_shell: spawn
        -request: CreateBashSessionRequest
        +start() CreateBashSessionResponse
        +run(action) BashObservation
        +close() CloseBashSessionResponse
        +interrupt(action) BashObservation
    }
    
    AbstractRuntime <|-- LocalRuntime
    AbstractRuntime <|-- RemoteRuntime
    LocalRuntime o-- BashSession
```

**Sources:** [src/swerex/runtime/abstract.py:234-288](), [src/swerex/runtime/local.py:364-477]()

---

## Runtime Responsibilities

Each runtime implementation provides the following capabilities:

| Capability | Method | Description |
|------------|--------|-------------|
| **Health Check** | `is_alive()` | Verify runtime availability and connectivity |
| **Session Management** | `create_session()`, `close_session()` | Spawn and terminate persistent shell sessions |
| **Interactive Execution** | `run_in_session()` | Execute commands within a named session with state preservation |
| **One-shot Execution** | `execute()` | Run commands via `subprocess.run()` without session state |
| **File Operations** | `read_file()`, `write_file()`, `upload()` | Read, write, and upload files to the runtime environment |
| **Cleanup** | `close()` | Terminate all sessions and release resources |

### Session vs. Execute Pattern

```mermaid
graph TB
    subgraph "Session-based Execution"
        CS[create_session]
        RIS1["run_in_session('export X=1')"]
        RIS2["run_in_session('echo $X')"]
        CLS[close_session]
        
        CS --> RIS1
        RIS1 --> RIS2
        RIS2 --> CLS
    end
    
    subgraph "One-shot Execution"
        EX1["execute('ls -la')"]
        EX2["execute('pwd')"]
    end
    
    Note1["State preserved between commands"]
    Note2["No state preservation"]
    
    RIS1 -.-> Note1
    EX1 -.-> Note2
```

Sessions maintain environment variables, working directories, and shell state across multiple commands, while `execute()` runs each command in isolation. Sessions are implemented via persistent `pexpect.spawn` processes, while `execute()` uses `subprocess.run()`.

**Sources:** [src/swerex/runtime/local.py:389-416](), [src/swerex/runtime/local.py:418-451]()

---

## Local and Remote Execution Architecture

The runtime system supports two execution modes that share identical interfaces but differ in their implementation strategy:

### Execution Mode Comparison

```mermaid
graph TB
    subgraph "Local Execution Path"
        LD[LocalDeployment]
        LR[LocalRuntime]
        BS[BashSession]
        PE[pexpect.spawn]
        SP[subprocess.run]
        
        LD --> LR
        LR --> BS
        LR --> SP
        BS --> PE
    end
    
    subgraph "Remote Execution Path"
        MD[ModalDeployment]
        RR[RemoteRuntime]
        HTTP["aiohttp HTTP Client"]
        FAPI["FastAPI Server"]
        LR2[LocalRuntime]
        BS2[BashSession]
        PE2[pexpect.spawn]
        
        MD --> RR
        RR --> HTTP
        HTTP --> FAPI
        FAPI --> LR2
        LR2 --> BS2
        BS2 --> PE2
    end
    
    Note1["Direct execution on host or in Docker container"]
    Note2["HTTP bridge to remote LocalRuntime instance"]
    
    LR -.-> Note1
    HTTP -.-> Note2
```

**Key Insight:** `RemoteRuntime` does not reimplement execution logic. Instead, it translates method calls to HTTP requests that are handled by a `FastAPI` server wrapping a `LocalRuntime` instance. This allows cloud deployments (Modal, Fargate, Daytona) to leverage the same battle-tested execution code.

**Sources:** [src/swerex/runtime/local.py:364-380](), [src/swerex/deployment/abstract.py:1-100]()

---

## Session Management

Runtimes maintain a dictionary of named sessions, allowing multiple concurrent shell environments within a single runtime instance.

### Session Lifecycle

```mermaid
sequenceDiagram
    participant Agent
    participant Runtime as LocalRuntime
    participant Session as BashSession
    participant Shell as pexpect.spawn
    
    Agent->>Runtime: create_session(CreateBashSessionRequest)
    Runtime->>Session: Initialize BashSession
    Session->>Shell: spawn("/usr/bin/env bash")
    Session->>Shell: Source startup files
    Session->>Shell: Set PS1="SHELLPS1PREFIX"
    Shell-->>Session: Ready
    Session-->>Runtime: CreateBashSessionResponse
    Runtime-->>Agent: Session created
    
    loop Command Execution
        Agent->>Runtime: run_in_session(BashAction)
        Runtime->>Session: run(action)
        Session->>Shell: sendline(command)
        Session->>Shell: expect(PS1)
        Shell-->>Session: Output + exit code
        Session-->>Runtime: BashObservation
        Runtime-->>Agent: Result
    end
    
    Agent->>Runtime: close_session(CloseBashSessionRequest)
    Runtime->>Session: close()
    Session->>Shell: close()
    Runtime->>Runtime: Delete from sessions dict
```

Sessions are stored in `LocalRuntime._sessions` as a `dict[str, Session]` mapping session names to `Session` instances. The "default" session is commonly used for single-session workflows, but agents can create multiple named sessions for parallel execution or isolation.

**Sources:** [src/swerex/runtime/local.py:374-416](), [src/swerex/runtime/local.py:128-362]()

---

## Request and Response Models

The runtime system uses Pydantic models with discriminated unions to support polymorphic session types. All models are defined in `abstract.py` and shared between local and remote implementations.

### Core Model Categories

| Category | Request Types | Response Types | Purpose |
|----------|--------------|----------------|---------|
| **Session Lifecycle** | `CreateBashSessionRequest` | `CreateBashSessionResponse` | Start new shell sessions |
| | `CloseBashSessionRequest` | `CloseBashSessionResponse` | Terminate sessions |
| **Command Execution** | `BashAction` | `BashObservation` | Execute commands in sessions |
| | `BashInterruptAction` | `BashObservation` | Interrupt running commands |
| | `Command` | `CommandResponse` | One-shot subprocess execution |
| **File Operations** | `ReadFileRequest` | `ReadFileResponse` | Read file contents |
| | `WriteFileRequest` | `WriteFileResponse` | Write file contents |
| | `UploadRequest` | `UploadResponse` | Upload files/directories |
| **Health Check** | N/A | `IsAliveResponse` | Runtime availability status |

### Discriminated Union Pattern

The system uses Pydantic's `Field(discriminator=...)` feature for type-safe polymorphism:

```mermaid
graph TB
    CSR["CreateSessionRequest<br/>(Union Type)"]
    CBSR["CreateBashSessionRequest<br/>session_type='bash'"]
    
    Action["Action<br/>(Union Type)"]
    BA["BashAction<br/>action_type='bash'"]
    BIA["BashInterruptAction<br/>action_type='bash_interrupt'"]
    
    Obs["Observation<br/>(Union Type)"]
    BO["BashObservation<br/>session_type='bash'"]
    
    CSR --> CBSR
    Action --> BA
    Action --> BIA
    Obs --> BO
    
    Note1["Extensible: Add PythonSessionRequest,<br/>IPythonAction, etc. in future"]
    
    CSR -.-> Note1
```

This design allows future extension to support other session types (e.g., Python REPL, IPython, GDB) without breaking existing code.

**Sources:** [src/swerex/runtime/abstract.py:23-47](), [src/swerex/runtime/abstract.py:51-123]()

---

## Exception Handling in Runtime System

The runtime system defines a hierarchy of exceptions for different failure modes:

```mermaid
graph TB
    SE[SwerexException]
    
    SE --> SNI[SessionNotInitializedError]
    SE --> NZE[NonZeroExitCodeError]
    SE --> BIS[BashIncorrectSyntaxError]
    SE --> CTE[CommandTimeoutError]
    SE --> NEE[NoExitCodeError]
    SE --> SEE[SessionExistsError]
    SE --> SDNE[SessionDoesNotExistError]
    
    Note1["Raised when shell not spawned"]
    Note2["Raised when command fails and check='raise'"]
    Note3["Raised when bash -n detects syntax error"]
    Note4["Raised when pexpect.TIMEOUT occurs"]
    Note5["Raised when exit code extraction fails"]
    Note6["Raised when creating duplicate session"]
    Note7["Raised when referencing missing session"]
    
    SNI -.-> Note1
    NZE -.-> Note2
    BIS -.-> Note3
    CTE -.-> Note4
    NEE -.-> Note5
    SEE -.-> Note6
    SDNE -.-> Note7
```

For remote execution, exceptions are serialized using `_ExceptionTransfer` and reconstructed on the client side, preserving the original exception type and traceback. See [Remote Exception Transfer](#7.2) for details.

**Sources:** [src/swerex/exceptions.py:1-53](), [src/swerex/runtime/abstract.py:224-232]()

---

## Runtime Configuration

Runtimes are configured via Pydantic configuration models:

- **`LocalRuntimeConfig`**: Currently minimal, used for extensibility
- **`RemoteRuntimeConfig`**: Specifies `host`, `auth_token`, and optional `timeout` settings

Both runtime classes provide a `from_config()` class method for instantiation from configuration objects:

```python
config = LocalRuntimeConfig()
runtime = LocalRuntime.from_config(config)
```

Configuration models are passed to runtime constructors by deployment classes during the deployment lifecycle. See [Deployment Configuration](#4.1) for how configurations are specified.

**Sources:** [src/swerex/runtime/local.py:377-379](), [src/swerex/runtime/config.py:1-20]()

---

## Integration with Deployment System

Runtimes are instantiated and managed by deployment classes. The deployment system is responsible for:

1. **Provisioning infrastructure** (local process, Docker container, cloud sandbox)
2. **Starting the runtime** (for local) or establishing connectivity (for remote)
3. **Waiting for runtime availability** via `is_alive()` polling
4. **Providing the runtime instance** to agent code
5. **Cleaning up** via `runtime.close()` and infrastructure teardown

```mermaid
sequenceDiagram
    participant Agent
    participant Deployment
    participant Runtime
    participant Infrastructure
    
    Agent->>Deployment: deployment.start()
    Deployment->>Infrastructure: Provision (Docker/Modal/etc)
    Infrastructure-->>Deployment: Ready
    Deployment->>Runtime: Create/Connect Runtime
    
    loop Health Check
        Deployment->>Runtime: is_alive()
        Runtime-->>Deployment: IsAliveResponse
    end
    
    Deployment-->>Agent: Runtime available
    
    Agent->>Runtime: Use runtime methods
    
    Agent->>Deployment: deployment.stop()
    Deployment->>Runtime: close()
    Deployment->>Infrastructure: Teardown
```

This separation of concerns allows the same `LocalRuntime` implementation to run in diverse environments (local, Docker, Modal, Fargate) without modification.

**Sources:** [src/swerex/deployment/abstract.py:50-150](), [src/swerex/runtime/abstract.py:244-246]()

---

# Page: Local Runtime

# Local Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



## Purpose and Scope

This document covers the `LocalRuntime` implementation, which provides direct command execution on the host machine or within a container. The `LocalRuntime` class implements the `AbstractRuntime` interface (see [3.3](#3.3)) and manages interactive bash sessions via the `BashSession` class. This is the core execution layer that performs actual command execution, as opposed to `RemoteRuntime` (see [3.2](#3.2)) which communicates with a server over HTTP.

The LocalRuntime is used by both local and Docker deployments, and also runs on the server side for cloud deployments (Modal, Fargate, Daytona).

**Sources:** [src/swerex/runtime/local.py:364-477]()

---

## System Architecture

The LocalRuntime system consists of two main components: the `LocalRuntime` class that manages multiple sessions and handles stateless operations, and the `BashSession` class that maintains persistent interactive shell sessions using `pexpect`.

```mermaid
graph TB
    subgraph "LocalRuntime Core"
        LR["LocalRuntime"]
        Sessions["sessions: dict[str, Session]"]
        Config["LocalRuntimeConfig"]
    end
    
    subgraph "Session Management"
        Session["Session (ABC)"]
        BashSession["BashSession"]
        PexpectShell["pexpect.spawn<br/>/usr/bin/env bash"]
    end
    
    subgraph "Stateless Operations"
        Execute["execute()"]
        SubProcess["subprocess.run"]
        ReadFile["read_file()"]
        WriteFile["write_file()"]
        Upload["upload()"]
    end
    
    subgraph "Helper Functions"
        CheckBash["_check_bash_command()"]
        SplitBash["_split_bash_command()"]
        StripControl["_strip_control_chars()"]
    end
    
    LR --> Sessions
    LR --> Config
    Sessions --> BashSession
    BashSession --> PexpectShell
    BashSession --> CheckBash
    BashSession --> SplitBash
    BashSession --> StripControl
    
    LR --> Execute
    Execute --> SubProcess
    LR --> ReadFile
    LR --> WriteFile
    LR --> Upload
    
    Session -.implements.-> BashSession
```

**Sources:** [src/swerex/runtime/local.py:1-477]()

---

## LocalRuntime Class

The `LocalRuntime` class implements the `AbstractRuntime` interface and provides command execution capabilities through two mechanisms: persistent interactive sessions (`BashSession`) and one-off subprocess commands.

### Class Structure

```mermaid
classDiagram
    class AbstractRuntime {
        <<interface>>
        +is_alive()
        +create_session()
        +run_in_session()
        +close_session()
        +execute()
        +read_file()
        +write_file()
        +upload()
        +close()
    }
    
    class LocalRuntime {
        -_config: LocalRuntimeConfig
        -_sessions: dict[str, Session]
        +logger: Logger
        +from_config(config)
        +sessions: dict[str, Session]
        +is_alive()
        +create_session(request)
        +run_in_session(action)
        +close_session(request)
        +execute(command)
        +read_file(request)
        +write_file(request)
        +upload(request)
        +close()
    }
    
    class Session {
        <<abstract>>
        +start()
        +run(action)
        +close()
    }
    
    class BashSession {
        -_ps1: str
        -_shell: pexpect.spawn | None
        +request: CreateBashSessionRequest
        +logger: Logger
        +shell: pexpect.spawn
        +start()
        +run(action)
        +close()
        +interrupt(action)
        +interact()
        -_run_normal(action)
        -_run_interactive(action)
        -_get_reset_commands()
        -_eat_following_output()
    }
    
    AbstractRuntime <|-- LocalRuntime
    Session <|-- BashSession
    LocalRuntime --> Session
    LocalRuntime --> BashSession
```

**Sources:** [src/swerex/runtime/local.py:364-477](), [src/swerex/runtime/local.py:117-362]()

### Initialization and Configuration

The `LocalRuntime` constructor accepts a `LocalRuntimeConfig` and maintains a dictionary of active sessions:

| Attribute | Type | Description |
|-----------|------|-------------|
| `_config` | `LocalRuntimeConfig` | Runtime configuration settings |
| `_sessions` | `dict[str, Session]` | Map of session names to Session objects |
| `logger` | `logging.Logger` | Logger instance for runtime operations |

**Sources:** [src/swerex/runtime/local.py:365-375]()

### Session Management Methods

#### create_session()

Creates a new bash session and stores it in the sessions dictionary. Currently only supports `CreateBashSessionRequest`.

```python
async def create_session(self, request: CreateSessionRequest) -> CreateSessionResponse
```

- **Raises:** `SessionExistsError` if session name already exists
- **Process:** Instantiates `BashSession`, stores in `_sessions`, calls `session.start()`

**Sources:** [src/swerex/runtime/local.py:389-400]()

#### run_in_session()

Executes an action within an existing session.

```python
async def run_in_session(self, action: Action) -> Observation
```

- **Raises:** `SessionDoesNotExistError` if session doesn't exist
- **Delegates to:** The session's `run()` method

**Sources:** [src/swerex/runtime/local.py:402-407]()

#### close_session()

Terminates a session and removes it from the sessions dictionary.

```python
async def close_session(self, request: CloseSessionRequest) -> CloseSessionResponse
```

- **Raises:** `SessionDoesNotExistError` if session doesn't exist
- **Process:** Calls `session.close()`, removes from `_sessions`

**Sources:** [src/swerex/runtime/local.py:409-416]()

### Stateless Operations

#### execute()

Executes a one-off command using `subprocess.run`, independent of any session.

```python
async def execute(self, command: Command) -> CommandResponse
```

Key parameters from `Command`:
- `shell`: Whether to run command through shell
- `timeout`: Command timeout in seconds
- `check`: Whether to raise on non-zero exit code
- `env`: Environment variables
- `cwd`: Working directory
- `merge_output_streams`: Whether to merge stderr into stdout

**Raises:**
- `CommandTimeoutError` if timeout exceeded
- `NonZeroExitCodeError` if `check=True` and exit code is non-zero

**Sources:** [src/swerex/runtime/local.py:418-451]()

#### File Operations

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `read_file()` | Reads file contents | Uses `Path.read_text()` |
| `write_file()` | Writes file contents | Uses `Path.write_text()`, creates parent dirs |
| `upload()` | Copies file or directory | Uses `shutil.copy()` or `shutil.copytree()` |

**Sources:** [src/swerex/runtime/local.py:453-470]()

---

## BashSession Class

The `BashSession` class represents a persistent interactive bash shell controlled via `pexpect`. It implements the `Session` abstract base class.

### Session Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant BS as BashSession
    participant Shell as pexpect.spawn
    
    Note over Client,Shell: Initialization
    Client->>BS: __init__(CreateBashSessionRequest)
    BS->>BS: Set _ps1 = "SHELLPS1PREFIX"
    
    Note over Client,Shell: Session Start
    Client->>BS: start()
    BS->>Shell: spawn("/usr/bin/env bash")
    BS->>Shell: Set PS1, PS2, PS0 env vars
    BS->>Shell: source startup files (if any)
    BS->>Shell: sendline(reset commands)
    BS->>Shell: expect(PS1)
    Shell-->>BS: Ready
    BS-->>Client: CreateBashSessionResponse
    
    Note over Client,Shell: Command Execution
    loop For each command
        Client->>BS: run(BashAction)
        BS->>BS: _check_bash_command()
        BS->>BS: _split_bash_command()
        BS->>Shell: sendline(command)
        BS->>Shell: expect(PS1 or expect_string)
        Shell-->>BS: Output
        BS->>Shell: echo $? for exit code
        Shell-->>BS: Exit code
        BS-->>Client: BashObservation
    end
    
    Note over Client,Shell: Session Close
    Client->>BS: close()
    BS->>Shell: close()
    BS->>BS: Set _shell = None
    BS-->>Client: CloseBashSessionResponse
```

**Sources:** [src/swerex/runtime/local.py:128-362]()

### Initialization and PS1 Prompt

The `BashSession` constructor sets up the session request and defines a unique PS1 prompt for command completion detection:

```python
def __init__(self, request: CreateBashSessionRequest, *, logger: logging.Logger | None = None)
```

- `_ps1 = "SHELLPS1PREFIX"`: Unique prompt string for detecting command completion
- `_shell`: Initially `None`, set to `pexpect.spawn` after `start()`
- `_UNIQUE_STRING = "UNIQUESTRING29234"`: Used for fallback termination detection

**Sources:** [src/swerex/runtime/local.py:131-139]()

### Session Start

The `start()` method spawns the bash shell and initializes the environment:

1. **Spawn shell:** Creates `pexpect.spawn` with `/usr/bin/env bash`
2. **Environment setup:** Sets PS1, PS2, PS0 environment variables
3. **Source startup files:** Sources any files specified in `request.startup_source`
4. **Reset prompts:** Executes reset commands to ensure consistent prompt state

Configuration options:
- `encoding="utf-8"`: Decode output as UTF-8
- `codec_errors="backslashreplace"`: Handle encoding errors gracefully
- `echo=False`: Disable command echoing

**Sources:** [src/swerex/runtime/local.py:156-174]()

### Command Execution Modes

The `BashSession.run()` method supports three execution modes based on the action type:

```mermaid
graph TD
    Run["run(action)"]
    CheckType{"Action Type?"}
    Interrupt["interrupt(action)"]
    Interactive{"Interactive?"}
    RunInteractive["_run_interactive()"]
    RunNormal["_run_normal()"]
    CheckExitCode{"check == 'raise' &&<br/>exit_code != 0?"}
    RaiseError["Raise NonZeroExitCodeError"]
    ReturnObs["Return BashObservation"]
    
    Run --> CheckType
    CheckType -->|BashInterruptAction| Interrupt
    CheckType -->|BashAction| Interactive
    Interactive -->|is_interactive_command<br/>or is_interactive_quit| RunInteractive
    Interactive -->|Normal| RunNormal
    RunNormal --> CheckExitCode
    CheckExitCode -->|Yes| RaiseError
    CheckExitCode -->|No| ReturnObs
    RunInteractive --> ReturnObs
    Interrupt --> ReturnObs
```

**Sources:** [src/swerex/runtime/local.py:217-242]()

#### Normal Command Execution

The `_run_normal()` method handles standard bash commands in three phases:

**Phase 1: Validation**
- Calls `_check_bash_command()` to validate syntax using `bash -n`
- Raises `BashIncorrectSyntaxError` if invalid

**Phase 2: Execution**
- Splits multi-line commands using `_split_bash_command()` (powered by `bashlex`)
- Joins individual commands with `;` to avoid multiple PS1 prompts
- Falls back to unique string termination if bashlex fails
- Sends command via `shell.sendline()`
- Waits for PS1 or custom expect string

**Phase 3: Exit Code Retrieval**
- Sends `echo EXITCODESTART$?EXITCODEEND` to capture exit code
- Parses exit code from output using regex
- Skipped if `action.check == "ignore"`
- Errors suppressed if `action.check == "silent"`

**Sources:** [src/swerex/runtime/local.py:273-350]()

#### Interactive Command Execution

The `_run_interactive()` method handles commands that spawn interactive programs (e.g., `python`, `ipython`, `gdb`):

- **Key difference:** Doesn't seek to PS1, doesn't retrieve exit code
- **Expects custom strings:** Uses `action.expect` list (e.g., `[">>> "]` for Python)
- **Interactive quit:** For `is_interactive_quit=True`, resets echo mode and returns to normal shell

**Sources:** [src/swerex/runtime/local.py:244-271]()

#### Interrupt Handling

The `interrupt()` method handles `BashInterruptAction` to interrupt long-running or stuck commands:

1. **Send interrupt signal:** `shell.sendintr()` (Ctrl+C)
2. **Retry logic:** Attempts up to `action.n_retry` times
3. **Fallback:** If interrupts fail, sends Ctrl+Z to background process, then `kill -9 %1`

**Sources:** [src/swerex/runtime/local.py:185-215]()

---

## Helper Functions

### Command Validation: _check_bash_command()

Validates bash command syntax before execution using `bash -n`:

```python
def _check_bash_command(command: str) -> None
```

- **Process:** Runs `/usr/bin/env bash -n << 'SOUNIQUEEOF'` with command as heredoc
- **Raises:** `BashIncorrectSyntaxError` with stdout/stderr in `extra_info` dict
- **Purpose:** Catch syntax errors before sending to pexpect shell

**Sources:** [src/swerex/runtime/local.py:100-114]()

### Command Splitting: _split_bash_command()

Splits multi-line bash commands while respecting heredocs and escaped newlines:

```python
def _split_bash_command(inpt: str) -> list[str]
```

**Parsing strategy:**
1. Uses `bashlex.parse()` to generate AST
2. Recursively finds command ranges via `find_range()` helper
3. Extracts individual command strings from original input

**Edge cases handled:**
- Escaped newlines (`\\\n`) keep commands together
- Heredocs (`<<EOF...EOF`) treated as single command
- Empty strings or comment-only lines return empty list

**Sources:** [src/swerex/runtime/local.py:58-92](), [tests/test_runtime.py:7-65]()

### Control Character Stripping: _strip_control_chars()

Removes ANSI escape sequences and normalizes line endings:

```python
def _strip_control_chars(s: str) -> str
```

- **Regex pattern:** `\x1B[@-_][0-?]*[ -/]*[@-~]` matches ANSI codes
- **Line ending normalization:** Converts `\r\n` to `\n`

**Sources:** [src/swerex/runtime/local.py:95-97]()

---

## Command Execution Flow

### Complete Execution Flow Diagram

```mermaid
flowchart TD
    Start["Client: run_in_session(BashAction)"]
    
    CheckShell{"Shell initialized?"}
    RaiseNotInit["Raise SessionNotInitializedError"]
    
    CheckInterrupt{"BashInterruptAction?"}
    DoInterrupt["interrupt()"]
    
    CheckInteractiveMode{"is_interactive_command or<br/>is_interactive_quit?"}
    RunInteractive["_run_interactive()"]
    RunNormal["_run_normal()"]
    
    subgraph "_run_normal() Steps"
        ValidateSyntax["_check_bash_command()"]
        SyntaxValid{"Syntax valid?"}
        RaiseSyntaxError["Raise BashIncorrectSyntaxError"]
        
        SplitCommands["_split_bash_command()"]
        SplitSuccess{"Bashlex success?"}
        JoinWithSemi["Join commands with ';'"]
        AddUniqueString["Add UNIQUESTRING terminator"]
        
        SendCommand["shell.sendline(command)"]
        ExpectPS1["shell.expect(PS1 or UNIQUESTRING)"]
        Timeout1{"Timeout?"}
        RaiseTimeout1["Raise CommandTimeoutError"]
        StripControlChars["_strip_control_chars(shell.before)"]
        
        CheckMode{"action.check?"}
        SkipExitCode["Return with exit_code=None"]
        GetExitCode["Send 'echo EXITCODESTART$?EXITCODEEND'"]
        ParseExitCode["Parse exit code from output"]
        ParseSuccess{"Parse success?"}
        RaiseNoExitCode["Raise NoExitCodeError (if check='raise')"]
        
        CheckExitCode{"check='raise' and<br/>exit_code != 0?"}
        RaiseNonZero["Raise NonZeroExitCodeError"]
    end
    
    ReturnObs["Return BashObservation"]
    
    Start --> CheckShell
    CheckShell -->|No| RaiseNotInit
    CheckShell -->|Yes| CheckInterrupt
    
    CheckInterrupt -->|Yes| DoInterrupt
    CheckInterrupt -->|No| CheckInteractiveMode
    
    CheckInteractiveMode -->|Yes| RunInteractive
    CheckInteractiveMode -->|No| RunNormal
    
    RunNormal --> ValidateSyntax
    ValidateSyntax --> SyntaxValid
    SyntaxValid -->|No| RaiseSyntaxError
    SyntaxValid -->|Yes| SplitCommands
    
    SplitCommands --> SplitSuccess
    SplitSuccess -->|Yes| JoinWithSemi
    SplitSuccess -->|No| AddUniqueString
    
    JoinWithSemi --> SendCommand
    AddUniqueString --> SendCommand
    
    SendCommand --> ExpectPS1
    ExpectPS1 --> Timeout1
    Timeout1 -->|Yes| RaiseTimeout1
    Timeout1 -->|No| StripControlChars
    
    StripControlChars --> CheckMode
    CheckMode -->|"ignore"| SkipExitCode
    CheckMode -->|"raise" or "silent"| GetExitCode
    
    GetExitCode --> ParseExitCode
    ParseExitCode --> ParseSuccess
    ParseSuccess -->|No and check='raise'| RaiseNoExitCode
    ParseSuccess -->|No and check='silent'| ReturnObs
    ParseSuccess -->|Yes| CheckExitCode
    
    CheckExitCode -->|Yes| RaiseNonZero
    CheckExitCode -->|No| ReturnObs
    
    SkipExitCode --> ReturnObs
    DoInterrupt --> ReturnObs
    RunInteractive --> ReturnObs
```

**Sources:** [src/swerex/runtime/local.py:217-350]()

---

## Exception Handling

The LocalRuntime and BashSession raise several custom exceptions defined in the exceptions hierarchy (see [7](#7)):

| Exception | Raised When | Extra Information |
|-----------|-------------|-------------------|
| `SessionNotInitializedError` | Shell not spawned before command execution | None |
| `SessionExistsError` | Creating session with duplicate name | None |
| `SessionDoesNotExistError` | Operating on non-existent session | None |
| `BashIncorrectSyntaxError` | Bash syntax validation fails | `extra_info` dict with `bash_stdout`, `bash_stderr` |
| `CommandTimeoutError` | Command exceeds timeout | None |
| `NonZeroExitCodeError` | Exit code != 0 and `check="raise"` | None |
| `NoExitCodeError` | Cannot parse exit code from output | None |

**Sources:** [src/swerex/runtime/local.py:18-26](), [src/swerex/exceptions.py:1-53]()

---

## Usage Patterns

### Creating and Using a Session

```python
# Create runtime
runtime = LocalRuntime()

# Create bash session
request = CreateBashSessionRequest(session="default")
await runtime.create_session(request)

# Run commands
action = BashAction(command="echo 'hello'", session="default", check="raise")
observation = await runtime.run_in_session(action)
print(observation.output)  # "hello\n"
print(observation.exit_code)  # 0

# Close session
await runtime.close_session(CloseBashSessionRequest(session="default"))
```

**Sources:** [tests/test_execution.py:104-116]()

### Multiple Isolated Sessions

LocalRuntime supports multiple concurrent sessions with isolated environments:

```python
await runtime.create_session(CreateBashSessionRequest(session="shell1"))
await runtime.create_session(CreateBashSessionRequest(session="shell2"))

# Variables in shell1 don't affect shell2
await runtime.run_in_session(BashAction(command="x=42", session="shell1"))
await runtime.run_in_session(BashAction(command="y=24", session="shell2"))

r1 = await runtime.run_in_session(BashAction(command="echo $x", session="shell1"))
# r1.output == "42\n"

r2 = await runtime.run_in_session(BashAction(command="echo $x", session="shell2"))
# r2.output == "\n" (variable not set)
```

**Sources:** [tests/test_execution.py:196-218]()

### Interactive Programs

```python
# Start Python REPL
await runtime.run_in_session(BashAction(
    command="python",
    session="default",
    is_interactive_command=True,
    expect=[">>> "]
))

# Execute Python code
await runtime.run_in_session(BashAction(
    command="print('hello')",
    is_interactive_command=True,
    expect=[">>> "]
))

# Exit REPL
await runtime.run_in_session(BashAction(
    command="quit()\n",
    is_interactive_quit=True
))
```

**Sources:** [tests/test_execution.py:146-151]()

### Interrupt Stuck Commands

```python
try:
    await runtime.run_in_session(BashAction(command="sleep 100", timeout=0.1))
except CommandTimeoutError:
    pass

# Interrupt the session to recover
await runtime.run_in_session(BashInterruptAction())

# Session is now usable again
await runtime.run_in_session(BashAction(command="echo 'recovered'"))
```

**Sources:** [tests/test_execution.py:358-365]()

---

## Integration with Deployment System

LocalRuntime is instantiated by two deployment types:

1. **LocalDeployment** (see [4.3](#4.3)): Runs directly on host machine
2. **DockerDeployment** (see [4.2](#4.2)): Runs inside Docker/Podman container

For cloud deployments (Modal, Fargate, Daytona), LocalRuntime runs on the server side, with RemoteRuntime on the client side:

```mermaid
graph LR
    subgraph "Client Side"
        Agent["AI Agent"]
        RemoteRuntime["RemoteRuntime"]
    end
    
    subgraph "Server Side (Cloud)"
        FastAPI["FastAPI Server"]
        LocalRuntime["LocalRuntime"]
        BashSession["BashSession"]
    end
    
    Agent --> RemoteRuntime
    RemoteRuntime -.HTTP.-> FastAPI
    FastAPI --> LocalRuntime
    LocalRuntime --> BashSession
```

**Sources:** [src/swerex/runtime/local.py:364-369]()

---

# Page: Remote Runtime

# Remote Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/remote.py](src/swerex/runtime/remote.py)

</details>



The Remote Runtime (`RemoteRuntime`) is a client-side implementation of the `AbstractRuntime` interface that communicates with a remote FastAPI server over HTTP. It enables distributed execution by translating runtime method calls into HTTP requests, allowing AI agents to interact with sandboxed environments running on remote infrastructure (Modal, Fargate, Daytona, or external servers).

For information about the server component that RemoteRuntime connects to, see [Server Component](#5). For the local execution alternative, see [Local Runtime](#3.1). For the abstract interface definition, see [Abstract Runtime Interface](#3.3).

## Architecture and Purpose

`RemoteRuntime` acts as an HTTP client that proxies all `AbstractRuntime` operations to a remote server. This design enables the distributed execution pattern described in the system architecture, where multiple agents can run in parallel on cloud infrastructure.

```mermaid
graph TB
    subgraph "Client Side"
        Agent["AI Agent"]
        RR["RemoteRuntime"]
        Config["RemoteRuntimeConfig"]
        aiohttp["aiohttp.ClientSession"]
    end
    
    subgraph "Network"
        HTTP["HTTP/JSON API"]
        Auth["X-API-Key Header"]
        ReqID["X-Request-ID Header"]
    end
    
    subgraph "Server Side"
        FastAPI["FastAPI Server"]
        LR["LocalRuntime"]
        BS["BashSession"]
    end
    
    Agent --> RR
    Config --> RR
    RR --> aiohttp
    aiohttp --> HTTP
    HTTP --> Auth
    HTTP --> ReqID
    Auth --> FastAPI
    ReqID --> FastAPI
    FastAPI --> LR
    LR --> BS
    
    RR -.exception transfer.-> FastAPI
```

**Key Design Characteristics:**
- **Stateless Client**: `RemoteRuntime` maintains no session state; all state lives on the server
- **Transparent Proxying**: Agents use identical code whether runtime is local or remote
- **Exception Fidelity**: Exceptions from the server are reconstructed locally with full type information
- **Fault Tolerance**: Automatic retries with exponential backoff for transient failures

Sources: [src/swerex/runtime/remote.py:44-65]()

## Configuration

`RemoteRuntime` is configured via `RemoteRuntimeConfig`, which specifies the server connection parameters:

| Field | Type | Description |
|-------|------|-------------|
| `host` | `str` | Server hostname or IP (automatically prefixed with `http://` if missing) |
| `port` | `int \| None` | Server port (appended to host if provided) |
| `auth_token` | `str \| None` | Authentication token sent as `X-API-Key` header |
| `timeout` | `float` | Default timeout for HTTP requests (default: 30 seconds) |

**Instantiation Pattern:**

```python
# Direct instantiation
runtime = RemoteRuntime(host="localhost", port=8000, auth_token="secret")

# From configuration object
config = RemoteRuntimeConfig(host="https://server.com", auth_token="secret")
runtime = RemoteRuntime.from_config(config)
```

The `_api_url` property constructs the full server URL by combining `host` and `port` [src/swerex/runtime/remote.py:78-82](). If the host doesn't start with `http`, the constructor adds the prefix automatically [src/swerex/runtime/remote.py:58-60]().

Sources: [src/swerex/runtime/remote.py:45-64](), [src/swerex/runtime/remote.py:78-82]()

## HTTP Communication

### Request Flow

Every `AbstractRuntime` method call translates to an HTTP POST request to a corresponding server endpoint. The `_request()` helper method centralizes request handling:

```mermaid
sequenceDiagram
    participant Client as RemoteRuntime
    participant Helper as _request()
    participant Session as aiohttp.ClientSession
    participant Server as FastAPI Server
    
    Client->>Helper: create_session(request)
    Helper->>Helper: Generate UUID request_id
    Helper->>Helper: Build headers (X-API-Key, X-Request-ID)
    Helper->>Session: POST /create_session
    Session->>Server: JSON payload + headers
    Server-->>Session: JSON response (200 or 511)
    Session-->>Helper: Response data
    Helper->>Helper: _handle_response_errors()
    alt Success (200)
        Helper->>Helper: Parse JSON to output_class
        Helper-->>Client: CreateSessionResponse
    else Exception (511)
        Helper->>Helper: Parse _ExceptionTransfer
        Helper->>Helper: _handle_transfer_exception()
        Helper-->>Client: Raise reconstructed exception
    end
```

**Request Method**: `_request(endpoint, payload, output_class, num_retries=0)`
- Constructs URL as `{_api_url}/{endpoint}`
- Generates unique `X-Request-ID` for idempotency [src/swerex/runtime/remote.py:168-170]()
- Serializes `payload` using Pydantic's `model_dump()` [src/swerex/runtime/remote.py:182]()
- Deserializes response into `output_class` [src/swerex/runtime/remote.py:186]()

Sources: [src/swerex/runtime/remote.py:165-197]()

### Authentication

Authentication uses an API key model transmitted via the `X-API-Key` header:

```mermaid
graph LR
    Config["RemoteRuntimeConfig<br/>auth_token='secret123'"]
    Headers["_headers property"]
    Request["HTTP Request"]
    Middleware["Server Auth Middleware"]
    
    Config --> Headers
    Headers --> Request
    Request --> Middleware
    
    Headers -.returns.-> XAPIKey["{'X-API-Key': 'secret123'}"]
```

The `_headers` property provides authentication headers for all requests [src/swerex/runtime/remote.py:72-76](). If `auth_token` is `None`, an empty dict is returned, allowing unauthenticated connections.

Sources: [src/swerex/runtime/remote.py:72-76]()

### Idempotency

Each request includes a unique `X-Request-ID` header (UUID v4) [src/swerex/runtime/remote.py:168-170](). The server can use this for deduplication and caching, enabling safe retries without side effects. The same request ID is used across all retry attempts [src/swerex/runtime/remote.py:177]().

For details on server-side idempotency handling, see [Authentication and Middleware](#5.2).

Sources: [src/swerex/runtime/remote.py:168-170](), [src/swerex/runtime/remote.py:177-197]()

## Exception Transfer Mechanism

One of `RemoteRuntime`'s most sophisticated features is exception fidelity: exceptions raised on the server are reconstructed on the client with their original type and traceback.

### Transfer Protocol

```mermaid
graph TB
    subgraph "Server Side"
        ServerExc["Exception raised<br/>e.g., SessionDoesNotExist"]
        Transfer["_ExceptionTransfer object"]
        HTTP511["HTTP 511 response<br/>{'swerexception': {...}}"]
    end
    
    subgraph "Client Side"
        Response["aiohttp.ClientResponse"]
        Handler["_handle_response_errors()"]
        Reconstruct["_handle_transfer_exception()"]
        LocalExc["Reconstructed exception<br/>SessionDoesNotExist"]
    end
    
    ServerExc --> Transfer
    Transfer --> HTTP511
    HTTP511 --> Response
    Response --> Handler
    Handler --> Reconstruct
    Reconstruct --> LocalExc
```

**Exception Transfer Object**: `_ExceptionTransfer` contains:
- `message`: Exception message
- `class_path`: Full module path (e.g., `"swerex.exceptions.SessionDoesNotExist"`)
- `traceback`: Server-side traceback string
- `extra_info`: Additional exception attributes

### Reconstruction Algorithm

The `_handle_transfer_exception()` method reconstructs exceptions using the following logic [src/swerex/runtime/remote.py:84-115]():

1. **Parse class path**: Split `class_path` into module and class name
2. **Handle builtins**: If module is `"builtins"`, use `__builtins__` dict [src/swerex/runtime/remote.py:90-91]()
3. **Import module**: Dynamically import the exception's module [src/swerex/runtime/remote.py:93-100]()
4. **Instantiate exception**: Get exception class and instantiate with message [src/swerex/runtime/remote.py:102-113]()
5. **Attach metadata**: Copy `extra_info` to exception [src/swerex/runtime/remote.py:114]()
6. **Fallback**: If reconstruction fails, raise generic `SwerexException` [src/swerex/runtime/remote.py:99-100](), [src/swerex/runtime/remote.py:113]()

**Example Exception Flow:**

```
Server: raise SessionDoesNotExist("Session 'main' not found")
        ↓
_ExceptionTransfer(
    message="Session 'main' not found",
    class_path="swerex.exceptions.SessionDoesNotExist",
    traceback="...",
    extra_info={}
)
        ↓ HTTP 511
Client: import swerex.exceptions
        SessionDoesNotExist("Session 'main' not found")
```

The server-side traceback is logged at CRITICAL level [src/swerex/runtime/remote.py:86-87]() but not attached to the exception, as Python's traceback chaining doesn't support remote traces.

Sources: [src/swerex/runtime/remote.py:84-115](), [src/swerex/runtime/remote.py:117-126]()

## Method Implementations

`RemoteRuntime` implements all `AbstractRuntime` methods by delegating to `_request()`:

### Core Methods

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `create_session()` | `/create_session` | Initialize bash session |
| `run_in_session()` | `/run_in_session` | Execute command in session |
| `close_session()` | `/close_session` | Terminate session |
| `execute()` | `/execute` | One-off command execution |
| `close()` | `/close` | Shutdown runtime |

Each method follows the same pattern [src/swerex/runtime/remote.py:199-265]():
```python
async def method_name(self, request: RequestModel) -> ResponseModel:
    return await self._request("endpoint", request, ResponseModel)
```

### Health Check: `is_alive()`

The `is_alive()` method has special error handling because it's used for health checks [src/swerex/runtime/remote.py:128-160]():

```mermaid
graph TD
    Start["is_alive(timeout)"]
    GET["GET /is_alive"]
    Status{Response<br/>Status}
    
    Start --> GET
    GET --> Status
    
    Status -->|200| Success["IsAliveResponse(is_alive=True)"]
    Status -->|511| ExcTransfer["Parse _ExceptionTransfer<br/>Raise exception"]
    Status -->|4xx/5xx| Error["IsAliveResponse(is_alive=False,<br/>message='Status code...')"]
    GET -->|ClientError| ConnFail["IsAliveResponse(is_alive=False,<br/>message='Failed to connect...')"]
```

Unlike other methods, `is_alive()` uses GET instead of POST and returns `IsAliveResponse(is_alive=False)` for non-fatal errors rather than raising exceptions [src/swerex/runtime/remote.py:151-152]().

The `wait_until_alive()` method polls `is_alive()` until success or timeout [src/swerex/runtime/remote.py:162-163]().

Sources: [src/swerex/runtime/remote.py:128-163]()

## File Operations

### Standard File I/O

`read_file()` and `write_file()` are simple delegations to the server [src/swerex/runtime/remote.py:215-221]():
- `read_file()` → `POST /read_file` → `ReadFileResponse`
- `write_file()` → `POST /write_file` → `WriteFileResponse`

### File Upload: `upload()`

The `upload()` method has complex logic for handling both files and directories [src/swerex/runtime/remote.py:224-261]():

```mermaid
graph TD
    Start["upload(UploadRequest)"]
    CheckType{Source<br/>Type}
    
    Start --> CheckType
    
    CheckType -->|Directory| TempDir["Create temp directory"]
    TempDir --> Zip["shutil.make_archive()<br/>ZIP entire directory"]
    Zip --> FormData1["FormData:<br/>- file: ZIP bytes<br/>- target_path: str<br/>- unzip: 'true'"]
    FormData1 --> POST1["POST /upload"]
    
    CheckType -->|File| FormData2["FormData:<br/>- file: file bytes<br/>- target_path: str<br/>- unzip: 'false'"]
    FormData2 --> POST2["POST /upload"]
    
    CheckType -->|Neither| Raise["ValueError"]
    
    POST1 --> Response
    POST2 --> Response
    Response["UploadResponse"]
```

**Directory Upload Process**:
1. Create temporary directory with `ignore_cleanup_errors=True` (workaround for Windows issues) [src/swerex/runtime/remote.py:231]()
2. ZIP the source directory using `shutil.make_archive()` [src/swerex/runtime/remote.py:233]()
3. Upload ZIP with `unzip='true'` flag [src/swerex/runtime/remote.py:240]()
4. Server extracts ZIP at `target_path`

**File Upload Process**:
1. Open file in binary mode [src/swerex/runtime/remote.py:250]()
2. Create `FormData` with file bytes [src/swerex/runtime/remote.py:251-254]()
3. Upload with `unzip='false'` flag [src/swerex/runtime/remote.py:254]()

The method uses `aiohttp.FormData` for multipart/form-data encoding rather than JSON, as binary file uploads require multipart encoding [src/swerex/runtime/remote.py:237-254]().

Sources: [src/swerex/runtime/remote.py:224-261]()

## Error Handling and Retries

### Retry Logic

The `_request()` method implements exponential backoff with jitter for transient failures [src/swerex/runtime/remote.py:172-197]():

**Retry Parameters**:
- `num_retries`: Maximum retry attempts (default: 0, set via method parameter)
- Initial delay: 0.1 seconds
- Backoff multiplier: 2x
- Random jitter: 0-0.5 seconds
- Maximum delay: 5 seconds

**Retry Algorithm**:
```python
retry_delay = 0.1
while retry_count <= num_retries:
    try:
        # Make request
    except Exception:
        retry_count += 1
        if retry_count <= num_retries:
            await asyncio.sleep(retry_delay)
            retry_delay = min(retry_delay * 2 + random.uniform(0, 0.5), 5.0)
```

All exceptions trigger retries, including HTTP errors, network failures, and timeouts [src/swerex/runtime/remote.py:187-197](). After exhausting retries, the last exception is re-raised.

### Response Error Handling

The `_handle_response_errors()` method processes HTTP error responses [src/swerex/runtime/remote.py:117-126]():

| Status Code | Handling |
|-------------|----------|
| 511 | Parse `swerexception` field, reconstruct and raise exception |
| 400-499 | Log error, raise `aiohttp` HTTP exception |
| 500-599 | Log error, raise `aiohttp` HTTP exception |
| 200-299 | Success, no error handling |

The status code 511 is a custom convention for SWE-ReX exception transfer [src/swerex/runtime/remote.py:119-122](). This choice avoids conflicts with standard HTTP semantics (e.g., 400 for client errors, 500 for server errors).

Sources: [src/swerex/runtime/remote.py:117-126](), [src/swerex/runtime/remote.py:172-197]()

## Connection Management

### TCP Connection Handling

All `aiohttp.ClientSession` instances use `force_close=True` to ensure connections are fully closed after each request [src/swerex/runtime/remote.py:135](), [src/swerex/runtime/remote.py:179](), [src/swerex/runtime/remote.py:228](). This prevents connection pool leaks in long-running agents but increases overhead for repeated requests.

**Session Lifecycle**:
```python
async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(force_close=True)) as session:
    async with session.post(url, ...) as response:
        # Process response
# Connection automatically closed
```

Each request creates a new session and connector, which is appropriate for the RemoteRuntime use case where requests are infrequent and long-lived sessions aren't needed.

### Timeout Configuration

Timeouts are configured via `RemoteRuntimeConfig.timeout` (default: 30 seconds) [src/swerex/runtime/remote.py:66-69](). The `is_alive()` method accepts an optional `timeout` parameter to override the default [src/swerex/runtime/remote.py:136-140]().

Timeout applies to the total request duration, including connection establishment, data transfer, and response reading.

Sources: [src/swerex/runtime/remote.py:66-69](), [src/swerex/runtime/remote.py:135-140](), [src/swerex/runtime/remote.py:179](), [src/swerex/runtime/remote.py:228]()

## Integration with Deployments

`RemoteRuntime` is used by all cloud deployment types:

```mermaid
graph TB
    subgraph "Deployment Types Using RemoteRuntime"
        Modal["ModalDeployment"]
        Fargate["FargateDeployment"]
        Daytona["DaytonaDeployment"]
        Remote["RemoteDeployment"]
    end
    
    subgraph "Runtime Configuration"
        Config["RemoteRuntimeConfig"]
        Host["host: str"]
        Port["port: int | None"]
        Token["auth_token: str | None"]
    end
    
    subgraph "Runtime Instance"
        RR["RemoteRuntime"]
        Methods["- is_alive()<br/>- create_session()<br/>- run_in_session()<br/>- execute()<br/>- upload()<br/>- close()"]
    end
    
    Modal --> Config
    Fargate --> Config
    Daytona --> Config
    Remote --> Config
    
    Config --> Host
    Config --> Port
    Config --> Token
    
    Config --> RR
    RR --> Methods
```

Each deployment type provisions infrastructure, starts the FastAPI server, and creates a `RemoteRuntime` configured with the server's host/port. For implementation details, see:
- [Modal Deployment](#4.4)
- [Fargate Deployment](#4.5)
- [Daytona Deployment](#4.6)
- [Remote Deployment](#4.7)

Sources: [src/swerex/runtime/remote.py:44-65]()

---

# Page: Abstract Runtime Interface

# Abstract Runtime Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)

</details>



## Purpose and Scope

This document provides detailed documentation of the `AbstractRuntime` interface defined in [src/swerex/runtime/abstract.py](), which serves as the contract that all runtime implementations must fulfill. The interface defines nine core methods for session management, command execution, and file operations, along with a comprehensive Pydantic-based type system for requests and responses.

For implementation details of specific runtimes, see:
- Local Runtime implementation: [Local Runtime](#3.1)
- Remote Runtime HTTP client: [Remote Runtime](#3.2)
- Test implementation: [Dummy Runtime](#3.4)

For broader architectural context, see [Runtime Abstraction](#2.1).

---

## AbstractRuntime Interface Overview

The `AbstractRuntime` class is an abstract base class that defines the interface contract for all runtime implementations. It provides a consistent API regardless of whether execution occurs locally via pexpect or remotely via HTTP.

**Interface Definition**

```mermaid
classDiagram
    class AbstractRuntime {
        <<abstract>>
        +logger: Logger
        +is_alive(timeout) IsAliveResponse*
        +create_session(request) CreateSessionResponse*
        +run_in_session(action) Observation*
        +close_session(request) CloseSessionResponse*
        +execute(command) CommandResponse*
        +read_file(request) ReadFileResponse*
        +write_file(request) WriteFileResponse*
        +upload(request) UploadResponse*
        +close() CloseResponse*
    }
    
    class LocalRuntime {
        +is_alive(timeout) IsAliveResponse
        +create_session(request) CreateSessionResponse
        +run_in_session(action) Observation
        +close_session(request) CloseSessionResponse
        +execute(command) CommandResponse
        +read_file(request) ReadFileResponse
        +write_file(request) WriteFileResponse
        +upload(request) UploadResponse
        +close() CloseResponse
    }
    
    class RemoteRuntime {
        +is_alive(timeout) IsAliveResponse
        +create_session(request) CreateSessionResponse
        +run_in_session(action) Observation
        +close_session(request) CloseSessionResponse
        +execute(command) CommandResponse
        +read_file(request) ReadFileResponse
        +write_file(request) WriteFileResponse
        +upload(request) UploadResponse
        +close() CloseResponse
    }
    
    class DummyRuntime {
        +is_alive(timeout) IsAliveResponse
        +create_session(request) CreateSessionResponse
        +run_in_session(action) Observation
        +close_session(request) CloseSessionResponse
        +execute(command) CommandResponse
        +read_file(request) ReadFileResponse
        +write_file(request) WriteFileResponse
        +upload(request) UploadResponse
        +close() CloseResponse
    }
    
    AbstractRuntime <|-- LocalRuntime
    AbstractRuntime <|-- RemoteRuntime
    AbstractRuntime <|-- DummyRuntime
```

Sources: [src/swerex/runtime/abstract.py:234-288]()

---

## Core Methods

### Method Overview Table

| Method | Purpose | Request Type | Response Type |
|--------|---------|--------------|---------------|
| `is_alive()` | Health check | None (timeout param) | `IsAliveResponse` |
| `create_session()` | Initialize new session | `CreateSessionRequest` | `CreateSessionResponse` |
| `run_in_session()` | Execute command in session | `Action` | `Observation` |
| `close_session()` | Terminate session | `CloseSessionRequest` | `CloseSessionResponse` |
| `execute()` | Run subprocess command | `Command` | `CommandResponse` |
| `read_file()` | Read file content | `ReadFileRequest` | `ReadFileResponse` |
| `write_file()` | Write file content | `WriteFileRequest` | `WriteFileResponse` |
| `upload()` | Transfer file | `UploadRequest` | `UploadResponse` |
| `close()` | Cleanup runtime | None | `CloseResponse` |

### is_alive

```python
async def is_alive(self, *, timeout: float | None = None) -> IsAliveResponse
```

Performs a health check to verify the runtime is operational. Returns an `IsAliveResponse` with a boolean `is_alive` field and optional error message.

**Key Features:**
- The response object supports `bool()` conversion via `__bool__()` method [src/swerex/runtime/abstract.py:19-20]()
- Includes `message` field for error details when runtime is not alive [src/swerex/runtime/abstract.py:16-17]()

Sources: [src/swerex/runtime/abstract.py:244-246](), [src/swerex/runtime/abstract.py:8-21]()

### create_session

```python
async def create_session(self, request: CreateSessionRequest) -> CreateSessionResponse
```

Creates a new interactive session (e.g., bash shell). Sessions are identified by name and can run concurrently within a single runtime instance.

**Request Parameters (`CreateBashSessionRequest`):**
- `session`: Session identifier, defaults to `"default"` [src/swerex/runtime/abstract.py:29]()
- `startup_source`: List of files to source before running commands [src/swerex/runtime/abstract.py:24-28]()
- `startup_timeout`: Timeout for startup commands, defaults to 1.0 seconds [src/swerex/runtime/abstract.py:31-32]()
- `session_type`: Discriminator field, currently only `"bash"` supported [src/swerex/runtime/abstract.py:30]()

**Response Fields (`CreateBashSessionResponse`):**
- `output`: Output from session initialization [src/swerex/runtime/abstract.py:40-41]()

Sources: [src/swerex/runtime/abstract.py:249-251](), [src/swerex/runtime/abstract.py:23-47]()

### run_in_session

```python
async def run_in_session(self, action: Action) -> Observation
```

Executes a command within an existing session. This is the primary method for interactive command execution with full control over timeout, exit code checking, and expect patterns.

**Action Types:**

Two action types are supported via discriminated union:

1. **`BashAction`** - Standard command execution [src/swerex/runtime/abstract.py:51-88]()
2. **`BashInterruptAction`** - Send interrupt signal (Ctrl+C) [src/swerex/runtime/abstract.py:90-103]()

**BashAction Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | `str` | Required | Command to execute |
| `session` | `str` | `"default"` | Target session name |
| `timeout` | `float \| None` | `None` | Command timeout (None = no timeout) |
| `is_interactive_command` | `bool` | `False` | For non-exiting interactive programs (gdb, ipython) |
| `is_interactive_quit` | `bool` | `False` | Disable exit code checking for quit commands |
| `check` | `"silent" \| "raise" \| "ignore"` | `"raise"` | Exit code validation mode |
| `error_msg` | `str` | `""` | Custom error message for non-zero exit codes |
| `expect` | `list[str]` | `[]` | Additional expect patterns beyond PS1 |

**Exit Code Check Modes:**

- `"raise"`: Raises `NonZeroExitCodeError` on non-zero exit or extraction failure [src/swerex/runtime/abstract.py:74]()
- `"silent"`: Extracts exit code but doesn't raise errors; sets to None on failure [src/swerex/runtime/abstract.py:73]()
- `"ignore"`: Skips exit code extraction entirely; always None [src/swerex/runtime/abstract.py:75-76]()

**Observation Response (`BashObservation`):**

| Field | Type | Description |
|-------|------|-------------|
| `output` | `str` | Command output |
| `exit_code` | `int \| None` | Exit code (None if not extracted) |
| `failure_reason` | `str` | Explanation if command failed |
| `expect_string` | `str` | Which expect pattern was matched |

Sources: [src/swerex/runtime/abstract.py:254-258](), [src/swerex/runtime/abstract.py:51-123]()

### close_session

```python
async def close_session(self, request: CloseSessionRequest) -> CloseSessionResponse
```

Terminates an interactive session. The session name is specified in the request.

**Request Parameters (`CloseBashSessionRequest`):**
- `session`: Session identifier to close [src/swerex/runtime/abstract.py:127]()
- `session_type`: Discriminator field [src/swerex/runtime/abstract.py:128]()

Sources: [src/swerex/runtime/abstract.py:261-263](), [src/swerex/runtime/abstract.py:126-140]()

### execute

```python
async def execute(self, command: Command) -> CommandResponse
```

Executes a command as a subprocess (similar to `subprocess.run()`). Unlike `run_in_session()`, this creates a new process each time rather than using a persistent session.

**Command Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | `str \| list[str]` | Required | Command to run (list recommended) |
| `timeout` | `float \| None` | `None` | Execution timeout |
| `shell` | `bool` | `False` | Use shell for execution (like subprocess.run) |
| `check` | `bool` | `False` | Raise error on non-zero exit |
| `error_msg` | `str` | `""` | Custom error message |
| `env` | `dict[str, str] \| None` | `None` | Environment variables |
| `cwd` | `str \| None` | `None` | Working directory |
| `merge_output_streams` | `bool` | `False` | Combine stdout and stderr |

**Response Fields (`CommandResponse`):**
- `stdout`: Standard output [src/swerex/runtime/abstract.py:180]()
- `stderr`: Standard error [src/swerex/runtime/abstract.py:181]()
- `exit_code`: Process exit code [src/swerex/runtime/abstract.py:182]()

Sources: [src/swerex/runtime/abstract.py:266-268](), [src/swerex/runtime/abstract.py:143-183]()

### read_file

```python
async def read_file(self, request: ReadFileRequest) -> ReadFileResponse
```

Reads a file from the runtime's filesystem and returns its content as a string.

**Request Parameters:**
- `path`: File path to read [src/swerex/runtime/abstract.py:186-187]()
- `encoding`: Text encoding (None = default) [src/swerex/runtime/abstract.py:189-191]()
- `errors`: Error handling strategy (None = default) [src/swerex/runtime/abstract.py:193-195]()

**Response:**
- `content`: File content as string [src/swerex/runtime/abstract.py:199]()

Sources: [src/swerex/runtime/abstract.py:271-273](), [src/swerex/runtime/abstract.py:185-200]()

### write_file

```python
async def write_file(self, request: WriteFileRequest) -> WriteFileResponse
```

Writes a string to a file in the runtime's filesystem.

**Request Parameters:**
- `content`: String content to write [src/swerex/runtime/abstract.py:203]()
- `path`: Target file path [src/swerex/runtime/abstract.py:204]()

Sources: [src/swerex/runtime/abstract.py:276-278](), [src/swerex/runtime/abstract.py:202-208]()

### upload

```python
async def upload(self, request: UploadRequest) -> UploadResponse
```

Transfers a file from the local machine (where the runtime client is running) to the runtime's filesystem. This is particularly useful for remote runtimes where local and remote filesystems differ.

**Request Parameters:**
- `source_path`: Path on local machine [src/swerex/runtime/abstract.py:212]()
- `target_path`: Destination path in runtime [src/swerex/runtime/abstract.py:213]()

Sources: [src/swerex/runtime/abstract.py:281-283](), [src/swerex/runtime/abstract.py:211-217]()

### close

```python
async def close(self) -> CloseResponse
```

Performs cleanup and shuts down the runtime. Implementations should close all sessions and release resources.

Sources: [src/swerex/runtime/abstract.py:286-288]()

---

## Request and Response Type System

The abstract runtime uses Pydantic models extensively for type safety and validation. All models support JSON serialization for remote communication.

### Type Hierarchy

```mermaid
graph TB
    subgraph "Session Management"
        CreateSessionRequest["CreateSessionRequest"]
        CreateBashSessionRequest["CreateBashSessionRequest<br/>session_type='bash'"]
        CreateSessionResponse["CreateSessionResponse"]
        CreateBashSessionResponse["CreateBashSessionResponse<br/>session_type='bash'"]
        
        CreateSessionRequest --> CreateBashSessionRequest
        CreateSessionResponse --> CreateBashSessionResponse
    end
    
    subgraph "Command Execution"
        Action["Action"]
        BashAction["BashAction<br/>action_type='bash'"]
        BashInterruptAction["BashInterruptAction<br/>action_type='bash_interrupt'"]
        Observation["Observation"]
        BashObservation["BashObservation<br/>session_type='bash'"]
        
        Action --> BashAction
        Action --> BashInterruptAction
        Observation --> BashObservation
    end
    
    subgraph "Session Termination"
        CloseSessionRequest["CloseSessionRequest"]
        CloseBashSessionRequest["CloseBashSessionRequest<br/>session_type='bash'"]
        CloseSessionResponse["CloseSessionResponse"]
        CloseBashSessionResponse["CloseBashSessionResponse<br/>session_type='bash'"]
        
        CloseSessionRequest --> CloseBashSessionRequest
        CloseSessionResponse --> CloseBashSessionResponse
    end
    
    subgraph "Subprocess Execution"
        Command["Command<br/>subprocess-style execution"]
        CommandResponse["CommandResponse<br/>stdout, stderr, exit_code"]
        
        Command --> CommandResponse
    end
    
    subgraph "File Operations"
        ReadFileRequest["ReadFileRequest<br/>path, encoding, errors"]
        ReadFileResponse["ReadFileResponse<br/>content"]
        WriteFileRequest["WriteFileRequest<br/>content, path"]
        WriteFileResponse["WriteFileResponse"]
        UploadRequest["UploadRequest<br/>source_path, target_path"]
        UploadResponse["UploadResponse"]
        
        ReadFileRequest --> ReadFileResponse
        WriteFileRequest --> WriteFileResponse
        UploadRequest --> UploadResponse
    end
    
    subgraph "Health Check"
        IsAliveResponse["IsAliveResponse<br/>is_alive, message"]
    end
```

Sources: [src/swerex/runtime/abstract.py:8-222]()

---

## Discriminated Union Pattern

SWE-ReX uses Pydantic's discriminated union feature to support polymorphic request/response types. This allows for type-safe extensibility while maintaining a single interface.

### How Discriminated Unions Work

Each union type uses a discriminator field to determine the concrete type at runtime:

**Union Type Definitions:**

```python
# Session creation - discriminated by 'session_type'
CreateSessionRequest = Annotated[CreateBashSessionRequest, Field(discriminator="session_type")]

# Actions - discriminated by 'action_type'  
Action = Annotated[BashAction | BashInterruptAction, Field(discriminator="action_type")]

# Observations - discriminated by 'session_type'
Observation = Annotated[BashObservation, Field(discriminator="session_type")]

# Session closure - discriminated by 'session_type'
CloseSessionRequest = Annotated[CloseBashSessionRequest, Field(discriminator="session_type")]
CloseSessionResponse = Annotated[CloseBashSessionResponse, Field(discriminator="session_type")]
CreateSessionResponse = Annotated[CreateBashSessionResponse, Field(discriminator="session_type")]
```

### Discriminator Field Reference

| Union Type | Discriminator Field | Current Values | Purpose |
|------------|---------------------|----------------|---------|
| `CreateSessionRequest` | `session_type` | `"bash"` | Support multiple shell types in future |
| `CreateSessionResponse` | `session_type` | `"bash"` | Match request session type |
| `Action` | `action_type` | `"bash"`, `"bash_interrupt"` | Different command execution modes |
| `Observation` | `session_type` | `"bash"` | Match session type of action |
| `CloseSessionRequest` | `session_type` | `"bash"` | Identify session type to close |
| `CloseSessionResponse` | `session_type` | `"bash"` | Confirm session type closed |

### Extensibility Design

The discriminated union pattern enables future extensions without breaking existing code. For example, adding a Python REPL session would involve:

1. Creating `CreatePythonSessionRequest` with `session_type="python"`
2. Creating `PythonAction` with `action_type="python"`
3. Creating `PythonObservation` with `session_type="python"`
4. Updating union type annotations to include new types

Existing code using bash sessions would continue to work without modification.

Sources: [src/swerex/runtime/abstract.py:35-36](), [src/swerex/runtime/abstract.py:105-106](), [src/swerex/runtime/abstract.py:122-123](), [src/swerex/runtime/abstract.py:131-132]()

---

## Exception Transfer Mechanism

The `_ExceptionTransfer` model enables remote runtimes to propagate exceptions across HTTP boundaries while preserving exception type and context.

### _ExceptionTransfer Model

```mermaid
classDiagram
    class _ExceptionTransfer {
        +message: str
        +class_path: str
        +traceback: str
        +extra_info: dict[str, Any]
    }
    
    class SwerexException {
        +message: str
        +extra_info: dict
    }
    
    class RemoteRuntime {
        +_raise_for_status(response)
    }
    
    _ExceptionTransfer ..> SwerexException: "reconstructs"
    RemoteRuntime ..> _ExceptionTransfer: "deserializes"
```

**Model Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `message` | `str` | Exception message |
| `class_path` | `str` | Fully qualified exception class name (e.g., `"swerex.exceptions.SessionDoesNotExist"`) |
| `traceback` | `str` | Full traceback from remote runtime |
| `extra_info` | `dict[str, Any]` | Additional context (e.g., exit_code for `NonZeroExitCode`) |

### Exception Transfer Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent Code"
    participant RR as "RemoteRuntime"
    participant Server as "FastAPI Server"
    participant LR as "LocalRuntime"
    
    Agent->>RR: "run_in_session(action)"
    RR->>Server: "POST /run_in_session"
    Server->>LR: "run_in_session(action)"
    LR-->>Server: "raises NonZeroExitCode"
    Server->>Server: "Catch exception"
    Server->>Server: "Create _ExceptionTransfer"
    Server-->>RR: "HTTP 422 with _ExceptionTransfer JSON"
    RR->>RR: "_raise_for_status()"
    RR->>RR: "Deserialize _ExceptionTransfer"
    RR->>RR: "Reconstruct exception by class_path"
    RR-->>Agent: "Raise original exception type"
```

**Key Implementation Details:**

1. **Server-side serialization**: When LocalRuntime raises an exception, the FastAPI server catches it and serializes it to `_ExceptionTransfer` [See Server Component](#5)
2. **Client-side reconstruction**: RemoteRuntime deserializes the `_ExceptionTransfer` and uses the `class_path` to dynamically import and instantiate the original exception class [See Remote Runtime](#3.2)
3. **Extra info preservation**: Custom exception fields (like `exit_code` in `NonZeroExitCode`) are preserved via the `extra_info` dictionary

This mechanism ensures that agent code receives the same exception types regardless of whether the runtime is local or remote.

Sources: [src/swerex/runtime/abstract.py:224-232]()

---

## Complete Request/Response Method Mapping

```mermaid
graph LR
    subgraph "AbstractRuntime Methods"
        direction TB
        is_alive["is_alive()"]
        create_session["create_session()"]
        run_in_session["run_in_session()"]
        close_session["close_session()"]
        execute["execute()"]
        read_file["read_file()"]
        write_file["write_file()"]
        upload["upload()"]
        close_method["close()"]
    end
    
    subgraph "Request Types"
        direction TB
        no_req1["timeout param"]
        CreateSessionRequest
        Action
        CloseSessionRequest
        Command
        ReadFileRequest
        WriteFileRequest
        UploadRequest
        no_req2["none"]
    end
    
    subgraph "Response Types"
        direction TB
        IsAliveResponse
        CreateSessionResponse
        Observation
        CloseSessionResponse
        CommandResponse
        ReadFileResponse
        WriteFileResponse
        UploadResponse
        CloseResponse
    end
    
    is_alive --> no_req1
    no_req1 --> IsAliveResponse
    
    create_session --> CreateSessionRequest
    CreateSessionRequest --> CreateSessionResponse
    
    run_in_session --> Action
    Action --> Observation
    
    close_session --> CloseSessionRequest
    CloseSessionRequest --> CloseSessionResponse
    
    execute --> Command
    Command --> CommandResponse
    
    read_file --> ReadFileRequest
    ReadFileRequest --> ReadFileResponse
    
    write_file --> WriteFileRequest
    WriteFileRequest --> WriteFileResponse
    
    upload --> UploadRequest
    UploadRequest --> UploadResponse
    
    close_method --> no_req2
    no_req2 --> CloseResponse
```

Sources: [src/swerex/runtime/abstract.py:234-288]()

---

# Page: Dummy Runtime

# Dummy Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/dummy.py](src/swerex/deployment/dummy.py)
- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)
- [src/swerex/runtime/dummy.py](src/swerex/runtime/dummy.py)

</details>



## Overview

The `DummyRuntime` class is a test implementation of `AbstractRuntime` that returns blank or predefined outputs without executing actual commands. This runtime is used for unit testing, integration testing, and development scenarios where command execution needs to be mocked.

For other runtime implementations, see [Local Runtime](#3.1), [Remote Runtime](#3.2), or [Abstract Runtime Interface](#3.3).

## Architecture

The `DummyRuntime` class implements the `AbstractRuntime` interface and is used by `DummyDeployment` for testing.

```mermaid
graph TB
    AbstractRuntime["AbstractRuntime<br/>(abstract class)"]
    DummyRuntime["DummyRuntime<br/>src/swerex/runtime/dummy.py"]
    DummyDeployment["DummyDeployment<br/>src/swerex/deployment/dummy.py"]
    DummyRuntimeConfig["DummyRuntimeConfig<br/>src/swerex/runtime/config.py"]
    
    AbstractRuntime -->|"implements"| DummyRuntime
    DummyDeployment -->|"creates"| DummyRuntime
    DummyRuntimeConfig -->|"configures"| DummyRuntime
    
    DummyRuntime -->|"returns"| PredefinedOutputs["BashObservation<br/>CommandResponse<br/>Empty Responses"]
```

**Diagram: DummyRuntime Class Relationships**

Sources: [src/swerex/runtime/dummy.py:33-94](), [src/swerex/deployment/dummy.py:14-50]()

## Implementation Details

The `DummyRuntime` class is located at [src/swerex/runtime/dummy.py:33-94]() and implements all methods of `AbstractRuntime`.

```mermaid
classDiagram
    class AbstractRuntime {
        <<abstract>>
        +is_alive(timeout) IsAliveResponse
        +create_session(request) CreateSessionResponse
        +run_in_session(action) Observation
        +close_session(request) CloseSessionResponse
        +execute(command) CommandResponse
        +read_file(request) ReadFileResponse
        +write_file(request) WriteFileResponse
        +upload(request) UploadResponse
        +close() CloseResponse
    }
    
    class DummyRuntime {
        +run_in_session_outputs: BashObservation | list[BashObservation]
        -_config: DummyRuntimeConfig
        +logger: Logger
        +__init__(logger, **kwargs)
        +from_config(config) Self
        +is_alive(timeout) IsAliveResponse
        +create_session(request) CreateSessionResponse
        +run_in_session(action) Observation
        +close_session(request) CloseSessionResponse
        +execute(command) CommandResponse
        +read_file(request) ReadFileResponse
        +write_file(request) WriteFileResponse
        +upload(request) UploadResponse
        +close() CloseResponse
    }
    
    AbstractRuntime <|-- DummyRuntime
```

**Diagram: DummyRuntime Class Structure**

### Key Characteristics

| Feature | Behavior |
|---------|----------|
| Command Execution | Returns predefined outputs without executing commands |
| Session Management | Creates/closes sessions without spawning actual shells |
| Liveness Check | Always returns `is_alive=True` |
| File Operations | Returns empty responses without filesystem access |
| Configuration | Accepts `DummyRuntimeConfig` parameters |

Sources: [src/swerex/runtime/dummy.py:33-94]()

## Core Methods

### Initialization

The `__init__` method at [src/swerex/runtime/dummy.py:34-51]() initializes the runtime with:
- `run_in_session_outputs`: Default `BashObservation(exit_code=0)` or configurable outputs
- `_config`: `DummyRuntimeConfig` instance from kwargs
- `logger`: Logger instance (defaults to "rex-runtime")

The class factory method `from_config` at [src/swerex/runtime/dummy.py:53-55]() creates instances from `DummyRuntimeConfig` objects.

### Session Management

| Method | Location | Returns | Behavior |
|--------|----------|---------|----------|
| `create_session` | [src/swerex/runtime/dummy.py:60-64]() | `CreateBashSessionResponse` | Returns empty response for bash sessions |
| `run_in_session` | [src/swerex/runtime/dummy.py:66-73]() | `Observation` | Returns predefined outputs from `run_in_session_outputs` |
| `close_session` | [src/swerex/runtime/dummy.py:75-79]() | `CloseBashSessionResponse` | Returns empty response for bash sessions |

### Command Execution and File Operations

| Method | Location | Returns | Behavior |
|--------|----------|---------|----------|
| `execute` | [src/swerex/runtime/dummy.py:81-82]() | `CommandResponse(exit_code=0)` | Always returns success |
| `read_file` | [src/swerex/runtime/dummy.py:84-85]() | `ReadFileResponse()` | Returns empty file content |
| `write_file` | [src/swerex/runtime/dummy.py:87-88]() | `WriteFileResponse()` | Returns empty response |
| `upload` | [src/swerex/runtime/dummy.py:90-91]() | `UploadResponse()` | Returns empty response |

### Liveness Check

The `is_alive` method at [src/swerex/runtime/dummy.py:57-58]() always returns `IsAliveResponse(is_alive=True)`.

Sources: [src/swerex/runtime/dummy.py:33-94]()

## Configurable Output Behavior

The `run_in_session_outputs` attribute controls the behavior of `run_in_session`:

```mermaid
flowchart TB
    RunInSession["run_in_session(action)<br/>src/swerex/runtime/dummy.py:66"]
    CheckType["isinstance(self.run_in_session_outputs, list)"]
    PopList["self.run_in_session_outputs.pop(0)<br/>line 69"]
    ReturnSingle["return self.run_in_session_outputs<br/>line 73"]
    RaiseError["raise DummyOutputsExhaustedError<br/>line 72"]
    
    RunInSession --> CheckType
    CheckType -->|"True"| PopList
    CheckType -->|"False"| ReturnSingle
    PopList -->|"IndexError"| RaiseError
    PopList -->|"success"| ReturnValue["return BashObservation"]
```

**Diagram: run_in_session Output Logic**

### Configuration Modes

| Mode | Type | Behavior | Line Reference |
|------|------|----------|----------------|
| Single Value | `BashObservation` | Returns same value for every call | [src/swerex/runtime/dummy.py:73]() |
| Sequence | `list[BashObservation]` | Pops and returns items sequentially | [src/swerex/runtime/dummy.py:69]() |
| Exhausted List | `list[BashObservation]` (empty) | Raises `DummyOutputsExhaustedError` | [src/swerex/runtime/dummy.py:71-72]() |

The default value is `BashObservation(exit_code=0)` set at [src/swerex/runtime/dummy.py:46]().

Sources: [src/swerex/runtime/dummy.py:46-73](), [src/swerex/exceptions.py]()

## Integration with DummyDeployment

The `DummyDeployment` class at [src/swerex/deployment/dummy.py:14-50]() instantiates and manages `DummyRuntime`:

```mermaid
classDiagram
    class AbstractDeployment {
        <<abstract>>
        +start() None
        +stop() None
        +is_alive(timeout) IsAliveResponse
        +runtime AbstractRuntime
        +add_hook(hook) None
    }
    
    class DummyDeployment {
        -_runtime: DummyRuntime
        -_hooks: CombinedDeploymentHook
        -_config: DummyDeploymentConfig
        +logger: Logger
        +__init__(logger, **kwargs)
        +from_config(config) Self
        +add_hook(hook) None
        +is_alive(timeout) IsAliveResponse
        +start() None
        +stop() None
        +runtime DummyRuntime
    }
    
    AbstractDeployment <|-- DummyDeployment
    DummyDeployment --> DummyRuntime
```

**Diagram: DummyDeployment Class Structure**

### Deployment Lifecycle

| Method | Location | Behavior |
|--------|----------|----------|
| `__init__` | [src/swerex/deployment/dummy.py:15-25]() | Creates `DummyRuntime` instance at line 24 |
| `start` | [src/swerex/deployment/dummy.py:37-38]() | No-op (does not provision infrastructure) |
| `stop` | [src/swerex/deployment/dummy.py:40-41]() | No-op (does not clean up resources) |
| `is_alive` | [src/swerex/deployment/dummy.py:34-35]() | Returns `IsAliveResponse(is_alive=True)` |
| `runtime` property | [src/swerex/deployment/dummy.py:43-45]() | Returns `DummyRuntime` instance |

The runtime property can also be set via the setter at [src/swerex/deployment/dummy.py:47-49]().

Sources: [src/swerex/deployment/dummy.py:14-50]()

## Exception Handling

The `run_in_session` method can raise `DummyOutputsExhaustedError` when the list of predefined outputs is empty:

```mermaid
sequenceDiagram
    participant Test["Test Code"]
    participant DummyRuntime["DummyRuntime.run_in_session"]
    participant List["run_in_session_outputs"]
    
    Test->>DummyRuntime: "run_in_session(action)"
    DummyRuntime->>List: "isinstance(outputs, list)"
    List-->>DummyRuntime: "True"
    DummyRuntime->>List: "pop(0)"
    List-->>DummyRuntime: "IndexError"
    DummyRuntime->>DummyRuntime: "raise DummyOutputsExhaustedError"
    DummyRuntime-->>Test: "DummyOutputsExhaustedError"
```

**Diagram: Exception Flow for Exhausted Outputs**

The exception is raised at [src/swerex/runtime/dummy.py:71-72]() with a message indicating which command had no output available.

Sources: [src/swerex/runtime/dummy.py:66-73](), [src/swerex/exceptions.py]()

## Technical Reference

### DummyRuntime Methods

| Method | Description | Return Value |
|--------|-------------|--------------|
| `is_alive()` | Check if runtime is alive | Always returns `IsAliveResponse(is_alive=True)` |
| `create_session()` | Create a new session | Returns `CreateBashSessionResponse()` for bash sessions |
| `run_in_session()` | Run command in session | Returns predefined output(s) |
| `close_session()` | Close a session | Returns `CloseBashSessionResponse()` |
| `execute()` | Execute a command | Returns `CommandResponse(exit_code=0)` |
| `read_file()` | Read file content | Returns empty `ReadFileResponse()` |
| `write_file()` | Write to file | Returns empty `WriteFileResponse()` |
| `upload()` | Upload file | Returns empty `UploadResponse()` |
| `close()` | Close runtime | Returns empty `CloseResponse()` |

Sources: [src/swerex/runtime/dummy.py:57-94]()

## Summary

The Dummy Runtime is a valuable tool in the SWE-ReX framework, enabling testing and development without requiring actual command execution. It maintains API compatibility with the main runtime implementations while providing configurable, predictable responses. This makes it ideal for unit tests, integration tests, and development scenarios where isolated, controlled behavior is beneficial.

Sources: [src/swerex/runtime/dummy.py](). [src/swerex/deployment/dummy.py]()

---

# Page: Deployment System

# Deployment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



The Deployment System is responsible for provisioning and managing infrastructure where AI agent code executes. It abstracts the complexity of setting up execution environments across different platforms—from local machines to containerized environments to cloud sandboxes—behind a unified interface. Deployments handle infrastructure lifecycle (start, stop, health checks) and create the appropriate Runtime instances that agents use to execute commands.

For detailed information about the Runtime layer that deployments create, see [Runtime System](#3). For configuration details and factory patterns, see [Deployment Configuration](#4.1). For client-server communication in distributed deployments, see [Client-Server Architecture](#2.3).

## Overview

The deployment system implements a **factory pattern** where configuration objects (`DeploymentConfig` union type) specify which infrastructure to provision. Each deployment type inherits from `AbstractDeployment` and implements three core responsibilities:

1. **Infrastructure Provisioning**: Set up the execution environment (container, cloud sandbox, or local process)
2. **Runtime Creation**: Instantiate the appropriate `AbstractRuntime` implementation (LocalRuntime or RemoteRuntime)
3. **Lifecycle Management**: Start, monitor health, and cleanly tear down infrastructure

The system supports six deployment types, each targeting different execution environments:

| Deployment Type | Infrastructure | Runtime Type | Use Case |
|----------------|----------------|--------------|----------|
| `LocalDeployment` | Host machine | `LocalRuntime` | Development, debugging |
| `DockerDeployment` | Docker/Podman container | `LocalRuntime` | Isolated testing, reproducible environments |
| `ModalDeployment` | Modal serverless sandbox | `RemoteRuntime` | Massively parallel cloud execution |
| `FargateDeployment` | AWS Fargate ECS task | `RemoteRuntime` | AWS-native cloud execution |
| `DaytonaDeployment` | Daytona workspace | `RemoteRuntime` | Developer workspace integration |
| `RemoteDeployment` | Pre-existing server | `RemoteRuntime` | Connect to existing deployments |

**Sources:** [src/swerex/deployment/config.py:214-222](), [src/swerex/deployment/config.py:9-21](), [src/swerex/deployment/config.py:23-92]()

## Architecture: Deployments in the System Stack

The following diagram shows how deployments fit into the overall SWE-ReX architecture:

```mermaid
graph TB
    subgraph "Client_Layer"
        Agent["AI Agent"]
        CLI["swerex-remote CLI"]
    end
    
    subgraph "Deployment_Layer"
        DeploymentConfig["DeploymentConfig<br/>(Union Type)"]
        AbstractDeployment["AbstractDeployment<br/>start()<br/>stop()<br/>is_alive()<br/>get_runtime()"]
        
        LocalDeployment["LocalDeployment"]
        DockerDeployment["DockerDeployment"]
        ModalDeployment["ModalDeployment"]
        FargateDeployment["FargateDeployment"]
        DaytonaDeployment["DaytonaDeployment"]
        RemoteDeployment["RemoteDeployment"]
    end
    
    subgraph "Runtime_Layer"
        LocalRuntime["LocalRuntime"]
        RemoteRuntime["RemoteRuntime"]
        FastAPIServer["FastAPI Server"]
    end
    
    subgraph "Infrastructure_Layer"
        HostMachine["Host Machine"]
        DockerContainer["Docker/Podman Container"]
        ModalSandbox["Modal Sandbox"]
        FargateTask["AWS Fargate Task"]
        DaytonaSandbox["Daytona Workspace"]
        ExternalServer["External Server"]
    end
    
    Agent --> DeploymentConfig
    CLI --> DeploymentConfig
    DeploymentConfig --> AbstractDeployment
    
    AbstractDeployment --> LocalDeployment
    AbstractDeployment --> DockerDeployment
    AbstractDeployment --> ModalDeployment
    AbstractDeployment --> FargateDeployment
    AbstractDeployment --> DaytonaDeployment
    AbstractDeployment --> RemoteDeployment
    
    LocalDeployment --> LocalRuntime
    DockerDeployment --> LocalRuntime
    
    ModalDeployment --> RemoteRuntime
    FargateDeployment --> RemoteRuntime
    DaytonaDeployment --> RemoteRuntime
    RemoteDeployment --> RemoteRuntime
    
    RemoteRuntime -.HTTP.-> FastAPIServer
    FastAPIServer --> LocalRuntime
    
    LocalDeployment --> HostMachine
    DockerDeployment --> DockerContainer
    ModalDeployment --> ModalSandbox
    FargateDeployment --> FargateTask
    DaytonaDeployment --> DaytonaSandbox
    RemoteDeployment --> ExternalServer
    
    DockerContainer --> HostMachine
```

**Key architectural decisions:**

- **Local vs Remote Runtime Split**: `LocalDeployment` and `DockerDeployment` create `LocalRuntime` instances directly, executing commands in-process. Cloud deployments (`ModalDeployment`, `FargateDeployment`, `DaytonaDeployment`) create `RemoteRuntime` instances that communicate with a FastAPI server running in the cloud environment.
  
- **Factory Pattern**: The `get_deployment()` function in [src/swerex/deployment/config.py:226-229]() acts as a factory, accepting a `DeploymentConfig` union and returning the appropriate `AbstractDeployment` implementation.

- **Configuration-Driven**: All deployment parameters are specified via Pydantic configuration classes (e.g., `DockerDeploymentConfig`, `ModalDeploymentConfig`), enabling serialization, validation, and CLI integration.

**Sources:** [src/swerex/deployment/config.py:1-229](), Architecture diagrams provided in context

## Deployment Lifecycle

All deployments follow a common lifecycle managed through the `AbstractDeployment` interface:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: Deployment created
    Uninitialized --> Starting: start() called
    Starting --> Running: Infrastructure provisioned<br/>Runtime created
    Starting --> Failed: Provisioning failed
    Running --> Checking: is_alive() called
    Checking --> Running: Health check passed
    Checking --> Unhealthy: Health check failed
    Running --> Stopping: stop() called
    Unhealthy --> Stopping: stop() called
    Stopping --> Stopped: Cleanup complete
    Stopped --> [*]
    Failed --> [*]
```

### Lifecycle Methods

| Method | Purpose | Typical Operations |
|--------|---------|-------------------|
| `start()` | Provision infrastructure and create runtime | Start container, launch cloud sandbox, install dependencies, start FastAPI server |
| `is_alive()` | Check if deployment is healthy | Ping runtime, verify process running, check HTTP endpoint |
| `get_runtime()` | Retrieve the runtime instance | Return `LocalRuntime` or `RemoteRuntime` |
| `stop()` | Tear down infrastructure | Stop container, terminate cloud resources, close connections |

### Example Lifecycle Code

```python
# Create deployment from configuration
config = DockerDeploymentConfig(image="python:3.11", port=8880)
deployment = config.get_deployment()

# Start infrastructure
await deployment.start()

# Use the runtime
runtime = deployment.get_runtime()
response = await runtime.execute("echo 'Hello World'")

# Health check
alive = await deployment.is_alive()

# Cleanup
await deployment.stop()
```

**Sources:** [src/swerex/deployment/config.py:226-229](), [tests/test_docker_deployment.py:8-16]()

## Configuration Factory Pattern

The deployment system uses a **discriminated union pattern** for type-safe configuration. Each configuration class has a unique `type` field that acts as a discriminator:

```mermaid
graph LR
    subgraph "Configuration_Classes"
        LocalDeploymentConfig["LocalDeploymentConfig<br/>type: 'local'"]
        DockerDeploymentConfig["DockerDeploymentConfig<br/>type: 'docker'"]
        ModalDeploymentConfig["ModalDeploymentConfig<br/>type: 'modal'"]
        FargateDeploymentConfig["FargateDeploymentConfig<br/>type: 'fargate'"]
        DaytonaDeploymentConfig["DaytonaDeploymentConfig<br/>type: 'daytona'"]
        RemoteDeploymentConfig["RemoteDeploymentConfig<br/>type: 'remote'"]
    end
    
    DeploymentConfig["DeploymentConfig<br/>(Union Type)"]
    
    LocalDeploymentConfig --> DeploymentConfig
    DockerDeploymentConfig --> DeploymentConfig
    ModalDeploymentConfig --> DeploymentConfig
    FargateDeploymentConfig --> DeploymentConfig
    DaytonaDeploymentConfig --> DeploymentConfig
    RemoteDeploymentConfig --> DeploymentConfig
    
    subgraph "Deployment_Implementations"
        LocalDeployment["LocalDeployment"]
        DockerDeployment["DockerDeployment"]
        ModalDeployment["ModalDeployment"]
        FargateDeployment["FargateDeployment"]
        DaytonaDeployment["DaytonaDeployment"]
        RemoteDeployment["RemoteDeployment"]
    end
    
    LocalDeploymentConfig -.get_deployment.-> LocalDeployment
    DockerDeploymentConfig -.get_deployment.-> DockerDeployment
    ModalDeploymentConfig -.get_deployment.-> ModalDeployment
    FargateDeploymentConfig -.get_deployment.-> FargateDeployment
    DaytonaDeploymentConfig -.get_deployment.-> DaytonaDeployment
    RemoteDeploymentConfig -.get_deployment.-> RemoteDeployment
```

Each configuration class implements a `get_deployment()` method that instantiates the corresponding deployment:

```python
# From LocalDeploymentConfig
def get_deployment(self) -> AbstractDeployment:
    from swerex.deployment.local import LocalDeployment
    return LocalDeployment.from_config(self)
```

The top-level factory function delegates to the configuration object's method:

```python
# From src/swerex/deployment/config.py:226-229
def get_deployment(config: DeploymentConfig) -> AbstractDeployment:
    return config.get_deployment()
```

This pattern enables:
- **Type Safety**: Pydantic validates configuration fields at construction time
- **Serialization**: Configurations can be saved/loaded as JSON/YAML
- **CLI Integration**: The discriminator field enables automatic CLI parsing
- **Extensibility**: New deployment types require only adding a new union member

**Sources:** [src/swerex/deployment/config.py:9-21](), [src/swerex/deployment/config.py:89-92](), [src/swerex/deployment/config.py:214-229]()

## Deployment Type Comparison

### Local vs Containerized vs Cloud

The deployment types fall into three categories based on isolation and execution location:

| Category | Deployment Types | Isolation | Network | Scalability | Use Case |
|----------|-----------------|-----------|---------|-------------|----------|
| **Direct Execution** | `LocalDeployment` | None (host process) | Host network | Single instance | Development, debugging |
| **Containerized** | `DockerDeployment` | Container namespace | Bridge/host network | Single instance | Reproducible testing |
| **Cloud Serverless** | `ModalDeployment`, `FargateDeployment`, `DaytonaDeployment` | VM/container in cloud | Cloud network | Massively parallel | Production evaluation |
| **External** | `RemoteDeployment` | Unknown (pre-existing) | External network | Depends on target | Connect to existing infrastructure |

### Infrastructure Provisioning Details

```mermaid
graph TB
    subgraph "LocalDeployment"
        LD_Start["start()"]
        LD_Runtime["Create LocalRuntime"]
        LD_Ready["Ready"]
        
        LD_Start --> LD_Runtime
        LD_Runtime --> LD_Ready
    end
    
    subgraph "DockerDeployment"
        DD_Start["start()"]
        DD_Image["Pull/build image"]
        DD_Container["Run container<br/>docker run/podman run"]
        DD_Wait["Wait for port"]
        DD_Runtime["Create LocalRuntime<br/>in container"]
        DD_Ready["Ready"]
        
        DD_Start --> DD_Image
        DD_Image --> DD_Container
        DD_Container --> DD_Wait
        DD_Wait --> DD_Runtime
        DD_Runtime --> DD_Ready
    end
    
    subgraph "ModalDeployment"
        MD_Start["start()"]
        MD_Image["Build modal.Image"]
        MD_Sandbox["Create modal.Sandbox"]
        MD_Install["Install swe-rex"]
        MD_Server["Start FastAPI server"]
        MD_Runtime["Create RemoteRuntime"]
        MD_Ready["Ready"]
        
        MD_Start --> MD_Image
        MD_Image --> MD_Sandbox
        MD_Sandbox --> MD_Install
        MD_Install --> MD_Server
        MD_Server --> MD_Runtime
        MD_Runtime --> MD_Ready
    end
    
    subgraph "FargateDeployment"
        FD_Start["start()"]
        FD_Image["Push to ECR"]
        FD_Task["Create ECS task def"]
        FD_Run["Run Fargate task"]
        FD_Wait["Wait for task"]
        FD_Runtime["Create RemoteRuntime"]
        FD_Ready["Ready"]
        
        FD_Start --> FD_Image
        FD_Image --> FD_Task
        FD_Task --> FD_Run
        FD_Run --> FD_Wait
        FD_Wait --> FD_Runtime
        FD_Runtime --> FD_Ready
    end
```

**Key differences:**

1. **LocalDeployment**: Simplest path—directly creates `LocalRuntime` with no infrastructure setup
2. **DockerDeployment**: Manages container lifecycle, supports both Docker and Podman via `container_runtime` field [src/swerex/deployment/config.py:44]()
3. **ModalDeployment**: Builds Modal images, creates sandboxes, installs dependencies, and starts server
4. **FargateDeployment**: Provisions AWS ECS resources including task definitions, security groups, and VPC configuration
5. **DaytonaDeployment**: Creates Daytona workspace and manages workspace lifecycle
6. **RemoteDeployment**: Skips provisioning entirely, just wraps a `RemoteRuntime` pointing to an existing server

**Sources:** [src/swerex/deployment/config.py:9-92](), [src/swerex/deployment/config.py:95-132](), [src/swerex/deployment/config.py:135-157]()

## Configuration Parameters by Deployment Type

### LocalDeploymentConfig

Minimal configuration—just specifies the deployment type:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `"local"` | `"local"` | Discriminator (do not change) |

**Sources:** [src/swerex/deployment/config.py:9-21]()

### DockerDeploymentConfig

Rich configuration for container management:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `"docker"` | `"docker"` | Discriminator |
| `image` | `str` | `"python:3.11"` | Container image name |
| `port` | `int \| None` | `None` | Port for server (auto-find if None) |
| `docker_args` | `list[str]` | `[]` | Additional container arguments |
| `platform` | `str \| None` | `None` | Target platform (e.g., `linux/amd64`) |
| `container_runtime` | `"docker" \| "podman"` | `"docker"` | Container runtime to use |
| `python_standalone_dir` | `str \| None` | `None` | Directory for standalone Python |
| `startup_timeout` | `float` | `180.0` | Seconds to wait for startup |
| `pull` | `"never" \| "always" \| "missing"` | `"missing"` | When to pull images |
| `remove_container` | `bool` | `True` | Remove container after stop |
| `remove_images` | `bool` | `False` | Remove image after stop |
| `exec_shell` | `list[str]` | `["/bin/sh", "-c"]` | Shell for command execution |
| `docker_internal_host` | `str` | `"http://127.0.0.1"` | Host for Docker-in-Docker setups |

**Platform validation:** The configuration validates that `--platform` isn't specified both in `platform` field and `docker_args` list [src/swerex/deployment/config.py:60-87]()

**Sources:** [src/swerex/deployment/config.py:23-92](), [tests/test_docker_deployment.py:32-46]()

### ModalDeploymentConfig

Configuration for Modal serverless deployment:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `"modal"` | `"modal"` | Discriminator |
| `image` | `str \| PurePath` | `"python:3.11"` | Base image or path to image spec |
| `startup_timeout` | `float` | `180.0` | Seconds to wait for startup |
| `runtime_timeout` | `float` | `60.0` | Default timeout for runtime requests |
| `deployment_timeout` | `float` | `3600.0` | Kill deployment after this duration |
| `modal_sandbox_kwargs` | `dict[str, Any]` | `{}` | Additional args for `modal.Sandbox.create` |
| `install_pipx` | `bool` | `True` | Whether to install pipx for swe-rex |

**Sources:** [src/swerex/deployment/config.py:95-132]()

### FargateDeploymentConfig

Configuration for AWS Fargate:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `"fargate"` | `"fargate"` | Discriminator |
| `image` | `str` | `"python:3.11"` | Container image |
| `port` | `int` | `8880` | Port for server |
| `cluster_name` | `str` | `"swe-rex-cluster"` | ECS cluster name |
| `execution_role_prefix` | `str` | `"swe-rex-execution-role"` | IAM role prefix |
| `task_definition_prefix` | `str` | `"swe-rex-task"` | Task definition prefix |
| `log_group` | `str \| None` | `"/ecs/swe-rex-deployment"` | CloudWatch log group |
| `security_group_prefix` | `str` | `"swe-rex-deployment-sg"` | Security group prefix |
| `fargate_args` | `dict[str, str]` | `{}` | Additional Fargate parameters |
| `container_timeout` | `float` | `900.0` | Container timeout (15 min) |
| `runtime_timeout` | `float` | `60.0` | Runtime request timeout |

**Sources:** [src/swerex/deployment/config.py:135-157]()

### DaytonaDeploymentConfig

Configuration for Daytona workspace:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `"daytona"` | `"daytona"` | Discriminator |
| `api_key` | `str` | `""` | Daytona API key |
| `target` | `str` | `"us"` | Target region (us, eu, etc.) |
| `port` | `int` | `8000` | Port for SWE-ReX server |
| `image` | `str` | `"python:3.11"` | Sandbox image |
| `container_timeout` | `float` | `900.0` | Container timeout |
| `runtime_timeout` | `float` | `60.0` | Runtime timeout |

**Sources:** [src/swerex/deployment/config.py:198-212]()

### RemoteDeploymentConfig

Configuration for connecting to existing servers:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `"remote"` | `"remote"` | Discriminator |
| `auth_token` | `str` | Required | Authentication token |
| `host` | `str` | `"http://127.0.0.1"` | Server host |
| `port` | `int \| None` | `None` | Server port |
| `timeout` | `float` | `0.15` | Request timeout |

**Sources:** [src/swerex/deployment/config.py:160-181]()

## Scaling Patterns

The deployment system enables three scaling patterns:

### Pattern 1: Single Agent, Single Session

```mermaid
graph LR
    Agent["Agent"] --> LocalDeployment["LocalDeployment"]
    LocalDeployment --> LocalRuntime["LocalRuntime"]
    LocalRuntime --> BashSession["BashSession 'default'"]
```

Simplest pattern for development. One deployment, one runtime, one session.

### Pattern 2: Single Agent, Multiple Sessions

```mermaid
graph LR
    Agent["Agent"] --> DockerDeployment["DockerDeployment"]
    DockerDeployment --> LocalRuntime["LocalRuntime"]
    LocalRuntime --> Session1["BashSession 'main'"]
    LocalRuntime --> Session2["BashSession 'ipython'"]
    LocalRuntime --> Session3["BashSession 'gdb'"]
```

Single deployment manages multiple concurrent sessions. Useful for agents that need parallel execution contexts (e.g., main terminal + debugger + REPL).

### Pattern 3: Parallel Cloud Execution

```mermaid
graph TB
    Agents["100 Agent Instances"]
    
    subgraph "Modal/Fargate Infrastructure"
        D1["Deployment 1"]
        D2["Deployment 2"]
        D3["Deployment ..."]
        D100["Deployment 100"]
        
        D1 --> RR1["RemoteRuntime"]
        D2 --> RR2["RemoteRuntime"]
        D3 --> RR3["RemoteRuntime"]
        D100 --> RR100["RemoteRuntime"]
        
        RR1 -.HTTP.-> Server1["FastAPI Server 1"]
        RR2 -.HTTP.-> Server2["FastAPI Server 2"]
        RR3 -.HTTP.-> Server3["FastAPI Server ..."]
        RR100 -.HTTP.-> Server100["FastAPI Server 100"]
    end
    
    Agents --> D1
    Agents --> D2
    Agents --> D3
    Agents --> D100
```

Massively parallel execution. Each agent gets its own isolated deployment/runtime/server stack. This pattern enables "evaluating on large benchmarks a breeze" by distributing work across cloud infrastructure.

**Sources:** Architecture diagrams in context

## Integration with Runtime Layer

Deployments serve as factories for runtimes. The relationship is:

```mermaid
graph TB
    subgraph "Deployment_Responsibility"
        Deploy["AbstractDeployment"]
        Deploy_Methods["start()<br/>stop()<br/>is_alive()<br/>get_runtime()"]
        Deploy --> Deploy_Methods
    end
    
    subgraph "Runtime_Responsibility"
        Runtime["AbstractRuntime"]
        Runtime_Methods["create_session()<br/>run_in_session()<br/>execute()<br/>read_file()<br/>write_file()"]
        Runtime --> Runtime_Methods
    end
    
    Deploy_Methods -.creates.-> Runtime
    
    subgraph "Agent_Interaction"
        Agent["Agent Code"]
        Agent --> Deploy_Methods
        Agent --> Runtime_Methods
    end
```

**Separation of concerns:**
- **Deployment**: Infrastructure lifecycle (start container, create sandbox, tear down resources)
- **Runtime**: Command execution interface (run bash commands, manage sessions, file I/O)

Agent code typically:
1. Creates deployment from configuration
2. Calls `await deployment.start()` to provision infrastructure
3. Retrieves runtime via `deployment.get_runtime()`
4. Interacts with runtime for all command execution
5. Calls `await deployment.stop()` to clean up

**Sources:** [src/swerex/deployment/config.py:17-20](), Architecture diagrams in context

## Error Handling

Deployments can raise exceptions during lifecycle operations:

| Operation | Possible Exceptions | Description |
|-----------|-------------------|-------------|
| `start()` | `RuntimeError` | Infrastructure provisioning failed (container won't start, cloud API error) |
| `is_alive()` | `RuntimeError` | Called before `start()` completed [tests/test_docker_deployment.py:12-13]() |
| `get_runtime()` | `RuntimeError` | Called before deployment is ready |
| `stop()` | Various | Cleanup failures (usually logged but not raised) |

### Health Check Implementation

Each deployment implements `is_alive()` differently:

- **LocalDeployment**: Always returns `True` (no infrastructure to check)
- **DockerDeployment**: Checks if container is running and port is accessible
- **ModalDeployment**: Pings the Modal sandbox HTTP endpoint
- **FargateDeployment**: Verifies ECS task is in RUNNING state
- **RemoteDeployment**: Delegates to `RemoteRuntime.is_alive()` which calls `/is_alive` endpoint

**Sources:** [tests/test_docker_deployment.py:8-16]()

## Summary

The Deployment System provides a **configuration-driven factory pattern** for provisioning diverse execution environments. Key design principles:

1. **Abstraction**: All deployments implement `AbstractDeployment`, providing uniform lifecycle methods
2. **Configuration as Code**: Pydantic models enable serialization, validation, and type safety
3. **Local/Remote Split**: Deployment types create either `LocalRuntime` (direct execution) or `RemoteRuntime` (HTTP-based)
4. **Scalability**: Support for massively parallel execution via cloud deployments
5. **Extensibility**: New deployment types require only adding a config class and implementation

For implementation details of specific deployment types, see the subsections: [Local Deployment](#4.3), [Docker Deployment](#4.2), [Modal Deployment](#4.4), [Fargate Deployment](#4.5), [Daytona Deployment](#4.6), and [Remote Deployment](#4.7).

**Sources:** [src/swerex/deployment/config.py:1-229](), [tests/test_docker_deployment.py:1-104](), Architecture diagrams in context

---

# Page: Deployment Configuration

# Deployment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



This document describes the deployment configuration system in SWE-ReX. It covers the `DeploymentConfig` union type, the factory pattern used to instantiate deployments from configurations, and the validation mechanisms for each deployment type.

For information about specific deployment implementations and their lifecycle management, see sections [4.2](#4.2) (Docker), [4.3](#4.3) (Local), [4.4](#4.4) (Modal), [4.5](#4.5) (Fargate), [4.6](#4.6) (Daytona), and [4.7](#4.7) (Remote). For the abstract deployment interface, see [2.2](#2.2).

## Configuration System Overview

The deployment configuration system uses Pydantic models to define type-safe, serializable configurations for each deployment type. All configuration classes follow a consistent pattern:

1. Extend `BaseModel` from Pydantic
2. Include a `type` field as a literal discriminator
3. Set `ConfigDict(extra="forbid")` to reject unknown fields
4. Implement a `get_deployment()` method that returns an `AbstractDeployment` instance

The configuration classes are defined in [src/swerex/deployment/config.py]() and form a discriminated union type called `DeploymentConfig`.

```mermaid
graph TB
    subgraph "Configuration Layer"
        DC["DeploymentConfig<br/>(Union Type)"]
        
        LocalCfg["LocalDeploymentConfig<br/>type='local'"]
        DockerCfg["DockerDeploymentConfig<br/>type='docker'"]
        ModalCfg["ModalDeploymentConfig<br/>type='modal'"]
        FargateCfg["FargateDeploymentConfig<br/>type='fargate'"]
        RemoteCfg["RemoteDeploymentConfig<br/>type='remote'"]
        DummyCfg["DummyDeploymentConfig<br/>type='dummy'"]
        DaytonaCfg["DaytonaDeploymentConfig<br/>type='daytona'"]
        
        DC --> LocalCfg
        DC --> DockerCfg
        DC --> ModalCfg
        DC --> FargateCfg
        DC --> RemoteCfg
        DC --> DummyCfg
        DC --> DaytonaCfg
    end
    
    subgraph "Deployment Layer"
        LocalDep["LocalDeployment"]
        DockerDep["DockerDeployment"]
        ModalDep["ModalDeployment"]
        FargateDep["FargateDeployment"]
        RemoteDep["RemoteDeployment"]
        DummyDep["DummyDeployment"]
        DaytonaDep["DaytonaDeployment"]
    end
    
    LocalCfg -->|"get_deployment()"| LocalDep
    DockerCfg -->|"get_deployment()"| DockerDep
    ModalCfg -->|"get_deployment()"| ModalDep
    FargateCfg -->|"get_deployment()"| FargateDep
    RemoteCfg -->|"get_deployment()"| RemoteDep
    DummyCfg -->|"get_deployment()"| DummyDep
    DaytonaCfg -->|"get_deployment()"| DaytonaDep
```

**Factory Pattern: Configuration to Deployment Instantiation**

Sources: [src/swerex/deployment/config.py:1-230]()

## Discriminated Union Design

The `DeploymentConfig` type is a union of all configuration classes, using Pydantic's discriminated union pattern. Each configuration class has a `type` field with a literal value that uniquely identifies it:

```python
DeploymentConfig = (
    LocalDeploymentConfig
    | DockerDeploymentConfig
    | ModalDeploymentConfig
    | FargateDeploymentConfig
    | RemoteDeploymentConfig
    | DummyDeploymentConfig
    | DaytonaDeploymentConfig
)
```

This design enables:
- **Type-safe serialization/deserialization**: Pydantic automatically selects the correct model based on the `type` field
- **Factory pattern**: The `get_deployment()` function polymorphically instantiates the appropriate deployment
- **CLI integration**: The discriminator enables command-line argument parsing by deployment type
- **JSON/YAML configuration**: Configurations can be stored and loaded from files

Sources: [src/swerex/deployment/config.py:214-229]()

## Factory Functions

### get_deployment()

The module-level `get_deployment()` function is the primary factory for creating deployment instances from configurations:

```python
def get_deployment(config: DeploymentConfig) -> AbstractDeployment:
    return config.get_deployment()
```

This function delegates to the configuration's `get_deployment()` method, which imports the appropriate deployment class and calls its `from_config()` class method.

```mermaid
sequenceDiagram
    participant Client
    participant Factory as "get_deployment()"
    participant Config as "DeploymentConfig"
    participant Deployment as "AbstractDeployment"
    
    Client->>Factory: "get_deployment(config)"
    Factory->>Config: "config.get_deployment()"
    Config->>Config: "import DeploymentClass"
    Config->>Deployment: "DeploymentClass.from_config(self)"
    Deployment-->>Config: "deployment_instance"
    Config-->>Factory: "deployment_instance"
    Factory-->>Client: "deployment_instance"
```

**Factory Method Pattern: Delegation to Configuration Objects**

Sources: [src/swerex/deployment/config.py:226-229]()

### Configuration get_deployment() Methods

Each configuration class implements its own `get_deployment()` method that:
1. Imports the corresponding deployment class (lazy import to avoid circular dependencies)
2. Calls the deployment's `from_config()` class method
3. Returns the instantiated deployment

For example, [src/swerex/deployment/config.py:17-20]():
```python
def get_deployment(self) -> AbstractDeployment:
    from swerex.deployment.local import LocalDeployment
    return LocalDeployment.from_config(self)
```

This pattern is consistent across all configuration types.

Sources: [src/swerex/deployment/config.py:17-20](), [src/swerex/deployment/config.py:89-92](), [src/swerex/deployment/config.py:129-132](), [src/swerex/deployment/config.py:154-157](), [src/swerex/deployment/config.py:178-181](), [src/swerex/deployment/config.py:192-195](), [src/swerex/deployment/config.py:208-211]()

## Configuration Types

### LocalDeploymentConfig

The simplest configuration, used for running directly on the host machine without containerization.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["local"]` | `"local"` | Discriminator for union type |

[src/swerex/deployment/config.py:9-20]()

### DockerDeploymentConfig

Configuration for containerized execution using Docker or Podman. This is the most complex configuration with extensive customization options.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["docker"]` | `"docker"` | Discriminator for union type |
| `image` | `str` | `"python:3.11"` | Container image name |
| `port` | `int \| None` | `None` | Port for runtime communication (auto-selected if None) |
| `docker_args` | `list[str]` | `[]` | Additional container run arguments |
| `startup_timeout` | `float` | `180.0` | Time to wait for runtime startup (seconds) |
| `pull` | `Literal["never", "always", "missing"]` | `"missing"` | When to pull container images |
| `remove_images` | `bool` | `False` | Whether to remove image after stopping |
| `python_standalone_dir` | `str \| None` | `None` | Directory for standalone Python installation |
| `platform` | `str \| None` | `None` | Platform architecture (e.g., "linux/amd64") |
| `remove_container` | `bool` | `True` | Whether to remove container after stopping |
| `container_runtime` | `Literal["docker", "podman"]` | `"docker"` | Container runtime to use |
| `exec_shell` | `list[str]` | `["/bin/sh", "-c"]` | Shell executable and arguments |
| `docker_internal_host` | `str` | `"http://127.0.0.1"` | Host for connecting to runtime |

[src/swerex/deployment/config.py:23-92]()

### ModalDeploymentConfig

Configuration for serverless execution on Modal's infrastructure.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["modal"]` | `"modal"` | Discriminator for union type |
| `image` | `str \| PurePath` | `"python:3.11"` | Image specification (name or path) |
| `startup_timeout` | `float` | `180.0` | Time to wait for runtime startup (seconds) |
| `runtime_timeout` | `float` | `60.0` | Default timeout for runtime requests (seconds) |
| `deployment_timeout` | `float` | `3600.0` | Maximum deployment lifetime (seconds) |
| `modal_sandbox_kwargs` | `dict[str, Any]` | `{}` | Additional arguments for `modal.Sandbox.create` |
| `install_pipx` | `bool` | `True` | Whether to install pipx in the container |

[src/swerex/deployment/config.py:95-132]()

### FargateDeploymentConfig

Configuration for AWS Fargate containerized execution.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["fargate"]` | `"fargate"` | Discriminator for union type |
| `image` | `str` | `"python:3.11"` | Container image name |
| `port` | `int` | `8880` | Port for runtime communication |
| `cluster_name` | `str` | `"swe-rex-cluster"` | ECS cluster name |
| `execution_role_prefix` | `str` | `"swe-rex-execution-role"` | IAM role prefix |
| `task_definition_prefix` | `str` | `"swe-rex-task"` | Task definition prefix |
| `log_group` | `str \| None` | `"/ecs/swe-rex-deployment"` | CloudWatch log group |
| `security_group_prefix` | `str` | `"swe-rex-deployment-sg"` | Security group prefix |
| `fargate_args` | `dict[str, str]` | `{}` | Additional Fargate-specific arguments |
| `container_timeout` | `float` | `900` | Maximum container lifetime (seconds) |
| `runtime_timeout` | `float` | `60` | Default runtime request timeout (seconds) |

[src/swerex/deployment/config.py:135-157]()

### RemoteDeploymentConfig

Configuration for connecting to a pre-existing SWE-ReX server.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["remote"]` | `"remote"` | Discriminator for union type |
| `auth_token` | `str` | *required* | Authentication token for the server |
| `host` | `str` | `"http://127.0.0.1"` | Server host URL |
| `port` | `int \| None` | `None` | Server port |
| `timeout` | `float` | `0.15` | Connection timeout (seconds) |

[src/swerex/deployment/config.py:160-181]()

### DummyDeploymentConfig

Minimal configuration for the dummy deployment used in testing.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["dummy"]` | `"dummy"` | Discriminator for union type |

[src/swerex/deployment/config.py:184-195]()

### DaytonaDeploymentConfig

Configuration for Daytona workspace environments.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `api_key` | `str` | `""` | Daytona API key for authentication |
| `target` | `str` | `"us"` | Daytona target region (us, eu, etc.) |
| `port` | `int` | `8000` | Port for SWE-ReX server |
| `container_timeout` | `float` | `900` | Maximum container lifetime (seconds) |
| `runtime_timeout` | `float` | `60` | Default runtime request timeout (seconds) |
| `image` | `str` | `"python:3.11"` | Image to use for sandbox |

[src/swerex/deployment/config.py:198-211]()

## Configuration Validation

### Pydantic Validation

All configuration classes use Pydantic's validation system with `ConfigDict(extra="forbid")`, which rejects any fields not explicitly defined in the model. This prevents configuration errors from typos or obsolete fields.

```mermaid
graph LR
    Input["Configuration Input<br/>(dict/JSON/YAML)"]
    Validator["Pydantic Validator"]
    Success["Valid Config Instance"]
    Error["ValidationError"]
    
    Input --> Validator
    Validator -->|"All fields valid"| Success
    Validator -->|"Unknown/invalid fields"| Error
```

**Pydantic Validation Flow**

Sources: [src/swerex/deployment/config.py:15](), [src/swerex/deployment/config.py:58](), [src/swerex/deployment/config.py:127]()

### Custom Validation: DockerDeploymentConfig

`DockerDeploymentConfig` includes a custom validator [src/swerex/deployment/config.py:60-87]() that handles the `--platform` argument specially. The validator:

1. Searches for `--platform` in `docker_args`
2. If found, extracts the platform value (handles both `--platform=value` and `--platform value` syntax)
3. Moves the platform value to the `platform` field
4. Removes `--platform` from `docker_args`
5. Raises `ValueError` if platform is specified in both `platform` field and `docker_args`

This validation ensures that platform configuration is normalized and prevents conflicting specifications.

```mermaid
graph TD
    Start["DockerDeploymentConfig<br/>Validation"]
    CheckArgs{"'--platform' in<br/>docker_args?"}
    CheckField{"'platform'<br/>field set?"}
    RaiseError["Raise ValueError:<br/>Duplicate platform"]
    ExtractValue["Extract platform value<br/>from docker_args"]
    SetField["Set 'platform' field"]
    RemoveArg["Remove '--platform'<br/>from docker_args"]
    Done["Validation Complete"]
    
    Start --> CheckArgs
    CheckArgs -->|No| Done
    CheckArgs -->|Yes| CheckField
    CheckField -->|Yes| RaiseError
    CheckField -->|No| ExtractValue
    ExtractValue --> SetField
    SetField --> RemoveArg
    RemoveArg --> Done
```

**Docker Platform Validation Logic**

Sources: [src/swerex/deployment/config.py:60-87](), [tests/test_docker_deployment.py:32-46]()

## Usage Patterns

### Basic Instantiation

Create a configuration and instantiate a deployment:

```python
from swerex.deployment.config import DockerDeploymentConfig, get_deployment

# Create configuration
config = DockerDeploymentConfig(
    image="python:3.11",
    port=8880,
    platform="linux/amd64"
)

# Instantiate deployment
deployment = get_deployment(config)
```

### Serialization and Deserialization

Configurations can be serialized to/from JSON for storage:

```python
# Serialize to JSON
config_dict = config.model_dump()
config_json = config.model_dump_json()

# Deserialize from dict (union type automatically determined)
config = DockerDeploymentConfig.model_validate(config_dict)
```

### Type-Safe Union Handling

The discriminated union allows type-safe handling of different configurations:

```python
def configure_deployment(config: DeploymentConfig) -> None:
    match config:
        case DockerDeploymentConfig():
            print(f"Docker image: {config.image}")
        case ModalDeploymentConfig():
            print(f"Modal timeout: {config.runtime_timeout}")
        case _:
            print(f"Deployment type: {config.type}")
```

Sources: [src/swerex/deployment/config.py:214-229]()

## Configuration vs. Deployment Relationship

The configuration system separates deployment **specification** from deployment **implementation**. This separation provides several benefits:

```mermaid
graph TB
    subgraph "User Space"
        UserCode["User Code"]
        ConfigFile["Config File<br/>(JSON/YAML)"]
    end
    
    subgraph "Configuration Layer"
        ConfigClass["XDeploymentConfig<br/>(Pydantic Model)"]
        Validation["Field Validation<br/>Type Checking"]
    end
    
    subgraph "Deployment Layer"
        DeploymentClass["XDeployment<br/>(Implementation)"]
        Lifecycle["start()/stop()/<br/>Runtime Management"]
    end
    
    UserCode --> ConfigClass
    ConfigFile --> ConfigClass
    ConfigClass --> Validation
    Validation --> DeploymentClass
    DeploymentClass --> Lifecycle
    
    style ConfigClass fill:#e1f5ff
    style DeploymentClass fill:#ccffcc
```

**Separation of Configuration and Implementation**

| Concern | Configuration Layer | Deployment Layer |
|---------|---------------------|------------------|
| **Responsibility** | Define deployment parameters | Manage deployment lifecycle |
| **Validation** | Field types, constraints, custom validators | Runtime availability checks |
| **Serialization** | JSON/YAML/dict via Pydantic | Not serializable (contains runtime state) |
| **Immutability** | Immutable after validation | Mutable state (running/stopped) |
| **Testing** | Easy to test with mock configs | Requires infrastructure |

Sources: [src/swerex/deployment/config.py:1-230]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [src/swerex/deployment/docker.py](src/swerex/deployment/docker.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



The Docker Deployment system in SWE-ReX provides a way to execute code in isolated Docker containers. This page documents how to configure and use Docker-based deployments, which run commands in containerized environments while maintaining a consistent interface with other deployment types.

For information about other deployment options like Local Deployment, see [Local Deployment](#3.2), or for cloud-based deployments see [Modal Deployment](#3.3) and [Fargate Deployment](#3.4).

Sources: [src/swerex/deployment/docker.py:41-46](). [src/swerex/deployment/config.py:22-83]()

## Architecture

The Docker Deployment system uses Docker containers to provide isolated execution environments for running code. It creates a container from a specified image, starts the SWE-ReX server inside it, and connects to that server using a `RemoteRuntime`.

```mermaid
graph TD
    subgraph "Client Code"
        Config["DockerDeploymentConfig"]
        Deployment["DockerDeployment"]
    end

    subgraph "Container Process"
        Docker["Docker Container"]
        Server["SWE-ReX Server"]
        PythonEnv["Python Environment"]
    end

    subgraph "Communication Layer"
        Runtime["RemoteRuntime"]
    end

    Config -->|"configures"| Deployment
    Deployment -->|"starts"| Docker
    Docker -->|"runs"| Server
    Docker -->|"may include"| PythonEnv
    Deployment -->|"connects via"| Runtime
    Runtime -->|"communicates with"| Server
```

Sources: [src/swerex/deployment/docker.py:43-321](), [src/swerex/deployment/config.py:22-83]()

## Configuration Options

The `DockerDeploymentConfig` class provides numerous options to customize Docker deployments:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `image` | str | "python:3.11" | Docker image to use |
| `port` | int \| None | None | Port for container (auto-assigned if None) |
| `docker_args` | list[str] | [] | Additional arguments for docker run |
| `startup_timeout` | float | 180.0 | Time to wait for runtime to start (seconds) |
| `pull` | str | "missing" | Image pull policy ("never", "always", "missing") |
| `remove_images` | bool | False | Whether to remove image after stopping |
| `python_standalone_dir` | str \| None | None | Directory for Python standalone installation |
| `platform` | str \| None | None | Platform for Docker image (e.g., "linux/amd64") |
| `remove_container` | bool | True | Whether to remove container after stopping |
| `container_runtime` | str | "docker" | Container runtime to use ("docker" or "podman") |
| `exec_shell` | list[str] | ["/bin/sh", "-c"] | Shell executable and arguments for running commands |
| `docker_internal_host` | str | "http://127.0.0.1" | Host for connecting to runtime (use "http://host.docker.internal" for docker-in-docker) |

Sources: [src/swerex/deployment/config.py:23-93]()
</thinking>

## Container Runtime Support

The `DockerDeployment` supports both Docker and Podman as container runtimes. The runtime is specified via the `container_runtime` configuration option:

```python
# Using Docker (default)
deployment = DockerDeployment(image="python:3.11")

# Using Podman
deployment = DockerDeployment(
    image="python:3.11",
    container_runtime="podman"
)
```

All container operations (pull, run, kill, inspect) use the specified runtime. This allows SWE-ReX to work in environments where Docker is not available or where Podman is preferred.

Sources: [src/swerex/deployment/config.py:44-45](), [src/swerex/deployment/docker.py:25-46](), [tests/test_docker_deployment.py:48-103]()

## Deployment Lifecycle

The Docker Deployment follows a specific lifecycle for creating, managing, and cleaning up Docker containers:

```mermaid
sequenceDiagram
    participant Client
    participant DockerDeployment
    participant DockerEngine
    participant Container
    participant RemoteRuntime

    Client->>DockerDeployment: __init__(image, port, ...)
    Client->>DockerDeployment: start()
    
    alt pull=="always" or (pull=="missing" and image not available)
        DockerDeployment->>DockerEngine: _pull_image()
    end

    alt python_standalone_dir is not None
        DockerDeployment->>DockerEngine: _build_image()
        DockerEngine-->>DockerDeployment: image_id
    end
    
    DockerDeployment->>DockerEngine: docker run
    DockerEngine->>Container: start container
    Container->>Container: start SWE-ReX server
    
    DockerDeployment->>DockerDeployment: create RemoteRuntime
    DockerDeployment->>RemoteRuntime: wait until alive
    
    Client->>DockerDeployment: runtime property
    DockerDeployment-->>Client: RemoteRuntime instance
    
    Client->>DockerDeployment: stop()
    DockerDeployment->>RemoteRuntime: close()
    DockerDeployment->>DockerEngine: docker kill container
    
    alt remove_images == True
        DockerDeployment->>DockerEngine: _remove_image()
    end
```

Sources: [src/swerex/deployment/docker.py:226-311]()

## Key Components

### DockerDeployment Class

The `DockerDeployment` class implements the `AbstractDeployment` interface and is responsible for:

1. Managing Docker container lifecycle
2. Setting up the runtime environment
3. Providing access to the `RemoteRuntime` for executing commands
4. Handling cleanup when stopped

```mermaid
classDiagram
    class AbstractDeployment {
        <<abstract>>
        +start()
        +stop()
        +is_alive()
        +runtime()
        +add_hook()
    }
    
    class DockerDeployment {
        -_config: DockerDeploymentConfig
        -_runtime: RemoteRuntime | None
        -_container_process
        -_container_name: str | None
        -_runtime_timeout: float
        +__init__(logger, **kwargs)
        +from_config(config)
        +add_hook(hook)
        +container_name
        +is_alive(timeout)
        +start()
        +stop()
        +runtime
        -_get_container_name()
        -_get_token()
        -_get_swerex_start_cmd(token)
        -_pull_image()
        -_build_image()
        -_wait_until_alive(timeout)
    }
    
    AbstractDeployment <|-- DockerDeployment
```

Sources: [src/swerex/deployment/docker.py:45-321]()

## Python Standalone Installation

When `python_standalone_dir` is specified, Docker Deployment builds a new image with a standalone Python installation. This is useful for:

- Running on Docker images that don't have Python pre-installed
- Ensuring a consistent Python environment regardless of base image
- Adding SWE-ReX capabilities to any Docker image

**Title: Standalone Python Build Process**
```mermaid
graph TB
    Config["DockerDeploymentConfig<br/>python_standalone_dir=/root"]
    
    subgraph "Multi-Stage Build"
        Stage1["Stage 1: Builder<br/>python:3.11.9-slim-bookworm"]
        Download["Download Python 3.11.8"]
        Compile["Compile with --enable-shared<br/>--prefix=/root/python3.11"]
        
        Stage2["Stage 2: Production<br/>BASE_IMAGE"]
        Copy["COPY --from=builder<br/>/root/python3.11"]
        Install["Install swe-rex<br/>using standalone pip"]
        Symlink["Create symlink<br/>/usr/local/bin/swerex-remote"]
    end
    
    Result["New Image ID<br/>(sha256:...)"]
    
    Config --> Stage1
    Stage1 --> Download
    Download --> Compile
    Compile --> Stage2
    Stage2 --> Copy
    Copy --> Install
    Install --> Symlink
    Symlink --> Result
```

The process involves:
1. **Builder stage**: Downloads and compiles Python 3.11.8 with shared libraries enabled
2. **Production stage**: Copies the compiled Python to the target image at `python_standalone_dir`
3. **Installation**: Uses the standalone Python to install SWE-ReX
4. **Linking**: Creates a symlink to make `swerex-remote` available in PATH

The `glibc_dockerfile` property generates the multi-stage Dockerfile. If a `platform` is specified, it's applied to both stages.

Sources: [src/swerex/deployment/docker.py:149-194](), [src/swerex/deployment/docker.py:196-231]()

## Container and Runtime Management

### Starting a Container

When the `start()` method is called, `DockerDeployment`:

1. Pulls the Docker image if required
2. Builds a new image with standalone Python if configured
3. Assigns a port (either configured or auto-assigned)
4. Generates a unique container name
5. Creates an authentication token
6. Launches a Docker container with SWE-ReX server
7. Initializes a `RemoteRuntime` to connect to the container
8. Waits for the runtime to become available

Sources: [src/swerex/deployment/docker.py:226-271]()

### Stopping a Container

The `stop()` method:

1. Closes the `RemoteRuntime` connection
2. Stops and kills the Docker container
3. Optionally removes the container image
4. Cleans up internal state

Sources: [src/swerex/deployment/docker.py:273-311]()

## Usage Examples

### Basic Docker Deployment

```python
from swerex.deployment.config import DockerDeploymentConfig
from swerex.deployment.docker import DockerDeployment

# Using the configuration class
config = DockerDeploymentConfig(image="python:3.11", port=8080)
deployment = config.get_deployment()

# Direct instantiation
deployment = DockerDeployment(image="python:3.11", port=8080)

# Start the deployment
await deployment.start()

# Use the runtime
runtime = deployment.runtime
response = await runtime.execute("echo 'Hello, Docker!'")

# Stop the deployment
await deployment.stop()
```

### Using Standalone Python

```python
# For images without Python
deployment = DockerDeployment(
    image="ubuntu:latest",
    python_standalone_dir="/root"
)
await deployment.start()
```

Sources: [src/swerex/deployment/docker.py:45-321](), [tests/test_docker_deployment.py:8-27]()

## Advanced Configuration

### Platform Specification

You can specify a platform for Docker images, which is useful for cross-platform development:

```python
# Using platform field
deployment = DockerDeployment(
    image="python:3.11", 
    platform="linux/amd64"
)

# Or via docker_args (automatically converted to platform field)
config = DockerDeploymentConfig(docker_args=["--platform", "linux/amd64"])
```

The implementation automatically extracts platform specifications from `docker_args` to ensure they're properly handled.

Sources: [src/swerex/deployment/config.py:50-77](), [tests/test_docker_deployment.py:30-43]()

### Custom Docker Arguments

Additional Docker arguments can be passed to the container:

```python
deployment = DockerDeployment(
    image="python:3.11",
    docker_args=["-v", "/host/path:/container/path", "--env", "VAR=value"]
)
```

Sources: [src/swerex/deployment/docker.py:258-259]()

### Docker-in-Docker Configuration

For docker-in-docker setups, the `docker_internal_host` configuration allows specifying how to connect to the runtime:

```python
deployment = DockerDeployment(
    image="python:3.11",
    docker_internal_host="http://host.docker.internal"
)
```

This is necessary when the SWE-ReX client runs inside a Docker container and needs to connect to another container spawned by the deployment.

Sources: [src/swerex/deployment/config.py:48-53](), [src/swerex/deployment/docker.py:275]()

### Custom Shell Configuration

The `exec_shell` option allows customizing the shell used to execute the SWE-ReX server startup command:

```python
deployment = DockerDeployment(
    image="python:3.11",
    exec_shell=["/bin/bash", "-c"]
)
```

Sources: [src/swerex/deployment/config.py:46-47](), [src/swerex/deployment/docker.py:128-131]()

## Implementation Details

### Authentication

The Docker Deployment creates a secure random authentication token for each container. This token is passed to the SWE-ReX server inside the container and used by the `RemoteRuntime` to authenticate requests.

Sources: [src/swerex/deployment/docker.py:113-114](), [src/swerex/deployment/docker.py:266-268]()

### Container Naming

Each container gets a unique name based on the image name and a UUID:

```python
def _get_container_name(self) -> str:
    """Returns a unique container name based on the image name."""
    image_name_sanitized = "".join(c for c in self._config.image if c.isalnum() or c in "-_.")
    return f"{image_name_sanitized}-{uuid.uuid4()}"
```

Sources: [src/swerex/deployment/docker.py:72-75]()

### SWE-ReX Server Command

The `_get_swerex_start_cmd()` method constructs a command to start the SWE-ReX server inside the container. The command structure depends on whether `python_standalone_dir` is configured:

**With standalone Python:**
```
{python_standalone_dir}/python3.11/bin/{REMOTE_EXECUTABLE_NAME} --auth-token {token}
```

**Without standalone Python (fallback chain):**
```
{REMOTE_EXECUTABLE_NAME} --auth-token {token} || (python3 -m pip install pipx && python3 -m pipx ensurepath && pipx run {PACKAGE_NAME} --auth-token {token})
```

The command is wrapped with the shell specified in `exec_shell` (default: `/bin/sh -c`) to handle shell operators like `||` and `&&`.

Sources: [src/swerex/deployment/docker.py:120-131]()

### Image Management Operations

The `DockerDeployment` provides several helper functions for image operations:

**Title: Image Management Functions**
```mermaid
graph LR
    subgraph "Image Operations"
        _is_image_available["_is_image_available()<br/>(inspect)"]
        _pull_image["_pull_image()<br/>(pull)"]
        _remove_image["_remove_image()<br/>(rmi)"]
        _build_image["_build_image()<br/>(build)"]
    end
    
    subgraph "Runtime Commands"
        docker_inspect["docker inspect"]
        docker_pull["docker pull"]
        docker_rmi["docker rmi"]
        docker_build["docker build"]
    end
    
    _is_image_available --> docker_inspect
    _pull_image --> docker_pull
    _remove_image --> docker_rmi
    _build_image --> docker_build
```

- `_is_image_available()`: Checks if an image exists locally using `docker inspect` or `podman inspect`
- `_pull_image()`: Downloads an image from a registry using `docker pull` or `podman pull`
- `_remove_image()`: Removes an image using `docker rmi` or `podman rmi`
- `_build_image()`: Builds a new image with standalone Python using `docker build` or `podman build`

All operations respect the `container_runtime` configuration.

Sources: [src/swerex/deployment/docker.py:25-46](), [src/swerex/deployment/docker.py:196-231]()

## Troubleshooting

The Docker Deployment includes several mechanisms for troubleshooting:

1. Logs container output when startup fails
2. Retries container termination if initial attempts fail
3. Propagates detailed error messages from Docker operations
4. Validates image availability before attempting to use it

If a container fails to start within the configured timeout, the deployment will log the container's stdout and stderr output to help diagnose the issue.

Sources: [src/swerex/deployment/docker.py:102-111]()

---

# Page: Local Deployment

# Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.py](docs/examples.py)
- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



## Purpose and Scope

`LocalDeployment` executes commands directly on the host machine without containerization or isolation. Unlike deployment types that provision infrastructure ([Docker Deployment](4.2), [Modal Deployment](4.4), [Fargate Deployment](4.5)), `LocalDeployment` operates with no configuration and minimal overhead.

`LocalDeployment` is a thin wrapper around `LocalRuntime` ([Local Runtime](3.1)) that implements the `AbstractDeployment` interface for consistency with the deployment abstraction layer.

Sources: [src/swerex/deployment/local.py:24-27]()

## Architecture Overview

`LocalDeployment` implements the `AbstractDeployment` interface and manages a single `LocalRuntime` instance. The class structure is minimal compared to other deployment types since it requires no infrastructure provisioning.

**Class Structure and Relationships**

```mermaid
classDiagram
    class AbstractDeployment {
        <<abstract>>
        +start() async
        +stop() async
        +is_alive() async IsAliveResponse
        +runtime() AbstractRuntime
        +add_hook(DeploymentHook)
    }
    
    class LocalDeployment {
        -_runtime: LocalRuntime | None
        -_config: LocalDeploymentConfig
        -_hooks: CombinedDeploymentHook
        +__init__(logger)
        +from_config(config) LocalDeployment
        +is_alive(timeout) async IsAliveResponse
        +start() async
        +stop() async
        +runtime LocalRuntime
        +add_hook(hook)
    }
    
    class LocalDeploymentConfig {
        +type: Literal["local"]
        +get_deployment() AbstractDeployment
    }
    
    class LocalRuntime {
        +is_alive(timeout) async IsAliveResponse
        +create_session(request) async CreateSessionResponse
        +run_in_session(action) async Observation
        +close_session(request) async CloseSessionResponse
        +execute(command) async CommandResponse
        +read_file(request) async ReadFileResponse
        +write_file(request) async WriteFileResponse
        +upload(request) async UploadResponse
        +close() async
    }
    
    AbstractDeployment <|-- LocalDeployment : implements
    LocalDeployment --> LocalRuntime : manages
    LocalDeploymentConfig --> LocalDeployment : creates via factory
```

Sources: [src/swerex/deployment/local.py:17-73](), [src/swerex/deployment/config.py:9-20]()

## Configuration

`LocalDeploymentConfig` has no configurable parameters. The `type` field is set to `"local"` as a discriminator for the union type `DeploymentConfig`.

**Configuration Factory Pattern**

```mermaid
graph LR
    Client["Client Code"] -->|"instantiate"| Config["LocalDeploymentConfig"]
    Config -->|"get_deployment()"| Factory["factory method"]
    Factory -->|"LocalDeployment.from_config()"| Deploy["LocalDeployment instance"]
```

### Instantiation Methods

**Via configuration factory:**
```python
from swerex.deployment.config import LocalDeploymentConfig

config = LocalDeploymentConfig()
deployment = config.get_deployment()
```

**Direct instantiation:**
```python
from swerex.deployment.local import LocalDeployment

deployment = LocalDeployment()
```

Both methods produce equivalent `LocalDeployment` instances.

Sources: [src/swerex/deployment/config.py:9-20](), [src/swerex/deployment/local.py:18-34]()

## Lifecycle Management

The `LocalDeployment` lifecycle consists of three states:

| State | Description | `_runtime` Value | Operations Allowed |
|-------|-------------|------------------|-------------------|
| **Initialized** | Object created, runtime not started | `None` | `start()`, `add_hook()` |
| **Running** | Runtime operational | `LocalRuntime` instance | `is_alive()`, `runtime`, `stop()` |
| **Stopped** | Runtime closed | `None` | None (terminal state) |

**State Transition Diagram**

```mermaid
stateDiagram-v2
    [*] --> Initialized: "LocalDeployment.__init__()"
    Initialized --> Running: "await start()"
    Running --> Stopped: "await stop()"
    Stopped --> [*]
    
    Running --> Running: "await is_alive()"
    Running --> Running: "runtime property"
    Initialized --> Initialized: "await is_alive() → IsAliveResponse(is_alive=False)"
    Initialized --> Initialized: "runtime property → DeploymentNotStartedError"
```

### start() Method

The `start()` method instantiates `LocalRuntime` with the deployment's logger. No infrastructure provisioning occurs.

**Implementation reference:** [src/swerex/deployment/local.py:43-45]()

### is_alive() Method

The `is_alive()` method delegates to `LocalRuntime.is_alive()` if the runtime exists, otherwise returns `IsAliveResponse(is_alive=False)`.

**Implementation reference:** [src/swerex/deployment/local.py:47-50]()

### stop() Method

The `stop()` method calls `LocalRuntime.close()` and sets `_runtime` to `None`.

**Implementation reference:** [src/swerex/deployment/local.py:52-56]()

Sources: [src/swerex/deployment/local.py:43-63]()

## Runtime Access

The `runtime` property returns the `LocalRuntime` instance. Access before calling `start()` raises `DeploymentNotStartedError`.

**Property behavior:**
- **Before `start()`**: Raises `DeploymentNotStartedError`
- **After `start()`**: Returns `LocalRuntime` instance
- **After `stop()`**: Raises `DeploymentNotStartedError`

**Implementation reference:** [src/swerex/deployment/local.py:64-73]()

Sources: [src/swerex/deployment/local.py:64-73]()

## Hook Support

The `add_hook()` method delegates to `CombinedDeploymentHook._hooks` for extensibility. Hook types and lifecycle are documented in [Deployment Abstraction](2.2).

**Implementation reference:** [src/swerex/deployment/local.py:36-37]()

Sources: [src/swerex/deployment/local.py:36-37]()

## Complete Workflow Example

**Complete Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant LDC as "LocalDeploymentConfig"
    participant LD as "LocalDeployment"
    participant LR as "LocalRuntime"
    participant BS as "BashSession"
    
    Client->>LDC: "LocalDeploymentConfig()"
    LDC->>Client: config instance
    Client->>LDC: "config.get_deployment()"
    LDC->>LD: "LocalDeployment.from_config(config)"
    LD->>Client: deployment instance
    
    Client->>LD: "await start()"
    LD->>LR: "LocalRuntime(logger)"
    LR->>LD: runtime instance
    LD->>Client: return
    
    Client->>LD: "await is_alive()"
    LD->>LR: "await is_alive()"
    LR->>LD: "IsAliveResponse(is_alive=True)"
    LD->>Client: "IsAliveResponse"
    
    Client->>LD: "deployment.runtime"
    LD->>Client: "LocalRuntime instance"
    
    Client->>LR: "await create_session(CreateBashSessionRequest())"
    LR->>BS: "BashSession.start()"
    BS->>LR: session created
    LR->>Client: "CreateBashSessionResponse"
    
    Client->>LR: "await run_in_session(BashAction(command='ls'))"
    LR->>BS: execute command
    BS->>LR: output
    LR->>Client: "BashObservation"
    
    Client->>LD: "await stop()"
    LD->>LR: "await close()"
    LR->>BS: terminate sessions
    BS->>LR: closed
    LR->>LD: closed
    LD->>Client: return
```

Sources: [src/swerex/deployment/local.py:17-73](), [src/swerex/deployment/config.py:9-20]()

## Comparison with Other Deployment Types

**Deployment Type Comparison**

| Feature | LocalDeployment | DockerDeployment | ModalDeployment | FargateDeployment |
|---------|-----------------|------------------|-----------------|-------------------|
| **Runtime Type** | `LocalRuntime` | `LocalRuntime` | `RemoteRuntime` | `RemoteRuntime` |
| **Isolation** | None | Container | Modal Sandbox | AWS Fargate Task |
| **Config Fields** | 0 | 13 | 6 | 8 |
| **Startup Overhead** | None | Image pull + container start | Sandbox provisioning | Task provisioning |
| **Infrastructure** | Host machine | Docker/Podman | Modal cloud | AWS ECS |
| **Use Case** | Development/testing | Isolated local execution | Parallel cloud execution | AWS-native execution |

Sources: [src/swerex/deployment/config.py:9-157]()

## Use Cases

**Appropriate for:**
- Development/debugging when isolation is unnecessary
- Testing on host machine with existing dependencies
- Minimal-overhead execution scenarios
- Environments without container runtime

**Not suitable for:**
- Production workloads requiring isolation
- Reproducible builds with specific dependencies
- Parallel execution across multiple machines
- Security-sensitive contexts

Sources: [src/swerex/deployment/local.py:24-27](), [src/swerex/deployment/config.py:9-20]()

## Implementation Details

The LocalDeployment class is remarkably simple, consisting of:

1. A constructor that initializes the configuration and hooks
2. Methods to start and stop the runtime
3. A property to access the runtime
4. Utility methods like `is_alive()` and `add_hook()`

This simplicity makes it an excellent reference implementation for understanding the deployment abstraction in SWE-ReX.

Sources: [src/swerex/deployment/local.py:17-73]()

## Summary

Local Deployment provides the simplest way to use SWE-ReX, running commands directly on the host system without any isolation or configuration needs. It implements the same interface as other deployment types, allowing you to switch between local and other deployment methods with minimal code changes.

---

# Page: Modal Deployment

# Modal Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [src/swerex/deployment/modal.py](src/swerex/deployment/modal.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



## Purpose and Scope

This document covers the Modal Deployment system in SWE-ReX, which enables running sandboxed code execution environments on [Modal](https://modal.com), a cloud platform for running containerized applications. Modal Deployment allows AI agents to execute commands in an isolated cloud environment without requiring local Docker installation or management.

For information about other deployment options, see [Docker Deployment](#3.1), [Local Deployment](#3.2), [Fargate Deployment](#3.4), or [Remote Deployment](#3.5).

Sources: [src/swerex/deployment/modal.py:111-262]()

## Architecture Overview

Modal Deployment is implemented as a subclass of `AbstractDeployment` that manages a server running on Modal's infrastructure. It creates a sandbox on Modal's platform, which runs a SWE-ReX server inside it, and then connects to that server using `RemoteRuntime`.

### Modal Deployment Architecture

```mermaid
graph TD
    subgraph "Client Side"
        Config["ModalDeploymentConfig"]
        Deploy["ModalDeployment"]
        Client["Client Code"]
    end

    subgraph "Modal Cloud"
        Sandbox["modal.Sandbox"]
        Image["modal.Image"]
        Server["SWE-ReX Server"]
    end

    Client -->|"uses"| Config
    Config -->|"creates"| Deploy
    Deploy -->|"creates"| Sandbox
    Image -->|"used by"| Sandbox
    Sandbox -->|"runs"| Server
    Deploy -->|"connects to"| Server
    Deploy -->|"controls"| Runtime["RemoteRuntime"]
    Runtime -->|"communicates with"| Server
```

Sources: [src/swerex/deployment/modal.py:111-262](), [src/swerex/deployment/config.py:85-122]()

## Configuration Options

The Modal Deployment is configured through `ModalDeploymentConfig`. Here are the key configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | `str` or `PurePath` | `"python:3.11"` | The image to use for the deployment. Can be a Docker image name, path to a Dockerfile, or a Modal Image object. |
| `startup_timeout` | `float` | `180.0` | Maximum time (in seconds) to wait for the runtime to start. |
| `runtime_timeout` | `float` | `60.0` | Default timeout for all runtime requests. |
| `deployment_timeout` | `float` | `1800.0` | Maximum lifetime for the deployment (30 minutes). |
| `modal_sandbox_kwargs` | `dict` | `{}` | Additional arguments to pass to `modal.Sandbox.create` |
| `install_pipx` | `bool` | `True` | Whether to install pipx in the container to enable fallback installation of SWE-ReX. |

Sources: [src/swerex/deployment/config.py:85-122]()

## Deployment Lifecycle

### Initialization and Startup

The deployment lifecycle begins with creation of a `ModalDeployment` instance, which builds an image but doesn't start the deployment until `start()` is called. The startup process:

1. Generates an authentication token
2. Creates a Modal sandbox running the SWE-ReX server
3. Establishes a tunnel to the server
4. Initializes a `RemoteRuntime` to communicate with the server
5. Verifies the server is alive and responsive

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Deploy as "ModalDeployment"
    participant ImageBuilder as "_ImageBuilder"
    participant Modal as "Modal Platform"
    participant Server as "SWE-ReX Server"
    participant Runtime as "RemoteRuntime"

    Client->>Deploy: from_config(modalConfig)
    Deploy->>ImageBuilder: auto(image)
    ImageBuilder-->>Deploy: modal.Image
    
    Client->>Deploy: start()
    Deploy->>Deploy: _get_token()
    Deploy->>Modal: Sandbox.create(...)
    Modal-->>Deploy: sandbox
    Deploy->>Modal: tunnels()[port]
    Modal-->>Deploy: tunnel
    Deploy->>Runtime: new RemoteRuntime(tunnel.url, token)
    Deploy->>Deploy: _wait_until_alive()
    Deploy->>Runtime: is_alive()
    Runtime->>Server: HTTP request
    Server-->>Runtime: Response
    Runtime-->>Deploy: IsAliveResponse
    Deploy-->>Client: (Deployment ready)
```

Sources: [src/swerex/deployment/modal.py:208-242]()

### Image Building

Modal Deployment uses the `_ImageBuilder` class to prepare execution environments. It supports building images from multiple sources:

```mermaid
graph TD
    subgraph "_ImageBuilder Methods"
        Auto["auto()"]
        FromFile["from_file()"]
        FromRegistry["from_registry()"]
        FromECR["from_ecr()"]
        EnsurePipx["ensure_pipx_installed()"]
    end

    Auto -->|"PurePath"| FromFile
    Auto -->|"ECR URL"| FromECR
    Auto -->|"Docker image"| FromRegistry
    Auto -->|"Optional"| EnsurePipx
    
    FromFile -->|"creates"| ModalImage["modal.Image"]
    FromRegistry -->|"creates"| ModalImage
    FromECR -->|"creates"| ModalImage
    EnsurePipx -->|"modifies"| ModalImage
```

The image builder performs these steps:
1. Identifies the type of image specification
2. Builds a Modal image from the appropriate source
3. Optionally installs pipx for SWE-ReX fallback installation
4. Returns the prepared Modal image

Sources: [src/swerex/deployment/modal.py:32-108]()

### Stopping the Deployment

When finished, the `stop()` method:
1. Closes the RemoteRuntime connection
2. Terminates the Modal sandbox
3. Cleans up resources

Sources: [src/swerex/deployment/modal.py:243-252]()

## Usage Examples

Here's a basic example of using the Modal deployment:

```python
from swerex.deployment.config import ModalDeploymentConfig
from swerex.deployment.config import get_deployment

# Create configuration
config = ModalDeploymentConfig(
    image="python:3.11",
    startup_timeout=180.0,
    runtime_timeout=60.0
)

# Create and start the deployment
deployment = get_deployment(config)
await deployment.start()

# Use the runtime for command execution
runtime = deployment.runtime
response = await runtime.execute("ls -la")

# Clean up when done
await deployment.stop()
```

Sources: [src/swerex/deployment/config.py:119-122](), [src/swerex/deployment/modal.py:253-284]()

## Advanced Features

### Authentication and Security

Modal Deployment automatically:
1. Generates a random authentication token for each deployment
2. Establishes a secure tunnel to the Modal sandbox
3. Uses the token for all communications with the SWE-ReX server

Sources: [src/swerex/deployment/modal.py:169-170](), [src/swerex/deployment/modal.py:235-236]()

### Monitoring and Debugging

Modal provides tools for monitoring deployments:

1. The `get_modal_log_url()` method returns a URL to view deployment logs in the Modal web interface
2. The deployment stores references to the underlying Modal objects (app, sandbox) for debugging
3. The system validates that the deployment is alive and reports detailed error information if issues occur

Sources: [src/swerex/deployment/modal.py:200-206](), [src/swerex/deployment/modal.py:172-187]()

### Hooks

The Modal deployment supports hooks that can be added to extend its functionality:

```mermaid
graph TD
    Deploy["ModalDeployment"]
    Combined["CombinedDeploymentHook"]
    Hook1["DeploymentHook 1"]
    Hook2["DeploymentHook 2"]
    
    Deploy -->|"contains"| Combined
    Combined -->|"contains"| Hook1
    Combined -->|"contains"| Hook2
    Deploy -->|"calls"| OnStep["hook.on_custom_step()"]
```

Hooks allow for custom behavior during deployment lifecycle events, such as logging, monitoring, or additional setup/teardown tasks.

Sources: [src/swerex/deployment/modal.py:155-156](), [src/swerex/deployment/modal.py:213-214](), [src/swerex/deployment/modal.py:234-235]()

## Implementation Details

### Modal-Specific Considerations

1. **Image Preparation**: Modal requires specific image preparation strategies different from Docker deployments.
2. **API Token Handling**: Uses Modal's internal authentication mechanism.
3. **Sandbox Management**: Creates and manages Modal sandboxes with appropriate lifecycle handling.
4. **Tunneling**: Uses Modal's tunneling feature to expose the SWE-ReX server.

Sources: [src/swerex/deployment/modal.py:140-153](), [src/swerex/deployment/modal.py:216-226]()

### SWE-ReX Server Command

The deployment starts the SWE-ReX server in the Modal sandbox using this command structure:

```
swerex-server --port {port} --auth-token {token} || pipx run swe-rex --port {port} --auth-token {token}
```

This command attempts to use an installed version of SWE-ReX first, falling back to using pipx if needed.

Sources: [src/swerex/deployment/modal.py:193-198]()

## Relationship to Other Components

Modal Deployment is one of several deployment options in SWE-ReX. It:

1. Implements the `AbstractDeployment` interface like other deployment types
2. Uses `RemoteRuntime` to communicate with the server (same as Docker and Fargate deployments)
3. Can be instantiated from a configuration object via `get_deployment()`
4. Manages the deployment lifecycle (start/stop) while the runtime handles command execution

Sources: [src/swerex/deployment/modal.py:111-112](), [src/swerex/deployment/modal.py:158-167](), [src/swerex/deployment/config.py:119-122]()

---

# Page: Fargate Deployment

# Fargate Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [src/swerex/deployment/fargate.py](src/swerex/deployment/fargate.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



## Purpose and Scope

This document describes SWE-ReX's AWS Fargate deployment system, which enables execution of code in containers running on AWS Fargate. The Fargate deployment provides a serverless option for running SWE-ReX environments without managing servers or clusters, offering scalability and isolation for executing commands in the cloud.

For information about other deployment options, see [Docker Deployment](#3.1), [Local Deployment](#3.2), [Modal Deployment](#3.3), or [Remote Deployment](#3.5).

Sources: [src/swerex/deployment/fargate.py:1-186]()

## Architecture Overview

The Fargate deployment system follows SWE-ReX's abstract deployment pattern where a deployment class manages a runtime instance. In this case, `FargateDeployment` manages a `RemoteRuntime` that connects to a SWE-ReX server running in an AWS Fargate container.

### Fargate Deployment in SWE-ReX

```mermaid
classDiagram
    class AbstractDeployment {
        <<abstract>>
        +start()
        +stop()
        +is_alive()
        +runtime()
        +add_hook()
    }
    
    class FargateDeployment {
        -_config: FargateDeploymentConfig
        -_runtime: RemoteRuntime
        -_cluster_arn: str
        -_execution_role_arn: str
        -_task_definition: dict
        -_vpc_id: str
        -_subnet_id: str
        -_task_arn: str
        -_security_group_id: str
        -_container_name: str
        +__init__(kwargs)
        +start()
        +stop()
        +is_alive()
        +runtime()
        -_init_aws()
        -_get_container_name()
        -_get_command()
        -_get_token()
        -_wait_until_alive()
    }
    
    class AbstractRuntime {
        <<abstract>>
        +is_alive()
        +create_session()
        +run_in_session()
        +close_session()
        +execute()
        +read_file()
        +write_file()
        +upload()
        +close()
    }
    
    class RemoteRuntime {
        -_host: str
        -_port: int
        -_auth_token: str
        +is_alive()
        +create_session()
        +run_in_session()
        +close_session()
        +execute()
        +read_file()
        +write_file()
        +upload()
        +close()
    }
    
    class FargateDeploymentConfig {
        +image: str
        +port: int
        +cluster_name: str
        +execution_role_prefix: str
        +task_definition_prefix: str
        +log_group: str
        +security_group_prefix: str
        +fargate_args: dict
        +container_timeout: float
        +runtime_timeout: float
        +get_deployment()
    }
    
    AbstractDeployment <|-- FargateDeployment
    AbstractRuntime <|-- RemoteRuntime
    FargateDeployment --> RemoteRuntime : manages
    FargateDeployment --> FargateDeploymentConfig : uses
```

Sources: [src/swerex/deployment/fargate.py:31-186](), [src/swerex/deployment/config.py:125-147]()

### AWS Resource Management

```mermaid
graph TD
    subgraph "Fargate Deployment System"
        FargateDeployment["FargateDeployment"]
        RemoteRuntime["RemoteRuntime"]
    end

    subgraph "AWS Resources"
        ECSCluster["ECS Cluster\n(cluster_name)"]
        TaskDefinition["Task Definition\n(task_definition_prefix)"]
        ExecutionRole["IAM Execution Role\n(execution_role_arn)"]
        SecurityGroup["Security Group\n(security_group_prefix)"]
        FargateTask["Fargate Task\n(task_arn)"]
        LogGroup["CloudWatch Log Group\n(log_group)"]
        DefaultVPC["Default VPC\n(vpc_id)"]
        DefaultSubnet["Default Subnet\n(subnet_id)"]
    end

    FargateDeployment -->|"_init_aws()"| ECSCluster
    FargateDeployment -->|"_init_aws()"| TaskDefinition
    FargateDeployment -->|"_init_aws()"| ExecutionRole
    FargateDeployment -->|"_init_aws()"| SecurityGroup
    FargateDeployment -->|"run_fargate_task()"| FargateTask
    FargateDeployment -->|"get_default_vpc_and_subnet()"| DefaultVPC
    FargateDeployment -->|"get_default_vpc_and_subnet()"| DefaultSubnet

    FargateTask -->|"logs to"| LogGroup
    FargateTask -->|"runs in"| DefaultSubnet
    SecurityGroup -->|"allows traffic on"| Port["Specified Port\n(port)"]

    FargateTask -->|"runs"| Container["Container\n(container_name)"]
    Container -->|"runs"| Server["SWE-ReX Server"]
    Server -->|"exposes"| API["REST API"]

    RemoteRuntime -->|"connects to"| API
```

Sources: [src/swerex/deployment/fargate.py:60-76](), [src/swerex/utils/aws.py]()

## Configuration

The `FargateDeployment` is configured using the `FargateDeploymentConfig` class, which defines parameters for creating and managing AWS Fargate resources.

### FargateDeploymentConfig Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | str | "python:3.11" | Docker image to use for the container |
| `port` | int | 8880 | Port that the container will expose for the API |
| `cluster_name` | str | "swe-rex-cluster" | Name of the ECS cluster |
| `execution_role_prefix` | str | "swe-rex-execution-role" | Prefix for the IAM execution role |
| `task_definition_prefix` | str | "swe-rex-task" | Prefix for the ECS task definition |
| `log_group` | str \| None | "/ecs/swe-rex-deployment" | CloudWatch log group for container logs |
| `security_group_prefix` | str | "swe-rex-deployment-sg" | Prefix for the security group |
| `fargate_args` | dict[str, str] | {} | Additional arguments for Fargate task creation |
| `container_timeout` | float | 60 * 15 (15 minutes) | Timeout for container operations |
| `runtime_timeout` | float | 60 | Timeout for runtime operations |

Sources: [src/swerex/deployment/config.py:125-147]()

## Lifecycle Management

The `FargateDeployment` class handles the lifecycle of AWS Fargate containers, from initialization to termination.

### Startup and Shutdown Sequence

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant FargateConfig as "FargateDeploymentConfig"
    participant FargateDeploy as "FargateDeployment"
    participant AWS as "AWS Services"
    participant Container as "Fargate Container"
    participant RemoteRT as "RemoteRuntime"
    
    Client->>FargateConfig: create config
    Client->>FargateConfig: get_deployment()
    FargateConfig->>FargateDeploy: from_config()
    
    Client->>FargateDeploy: start()
    activate FargateDeploy
    
    FargateDeploy->>FargateDeploy: _init_aws()
    FargateDeploy->>AWS: get_cluster_arn()
    AWS-->>FargateDeploy: cluster_arn
    FargateDeploy->>AWS: get_execution_role_arn()
    AWS-->>FargateDeploy: execution_role_arn
    FargateDeploy->>AWS: get_task_definition()
    AWS-->>FargateDeploy: task_definition
    FargateDeploy->>AWS: get_default_vpc_and_subnet()
    AWS-->>FargateDeploy: vpc_id, subnet_id
    FargateDeploy->>AWS: get_security_group()
    AWS-->>FargateDeploy: security_group_id
    
    FargateDeploy->>FargateDeploy: _get_token()
    FargateDeploy->>FargateDeploy: _get_command(token)
    FargateDeploy->>AWS: run_fargate_task()
    AWS-->>FargateDeploy: task_arn
    
    FargateDeploy->>AWS: wait for task running
    AWS-->>FargateDeploy: task running
    
    FargateDeploy->>AWS: get_public_ip()
    AWS-->>FargateDeploy: public_ip
    
    FargateDeploy->>RemoteRT: create(host=public_ip, port=config.port, auth_token=token)
    FargateDeploy->>FargateDeploy: _wait_until_alive()
    FargateDeploy->>RemoteRT: is_alive()
    RemoteRT->>Container: HTTP request
    Container-->>RemoteRT: HTTP response
    RemoteRT-->>FargateDeploy: IsAliveResponse
    
    FargateDeploy-->>Client: started
    deactivate FargateDeploy
    
    note over Client, RemoteRT: Runtime operations (execute, create_session, etc.)
    
    Client->>FargateDeploy: stop()
    activate FargateDeploy
    FargateDeploy->>RemoteRT: close()
    FargateDeploy->>AWS: stop_task()
    AWS-->>FargateDeploy: task stopped
    FargateDeploy-->>Client: stopped
    deactivate FargateDeploy
```

Sources: [src/swerex/deployment/fargate.py:104-172]()

## Implementation Details

### AWS Resource Initialization

The `_init_aws()` method initializes all AWS resources needed for the Fargate deployment:

1. Creates or retrieves an ECS cluster
2. Creates or retrieves an IAM execution role
3. Creates or retrieves a task definition
4. Gets the default VPC and subnet
5. Creates or retrieves a security group

Sources: [src/swerex/deployment/fargate.py:60-76]()

### Deployment Startup

The `start()` method performs the following steps:

1. Initializes AWS resources via `_init_aws()`
2. Generates a unique authentication token
3. Builds the command that will run in the container
4. Launches a Fargate task
5. Waits for the task to start running
6. Gets the public IP address of the task
7. Creates a `RemoteRuntime` that connects to the container
8. Waits for the runtime to become ready

Sources: [src/swerex/deployment/fargate.py:123-162]()

### Container Command

The container runs a command that either:

1. Directly starts the SWE-ReX server if it's available in the container, or
2. Falls back to installing SWE-ReX via pipx and then running the server

The command includes timeout management and authentication token configuration.

Sources: [src/swerex/deployment/fargate.py:105-118]()

### Health Checking

The `is_alive()` method verifies both:

1. If the Fargate task is still running via AWS API
2. If the SWE-ReX server inside the container is responsive

This dual-layer health check ensures both the container and the application inside it are functioning correctly.

Sources: [src/swerex/deployment/fargate.py:84-100]()

### Deployment Shutdown

The `stop()` method:

1. Closes the `RemoteRuntime` connection
2. Stops the Fargate task via the AWS API
3. Cleans up internal references

Sources: [src/swerex/deployment/fargate.py:164-172]()

## Usage Example

Here's how to use Fargate Deployment in your code:

```python
from swerex.deployment.config import FargateDeploymentConfig
from swerex import get_deployment

# Create a deployment config
config = FargateDeploymentConfig(
    image="python:3.11",
    port=8880,
    cluster_name="my-cluster",
    log_group="/ecs/my-deployment",
    container_timeout=1800.0  # 30 minutes
)

# Get the deployment
deployment = get_deployment(config)

# Start the deployment
await deployment.start()

# Use the runtime
runtime = deployment.runtime
bash_result = await runtime.execute("echo 'Hello from Fargate'")
print(bash_result.stdout)  # Prints: Hello from Fargate

# Stop the deployment when done
await deployment.stop()
```

Sources: [src/swerex/deployment/config.py:144-147](), [src/swerex/deployment/fargate.py:176-185]()

## AWS Integration

### Required AWS Permissions

To use Fargate deployment, your AWS credentials must have permissions for:

- Amazon ECS (Elastic Container Service)
- IAM (Identity and Access Management)
- EC2 (for VPC, subnet, and security group management)
- CloudWatch Logs (if logging is enabled)

### Logging and Monitoring

If a log group is specified, the container's output will be sent to CloudWatch Logs. The deployment logs the CloudWatch Logs URL so you can monitor the container's output.

```
INFO:rex-deploy:Monitor logs at: https://console.aws.amazon.com/cloudwatch/home?region=...
```

Sources: [src/swerex/deployment/fargate.py:147-156]()

## Troubleshooting

### Common Issues

1. **AWS Credentials**: Ensure your AWS credentials are properly configured
2. **Permissions**: Make sure your IAM user has sufficient permissions for ECS, IAM, EC2, etc.
3. **Network Issues**: The default VPC must be accessible and allow outbound traffic
4. **Container Errors**: Check CloudWatch logs for details about container startup failures
5. **Timeouts**: Container startup or runtime operations may time out if the settings are too restrictive

### Monitoring Container Status

- Use the CloudWatch Logs URL provided in the deployment logs
- Check the task status in the ECS console
- Verify the runtime is responding with `await deployment.is_alive()`

Sources: [src/swerex/deployment/fargate.py:84-100](), [src/swerex/deployment/fargate.py:147-156]()

---

# Page: Daytona Deployment

# Daytona Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/__init__.py](src/swerex/deployment/__init__.py)
- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [src/swerex/deployment/daytona.py](src/swerex/deployment/daytona.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)
- [tests/test_get_deployment.py](tests/test_get_deployment.py)

</details>



## Purpose and Scope

This document describes the `DaytonaDeployment` system, which enables SWE-ReX to provision and manage runtime environments in Daytona workspace sandboxes. Daytona provides cloud-based development environments that can be programmatically created and managed via the Daytona SDK.

For information about other deployment types, see:
- Docker containerized deployment: [Docker Deployment](#4.2)
- Serverless cloud execution: [Modal Deployment](#4.4)
- AWS container orchestration: [Fargate Deployment](#4.5)
- Direct connection to existing servers: [Remote Deployment](#4.7)

For the general deployment abstraction and factory pattern, see [Deployment Configuration](#4.1).

## Overview

`DaytonaDeployment` provisions a remote execution environment by creating a Daytona sandbox, starting the SWE-ReX FastAPI server inside it, and exposing it via a preview link. Like other cloud deployments (Modal, Fargate), it uses `RemoteRuntime` to communicate with the server over HTTP, enabling distributed execution of AI agents.

The deployment leverages the Daytona SDK to:
1. Create sandboxes from Docker images
2. Execute long-running processes in managed sessions
3. Access the sandbox via preview links (URLs)
4. Clean up resources on termination

**Key Characteristics:**
- **Runtime Type**: `RemoteRuntime` (HTTP-based communication)
- **Isolation**: Daytona workspace sandbox
- **Use Case**: Cloud-based development environments with session management
- **Infrastructure**: Managed by Daytona platform

Sources: [src/swerex/deployment/daytona.py:1-171](), [src/swerex/deployment/config.py:198-212]()

## Configuration Model

### DaytonaDeploymentConfig

The configuration is defined as a Pydantic model with the following fields:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `api_key` | `str` | `""` | Daytona API key for authentication |
| `target` | `str` | `"us"` | Target region (us, eu, etc.) |
| `port` | `int` | `8000` | Port to expose for the SWE-ReX server |
| `container_timeout` | `float` | `900` (15 min) | Timeout for the container startup |
| `runtime_timeout` | `float` | `60` | Timeout for runtime health checks |
| `image` | `str` | `"python:3.11"` | Docker image to use for the sandbox |

The configuration follows the discriminated union pattern with `type: Literal["daytona"]` for factory-based instantiation.

**Example Configuration:**
```python
config = DaytonaDeploymentConfig(
    api_key="your-api-key",
    target="us",
    image="python:3.11",
    port=8000,
)
deployment = get_deployment(config)
```

Sources: [src/swerex/deployment/config.py:198-212]()

## Architecture

### Daytona Deployment in System Hierarchy

```mermaid
graph TB
    subgraph "Client Layer"
        Agent["AI Agent Code"]
    end
    
    subgraph "Deployment Factory"
        Factory["get_deployment()"]
        Config["DaytonaDeploymentConfig"]
    end
    
    subgraph "DaytonaDeployment"
        DD["DaytonaDeployment"]
        DaytonaSDK["Daytona SDK"]
        Sandbox["Daytona Sandbox"]
        Session["Process Session"]
    end
    
    subgraph "Runtime Layer"
        RR["RemoteRuntime"]
        AIOHTTP["aiohttp.ClientSession"]
    end
    
    subgraph "Remote Server"
        Server["FastAPI Server<br/>(in sandbox)"]
        LR["LocalRuntime"]
        BS["BashSession"]
    end
    
    subgraph "Daytona Infrastructure"
        Cloud["Daytona Cloud<br/>Workspace Sandbox"]
    end
    
    Agent --> Factory
    Config --> Factory
    Factory --> DD
    DD --> DaytonaSDK
    DaytonaSDK --> Sandbox
    DD --> Session
    Session --> Server
    DD --> RR
    RR --> AIOHTTP
    AIOHTTP -.HTTP.-> Server
    Server --> LR
    LR --> BS
    
    Sandbox -.runs in.-> Cloud
    Server -.runs in.-> Sandbox
    
    style DD fill:#e0f2f1
    style RR fill:#ffe1e1
    style Server fill:#fff4e1
    style Sandbox fill:#f3e5f5
```

Sources: [src/swerex/deployment/daytona.py:25-171](), [src/swerex/deployment/config.py:198-212]()

### Component Relationships

```mermaid
graph LR
    subgraph "DaytonaDeployment Class"
        Init["__init__()"]
        Start["start()"]
        Stop["stop()"]
        IsAlive["is_alive()"]
        Runtime["runtime property"]
    end
    
    subgraph "Internal State"
        Config["_config:<br/>DaytonaDeploymentConfig"]
        RT["_runtime:<br/>RemoteRuntime"]
        SB["_sandbox:<br/>Sandbox object"]
        DT["_daytona:<br/>Daytona client"]
        Token["_auth_token:<br/>UUID string"]
    end
    
    subgraph "SDK Operations"
        InitDT["_init_daytona()"]
        GetToken["_get_token()"]
        GetCmd["_get_command()"]
        Wait["_wait_until_alive()"]
    end
    
    Init --> Config
    Start --> InitDT
    InitDT --> DT
    Start --> GetToken
    GetToken --> Token
    Start --> GetCmd
    Start --> SB
    Start --> RT
    Start --> Wait
    Stop --> RT
    Stop --> SB
    IsAlive --> RT
    IsAlive --> SB
    Runtime --> RT
    
    style Start fill:#e8f5e9
    style Stop fill:#ffebee
    style IsAlive fill:#e3f2fd
```

Sources: [src/swerex/deployment/daytona.py:26-171]()

## Deployment Lifecycle

### Startup Sequence

```mermaid
sequenceDiagram
    actor Agent as AI Agent
    participant DD as DaytonaDeployment
    participant SDK as Daytona SDK
    participant Sandbox as Daytona Sandbox
    participant Server as FastAPI Server
    participant RR as RemoteRuntime
    
    Note over Agent,RR: Initialization Phase
    Agent->>DD: start()
    DD->>DD: _init_daytona()
    DD->>SDK: Initialize with api_key, target
    
    Note over Agent,RR: Sandbox Creation
    DD->>SDK: create(CreateSandboxFromImageParams)
    SDK->>Sandbox: Provision sandbox with image
    Sandbox-->>DD: Sandbox object + ID
    DD->>DD: _get_token() → UUID
    
    Note over Agent,RR: Server Startup
    DD->>DD: _get_command(token)
    DD->>Sandbox: process.create_session(session_id)
    DD->>Sandbox: process.execute_session_command(command, runAsync=True)
    Sandbox->>Server: Start "swerex-remote --port 8000 --auth-token UUID"
    Sandbox-->>DD: get_preview_link(port)
    
    Note over Agent,RR: Runtime Connection
    DD->>RR: RemoteRuntime(host=preview_link, auth_token=UUID)
    DD->>DD: _wait_until_alive(timeout=60)
    loop Health Checks
        DD->>RR: is_alive()
        RR->>Server: GET /is_alive
        Server-->>RR: IsAliveResponse
        RR-->>DD: Response
    end
    
    DD-->>Agent: Deployment ready
```

**Startup Steps:**

1. **Daytona Initialization** [daytona.py:48-51](): Creates `Daytona` client with `DaytonaConfig(api_key, target)`

2. **Sandbox Creation** [daytona.py:103-110](): 
   - Creates `CreateSandboxFromImageParams` with specified image
   - Calls `self._daytona.create(params)` to provision sandbox
   - Stores sandbox object and ID

3. **Authentication Token Generation** [daytona.py:53-55]():
   - Generates UUID via `str(uuid.uuid4())`
   - Used for server authentication

4. **Server Command Construction** [daytona.py:57-69]():
   - Primary: `swerex-remote --port {port} --auth-token {token}`
   - Fallback: Install via apt/pipx if swerex-remote not found
   - Wraps in `timeout {container_timeout}s bash -c '...'`

5. **Server Execution** [daytona.py:119-130]():
   - Creates process session with unique ID
   - Executes command asynchronously via `SessionExecuteRequest(command, runAsync=True)`
   - Checks exit code for immediate failures

6. **Runtime Connection** [daytona.py:132-140]():
   - Gets preview link URL from sandbox
   - Creates `RemoteRuntime(host=preview_link, port=None, auth_token=auth_token)`
   - Waits up to `runtime_timeout` seconds for server to respond

Sources: [src/swerex/deployment/daytona.py:97-141]()

### Command Execution Flow

Once deployed, commands flow through the standard RemoteRuntime pattern:

```mermaid
sequenceDiagram
    actor Agent as AI Agent
    participant RR as RemoteRuntime
    participant HTTP as aiohttp Client
    participant Server as FastAPI Server<br/>(in Daytona)
    participant LR as LocalRuntime
    participant BS as BashSession
    
    Agent->>RR: run_in_session(BashAction)
    RR->>HTTP: POST /run_in_session<br/>X-API-Key: UUID
    HTTP->>Server: HTTP Request
    Server->>Server: Verify auth token
    Server->>LR: Delegate to LocalRuntime
    LR->>BS: Execute in BashSession
    BS->>BS: pexpect command execution
    BS-->>LR: BashObservation
    LR-->>Server: JSON response
    Server-->>HTTP: HTTP 200 + JSON
    HTTP-->>RR: Response
    RR-->>Agent: BashObservation
```

Sources: [src/swerex/deployment/daytona.py:25-171](), [src/swerex/runtime/remote.py]() (referenced but not provided)

### Shutdown Sequence

```mermaid
sequenceDiagram
    actor Agent as AI Agent
    participant DD as DaytonaDeployment
    participant RR as RemoteRuntime
    participant SDK as Daytona SDK
    participant Sandbox as Daytona Sandbox
    
    Agent->>DD: stop()
    
    Note over DD,RR: Runtime Cleanup
    alt Runtime exists
        DD->>RR: close()
        RR->>RR: Close aiohttp session
        DD->>DD: self._runtime = None
    end
    
    Note over DD,Sandbox: Sandbox Cleanup
    alt Sandbox exists
        DD->>SDK: delete(sandbox)
        SDK->>Sandbox: Terminate sandbox
        Sandbox-->>SDK: Deletion confirmed
        DD->>DD: Clear _sandbox, _sandbox_id, _auth_token
    end
    
    DD-->>Agent: Cleanup complete
```

**Shutdown Steps:**

1. **Runtime Closure** [daytona.py:144-146]():
   - Calls `await self._runtime.close()` if runtime exists
   - Sets `self._runtime = None`

2. **Sandbox Deletion** [daytona.py:148-154]():
   - Calls `self._daytona.delete(self._sandbox)`
   - Logs success or errors
   - Clears sandbox references

3. **State Reset** [daytona.py:156-158]():
   - Nullifies `_sandbox`, `_sandbox_id`, `_auth_token`

Sources: [src/swerex/deployment/daytona.py:142-159]()

## Implementation Details

### Server Command Generation

The `_get_command()` method generates a robust startup command with fallback mechanisms:

```mermaid
graph TB
    Start["_get_command(token)"]
    Primary["Primary Command:<br/>swerex-remote --port PORT --auth-token TOKEN"]
    Fallback["Fallback Commands:<br/>1. apt-get update<br/>2. apt-get install pipx<br/>3. pipx ensurepath<br/>4. pipx run swe-rex ..."]
    Timeout["Wrap in timeout:<br/>timeout CONTAINER_TIMEOUT bash -c '...'"]
    Return["Return full command string"]
    
    Start --> Primary
    Primary --> Fallback
    Fallback --> Timeout
    Timeout --> Return
    
    style Primary fill:#e8f5e9
    style Fallback fill:#fff3e0
    style Timeout fill:#e3f2fd
```

**Command Structure** [daytona.py:57-69]():
- **Primary**: Assumes `swerex-remote` is pre-installed in the image
- **Fallback**: Installs swerex via pipx if primary fails (using `||` operator)
- **Timeout**: Wraps entire command in `timeout {container_timeout}s` to prevent hanging

Sources: [src/swerex/deployment/daytona.py:57-69]()

### Health Check Mechanism

The `is_alive()` method performs dual verification:

| Check | Purpose | Implementation |
|-------|---------|----------------|
| **Sandbox Verification** | Ensure workspace is active | `self._sandbox.process.list_sessions()` must return sessions |
| **Runtime Health** | Verify server responds | Delegates to `self._runtime.is_alive()` |

**Error Conditions** [daytona.py:71-91]():
- Raises `DeploymentNotStartedError` if runtime or sandbox is None
- Raises `RuntimeError` if workspace has no active sessions
- Raises `RuntimeError` if SDK calls fail

Sources: [src/swerex/deployment/daytona.py:71-91]()

### Session Management

Daytona uses persistent process sessions for long-running commands:

**Session Creation** [daytona.py:119-130]():
1. Generate unique session ID: `f"swerex-server-{uuid.uuid4().hex[:8]}"`
2. Create session: `self._sandbox.process.create_session(session_id)`
3. Execute command: `process.execute_session_command(session_id, SessionExecuteRequest(command, runAsync=True))`
4. Check immediate exit code for startup errors

This differs from one-off command execution by maintaining a persistent shell context.

Sources: [src/swerex/deployment/daytona.py:119-130]()

## Comparison with Other Cloud Deployments

| Feature | DaytonaDeployment | ModalDeployment | FargateDeployment |
|---------|-------------------|-----------------|-------------------|
| **Infrastructure** | Daytona workspace sandboxes | Modal serverless sandboxes | AWS ECS Fargate tasks |
| **SDK** | `daytona_sdk` | `modal` | `boto3` |
| **Image Source** | Docker image string | Docker image or `modal.Image` | ECR or Docker Hub |
| **Server Startup** | Process session + async exec | Modal function spawn | ECS task definition |
| **URL Access** | `sandbox.get_preview_link(port)` | Modal tunnel URL | Public IP + ALB |
| **Timeout Handling** | `timeout` command wrapper | Modal timeout config | ECS task timeout |
| **Session Management** | SDK process sessions | N/A (ephemeral) | N/A (container lifecycle) |
| **Cleanup** | `daytona.delete(sandbox)` | Sandbox auto-terminates | ECS stop task + cleanup |

**Key Distinguishing Feature**: Daytona's process session model allows multiple persistent shell contexts within the same sandbox, whereas Modal and Fargate typically provision ephemeral environments.

Sources: [src/swerex/deployment/daytona.py:1-171](), [src/swerex/deployment/modal.py]() (referenced), [src/swerex/deployment/fargate.py]() (referenced)

## Usage Example

### Basic Deployment

```python
from swerex.deployment.config import DaytonaDeploymentConfig
from swerex.deployment import get_deployment

# Create configuration
config = DaytonaDeploymentConfig(
    api_key="your-daytona-api-key",
    target="us",
    image="python:3.11",
    port=8000,
    container_timeout=900,  # 15 minutes
    runtime_timeout=60,
)

# Instantiate deployment
deployment = get_deployment(config)

# Start the deployment
await deployment.start()

# Use the runtime
runtime = deployment.runtime
result = await runtime.execute("echo 'Hello from Daytona!'")

# Cleanup
await deployment.stop()
```

### With Custom Image

```python
config = DaytonaDeploymentConfig(
    api_key="your-api-key",
    target="eu",
    image="ubuntu:22.04",
    port=8000,
)
deployment = get_deployment(config)
await deployment.start()
# ... use deployment
await deployment.stop()
```

Sources: [src/swerex/deployment/daytona.py:25-171](), [tests/test_get_deployment.py:45-47]()

## Testing

The deployment can be tested via the factory pattern:

```python
def test_get_daytona_deployment():
    deployment = get_deployment(DaytonaDeploymentConfig(image="test"))
    assert isinstance(deployment, DaytonaDeployment)
```

**Test Coverage** [tests/test_get_deployment.py:45-47]():
- Factory instantiation
- Type verification
- Configuration propagation

Sources: [tests/test_get_deployment.py:45-47]()

## Error Handling

### Common Exceptions

| Exception | Cause | Raised By |
|-----------|-------|-----------|
| `DeploymentNotStartedError` | `is_alive()` called before `start()` | [daytona.py:78]() |
| `RuntimeError` | Sandbox has no active sessions | [daytona.py:86]() |
| `RuntimeError` | SDK operation failure | [daytona.py:89]() |
| `RuntimeError` | Server startup failure (exit code != 0) | [daytona.py:130]() |
| `RuntimeError` | Runtime property accessed before start | [daytona.py:169]() |

### Error Recovery

- **Server Startup Failure** [daytona.py:126-130](): Automatically calls `await self.stop()` to clean up sandbox
- **SDK Errors** [daytona.py:154](): Logs error but continues cleanup to prevent resource leaks

Sources: [src/swerex/deployment/daytona.py:71-171]()

## Integration with Deployment Hooks

Like other deployments, `DaytonaDeployment` supports the hook system:

```python
deployment = DaytonaDeployment(api_key="...", target="us")
deployment.add_hook(my_custom_hook)
await deployment.start()
```

**Hook Support** [daytona.py:41-42]():
- Uses `CombinedDeploymentHook` for hook management
- Hooks can observe deployment lifecycle events

Sources: [src/swerex/deployment/daytona.py:37-42](), [src/swerex/deployment/hooks/abstract.py]() (referenced)

---

# Page: Remote Deployment

# Remote Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



## Purpose and Scope

`RemoteDeployment` provides a mechanism to connect SWE-ReX clients to pre-existing remote SWE-ReX servers without provisioning any infrastructure. Unlike other deployment types that create and manage their own execution environments (containers, VMs, or sandboxes), `RemoteDeployment` is a thin wrapper around `RemoteRuntime` that connects to an already-running server.

This deployment type is useful for scenarios where:
- A SWE-ReX server is already running on a remote machine
- You want to connect multiple agents to a single shared server
- You need to reuse an existing deployment without reprovisioning

For information about other deployment types that provision infrastructure, see [Deployment System](#4). For details on how `RemoteRuntime` communicates with servers, see [Remote Runtime](#3.2).

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

## Configuration

`RemoteDeploymentConfig` defines the parameters for connecting to a remote SWE-ReX server. The configuration is minimal since no infrastructure provisioning is required.

### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["remote"]` | `"remote"` | Discriminator for deployment type selection (do not change) |
| `auth_token` | `str` | Required | Authentication token for the remote server |
| `host` | `str` | `"http://127.0.0.1"` | Base URL of the remote server |
| `port` | `int \| None` | `None` | Port number for the remote server |
| `timeout` | `float` | `0.15` | Connection timeout in seconds |

### Configuration Structure

```mermaid
classDiagram
    class RemoteDeploymentConfig {
        +str type = "remote"
        +str auth_token
        +str host = "http://127.0.0.1"
        +int|None port = None
        +float timeout = 0.15
        +get_deployment() AbstractDeployment
    }
    
    class AbstractDeployment {
        <<abstract>>
        +start()
        +stop()
        +is_alive()
    }
    
    class RemoteDeployment {
        -RemoteDeploymentConfig _config
        -RemoteRuntime _runtime
        +start()
        +stop()
        +is_alive()
        +runtime() RemoteRuntime
    }
    
    RemoteDeploymentConfig --> RemoteDeployment : creates via get_deployment()
    RemoteDeployment ..|> AbstractDeployment : implements
```

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

## Architecture and Lifecycle

### Connection Architecture

`RemoteDeployment` acts as a wrapper that instantiates a `RemoteRuntime` pointing to an existing server. It does not provision, start, or stop any infrastructure.

```mermaid
graph TB
    subgraph "Client Process"
        Agent["AI Agent"]
        RD["RemoteDeployment"]
        RR["RemoteRuntime"]
    end
    
    subgraph "Pre-existing Server"
        FastAPI["FastAPI Server"]
        LR["LocalRuntime"]
        BS["BashSession(s)"]
    end
    
    Agent -->|"1. config.get_deployment()"| RD
    RD -->|"2. Creates"| RR
    RR -.->|"3. HTTP requests with X-API-Key"| FastAPI
    FastAPI -->|"4. Delegates to"| LR
    LR -->|"5. Manages"| BS
    
    Note1["Note: Server must already be running"]
    Note2["Note: No infrastructure provisioned"]
```

**Lifecycle Phases:**

1. **Instantiation:** `RemoteDeployment` is created with connection parameters
2. **Start:** Creates a `RemoteRuntime` instance pointing to `host:port` with `auth_token`
3. **Alive Check:** Queries the remote server's `/is_alive` endpoint
4. **Execution:** All runtime operations (sessions, commands, file ops) are proxied via HTTP
5. **Stop:** Closes the `RemoteRuntime` connection (does NOT stop the remote server)

**Sources:** [src/swerex/deployment/config.py:178-180]()

---

## Lifecycle Comparison

Unlike infrastructure-provisioning deployments, `RemoteDeployment` has a minimal lifecycle:

```mermaid
sequenceDiagram
    participant Client
    participant RemoteDeployment
    participant RemoteRuntime
    participant Server as "Pre-existing Server"
    
    Note over Server: Server already running
    
    Client->>RemoteDeployment: config.get_deployment()
    RemoteDeployment->>RemoteDeployment: __init__(config)
    
    Client->>RemoteDeployment: start()
    RemoteDeployment->>RemoteRuntime: Create RemoteRuntime(host, port, token)
    RemoteDeployment->>RemoteRuntime: wait_until_alive()
    RemoteRuntime->>Server: GET /is_alive (with X-API-Key)
    Server-->>RemoteRuntime: {"alive": true}
    RemoteRuntime-->>RemoteDeployment: Connection confirmed
    RemoteDeployment-->>Client: Ready
    
    Note over Client,Server: Execute commands via RemoteRuntime
    
    Client->>RemoteDeployment: stop()
    RemoteDeployment->>RemoteRuntime: close()
    RemoteRuntime->>RemoteRuntime: Cleanup HTTP session
    
    Note over Server: Server continues running
```

### Key Differences from Other Deployments

| Aspect | RemoteDeployment | Other Deployments |
|--------|------------------|-------------------|
| **Infrastructure** | None (connects to existing) | Provisions containers/VMs/sandboxes |
| **Start Operation** | Creates RemoteRuntime client | Builds images, starts containers/tasks |
| **Stop Operation** | Closes connection only | Terminates containers/tasks, cleans up |
| **Startup Time** | ~milliseconds | Seconds to minutes |
| **Resource Management** | None | Container/VM lifecycle |
| **Cost** | No additional cost | Cloud provider charges |

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

## Usage Examples

### Basic Connection

```python
from swerex.deployment.config import RemoteDeploymentConfig

# Create configuration
config = RemoteDeploymentConfig(
    auth_token="your-secret-token-here",
    host="http://remote-server.example.com",
    port=8880
)

# Get deployment instance
deployment = config.get_deployment()

# Start connection
await deployment.start()

# Check if server is alive
assert await deployment.is_alive()

# Access runtime
runtime = deployment.runtime
await runtime.execute(...)

# Close connection (server keeps running)
await deployment.stop()
```

### Connecting to Localhost

```python
config = RemoteDeploymentConfig(
    auth_token="dev-token",
    host="http://127.0.0.1",
    port=8000,
    timeout=0.5  # Increase timeout for localhost
)
deployment = config.get_deployment()
```

### Multiple Clients to Same Server

```python
# Multiple agents can connect to the same server
configs = [
    RemoteDeploymentConfig(auth_token=token, host=host, port=port)
    for _ in range(10)
]

deployments = [config.get_deployment() for config in configs]

# All deployments connect to the same pre-existing server
for deployment in deployments:
    await deployment.start()
```

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

## Authentication and Connection

### Authentication Flow

`RemoteDeployment` uses token-based authentication via the `X-API-Key` HTTP header:

```mermaid
sequenceDiagram
    participant RD as "RemoteDeployment"
    participant RR as "RemoteRuntime"
    participant Server
    participant Auth as "verify_api_key()"
    
    RD->>RR: Create with auth_token
    
    Note over RR: All HTTP requests include header
    
    RR->>Server: POST /create_session<br/>X-API-Key: {auth_token}
    Server->>Auth: Verify token
    
    alt Token valid
        Auth-->>Server: ✓ Authorized
        Server-->>RR: 200 OK + Response
    else Token invalid
        Auth-->>Server: ✗ Unauthorized
        Server-->>RR: 401 Unauthorized
        RR->>RR: Raise exception
    end
```

### Connection Parameters

**Host Construction:**
- If `port` is `None`: `base_url = host`
- If `port` is set: `base_url = f"{host}:{port}"`

Example:
```python
# With port
config = RemoteDeploymentConfig(
    auth_token="token",
    host="http://example.com",
    port=8880
)
# Connects to: http://example.com:8880

# Without port
config = RemoteDeploymentConfig(
    auth_token="token",
    host="http://example.com:9000"
)
# Connects to: http://example.com:9000
```

**Timeout Behavior:**
- The `timeout` parameter controls connection timeout for the initial `is_alive()` check
- Subsequent runtime operations use the runtime's timeout settings

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

## Use Cases and Patterns

### 1. Development and Testing

Connect to a local development server:

```python
# Terminal 1: Start server
# $ swerex-remote --port 8000 --auth-token dev-secret

# Terminal 2: Connect client
config = RemoteDeploymentConfig(
    auth_token="dev-secret",
    host="http://127.0.0.1",
    port=8000
)
```

### 2. Shared Remote Infrastructure

Multiple agents connect to a single powerful remote machine:

```python
# Remote server with GPU/high-memory resources
# Agents connect without provisioning overhead
config = RemoteDeploymentConfig(
    auth_token=os.environ["REMOTE_SERVER_TOKEN"],
    host="http://gpu-server.internal",
    port=8880
)
```

### 3. Persistent Sessions

Reconnect to a server that maintains session state:

```python
# First agent creates sessions
deployment1 = RemoteDeploymentConfig(...).get_deployment()
await deployment1.start()
await deployment1.runtime.create_session(...)
await deployment1.stop()

# Second agent can connect to same server
# (sessions persist if server wasn't restarted)
deployment2 = RemoteDeploymentConfig(...).get_deployment()
await deployment2.start()
# Sessions from deployment1 may still exist
```

### 4. Docker-in-Docker Scenarios

When running a client inside a Docker container that needs to connect to a server in another container:

```python
config = RemoteDeploymentConfig(
    auth_token="token",
    host="http://host.docker.internal",  # Docker-in-Docker
    port=8880
)
```

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

## Integration with Deployment System

### Factory Pattern Integration

`RemoteDeploymentConfig` integrates with SWE-ReX's deployment factory pattern:

```mermaid
graph TB
    DC["DeploymentConfig<br/>(Union Type)"]
    
    DC --> LocalDC["LocalDeploymentConfig"]
    DC --> DockerDC["DockerDeploymentConfig"]
    DC --> ModalDC["ModalDeploymentConfig"]
    DC --> FargateDC["FargateDeploymentConfig"]
    DC --> DaytonaDC["DaytonaDeploymentConfig"]
    DC --> RemoteDC["RemoteDeploymentConfig"]
    DC --> DummyDC["DummyDeploymentConfig"]
    
    RemoteDC -->|"get_deployment()"| RD["RemoteDeployment"]
    RD -->|"Creates"| RR["RemoteRuntime"]
    
    style RemoteDC fill:#fce4ec
    style RD fill:#fce4ec
    style RR fill:#fce4ec
```

### Type Discriminator

The `type` field serves as a discriminator for (de)serialization:

```python
# Serialization
config = RemoteDeploymentConfig(
    auth_token="token",
    host="http://example.com"
)
config_dict = config.model_dump()
# {'type': 'remote', 'auth_token': 'token', ...}

# Deserialization
from swerex.deployment.config import DeploymentConfig
config_dict = {'type': 'remote', 'auth_token': 'token', ...}
config = DeploymentConfig.model_validate(config_dict)
# Returns RemoteDeploymentConfig instance
```

**Sources:** [src/swerex/deployment/config.py:160-181](), [src/swerex/deployment/config.py:214-223]()

---

## Limitations and Considerations

### Server Lifecycle

**Important:** `RemoteDeployment.stop()` does NOT stop the remote server. It only closes the client connection. The server continues running and serving other clients.

### No Infrastructure Control

Unlike other deployments, `RemoteDeployment` cannot:
- Start or stop the server
- Configure server settings
- Clean up server resources
- Manage server lifecycle

### Authentication Requirements

- The remote server must be started with an authentication token
- The token must match the `auth_token` in `RemoteDeploymentConfig`
- Invalid tokens result in `401 Unauthorized` errors

### Network Accessibility

- The client must have network access to `host:port`
- Firewalls, VPNs, and network policies may affect connectivity
- Consider connection timeouts for unreliable networks

### Session Persistence

- Sessions created by one client may be visible to other clients connected to the same server
- Session cleanup depends on server configuration, not client lifecycle
- Multiple clients should use unique session names to avoid conflicts

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

## Configuration Validation

The `RemoteDeploymentConfig` uses Pydantic with `extra="forbid"` to prevent unknown fields:

```python
# Valid
config = RemoteDeploymentConfig(
    auth_token="token",
    host="http://example.com"
)

# Invalid - raises ValidationError
config = RemoteDeploymentConfig(
    auth_token="token",
    unknown_field="value"  # ERROR: Extra inputs are not permitted
)
```

### Required vs Optional Fields

| Field | Required | Default |
|-------|----------|---------|
| `auth_token` | **Yes** | N/A |
| `type` | No | `"remote"` |
| `host` | No | `"http://127.0.0.1"` |
| `port` | No | `None` |
| `timeout` | No | `0.15` |

**Sources:** [src/swerex/deployment/config.py:160-181]()

---

# Page: Server Component

# Server Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/server.py](src/swerex/server.py)
- [tests/test_local_runtime.py](tests/test_local_runtime.py)

</details>



The Server Component is a FastAPI-based HTTP server that wraps a `LocalRuntime` instance and exposes its functionality over HTTP. This enables remote deployments (Modal, Fargate, Daytona) to interact with shell environments through the `RemoteRuntime` client. The server acts as a bridge between the client-server architecture and local execution.

For information about the client-side HTTP communication, see [Remote Runtime](#3.2). For details about the runtime interface being exposed, see [Abstract Runtime Interface](#3.3). For endpoint-level documentation, see [API Endpoints](#5.1). For authentication and middleware details, see [Authentication and Middleware](#5.2).

**Sources:** [src/swerex/server.py:1-222]()

## Server Architecture

The server is implemented as a FastAPI application that instantiates a single `LocalRuntime` instance and delegates all runtime operations to it. This design allows multiple remote clients to share the same runtime environment while maintaining session isolation through the `LocalRuntime`'s session management.

```mermaid
graph TB
    subgraph "Server Process (Modal/Fargate/Daytona)"
        FastAPI["FastAPI Application<br/>(app)"]
        LocalRuntime["LocalRuntime Instance<br/>(runtime)"]
        ResponseManager["ResponseManager<br/>(response_manager)"]
        
        FastAPI -->|"delegates to"| LocalRuntime
        FastAPI -->|"checks cache"| ResponseManager
    end
    
    subgraph "Incoming Requests"
        Client1["RemoteRuntime Client 1"]
        Client2["RemoteRuntime Client 2"]
        ClientN["RemoteRuntime Client N"]
    end
    
    subgraph "Middleware Stack"
        Auth["authenticate middleware<br/>X-API-Key validation"]
        ReqID["handle_request_id middleware<br/>X-Request-ID idempotency"]
        ExcHandler["exception_handler<br/>_ExceptionTransfer serialization"]
    end
    
    Client1 & Client2 & ClientN -->|HTTP POST| Auth
    Auth --> ReqID
    ReqID --> FastAPI
    FastAPI -->|on exception| ExcHandler
    
    LocalRuntime -->|manages| Sessions["BashSession instances"]
```

**Sources:** [src/swerex/server.py:31-32](), [src/swerex/server.py:42-64](), [src/swerex/server.py:67-102](), [src/swerex/server.py:105-119]()

### Global State

The server maintains three global objects:

| Global Variable | Type | Purpose | Initialization |
|----------------|------|---------|----------------|
| `app` | `FastAPI` | Main application instance | Line 31 |
| `runtime` | `LocalRuntime` | Shared runtime for all clients | Line 32 |
| `AUTH_TOKEN` | `str` | API key for authentication | Set via CLI argument |
| `response_manager` | `ResponseManager` | Request idempotency cache | Line 64 |

**Sources:** [src/swerex/server.py:31-35](), [src/swerex/server.py:64]()

## Runtime Delegation Pattern

The server exposes HTTP endpoints that directly map to `AbstractRuntime` methods. Each endpoint deserializes the request body, calls the corresponding runtime method, and serializes the response back to JSON.

```mermaid
sequenceDiagram
    participant Client as RemoteRuntime
    participant Endpoint as FastAPI Endpoint
    participant Runtime as LocalRuntime
    participant Session as BashSession
    
    Client->>Endpoint: POST /run_in_session<br/>Action (JSON)
    Endpoint->>Endpoint: Deserialize Action
    Endpoint->>Runtime: runtime.run_in_session(action)
    Runtime->>Session: Execute in session
    Session-->>Runtime: BashObservation
    Runtime-->>Endpoint: Observation object
    Endpoint->>Endpoint: Serialize to JSON
    Endpoint-->>Client: Observation (JSON)
```

The `serialize_model` helper function handles serialization of Pydantic models, supporting both `model_dump()` (Pydantic v2) and `dict()` (Pydantic v1) methods:

**Sources:** [src/swerex/server.py:38-39](), [src/swerex/server.py:132-159]()

## Request Lifecycle

```mermaid
graph LR
    Req["HTTP Request"]
    Auth["authenticate middleware"]
    ReqID["handle_request_id middleware"]
    Cache{"Response<br/>cached?"}
    Endpoint["Endpoint Handler"]
    Delegate["LocalRuntime method"]
    Serialize["serialize_model"]
    Cache2["Store in cache"]
    Resp["HTTP Response"]
    
    Req --> Auth
    Auth -->|"valid token"| ReqID
    Auth -->|"invalid"| Reject["401 Unauthorized"]
    ReqID --> Cache
    Cache -->|"yes"| CachedResp["Return cached response"]
    Cache -->|"no"| Endpoint
    Endpoint --> Delegate
    Delegate --> Serialize
    Serialize --> Cache2
    Cache2 --> Resp
    
    CachedResp --> Resp
```

### Request Processing Steps

1. **Authentication** ([src/swerex/server.py:67-74]()): The `authenticate` middleware extracts the `X-API-Key` header and validates it against `AUTH_TOKEN` if configured.

2. **Idempotency Check** ([src/swerex/server.py:77-102]()): The `handle_request_id` middleware checks if a request with the same `X-Request-ID` has been processed. If so, returns the cached response immediately.

3. **Endpoint Execution**: The endpoint handler deserializes the request body into the appropriate Pydantic model and calls the corresponding `LocalRuntime` method.

4. **Response Caching**: After execution, the response is stored in `ResponseManager` for future idempotent requests.

5. **Serialization**: The response object is serialized to JSON using `serialize_model`.

**Sources:** [src/swerex/server.py:67-102]()

## Response Manager

The `ResponseManager` class implements a simple caching mechanism for idempotent requests:

```mermaid
classDiagram
    class ResponseManager {
        -last_processed_request_id: str | None
        -last_processed_response: Response | None
        +get_response(request_id: str) Response | None
        +set_response(request_id: str, response: Response) None
    }
```

**Key characteristics:**
- Stores only the **most recent** request/response pair
- Not thread-safe; concurrent clients may break idempotency guarantees
- Used to handle network retries when `X-Request-ID` header is provided
- Responses include full HTTP status, headers, and body content

**Sources:** [src/swerex/server.py:42-64]()

## Endpoint-to-Runtime Mapping

The server exposes 10 HTTP endpoints that map directly to `AbstractRuntime` methods:

| Endpoint | HTTP Method | Request Type | Runtime Method | Response Type |
|----------|-------------|--------------|----------------|---------------|
| `/` | GET | None | N/A | JSON message |
| `/is_alive` | GET | None | `is_alive()` | `IsAliveResponse` |
| `/create_session` | POST | `CreateSessionRequest` | `create_session()` | `CreateSessionResponse` |
| `/run_in_session` | POST | `Action` | `run_in_session()` | `Observation` |
| `/close_session` | POST | `CloseSessionRequest` | `close_session()` | `CloseSessionResponse` |
| `/execute` | POST | `Command` | `execute()` | `CommandResponse` |
| `/read_file` | POST | `ReadFileRequest` | `read_file()` | `ReadFileResponse` |
| `/write_file` | POST | `WriteFileRequest` | `write_file()` | `WriteFileResponse` |
| `/upload` | POST | Multipart form | `upload()` | `UploadResponse` |
| `/close` | POST | None | `close()` | `CloseResponse` |

**Sources:** [src/swerex/server.py:122-190]()

### Special Case: File Upload

The `/upload` endpoint is unique because it accepts multipart form data instead of JSON. This is necessary for efficient binary file transfers:

```mermaid
graph TB
    Client["RemoteRuntime.upload()"]
    Upload["POST /upload<br/>multipart/form-data"]
    TempDir["Temporary Directory"]
    TempFile["temp_file_transfer"]
    Unzip{"unzip=True?"}
    Extract["zipfile.ZipFile.extractall()"]
    Move["shutil.move()"]
    Target["Target Path"]
    
    Client -->|"aiohttp FormData"| Upload
    Upload --> TempDir
    TempDir --> TempFile
    TempFile --> Unzip
    Unzip -->|"yes"| Extract
    Unzip -->|"no"| Move
    Extract --> Target
    Move --> Target
```

**Form fields:**
- `file`: The uploaded file (required)
- `target_path`: Destination path on the server (required)
- `unzip`: Boolean flag to extract zip files (default: `False`)

**Sources:** [src/swerex/server.py:162-184]()

## Exception Handling

The server implements custom exception handling to propagate runtime exceptions back to clients:

```mermaid
sequenceDiagram
    participant Client as RemoteRuntime
    participant Endpoint as Endpoint Handler
    participant Runtime as LocalRuntime
    participant Handler as exception_handler
    
    Client->>Endpoint: POST /run_in_session
    Endpoint->>Runtime: runtime.run_in_session()
    Runtime->>Runtime: Raises NonZeroExitCode
    Runtime-->>Endpoint: Exception
    Endpoint->>Handler: Exception caught by FastAPI
    Handler->>Handler: Create _ExceptionTransfer
    Handler->>Handler: Serialize exception details
    Handler-->>Client: 511 Custom Error<br/>{"swerexception": {...}}
    Client->>Client: Deserialize and re-raise
```

The exception handler performs the following steps:

1. **HTTP Exception Pass-through**: Standard HTTP exceptions (401, 404, etc.) are handled normally
2. **Exception Serialization**: Other exceptions are wrapped in `_ExceptionTransfer` objects containing:
   - `message`: String representation of the exception
   - `class_path`: Fully qualified class name (e.g., `swerex.exceptions.NonZeroExitCode`)
   - `traceback`: Full traceback string
   - `extra_info`: Additional exception-specific data (if present)
3. **Status Code 511**: Custom status code signals to `RemoteRuntime` that this is a serialized exception
4. **JSON Response**: The `_ExceptionTransfer` object is returned as JSON

**Sources:** [src/swerex/server.py:105-119]()

## Server Startup

The server is launched via the `swerex-remote` CLI command, which invokes the `main()` function:

```mermaid
graph TB
    CLI["swerex-remote CLI"]
    VerParser["Version Parser<br/>--version"]
    MainParser["Main Parser<br/>--host, --port, --auth-token"]
    SetToken["Set AUTH_TOKEN global"]
    Uvicorn["uvicorn.run(app)"]
    
    CLI --> VerParser
    VerParser -->|"version flag"| PrintVer["Print version and exit"]
    VerParser -->|"no version flag"| MainParser
    MainParser --> SetToken
    SetToken --> Uvicorn
```

### Command-line Arguments

| Argument | Default | Required | Description |
|----------|---------|----------|-------------|
| `--version` / `-v` | N/A | No | Print version and exit |
| `--host` | `0.0.0.0` | No | Host to bind the server to |
| `--port` | `8000` | No | Port to run the server on |
| `--auth-token` | N/A | **Yes** | Authentication token for API key validation |

The `--auth-token` argument is required to prevent unauthorized access. This token is stored in the global `AUTH_TOKEN` variable and checked by the `authenticate` middleware.

**Sources:** [src/swerex/server.py:193-221]()

### Entry Point

The server is registered as a console script entry point in `pyproject.toml`:
- Command: `swerex-remote`
- Function: `swerex.server:main`

**Sources:** [src/swerex/server.py:220-221]()

## Relationship to Remote Deployments

The server component is automatically deployed by cloud deployment types:

```mermaid
graph TB
    subgraph "Cloud Infrastructure"
        Modal["Modal Sandbox"]
        Fargate["AWS Fargate Task"]
        Daytona["Daytona Workspace"]
    end
    
    subgraph "Deployment Logic"
        ModalDeploy["ModalDeployment"]
        FargateDeploy["FargateDeployment"]
        DaytonaDeploy["DaytonaDeployment"]
    end
    
    subgraph "Server Process"
        Server["swerex-remote<br/>--auth-token=xxx"]
        Runtime["LocalRuntime"]
    end
    
    subgraph "Client Side"
        RemoteRuntime["RemoteRuntime<br/>base_url, api_key"]
    end
    
    ModalDeploy -->|"deploys to"| Modal
    FargateDeploy -->|"deploys to"| Fargate
    DaytonaDeploy -->|"deploys to"| Daytona
    
    Modal & Fargate & Daytona -->|"runs"| Server
    Server --> Runtime
    
    RemoteRuntime -.HTTP requests.-> Server
    
    ModalDeploy & FargateDeploy & DaytonaDeploy -->|"creates"| RemoteRuntime
```

**Deployment process:**
1. Deployment class (e.g., `ModalDeployment`) provisions infrastructure
2. Server is started with a randomly generated authentication token
3. Deployment creates a `RemoteRuntime` with the server's URL and token
4. `RemoteRuntime` communicates with the server over HTTP

**Sources:** [src/swerex/server.py:31-32]()

## Code Entity Reference

### Key Classes and Functions

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `app` | `FastAPI` | [src/swerex/server.py:31]() | Main application instance |
| `runtime` | `LocalRuntime` | [src/swerex/server.py:32]() | Shared runtime for all clients |
| `ResponseManager` | Class | [src/swerex/server.py:42-62]() | Request idempotency cache |
| `authenticate` | Middleware | [src/swerex/server.py:67-74]() | API key authentication |
| `handle_request_id` | Middleware | [src/swerex/server.py:77-102]() | Request ID-based caching |
| `exception_handler` | Exception Handler | [src/swerex/server.py:105-119]() | Custom exception serialization |
| `serialize_model` | Function | [src/swerex/server.py:38-39]() | Pydantic model serialization |
| `main` | Function | [src/swerex/server.py:193-218]() | Server startup logic |

### Endpoint Functions

All endpoint functions are decorated with `@app.post()` or `@app.get()` and defined in [src/swerex/server.py:122-190]():
- `root()` - Health check endpoint
- `is_alive()` - Runtime liveness check
- `create_session()` - Session creation
- `run()` - Command execution in session
- `close_session()` - Session termination
- `execute()` - Direct command execution
- `read_file()` - File reading
- `write_file()` - File writing
- `upload()` - File upload with optional unzip
- `close()` - Runtime cleanup

**Sources:** [src/swerex/server.py:122-190]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)
- [src/swerex/server.py](src/swerex/server.py)
- [tests/test_local_runtime.py](tests/test_local_runtime.py)

</details>



This page documents the RESTful API endpoints exposed by the SWE-ReX server component. The server is implemented using FastAPI and provides HTTP endpoints that map directly to the `AbstractRuntime` interface methods. For information about the overall server architecture, see [Server Component](#5).

## Overview

The SWE-ReX server instantiates a `LocalRuntime` instance at module level ([src/swerex/server.py:32]()) and exposes its functionality through HTTP endpoints. The `app` FastAPI instance ([src/swerex/server.py:31]()) handles routing, authentication, and exception serialization.

**Server Request Flow**

```mermaid
graph LR
    Client["Client"] -->|"HTTP + X-API-Key"| AuthMW["authenticate middleware<br/>[server.py:67-74]"]
    AuthMW -->|"Valid"| IdMW["handle_request_id middleware<br/>[server.py:77-102]"]
    IdMW -->|"Check ResponseManager"| Cache["ResponseManager<br/>[server.py:42-62]"]
    Cache -->|"Cache Miss"| Endpoint["FastAPI Endpoint<br/>[server.py:122-190]"]
    Cache -->|"Cache Hit"| Return["Return Cached Response"]
    Endpoint -->|"Delegate"| Runtime["runtime: LocalRuntime<br/>[server.py:32]"]
    Runtime -->|"Result"| Endpoint
    Endpoint -->|"Success"| Return
    Endpoint -->|"Exception"| ExHandler["exception_handler<br/>[server.py:105-119]"]
    ExHandler -->|"511 + _ExceptionTransfer"| Return
    Return --> Client
```

The server implements three key mechanisms:
- **API Key Authentication**: Via `authenticate` middleware checking the `X-API-Key` header
- **Request Idempotency**: Via `handle_request_id` middleware and `ResponseManager` caching responses by `X-Request-ID`
- **Exception Serialization**: Via `exception_handler` converting exceptions to `_ExceptionTransfer` objects with status code 511

Sources: [src/swerex/server.py:31-32](), [src/swerex/server.py:42-62](), [src/swerex/server.py:67-102](), [src/swerex/server.py:105-119]()

## Authentication and Middleware

The server uses two middleware layers for authentication and idempotency:

### API Key Authentication

The `authenticate` middleware ([src/swerex/server.py:67-74]()) validates the `X-API-Key` header against the global `AUTH_TOKEN` variable ([src/swerex/server.py:34]()). If the token is set and doesn't match, the server returns a 401 Unauthorized response. The token is configured via the `--auth-token` command-line argument ([src/swerex/server.py:212]()).

### Request Idempotency

The `handle_request_id` middleware ([src/swerex/server.py:77-102]()) implements request idempotency using the `X-Request-ID` header. The `ResponseManager` class ([src/swerex/server.py:42-62]()) caches the most recent response and its request ID. If a request arrives with the same `X-Request-ID`, the cached response is returned without re-executing the request.

**Middleware Processing Flow**

```mermaid
sequenceDiagram
    participant Client
    participant authenticate["authenticate<br/>[server.py:67-74]"]
    participant handle_request_id["handle_request_id<br/>[server.py:77-102]"]
    participant ResponseManager["ResponseManager<br/>[server.py:42-62]"]
    participant Endpoint["API Endpoint"]

    Client->>authenticate: "Request + X-API-Key"
    
    alt AUTH_TOKEN set and invalid
        authenticate-->>Client: "401 Unauthorized"
    else Valid or no AUTH_TOKEN
        authenticate->>handle_request_id: "Forward"
        handle_request_id->>ResponseManager: "get_response(X-Request-ID)"
        
        alt Cache Hit
            ResponseManager-->>Client: "Cached Response"
        else Cache Miss
            handle_request_id->>Endpoint: "Execute Request"
            Endpoint-->>handle_request_id: "New Response"
            handle_request_id->>ResponseManager: "set_response(request_id, response)"
            handle_request_id-->>Client: "New Response"
        end
    end
```

**Note**: The `ResponseManager` only stores the last request/response pair, so idempotency is not guaranteed with concurrent clients.

Sources: [src/swerex/server.py:34](), [src/swerex/server.py:42-74](), [src/swerex/server.py:77-102]()

## API Endpoint Reference

The SWE-ReX server exposes the following endpoints, each mapping to an `AbstractRuntime` method:

| Endpoint | HTTP Method | Request Model | Response Model | Runtime Method | Line Ref |
|----------|-------------|---------------|----------------|----------------|----------|
| `/` | GET | None | `{"message": "hello world"}` | N/A | [122-124]() |
| `/is_alive` | GET | None | `IsAliveResponse` | `runtime.is_alive()` | [127-129]() |
| `/create_session` | POST | `CreateSessionRequest` | `CreateSessionResponse` | `runtime.create_session()` | [132-134]() |
| `/run_in_session` | POST | `Action` | `Observation` | `runtime.run_in_session()` | [137-139]() |
| `/close_session` | POST | `CloseSessionRequest` | `CloseSessionResponse` | `runtime.close_session()` | [142-144]() |
| `/execute` | POST | `Command` | `CommandResponse` | `runtime.execute()` | [147-149]() |
| `/read_file` | POST | `ReadFileRequest` | `ReadFileResponse` | `runtime.read_file()` | [152-154]() |
| `/write_file` | POST | `WriteFileRequest` | `WriteFileResponse` | `runtime.write_file()` | [157-159]() |
| `/upload` | POST | Multipart form data | `UploadResponse` | Special handling (not `runtime.upload()`) | [162-184]() |
| `/close` | POST | None | `CloseResponse` | `runtime.close()` | [187-190]() |

**Note**: The `/upload` endpoint does not delegate to `runtime.upload()`. Instead, it directly handles file uploads using `tempfile`, `zipfile`, and `shutil` to save files to the filesystem.

Sources: [src/swerex/server.py:122-190]()

### Session Management Endpoints

Session management endpoints allow clients to create, use, and close stateful bash sessions.

#### POST `/create_session`

Creates a new bash session. Implemented at [src/swerex/server.py:132-134]().

**Request Body** (`CreateSessionRequest`):
```python
CreateBashSessionRequest:
  startup_source: list[str] = []      # Files to source on startup
  session: str = "default"             # Session name/identifier
  session_type: Literal["bash"]        # Discriminator field
  startup_timeout: float = 1.0         # Timeout for startup commands
```

**Response** (`CreateSessionResponse`):
```python
CreateBashSessionResponse:
  output: str = ""                     # Output from session startup
  session_type: Literal["bash"]        # Discriminator field
```

Sources: [src/swerex/server.py:132-134](), [src/swerex/runtime/abstract.py:23-33](), [src/swerex/runtime/abstract.py:39-44]()

#### POST `/run_in_session`

Executes a command or action in an existing session. Implemented at [src/swerex/server.py:137-139]().

**Request Body** (`Action` - discriminated union):
```python
# BashAction (action_type="bash"):
BashAction:
  command: str                                      # Command to execute
  session: str = "default"                          # Session identifier
  timeout: float | None = None                      # Command timeout
  is_interactive_command: bool = False              # For non-exiting interactive programs
  is_interactive_quit: bool = False                 # Disable exit code checking
  check: Literal["silent", "raise", "ignore"] = "raise"  # Exit code handling mode
  error_msg: str = ""                               # Custom error message
  expect: list[str] = []                            # Additional expect patterns
  action_type: Literal["bash"]                      # Discriminator

# BashInterruptAction (action_type="bash_interrupt"):
BashInterruptAction:
  session: str = "default"                          # Session identifier
  timeout: float = 0.2                              # Interrupt timeout
  n_retry: int = 3                                  # Number of retry attempts
  expect: list[str] = []                            # Additional expect patterns
  action_type: Literal["bash_interrupt"]            # Discriminator
```

**Response** (`Observation`):
```python
BashObservation:
  output: str = ""                     # Command output
  exit_code: int | None = None         # Exit code (if available)
  failure_reason: str = ""             # Failure description
  expect_string: str = ""              # Matched expect pattern
  session_type: Literal["bash"]        # Discriminator
```

Sources: [src/swerex/server.py:137-139](), [src/swerex/runtime/abstract.py:51-103](), [src/swerex/runtime/abstract.py:109-120]()

#### POST `/close_session`

Closes an existing session. Implemented at [src/swerex/server.py:142-144]().

**Request Body** (`CloseSessionRequest`):
```python
CloseBashSessionRequest:
  session: str = "default"             # Session identifier
  session_type: Literal["bash"]        # Discriminator
```

**Response** (`CloseSessionResponse`):
```python
CloseBashSessionResponse:
  session_type: Literal["bash"]        # Discriminator
```

Sources: [src/swerex/server.py:142-144](), [src/swerex/runtime/abstract.py:126-129](), [src/swerex/runtime/abstract.py:135-137]()

### Command Execution Endpoint

#### POST `/execute`

Executes a command directly via `subprocess` (not in a session). Implemented at [src/swerex/server.py:147-149]().

**Request Body** (`Command`):
```python
Command:
  command: str | list[str]             # Command (string or argv list)
  timeout: float | None = None         # Command timeout
  shell: bool = False                  # Use shell=True for subprocess.run()
  check: bool = False                  # Raise on non-zero exit code
  error_msg: str = ""                  # Custom error message
  env: dict[str, str] | None = None    # Environment variables
  cwd: str | None = None               # Working directory
  merge_output_streams: bool = False   # Combine stdout and stderr
```

**Response** (`CommandResponse`):
```python
CommandResponse:
  stdout: str = ""                     # Standard output
  stderr: str = ""                     # Standard error
  exit_code: int | None = None         # Command exit code
```

Sources: [src/swerex/server.py:147-149](), [src/swerex/runtime/abstract.py:143-177](), [src/swerex/runtime/abstract.py:179-183]()

### File Operation Endpoints

File operation endpoints allow clients to read, write, and upload files to the runtime environment.

#### POST `/read_file`

Reads file contents from the runtime filesystem. Implemented at [src/swerex/server.py:152-154]().

**Request Body** (`ReadFileRequest`):
```python
ReadFileRequest:
  path: str                            # File path to read
  encoding: str | None = None          # Text encoding (default: platform default)
  errors: str | None = None            # Error handling mode
```

**Response** (`ReadFileResponse`):
```python
ReadFileResponse:
  content: str = ""                    # File contents as string
```

Sources: [src/swerex/server.py:152-154](), [src/swerex/runtime/abstract.py:185-196](), [src/swerex/runtime/abstract.py:198-200]()

#### POST `/write_file`

Writes content to a file in the runtime filesystem. Implemented at [src/swerex/server.py:157-159]().

**Request Body** (`WriteFileRequest`):
```python
WriteFileRequest:
  content: str                         # Content to write
  path: str                            # Target file path
```

**Response** (`WriteFileResponse`):
```python
WriteFileResponse:
  # Empty model
```

Sources: [src/swerex/server.py:157-159](), [src/swerex/runtime/abstract.py:202-205](), [src/swerex/runtime/abstract.py:207-208]()

#### POST `/upload`

Uploads a file or directory to the runtime. Unlike other endpoints, this accepts **multipart form data** and does not delegate to `runtime.upload()`. Implemented at [src/swerex/server.py:162-184]().

**Request Parameters**:
- `file: UploadFile` (via `File(...)`) - The file to upload
- `target_path: str` (via `Form(...)`) - Destination path on the runtime filesystem
- `unzip: bool` (via `Form(False)`) - Whether to extract the file as a ZIP archive

**Response** (`UploadResponse`):
```python
UploadResponse:
  # Empty model
```

**Upload Processing Flow**

```mermaid
flowchart TD
    Client["Client"] -->|"POST /upload<br/>multipart/form-data"| Endpoint["upload endpoint<br/>[server.py:162-184]"]
    Endpoint --> TempDir["tempfile.TemporaryDirectory()"]
    TempDir --> SaveTemp["Save to temp_file_transfer"]
    SaveTemp --> CheckUnzip{"unzip == True?"}
    CheckUnzip -->|"Yes"| Unzip["zipfile.ZipFile.extractall()<br/>to target_path"]
    CheckUnzip -->|"No"| Move["shutil.move()<br/>to target_path"]
    Unzip --> Cleanup["Delete temp file"]
    Move --> Return["Return UploadResponse"]
    Cleanup --> Return
    Return --> Client
```

**Important**: The `/upload` endpoint creates parent directories if they don't exist ([src/swerex/server.py:169]()) and uses a temporary directory to safely handle file processing before moving to the final location.

Sources: [src/swerex/server.py:162-184](), [src/swerex/runtime/abstract.py:216-217]()

### System Operation Endpoints

System operation endpoints allow clients to check the status of the runtime and perform cleanup.

#### GET `/is_alive`

Checks if the runtime is alive and functioning. Implemented at [src/swerex/server.py:127-129]().

**Request Body**: None

**Response** (`IsAliveResponse`):
```python
IsAliveResponse:
  is_alive: bool                       # Runtime status
  message: str = ""                    # Error message if not alive
```

The response supports boolean evaluation via `__bool__()` ([src/swerex/runtime/abstract.py:19-20]()), so `if response:` will check `is_alive`.

Sources: [src/swerex/server.py:127-129](), [src/swerex/runtime/abstract.py:8-20]()

#### POST `/close`

Closes the runtime, releasing all resources and sessions. Implemented at [src/swerex/server.py:187-190]().

**Request Body**: None

**Response** (`CloseResponse`):
```python
CloseResponse:
  # Empty model
```

Sources: [src/swerex/server.py:187-190](), [src/swerex/runtime/abstract.py:220-221]()

#### GET `/`

Root endpoint for basic health check. Implemented at [src/swerex/server.py:122-124]().

**Request Body**: None

**Response**:
```json
{"message": "hello world"}
```

Sources: [src/swerex/server.py:122-124]()

## Error Handling

The server implements comprehensive error handling via the `exception_handler` at [src/swerex/server.py:105-119](). When an exception occurs during request processing, it is serialized into an `_ExceptionTransfer` object and returned with HTTP status code **511**.

**Exception Serialization Process**

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint["API Endpoint"]
    participant runtime["runtime: LocalRuntime"]
    participant exception_handler["exception_handler<br/>[server.py:105-119]"]

    Client->>Endpoint: "API Request"
    Endpoint->>runtime: "Process Request"
    
    alt Successful Execution
        runtime-->>Endpoint: "Result"
        Endpoint-->>Client: "200 OK + JSON Response"
    else Runtime Exception
        runtime-->>exception_handler: "Raise Exception"
        exception_handler->>exception_handler: "Create _ExceptionTransfer"
        exception_handler-->>Client: "511 + _ExceptionTransfer JSON"
    else HTTP Exception
        runtime-->>exception_handler: "HTTPException"
        exception_handler-->>Client: "Standard HTTP Error Handler"
    end
```

**Exception Response Format** (`_ExceptionTransfer`):
```python
{
  "swerexception": {
    "message": str,              # str(exc)
    "class_path": str,           # "module.name.ClassName"
    "traceback": str,            # Full traceback string
    "extra_info": dict           # Additional exception attributes
  }
}
```

The `class_path` field contains the fully qualified class name (`type(exc).__module__ + "." + type(exc).__name__`) to enable client-side exception reconstruction. The `extra_info` field extracts any `extra_info` attribute from the exception object ([src/swerex/server.py:112]()).

**HTTP vs. SWE-ReX Exceptions**: If the exception is an `HTTPException` or `StarletteHTTPException`, it is handled by FastAPI's default handler ([src/swerex/server.py:110-111]()). All other exceptions are serialized to `_ExceptionTransfer` and returned with status code 511.

Sources: [src/swerex/server.py:105-119](), [src/swerex/runtime/abstract.py:224-232]()

## Server Initialization

The SWE-ReX server can be started via the `swerex-remote` command-line tool, which invokes `main()` at [src/swerex/server.py:193-217]().

**Command-Line Arguments**:

| Argument | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `--host` | str | `"0.0.0.0"` | No | Host address to bind the server to |
| `--port` | int | `8000` | No | Port number for the server |
| `--auth-token` | str | N/A | **Yes** | API key for authentication |
| `--version` / `-v` | flag | N/A | No | Display version and exit |

The `--version` flag is handled by a separate parser ([src/swerex/server.py:197-206]()) and cannot be combined with other arguments.

**Startup Process**:
1. Parse command-line arguments
2. Set global `AUTH_TOKEN` variable ([src/swerex/server.py:215-216]())
3. Start `uvicorn` server with the `app` FastAPI instance ([src/swerex/server.py:217]())

**Example Command**:
```bash
swerex-remote --host 0.0.0.0 --port 8000 --auth-token my_secret_token
```

Sources: [src/swerex/server.py:193-217]()

## Endpoint to Runtime Method Mapping

The server acts as a thin HTTP layer over the `LocalRuntime` instance. Most endpoints directly delegate to runtime methods, with the exception of `/upload` which implements its own file handling logic.

**Mapping Table**:

| HTTP Endpoint | FastAPI Handler | Runtime Method | Notes |
|---------------|-----------------|----------------|-------|
| `GET /` | `root()` | None | Returns static message |
| `GET /is_alive` | `is_alive()` | `runtime.is_alive()` | Direct delegation |
| `POST /create_session` | `create_session()` | `runtime.create_session()` | Direct delegation |
| `POST /run_in_session` | `run()` | `runtime.run_in_session()` | Direct delegation |
| `POST /close_session` | `close_session()` | `runtime.close_session()` | Direct delegation |
| `POST /execute` | `execute()` | `runtime.execute()` | Direct delegation |
| `POST /read_file` | `read_file()` | `runtime.read_file()` | Direct delegation |
| `POST /write_file` | `write_file()` | `runtime.write_file()` | Direct delegation |
| `POST /upload` | `upload()` | **None** | Implements file handling directly |
| `POST /close` | `close()` | `runtime.close()` | Direct delegation |

**Code Entity Mapping**

```mermaid
graph LR
    subgraph "FastAPI Layer [server.py]"
        app["app: FastAPI<br/>[line 31]"]
        is_alive_ep["@app.get('/is_alive')<br/>[line 127]"]
        create_session_ep["@app.post('/create_session')<br/>[line 132]"]
        run_in_session_ep["@app.post('/run_in_session')<br/>[line 137]"]
        execute_ep["@app.post('/execute')<br/>[line 147]"]
        read_file_ep["@app.post('/read_file')<br/>[line 152]"]
        write_file_ep["@app.post('/write_file')<br/>[line 157]"]
        upload_ep["@app.post('/upload')<br/>[line 162]"]
        close_ep["@app.post('/close')<br/>[line 187]"]
    end
    
    subgraph "Runtime Layer [server.py:32]"
        runtime["runtime: LocalRuntime"]
        is_alive_method["is_alive()"]
        create_session_method["create_session()"]
        run_in_session_method["run_in_session()"]
        execute_method["execute()"]
        read_file_method["read_file()"]
        write_file_method["write_file()"]
        close_method["close()"]
    end
    
    subgraph "Special Handling"
        tempfile["tempfile"]
        zipfile["zipfile"]
        shutil["shutil"]
    end
    
    is_alive_ep -->|"delegates"| is_alive_method
    create_session_ep -->|"delegates"| create_session_method
    run_in_session_ep -->|"delegates"| run_in_session_method
    execute_ep -->|"delegates"| execute_method
    read_file_ep -->|"delegates"| read_file_method
    write_file_ep -->|"delegates"| write_file_method
    close_ep -->|"delegates"| close_method
    
    upload_ep -->|"uses"| tempfile
    upload_ep -->|"uses"| zipfile
    upload_ep -->|"uses"| shutil
    
    runtime --- is_alive_method
    runtime --- create_session_method
    runtime --- run_in_session_method
    runtime --- execute_method
    runtime --- read_file_method
    runtime --- write_file_method
    runtime --- close_method
```

All endpoints except `/upload` follow the pattern:
```python
@app.post("/endpoint_name")
async def handler(request: RequestModel):
    return serialize_model(await runtime.method_name(request))
```

The `serialize_model()` function ([src/swerex/server.py:38-39]()) converts Pydantic models to dictionaries using `model_dump()` or the deprecated `dict()` method for compatibility.

Sources: [src/swerex/server.py:31-32](), [src/swerex/server.py:38-39](), [src/swerex/server.py:122-190]()

## Client Usage Example

Clients interact with the SWE-ReX server by making HTTP requests to the appropriate endpoints. The following sequence diagram illustrates a typical workflow:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Server as "SWE-ReX Server"
    
    Note over Client, Server: Check if server is alive
    Client->>Server: GET /is_alive (X-API-Key header)
    Server-->>Client: {"is_alive": true}
    
    Note over Client, Server: Create a bash session
    Client->>Server: POST /create_session (CreateBashSessionRequest)
    Server-->>Client: Session details with session_id
    
    Note over Client, Server: Run commands in the session
    Client->>Server: POST /run_in_session (BashAction with session_id)
    Server-->>Client: BashObservation (stdout, stderr, return_code)
    
    Note over Client, Server: Read and write files
    Client->>Server: POST /read_file (ReadFileRequest)
    Server-->>Client: File contents
    Client->>Server: POST /write_file (WriteFileRequest)
    Server-->>Client: Write status
    
    Note over Client, Server: Close session when done
    Client->>Server: POST /close_session (CloseBashSessionRequest)
    Server-->>Client: Close status
```

Sources: [tests/conftest.py:57-68](), [tests/test_server.py:8-17]()

---

# Page: Authentication and Middleware

# Authentication and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/server.py](src/swerex/server.py)
- [tests/test_local_runtime.py](tests/test_local_runtime.py)

</details>



## Purpose and Scope

This document describes the middleware layer in the FastAPI server component of SWE-ReX. The server implements three middleware functions that handle authentication, request idempotency, and exception serialization. These middleware components ensure secure communication between `RemoteRuntime` clients and the server, provide retry safety for network failures, and enable transparent exception propagation across HTTP boundaries.

For details on the HTTP endpoints themselves, see [API Endpoints](#5.1). For information on how exceptions are reconstructed on the client side, see [Remote Exception Transfer](#7.2).

## Middleware Architecture

The FastAPI server uses three middleware layers that process requests in order. Each middleware wraps the next layer in the chain using FastAPI's `@app.middleware("http")` decorator.

```mermaid
graph TB
    Client["RemoteRuntime Client"]
    
    subgraph "FastAPI Middleware Chain"
        Auth["authenticate()<br/>Line 68-74"]
        ReqID["handle_request_id()<br/>Line 78-102"]
        ExcHandler["exception_handler()<br/>Line 106-119"]
        Endpoint["API Endpoint<br/>(e.g., /run_in_session)"]
    end
    
    LocalRT["LocalRuntime<br/>Execution"]
    
    Client -->|"HTTP Request"| Auth
    Auth -->|"Valid API Key"| ReqID
    ReqID -->|"Check Cache"| Endpoint
    Endpoint -->|"Delegate"| LocalRT
    LocalRT -->|"Exception"| ExcHandler
    ExcHandler -->|"HTTP 511<br/>with _ExceptionTransfer"| Client
    ReqID -->|"Cache Response"| Client
    Auth -->|"Invalid API Key"| HTTPError["HTTPException 401"]
    HTTPError --> Client
```

**Sources:** [src/swerex/server.py:67-119]()

## API Key Authentication

### Authentication Middleware

The server implements optional API key authentication using the `X-API-Key` header. Authentication is controlled by the `AUTH_TOKEN` global variable, which is set via the `--auth-token` command-line argument when starting the server.

| Component | Description |
|-----------|-------------|
| Header Name | `X-API-Key` |
| Global Variable | `AUTH_TOKEN` (line 34) |
| Middleware Function | `authenticate()` (lines 68-74) |
| HTTP Status on Failure | `401 Unauthorized` |
| Command-Line Argument | `--auth-token` (required, line 212) |

### Authentication Flow

```mermaid
sequenceDiagram
    participant Client as RemoteRuntime
    participant Auth as authenticate()
    participant APIKeyHeader as api_key_header
    participant Next as Next Middleware
    
    Client->>Auth: HTTP Request
    
    alt AUTH_TOKEN is set
        Auth->>APIKeyHeader: Extract X-API-Key header
        APIKeyHeader-->>Auth: api_key value
        
        alt api_key == AUTH_TOKEN
            Auth->>Next: call_next(request)
            Next-->>Auth: response
            Auth-->>Client: response
        else api_key != AUTH_TOKEN
            Auth-->>Client: HTTPException(401, "Invalid API Key")
        end
    else AUTH_TOKEN is empty
        Auth->>Next: call_next(request)
        Next-->>Auth: response
        Auth-->>Client: response
    end
```

The authentication check is performed at [src/swerex/server.py:70-73]():
- If `AUTH_TOKEN` is not set (empty string), authentication is skipped
- If set, the middleware extracts the `X-API-Key` header using the `APIKeyHeader` security scheme
- Mismatched keys result in an immediate `HTTPException` with status code 401

### Configuration

The authentication token is configured at server startup via command-line arguments:

```bash
swerex-remote --auth-token "your-secret-token-here"
```

The token is set as a required argument in [src/swerex/server.py:212]() and assigned to the global `AUTH_TOKEN` variable at [src/swerex/server.py:215-216]().

**Sources:** [src/swerex/server.py:34-35](), [src/swerex/server.py:67-74](), [src/swerex/server.py:212-217]()

## Request Idempotency

### ResponseManager

The server implements request idempotency using a simple caching mechanism. The `ResponseManager` class stores the last processed request ID and its corresponding response, enabling clients to safely retry requests after network failures.

```mermaid
classDiagram
    class ResponseManager {
        -last_processed_request_id: str | None
        -last_processed_response: Response | None
        +get_response(request_id: str) Response | None
        +set_response(request_id: str, response: Response)
    }
    
    class handle_request_id {
        <<middleware>>
        +Check X-Request-ID header
        +Query ResponseManager
        +Cache new responses
    }
    
    ResponseManager <-- handle_request_id : uses
```

| Field | Type | Purpose |
|-------|------|---------|
| `last_processed_request_id` | `str \| None` | ID of the most recently processed request |
| `last_processed_response` | `Response \| None` | Cached response for the last request |

**Important Limitation:** The `ResponseManager` only caches the **single most recent** request/response pair. In scenarios with multiple concurrent clients, idempotency is not guaranteed if different clients interleave their requests. This design optimizes for the common case of a single client retrying a failed request.

**Sources:** [src/swerex/server.py:42-64]()

### Idempotency Middleware Flow

The `handle_request_id` middleware implements the request caching logic:

```mermaid
sequenceDiagram
    participant Client as RemoteRuntime
    participant Middleware as handle_request_id()
    participant Manager as ResponseManager
    participant Endpoint as API Endpoint
    
    Client->>Middleware: HTTP Request with X-Request-ID
    
    Middleware->>Manager: get_response(request_id)
    
    alt Request ID found in cache
        Manager-->>Middleware: cached_response
        Middleware-->>Client: cached_response (no execution)
    else Request ID not in cache
        Middleware->>Endpoint: call_next(request)
        Endpoint-->>Middleware: new_response
        
        Note over Middleware: Read response body<br/>into memory
        Middleware->>Middleware: Create new Response<br/>with body content
        
        Middleware->>Manager: set_response(request_id, response)
        Middleware-->>Client: new_response
    end
```

The middleware performs the following steps at [src/swerex/server.py:78-102]():

1. **Extract Request ID**: Read the `X-Request-ID` header from the incoming request
2. **Check Cache**: Query `ResponseManager.get_response()` for a cached response
3. **Return Cached Response**: If found, return immediately without executing the request
4. **Execute Request**: If not cached, call `call_next(request)` to proceed to the endpoint
5. **Reconstruct Response**: Read the response body into memory (lines 88-90) and create a new `Response` object with the full body content
6. **Cache Response**: Store the request ID and response in the `ResponseManager`

### Response Reconstruction

The middleware must reconstruct the response object because FastAPI responses use streaming body iterators. The original response's body iterator can only be consumed once, so the middleware:
- Reads all chunks from `response.body_iterator` (lines 89-90)
- Creates a new `Response` with the complete body content (lines 92-97)
- Preserves the original status code, headers, and media type

This ensures the cached response contains the full body for subsequent retries.

**Sources:** [src/swerex/server.py:77-102]()

### Usage in RemoteRuntime

The `RemoteRuntime` client generates unique request IDs for all HTTP requests. When a request fails due to network issues, the client can retry with the same `X-Request-ID` header, and the server will return the cached response without re-executing the potentially side-effecting operation.

## Exception Serialization

### Exception Handler Middleware

The server implements a custom exception handler that serializes Python exceptions into JSON format for transmission to the client. This enables transparent exception propagation across the HTTP boundary, allowing `RemoteRuntime` clients to reconstruct and re-raise the original exception types.

```mermaid
graph TB
    subgraph "Server Side"
        Endpoint["API Endpoint"]
        Runtime["LocalRuntime"]
        Handler["exception_handler()"]
        Transfer["_ExceptionTransfer"]
    end
    
    subgraph "Client Side"
        RemoteRT["RemoteRuntime"]
        Reconstruct["Exception Reconstruction"]
        Raise["Re-raise Original Exception"]
    end
    
    Endpoint --> Runtime
    Runtime -->|"Raises Exception"| Handler
    Handler --> Transfer
    Transfer -->|"HTTP 511<br/>JSON payload"| RemoteRT
    RemoteRT --> Reconstruct
    Reconstruct --> Raise
    
    Note1["message, class_path,<br/>traceback, extra_info"]
    Transfer -.- Note1
```

### Exception Handling Logic

The exception handler is registered at [src/swerex/server.py:105-119]() and follows this process:

1. **Filter HTTP Exceptions**: Pass `HTTPException` and `StarletteHTTPException` to the default FastAPI handler (lines 110-111)
2. **Extract Exception Data**: 
   - Message: `str(exc)` (line 114)
   - Class path: `module.ClassName` format (line 115)
   - Traceback: Full traceback string (line 116)
   - Extra info: Any `extra_info` attribute on the exception (line 112)
3. **Serialize to _ExceptionTransfer**: Create a Pydantic model with the exception data (lines 113-118)
4. **Return HTTP 511**: Use custom status code 511 with JSON payload containing the serialized exception (line 119)

### _ExceptionTransfer Model

The `_ExceptionTransfer` model is defined in [src/swerex/runtime/abstract.py]() and contains:

| Field | Type | Purpose |
|-------|------|---------|
| `message` | `str` | String representation of the exception |
| `class_path` | `str` | Fully qualified class name (e.g., `swerex.exceptions.CommandTimeout`) |
| `traceback` | `str` | Full traceback from `traceback.format_exc()` |
| `extra_info` | `dict` | Additional exception-specific data (e.g., exit codes, session names) |

### Status Code 511

The server uses HTTP status code **511** (Network Authentication Required) to distinguish serialized exceptions from standard HTTP errors. While this status code's original purpose differs, SWE-ReX repurposes it as a signal that the response body contains a `_ExceptionTransfer` object rather than normal data.

The client (see [Remote Exception Transfer](#7.2)) checks for this status code and reconstructs the original exception type on the client side.

**Sources:** [src/swerex/server.py:105-119]()

## Middleware Initialization

### Global State

The server uses two global state objects that are initialized at module load time:

```mermaid
graph LR
    subgraph "Global Variables"
        AUTH_TOKEN["AUTH_TOKEN<br/>(empty string)"]
        response_manager["response_manager<br/>(ResponseManager instance)"]
    end
    
    subgraph "Command-Line Args"
        ArgParse["argparse<br/>--auth-token"]
    end
    
    subgraph "FastAPI App"
        app["app = FastAPI()"]
        middleware["Middleware decorators"]
    end
    
    ArgParse -->|"Set at startup"| AUTH_TOKEN
    response_manager --> middleware
    AUTH_TOKEN --> middleware
    middleware --> app
```

| Variable | Initialization | Modification |
|----------|----------------|--------------|
| `AUTH_TOKEN` | Empty string (line 34) | Set in `main()` from `--auth-token` arg (line 216) |
| `response_manager` | `ResponseManager()` instance (line 64) | Never replaced, but internal state updates |
| `api_key_header` | `APIKeyHeader(name="X-API-Key")` (line 35) | Never modified |

### Server Startup

The server is started via the `main()` function at [src/swerex/server.py:193-217]():

1. **Parse Version Flag**: Handle `--version` flag separately (lines 196-206)
2. **Parse Arguments**: Extract `--host`, `--port`, and `--auth-token` (lines 209-214)
3. **Set AUTH_TOKEN**: Assign the token to the global variable (lines 215-216)
4. **Start Uvicorn**: Run the FastAPI app (line 217)

The `--auth-token` argument is marked as `required=True`, ensuring all server instances have authentication configured.

**Sources:** [src/swerex/server.py:34](), [src/swerex/server.py:64](), [src/swerex/server.py:193-217]()

## Security Considerations

### Authentication Token Storage

The `AUTH_TOKEN` is stored as a global variable and compared in plain text. Key security considerations:

- **Transmission**: The token is transmitted in the `X-API-Key` header. Use HTTPS in production to prevent token interception.
- **Storage**: The token is passed via command-line argument, which may be visible in process listings. Consider using environment variables for production deployments.
- **Validation**: The comparison at [src/swerex/server.py:72]() uses simple equality (`!=`), which is timing-safe in Python 3.7+ for string comparisons.

### Idempotency Limitations

The single-entry cache in `ResponseManager` has important limitations:

| Scenario | Behavior | Risk |
|----------|----------|------|
| Single client retrying | Works correctly | None |
| Multiple concurrent clients | Only last request cached | Loss of idempotency |
| Long-running requests | Cache may be overwritten | Loss of idempotency |
| Server restart | Cache cleared | Retry executes again |

For production scenarios with multiple concurrent clients, consider implementing a time-based cache with multiple entries or using distributed caching solutions like Redis.

### Exception Information Disclosure

The exception handler includes full tracebacks in the response (line 116), which may contain sensitive information such as:
- File paths on the server
- Variable names and values
- System configuration details

In production deployments serving untrusted clients, consider filtering or sanitizing traceback information.

**Sources:** [src/swerex/server.py:42-64](), [src/swerex/server.py:72](), [src/swerex/server.py:116]()

---

# Page: Server Startup

# Server Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/swerex/__init__.py](src/swerex/__init__.py)
- [src/swerex/__main__.py](src/swerex/__main__.py)
- [src/swerex/server.py](src/swerex/server.py)
- [tests/test_local_runtime.py](tests/test_local_runtime.py)

</details>



This document covers the server initialization process, command-line interface, and startup configuration for the SWE-ReX FastAPI server. The server acts as a bridge between RemoteRuntime clients and LocalRuntime execution environments, exposing HTTP endpoints for distributed agent execution.

For information about the server's API endpoints and routing, see [API Endpoints](#5.1). For middleware implementation and authentication details, see [Authentication and Middleware](#5.2).

## Purpose and Scope

The server startup process encompasses:
- **Entry point execution** via `swerex-remote` CLI command or `python -m swerex`
- **Command-line argument parsing** for host, port, and authentication configuration
- **Global state initialization** of FastAPI app, LocalRuntime instance, and ResponseManager
- **Uvicorn server configuration** and process launching

The startup system ensures the server is properly configured before accepting client connections, with required authentication tokens and customizable network bindings.

## Entry Points

SWE-ReX provides two entry points for starting the server:

| Entry Point | Configuration | Purpose |
|-------------|---------------|---------|
| `swerex-remote` | Defined in `pyproject.toml` | Primary CLI command installed with package |
| `python -m swerex` | Via `__main__.py` | Direct module execution alternative |

Both entry points call the `main()` function in [src/swerex/server.py:193-218]().

### Entry Point Flow

```mermaid
graph LR
    CLI["swerex-remote<br/>CLI command"] --> Main["main()"]
    Module["python -m swerex"] --> MainPy["__main__.py"] --> Main
    Main --> ArgParse["Argument<br/>Parsing"]
    ArgParse --> Version{"-v or<br/>--version?"}
    Version -->|Yes| PrintVersion["Print __version__<br/>and exit"]
    Version -->|No| ParseArgs["Parse host, port,<br/>auth-token"]
    ParseArgs --> SetGlobal["Set global<br/>AUTH_TOKEN"]
    SetGlobal --> Uvicorn["uvicorn.run()"]
```

**Entry Point Execution Flow**

Sources: [src/swerex/__main__.py:1-4](), [src/swerex/server.py:193-218]()

## Command-Line Interface

The server accepts the following command-line arguments:

### Argument Specification

| Argument | Type | Default | Required | Description |
|----------|------|---------|----------|-------------|
| `-v, --version` | flag | N/A | No | Display version and exit |
| `--host` | string | `0.0.0.0` | No | Host address to bind server |
| `--port` | integer | `8000` | No | TCP port number |
| `--auth-token` | string | N/A | **Yes** | Authentication token for API requests |

### Version Handling

The version flag uses a separate `argparse.ArgumentParser` to check for version requests before parsing other arguments. This ensures that combining `--version` with other arguments results in an error:

```mermaid
sequenceDiagram
    participant User
    participant VersionParser as "version_parser"
    participant MainParser as "parser"
    participant System
    
    User->>VersionParser: "Parse arguments"
    VersionParser->>VersionParser: "Check for -v/--version"
    
    alt version flag present
        VersionParser->>VersionParser: "Check remaining_args"
        alt remaining_args not empty
            VersionParser->>System: "Print error and exit(1)"
        else remaining_args empty
            VersionParser->>System: "Print __version__ and return"
        end
    else no version flag
        VersionParser->>MainParser: "Parse remaining_args"
        MainParser->>MainParser: "Validate required auth-token"
        MainParser->>System: "Continue to uvicorn.run()"
    end
```

**Version Flag Handling Sequence**

The version is imported from [src/swerex/__init__.py:1]() as `__version__` and printed to stdout.

Sources: [src/swerex/server.py:196-206]()

### Argument Parsing Implementation

```mermaid
graph TB
    Main["main() function"] --> VP["version_parser<br/>ArgumentParser"]
    Main --> MP["parser<br/>ArgumentParser"]
    
    VP --> VFlag["add_argument<br/>-v, --version"]
    VP --> PKA["parse_known_args()"]
    
    PKA --> VArgs["version_args"]
    PKA --> RArgs["remaining_args"]
    
    MP --> HArg["--host<br/>default: 0.0.0.0"]
    MP --> PArg["--port<br/>default: 8000"]
    MP --> AArg["--auth-token<br/>required: True"]
    
    MP --> Parse["parse_args<br/>remaining_args"]
    Parse --> Args["args namespace"]
    
    Args --> Global["Set global AUTH_TOKEN"]
    Args --> Uvi["uvicorn.run<br/>host, port"]
```

**Argument Parser Configuration**

Sources: [src/swerex/server.py:196-217]()

## Server Initialization

The FastAPI application and its dependencies are initialized at module import time, before the `main()` function executes. This initialization creates global singleton instances that persist for the server's lifetime.

### Module-Level Initialization

The following global objects are created when [src/swerex/server.py]() is imported:

| Object | Type | Line | Purpose |
|--------|------|------|---------|
| `app` | `FastAPI` | 31 | FastAPI application instance |
| `runtime` | `LocalRuntime` | 32 | Runtime instance for command execution |
| `AUTH_TOKEN` | `str` | 34 | Empty string, set during startup |
| `api_key_header` | `APIKeyHeader` | 35 | Security scheme for authentication |
| `response_manager` | `ResponseManager` | 64 | Idempotency cache for requests |

```mermaid
graph TB
    Import["Import server.py"] --> CreateApp["app = FastAPI()"]
    Import --> CreateRuntime["runtime = LocalRuntime()"]
    Import --> CreateAuth["AUTH_TOKEN = ''"]
    Import --> CreateHeader["api_key_header<br/>= APIKeyHeader"]
    Import --> CreateRM["response_manager<br/>= ResponseManager()"]
    
    CreateApp --> RegisterMiddleware["Register middleware:<br/>authenticate, handle_request_id"]
    CreateApp --> RegisterHandlers["Register exception_handler"]
    CreateApp --> RegisterEndpoints["Register endpoints:<br/>/create_session, /run_in_session, etc."]
    
    CreateRuntime --> LocalRT["LocalRuntime instance<br/>manages BashSessions"]
    
    CreateRM --> LastReq["last_processed_request_id: None"]
    CreateRM --> LastResp["last_processed_response: None"]
```

**Module Import Initialization Sequence**

Sources: [src/swerex/server.py:31-64]()

### Global State Management

The server uses module-level global variables to maintain state:

**AUTH_TOKEN**  
Initially set to an empty string at [src/swerex/server.py:34](). The `main()` function modifies this global variable with the value from `--auth-token`:

```python
global AUTH_TOKEN
AUTH_TOKEN = args.auth_token
```

This pattern allows the middleware functions (defined at module level) to access the authentication token configured at runtime.

**LocalRuntime Instance**  
A single `LocalRuntime` instance at [src/swerex/server.py:32]() handles all command execution. This instance:
- Manages multiple `BashSession` objects in a dictionary
- Processes file operations (read, write, upload)
- Persists for the server's entire lifetime
- Is shared across all concurrent requests

**ResponseManager Instance**  
The `ResponseManager` at [src/swerex/server.py:64]() provides request idempotency by caching the last processed request and its response. See [Authentication and Middleware](#5.2) for implementation details.

Sources: [src/swerex/server.py:29-64](), [src/swerex/server.py:215-216]()

## Uvicorn Configuration

The server uses Uvicorn as its ASGI server. The configuration and startup occurs in the final lines of `main()`:

### Uvicorn Invocation

```mermaid
graph LR
    Main["main() function"] --> Import["import uvicorn"]
    Import --> Config["Configure arguments"]
    Config --> Run["uvicorn.run()"]
    
    Run --> App["app: FastAPI instance"]
    Run --> Host["host: from --host arg"]
    Run --> Port["port: from --port arg"]
    
    App --> Workers["Default single worker"]
    App --> ASGI["ASGI protocol handler"]
```

**Uvicorn Configuration Flow**

The call at [src/swerex/server.py:217]() is:

```python
uvicorn.run(app, host=args.host, port=args.port)
```

### Configuration Parameters

| Parameter | Value | Source | Notes |
|-----------|-------|--------|-------|
| `app` | FastAPI instance | [src/swerex/server.py:31]() | Pre-initialized at module level |
| `host` | `args.host` | CLI argument | Default `0.0.0.0` binds to all interfaces |
| `port` | `args.port` | CLI argument | Default `8000` |
| `workers` | 1 (implicit) | Not specified | Single worker process |
| `reload` | False (implicit) | Not specified | No auto-reload in production |

The server runs in synchronous mode with a single worker process. This is appropriate because:
- The `LocalRuntime` instance is stateful and manages session state
- Multiple workers would require shared state management
- The design assumes one runtime per server instance

Sources: [src/swerex/server.py:194-217]()

## Complete Startup Sequence

The following diagram shows the complete flow from command invocation to server ready:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "swerex-remote<br/>or python -m"
    participant Main as "main()"
    participant ArgParse as "argparse"
    participant Module as "server.py<br/>module"
    participant Uvicorn
    
    User->>CLI: "Execute command"
    CLI->>Module: "Import server.py"
    
    Note over Module: Module-level initialization
    Module->>Module: "app = FastAPI()"
    Module->>Module: "runtime = LocalRuntime()"
    Module->>Module: "response_manager = ResponseManager()"
    Module->>Module: "Register middleware and endpoints"
    
    CLI->>Main: "Call main()"
    Main->>ArgParse: "Create version_parser"
    ArgParse-->>Main: "version_args, remaining_args"
    
    alt version flag present
        Main->>User: "Print version and exit"
    else normal startup
        Main->>ArgParse: "Create main parser"
        ArgParse-->>Main: "args (host, port, auth_token)"
        Main->>Main: "AUTH_TOKEN = args.auth_token"
        Main->>Uvicorn: "uvicorn.run(app, host, port)"
        Uvicorn->>Uvicorn: "Bind to host:port"
        Uvicorn->>Uvicorn: "Start ASGI event loop"
        Uvicorn-->>User: "Server ready"
    end
```

**Complete Server Startup Sequence**

Sources: [src/swerex/server.py:1-218](), [src/swerex/__main__.py:1-4]()

## Example Invocations

**Basic startup with default host and port:**
```bash
swerex-remote --auth-token my_secret_token
```

**Custom host and port:**
```bash
swerex-remote --host 127.0.0.1 --port 9000 --auth-token my_secret_token
```

**Check version:**
```bash
swerex-remote --version
```

**Direct module execution:**
```bash
python -m swerex --auth-token my_secret_token
```

After startup, the server listens for HTTP requests and processes them through the middleware stack (authentication, idempotency) before delegating to endpoint handlers. See [API Endpoints](#5.1) for details on available routes.

Sources: [src/swerex/server.py:193-218]()

---

# Page: Session and Command Execution

# Session and Command Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



This document describes how SWE-ReX executes commands and manages shell sessions. It covers the session lifecycle, command execution flow, parsing and validation, and the different execution modes available. For details on specific aspects, see [Bash Session Management](#6.1), [Command Parsing and Validation](#6.2), [Interactive Command Handling](#6.3), and [Exit Code Handling](#6.4).

## Purpose and Scope

This page explains the core execution mechanisms in SWE-ReX, focusing on how `LocalRuntime` manages `BashSession` instances and executes commands. The execution system handles both persistent shell sessions (via `BashSession` and `pexpect`) and one-off commands (via `subprocess`). This document provides an overview of the architecture and execution flow, while child pages cover implementation details.

Sources: [src/swerex/runtime/local.py:1-477]()

## Session Architecture

SWE-ReX provides two execution mechanisms through `LocalRuntime`:

| Mechanism | Implementation | Use Case | Persistence |
|-----------|---------------|----------|-------------|
| **Shell Sessions** | `BashSession` + `pexpect.spawn` | Interactive workflows, stateful commands | Persistent until explicitly closed |
| **Direct Execution** | `subprocess.run` | One-off commands, scripts | No state preservation |

The `LocalRuntime` class maintains a dictionary of active sessions and delegates to the appropriate execution mechanism:

```python
class LocalRuntime(AbstractRuntime):
    def __init__(self, *, logger: logging.Logger | None = None, **kwargs: Any):
        self._sessions: dict[str, Session] = {}
```

Sources: [src/swerex/runtime/local.py:364-376]()

### Session Management

```mermaid
graph TB
    subgraph LocalRuntime["LocalRuntime"]
        Sessions["_sessions: dict[str, Session]"]
        CreateSession["create_session()"]
        RunInSession["run_in_session()"]
        CloseSession["close_session()"]
    end
    
    subgraph SessionInstances["Session Instances"]
        Session1["BashSession('default')"]
        Session2["BashSession('ipython')"]
        Session3["BashSession('gdb')"]
    end
    
    subgraph Shells["pexpect Shells"]
        Shell1["pexpect.spawn('/usr/bin/env bash')"]
        Shell2["pexpect.spawn('/usr/bin/env bash')"]
        Shell3["pexpect.spawn('/usr/bin/env bash')"]
    end
    
    Sessions --> Session1
    Sessions --> Session2
    Sessions --> Session3
    
    Session1 --> Shell1
    Session2 --> Shell2
    Session3 --> Shell3
    
    CreateSession --> Sessions
    RunInSession --> Sessions
    CloseSession --> Sessions
```

**Session Isolation**: Each `BashSession` instance spawns an independent bash shell with its own environment, variables, and working directory. Sessions are identified by unique names (default: `"default"`).

Sources: [src/swerex/runtime/local.py:364-416](), [tests/test_execution.py:196-219]()

## Command Execution Flow

The following sequence diagram illustrates the complete flow from command submission to observation return:

```mermaid
sequenceDiagram
    participant Client as "AI Agent/Client"
    participant Runtime as "LocalRuntime"
    participant Session as "BashSession"
    participant Validator as "_check_bash_command()"
    participant Parser as "_split_bash_command()"
    participant Shell as "pexpect.spawn"
    
    Note over Client,Shell: Session Creation Phase
    Client->>Runtime: create_session(CreateBashSessionRequest)
    Runtime->>Session: Create BashSession instance
    Runtime->>Session: start()
    Session->>Shell: spawn("/usr/bin/env bash")
    Session->>Shell: Set PS1='SHELLPS1PREFIX'
    Session->>Shell: Source startup files (optional)
    Shell-->>Session: CreateBashSessionResponse
    Session-->>Runtime: Output from startup
    Runtime-->>Client: Session created
    
    Note over Client,Shell: Command Execution Phase
    Client->>Runtime: run_in_session(BashAction)
    Runtime->>Session: run(action)
    Session->>Validator: Check syntax
    Validator-->>Session: Valid / BashIncorrectSyntaxError
    Session->>Parser: Split into individual commands
    Parser-->>Session: List of commands
    Session->>Shell: sendline(joined_commands)
    Session->>Shell: expect(PS1 or expect_string)
    Shell-->>Session: Output (shell.before)
    Session->>Session: _strip_control_chars()
    Session->>Shell: Echo $? for exit code
    Shell-->>Session: Exit code
    Session-->>Runtime: BashObservation
    Runtime-->>Client: Observation(output, exit_code)
    
    Note over Client,Shell: Session Cleanup Phase
    Client->>Runtime: close_session(CloseSessionRequest)
    Runtime->>Session: close()
    Session->>Shell: close()
    Shell-->>Session: Shell terminated
    Session-->>Runtime: CloseBashSessionResponse
    Runtime->>Runtime: Delete from _sessions dict
    Runtime-->>Client: Session closed
```

Sources: [src/swerex/runtime/local.py:217-350](), [src/swerex/runtime/local.py:389-416]()

## Execution Modes

`BashSession` supports three distinct execution modes, determined by the `BashAction` properties:

### Normal Command Mode

Default mode for standard bash commands. Commands are validated, parsed, executed, and exit codes are retrieved.

```python
action = BashAction(command="ls -la", check="raise")
observation = await runtime.run_in_session(action)
# observation.exit_code is populated
```

**Flow**: `run()` → `_run_normal()` → syntax check → split commands → execute → retrieve exit code

Sources: [src/swerex/runtime/local.py:273-350]()

### Interactive Command Mode

For commands that don't return to the bash prompt immediately (e.g., `python`, `gdb`, `ipython`). Set `is_interactive_command=True` and provide expected prompts.

```python
action = BashAction(
    command="python",
    is_interactive_command=True,
    expect=[">>> "]
)
observation = await runtime.run_in_session(action)
# Shell is now in Python REPL
```

**Flow**: `run()` → `_run_interactive()` → execute → expect custom prompt (no exit code retrieval)

Sources: [src/swerex/runtime/local.py:244-271](), [tests/test_execution.py:146-152]()

### Interactive Quit Mode

For exiting interactive sessions. Set `is_interactive_quit=True` to restore normal bash operation.

```python
action = BashAction(
    command="quit()",
    is_interactive_quit=True
)
observation = await runtime.run_in_session(action)
# Back to normal bash prompt
```

**Flow**: Executes command → disables echo → resets terminal state → returns to PS1

Sources: [src/swerex/runtime/local.py:258-271]()

### Interrupt Mode

For interrupting long-running or hung commands. Uses `BashInterruptAction` instead of `BashAction`.

```python
action = BashInterruptAction(n_retry=3, timeout=2.0)
observation = await runtime.run_in_session(action)
# Command interrupted via Ctrl+C
```

**Flow**: Sends SIGINT → expects prompt or custom string → falls back to Ctrl+Z + kill if needed

Sources: [src/swerex/runtime/local.py:185-216](), [tests/test_execution.py:358-376]()

## Command Lifecycle

The following diagram maps the command lifecycle to specific code functions:

```mermaid
graph TB
    Start["BashAction received"]
    
    Start --> CheckInit{"Shell initialized?"}
    CheckInit -->|No| Error1["Raise SessionNotInitializedError"]
    CheckInit -->|Yes| CheckMode{"Execution mode?"}
    
    CheckMode -->|Interrupt| Interrupt["interrupt()"]
    CheckMode -->|Interactive| Interactive["_run_interactive()"]
    CheckMode -->|Normal| Normal["_run_normal()"]
    
    subgraph NormalFlow["Normal Execution Flow"]
        Normal --> Validate["_check_bash_command()"]
        Validate -->|Invalid| Error2["Raise BashIncorrectSyntaxError"]
        Validate -->|Valid| Split["_split_bash_command()"]
        Split --> Join["Join with ';'"]
        Join --> Send1["shell.sendline()"]
        Send1 --> Expect1["shell.expect(PS1)"]
        Expect1 -->|Timeout| Error3["Raise CommandTimeoutError"]
        Expect1 -->|Success| GetExitCode{"action.check?"}
        GetExitCode -->|ignore| Return1["Return BashObservation"]
        GetExitCode -->|raise/silent| ExitCode["Echo $? and parse"]
        ExitCode --> CheckCode{"exit_code != 0?"}
        CheckCode -->|Yes + raise| Error4["Raise NonZeroExitCodeError"]
        CheckCode -->|No or silent| Return2["Return BashObservation"]
    end
    
    subgraph InteractiveFlow["Interactive Execution Flow"]
        Interactive --> Send2["shell.sendline()"]
        Send2 --> Expect2["shell.expect(custom_prompt)"]
        Expect2 -->|Timeout| Error5["Raise CommandTimeoutError"]
        Expect2 -->|Success| CheckQuit{"is_interactive_quit?"}
        CheckQuit -->|Yes| ResetState["Reset terminal echo"]
        CheckQuit -->|No| Return3["Return BashObservation"]
        ResetState --> Return3
    end
    
    subgraph InterruptFlow["Interrupt Execution Flow"]
        Interrupt --> SendIntr["shell.sendintr()"]
        SendIntr --> ExpectIntr["shell.expect()"]
        ExpectIntr -->|Success| Return4["Return BashObservation"]
        ExpectIntr -->|Retry exhausted| Fallback["Ctrl+Z + kill -9"]
        Fallback --> Return4
    end
    
    style Start fill:#e1f5ff
    style Error1 fill:#ffcccc
    style Error2 fill:#ffcccc
    style Error3 fill:#ffcccc
    style Error4 fill:#ffcccc
    style Error5 fill:#ffcccc
```

Sources: [src/swerex/runtime/local.py:217-350]()

## Command Parsing and Validation

Before execution, commands undergo two processing steps:

### Syntax Validation

The `_check_bash_command()` function validates bash syntax using bash's `-n` flag:

```python
def _check_bash_command(command: str) -> None:
    """Check if a bash command is valid. Raises BashIncorrectSyntaxError if it's not."""
    _unique_string = "SOUNIQUEEOF"
    cmd = f"/usr/bin/env bash -n << '{_unique_string}'\n{command}\n{_unique_string}"
    result = subprocess.run(cmd, shell=True, capture_output=True)
    if result.returncode == 0:
        return
    # Raise BashIncorrectSyntaxError with stdout/stderr
```

This prevents execution of syntactically invalid commands and provides clear error messages.

Sources: [src/swerex/runtime/local.py:100-114](), [tests/test_runtime.py:67-79]()

### Command Splitting

The `_split_bash_command()` function uses `bashlex` to parse commands and split them correctly:

```python
def _split_bash_command(inpt: str) -> list[str]:
    """Split a bash command with linebreaks, escaped newlines, and heredocs."""
    parsed = bashlex.parse(inpt)
    cmd_strings = []
    for cmd in parsed:
        start, end = find_range(cmd)
        cmd_strings.append(inpt[start:end])
    return cmd_strings
```

This handles:
- Line breaks: `"cmd1\ncmd2"` → `["cmd1", "cmd2"]`
- Escaped newlines: `"cmd1\\\n asdf"` → `["cmd1\\\n asdf"]` (single command)
- Heredocs: `"cmd1<<EOF\na\nEOF"` → `["cmd1<<EOF\na\nEOF"]` (single command)

The split commands are joined with `; ` before execution to avoid multiple PS1 prompts.

Sources: [src/swerex/runtime/local.py:58-92](), [tests/test_runtime.py:7-65]()

### Fallback Handling

When `bashlex` fails (due to bugs or edge cases), a fallback mechanism adds a unique terminator string:

```python
try:
    individual_commands = _split_bash_command(action.command)
except Exception as e:
    self.logger.error("Bashlex fail: %s", e)
    action.command += f"\n TMPEXITCODE=$? ; sleep 0.1; echo -n '{self._UNIQUE_STRING}' ; (exit $TMPEXITCODE)"
    fallback_terminator = True
```

The shell then expects `_UNIQUE_STRING` instead of PS1 to determine command completion.

Sources: [src/swerex/runtime/local.py:295-309]()

## Direct Command Execution

For commands that don't require persistent state, `LocalRuntime.execute()` provides direct execution via `subprocess.run`:

```python
async def execute(self, command: Command) -> CommandResponse:
    """Executes a command (independent of any shell session)."""
    result = subprocess.run(
        command.command,
        shell=command.shell,
        timeout=command.timeout,
        env=command.env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT if command.merge_output_streams else subprocess.PIPE,
        cwd=command.cwd,
    )
    return CommandResponse(
        stdout=result.stdout.decode(errors="backslashreplace"),
        stderr=result.stderr.decode(errors="backslashreplace") if result.stderr is not None else "",
        exit_code=result.returncode,
    )
```

**Key Differences from Sessions**:
- No state preservation between commands
- No PS1 handling or interactive support
- Simpler exit code retrieval
- Suitable for standalone scripts and utilities

Sources: [src/swerex/runtime/local.py:418-451](), [tests/test_execution.py:47-73]()

## Session Isolation and Concurrency

Multiple sessions operate independently within the same `LocalRuntime`:

```mermaid
graph LR
    subgraph Runtime["LocalRuntime Instance"]
        Sessions["_sessions dict"]
    end
    
    subgraph Session1["BashSession 'shell1'"]
        Var1["Environment: x=42"]
        Shell1["pexpect.spawn"]
    end
    
    subgraph Session2["BashSession 'shell2'"]
        Var2["Environment: y=24"]
        Shell2["pexpect.spawn"]
    end
    
    Sessions --> Session1
    Sessions --> Session2
    
    Session1 -.Independent.-> Session2
```

Each session has:
- **Isolated environment**: Variables set in one session don't affect others
- **Independent working directory**: `cd` in one session doesn't change others
- **Separate process tree**: Background jobs are session-specific

Sources: [src/swerex/runtime/local.py:374-383](), [tests/test_execution.py:196-219]()

## Output Processing

All command output undergoes control character stripping via `_strip_control_chars()`:

```python
def _strip_control_chars(s: str) -> str:
    """Remove ANSI escape codes and normalize line endings."""
    ansi_escape = re.compile(r"\x1B[@-_][0-?]*[ -/]*[@-~]")
    return ansi_escape.sub("", s).replace("\r\n", "\n")
```

This removes:
- ANSI color codes and escape sequences
- Carriage returns (converts `\r\n` to `\n`)
- Cursor movement commands

The cleaned output ensures consistent parsing regardless of terminal capabilities.

Sources: [src/swerex/runtime/local.py:95-97]()

## Exception Handling

The execution system raises specific exceptions for different error conditions:

| Exception | Trigger | Location |
|-----------|---------|----------|
| `SessionNotInitializedError` | Running command before `start()` | [src/swerex/runtime/local.py:229-231]() |
| `BashIncorrectSyntaxError` | Invalid bash syntax | [src/swerex/runtime/local.py:100-114]() |
| `CommandTimeoutError` | Command exceeds timeout | [src/swerex/runtime/local.py:254-256]() |
| `NonZeroExitCodeError` | Non-zero exit with `check="raise"` | [src/swerex/runtime/local.py:237-241]() |
| `NoExitCodeError` | Cannot retrieve exit code | [src/swerex/runtime/local.py:329-335]() |
| `SessionExistsError` | Creating duplicate session | [src/swerex/runtime/local.py:391-393]() |
| `SessionDoesNotExistError` | Operating on non-existent session | [src/swerex/runtime/local.py:404-406]() |

For details on exception propagation in distributed setups, see [Remote Exception Transfer](#7.2).

Sources: [src/swerex/exceptions.py:1-53](), [src/swerex/runtime/local.py:217-350]()

## PS1 Prompt Management

`BashSession` uses a custom PS1 prompt (`"SHELLPS1PREFIX"`) to reliably detect command completion:

```python
async def start(self) -> CreateBashSessionResponse:
    """Spawn the session, source any startupfiles and set the PS1."""
    self._shell = pexpect.spawn(
        "/usr/bin/env bash",
        encoding="utf-8",
        codec_errors="backslashreplace",
        echo=False,
        env=dict(os.environ.copy(), **{"PS1": self._ps1, "PS2": "", "PS0": ""}),
    )
    # Source startup files and reset PS1
    cmds += self._get_reset_commands()
```

The custom PS1 enables:
- **Reliable command completion detection**: `shell.expect(self._ps1)` waits for the prompt
- **Clean output parsing**: The predictable prompt is easily stripped from output
- **Multi-line command support**: PS2 is set to empty string to avoid confusion

Sources: [src/swerex/runtime/local.py:137-174](), [src/swerex/runtime/local.py:148-154]()

---

# Page: Bash Session Management

# Bash Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)

</details>



## Purpose and Scope

This page documents the `BashSession` class and its lifecycle management within the LocalRuntime system. BashSession provides a REPL-like interface to bash shells using `pexpect`, enabling interactive command execution with state persistence across multiple commands.

For information about command parsing and validation, see [Command Parsing and Validation](#6.2). For interactive command handling (ipython, gdb, etc.), see [Interactive Command Handling](#6.3). For exit code retrieval strategies, see [Exit Code Handling](#6.4).

**Sources:** [src/swerex/runtime/local.py:128-362]()

## BashSession Class Architecture

The `BashSession` class represents a single interactive bash shell instance controlled via `pexpect`. It implements the abstract `Session` interface and manages the lifecycle of a bash process.

### Core Components

```mermaid
classDiagram
    class Session {
        <<abstract>>
        +start() CreateSessionResponse
        +run(action) Observation
        +close() CloseSessionResponse
    }
    
    class BashSession {
        -_ps1: str
        -_shell: pexpect.spawn | None
        -request: CreateBashSessionRequest
        -logger: Logger
        +shell: pexpect.spawn
        +start() CreateBashSessionResponse
        +run(action) BashObservation
        +close() CloseBashSessionResponse
        +interrupt(action) BashObservation
        +interact() void
        -_run_normal(action) BashObservation
        -_run_interactive(action) BashObservation
        -_get_reset_commands() list[str]
        -_eat_following_output(timeout) str
    }
    
    class pexpect_spawn["pexpect.spawn"] {
        +sendline(command)
        +expect(pattern, timeout)
        +sendintr()
        +sendcontrol(char)
        +before: str
        +close()
    }
    
    class CreateBashSessionRequest {
        +session: str
        +session_type: str
        +startup_source: list[str]
        +startup_timeout: float
    }
    
    Session <|-- BashSession
    BashSession --> pexpect_spawn : controls
    BashSession --> CreateBashSessionRequest : configured by
```

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_ps1` | `str` | Custom prompt string used to detect command completion |
| `_shell` | `pexpect.spawn \| None` | The underlying pexpect process, `None` until initialized |
| `request` | `CreateBashSessionRequest` | Configuration for startup files and timeouts |
| `_UNIQUE_STRING` | `str` (class constant) | Fallback terminator for bashlex failures |

**Sources:** [src/swerex/runtime/local.py:128-147](), [src/swerex/runtime/local.py:117-126]()

## Session Lifecycle

### Initialization

BashSession objects are instantiated but not started during construction. The shell process is spawned later during the `start()` method call.

```mermaid
sequenceDiagram
    participant LR as LocalRuntime
    participant BS as BashSession
    participant PS as pexpect.spawn
    
    Note over LR,PS: Session Creation Phase
    LR->>BS: __init__(CreateBashSessionRequest)
    Note over BS: _shell = None (not started)
    BS-->>LR: BashSession instance
    
    LR->>BS: start()
    BS->>PS: spawn("/usr/bin/env bash")
    Note over PS: Process created with<br/>PS1, PS2, PS0 env vars
    BS->>BS: sleep(0.3) for stabilization
    
    alt startup_source provided
        BS->>PS: sendline("source /path/to/file")
        BS->>PS: expect(_ps1)
    end
    
    BS->>PS: sendline(reset commands)
    PS-->>BS: Output before prompt
    BS-->>LR: CreateBashSessionResponse(output)
```

**Sources:** [src/swerex/runtime/local.py:131-140](), [src/swerex/runtime/local.py:156-174]()

### Startup and PS1 Configuration

The `start()` method performs critical initialization to establish a reliable command execution environment:

1. **Spawn Process**: Creates a bash process with `pexpect.spawn` using `/usr/bin/env bash`
2. **Environment Variables**: Sets `PS1`, `PS2`, and `PS0` to controlled values
3. **Source Startup Files**: Optionally sources shell configuration files from `request.startup_source`
4. **Reset Prompts**: Explicitly sets prompt variables to ensure consistency

```python
# Startup command construction (simplified)
cmds = []
if self.request.startup_source:
    cmds += [f"source {path}" for path in self.request.startup_source]
    cmds += ["sleep 0.3"]
cmds += self._get_reset_commands()  # Export PS1, PS2, PS0
cmd = " ; ".join(cmds)
```

The custom PS1 value (`"SHELLPS1PREFIX"`) serves as a unique marker for detecting command completion. This is essential for the `expect()` mechanism in pexpect.

**Sources:** [src/swerex/runtime/local.py:156-174](), [src/swerex/runtime/local.py:148-154](), [src/swerex/runtime/local.py:137]()

### Prompt Reset Commands

The `_get_reset_commands()` method returns bash commands to configure the shell prompt system:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PS1` | `"SHELLPS1PREFIX"` | Primary prompt - used for command completion detection |
| `PS2` | `""` | Continuation prompt - disabled to avoid confusion |
| `PS0` | `""` | Pre-command prompt - disabled (bash 4.4+) |

**Sources:** [src/swerex/runtime/local.py:148-154]()

### Closing Sessions

The `close()` method terminates the underlying pexpect process and cleans up resources:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: __init__()
    Uninitialized --> Running: start()
    Running --> Running: run(action)
    Running --> Closed: close()
    Closed --> [*]
    
    note right of Uninitialized
        _shell = None
    end note
    
    note right of Running
        _shell = pexpect.spawn
        Can execute commands
    end note
    
    note right of Closed
        _shell = None
        Process terminated
    end note
```

**Sources:** [src/swerex/runtime/local.py:352-357]()

## pexpect Integration

### Spawn Configuration

BashSession configures `pexpect.spawn` with specific parameters to ensure reliable command execution:

```python
self._shell = pexpect.spawn(
    "/usr/bin/env bash",
    encoding="utf-8",
    codec_errors="backslashreplace",
    echo=False,
    env=dict(os.environ.copy(), **{"PS1": self._ps1, "PS2": "", "PS0": ""}),
)
```

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `encoding` | `"utf-8"` | Handle text output directly without manual decoding |
| `codec_errors` | `"backslashreplace"` | Gracefully handle invalid UTF-8 sequences |
| `echo` | `False` | Disable terminal echo to prevent command duplication |
| `env` | Modified environment | Set prompt variables before bash initialization |

**Sources:** [src/swerex/runtime/local.py:158-164]()

### Command Execution Pattern

The core execution pattern uses `sendline()` to send commands and `expect()` to wait for completion:

```mermaid
sequenceDiagram
    participant BS as BashSession
    participant Shell as pexpect.spawn
    
    Note over BS,Shell: Normal Command Execution
    BS->>Shell: sendline(command)
    Shell->>Shell: Execute command
    Shell->>Shell: Write output
    Shell->>Shell: Display PS1 prompt
    BS->>Shell: expect(PS1 or expect_string)
    Shell-->>BS: shell.before (output)
    
    Note over BS,Shell: Exit Code Retrieval
    BS->>Shell: sendline("echo EXITCODESTART$?EXITCODEEND")
    BS->>Shell: expect("EXITCODEEND")
    Shell-->>BS: Parse exit code from before
    BS->>Shell: expect(PS1)
```

The `shell.before` attribute contains all output captured before the expected pattern was matched, which becomes the command's output.

**Sources:** [src/swerex/runtime/local.py:273-350]()

### Output Cleaning

Raw pexpect output contains ANSI escape codes and control characters. The `_strip_control_chars()` function removes these:

```python
def _strip_control_chars(s: str) -> str:
    ansi_escape = re.compile(r"\x1B[@-_][0-?]*[ -/]*[@-~]")
    return ansi_escape.sub("", s).replace("\r\n", "\n")
```

**Sources:** [src/swerex/runtime/local.py:95-97]()

### Output Consumption

The `_eat_following_output()` method consumes any buffered output after command completion:

```mermaid
graph LR
    A["Command completes"] --> B["sleep(timeout)"]
    B --> C["read_nonblocking()"]
    C --> D["Strip control chars"]
    D --> E["Return buffered output"]
    
    C -->|TIMEOUT exception| F["Return empty string"]
```

This is necessary because some commands produce trailing output after displaying the prompt.

**Sources:** [src/swerex/runtime/local.py:176-183]()

## Session State Management

### Shell Property

The `shell` property provides safe access to the underlying pexpect process:

```python
@property
def shell(self) -> pexpect.spawn:
    if self._shell is None:
        msg = "shell not initialized"
        raise RuntimeError(msg)
    return self._shell
```

This prevents accidental access to an uninitialized shell and provides clear error messages.

**Sources:** [src/swerex/runtime/local.py:141-146]()

### Interrupt Handling

The `interrupt()` method provides mechanisms to regain control of a running command:

```mermaid
graph TD
    A["interrupt() called"] --> B["Loop n_retry times"]
    B --> C["sendintr()"]
    C --> D["expect(patterns)"]
    D -->|Success| E["Return output"]
    D -->|Timeout| F["Continue loop"]
    F --> B
    B -->|All retries failed| G["Fallback: Ctrl+Z"]
    G --> H["Send to background"]
    H --> I["kill -9 %1"]
    I --> J["expect(patterns)"]
    J -->|Success| E
    J -->|Timeout| K["Raise TIMEOUT"]
```

The interrupt mechanism tries `sendintr()` (Ctrl+C) multiple times before falling back to suspending the process with Ctrl+Z and killing it.

**Sources:** [src/swerex/runtime/local.py:185-215]()

## Multiple Session Support in LocalRuntime

### Session Registry

`LocalRuntime` maintains a dictionary of active sessions, enabling concurrent management of multiple independent bash environments:

```mermaid
graph TB
    subgraph LocalRuntime
        SD["_sessions: dict[str, Session]"]
    end
    
    subgraph "Session Instances"
        BS1["BashSession 'default'"]
        BS2["BashSession 'ipython'"]
        BS3["BashSession 'gdb'"]
    end
    
    subgraph "pexpect Processes"
        P1["bash process 1"]
        P2["bash process 2"]
        P3["bash process 3"]
    end
    
    SD -->|"'default'"| BS1
    SD -->|"'ipython'"| BS2
    SD -->|"'gdb'"| BS3
    
    BS1 --> P1
    BS2 --> P2
    BS3 --> P3
```

**Sources:** [src/swerex/runtime/local.py:364-384]()

### Session Operations

LocalRuntime implements session lifecycle operations by delegating to the session registry:

| Operation | Method | Behavior |
|-----------|--------|----------|
| Create | `create_session()` | Instantiates BashSession, calls `start()`, stores in `_sessions` dict |
| Execute | `run_in_session()` | Looks up session by name, calls `session.run(action)` |
| Close | `close_session()` | Calls `session.close()`, removes from `_sessions` dict |

```mermaid
sequenceDiagram
    participant Client
    participant LR as LocalRuntime
    participant Dict as _sessions dict
    participant BS as BashSession
    
    Note over Client,BS: Create Session
    Client->>LR: create_session(CreateBashSessionRequest)
    LR->>LR: Check if session exists
    LR->>BS: new BashSession(request)
    LR->>BS: start()
    BS-->>LR: CreateBashSessionResponse
    LR->>Dict: sessions[name] = session
    LR-->>Client: CreateBashSessionResponse
    
    Note over Client,BS: Run Command
    Client->>LR: run_in_session(BashAction)
    LR->>Dict: sessions[action.session]
    Dict-->>LR: BashSession
    LR->>BS: run(action)
    BS-->>LR: BashObservation
    LR-->>Client: BashObservation
    
    Note over Client,BS: Close Session
    Client->>LR: close_session(request)
    LR->>Dict: sessions[request.session]
    Dict-->>LR: BashSession
    LR->>BS: close()
    LR->>Dict: del sessions[request.session]
    LR-->>Client: CloseSessionResponse
```

**Sources:** [src/swerex/runtime/local.py:389-416]()

### Exception Handling

Session operations raise specific exceptions for error conditions:

| Exception | Condition | Raised By |
|-----------|-----------|----------|
| `SessionExistsError` | Creating session with duplicate name | `create_session()` |
| `SessionDoesNotExistError` | Operating on non-existent session | `run_in_session()`, `close_session()` |
| `SessionNotInitializedError` | Running command before `start()` | `BashSession.run()` |

**Sources:** [src/swerex/runtime/local.py:389-416](), [src/swerex/exceptions.py:8-37]()

### Concurrent Session Isolation

Each BashSession maintains independent state through separate pexpect processes. Variables, working directories, and environment modifications in one session do not affect others:

```python
# Example from tests
await runtime.create_session(CreateBashSessionRequest(session="shell1"))
await runtime.create_session(CreateBashSessionRequest(session="shell2"))

await runtime.run_in_session(Action(command="x=42", session="shell1"))
await runtime.run_in_session(Action(command="y=24", session="shell2"))

# shell1 has x=42, shell2 has y=24
# They are completely isolated
```

**Sources:** [tests/test_execution.py:196-218]()

## Session Configuration

### CreateBashSessionRequest Parameters

Sessions are configured via `CreateBashSessionRequest`:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `session` | `str` | `"default"` | Unique identifier for the session |
| `session_type` | `str` | `"bash"` | Discriminator field (always "bash" for BashSession) |
| `startup_source` | `list[str]` | `[]` | List of file paths to source during startup |
| `startup_timeout` | `float` | `30.0` | Maximum time to wait for startup completion |

**Sources:** [src/swerex/runtime/abstract.py]() (inferred from usage patterns in [src/swerex/runtime/local.py:136]())

### Startup File Sourcing

When `startup_source` is provided, BashSession sources each file in order during initialization:

```bash
# Generated command for startup_source=["/home/user/.bashrc", "/project/setup.sh"]
source /home/user/.bashrc ; sleep 0.3 ; source /project/setup.sh ; sleep 0.3 ; export PS1='SHELLPS1PREFIX' ; export PS2='' ; export PS0=''
```

This allows sessions to inherit custom configurations, aliases, and environment variables from standard shell initialization files.

**Sources:** [src/swerex/runtime/local.py:166-172]()

---

# Page: Command Parsing and Validation

# Command Parsing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



This document covers the command parsing and validation mechanisms used in SWE-ReX to ensure safe and correct bash command execution. Before any command is executed in a `BashSession`, it undergoes syntax validation and may be split into multiple individual commands. This preprocessing step prevents syntax errors and enables proper handling of complex multi-line commands.

For information about the broader session execution lifecycle, see [Bash Session Management](#6.1). For details on how exit codes are retrieved after validation, see [Exit Code Handling](#6.4).

## Overview

Command parsing and validation occurs in two phases:

1. **Syntax Validation**: Commands are checked for bash syntax errors using `bash -n` before execution
2. **Command Splitting**: Multi-line input is parsed and split into individual commands to handle linebreaks, heredocs, and escaped newlines correctly

Both phases rely on the `bashlex` library for parsing bash syntax and are implemented as standalone functions in `LocalRuntime`.

Sources: [src/swerex/runtime/local.py:58-115]()

## Command Syntax Validation

### The `_check_bash_command` Function

The `_check_bash_command()` function validates bash syntax before execution by invoking a bash subprocess with the `-n` flag (syntax check without execution).

```mermaid
graph TB
    Input["Input: command string"]
    Wrap["Wrap in heredoc with unique EOF marker"]
    Execute["subprocess.run('/usr/bin/env bash -n')"]
    Check{Exit code == 0?}
    Success["Return (no error)"]
    Parse["Parse stdout/stderr"]
    Raise["Raise BashIncorrectSyntaxError<br/>with extra_info"]
    
    Input --> Wrap
    Wrap --> Execute
    Execute --> Check
    Check -->|Yes| Success
    Check -->|No| Parse
    Parse --> Raise
```

**Validation Process**

The function constructs a validation command using a heredoc to safely pass arbitrary input:

```bash
/usr/bin/env bash -n << 'SOUNIQUEEOF'
<command>
SOUNIQUEEOF
```

The unique EOF marker prevents conflicts with command content. The heredoc is quoted (`'SOUNIQUEEOF'`) to prevent variable expansion during validation.

Sources: [src/swerex/runtime/local.py:100-114]()

### Error Handling and Extra Information

When validation fails, a `BashIncorrectSyntaxError` is raised with:
- The original command
- Exit code from bash
- Stdout and stderr from the validation subprocess
- Structured `extra_info` dictionary containing `bash_stdout` and `bash_stderr` keys

This rich error information allows clients to understand exactly what syntax error occurred.

**Example:**
```python
# Attempting to validate "(a" raises:
# BashIncorrectSyntaxError with extra_info = {
#   "bash_stdout": "...",
#   "bash_stderr": "bash: line 2: unexpected EOF while looking for matching `)'"
# }
```

Sources: [src/swerex/runtime/local.py:109-114](), [src/swerex/exceptions.py:16-26](), [tests/test_runtime.py:67-74]()

## Command Splitting

### The `_split_bash_command` Function

The `_split_bash_command()` function parses a multi-line bash input string and splits it into individual commands. This is necessary because:

1. Commands separated by newlines should execute sequentially
2. Escaped newlines (`\\\n`) should be treated as line continuations (single command)
3. Heredocs can contain newlines that shouldn't trigger splits
4. Running multiple commands with newlines would return multiple PS1 prompts, breaking output parsing

```mermaid
graph TB
    Input["Input: Multi-line string"]
    Strip["Strip whitespace"]
    CheckEmpty{Empty or<br/>all comments?}
    ReturnEmpty["Return []"]
    Parse["bashlex.parse(input)"]
    Iterate["Iterate over parsed AST nodes"]
    FindRange["find_range(): Recursively find<br/>start/end positions"]
    Extract["Extract substring[start:end]"]
    Append["Append to cmd_strings list"]
    Return["Return list of commands"]
    
    Input --> Strip
    Strip --> CheckEmpty
    CheckEmpty -->|Yes| ReturnEmpty
    CheckEmpty -->|No| Parse
    Parse --> Iterate
    Iterate --> FindRange
    FindRange --> Extract
    Extract --> Append
    Append -->|More nodes| Iterate
    Append -->|Done| Return
```

**Position-Based Extraction**

The function uses `bashlex.parse()` to create an Abstract Syntax Tree (AST) of the input. Each AST node has a `pos` attribute indicating its `(start, end)` character positions in the original string. The `find_range()` helper recursively traverses node parts to find the full range of each top-level command, including all heredocs and line continuations.

Sources: [src/swerex/runtime/local.py:58-92]()

### Handling Special Cases

The splitting logic correctly handles several complex bash constructs:

| Construct | Example | Split Result | Explanation |
|-----------|---------|--------------|-------------|
| Simple newline | `"cmd1\ncmd2"` | `["cmd1", "cmd2"]` | Two separate commands |
| Escaped newline | `"cmd1\\\n asdf"` | `["cmd1\\\n asdf"]` | Line continuation (one command) |
| Heredoc | `"cmd1<<EOF\na\nb\nEOF"` | `["cmd1<<EOF\na\nb\nEOF"]` | Heredoc content preserved |
| Multiple heredocs | `"cmd1<<EOF\na\nEOF\ncmd2"` | `["cmd1<<EOF\na\nEOF", "cmd2"]` | Each heredoc with its command |
| Quoted newlines | `"cmd1 'a\nb'"` | `["cmd1 'a\nb'"]` | Newlines inside quotes preserved |
| Blank lines | `"\n\n\n"` | `[]` | Empty input returns empty list |
| Comments only | `"# comment"` | `[]` | Comment-only input returns empty list |

The function handles the edge case where input contains only whitespace or comments by returning an empty list, since `bashlex.parse()` cannot parse empty strings.

Sources: [tests/test_runtime.py:7-65]()

### Bashlex Error Handling

While `bashlex` is used for parsing, it has known bugs and can fail on certain valid bash syntax. When splitting fails, the calling code falls back to a different execution strategy using a unique terminator string instead of PS1-based detection.

This fallback is implemented in `BashSession._run_normal()`:

```mermaid
graph TB
    Try["Try: _split_bash_command()"]
    Success{Success?}
    Join["Join commands with ' ; '"]
    Catch["Catch: Any exception"]
    Log["Log bashlex failure"]
    Fallback["Append unique string terminator"]
    SendLine["shell.sendline(command)"]
    
    Try --> Success
    Success -->|Yes| Join
    Success -->|No| Catch
    Catch --> Log
    Log --> Fallback
    Join --> SendLine
    Fallback --> SendLine
```

This graceful degradation ensures that even when `bashlex` fails, commands can still be executed (though potentially with different termination detection).

Sources: [src/swerex/runtime/local.py:294-304]()

## Integration with Execution Flow

### Command Validation in `_run_normal`

The validation and splitting functions are called during normal (non-interactive) command execution:

```mermaid
sequenceDiagram
    participant Caller
    participant BashSession
    participant _check_bash_command
    participant _split_bash_command
    participant pexpect_shell as pexpect.spawn

    Caller->>BashSession: run(BashAction)
    BashSession->>BashSession: _run_normal(action)
    
    Note over BashSession,_check_bash_command: Phase 1: Validation
    BashSession->>_check_bash_command: _check_bash_command(command)
    _check_bash_command->>_check_bash_command: subprocess.run("bash -n")
    alt Syntax Error
        _check_bash_command-->>BashSession: Raise BashIncorrectSyntaxError
        BashSession-->>Caller: Exception propagates
    else Valid Syntax
        _check_bash_command-->>BashSession: Return (no error)
    end
    
    Note over BashSession,_split_bash_command: Phase 2: Splitting
    BashSession->>_split_bash_command: _split_bash_command(command)
    alt bashlex Success
        _split_bash_command->>_split_bash_command: bashlex.parse()
        _split_bash_command-->>BashSession: List of commands
        BashSession->>BashSession: Join with ' ; '
    else bashlex Failure
        _split_bash_command-->>BashSession: Exception
        BashSession->>BashSession: Log error, use fallback terminator
    end
    
    Note over BashSession,pexpect_shell: Phase 3: Execution
    BashSession->>pexpect_shell: sendline(processed_command)
    BashSession->>pexpect_shell: expect(PS1 or unique string)
```

Sources: [src/swerex/runtime/local.py:273-350]()

### Validation Timing

Syntax validation occurs **before** sending any data to the shell. This prevents:
1. Partial execution of multi-command strings where later commands have syntax errors
2. Shell state corruption from malformed commands
3. Difficulty recovering from syntax errors in an interactive session

The validation is performed using `subprocess.run()` in a completely separate bash process, ensuring it doesn't affect the session state.

Sources: [src/swerex/runtime/local.py:285]()

### When Validation is Skipped

Command validation is **only** performed for normal (non-interactive) commands. Interactive commands (those with `is_interactive_command=True` or `is_interactive_quit=True`) bypass validation and splitting because:

1. Interactive tools (like `python`, `gdb`, `ipython`) often use non-bash syntax
2. The expect patterns handle command completion differently
3. Validation would incorrectly reject valid interactive input

See [Interactive Command Handling](#6.3) for details on interactive command execution.

Sources: [src/swerex/runtime/local.py:234-236]()

## Code Entity Reference

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `_check_bash_command()` | [src/swerex/runtime/local.py:100-114]() | Validates bash syntax using `bash -n` |
| `_split_bash_command()` | [src/swerex/runtime/local.py:58-92]() | Splits multi-line input into commands |
| `_strip_control_chars()` | [src/swerex/runtime/local.py:95-97]() | Removes ANSI escape sequences from output |
| `BashSession._run_normal()` | [src/swerex/runtime/local.py:273-350]() | Orchestrates validation, splitting, and execution |

### Exception Types

| Exception | Location | Raised When |
|-----------|----------|-------------|
| `BashIncorrectSyntaxError` | [src/swerex/exceptions.py:16-26]() | Bash syntax validation fails |

### External Dependencies

| Library | Usage |
|---------|-------|
| `bashlex` | AST parsing for command splitting ([import at line 12]()) |
| `subprocess` | Running `bash -n` for validation ([import at line 5]()) |
| `re` | Extracting error messages and exit codes ([import at line 3]()) |

Sources: [src/swerex/runtime/local.py:1-26]()

## Edge Cases and Limitations

### Bashlex Limitations

The `bashlex` library has known bugs and cannot parse all valid bash syntax. Examples include:

- **Variable comparisons**: `[[ $env == $env ]]` can cause `bashlex` to fail (test case at [tests/test_execution.py:297-299]())
- **Array syntax**: `A=()` may trigger parsing errors (test case at [tests/test_execution.py:309-311]())
- Various `NotImplementedError`, `TypeError`, and custom `ParsingError` exceptions

When `bashlex` fails, the system logs the error and falls back to using a unique terminator string for command completion detection instead of splitting.

Sources: [src/swerex/runtime/local.py:297-304](), [tests/test_execution.py:297-311]()

### Empty and Comment-Only Input

Empty strings and comment-only strings are handled specially:

```python
# These all return [] from _split_bash_command:
_split_bash_command("")
_split_bash_command("\n\n\n")  
_split_bash_command("# comment")
_split_bash_command("# line1\n# line2")
```

This is necessary because `bashlex.parse()` cannot handle empty input. The check occurs at [src/swerex/runtime/local.py:74-76]().

Sources: [tests/test_runtime.py:45-46](), [tests/test_execution.py:247-251](), [tests/test_execution.py:274-276]()

### Validation Subprocess Environment

The validation subprocess uses `/usr/bin/env bash` to invoke bash, ensuring the same bash version as the main session. The heredoc is quoted (`'SOUNIQUEEOF'`) to prevent variable expansion during validation, meaning validation occurs on the literal command text, not the expanded version.

Sources: [src/swerex/runtime/local.py:103]()

## Test Coverage

The parsing and validation functions are extensively tested:

| Test Category | Test File | Test Functions |
|---------------|-----------|----------------|
| Unit tests for splitting | [tests/test_runtime.py]() | `test_split_bash_command_*` (lines 7-65) |
| Unit tests for validation | [tests/test_runtime.py]() | `test_check_bash_command_*` (lines 67-79) |
| Integration tests | [tests/test_execution.py]() | `test_bash_multiline_command_eof`, `test_with_bashlex_errors`, etc. |

The test suite includes edge cases like heredocs with blank lines, quotation marks within heredocs, escaped newlines, and various bashlex failure scenarios.

Sources: [tests/test_runtime.py:1-79](), [tests/test_execution.py:253-311]()

---

# Page: Interactive Command Handling

# Interactive Command Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.py](docs/examples.py)
- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_execution.py](tests/test_execution.py)

</details>



## Purpose and Scope

This document covers how SWE-ReX handles interactive commands within bash sessions, including interactive REPLs (Python, IPython, GDB, etc.), custom expect patterns, and interrupt handling. For information about the overall bash session lifecycle and pexpect integration, see [Bash Session Management](#6.1). For details on command parsing and validation, see [Command Parsing and Validation](#6.2).

Interactive command handling is critical for supporting AI agents that need to use interactive tools like debuggers, REPLs, or any command that doesn't return to the bash prompt immediately.

## Interactive Command Types

SWE-ReX distinguishes three command execution modes within `BashSession`:

| Execution Mode | Trigger | Exit Code Retrieved | Waits For |
|----------------|---------|---------------------|-----------|
| **Normal** | Default | Yes | `PS1` prompt |
| **Interactive Command** | `is_interactive_command=True` | No (always 0) | Custom expect strings |
| **Interactive Quit** | `is_interactive_quit=True` | No (always 0) | Custom expect strings + echo reset |

The `BashSession.run()` method dispatches commands to the appropriate handler [src/swerex/runtime/local.py:217-242]():

```python
async def run(self, action: BashAction | BashInterruptAction) -> BashObservation:
    if isinstance(action, BashInterruptAction):
        return await self.interrupt(action)
    if action.is_interactive_command or action.is_interactive_quit:
        return await self._run_interactive(action)
    r = await self._run_normal(action)
```

**Sources:** [src/swerex/runtime/local.py:217-242](), [src/swerex/runtime/abstract.py]()

## Interactive Command Execution Flow

```mermaid
sequenceDiagram
    participant Agent
    participant BashSession
    participant Shell as "pexpect.spawn"
    
    Note over Agent,Shell: Starting Interactive Session
    Agent->>BashSession: run(BashAction(command="python",<br/>is_interactive_command=True,<br/>expect=[">>> "]))
    BashSession->>Shell: sendline("python")
    BashSession->>Shell: expect([">>> ", PS1])
    Shell-->>BashSession: Match ">>> "
    BashSession-->>Agent: BashObservation(output=...,<br/>exit_code=0,<br/>expect_string=">>> ")
    
    Note over Agent,Shell: Running in Interactive Mode
    Agent->>BashSession: run(BashAction(command="print('hello')",<br/>is_interactive_command=True,<br/>expect=[">>> "]))
    BashSession->>Shell: sendline("print('hello')")
    BashSession->>Shell: expect([">>> ", PS1])
    Shell-->>BashSession: Match ">>> "
    BashSession->>BashSession: Strip command echo
    BashSession-->>Agent: BashObservation(output="hello",<br/>exit_code=0)
    
    Note over Agent,Shell: Exiting Interactive Session
    Agent->>BashSession: run(BashAction(command="quit()",<br/>is_interactive_quit=True))
    BashSession->>Shell: sendline("quit()")
    BashSession->>Shell: expect([PS1])
    Shell-->>BashSession: Match PS1
    BashSession->>Shell: setecho(False)
    BashSession->>Shell: sendline("stty -echo; echo 'UNIQUESTRING29234'")
    BashSession->>Shell: expect(UNIQUESTRING, PS1)
    Shell-->>BashSession: Matches found
    BashSession-->>Agent: BashObservation(exit_code=0)
```

**Sources:** [src/swerex/runtime/local.py:244-271](), [tests/test_execution.py:146-173]()

## The `_run_interactive` Method

The interactive execution path [src/swerex/runtime/local.py:244-271]() differs from normal commands in several key ways:

### Key Differences

1. **No Exit Code Retrieval**: Interactive commands always return `exit_code=0` because exit codes are not meaningful within an interactive REPL.

2. **Custom Expect Patterns**: Instead of waiting for the `PS1` prompt, the method waits for user-specified expect strings plus the `PS1` as a fallback:

```python
expect_strings = action.expect + [self._ps1]
expect_index = self.shell.expect(expect_strings, timeout=action.timeout)
matched_expect_string = expect_strings[expect_index]
```

3. **Command Echo Stripping**: Interactive tools often echo the input command. The method strips this [src/swerex/runtime/local.py:269]():

```python
output = output.lstrip().removeprefix(action.command).strip()
```

4. **Echo Mode Reset**: When exiting interactive sessions (`is_interactive_quit=True`), the method resets terminal echo mode because many interactive tools enable echo [src/swerex/runtime/local.py:258-265]():

```python
self.shell.setecho(False)
self.shell.waitnoecho()
self.shell.sendline(f"stty -echo; echo '{self._UNIQUE_STRING}'")
self.shell.expect(self._UNIQUE_STRING, timeout=1)
self.shell.expect(self._ps1, timeout=1)
```

**Sources:** [src/swerex/runtime/local.py:244-271]()

## Expect Pattern System

The expect pattern system allows AI agents to interact with any command that has predictable output markers.

### Expect String Mechanism

```mermaid
graph TB
    subgraph "Action Definition"
        BA["BashAction"]
        BA_Props["command: str<br/>expect: list[str]<br/>is_interactive_command: bool<br/>timeout: float"]
        BA --> BA_Props
    end
    
    subgraph "Expect List Construction"
        UserExpect["action.expect<br/>(user-provided strings)"]
        PS1["self._ps1<br/>(fallback prompt)"]
        ExpectList["expect_strings = <br/>action.expect + [self._ps1]"]
        
        UserExpect --> ExpectList
        PS1 --> ExpectList
    end
    
    subgraph "pexpect Integration"
        PexpectCall["self.shell.expect(<br/>expect_strings,<br/>timeout=action.timeout)"]
        ExpectList --> PexpectCall
        ExpectIndex["expect_index: int<br/>(which string matched)"]
        PexpectCall --> ExpectIndex
    end
    
    subgraph "Result"
        MatchedString["matched_expect_string = <br/>expect_strings[expect_index]"]
        Observation["BashObservation(<br/>output=...,<br/>expect_string=matched_expect_string)"]
        
        ExpectIndex --> MatchedString
        MatchedString --> Observation
    end
```

### Common Expect Patterns

| Tool | Command | Expect Pattern | Use Case |
|------|---------|----------------|----------|
| Python REPL | `python` | `[">>> "]` | Interactive Python |
| IPython | `ipython` | `["In ["]` | Enhanced Python shell |
| GDB | `gdb program` | `["(gdb) "]` | Debugging |
| MySQL | `mysql -u user` | `["mysql> "]` | Database shell |
| Less Pager | `less file` | `["(END)", ":"]` | Paging through output |
| SSH | `ssh user@host` | `["$ ", "# "]` | Remote shell |

**Sources:** [src/swerex/runtime/local.py:244-271](), [src/swerex/runtime/abstract.py]()

## Example: Python REPL Interaction

The following test demonstrates a complete interactive session [tests/test_execution.py:146-152]():

```python
# Start Python REPL
await runtime.run_in_session(
    A(command="python", is_interactive_command=True, expect=[">>> "])
)

# Execute Python code
await runtime.run_in_session(
    A(command="print('hello world')", is_interactive_command=True, expect=[">>> "])
)

# Exit Python REPL
await runtime.run_in_session(
    A(command="quit()\n", is_interactive_quit=True, check="raise")
)
```

The same pattern applies to any interactive tool with a predictable prompt.

**Sources:** [tests/test_execution.py:146-152](), [docs/examples.py:18-20]()

## Interrupt Handling

SWE-ReX provides robust interrupt handling to recover from hanging commands or stuck interactive sessions through the `BashInterruptAction` mechanism.

### Interrupt Execution Strategy

```mermaid
graph TD
    Start["BashSession.interrupt(<br/>BashInterruptAction)"]
    
    Start --> Loop["for i in range(n_retry)"]
    
    Loop --> SendIntr["self.shell.sendintr()<br/>(send Ctrl-C)"]
    SendIntr --> Expect1["expect(action.expect + [PS1],<br/>timeout=action.timeout)"]
    
    Expect1 -->|Success| Output1["Collect output<br/>Return BashObservation"]
    Expect1 -->|Timeout| Sleep["time.sleep(0.2)"]
    Sleep --> Loop
    
    Loop -->|All retries failed| Fallback["Fallback Strategy"]
    
    Fallback --> SendCtrlZ["self.shell.sendcontrol('z')<br/>(suspend job)"]
    SendCtrlZ --> ExpectSuspend["expect(action.expect + [PS1])"]
    ExpectSuspend --> Kill["sendline('kill -9 %1')<br/>(kill background job)"]
    Kill --> ExpectKill["expect(action.expect + [PS1])"]
    ExpectKill --> Output2["Collect output<br/>Return BashObservation"]
    
    ExpectKill -->|Timeout| Fail["raise pexpect.TIMEOUT"]
```

### Interrupt Implementation

The `interrupt()` method [src/swerex/runtime/local.py:185-215]() implements a two-phase interrupt strategy:

**Phase 1: Send Ctrl-C** (retries `n_retry` times)
```python
for _ in range(action.n_retry):
    self.shell.sendintr()  # Send SIGINT
    expect_strings = action.expect + [self._ps1]
    expect_index = self.shell.expect(expect_strings, timeout=action.timeout)
    # If successful, return immediately
```

**Phase 2: Suspend and Kill** (fallback if Ctrl-C fails)
```python
self.shell.sendcontrol("z")  # Send Ctrl-Z to suspend
self.shell.expect(expect_strings, timeout=action.timeout)
self.shell.sendline("kill -9 %1")  # Kill the suspended job
```

### BashInterruptAction Configuration

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `session` | `str` | `"default"` | Session to interrupt |
| `n_retry` | `int` | `3` | Number of Ctrl-C attempts |
| `timeout` | `float` | `5.0` | Timeout per attempt |
| `expect` | `list[str]` | `[]` | Additional expect patterns |

**Sources:** [src/swerex/runtime/local.py:185-215](), [src/swerex/runtime/abstract.py]()

## Interrupt Recovery Example

The following test demonstrates interrupt recovery after a timeout [tests/test_execution.py:358-365]():

```python
# Command times out
try:
    await runtime.run_in_session(A(command="sleep 10", timeout=0.1))
except Exception:
    pass

# Interrupt the hung session
await runtime.run_in_session(BashInterruptAction())

# Session is now usable again
r = await runtime.run_in_session(A(command="echo 'asdf'", check="raise"))
assert r.output == "asdf\n"
```

This capability is critical for AI agents that might accidentally run commands that hang or get stuck in interactive prompts (e.g., `less`, `vim` without proper exit).

**Sources:** [tests/test_execution.py:358-365](), [tests/test_execution.py:368-375]()

## Handling Interactive Pagers

A common case is recovering from pagers like `less` or `more` [tests/test_execution.py:368-375]():

```python
# Command opens 'less' pager (hangs)
with pytest.raises(CommandTimeoutError):
    await runtime.run_in_session(A(command="echo 'blargh'|less -+F", timeout=0.1))

# Interrupt to close pager
await runtime.run_in_session(BashInterruptAction())

# Session recovered
r = await runtime.run_in_session(A(command="echo 'asdf'", check="raise"))
```

The output will contain evidence of the kill operation (e.g., `"kill"` in the output), confirming the fallback strategy was used.

**Sources:** [tests/test_execution.py:368-375]()

## Known Limitations

### Multiple Interactive Sessions

There is a known issue ([tests/test_execution.py:154]()) when mixing normal and interactive commands multiple times in the same session. The test `test_run_in_shell_multiple_interactive_and_normal_commands` is marked as `xfail`.

The issue stems from terminal echo mode changes that are not fully reset between interactive and normal modes. Workarounds include:
- Using separate `BashSession` instances for interactive vs normal commands
- Running interactive sessions as one-shot operations (start → use → quit)

### Bashlex Errors in Interactive Mode

When bashlex fails to parse commands for splitting [src/swerex/runtime/local.py:295-302](), the fallback terminator strategy is NOT used in interactive mode. Interactive commands bypass the entire bashlex splitting mechanism because they don't need to extract exit codes.

**Sources:** [tests/test_execution.py:154-173](), [src/swerex/runtime/local.py:244-271]()

## Data Flow Diagram

```mermaid
graph LR
    subgraph "Input"
        BA["BashAction"]
        Flag1["is_interactive_command"]
        Flag2["is_interactive_quit"]
        ExpectList["expect: list[str]"]
    end
    
    subgraph "BashSession.run"
        Dispatch{{"Dispatch Logic"}}
        NormalPath["_run_normal()"]
        InteractivePath["_run_interactive()"]
    end
    
    subgraph "Interactive Execution"
        SendCmd["sendline(command)"]
        WaitExpect["expect(action.expect + [PS1])"]
        StripEcho["Strip command echo"]
        ResetEcho["Reset terminal echo<br/>(if is_interactive_quit)"]
    end
    
    subgraph "Output"
        BO["BashObservation"]
        OutField["output: str"]
        ExitField["exit_code: 0"]
        ExpectField["expect_string: str"]
    end
    
    BA --> Dispatch
    Flag1 --> Dispatch
    Flag2 --> Dispatch
    
    Dispatch -->|is_interactive_*| InteractivePath
    Dispatch -->|else| NormalPath
    
    InteractivePath --> SendCmd
    SendCmd --> WaitExpect
    ExpectList --> WaitExpect
    WaitExpect --> StripEcho
    StripEcho --> ResetEcho
    
    ResetEcho --> BO
    OutField --> BO
    ExitField --> BO
    ExpectField --> BO
```

**Sources:** [src/swerex/runtime/local.py:217-271](), [src/swerex/runtime/abstract.py]()

---

# Page: Exit Code Handling

# Exit Code Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)

</details>



Exit code handling in SWE-ReX determines how the system retrieves, validates, and responds to command exit codes during bash session execution. This mechanism is critical for agent error detection and recovery, as it allows agents to programmatically detect command failures and take appropriate action.

For information about command execution and session management, see [Bash Session Management](#6.1). For exception types and error propagation, see [Exception Types](#7.1).

## Overview

When executing bash commands through `BashSession`, SWE-ReX provides three configurable modes for handling command exit codes. The system automatically extracts exit codes after command completion using a special echo mechanism, then takes action based on the configured check mode.

The exit code handling system addresses two key challenges:
1. **Exit code extraction** - reliably retrieving the exit code from an interactive bash session
2. **Error policy enforcement** - allowing agents to configure whether failures should raise exceptions or be handled silently

Sources: [src/swerex/runtime/abstract.py:51-87](), [src/swerex/runtime/local.py:217-242]()

## Check Modes

The `BashAction` model defines three check modes via the `check` field, controlling how exit codes are handled:

| Check Mode | Exit Code Extracted? | Raises on Non-Zero? | Raises on Extraction Failure? | Exit Code Value on Failure |
|------------|---------------------|---------------------|-------------------------------|---------------------------|
| `"raise"` | Yes | Yes (`NonZeroExitCodeError`) | Yes (`NoExitCodeError`) | N/A (exception raised) |
| `"silent"` | Yes | No | No | `None` |
| `"ignore"` | No | No | No | `None` |

```mermaid
graph TB
    CommandExecution["Command Execution Complete"]
    CheckMode{"action.check mode?"}
    IgnoreMode["check='ignore'"]
    SilentMode["check='silent'"]
    RaiseMode["check='raise'"]
    
    SkipExtraction["Skip exit code extraction"]
    ExtractCode["Extract exit code via<br/>echo EXITCODESTART$?EXITCODEEND"]
    
    ExtractionSuccess{"Extraction<br/>successful?"}
    CodeCheck{"Exit code == 0?"}
    
    ReturnNone["Return BashObservation<br/>exit_code=None"]
    ReturnCode["Return BashObservation<br/>exit_code=extracted_value"]
    RaiseNoCode["Raise NoExitCodeError"]
    RaiseNonZero["Raise NonZeroExitCodeError"]
    
    CommandExecution --> CheckMode
    CheckMode -->|"ignore"| IgnoreMode
    CheckMode -->|"silent"| SilentMode
    CheckMode -->|"raise"| RaiseMode
    
    IgnoreMode --> SkipExtraction
    SkipExtraction --> ReturnNone
    
    SilentMode --> ExtractCode
    RaiseMode --> ExtractCode
    
    ExtractCode --> ExtractionSuccess
    
    ExtractionSuccess -->|"Silent: No"| ReturnNone
    ExtractionSuccess -->|"Raise: No"| RaiseNoCode
    ExtractionSuccess -->|"Yes"| CodeCheck
    
    CodeCheck -->|"Silent: Non-zero"| ReturnCode
    CodeCheck -->|"Raise: Non-zero"| RaiseNonZero
    CodeCheck -->|"Zero"| ReturnCode
```

### Mode Selection Guidelines

- **`"raise"`** (default): Use for critical commands where failures must be detected immediately. Ensures agents are notified of any execution errors.
- **`"silent"`**: Use when the agent needs to inspect exit codes programmatically without exception handling overhead. Useful for conditional logic based on command success.
- **`"ignore"`**: Use for commands where exit codes are irrelevant (e.g., informational commands, or when performance optimization is critical). Skips extraction entirely.

Sources: [src/swerex/runtime/abstract.py:71-76](), [src/swerex/runtime/local.py:319-321](), [tests/test_execution.py:109-116]()

## Exit Code Extraction Process

The exit code extraction process occurs in the `_run_normal()` method of `BashSession` and follows a multi-step protocol:

```mermaid
sequenceDiagram
    participant Agent
    participant BashSession
    participant Shell as "pexpect.spawn<br/>(bash shell)"
    
    Note over Agent,Shell: Part 1: Command Execution
    Agent->>BashSession: run_in_session(BashAction)
    BashSession->>BashSession: _check_bash_command()<br/>Validate syntax
    BashSession->>Shell: sendline(command)
    BashSession->>Shell: expect(PS1 or expect_string)
    Shell-->>BashSession: Command output + PS1
    BashSession->>BashSession: output = strip_control_chars(before)
    
    Note over BashSession,Shell: Part 2: Exit Code Extraction<br/>(if check != "ignore")
    BashSession->>Shell: sendline("\necho EXITCODESTART$?EXITCODEEND")
    BashSession->>Shell: expect(EXITCODEEND, timeout=1s)
    Shell-->>BashSession: "EXITCODESTART<code>EXITCODEEND"
    BashSession->>BashSession: Parse exit_code from output
    BashSession->>Shell: expect(PS1, timeout=0.1s)
    
    Note over BashSession: Part 3: Error Handling
    alt check="raise" && exit_code != 0
        BashSession->>Agent: Raise NonZeroExitCodeError
    else check="raise" && extraction failed
        BashSession->>Agent: Raise NoExitCodeError
    else check="silent" && extraction failed
        BashSession->>Agent: Return BashObservation(exit_code=None)
    else Success
        BashSession->>Agent: Return BashObservation(exit_code=<value>)
    end
```

### Extraction Implementation Details

The extraction mechanism uses a unique marker pattern to reliably capture the exit code:

1. **Marker Injection**: After command output is captured, the session sends `\necho EXITCODESTART$?EXITCODEEND`
2. **Pattern Matching**: The system expects `EXITCODEEND` with a 1-second timeout
3. **Regex Parsing**: Uses `re.findall(f"{_exit_code_prefix}([0-9]+)", exit_code_raw)` to extract the numeric code
4. **PS1 Synchronization**: Expects another PS1 prompt to ensure the shell is ready for the next command
5. **Output Cleanup**: Removes the unique string and PS1 markers from the final output

If extraction fails at any step (timeout, parse error, unexpected output), the behavior depends on the check mode:
- `check="raise"`: Raises `NoExitCodeError`
- `check="silent"`: Sets `exit_code=None` and continues

Sources: [src/swerex/runtime/local.py:318-350](), [src/swerex/runtime/local.py:322-336]()

## Special Cases

### Interactive Commands

Interactive commands (`is_interactive_command=True` or `is_interactive_quit=True`) bypass exit code extraction entirely. The system returns `exit_code=0` regardless of the actual command result.

```mermaid
graph LR
    A[BashAction] --> B{"is_interactive_command<br/>or is_interactive_quit?"}
    B -->|Yes| C["_run_interactive()"]
    B -->|No| D["_run_normal()"]
    
    C --> E["Return BashObservation<br/>exit_code=0<br/>(hardcoded)"]
    D --> F["Extract exit code<br/>(if check != 'ignore')"]
```

This is necessary because interactive programs (e.g., `python`, `gdb`, `ipython`) don't immediately return to the shell prompt, making exit code extraction impossible until the program exits.

Sources: [src/swerex/runtime/local.py:234-235](), [src/swerex/runtime/local.py:244-271]()

### Bashlex Parsing Failures

When `bashlex` fails to parse a command (e.g., complex syntax, unimplemented features), the system uses a fallback mechanism:

1. **Fallback Terminator**: Appends `\n TMPEXITCODE=$? ; sleep 0.1; echo -n '{_UNIQUE_STRING}' ; (exit $TMPEXITCODE)` to the command
2. **Alternative Expectation**: Expects `_UNIQUE_STRING` instead of PS1
3. **Exit Code Extraction**: Still extracts exit code normally after the unique string is matched

This ensures exit code retrieval works even when bashlex cannot parse the command structure. The `TMPEXITCODE` variable preserves the original command's exit code across the echo statement.

Sources: [src/swerex/runtime/local.py:295-309](), [tests/test_execution.py:297-300](), [tests/test_execution.py:339-343]()

### Subprocess Execution

The `execute()` method runs commands via `subprocess.run()` instead of an interactive session. Exit code handling is simpler:

```python
# From LocalRuntime.execute()
result = subprocess.run(...)
if command.check and result.returncode != 0:
    raise NonZeroExitCodeError(...)
return CommandResponse(exit_code=result.returncode)
```

This method uses a boolean `check` flag rather than three modes, and always returns the exit code in `CommandResponse`.

Sources: [src/swerex/runtime/local.py:418-451]()

## Exception Handling

### NonZeroExitCodeError

Raised when `check="raise"` and the command returns a non-zero exit code. The exception message includes:
- The failed command
- The exit code value
- The command output
- Optional custom error message from `action.error_msg`

```python
# Example from BashSession._run_normal()
if action.check == "raise" and r.exit_code != 0:
    msg = f"Command {action.command!r} failed with exit code {r.exit_code}. Here is the output:\n{r.output!r}"
    if action.error_msg:
        msg = f"{action.error_msg}: {msg}"
    raise NonZeroExitCodeError(msg)
```

Sources: [src/swerex/runtime/local.py:237-242](), [src/swerex/exceptions.py:12-13]()

### NoExitCodeError

Raised when `check="raise"` and the system fails to extract the exit code. Common causes:
- Timeout while waiting for `EXITCODEEND` marker (1-second timeout)
- Regex parsing failure (expected exactly one match, got zero or multiple)
- Timeout while waiting for PS1 after exit code extraction (0.1-second timeout)

```python
# Example scenarios that raise NoExitCodeError
# Scenario 1: Timeout waiting for exit code suffix
self.shell.expect(_exit_code_suffix, timeout=1)
# -> pexpect.TIMEOUT -> NoExitCodeError

# Scenario 2: Parse failure
exit_code = re.findall(f"{_exit_code_prefix}([0-9]+)", exit_code_raw)
if len(exit_code) != 1:
    raise NoExitCodeError(...)
```

Sources: [src/swerex/runtime/local.py:326-335](), [src/swerex/exceptions.py:31]()

### Exception Handling Flow

```mermaid
graph TB
    ExtractAttempt["Attempt exit code extraction"]
    Timeout1{"Timeout waiting<br/>for EXITCODEEND?"}
    ParseFail{"Regex match<br/>!= 1?"}
    Timeout2{"Timeout waiting<br/>for PS1?"}
    NonZero{"Exit code<br/>!= 0?"}
    
    CheckMode{"action.check"}
    RaiseMode["check='raise'"]
    SilentMode["check='silent'"]
    
    RaiseNoCode["Raise NoExitCodeError"]
    RaiseNonZero["Raise NonZeroExitCodeError"]
    ReturnNone["Return exit_code=None"]
    ReturnCode["Return exit_code=value"]
    
    ExtractAttempt --> Timeout1
    Timeout1 -->|Yes| CheckMode
    Timeout1 -->|No| ParseFail
    ParseFail -->|Yes| CheckMode
    ParseFail -->|No| Timeout2
    Timeout2 -->|Yes| CheckMode
    Timeout2 -->|No| NonZero
    
    CheckMode -->|"raise"| RaiseMode
    CheckMode -->|"silent"| SilentMode
    
    RaiseMode --> RaiseNoCode
    SilentMode --> ReturnNone
    
    NonZero -->|Yes and check="raise"| RaiseNonZero
    NonZero -->|No or check="silent"| ReturnCode
```

Sources: [src/swerex/runtime/local.py:345-350]()

## BashObservation Model

The `BashObservation` response model contains the exit code and related metadata:

| Field | Type | Description |
|-------|------|-------------|
| `output` | `str` | Command output (stdout), stripped of control characters |
| `exit_code` | `int \| None` | Extracted exit code, or `None` if extraction failed/skipped |
| `failure_reason` | `str` | Reserved for future use (currently always empty) |
| `expect_string` | `str` | Which expect string was matched (PS1 or custom expect) |
| `session_type` | `Literal["bash"]` | Discriminator for union type |

The `exit_code` field interpretation:
- **`int` value**: Successfully extracted exit code (0 = success, non-zero = failure)
- **`None`**: Exit code extraction was skipped (`check="ignore"`) or failed (`check="silent"`)

Sources: [src/swerex/runtime/abstract.py:109-120]()

## Code Entity Reference

### Key Classes and Methods

| Entity | Location | Role |
|--------|----------|------|
| `BashSession._run_normal()` | [src/swerex/runtime/local.py:273-350]() | Main exit code extraction logic |
| `BashSession._run_interactive()` | [src/swerex/runtime/local.py:244-271]() | Interactive command handler (skip extraction) |
| `BashSession.run()` | [src/swerex/runtime/local.py:217-242]() | Entry point, routes to normal/interactive |
| `LocalRuntime.execute()` | [src/swerex/runtime/local.py:418-451]() | Subprocess execution with exit code check |
| `BashAction` | [src/swerex/runtime/abstract.py:51-87]() | Defines `check` field and related flags |
| `BashObservation` | [src/swerex/runtime/abstract.py:109-120]() | Contains `exit_code` field |
| `NonZeroExitCodeError` | [src/swerex/exceptions.py:12-13]() | Exception for failed commands |
| `NoExitCodeError` | [src/swerex/exceptions.py:31]() | Exception for extraction failures |

### Constants

| Constant | Value | Location | Usage |
|----------|-------|----------|-------|
| `_exit_code_prefix` | `"EXITCODESTART"` | [src/swerex/runtime/local.py:323]() | Marks beginning of exit code in output |
| `_exit_code_suffix` | `"EXITCODEEND"` | [src/swerex/runtime/local.py:324]() | Marks end of exit code, used as expect pattern |
| `_UNIQUE_STRING` | `"UNIQUESTRING29234"` | [src/swerex/runtime/local.py:129]() | Fallback terminator when bashlex fails |

Sources: [src/swerex/runtime/local.py:273-350](), [src/swerex/runtime/abstract.py:51-120]()

## Usage Examples

### Example 1: Default Behavior (Raise on Error)

```python
# Command with non-zero exit code raises exception
await runtime.run_in_session(BashAction(
    command="false",
    check="raise"  # default
))
# Raises: NonZeroExitCodeError
```

Sources: [tests/test_execution.py:118-120](), [tests/test_execution.py:242-244]()

### Example 2: Silent Mode for Conditional Logic

```python
# Agent checks exit code without exception handling
result = await runtime.run_in_session(BashAction(
    command="test -f /tmp/file.txt",
    check="silent"
))

if result.exit_code == 0:
    # File exists
    pass
else:
    # File doesn't exist (exit_code == 1)
    pass
```

Sources: [tests/test_execution.py:111-114]()

### Example 3: Ignore Mode for Performance

```python
# No exit code extraction overhead
await runtime.run_in_session(BashAction(
    command="echo 'logging message'",
    check="ignore"
))
# Returns: BashObservation(output="logging message\n", exit_code=None)
```

Sources: [src/swerex/runtime/local.py:319-320]()

### Example 4: Custom Error Messages

```python
# Provide context for failures
await runtime.run_in_session(BashAction(
    command="make build",
    check="raise",
    error_msg="Build failed"
))
# On failure, raises: NonZeroExitCodeError("Build failed: Command 'make build' failed with exit code 2. ...")
```

Sources: [src/swerex/runtime/local.py:239-241](), [src/swerex/runtime/abstract.py:78-81]()

### Example 5: Interactive Commands

```python
# Start Python REPL - no exit code extracted
await runtime.run_in_session(BashAction(
    command="python",
    is_interactive_command=True,
    expect=[">>> "]
))
# Returns: BashObservation(exit_code=0)  # Hardcoded

# Send command to Python - still no exit code
await runtime.run_in_session(BashAction(
    command="print('hello')",
    is_interactive_command=True,
    expect=[">>> "]
))
# Returns: BashObservation(exit_code=0)

# Quit Python - extracts PS1 but still returns 0
await runtime.run_in_session(BashAction(
    command="quit()",
    is_interactive_quit=True,
    check="raise"
))
# Returns: BashObservation(exit_code=0)
```

Sources: [tests/test_execution.py:146-151](), [src/swerex/runtime/local.py:258-271]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [src/swerex/runtime/remote.py](src/swerex/runtime/remote.py)
- [tests/test_execution.py](tests/test_execution.py)

</details>



## Purpose and Scope

This document describes the exception handling system in SWE-ReX, including the exception hierarchy, how exceptions are raised during command execution and session management, and the mechanism for transferring exceptions from remote runtimes to clients. This system ensures that errors occurring in distributed execution environments are properly propagated to the calling code with full context.

For information about how runtimes use these exceptions during command execution, see [Runtime System](#3). For details about session management and command execution flow, see [Session and Command Execution](#6).

## Exception Hierarchy

SWE-ReX defines a comprehensive exception hierarchy rooted in the `SwerexException` base class. All custom exceptions in the system inherit from this base, making them distinguishable from standard Python exceptions.

### Exception Type Diagram

```mermaid
graph TB
    Exception["Exception<br/>(Python builtin)"]
    
    SwerexException["SwerexException<br/>src/swerex/exceptions.py:4-6"]
    
    SessionNotInitialized["SessionNotInitializedError<br/>Shell not initialized"]
    SessionExists["SessionExistsError<br/>Session already exists"]
    SessionDoesNotExist["SessionDoesNotExistError<br/>Session not found"]
    
    NonZeroExitCode["NonZeroExitCodeError<br/>Command failed with non-zero exit"]
    BashIncorrectSyntax["BashIncorrectSyntaxError<br/>Invalid bash syntax"]
    CommandTimeout["CommandTimeoutError<br/>Command exceeded timeout"]
    NoExitCode["NoExitCodeError<br/>Cannot retrieve exit code"]
    
    DeploymentNotStarted["DeploymentNotStartedError<br/>Deployment not initialized"]
    DeploymentStartup["DeploymentStartupError<br/>Deployment failed to start"]
    DockerPull["DockerPullError<br/>Docker image pull failed"]
    
    DummyOutputsExhausted["DummyOutputsExhaustedError<br/>Test runtime outputs exhausted"]
    
    Exception --> SwerexException
    
    SwerexException --> SessionNotInitialized
    SwerexException --> SessionExists
    SwerexException --> SessionDoesNotExist
    
    SwerexException --> NonZeroExitCode
    SwerexException --> BashIncorrectSyntax
    SwerexException --> CommandTimeout
    SwerexException --> NoExitCode
    
    SwerexException --> DeploymentNotStarted
    SwerexException --> DeploymentStartup
    DeploymentStartup --> DockerPull
    
    SwerexException --> DummyOutputsExhausted
```

**Sources:** [src/swerex/exceptions.py:1-53]()

### Exception Categories

The exception hierarchy is organized into four functional categories:

| Category | Exception Types | Purpose |
|----------|----------------|---------|
| **Session Management** | `SessionNotInitializedError`<br/>`SessionExistsError`<br/>`SessionDoesNotExistError` | Raised when session lifecycle operations fail |
| **Command Execution** | `NonZeroExitCodeError`<br/>`BashIncorrectSyntaxError`<br/>`CommandTimeoutError`<br/>`NoExitCodeError` | Raised during command validation, execution, or result retrieval |
| **Deployment** | `DeploymentNotStartedError`<br/>`DeploymentStartupError`<br/>`DockerPullError` | Raised during deployment provisioning and startup |
| **Testing** | `DummyOutputsExhaustedError` | Used by dummy runtime for testing purposes |

**Sources:** [src/swerex/exceptions.py:1-53]()

### Exception Attributes

Most exceptions follow standard Python exception patterns, but some include additional attributes for diagnostic purposes:

#### BashIncorrectSyntaxError

The `BashIncorrectSyntaxError` includes an `extra_info` dictionary that stores bash output for debugging:

```python
class BashIncorrectSyntaxError(SwerexException, RuntimeError):
    def __init__(self, message: str, *, extra_info: dict[str, Any] = None):
        super().__init__(message)
        if extra_info is None:
            extra_info = {}
        self.extra_info = extra_info
```

This typically includes:
- `bash_stdout`: Standard output from bash syntax checker
- `bash_stderr`: Standard error from bash syntax checker

**Sources:** [src/swerex/exceptions.py:16-26]()

## Exception Raising in LocalRuntime

The `LocalRuntime` class raises exceptions at various stages of command execution. Understanding when and why exceptions are raised is crucial for proper error handling in agent code.

### Session Lifecycle Exception Flow

```mermaid
sequenceDiagram
    participant Agent
    participant LocalRuntime["LocalRuntime<br/>src/swerex/runtime/local.py:364"]
    participant Sessions["self._sessions<br/>dict[str, Session]"]
    participant BashSession["BashSession<br/>src/swerex/runtime/local.py:128"]
    
    Note over Agent,BashSession: Session Creation
    Agent->>LocalRuntime: create_session(request)
    LocalRuntime->>Sessions: Check if session exists
    alt Session already exists
        Sessions-->>LocalRuntime: True
        LocalRuntime-->>Agent: Raise SessionExistsError
    else Session does not exist
        LocalRuntime->>BashSession: Create new session
        BashSession-->>LocalRuntime: Session created
        LocalRuntime->>Sessions: Store session
        LocalRuntime-->>Agent: CreateSessionResponse
    end
    
    Note over Agent,BashSession: Running Commands
    Agent->>LocalRuntime: run_in_session(action)
    LocalRuntime->>Sessions: Lookup session
    alt Session not found
        Sessions-->>LocalRuntime: None
        LocalRuntime-->>Agent: Raise SessionDoesNotExistError
    else Session found
        LocalRuntime->>BashSession: run(action)
        BashSession-->>LocalRuntime: Observation
        LocalRuntime-->>Agent: Observation
    end
    
    Note over Agent,BashSession: Session Closure
    Agent->>LocalRuntime: close_session(request)
    LocalRuntime->>Sessions: Lookup session
    alt Session not found
        Sessions-->>LocalRuntime: None
        LocalRuntime-->>Agent: Raise SessionDoesNotExistError
    else Session found
        LocalRuntime->>BashSession: close()
        LocalRuntime->>Sessions: Delete session
        LocalRuntime-->>Agent: CloseSessionResponse
    end
```

**Sources:** [src/swerex/runtime/local.py:389-416]()

### Command Validation Exceptions

Before executing a bash command, the `_check_bash_command` function validates syntax using bash's `-n` flag:

```mermaid
graph LR
    Input["Command String"] --> CheckBash["_check_bash_command()<br/>src/swerex/runtime/local.py:100"]
    CheckBash --> SubProc["subprocess.run<br/>bash -n"]
    SubProc --> ExitCode{Exit Code?}
    ExitCode -->|0| Valid["Command Valid<br/>Return"]
    ExitCode -->|Non-zero| Invalid["Raise BashIncorrectSyntaxError<br/>with stdout/stderr"]
```

The function constructs a heredoc to safely check syntax:

```
/usr/bin/env bash -n << 'SOUNIQUEEOF'
{command}
SOUNIQUEEOF
```

If the exit code is non-zero, a `BashIncorrectSyntaxError` is raised with the bash checker's output attached to `extra_info`.

**Sources:** [src/swerex/runtime/local.py:100-114]()

### Command Execution Exceptions

The `BashSession.run` method raises several exceptions during command execution:

| Exception | Condition | Code Location |
|-----------|-----------|---------------|
| `SessionNotInitializedError` | Shell is `None` when running command | [src/swerex/runtime/local.py:229-231]() |
| `CommandTimeoutError` | Command does not complete within timeout | [src/swerex/runtime/local.py:254-256](), [src/swerex/runtime/local.py:313-315]() |
| `NonZeroExitCodeError` | Exit code ≠ 0 and `check="raise"` | [src/swerex/runtime/local.py:237-241]() |
| `NoExitCodeError` | Cannot retrieve exit code from output | [src/swerex/runtime/local.py:329-335]() |

#### Command Execution Flow with Error Handling

```mermaid
graph TB
    Start["BashSession.run(action)"] --> CheckInit{Shell<br/>initialized?}
    CheckInit -->|No| RaiseInit["Raise SessionNotInitializedError"]
    CheckInit -->|Yes| CheckType{Action type?}
    
    CheckType -->|BashInterruptAction| Interrupt["interrupt() method"]
    CheckType -->|Interactive| Interactive["_run_interactive()"]
    CheckType -->|Normal| Normal["_run_normal()"]
    
    Normal --> Validate["_check_bash_command()<br/>Validates syntax"]
    Validate -->|Invalid| RaiseSyntax["Raise BashIncorrectSyntaxError"]
    Validate -->|Valid| Execute["Execute command<br/>shell.sendline()"]
    
    Execute --> Expect["shell.expect()"]
    Expect -->|Timeout| RaiseTimeout["Raise CommandTimeoutError"]
    Expect -->|Success| GetExitCode{check mode?}
    
    GetExitCode -->|ignore| ReturnNoCode["Return observation<br/>exit_code=None"]
    GetExitCode -->|silent or raise| ExtractCode["Extract exit code<br/>echo $?"]
    
    ExtractCode -->|Timeout| RaiseNoCode["Raise NoExitCodeError"]
    ExtractCode -->|Success| CheckCode{Exit code?}
    
    CheckCode -->|0| ReturnSuccess["Return observation<br/>exit_code=0"]
    CheckCode -->|Non-zero + check=silent| ReturnFail["Return observation<br/>with exit_code"]
    CheckCode -->|Non-zero + check=raise| RaiseNonZero["Raise NonZeroExitCodeError"]
    
    Interactive --> ExpectInteractive["shell.expect()"]
    ExpectInteractive -->|Timeout| RaiseTimeout
    ExpectInteractive -->|Success| ReturnInteractive["Return observation<br/>exit_code=0"]
```

**Sources:** [src/swerex/runtime/local.py:217-350]()

### Check Mode Behavior

The `check` parameter in `BashAction` controls error handling behavior:

| Check Mode | Exit Code Handling | Exception Raised |
|------------|-------------------|------------------|
| `"raise"` | Exit code always retrieved | `NonZeroExitCodeError` if exit_code ≠ 0 |
| `"silent"` | Exit code retrieved, exceptions suppressed | No exceptions, `exit_code=None` if retrieval fails |
| `"ignore"` | Exit code not retrieved | No exceptions, `exit_code=None` always |

**Sources:** [src/swerex/runtime/local.py:319-320](), [src/swerex/runtime/local.py:237-241](), [src/swerex/runtime/local.py:346-349]()

### Execute Method Exceptions

The `execute` method for one-off commands (not in a session) uses `subprocess.run` and can raise:

| Exception | Condition | Code Location |
|-----------|-----------|---------------|
| `CommandTimeoutError` | `subprocess.TimeoutExpired` caught | [src/swerex/runtime/local.py:440-442]() |
| `NonZeroExitCodeError` | Exit code ≠ 0 and `check=True` | [src/swerex/runtime/local.py:443-450]() |

**Sources:** [src/swerex/runtime/local.py:418-451]()

## Remote Exception Transfer

When using `RemoteRuntime` to communicate with a remote server, exceptions that occur on the server must be serialized, transmitted over HTTP, and reconstructed on the client. This mechanism preserves exception types and messages across the network boundary.

### Exception Transfer Architecture

```mermaid
graph TB
    subgraph "Server Side (FastAPI)"
        ServerOp["Runtime Operation<br/>e.g., run_in_session()"]
        ServerExc["Exception Raised<br/>e.g., NonZeroExitCodeError"]
        Serialize["Serialize to _ExceptionTransfer<br/>message, class_path, traceback"]
        JSON["JSON Response<br/>Status 511"]
    end
    
    subgraph "Network"
        HTTP["HTTP Response<br/>Status: 511<br/>Body: {swerexception: {...}}"]
    end
    
    subgraph "Client Side (RemoteRuntime)"
        Response["aiohttp Response"]
        HandleError["_handle_response_errors()<br/>src/swerex/runtime/remote.py:117"]
        Transfer["_ExceptionTransfer object"]
        HandleTransfer["_handle_transfer_exception()<br/>src/swerex/runtime/remote.py:84"]
        Reconstruct["Reconstruct exception<br/>Import module, get class"]
        RaiseClient["Raise exception in client"]
    end
    
    ServerOp --> ServerExc
    ServerExc --> Serialize
    Serialize --> JSON
    JSON --> HTTP
    HTTP --> Response
    Response --> HandleError
    HandleError --> Transfer
    Transfer --> HandleTransfer
    HandleTransfer --> Reconstruct
    Reconstruct --> RaiseClient
```

**Sources:** [src/swerex/runtime/remote.py:84-126]()

### _ExceptionTransfer Structure

The `_ExceptionTransfer` model serializes exceptions with the following fields:

| Field | Type | Purpose |
|-------|------|---------|
| `message` | `str` | Exception message text |
| `class_path` | `str` | Fully qualified exception class name (e.g., `"swerex.exceptions.NonZeroExitCodeError"`) |
| `traceback` | `str` | Server-side traceback for debugging |
| `extra_info` | `dict[str, Any]` | Additional exception-specific data |

**Sources:** Referenced in [src/swerex/runtime/remote.py:35]()

### Exception Reconstruction Process

The `_handle_transfer_exception` method reconstructs exceptions on the client:

```mermaid
graph TB
    Start["_handle_transfer_exception(exc_transfer)"] --> LogTrace["Log traceback to logger.critical()"]
    LogTrace --> ParsePath["Parse class_path<br/>Split module.ClassName"]
    ParsePath --> CheckModule{Module?}
    
    CheckModule -->|builtins| UseBuiltins["Use __builtins__ dict"]
    CheckModule -->|Other| CheckImported{Module<br/>imported?}
    
    CheckImported -->|No| TryImport["Try __import__(module)"]
    TryImport -->|Success| GetModule["Get sys.modules[module]"]
    TryImport -->|Fail| FallbackSwerex["Raise generic SwerexException"]
    
    CheckImported -->|Yes| GetModule
    UseBuiltins --> GetClass["Get exception class<br/>from module"]
    GetModule --> GetClass
    
    GetClass --> TryInstantiate["Instantiate exception<br/>with message"]
    TryInstantiate -->|Success| SetExtra["Set extra_info attribute"]
    TryInstantiate -->|Fail| FallbackSwerex
    
    SetExtra --> RaiseExc["Raise exception"]
    FallbackSwerex --> RaiseExc
```

Key behaviors:
1. The traceback is logged but not included in the raised exception (to avoid confusion about where the error occurred)
2. If the exception class cannot be imported or instantiated, a generic `SwerexException` is raised instead
3. The `extra_info` attribute is preserved and attached to the reconstructed exception
4. Built-in exceptions (like `FileNotFoundError`) are handled specially via `__builtins__`

**Sources:** [src/swerex/runtime/remote.py:84-115]()

### HTTP Status Code Convention

Remote exception transfer uses HTTP status code **511** to distinguish application exceptions from HTTP/server errors:

| Status Code | Meaning | Client Action |
|-------------|---------|---------------|
| 511 | Application exception occurred | Deserialize `_ExceptionTransfer` and reconstruct exception |
| 4xx | Client error (bad request, auth failure) | Standard HTTP error handling |
| 5xx (other) | Server error | Standard HTTP error handling |
| 2xx | Success | Parse response as normal |

**Sources:** [src/swerex/runtime/remote.py:119-122](), [src/swerex/runtime/remote.py:145-148]()

## Error Handling Patterns

### Graceful Degradation with Check Modes

The `check` parameter enables graceful error handling by controlling whether exceptions are raised:

```mermaid
graph LR
    Command["run_in_session(command)"]
    
    Command --> CheckRaise["check='raise'<br/>Strict mode"]
    Command --> CheckSilent["check='silent'<br/>Capture errors"]
    Command --> CheckIgnore["check='ignore'<br/>No exit code"]
    
    CheckRaise --> RaiseExc["Raises NonZeroExitCodeError<br/>if exit_code ≠ 0"]
    CheckSilent --> ReturnCode["Returns exit_code<br/>No exception"]
    CheckIgnore --> ReturnNone["Returns exit_code=None<br/>No validation"]
```

Example usage patterns:

**Strict validation (default for critical commands):**
```python
action = BashAction(command="git clone repo", check="raise")
# Raises NonZeroExitCodeError if clone fails
```

**Conditional logic based on exit code:**
```python
action = BashAction(command="test -f file.txt", check="silent")
result = await runtime.run_in_session(action)
if result.exit_code == 0:
    # File exists
else:
    # File does not exist
```

**Fire-and-forget background tasks:**
```python
action = BashAction(command="(long_process) &", check="ignore")
# Don't wait for exit code
```

**Sources:** [src/swerex/runtime/local.py:237-241](), [src/swerex/runtime/local.py:319-320]()

### Extra Information Attachment

The `BashIncorrectSyntaxError` demonstrates the pattern of attaching diagnostic information to exceptions:

```python
exc = BashIncorrectSyntaxError(
    msg,
    extra_info={
        "bash_stdout": stdout,
        "bash_stderr": stderr
    }
)
```

This pattern is used when:
- Exception messages might be too verbose for the exception string
- Additional structured data aids debugging
- Client code needs programmatic access to error details

The `extra_info` attribute is preserved during remote exception transfer, allowing clients to access diagnostic data even when the exception occurred on a remote server.

**Sources:** [src/swerex/runtime/local.py:113](), [src/swerex/runtime/remote.py:114]()

### Retry Logic with Exception Handling

The `RemoteRuntime._request` method implements retry logic with exponential backoff:

```mermaid
graph TB
    Start["_request(endpoint, payload)"] --> SetRetry["retry_count = 0<br/>retry_delay = 0.1s"]
    SetRetry --> Loop{retry_count <= num_retries?}
    
    Loop -->|No| RaiseLast["Raise last_exception"]
    Loop -->|Yes| TryRequest["Try HTTP request"]
    
    TryRequest --> CheckError{Exception?}
    CheckError -->|No| Success["Return parsed response"]
    CheckError -->|Yes| SaveExc["Save exception<br/>last_exception = e"]
    
    SaveExc --> IncrRetry["retry_count += 1"]
    IncrRetry --> CheckContinue{Continue<br/>retrying?}
    
    CheckContinue -->|No| RaiseLast
    CheckContinue -->|Yes| Sleep["await asyncio.sleep(retry_delay)"]
    Sleep --> Backoff["retry_delay = min(retry_delay * 2 + jitter, 5)"]
    Backoff --> Loop
```

This ensures transient network errors don't immediately fail operations, while still propagating persistent failures.

**Sources:** [src/swerex/runtime/remote.py:172-197]()

### Testing Exception Behavior

The test suite demonstrates proper exception handling patterns:

```python
# Test that exceptions are raised when expected
with pytest.raises(NonZeroExitCodeError):
    await runtime.run_in_session(BashAction(command="false", check="raise"))

# Test that extra_info is accessible
with pytest.raises(BashIncorrectSyntaxError) as e:
    await runtime.run_in_session(BashAction(command="(a"))
assert "bash_stdout" in e.value.extra_info
assert "bash_stderr" in e.value.extra_info
```

**Sources:** [tests/test_execution.py:119-120](), [tests/test_execution.py:346-350]()

---

# Page: Exception Types

# Exception Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/exceptions.py](src/swerex/exceptions.py)
- [src/swerex/runtime/local.py](src/swerex/runtime/local.py)
- [tests/test_execution.py](tests/test_execution.py)

</details>



This document describes the exception hierarchy in SWE-ReX. All exceptions inherit from `SwerexException`, providing a consistent error handling model for session management, command execution, and deployment operations. For information about how exceptions are transferred across remote runtime boundaries, see [Remote Exception Transfer](#7.2).

## Exception Hierarchy

SWE-ReX defines a structured exception hierarchy rooted at `SwerexException`. This base class allows client code to catch all SWE-ReX-specific errors while also inheriting from standard Python exception types for compatibility.

```mermaid
graph TB
    Exception["Exception<br/>(Python builtin)"]
    SwerexException["SwerexException"]
    
    subgraph "Session Management Exceptions"
        SessionNotInitializedError["SessionNotInitializedError<br/>RuntimeError"]
        SessionExistsError["SessionExistsError<br/>ValueError"]
        SessionDoesNotExistError["SessionDoesNotExistError<br/>ValueError"]
    end
    
    subgraph "Command Execution Exceptions"
        NonZeroExitCodeError["NonZeroExitCodeError<br/>RuntimeError"]
        BashIncorrectSyntaxError["BashIncorrectSyntaxError<br/>RuntimeError"]
        CommandTimeoutError["CommandTimeoutError<br/>RuntimeError, TimeoutError"]
        NoExitCodeError["NoExitCodeError<br/>RuntimeError"]
    end
    
    subgraph "Deployment Exceptions"
        DeploymentNotStartedError["DeploymentNotStartedError<br/>RuntimeError"]
        DeploymentStartupError["DeploymentStartupError<br/>RuntimeError"]
        DockerPullError["DockerPullError<br/>DeploymentStartupError"]
    end
    
    subgraph "Testing Exceptions"
        DummyOutputsExhaustedError["DummyOutputsExhaustedError<br/>RuntimeError"]
    end
    
    Exception --> SwerexException
    
    SwerexException --> SessionNotInitializedError
    SwerexException --> SessionExistsError
    SwerexException --> SessionDoesNotExistError
    
    SwerexException --> NonZeroExitCodeError
    SwerexException --> BashIncorrectSyntaxError
    SwerexException --> CommandTimeoutError
    SwerexException --> NoExitCodeError
    
    SwerexException --> DeploymentNotStartedError
    SwerexException --> DeploymentStartupError
    DeploymentStartupError --> DockerPullError
    
    SwerexException --> DummyOutputsExhaustedError
```

Sources: [src/swerex/exceptions.py:1-53]()

## Base Exception Class

### SwerexException

The root exception class for all SWE-ReX errors. This allows clients to catch all framework-specific exceptions with a single except clause.

**Definition:** [src/swerex/exceptions.py:4-5]()

```python
class SwerexException(Exception):
    """Any exception that is raised by SWE-Rex."""
```

## Session Management Exceptions

These exceptions are raised during session lifecycle operations: creation, access, and cleanup.

| Exception | Inherits From | Raised When | Example Scenario |
|-----------|---------------|-------------|------------------|
| `SessionNotInitializedError` | `RuntimeError` | Attempting to execute commands before shell is spawned | Calling `run()` before `start()` |
| `SessionExistsError` | `ValueError` | Creating a session with a name that already exists | Duplicate `create_session()` call |
| `SessionDoesNotExistError` | `ValueError` | Operating on a non-existent session | Running commands in closed/never-created session |

### SessionNotInitializedError

Raised when attempting to execute commands in a `BashSession` that has not been initialized via `start()`.

**Definition:** [src/swerex/exceptions.py:8-9]()

**Raised at:**
- [src/swerex/runtime/local.py:229-231]() - When `BashSession.run()` is called before `start()`

**Example Test:**
```python
# Implicitly tested - shell must be initialized before use
if self.shell is None:
    msg = "shell not initialized"
    raise SessionNotInitializedError(msg)
```

### SessionExistsError

Raised when attempting to create a session with a name that already exists in the runtime's session dictionary.

**Definition:** [src/swerex/exceptions.py:34]()

**Raised at:**
- [src/swerex/runtime/local.py:391-393]() - In `LocalRuntime.create_session()` when session name collision occurs

**Example Test:**
```python
if request.session in self.sessions:
    msg = f"session {request.session} already exists"
    raise SessionExistsError(msg)
```

### SessionDoesNotExistError

Raised when attempting to run commands in or close a session that does not exist.

**Definition:** [src/swerex/exceptions.py:37]()

**Raised at:**
- [src/swerex/runtime/local.py:404-406]() - In `LocalRuntime.run_in_session()`
- [src/swerex/runtime/local.py:411-413]() - In `LocalRuntime.close_session()`

**Test Examples:**
- [tests/test_execution.py:123-125]() - Running command in non-existent session
- [tests/test_execution.py:128-130]() - Closing non-existent session
- [tests/test_execution.py:133-138]() - Closing same session twice

Sources: [src/swerex/exceptions.py:8-37](), [src/swerex/runtime/local.py:229-231,391-393,404-413](), [tests/test_execution.py:123-138]()

## Command Execution Exceptions

These exceptions handle errors during command parsing, execution, and result retrieval in bash sessions.

| Exception | Inherits From | Raised When | Check Mode |
|-----------|---------------|-------------|------------|
| `BashIncorrectSyntaxError` | `RuntimeError` | Command fails bash syntax validation | Always checked |
| `CommandTimeoutError` | `RuntimeError, TimeoutError` | Command exceeds timeout duration | Always checked |
| `NonZeroExitCodeError` | `RuntimeError` | Command exits with non-zero code | Only if `check="raise"` |
| `NoExitCodeError` | `RuntimeError` | Unable to retrieve command exit code | Only if `check="raise"` |

### BashIncorrectSyntaxError

Raised when a bash command fails syntax validation via `bash -n` before execution. This exception includes additional diagnostic information in its `extra_info` attribute.

**Definition:** [src/swerex/exceptions.py:16-25]()

```python
class BashIncorrectSyntaxError(SwerexException, RuntimeError):
    def __init__(self, message: str, *, extra_info: dict[str, Any] = None):
        super().__init__(message)
        if extra_info is None:
            extra_info = {}
        self.extra_info = extra_info
```

**Validation Logic:** [src/swerex/runtime/local.py:100-114]()

The `_check_bash_command()` function validates syntax by running:
```bash
/usr/bin/env bash -n << 'SOUNIQUEEOF'
<command>
SOUNIQUEEOF
```

**Extra Info Fields:**
- `bash_stdout`: Standard output from syntax check
- `bash_stderr`: Standard error from syntax check

**Test Example:** [tests/test_execution.py:345-350]()

### CommandTimeoutError

Raised when a command execution exceeds its configured timeout duration. Inherits from both `RuntimeError` and `TimeoutError` for broad compatibility.

**Definition:** [src/swerex/exceptions.py:28]()

**Raised at:**
- [src/swerex/runtime/local.py:254-256]() - Interactive command timeout in `_run_interactive()`
- [src/swerex/runtime/local.py:313-315]() - Normal command timeout in `_run_normal()`
- [src/swerex/runtime/local.py:328-330]() - Exit code retrieval timeout
- [src/swerex/runtime/local.py:342-343]() - PS1 expectation timeout
- [src/swerex/runtime/local.py:440-442]() - Subprocess timeout in `execute()`

**Test Examples:**
- [tests/test_execution.py:99-101]() - Execute command timeout
- [tests/test_execution.py:141-143]() - Session command timeout
- [tests/test_execution.py:175-179]() - Interactive command timeout

### NonZeroExitCodeError

Raised when a command completes with a non-zero exit code and the `check` parameter is set to `"raise"`.

**Definition:** [src/swerex/exceptions.py:12-13]()

**Raised at:**
- [src/swerex/runtime/local.py:237-241]() - In `BashSession.run()` when `action.check == "raise"`
- [src/swerex/runtime/local.py:443-450]() - In `LocalRuntime.execute()` when `command.check == True`

**Check Mode Behavior:**

```mermaid
graph LR
    Command["Command Execution"]
    CheckExitCode{"Exit Code != 0?"}
    CheckMode{"Check Mode"}
    
    Command --> CheckExitCode
    CheckExitCode -->|"No"| Success["Return Observation"]
    CheckExitCode -->|"Yes"| CheckMode
    
    CheckMode -->|"'raise'"| Raise["Raise NonZeroExitCodeError"]
    CheckMode -->|"'silent'"| ReturnWithCode["Return Observation<br/>with exit_code set"]
    CheckMode -->|"'ignore'"| ReturnNoCode["Return Observation<br/>exit_code = None"]
    
    style Raise fill:#ffcccc
    style Success fill:#ccffcc
```

**Test Examples:**
- [tests/test_execution.py:118-120]() - Basic non-zero exit code
- [tests/test_execution.py:242-244]() - Command fails with check enabled

### NoExitCodeError

Raised when the system cannot retrieve the exit code of a command. This typically indicates a problem with the shell state or PS1 detection mechanism.

**Definition:** [src/swerex/exceptions.py:31]()

**Raised at:**
- [src/swerex/runtime/local.py:328-330]() - Timeout while retrieving exit code via `echo $?`
- [src/swerex/runtime/local.py:333-335]() - Failed to parse exit code from shell output

**Context:** Exit codes are retrieved by sending `echo EXITCODESTART$?EXITCODEEND` after command execution and parsing the output [src/swerex/runtime/local.py:323-337]().

Sources: [src/swerex/exceptions.py:12-31](), [src/swerex/runtime/local.py:100-114,237-241,254-343,440-450](), [tests/test_execution.py:99-101,118-120,141-143,175-179,242-244,345-350]()

## Deployment Exceptions

These exceptions handle errors during deployment infrastructure provisioning and startup.

| Exception | Inherits From | Purpose |
|-----------|---------------|---------|
| `DeploymentNotStartedError` | `RuntimeError` | Deployment accessed before `start()` called |
| `DeploymentStartupError` | `RuntimeError` | Generic deployment initialization failure |
| `DockerPullError` | `DeploymentStartupError` | Docker image pull operation failed |

### DeploymentNotStartedError

Raised when attempting to access deployment properties (e.g., runtime, host) before calling the `start()` method.

**Definition:** [src/swerex/exceptions.py:40-42]()

```python
class DeploymentNotStartedError(SwerexException, RuntimeError):
    def __init__(self, message="Deployment not started"):
        super().__init__(message)
```

**Use Case:** Deployments must be explicitly started before their runtime instances become available. This exception enforces that lifecycle requirement.

### DeploymentStartupError

A general exception for failures during deployment initialization. This serves as a base class for more specific deployment errors.

**Definition:** [src/swerex/exceptions.py:45]()

### DockerPullError

Specialized exception raised when Docker image pull operations fail during `DockerDeployment` setup.

**Definition:** [src/swerex/exceptions.py:48]()

**Context:** Inherits from `DeploymentStartupError` to indicate a specific phase of deployment initialization failure.

Sources: [src/swerex/exceptions.py:40-48]()

## Testing Exception

### DummyOutputsExhaustedError

Raised by the `DummyRuntime` (used in testing) when its pre-configured output queue is exhausted.

**Definition:** [src/swerex/exceptions.py:51-52]()

```python
class DummyOutputsExhaustedError(SwerexException, RuntimeError):
    """Raised if we try to pop from the dummy runtime's 
       run_in_session_outputs list, but it's empty."""
```

**Purpose:** The `DummyRuntime` (see [Dummy Runtime](#3.4)) allows tests to provide predetermined responses. This exception signals when more responses are requested than were configured.

Sources: [src/swerex/exceptions.py:51-52]()

## Exception Usage Patterns

The following diagram maps exception types to the runtime layers where they originate:

```mermaid
graph TB
    subgraph "Client Layer"
        Agent["AI Agent Code"]
    end
    
    subgraph "Runtime Layer"
        AbstractRuntime["AbstractRuntime"]
        LocalRuntime["LocalRuntime"]
        RemoteRuntime["RemoteRuntime"]
    end
    
    subgraph "Session Layer"
        BashSession["BashSession"]
    end
    
    subgraph "Deployment Layer"
        Deployment["Deployment Classes"]
    end
    
    Agent -->|"catches"| AllExceptions["All SwerexException Types"]
    
    LocalRuntime -->|"raises"| SessionExceptions["SessionExistsError<br/>SessionDoesNotExistError"]
    
    BashSession -->|"raises"| SessionInit["SessionNotInitializedError"]
    BashSession -->|"raises"| CommandExceptions["BashIncorrectSyntaxError<br/>CommandTimeoutError<br/>NonZeroExitCodeError<br/>NoExitCodeError"]
    
    Deployment -->|"raises"| DeploymentExceptions["DeploymentNotStartedError<br/>DeploymentStartupError<br/>DockerPullError"]
    
    RemoteRuntime -.transfers via HTTP.-> CommandExceptions
    
    style AllExceptions fill:#e8e8e8
    style SessionExceptions fill:#fff4e1
    style CommandExceptions fill:#ffe1e1
    style DeploymentExceptions fill:#e1f5ff
```

Sources: [src/swerex/runtime/local.py:18-26,229-450](), [src/swerex/exceptions.py:1-53]()

## Exception Attributes Summary

Most exceptions only carry a message string, but some include additional structured data:

| Exception | Special Attributes | Type | Purpose |
|-----------|-------------------|------|---------|
| `BashIncorrectSyntaxError` | `extra_info` | `dict[str, Any]` | Contains `bash_stdout` and `bash_stderr` from syntax validation |
| `DeploymentNotStartedError` | (default message) | N/A | Always uses "Deployment not started" unless overridden |

**Example: Accessing Extra Info**

```python
try:
    await runtime.run_in_session(BashAction(command="(invalid"))
except BashIncorrectSyntaxError as e:
    print(f"Message: {e}")
    print(f"Bash stderr: {e.extra_info['bash_stderr']}")
    print(f"Bash stdout: {e.extra_info['bash_stdout']}")
```

Sources: [src/swerex/exceptions.py:16-25,40-42](), [tests/test_execution.py:345-350]()

---

# Page: Remote Exception Transfer

# Remote Exception Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/remote.py](src/swerex/runtime/remote.py)
- [src/swerex/server.py](src/swerex/server.py)
- [tests/test_local_runtime.py](tests/test_local_runtime.py)

</details>



## Purpose and Scope

This document describes the remote exception transfer mechanism in SWE-ReX, which enables exceptions raised in `LocalRuntime` instances running on remote servers to be properly reconstructed and re-raised on the client side in `RemoteRuntime`. This mechanism preserves exception types, messages, tracebacks, and custom attributes across the HTTP boundary, allowing clients to handle remote errors as if they occurred locally.

For information about the exception hierarchy and specific exception types in SWE-ReX, see [Exception Types](#7.1). For details on the client-server architecture, see [Client-Server Architecture](#2.3).

---

## Overview

When using `RemoteRuntime` to communicate with a remote FastAPI server, exceptions raised during command execution need to be transferred from the server to the client. The `_ExceptionTransfer` mechanism serializes exceptions on the server side, transmits them as JSON over HTTP with status code 511, and reconstructs them on the client side to preserve the original exception type and context.

**Sources:** [src/swerex/runtime/remote.py:1-266](), [src/swerex/server.py:1-222]()

---

## Transfer Flow

```mermaid
sequenceDiagram
    participant Client as "RemoteRuntime<br/>(Client)"
    participant HTTP as "HTTP<br/>Transport"
    participant Server as "FastAPI<br/>Server"
    participant Runtime as "LocalRuntime<br/>(Server)"
    
    Client->>HTTP: "POST /run_in_session"
    HTTP->>Server: "Forward request"
    Server->>Runtime: "runtime.run_in_session()"
    
    Runtime->>Runtime: "Exception raised<br/>(e.g., NonZeroExitCode)"
    Runtime-->>Server: "Exception propagates"
    
    Note over Server: "exception_handler()<br/>catches exception"
    Server->>Server: "Create _ExceptionTransfer<br/>- message<br/>- class_path<br/>- traceback<br/>- extra_info"
    Server->>HTTP: "Status 511<br/>JSON: {swerexception: {...}}"
    
    HTTP->>Client: "Response with status 511"
    Note over Client: "_handle_response_errors()<br/>detects status 511"
    Client->>Client: "_handle_transfer_exception()<br/>- Parse class_path<br/>- Import module<br/>- Reconstruct exception<br/>- Attach extra_info"
    Client->>Client: "raise exception from None"
```

**Sources:** [src/swerex/server.py:105-119](), [src/swerex/runtime/remote.py:84-126]()

---

## The _ExceptionTransfer Model

The `_ExceptionTransfer` class is a Pydantic model that serializes exception information for transmission over HTTP. It captures all necessary information to reconstruct the exception on the client side.

### Model Structure

| Field | Type | Description |
|-------|------|-------------|
| `message` | `str` | The exception message (from `str(exc)`) |
| `class_path` | `str` | Fully qualified exception class name (e.g., `"swerex.exceptions.NonZeroExitCode"`) |
| `traceback` | `str` | Full traceback string from `traceback.format_exc()` |
| `extra_info` | `dict[str, Any]` | Custom attributes stored in `exc.extra_info` |

### Example Transfer Object

```json
{
  "swerexception": {
    "message": "Command failed with exit code 1",
    "class_path": "swerex.exceptions.NonZeroExitCode",
    "traceback": "Traceback (most recent call last):\n  File ...",
    "extra_info": {
      "exit_code": 1,
      "command": "ls /nonexistent"
    }
  }
}
```

**Sources:** [src/swerex/runtime/abstract.py]() (imported in [src/swerex/runtime/remote.py:35]()), [src/swerex/server.py:27]()

---

## Server-Side Exception Serialization

The FastAPI server includes a global exception handler that catches all exceptions (except HTTP exceptions) and converts them into `_ExceptionTransfer` objects.

### Exception Handler Implementation

```mermaid
graph TB
    Request["HTTP Request"]
    Endpoint["FastAPI Endpoint<br/>(e.g., /run_in_session)"]
    Runtime["LocalRuntime Method"]
    Exception["Exception Raised"]
    Handler["exception_handler()<br/>server.py:105-119"]
    Transfer["Create _ExceptionTransfer"]
    Response["JSONResponse<br/>Status: 511"]
    
    Request --> Endpoint
    Endpoint --> Runtime
    Runtime --> Exception
    Exception --> Handler
    Handler --> Transfer
    Transfer --> Response
    
    Transfer -.includes.-> Msg["str(exc)"]
    Transfer -.includes.-> ClassPath["type(exc).__module__ + '.' +<br/>type(exc).__name__"]
    Transfer -.includes.-> TB["traceback.format_exc()"]
    Transfer -.includes.-> Extra["getattr(exc, 'extra_info', {})"]
```

The handler performs the following steps:
1. Checks if the exception is an `HTTPException` (passes through if so)
2. Extracts the `extra_info` attribute from the exception (if present)
3. Creates an `_ExceptionTransfer` object with:
   - Message from `str(exc)`
   - Class path from `type(exc).__module__ + "." + type(exc).__name__`
   - Full traceback from `traceback.format_exc()`
   - Extra info dictionary
4. Returns a `JSONResponse` with status code 511 and the serialized transfer object

**Sources:** [src/swerex/server.py:105-119]()

---

## Client-Side Exception Reconstruction

The `RemoteRuntime` class includes methods to detect and reconstruct exceptions from HTTP responses with status code 511.

### Detection and Reconstruction Flow

```mermaid
graph TB
    Response["HTTP Response"]
    Check{"Status == 511?"}
    Parse["Parse JSON:<br/>_ExceptionTransfer(**data['swerexception'])"]
    Handle["_handle_transfer_exception()"]
    
    ExtractPath["Extract module and<br/>exception name from class_path"]
    ImportMod{"Module in<br/>sys.modules?"}
    TryImport["Try __import__(module)"]
    ImportSuccess{"Import<br/>succeeded?"}
    Fallback1["Raise SwerexException<br/>with message"]
    
    GetModule["Get module object<br/>from sys.modules"]
    GetExc{"Exception class<br/>exists?"}
    CreateExc["Instantiate exception<br/>with message"]
    AttachExtra["exception.extra_info =<br/>exc_transfer.extra_info"]
    RaiseExc["raise exception from None"]
    Fallback2["Raise SwerexException"]
    
    Response --> Check
    Check -->|Yes| Parse
    Parse --> Handle
    Handle --> ExtractPath
    
    ExtractPath --> ImportMod
    ImportMod -->|No| TryImport
    ImportMod -->|Yes| GetModule
    
    TryImport --> ImportSuccess
    ImportSuccess -->|No| Fallback1
    ImportSuccess -->|Yes| GetModule
    
    GetModule --> GetExc
    GetExc -->|Yes| CreateExc
    GetExc -->|No| Fallback2
    
    CreateExc --> AttachExtra
    AttachExtra --> RaiseExc
```

**Sources:** [src/swerex/runtime/remote.py:84-126]()

---

## Exception Reconstruction Algorithm

The `_handle_transfer_exception` method implements a sophisticated algorithm to reconstruct the original exception type on the client side.

### Step-by-Step Process

#### 1. Parse Class Path
The `class_path` string (e.g., `"swerex.exceptions.NonZeroExitCode"`) is split into module and class name:

```python
module, _, exc_name = exc_transfer.class_path.rpartition(".")
```

**Sources:** [src/swerex/runtime/remote.py:88]()

#### 2. Handle Built-in Exceptions
If the module is `"builtins"`, the exception is a Python built-in (e.g., `ValueError`, `TypeError`):

```python
if module == "builtins":
    module_obj = __builtins__
```

**Sources:** [src/swerex/runtime/remote.py:90-91]()

#### 3. Import Module if Needed
For non-built-in exceptions, the module is imported dynamically if not already in `sys.modules`:

```python
if module not in sys.modules:
    try:
        __import__(module)
    except ImportError:
        exc = SwerexException(exc_transfer.message)
        raise exc from None
module_obj = sys.modules[module]
```

**Sources:** [src/swerex/runtime/remote.py:93-101]()

#### 4. Instantiate Exception
The exception class is retrieved from the module and instantiated with the original message:

```python
if isinstance(module_obj, dict):
    # __builtins__, sometimes
    exception = module_obj[exc_name](exc_transfer.message)
else:
    exception = getattr(module_obj, exc_name)(exc_transfer.message)
```

**Sources:** [src/swerex/runtime/remote.py:103-107]()

#### 5. Attach Extra Info
Custom attributes are restored via the `extra_info` attribute:

```python
exception.extra_info = exc_transfer.extra_info
```

**Sources:** [src/swerex/runtime/remote.py:114]()

#### 6. Raise Exception
The reconstructed exception is raised with `from None` to suppress the intermediate HTTP/JSON handling:

```python
raise exception from None
```

**Sources:** [src/swerex/runtime/remote.py:115]()

---

## Fallback Handling

If the exception cannot be reconstructed (due to import failures, missing attributes, or type errors), the system falls back to raising a generic `SwerexException` with the original message:

```python
except (AttributeError, TypeError):
    exception = SwerexException(exc_transfer.message)
```

This ensures that even if the specific exception type cannot be reconstructed, the error is still propagated to the client with the original error message.

**Sources:** [src/swerex/runtime/remote.py:108-113]()

---

## HTTP Status Code 511

The system uses HTTP status code 511 to distinguish SWE-ReX exceptions from standard HTTP errors. This allows the client to differentiate between:

- **Status 511**: A SWE-ReX exception that should be reconstructed and re-raised
- **Status 4xx/5xx**: Standard HTTP errors (authentication failures, server errors, etc.)

The `_handle_response_errors` method checks the response status and delegates to `_handle_transfer_exception` for status 511:

```python
if response.status == 511:
    data = await response.json()
    exc_transfer = _ExceptionTransfer(**data["swerexception"])
    self._handle_transfer_exception(exc_transfer)
```

**Sources:** [src/swerex/runtime/remote.py:119-122](), [src/swerex/runtime/remote.py:145-148]()

---

## Traceback Logging

The original server-side traceback is logged on the client side for debugging purposes:

```python
if exc_transfer.traceback:
    self.logger.critical("Traceback: \n%s", exc_transfer.traceback)
```

This allows developers to see the full context of where the exception occurred on the server, even though the exception is re-raised on the client side.

**Sources:** [src/swerex/runtime/remote.py:86-87]()

---

## Integration with Request Handling

All `RemoteRuntime` methods that make HTTP requests use the `_request` helper method, which automatically handles exception transfer:

### Request Methods Using Exception Transfer

| Method | Endpoint | Description |
|--------|----------|-------------|
| `create_session` | `POST /create_session` | Session creation errors |
| `run_in_session` | `POST /run_in_session` | Command execution errors |
| `close_session` | `POST /close_session` | Session cleanup errors |
| `execute` | `POST /execute` | Direct command errors |
| `read_file` | `POST /read_file` | File reading errors |
| `write_file` | `POST /write_file` | File writing errors |
| `upload` | `POST /upload` | File upload errors |

Each of these methods automatically reconstructs and re-raises exceptions from the server.

**Sources:** [src/swerex/runtime/remote.py:165-265]()

---

## Example: NonZeroExitCode Transfer

Consider a command that fails with a non-zero exit code:

### Server Side
1. `LocalRuntime` raises `NonZeroExitCode("Command failed with exit code 1")`
2. Exception has `extra_info = {"exit_code": 1, "command": "ls /nonexistent"}`
3. Server serializes to `_ExceptionTransfer`:
   ```json
   {
     "message": "Command failed with exit code 1",
     "class_path": "swerex.exceptions.NonZeroExitCode",
     "traceback": "Traceback (most recent call last):\n...",
     "extra_info": {"exit_code": 1, "command": "ls /nonexistent"}
   }
   ```

### Client Side
1. `RemoteRuntime` receives status 511
2. Parses `_ExceptionTransfer` object
3. Imports `swerex.exceptions` module
4. Gets `NonZeroExitCode` class
5. Instantiates: `NonZeroExitCode("Command failed with exit code 1")`
6. Sets `exception.extra_info = {"exit_code": 1, "command": "ls /nonexistent"}`
7. Raises the exception

The client code receives an exception that is identical in type and content to the one raised on the server.

**Sources:** [src/swerex/runtime/remote.py:84-126](), [src/swerex/server.py:105-119]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.py](docs/examples.py)
- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



## Purpose and Scope

This document details the testing infrastructure for SWE-ReX, focusing on test fixtures, remote server setup, and testing patterns. The testing system enables verification of both local and remote runtime execution, deployment lifecycle management, and server API functionality. For runtime-specific testing details, see page 3.

## Core Testing Components

SWE-ReX uses pytest with session-scoped and function-scoped fixtures to provide test isolation. The test infrastructure consists of:

- `conftest.py` providing shared fixtures: `remote_server`, `remote_runtime`, `runtime_with_default_session`
- `RemoteServer` dataclass for test server state management
- Test marker system for categorizing slow and cloud tests
- Docker-based test container for isolated execution
- GitHub Actions CI workflow for automated testing

The test suite verifies deployment configurations, runtime implementations, server endpoints, and exception handling across different execution environments.

Sources: [tests/conftest.py:1-81]()

## Test Fixtures

### RemoteServer Dataclass

The `RemoteServer` dataclass encapsulates test server state:

```mermaid
classDiagram
    class RemoteServer {
        +int port
        +dict headers
    }
    
    note for RemoteServer "Dataclass defined at tests/conftest.py:22-25\nDefaults headers to X-API-Key: testkey"
```

This dataclass stores the dynamically assigned port and authentication headers used by test clients.

Sources: [tests/conftest.py:22-25]()

### remote_server Fixture

The `remote_server` fixture is session-scoped and creates a FastAPI server for testing:

**Fixture Implementation (Natural Language to Code Bridge)**

```mermaid
flowchart TD
    fixture["@pytest.fixture(scope='session')\nremote_server()"]
    find_port["find_free_port()"]
    set_token["swerex.server.AUTH_TOKEN = TEST_API_KEY"]
    run_uvicorn["uvicorn.run(swerex.server.app, ...)"]
    thread["threading.Thread(target=run_server, daemon=True)"]
    wait_loop["for _ in range(max_retries):\n  socket.create_connection()"]
    return_obj["return RemoteServer(port)"]
    
    fixture --> find_port
    find_port --> set_token
    set_token --> run_uvicorn
    run_uvicorn --> thread
    thread --> wait_loop
    wait_loop --> return_obj
```

The fixture implementation:

1. Calls `find_free_port()` to obtain an available port
2. Sets `swerex.server.AUTH_TOKEN = TEST_API_KEY` for authentication
3. Launches `uvicorn.run()` with `swerex.server.app` in a daemon thread
4. Polls `socket.create_connection(("127.0.0.1", port), timeout=1)` up to 10 times with 0.1s delay
5. Fails test with `pytest.fail()` if server doesn't start within timeout
6. Returns `RemoteServer(port)` instance with headers `{"X-API-Key": TEST_API_KEY}`

Sources: [tests/conftest.py:28-52]()

### remote_runtime Fixture

The `remote_runtime` fixture creates a `RemoteRuntime` instance connected to the test server:

```mermaid
flowchart TD
    fixture["@pytest.fixture async\nremote_runtime(remote_server)"]
    create["RemoteRuntime(port=remote_server.port,\n  auth_token=TEST_API_KEY)"]
    yield["yield r"]
    cleanup["await r.close()"]
    
    fixture --> create
    create --> yield
    yield --> cleanup
```

The fixture creates a `RemoteRuntime` instance with the test server's port and API key, yields it for test usage, then calls `await r.close()` in the finally block to cleanup resources.

Sources: [tests/conftest.py:55-62]()

### runtime_with_default_session Fixture

The `runtime_with_default_session` fixture provides a runtime with an active bash session:

```mermaid
flowchart TD
    fixture["@pytest.fixture async\nruntime_with_default_session(remote_runtime)"]
    create_session["await remote_runtime.create_session(\n  CreateBashSessionRequest())"]
    yield["yield remote_runtime"]
    close_session["await remote_runtime.close_session(\n  CloseBashSessionRequest())"]
    
    fixture --> create_session
    create_session --> yield
    yield --> close_session
```

This fixture calls `create_session()` with a `CreateBashSessionRequest`, yields the runtime, then calls `close_session()` with a `CloseBashSessionRequest` for cleanup.

Sources: [tests/conftest.py:65-72]()

### Helper Classes for Tests

The `conftest.py` module defines helper classes that extend request models with timeout defaults:

| Class | Base Class | Purpose |
|-------|-----------|---------|
| `_Action` | `BashAction` | Sets default timeout of 5 seconds for test actions |
| `_Command` | `Command` | Sets default timeout of 5 seconds for test commands |

These helper classes prevent tests from hanging indefinitely if commands don't complete.

Sources: [tests/conftest.py:75-81]()

## Testing Patterns

### Testing Deployment Configurations

Deployment configuration tests verify that `DeploymentConfig` models properly validate and instantiate deployments. Test pattern:

```mermaid
flowchart LR
    config["DockerDeploymentConfig(...)"]
    validate["Model validation & field processing"]
    get_deployment["config.get_deployment()"]
    deployment["DockerDeployment instance"]
    
    config --> validate
    validate --> get_deployment
    get_deployment --> deployment
```

Example test patterns from [tests/test_docker_deployment.py]():

- **Platform argument extraction**: Tests verify that `--platform` arguments in `docker_args` are extracted to the `platform` field
- **Container runtime configuration**: Tests verify `container_runtime` defaults to "docker" and can be set to "podman"
- **Validation error handling**: Tests verify that specifying platform in both `platform` field and `docker_args` raises `ValueError`

Sources: [tests/test_docker_deployment.py:32-46](), [tests/test_docker_deployment.py:48-75]()

### Testing Deployment Lifecycle

Deployment lifecycle tests verify the start/stop/is_alive methods:

**Deployment Test Pattern**

```mermaid
sequenceDiagram
    participant Test
    participant Deployment as "DockerDeployment"
    participant Container as "Docker Container"
    
    Test->>Deployment: "await d.is_alive()"
    Deployment-->>Test: "raises RuntimeError"
    
    Test->>Deployment: "await d.start()"
    Deployment->>Container: "Start container"
    Container-->>Deployment: "Container running"
    Deployment-->>Test: "None"
    
    Test->>Deployment: "await d.is_alive()"
    Deployment->>Container: "Check status"
    Container-->>Deployment: "Running"
    Deployment-->>Test: "True"
    
    Test->>Deployment: "await d.stop()"
    Deployment->>Container: "Stop container"
    Container-->>Deployment: "Stopped"
    Deployment-->>Test: "None"
```

Test execution pattern:
1. Call `is_alive()` before start - expect `RuntimeError`
2. Call `start()` - deployment provisions infrastructure
3. Call `is_alive()` - expect `True`
4. Call `stop()` - deployment cleans up resources

Sources: [tests/test_docker_deployment.py:8-16]()

### Testing with Python Standalone

The Docker deployment supports Python standalone installations for images without Python. Test pattern:

```mermaid
flowchart TD
    config["DockerDeployment(\n  image='ubuntu:latest',\n  python_standalone_dir='/root')"]
    start["await d.start()"]
    download["Download Python standalone"]
    extract["Extract to /root"]
    server["Start server with standalone Python"]
    verify["assert await d.is_alive()"]
    
    config --> start
    start --> download
    download --> extract
    extract --> server
    server --> verify
```

This test is marked with `@pytest.mark.slow` because it downloads and extracts Python.

Sources: [tests/test_docker_deployment.py:19-28]()

### Testing Remote Server Setup

Remote server tests verify FastAPI endpoint functionality and authentication:

**Test Pattern for Server Endpoints**

```mermaid
flowchart TD
    client["aiohttp.ClientSession"]
    request_auth["GET /is_alive\nheaders={'X-API-Key': TEST_API_KEY}"]
    request_no_auth["GET /is_alive\nno headers"]
    response_200["HTTP 200: {'alive': True}"]
    response_403["HTTP 403: Forbidden"]
    
    client --> request_auth
    client --> request_no_auth
    request_auth --> response_200
    request_no_auth --> response_403
```

Tests verify:
- Authenticated requests with `X-API-Key` header return 200
- Unauthenticated requests return 403
- Response bodies contain expected data

Sources: [tests/conftest.py:19]()

## Test Markers

SWE-ReX uses pytest markers to categorize tests:

| Marker | Purpose | CI Behavior |
|--------|---------|-------------|
| `@pytest.mark.slow` | Tests that take significant time (e.g., downloading Python standalone) | Run in CI |
| `@pytest.mark.cloud` | Tests requiring cloud credentials (Modal, Fargate, Daytona) | Skipped in CI by default |

The `@pytest.mark.slow` marker is used for tests like:
- Docker deployment with Python standalone download
- Full deployment lifecycle tests with image building

The `@pytest.mark.cloud` marker is used for:
- `ModalDeployment` tests requiring Modal credentials
- `FargateDeployment` tests requiring AWS credentials
- `DaytonaDeployment` tests requiring Daytona API keys

Sources: [tests/test_docker_deployment.py:19](), [tests/test_docker_deployment.py:31]()

## Test Constants

The test suite defines constants in `conftest.py`:

| Constant | Value | Purpose |
|----------|-------|---------|
| `TEST_API_KEY` | `"testkey"` | Authentication token for test server |

This constant is used by:
- `remote_server` fixture to set `swerex.server.AUTH_TOKEN`
- `RemoteServer.headers` default value
- `remote_runtime` fixture to authenticate with test server
- Test cases verifying authentication behavior

Sources: [tests/conftest.py:19]()

## Test File Organization

SWE-ReX tests are organized by component:

| Test File | Components Tested | Key Test Functions |
|-----------|-------------------|-------------------|
| `test_docker_deployment.py` | `DockerDeployment`, `DockerDeploymentConfig` | `test_docker_deployment()`, `test_docker_deployment_with_python_standalone()`, `test_docker_deployment_config_platform()` |
| `test_server.py` | FastAPI server, authentication middleware | Server endpoint and auth tests |
| `test_runtime.py` | `LocalRuntime`, `RemoteRuntime` | Runtime method tests |
| `test_session.py` | `BashSession` | Session lifecycle and command execution tests |

Each test file focuses on a specific component or subsystem, using the fixtures from `conftest.py` for shared setup.

Sources: [tests/test_docker_deployment.py:1-104]()

## Fixture Dependency Chain

The fixtures form a dependency chain that builds up test infrastructure:

**Fixture Dependency Graph (Code Entity Bridge)**

```mermaid
graph TD
    find_free_port["find_free_port()"]
    remote_server["@pytest.fixture(scope='session')\nremote_server() -> RemoteServer"]
    remote_runtime["@pytest.fixture\nremote_runtime(remote_server) -> RemoteRuntime"]
    runtime_with_session["@pytest.fixture\nruntime_with_default_session(remote_runtime) -> RemoteRuntime"]
    
    find_free_port --> remote_server
    remote_server --> remote_runtime
    remote_runtime --> runtime_with_session
    
    remote_server -.provides.-> port["port: int"]
    remote_server -.provides.-> headers["headers: dict"]
    remote_runtime -.provides.-> runtime_obj["RemoteRuntime instance"]
    runtime_with_session -.provides.-> runtime_with_bash["RemoteRuntime with 'default' session"]
```

Tests can use any level of this fixture chain depending on their needs:
- Tests needing just a server use `remote_server`
- Tests needing a runtime connection use `remote_runtime`
- Tests needing an active session use `runtime_with_default_session`

Sources: [tests/conftest.py:28-72]()

## Running Tests

### Local Test Execution

To run the tests locally:

```bash
# Install development dependencies
pip install -e '.[dev]'

# Run all tests
pytest

# Run tests with coverage
pytest --cov swerex

# Skip cloud tests
pytest -k "not cloud"
```

### Docker Test Execution

To run tests in the Docker environment:

```bash
# Build the test Docker image
./tests/setup_test_docker.sh

# Run tests in Docker
docker run --rm swe-rex-test:latest pytest
```

Sources: [tests/setup_test_docker.sh:1-10]()

## Test Fixtures in Detail

The `conftest.py` file provides several fixtures that are essential to the testing infrastructure:

| Fixture | Scope | Purpose |
|---------|-------|---------|
| `remote_server` | session | Starts a test server on a free port and ensures it's ready for testing |
| `remote_runtime` | function | Creates a RemoteRuntime instance connected to the test server |
| `runtime_with_default_session` | function | Creates a default bash session for testing session-based operations |

The `remote_server` fixture is particularly important as it:
1. Finds an available port using `find_free_port()`
2. Starts a FastAPI server in a separate thread
3. Configures the server with the test API key
4. Verifies the server is responsive before proceeding with tests

Sources: [tests/conftest.py:30-54]()

## Integration with SWE-ReX Components

The testing infrastructure is designed to test all key components of SWE-ReX:

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        pytest["pytest Framework"]
        fixtures["Test Fixtures"]
        docker["Docker Environment"]
        ci["CI/CD Pipeline"]
    end
    
    subgraph "SWE-ReX Components"
        deployment["Deployment System"]
        runtime["Runtime System"]
        server["Server Component"]
        exceptions["Exception Handling"]
    end
    
    pytest --> deployment
    pytest --> runtime
    pytest --> server
    pytest --> exceptions
    
    fixtures --> deployment
    fixtures --> runtime
    fixtures --> server
```

The test fixtures and environments ensure that each component can be tested in isolation and in integration with other components.

Sources: [tests/conftest.py](), [.github/workflows/pytest.yaml]()

---

# Page: Test Fixtures and Helpers

# Test Fixtures and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.py](docs/examples.py)
- [tests/conftest.py](tests/conftest.py)

</details>



This document describes the pytest fixtures and helper utilities provided in SWE-ReX's test infrastructure. These fixtures enable consistent testing of the runtime and deployment systems, particularly for testing the client-server architecture where `RemoteRuntime` communicates with the FastAPI server.

For information about testing strategies and test organization patterns, see [Testing Strategies](#8.2). For details about the FastAPI server being tested, see [Server Component](#5).

## Overview

The test infrastructure is centered around [tests/conftest.py](), which provides three primary pytest fixtures and several helper utilities. These fixtures manage the lifecycle of a test FastAPI server, create remote runtime instances, and set up common session configurations. The fixtures are designed to work with pytest's async support and handle proper resource cleanup.

```mermaid
graph TB
    conftest["tests/conftest.py"]
    
    subgraph "Fixtures"
        remote_server["remote_server<br/>(session-scoped)"]
        remote_runtime["remote_runtime<br/>(function-scoped)"]
        runtime_with_default_session["runtime_with_default_session<br/>(function-scoped)"]
    end
    
    subgraph "Helper Classes"
        RemoteServer["RemoteServer dataclass"]
        _Action["_Action class"]
        _Command["_Command class"]
    end
    
    subgraph "Dependencies"
        uvicorn["uvicorn server"]
        threading["threading.Thread"]
        socket["socket connection check"]
        free_port["find_free_port()"]
    end
    
    conftest --> remote_server
    conftest --> remote_runtime
    conftest --> runtime_with_default_session
    conftest --> RemoteServer
    conftest --> _Action
    conftest --> _Command
    
    remote_server --> RemoteServer
    remote_server --> uvicorn
    remote_server --> threading
    remote_server --> socket
    remote_server --> free_port
    
    remote_runtime --> remote_server
    remote_runtime -.depends on.-> remote_server
    
    runtime_with_default_session --> remote_runtime
    runtime_with_default_session -.depends on.-> remote_runtime
```

**Diagram: Test Fixture Architecture**

Sources: [tests/conftest.py:1-81]()

## RemoteServer Dataclass

The `RemoteServer` dataclass encapsulates the configuration for a test server instance, storing the port number and authentication headers.

```mermaid
classDiagram
    class RemoteServer {
        +int port
        +dict[str, str] headers
    }
    
    class Fixture_remote_server {
        +find_free_port()
        +threading.Thread(run_server)
        +socket.create_connection()
        +returns RemoteServer
    }
    
    RemoteServer <-- Fixture_remote_server : creates
    
    note for RemoteServer "headers default to X-API-Key: testkey"
```

**Diagram: RemoteServer Dataclass Structure**

The dataclass is defined at [tests/conftest.py:22-26]() with two fields:
- `port`: The TCP port where the test server is running
- `headers`: Authentication headers with a default `X-API-Key` set to `TEST_API_KEY`

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `port` | `int` | (required) | TCP port for server connection |
| `headers` | `dict[str, str]` | `{"X-API-Key": "testkey"}` | HTTP headers including authentication token |

Sources: [tests/conftest.py:19-26]()

## Session-Scoped Server Fixture

The `remote_server` fixture is the foundation of the test infrastructure, providing a session-scoped FastAPI server that runs for the entire test session. This fixture is crucial for testing `RemoteRuntime` without requiring external infrastructure.

```mermaid
sequenceDiagram
    participant pytest
    participant remote_server_fixture
    participant threading_Thread
    participant uvicorn
    participant swerex_server
    participant socket_check
    
    Note over pytest,socket_check: Session Startup (Once per test session)
    
    pytest->>remote_server_fixture: Request fixture
    remote_server_fixture->>remote_server_fixture: find_free_port()
    Note over remote_server_fixture: port = 54321 (example)
    
    remote_server_fixture->>swerex_server: Set AUTH_TOKEN = "testkey"
    
    remote_server_fixture->>threading_Thread: Create daemon thread
    Note over threading_Thread: target=run_server
    
    threading_Thread->>uvicorn: uvicorn.run(app, port=54321)
    activate uvicorn
    
    remote_server_fixture->>socket_check: Loop: try connection
    socket_check->>uvicorn: socket.create_connection()
    
    alt Server Ready
        uvicorn-->>socket_check: Connection successful
        socket_check-->>remote_server_fixture: Server alive
    else Timeout
        socket_check-->>remote_server_fixture: Retry (max 10 times)
    end
    
    remote_server_fixture-->>pytest: Return RemoteServer(port, headers)
    
    Note over pytest,uvicorn: Tests run using the server
    
    Note over pytest,uvicorn: Session Teardown
    Note over uvicorn: Daemon thread terminates with pytest
    deactivate uvicorn
```

**Diagram: remote_server Fixture Lifecycle**

The fixture implementation at [tests/conftest.py:28-52]() performs the following steps:

1. **Port Allocation**: Calls `find_free_port()` to get an available TCP port
2. **Authentication Setup**: Sets `swerex.server.AUTH_TOKEN` to `TEST_API_KEY` 
3. **Thread Creation**: Spawns a daemon thread running `uvicorn.run()` with the FastAPI app
4. **Health Check**: Polls the server with socket connections (max 10 retries, 0.1s delay) to ensure it's ready
5. **Return**: Returns a `RemoteServer` instance with port and headers

The daemon thread design ensures the server automatically terminates when the pytest session ends, requiring no explicit cleanup code.

Sources: [tests/conftest.py:28-52]()

## Remote Runtime Fixture

The `remote_runtime` fixture is an async, function-scoped fixture that creates and properly cleans up a `RemoteRuntime` instance for each test.

```mermaid
graph LR
    subgraph "Fixture Scope: Function"
        remote_runtime_fixture["@pytest.fixture<br/>async def remote_runtime()"]
    end
    
    subgraph "Dependencies"
        remote_server_dep["remote_server: RemoteServer"]
    end
    
    subgraph "Lifecycle"
        create["RemoteRuntime(port, auth_token)"]
        yield["yield runtime"]
        cleanup["await runtime.close()"]
    end
    
    remote_server_dep --> remote_runtime_fixture
    remote_runtime_fixture --> create
    create --> yield
    yield --> cleanup
    
    note1["try-finally ensures cleanup<br/>even on test failure"]
    cleanup -.-> note1
```

**Diagram: remote_runtime Fixture Flow**

The fixture at [tests/conftest.py:55-62]() demonstrates proper async resource management:

```python
@pytest.fixture
async def remote_runtime(remote_server: RemoteServer):
    r = RemoteRuntime(port=remote_server.port, auth_token=TEST_API_KEY)
    try:
        yield r
    finally:
        await r.close()
```

Key characteristics:
- **Async**: Marked with `async def` to support async test functions
- **Dependency**: Takes `remote_server` as a parameter, establishing fixture dependency
- **Try-Finally**: Ensures `await r.close()` is called even if the test fails
- **Function Scope**: Creates a fresh runtime for each test, preventing state leakage

The `close()` method cleanup is critical because `RemoteRuntime` manages an `aiohttp.ClientSession` that must be properly closed to avoid resource leaks and warnings.

Sources: [tests/conftest.py:55-62]()

## Runtime With Default Session Fixture

The `runtime_with_default_session` fixture builds on `remote_runtime` to provide a runtime with a pre-created bash session, reducing boilerplate in tests that need an active session.

```mermaid
graph TB
    subgraph "Test Function"
        test["async def test_example(runtime_with_default_session)"]
    end
    
    subgraph "Fixture: runtime_with_default_session"
        setup["await create_session(CreateBashSessionRequest())"]
        yield_runtime["yield remote_runtime"]
        teardown["await close_session(CloseBashSessionRequest())"]
    end
    
    subgraph "Fixture: remote_runtime"
        rr_setup["RemoteRuntime(...)"]
        rr_yield["yield runtime"]
        rr_teardown["await runtime.close()"]
    end
    
    subgraph "Fixture: remote_server"
        server["RemoteServer(port, headers)"]
    end
    
    test --> yield_runtime
    
    setup --> yield_runtime
    yield_runtime --> teardown
    
    rr_setup --> setup
    rr_yield -.provides.-> yield_runtime
    teardown --> rr_teardown
    
    server -.provides.-> rr_setup
```

**Diagram: runtime_with_default_session Fixture Dependency Chain**

The fixture at [tests/conftest.py:65-72]() extends the runtime setup:

| Step | Action | Request Type |
|------|--------|--------------|
| 1. Setup | Create default bash session | `CreateBashSessionRequest()` |
| 2. Yield | Provide runtime to test | - |
| 3. Teardown | Close default session | `CloseBashSessionRequest()` |
| 4. Delegate | Call parent fixture cleanup | `remote_runtime.close()` |

The implementation uses a try-finally block to guarantee session cleanup:

```python
@pytest.fixture
async def runtime_with_default_session(remote_runtime: RemoteRuntime):
    await remote_runtime.create_session(CreateBashSessionRequest())
    try:
        yield remote_runtime
    finally:
        await remote_runtime.close_session(CloseBashSessionRequest())
```

This fixture is useful for tests that execute commands in a single session without needing to test session creation/deletion logic itself. The default session uses the session name "default" (the default value in `CreateBashSessionRequest`).

Sources: [tests/conftest.py:65-72]()

## Helper Classes for Testing

The test configuration provides two helper classes that extend the base action and command types with sensible timeout defaults for testing.

```mermaid
classDiagram
    class BashAction {
        <<from swerex.runtime.abstract>>
        +str command
        +str session_name
        +bool is_interactive_command
        +list[str] expect
        +float|None timeout
    }
    
    class Command {
        <<from swerex.runtime.abstract>>
        +str command
        +float|None timeout
    }
    
    class _Action {
        +float|None timeout = 5
    }
    
    class _Command {
        +float|None timeout = 5
    }
    
    BashAction <|-- _Action : extends
    Command <|-- _Command : extends
    
    note for _Action "Used in tests to prevent<br/>hanging on infinite loops"
    note for _Command "Applies 5-second timeout<br/>to subprocess commands"
```

**Diagram: Helper Test Classes**

### _Action Class

Defined at [tests/conftest.py:75-76](), `_Action` extends `BashAction` with a default 5-second timeout:

```python
class _Action(BashAction):
    timeout: float | None = 5
```

This prevents test hangs when commands execute in infinite loops or don't respond. Tests can override this by explicitly passing a different timeout value.

### _Command Class

Defined at [tests/conftest.py:79-80](), `_Command` extends `Command` with the same 5-second default:

```python
class _Command(Command):
    timeout: float | None = 5
```

This applies to commands executed via `runtime.execute()`, which uses `subprocess` rather than an interactive bash session.

| Class | Base Class | Default Timeout | Use Case |
|-------|------------|-----------------|----------|
| `_Action` | `BashAction` | 5 seconds | Commands in bash sessions (pexpect) |
| `_Command` | `Command` | 5 seconds | One-off subprocess commands |

Both classes are intended for test use only and are not exported as part of the public API.

Sources: [tests/conftest.py:75-81]()

## Test Authentication Pattern

The authentication pattern used throughout the test fixtures is straightforward and consistent:

```mermaid
graph LR
    subgraph "Test Configuration"
        TEST_API_KEY["TEST_API_KEY = 'testkey'"]
    end
    
    subgraph "Server Side"
        server_auth["swerex.server.AUTH_TOKEN = TEST_API_KEY"]
        middleware["API key validation middleware"]
    end
    
    subgraph "Client Side"
        runtime_auth["RemoteRuntime(auth_token=TEST_API_KEY)"]
        headers["X-API-Key: testkey"]
    end
    
    TEST_API_KEY --> server_auth
    TEST_API_KEY --> runtime_auth
    
    server_auth --> middleware
    runtime_auth --> headers
    
    headers -.validated by.-> middleware
```

**Diagram: Test Authentication Flow**

The constant `TEST_API_KEY = "testkey"` at [tests/conftest.py:19]() is used consistently:

1. **Server Configuration**: Set as `swerex.server.AUTH_TOKEN` before starting uvicorn
2. **Client Configuration**: Passed as `auth_token` parameter to `RemoteRuntime`
3. **HTTP Headers**: Included in `RemoteServer.headers` for direct HTTP testing

This pattern ensures all test requests are properly authenticated against the test server's middleware. For details on how the server validates these keys, see [Authentication and Middleware](#5.2).

Sources: [tests/conftest.py:19-35](), [tests/conftest.py:55-62]()

## Usage Examples in Tests

The fixtures are designed to be composed based on test requirements. Here are the typical usage patterns:

### Pattern 1: Using remote_runtime Directly

For tests that need to test session lifecycle:

```python
async def test_session_creation(remote_runtime):
    # remote_runtime provides a clean runtime with no sessions
    response = await remote_runtime.create_session(CreateBashSessionRequest())
    assert response.session_type == "bash"
    # Test cleanup handled by fixture
```

### Pattern 2: Using runtime_with_default_session

For tests focused on command execution:

```python
async def test_command_execution(runtime_with_default_session):
    # Session already created, ready to execute commands
    obs = await runtime_with_default_session.run_in_session(
        BashAction(command="echo hello")
    )
    assert "hello" in obs.output
    # Session cleanup handled by fixture
```

### Pattern 3: Using Helper Classes

For tests that need timeout protection:

```python
from tests.conftest import _Action

async def test_with_timeout(runtime_with_default_session):
    # _Action provides 5-second default timeout
    obs = await runtime_with_default_session.run_in_session(
        _Action(command="sleep 10")  # Will timeout and raise exception
    )
```

The fixture composition allows tests to request exactly the level of setup they need without unnecessary overhead.

Sources: [tests/conftest.py:55-81]()

## Port Management and Concurrency

The test infrastructure uses dynamic port allocation to prevent conflicts when running tests in parallel or when other services occupy common ports.

```mermaid
graph TB
    test_session["pytest test session starts"]
    
    find_port["find_free_port()"]
    bind_attempt["Attempt to bind socket"]
    port_available{"Port available?"}
    assign_port["port = N"]
    
    server_start["Start uvicorn on port N"]
    health_check["Socket connection check"]
    ready{"Server ready?"}
    retry["Retry (max 10 times)"]
    fail["pytest.fail()"]
    success["Tests proceed"]
    
    test_session --> find_port
    find_port --> bind_attempt
    bind_attempt --> port_available
    
    port_available -->|Yes| assign_port
    port_available -->|No| bind_attempt
    
    assign_port --> server_start
    server_start --> health_check
    health_check --> ready
    
    ready -->|Yes| success
    ready -->|No| retry
    retry --> health_check
    retry -.max retries.-> fail
```

**Diagram: Port Allocation and Server Startup Flow**

The health check loop at [tests/conftest.py:40-50]() implements a retry mechanism:

- **Max Retries**: 10 attempts
- **Retry Delay**: 0.1 seconds between attempts  
- **Connection Check**: Uses `socket.create_connection()` to verify server is accepting connections
- **Timeout**: Each connection attempt has a 1-second timeout
- **Failure Mode**: Calls `pytest.fail()` if server doesn't start within ~1 second total

This approach ensures:
- Tests can run in parallel on the same machine (each session gets a unique port)
- Tests are resilient to slow server startup
- Clear failure messages when the server fails to start

Sources: [tests/conftest.py:30-50]()

## Fixture Cleanup Guarantees

All fixtures implement proper cleanup to prevent resource leaks, which is critical for test reliability in continuous integration environments.

| Fixture | Resource Managed | Cleanup Mechanism | Guarantee |
|---------|------------------|-------------------|-----------|
| `remote_server` | uvicorn server thread | Daemon thread | Terminates with pytest process |
| `remote_runtime` | `aiohttp.ClientSession` | `try-finally` + `await close()` | Closes even on test failure |
| `runtime_with_default_session` | Bash session | `try-finally` + `await close_session()` | Closes even on test failure |

The use of `try-finally` blocks in async fixtures ensures cleanup code executes regardless of test outcomes:

```python
try:
    yield resource
finally:
    await resource.cleanup()  # Always executes
```

This pattern prevents:
- Unclosed HTTP client sessions (causes ResourceWarning)
- Orphaned bash processes
- Port exhaustion from leaked server instances

For tests that don't use these fixtures and create deployments directly, they must implement their own cleanup. See [Testing Strategies](#8.2) for patterns on testing deployments.

Sources: [tests/conftest.py:55-72]()

---

# Page: Testing Strategies

# Testing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/examples.py](docs/examples.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This document describes the testing strategies employed in the SWE-ReX codebase, including test organization, pytest markers for selective test execution, and patterns for testing different deployment types. For detailed information about specific test fixtures and helper functions, see [Test Fixtures and Helpers](#8.1). For information about testing deployments specifically, this document covers how to organize and execute tests across different deployment configurations.

## Test Organization Structure

SWE-ReX tests are organized with pytest markers to enable selective execution based on test characteristics. The test suite distinguishes between fast unit tests, slow integration tests, and cloud-dependent tests.

```mermaid
graph TB
    subgraph "Test Execution Layers"
        AllTests["All Tests<br/>(tests/)"]
        
        AllTests --> FastTests["Fast Tests<br/>(default)"]
        AllTests --> SlowTests["Slow Tests<br/>(marker: slow)"]
        AllTests --> CloudTests["Cloud Tests<br/>(marker: cloud)"]
    end
    
    subgraph "Test Categories"
        FastTests --> UnitTests["Unit Tests<br/>- Runtime methods<br/>- Data models<br/>- Command parsing"]
        
        SlowTests --> IntegrationTests["Integration Tests<br/>- Full deployment lifecycle<br/>- Multi-session scenarios<br/>- File operations"]
        
        CloudTests --> ModalTests["Modal Tests<br/>- ModalDeployment<br/>- Sandbox provisioning"]
        CloudTests --> FargateTests["Fargate Tests<br/>- FargateDeployment<br/>- ECS task management"]
        CloudTests --> DaytonaTests["Daytona Tests<br/>- DaytonaDeployment<br/>- Workspace creation"]
    end
    
    subgraph "Execution Commands"
        DefaultRun["pytest<br/>(runs fast tests only)"]
        AllRun["pytest --run-slow<br/>(includes slow tests)"]
        CloudRun["pytest -m cloud<br/>(cloud tests only)"]
        ExcludeCloud["pytest -m 'not cloud'<br/>(exclude cloud tests)"]
    end
    
    FastTests -.-> DefaultRun
    SlowTests -.-> AllRun
    CloudTests -.-> CloudRun
```

Sources: [pyproject.toml:94-98]()

### Pytest Markers

The test suite uses two primary pytest markers configured in `pyproject.toml`:

| Marker | Purpose | Usage |
|--------|---------|-------|
| `slow` | Marks tests that take significant time (>1s) | Integration tests, full deployment cycles |
| `cloud` | Marks tests requiring cloud infrastructure | Modal, Fargate, Daytona deployment tests |

**Sources:** [pyproject.toml:95-97]()

## Test Marker Configuration

The pytest configuration defines marker behavior and test discovery:

```mermaid
graph LR
    subgraph "pytest Configuration"
        Config["pyproject.toml<br/>[tool.pytest.ini_options]"]
        
        Config --> Markers["markers =<br/>- slow<br/>- cloud"]
        Config --> TestPath["testpaths = ['tests']"]
        Config --> AsyncConfig["asyncio_mode = 'auto'<br/>asyncio_default_fixture_loop_scope = 'function'"]
        Config --> XFail["xfail_strict = false"]
    end
    
    subgraph "Test Discovery"
        TestPath --> TestFiles["tests/**/*_test.py<br/>tests/**/test_*.py"]
    end
    
    subgraph "Async Support"
        AsyncConfig --> AsyncFixtures["@pytest.fixture<br/>async def ..."]
        AsyncConfig --> AsyncTests["async def test_..."]
    end
```

**Key configuration elements:**

- **Test discovery:** Tests are located in the `tests/` directory
- **Async mode:** Set to `auto` to automatically detect and handle async tests
- **Fixture scope:** Async fixtures default to `function` scope
- **Strict xfail:** Disabled to allow expected failures without failing the build

**Sources:** [pyproject.toml:94-104]()

## Testing Deployment Types

Different deployment types require different testing strategies based on their infrastructure requirements and execution characteristics.

```mermaid
graph TB
    subgraph "Deployment Testing Strategy"
        LocalTest["LocalDeployment Tests<br/>✓ Fast<br/>✓ No markers needed<br/>✓ Always run"]
        
        DockerTest["DockerDeployment Tests<br/>⚠ Requires Docker/Podman<br/>⚠ Marked as 'slow'<br/>• Container lifecycle<br/>• Image building"]
        
        ModalTest["ModalDeployment Tests<br/>☁ Requires Modal account<br/>☁ Marked as 'cloud'<br/>• Sandbox provisioning<br/>• Remote execution<br/>• Image building"]
        
        FargateTest["FargateDeployment Tests<br/>☁ Requires AWS credentials<br/>☁ Marked as 'cloud'<br/>• ECS task lifecycle<br/>• VPC networking<br/>• IAM permissions"]
        
        DaytonaTest["DaytonaDeployment Tests<br/>☁ Requires Daytona setup<br/>☁ Marked as 'cloud'<br/>• Workspace creation<br/>• Remote sessions"]
        
        RemoteTest["RemoteDeployment Tests<br/>⚠ Requires pre-deployed server<br/>⚠ Marked as 'slow'<br/>• Connection handling<br/>• Authentication"]
    end
    
    subgraph "Test Execution Patterns"
        LocalTest --> CI_Fast["CI Pipeline: Fast Jobs"]
        DockerTest --> CI_Slow["CI Pipeline: Slow Jobs"]
        ModalTest --> CI_Cloud["CI Pipeline: Cloud Jobs<br/>(requires credentials)"]
        FargateTest --> CI_Cloud
        DaytonaTest --> CI_Cloud
        RemoteTest --> CI_Slow
    end
```

**Sources:** [pyproject.toml:95-97]()

### Local and Docker Testing

Local and Docker deployments can be tested without external dependencies:

```mermaid
sequenceDiagram
    participant Test as "Test Function"
    participant Deploy as "LocalDeployment<br/>or DockerDeployment"
    participant Runtime as "LocalRuntime"
    participant Session as "BashSession"
    
    Note over Test,Session: Setup Phase
    Test->>Deploy: deployment.start()
    Deploy->>Runtime: Initialize LocalRuntime
    Deploy->>Runtime: wait_until_alive()
    Runtime-->>Deploy: Ready
    
    Note over Test,Session: Test Execution
    Test->>Runtime: create_session()
    Runtime->>Session: Initialize BashSession
    Test->>Runtime: run_in_session(command)
    Runtime->>Session: Execute command
    Session-->>Runtime: Observation
    Runtime-->>Test: Result
    
    Note over Test,Session: Assertions
    Test->>Test: assert output == expected
    Test->>Test: assert exit_code == 0
    
    Note over Test,Session: Cleanup
    Test->>Runtime: close_session()
    Test->>Deploy: deployment.stop()
```

**Testing pattern:**
1. Start deployment synchronously or asynchronously
2. Verify runtime becomes alive
3. Create sessions and execute commands
4. Assert expected behavior
5. Clean up sessions and deployment

**Sources:** [tests/conftest.py:55-72]()

### Cloud Deployment Testing

Cloud deployment tests require credentials and are marked with the `cloud` marker:

```mermaid
graph TB
    subgraph "Cloud Test Prerequisites"
        Creds["Environment Setup"]
        Creds --> ModalCreds["Modal:<br/>- MODAL_TOKEN_ID<br/>- MODAL_TOKEN_SECRET"]
        Creds --> AWSCreds["Fargate:<br/>- AWS_ACCESS_KEY_ID<br/>- AWS_SECRET_ACCESS_KEY<br/>- AWS_REGION"]
        Creds --> DaytonaCreds["Daytona:<br/>- DAYTONA_API_KEY<br/>- DAYTONA_SERVER_URL"]
    end
    
    subgraph "Test Execution"
        CloudMark["@pytest.mark.cloud"]
        CloudMark --> TestFunc["async def test_modal_deployment()"]
        TestFunc --> CheckCreds["Skip if credentials missing"]
        CheckCreds --> Deploy["Deploy to cloud"]
        Deploy --> Validate["Validate remote execution"]
        Validate --> Cleanup["Cleanup cloud resources"]
    end
    
    subgraph "CI/CD Strategy"
        Cleanup --> LocalCI["Local CI:<br/>pytest -m 'not cloud'"]
        Cleanup --> CloudCI["Cloud CI:<br/>pytest -m cloud<br/>(with credentials)"]
    end
```

**Cloud testing strategy:**
- Tests are skipped if required credentials are not available
- Cloud resources are provisioned and cleaned up in each test
- Tests verify remote execution and communication
- Separate CI jobs handle cloud tests with credentials

**Sources:** [pyproject.toml:95-97]()

## Test Fixture Strategy

Test fixtures follow a hierarchical pattern to support different testing scenarios:

```mermaid
graph TB
    subgraph "Fixture Hierarchy"
        Session["@pytest.fixture(scope='session')<br/>remote_server"]
        
        Function1["@pytest.fixture<br/>remote_runtime"]
        Function2["@pytest.fixture<br/>runtime_with_default_session"]
        
        Session --> Function1
        Function1 --> Function2
    end
    
    subgraph "Fixture Responsibilities"
        Session --> ServerSetup["Server Setup:<br/>- Start FastAPI server<br/>- Find free port<br/>- Wait for server ready<br/>- Return RemoteServer"]
        
        Function1 --> RuntimeSetup["Runtime Setup:<br/>- Create RemoteRuntime<br/>- Configure auth token<br/>- Yield runtime<br/>- Close on cleanup"]
        
        Function2 --> SessionSetup["Session Setup:<br/>- Create default session<br/>- Yield runtime<br/>- Close session<br/>- Close runtime"]
    end
    
    subgraph "Test Usage Patterns"
        ServerSetup --> Pattern1["Test with server only:<br/>def test_x(remote_server)"]
        RuntimeSetup --> Pattern2["Test with runtime:<br/>async def test_x(remote_runtime)"]
        SessionSetup --> Pattern3["Test with session:<br/>async def test_x(runtime_with_default_session)"]
    end
```

**Fixture scoping strategy:**

| Fixture | Scope | Purpose | Cleanup |
|---------|-------|---------|---------|
| `remote_server` | session | Shared server across tests | Daemon thread (auto-cleanup) |
| `remote_runtime` | function | Fresh runtime per test | Explicit `await r.close()` |
| `runtime_with_default_session` | function | Runtime with session | Session + runtime cleanup |

**Sources:** [tests/conftest.py:28-72]()

## Async Testing Pattern

SWE-ReX uses async/await extensively, requiring proper async test patterns:

```mermaid
graph TB
    subgraph "Async Test Configuration"
        Config["pyproject.toml"]
        Config --> AsyncMode["asyncio_mode = 'auto'"]
        Config --> LoopScope["asyncio_default_fixture_loop_scope = 'function'"]
    end
    
    subgraph "Async Test Pattern"
        TestFunc["async def test_example(runtime_with_default_session)"]
        TestFunc --> Await1["await runtime.run_in_session(...)"]
        Await1 --> Await2["await runtime.execute(...)"]
        Await2 --> Assert["assert result.exit_code == 0"]
    end
    
    subgraph "Async Fixture Pattern"
        Fixture["@pytest.fixture<br/>async def remote_runtime(...)"]
        Fixture --> Create["r = RemoteRuntime(...)"]
        Create --> Yield["yield r"]
        Yield --> Cleanup["await r.close()"]
    end
    
    subgraph "Key Points"
        AsyncMode --> Auto["Pytest automatically<br/>detects async tests"]
        LoopScope --> NewLoop["Each test gets<br/>new event loop"]
    end
```

**Async testing requirements:**
- Test functions must be declared with `async def`
- All runtime operations must be awaited
- Fixtures that use async must also be declared with `async def`
- Cleanup code in fixtures must use `await` for async operations

**Sources:** [pyproject.toml:103-104](), [tests/conftest.py:55-72]()

## Test Data and Timeout Configuration

Tests use helper classes to configure standard timeouts and behaviors:

```mermaid
graph LR
    subgraph "Test Helper Classes"
        Action["_Action(BashAction)<br/>timeout: float | None = 5"]
        Command["_Command(Command)<br/>timeout: float | None = 5"]
    end
    
    subgraph "Usage in Tests"
        Action --> TestAction["test_runtime():<br/>action = _Action(command='ls')<br/># Automatically has 5s timeout"]
        Command --> TestCommand["test_execute():<br/>cmd = _Command(command='cat file')<br/># Automatically has 5s timeout"]
    end
    
    subgraph "Benefits"
        TestAction --> PreventHang["Prevents test hangs"]
        TestCommand --> PreventHang
        PreventHang --> FastFail["Tests fail fast<br/>instead of hanging"]
    end
```

**Test timeout strategy:**
- Default 5-second timeout for all test commands
- Prevents tests from hanging indefinitely
- Can be overridden per-test if needed
- Ensures fast feedback in CI/CD

**Sources:** [tests/conftest.py:75-81]()

## Test Execution Commands

Common pytest invocations for different testing scenarios:

| Command | Description | Use Case |
|---------|-------------|----------|
| `pytest` | Run all fast tests | Default local development |
| `pytest -m "not slow"` | Explicitly exclude slow tests | Fast iteration |
| `pytest -m "not cloud"` | Exclude cloud tests | Local CI without credentials |
| `pytest -m slow` | Run only slow tests | Test integration scenarios |
| `pytest -m cloud` | Run only cloud tests | Cloud CI with credentials |
| `pytest -v` | Verbose output | Debugging test failures |
| `pytest --cov` | With coverage report | Coverage analysis |
| `pytest -k test_name` | Run specific test | Focused testing |

**Sources:** [pyproject.toml:94-104]()

## CI/CD Testing Strategy

The marker system enables a multi-tier CI/CD strategy:

```mermaid
graph TB
    subgraph "Pull Request Checks"
        PR["Pull Request"]
        PR --> FastJob["Fast Job<br/>pytest -m 'not slow and not cloud'"]
        PR --> SlowJob["Slow Job<br/>pytest -m 'slow and not cloud'"]
    end
    
    subgraph "Nightly/Scheduled Builds"
        Nightly["Nightly Build"]
        Nightly --> CloudJob["Cloud Job<br/>pytest -m cloud<br/>(with credentials)"]
    end
    
    subgraph "Job Characteristics"
        FastJob --> Fast1["✓ Runs in < 1 minute<br/>✓ No external dependencies<br/>✓ Unit and basic integration"]
        
        SlowJob --> Slow1["⚠ Runs in 1-5 minutes<br/>⚠ Requires Docker/Podman<br/>⚠ Full deployment lifecycle"]
        
        CloudJob --> Cloud1["☁ Runs in 5-15 minutes<br/>☁ Requires cloud credentials<br/>☁ Cloud provider tests"]
    end
```

**CI/CD tier rationale:**
- **Fast tests:** Run on every commit for immediate feedback
- **Slow tests:** Run on PR for comprehensive validation without cloud costs
- **Cloud tests:** Run nightly or on-demand to avoid credential exposure and minimize costs

**Sources:** [pyproject.toml:95-97]()

## Test Organization Best Practices

When writing new tests for SWE-ReX:

1. **Marker Selection:**
   - No marker: Fast tests (<1s, no external dependencies)
   - `@pytest.mark.slow`: Tests requiring Docker or full deployment lifecycle
   - `@pytest.mark.cloud`: Tests requiring Modal, Fargate, or Daytona

2. **Fixture Selection:**
   - Use `remote_server` for testing server endpoints directly
   - Use `remote_runtime` for testing runtime operations
   - Use `runtime_with_default_session` for testing session commands

3. **Async Patterns:**
   - Declare tests with `async def` if using async fixtures
   - Always `await` runtime operations
   - Use `finally` blocks in fixtures for cleanup

4. **Timeout Configuration:**
   - Use `_Action` and `_Command` helper classes for standard timeouts
   - Override timeout only when necessary for long-running operations

5. **Resource Cleanup:**
   - Always close sessions explicitly
   - Always stop deployments in `finally` blocks
   - Cloud tests must clean up provisioned resources

**Sources:** [tests/conftest.py:1-81](), [pyproject.toml:94-104]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the development tooling and code quality infrastructure used in the SWE-ReX project. It covers the pre-commit hooks, linting and formatting tools, and their configurations. For information about testing infrastructure and test fixtures, see [Testing Infrastructure](#8).

## Overview

SWE-ReX uses a suite of automated development tools to maintain code quality, consistency, and correctness across the codebase. These tools are integrated into the development workflow through pre-commit hooks and configured via `pyproject.toml`. The toolchain includes:

- **Spell checking** via `typos`
- **Linting and formatting** via `ruff`
- **JavaScript/CSS formatting** via `prettier`
- **Test configuration** via `pytest`

All tools are automatically executed on every commit through the pre-commit framework, with additional CI integration via pre-commit.ci.

Sources: [.pre-commit-config.yaml:1-28](), [pyproject.toml:94-253]()

## Development Workflow

```mermaid
graph TB
    Dev["Developer<br/>Makes Changes"]
    Stage["git add"]
    PreCommit["Pre-commit Hooks"]
    
    Typos["typos<br/>Spell Check"]
    Ruff["ruff<br/>Linter"]
    RuffFmt["ruff-format<br/>Formatter"]
    Prettier["prettier<br/>JS/CSS"]
    
    Fix["Auto-fix Applied"]
    Commit["git commit"]
    CI["pre-commit.ci<br/>Auto-updates"]
    
    Dev --> Stage
    Stage --> PreCommit
    PreCommit --> Typos
    PreCommit --> Ruff
    PreCommit --> RuffFmt
    PreCommit --> Prettier
    
    Typos --> Fix
    Ruff --> Fix
    RuffFmt --> Fix
    Prettier --> Fix
    
    Fix --> Commit
    Commit --> CI
    
    CI -.weekly.-> PreCommit
```

**Development Tool Execution Flow**

The pre-commit framework executes four hooks on every commit. The `typos` hook checks for spelling errors in Python, Markdown, reStructuredText, YAML, and TOML files. The `ruff` hook performs linting with automatic fixes, followed by `ruff-format` for code formatting. Finally, `prettier` formats JavaScript and CSS files. All hooks can apply automatic fixes, which the developer must then stage before committing.

Sources: [.pre-commit-config.yaml:1-28]()

## Pre-commit Configuration

### Hook Definitions

The pre-commit configuration file defines four hooks executed in sequence:

| Hook | Repository | Version | Purpose | File Patterns |
|------|-----------|---------|---------|---------------|
| `typos` | crate-ci/typos | v1 | Spell checking | `.py`, `.md`, `.rst`, `.yaml`, `.toml` |
| `ruff` | astral-sh/ruff-pre-commit | v0.13.2 | Python linting | `.py` (default) |
| `ruff-format` | astral-sh/ruff-pre-commit | v0.13.2 | Python formatting | `.py` (default) |
| `prettier` | pre-commit/mirrors-prettier | v4.0.0-alpha.8 | JS/CSS formatting | `.js`, `.css` |

Sources: [.pre-commit-config.yaml:5-26]()

### Typos Hook

The `typos` hook performs spell checking across multiple file types. It is configured with:

```yaml
- id: typos
  files: \.(py|md|rst|yaml|toml)
  exclude: pyproject.toml
```

The hook checks Python source files, documentation (Markdown and reStructuredText), and configuration files (YAML and TOML). It explicitly excludes `pyproject.toml` to avoid false positives in dependency names and technical identifiers.

Custom dictionary extensions are defined in `pyproject.toml`:
- **Identifier extensions**: `ACI` is allowed (not corrected)
- **Word extensions**: `aci` is allowed (not corrected)

Sources: [.pre-commit-config.yaml:5-10](), [pyproject.toml:246-252]()

### Ruff Hooks

Two ruff hooks execute sequentially:

1. **ruff** (linter): Executes with `--fix` flag to automatically fix violations
2. **ruff-format** (formatter): Applies code formatting

```yaml
- id: ruff
  args: ["--fix"]
- id: ruff-format
```

Both hooks use configuration from `[tool.ruff]` in `pyproject.toml`. The linter runs first to fix code issues, followed by the formatter to ensure consistent style.

Sources: [.pre-commit-config.yaml:12-19]()

### Prettier Hook

The `prettier` hook formats JavaScript and CSS files:

```yaml
- id: prettier
  types_or: ["javascript", "css"]
```

This hook ensures consistent formatting for frontend assets if present in the codebase.

Sources: [.pre-commit-config.yaml:21-25]()

### Global Exclusions

The pre-commit configuration globally excludes test data:

```yaml
exclude: ^tests/test_data/
```

This prevents hooks from modifying or checking test fixtures, which may intentionally contain malformed or unusual code.

Sources: [.pre-commit-config.yaml:27]()

### CI Integration

The configuration includes CI integration settings:

```yaml
ci:
  autoupdate_commit_msg: "chore: update pre-commit hooks"
```

The pre-commit.ci service automatically updates hook versions weekly and creates pull requests with the configured commit message.

Sources: [.pre-commit-config.yaml:1-2]()

## Ruff Configuration

```mermaid
graph TB
    subgraph "Ruff Components"
        RuffLint["[tool.ruff.lint]<br/>Rule Selection"]
        RuffFmt["[tool.ruff.format]<br/>Style Configuration"]
        RuffCore["[tool.ruff]<br/>Core Settings"]
    end
    
    subgraph "Core Settings"
        LineLen["line-length: 120"]
        Target["target-version: py310"]
        Exclude["exclude: list<br/>38 directories"]
    end
    
    subgraph "Lint Rules"
        Selected["select: list<br/>~50 rules"]
        Ignored["ignore: list<br/>8 rules"]
        Fixable["fixable: ALL"]
    end
    
    subgraph "Format Style"
        Quotes["quote-style: double"]
        Indent["indent-style: space"]
        Comma["skip-magic-trailing-comma: false"]
    end
    
    RuffCore --> LineLen
    RuffCore --> Target
    RuffCore --> Exclude
    
    RuffLint --> Selected
    RuffLint --> Ignored
    RuffLint --> Fixable
    
    RuffFmt --> Quotes
    RuffFmt --> Indent
    RuffFmt --> Comma
```

**Ruff Configuration Structure**

Ruff configuration is organized into three sections in `pyproject.toml`: core settings apply to both linting and formatting, lint-specific rules control code quality checks, and format-specific settings define code style.

Sources: [pyproject.toml:106-244]()

### Core Configuration

The core ruff settings define global parameters:

| Setting | Value | Purpose |
|---------|-------|---------|
| `line-length` | 120 | Maximum line length for both linting and formatting |
| `indent-width` | 4 | Spaces per indentation level |
| `target-version` | `py310` | Python 3.10 as minimum supported version |
| `exclude` | 38 directories | Directories to skip (build artifacts, venvs, etc.) |

Notable exclusions include standard directories (`.git`, `.venv`, `build`, `dist`) and project-specific paths (`tests/test_data`, `config/commands`).

Sources: [pyproject.toml:106-144]()

### Lint Rule Selection

Ruff enables approximately 50 linting rules across multiple categories:

```mermaid
graph LR
    subgraph "Error Detection"
        E["E: pycodestyle errors"]
        PLE["PLE: pylint errors"]
        F["F: pyflakes"]
    end
    
    subgraph "Code Quality"
        I["I: isort"]
        UP["UP: pyupgrade"]
        C["C: comprehensions"]
        B["B: bugbear"]
    end
    
    subgraph "Style & Best Practices"
        EM["EM: error messages"]
        RET["RET: return"]
        PT["PT: pytest"]
        PTH["PTH: use pathlib"]
        RUF["RUF: ruff-specific"]
    end
    
    E -.example.-> E713["E713: not in"]
    E -.example.-> E714["E714: is not"]
    E -.example.-> E711["E711: compare with None"]
    
    F -.example.-> F821["F821: undefined name"]
    F -.example.-> F401["F401: unused import"]
    F -.example.-> F841["F841: unused variable"]
    
    UP -.example.-> UP_ALL["Modern Python syntax"]
```

**Ruff Lint Rule Categories**

The selected rules span error detection (pycodestyle, pylint, pyflakes), code quality improvements (isort, pyupgrade, comprehensions, bugbear), and style enforcement (error messages, return statements, pytest patterns, pathlib usage). Each category includes specific rules that either catch bugs or enforce best practices.

Sources: [pyproject.toml:146-210]()

#### Key Rule Categories

**Error Detection (E, PLE, F):**
- `E713`, `E714`, `E711`: Comparison style enforcement
- `F821`, `F822`: Undefined name detection
- `F401`: Unused import removal
- `F841`: Unused variable detection
- `F901`: `raise NotImplemented` → `raise NotImplementedError`

**Code Quality (I, UP, C, B):**
- `I001`, `I002`: Import sorting and required imports
- `UP`: Python version upgrades (all pyupgrade rules)
- `C401-C405`: Unnecessary comprehensions
- `B006`: Mutable default arguments
- `B007`: Unused loop variables

**Style & Best Practices (EM, RET, PT, PTH, RUF):**
- `EM`: Error message formatting
- `RET`: Return statement patterns (partially ignored)
- `PT`: pytest best practices
- `PTH100-PTH205`: Prefer `pathlib` over `os.path`
- `RUF019`: Unnecessary key checks in dicts

Sources: [pyproject.toml:151-210]()

#### Ignored Rules

Eight rules are explicitly ignored:

| Rule | Category | Reason |
|------|----------|--------|
| `RET505`, `RET506`, `RET507` | return | Cannot auto-fix |
| `E501` | pycodestyle | Line length handled separately |
| `E402` | pycodestyle | Import ordering flexible |
| `E722` | pycodestyle | Bare except allowed |
| `E741` | pycodestyle | Ambiguous symbols allowed |
| `PT011`, `PT018` | pytest | Pytest-specific patterns |

Sources: [pyproject.toml:211-224]()

### Format Configuration

Ruff's formatter follows Black-compatible style:

```python
# From tool.ruff.format configuration
quote-style = "double"           # Use " not '
indent-style = "space"           # Spaces not tabs
skip-magic-trailing-comma = false  # Respect trailing commas
line-ending = "auto"             # Detect from file
```

The formatter preserves "magic trailing commas" - when a trailing comma is present, ruff will expand the structure across multiple lines. This allows developers to control formatting by adding/removing trailing commas.

Sources: [pyproject.toml:233-244]()

### Fixable Rules

All enabled rules are fixable:

```toml
fixable = ["ALL"]
unfixable = []
```

This allows `ruff --fix` to automatically correct all violations. The pre-commit hook uses this flag to apply fixes during commit.

Sources: [pyproject.toml:227-228]()

### Dummy Variable Pattern

Ruff allows unused variables with specific naming patterns:

```toml
dummy-variable-rgx = "^(_+|(_+[a-zA-Z0-9_]*[a-zA-Z0-9]+?))$"
```

This regex permits:
- Any number of underscores: `_`, `__`, `___`
- Underscore prefix with meaningful name: `_unused`, `__context`

Sources: [pyproject.toml:231]()

## Pytest Configuration

```mermaid
graph TB
    subgraph "pytest.ini_options"
        Markers["markers<br/>slow, cloud"]
        TestPaths["testpaths<br/>tests/"]
        AsyncIO["asyncio_mode: auto<br/>asyncio scope: function"]
        XFail["xfail_strict: false"]
    end
    
    subgraph "Test Organization"
        SlowTest["@pytest.mark.slow<br/>Expensive tests"]
        CloudTest["@pytest.mark.cloud<br/>Modal/Fargate tests"]
    end
    
    subgraph "Execution"
        RunAll["pytest"]
        SkipSlow["pytest -m 'not slow'"]
        OnlyCloud["pytest -m 'cloud'"]
    end
    
    Markers --> SlowTest
    Markers --> CloudTest
    
    SlowTest --> RunAll
    SlowTest --> SkipSlow
    
    CloudTest --> RunAll
    CloudTest --> OnlyCloud
```

**Pytest Configuration and Markers**

The pytest configuration defines two custom markers (`slow` and `cloud`) that allow selective test execution. Tests marked as `slow` can be skipped during rapid development, while `cloud` tests can be run separately for cloud infrastructure validation.

Sources: [pyproject.toml:94-104]()

### Test Markers

Two custom markers are defined:

```toml
markers = [
    "slow: marks tests as slow (deselect with '-m \"not slow\"')",
    "cloud: mark tests for modal/fargate/etc.",
]
```

Usage examples:
- Run all tests: `pytest`
- Skip slow tests: `pytest -m "not slow"`
- Run only cloud tests: `pytest -m "cloud"`
- Skip both slow and cloud: `pytest -m "not slow and not cloud"`

Sources: [pyproject.toml:95-97]()

### Test Discovery

```toml
testpaths = ["tests"]
```

Pytest searches for tests only in the `tests/` directory, avoiding accidental test discovery in source code or documentation.

Sources: [pyproject.toml:99-101]()

### Async Configuration

Asyncio tests are configured with:

```toml
asyncio_mode = "auto"
asyncio_default_fixture_loop_scope = "function"
```

- `auto` mode automatically detects and runs async test functions
- `function` scope creates a new event loop for each test function, ensuring isolation

These settings support the async HTTP testing in [Remote Runtime](#3.2) tests.

Sources: [pyproject.toml:103-104]()

### XFail Behavior

```toml
xfail_strict = false
```

When `xfail_strict` is false, tests marked with `@pytest.mark.xfail` that unexpectedly pass do not fail the test suite. This allows tracking known issues without blocking CI.

Sources: [pyproject.toml:102]()

## Tool Integration Map

```mermaid
graph TB
    subgraph "Entry Points"
        DevInstall["pip install -e '.[dev]'"]
        PreCommitInstall["pre-commit install"]
        ManualRun["ruff check .<br/>ruff format ."]
    end
    
    subgraph "Configuration Files"
        PyProject["pyproject.toml"]
        PreCommit[".pre-commit-config.yaml"]
    end
    
    subgraph "Tool Execution"
        Typos["typos"]
        Ruff["ruff"]
        Prettier["prettier"]
        Pytest["pytest"]
    end
    
    subgraph "Configuration Sections"
        ToolRuff["[tool.ruff]<br/>[tool.ruff.lint]<br/>[tool.ruff.format]"]
        ToolTypos["[tool.typos]"]
        ToolPytest["[tool.pytest.ini_options]"]
        Repos["repos: list"]
    end
    
    DevInstall -.installs.-> Typos
    DevInstall -.installs.-> Ruff
    DevInstall -.installs.-> Prettier
    DevInstall -.installs.-> Pytest
    
    PreCommitInstall --> PreCommit
    PreCommit --> Repos
    Repos -.configures.-> Typos
    Repos -.configures.-> Ruff
    Repos -.configures.-> Prettier
    
    PyProject --> ToolRuff
    PyProject --> ToolTypos
    PyProject --> ToolPytest
    
    ToolRuff -.configures.-> Ruff
    ToolTypos -.configures.-> Typos
    ToolPytest -.configures.-> Pytest
    
    ManualRun --> Ruff
```

**Development Tool Integration**

Development tools are installed via the `[project.optional-dependencies]` dev group and configured through two files: `.pre-commit-config.yaml` defines hook execution, while `pyproject.toml` contains tool-specific settings. Developers can run tools manually or through pre-commit hooks.

Sources: [pyproject.toml:44-59](), [.pre-commit-config.yaml:1-28]()

## Dev Dependency Management

The `[project.optional-dependencies]` section defines development dependencies:

```toml
[project.optional-dependencies]
dev = [
    "mike",                      # Documentation versioning
    "mkdocs-material",           # Documentation theme
    "mkdocs-glightbox",          # Image lightbox
    "mkdocs-include-markdown-plugin",
    "mkdocstrings[python]>=0.18",  # API documentation
    "pytest",                    # Testing framework
    "pytest-cov",                # Coverage reporting
    "pre-commit",                # Pre-commit hooks
    "pytest-asyncio",            # Async test support
    "griffe-pydantic",           # Pydantic model docs
    "swe-rex[modal]",            # Include Modal support
    "swe-rex[fargate]",          # Include Fargate support
    "swe-rex[daytona]",          # Include Daytona support
]
```

The dev dependencies include:
1. **Documentation tools**: MkDocs with Material theme and plugins
2. **Testing tools**: pytest with coverage and async support
3. **Code quality**: pre-commit framework
4. **All optional features**: Modal, Fargate, and Daytona integrations

Installing with `pip install -e ".[dev]"` provides the complete development environment including all cloud platform integrations.

Sources: [pyproject.toml:44-59]()

## Summary

The development tool infrastructure in SWE-ReX provides automated code quality enforcement through three primary mechanisms:

1. **Pre-commit hooks** execute typos, ruff, and prettier on every commit with automatic fixing
2. **Ruff configuration** enables ~50 lint rules covering error detection, code quality, and style enforcement with 120-character line length
3. **Pytest configuration** organizes tests with `slow` and `cloud` markers for selective execution

All tools are configured centrally in `pyproject.toml` and `.pre-commit-config.yaml`, with CI integration through pre-commit.ci for automatic version updates. Developers install the complete toolchain via `pip install -e ".[dev]"`.

Sources: [.pre-commit-config.yaml:1-28](), [pyproject.toml:44-253]()

---

# Page: Pre-commit Hooks

# Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This document describes the pre-commit hook configuration used in SWE-ReX for maintaining code quality and consistency. Pre-commit hooks automatically check and format code before commits are made, ensuring that all code meets quality standards before it enters the repository.

For information about code quality configuration and linting rules, see [Code Quality Configuration](#9.2).

## Purpose and Scope

Pre-commit hooks in SWE-ReX serve three primary functions:

1. **Spell checking** - Catches typos in code, documentation, and configuration files
2. **Python linting and formatting** - Enforces Python code style and fixes common issues
3. **Frontend formatting** - Formats JavaScript and CSS files consistently

The configuration is defined in [.pre-commit-config.yaml:1-28]() and integrates with pre-commit.ci for automated updates.

Sources: [.pre-commit-config.yaml:1-28]()

## Hook Configuration Overview

```mermaid
graph TB
    subgraph "Pre-commit Hook Execution"
        Commit["git commit"]
        PreCommit["pre-commit framework"]
        
        Commit --> PreCommit
        
        PreCommit --> Typos["typos hook"]
        PreCommit --> Ruff["ruff hooks"]
        PreCommit --> Prettier["prettier hook"]
        
        Typos --> TyposCheck["Check .py .md .rst .yaml .toml<br/>Exclude: pyproject.toml"]
        
        Ruff --> RuffLint["ruff<br/>--fix flag<br/>Auto-fix issues"]
        Ruff --> RuffFormat["ruff-format<br/>Format code"]
        
        Prettier --> PrettierFormat["Format .js .css files"]
        
        TyposCheck --> Pass{"All Pass?"}
        RuffLint --> Pass
        RuffFormat --> Pass
        PrettierFormat --> Pass
        
        Pass -->|"Yes"| CommitSuccess["Commit succeeds"]
        Pass -->|"No"| CommitFail["Commit blocked<br/>Fix issues and retry"]
    end
    
    subgraph "Exclusions"
        GlobalExclude["Global: ^tests/test_data/"]
    end
    
    PreCommit -.excludes.-> GlobalExclude
```

**Pre-commit Execution Flow**

The diagram above shows how pre-commit hooks are executed sequentially when a commit is made. If any hook fails, the commit is blocked until issues are resolved.

Sources: [.pre-commit-config.yaml:1-28]()

## Configured Hooks

### Repository and Hook Matrix

| Repository | Hook ID | Version | Purpose | Auto-fix |
|-----------|---------|---------|---------|----------|
| `crate-ci/typos` | `typos` | `v1` | Spell checking | No |
| `astral-sh/ruff-pre-commit` | `ruff` | `v0.13.2` | Python linting | Yes (`--fix`) |
| `astral-sh/ruff-pre-commit` | `ruff-format` | `v0.13.2` | Python formatting | Yes |
| `pre-commit/mirrors-prettier` | `prettier` | `v4.0.0-alpha.8` | JS/CSS formatting | Yes |

Sources: [.pre-commit-config.yaml:5-25]()

## Hook Details

### Typos Hook

```mermaid
graph LR
    subgraph "typos Hook Configuration"
        Repo["repo: crate-ci/typos<br/>rev: v1"]
        Hook["id: typos"]
        Files["files: \.(py|md|rst|yaml|toml)"]
        Exclude["exclude: pyproject.toml"]
        
        Repo --> Hook
        Hook --> Files
        Hook --> Exclude
    end
    
    subgraph "Checked File Types"
        PY[".py - Python"]
        MD[".md - Markdown"]
        RST[".rst - reStructuredText"]
        YAML[".yaml - YAML config"]
        TOML[".toml - TOML config"]
    end
    
    Files --> PY & MD & RST & YAML & TOML
    
    subgraph "Exclusions"
        PyProject["pyproject.toml<br/>(contains package names)"]
    end
    
    Exclude --> PyProject
```

**Typos Hook File Pattern Configuration**

The `typos` hook checks for spelling errors across multiple file types. The configuration is defined at [.pre-commit-config.yaml:5-10]().

**Key Configuration:**
- **files**: `\.(py|md|rst|yaml|toml)` - Matches Python files, documentation, and configuration files
- **exclude**: `pyproject.toml` - Excluded because it contains package names that may be flagged as typos (e.g., "swerex", "pexpect")

Sources: [.pre-commit-config.yaml:5-10]()

### Ruff Hooks

```mermaid
graph TB
    subgraph "Ruff Pre-commit Integration"
        RuffRepo["repo: astral-sh/ruff-pre-commit<br/>rev: v0.13.2"]
        
        RuffRepo --> RuffLint["Hook: ruff"]
        RuffRepo --> RuffFormat["Hook: ruff-format"]
        
        RuffLint --> LintArgs["args: ['--fix']"]
        RuffLint --> LintAction["Actions:<br/>- Check linting rules<br/>- Auto-fix violations<br/>- Sort imports<br/>- Remove unused imports"]
        
        RuffFormat --> FormatAction["Actions:<br/>- Format code style<br/>- Normalize quotes<br/>- Fix indentation<br/>- Line length enforcement"]
    end
    
    subgraph "Ruff Configuration Source"
        PyProject["pyproject.toml<br/>[tool.ruff]"]
    end
    
    LintAction -.reads rules from.-> PyProject
    FormatAction -.reads settings from.-> PyProject
```

**Ruff Hook Configuration**

SWE-ReX uses two separate ruff hooks defined at [.pre-commit-config.yaml:12-19]():

1. **`ruff` hook (linter)**: Runs the linter with `--fix` flag to automatically fix violations
2. **`ruff-format` hook (formatter)**: Formats Python code according to style guidelines

Both hooks read their configuration from `pyproject.toml` (documented in [Code Quality Configuration](#9.2)).

Sources: [.pre-commit-config.yaml:12-19]()

### Prettier Hook

```mermaid
graph LR
    subgraph "Prettier Hook Configuration"
        PrettierRepo["repo: pre-commit/mirrors-prettier<br/>rev: v4.0.0-alpha.8"]
        Hook["id: prettier"]
        Types["types_or: ['javascript', 'css']"]
        
        PrettierRepo --> Hook
        Hook --> Types
    end
    
    subgraph "Formatted File Types"
        JS[".js - JavaScript"]
        CSS[".css - Stylesheets"]
    end
    
    Types --> JS & CSS
```

**Prettier Hook File Type Configuration**

The `prettier` hook formats frontend assets defined at [.pre-commit-config.yaml:21-25]().

**Key Configuration:**
- **types_or**: `["javascript", "css"]` - Formats JavaScript and CSS files only
- No custom arguments or configuration files specified

Sources: [.pre-commit-config.yaml:21-25]()

## File Patterns and Exclusions

### Global Exclusion Pattern

```mermaid
graph TB
    subgraph "File Exclusion Strategy"
        GlobalExclude["exclude: ^tests/test_data/"]
        
        GlobalExclude --> Reason["Reason: Test data files<br/>- May contain intentional errors<br/>- May have special formatting<br/>- Should not be modified"]
    end
    
    subgraph "Excluded Directory"
        TestData["tests/test_data/<br/>- Fixtures<br/>- Sample files<br/>- Test cases"]
    end
    
    Reason --> TestData
```

**Global Exclusion Configuration**

The configuration at [.pre-commit-config.yaml:27]() excludes the `tests/test_data/` directory from all hooks. This prevents pre-commit from modifying test fixtures, which may intentionally contain formatting issues or errors for testing purposes.

Sources: [.pre-commit-config.yaml:27]()

### Complete File Pattern Matrix

| Hook | File Pattern | Exclusions | Rationale |
|------|-------------|------------|-----------|
| `typos` | `\.(py\|md\|rst\|yaml\|toml)` | `pyproject.toml` | Check all code and docs except package manifest |
| `ruff` | All `.py` files (default) | `tests/test_data/` (global) | Lint and format all Python code |
| `ruff-format` | All `.py` files (default) | `tests/test_data/` (global) | Format all Python code |
| `prettier` | `javascript, css` types | `tests/test_data/` (global) | Format frontend assets |

Sources: [.pre-commit-config.yaml:1-28]()

## CI Integration

```mermaid
graph LR
    subgraph "Pre-commit CI Integration"
        Config["ci:<br/>autoupdate_commit_msg"]
        Message["'chore: update pre-commit hooks'"]
        
        Config --> Message
    end
    
    subgraph "Automated Updates"
        PreCommitCI["pre-commit.ci service"]
        AutoUpdate["Checks for new versions<br/>of hook repositories"]
        CreatePR["Creates PR with updates<br/>and custom commit message"]
        
        PreCommitCI --> AutoUpdate
        AutoUpdate --> CreatePR
    end
    
    Message -.used by.-> CreatePR
```

**Pre-commit CI Configuration**

The configuration at [.pre-commit-config.yaml:1-2]() enables integration with pre-commit.ci, which automatically checks for updates to hook repositories and creates pull requests with the custom commit message `"chore: update pre-commit hooks"`.

Sources: [.pre-commit-config.yaml:1-2]()

## Development Workflow

### Installing Pre-commit Hooks

```bash
# Install pre-commit framework
pip install pre-commit

# Install hooks into git repository
pre-commit install
```

### Running Hooks Manually

```bash
# Run all hooks on all files
pre-commit run --all-files

# Run specific hook
pre-commit run ruff --all-files
pre-commit run typos --all-files

# Run hooks on staged files only
pre-commit run
```

### Bypassing Hooks

```bash
# Skip pre-commit hooks for a single commit
git commit --no-verify -m "message"

# Temporarily disable hooks
pre-commit uninstall
```

### Hook Execution Order

When a commit is made, hooks execute in the order defined in the configuration file:

1. **typos** - Spell checking runs first to catch typos early
2. **ruff** - Linting runs second, auto-fixing violations
3. **ruff-format** - Formatting runs third to ensure consistent style
4. **prettier** - Frontend formatting runs last for JS/CSS files

If any hook fails, the commit is blocked and the developer must fix issues before retrying.

Sources: [.pre-commit-config.yaml:5-25]()

## Hook Failure Scenarios

### Common Failure Cases

| Hook | Failure Reason | Resolution |
|------|---------------|-----------|
| `typos` | Spelling error detected | Fix typo or add to dictionary |
| `ruff` | Linting rule violation that cannot be auto-fixed | Manually fix code |
| `ruff-format` | File modified by formatter | Stage formatted changes and retry |
| `prettier` | File modified by formatter | Stage formatted changes and retry |

### Example: Handling Auto-fixed Files

When `ruff --fix` or formatters modify files:

```bash
# Pre-commit modifies files and fails commit
# Files are now modified but not staged

# Review changes
git diff

# Stage modified files
git add .

# Retry commit
git commit -m "message"
```

Sources: [.pre-commit-config.yaml:12-25]()

## Relationship to Other Development Tools

The pre-commit configuration works in conjunction with:

- **Ruff configuration** in `pyproject.toml` (see [Code Quality Configuration](#9.2)) - Defines linting rules and formatting settings
- **Test infrastructure** (see [Testing Infrastructure](#8)) - Pre-commit ensures code quality before tests run
- **CI/CD pipeline** - Pre-commit.ci keeps hooks up-to-date automatically

The hooks enforce the same standards that would be checked in CI, enabling developers to catch issues locally before pushing code.

Sources: [.pre-commit-config.yaml:1-28]()

---

# Page: Code Quality Configuration

# Code Quality Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the code quality configuration for SWE-ReX, specifically focusing on the Ruff linter/formatter configuration and the typos checker settings. These tools enforce consistent code style, catch common errors, and maintain code quality standards across the codebase.

For information about how these tools are integrated into the development workflow via pre-commit hooks, see [Pre-commit Hooks](#9.1).

## Overview

SWE-ReX uses **Ruff** as its primary code quality tool, handling both linting and formatting. Ruff is configured via `pyproject.toml` and replaces multiple traditional Python tools (flake8, isort, black, etc.) with a single fast implementation. Additionally, the **typos** checker is configured to catch spelling errors while allowing specific technical terms.

**Configuration Files:**
- [pyproject.toml:106-252]() - Main configuration for Ruff and typos
- [.pre-commit-config.yaml:12-19]() - Pre-commit hook integration

Sources: [pyproject.toml:106-252](), [.pre-commit-config.yaml:12-19]()

## Ruff Configuration Structure

The following diagram shows how Ruff configuration is organized in `pyproject.toml` and maps configuration sections to their purposes:

```mermaid
graph TB
    subgraph "pyproject.toml"
        ToolRuff["[tool.ruff]"]
        ToolRuffLint["[tool.ruff.lint]"]
        ToolRuffFormat["[tool.ruff.format]"]
    end
    
    subgraph "General Settings"
        Exclude["exclude"]
        LineLength["line-length = 120"]
        IndentWidth["indent-width = 4"]
        TargetVersion["target-version = 'py310'"]
    end
    
    subgraph "Linting Configuration"
        Select["select"]
        Ignore["ignore"]
        Fixable["fixable"]
        DummyVar["dummy-variable-rgx"]
    end
    
    subgraph "Formatting Configuration"
        QuoteStyle["quote-style = 'double'"]
        IndentStyle["indent-style = 'space'"]
        SkipTrailing["skip-magic-trailing-comma = false"]
        LineEnding["line-ending = 'auto'"]
    end
    
    ToolRuff --> Exclude
    ToolRuff --> LineLength
    ToolRuff --> IndentWidth
    ToolRuff --> TargetVersion
    
    ToolRuffLint --> Select
    ToolRuffLint --> Ignore
    ToolRuffLint --> Fixable
    ToolRuffLint --> DummyVar
    
    ToolRuffFormat --> QuoteStyle
    ToolRuffFormat --> IndentStyle
    ToolRuffFormat --> SkipTrailing
    ToolRuffFormat --> LineEnding
```

Sources: [pyproject.toml:106-244]()

### General Settings

The `[tool.ruff]` section configures global Ruff behavior:

| Setting | Value | Purpose |
|---------|-------|---------|
| `exclude` | Various directories | Excludes common directories (`.git`, `.venv`, `build`, etc.) and project-specific paths (`tests/test_data`, `config/commands`) |
| `line-length` | `120` | Maximum line length for both linting and formatting |
| `indent-width` | `4` | Number of spaces per indentation level |
| `target-version` | `"py310"` | Minimum Python version target (Python 3.10) |

The exclusion list at [pyproject.toml:108-139]() prevents Ruff from processing generated files, virtual environments, and test data. Notably, `config/commands` is excluded to prevent `__future__` imports from being added to command files.

Sources: [pyproject.toml:106-144]()

## Linting Rules

The `[tool.ruff.lint]` section configures which linting rules are enabled. Ruff groups rules by their source tool (e.g., `E` for pycodestyle, `F` for pyflakes).

### Rule Categories Diagram

```mermaid
graph LR
    subgraph "select List"
        E["E - pycodestyle errors"]
        PLE["PLE - pylint errors"]
        F["F - pyflakes"]
        I["I - isort"]
        UP["UP - pyupgrade"]
        C["C - flake8-comprehensions"]
        W["W - pycodestyle warnings"]
        B["B - flake8-bugbear"]
        EM["EM - flake8-errmsg"]
        RET["RET - flake8-return"]
        RUF["RUF - Ruff-specific"]
        PT["PT - flake8-pytest-style"]
        SIM["SIM - flake8-simplify"]
        PTH["PTH - flake8-use-pathlib"]
    end
    
    subgraph "ignore List"
        RET5xx["RET505/506/507 - Can't autofix"]
        E501["E501 - Line too long"]
        E402["E402 - Import not on top"]
        E722["E722 - Bare except"]
        PT011["PT011/PT018 - pytest rules"]
    end
    
    select --> E
    select --> PLE
    select --> F
    select --> I
    select --> UP
    select --> C
    select --> W
    select --> B
    select --> EM
    select --> RET
    select --> RUF
    select --> PT
    select --> SIM
    select --> PTH
    
    ignore --> RET5xx
    ignore --> E501
    ignore --> E402
    ignore --> E722
    ignore --> PT011
```

Sources: [pyproject.toml:146-224]()

### Selected Rules

The `select` list at [pyproject.toml:151-210]() enables specific rule categories:

**Error Detection:**
- `E` - General pycodestyle errors
- `PLE` - Pylint errors
- `F` - Pyflakes rules (undefined names, unused imports/variables)

**Import Management:**
- `I001` - isort import sorting
- `I002` - Required import detection

**Modernization:**
- `UP` - pyupgrade rules for Python version-specific improvements

**Code Quality:**
- `C401-C405` - Unnecessary comprehensions (e.g., `set([...])` → `{...}`)
- `B006` - Mutable default arguments
- `B007` - Unused loop variables
- `B009` - `getattr` with constant attribute name

**Best Practices:**
- `EM` - Error message formatting rules
- `RET` - Return statement consistency
- `PT` - pytest style conventions
- `SIM201` - Simplification rules
- `PTH100-PTH205` - Enforce `pathlib.Path` over `os.path`

Sources: [pyproject.toml:151-210]()

### Ignored Rules

The `ignore` list at [pyproject.toml:211-224]() disables rules that conflict with project conventions:

| Rule | Reason |
|------|--------|
| `RET505`, `RET506`, `RET507` | Cannot be auto-fixed |
| `E501` | Line length handled by formatter |
| `E402` | Allows imports after code (sometimes necessary) |
| `E722` | Permits bare `except` clauses |
| `E741` | Allows ambiguous variable names |
| `PT011`, `PT018` | Pytest-specific rules disabled |

Sources: [pyproject.toml:211-224]()

### Auto-fix Configuration

The linting configuration includes auto-fix settings at [pyproject.toml:227-231]():

- `fixable = ["ALL"]` - All enabled rules can be auto-fixed when `--fix` is provided
- `unfixable = []` - No rules are explicitly marked as non-fixable
- `dummy-variable-rgx = "^(_+|(_+[a-zA-Z0-9_]*[a-zA-Z0-9]+?))$"` - Unused variables prefixed with underscore are allowed

Sources: [pyproject.toml:227-231]()

## Formatting Configuration

The `[tool.ruff.format]` section at [pyproject.toml:233-244]() configures Ruff's formatter to match Black's style:

```mermaid
graph TB
    subgraph "Ruff Formatter Settings"
        QuoteStyle["quote-style = 'double'"]
        IndentStyle["indent-style = 'space'"]
        SkipMagic["skip-magic-trailing-comma = false"]
        LineEnding["line-ending = 'auto'"]
    end
    
    subgraph "Behavior"
        DoubleQuotes["Use double quotes for strings"]
        SpaceIndent["Indent with spaces not tabs"]
        RespectCommas["Respect magic trailing commas"]
        AutoDetect["Auto-detect line endings"]
    end
    
    QuoteStyle --> DoubleQuotes
    IndentStyle --> SpaceIndent
    SkipMagic --> RespectCommas
    LineEnding --> AutoDetect
```

Sources: [pyproject.toml:233-244]()

### Formatting Behavior

| Setting | Value | Effect |
|---------|-------|--------|
| `quote-style` | `"double"` | Strings use `"` instead of `'` |
| `indent-style` | `"space"` | Uses spaces for indentation (not tabs) |
| `skip-magic-trailing-comma` | `false` | Preserves trailing commas that affect formatting |
| `line-ending` | `"auto"` | Detects and preserves existing line ending style |

The formatter respects "magic trailing commas" - if a trailing comma is present in a collection, Ruff will format each element on its own line.

Sources: [pyproject.toml:233-244]()

## Typos Configuration

The `[tool.typos]` section at [pyproject.toml:246-252]() configures the typos spell checker with project-specific exceptions:

```mermaid
graph TB
    subgraph "Typos Configuration"
        ExtendIds["[tool.typos.default.extend-identifiers]"]
        ExtendWords["[tool.typos.default.extend-words]"]
    end
    
    subgraph "Exceptions"
        ACI_Id["ACI = 'ACI'"]
        aci_word["aci = 'aci'"]
    end
    
    ExtendIds --> ACI_Id
    ExtendWords --> aci_word
    
    subgraph "Usage"
        CheckFiles["Checks .py .md .rst .yaml .toml files"]
        SkipPyproject["Excludes pyproject.toml"]
    end
    
    ACI_Id --> SkipCheck["Don't correct 'ACI' in identifiers"]
    aci_word --> SkipCheck2["Don't correct 'aci' in text"]
```

Sources: [pyproject.toml:246-252](), [.pre-commit-config.yaml:5-10]()

### Configuration Details

**Identifier Exceptions** ([pyproject.toml:246-248]()):
- `ACI = "ACI"` - Prevents correction of the `ACI` identifier (likely an acronym or specific term)

**Word Exceptions** ([pyproject.toml:250-252]()):
- `aci = "aci"` - Allows lowercase `aci` in prose (comment notes: "Don't correct the surname 'Teh'", but the actual exception is for `aci`)

**File Coverage** ([.pre-commit-config.yaml:9-10]()):
- Checks files matching: `\.(py|md|rst|yaml|toml)`
- Excludes: `pyproject.toml` (to avoid flagging this configuration section itself)

Sources: [pyproject.toml:246-252](), [.pre-commit-config.yaml:5-10]()

## Pre-commit Integration

Ruff is integrated into the development workflow via pre-commit hooks. The configuration at [.pre-commit-config.yaml:12-19]() defines two separate hooks:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant PreCommit as Pre-commit
    participant RuffLint as ruff --fix
    participant RuffFormat as ruff-format
    
    Dev->>PreCommit: git commit
    PreCommit->>RuffLint: Run linter
    RuffLint->>RuffLint: Check & auto-fix issues
    RuffLint-->>PreCommit: Results
    PreCommit->>RuffFormat: Run formatter
    RuffFormat->>RuffFormat: Format code
    RuffFormat-->>PreCommit: Results
    PreCommit-->>Dev: Commit allowed/blocked
```

Sources: [.pre-commit-config.yaml:12-19]()

### Hook Configuration

**Repository**: `https://github.com/astral-sh/ruff-pre-commit` at revision `v0.13.2`

**Hook 1: Linter** ([.pre-commit-config.yaml:16-17]())
- Hook ID: `ruff`
- Arguments: `["--fix"]` - Automatically fixes violations when possible

**Hook 2: Formatter** ([.pre-commit-config.yaml:18-19]())
- Hook ID: `ruff-format`
- No arguments (uses settings from `pyproject.toml`)

The hooks run in sequence: linting first (which can modify files), then formatting (which ensures consistent style). Both hooks respect the exclusion patterns defined in `[tool.ruff]`.

Sources: [.pre-commit-config.yaml:12-19]()

## Summary

The code quality configuration enforces consistent standards across SWE-ReX:

| Tool | Purpose | Configuration Location |
|------|---------|----------------------|
| **Ruff Linter** | Error detection, code quality | `[tool.ruff.lint]` in pyproject.toml |
| **Ruff Formatter** | Code style consistency | `[tool.ruff.format]` in pyproject.toml |
| **Typos** | Spell checking | `[tool.typos]` in pyproject.toml |

The configuration enables 14 rule categories covering error detection, import management, code modernization, and best practices, while ignoring rules that conflict with project conventions. All rules support auto-fixing via the `--fix` flag, and the formatter ensures Black-compatible style with double quotes and 120-character line length.

Sources: [pyproject.toml:106-252](), [.pre-commit-config.yaml:12-19]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



This document describes SWE-ReX's data model architecture, which is built entirely on Pydantic BaseModel classes. The type system uses discriminated unions extensively to enable polymorphic serialization, type-safe factory patterns, and remote exception propagation. 

For detailed documentation of specific model categories, see:
- Request models: [Request Models](#10.1)
- Response models: [Response Models](#10.2)
- Configuration models: [Configuration Models](#10.3)

For information about how these models are used in the runtime API, see [Abstract Runtime Interface](#3.3).

## Overview

SWE-ReX defines three primary categories of Pydantic models:

| Category | Purpose | Location | Key Pattern |
|----------|---------|----------|-------------|
| **Configuration Models** | Define deployment infrastructure settings | [src/swerex/deployment/config.py]() | Discriminated union with factory methods |
| **Request Models** | Specify runtime operations (sessions, commands, files) | [src/swerex/runtime/abstract.py]() | Discriminated unions for polymorphic session types |
| **Response Models** | Return results from runtime operations | [src/swerex/runtime/abstract.py]() | Type-safe responses with validation |
| **Exception Transfer** | Serialize exceptions for remote propagation | [src/swerex/runtime/abstract.py:224-232]() | Special model with class path reconstruction |

All models use `ConfigDict(extra="forbid")` to prevent accidental field additions and ensure type safety during (de)serialization.

**Sources:** [src/swerex/deployment/config.py](), [src/swerex/runtime/abstract.py]()

## Type System Architecture

The following diagram shows the complete hierarchy of data models in SWE-ReX, organized by their role in the system:

```mermaid
graph TB
    subgraph ConfigModels["Configuration Models"]
        DeploymentConfig["DeploymentConfig<br/>(Union Type)"]
        LocalDC["LocalDeploymentConfig<br/>type: 'local'"]
        DockerDC["DockerDeploymentConfig<br/>type: 'docker'"]
        ModalDC["ModalDeploymentConfig<br/>type: 'modal'"]
        FargateDC["FargateDeploymentConfig<br/>type: 'fargate'"]
        RemoteDC["RemoteDeploymentConfig<br/>type: 'remote'"]
        DaytonaDC["DaytonaDeploymentConfig<br/>type: 'daytona'"]
        DummyDC["DummyDeploymentConfig<br/>type: 'dummy'"]
        
        DeploymentConfig --> LocalDC
        DeploymentConfig --> DockerDC
        DeploymentConfig --> ModalDC
        DeploymentConfig --> FargateDC
        DeploymentConfig --> RemoteDC
        DeploymentConfig --> DaytonaDC
        DeploymentConfig --> DummyDC
    end
    
    subgraph RequestModels["Request Models"]
        CreateSessionRequest["CreateSessionRequest<br/>(Union, discriminator='session_type')"]
        CBSR["CreateBashSessionRequest<br/>session_type: 'bash'"]
        
        Action["Action<br/>(Union, discriminator='action_type')"]
        BashAction["BashAction<br/>action_type: 'bash'"]
        BashInterruptAction["BashInterruptAction<br/>action_type: 'bash_interrupt'"]
        
        CloseSessionRequest["CloseSessionRequest<br/>(Union, discriminator='session_type')"]
        ClBSR["CloseBashSessionRequest<br/>session_type: 'bash'"]
        
        Command["Command"]
        ReadFileRequest["ReadFileRequest"]
        WriteFileRequest["WriteFileRequest"]
        UploadRequest["UploadRequest"]
        
        CreateSessionRequest --> CBSR
        Action --> BashAction
        Action --> BashInterruptAction
        CloseSessionRequest --> ClBSR
    end
    
    subgraph ResponseModels["Response Models"]
        CreateSessionResponse["CreateSessionResponse<br/>(Union, discriminator='session_type')"]
        CBSRS["CreateBashSessionResponse<br/>session_type: 'bash'"]
        
        Observation["Observation<br/>(Union, discriminator='session_type')"]
        BashObservation["BashObservation<br/>session_type: 'bash'"]
        
        CloseSessionResponse["CloseSessionResponse<br/>(Union, discriminator='session_type')"]
        ClBSRS["CloseBashSessionResponse<br/>session_type: 'bash'"]
        
        IsAliveResponse["IsAliveResponse"]
        CommandResponse["CommandResponse"]
        ReadFileResponse["ReadFileResponse"]
        WriteFileResponse["WriteFileResponse"]
        UploadResponse["UploadResponse"]
        CloseResponse["CloseResponse"]
        
        CreateSessionResponse --> CBSRS
        Observation --> BashObservation
        CloseSessionResponse --> ClBSRS
    end
    
    subgraph ExceptionModels["Exception Models"]
        ExceptionTransfer["_ExceptionTransfer<br/>message, class_path,<br/>traceback, extra_info"]
    end
    
    subgraph AbstractInterface["AbstractRuntime Interface"]
        AR["AbstractRuntime<br/>(ABC)"]
    end
    
    AR -.uses.-> CreateSessionRequest
    AR -.uses.-> Action
    AR -.uses.-> CloseSessionRequest
    AR -.uses.-> Command
    AR -.uses.-> ReadFileRequest
    AR -.uses.-> WriteFileRequest
    AR -.uses.-> UploadRequest
    
    AR -.returns.-> IsAliveResponse
    AR -.returns.-> CreateSessionResponse
    AR -.returns.-> Observation
    AR -.returns.-> CloseSessionResponse
    AR -.returns.-> CommandResponse
    AR -.returns.-> ReadFileResponse
    AR -.returns.-> WriteFileResponse
    AR -.returns.-> UploadResponse
    AR -.returns.-> CloseResponse
    
    AR -.propagates.-> ExceptionTransfer
```

**Sources:** [src/swerex/deployment/config.py:214-222](), [src/swerex/runtime/abstract.py:35-141](), [src/swerex/runtime/abstract.py:224-232]()

## Discriminated Union Pattern

SWE-ReX uses Pydantic's discriminated union feature extensively for type-safe polymorphism. This pattern enables runtime type discrimination during (de)serialization without runtime type checking overhead.

### Pattern Implementation

The discriminated union pattern in SWE-ReX follows this structure:

```mermaid
graph LR
    subgraph UnionDefinition["Union Type Definition"]
        U["Action = Annotated[<br/>BashAction | BashInterruptAction,<br/>Field(discriminator='action_type')<br/>]"]
    end
    
    subgraph ConcreteTypes["Concrete Model Classes"]
        BA["BashAction<br/>action_type: Literal['bash']"]
        BIA["BashInterruptAction<br/>action_type: Literal['bash_interrupt']"]
    end
    
    subgraph DiscriminatorField["Discriminator Field"]
        DF["action_type field<br/>(Literal type)"]
    end
    
    U --> BA
    U --> BIA
    BA --> DF
    BIA --> DF
    
    subgraph Serialization["JSON Serialization"]
        JSON1["{<br/>  'action_type': 'bash',<br/>  'command': 'ls',<br/>  'session': 'default'<br/>}"]
        JSON2["{<br/>  'action_type': 'bash_interrupt',<br/>  'session': 'default',<br/>  'timeout': 0.2<br/>}"]
    end
    
    BA -.serializes to.-> JSON1
    BIA -.serializes to.-> JSON2
    
    JSON1 -.deserializes to.-> BA
    JSON2 -.deserializes to.-> BIA
```

**Sources:** [src/swerex/runtime/abstract.py:86-106]()

### Discriminator Fields

Each discriminated union in SWE-ReX uses one of three discriminator patterns:

| Union Type | Discriminator Field | Values | Purpose |
|------------|-------------------|--------|---------|
| `DeploymentConfig` | `type` | `"local"`, `"docker"`, `"modal"`, `"fargate"`, `"remote"`, `"daytona"`, `"dummy"` | Select deployment infrastructure |
| `CreateSessionRequest` | `session_type` | `"bash"` | Select session type (extensible) |
| `Action` | `action_type` | `"bash"`, `"bash_interrupt"` | Select command execution mode |
| `Observation` | `session_type` | `"bash"` | Match observation to session type |
| `CloseSessionRequest` | `session_type` | `"bash"` | Identify session to close |

The discriminator pattern enables three key capabilities:

1. **Type-safe deserialization**: JSON/dict can be automatically converted to the correct concrete type
2. **Factory method dispatch**: Configuration models use discriminators to route to the correct deployment class
3. **Remote serialization**: Models can be serialized over HTTP and reconstructed with full type information

**Sources:** [src/swerex/deployment/config.py:12-13,55-56,117-118](), [src/swerex/runtime/abstract.py:30,86-87,102-103]()

## Configuration Model Factory Pattern

Configuration models implement a factory pattern where each concrete config class has a `get_deployment()` method that instantiates the corresponding deployment:

```mermaid
graph TB
    subgraph Client["Client Code"]
        Config["config: DeploymentConfig<br/>(from JSON/YAML/CLI)"]
    end
    
    subgraph Factory["Factory Dispatch"]
        GetDep["get_deployment(config)<br/>→ config.get_deployment()"]
    end
    
    subgraph ConcreteConfigs["Concrete Configuration Classes"]
        LocalDC["LocalDeploymentConfig<br/>.get_deployment()"]
        DockerDC["DockerDeploymentConfig<br/>.get_deployment()"]
        ModalDC["ModalDeploymentConfig<br/>.get_deployment()"]
        FargateDC["FargateDeploymentConfig<br/>.get_deployment()"]
        RemoteDC["RemoteDeploymentConfig<br/>.get_deployment()"]
        DaytonaDC["DaytonaDeploymentConfig<br/>.get_deployment()"]
    end
    
    subgraph Deployments["Deployment Instances"]
        LocalD["LocalDeployment"]
        DockerD["DockerDeployment"]
        ModalD["ModalDeployment"]
        FargateD["FargateDeployment"]
        RemoteD["RemoteDeployment"]
        DaytonaD["DaytonaDeployment"]
    end
    
    Config --> GetDep
    GetDep --> LocalDC
    GetDep --> DockerDC
    GetDep --> ModalDC
    GetDep --> FargateDC
    GetDep --> RemoteDC
    GetDep --> DaytonaDC
    
    LocalDC --> LocalD
    DockerDC --> DockerD
    ModalDC --> ModalD
    FargateDC --> FargateD
    RemoteDC --> RemoteD
    DaytonaDC --> DaytonaD
```

This pattern is implemented through:

1. The discriminated union type `DeploymentConfig` at [src/swerex/deployment/config.py:214-222]()
2. Individual `get_deployment()` methods in each config class (e.g., [src/swerex/deployment/config.py:17-20]())
3. The factory function `get_deployment()` at [src/swerex/deployment/config.py:226-229]()

Each deployment class has a corresponding `from_config()` class method that accepts the config instance and returns a fully initialized deployment.

**Sources:** [src/swerex/deployment/config.py:17-20,89-92,129-132,154-157,178-181,192-195,208-211]()

## Request and Response Model Pairing

Request and response models are paired to match the methods in `AbstractRuntime`. The following table shows the correspondence:

| Runtime Method | Request Model | Response Model | Session Type |
|----------------|---------------|----------------|--------------|
| `is_alive()` | None | `IsAliveResponse` | N/A |
| `create_session()` | `CreateBashSessionRequest` | `CreateBashSessionResponse` | `"bash"` |
| `run_in_session()` | `BashAction` or `BashInterruptAction` | `BashObservation` | `"bash"` |
| `close_session()` | `CloseBashSessionRequest` | `CloseBashSessionResponse` | `"bash"` |
| `execute()` | `Command` | `CommandResponse` | N/A |
| `read_file()` | `ReadFileRequest` | `ReadFileResponse` | N/A |
| `write_file()` | `WriteFileRequest` | `WriteFileResponse` | N/A |
| `upload()` | `UploadRequest` | `UploadResponse` | N/A |
| `close()` | None | `CloseResponse` | N/A |

**Sources:** [src/swerex/runtime/abstract.py:234-289]()

## Model Validation Features

### Field Validation

Several models implement custom validation logic using Pydantic's `@model_validator` decorator:

1. **DockerDeploymentConfig platform validation** [src/swerex/deployment/config.py:60-87]():
   - Extracts `--platform` from `docker_args` and moves it to the `platform` field
   - Prevents duplicate platform specification
   - Handles both `--platform=value` and `--platform value` syntax

Example validation:
```python
# Before validation:
docker_args = ["--platform", "linux/amd64", "--other-arg"]
platform = None

# After validation:
docker_args = ["--other-arg"]
platform = "linux/amd64"
```

**Sources:** [src/swerex/deployment/config.py:60-87](), [tests/test_docker_deployment.py:32-46]()

### Configuration Strictness

All models use `ConfigDict(extra="forbid")` to reject unexpected fields during instantiation. This prevents typos and configuration errors:

```python
model_config = ConfigDict(extra="forbid")
```

This appears in:
- All deployment config classes: [src/swerex/deployment/config.py:15,58,127,152,176,190]()
- All request/response models in the abstract runtime interface

**Sources:** [src/swerex/deployment/config.py:15,58,127,152,176,190]()

## Exception Transfer Model

The `_ExceptionTransfer` model enables remote exception propagation across HTTP boundaries. When a `RemoteRuntime` encounters an exception from the FastAPI server, it reconstructs the original exception type on the client side.

```mermaid
graph LR
    subgraph Server["Server Side"]
        Exc1["Exception raised<br/>(e.g., NonZeroExitCode)"]
        Serialize["Serialize to<br/>_ExceptionTransfer:<br/>- message<br/>- class_path<br/>- traceback<br/>- extra_info"]
    end
    
    subgraph Network["HTTP Transfer"]
        JSON["{<br/>  'message': '...',<br/>  'class_path': 'swerex.exceptions.NonZeroExitCode',<br/>  'traceback': '...',<br/>  'extra_info': {}<br/>}"]
    end
    
    subgraph Client["Client Side"]
        Deserialize["Deserialize from JSON"]
        Reconstruct["Import class via class_path<br/>Instantiate with message"]
        Raise["Raise reconstructed exception"]
    end
    
    Exc1 --> Serialize
    Serialize --> JSON
    JSON --> Deserialize
    Deserialize --> Reconstruct
    Reconstruct --> Raise
```

The `_ExceptionTransfer` model contains:
- `message`: The exception message string
- `class_path`: Full Python path to the exception class (e.g., `"swerex.exceptions.NonZeroExitCode"`)
- `traceback`: String representation of the original traceback
- `extra_info`: Additional exception-specific data

This enables clients to catch and handle specific exception types even when they originated on a remote server.

**Sources:** [src/swerex/runtime/abstract.py:224-232]()

## Model Extensibility

The discriminated union pattern is designed for extensibility. Currently, SWE-ReX only implements bash sessions, but the architecture supports adding new session types:

### Adding a New Session Type

To add a new session type (e.g., `"python"`), you would:

1. Define request model: `CreatePythonSessionRequest` with `session_type: Literal["python"]`
2. Define response model: `CreatePythonSessionResponse` with `session_type: Literal["python"]`
3. Define action model: `PythonAction` with `action_type: Literal["python"]`
4. Define observation model: `PythonObservation` with `session_type: Literal["python"]`
5. Update union types to include new models
6. Implement handling in `LocalRuntime`

The discriminator pattern ensures type safety and automatic routing without modifying existing bash session code.

**Sources:** [src/swerex/runtime/abstract.py:23-48,109-124]()

## Common Model Fields

Several fields appear across multiple models with consistent semantics:

| Field Name | Type | Purpose | Models |
|------------|------|---------|--------|
| `session` | `str` | Identifies which session to operate on (default: `"default"`) | `BashAction`, `BashInterruptAction`, `CreateBashSessionRequest`, `CloseBashSessionRequest` |
| `timeout` | `float \| None` | Maximum execution time in seconds | `BashAction`, `BashInterruptAction`, `Command`, `CreateBashSessionRequest` |
| `check` | `Literal["silent", "raise", "ignore"]` or `bool` | Whether to validate exit codes | `BashAction`, `Command` |
| `error_msg` | `str` | Custom error message for non-zero exit codes | `BashAction`, `Command` |
| `session_type` | `Literal["bash"]` | Discriminator for session types | All session-related models |
| `action_type` | `Literal["bash", "bash_interrupt"]` | Discriminator for action types | `BashAction`, `BashInterruptAction` |

**Sources:** [src/swerex/runtime/abstract.py:23-177]()

---

# Page: Request Models

# Request Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)

</details>



## Purpose and Scope

This document describes the Pydantic request models used to communicate with the runtime system in SWE-ReX. These models define the structure of requests sent to `AbstractRuntime` methods and are used both for local runtime calls and for serialization in HTTP communication with remote runtimes.

For information about response models returned from these requests, see [Response Models](#10.2). For details on the `AbstractRuntime` interface that consumes these models, see [Abstract Runtime Interface](#3.3). For runtime-specific implementations, see [Local Runtime](#3.1) and [Remote Runtime](#3.2).

Sources: [src/swerex/runtime/abstract.py:1-289]()

## Request Model Architecture

All request models in SWE-ReX are Pydantic `BaseModel` subclasses that provide type validation, serialization, and deserialization. The models follow a discriminated union pattern for polymorphic request types, enabling type-safe extensibility for future session types and action types.

### Relationship to AbstractRuntime Methods

The following diagram shows how request models map to `AbstractRuntime` methods:

```mermaid
graph TB
    subgraph "AbstractRuntime Methods"
        is_alive["is_alive()"]
        create_session["create_session(request: CreateSessionRequest)"]
        run_in_session["run_in_session(action: Action)"]
        close_session["close_session(request: CloseSessionRequest)"]
        execute["execute(command: Command)"]
        read_file["read_file(request: ReadFileRequest)"]
        write_file["write_file(request: WriteFileRequest)"]
        upload["upload(request: UploadRequest)"]
        close["close()"]
    end
    
    subgraph "Request Models"
        CreateSessionRequest["CreateSessionRequest"]
        CreateBashSessionRequest["CreateBashSessionRequest"]
        Action["Action"]
        BashAction["BashAction"]
        BashInterruptAction["BashInterruptAction"]
        CloseSessionRequest["CloseSessionRequest"]
        CloseBashSessionRequest["CloseBashSessionRequest"]
        Command["Command"]
        ReadFileRequest["ReadFileRequest"]
        WriteFileRequest["WriteFileRequest"]
        UploadRequest["UploadRequest"]
    end
    
    create_session --> CreateSessionRequest
    CreateSessionRequest -.discriminated union.-> CreateBashSessionRequest
    
    run_in_session --> Action
    Action -.discriminated union.-> BashAction
    Action -.discriminated union.-> BashInterruptAction
    
    close_session --> CloseSessionRequest
    CloseSessionRequest -.discriminated union.-> CloseBashSessionRequest
    
    execute --> Command
    read_file --> ReadFileRequest
    write_file --> WriteFileRequest
    upload --> UploadRequest
```

Sources: [src/swerex/runtime/abstract.py:234-289]()

## Discriminated Union Pattern

SWE-ReX uses Pydantic's discriminated union feature to support polymorphic request types while maintaining type safety. This pattern enables extensibility for future session types (e.g., Python REPL, IPython) beyond the current bash implementation.

### Union Type Structure

```mermaid
graph LR
    subgraph "Union Types"
        CreateSessionRequest["CreateSessionRequest<br/>(Annotated Union)"]
        Action["Action<br/>(Annotated Union)"]
        CloseSessionRequest["CloseSessionRequest<br/>(Annotated Union)"]
    end
    
    subgraph "Discriminated by 'session_type'"
        CreateBashSessionRequest["CreateBashSessionRequest<br/>session_type: 'bash'"]
    end
    
    subgraph "Discriminated by 'action_type'"
        BashAction["BashAction<br/>action_type: 'bash'"]
        BashInterruptAction["BashInterruptAction<br/>action_type: 'bash_interrupt'"]
    end
    
    subgraph "Discriminated by 'session_type'"
        CloseBashSessionRequest["CloseBashSessionRequest<br/>session_type: 'bash'"]
    end
    
    CreateSessionRequest --> CreateBashSessionRequest
    Action --> BashAction
    Action --> BashInterruptAction
    CloseSessionRequest --> CloseBashSessionRequest
```

The union types are defined using `Annotated` with `Field(discriminator=...)`:

- `CreateSessionRequest` discriminates on `session_type` field [src/swerex/runtime/abstract.py:35]()
- `Action` discriminates on `action_type` field [src/swerex/runtime/abstract.py:105]()
- `CloseSessionRequest` discriminates on `session_type` field [src/swerex/runtime/abstract.py:131]()

Sources: [src/swerex/runtime/abstract.py:35-36](), [src/swerex/runtime/abstract.py:105-106](), [src/swerex/runtime/abstract.py:131-132]()

## Session Management Requests

### CreateBashSessionRequest

Used to create a new bash session through the `create_session()` method. This model configures session initialization, including startup files and timeout settings.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `session` | `str` | `"default"` | Name identifier for the session |
| `session_type` | `Literal["bash"]` | `"bash"` | Discriminator field for union type |
| `startup_source` | `list[str]` | `[]` | List of file paths to source before running commands. These files often overwrite PS1, which needs to be reset |
| `startup_timeout` | `float` | `1.0` | Timeout in seconds for startup commands |

**Example Usage:**
```python
request = CreateBashSessionRequest(
    session="main",
    startup_source=["/home/user/.bashrc"],
    startup_timeout=2.0
)
```

Sources: [src/swerex/runtime/abstract.py:23-33]()

### CreateSessionRequest

The discriminated union type for all create session requests. Currently only contains `CreateBashSessionRequest`, but designed for extensibility.

```python
CreateSessionRequest = Annotated[CreateBashSessionRequest, Field(discriminator="session_type")]
```

**Note:** This type should not be instantiated directly. Use specific request types like `CreateBashSessionRequest` instead.

Sources: [src/swerex/runtime/abstract.py:35-36]()

### CloseBashSessionRequest

Used to close an existing bash session through the `close_session()` method.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `session` | `str` | `"default"` | Name of the session to close |
| `session_type` | `Literal["bash"]` | `"bash"` | Discriminator field for union type |

Sources: [src/swerex/runtime/abstract.py:126-129]()

### CloseSessionRequest

The discriminated union type for all close session requests.

```python
CloseSessionRequest = Annotated[CloseBashSessionRequest, Field(discriminator="session_type")]
```

Sources: [src/swerex/runtime/abstract.py:131-132]()

## Command Execution Requests

### BashAction

The primary model for executing commands in bash sessions. Used with the `run_in_session()` method. This model provides extensive control over command execution behavior, including timeout, exit code checking, and interactive mode support.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `command` | `str` | *required* | The bash command to execute |
| `session` | `str` | `"default"` | Name of the session to run the command in |
| `action_type` | `Literal["bash"]` | `"bash"` | Discriminator field (do not change) |
| `timeout` | `float \| None` | `None` | Command timeout in seconds. `None` means no timeout |
| `is_interactive_command` | `bool` | `False` | Set to `True` for non-exiting commands to interactive programs (e.g., gdb) |
| `is_interactive_quit` | `bool` | `False` | Disables exit code checking for non-terminating commands |
| `check` | `Literal["silent", "raise", "ignore"]` | `"raise"` | Exit code checking mode (see below) |
| `error_msg` | `str` | `""` | Custom error message for `NonZeroExitCodeError` |
| `expect` | `list[str]` | `[]` | Additional output patterns to expect beyond PS1 |

#### Check Modes

The `check` field controls exit code handling:

| Mode | Behavior |
|------|----------|
| `"raise"` | Raises `NonZeroExitCodeError` on non-zero exit code or exit code extraction failure |
| `"silent"` | Extracts exit code but does not raise errors. Sets to `None` on extraction failure |
| `"ignore"` | Does not attempt to extract exit code, always leaves it as `None` |

**Example Usage:**
```python
# Standard command with timeout
action = BashAction(
    command="ls -la /tmp",
    session="main",
    timeout=5.0
)

# Interactive command (e.g., starting gdb)
action = BashAction(
    command="gdb myprogram",
    session="debugger",
    is_interactive_command=True,
    is_interactive_quit=False
)

# Command with custom error message
action = BashAction(
    command="pytest tests/",
    error_msg="Test suite failed",
    check="raise"
)
```

Sources: [src/swerex/runtime/abstract.py:51-88]()

### BashInterruptAction

Used to send interrupt signals (Ctrl+C) to a running bash session. This is useful for stopping hung commands or interactive programs.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `session` | `str` | `"default"` | Name of the session to interrupt |
| `action_type` | `Literal["bash_interrupt"]` | `"bash_interrupt"` | Discriminator field |
| `timeout` | `float` | `0.2` | Timeout in seconds for the interrupt operation |
| `n_retry` | `int` | `3` | Number of retry attempts for quitting |
| `expect` | `list[str]` | `[]` | Additional output patterns to expect beyond PS1 |

**Example Usage:**
```python
interrupt = BashInterruptAction(
    session="main",
    timeout=0.5,
    n_retry=5
)
```

Sources: [src/swerex/runtime/abstract.py:90-103]()

### Action

The discriminated union type for all action requests:

```python
Action = Annotated[BashAction | BashInterruptAction, Field(discriminator="action_type")]
```

The `action_type` field determines which concrete type is used:
- `"bash"` → `BashAction`
- `"bash_interrupt"` → `BashInterruptAction`

Sources: [src/swerex/runtime/abstract.py:105-106]()

## File Operation Requests

### ReadFileRequest

Used to read file contents through the `read_file()` method. Provides encoding and error handling control similar to Python's built-in file operations.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `path` | `str` | *required* | Path to the file to read |
| `encoding` | `str \| None` | `None` | Encoding to use (same as `Path.read_text()`) |
| `errors` | `str \| None` | `None` | Error handling strategy (same as `Path.read_text()`) |

**Example Usage:**
```python
request = ReadFileRequest(
    path="/home/user/config.json",
    encoding="utf-8",
    errors="ignore"
)
```

Sources: [src/swerex/runtime/abstract.py:185-196]()

### WriteFileRequest

Used to write content to a file through the `write_file()` method.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `content` | `str` | *required* | String content to write |
| `path` | `str` | *required* | Path where the file should be written |

**Example Usage:**
```python
request = WriteFileRequest(
    path="/tmp/output.txt",
    content="Hello, World!\n"
)
```

Sources: [src/swerex/runtime/abstract.py:202-205]()

### UploadRequest

Used to upload files from the local machine to the remote machine through the `upload()` method. This is particularly relevant for `RemoteRuntime` deployments.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `source_path` | `str` | *required* | Path on the local machine |
| `target_path` | `str` | *required* | Path on the remote machine |

**Example Usage:**
```python
request = UploadRequest(
    source_path="/local/path/data.csv",
    target_path="/remote/path/data.csv"
)
```

Sources: [src/swerex/runtime/abstract.py:211-214]()

## Subprocess Execution Request

### Command

Used to execute commands as subprocesses (similar to `subprocess.run()`) through the `execute()` method. This is distinct from bash session commands and provides direct subprocess control.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `command` | `str \| list[str]` | *required* | Command to run. List form recommended for automatic escaping unless `shell=True` |
| `timeout` | `float \| None` | `None` | Command timeout in seconds. `None` means no timeout |
| `shell` | `bool` | `False` | Same as `subprocess.run()` `shell` argument |
| `check` | `bool` | `False` | If `True`, raises `CommandFailedError` on failure |
| `error_msg` | `str` | `""` | Custom error message for `NonZeroExitCodeError` |
| `env` | `dict[str, str] \| None` | `None` | Environment variables to pass |
| `cwd` | `str \| None` | `None` | Working directory for command execution |
| `merge_output_streams` | `bool` | `False` | If `True`, combines stdout and stderr into single stream |

#### BashAction vs Command

```mermaid
graph TB
    subgraph "BashAction - Interactive Sessions"
        BA["BashAction"]
        BA_Features["- Runs in persistent bash session<br/>- Exit code checking via echo $?<br/>- Interactive command support<br/>- Expect pattern matching<br/>- PS1-based completion detection"]
        BA --> BA_Features
    end
    
    subgraph "Command - Subprocess Execution"
        Cmd["Command"]
        Cmd_Features["- Runs as subprocess.run()<br/>- One-off execution<br/>- Shell vs no-shell modes<br/>- Environment control<br/>- Working directory control"]
        Cmd --> Cmd_Features
    end
    
    subgraph "Use Cases"
        UC_BA["BashAction: Multi-step<br/>debugging, interactive<br/>programs, stateful<br/>sessions"]
        UC_Cmd["Command: Simple<br/>file operations,<br/>git commands,<br/>setup scripts"]
    end
    
    BA_Features -.recommended for.-> UC_BA
    Cmd_Features -.recommended for.-> UC_Cmd
```

**Example Usage:**
```python
# List form (recommended)
cmd = Command(
    command=["git", "clone", "https://github.com/user/repo.git"],
    timeout=30.0,
    check=True
)

# Shell form
cmd = Command(
    command="cd /tmp && tar -xzf archive.tar.gz",
    shell=True,
    cwd="/tmp"
)

# With environment variables
cmd = Command(
    command=["python", "script.py"],
    env={"PYTHONPATH": "/custom/path"},
    merge_output_streams=True
)
```

Sources: [src/swerex/runtime/abstract.py:143-177]()

## Request Model Summary

The following table summarizes all request models and their purposes:

| Request Model | Method | Primary Use Case | Discriminator Field |
|---------------|--------|------------------|---------------------|
| `CreateBashSessionRequest` | `create_session()` | Initialize new bash session | `session_type="bash"` |
| `BashAction` | `run_in_session()` | Execute bash command in session | `action_type="bash"` |
| `BashInterruptAction` | `run_in_session()` | Send interrupt to session | `action_type="bash_interrupt"` |
| `CloseBashSessionRequest` | `close_session()` | Terminate bash session | `session_type="bash"` |
| `Command` | `execute()` | Run subprocess command | N/A (not polymorphic) |
| `ReadFileRequest` | `read_file()` | Read file contents | N/A (not polymorphic) |
| `WriteFileRequest` | `write_file()` | Write file contents | N/A (not polymorphic) |
| `UploadRequest` | `upload()` | Transfer file to remote | N/A (not polymorphic) |

Sources: [src/swerex/runtime/abstract.py:1-289]()

---

# Page: Response Models

# Response Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/runtime/abstract.py](src/swerex/runtime/abstract.py)

</details>



## Purpose and Scope

This document describes the response models in SWE-ReX, which are Pydantic models that represent the return values from runtime operations. These models define the structured data returned by the `AbstractRuntime` interface methods, including session observations, command outputs, file operation results, and health status.

For information about request models (the inputs to runtime operations), see [Request Models](#10.1). For deployment and runtime configuration models, see [Configuration Models](#10.3).

## Overview

Response models in SWE-ReX serve as typed containers for operation results. They provide:

- **Type Safety**: Pydantic validation ensures responses contain expected fields with correct types
- **Serialization**: Automatic JSON serialization for HTTP transport in RemoteRuntime
- **Discriminated Unions**: Polymorphic responses for extensible session types (currently only Bash)
- **Exception Transfer**: Structured exception data for remote error propagation

All response models are defined in [src/swerex/runtime/abstract.py]() and used throughout the runtime system.

Sources: [src/swerex/runtime/abstract.py:1-289]()

## Response Type Architecture

The following diagram shows how response models correspond to `AbstractRuntime` interface methods:

```mermaid
graph TB
    subgraph "AbstractRuntime Methods"
        is_alive["is_alive()"]
        create_session["create_session()"]
        run_in_session["run_in_session()"]
        close_session["close_session()"]
        execute["execute()"]
        read_file["read_file()"]
        write_file["write_file()"]
        upload["upload()"]
        close["close()"]
    end
    
    subgraph "Response Models"
        IsAliveResponse["IsAliveResponse"]
        CreateSessionResponse["CreateSessionResponse"]
        Observation["Observation"]
        CloseSessionResponse["CloseSessionResponse"]
        CommandResponse["CommandResponse"]
        ReadFileResponse["ReadFileResponse"]
        WriteFileResponse["WriteFileResponse"]
        UploadResponse["UploadResponse"]
        CloseResponse["CloseResponse"]
    end
    
    is_alive --> IsAliveResponse
    create_session --> CreateSessionResponse
    run_in_session --> Observation
    close_session --> CloseSessionResponse
    execute --> CommandResponse
    read_file --> ReadFileResponse
    write_file --> WriteFileResponse
    upload --> UploadResponse
    close --> CloseResponse
```

Sources: [src/swerex/runtime/abstract.py:8-221](), [src/swerex/runtime/abstract.py:234-288]()

## Health Check Response

### IsAliveResponse

The `IsAliveResponse` model reports runtime health status.

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `is_alive` | `bool` | Whether the runtime is operational |
| `message` | `str` | Error message if `is_alive` is `False` (default: empty string) |

**Special Behavior:**

The class implements `__bool__()` to enable boolean testing:

```python
response = await runtime.is_alive()
if response:  # Calls __bool__, returns response.is_alive
    print("Runtime is ready")
```

This allows natural conditional checking without accessing the `is_alive` field explicitly.

Sources: [src/swerex/runtime/abstract.py:8-21]()

## Session Management Responses

### CreateSessionResponse

The `CreateSessionResponse` is a discriminated union type that supports multiple session types:

```mermaid
graph LR
    CreateSessionResponse["CreateSessionResponse<br/>(Discriminated Union)"]
    CreateBashSessionResponse["CreateBashSessionResponse<br/>session_type='bash'"]
    
    CreateSessionResponse -.-> CreateBashSessionResponse
    CreateSessionResponse -.Future Extensions.-> Other["Other session types"]
```

**Current Implementation: CreateBashSessionResponse**

| Field | Type | Description |
|-------|------|-------------|
| `output` | `str` | Output from starting the session (default: empty string) |
| `session_type` | `Literal["bash"]` | Discriminator field set to `"bash"` |

The `output` field captures any startup messages from sourcing configuration files specified in `CreateBashSessionRequest.startup_source`.

Sources: [src/swerex/runtime/abstract.py:39-47]()

### CloseSessionResponse

Similar to `CreateSessionResponse`, `CloseSessionResponse` is a discriminated union:

**Current Implementation: CloseBashSessionResponse**

| Field | Type | Description |
|-------|------|-------------|
| `session_type` | `Literal["bash"]` | Discriminator field set to `"bash"` |

This is a minimal response model that confirms session closure. It contains no additional data beyond the discriminator.

Sources: [src/swerex/runtime/abstract.py:135-140]()

## Command Execution Responses

### Observation

The `Observation` type is the primary response model for interactive command execution via `run_in_session()`. It is a discriminated union supporting multiple session types:

```mermaid
graph TB
    Observation["Observation<br/>(Discriminated Union)"]
    BashObservation["BashObservation<br/>session_type='bash'"]
    
    Observation --> BashObservation
    
    subgraph "BashObservation Fields"
        output["output: str"]
        exit_code["exit_code: int | None"]
        failure_reason["failure_reason: str"]
        expect_string["expect_string: str"]
    end
    
    BashObservation --> output
    BashObservation --> exit_code
    BashObservation --> failure_reason
    BashObservation --> expect_string
```

**BashObservation Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `output` | `str` | Command output (stdout/stderr combined) |
| `exit_code` | `int \| None` | Exit code from command, or `None` if not retrieved |
| `failure_reason` | `str` | Error description if command failed (default: empty string) |
| `expect_string` | `str` | Which expect pattern matched to terminate the command (default: empty string) |
| `session_type` | `Literal["bash"]` | Discriminator field |

**Exit Code Behavior:**

The `exit_code` field depends on the `BashAction.check` parameter:

- `check="raise"`: Exit code is always populated; non-zero codes raise `NonZeroExitCode` exception
- `check="silent"`: Exit code is populated if possible, but errors are suppressed
- `check="ignore"`: Exit code is always `None` (not retrieved)

**Expect String Usage:**

When `BashAction.expect` contains custom patterns (e.g., for interactive programs like `gdb` or `ipython`), the `expect_string` field indicates which pattern matched:

```python
action = BashAction(
    command="python",
    expect=[">>> "],  # Python REPL prompt
    is_interactive_command=True
)
obs = await runtime.run_in_session(action)
# obs.expect_string == ">>> " if Python REPL started successfully
```

Sources: [src/swerex/runtime/abstract.py:109-123]()

### CommandResponse

The `CommandResponse` model returns results from subprocess execution via `execute()`:

| Field | Type | Description |
|-------|------|-------------|
| `stdout` | `str` | Standard output from command (default: empty string) |
| `stderr` | `str` | Standard error from command (default: empty string) |
| `exit_code` | `int \| None` | Exit code from command, or `None` if unavailable |

**Difference from BashObservation:**

Unlike `BashObservation`, `CommandResponse` separates `stdout` and `stderr` (unless `Command.merge_output_streams=True`). This model is used for non-interactive, one-off commands that execute via `subprocess.run()` rather than persistent bash sessions.

Sources: [src/swerex/runtime/abstract.py:179-183]()

## File Operation Responses

### ReadFileResponse

Returned by `read_file()` after successfully reading a file:

| Field | Type | Description |
|-------|------|-------------|
| `content` | `str` | File contents as string (default: empty string) |

The encoding used for decoding the file is specified in `ReadFileRequest.encoding`.

Sources: [src/swerex/runtime/abstract.py:198-200]()

### WriteFileResponse

Returned by `write_file()` after successfully writing a file:

This is an empty response model that serves as a success indicator. If the operation fails, an exception is raised instead.

Sources: [src/swerex/runtime/abstract.py:207-208]()

### UploadResponse

Returned by `upload()` after successfully uploading a file to the runtime:

This is an empty response model. The operation's success is confirmed by the response being returned without exception.

Sources: [src/swerex/runtime/abstract.py:216-217]()

## Runtime Closure Response

### CloseResponse

Returned by `close()` after runtime shutdown:

This is an empty response model indicating successful closure. It does not contain any fields beyond the base Pydantic model.

Sources: [src/swerex/runtime/abstract.py:220-221]()

## Exception Transfer Mechanism

### _ExceptionTransfer

The `_ExceptionTransfer` model enables remote exception propagation in the client-server architecture:

```mermaid
graph LR
    subgraph "Server Side"
        Error["Exception Raised"]
        Serialize["Serialize to _ExceptionTransfer"]
        HTTP["HTTP Response with exception data"]
    end
    
    subgraph "Client Side"
        Receive["Receive _ExceptionTransfer"]
        Reconstruct["Reconstruct Exception"]
        Raise["Re-raise Original Exception"]
    end
    
    Error --> Serialize
    Serialize --> HTTP
    HTTP --> Receive
    Receive --> Reconstruct
    Reconstruct --> Raise
```

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `message` | `str` | Exception message (default: empty string) |
| `class_path` | `str` | Full module path of exception class (e.g., `"swerex.exceptions.NonZeroExitCode"`) |
| `traceback` | `str` | Formatted traceback string (default: empty string) |
| `extra_info` | `dict[str, Any]` | Additional exception-specific data (default: empty dict) |

**Usage in RemoteRuntime:**

When the FastAPI server encounters an exception, it serializes it into `_ExceptionTransfer` and returns it in the HTTP response. The `RemoteRuntime` client detects this, reconstructs the original exception type using the `class_path`, and re-raises it:

```python
# Server side (in exception handler)
transfer = _ExceptionTransfer(
    message=str(exc),
    class_path=f"{exc.__class__.__module__}.{exc.__class__.__name__}",
    traceback=traceback.format_exc(),
    extra_info={"exit_code": exc.exit_code}  # For NonZeroExitCode
)

# Client side (RemoteRuntime)
exc_class = import_from_string(transfer.class_path)
raise exc_class(transfer.message, **transfer.extra_info)
```

This mechanism preserves exception types across the HTTP boundary, allowing agents to handle specific exceptions (e.g., `NonZeroExitCode`) without losing type information.

Sources: [src/swerex/runtime/abstract.py:224-232]()

## Discriminated Union Pattern

Several response types use discriminated unions to support polymorphic session types:

```mermaid
graph TB
    subgraph "Union Type Pattern"
        Union["Response Union Type"]
        Discriminator["Field(discriminator='session_type')"]
        Union --> Discriminator
    end
    
    subgraph "Concrete Types"
        Bash["Bash Implementation<br/>session_type='bash'"]
        Future["Future: Python, IPython, etc.<br/>session_type='python'"]
    end
    
    Union --> Bash
    Union -.Future Extension.-> Future
    
    subgraph "Used By"
        CreateSessionResponse["CreateSessionResponse"]
        Observation["Observation"]
        CloseSessionResponse["CloseSessionResponse"]
    end
    
    Union -.Applied to.-> CreateSessionResponse
    Union -.Applied to.-> Observation
    Union -.Applied to.-> CloseSessionResponse
```

**Discriminated Union Implementation:**

```python
# Define concrete type
class CreateBashSessionResponse(BaseModel):
    output: str = ""
    session_type: Literal["bash"] = "bash"

# Define union with discriminator
CreateSessionResponse = Annotated[
    CreateBashSessionResponse,
    Field(discriminator="session_type")
]
```

The `discriminator` parameter tells Pydantic to use the `session_type` field to determine which concrete type to instantiate during deserialization. This enables:

1. **Type-safe polymorphism**: Different session types can have different response fields
2. **Automatic deserialization**: HTTP responses are parsed to the correct concrete type
3. **Future extensibility**: New session types (Python REPL, GDB, etc.) can be added without breaking existing code

Currently, only Bash sessions are implemented, but the architecture supports adding IPython, GDB, or other interactive session types.

Sources: [src/swerex/runtime/abstract.py:35-47](), [src/swerex/runtime/abstract.py:105-123](), [src/swerex/runtime/abstract.py:131-140]()

## Response Model Summary

The following table summarizes all response models and their usage:

| Response Model | Used By Method | Empty Model | Discriminated Union | Primary Purpose |
|----------------|----------------|-------------|---------------------|-----------------|
| `IsAliveResponse` | `is_alive()` | No | No | Runtime health check |
| `CreateSessionResponse` | `create_session()` | No | Yes | Session creation confirmation |
| `Observation` | `run_in_session()` | No | Yes | Interactive command results |
| `CloseSessionResponse` | `close_session()` | Yes | Yes | Session closure confirmation |
| `CommandResponse` | `execute()` | No | No | Subprocess execution results |
| `ReadFileResponse` | `read_file()` | No | No | File read operation results |
| `WriteFileResponse` | `write_file()` | Yes | No | File write confirmation |
| `UploadResponse` | `upload()` | Yes | No | File upload confirmation |
| `CloseResponse` | `close()` | Yes | No | Runtime closure confirmation |

**Empty Models**: Several response models contain no fields beyond the base `BaseModel`. These serve as success indicators—if an exception would be raised on failure, the response itself confirms success.

**Discriminated Unions**: Models marked as discriminated unions use the `session_type` field to support multiple session implementations (currently only Bash).

Sources: [src/swerex/runtime/abstract.py:8-221]()

---

# Page: Configuration Models

# Configuration Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/swerex/deployment/config.py](src/swerex/deployment/config.py)
- [tests/test_docker_deployment.py](tests/test_docker_deployment.py)

</details>



This document describes the Pydantic configuration models that define deployment parameters for SWE-ReX. These models use discriminated unions and the factory pattern to enable type-safe, serializable deployment configurations.

For information about request/response models used in runtime operations, see [Request Models](#10.1) and [Response Models](#10.2). For the deployment system that uses these configurations, see [Deployment System](#4).

## Overview

SWE-ReX defines seven deployment configuration models in [`src/swerex/deployment/config.py`](). Each model corresponds to a deployment type (local, Docker, Modal, Fargate, Daytona, Remote, or Dummy) and contains the parameters needed to provision and manage that deployment type. All configuration models share a common structure: they inherit from Pydantic's `BaseModel`, include a discriminator field called `type`, and implement a `get_deployment()` method that instantiates the corresponding deployment class.

The `DeploymentConfig` union type combines all individual configuration models into a single discriminated union, enabling type-safe polymorphism and automatic (de)serialization based on the `type` field.

**Sources:** [src/swerex/deployment/config.py:1-230]()

## Configuration Model Architecture

The following diagram shows the structure of the configuration system and how configuration models relate to deployment classes:

```mermaid
graph TB
    subgraph "Configuration Models"
        DC["DeploymentConfig<br/>(Union Type)"]
        
        LocalC["LocalDeploymentConfig<br/>type: 'local'"]
        DockerC["DockerDeploymentConfig<br/>type: 'docker'"]
        ModalC["ModalDeploymentConfig<br/>type: 'modal'"]
        FargateC["FargateDeploymentConfig<br/>type: 'fargate'"]
        RemoteC["RemoteDeploymentConfig<br/>type: 'remote'"]
        DummyC["DummyDeploymentConfig<br/>type: 'dummy'"]
        DaytonaC["DaytonaDeploymentConfig<br/>type: 'daytona'"]
        
        DC -.contains.-> LocalC
        DC -.contains.-> DockerC
        DC -.contains.-> ModalC
        DC -.contains.-> FargateC
        DC -.contains.-> RemoteC
        DC -.contains.-> DummyC
        DC -.contains.-> DaytonaC
    end
    
    subgraph "Deployment Classes"
        LocalD["LocalDeployment"]
        DockerD["DockerDeployment"]
        ModalD["ModalDeployment"]
        FargateD["FargateDeployment"]
        RemoteD["RemoteDeployment"]
        DummyD["DummyDeployment"]
        DaytonaD["DaytonaDeployment"]
    end
    
    LocalC -->|"get_deployment()"| LocalD
    DockerC -->|"get_deployment()"| DockerD
    ModalC -->|"get_deployment()"| ModalD
    FargateC -->|"get_deployment()"| FargateD
    RemoteC -->|"get_deployment()"| RemoteD
    DummyC -->|"get_deployment()"| DummyD
    DaytonaC -->|"get_deployment()"| DaytonaD
    
    Factory["get_deployment(config)"]
    Factory -->|"delegates to"| LocalC
    Factory -->|"delegates to"| DockerC
    Factory -->|"delegates to"| ModalC
    Factory -->|"delegates to"| FargateC
    Factory -->|"delegates to"| RemoteC
    Factory -->|"delegates to"| DummyC
    Factory -->|"delegates to"| DaytonaC
```

**Sources:** [src/swerex/deployment/config.py:9-230]()

## Common Configuration Patterns

All configuration models follow these conventions:

### Discriminator Field

Each model includes a `type` field with a `Literal` type annotation that serves as the discriminator for the union type. This field enables Pydantic to automatically route deserialization to the correct model class and prevents accidental type changes.

```python
type: Literal["local"] = "local"
"""Discriminator for (de)serialization/CLI. Do not change."""
```

**Sources:** [src/swerex/deployment/config.py:12-13](), [src/swerex/deployment/config.py:55-56]()

### Extra Field Validation

All models use `ConfigDict(extra="forbid")` to prevent users from passing unrecognized configuration parameters, catching typos and configuration errors early.

```python
model_config = ConfigDict(extra="forbid")
```

**Sources:** [src/swerex/deployment/config.py:15](), [src/swerex/deployment/config.py:58]()

### Factory Method

Each model implements a `get_deployment()` method that imports and instantiates the corresponding deployment class. This pattern defers imports until needed and provides a uniform interface for creating deployments from configurations.

```python
def get_deployment(self) -> AbstractDeployment:
    from swerex.deployment.local import LocalDeployment
    return LocalDeployment.from_config(self)
```

**Sources:** [src/swerex/deployment/config.py:17-20]()

## Individual Configuration Models

### LocalDeploymentConfig

The simplest configuration model with no parameters beyond the discriminator. Used for running on the host machine without any isolation.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["local"]` | `"local"` | Discriminator field |

**Sources:** [src/swerex/deployment/config.py:9-21]()

### DockerDeploymentConfig

Configures containerized execution using Docker or Podman. This model includes the most extensive validation logic, particularly for handling the `--platform` argument.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["docker"]` | `"docker"` | Discriminator field |
| `image` | `str` | `"python:3.11"` | Container image name |
| `port` | `int \| None` | `None` | Port for server connection (auto-assigned if None) |
| `docker_args` | `list[str]` | `[]` | Additional container runtime arguments |
| `startup_timeout` | `float` | `180.0` | Seconds to wait for runtime startup |
| `pull` | `Literal["never", "always", "missing"]` | `"missing"` | Image pull policy |
| `remove_images` | `bool` | `False` | Whether to remove image after stopping |
| `python_standalone_dir` | `str \| None` | `None` | Directory for Python standalone installation |
| `platform` | `str \| None` | `None` | Container platform (e.g., `"linux/amd64"`) |
| `remove_container` | `bool` | `True` | Whether to remove container after stopping |
| `container_runtime` | `Literal["docker", "podman"]` | `"docker"` | Container runtime to use |
| `exec_shell` | `list[str]` | `["/bin/sh", "-c"]` | Shell executable for command execution |
| `docker_internal_host` | `str` | `"http://127.0.0.1"` | Host for runtime connection |

#### Platform Argument Validation

`DockerDeploymentConfig` includes a `model_validator` that extracts `--platform` arguments from `docker_args` and moves them to the `platform` field. This validation handles both `--platform value` and `--platform=value` formats and prevents conflicts when `platform` is specified in both locations.

**Sources:** [src/swerex/deployment/config.py:23-92](), [tests/test_docker_deployment.py:32-46]()

### ModalDeploymentConfig

Configures serverless execution on Modal's sandbox infrastructure.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["modal"]` | `"modal"` | Discriminator field |
| `image` | `str \| PurePath` | `"python:3.11"` | Image specification or path |
| `startup_timeout` | `float` | `180.0` | Seconds to wait for runtime startup |
| `runtime_timeout` | `float` | `60.0` | Default timeout for runtime requests |
| `deployment_timeout` | `float` | `3600.0` | Maximum deployment lifetime in seconds |
| `modal_sandbox_kwargs` | `dict[str, Any]` | `{}` | Additional arguments for `modal.Sandbox.create` |
| `install_pipx` | `bool` | `True` | Whether to install pipx for fallback installation |

**Sources:** [src/swerex/deployment/config.py:95-133]()

### FargateDeploymentConfig

Configures containerized execution on AWS Fargate using ECS.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["fargate"]` | `"fargate"` | Discriminator field |
| `image` | `str` | `"python:3.11"` | Container image name |
| `port` | `int` | `8880` | Port for server connection |
| `cluster_name` | `str` | `"swe-rex-cluster"` | ECS cluster name |
| `execution_role_prefix` | `str` | `"swe-rex-execution-role"` | Prefix for IAM execution role |
| `task_definition_prefix` | `str` | `"swe-rex-task"` | Prefix for ECS task definition |
| `log_group` | `str \| None` | `"/ecs/swe-rex-deployment"` | CloudWatch log group |
| `security_group_prefix` | `str` | `"swe-rex-deployment-sg"` | Prefix for security group |
| `fargate_args` | `dict[str, str]` | `{}` | Additional Fargate-specific arguments |
| `container_timeout` | `float` | `900.0` (15 minutes) | Maximum container lifetime |
| `runtime_timeout` | `float` | `60.0` | Default timeout for runtime requests |

**Sources:** [src/swerex/deployment/config.py:135-158]()

### RemoteDeploymentConfig

Configures connection to a pre-existing remote SWE-ReX server.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["remote"]` | `"remote"` | Discriminator field |
| `auth_token` | `str` | (required) | Authentication token for the server |
| `host` | `str` | `"http://127.0.0.1"` | Server hostname/IP |
| `port` | `int \| None` | `None` | Server port |
| `timeout` | `float` | `0.15` | Request timeout in seconds |

**Sources:** [src/swerex/deployment/config.py:160-182]()

### DaytonaDeploymentConfig

Configures execution in Daytona workspace environments.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `api_key` | `str` | `""` | Daytona API key for authentication |
| `target` | `str` | `"us"` | Daytona target region |
| `port` | `int` | `8000` | Port for SWE-ReX server |
| `container_timeout` | `float` | `900.0` (15 minutes) | Maximum container lifetime |
| `runtime_timeout` | `float` | `60.0` | Default timeout for runtime requests |
| `image` | `str` | `"python:3.11"` | Container image for sandbox |

**Sources:** [src/swerex/deployment/config.py:198-212]()

### DummyDeploymentConfig

Minimal configuration for testing purposes. Contains only the discriminator field.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `type` | `Literal["dummy"]` | `"dummy"` | Discriminator field |

**Sources:** [src/swerex/deployment/config.py:184-196]()

## DeploymentConfig Union Type

The `DeploymentConfig` type combines all individual configuration models into a discriminated union:

```python
DeploymentConfig = (
    LocalDeploymentConfig
    | DockerDeploymentConfig
    | ModalDeploymentConfig
    | FargateDeploymentConfig
    | RemoteDeploymentConfig
    | DummyDeploymentConfig
    | DaytonaDeploymentConfig
)
```

This union type enables:
1. **Type-safe polymorphism:** Functions can accept any deployment configuration while maintaining type safety
2. **Automatic deserialization:** Pydantic automatically routes JSON/dict data to the correct configuration class based on the `type` field
3. **Uniform API:** Client code can treat all deployment types uniformly

**Sources:** [src/swerex/deployment/config.py:214-223]()

## Factory Pattern Implementation

The diagram below illustrates how configuration models and the factory function work together:

```mermaid
sequenceDiagram
    participant Client
    participant Factory["get_deployment()"]
    participant Config["DeploymentConfig"]
    participant Specific["SpecificConfig"]
    participant Deployment["Deployment Class"]
    
    Client->>Factory: "get_deployment(config)"
    Factory->>Config: "config.get_deployment()"
    Config->>Specific: "Pydantic discriminates"
    Specific->>Specific: "Import deployment class"
    Specific->>Deployment: "Class.from_config(self)"
    Deployment-->>Client: "AbstractDeployment instance"
```

The module-level `get_deployment()` function provides a convenience wrapper around the config's `get_deployment()` method:

```python
def get_deployment(config: DeploymentConfig) -> AbstractDeployment:
    return config.get_deployment()
```

This function delegates to the configuration instance, which calls the appropriate deployment class's `from_config()` classmethod. The lazy import pattern (importing the deployment class inside `get_deployment()`) prevents circular dependencies and reduces startup time.

**Sources:** [src/swerex/deployment/config.py:226-230]()

## Configuration Serialization

The following diagram shows how the discriminator field enables serialization and deserialization:

```mermaid
graph LR
    subgraph "Serialization"
        ConfigObj["DockerDeploymentConfig<br/>image='python:3.11'<br/>port=8000<br/>type='docker'"]
        JSON["'{<br/>  type: docker,<br/>  image: python:3.11,<br/>  port: 8000<br/>}'"]
        ConfigObj -->|"model_dump_json()"| JSON
    end
    
    subgraph "Deserialization"
        JSON2["'{<br/>  type: docker,<br/>  image: python:3.11,<br/>  port: 8000<br/>}'"]
        Union["DeploymentConfig"]
        Routed["DockerDeploymentConfig"]
        JSON2 -->|"Pydantic reads 'type' field"| Union
        Union -->|"Routes to correct class"| Routed
    end
```

Pydantic automatically handles serialization and deserialization of the discriminated union:

- **Serialization:** `config.model_dump()` or `config.model_dump_json()` includes the `type` field
- **Deserialization:** When parsing JSON/dict into `DeploymentConfig`, Pydantic reads the `type` field and routes to the correct configuration class
- **Validation:** If the `type` field contains an invalid value, Pydantic raises a validation error

This enables configurations to be stored in files, passed over HTTP, or used in CLIs while maintaining type safety.

**Sources:** [src/swerex/deployment/config.py:1-230]()

## Usage Examples

### Creating a Configuration from Code

```python
from swerex.deployment.config import DockerDeploymentConfig

config = DockerDeploymentConfig(
    image="python:3.11",
    port=8000,
    platform="linux/amd64"
)
deployment = config.get_deployment()
```

### Loading Configuration from JSON

```python
import json
from pydantic import TypeAdapter
from swerex.deployment.config import DeploymentConfig

json_str = '{"type": "docker", "image": "python:3.11", "port": 8000}'
config = TypeAdapter(DeploymentConfig).validate_json(json_str)
# config is automatically a DockerDeploymentConfig instance
```

### Using the Factory Function

```python
from swerex.deployment.config import get_deployment, ModalDeploymentConfig

config = ModalDeploymentConfig(runtime_timeout=120.0)
deployment = get_deployment(config)
```

**Sources:** [src/swerex/deployment/config.py:9-230]()

## Configuration Field Types

The following table summarizes common field types across configuration models:

| Field Type | Models | Purpose |
|------------|--------|---------|
| `str` (image) | Docker, Modal, Fargate, Daytona | Container/sandbox image specification |
| `int` (port) | Docker, Fargate, Remote, Daytona | Network port for server connection |
| `float` (timeout) | All except Local | Various timeout parameters |
| `dict` (kwargs) | Modal, Fargate | Platform-specific configuration |
| `bool` (flags) | Docker, Modal | Boolean feature flags |
| `Literal` (enums) | Docker (pull, container_runtime) | Enumerated options |
| `str \| None` (optional) | Multiple | Optional configuration parameters |

**Sources:** [src/swerex/deployment/config.py:23-212]()