<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/apktool-mcp-server · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides technical information for developers who want to contribute to, extend, or understand the internal workings of apktool-mcp-server. It covers development environment setup, codebase architecture, development workflow, and key implementation details.

For step-by-step contribution instructions and pull request guidelines, see [Contributing](#5.1). For bug reports and feature requests, see [Issue Reporting](#5.2).

## Development Environment Setup

The apktool-mcp-server is built on Python 3.10+ with FastMCP as the core framework. Setting up a development environment requires understanding both the MCP protocol implementation and APKTool integration.

### Development Stack Overview

```mermaid
flowchart TD
    DEV_ENV["Development Environment"]
    
    subgraph "Python Stack"
        PYTHON["python 3.10+"]
        UV["uv package manager"]
        DEPS["Dependencies"]
    end
    
    subgraph "Core Framework"
        FASTMCP["fastmcp library"]
        STDIO_TRANSPORT["STDIO Transport"]
        MCP_PROTOCOL["MCP Protocol Handler"]
    end
    
    subgraph "External Tools"
        APKTOOL_CLI["apktool CLI"]
        JAVA_ENV["Java Runtime"]
        WORKSPACE_DIR["apktool_mcp_server_workspace/"]
    end
    
    subgraph "Development Tools"
        IDE["IDE/Editor"]
        GIT["git version control"]
        TESTING["Test Framework"]
    end
    
    DEV_ENV --> PYTHON
    PYTHON --> UV
    UV --> DEPS
    DEPS --> FASTMCP
    FASTMCP --> STDIO_TRANSPORT
    STDIO_TRANSPORT --> MCP_PROTOCOL
    
    DEV_ENV --> APKTOOL_CLI
    APKTOOL_CLI --> JAVA_ENV
    APKTOOL_CLI --> WORKSPACE_DIR
    
    DEV_ENV --> IDE
    DEV_ENV --> GIT
    DEV_ENV --> TESTING
```

Sources: [CONTRIBUTING.md:52-56](), architectural context from diagrams

### Required Dependencies

| Component | Purpose | Installation |
|-----------|---------|--------------|
| Python 3.10+ | Runtime environment | System package manager |
| uv | Package management | `pip install uv` |
| fastmcp | MCP server framework | `uv add fastmcp` |
| httpx | HTTP client library | `uv add httpx` |
| apktool | APK decompilation tool | Download JAR from official site |
| Java Runtime | Required for apktool | System package manager |

Sources: [CONTRIBUTING.md:52-56](), dependency references from architectural context

## Codebase Architecture

The codebase follows a modular architecture centered around the FastMCP server implementation with distinct separation between MCP protocol handling and APKTool operations.

### Core Module Structure

```mermaid
graph TB
    subgraph "apktool_mcp_server.py"
        MAIN_SERVER["FastMCP server instance"]
        
        subgraph "MCP Tool Definitions"
            DECODE_APK["@server.tool decode_apk"]
            BUILD_APK["@server.tool build_apk"] 
            CLEAN_PROJECT["@server.tool clean_project"]
            LIST_SMALI_DIRS["@server.tool list_smali_directories"]
            LIST_SMALI_FILES["@server.tool list_smali_files"]
            GET_SMALI["@server.tool get_smali_file"]
            MODIFY_SMALI["@server.tool modify_smali_file"]
            LIST_RES["@server.tool list_resources"]
            GET_RES["@server.tool get_resource_file"]
            MODIFY_RES["@server.tool modify_resource_file"]
            GET_MANIFEST["@server.tool get_manifest"]
            GET_YML["@server.tool get_apktool_yml"]
            SEARCH["@server.tool search_in_files"]
        end
        
        RUN_COMMAND["run_command() helper function"]
        WORKSPACE_PATH["WORKSPACE_PATH constant"]
        LOGGING_CONFIG["logging configuration"]
    end
    
    subgraph "External Integrations"
        SUBPROCESS["subprocess module"]
        PATHLIB["pathlib.Path"]
        OS_MODULE["os module"]
        APKTOOL_JAR["apktool.jar external process"]
    end
    
    MAIN_SERVER --> DECODE_APK
    MAIN_SERVER --> BUILD_APK
    MAIN_SERVER --> CLEAN_PROJECT
    MAIN_SERVER --> LIST_SMALI_DIRS
    MAIN_SERVER --> LIST_SMALI_FILES
    MAIN_SERVER --> GET_SMALI
    MAIN_SERVER --> MODIFY_SMALI
    MAIN_SERVER --> LIST_RES
    MAIN_SERVER --> GET_RES
    MAIN_SERVER --> MODIFY_RES
    MAIN_SERVER --> GET_MANIFEST
    MAIN_SERVER --> GET_YML
    MAIN_SERVER --> SEARCH
    
    DECODE_APK --> RUN_COMMAND
    BUILD_APK --> RUN_COMMAND
    RUN_COMMAND --> SUBPROCESS
    
    GET_SMALI --> PATHLIB
    MODIFY_SMALI --> PATHLIB
    LIST_RES --> OS_MODULE
    GET_RES --> PATHLIB
    MODIFY_RES --> PATHLIB
    GET_MANIFEST --> PATHLIB
    GET_YML --> PATHLIB
    SEARCH --> PATHLIB
    
    RUN_COMMAND --> APKTOOL_JAR
    
    WORKSPACE_PATH --> PATHLIB
```

Sources: Main server architecture inferred from MCP tool listings and FastMCP framework usage

### Function Implementation Patterns

The codebase follows consistent patterns for different types of MCP tools:

| Tool Category | Implementation Pattern | Key Functions |
|---------------|----------------------|---------------|
| APK Lifecycle | `run_command()` + subprocess calls | `decode_apk()`, `build_apk()`, `clean_project()` |
| File System Operations | Direct `pathlib.Path` manipulation | `get_smali_file()`, `modify_smali_file()`, `get_resource_file()` |
| Directory Traversal | `os.walk()` or `Path.iterdir()` | `list_smali_directories()`, `list_smali_files()`, `list_resources()` |
| Content Search | File I/O with pattern matching | `search_in_files()` |
| Metadata Access | Direct file reading | `get_manifest()`, `get_apktool_yml()` |

Sources: Tool categorization from MCP tools reference and implementation patterns

## Development Workflow

The development process follows standard Python practices with MCP-specific testing considerations and APKTool integration validation.

### Development Process Flow

```mermaid
flowchart TD
    START["Start Development"]
    
    subgraph "Setup Phase"
        FORK["Fork repository"]
        CLONE["git clone fork"]
        BRANCH["git checkout -b feature-branch"]
        SETUP_ENV["Setup development environment"]
    end
    
    subgraph "Development Phase"
        CODE_CHANGES["Modify apktool_mcp_server.py"]
        TEST_LOCAL["Test locally with MCP client"]
        VALIDATE_APKTOOL["Validate APKTool integration"]
    end
    
    subgraph "Quality Assurance"
        RUN_TESTS["Run existing tests"]
        ADD_TESTS["Add new tests if needed"]
        CHECK_STYLE["Check coding style"]
        UPDATE_DOCS["Update documentation"]
    end
    
    subgraph "Integration Phase"
        COMMIT["git commit with clear message"]
        PUSH["git push to fork"]
        CREATE_PR["Create Pull Request"]
        PR_REVIEW["Address PR feedback"]
    end
    
    START --> FORK
    FORK --> CLONE
    CLONE --> BRANCH
    BRANCH --> SETUP_ENV
    SETUP_ENV --> CODE_CHANGES
    
    CODE_CHANGES --> TEST_LOCAL
    TEST_LOCAL --> VALIDATE_APKTOOL
    VALIDATE_APKTOOL --> RUN_TESTS
    
    RUN_TESTS --> ADD_TESTS
    ADD_TESTS --> CHECK_STYLE
    CHECK_STYLE --> UPDATE_DOCS
    UPDATE_DOCS --> COMMIT
    
    COMMIT --> PUSH
    PUSH --> CREATE_PR
    CREATE_PR --> PR_REVIEW
    
    PR_REVIEW -->|Changes needed| CODE_CHANGES
    PR_REVIEW -->|Approved| MERGE["Merge to main"]
```

Sources: [CONTRIBUTING.md:7-41](), [.github/PULL_REQUEST_TEMPLATE.md:1-30]()

### Local Testing Setup

Testing the MCP server requires setting up a client connection to validate tool functionality:

```bash
# Run server in development mode
uv run apktool_mcp_server.py

# Test with Claude Desktop (configured)
# or ZIN-MCP-Client for local testing
```

Key testing scenarios:

| Test Category | Validation Points | Required Resources |
|---------------|------------------|-------------------|
| APK Lifecycle | `decode_apk`, `build_apk`, `clean_project` | Sample APK files |
| Smali Operations | File listing, reading, modification | Decoded APK project |
| Resource Management | Resource file access and modification | APK with resources |
| Error Handling | Invalid inputs, missing files | Various error conditions |
| STDIO Transport | MCP protocol compliance | MCP client tools |

Sources: Testing requirements inferred from tool categories and MCP protocol needs

## Key Development Concepts

### MCP Tool Implementation

Each MCP tool in apktool-mcp-server follows the FastMCP decorator pattern:

```python
@server.tool()
async def tool_name(parameter: str) -> str:
    """Tool description for MCP clients"""
    # Implementation logic
    return result
```

The `@server.tool()` decorator automatically handles MCP protocol serialization and client communication.

Sources: FastMCP framework usage pattern

### APKTool Integration Architecture

The integration with APKTool follows a command execution pattern through the `run_command()` helper function:

1. **Command Construction**: Build apktool CLI arguments
2. **Subprocess Execution**: Execute apktool.jar via subprocess
3. **Output Processing**: Parse command output and filesystem changes
4. **Error Handling**: Capture and format apktool errors for MCP clients

Sources: APKTool integration patterns from architectural analysis

### Workspace Management

The server manages a dedicated workspace directory (`apktool_mcp_server_workspace/`) for:

- Decoded APK projects
- Build artifacts  
- Temporary files
- Project metadata (apktool.yml, AndroidManifest.xml)

This workspace isolation prevents conflicts between concurrent operations and provides predictable file paths for MCP tools.

Sources: Workspace architecture from system diagrams

### Error Handling Strategy

The codebase implements multiple layers of error handling:

| Layer | Responsibility | Implementation |
|-------|---------------|----------------|
| MCP Protocol | Tool parameter validation | FastMCP framework |
| APKTool Integration | Command execution errors | `run_command()` exception handling |
| File Operations | Filesystem access errors | Path validation and try/catch blocks |
| Client Communication | Error message formatting | Structured error responses |

Sources: Error handling patterns inferred from MCP architecture and tool requirements

---

