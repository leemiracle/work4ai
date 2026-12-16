<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 2 Architecture · fetched 2026-12-02 -->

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

