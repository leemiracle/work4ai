<!-- source: DeepWiki mcp.deepwiki.com · repo sinaptik-ai/pandas-ai · page 6 Configuration and Error Handling · fetched 2026-11-19 -->

# Configuration and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pandasai/exceptions.py](pandasai/exceptions.py)
- [pandasai/llm/__init__.py](pandasai/llm/__init__.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page covers PandasAI's configuration management system and comprehensive error handling mechanisms. The configuration system manages global settings, agent-specific configuration, API key management, and system defaults. The error handling system provides detailed exception types for different failure scenarios, enabling robust error recovery and debugging.

For information about agent state management beyond configuration, see [Agent System](#3.2). For LLM-specific configuration details, see [LLM Integration](#3.3).

## System Overview

PandasAI implements a dual-layer system for configuration management and error handling. The configuration layer manages runtime settings and component initialization, while the exception system provides detailed error categorization and recovery mechanisms.

### Configuration and Error Handling Architecture

```mermaid
graph TD
    subgraph "Configuration Layer"
        ConfigManager["ConfigManager<br/>Global Singleton"]
        Config["Config<br/>Pydantic Model"]
        APIKeyManager["APIKeyManager<br/>PANDASAI_API_KEY"]
        FileManager["DefaultFileManager<br/>File Operations"]
    end
    
    subgraph "Error Handling Layer"
        BaseExceptions["Core Exceptions<br/>InvalidRequestError<br/>APIKeyNotFoundError<br/>LLMNotFoundError"]
        SecurityExceptions["Security Exceptions<br/>BadImportError<br/>MaliciousQueryError<br/>MaliciousCodeGenerated"]
        ExecutionExceptions["Execution Exceptions<br/>NoCodeFoundError<br/>CodeExecutionError<br/>ExecuteSQLQueryNotUsed"]
        DataExceptions["Data Exceptions<br/>InvalidDataSourceType<br/>DatasetNotFound<br/>LazyLoadError"]
    end
    
    subgraph "Integration Points"
        AgentState["AgentState<br/>_config property"]
        Pipeline["Pipeline Execution<br/>Error Recovery"]
        LLMLayer["LLM Integration<br/>UnsupportedModelError"]
    end
    
    ConfigManager --> Config
    Config --> APIKeyManager
    Config --> FileManager
    
    AgentState --> ConfigManager
    Pipeline --> BaseExceptions
    Pipeline --> SecurityExceptions
    Pipeline --> ExecutionExceptions
    LLMLayer --> BaseExceptions
    
    BaseExceptions --> Pipeline
    SecurityExceptions --> Pipeline
    ExecutionExceptions --> Pipeline
    DataExceptions --> Pipeline
```

Sources: [pandasai/config.py:11-79](), [pandasai/exceptions.py:1-293](), [pandasai/agent/state.py:23-129]()

## Configuration Management

The configuration system uses a layered approach with global defaults that can be overridden at the agent level. The system automatically handles LLM initialization and API key management.

### Configuration Hierarchy

```mermaid
graph TD
    subgraph "Environment Integration"
        EnvVars["PANDASAI_API_KEY<br/>Environment Variable"]
        PyProject["pyproject.toml<br/>pai CLI Script"]
    end
    
    subgraph "Core Configuration"
        ConfigManager["ConfigManager<br/>_config: Config"]
        Config["Config<br/>save_logs: bool<br/>verbose: bool<br/>max_retries: int<br/>llm: Optional[LLM]"]
        APIKeyManager["APIKeyManager<br/>_api_key: Optional[str]"]
    end
    
    subgraph "Agent Integration"
        AgentState["AgentState<br/>_config: Optional[Config]"]
        ConfigProperty["config property<br/>Dynamic Resolution"]
    end
    
    EnvVars --> APIKeyManager
    PyProject --> CLICommand["pai CLI Command"]
    APIKeyManager --> ConfigManager
    ConfigManager --> Config
    AgentState --> ConfigProperty
    ConfigProperty --> Config
    ConfigManager -.->|"Fallback"| ConfigProperty
```

Sources: [pandasai/config.py:11-79](), [pandasai/agent/state.py:111-121](), [pyproject.toml:48-49]()

### Core Configuration Classes

The configuration system is built around three primary classes that manage different aspects of system behavior and initialization.

```mermaid
classDiagram
    class Config {
        +save_logs: bool = True
        +verbose: bool = False  
        +max_retries: int = 3
        +llm: Optional[LLM] = None
        +file_manager: FileManager
        +from_dict(config_dict: Dict) Config
    }
    
    class ConfigManager {
        -_config: Config
        +set(config_dict: Dict) None
        +get() Config
        +update(config_dict: Dict) None
        +validate_llm() None
    }
    
    class APIKeyManager {
        -_api_key: Optional[str]
        +set(api_key: str) None
        +get() Optional[str]
    }
    
    Config --> DefaultFileManager
    Config --> LLM
    ConfigManager --> Config
    APIKeyManager --> ConfigManager : "triggers validate_llm()"
```

| Configuration Field | Type | Default | Error Scenarios |
|---------------------|------|---------|-----------------|
| `save_logs` | `bool` | `True` | File permission errors |
| `verbose` | `bool` | `False` | Output redirection issues |
| `max_retries` | `int` | `3` | `InvalidConfigError` if < 0 |
| `llm` | `Optional[LLM]` | `None` | `LLMNotFoundError`, `UnsupportedModelError` |
| `file_manager` | `FileManager` | `DefaultFileManager()` | `InvalidWorkspacePathError` |

Sources: [pandasai/config.py:11-23](), [pandasai/config.py:25-66](), [pandasai/config.py:68-79](), [pandasai/exceptions.py:28-34](), [pandasai/exceptions.py:64-78](), [pandasai/exceptions.py:149-154]()

### Global Configuration Management

The `ConfigManager` implements a singleton pattern for global state management with automatic LLM initialization and error handling.

#### Configuration Lifecycle with Error Handling

```mermaid
sequenceDiagram
    participant Client
    participant ConfigManager
    participant Config
    participant BambooLLM
    participant Environment
    participant Exceptions
    
    Client->>ConfigManager: "set(config_dict)"
    ConfigManager->>Config: "from_dict(config_dict)"
    
    alt Invalid config format
        Config->>Exceptions: "raise InvalidConfigError"
        Exceptions-->>Client: "Configuration validation failed"
    else Valid config
        Config-->>ConfigManager: "Config instance"
        ConfigManager->>ConfigManager: "validate_llm()"
        ConfigManager->>Environment: "check PANDASAI_API_KEY"
        Environment-->>ConfigManager: "api_key or None"
        
        alt API key exists and llm is None
            ConfigManager->>BambooLLM: "initialize()"
            alt LLM initialization fails
                BambooLLM->>Exceptions: "raise APIKeyNotFoundError"
                Exceptions-->>Client: "API key validation failed"
            else Success
                BambooLLM-->>ConfigManager: "LLM instance"
            end
        else No API key or LLM exists
            alt No LLM available when needed
                ConfigManager->>Exceptions: "raise LLMNotFoundError"
                Exceptions-->>Client: "No LLM configured"
            end
        end
    end
    
    Client->>ConfigManager: "get()"
    ConfigManager-->>Client: "Config instance"
```

Sources: [pandasai/config.py:30-55](), [pandasai/config.py:57-66](), [pandasai/exceptions.py:19-25](), [pandasai/exceptions.py:28-34](), [pandasai/exceptions.py:149-154]()

### Agent-Level Configuration

The `AgentState` class manages agent-specific configuration with fallback to global settings and comprehensive error handling during initialization.

#### Agent Configuration Resolution with Error Handling

```mermaid
graph TD
    subgraph "AgentState Configuration Flow"
        AgentInit["AgentState.initialize()"]
        GetConfig["_get_config()"]
        CheckParam{"config parameter provided?"}
        UseGlobal["Use ConfigManager.get()"]
        ValidateDict{"Is dict?"}
        CheckAPIKey{"PANDASAI_API_KEY exists?"}
        AddBamboo["Add BambooLLM to dict"]
        CreateConfig["Config(**dict)"]
        HandleError["InvalidConfigError<br/>APIKeyNotFoundError"]
        ReturnConfig["Return Config instance"]
    end
    
    subgraph "Error Scenarios"
        ConfigError["InvalidConfigError"]
        APIError["APIKeyNotFoundError"] 
        LLMError["LLMNotFoundError"]
        WorkspaceError["InvalidWorkspacePathError"]
    end
    
    AgentInit --> GetConfig
    GetConfig --> CheckParam
    CheckParam -->|No| UseGlobal
    CheckParam -->|Yes| ValidateDict
    ValidateDict -->|No| ReturnConfig
    ValidateDict -->|Yes| CheckAPIKey
    CheckAPIKey -->|Yes| AddBamboo
    CheckAPIKey -->|No| CreateConfig
    AddBamboo --> CreateConfig
    CreateConfig --> ReturnConfig
    UseGlobal --> ReturnConfig
    
    CreateConfig -.->|"On failure"| HandleError
    HandleError --> ConfigError
    HandleError --> APIError
    HandleError --> LLMError
    HandleError --> WorkspaceError
```

Sources: [pandasai/agent/state.py:72-82](), [pandasai/agent/state.py:111-121](), [pandasai/exceptions.py:149-154](), [pandasai/exceptions.py:19-25](), [pandasai/exceptions.py:140-146]()

### API Key Management

The `APIKeyManager` handles secure API key storage with environment variable integration and comprehensive error handling for authentication scenarios.

#### API Key Operations with Error Handling

```mermaid
stateDiagram-v2
    [*] --> NoKey : "Initial State"
    NoKey --> KeySet : "set(api_key)"
    NoKey --> APIKeyError : "get() with no key"
    KeySet --> KeyRetrieved : "get()"
    KeyRetrieved --> KeySet : "set(new_key)"
    APIKeyError --> [*] : "PandasAIApiKeyError"
    
    state KeySet {
        [*] --> SetEnvVar : "PANDASAI_API_KEY"
        SetEnvVar --> SetInstanceVar : "_api_key"
        SetInstanceVar --> TriggerValidation : "ConfigManager.validate_llm()"
        TriggerValidation --> [*]
    }
    
    state KeyRetrieved {
        [*] --> CheckEnvVar : "os.environ.get()"
        CheckEnvVar --> ReturnKey : "if exists"
        CheckEnvVar --> ReturnInstance : "fallback to _api_key"
        ReturnKey --> [*]
        ReturnInstance --> [*]
    }
```

The `APIKeyManager` integrates with multiple error types for robust authentication handling:

| Error Type | Trigger Condition | Recovery Strategy |
|------------|-------------------|-------------------|
| `PandasAIApiKeyError` | Missing API key for remote services | Set `PANDASAI_API_KEY` environment variable |
| `APIKeyNotFoundError` | Invalid or expired API key | Re-authenticate with valid credentials |
| `PandasAIApiCallError` | API request failures | Retry with backoff or check network connectivity |

Sources: [pandasai/config.py:68-79](), [pandasai/exceptions.py:205-212](), [pandasai/exceptions.py:19-25](), [pandasai/exceptions.py:215-220]()

## Configuration Integration Points

### File Management Configuration

The configuration system integrates with the file management layer through the `file_manager` field, which defaults to `DefaultFileManager()`.

### Logger Integration

Agent initialization uses configuration values to set up logging behavior:

```mermaid
graph LR
    Config["Config<br/>save_logs, verbose"] --> Logger["Logger<br/>Initialization"]
    AgentState["AgentState"] --> Logger
    Logger --> FileSystem["File System<br/>Log Output"]
```

Sources: [pandasai/agent/state.py:61-63]()

### Chart Directory Configuration

The system automatically creates required directories during agent initialization, with the default chart directory managed through constants.

```mermaid
flowchart TD
    Configure["AgentState._configure()"]
    CreateFolder["Folder.create(DEFAULT_CHART_DIRECTORY)"]
    CheckExists{"Directory exists?"}
    CreateDir["Create directory with permissions"]
    Continue["Continue initialization"]
    
    Configure --> CreateFolder
    CreateFolder --> CheckExists
    CheckExists -->|No| CreateDir
    CheckExists -->|Yes| Continue
    CreateDir --> Continue
```

Sources: [pandasai/agent/state.py:67-70](), [pandasai/helpers/folder.py:15-27]()

## Configuration Validation and Error Handling

### Validation Flow

The configuration system includes validation logic that ensures proper initialization of required components, particularly LLM instances.

### Error Handling

Configuration errors are handled through:
- Pydantic validation for type checking
- Environment variable fallbacks
- Automatic component initialization
- Graceful degradation when optional components are unavailable

Sources: [pandasai/config.py:11-79](), [pandasai/agent/state.py:72-86]()

---

