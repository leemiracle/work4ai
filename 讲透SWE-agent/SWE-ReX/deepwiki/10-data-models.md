<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 10 Data Models · fetched 2026-12-02 -->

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

