<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 7 Exception Handling · fetched 2026-12-02 -->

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

