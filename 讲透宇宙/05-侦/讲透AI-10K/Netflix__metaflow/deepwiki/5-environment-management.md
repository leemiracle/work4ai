<!-- source: DeepWiki mcp.deepwiki.com · repo Netflix/metaflow · page 5 Environment Management · fetched 2026-11-19 -->

# Environment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metaflow/plugins/env_escape/client.py](metaflow/plugins/env_escape/client.py)
- [metaflow/plugins/env_escape/client_modules.py](metaflow/plugins/env_escape/client_modules.py)
- [metaflow/plugins/env_escape/configurations/emulate_test_lib/overrides.py](metaflow/plugins/env_escape/configurations/emulate_test_lib/overrides.py)
- [metaflow/plugins/env_escape/configurations/emulate_test_lib/server_mappings.py](metaflow/plugins/env_escape/configurations/emulate_test_lib/server_mappings.py)
- [metaflow/plugins/env_escape/configurations/test_lib_impl/test_lib.py](metaflow/plugins/env_escape/configurations/test_lib_impl/test_lib.py)
- [metaflow/plugins/env_escape/consts.py](metaflow/plugins/env_escape/consts.py)
- [metaflow/plugins/env_escape/exception_transferer.py](metaflow/plugins/env_escape/exception_transferer.py)
- [metaflow/plugins/env_escape/override_decorators.py](metaflow/plugins/env_escape/override_decorators.py)
- [metaflow/plugins/env_escape/server.py](metaflow/plugins/env_escape/server.py)
- [metaflow/plugins/env_escape/stub.py](metaflow/plugins/env_escape/stub.py)
- [metaflow/plugins/env_escape/utils.py](metaflow/plugins/env_escape/utils.py)
- [metaflow/plugins/pypi/bootstrap.py](metaflow/plugins/pypi/bootstrap.py)
- [metaflow/plugins/pypi/conda_environment.py](metaflow/plugins/pypi/conda_environment.py)
- [metaflow/plugins/pypi/micromamba.py](metaflow/plugins/pypi/micromamba.py)
- [metaflow/plugins/pypi/pip.py](metaflow/plugins/pypi/pip.py)
- [metaflow/plugins/pypi/pip_patcher/sitecustomize.py](metaflow/plugins/pypi/pip_patcher/sitecustomize.py)
- [metaflow/plugins/pypi/utils.py](metaflow/plugins/pypi/utils.py)
- [test/env_escape/example.py](test/env_escape/example.py)

</details>



Environment Management in Metaflow handles Python environments and dependencies for flow execution across different platforms. This system ensures that flows can run consistently whether executed locally, on Kubernetes, AWS Batch, or other compute environments by managing package dependencies, Python interpreters, and environment isolation.

For information about specific execution platforms that use these environments, see [Orchestration Platforms](#4). For details about the plugin system that enables environment extensibility, see [Plugin System](#7).

## Environment Types and Architecture

Metaflow supports multiple environment management systems, each optimized for different use cases and package managers:

```mermaid
graph TB
    subgraph "Environment Types"
        CondaEnv["CondaEnvironment<br/>TYPE: conda"]
        PyPIEnv["PyPIEnvironment<br/>TYPE: pypi"] 
        UVEnv["UVEnvironment<br/>TYPE: uv"]
        EnvEscape["Environment Escape<br/>Inter-process communication"]
    end
    
    subgraph "Core Components"
        MetaflowEnv["MetaflowEnvironment<br/>Base class"]
        PluginRegistry["Plugin Registry<br/>ENVIRONMENTS"]
    end
    
    subgraph "Package Managers"
        Micromamba["Micromamba<br/>Fast conda solver"]
        Pip["Pip<br/>PyPI integration"]
        UV["UV<br/>Fast Python package manager"]
    end
    
    subgraph "Bootstrap Scripts"
        CondaBootstrap["conda/bootstrap.py"]
        UVBootstrap["uv/bootstrap.py"]
    end
    
    MetaflowEnv --> CondaEnv
    MetaflowEnv --> PyPIEnv
    MetaflowEnv --> UVEnv
    
    CondaEnv --> Micromamba
    PyPIEnv --> Pip
    UVEnv --> UV
    
    CondaEnv --> CondaBootstrap
    UVEnv --> UVBootstrap
    
    PluginRegistry --> CondaEnv
    PluginRegistry --> PyPIEnv
    PluginRegistry --> UVEnv
```

Sources: [metaflow/plugins/__init__.py:75-80](), [metaflow/plugins/pypi/conda_environment.py:33-50](), [metaflow/plugins/uv/uv_environment.py:12-18]()

## Environment Lifecycle

The environment management system follows a consistent lifecycle across all environment types:

```mermaid
graph LR
    subgraph "Flow Definition"
        FlowSpec["FlowSpec"]
        Decorators["@conda/@pypi/@uv decorators"]
    end
    
    subgraph "Environment Lifecycle"
        Validate["validate_environment()"]
        Init["init_environment()"]
        Bootstrap["bootstrap_commands()"]
        Execute["executable()"]
    end
    
    subgraph "Remote Execution"
        Package["add_to_package()"]
        Deploy["Remote Bootstrap"]
        Run["Task Execution"]
    end
    
    FlowSpec --> Decorators
    Decorators --> Validate
    Validate --> Init
    Init --> Package
    Package --> Deploy
    Deploy --> Bootstrap
    Bootstrap --> Execute
    Execute --> Run
```

Each environment implements the `MetaflowEnvironment` interface with these key methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `validate_environment()` | Initialize package managers and validate configuration | [conda_environment.py:51-78]() |
| `init_environment()` | Solve dependencies and create local environments | [conda_environment.py:80-297]() |
| `executable()` | Return Python executable path for step execution | [conda_environment.py:299-311]() |
| `bootstrap_commands()` | Generate shell commands for remote environment setup | [conda_environment.py:484-506]() |
| `add_to_package()` | Include environment metadata in deployment package | [conda_environment.py:474-482]() |

Sources: [metaflow/metaflow_environment.py](), [metaflow/plugins/pypi/conda_environment.py:33-552]()

## Package Resolution and Caching

The Conda environment system uses an optimized approach for package resolution and caching:

```mermaid
graph TB
    subgraph "Dependency Resolution"
        UserSpecs["User Package Specs<br/>@conda(packages={...})"]
        PinnedLibs["get_pinned_conda_libs()<br/>Metaflow dependencies"]
        Solver["Micromamba.solve()<br/>Dependency resolution"]
    end
    
    subgraph "Package Management"
        CondaPkgs["Conda Packages<br/>conda_platform()"]
        PyPIPkgs["PyPI Packages<br/>pip_tags()"]
        CrossPlatform["Cross-platform<br/>Target vs Local"]
    end
    
    subgraph "Caching Strategy"
        LocalCache["Local Environment Cache<br/>~/.metaflowconfig/micromamba"]
        RemoteCache["Remote Package Cache<br/>S3/Datastore"]
        Manifest["Environment Manifest<br/>MAGIC_FILE"]
    end
    
    UserSpecs --> Solver
    PinnedLibs --> Solver
    
    Solver --> CondaPkgs
    Solver --> PyPIPkgs
    
    CondaPkgs --> CrossPlatform
    PyPIPkgs --> CrossPlatform
    
    CrossPlatform --> LocalCache
    CrossPlatform --> RemoteCache
    CrossPlatform --> Manifest
```

The system supports cross-platform deployment by resolving packages for target platforms while creating environments only for the local platform. This enables flows developed on macOS to deploy to Linux-based compute environments.

Sources: [metaflow/plugins/pypi/conda_environment.py:89-446](), [metaflow/plugins/pypi/micromamba.py:91-142](), [metaflow/plugins/pypi/utils.py:27-112]()

## Bootstrap Process for Remote Execution

When flows execute on remote compute platforms, the bootstrap process sets up the required environment:

```mermaid
graph TB
    subgraph "Local Development"
        LocalFlow["Local Flow Execution"]
        PackageCreation["Code Package Creation"]
        ManifestGen["Environment Manifest<br/>MAGIC_FILE generation"]
    end
    
    subgraph "Remote Bootstrap"
        BootstrapPy["bootstrap.py execution"]
        ToolInstall["install_micromamba()<br/>install_uv()"]
        PkgDownload["download_packages()<br/>from datastore"]
        EnvCreate["create_environment()"]
    end
    
    subgraph "Execution Environment"
        PythonExec["Python Executable<br/>$MF_ARCH/{id}/bin/python"]
        TaskRun["Task Execution"]
    end
    
    LocalFlow --> PackageCreation
    PackageCreation --> ManifestGen
    ManifestGen --> BootstrapPy
    
    BootstrapPy --> ToolInstall
    ToolInstall --> PkgDownload
    PkgDownload --> EnvCreate
    EnvCreate --> PythonExec
    PythonExec --> TaskRun
```

The bootstrap scripts handle different environment types:

- **Conda/PyPI**: [metaflow/plugins/pypi/bootstrap.py]() - Downloads micromamba, creates conda environments, installs PyPI packages
- **UV**: [metaflow/plugins/uv/bootstrap.py]() - Downloads UV tool, syncs project dependencies from `pyproject.toml` and `uv.lock`

Sources: [metaflow/plugins/pypi/bootstrap.py:26-391](), [metaflow/plugins/uv/bootstrap.py:17-129]()

## Environment Escape System

The Environment Escape system enables inter-process communication between different Python environments, allowing code to access libraries from the host environment while running in an isolated environment:

```mermaid
graph LR
    subgraph "Client Environment"
        ClientPython["Isolated Python<br/>(e.g., Conda env)"]
        ClientStub["Client Stubs<br/>Proxy objects"]
        Trampolines["Trampoline Files<br/>module.py"]
    end
    
    subgraph "Communication"
        UnixSocket["Unix Socket<br/>IPC Channel"]
        DataTransfer["DataTransferer<br/>Pickle protocol"]
    end
    
    subgraph "Server Environment" 
        ServerPython["Host Python<br/>METAFLOW_ENV_ESCAPE_PY"]
        RealObjects["Real Objects<br/>Native libraries"]
        ServerMappings["server_mappings.py<br/>Export configuration"]
    end
    
    ClientPython --> Trampolines
    Trampolines --> ClientStub
    ClientStub --> UnixSocket
    UnixSocket --> DataTransfer
    DataTransfer --> ServerPython
    ServerPython --> RealObjects
    RealObjects --> ServerMappings
```

This system is particularly useful when the isolated environment lacks certain native dependencies or when accessing system-specific libraries that cannot be easily packaged.

Sources: [metaflow/plugins/env_escape/__init__.py:76-198](), [metaflow/plugins/env_escape/client.py:50-552](), [metaflow/plugins/env_escape/server.py:63-412]()

## Integration with Execution Platforms

Environment management integrates with various execution platforms through standardized interfaces:

| Platform | Environment Support | Bootstrap Method |
|----------|-------------------|------------------|
| Local (`NativeRuntime`) | All types | Direct Python execution |
| Kubernetes | Conda, PyPI, UV | `bootstrap_commands()` in init containers |
| AWS Batch | Conda, PyPI, UV | `bootstrap_commands()` in job definition |
| Step Functions | Conda, PyPI, UV | Bootstrap in Lambda/Batch tasks |
| Argo Workflows | Conda, PyPI, UV | Init container setup |

The `decospecs()` method ensures environment decorators are applied to all steps:

```python
def decospecs(self):
    # Apply conda decorator to manage the task execution lifecycle
    return ("conda",) + super().decospecs()
```

Sources: [metaflow/plugins/pypi/conda_environment.py:47-49](), [metaflow/plugins/uv/uv_environment.py:59-72]()

---

