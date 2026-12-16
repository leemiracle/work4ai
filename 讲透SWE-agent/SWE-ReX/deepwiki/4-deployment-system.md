<!-- source: DeepWiki mcp.deepwiki.com · repo SWE-agent/SWE-ReX · page 4 Deployment System · fetched 2026-12-02 -->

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

