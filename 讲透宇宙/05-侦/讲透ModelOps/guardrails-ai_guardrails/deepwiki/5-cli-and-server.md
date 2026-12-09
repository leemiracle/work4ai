<!-- source: DeepWiki mcp.deepwiki.com · repo guardrails-ai/guardrails · page 5 CLI and Server · fetched 2026-11-28 -->

# CLI and Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [guardrails/classes/__init__.py](guardrails/classes/__init__.py)
- [guardrails/classes/credentials.py](guardrails/classes/credentials.py)
- [guardrails/cli/configure.py](guardrails/cli/configure.py)
- [guardrails/cli/server/__init__.py](guardrails/cli/server/__init__.py)
- [guardrails/cli/server/hub_client.py](guardrails/cli/server/hub_client.py)
- [guardrails/cli/server/module_manifest.py](guardrails/cli/server/module_manifest.py)
- [guardrails/hub_token/token.py](guardrails/hub_token/token.py)
- [guardrails/remote_inference/remote_inference.py](guardrails/remote_inference/remote_inference.py)
- [tests/unit_tests/cli/test_configure.py](tests/unit_tests/cli/test_configure.py)

</details>



This document covers the command-line interface (CLI) and server deployment components of Guardrails. The CLI provides commands for configuration, validator management, and guard creation, while the server enables REST API access to Guardrails functionality.

For detailed reference of individual CLI commands, see [CLI Commands Reference](#5.1). For configuration file format and authentication details, see [Configuration and Authentication](#5.2). For server deployment patterns, see [Guardrails Server Deployment](#5.3).

## Purpose and Scope

The CLI and Server subsystems provide two of the three primary entry points into Guardrails (alongside the Python API). The CLI enables:
- Configuration management via `guardrails configure`
- Validator discovery and installation via `guardrails hub install/uninstall/list`
- Guard creation via `guardrails create`
- Server deployment via `guardrails start`

The server component wraps Guard execution in a Flask REST API, enabling language-agnostic access to validation functionality and OpenAI-compatible endpoints.

Sources: [README.md:56-206](), [guardrails/cli/configure.py:1-141]()

## System Architecture

```mermaid
graph TB
    subgraph "CLI Commands"
        ConfigureCmd["configure<br/>(cli/configure.py)"]
        CreateCmd["create<br/>(cli/create.py)"]
        HubInstallCmd["hub install<br/>(cli/hub/install.py)"]
        HubUninstallCmd["hub uninstall<br/>(cli/hub/uninstall.py)"]
        HubListCmd["hub list<br/>(cli/hub/list.py)"]
        ValidateCmd["validate<br/>(cli/validate.py)"]
        StartCmd["start<br/>(cli/start.py)"]
    end
    
    subgraph "Configuration Layer"
        GuardrailsRC[".guardrailsrc<br/>(home directory)"]
        RCClass["RC Class<br/>(classes/rc.py)"]
        SettingsSingleton["settings<br/>(settings.py)"]
    end
    
    subgraph "Hub Client"
        HubClient["Hub API Client<br/>(cli/server/hub_client.py)"]
        TokenValidator["JWT Token Validator<br/>(hub_token/token.py)"]
        ManifestFetcher["fetch_module_manifest()<br/>(cli/server/hub_client.py:80-88)"]
    end
    
    subgraph "Server Components"
        FlaskServer["Flask Application<br/>(cli/server/start.py)"]
        GuardEndpoints["Guard Endpoints<br/>/validate, /guards/{name}/openai/v1/"]
    end
    
    subgraph "Core System"
        Guard["Guard<br/>(guard.py)"]
        ValidatorRegistry["Validator Registry<br/>(hub/__init__.py)"]
    end
    
    ConfigureCmd --> GuardrailsRC
    ConfigureCmd --> HubClient
    GuardrailsRC --> RCClass
    RCClass --> SettingsSingleton
    
    HubInstallCmd --> HubClient
    HubUninstallCmd --> HubClient
    HubListCmd --> ValidatorRegistry
    
    HubClient --> TokenValidator
    HubClient --> ManifestFetcher
    TokenValidator --> RCClass
    
    StartCmd --> FlaskServer
    FlaskServer --> GuardEndpoints
    GuardEndpoints --> Guard
    
    CreateCmd --> Guard
    ValidateCmd --> Guard
    
    Guard --> ValidatorRegistry
```

**CLI and Server Architecture Overview**

This diagram illustrates the primary entry points and their relationships. CLI commands in [guardrails/cli/]() interact with the configuration layer via the RC class, the Hub client for validator management, and the core Guard system for validation. The server wraps Guard execution in Flask endpoints.

Sources: [README.md:56-206](), [guardrails/cli/configure.py:1-141](), [guardrails/cli/server/hub_client.py:1-208]()

## CLI Command Structure

The CLI is built using Typer and provides the following command hierarchy:

| Command | Subcommands | Purpose | Implementation |
|---------|-------------|---------|----------------|
| `configure` | - | Set up credentials and preferences | [guardrails/cli/configure.py:57-141]() |
| `create` | - | Generate Guard configurations | CLI commands (not in provided files) |
| `hub` | `install`, `uninstall`, `list` | Manage Hub validators | [guardrails/cli/hub/]() |
| `validate` | - | Run validation on input data | CLI commands (not in provided files) |
| `start` | - | Launch Guardrails server | CLI commands (not in provided files) |

### Configure Command Flow

```mermaid
sequenceDiagram
    participant User
    participant ConfigureCLI["configure.py<br/>configure()"]
    participant SaveConfig["save_configuration_file()"]
    participant GuardrailsRC[".guardrailsrc"]
    participant HubClient["hub_client.py<br/>get_auth()"]
    participant HubAPI["Hub API Server"]
    participant Settings["settings singleton"]
    
    User->>ConfigureCLI: "guardrails configure"
    ConfigureCLI->>User: "Prompt for enable_metrics"
    User->>ConfigureCLI: "y/n"
    ConfigureCLI->>User: "Prompt for token"
    User->>ConfigureCLI: "API key"
    ConfigureCLI->>User: "Prompt for remote_inferencing"
    User->>ConfigureCLI: "y/n"
    
    ConfigureCLI->>SaveConfig: "save_configuration_file(token, metrics, remote)"
    SaveConfig->>GuardrailsRC: "Write config lines"
    Note over GuardrailsRC: "id=uuid<br/>token=...<br/>enable_metrics=...<br/>use_remote_inferencing=..."
    SaveConfig->>Settings: "settings._initialize()"
    
    alt Token provided
        ConfigureCLI->>HubClient: "get_auth()"
        HubClient->>HubAPI: "GET /auth with token"
        HubAPI-->>HubClient: "Authentication response"
        HubClient-->>ConfigureCLI: "Success/Failure"
        ConfigureCLI->>User: "Login successful" or "AuthenticationError"
    else No token
        ConfigureCLI->>User: "No token provided. Skipping authentication."
    end
```

**Configure Command Execution Flow**

This sequence shows how `guardrails configure` collects user input, persists configuration to `.guardrailsrc`, and validates credentials with the Hub API. The command supports `--clear-token` to remove existing tokens and `--enable-metrics/--disable-metrics` flags.

Sources: [guardrails/cli/configure.py:57-141](), [tests/unit_tests/cli/test_configure.py:1-103]()

## Configuration File Structure

The `.guardrailsrc` file is written to the user's home directory and contains:

```
id=<uuid>
token=<jwt_token>
enable_metrics=<true|false>
use_remote_inferencing=<true|false>
```

### Configuration File Management

The [save_configuration_file()]() function at [guardrails/cli/configure.py:22-47]() handles file creation:

1. Resolves home directory via `expanduser("~")`
2. Constructs path: `~/.guardrailsrc`
3. Generates UUID for anonymous user identification
4. Writes configuration key-value pairs
5. Calls `settings._initialize()` to reload settings

Default values:
- `token`: Empty string (`DEFAULT_TOKEN` at [guardrails/cli/configure.py:17]())
- `enable_metrics`: `True` (`DEFAULT_ENABLE_METRICS` at [guardrails/cli/configure.py:18]())
- `use_remote_inferencing`: `True` (`DEFAULT_USE_REMOTE_INFERENCING` at [guardrails/cli/configure.py:19]())

Sources: [guardrails/cli/configure.py:22-47](), [tests/unit_tests/cli/test_configure.py:63-103]()

### RC Class Loading

The `RC` class in [guardrails/classes/rc.py]() manages configuration access:

```mermaid
graph LR
    subgraph "Configuration Sources"
        FileSystem[".guardrailsrc file"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "RC Class Methods"
        Exists["RC.exists()<br/>Check if .guardrailsrc exists"]
        Load["RC.load(logger)<br/>Parse file into RC instance"]
    end
    
    subgraph "RC Instance Fields"
        ID["id: Optional[str]"]
        Token["token: Optional[str]"]
        Metrics["enable_metrics: Optional[bool]"]
        RemoteInf["use_remote_inferencing: Optional[bool]"]
    end
    
    subgraph "Consumers"
        Settings["settings.rc<br/>Global singleton"]
        HubClient["Hub client<br/>Authentication"]
        RemoteInference["Remote inference<br/>Feature flag"]
    end
    
    FileSystem --> Load
    Load --> ID
    Load --> Token
    Load --> Metrics
    Load --> RemoteInf
    
    Exists --> Load
    
    ID --> Settings
    Token --> Settings
    Metrics --> Settings
    RemoteInf --> Settings
    
    Settings --> HubClient
    Settings --> RemoteInference
```

**RC Class Configuration Flow**

The RC class provides a type-safe interface to `.guardrailsrc` configuration. The deprecated `Credentials` class at [guardrails/classes/credentials.py:12-46]() wraps RC for backward compatibility.

Sources: [guardrails/classes/rc.py](), [guardrails/classes/credentials.py:1-46](), [guardrails/classes/__init__.py:1-24]()

## Hub Authentication System

Authentication for Hub operations uses JWT tokens validated on both client and server sides.

### JWT Token Validation Flow

```mermaid
sequenceDiagram
    participant CLI["CLI Command"]
    participant GetToken["get_jwt_token(rc)"]
    participant JWTLib["jwt.decode()"]
    participant HubClient["Hub Client"]
    participant HubAPI["Hub API"]
    
    CLI->>GetToken: "Authenticate for Hub operation"
    GetToken->>GetToken: "token = rc.token"
    
    alt Token exists
        GetToken->>JWTLib: "jwt.decode(token, verify_exp=True)"
        
        alt Token expired
            JWTLib-->>GetToken: "ExpiredSignatureError"
            GetToken->>CLI: "raise ExpiredTokenError"
            Note over CLI: "TOKEN_EXPIRED_MESSAGE<br/>Please run guardrails configure"
        else Token invalid
            JWTLib-->>GetToken: "DecodeError"
            GetToken->>CLI: "raise InvalidTokenError"
            Note over CLI: "TOKEN_INVALID_MESSAGE"
        else Token valid
            JWTLib-->>GetToken: "Decoded payload"
            GetToken->>HubClient: "Return token"
            HubClient->>HubAPI: "Request with Authorization header"
            HubAPI-->>HubClient: "Response"
        end
    else No token
        GetToken->>HubClient: "Return None"
    end
```

**JWT Token Validation Sequence**

Token validation occurs in [get_jwt_token()]() at [guardrails/cli/server/hub_client.py:91-102]() and [guardrails/hub_token/token.py:40-51](). The function uses PyJWT to verify expiration without signature validation (signature is checked server-side).

Sources: [guardrails/cli/server/hub_client.py:91-102](), [guardrails/hub_token/token.py:1-52]()

### Hub API Client

The Hub client at [guardrails/cli/server/hub_client.py]() provides functions for Hub communication:

| Function | Purpose | Endpoint | Lines |
|----------|---------|----------|-------|
| `fetch()` | Generic HTTP GET with auth headers | Any | [52-78]() |
| `fetch_module_manifest()` | Retrieve validator manifest | `/validator/{namespace}/{name}/manifest` | [80-88]() |
| `fetch_module()` | Get complete validator manifest object | Calls `fetch_module_manifest()` | [105-109]() |
| `get_auth()` | Validate authentication | `/auth` | [165-179]() |
| `post_validator_submit()` | Submit validator to Hub | `/validator/submit` | [182-207]() |
| `fetch_template()` | Retrieve guard template | `/guard-templates/{namespace}/{name}` | [112-120]() |
| `get_guard_template()` | Get complete template with error handling | Calls `fetch_template()` | [124-139]() |
| `get_validator_manifest()` | Get validator manifest with error handling | Calls `fetch_module()` | [143-161]() |

All requests include headers:
- `Authorization: Bearer {token}` - JWT authentication
- `x-anonymous-user-id: {rc.id}` - Anonymous usage tracking
- `x-guardrails-version: {GUARDRAILS_VERSION}` - Version compatibility

The Hub service URL defaults to `https://hub.api.guardrailsai.com` but can be overridden via `GR_VALIDATOR_HUB_SERVICE` environment variable ([guardrails/cli/server/hub_client.py:27-29]()).

Sources: [guardrails/cli/server/hub_client.py:1-208]()

### Module Manifest Structure

Validator metadata is represented by the `ModuleManifest` dataclass at [guardrails/cli/server/module_manifest.py:40-71]():

```mermaid
classDiagram
    class ModuleManifest {
        +str id
        +str name
        +Contributor author
        +List~Contributor~ maintainers
        +Repository repository
        +str namespace
        +str package_name
        +str module_name
        +List~str~ exports
        +Optional~ModuleTags~ tags
        +Optional~bool~ requires_auth
        +Optional~str~ post_install
        +Optional~str~ index
        +List~ModelAuth~ required_model_auth
        +from_dict(data) ModuleManifest
    }
    
    class Contributor {
        +str name
        +str email
    }
    
    class Repository {
        +str url
        +Optional~str~ branch
    }
    
    class ModuleTags {
        +List~str~ content_type
        +List~str~ validation_category
        +List~str~ process_requirements
        +bool has_guardrails_endpoint
    }
    
    class ModelAuth {
        +str type
        +str name
        +Optional~str~ displayName
    }
    
    ModuleManifest --> Contributor
    ModuleManifest --> Repository
    ModuleManifest --> ModuleTags
    ModuleManifest --> ModelAuth
```

**Module Manifest Class Structure**

The manifest contains metadata needed for validator installation, including package name for pip installation, module name for imports, exports for validator class names, and authentication requirements.

Sources: [guardrails/cli/server/module_manifest.py:1-72]()

## Server Deployment

The Guardrails server provides REST API access to Guard functionality. Basic usage from [README.md:172-206]():

```bash
# Start development server
guardrails start --config=./config.py

# Server runs on http://localhost:8000 by default
```

### Server Integration Patterns

The server supports two primary integration patterns:

**1. Guardrails Client Pattern**

```python
import guardrails as gr

# Configure to use server
gr.settings.use_server = True

# Create guard by name (references server-side config)
guard = gr.Guard(name='two-word-guard')

# Validation runs on server
guard.validate('this is more than two words')
```

**2. OpenAI SDK Pattern**

```python
import openai

# Point OpenAI client to Guardrails server endpoint
openai.base_url = "http://localhost:8000/guards/two-word-guard/openai/v1/"
os.environ["OPENAI_API_KEY"] = "youropenaikey"

# Use standard OpenAI SDK calls
completion = openai.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "tell me about an apple"}],
)
```

The OpenAI-compatible endpoint allows Guardrails to intercept and validate LLM calls without modifying existing OpenAI SDK code.

Sources: [README.md:172-206]()

### Server Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        GRClient["Guardrails Client<br/>gr.settings.use_server = True"]
        OpenAIClient["OpenAI SDK Client<br/>base_url override"]
        DirectHTTP["Direct HTTP Client<br/>requests/curl"]
    end
    
    subgraph "Flask Server Layer"
        FlaskApp["Flask Application<br/>(cli/server/start.py)"]
        ValidateEndpoint["/validate<br/>POST"]
        GuardEndpoint["/guards/{name}<br/>GET, POST"]
        OpenAIEndpoint["/guards/{name}/openai/v1/*<br/>OpenAI-compatible"]
    end
    
    subgraph "Server-Side Execution"
        GuardFactory["Guard Factory<br/>Load from config"]
        GuardInstance["Guard Instance<br/>Server-managed state"]
        ValidationRunner["Validation Execution<br/>Same as local"]
    end
    
    subgraph "Configuration"
        ServerConfig["config.py<br/>Guard definitions"]
        RCFile[".guardrailsrc<br/>Credentials"]
    end
    
    GRClient --> ValidateEndpoint
    OpenAIClient --> OpenAIEndpoint
    DirectHTTP --> GuardEndpoint
    
    ValidateEndpoint --> GuardFactory
    GuardEndpoint --> GuardFactory
    OpenAIEndpoint --> GuardFactory
    
    GuardFactory --> ServerConfig
    GuardFactory --> RCFile
    GuardFactory --> GuardInstance
    
    GuardInstance --> ValidationRunner
```

**Server Deployment Architecture**

The server wraps Guard execution in Flask endpoints. Guards are defined in a configuration file and instantiated server-side. The server handles authentication, LLM calls, and validation, returning results to clients.

Sources: [README.md:172-206](), [guardrails/cli/server/__init__.py:1-2]()

## Error Handling and Messages

The CLI provides user-friendly error messages for common issues:

### Authentication Errors

**Token Expired:**
```
Your token has expired. Please run `guardrails configure` to update your token.
You can find a new token at https://hub.guardrailsai.com/keys
```
Source: [guardrails/cli/server/hub_client.py:19-21](), [guardrails/hub_token/token.py:10-12]()

**Token Invalid:**
```
Your token is invalid. Please run `guardrails configure` to update your token. 
The token is only required to install validators and run remote inference. 
It is not needed for local validation.
You can find a new token at https://hub.guardrailsai.com/keys
```
Source: [guardrails/cli/server/hub_client.py:22-25](), [guardrails/hub_token/token.py:13-15]()

### Configuration Error Handling

The `configure` command implements error handling at [guardrails/cli/configure.py:109-140]():

1. Wraps `save_configuration_file()` in try-except
2. Logs "Configuration saved" on success
3. Exits with code 1 on unexpected errors
4. Attempts authentication only if token provided
5. Catches `AuthenticationError` and logs without exit

Sources: [guardrails/cli/configure.py:109-141](), [guardrails/cli/server/hub_client.py:35-44]()

## Environment Variables

The CLI and server respect the following environment variables:

| Variable | Purpose | Default | Usage |
|----------|---------|---------|-------|
| `GR_VALIDATOR_HUB_SERVICE` | Hub API base URL | `https://hub.api.guardrailsai.com` | Override for testing/private hubs |
| `OPENAI_API_KEY` | OpenAI authentication | None | Passed through to LLM providers |

The Hub service URL is accessed at:
- [guardrails/cli/server/hub_client.py:27-29]()
- [guardrails/hub_token/token.py:35-37]()

Sources: [guardrails/cli/server/hub_client.py:27-29](), [guardrails/hub_token/token.py:35-37]()

## Remote Inference Settings

The `use_remote_inferencing` configuration flag controls whether validators execute locally or via Hub endpoints. The function [get_use_remote_inference()]() at [guardrails/remote_inference/remote_inference.py:6-25]() reads this setting from the RC instance:

- Returns `True` if explicitly enabled
- Returns `False` if explicitly disabled  
- Returns `None` if not configured
- Handles both string (`"true"`/`"false"`) and boolean values

Remote inference allows validators to execute on Guardrails Hub infrastructure rather than locally, useful for:
- Validators requiring GPU resources
- Validators with large model downloads
- Reducing local compute requirements

Sources: [guardrails/remote_inference/remote_inference.py:1-26](), [guardrails/cli/configure.py:70-76]()

## CLI Testing Patterns

The CLI test suite demonstrates testing approaches for command-line interfaces:

**Mocking Approach** ([tests/unit_tests/cli/test_configure.py:16-61]()):
- Patch `save_configuration_file()` to avoid filesystem I/O
- Patch `logger.info()` to verify output messages
- Patch `get_auth()` to avoid network calls
- Use `typer.prompt` patches for user input simulation
- Verify call counts and arguments with `assert_has_calls()`

**Test Runner Usage:**
```python
from guardrails.cli.guardrails import guardrails

result = runner.invoke(
    guardrails,
    ["configure"],
    input="y\n"  # Simulated user input
)
assert result.exit_code == 0
```

**File I/O Mocking** ([tests/unit_tests/cli/test_configure.py:63-103]()):
- Mock `expanduser()` to control home directory
- Mock `open()` with custom `MockFile` class
- Spy on `writelines()` to verify file contents
- Verify exact line format including line separators

Sources: [tests/unit_tests/cli/test_configure.py:1-103]()

---

