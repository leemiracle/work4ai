<!-- source: DeepWiki mcp.deepwiki.com · repo vfsfitvnm/frida-il2cpp-bridge · page 4 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [cli/.npmignore](cli/.npmignore)
- [cli/src/__init__.py](cli/src/__init__.py)
- [cli/src/app.py](cli/src/app.py)
- [cli/src/utils/__init__.py](cli/src/utils/__init__.py)
- [cli/src/utils/app.py](cli/src/utils/app.py)
- [cli/tests/__init__.py](cli/tests/__init__.py)
- [package.json](package.json)

</details>



The Command-Line Interface (CLI) provides a Python wrapper around the core frida-il2cpp-bridge JavaScript module, offering convenient access to IL2CPP inspection and dumping functionality from the command line. The CLI extends Frida's standard tooling with IL2CPP-specific commands and options.

For information about the core JavaScript API that the CLI utilizes, see [Core Architecture](#3). For detailed API reference of the underlying IL2CPP bridge functionality, see [API Reference](#5).

## Architecture Overview

The CLI system is built as a Python application that wraps the core frida-il2cpp-bridge JavaScript module. It follows a command-based architecture where different operations (like `dump`) are implemented as separate command classes.

**CLI Application Architecture**

```mermaid
graph TB
    subgraph "Python CLI Layer"
        MAIN_PY["cli/main.py<br/>Entry Point"]
        APP_PY["FridaIl2CppBridgeApplication<br/>cli/src/app.py"]
        BASE_APP["Application<br/>cli/src/utils/app.py"]
        CMD_BASE["Command<br/>cli/src/utils/app.py"]
    end
    
    subgraph "Frida Integration"
        FRIDA_TOOLS["frida_tools.application<br/>ConsoleApplication"]
        FRIDA_SESSION["Frida Session<br/>Script Management"]
    end
    
    subgraph "Core Module Integration"
        DIST_INDEX["dist/index.js<br/>Main JS Module"]
        DIST_MAP["dist/index.js.map<br/>Source Maps"]
        AGENT_SRC["Command Agent Source<br/>Injected JavaScript"]
    end
    
    subgraph "Target Process"
        IL2CPP_APP["IL2CPP Application<br/>Unity Game/App"]
    end
    
    MAIN_PY --> APP_PY
    APP_PY --> BASE_APP
    BASE_APP --> FRIDA_TOOLS
    APP_PY --> CMD_BASE
    
    APP_PY --> FRIDA_SESSION
    FRIDA_SESSION --> DIST_INDEX
    FRIDA_SESSION --> DIST_MAP
    FRIDA_SESSION --> AGENT_SRC
    
    FRIDA_SESSION --> IL2CPP_APP
```

Sources: [cli/src/app.py:1-141](), [cli/src/utils/app.py:1-76](), [package.json:33-35]()

## Entry Point and Installation

The CLI is installed as an npm binary and can be invoked through npm's execution mechanisms. The entry point is defined in `package.json` and points to a Python script.

**CLI Entry Point Configuration**

```mermaid
graph LR
    NPM_BIN["package.json<br/>bin.frida-il2cpp-bridge"]
    MAIN_PY["cli/main.py<br/>Python Entry Point"]
    NPX_CMD["npx frida-il2cpp-bridge"]
    NPM_EXEC["npm exec frida-il2cpp-bridge"]
    
    NPM_BIN --> MAIN_PY
    NPX_CMD --> NPM_BIN
    NPM_EXEC --> NPM_BIN
```

The CLI can be invoked using either:
- `npx frida-il2cpp-bridge --help`
- `npm exec frida-il2cpp-bridge -- --help`

Sources: [package.json:33-35](), [README.md:30-40]()

## Command Architecture

The CLI uses a command pattern where different operations are implemented as separate command classes that inherit from `FridaIl2CppBridgeCommand`. Each command defines its own argument parser, agent source code, and message handlers.

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `Application` | Base application framework with argument parsing | [cli/src/utils/app.py:9-44]() |
| `Command` | Abstract base class for CLI commands | [cli/src/utils/app.py:45-76]() |
| `FridaIl2CppBridgeApplication` | Main CLI application extending Frida's ConsoleApplication | [cli/src/app.py:14-134]() |
| `FridaIl2CppBridgeCommand` | Base class for IL2CPP-specific commands | [cli/src/app.py:136-141]() |

**Command Registration and Execution Flow**

```mermaid
sequenceDiagram
    participant CLI as "CLI Entry Point"
    participant APP as "FridaIl2CppBridgeApplication"
    participant CMD as "Command Instance"
    participant FRIDA as "Frida Session"
    participant TARGET as "Target Process"
    
    CLI->>APP: Initialize with command classes
    APP->>APP: Parse arguments and options
    APP->>APP: Create Frida session
    APP->>CMD: Get agent_src property
    CMD->>APP: Return JavaScript code
    APP->>FRIDA: Create script with agent source
    FRIDA->>TARGET: Inject and execute script
    TARGET->>FRIDA: Send messages back
    FRIDA->>APP: Forward messages
    APP->>CMD: Call on_send() or on_exit()
    CMD->>APP: Process and output results
```

Sources: [cli/src/app.py:19-25](), [cli/src/app.py:63-86](), [cli/src/utils/app.py:17-23]()

## IL2CPP-Specific Options

The CLI provides several IL2CPP-specific command-line options that configure the underlying JavaScript module before execution.

| Option | Purpose | Implementation |
|--------|---------|----------------|
| `--unity-version` | Override Unity version detection | Sets `globalThis.IL2CPP_UNITY_VERSION` |
| `--module-name` | Override IL2CPP module name detection | Sets `globalThis.IL2CPP_MODULE_NAME` |
| `--script-prelude` | Execute custom JavaScript before command | Injects file contents into script |

These options are processed in the `_script_prelude()` method and injected as global variables into the JavaScript execution context.

Sources: [cli/src/app.py:42-58](), [cli/src/app.py:123-131]()

## Script Loading and Integration

The CLI loads the core frida-il2cpp-bridge JavaScript module and integrates it with command-specific agent code. The loading process includes source map registration for debugging support.

**Script Loading Process**

```mermaid
graph TD
    PRELUDE_START["_script_prelude() called"]
    LOAD_INDEX["Load dist/index.js<br/>Core module"]
    LOAD_SOURCEMAP["Load dist/index.js.map<br/>Debug information"]
    SET_GLOBALS["Set IL2CPP global variables<br/>Unity version, module name"]
    LOAD_CUSTOM["Load custom script prelude<br/>If --script-prelude specified"]
    GET_AGENT["Get command agent_src<br/>Command-specific JavaScript"]
    CREATE_SCRIPT["Create Frida script<br/>Prelude + Agent source"]
    INJECT_SCRIPT["Inject into target process"]
    
    PRELUDE_START --> LOAD_INDEX
    LOAD_INDEX --> LOAD_SOURCEMAP
    LOAD_SOURCEMAP --> SET_GLOBALS
    SET_GLOBALS --> LOAD_CUSTOM
    LOAD_CUSTOM --> GET_AGENT
    GET_AGENT --> CREATE_SCRIPT
    CREATE_SCRIPT --> INJECT_SCRIPT
```

The script loading combines several components:
1. The main frida-il2cpp-bridge module (`dist/index.js`)
2. Source map registration for debugging
3. Global variable configuration
4. Optional custom prelude script
5. Command-specific agent source code

Sources: [cli/src/app.py:114-133](), [cli/src/app.py:67-82]()

## Message Processing

The CLI processes messages sent from the injected JavaScript agent using a structured message format. Different message types trigger different behaviors in the application.

| Message Action | Purpose | Handler |
|----------------|---------|---------|
| `"init"` | IL2CPP module initialization complete | Updates status with module information |
| `"exit"` | Command execution finished | Calls command's `on_exit()` method |
| `None` | Regular command data | Calls command's `on_send()` method |

**Message Processing Flow**

```mermaid
graph TD
    SCRIPT_MSG["Script Message Received"]
    CHECK_TYPE{"Message Type?"}
    CHECK_ACTION{"Payload Action?"}
    
    INIT_HANDLER["Handle 'init'<br/>Update status with IL2CPP info"]
    EXIT_HANDLER["Handle 'exit'<br/>Call command.on_exit()"]
    SEND_HANDLER["Handle data<br/>Call command.on_send()"]
    ERROR_HANDLER["Handle error<br/>Log and exit"]
    
    SCRIPT_MSG --> CHECK_TYPE
    CHECK_TYPE -->|"send"| CHECK_ACTION
    CHECK_TYPE -->|"error"| ERROR_HANDLER
    
    CHECK_ACTION -->|"init"| INIT_HANDLER
    CHECK_ACTION -->|"exit"| EXIT_HANDLER
    CHECK_ACTION -->|None| SEND_HANDLER
    
    INIT_HANDLER --> |Continue| SEND_HANDLER
    EXIT_HANDLER --> |"Exit(0)"| SCRIPT_MSG
    ERROR_HANDLER --> |"Exit(1)"| SCRIPT_MSG
```

The initialization message includes important metadata about the target application:
- Application identifier and version
- Unity version detection results
- IL2CPP module loading time

Sources: [cli/src/app.py:94-112](), [cli/src/app.py:97-102]()

## Dump Command Example

The `dump` command serves as the primary example of CLI functionality, providing comprehensive IL2CPP application analysis and C# code generation. From the README, we can see it supports extensive customization options for output format and code style.

**Dump Command Options**

| Option Category | Options | Purpose |
|-----------------|---------|---------|
| Output Control | `--out-dir`, `--cs-output` | Control where and how output is generated |
| Code Style | `--no-namespaces`, `--flatten-nested-classes` | Customize C# code structure |
| Type Handling | `--enums-as-structs`, `--no-type-keywords` | Control type representation |
| Formatting | `--indentation-size`, `--actual-constructor-names` | Control code formatting |

Example usage from the README:
```bash
npm exec frida-il2cpp-bridge -- -f com.example.application dump --out-dir dumps
```

This command will:
1. Spawn the target application (`com.example.application`)
2. Initialize the IL2CPP bridge
3. Dump all assemblies and classes
4. Generate C# code representations
5. Save results to the specified directory

Sources: [README.md:44-77](), [README.md:82-88]()

---

