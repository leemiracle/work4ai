<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 3 Runtime System · fetched 2026-12-02 -->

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

