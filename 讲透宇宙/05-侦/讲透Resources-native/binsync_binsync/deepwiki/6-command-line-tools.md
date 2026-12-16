<!-- source: DeepWiki mcp.deepwiki.com · repo binsync/binsync · page 6 Command Line Tools · fetched 2026-11-16 -->

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [binsync/__main__.py](binsync/__main__.py)

</details>



BinSync provides a comprehensive command-line interface for installation, project management, AI integration, and headless operations. The CLI enables automated deployment, server operations, and advanced features that complement the decompiler plugins.

For information about the underlying decompiler plugin architecture that the CLI manages, see [Plugin Architecture](#4.1). For details about AI-powered analysis features, see [AI Integration](#7.1).

## CLI Entry Point and Architecture

The BinSync CLI is implemented as a Python module entry point through `binsync.__main__.py`, providing a unified interface for all command-line operations.

### CLI Command Structure

```mermaid
graph TB
    subgraph "CLI Interface"
        MAIN["__main__.py<br/>main()"]
        PARSER["ArgumentParser"]
        
        subgraph "Core Commands"
            INSTALL["--install<br/>Interactive Installation"]
            CLI_INSTALL["--cli-install<br/>Non-interactive Installation"] 
            SERVER["--server<br/>Headless Server Mode"]
            VERSION["--version<br/>Version Information"]
        end
        
        subgraph "AI Commands (Extras)"
            AI_USER["--ai<br/>Add AI User"]
            OPENAI_KEY["--openai-api-key"]
            PROJ_PATH["--proj-path"]
            BINARY_PATH["--binary-path"]
        end
    end
    
    subgraph "Implementation Functions"
        INSTALLER_FUNC["install()"]
        CLI_INSTALLER["BinSyncInstaller"]
        GHIDRA_SERVER["start_ghidra_remote_ui()"]
        AI_FUNC["add_ai_user_to_project()"]
    end
    
    MAIN --> PARSER
    PARSER --> INSTALL
    PARSER --> CLI_INSTALL
    PARSER --> SERVER
    PARSER --> VERSION
    PARSER --> AI_USER
    
    INSTALL --> INSTALLER_FUNC
    CLI_INSTALL --> CLI_INSTALLER
    SERVER --> GHIDRA_SERVER
    AI_USER --> AI_FUNC
    
    CLI_INSTALLER --> INSTALLER_FUNC
```

*Sources: [binsync/__main__.py:29-171]()*

## Installation Commands

The CLI provides both interactive and non-interactive installation modes for deploying BinSync plugins across supported decompilers.

### Interactive Installation

The standard installation command launches an interactive prompt:

```bash
binsync --install
```

This command calls the `install()` function which creates a `BinSyncInstaller` instance and runs the interactive installation process.

### Non-Interactive Installation

For automated deployments and container environments, BinSync supports CLI-based installation:

```bash
binsync --cli-install <decompiler> --install-path <path>
```

Supported decompiler targets include:
- `ida` - IDA Pro plugin installation
- `binja` - Binary Ninja plugin installation  
- `ghidra` - Ghidra plugin installation
- `angr` - angr-management plugin installation

### Installation Flow

```mermaid
graph TD
    subgraph "CLI Installation Process"
        START["CLI Command"]
        CHECK_ARGS["Validate Arguments"]
        CREATE_INSTALLER["BinSyncInstaller()"]
        
        subgraph "Target Selection"
            IDA_TARGET["IDA Pro Target"]
            BINJA_TARGET["Binary Ninja Target"]
            GHIDRA_TARGET["Ghidra Target"]
            ANGR_TARGET["angr Target"]
        end
        
        subgraph "Installation Functions"
            IDA_INSTALL["install_ida()"]
            BINJA_INSTALL["install_binja()"]
            GHIDRA_INSTALL["install_ghidra()"]
            ANGR_INSTALL["install_angr()"]
        end
    end
    
    START --> CHECK_ARGS
    CHECK_ARGS --> CREATE_INSTALLER
    CREATE_INSTALLER --> IDA_TARGET
    CREATE_INSTALLER --> BINJA_TARGET
    CREATE_INSTALLER --> GHIDRA_TARGET
    CREATE_INSTALLER --> ANGR_TARGET
    
    IDA_TARGET --> IDA_INSTALL
    BINJA_TARGET --> BINJA_INSTALL
    GHIDRA_TARGET --> GHIDRA_INSTALL
    ANGR_TARGET --> ANGR_INSTALL
```

*Sources: [binsync/__main__.py:112-137](), [binsync/__main__.py:16-27]()*

## AI Integration Commands

When BinSync is installed with extras dependencies (`pip install binsync[extras]`), the CLI provides AI-powered analysis capabilities.

### AI User Addition

The `--ai` command adds an AI-powered user to an existing BinSync project:

```bash
binsync --ai --proj-path <project_path> --binary-path <binary_path> --openai-api-key <key>
```

Required parameters:
- `--proj-path`: Path to the BinSync project directory
- `--binary-path`: Path to the target binary file
- `--openai-api-key`: OpenAI API key (can also be set via `OPENAI_API_KEY` environment variable)

Optional parameters:
- `--username`: Custom username for the AI user
- `--decompiler`: Specific decompiler backend to use

### AI Integration Architecture

```mermaid
graph LR
    subgraph "CLI AI Commands"
        AI_CMD["--ai command"]
        VALIDATION["Parameter Validation"]
        API_KEY_CHECK["OpenAI Key Check"]
    end
    
    subgraph "AI Processing"
        AI_FUNC["add_ai_user_to_project()"]
        OPENAI_API["OpenAI API Integration"]
        PROJECT_MOD["Project Modification"]
    end
    
    subgraph "BinSync Core"
        BSCONTROLLER["BSController"]
        STATE_MGR["State Management"]
        GIT_OPS["Git Operations"]
    end
    
    AI_CMD --> VALIDATION
    VALIDATION --> API_KEY_CHECK
    API_KEY_CHECK --> AI_FUNC
    AI_FUNC --> OPENAI_API
    AI_FUNC --> PROJECT_MOD
    PROJECT_MOD --> BSCONTROLLER
    BSCONTROLLER --> STATE_MGR
    BSCONTROLLER --> GIT_OPS
```

*Sources: [binsync/__main__.py:148-167](), [binsync/__main__.py:67-109]()*

## Headless Server Operations

BinSync supports headless server mode for remote decompiler operations, currently limited to Ghidra.

### Ghidra Server Mode

The server functionality enables headless Ghidra operations:

```bash
binsync --server ghidra
```

This command launches the Ghidra remote UI server by calling `start_ghidra_remote_ui()` from the Ghidra interface implementation.

### Server Architecture

```mermaid
graph TB
    subgraph "CLI Server Interface"
        SERVER_CMD["--server ghidra"]
        GHIDRA_CHECK["Validate Ghidra Target"]
    end
    
    subgraph "Ghidra Integration"
        REMOTE_UI["start_ghidra_remote_ui()"]
        GHIDRA_INTERFACE["GhidraInterface"]
        HEADLESS_OPS["Headless Operations"]
    end
    
    subgraph "BinSync Core Services"
        BSCONTROLLER["BSController"]
        CLIENT["Client (Git Operations)"]
        STATE["State Management"]
    end
    
    SERVER_CMD --> GHIDRA_CHECK
    GHIDRA_CHECK --> REMOTE_UI
    REMOTE_UI --> GHIDRA_INTERFACE
    GHIDRA_INTERFACE --> HEADLESS_OPS
    HEADLESS_OPS --> BSCONTROLLER
    BSCONTROLLER --> CLIENT
    BSCONTROLLER --> STATE
```

*Sources: [binsync/__main__.py:141-146](), [binsync/__main__.py:60-63]()*

## Version and Dependency Information

The CLI provides comprehensive version information for both BinSync and its core dependency libbs:

```bash
binsync --version
```

This command outputs version strings for both BinSync and LibBS libraries, essential for troubleshooting and compatibility verification.

### Dependency Management

The CLI integrates with the extras system to conditionally enable AI features based on installed dependencies:

| Feature | Dependency Requirement | CLI Availability |
|---------|----------------------|------------------|
| Core Installation | Base BinSync package | Always available |
| AI Integration | `binsync[extras]` | Conditional via `EXTRAS_AVAILABLE` |
| Ghidra Support | `binsync[ghidra]` | Always available |
| Server Mode | Ghidra installation | Always available |

*Sources: [binsync/__main__.py:64-66](), [binsync/__main__.py:9](), [binsync/__main__.py:67]()*

## Command Line Argument Processing

The CLI uses Python's `argparse` module to handle command-line argument parsing and validation, with conditional argument registration based on available features.

### Argument Categories

```mermaid
graph TD
    subgraph "Core Arguments"
        INSTALL_ARG["--install / -i"]
        CLI_INSTALL_ARG["--cli-install"]
        INSTALL_PATH_ARG["--install-path"]
        SERVER_ARG["--server / -s"]
        VERSION_ARG["--version / -v"]
    end
    
    subgraph "Conditional Arguments (Extras)"
        AI_ARG["--ai / -ai"]
        OPENAI_ARG["--openai-api-key"]
        PROJ_PATH_ARG["--proj-path"]
        BINARY_PATH_ARG["--binary-path"]
        USERNAME_ARG["--username"]
        DECOMPILER_ARG["--decompiler"]
    end
    
    subgraph "Validation Logic"
        PATH_VALIDATION["Path Existence Checks"]
        CHOICE_VALIDATION["Supported Decompiler Choices"]
        REQUIRED_COMBO["Required Parameter Combinations"]
    end
    
    INSTALL_ARG --> PATH_VALIDATION
    CLI_INSTALL_ARG --> CHOICE_VALIDATION
    CLI_INSTALL_ARG --> REQUIRED_COMBO
    AI_ARG --> REQUIRED_COMBO
    SERVER_ARG --> CHOICE_VALIDATION
```

*Sources: [binsync/__main__.py:30-110]()*

---

