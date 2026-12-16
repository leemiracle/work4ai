<!-- source: DeepWiki mcp.deepwiki.com · repo yoheinakajima/babyagi · page 2 Core Framework · fetched 2026-11-19 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [babyagi/functionz/core/execution.py](babyagi/functionz/core/execution.py)
- [babyagi/functionz/packs/default/default_functions.py](babyagi/functionz/packs/default/default_functions.py)

</details>



The Core Framework (known as "functionz") serves as the foundational architecture of the BabyAGI system, providing a comprehensive system for storing, managing, and executing Python functions. This framework enables BabyAGI to operate as a self-building autonomous agent by providing the essential infrastructure needed for function registration, dependency management, execution, and monitoring. This page explains the technical architecture and components of the Core Framework.

For specific details about using functions within the framework, see [Function Registration and Management](#2.1). For information about execution processes, see [Execution Engine](#2.3).

## System Architecture

The Core Framework is designed around a modular architecture that separates concerns while maintaining a cohesive system. The framework consists of six primary components that work together to provide the complete functionality.

### Core Framework Components

```mermaid
graph TD
    A["functionz Core Framework"] --> B["Function Registry"]
    A --> C["Execution Engine"]
    A --> D["Dependency Manager"]
    A --> E["Secret Key Manager"]
    A --> F["Logging System"]
    A --> G["Trigger System"]
    
    B --> B1["Function Storage<br>Metadata Management<br>Version Control"]
    C --> C1["Execution Environment<br>Code Evaluation<br>Parameter Validation"]
    D --> D1["Function Dependencies<br>External Package Resolution<br>Import Management"]
    E --> E1["Secure Storage<br>Secret Injection<br>Access Control"]
    F --> F1["Execution Tracking<br>Performance Metrics<br>Error Logging"]
    G --> G1["Event Registration<br>Automatic Execution<br>Recursion Protection"]
    
    classDef default width:200px;
    classDef subcomponent width:220px;
    class B,C,D,E,F,G default;
    class B1,C1,D1,E1,F1,G1 subcomponent;
```

Sources: [babyagi/functionz/core/execution.py](), [README.md:15-16]()

## Function Execution Flow

The following diagram illustrates the complete lifecycle of function execution, from registration to completion, showing how the different components interact:

```mermaid
sequenceDiagram
    participant User
    participant Registry as "Function Registry"
    participant Executor as "FunctionExecutor"
    participant DependencyResolver as "Dependency Manager"
    participant SecretManager as "Secret Key Manager"
    participant Logger as "Logging System"
    participant TriggerSystem as "Trigger System"
    
    User->>Registry: Register function with @func.register_function()
    Registry->>Registry: Store function code & metadata
    
    User->>Executor: Execute function via func.execute_function()
    Executor->>Logger: Create execution log (started)
    Executor->>DependencyResolver: Resolve dependencies
    
    loop For each dependency
        DependencyResolver->>Registry: Get dependent function
        Registry->>DependencyResolver: Return function code & metadata
        DependencyResolver->>DependencyResolver: Execute dependency if needed
    end
    
    Executor->>SecretManager: Request required secret keys
    SecretManager->>Executor: Inject secret keys into local scope
    
    Executor->>Executor: Execute function code with exec()
    Executor->>Logger: Update log with result (success/error)
    
    Executor->>TriggerSystem: Check for triggered functions
    
    loop For each trigger
        TriggerSystem->>Executor: Execute triggered function
    end
    
    Executor->>User: Return function result
```

Sources: [babyagi/functionz/core/execution.py:54-148](), [babyagi/functionz/packs/default/default_functions.py:7-26]()

## Key Components

### Function Registry

The Function Registry manages the storage, versioning, and retrieval of functions. It provides a database abstraction for storing function code, metadata, dependencies, and version history.

The registry exposes several key functions:
- `register_function()`: Decorator for registering functions with metadata
- `add_function()`: Programmatically add functions to the registry
- `get_function()`: Retrieve function code and metadata
- `get_function_versions()`: Get all versions of a specific function
- `activate_function_version()`: Switch to a specific version of a function

Sources: [README.md:65-76](), [babyagi/functionz/packs/default/default_functions.py:28-59]()

### Execution Engine

The Execution Engine is responsible for running functions while handling their dependencies, secrets, and triggers. It is implemented in the `FunctionExecutor` class which manages:

1. Creating an isolated execution environment for each function
2. Resolving and loading dependencies before execution
3. Injecting required secret keys
4. Executing the function code
5. Logging execution details
6. Managing triggers

The engine handles parameters validation, error reporting, and performance tracking throughout the execution lifecycle.

Sources: [babyagi/functionz/core/execution.py:11-21](), [babyagi/functionz/core/execution.py:55-148]()

### Dependency Manager

The Dependency Manager resolves function dependencies before execution. It handles:

1. Function dependencies: Other registered functions that the current function relies on
2. External library dependencies: Python packages required by the function
3. Key dependencies: Secret keys needed for API authentication or other secure operations

The dependency resolution is recursive, ensuring all nested dependencies are properly loaded before function execution.

```mermaid
graph TD
    A["_resolve_dependencies()"] --> B["Resolve Imports"]
    A --> C["Resolve Function Dependencies"]
    
    B --> B1["Check if imports<br>already loaded"]
    B --> B2["Auto-install missing<br>external packages"]
    B --> B3["Import modules into<br>local scope"]
    
    C --> C1["Check if dependency<br>already resolved"]
    C --> C2["Get dependency code<br>from registry"]
    C --> C3["Recursively resolve<br>nested dependencies"]
    C --> C4["Execute dependency code<br>in local scope"]
    C --> C5["Wrap dependency function<br>for proper logging"]
```

Sources: [babyagi/functionz/core/execution.py:22-48](), [README.md:104-110]()

### Secret Key Manager

The Secret Key Manager handles the secure storage and injection of API keys and other sensitive information required by functions. It provides:

1. Secure storage of keys in the database
2. Methods to add and retrieve keys
3. Automatic injection of required keys into function execution environments
4. Validation of key dependencies before execution

All functions with `key_dependencies` specified can access these secrets during execution without exposing them in the function code.

Sources: [babyagi/functionz/packs/default/default_functions.py:75-80](), [babyagi/functionz/core/execution.py:152-162]()

### Logging System

The Logging System creates a comprehensive execution record for all functions, tracking:

1. Function name and version
2. Execution start and end times
3. Input parameters
4. Output results
5. Execution duration
6. Success/failure status
7. Error messages
8. Parent-child relationships between functions
9. Function triggers and their outcomes

This hierarchical logging system enables detailed tracing of function execution paths and aids in debugging.

Sources: [babyagi/functionz/core/execution.py:176-213](), [README.md:148-163]()

### Trigger System

The Trigger System allows functions to automatically execute other functions in response to specific events. Key features include:

1. Trigger registration: Connecting triggering and triggered functions
2. Automatic execution of triggered functions with appropriate parameters
3. Prevention of recursive trigger loops
4. Logging of trigger relationships

Triggers enable the creation of autonomous workflows where functions can initiate actions in response to certain conditions or outputs.

Sources: [babyagi/functionz/packs/default/default_functions.py:111-113](), [babyagi/functionz/core/execution.py:217-254](), [README.md:165-169]()

## Core Default Functions

The Core Framework includes a set of pre-loaded default functions that provide essential functionality:

| Function Name | Purpose | Description |
|---------------|---------|-------------|
| `execute_function_wrapper` | Function Execution | Wrapper that executes functions with proper logging |
| `add_new_function` | Function Management | Adds a new function to the system with provided code and metadata |
| `function_added_or_updated` | Event Handler | Triggered when a function is added or updated |
| `add_key_wrapper` | Secret Management | Adds a secret key to the database |
| `get_function_wrapper` | Function Retrieval | Gets a specific function from the database |
| `get_function_versions_wrapper` | Version Management | Gets all versions of a given function |
| `get_all_functions_wrapper` | Function Listing | Gets all registered functions |
| `activate_function_version_wrapper` | Version Control | Activates a specific version of a function |
| `display_functions_wrapper` | Function Display | Displays all registered functions and their metadata |
| `get_logs_wrapper` | Log Retrieval | Gets logs for specific functions with filtering options |
| `add_trigger_wrapper` | Trigger Management | Adds a trigger relationship between functions |
| `get_all_secret_keys` | Secret Listing | Retrieves all stored secret keys |

Sources: [babyagi/functionz/packs/default/default_functions.py:7-123]()

## Integration with the Broader System

The Core Framework provides the foundation for all other BabyAGI components. It enables:

1. **AI Function Generation**: By providing the infrastructure to store and execute AI-generated functions (see [AI Components](#3))
2. **Agent Execution**: Supporting the execution of agent logic that can reason about and use functions (see [Agents](#4))
3. **Web Interface**: Providing the backend capabilities for the dashboard and API (see [Web Interface](#5))

```mermaid
graph TD
    A["Core Framework"] --> B["AI Components"]
    A --> C["Agents"]
    A --> D["Web Interface"]
    
    B --> B1["Function Generation"]
    B --> B2["AI Utilities"]
    B --> B3["API Integration"]
    
    C --> C1["ReAct Agent"]
    C --> C2["Function Selection Agent"]
    C --> C3["Self-Building Agent"]
    
    D --> D1["Dashboard"]
    D --> D2["API"]
    D --> D3["Visualization"]
    
    A -.-> E["Function Storage & Execution"]
    B1 -.-> E
    C1 -.-> E
    D1 -.-> E
```

Sources: [README.md:11-15]()

In summary, the Core Framework provides the essential infrastructure that enables BabyAGI to function as a self-building autonomous agent by managing function registration, storage, execution, and monitoring through a well-integrated set of components that work together seamlessly.

---

