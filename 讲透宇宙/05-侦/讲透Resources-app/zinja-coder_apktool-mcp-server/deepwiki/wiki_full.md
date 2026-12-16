# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of `apktool-mcp-server`, a Model Context Protocol (MCP) server that enables AI-powered Android APK reverse engineering and analysis. It covers the system's purpose, architecture, core functionality, and integration patterns within the broader Zin's Reverse Engineering MCP Suite ecosystem.

For detailed installation instructions, see [Installation & Setup](#2). For comprehensive tool documentation, see [MCP Tools Reference](#3). For client-specific integration guides, see [Client Integrations](#4).

## Purpose and Core Functionality

`apktool-mcp-server` is a specialized MCP server that bridges the gap between Android reverse engineering tools and Large Language Models (LLMs). Built on top of the popular APKTool utility, it provides AI assistants with direct access to APK decoding, analysis, and modification capabilities through a standardized protocol interface.

The server exposes 13 specialized MCP tools that enable comprehensive APK workflow automation, from initial decoding through code analysis to final APK rebuilding. This allows LLMs to perform context-aware security assessments, vulnerability detection, and code modifications with full understanding of the Android application structure.

**Sources:** [README.md:1-67]()

## System Architecture

The system implements a FastMCP-based server architecture that communicates with AI clients through STDIO transport. The server maintains a dedicated workspace for managing APK projects and coordinates with the external APKTool CLI for core operations.

#### High-Level Architecture

```mermaid
graph TB
    subgraph "AI Clients"
        CLAUDE["Claude Desktop"]
        CHERRY["Cherry Studio"] 
        ZIN_CLIENT["ZIN-MCP-Client + Ollama"]
    end
    
    subgraph "apktool-mcp-server Core"
        MCP_SERVER["FastMCP Server"]
        STDIO_TRANSPORT["STDIO Transport"]
        
        subgraph "MCP Tool Categories"
            LIFECYCLE_TOOLS["APK Lifecycle Tools<br/>decode_apk, build_apk, clean_project"]
            CODE_TOOLS["Code Analysis Tools<br/>list_smali_directories, list_smali_files<br/>get_smali_file, modify_smali_file"]
            RESOURCE_TOOLS["Resource Management Tools<br/>list_resources, get_resource_file<br/>modify_resource_file"]
            INSPECTION_TOOLS["Project Inspection Tools<br/>get_manifest, get_apktool_yml<br/>search_in_files"]
        end
        
        COMMAND_HELPER["run_command Helper Function"]
    end
    
    subgraph "External Dependencies"
        APKTOOL_CLI["APKTool CLI Binary"]
        WORKSPACE["apktool_mcp_server_workspace/"]
    end
    
    subgraph "Project Artifacts"
        APK_PROJECTS["Decoded APK Projects"]
        SMALI_FILES["Smali Code Files"]
        RESOURCE_FILES["Android Resource Files"]
        MANIFEST["AndroidManifest.xml"]
        CONFIG_YML["apktool.yml Configuration"]
    end
    
    CLAUDE -.->|"STDIO MCP"| STDIO_TRANSPORT
    CHERRY -.->|"STDIO MCP"| STDIO_TRANSPORT
    ZIN_CLIENT -.->|"STDIO MCP"| STDIO_TRANSPORT
    
    STDIO_TRANSPORT --> MCP_SERVER
    MCP_SERVER --> LIFECYCLE_TOOLS
    MCP_SERVER --> CODE_TOOLS
    MCP_SERVER --> RESOURCE_TOOLS  
    MCP_SERVER --> INSPECTION_TOOLS
    
    LIFECYCLE_TOOLS --> COMMAND_HELPER
    COMMAND_HELPER --> APKTOOL_CLI
    
    CODE_TOOLS --> WORKSPACE
    RESOURCE_TOOLS --> WORKSPACE
    INSPECTION_TOOLS --> WORKSPACE
    WORKSPACE --> APK_PROJECTS
    APK_PROJECTS --> SMALI_FILES
    APK_PROJECTS --> RESOURCE_FILES
    APK_PROJECTS --> MANIFEST
    APK_PROJECTS --> CONFIG_YML
```

**Sources:** [README.md:28-67](), [README.md:146-249]()

## MCP Tools Overview

The server exposes 13 specialized MCP tools organized into four functional categories. Each tool provides specific capabilities for APK analysis and manipulation workflows.

| Category | Tool Name | Primary Function |
|----------|-----------|------------------|
| **APK Lifecycle** | `decode_apk` | Extract APK contents using APKTool |
| | `build_apk` | Rebuild APK from project directory |
| | `clean_project` | Prepare project for rebuilding |
| **Code Analysis** | `list_smali_directories` | Enumerate smali code directories |
| | `list_smali_files` | List smali files with package filtering |
| | `get_smali_file` | Retrieve smali file content |
| | `modify_smali_file` | Update smali code files |
| **Resource Management** | `list_resources` | Enumerate Android resources |
| | `get_resource_file` | Retrieve resource file content |
| | `modify_resource_file` | Update resource files |
| **Project Inspection** | `get_manifest` | Extract AndroidManifest.xml |
| | `get_apktool_yml` | Retrieve APKTool configuration |
| | `search_in_files` | Pattern matching across project files |

#### Tool Interaction Flow

```mermaid
flowchart TD
    APK_INPUT["APK File Input"] --> DECODE["decode_apk()"]
    
    DECODE --> PROJECT_READY["Project Available in Workspace"]
    
    PROJECT_READY --> ANALYSIS_PHASE{{"Analysis Phase"}}
    
    ANALYSIS_PHASE --> GET_MANIFEST["get_manifest()"]
    ANALYSIS_PHASE --> GET_YML["get_apktool_yml()"]
    ANALYSIS_PHASE --> LIST_SMALI_DIRS["list_smali_directories()"]
    ANALYSIS_PHASE --> LIST_RESOURCES["list_resources()"]
    ANALYSIS_PHASE --> SEARCH["search_in_files()"]
    
    LIST_SMALI_DIRS --> LIST_SMALI_FILES["list_smali_files()"]
    LIST_SMALI_FILES --> GET_SMALI["get_smali_file()"]
    
    LIST_RESOURCES --> GET_RESOURCE["get_resource_file()"]
    
    GET_SMALI --> MODIFICATION_PHASE{{"Modification Phase"}}
    GET_RESOURCE --> MODIFICATION_PHASE
    GET_MANIFEST --> MODIFICATION_PHASE
    
    MODIFICATION_PHASE --> MODIFY_SMALI["modify_smali_file()"]
    MODIFICATION_PHASE --> MODIFY_RESOURCE["modify_resource_file()"]
    
    MODIFY_SMALI --> BUILD_PHASE{{"Build Phase"}}
    MODIFY_RESOURCE --> BUILD_PHASE
    MODIFICATION_PHASE -.->|"No Changes"| BUILD_PHASE
    
    BUILD_PHASE --> CLEAN["clean_project()"]
    CLEAN --> BUILD["build_apk()"]
    BUILD --> OUTPUT_APK["Modified APK Output"]
```

**Sources:** [README.md:50-67]()

## Client Integration Patterns

The server supports multiple integration patterns to accommodate different development workflows and AI client preferences. All communication occurs through STDIO transport using the Model Context Protocol.

#### Integration Architecture

```mermaid
graph LR
    subgraph "Desktop AI Clients"
        subgraph "Claude Desktop Integration"
            CLAUDE_APP["Claude Desktop App"]
            CLAUDE_CONFIG["claude_desktop_config.json<br/>mcpServers.apktool-mcp-server"]
        end
        
        subgraph "Cherry Studio Integration"
            CHERRY_APP["Cherry Studio"]
            CHERRY_MCP["MCP Configuration<br/>Type: stdio<br/>Command: uv"]
        end
    end
    
    subgraph "Local Development Environment"
        OLLAMA["Ollama Local LLM"]
        ZIN_CLIENT["ZIN-MCP-Client<br/>CLI Bridge"]
    end
    
    subgraph "Runtime Environment"
        UV_MANAGER["uv Package Manager"]
        SERVER_SCRIPT["apktool_mcp_server.py<br/>FastMCP Server Instance"]
    end
    
    subgraph "Workspace Management"
        WORKSPACE_DIR["apktool_mcp_server_workspace/"]
        PROJECT_DIRS["Individual APK Projects"]
    end
    
    CLAUDE_CONFIG -.->|"Spawns Process"| UV_MANAGER
    CHERRY_MCP -.->|"Spawns Process"| UV_MANAGER
    ZIN_CLIENT -.->|"STDIO Communication"| UV_MANAGER
    
    UV_MANAGER --> SERVER_SCRIPT
    SERVER_SCRIPT --> WORKSPACE_DIR
    WORKSPACE_DIR --> PROJECT_DIRS
    
    OLLAMA --> ZIN_CLIENT
```

**Sources:** [README.md:183-249]()

## Workspace Structure and Project Management

The server maintains a centralized workspace directory (`apktool_mcp_server_workspace/`) for managing all APK analysis projects. Each decoded APK becomes a distinct project directory containing the extracted resources, smali code, and configuration files.

#### Typical Workspace Layout

```mermaid
graph TD
    WORKSPACE["apktool_mcp_server_workspace/"]
    
    subgraph "Project Directories"
        PROJECT1["project-name-1/"]
        PROJECT2["project-name-2/"]
        PROJECT3["project-name-n/"]
    end
    
    subgraph "Project Contents"
        SMALI_DIRS["smali/ directories<br/>Contains decompiled Dalvik bytecode"]
        RES_DIR["res/ directory<br/>Android resources (layouts, strings, etc.)"]
        MANIFEST_FILE["AndroidManifest.xml<br/>App permissions and components"]
        YML_CONFIG["apktool.yml<br/>APKTool configuration metadata"]
        ORIGINAL_DIR["original/ directory<br/>Original APK metadata"]
        BUILD_DIR["build/ directory<br/>Temporary build artifacts"]
        DIST_DIR["dist/ directory<br/>Rebuilt APK output"]
    end
    
    WORKSPACE --> PROJECT1
    WORKSPACE --> PROJECT2
    WORKSPACE --> PROJECT3
    
    PROJECT1 --> SMALI_DIRS
    PROJECT1 --> RES_DIR
    PROJECT1 --> MANIFEST_FILE
    PROJECT1 --> YML_CONFIG
    PROJECT1 --> ORIGINAL_DIR
    PROJECT1 --> BUILD_DIR
    PROJECT1 --> DIST_DIR
```

The workspace structure enables isolated analysis of multiple APK files simultaneously while maintaining clear project boundaries and supporting incremental modifications through the MCP tool interface.

**Sources:** [README.md:146-181]()

## Zin's Reverse Engineering MCP Suite Context

`apktool-mcp-server` operates as a specialized component within the broader Zin's Reverse Engineering MCP Suite ecosystem, focusing specifically on Android APK analysis while complementing other tools that handle Java decompilation and universal MCP client capabilities.

#### Suite Component Relationships

```mermaid
graph TB
    subgraph "Zin's Reverse Engineering MCP Suite"
        APKTOOL_MCP["apktool-mcp-server<br/>Android APK Analysis<br/>🎯 This System"]
        JADX_AI["JADX-AI-MCP<br/>Java Decompilation + AI"]
        JADX_MCP["JADX-MCP-Server<br/>Java Decompilation"]
        ZIN_CLIENT["ZIN-MCP-Client<br/>Universal STDIO MCP Bridge"]
    end
    
    subgraph "Target Analysis Files"
        APK_FILES["📱 Android APK Files"]
        JAR_FILES["☕ Java/JAR Files"]
    end
    
    subgraph "AI Integration Points"
        CLAUDE_DESKTOP["Claude Desktop"]
        CHERRY_STUDIO["Cherry Studio"]
        LOCAL_LLMS["Local LLMs via Ollama"]
    end
    
    APK_FILES --> APKTOOL_MCP
    JAR_FILES --> JADX_AI
    JAR_FILES --> JADX_MCP
    
    APKTOOL_MCP <--> CLAUDE_DESKTOP
    JADX_AI <--> CLAUDE_DESKTOP
    JADX_MCP <--> CLAUDE_DESKTOP
    
    APKTOOL_MCP <--> CHERRY_STUDIO
    
    ZIN_CLIENT <--> LOCAL_LLMS
    ZIN_CLIENT -.->|"STDIO MCP Bridge"| APKTOOL_MCP
    ZIN_CLIENT -.->|"STDIO MCP Bridge"| JADX_AI
    ZIN_CLIENT -.->|"STDIO MCP Bridge"| JADX_MCP
```

This modular architecture allows developers to use individual components based on their specific reverse engineering needs while maintaining consistent MCP-based interfaces across the entire suite.

**Sources:** [README.md:45-49](), [README.md:183-194]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apktool_mcp_server.py](apktool_mcp_server.py)

</details>



This document provides a detailed overview of the internal architecture of `apktool-mcp-server`, including the FastMCP server implementation, tool registration system, and integration patterns with APKTool. For information about the broader ecosystem context, see [Zin MCP Suite Context](#1.2). For tool-specific implementation details, see [MCP Tools Reference](#3).

## Core FastMCP Server Implementation

The `apktool-mcp-server` is built on the FastMCP framework, implementing a STDIO-based Model Context Protocol server that exposes APKTool functionality through structured tools.

### Server Initialization and Transport

```mermaid
graph TB
    subgraph "FastMCP Server Core"
        MCP_INIT["mcp = FastMCP('APKTool-MCP Server')"]
        STDIO_TRANSPORT["mcp.run(transport='stdio')"]
        LOGGER["logging.getLogger()"]
    end
    
    subgraph "Environment Configuration"
        WORKSPACE_ENV["APKTOOL_WORKSPACE env var"]
        DEFAULT_WORKSPACE["apktool_mcp_server_workspace/"]
        WORKSPACE_DIR["WORKSPACE_DIR constant"]
    end
    
    subgraph "Runtime Components"
        MAKEDIRS["os.makedirs(WORKSPACE_DIR, exist_ok=True)"]
        TOOL_DECORATORS["@mcp.tool() decorators"]
        ASYNC_HANDLERS["async def tool functions"]
    end
    
    MCP_INIT --> STDIO_TRANSPORT
    LOGGER --> MCP_INIT
    WORKSPACE_ENV --> WORKSPACE_DIR
    DEFAULT_WORKSPACE --> WORKSPACE_DIR
    WORKSPACE_DIR --> MAKEDIRS
    TOOL_DECORATORS --> ASYNC_HANDLERS
    MCP_INIT --> TOOL_DECORATORS
```

**FastMCP Server Architecture**

Sources: [apktool_mcp_server.py:30-31](), [apktool_mcp_server.py:34-37](), [apktool_mcp_server.py:760-761]()

The server initializes with a single `FastMCP` instance and runs on STDIO transport, enabling seamless integration with MCP-compatible clients. The workspace directory is configurable through the `APKTOOL_WORKSPACE` environment variable, defaulting to `apktool_mcp_server_workspace/`.

## Tool Registration and Categorization

The server exposes 13 distinct MCP tools organized into functional categories. Each tool is registered using FastMCP's decorator pattern with async handlers.

### MCP Tool Architecture

```mermaid
graph TB
    subgraph "APK Lifecycle Tools"
        DECODE_APK["decode_apk()"]
        BUILD_APK["build_apk()"] 
        CLEAN_PROJECT["clean_project()"]
    end
    
    subgraph "Code Analysis Tools"
        LIST_SMALI_DIRS["list_smali_directories()"]
        LIST_SMALI_FILES["list_smali_files()"]
        GET_SMALI["get_smali_file()"]
        MODIFY_SMALI["modify_smali_file()"]
    end
    
    subgraph "Resource Management Tools"
        LIST_RES["list_resources()"]
        GET_RES["get_resource_file()"]
        MODIFY_RES["modify_resource_file()"]
    end
    
    subgraph "Project Inspection Tools"
        GET_MANIFEST["get_manifest()"]
        GET_YML["get_apktool_yml()"]
        SEARCH["search_in_files()"]
    end
    
    subgraph "Core Infrastructure"
        MCP_DECORATOR["@mcp.tool(name, description)"]
        ASYNC_PATTERN["async def function_name()"]
        DICT_RETURN["Dict return type"]
    end
    
    DECODE_APK --> MCP_DECORATOR
    BUILD_APK --> MCP_DECORATOR
    CLEAN_PROJECT --> MCP_DECORATOR
    LIST_SMALI_DIRS --> MCP_DECORATOR
    LIST_SMALI_FILES --> MCP_DECORATOR
    GET_SMALI --> MCP_DECORATOR
    MODIFY_SMALI --> MCP_DECORATOR
    LIST_RES --> MCP_DECORATOR
    GET_RES --> MCP_DECORATOR
    MODIFY_RES --> MCP_DECORATOR
    GET_MANIFEST --> MCP_DECORATOR
    GET_YML --> MCP_DECORATOR
    SEARCH --> MCP_DECORATOR
    
    MCP_DECORATOR --> ASYNC_PATTERN
    ASYNC_PATTERN --> DICT_RETURN
```

**Tool Registration Pattern**

Sources: [apktool_mcp_server.py:84](), [apktool_mcp_server.py:125](), [apktool_mcp_server.py:169](), [apktool_mcp_server.py:239](), [apktool_mcp_server.py:274](), [apktool_mcp_server.py:348](), [apktool_mcp_server.py:403](), [apktool_mcp_server.py:471](), [apktool_mcp_server.py:551](), [apktool_mcp_server.py:599](), [apktool_mcp_server.py:204](), [apktool_mcp_server.py:647](), [apktool_mcp_server.py:708]()

| Tool Category | Function Names | Primary Purpose |
|--------------|----------------|-----------------|
| **APK Lifecycle** | `decode_apk`, `build_apk`, `clean_project` | APK extraction and rebuilding |
| **Code Analysis** | `list_smali_directories`, `list_smali_files`, `get_smali_file`, `modify_smali_file` | Smali code inspection and modification |
| **Resource Management** | `list_resources`, `get_resource_file`, `modify_resource_file` | Android resource handling |
| **Project Inspection** | `get_manifest`, `get_apktool_yml`, `search_in_files` | Project metadata and search operations |

## APKTool Integration Layer

The server integrates with APKTool CLI through a centralized command execution system that handles subprocess management, error handling, and result standardization.

### Command Execution Architecture

```mermaid
graph TB
    subgraph "MCP Tool Layer"
        DECODE_TOOL["decode_apk() tool"]
        BUILD_TOOL["build_apk() tool"]
        OTHER_TOOLS["other tools..."]
    end
    
    subgraph "Command Execution Layer"
        RUN_COMMAND["run_command() helper"]
        SUBPROCESS_RUN["subprocess.run()"]
        COMMAND_LIST["command: List[str]"]
        TIMEOUT_CONFIG["timeout: int = 300"]
    end
    
    subgraph "APKTool CLI Interface"
        APKTOOL_DECODE["['apktool', 'd', apk_path, '-o', output_dir]"]
        APKTOOL_BUILD["['apktool', 'b', project_dir]"]
        CLI_FLAGS["force (-f), no_res (-r), debug (-d)"]
    end
    
    subgraph "Result Processing"
        SUCCESS_DICT["{'success': True, 'stdout': str, 'stderr': str}"]
        ERROR_DICT["{'success': False, 'error': str}"]
        EXCEPTION_HANDLING["CalledProcessError, TimeoutExpired"]
    end
    
    DECODE_TOOL --> RUN_COMMAND
    BUILD_TOOL --> RUN_COMMAND
    OTHER_TOOLS --> RUN_COMMAND
    
    RUN_COMMAND --> SUBPROCESS_RUN
    RUN_COMMAND --> COMMAND_LIST
    RUN_COMMAND --> TIMEOUT_CONFIG
    
    SUBPROCESS_RUN --> APKTOOL_DECODE
    SUBPROCESS_RUN --> APKTOOL_BUILD
    APKTOOL_DECODE --> CLI_FLAGS
    APKTOOL_BUILD --> CLI_FLAGS
    
    SUBPROCESS_RUN --> SUCCESS_DICT
    SUBPROCESS_RUN --> ERROR_DICT
    SUBPROCESS_RUN --> EXCEPTION_HANDLING
```

**Subprocess Command Execution**

Sources: [apktool_mcp_server.py:41-80](), [apktool_mcp_server.py:106-114](), [apktool_mcp_server.py:146-154]()

The `run_command()` helper function provides a standardized interface for executing APKTool CLI commands with comprehensive error handling, timeout management, and structured result formatting. All APK lifecycle operations route through this centralized execution layer.

## File System Management Architecture

The server implements a hierarchical workspace structure for managing decoded APK projects and provides comprehensive file system operations for both Smali code and Android resources.

### Workspace and Project Structure

```mermaid
graph TB
    subgraph "Workspace Hierarchy"
        WORKSPACE["WORKSPACE_DIR"]
        PROJECT_DIRS["project directories"]
        SMALI_DIRS["smali/, smali_classes2/, etc."]
        RES_DIR["res/"]
        MANIFEST["AndroidManifest.xml"]
        YML_CONFIG["apktool.yml"]
    end
    
    subgraph "File Operations"
        OS_MAKEDIRS["os.makedirs()"]
        OS_LISTDIR["os.listdir()"]
        OS_WALK["os.walk()"]
        SHUTIL_COPY["shutil.copy2()"]
        FILE_READ["open(path, 'r', encoding='utf-8')"]
        FILE_WRITE["open(path, 'w', encoding='utf-8')"]
    end
    
    subgraph "Path Resolution"
        OS_PATH_JOIN["os.path.join()"]
        OS_PATH_EXISTS["os.path.exists()"]
        OS_PATH_RELPATH["os.path.relpath()"]
        BASENAME["os.path.basename()"]
    end
    
    subgraph "Smali Class Resolution"
        CLASS_TO_PATH["class_name.replace('.', os.path.sep) + '.smali'"]
        PACKAGE_DIRS["package prefix to directory conversion"]
        RECURSIVE_SEARCH["search across smali directories"]
    end
    
    WORKSPACE --> PROJECT_DIRS
    PROJECT_DIRS --> SMALI_DIRS
    PROJECT_DIRS --> RES_DIR
    PROJECT_DIRS --> MANIFEST
    PROJECT_DIRS --> YML_CONFIG
    
    OS_MAKEDIRS --> WORKSPACE
    OS_LISTDIR --> PROJECT_DIRS
    OS_WALK --> SMALI_DIRS
    SHUTIL_COPY --> FILE_WRITE
    
    OS_PATH_JOIN --> CLASS_TO_PATH
    OS_PATH_EXISTS --> RECURSIVE_SEARCH
    CLASS_TO_PATH --> PACKAGE_DIRS
```

**File System Operations**

Sources: [apktool_mcp_server.py:34-37](), [apktool_mcp_server.py:258-260](), [apktool_mcp_server.py:318-329](), [apktool_mcp_server.py:374-378](), [apktool_mcp_server.py:450-456]()

### Directory Structure Mapping

| Directory Type | Location Pattern | Managed By Functions |
|---------------|------------------|---------------------|
| **Workspace Root** | `WORKSPACE_DIR/` | Environment configuration |
| **Project Directories** | `WORKSPACE_DIR/{apk_name}/` | `decode_apk`, `clean_project` |
| **Smali Directories** | `{project}/smali*/` | `list_smali_directories`, `list_smali_files` |
| **Resource Directories** | `{project}/res/{type}/` | `list_resources`, `get_resource_file` |
| **Configuration Files** | `{project}/AndroidManifest.xml`, `{project}/apktool.yml` | `get_manifest`, `get_apktool_yml` |

## Error Handling and Logging System

The server implements comprehensive error handling with structured logging and standardized error response formats across all tool implementations.

### Logging and Error Architecture

```mermaid
graph TB
    subgraph "Logging Configuration"
        LOGGER_INIT["logger = logging.getLogger()"]
        LOG_LEVEL["logger.setLevel(logging.INFO)"]
        CONSOLE_HANDLER["logging.StreamHandler()"]
        FORMATTER["logging.Formatter()"]
    end
    
    subgraph "Error Response Pattern"
        SUCCESS_RESPONSE["{'success': True, ...}"]
        ERROR_RESPONSE["{'success': False, 'error': str}"]
        EXCEPTION_CATCH["try/except blocks"]
    end
    
    subgraph "Error Categories"
        FILE_NOT_FOUND["Path validation errors"]
        SUBPROCESS_ERROR["APKTool command failures"]
        UNICODE_ERROR["File encoding issues"]
        TIMEOUT_ERROR["Command timeout"]
        GENERAL_EXCEPTION["Generic exception handling"]
    end
    
    subgraph "Logging Calls"
        LOGGER_INFO["logger.info()"]
        LOGGER_ERROR["logger.error()"]
        COMMAND_LOGGING["Command execution logging"]
        ERROR_DETAILS["Detailed error messages"]
    end
    
    LOGGER_INIT --> LOG_LEVEL
    LOG_LEVEL --> CONSOLE_HANDLER
    CONSOLE_HANDLER --> FORMATTER
    
    EXCEPTION_CATCH --> SUCCESS_RESPONSE
    EXCEPTION_CATCH --> ERROR_RESPONSE
    
    FILE_NOT_FOUND --> ERROR_RESPONSE
    SUBPROCESS_ERROR --> ERROR_RESPONSE
    UNICODE_ERROR --> ERROR_RESPONSE
    TIMEOUT_ERROR --> ERROR_RESPONSE
    GENERAL_EXCEPTION --> ERROR_RESPONSE
    
    LOGGER_INFO --> COMMAND_LOGGING
    LOGGER_ERROR --> ERROR_DETAILS
```

**Error Handling Pattern**

Sources: [apktool_mcp_server.py:21-28](), [apktool_mcp_server.py:59-79](), [apktool_mcp_server.py:583-591](), [apktool_mcp_server.py:687-691]()

The system uses a consistent error response format where every tool function returns a dictionary with a `success` boolean flag. Failed operations include detailed error messages and relevant context information, while successful operations provide structured result data.

## Integration Points and Extension Patterns

The architecture provides several extension points for adding new tools or integrating with additional external systems.

### Extension Architecture

```mermaid
graph TB
    subgraph "Current Integration Points"
        FASTMCP_DECORATOR["@mcp.tool() decorator pattern"]
        RUN_COMMAND_HELPER["run_command() helper"]
        WORKSPACE_MANAGEMENT["Workspace directory structure"]
        ERROR_HANDLING["Standardized error response format"]
    end
    
    subgraph "External Dependencies"
        APKTOOL_CLI["APKTool CLI binary"]
        OS_FILESYSTEM["Operating system file operations"]
        SUBPROCESS_MODULE["Python subprocess module"]
        FASTMCP_FRAMEWORK["FastMCP framework"]
    end
    
    subgraph "Potential Extensions"
        NEW_TOOLS["Additional MCP tools"]
        OTHER_CLI_TOOLS["Integration with other reverse engineering tools"]
        ENHANCED_PARSING["Advanced file parsing capabilities"]
        CACHING_LAYER["Result caching mechanisms"]
    end
    
    FASTMCP_DECORATOR --> NEW_TOOLS
    RUN_COMMAND_HELPER --> OTHER_CLI_TOOLS
    WORKSPACE_MANAGEMENT --> ENHANCED_PARSING
    ERROR_HANDLING --> CACHING_LAYER
    
    FASTMCP_FRAMEWORK --> FASTMCP_DECORATOR
    SUBPROCESS_MODULE --> RUN_COMMAND_HELPER
    OS_FILESYSTEM --> WORKSPACE_MANAGEMENT
    APKTOOL_CLI --> RUN_COMMAND_HELPER
```

**Extension Points**

Sources: [apktool_mcp_server.py:18](), [apktool_mcp_server.py:41](), [apktool_mcp_server.py:84]()

The modular architecture enables extension through:
- **Tool Registration**: New MCP tools can be added using the `@mcp.tool()` decorator pattern
- **Command Execution**: The `run_command()` helper can be extended to support additional CLI tools
- **File Operations**: The workspace structure supports arbitrary project layouts and file types
- **Error Handling**: The standardized response format ensures consistency across all tools

Sources: [apktool_mcp_server.py:1-762](), [README.md:28-67]()

---

# Page: Zin MCP Suite Context

# Zin MCP Suite Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how `apktool-mcp-server` fits within the broader **Zin's Reverse Engineering MCP Suite** ecosystem, including its relationships with sister projects, integration patterns, and collaborative workflows. For detailed architecture of apktool-mcp-server itself, see [Architecture](#1.1). For installation and setup procedures, see [Installation & Setup](#2).

## Suite Overview

The **Zin's Reverse Engineering MCP Suite** is a collection of Model Context Protocol (MCP) servers designed to bring AI-powered reverse engineering capabilities to different file formats and analysis scenarios. Each component in the suite specializes in a specific domain while maintaining consistent integration patterns with AI clients.

### Suite Components Architecture

```mermaid
graph TB
    subgraph "Zin MCP Suite Components"
        AMCP["apktool-mcp-server"]
        JADX_AI["JADX-AI-MCP"] 
        JADX_MCP["JADX-MCP-Server"]
        ZIN_CLIENT["ZIN-MCP-Client"]
    end
    
    subgraph "File Type Specializations"
        APK["Android APK Files"]
        JAR["Java/JAR Files"] 
        CLASS["Class Files"]
        SMALI["Smali Code Output"]
        JAVA_SRC["Java Source Output"]
    end
    
    subgraph "Core Tool Dependencies"
        APKTOOL["APKTool CLI"]
        JADX_ENGINE["JADX Decompiler Engine"]
    end
    
    subgraph "AI Client Ecosystem"
        CLAUDE["Claude Desktop"]
        CHERRY["Cherry Studio"]
        OLLAMA["Ollama + Local LLMs"]
    end
    
    APK --> AMCP
    JAR --> JADX_AI
    JAR --> JADX_MCP
    CLASS --> JADX_AI
    
    AMCP --> APKTOOL
    JADX_AI --> JADX_ENGINE
    JADX_MCP --> JADX_ENGINE
    
    AMCP --> SMALI
    JADX_AI --> JAVA_SRC
    JADX_MCP --> JAVA_SRC
    
    AMCP --> CLAUDE
    AMCP --> CHERRY
    JADX_AI --> CLAUDE
    JADX_MCP --> CLAUDE
    
    ZIN_CLIENT --> OLLAMA
    ZIN_CLIENT --> AMCP
    ZIN_CLIENT --> JADX_AI
    ZIN_CLIENT --> JADX_MCP
```

**Sources:** [README.md:45-49]()

## Component Specialization Matrix

| Component | Primary Domain | Input Files | Output Format | Core Dependency |
|-----------|----------------|-------------|---------------|-----------------|
| `apktool-mcp-server` | Android APK Analysis | `.apk` files | Smali code, XML resources | APKTool CLI |
| `JADX-AI-MCP` | Java Decompilation + AI | `.jar`, `.class`, `.apk` | Java source code | JADX Engine |
| `JADX-MCP-Server` | Java Decompilation | `.jar`, `.class` | Java source code | JADX Engine |
| `ZIN-MCP-Client` | Local LLM Bridge | N/A (Client) | STDIO MCP Protocol | None |

**Sources:** [README.md:45-49]()

## Integration Patterns

The suite implements consistent integration patterns across all MCP servers, enabling seamless interoperability with different AI clients and development workflows.

### MCP Protocol Implementation

```mermaid
graph LR
    subgraph "AI Clients"
        CLAUDE_APP["Claude Desktop App"]
        CHERRY_APP["Cherry Studio"]
        OLLAMA_LLM["Local LLM via Ollama"]
    end
    
    subgraph "MCP Transport Layer"
        STDIO_TRANSPORT["STDIO Transport Protocol"]
        UV_RUNTIME["uv Package Manager Runtime"]
    end
    
    subgraph "Zin MCP Servers"
        APKTOOL_SERVER["apktool_mcp_server.py"]
        JADX_AI_SERVER["jadx-ai-mcp server"]
        JADX_SERVER["jadx-mcp-server"]
    end
    
    subgraph "ZIN Client Bridge"
        ZIN_BRIDGE["ZIN-MCP-Client CLI"]
    end
    
    CLAUDE_APP --> STDIO_TRANSPORT
    CHERRY_APP --> STDIO_TRANSPORT
    
    STDIO_TRANSPORT --> UV_RUNTIME
    UV_RUNTIME --> APKTOOL_SERVER
    UV_RUNTIME --> JADX_AI_SERVER  
    UV_RUNTIME --> JADX_SERVER
    
    OLLAMA_LLM --> ZIN_BRIDGE
    ZIN_BRIDGE --> APKTOOL_SERVER
    ZIN_BRIDGE --> JADX_AI_SERVER
    ZIN_BRIDGE --> JADX_SERVER
```

**Sources:** [README.md:197-250]()

### Configuration Consistency

All suite components follow identical configuration patterns for AI client integration:

#### Claude Desktop Configuration Pattern
```json
{
    "mcpServers": {
        "apktool-mcp-server": {
            "command": "uv",
            "args": ["--directory", "/path/to/apktool-mcp-server/", "run", "apktool_mcp_server.py"]
        }
    }
}
```

#### Cherry Studio Configuration Pattern
- **Type:** `stdio`
- **Command:** `uv` 
- **Arguments:** `--directory`, `/path/to/server/`, `run`, `server.py`

**Sources:** [README.md:212-249]()

## Cross-Component Workflows

The suite components can work together in sophisticated reverse engineering workflows that span multiple file formats and analysis techniques.

### Multi-Format Analysis Pipeline

```mermaid
flowchart TD
    START["Target Application Analysis"] --> FORMAT_DETECT["File Format Detection"]
    
    FORMAT_DETECT --> APK_PATH["APK File Detected"]
    FORMAT_DETECT --> JAR_PATH["JAR/Class Files Detected"]
    
    APK_PATH --> APKTOOL_DECODE["apktool-mcp-server<br/>decode_apk()"]
    JAR_PATH --> JADX_DECOMPILE["JADX-AI-MCP<br/>decompile()"]
    
    APKTOOL_DECODE --> SMALI_ANALYSIS["Smali Code Analysis<br/>get_smali_file()"]
    APKTOOL_DECODE --> RESOURCE_ANALYSIS["Resource Analysis<br/>get_resource_file()"]
    
    JADX_DECOMPILE --> JAVA_ANALYSIS["Java Source Analysis"]
    
    SMALI_ANALYSIS --> AI_CORRELATION["AI-Powered Cross-Analysis"]
    RESOURCE_ANALYSIS --> AI_CORRELATION
    JAVA_ANALYSIS --> AI_CORRELATION
    
    AI_CORRELATION --> VULN_DETECT["Vulnerability Detection"]
    AI_CORRELATION --> BEHAVIOR_ANALYSIS["Behavior Analysis"]
    AI_CORRELATION --> MODIFICATION_PLAN["Modification Strategy"]
    
    MODIFICATION_PLAN --> SMALI_MODIFY["modify_smali_file()"]
    MODIFICATION_PLAN --> RESOURCE_MODIFY["modify_resource_file()"]
    
    SMALI_MODIFY --> REBUILD["build_apk()"]
    RESOURCE_MODIFY --> REBUILD
    
    REBUILD --> FINAL_APK["Modified APK Output"]
```

**Sources:** [README.md:50-66](), [README.md:98-131]()

## Local Development Ecosystem

The `ZIN-MCP-Client` serves as a crucial bridge component, enabling local LLM usage with the entire suite through a unified CLI interface.

### ZIN-MCP-Client Integration Architecture

```mermaid
graph TB
    subgraph "Local Development Environment"
        OLLAMA_INSTANCE["Ollama Instance<br/>Local LLM Runtime"]
        ZIN_CLI["ZIN-MCP-Client CLI"]
        WORKSPACE["Local Workspace"]
    end
    
    subgraph "MCP Server Farm"
        APKTOOL_MCP["apktool-mcp-server<br/>STDIO Protocol"]
        JADX_AI_MCP["JADX-AI-MCP<br/>STDIO Protocol"]
        JADX_BASIC_MCP["JADX-MCP-Server<br/>STDIO Protocol"]
    end
    
    subgraph "Analysis Targets"
        APK_FILES["APK Files"]
        JAR_FILES["JAR Files"]
        CLASS_FILES["Class Files"]
    end
    
    OLLAMA_INSTANCE --> ZIN_CLI
    ZIN_CLI --> APKTOOL_MCP
    ZIN_CLI --> JADX_AI_MCP
    ZIN_CLI --> JADX_BASIC_MCP
    
    WORKSPACE --> APK_FILES
    WORKSPACE --> JAR_FILES
    WORKSPACE --> CLASS_FILES
    
    APK_FILES --> APKTOOL_MCP
    JAR_FILES --> JADX_AI_MCP
    JAR_FILES --> JADX_BASIC_MCP
    CLASS_FILES --> JADX_AI_MCP
```

**Sources:** [README.md:183-195]()

## Suite Benefits and Use Cases

### Complementary Analysis Capabilities

| Analysis Type | Primary Component | Supporting Components | Output |
|---------------|-------------------|----------------------|---------|
| Android APK Deep Dive | `apktool-mcp-server` | None required | Smali code, resources, manifest |
| Java Application Analysis | `JADX-AI-MCP` | `JADX-MCP-Server` | Java source with AI insights |
| Cross-Platform Binary | `JADX-AI-MCP` + `apktool-mcp-server` | `ZIN-MCP-Client` | Multi-format analysis |
| Local Privacy-First | Any component | `ZIN-MCP-Client` + Ollama | Offline AI analysis |

### Workflow Orchestration Benefits

1. **Unified AI Interface**: All components expose consistent MCP tool interfaces
2. **Format Flexibility**: Switch between APK/JAR analysis without changing AI client setup  
3. **Privacy Options**: Local LLM support through `ZIN-MCP-Client` for sensitive analysis
4. **Incremental Analysis**: Components can build upon each other's outputs

**Sources:** [README.md:1-49](), [README.md:183-195]()

The suite architecture enables powerful reverse engineering workflows where `apktool-mcp-server` serves as the Android-specific specialist while benefiting from the broader ecosystem's capabilities and consistent integration patterns.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [uv.lock](uv.lock)

</details>



This document provides comprehensive installation and setup instructions for `apktool-mcp-server`, including prerequisite configuration, dependency management, and client integration options. This covers the core server setup and configuration for various AI clients. For development environment configuration, see [Development Environment](#2.1). For specific client usage examples, see [Client Integrations](#4).

## Prerequisites

Before installing `apktool-mcp-server`, you must have APKTool properly configured in your system environment.

### APKTool Installation and Verification

```bash
# Download and install APKTool from https://apktool.org/docs/install
# Verify APKTool is correctly configured
$ apktool -version
```

The server requires APKTool to be accessible via the command line as it uses the `run_command` helper function in [apktool_mcp_server.py]() to execute APKTool operations.

Sources: [README.md:150-154]()

## Core Installation Methods

### Method 1: Release Download (Recommended)

The primary installation method uses pre-built releases from the GitHub repository.

```mermaid
flowchart TD
    START["Download Release"] --> EXTRACT["Extract apktool-mcp-server-version.zip"]
    EXTRACT --> VERIFY_STRUCTURE["Verify Directory Structure"]
    VERIFY_STRUCTURE --> UV_INSTALL["Install uv Package Manager"]
    UV_INSTALL --> DEPS["Install Dependencies"]
    DEPS --> READY["Server Ready"]
    
    VERIFY_STRUCTURE --> STRUCTURE_CONTENT["apktool-mcp-server/<br/>├── apktool_mcp_server.py<br/>├── requirements.txt<br/>├── README.md<br/>├── LICENSE"]
    
    UV_INSTALL --> UV_CMD["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    DEPS --> OPTIONAL_VENV["Optional: uv venv && source .venv/bin/activate"]
    OPTIONAL_VENV --> INSTALL_CMD["uv pip install httpx fastmcp"]
```

**Installation Steps:**

1. **Download Release Archive**
   ```bash
   # Download from https://github.com/zinja-coder/apktool-mcp-server/releases
   # Extract the apktool-mcp-server-<version>.zip
   unzip apktool-mcp-server-<version>.zip
   cd apktool-mcp-server
   ```

2. **Install uv Package Manager**
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Optional: Set Up Virtual Environment**
   ```bash
   uv venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   ```

4. **Install Dependencies (if needed)**
   ```bash
   uv pip install httpx fastmcp
   ```

Sources: [README.md:147-180]()

## Dependency Architecture

The server's dependency structure is defined in the project configuration and lock files:

```mermaid
graph TD
    subgraph "Project Configuration"
        PYPROJECT["pyproject.toml<br/>Python >=3.13"]
        REQUIREMENTS["requirements.txt<br/>fastmcp<br/>logging"]
    end
    
    subgraph "Core Dependencies"
        FASTMCP["fastmcp>=2.2.0<br/>MCP Server Framework"]
        LOGGING["logging>=0.4.9.6<br/>Logging Infrastructure"]
    end
    
    subgraph "FastMCP Dependencies"
        HTTPX["httpx<br/>HTTP Client"]
        MCP["mcp<br/>Model Context Protocol"]
        PYDANTIC["pydantic<br/>Data Validation"]
        TYPER["typer<br/>CLI Framework"]
    end
    
    subgraph "Runtime Environment"
        UV["uv<br/>Package Manager"]
        PYTHON["Python 3.13+<br/>Runtime"]
    end
    
    PYPROJECT --> FASTMCP
    PYPROJECT --> LOGGING
    REQUIREMENTS --> FASTMCP
    REQUIREMENTS --> LOGGING
    
    FASTMCP --> HTTPX
    FASTMCP --> MCP
    FASTMCP --> PYDANTIC
    FASTMCP --> TYPER
    
    UV --> FASTMCP
    UV --> LOGGING
    PYTHON --> UV
```

### Python Version Requirements

The project requires Python 3.13 or higher as specified in [pyproject.toml:6](). This requirement ensures compatibility with the latest FastMCP framework features.

### Package Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `fastmcp` | >=2.2.0 | MCP server framework and STDIO transport |
| `logging` | >=0.4.9.6 | Structured logging for server operations |
| `httpx` | Latest | HTTP client for external requests (FastMCP dependency) |

Sources: [pyproject.toml:6-10](), [requirements.txt:1-2](), [uv.lock:28-40]()

## Server Execution Architecture

```mermaid
flowchart LR
    subgraph "Client Layer"
        CLAUDE["Claude Desktop<br/>claude_desktop_config.json"]
        CHERRY["Cherry Studio<br/>MCP Configuration"]
        ZINCLIENT["ZIN-MCP-Client<br/>+ Ollama"]
    end
    
    subgraph "Process Management"
        UV_PROCESS["uv --directory /path/to/apktool-mcp-server run apktool_mcp_server.py"]
    end
    
    subgraph "Server Runtime"
        FASTMCP_SERVER["FastMCP Server<br/>STDIO Transport"]
        MCP_TOOLS["13 MCP Tools<br/>decode_apk, build_apk, etc."]
    end
    
    subgraph "External Dependencies"
        APKTOOL_CLI["apktool CLI<br/>System Command"]
        WORKSPACE["apktool_mcp_server_workspace/<br/>File System"]
    end
    
    CLAUDE -.->|"STDIO MCP"| UV_PROCESS
    CHERRY -.->|"STDIO MCP"| UV_PROCESS  
    ZINCLIENT -.->|"STDIO MCP"| UV_PROCESS
    
    UV_PROCESS --> FASTMCP_SERVER
    FASTMCP_SERVER --> MCP_TOOLS
    MCP_TOOLS --> APKTOOL_CLI
    MCP_TOOLS --> WORKSPACE
```

Sources: [README.md:213-249](), [apktool_mcp_server.py]()

## Client Integration Setup

### Local LLM with Ollama Integration

For development and local testing, the recommended approach uses the ZIN-MCP-Client bridge:

```bash
# Install ZIN-MCP-Client from https://github.com/zinja-coder/zin-mcp-client
# Configure STDIO MCP connection to apktool-mcp-server
```

This method provides a CLI-based interface between local LLMs running on Ollama and the MCP server.

Sources: [README.md:183-195]()

### Claude Desktop Configuration

Configure Claude Desktop by editing the MCP server configuration file:

**Configuration File Locations:**
- **Linux/Unix:** `~/.config/Claude/claude_desktop_config.json`
- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`  
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

**Configuration Content:**
```json
{
    "mcpServers": {
        "apktool-mcp-server": {
            "command": "/path/to/uv", 
            "args": [
                "--directory",
                "/PATH/TO/apktool-mcp-server/",
                "run",
                "apktool_mcp_server.py"
            ]
        }
    }
}
```

**Path Substitutions Required:**
- Replace `/path/to/uv` with your actual `uv` executable path
- Replace `/PATH/TO/apktool-mcp-server/` with the absolute path to your installation directory

Sources: [README.md:197-235]()

### Cherry Studio Configuration  

Cherry Studio uses a different configuration approach for MCP servers:

**Configuration Parameters:**
- **Type:** `stdio`
- **Command:** `uv`
- **Arguments:**
  ```
  --directory
  /path/to/apktool-mcp-server
  run
  apktool_mcp_server.py
  ```

Replace `/path/to/apktool-mcp-server` with the absolute path to your installation directory.

Sources: [README.md:236-249]()

## Workspace Directory Structure

The server automatically creates and manages a workspace directory for APKTool operations:

```mermaid
graph TD
    subgraph "Workspace Structure"
        WORKSPACE["apktool_mcp_server_workspace/"]
        PROJECT1["decoded_project_1/"]
        PROJECT2["decoded_project_2/"]
        
        subgraph "Project Contents"
            SMALI_DIRS["smali/<br/>smali_classes2/<br/>smali_classes3/"]
            RES_DIR["res/<br/>layout/<br/>values/<br/>drawable/"]
            MANIFEST["AndroidManifest.xml"]
            YML["apktool.yml"]
        end
    end
    
    WORKSPACE --> PROJECT1
    WORKSPACE --> PROJECT2
    PROJECT1 --> SMALI_DIRS
    PROJECT1 --> RES_DIR
    PROJECT1 --> MANIFEST
    PROJECT1 --> YML
```

This workspace structure is created automatically when the first `decode_apk` tool is executed and contains all decoded APK projects managed by the server.

Sources: [apktool_mcp_server.py]()

## Verification and Testing

After installation, verify the server is working correctly:

```bash
# Test APKTool accessibility
$ apktool -version

# Verify uv and dependencies
$ uv --version
$ uv pip list

# Test server execution (should start without errors)
$ uv --directory /path/to/apktool-mcp-server run apktool_mcp_server.py
```

The server uses STDIO transport and will wait for MCP client connections. Successful startup indicates the installation is complete and ready for client integration.

Sources: [README.md:150-154](), [pyproject.toml:6-10]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)

</details>



This document covers setting up a development environment for apktool-mcp-server, including Python environment configuration, IDE setup, and project structure organization. This focuses on development workflow and tooling setup rather than end-user installation.

For production installation and client configuration, see [Installation & Setup](#2). For contribution guidelines and development workflow, see [Contributing](#5.1).

## Prerequisites

The development environment requires several core dependencies that must be installed system-wide:

| Component | Purpose | Version Requirements |
|-----------|---------|---------------------|
| Python | Runtime environment | 3.8+ |
| uv | Package manager and virtual environment | Latest stable |
| APKTool | Android APK manipulation | Latest stable |
| Git | Version control | Any recent version |

## Python Environment Setup

The project uses modern Python packaging practices with `uv` as the primary package manager and virtual environment tool.

### Virtual Environment Configuration

The project excludes virtual environments from version control as defined in [.gitignore:11]():

```
.venv
```

Create and activate the development environment:

```bash
# Create virtual environment using uv
uv venv

# Activate environment (Linux/macOS)
source .venv/bin/activate

# Activate environment (Windows)
.venv\Scripts\activate
```

### Development Dependencies

Install the project in development mode with all dependencies:

```bash
# Install project with development dependencies
uv pip install -e .

# Install additional development tools
uv pip install pytest black flake8 mypy
```

**Development Environment Architecture**

```mermaid
graph TB
    subgraph "Development Host"
        subgraph "Python Environment"
            UV["uv Package Manager"]
            VENV[".venv Virtual Environment"]
            PYTHON["Python 3.8+"]
        end
        
        subgraph "Code Dependencies"
            FASTMCP["fastmcp"]
            HTTPX["httpx"] 
            LOGGING["logging"]
        end
        
        subgraph "Development Tools"
            PYTEST["pytest Testing"]
            BLACK["black Formatter"]
            FLAKE8["flake8 Linter"]
            MYPY["mypy Type Checker"]
        end
    end
    
    subgraph "External Dependencies"
        APKTOOL_CLI["APKTool CLI Binary"]
        FILESYSTEM["Host File System"]
    end
    
    subgraph "Runtime Artifacts"
        WORKSPACE["apktool_mcp_server_workspace/"]
        PROJECT_DIRS["Decoded APK Projects"]
    end
    
    UV --> VENV
    VENV --> PYTHON
    PYTHON --> FASTMCP
    PYTHON --> HTTPX
    PYTHON --> LOGGING
    
    VENV --> PYTEST
    VENV --> BLACK
    VENV --> FLAKE8
    VENV --> MYPY
    
    PYTHON --> APKTOOL_CLI
    PYTHON --> FILESYSTEM
    FILESYSTEM --> WORKSPACE
    WORKSPACE --> PROJECT_DIRS
```

Sources: [.gitignore:1-12]()

## IDE Configuration

The project supports multiple development environments with appropriate ignore patterns configured.

### VS Code Setup

The project includes VS Code-specific configuration in [.vscode/settings.json:1-5]():

```json
{
    "cSpell.words": [
        "levelname"
    ]
}
```

Additional recommended VS Code extensions for development:

| Extension | Purpose | Settings |
|-----------|---------|----------|
| Python | Python language support | Default Python interpreter: `.venv/bin/python` |
| Pylance | Python language server | Type checking: strict |
| Black Formatter | Code formatting | Format on save: enabled |
| GitLens | Git integration | Default configuration |

### IntelliJ IDEA / PyCharm Setup

The project excludes IDE-specific files as defined in [.gitignore:20-27]():

```
.idea/modules.xml
.idea/jarRepositories.xml
.idea/compiler.xml
.idea/libraries/
*.iws
*.iml
*.ipr
```

Configure the Python interpreter to point to `.venv/bin/python` and enable automatic code formatting with Black.

### Other IDE Support

Additional IDE configurations are ignored for Eclipse [.gitignore:29-36]() and NetBeans [.gitignore:38-46]().

Sources: [.vscode/settings.json:1-5](), [.gitignore:20-46]()

## Project Structure and Workspace

The development environment maintains a specific directory structure for APKTool workspace management.

**Project Directory Layout**

```mermaid
graph TB
    subgraph "Repository Root"
        SRC["src/ - Source code"]
        VSCODE[".vscode/ - VS Code config"]
        GITIGNORE[".gitignore - Git exclusions"]
        README["README.md - Documentation"]
        PYPROJECT["pyproject.toml - Project config"]
    end
    
    subgraph "Generated Directories (Ignored)"
        VENV[".venv/ - Virtual environment"]
        PYCACHE["__pycache__/ - Python bytecode"]
        WORKSPACE["**/workspace** - APKTool workspace"]
        BUILD["build/ - Build artifacts"]
        DIST["dist/ - Distribution files"]
    end
    
    subgraph "Workspace Structure"
        APK_PROJECTS["apktool_mcp_server_workspace/"]
        DECODED_DIR["decoded_project_name/"]
        SMALI_DIR["smali/ - Decompiled code"]
        RES_DIR["res/ - Android resources"] 
        MANIFEST["AndroidManifest.xml"]
        YML_CONFIG["apktool.yml"]
    end
    
    SRC -.-> WORKSPACE
    WORKSPACE --> APK_PROJECTS
    APK_PROJECTS --> DECODED_DIR
    DECODED_DIR --> SMALI_DIR
    DECODED_DIR --> RES_DIR
    DECODED_DIR --> MANIFEST
    DECODED_DIR --> YML_CONFIG
```

### Workspace Directory Management

The APKTool workspace is excluded from version control as specified in [.gitignore:48-50]():

```
### apktool workspace ###

**workspace**
```

This pattern ensures that any directory named `workspace` at any level in the project hierarchy is ignored, allowing for flexible workspace organization during development.

### Build Artifacts

Python build artifacts are excluded as defined in [.gitignore:1-8]():

```
__pycache__/
*.py[oc]
build/
dist/
wheels/
*.egg-info
.python-version
```

Sources: [.gitignore:48-50](), [.gitignore:1-8]()

## Development Workflow Integration

The development environment integrates with the FastMCP server architecture and external tool dependencies.

**Development Runtime Flow**

```mermaid
flowchart LR
    subgraph "Development Process"
        EDIT["Code Editing"]
        FORMAT["black Formatting"]
        LINT["flake8 Linting"]
        TYPE["mypy Type Check"]
        TEST["pytest Testing"]
    end
    
    subgraph "Runtime Testing"
        SERVER["apktool_mcp_server.py"]
        FASTMCP["FastMCP Instance"]
        STDIO["STDIO Transport"]
    end
    
    subgraph "External Integration"
        CLIENT_TEST["MCP Client Testing"]
        APKTOOL_CMD["APKTool Commands"]
        FS_OPS["File System Operations"]
    end
    
    EDIT --> FORMAT
    FORMAT --> LINT
    LINT --> TYPE
    TYPE --> TEST
    
    TEST --> SERVER
    SERVER --> FASTMCP
    FASTMCP --> STDIO
    
    STDIO --> CLIENT_TEST
    SERVER --> APKTOOL_CMD
    SERVER --> FS_OPS
```

### Environment Variables

The development environment should configure appropriate paths for APKTool and workspace directories:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `PATH` | APKTool CLI access | System PATH + APKTool directory |
| `WORKSPACE_ROOT` | Base workspace directory | `./apktool_mcp_server_workspace` |
| `PYTHON_PATH` | Python module resolution | Virtual environment site-packages |

### Development Server Testing

Start the development server for local testing:

```bash
# Activate virtual environment
source .venv/bin/activate

# Run the MCP server in development mode
python -m apktool_mcp_server

# Test with MCP client tools
echo '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}' | python -m apktool_mcp_server
```

Sources: [.gitignore:11](), [.vscode/settings.json:2-4]()

---

# Page: MCP Tools Reference

# MCP Tools Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apktool_mcp_server.py](apktool_mcp_server.py)

</details>



This document provides comprehensive technical documentation for all 13 MCP tools exposed by the `apktool-mcp-server`. These tools enable AI clients to interact with Android APK files through APKTool's command-line interface via the Model Context Protocol.

The tools are organized into four functional categories: APK lifecycle management, Smali code analysis, Android resource management, and project inspection utilities. For client integration examples and setup instructions, see [Client Integrations](#4). For development and contribution guidelines, see [Development Guide](#5).

## Tool Architecture Overview

The MCP tools are implemented as FastMCP server endpoints that interface with the APKTool CLI and file system operations within a designated workspace.

```mermaid
graph TB
    subgraph "MCP Client Layer"
        CLAUDE["Claude Desktop"]
        CHERRY["Cherry Studio"] 
        OLLAMA["ZIN-MCP-Client + Ollama"]
    end
    
    subgraph "FastMCP Server (apktool_mcp_server.py)"
        MCP_SERVER["FastMCP Instance"]
        
        subgraph "13 MCP Tool Functions"
            DECODE["@mcp.tool decode_apk()"]
            BUILD["@mcp.tool build_apk()"]
            CLEAN["@mcp.tool clean_project()"]
            
            LIST_SMALI_DIRS["@mcp.tool list_smali_directories()"]
            LIST_SMALI_FILES["@mcp.tool list_smali_files()"]
            GET_SMALI["@mcp.tool get_smali_file()"]
            MODIFY_SMALI["@mcp.tool modify_smali_file()"]
            
            LIST_RES["@mcp.tool list_resources()"]
            GET_RES["@mcp.tool get_resource_file()"]
            MODIFY_RES["@mcp.tool modify_resource_file()"]
            
            GET_MANIFEST["@mcp.tool get_manifest()"]
            GET_YML["@mcp.tool get_apktool_yml()"]
            SEARCH["@mcp.tool search_in_files()"]
        end
        
        HELPER["run_command() helper function"]
    end
    
    subgraph "External Dependencies"
        APKTOOL_CLI["APKTool CLI executable"]
        WORKSPACE["WORKSPACE_DIR = apktool_mcp_server_workspace/"]
        FILESYSTEM["File System I/O"]
    end
    
    CLAUDE --> MCP_SERVER
    CHERRY --> MCP_SERVER
    OLLAMA --> MCP_SERVER
    
    DECODE --> HELPER
    BUILD --> HELPER
    HELPER --> APKTOOL_CLI
    
    GET_SMALI --> FILESYSTEM
    MODIFY_SMALI --> FILESYSTEM
    LIST_RES --> FILESYSTEM
    GET_RES --> FILESYSTEM
    MODIFY_RES --> FILESYSTEM
    GET_MANIFEST --> FILESYSTEM
    GET_YML --> FILESYSTEM
    SEARCH --> FILESYSTEM
    
    FILESYSTEM --> WORKSPACE
```

**Sources:** [apktool_mcp_server.py:30-31](), [apktool_mcp_server.py:84-761](), [apktool_mcp_server.py:41-80]()

## Tool Categories and Functions

The 13 MCP tools are organized into four functional categories based on their primary operations:

| Category | Tool Functions | Primary Purpose |
|----------|----------------|-----------------|
| **APK Lifecycle** | `decode_apk`, `build_apk`, `clean_project` | APK file processing and project management |
| **Code Analysis** | `list_smali_directories`, `list_smali_files`, `get_smali_file`, `modify_smali_file` | Smali bytecode inspection and modification |
| **Resource Management** | `list_resources`, `get_resource_file`, `modify_resource_file` | Android resource file operations |
| **Project Inspection** | `get_manifest`, `get_apktool_yml`, `search_in_files` | Metadata analysis and content search |

**Sources:** [README.md:50-66](), [apktool_mcp_server.py:84-761]()

## APK Lifecycle Tools

These tools manage the fundamental APK processing workflow using APKTool commands.

### decode_apk Function
```mermaid
graph LR
    INPUT["APK File Path"] --> DECODE_FUNC["decode_apk(apk_path, force=True, no_res=False, no_src=False)"]
    DECODE_FUNC --> COMMAND["run_command(['apktool', 'd', apk_path, '-o', output_dir])"]
    COMMAND --> WORKSPACE["WORKSPACE_DIR/apk_name/"]
    WORKSPACE --> OUTPUT["{'success': bool, 'output_dir': str}"]
```

**Function Signature:** [apktool_mcp_server.py:85]()  
**APKTool Command:** `apktool d <apk_path> -o <output_dir> [-f] [-r] [-s]`  
**Workspace Location:** `WORKSPACE_DIR = apktool_mcp_server_workspace/`

### build_apk Function  
```mermaid
graph LR
    PROJECT_DIR["Decoded Project Directory"] --> BUILD_FUNC["build_apk(project_dir, output_apk=None, debug=True, force_all=False)"]
    BUILD_FUNC --> COMMAND["run_command(['apktool', 'b', project_dir])"]
    COMMAND --> OUTPUT_APK["project_dir/dist/project_name.apk"]
    OUTPUT_APK --> RESULT["{'success': bool, 'apk_path': str}"]
```

**Function Signature:** [apktool_mcp_server.py:126]()  
**APKTool Command:** `apktool b <project_dir> [-d] [-f] [-o <output_apk>]`

### clean_project Function
**Function Signature:** [apktool_mcp_server.py:709]()  
**Cleaned Directories:** `["build", "dist"]`  
**Backup Pattern:** `{dir_path}_backup_{timestamp}`

**Sources:** [apktool_mcp_server.py:84-124](), [apktool_mcp_server.py:125-168](), [apktool_mcp_server.py:708-759]()

## Code Analysis Tools  

These tools provide inspection and modification capabilities for Smali bytecode files generated by APKTool.

### Smali Directory Structure
```mermaid
graph TB
    PROJECT["APKTool Project Directory"]
    PROJECT --> SMALI1["smali/"]
    PROJECT --> SMALI2["smali_classes2/"] 
    PROJECT --> SMALI3["smali_classes3/"]
    PROJECT --> SMALIN["smali_classesN/"]
    
    SMALI1 --> PKG1["com/example/app/"]
    PKG1 --> CLASS1["MainActivity.smali"]
    PKG1 --> CLASS2["LoginActivity.smali"]
    
    SMALI2 --> PKG2["androidx/support/"]
    PKG2 --> CLASS3["SupportClass.smali"]
```

### Function Mapping
| Function | Returns | Primary Use Case |
|----------|---------|------------------|
| `list_smali_directories(project_dir)` | `smali_dirs: List[str]` | Enumerate all smali directories |
| `list_smali_files(project_dir, smali_dir, package_prefix)` | `smali_files: List[Dict]` | Find classes by package |
| `get_smali_file(project_dir, class_name)` | `content: str, file_path: str` | Read specific class implementation |
| `modify_smali_file(project_dir, class_name, new_content)` | `success: bool, backup_path: str` | Patch bytecode with backup |

**Class Name Format:** `com.example.MyClass` → `smali/com/example/MyClass.smali`  
**Search Pattern:** [apktool_mcp_server.py:369-378]()

**Sources:** [apktool_mcp_server.py:239-272](), [apktool_mcp_server.py:274-347](), [apktool_mcp_server.py:348-402](), [apktool_mcp_server.py:403-470]()

## Resource Management Tools

These tools handle Android resource files in the `res/` directory structure.

### Resource Directory Structure
```mermaid
graph TB
    RES["res/"] 
    RES --> LAYOUT["layout/"]
    RES --> VALUES["values/"]
    RES --> DRAWABLE["drawable/"]
    RES --> MIPMAP["mipmap/"]
    RES --> RAW["raw/"]
    
    LAYOUT --> ACTIVITY_MAIN["activity_main.xml"]
    VALUES --> STRINGS["strings.xml"]
    VALUES --> COLORS["colors.xml"]
    DRAWABLE --> ICON["icon.png"]
```

### Resource Tool Functions
| Function | Parameters | Return Structure |
|----------|------------|------------------|
| `list_resources(project_dir, resource_type?)` | Optional type filter | `resource_types: List[Dict]` or `resources: List[Dict]` |
| `get_resource_file(project_dir, resource_type, resource_name)` | Type + name required | `content: str, path: str, size: int` |
| `modify_resource_file(project_dir, resource_type, resource_name, new_content)` | Content + backup option | `success: bool, backup_path: str` |

**Resource Path Pattern:** `project_dir/res/{resource_type}/{resource_name}`  
**Binary File Handling:** Returns `is_binary: True` for non-text resources  
**Backup Extension:** `.bak` suffix [apktool_mcp_server.py:627]()

**Sources:** [apktool_mcp_server.py:471-549](), [apktool_mcp_server.py:551-598](), [apktool_mcp_server.py:599-646]()

## Project Inspection Tools

These tools provide metadata analysis and content search capabilities across APKTool projects.

### Metadata File Locations
```mermaid
graph TB
    PROJECT_ROOT["APKTool Project Root"]
    PROJECT_ROOT --> MANIFEST["AndroidManifest.xml"]
    PROJECT_ROOT --> YML["apktool.yml"] 
    PROJECT_ROOT --> RES_DIR["res/"]
    PROJECT_ROOT --> SMALI_DIR["smali*/"]
    
    MANIFEST --> PERMISSIONS["<uses-permission>"]
    MANIFEST --> ACTIVITIES["<activity>"]
    MANIFEST --> SERVICES["<service>"]
    
    YML --> VERSION_INFO["version: '2.x.x'"]
    YML --> APK_INFO["apkFileName: 'app.apk'"]
    YML --> COMPRESSION["compressionType: false"]
```

### Inspection Tool Functions
| Function | File Target | Key Information |
|----------|-------------|-----------------|
| `get_manifest(project_dir)` | `AndroidManifest.xml` | Permissions, components, metadata |
| `get_apktool_yml(project_dir)` | `apktool.yml` | APKTool version, original APK metadata |
| `search_in_files(project_dir, pattern, extensions, max_results)` | Multiple files | Pattern matches across file types |

**Search Extensions Default:** `[".smali", ".xml"]` [apktool_mcp_server.py:648]()  
**Max Results Default:** `100` [apktool_mcp_server.py:648]()  
**Search Algorithm:** `os.walk()` recursive traversal [apktool_mcp_server.py:671-672]()

**Sources:** [apktool_mcp_server.py:169-203](), [apktool_mcp_server.py:204-238](), [apktool_mcp_server.py:647-707]()

## Error Handling and Return Structures

All MCP tools follow a consistent return structure pattern for error handling and result reporting.

### Standard Return Format
```python
# Success Response
{
    "success": True,
    "data_field": "tool-specific-data",
    "metadata_field": "additional-info"
}

# Error Response  
{
    "success": False,
    "error": "descriptive error message"
}
```

### Common Error Patterns
| Error Type | Condition | Example Functions |
|------------|-----------|-------------------|
| `Directory not found` | Missing project directory | All tools except `decode_apk` |
| `File not found` | Missing APK/resource/smali file | `decode_apk`, `get_*_file` functions |
| `Command failed` | APKTool CLI execution error | `decode_apk`, `build_apk` via `run_command` |
| `Timeout expired` | Process exceeds 300s timeout | `run_command` helper [apktool_mcp_server.py:50]() |
| `Unicode decode error` | Binary file read as text | `get_resource_file` [apktool_mcp_server.py:583-591]() |

**Timeout Configuration:** `timeout: int = 300` seconds [apktool_mcp_server.py:41]()  
**Logging Level:** `logging.INFO` [apktool_mcp_server.py:22]()

**Sources:** [apktool_mcp_server.py:41-80](), [apktool_mcp_server.py:59-67](), [apktool_mcp_server.py:68-73](), [apktool_mcp_server.py:583-591]()

## Tool Usage Patterns

The MCP tools support common Android reverse engineering workflows through coordinated function calls.

### Complete Analysis Workflow
```mermaid
graph TD
    START["APK File"] --> DECODE["decode_apk(apk_path)"]
    DECODE --> GET_MANIFEST["get_manifest(project_dir)"]
    DECODE --> LIST_SMALI["list_smali_directories(project_dir)"]
    DECODE --> LIST_RES["list_resources(project_dir)"]
    
    GET_MANIFEST --> ANALYZE_PERMS["Analyze Permissions"]
    LIST_SMALI --> GET_CLASSES["get_smali_file(class_name)"]
    LIST_RES --> GET_STRINGS["get_resource_file('values', 'strings.xml')"]
    
    GET_CLASSES --> SEARCH["search_in_files(pattern, ['.smali'])"]
    SEARCH --> MODIFY["modify_smali_file(class_name, patched_content)"]
    
    MODIFY --> CLEAN["clean_project(project_dir)"]
    CLEAN --> BUILD["build_apk(project_dir)"]
    BUILD --> FINAL_APK["Modified APK"]
```

### Workspace Directory Structure
The `WORKSPACE_DIR` environment variable controls where decoded projects are stored:

```
apktool_mcp_server_workspace/
├── app1/                    # decode_apk() output
│   ├── AndroidManifest.xml  # get_manifest() target
│   ├── apktool.yml         # get_apktool_yml() target  
│   ├── smali/              # list_smali_directories() result
│   ├── smali_classes2/     
│   └── res/                # list_resources() target
└── app2/
    └── ...
```

**Environment Variable:** `APKTOOL_WORKSPACE` [apktool_mcp_server.py:34]()  
**Default Value:** `apktool_mcp_server_workspace` [apktool_mcp_server.py:34]()  
**Directory Creation:** `os.makedirs(WORKSPACE_DIR, exist_ok=True)` [apktool_mcp_server.py:37]()

**Sources:** [apktool_mcp_server.py:34-37](), [README.md:70-143]()

---

# Page: APK Lifecycle Tools

# APK Lifecycle Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apktool_mcp_server.py](apktool_mcp_server.py)

</details>



This document covers the core APK lifecycle management tools provided by apktool-mcp-server. These three MCP tools handle the complete workflow of decoding Android APK files, making modifications, and rebuilding them back into APK format.

The APK lifecycle tools include `decode_apk`, `build_apk`, and `clean_project`. For information about analyzing decoded projects, see [Code Analysis Tools](#3.2). For resource management during the lifecycle, see [Resource Management Tools](#3.3). For project metadata inspection, see [Project Inspection Tools](#3.4).

## Lifecycle Overview

The APK lifecycle follows a standard pattern for reverse engineering Android applications. The process begins with decoding a binary APK file into a readable project structure, allows for analysis and modification of the decoded files, and concludes with rebuilding the modified project back into an APK.

```mermaid
graph TB
    subgraph "APK Lifecycle Workflow"
        APK_FILE["📱 Original APK File"]
        DECODE["decode_apk()"]
        PROJECT_DIR["🗂️ Decoded Project Directory"]
        ANALYSIS["🔍 Analysis & Modification Phase"]
        CLEAN["clean_project()"]
        BUILD["build_apk()"]
        OUTPUT_APK["📦 Modified APK File"]
    end
    
    subgraph "Workspace Structure"
        WORKSPACE["apktool_mcp_server_workspace/"]
        PROJECT_FOLDER["📁 [apk_name]/"]
        SMALI_DIRS["📂 smali/, smali_classes2/"]
        RES_DIR["📂 res/"]
        MANIFEST["📄 AndroidManifest.xml"]
        YML["📄 apktool.yml"]
        BUILD_DIR["📂 build/ (temporary)"]
        DIST_DIR["📂 dist/ (output)"]
    end
    
    subgraph "External Dependencies"
        APKTOOL_CLI["apktool CLI"]
        RUN_COMMAND["run_command() helper"]
    end
    
    APK_FILE --> DECODE
    DECODE --> RUN_COMMAND
    RUN_COMMAND --> APKTOOL_CLI
    DECODE --> PROJECT_DIR
    PROJECT_DIR --> ANALYSIS
    ANALYSIS --> CLEAN
    CLEAN --> BUILD
    BUILD --> RUN_COMMAND
    BUILD --> OUTPUT_APK
    
    PROJECT_DIR --> WORKSPACE
    WORKSPACE --> PROJECT_FOLDER
    PROJECT_FOLDER --> SMALI_DIRS
    PROJECT_FOLDER --> RES_DIR
    PROJECT_FOLDER --> MANIFEST
    PROJECT_FOLDER --> YML
    PROJECT_FOLDER --> BUILD_DIR
    PROJECT_FOLDER --> DIST_DIR
```

**Sources:** [apktool_mcp_server.py:84-167](), [apktool_mcp_server.py:708-758]()

## Decode APK Tool

The `decode_apk` tool extracts and decompiles an APK file into a readable project structure using APKTool. This is the entry point for all APK analysis workflows.

### Function Signature

```python
async def decode_apk(apk_path: str, force: bool = True, no_res: bool = False, no_src: bool = False) -> Dict
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `apk_path` | `str` | Required | Path to the APK file to decode |
| `force` | `bool` | `True` | Force delete destination directory if it exists |
| `no_res` | `bool` | `False` | Skip decoding resources (faster, code-only analysis) |
| `no_src` | `bool` | `False` | Skip decoding sources (resources-only analysis) |

### Internal Process Flow

```mermaid
flowchart TB
    START["decode_apk() called"]
    VALIDATE["Validate APK file exists"]
    EXTRACT_NAME["Extract APK name for output directory"]
    BUILD_CMD["Build apktool command array"]
    ADD_FLAGS["Add flags: -f, -r, -s"]
    RUN_CMD["run_command() with apktool"]
    CHECK_SUCCESS["Check command success"]
    RETURN_RESULT["Return result with output_dir"]
    
    subgraph "Command Construction"
        BASE_CMD["['apktool', 'd', apk_path, '-o', output_dir]"]
        FORCE_FLAG["-f (if force=True)"]
        NO_RES_FLAG["-r (if no_res=True)"]
        NO_SRC_FLAG["-s (if no_src=True)"]
    end
    
    subgraph "Output Directory Logic"
        WORKSPACE_VAR["WORKSPACE_DIR environment variable"]
        DEFAULT_WORKSPACE["apktool_mcp_server_workspace/"]
        APK_BASENAME["os.path.basename(apk_path).rsplit('.', 1)[0]"]
        FINAL_PATH["os.path.join(WORKSPACE_DIR, apk_name)"]
    end
    
    START --> VALIDATE
    VALIDATE --> EXTRACT_NAME
    EXTRACT_NAME --> BUILD_CMD
    BUILD_CMD --> ADD_FLAGS
    ADD_FLAGS --> RUN_CMD
    RUN_CMD --> CHECK_SUCCESS
    CHECK_SUCCESS --> RETURN_RESULT
    
    BUILD_CMD --> BASE_CMD
    ADD_FLAGS --> FORCE_FLAG
    ADD_FLAGS --> NO_RES_FLAG
    ADD_FLAGS --> NO_SRC_FLAG
    
    EXTRACT_NAME --> WORKSPACE_VAR
    WORKSPACE_VAR --> DEFAULT_WORKSPACE
    EXTRACT_NAME --> APK_BASENAME
    APK_BASENAME --> FINAL_PATH
```

**Sources:** [apktool_mcp_server.py:84-123](), [apktool_mcp_server.py:34-37]()

### Error Handling

The decode operation handles several error conditions:

- **File Not Found:** Returns error if APK file doesn't exist at specified path
- **APKTool Errors:** Captures and returns APKTool command failures with stderr output
- **Timeout:** Handles long-running decode operations with 300-second timeout
- **Permission Issues:** Returns filesystem permission errors

**Sources:** [apktool_mcp_server.py:99-100](), [apktool_mcp_server.py:41-79]()

## Build APK Tool

The `build_apk` tool recompiles a decoded APKTool project back into an APK file. This is used after making modifications to recreate a functional APK.

### Function Signature

```python
async def build_apk(project_dir: str, output_apk: Optional[str] = None, debug: bool = True, force_all: bool = False) -> Dict
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `project_dir` | `str` | Required | Path to the decoded APKTool project directory |
| `output_apk` | `Optional[str]` | `None` | Custom output APK path (defaults to `project_dir/dist/[name].apk`) |
| `debug` | `bool` | `True` | Include debugging information in built APK |
| `force_all` | `bool` | `False` | Force rebuild all files, not just modified ones |

### Build Process Flow

```mermaid
flowchart TB
    START["build_apk() called"]
    VALIDATE_DIR["Validate project directory exists"]
    BUILD_BASE_CMD["Build base command: ['apktool', 'b', project_dir]"]
    ADD_BUILD_FLAGS["Add build flags"]
    EXECUTE_BUILD["run_command() with apktool build"]
    CHECK_BUILD_SUCCESS["Check build success"]
    DETERMINE_APK_PATH["Determine final APK path"]
    VERIFY_APK_EXISTS["Verify APK file was created"]
    RETURN_RESULT["Return result with apk_path"]
    
    subgraph "Flag Addition Logic"
        DEBUG_FLAG["-d (if debug=True)"]
        FORCE_FLAG["-f (if force_all=True)"]
        OUTPUT_FLAG["-o output_apk (if specified)"]
    end
    
    subgraph "Default APK Path Logic"
        DEFAULT_DIST["project_dir/dist/"]
        PROJECT_BASENAME["os.path.basename(project_dir)"]
        DEFAULT_APK_NAME["[project_basename].apk"]
        FINAL_DEFAULT_PATH["project_dir/dist/[project_basename].apk"]
    end
    
    START --> VALIDATE_DIR
    VALIDATE_DIR --> BUILD_BASE_CMD
    BUILD_BASE_CMD --> ADD_BUILD_FLAGS
    ADD_BUILD_FLAGS --> EXECUTE_BUILD
    EXECUTE_BUILD --> CHECK_BUILD_SUCCESS
    CHECK_BUILD_SUCCESS --> DETERMINE_APK_PATH
    DETERMINE_APK_PATH --> VERIFY_APK_EXISTS
    VERIFY_APK_EXISTS --> RETURN_RESULT
    
    ADD_BUILD_FLAGS --> DEBUG_FLAG
    ADD_BUILD_FLAGS --> FORCE_FLAG
    ADD_BUILD_FLAGS --> OUTPUT_FLAG
    
    DETERMINE_APK_PATH --> DEFAULT_DIST
    DEFAULT_DIST --> PROJECT_BASENAME
    PROJECT_BASENAME --> DEFAULT_APK_NAME
    DEFAULT_APK_NAME --> FINAL_DEFAULT_PATH
```

**Sources:** [apktool_mcp_server.py:125-167]()

### Build Output Verification

The build tool includes logic to verify the APK was successfully created:

```python
# Lines 158-165 from the source
if not output_apk:
    output_apk = os.path.join(project_dir, "dist", os.path.basename(project_dir) + ".apk")

if os.path.exists(output_apk):
    result["apk_path"] = output_apk
else:
    result["warning"] = f"Build succeeded but APK not found at expected path: {output_apk}"
```

**Sources:** [apktool_mcp_server.py:158-165]()

## Clean Project Tool

The `clean_project` tool removes build artifacts and temporary files to prepare for a fresh build. This is essential when switching between different build configurations or resolving build issues.

### Function Signature

```python
async def clean_project(project_dir: str, backup: bool = True) -> Dict
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `project_dir` | `str` | Required | Path to the APKTool project directory to clean |
| `backup` | `bool` | `True` | Create timestamped backups before removing directories |

### Cleaning Process

```mermaid
flowchart TB
    START["clean_project() called"]
    VALIDATE_DIR["Validate project directory exists"]
    INIT_LISTS["Initialize cleaned[] and backed_up[] lists"]
    ITERATE_DIRS["Iterate through dirs_to_clean: ['build', 'dist']"]
    CHECK_DIR_EXISTS["Check if directory exists"]
    CREATE_BACKUP["Create timestamped backup (if backup=True)"]
    REMOVE_DIR["shutil.rmtree(dir_path)"]
    UPDATE_LISTS["Update cleaned and backed_up lists"]
    RETURN_RESULTS["Return success with cleaned directories"]
    
    subgraph "Backup Logic"
        TIMESTAMP["int(time.time())"]
        BACKUP_PATH["'{dir_path}_backup_{timestamp}'"]
        SHUTIL_COPYTREE["shutil.copytree(dir_path, backup_path)"]
    end
    
    subgraph "Directories Cleaned"
        BUILD_DIR["build/ - Temporary build files"]
        DIST_DIR["dist/ - Output APK files"]
    end
    
    START --> VALIDATE_DIR
    VALIDATE_DIR --> INIT_LISTS
    INIT_LISTS --> ITERATE_DIRS
    ITERATE_DIRS --> CHECK_DIR_EXISTS
    CHECK_DIR_EXISTS --> CREATE_BACKUP
    CREATE_BACKUP --> REMOVE_DIR
    REMOVE_DIR --> UPDATE_LISTS
    UPDATE_LISTS --> RETURN_RESULTS
    
    CREATE_BACKUP --> TIMESTAMP
    TIMESTAMP --> BACKUP_PATH
    BACKUP_PATH --> SHUTIL_COPYTREE
    
    ITERATE_DIRS --> BUILD_DIR
    ITERATE_DIRS --> DIST_DIR
```

**Sources:** [apktool_mcp_server.py:708-758]()

### Backup Strategy

When `backup=True`, the clean tool creates timestamped backups:

```python
# Lines 737-742 from the source
backup_path = f"{dir_path}_backup_{int(time.time())}"
shutil.copytree(dir_path, backup_path)
backed_up.append({
    "original": dir_path,
    "backup": backup_path
})
```

This ensures that build artifacts can be recovered if needed, which is particularly useful during development and debugging.

**Sources:** [apktool_mcp_server.py:737-742]()

## Workspace Management

All lifecycle tools operate within a configurable workspace directory defined by the `WORKSPACE_DIR` variable. This provides isolation and organization for multiple APK projects.

### Workspace Configuration

```python
# Line 34 from the source
WORKSPACE_DIR = os.environ.get("APKTOOL_WORKSPACE", os.path.join("apktool_mcp_server_workspace"))
```

The workspace can be customized via the `APKTOOL_WORKSPACE` environment variable, defaulting to `apktool_mcp_server_workspace/` in the current directory.

**Sources:** [apktool_mcp_server.py:34-37]()

### Project Directory Structure

Each decoded APK creates a project directory with the following structure:

```
apktool_mcp_server_workspace/
├── [apk_name]/
│   ├── AndroidManifest.xml
│   ├── apktool.yml
│   ├── res/
│   │   ├── layout/
│   │   ├── values/
│   │   └── drawable/
│   ├── smali/
│   ├── smali_classes2/ (if present)
│   ├── build/ (temporary, cleaned)
│   └── dist/ (output, cleaned)
```

**Sources:** [apktool_mcp_server.py:103-104]()

## Error Handling and Logging

All lifecycle tools use the shared `run_command` helper function for consistent error handling and logging of APKTool operations.

### Command Execution Pattern

```mermaid
flowchart TB
    TOOL_CALL["Lifecycle tool called"]
    BUILD_COMMAND["Build apktool command array"]
    CALL_RUN_COMMAND["run_command(command, timeout=300)"]
    LOG_COMMAND["Log: 'Running command: {command}'"]
    SUBPROCESS_RUN["subprocess.run() with pipes and text=True"]
    HANDLE_RESULT["Handle success/error/timeout"]
    LOG_RESULT["Log: 'Command completed with return code {code}'"]
    RETURN_DICT["Return standardized result dictionary"]
    
    subgraph "Error Handling"
        CALLED_PROCESS_ERROR["subprocess.CalledProcessError"]
        TIMEOUT_EXPIRED["subprocess.TimeoutExpired"] 
        GENERAL_EXCEPTION["Exception"]
    end
    
    subgraph "Result Dictionary Format"
        SUCCESS_RESULT["{'success': True, 'stdout': str, 'stderr': str, 'returncode': int}"]
        ERROR_RESULT["{'success': False, 'error': str, 'stdout': str, 'stderr': str, 'returncode': int}"]
    end
    
    TOOL_CALL --> BUILD_COMMAND
    BUILD_COMMAND --> CALL_RUN_COMMAND
    CALL_RUN_COMMAND --> LOG_COMMAND
    LOG_COMMAND --> SUBPROCESS_RUN
    SUBPROCESS_RUN --> HANDLE_RESULT
    HANDLE_RESULT --> LOG_RESULT
    LOG_RESULT --> RETURN_DICT
    
    HANDLE_RESULT --> CALLED_PROCESS_ERROR
    HANDLE_RESULT --> TIMEOUT_EXPIRED
    HANDLE_RESULT --> GENERAL_EXCEPTION
    
    RETURN_DICT --> SUCCESS_RESULT
    RETURN_DICT --> ERROR_RESULT
```

**Sources:** [apktool_mcp_server.py:41-79]()

This standardized approach ensures that all APKTool operations provide consistent error reporting and logging for debugging and monitoring purposes.

---

# Page: Code Analysis Tools

# Code Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apktool_mcp_server.py](apktool_mcp_server.py)

</details>



This document covers the MCP tools provided by apktool-mcp-server for analyzing and manipulating Smali code within decoded APK projects. These tools enable AI assistants and developers to inspect, search, and modify the bytecode-level implementation of Android applications.

For APK lifecycle management (decoding, building, cleaning), see [APK Lifecycle Tools](#3.1). For Android resource analysis, see [Resource Management Tools](#3.3). For project metadata inspection, see [Project Inspection Tools](#3.4).

## Overview

The code analysis tools operate on Smali files, which are the human-readable representation of Android Dalvik bytecode generated when APKTool decodes an APK. These tools provide comprehensive access to the application's implementation logic, allowing for security analysis, reverse engineering, and code modification workflows.

```mermaid
graph TB
    subgraph "Decoded APK Project Structure"
        PROJECT_DIR["project_dir/"]
        SMALI_MAIN["smali/"]
        SMALI_CLASSES2["smali_classes2/"]
        SMALI_CLASSES3["smali_classes3/"]
        PACKAGE_DIRS["com/example/app/"]
        SMALI_FILES["MainActivity.smali<br/>Utils.smali<br/>Config.smali"]
    end
    
    subgraph "Code Analysis MCP Tools"
        LIST_DIRS[list_smali_directories]
        LIST_FILES[list_smali_files]
        GET_FILE[get_smali_file]
        MODIFY_FILE[modify_smali_file]
        SEARCH[search_in_files]
    end
    
    subgraph "Analysis Workflows"
        DIRECTORY_DISCOVERY["Directory Discovery"]
        CLASS_ENUMERATION["Class Enumeration"]
        CODE_INSPECTION["Code Inspection"]
        PATTERN_MATCHING["Pattern Matching"]
        CODE_MODIFICATION["Code Modification"]
    end
    
    PROJECT_DIR --> SMALI_MAIN
    PROJECT_DIR --> SMALI_CLASSES2
    PROJECT_DIR --> SMALI_CLASSES3
    SMALI_MAIN --> PACKAGE_DIRS
    PACKAGE_DIRS --> SMALI_FILES
    
    LIST_DIRS --> DIRECTORY_DISCOVERY
    LIST_FILES --> CLASS_ENUMERATION
    GET_FILE --> CODE_INSPECTION
    SEARCH --> PATTERN_MATCHING
    MODIFY_FILE --> CODE_MODIFICATION
    
    DIRECTORY_DISCOVERY --> LIST_FILES
    CLASS_ENUMERATION --> GET_FILE
    CODE_INSPECTION --> MODIFY_FILE
```

**Sources:** [apktool_mcp_server.py:239-346]()

## Smali Directory Discovery

### `list_smali_directories`

Enumerates all Smali directories within a decoded APK project. APKTool typically creates multiple Smali directories (`smali`, `smali_classes2`, etc.) when an APK contains multiple DEX files.

**Function Signature:** [apktool_mcp_server.py:239-272]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_dir` | str | Path to the decoded APKTool project directory |

**Return Structure:**
```json
{
  "success": true,
  "smali_dirs": ["smali", "smali_classes2", "smali_classes3"],
  "count": 3
}
```

The implementation scans for directories starting with "smali" prefix and validates they are actual directories [apktool_mcp_server.py:258-260]().

**Sources:** [apktool_mcp_server.py:239-272]()

## Class File Enumeration

### `list_smali_files`

Lists Smali class files within a specified Smali directory, with optional package filtering for targeted analysis.

**Function Signature:** [apktool_mcp_server.py:274-346]()

| Parameter | Type | Optional | Description |
|-----------|------|----------|-------------|
| `project_dir` | str | No | Path to the APKTool project directory |
| `smali_dir` | str | Yes | Smali directory name (default: "smali") |
| `package_prefix` | str | Yes | Package filter (e.g., "com.example") |

**Package Filtering Logic:**
When `package_prefix` is provided, the tool converts dot notation to filesystem paths [apktool_mcp_server.py:306](). For example, `com.example.app` becomes `smali/com/example/app/`.

**Return Structure:**
```json
{
  "success": true,
  "smali_files": [
    {
      "class_name": "com.example.MainActivity",
      "file_path": "/path/to/smali/com/example/MainActivity.smali",
      "rel_path": "com/example/MainActivity.smali"
    }
  ],
  "count": 1,
  "smali_dir": "smali",
  "package_prefix": "com.example"
}
```

The recursive file walk implementation [apktool_mcp_server.py:318-329]() converts filesystem paths back to Java class notation for consistent API responses.

**Sources:** [apktool_mcp_server.py:274-346]()

## Code Content Access

### `get_smali_file`

Retrieves the complete Smali bytecode content for a specified class by searching across all available Smali directories.

**Function Signature:** [apktool_mcp_server.py:348-401]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_dir` | str | Path to the APKTool project directory |
| `class_name` | str | Full Java class name (e.g., "com.example.MyClass") |

**Multi-Directory Search Strategy:**
The implementation searches across all detected Smali directories [apktool_mcp_server.py:369-371]() since classes may be distributed across multiple DEX files. The search converts Java class notation to filesystem paths [apktool_mcp_server.py:377]().

```mermaid
flowchart TD
    INPUT[class_name:<br/>"com.example.MainActivity"]
    
    subgraph "Directory Search"
        SCAN_DIRS["Scan for smali directories"]
        CHECK_SMALI1["Check smali/com/example/<br/>MainActivity.smali"]
        CHECK_SMALI2["Check smali_classes2/com/example/<br/>MainActivity.smali"]
        CHECK_SMALI3["Check smali_classes3/com/example/<br/>MainActivity.smali"]
    end
    
    subgraph "File Operations"
        READ_FILE["Read file content<br/>UTF-8 encoding"]
        RETURN_CONTENT["Return content +<br/>metadata"]
    end
    
    NOT_FOUND["Return error:<br/>searched_dirs list"]
    
    INPUT --> SCAN_DIRS
    SCAN_DIRS --> CHECK_SMALI1
    SCAN_DIRS --> CHECK_SMALI2
    SCAN_DIRS --> CHECK_SMALI3
    
    CHECK_SMALI1 -->|Found| READ_FILE
    CHECK_SMALI2 -->|Found| READ_FILE
    CHECK_SMALI3 -->|Found| READ_FILE
    
    CHECK_SMALI1 -->|Not Found| CHECK_SMALI2
    CHECK_SMALI2 -->|Not Found| CHECK_SMALI3
    CHECK_SMALI3 -->|Not Found| NOT_FOUND
    
    READ_FILE --> RETURN_CONTENT
```

**Sources:** [apktool_mcp_server.py:348-401]()

## Code Modification

### `modify_smali_file`

Modifies Smali bytecode content with optional backup functionality for safe code patching workflows.

**Function Signature:** [apktool_mcp_server.py:403-469]()

| Parameter | Type | Optional | Description |
|-----------|------|----------|-------------|
| `project_dir` | str | No | Path to the APKTool project directory |
| `class_name` | str | No | Full Java class name |
| `new_content` | str | No | Complete new Smali file content |
| `create_backup` | bool | Yes | Create .bak backup file (default: true) |

**Backup Strategy:**
When `create_backup` is true, the tool creates a backup with `.bak` extension [apktool_mcp_server.py:451-452]() using `shutil.copy2` to preserve metadata.

**File Location Logic:**
Uses the same multi-directory search pattern as `get_smali_file` [apktool_mcp_server.py:426-439]() to locate the target class file across Smali directories.

**Sources:** [apktool_mcp_server.py:403-469]()

## Pattern Search

### `search_in_files`

Performs text pattern matching across project files with configurable file type filtering and result limits.

**Function Signature:** [apktool_mcp_server.py:647-706]()

| Parameter | Type | Optional | Description |
|-----------|------|----------|-------------|
| `project_dir` | str | No | Path to the APKTool project directory |
| `search_pattern` | str | No | Text pattern to search for |
| `file_extensions` | List[str] | Yes | File extensions (default: [".smali", ".xml"]) |
| `max_results` | int | Yes | Result limit (default: 100) |

**Search Implementation:**
The tool performs recursive directory traversal [apktool_mcp_server.py:671-686]() with early termination when `max_results` is reached. Binary files are gracefully skipped using Unicode decode error handling [apktool_mcp_server.py:687-689]().

```mermaid
graph TD
    subgraph "Search Configuration"
        PATTERN["search_pattern"]
        EXTENSIONS["file_extensions<br/>['.smali', '.xml']"]
        MAX_RESULTS["max_results: 100"]
    end
    
    subgraph "File System Traversal"
        WALK["os.walk(project_dir)"]
        FILTER_EXT["Filter by extensions"]
        READ_FILE["Read file content"]
        PATTERN_MATCH["Pattern matching"]
    end
    
    subgraph "Result Processing"
        COLLECT["Collect matches"]
        LIMIT_CHECK["Check max_results"]
        REL_PATH["Calculate relative paths"]
    end
    
    subgraph "Error Handling"
        UNICODE_ERROR["UnicodeDecodeError:<br/>Skip binary files"]
        FILE_ERROR["Log read errors"]
    end
    
    PATTERN --> PATTERN_MATCH
    EXTENSIONS --> FILTER_EXT
    MAX_RESULTS --> LIMIT_CHECK
    
    WALK --> FILTER_EXT
    FILTER_EXT --> READ_FILE
    READ_FILE --> PATTERN_MATCH
    READ_FILE --> UNICODE_ERROR
    READ_FILE --> FILE_ERROR
    
    PATTERN_MATCH --> COLLECT
    COLLECT --> LIMIT_CHECK
    COLLECT --> REL_PATH
    
    LIMIT_CHECK -->|Reached| RETURN["Return results"]
    REL_PATH --> RETURN
```

**Sources:** [apktool_mcp_server.py:647-706]()

## Integration with Analysis Workflows

The code analysis tools integrate with the broader APKTool MCP ecosystem through the FastMCP server framework and shared workspace management.

**Workspace Integration:**
All tools operate within the `WORKSPACE_DIR` environment [apktool_mcp_server.py:34](), ensuring consistent project isolation and file path resolution.

**Error Handling Pattern:**
Each tool follows a consistent error handling pattern with structured responses containing `success` boolean flags and detailed error messages for debugging workflows.

**Sources:** [apktool_mcp_server.py:34](), [apktool_mcp_server.py:41-79]()

---

# Page: Resource Management Tools

# Resource Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apktool_mcp_server.py](apktool_mcp_server.py)

</details>



This document covers the three MCP tools provided by apktool-mcp-server for managing Android resources: `list_resources`, `get_resource_file`, and `modify_resource_file`. These tools enable inspection and modification of Android application resources such as layouts, drawables, strings, and other assets within decoded APK projects.

For APK decoding and building operations, see [APK Lifecycle Tools](#3.1). For Smali code analysis tools, see [Code Analysis Tools](#3.2). For manifest inspection and file search capabilities, see [Project Inspection Tools](#3.4).

## Overview

Android applications store their resources in the `res/` directory structure, organized by resource type (layout, drawable, values, etc.). The resource management tools provide programmatic access to these resources for AI-assisted analysis and modification workflows.

```mermaid
graph TB
    subgraph "Android Project Structure"
        PROJECT["project_dir/"]
        RES["res/"]
        LAYOUT["layout/"]
        DRAWABLE["drawable/"]  
        VALUES["values/"]
        OTHER["...other types/"]
        
        PROJECT --> RES
        RES --> LAYOUT
        RES --> DRAWABLE
        RES --> VALUES
        RES --> OTHER
    end
    
    subgraph "Resource Management Tools"
        LIST_RES["list_resources()"]
        GET_RES["get_resource_file()"]
        MODIFY_RES["modify_resource_file()"]
    end
    
    subgraph "Tool Interactions"
        LIST_RES --> |"Discovers"| LAYOUT
        LIST_RES --> |"Discovers"| DRAWABLE
        LIST_RES --> |"Discovers"| VALUES
        
        GET_RES --> |"Reads content"| LAYOUT
        GET_RES --> |"Reads content"| DRAWABLE
        GET_RES --> |"Reads content"| VALUES
        
        MODIFY_RES --> |"Writes content"| LAYOUT
        MODIFY_RES --> |"Writes content"| DRAWABLE  
        MODIFY_RES --> |"Writes content"| VALUES
    end
```

**Sources:** [apktool_mcp_server.py:471-645]()

## Resource Discovery Workflow

The typical workflow begins with resource discovery using `list_resources`, followed by content inspection with `get_resource_file`, and optional modifications via `modify_resource_file`.

```mermaid
flowchart TD
    START[("AI Request: Analyze Resources")] --> LIST_ALL["list_resources(project_dir)"]
    
    LIST_ALL --> RESOURCE_TYPES[("Resource Types:\nlayout/, drawable/,\nvalues/, etc.")]
    
    RESOURCE_TYPES --> LIST_SPECIFIC["list_resources(project_dir,\nresource_type='layout')"]
    
    LIST_SPECIFIC --> RESOURCE_FILES[("Specific Resources:\nactivity_main.xml,\nfragment_home.xml")]
    
    RESOURCE_FILES --> GET_CONTENT["get_resource_file(project_dir,\n'layout', 'activity_main.xml')"]
    
    GET_CONTENT --> CONTENT_ANALYSIS[("AI Analysis:\nUI structure,\nsecurity issues")]
    
    CONTENT_ANALYSIS --> MODIFY_DECISION{"Modifications\nNeeded?"}
    
    MODIFY_DECISION -->|Yes| MODIFY_FILE["modify_resource_file(project_dir,\n'layout', 'activity_main.xml',\nnew_content)"]
    
    MODIFY_DECISION -->|No| END_ANALYSIS[("Analysis Complete")]
    
    MODIFY_FILE --> BACKUP_CREATED[("Backup: activity_main.xml.bak")]
    MODIFY_FILE --> UPDATED_FILE[("Updated Resource")]
    
    BACKUP_CREATED --> END_ANALYSIS
    UPDATED_FILE --> END_ANALYSIS
```

**Sources:** [apktool_mcp_server.py:471-549](), [apktool_mcp_server.py:551-597](), [apktool_mcp_server.py:599-645]()

## Tool Reference

### list_resources

Lists resources in an APK project with optional filtering by resource type.

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_dir` | `str` | Path to the APKTool project directory |
| `resource_type` | `Optional[str]` | Optional resource type filter (e.g., "layout", "drawable") |

**Return Structure:**
```json
{
  "success": true,
  "resource_types": [
    {"type": "layout", "path": "res/layout", "count": 5},
    {"type": "drawable", "path": "res/drawable", "count": 12}
  ],
  "count": 2
}
```

When `resource_type` is specified, returns individual resource files:
```json
{
  "success": true,
  "resource_type": "layout",
  "resources": [
    {"name": "activity_main.xml", "path": "res/layout/activity_main.xml", "size": 2048}
  ],
  "count": 1
}
```

**Sources:** [apktool_mcp_server.py:471-549]()

### get_resource_file

Retrieves the content of a specific resource file.

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_dir` | `str` | Path to the APKTool project directory |
| `resource_type` | `str` | Resource type (e.g., "layout", "drawable") |
| `resource_name` | `str` | Name of the resource file |

**Return Structure:**
```json
{
  "success": true,
  "content": "<?xml version=\"1.0\" encoding=\"utf-8\"?>...",
  "path": "res/layout/activity_main.xml",
  "size": 2048
}
```

For binary resources:
```json
{
  "success": false,
  "error": "This appears to be a binary resource file and cannot be read as text",
  "path": "res/drawable/icon.png",
  "size": 4096,
  "is_binary": true
}
```

**Sources:** [apktool_mcp_server.py:551-597]()

### modify_resource_file

Modifies the content of a resource file with optional backup creation.

| Parameter | Type | Description |
|-----------|------|-------------|
| `project_dir` | `str` | Path to the APKTool project directory |
| `resource_type` | `str` | Resource type (e.g., "layout", "values") |
| `resource_name` | `str` | Name of the resource file |
| `new_content` | `str` | New content for the resource file |
| `create_backup` | `bool` | Whether to create backup (default: `True`) |

**Return Structure:**
```json
{
  "success": true,
  "message": "Successfully modified res/layout/activity_main.xml",
  "path": "res/layout/activity_main.xml",
  "backup_path": "res/layout/activity_main.xml.bak"
}
```

**Sources:** [apktool_mcp_server.py:599-645]()

## File System Integration

The resource management tools operate directly on the file system within the workspace directory structure. They integrate with the broader APKTool workflow by working on projects created by `decode_apk`.

```mermaid
graph TB
    subgraph "WORKSPACE_DIR"
        subgraph "project_name/"
            MANIFEST["AndroidManifest.xml"]
            YML["apktool.yml"]
            
            subgraph "res/"
                LAYOUT_DIR["layout/"]
                DRAWABLE_DIR["drawable/"]
                VALUES_DIR["values/"]
                
                subgraph "layout/"
                    ACTIVITY_XML["activity_main.xml"]
                    FRAGMENT_XML["fragment_home.xml"]
                end
                
                subgraph "drawable/"
                    ICON_PNG["icon.png"]
                    LOGO_PNG["logo.png"]
                end
                
                subgraph "values/"
                    STRINGS_XML["strings.xml"]
                    COLORS_XML["colors.xml"]
                end
            end
        end
    end
    
    subgraph "Tool Operations"
        LIST_OP["list_resources\nos.listdir(res_path)"]
        GET_OP["get_resource_file\nopen(resource_path, 'r')"]
        MODIFY_OP["modify_resource_file\nshutil.copy2() + open('w')"]
    end
    
    LIST_OP --> LAYOUT_DIR
    LIST_OP --> DRAWABLE_DIR
    LIST_OP --> VALUES_DIR
    
    GET_OP --> ACTIVITY_XML
    GET_OP --> STRINGS_XML
    
    MODIFY_OP --> ACTIVITY_XML
    MODIFY_OP --> STRINGS_XML
    
    MODIFY_OP --> |"Creates backup"| BACKUP["*.xml.bak"]
```

**Sources:** [apktool_mcp_server.py:34-37](), [apktool_mcp_server.py:484-549](), [apktool_mcp_server.py:565-597](), [apktool_mcp_server.py:615-645]()

## Error Handling

All resource management tools implement comprehensive error handling for common scenarios:

| Error Type | Cause | Tools Affected |
|------------|-------|----------------|
| Missing project directory | `project_dir` does not exist | All tools |
| Missing res/ directory | No resources decoded | `list_resources` |
| Invalid resource type | Resource type directory not found | `list_resources` (filtered) |
| Missing resource file | File does not exist | `get_resource_file`, `modify_resource_file` |
| Binary resource | File cannot be read as text | `get_resource_file` |
| File I/O errors | Permission or disk issues | All file operations |

**Sources:** [apktool_mcp_server.py:486-490](), [apktool_mcp_server.py:496-505](), [apktool_mcp_server.py:567-571](), [apktool_mcp_server.py:583-597](), [apktool_mcp_server.py:617-621]()

## Integration with Other Tools

Resource management tools work in conjunction with other MCP tool categories:

- **APK Lifecycle**: Use `decode_apk` to create the project structure before resource operations, then `build_apk` after modifications
- **Project Inspection**: Use `search_in_files` to find specific patterns within resource files
- **Code Analysis**: Resources often reference or are referenced by Smali code through resource IDs

The tools maintain consistency with the workspace pattern established by the `WORKSPACE_DIR` environment variable and follow the same error handling conventions as other MCP tools in the server.

**Sources:** [apktool_mcp_server.py:34-37](), [apktool_mcp_server.py:84-124](), [apktool_mcp_server.py:647-706]()

---

# Page: Project Inspection Tools

# Project Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apktool_mcp_server.py](apktool_mcp_server.py)

</details>



This document covers the project inspection tools provided by the apktool-mcp-server, which enable examination of decoded APK project metadata and content searching. These tools allow AI clients to understand the structure and configuration of Android applications without modifying any files.

For APK decoding and building operations, see [APK Lifecycle Tools](#3.1). For code analysis and modification capabilities, see [Code Analysis Tools](#3.2).

## Overview

The apktool-mcp-server provides three core inspection tools that operate on decoded APK projects:

| Tool | Purpose | Primary Use Case |
|------|---------|------------------|
| `get_manifest` | Extract AndroidManifest.xml content | Application metadata analysis |
| `get_apktool_yml` | Retrieve apktool configuration | Build settings and project info |
| `search_in_files` | Pattern-based file content search | Security auditing and code discovery |

These tools form the foundation for understanding APK project structure before performing analysis or modifications.

## Inspection Workflow

```mermaid
flowchart TD
    DecodedProject["Decoded APK Project\n(WORKSPACE_DIR)"] --> InspectionTools["Project Inspection Tools"]
    
    InspectionTools --> GetManifest["get_manifest()"]
    InspectionTools --> GetApktoolYml["get_apktool_yml()"] 
    InspectionTools --> SearchFiles["search_in_files()"]
    
    GetManifest --> ManifestFile["AndroidManifest.xml"]
    GetApktoolYml --> YmlFile["apktool.yml"]
    SearchFiles --> MatchingFiles["Matching Files List"]
    
    ManifestFile --> Analysis["AI Analysis\n- Permissions\n- Components\n- Intent Filters"]
    YmlFile --> BuildInfo["Build Configuration\n- Target SDK\n- Min SDK\n- Frameworks"]
    MatchingFiles --> PatternAnalysis["Pattern Analysis\n- Security Issues\n- API Usage\n- String References"]
    
    Analysis --> NextAction["Next Action Decision"]
    BuildInfo --> NextAction
    PatternAnalysis --> NextAction
    
    NextAction --> CodeAnalysis["Code Analysis Tools"]
    NextAction --> ResourceAnalysis["Resource Tools"]
    NextAction --> Modifications["Modification Tools"]
```

Sources: [apktool_mcp_server.py:169-202](), [apktool_mcp_server.py:204-237](), [apktool_mcp_server.py:647-706]()

## get_manifest Tool

The `get_manifest` tool extracts the AndroidManifest.xml content from a decoded APK project, providing access to critical application metadata.

### Function Signature
```python
async def get_manifest(project_dir: str) -> Dict
```

### Parameters
- `project_dir`: Path to the decoded APKTool project directory

### Implementation Details

The tool constructs the manifest path by joining the project directory with `"AndroidManifest.xml"` and performs validation before reading the file content.

```mermaid
flowchart LR
    Input["project_dir"] --> PathConstruction["os.path.join(project_dir,\n'AndroidManifest.xml')"]
    PathConstruction --> Validation["os.path.exists(manifest_path)"]
    Validation --> ReadFile["open(manifest_path, 'r',\nencoding='utf-8')"]
    ReadFile --> Response["{'success': True,\n'manifest': content,\n'path': manifest_path}"]
    
    Validation --> ErrorNotFound["{'success': False,\n'error': 'AndroidManifest.xml\nnot found in project_dir'}"]
    ReadFile --> ErrorRead["{'success': False,\n'error': 'Failed to read\nAndroidManifest.xml'}"]
```

Sources: [apktool_mcp_server.py:169-202]()

### Response Format

**Success Response:**
- `success`: `true`
- `manifest`: Complete AndroidManifest.xml content as string
- `path`: Full path to the manifest file

**Error Response:**
- `success`: `false`
- `error`: Descriptive error message

## get_apktool_yml Tool

The `get_apktool_yml` tool retrieves the apktool.yml configuration file, which contains build metadata generated during APK decoding.

### Function Signature
```python
async def get_apktool_yml(project_dir: str) -> Dict
```

### Implementation Architecture

```mermaid
graph TD
    ProjectDir["project_dir"] --> YmlPath["yml_path =\nos.path.join(project_dir, 'apktool.yml')"]
    YmlPath --> ExistsCheck["os.path.exists(yml_path)"]
    
    ExistsCheck -->|True| ReadOperation["with open(yml_path, 'r',\nencoding='utf-8') as f:\ncontent = f.read()"]
    ExistsCheck -->|False| NotFoundError["{'success': False,\n'error': 'apktool.yml not found\nin project_dir'}"]
    
    ReadOperation --> SuccessResponse["{'success': True,\n'content': content,\n'path': yml_path}"]
    ReadOperation --> ReadError["{'success': False,\n'error': 'Failed to read\napktool.yml: str(e)'}"]
```

Sources: [apktool_mcp_server.py:204-237]()

### Configuration Content

The apktool.yml file typically contains:
- `version`: APKTool version used for decoding
- `apkFileName`: Original APK filename
- `isFrameworkApk`: Framework application flag
- `usesFramework`: Framework dependencies
- `sdkInfo`: Target and minimum SDK versions
- `packageInfo`: Package metadata

## search_in_files Tool

The `search_in_files` tool provides pattern-based searching across project files, supporting security auditing and code discovery workflows.

### Function Signature
```python
async def search_in_files(project_dir: str, search_pattern: str, 
                         file_extensions: List[str] = [".smali", ".xml"], 
                         max_results: int = 100) -> Dict
```

### Search Algorithm

```mermaid
flowchart TD
    Parameters["search_pattern\nfile_extensions\nmax_results"] --> WalkStart["os.walk(project_dir)"]
    
    WalkStart --> FileLoop["for file in files"]
    FileLoop --> ExtensionCheck["any(file.endswith(ext)\nfor ext in file_extensions)"]
    
    ExtensionCheck -->|True| OpenFile["open(file_path, 'r',\nencoding='utf-8')"]
    ExtensionCheck -->|False| NextFile["Continue to next file"]
    
    OpenFile --> PatternSearch["search_pattern in content"]
    OpenFile --> UnicodeError["UnicodeDecodeError:\nSkip binary files"]
    
    PatternSearch -->|Found| AddResult["results.append({\n'file': rel_path,\n'path': file_path\n})"]
    PatternSearch -->|Not Found| NextFile
    
    AddResult --> MaxCheck["len(results) >= max_results"]
    MaxCheck -->|True| ReturnResults["Return results with\nmax_reached: True"]
    MaxCheck -->|False| NextFile
    
    NextFile --> FileLoop
    UnicodeError --> NextFile
```

Sources: [apktool_mcp_server.py:647-706]()

### Search Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `project_dir` | `str` | Required | APKTool project directory path |
| `search_pattern` | `str` | Required | Text pattern to search for |
| `file_extensions` | `List[str]` | `[".smali", ".xml"]` | File types to include in search |
| `max_results` | `int` | `100` | Maximum number of matching files to return |

### Response Structure

**Success Response:**
- `success`: `true`
- `results`: List of matching files with `file` (relative path) and `path` (absolute path)
- `count`: Number of matching files found
- `max_reached`: Boolean indicating if result limit was hit
- `search_pattern`: Echo of search pattern used
- `file_extensions`: Echo of extensions searched

## Integration with Workspace

All project inspection tools operate within the `WORKSPACE_DIR` environment, which is configurable via the `APKTOOL_WORKSPACE` environment variable.

```mermaid
graph LR
    WorkspaceDir["WORKSPACE_DIR\n(apktool_mcp_server_workspace/)"] --> Projects["Decoded APK Projects"]
    
    Projects --> Project1["project1/"]
    Projects --> Project2["project2/"]
    Projects --> ProjectN["projectN/"]
    
    Project1 --> Manifest1["AndroidManifest.xml"]
    Project1 --> Yml1["apktool.yml"]
    Project1 --> Files1["smali/, res/, etc."]
    
    Project2 --> Manifest2["AndroidManifest.xml"]
    Project2 --> Yml2["apktool.yml"]
    Project2 --> Files2["smali/, res/, etc."]
    
    Manifest1 --> GetManifest["get_manifest()"]
    Yml1 --> GetApktoolYml["get_apktool_yml()"]
    Files1 --> SearchInFiles["search_in_files()"]
```

Sources: [apktool_mcp_server.py:34](), [apktool_mcp_server.py:36-37]()

## Common Usage Patterns

### Security Analysis Workflow
1. Use `get_manifest` to analyze permissions and exported components
2. Use `search_in_files` to find sensitive API calls or hardcoded credentials
3. Use `get_apktool_yml` to understand build configuration and framework dependencies

### Application Profiling
1. Extract manifest for app metadata and version information
2. Search for specific string patterns or class references
3. Analyze build configuration for SDK targeting and compatibility

These inspection tools provide the foundation for understanding APK structure before proceeding with code analysis or modification operations.

---

# Page: Client Integrations

# Client Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides technical guidance for integrating apktool-mcp-server with different AI clients and development environments. It covers the common integration patterns, configuration requirements, and client-specific setup procedures.

For detailed installation instructions, see [Installation & Setup](#2). For information about specific MCP tools available through these integrations, see [MCP Tools Reference](#3).

## Integration Architecture Overview

The apktool-mcp-server supports multiple client integration patterns through the Model Context Protocol (MCP) using STDIO transport. All integrations follow a common architecture where clients communicate with the FastMCP server instance running `apktool_mcp_server.py`.

```mermaid
graph TB
    subgraph "Client Layer"
        CLAUDE["Claude Desktop Client"]
        CHERRY["Cherry Studio Client"] 
        ZIN["ZIN-MCP-Client + Ollama"]
        CUSTOM["Custom MCP Client"]
    end
    
    subgraph "Transport Layer"
        STDIO["STDIO Transport Protocol"]
        UV["uv Package Runner"]
    end
    
    subgraph "Server Layer"
        FASTMCP["FastMCP Server Instance"]
        MAIN_PY["apktool_mcp_server.py"]
    end
    
    subgraph "Configuration Files"
        CLAUDE_CONFIG["claude_desktop_config.json"]
        CHERRY_CONFIG["Cherry Studio MCP Settings"]
        ZIN_CONFIG["ZIN Client Config"]
    end
    
    subgraph "Core Engine"
        APKTOOL_CLI["APKTool CLI"]
        WORKSPACE["apktool_mcp_server_workspace/"]
    end
    
    %% Client connections
    CLAUDE --> CLAUDE_CONFIG
    CHERRY --> CHERRY_CONFIG
    ZIN --> ZIN_CONFIG
    
    %% Transport connections
    CLAUDE_CONFIG --> UV
    CHERRY_CONFIG --> UV
    ZIN_CONFIG --> STDIO
    CUSTOM --> STDIO
    
    %% Server execution
    UV --> MAIN_PY
    STDIO --> MAIN_PY
    MAIN_PY --> FASTMCP
    
    %% Backend connections
    FASTMCP --> APKTOOL_CLI
    FASTMCP --> WORKSPACE
```

Sources: [README.md:197-249]()

## Client Integration Patterns

The server supports two primary integration patterns based on the client architecture and execution environment.

### Desktop Application Pattern

Desktop AI applications like Claude Desktop and Cherry Studio use configuration files to define MCP server connections. These clients manage the server lifecycle and communicate via STDIO.

```mermaid
graph LR
    subgraph "Desktop_Client_Process"
        APP["AI Application"]
        MCP_HANDLER["MCP Client Handler"]
    end
    
    subgraph "Configuration"
        CONFIG["mcpServers Configuration"]
        COMMAND["command: uv"]
        ARGS["args: [--directory, path, run, apktool_mcp_server.py]"]
    end
    
    subgraph "Server_Process"
        UV_RUNNER["uv Process"]
        PYTHON_PROC["Python apktool_mcp_server.py"]
        FASTMCP_INSTANCE["FastMCP Server"]
    end
    
    subgraph "MCP_Tools"
        DECODE_APK["decode_apk"]
        GET_MANIFEST["get_manifest"] 
        BUILD_APK["build_apk"]
        OTHER_TOOLS["... 10 other tools"]
    end
    
    APP --> MCP_HANDLER
    MCP_HANDLER --> CONFIG
    CONFIG --> COMMAND
    CONFIG --> ARGS
    
    COMMAND --> UV_RUNNER
    ARGS --> UV_RUNNER
    UV_RUNNER --> PYTHON_PROC
    PYTHON_PROC --> FASTMCP_INSTANCE
    
    FASTMCP_INSTANCE --> DECODE_APK
    FASTMCP_INSTANCE --> GET_MANIFEST
    FASTMCP_INSTANCE --> BUILD_APK
    FASTMCP_INSTANCE --> OTHER_TOOLS
```

Sources: [README.md:212-226](), [README.md:238-247]()

### CLI Bridge Pattern

Command-line tools and local LLM setups use direct STDIO communication, often through bridge clients that handle the MCP protocol translation.

```mermaid
graph LR
    subgraph "Local_LLM_Stack"
        OLLAMA["Ollama Local LLM"]
        ZIN_CLIENT["zin-mcp-client"]
    end
    
    subgraph "STDIO_Communication"
        STDIN["Standard Input"]
        STDOUT["Standard Output"]
        STDERR["Standard Error"]
    end
    
    subgraph "Server_Direct"
        APKTOOL_SERVER["apktool_mcp_server.py"]
        FASTMCP_DIRECT["FastMCP STDIO Handler"]
    end
    
    OLLAMA --> ZIN_CLIENT
    ZIN_CLIENT --> STDIN
    ZIN_CLIENT --> STDOUT
    
    STDIN --> APKTOOL_SERVER
    STDOUT --> APKTOOL_SERVER
    APKTOOL_SERVER --> FASTMCP_DIRECT
    
    FASTMCP_DIRECT --> STDERR
```

Sources: [README.md:183-194]()

## Common Configuration Requirements

All client integrations share these technical requirements:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| `uv` executable | Must be in system PATH or specified absolutely | Package management and Python execution |
| `apktool_mcp_server.py` | Main server script | FastMCP server entry point |
| `apktool` CLI | System-wide installation | Backend APK processing |
| Working directory | Absolute path to server directory | Context for relative imports and resources |

### Universal Command Structure

All integrations use this command pattern:
```bash
uv --directory /path/to/apktool-mcp-server run apktool_mcp_server.py
```

The `--directory` flag ensures `uv` operates in the correct context for dependency resolution and script execution.

Sources: [README.md:216-222](), [README.md:242-247]()

## Client-Specific Integration Guides

### Claude Desktop Integration
Complete setup instructions for Claude Desktop including `claude_desktop_config.json` configuration examples. See [Claude Desktop Integration](#4.1).

### Cherry Studio Integration  
Configuration steps for Cherry Studio's MCP settings interface with stdio transport setup. See [Cherry Studio Integration](#4.2).

### Local LLM with Ollama
Using apktool-mcp-server with local LLMs through ZIN-MCP-Client bridge for offline development workflows. See [Local LLM with Ollama](#4.3).

## Integration Testing

To verify a client integration is working correctly, test these basic MCP tools:

1. `decode_apk` - Confirms APKTool CLI access and workspace setup
2. `list_smali_directories` - Validates project navigation 
3. `get_manifest` - Tests file system access and parsing

Each successful integration should expose all 13 MCP tools defined in the FastMCP server implementation.

Sources: [README.md:50-66]()

---

# Page: Claude Desktop Integration

# Claude Desktop Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the complete setup and configuration process for integrating `apktool-mcp-server` with Claude Desktop using the Model Context Protocol (MCP). This integration enables real-time APK analysis and reverse engineering capabilities directly within Claude Desktop conversations.

For other client integrations, see [Cherry Studio Integration](#4.2) and [Local LLM with Ollama](#4.3). For basic installation requirements, see [Installation & Setup](#2).

## Configuration Overview

Claude Desktop integration uses MCP's STDIO transport mechanism to communicate with `apktool-mcp-server`. The integration requires configuring the `claude_desktop_config.json` file to specify the server executable, working directory, and launch arguments.

**MCP Server Launch Architecture**

```mermaid
graph TB
    ClaudeDesktop["Claude Desktop Application"] --> ConfigFile["claude_desktop_config.json"]
    ConfigFile --> MCPConfig["mcpServers.apktool-mcp-server"]
    
    MCPConfig --> UVCommand["uv executable"]
    MCPConfig --> DirectoryArg["--directory argument"]
    MCPConfig --> RunCommand["run apktool_mcp_server.py"]
    
    UVCommand --> PythonProcess["Python Process"]
    DirectoryArg --> WorkspaceDir["apktool-mcp-server/"]
    RunCommand --> ServerScript["apktool_mcp_server.py"]
    
    PythonProcess --> STDIOTransport["STDIO MCP Transport"]
    ServerScript --> FastMCPServer["FastMCP Server Instance"]
    WorkspaceDir --> ProjectFiles["APKTool Project Files"]
    
    STDIOTransport <--> MCPProtocol["Model Context Protocol"]
    FastMCPServer --> MCPTools["13 MCP Tools"]
    
    MCPProtocol <--> ClaudeDesktop
```

Sources: [README.md:197-234]()

## Configuration File Setup

### Location by Operating System

The Claude Desktop configuration file location varies by operating system:

| Operating System | Configuration Path |
|------------------|-------------------|
| **Linux** | `~/.config/Claude/claude_desktop_config.json` |
| **Windows** | `%APPDATA%\Claude\claude_desktop_config.json` |
| **macOS** | `~/Library/Application Support/Claude/claude_desktop_config.json` |

### Configuration Schema

The configuration follows this JSON schema structure:

```json
{
    "mcpServers": {
        "apktool-mcp-server": {
            "command": "/<path>/<to>/uv",
            "args": [
                "--directory",
                "</PATH/TO/>apktool-mcp-server/",
                "run",
                "apktool_mcp_server.py"
            ]
        }
    }
}
```

**Configuration Parameters Breakdown**

```mermaid
graph LR
    Config["Configuration Object"] --> MCPServers["mcpServers"]
    MCPServers --> ServerName["apktool-mcp-server"]
    
    ServerName --> Command["command: uv executable path"]
    ServerName --> Args["args array"]
    
    Args --> DirectoryFlag["--directory"]
    Args --> WorkspacePath["apktool-mcp-server path"]
    Args --> RunAction["run"]
    Args --> ScriptName["apktool_mcp_server.py"]
    
    Command --> UVBinary["/usr/local/bin/uv"]
    WorkspacePath --> AbsolutePath["/home/user/apktool-mcp-server/"]
    ScriptName --> PythonScript["FastMCP server script"]
```

Sources: [README.md:212-226]()

## Step-by-Step Configuration

### Step 1: Locate Configuration File

Create or edit the Claude Desktop configuration file at the appropriate location for your operating system:

```bash
# Linux
nano ~/.config/Claude/claude_desktop_config.json

# Windows (PowerShell)
notepad $env:APPDATA\Claude\claude_desktop_config.json

# macOS
nano ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

### Step 2: Determine UV Executable Path

Find the absolute path to your `uv` executable:

```bash
# Find uv installation path
which uv
# Expected output: /usr/local/bin/uv or /home/user/.cargo/bin/uv
```

### Step 3: Configure Server Entry

Add the `apktool-mcp-server` configuration to your `claude_desktop_config.json`:

```json
{
    "mcpServers": {
        "apktool-mcp-server": {
            "command": "/usr/local/bin/uv",
            "args": [
                "--directory",
                "/home/user/apktool-mcp-server/",
                "run",
                "apktool_mcp_server.py"
            ]
        }
    }
}
```

Replace the paths with your actual system paths:
- `/usr/local/bin/uv` → your `uv` executable path
- `/home/user/apktool-mcp-server/` → your `apktool-mcp-server` directory path

Sources: [README.md:228-233]()

## Runtime Communication Flow

Once configured, Claude Desktop establishes communication with `apktool-mcp-server` through the following process:

**MCP Communication Protocol**

```mermaid
sequenceDiagram
    participant CD as "Claude Desktop"
    participant UV as "uv Process"
    participant Server as "apktool_mcp_server.py"
    participant FastMCP as "FastMCP Instance"
    participant APKTool as "APKTool CLI"
    
    CD->>UV: Launch with --directory args
    UV->>Server: Execute Python script
    Server->>FastMCP: Initialize server instance
    FastMCP->>CD: Establish STDIO MCP connection
    
    CD->>FastMCP: Request available tools
    FastMCP->>CD: Return 13 MCP tools list
    
    CD->>FastMCP: Call decode_apk tool
    FastMCP->>APKTool: Execute apktool d command
    APKTool->>FastMCP: Return decoded project
    FastMCP->>CD: Provide analysis results
```

Sources: [README.md:30-32](), [apktool_mcp_server.py]()

## Available MCP Tools

Once integrated, Claude Desktop has access to all 13 MCP tools provided by the server:

### APK Lifecycle Tools
- `decode_apk()` - Decode APK files using APKTool
- `build_apk()` - Build APK from decoded project
- `clean_project()` - Clean project directory

### Code Analysis Tools  
- `list_smali_directories()` - List smali directories
- `list_smali_files()` - List smali files with filtering
- `get_smali_file()` - Get smali file content
- `modify_smali_file()` - Modify smali file content

### Resource Management Tools
- `list_resources()` - List project resources
- `get_resource_file()` - Get resource file content
- `modify_resource_file()` - Modify resource files

### Project Inspection Tools
- `get_manifest()` - Get AndroidManifest.xml content
- `get_apktool_yml()` - Get apktool.yml metadata
- `search_in_files()` - Search patterns in files

Sources: [README.md:50-66]()

## Verification and Testing

### Verify Configuration

1. **Restart Claude Desktop** after configuration changes
2. **Check MCP Status** in Claude Desktop settings
3. **Test Tool Availability** by asking Claude: "What MCP tools are available?"

### Basic Functionality Test

Try these sample prompts to verify the integration:

```
"List all available MCP tools for APK analysis"
"Decode an APK file called sample.apk and create a project named test"
"Show me the AndroidManifest.xml from the test project"
```

### Troubleshooting Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Server not found | Incorrect `uv` path | Verify `which uv` output |
| Permission denied | Missing execute permissions | `chmod +x /path/to/uv` |
| Directory not found | Wrong workspace path | Use absolute path to apktool-mcp-server |
| APKTool not found | APKTool not in PATH | Install APKTool and verify `apktool -version` |

Sources: [README.md:150-155](), [README.md:197-201]()

## Advanced Configuration

### Multiple MCP Servers

You can configure multiple MCP servers alongside `apktool-mcp-server`:

```json
{
    "mcpServers": {
        "apktool-mcp-server": {
            "command": "/usr/local/bin/uv",
            "args": [
                "--directory",
                "/home/user/apktool-mcp-server/",
                "run",
                "apktool_mcp_server.py"
            ]
        },
        "other-mcp-server": {
            "command": "/path/to/other/server",
            "args": ["--config", "server.json"]
        }
    }
}
```

### Environment Variables

The server inherits environment variables from Claude Desktop's process, including:
- `PATH` (must include `apktool` executable)
- `HOME` (for workspace directory resolution)
- `JAVA_HOME` (if required by APKTool)

Sources: [README.md:212-226]()

---

# Page: Cherry Studio Integration

# Cherry Studio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the configuration and setup process for integrating apktool-mcp-server with Cherry Studio, an AI client that supports the Model Context Protocol (MCP). Cherry Studio provides an alternative interface to Claude Desktop for interacting with MCP servers and leverages the same underlying MCP tools for Android APK analysis.

For Claude Desktop integration, see [Claude Desktop Integration](#4.1). For local LLM integration using Ollama, see [Local LLM with Ollama](#4.3).

## Overview

Cherry Studio Integration Architecture

```mermaid
graph TB
    subgraph "Cherry Studio Client"
        CS_APP["Cherry Studio Application"]
        CS_CONFIG["MCP Configuration Panel"]
        CS_INTERFACE["Chat Interface"]
    end
    
    subgraph "MCP Connection Layer"
        STDIO_TRANSPORT["STDIO Transport Protocol"]
        UV_RUNNER["uv Package Manager"]
    end
    
    subgraph "apktool-mcp-server Runtime"
        MAIN_SCRIPT["apktool_mcp_server.py"]
        FASTMCP_SERVER["FastMCP Server Instance"]
        TOOL_REGISTRY["13 MCP Tools Registry"]
    end
    
    subgraph "Core Tools"
        APK_TOOLS["decode_apk, build_apk, clean_project"]
        SMALI_TOOLS["list_smali_directories, get_smali_file, modify_smali_file"]
        RESOURCE_TOOLS["list_resources, get_resource_file, modify_resource_file"]
        INSPECTION_TOOLS["get_manifest, get_apktool_yml, search_in_files"]
    end
    
    CS_APP --> CS_CONFIG
    CS_CONFIG --> CS_INTERFACE
    CS_INTERFACE --> STDIO_TRANSPORT
    
    STDIO_TRANSPORT --> UV_RUNNER
    UV_RUNNER --> MAIN_SCRIPT
    
    MAIN_SCRIPT --> FASTMCP_SERVER
    FASTMCP_SERVER --> TOOL_REGISTRY
    
    TOOL_REGISTRY --> APK_TOOLS
    TOOL_REGISTRY --> SMALI_TOOLS
    TOOL_REGISTRY --> RESOURCE_TOOLS
    TOOL_REGISTRY --> INSPECTION_TOOLS
```

Sources: [README.md:236-249]()

Cherry Studio connects to apktool-mcp-server using the STDIO transport protocol, which enables direct communication between the AI client and the MCP server. The connection is managed through the `uv` package manager, which handles the Python environment and dependency resolution for the server process.

## Configuration Requirements

The Cherry Studio MCP configuration requires specific parameters to establish the connection:

| Parameter | Value | Description |
|-----------|--------|-------------|
| Type | `stdio` | Communication protocol type |
| Command | `uv` | Package manager executable |
| Arguments | See below | Command-line arguments for server startup |

The arguments array must contain:
1. `--directory` - Specifies the working directory
2. `/path/to/apktool-mcp-server` - Absolute path to the server directory
3. `run` - uv subcommand to execute the script
4. `apktool_mcp_server.py` - The main server script filename

Sources: [README.md:239-247]()

## Step-by-Step Setup Process

### Prerequisites

Ensure the following components are installed and configured:

1. **APKTool CLI**: Verify installation with `apktool -version`
2. **uv Package Manager**: Install from https://github.com/astral-sh/uv
3. **apktool-mcp-server**: Downloaded and extracted from releases
4. **Cherry Studio**: Installed and running

### Configuration Steps

1. **Open Cherry Studio MCP Configuration**
   - Navigate to the MCP settings panel in Cherry Studio
   - Select "Add New MCP Server" or similar option

2. **Configure Connection Parameters**
   ```
   Type: stdio
   Command: uv
   ```

3. **Set Command Arguments**
   ```
   --directory
   /absolute/path/to/apktool-mcp-server
   run
   apktool_mcp_server.py
   ```

4. **Verify Path Configuration**
   - Replace `/absolute/path/to/apktool-mcp-server` with the actual directory path
   - Ensure the path contains `apktool_mcp_server.py`

5. **Test Connection**
   - Save the configuration
   - Restart Cherry Studio if required
   - Verify the MCP server appears as connected

Sources: [README.md:236-249]()

## Integration Workflow

Cherry Studio MCP Tool Execution Flow

```mermaid
flowchart TD
    USER_PROMPT["User Prompt in Cherry Studio"]
    
    subgraph "Cherry Studio Processing"
        INTENT_ANALYSIS["Intent Analysis"]
        TOOL_SELECTION["MCP Tool Selection"]
        PARAM_EXTRACTION["Parameter Extraction"]
    end
    
    subgraph "STDIO MCP Communication"
        MCP_REQUEST["MCP Tool Request"]
        STDIO_TRANSPORT["STDIO Transport"]
        SERVER_PROCESS["uv run apktool_mcp_server.py"]
    end
    
    subgraph "apktool-mcp-server Execution"
        TOOL_DISPATCHER["FastMCP Tool Dispatcher"]
        
        subgraph "Tool Categories"
            DECODE_APK["decode_apk"]
            GET_MANIFEST["get_manifest"] 
            LIST_SMALI["list_smali_directories"]
            GET_SMALI["get_smali_file"]
            SEARCH_FILES["search_in_files"]
        end
        
        APKTOOL_CLI["APKTool CLI Commands"]
        FILE_OPERATIONS["File System Operations"]
    end
    
    subgraph "Response Processing"
        RESULT_FORMAT["Format Response"]
        CONTEXT_UPDATE["Update Conversation Context"]
        USER_DISPLAY["Display to User"]
    end
    
    USER_PROMPT --> INTENT_ANALYSIS
    INTENT_ANALYSIS --> TOOL_SELECTION
    TOOL_SELECTION --> PARAM_EXTRACTION
    PARAM_EXTRACTION --> MCP_REQUEST
    
    MCP_REQUEST --> STDIO_TRANSPORT
    STDIO_TRANSPORT --> SERVER_PROCESS
    SERVER_PROCESS --> TOOL_DISPATCHER
    
    TOOL_DISPATCHER --> DECODE_APK
    TOOL_DISPATCHER --> GET_MANIFEST
    TOOL_DISPATCHER --> LIST_SMALI
    TOOL_DISPATCHER --> GET_SMALI
    TOOL_DISPATCHER --> SEARCH_FILES
    
    DECODE_APK --> APKTOOL_CLI
    GET_MANIFEST --> FILE_OPERATIONS
    LIST_SMALI --> FILE_OPERATIONS
    GET_SMALI --> FILE_OPERATIONS
    SEARCH_FILES --> FILE_OPERATIONS
    
    APKTOOL_CLI --> RESULT_FORMAT
    FILE_OPERATIONS --> RESULT_FORMAT
    RESULT_FORMAT --> CONTEXT_UPDATE
    CONTEXT_UPDATE --> USER_DISPLAY
```

Sources: [README.md:50-66](), [README.md:236-249]()

The workflow demonstrates how Cherry Studio processes user prompts and translates them into MCP tool calls. The server handles various APK analysis operations through the `apktool_mcp_server.py` script, which exposes 13 specialized tools for different aspects of Android reverse engineering.

## Configuration Validation

To verify that Cherry Studio is properly configured with apktool-mcp-server:

### Test Commands

1. **Basic Connectivity Test**
   ```
   List all available MCP tools
   ```

2. **APK Analysis Test**
   ```
   Decode the sample.apk file and create a project called test-project
   ```

3. **Project Inspection Test**
   ```
   Get the AndroidManifest.xml from the test-project
   ```

### Expected Tool Availability

Cherry Studio should recognize these MCP tools:

| Tool Category | Tool Names |
|--------------|------------|
| APK Lifecycle | `decode_apk`, `build_apk`, `clean_project` |
| Code Analysis | `list_smali_directories`, `list_smali_files`, `get_smali_file`, `modify_smali_file` |
| Resource Management | `list_resources`, `get_resource_file`, `modify_resource_file` |
| Project Inspection | `get_manifest`, `get_apktool_yml`, `search_in_files` |

Sources: [README.md:50-66]()

## Troubleshooting

### Common Configuration Issues

1. **uv Command Not Found**
   - Verify `uv` is installed and accessible in system PATH
   - Use absolute path to `uv` executable if needed

2. **Directory Path Errors**
   - Ensure path uses absolute (not relative) directory references
   - Verify `apktool_mcp_server.py` exists in the specified directory

3. **Permission Issues**
   - Check file permissions on the server directory
   - Ensure Cherry Studio has read/execute permissions

4. **APKTool Dependency**
   - Verify `apktool -version` works in terminal
   - Install APKTool if not available in system PATH

Sources: [README.md:150-155](), [README.md:236-249]()

## Comparison with Other Clients

| Feature | Cherry Studio | Claude Desktop | ZIN-MCP-Client |
|---------|---------------|----------------|----------------|
| Transport | STDIO | STDIO | STDIO |
| Command | `uv` | `uv` | Direct |
| Config Location | GUI Panel | JSON File | CLI Arguments |
| Local LLM Support | Varies | No | Yes (Ollama) |
| Setup Complexity | Medium | Medium | Low |

Sources: [README.md:197-249]()

The Cherry Studio integration provides a graphical configuration interface compared to Claude Desktop's JSON-based configuration, while maintaining compatibility with the same underlying MCP protocol and tool set.

---

# Page: Local LLM with Ollama

# Local LLM with Ollama

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the integration of `apktool-mcp-server` with local Large Language Models (LLMs) using Ollama and ZIN-MCP-Client. This setup provides an alternative to cloud-based AI clients like Claude Desktop, enabling fully local AI-powered Android APK analysis and reverse engineering workflows.

For cloud-based desktop client integrations, see [Claude Desktop Integration](#4.1) and [Cherry Studio Integration](#4.2). For general server architecture and MCP tools reference, see [Architecture](#1.1) and [MCP Tools Reference](#3).

## Overview

The local LLM integration enables users to leverage self-hosted language models for APK analysis while maintaining complete data privacy and control. This setup uses three key components:

- **Ollama**: Local LLM runtime environment
- **ZIN-MCP-Client**: CLI bridge that connects local LLMs to STDIO MCP servers  
- **apktool-mcp-server**: The MCP server providing APK analysis capabilities

This configuration is particularly valuable for security-sensitive environments, air-gapped systems, or users who prefer to keep their reverse engineering work completely local.

## Local LLM Architecture

```mermaid
graph TB
    subgraph "Local Development Environment"
        USER["User Queries"] 
        
        subgraph "Ollama Runtime"
            OLLAMA["ollama serve"]
            MODELS["Local Models<br/>llama3.1, qwen2.5, etc"]
        end
        
        subgraph "ZIN-MCP-Client Bridge"
            ZIN_CLI["zin-mcp-client CLI"]
            STDIO_HANDLER["STDIO MCP Handler"]
            LLM_INTERFACE["LLM API Interface"]
        end
        
        subgraph "apktool-mcp-server Process"
            MCP_SERVER["apktool_mcp_server.py"]
            FASTMCP["FastMCP STDIO Transport"]
            
            subgraph "13 MCP Tools"
                DECODE["decode_apk"]
                BUILD["build_apk"]
                GET_SMALI["get_smali_file"]
                MODIFY_SMALI["modify_smali_file"]
                SEARCH["search_in_files"]
                OTHERS["...8 more tools"]
            end
        end
        
        subgraph "File System"
            WORKSPACE["apktool_mcp_server_workspace/"]
            PROJECTS["Decoded APK Projects"]
            APKTOOL_CLI["APKTool CLI Binary"]
        end
    end
    
    USER --> ZIN_CLI
    ZIN_CLI --> LLM_INTERFACE
    LLM_INTERFACE --> OLLAMA
    OLLAMA --> MODELS
    
    MODELS --> OLLAMA
    OLLAMA --> LLM_INTERFACE
    LLM_INTERFACE --> STDIO_HANDLER
    STDIO_HANDLER --> MCP_SERVER
    
    MCP_SERVER --> FASTMCP
    FASTMCP --> DECODE
    FASTMCP --> BUILD
    FASTMCP --> GET_SMALI
    FASTMCP --> MODIFY_SMALI
    FASTMCP --> SEARCH
    FASTMCP --> OTHERS
    
    DECODE --> APKTOOL_CLI
    BUILD --> APKTOOL_CLI
    GET_SMALI --> WORKSPACE
    MODIFY_SMALI --> WORKSPACE
    SEARCH --> PROJECTS
    
    APKTOOL_CLI --> WORKSPACE
    WORKSPACE --> PROJECTS
```

**Local LLM Integration Architecture**

This architecture demonstrates how local LLMs communicate with `apktool-mcp-server` through the ZIN-MCP-Client bridge, enabling fully local APK analysis workflows without external API dependencies.

Sources: [README.md:183-196]()

## Prerequisites

Before setting up the local LLM integration, ensure the following components are installed and configured:

### Required Components

| Component | Purpose | Installation |
|-----------|---------|--------------|
| **APKTool** | Core APK decompilation engine | [APKTool Installation Guide](https://apktool.org/docs/install) |
| **Ollama** | Local LLM runtime | [Ollama Installation](https://ollama.ai) |
| **ZIN-MCP-Client** | STDIO MCP bridge | [ZIN-MCP-Client Repository](https://github.com/zinja-coder/zin-mcp-client) |
| **uv** | Python package manager | [UV Installation](https://github.com/astral-sh/uv) |
| **apktool-mcp-server** | MCP server | Current repository |

### System Verification

Verify that APKTool is properly configured in your environment:

```bash
# Test APKTool installation
apktool -version
```

Sources: [README.md:150-155]()

## Installation and Setup

### 1. Install apktool-mcp-server

Download and set up the MCP server following the standard installation process:

```bash
# Download from releases
# https://github.com/zinja-coder/apktool-mcp-server/releases

# Extract and navigate
unzip apktool-mcp-server-<version>.zip
cd apktool-mcp-server

# Install uv if needed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Optional: Set up virtual environment
uv venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# Install dependencies
uv pip install httpx fastmcp
```

### 2. Install and Configure Ollama

Set up Ollama with a suitable model for code analysis tasks:

```bash
# Install Ollama (varies by platform)
# See https://ollama.ai for platform-specific instructions

# Start Ollama service
ollama serve

# Pull a recommended model for code analysis
ollama pull llama3.1:8b
# or
ollama pull qwen2.5-coder:7b
```

### 3. Install ZIN-MCP-Client

The ZIN-MCP-Client acts as the bridge between Ollama and the MCP server:

```bash
# Visit https://github.com/zinja-coder/zin-mcp-client
# Follow the installation instructions for your platform
```

Sources: [README.md:147-181](), [README.md:183-196]()

## Usage Workflow

The local LLM workflow enables interactive APK analysis through natural language queries processed by your local model.

```mermaid
sequenceDiagram
    participant User
    participant ZIN_CLI as "ZIN-MCP-Client"
    participant Ollama
    participant MCP_Server as "apktool-mcp-server"
    participant APKTool
    participant FileSystem as "File System"
    
    User->>ZIN_CLI: "Decode APK sample.apk and analyze MainActivity"
    ZIN_CLI->>Ollama: Process user request
    Ollama->>ZIN_CLI: Generate MCP tool calls
    
    ZIN_CLI->>MCP_Server: decode_apk(apk_path="sample.apk", project_name="sample")
    MCP_Server->>APKTool: Execute apktool decode command
    APKTool->>FileSystem: Extract resources and smali files
    FileSystem-->>MCP_Server: Decode complete
    MCP_Server-->>ZIN_CLI: Project created successfully
    
    ZIN_CLI->>MCP_Server: get_smali_file(project="sample", class_name="MainActivity")
    MCP_Server->>FileSystem: Read MainActivity.smali
    FileSystem-->>MCP_Server: Smali file content
    MCP_Server-->>ZIN_CLI: Return smali code
    
    ZIN_CLI->>Ollama: Analyze smali code for vulnerabilities
    Ollama->>ZIN_CLI: Security analysis and recommendations
    ZIN_CLI-->>User: Display analysis results
```

**Local LLM Analysis Workflow**

This sequence shows how user queries are processed through the local LLM stack, utilizing MCP tools to perform actual APK operations while keeping all processing local.

### Example Usage Session

Here's a typical analysis session using the local LLM setup:

```bash
# Start the ZIN-MCP-Client with apktool-mcp-server
zin-mcp-client --server apktool-mcp-server

# Natural language queries (examples):
"Decode the APK file malware-sample.apk and name the project 'suspicious-app'"
"List all smali directories in the suspicious-app project"
"Show me the MainActivity.smali file and analyze it for potential security issues"
"Search for hardcoded URLs or API keys in all project files"
"Modify the MainActivity to add logging and rebuild the APK"
```

Sources: [README.md:70-143]()

## Technical Implementation Details

### STDIO MCP Communication

The local LLM setup uses STDIO (Standard Input/Output) transport for MCP communication, which differs from the HTTP-based transports used by some other clients.

```mermaid
graph LR
    subgraph "ZIN-MCP-Client Process"
        ZIN_MAIN["Main Process"]
        STDIN_HANDLER["STDIN Handler"]
        STDOUT_HANDLER["STDOUT Handler"] 
        MCP_CLIENT["MCP Client Logic"]
    end
    
    subgraph "apktool-mcp-server Process"
        FASTMCP_STDIO["FastMCP STDIO Transport"]
        SERVER_LOGIC["Server Logic"]
        TOOL_HANDLERS["Tool Handlers"]
    end
    
    subgraph "Communication Protocol"
        JSON_RPC["JSON-RPC Messages"]
        TOOL_CALLS["MCP Tool Calls"]
        RESPONSES["Tool Responses"]
    end
    
    ZIN_MAIN --> MCP_CLIENT
    MCP_CLIENT --> STDIN_HANDLER
    STDIN_HANDLER --> JSON_RPC
    JSON_RPC --> FASTMCP_STDIO
    
    FASTMCP_STDIO --> SERVER_LOGIC
    SERVER_LOGIC --> TOOL_HANDLERS
    TOOL_HANDLERS --> RESPONSES
    RESPONSES --> STDOUT_HANDLER
    STDOUT_HANDLER --> MCP_CLIENT
```

**STDIO MCP Transport Architecture**

The communication between ZIN-MCP-Client and `apktool-mcp-server` uses JSON-RPC messages over STDIO, enabling process-to-process communication without network dependencies.

### Server Initialization

The `apktool-mcp-server` initializes its FastMCP server with STDIO transport when launched by ZIN-MCP-Client:

- **Entry Point**: [apktool_mcp_server.py]() serves as the main executable
- **Transport**: FastMCP automatically detects STDIO mode when run in a pipe/subprocess context
- **Tool Registration**: All 13 MCP tools are registered during server startup
- **Workspace**: Creates `apktool_mcp_server_workspace/` directory for project management

### Model Recommendations

For optimal performance with APK analysis tasks, consider these Ollama models:

| Model | Size | Strengths | Use Case |
|-------|------|-----------|----------|
| **llama3.1:8b** | 4.7GB | General reasoning, code analysis | Balanced performance |
| **qwen2.5-coder:7b** | 4.2GB | Code-focused, security analysis | Code review and vulnerability detection |
| **codellama:13b** | 7.3GB | Advanced code understanding | Complex reverse engineering tasks |
| **llama3.1:70b** | 40GB+ | Highest quality analysis | High-end hardware only |

Sources: [README.md:183-196]()

## Performance and Resource Considerations

### System Requirements

Local LLM setups require significant computational resources:

- **Minimum RAM**: 8GB (for 7B models)
- **Recommended RAM**: 16GB+ (for larger models or concurrent operations)  
- **Storage**: 10-50GB for model files
- **CPU**: Multi-core processor with good single-thread performance

### Performance Optimization

- **Model Selection**: Choose the largest model your hardware can efficiently run
- **Memory Management**: Monitor system memory usage during large APK analysis
- **Concurrent Operations**: Be cautious with multiple simultaneous tool calls
- **Workspace Cleanup**: Regular cleanup of the `apktool_mcp_server_workspace/` directory

### Privacy and Security Benefits

The local LLM setup provides several advantages over cloud-based solutions:

- **Complete Data Privacy**: All APK analysis remains on your local machine
- **No Network Dependencies**: Works in air-gapped environments
- **Custom Models**: Use specialized or fine-tuned models for specific analysis tasks
- **Cost Control**: No per-query costs or API rate limits
- **Reproducible Results**: Consistent behavior across analysis sessions

Sources: [README.md:183-196]()

---

# Page: Development Guide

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

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidelines for contributing to the apktool-mcp-server project, including development environment setup, coding standards, testing procedures, and the pull request workflow. It covers the technical aspects of contributing code, documentation, and improvements to the MCP server that bridges APKTool with AI language models.

For issue reporting procedures and bug reporting templates, see [Issue Reporting](#5.2). For general project information and community guidelines, see [Community Guidelines](#6.2).

## Development Environment Setup

### Prerequisites and Dependencies

The apktool-mcp-server requires specific development tools and runtime dependencies to function correctly:

| Component | Version Requirement | Purpose |
|-----------|-------------------|---------|
| Python | 3.10+ | Core runtime environment |
| uv | Latest | Package management and virtual environments |
| APKTool | Latest | Android APK manipulation |
| FastMCP | Latest | MCP server framework |

### Local Development Setup

```mermaid
flowchart TD
    FORK["Fork Repository"] --> CLONE["git clone https://github.com/your-username/apktool-mcp-server.git"]
    CLONE --> BRANCH["git checkout -b feature-branch"]
    BRANCH --> VENV["uv venv create"]
    VENV --> INSTALL["uv pip install -r requirements.txt"]
    INSTALL --> APKTOOL_INSTALL["Install APKTool CLI"]
    APKTOOL_INSTALL --> WORKSPACE["mkdir apktool_mcp_server_workspace"]
    WORKSPACE --> TEST["Test installation"]
    TEST --> DEV["Ready for development"]
    
    subgraph "Verification Steps"
        TEST --> CHECK_PYTHON["python --version >= 3.10"]
        TEST --> CHECK_UV["uv --version"]
        TEST --> CHECK_APKTOOL["apktool --version"]
        TEST --> CHECK_SERVER["python apktool_mcp_server.py"]
    end
```

**Development Environment Workflow**

Sources: [CONTRIBUTING.md:52-56]()

## Contribution Workflow

### Code Organization Structure

The apktool-mcp-server follows a specific code organization that contributors must understand:

```mermaid
graph TB
    subgraph "Core Implementation"
        MAIN["apktool_mcp_server.py<br/>Main FastMCP server"]
        TOOLS["13 MCP Tool Functions"]
        HELPER["run_command helper function"]
    end
    
    subgraph "MCP Tool Categories"
        LIFECYCLE["APK Lifecycle Tools<br/>decode_apk, build_apk, clean_project"]
        CODE_TOOLS["Code Analysis Tools<br/>list_smali_*, get_smali_file, modify_smali_file"]
        RESOURCE_TOOLS["Resource Tools<br/>list_resources, get_resource_file, modify_resource_file"]
        INSPECT_TOOLS["Inspection Tools<br/>get_manifest, get_apktool_yml, search_in_files"]
    end
    
    subgraph "Configuration Files"
        PYPROJECT["pyproject.toml<br/>Project metadata"]
        README["README.md<br/>Usage documentation"]
        CONTRIB["CONTRIBUTING.md<br/>Contribution guidelines"]
    end
    
    subgraph "GitHub Templates"
        PR_TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md"]
        ISSUE_TEMPLATES[".github/ISSUE_TEMPLATE/*"]
    end
    
    MAIN --> TOOLS
    TOOLS --> LIFECYCLE
    TOOLS --> CODE_TOOLS
    TOOLS --> RESOURCE_TOOLS
    TOOLS --> INSPECT_TOOLS
    
    HELPER --> MAIN
```

**Code Entity Mapping to Implementation**

Sources: [CONTRIBUTING.md:1-63](), [.github/PULL_REQUEST_TEMPLATE.md:1-30]()

### Development Standards and Practices

#### Code Style Requirements

| Aspect | Requirement | Enforcement |
|--------|-------------|-------------|
| Function naming | snake_case for MCP tools | Manual review |
| Docstrings | Required for all MCP tools | PR checklist |
| Error handling | Structured error responses | Testing |
| Logging | Use structured logging | Code review |
| Type hints | Encouraged for new code | Manual review |

#### Commit Message Format

Follow atomic commit principles with clear, descriptive messages:

```
feat: add new search_in_files MCP tool
fix: handle missing apktool.yml gracefully  
docs: update tool parameter descriptions
refactor: extract common file validation logic
```

Sources: [CONTRIBUTING.md:20-26](), [CONTRIBUTING.md:42-50]()

## Testing and Quality Assurance

### Testing Requirements

Contributors must ensure their changes meet quality standards through comprehensive testing:

```mermaid
flowchart LR
    subgraph "Testing Layers"
        UNIT["Unit Tests<br/>Tool-specific logic"]
        INTEGRATION["Integration Tests<br/>APKTool CLI interaction"]
        E2E["End-to-End Tests<br/>Full MCP workflow"]
    end
    
    subgraph "Validation Steps"
        MANUAL["Manual Testing<br/>Real APK files"]
        REGRESSION["Regression Testing<br/>Existing functionality"]
        COMPAT["Compatibility Testing<br/>Different APK types"]
    end
    
    UNIT --> INTEGRATION
    INTEGRATION --> E2E
    E2E --> MANUAL
    MANUAL --> REGRESSION
    REGRESSION --> COMPAT
```

**Testing Workflow for Contributors**

#### Manual Testing Checklist

- [ ] Test with real APK files of different types
- [ ] Verify workspace cleanup functionality
- [ ] Test error scenarios (missing files, invalid APKs)
- [ ] Validate MCP tool parameter handling
- [ ] Check cross-platform compatibility

Sources: [CONTRIBUTING.md:28-32](), [.github/PULL_REQUEST_TEMPLATE.md:14-19]()

## Pull Request Process

### PR Workflow and Review Process

```mermaid
stateDiagram-v2
    [*] --> Draft: Create draft PR
    Draft --> Ready: Mark ready for review
    Ready --> InReview: Maintainer review
    InReview --> ChangesRequested: Issues found
    InReview --> Approved: Review passed
    ChangesRequested --> Draft: Fix issues
    Approved --> Merged: All checks pass
    Merged --> [*]
    
    note right of ChangesRequested
        Common issues:
        - Missing tests
        - Code style violations  
        - Breaking changes
        - Incomplete documentation
    end note
```

**Pull Request Lifecycle**

### PR Template Requirements

The project uses a structured PR template that contributors must complete:

| Section | Required Information | Validation |
|---------|---------------------|------------|
| Related Issues | Link to issue numbers | Manual |
| Summary of Changes | Bullet-point changes | Manual |
| Testing | Test execution checklist | Required |
| Checklist | Code style, docs, compatibility | Required |
| Additional Notes | Context and rationale | Optional |

#### PR Checklist Breakdown

From [.github/PULL_REQUEST_TEMPLATE.md:21-26]():

- [ ] Code follows project coding style
- [ ] Added tests for new features/fixes  
- [ ] Updated documentation as needed
- [ ] No breaking changes to existing functionality
- [ ] Rebased on latest `main` branch

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-30](), [CONTRIBUTING.md:34-40]()

## Community and Communication Standards

### Contribution Guidelines

#### Feature Development Process

1. **Pre-Development Discussion**: Open issue for large features
2. **Implementation**: Follow coding standards and patterns
3. **Documentation**: Update relevant wiki pages and README
4. **Testing**: Comprehensive test coverage
5. **Review**: Maintainer and community review

#### Acceptable Contribution Types

| Type | Examples | Review Process |
|------|----------|----------------|
| Bug Fixes | Tool error handling, edge cases | Standard PR |
| New MCP Tools | Additional APK analysis capabilities | Feature discussion |
| Performance | Optimization of existing tools | Benchmarking required |
| Documentation | Wiki updates, code comments | Expedited review |
| Infrastructure | Build, CI/CD improvements | Maintainer review |

### Communication Channels

For substantial contributions or architectural changes, initiate discussion through GitHub issues before implementation. This ensures alignment with project goals and prevents duplicate work.

Sources: [CONTRIBUTING.md:58-62]()

## Code Integration Points

### Adding New MCP Tools

When contributing new MCP tools, follow the established patterns in the main server file:

1. **Tool Registration**: Add tool to FastMCP server instance
2. **Parameter Validation**: Implement input validation
3. **Error Handling**: Use structured error responses  
4. **Documentation**: Add tool to README and wiki
5. **Testing**: Create comprehensive test cases

### Workspace Integration

New tools must respect the workspace management system and follow the established file organization patterns within `apktool_mcp_server_workspace/`.

Sources: [CONTRIBUTING.md:18-26]()

---

# Page: Issue Reporting

# Issue Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/documentation_template.md](.github/ISSUE_TEMPLATE/documentation_template.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/performance_template.md](.github/ISSUE_TEMPLATE/performance_template.md)
- [.github/ISSUE_TEMPLATE/question_template.md](.github/ISSUE_TEMPLATE/question_template.md)

</details>



This document provides guidance for reporting bugs, requesting features, and asking questions about the apktool-mcp-server project. It covers the available GitHub issue templates, how to choose the appropriate template, and best practices for providing useful information to help maintainers address your concerns effectively.

For information about contributing code changes, see [Contributing](#5.1). For security vulnerability reporting, see [Security Policy](#6.1).

## Available Issue Templates

The apktool-mcp-server project provides five structured issue templates to categorize different types of user feedback and requests. Each template is designed to capture specific information relevant to that issue type.

### Issue Template Categories

| Template | File Path | Label | Purpose |
|----------|-----------|-------|---------|
| Bug Report | `bug_report.md` | `bug` | Report functional issues or unexpected behavior |
| Feature Request | `feature_request.md` | `enhancement` | Suggest new MCP tools or functionality |
| Performance Issue | `performance_template.md` | `performance` | Report slow execution or resource usage problems |
| Documentation Issue | `documentation_template.md` | `documentation` | Report missing, unclear, or incorrect documentation |
| Question | `question_template.md` | `question` | Ask for help or clarification |

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-39](), [.github/ISSUE_TEMPLATE/feature_request.md:1-22](), [.github/ISSUE_TEMPLATE/performance_template.md:1-34](), [.github/ISSUE_TEMPLATE/documentation_template.md:1-19](), [.github/ISSUE_TEMPLATE/question_template.md:1-21]()

### Issue Template Selection Flow

```mermaid
flowchart TD
    START[["Need to report an issue?"]] --> TYPE_CHECK{"What type of issue?"}
    
    TYPE_CHECK -->|"Server crashes, tools fail, unexpected output"| BUG_TEMPLATE["bug_report.md<br/>Label: bug"]
    TYPE_CHECK -->|"Slow decode_apk, high memory usage, timeouts"| PERF_TEMPLATE["performance_template.md<br/>Label: performance"]  
    TYPE_CHECK -->|"Missing docs, unclear instructions, errors in wiki"| DOC_TEMPLATE["documentation_template.md<br/>Label: documentation"]
    TYPE_CHECK -->|"Need new MCP tool, enhance existing functionality"| FEAT_TEMPLATE["feature_request.md<br/>Label: enhancement"]
    TYPE_CHECK -->|"How to use, configuration help, usage questions"| QUESTION_TEMPLATE["question_template.md<br/>Label: question"]
    
    BUG_TEMPLATE --> BUG_INFO["Environment details<br/>Steps to reproduce<br/>Expected vs actual behavior<br/>Sample APK files<br/>Error logs"]
    
    PERF_TEMPLATE --> PERF_INFO["System specifications<br/>Performance measurements<br/>Execution times<br/>Memory/CPU usage<br/>Sample files"]
    
    DOC_TEMPLATE --> DOC_INFO["Location of issue<br/>What's unclear/missing<br/>Suggested improvements<br/>Additional context"]
    
    FEAT_TEMPLATE --> FEAT_INFO["Feature description<br/>Use case explanation<br/>Proposed implementation<br/>Alternative solutions"]
    
    QUESTION_TEMPLATE --> QUEST_INFO["Clear question statement<br/>Context and environment<br/>Research already done<br/>Additional information"]
    
    BUG_INFO --> SUBMIT[["Submit GitHub Issue"]]
    PERF_INFO --> SUBMIT
    DOC_INFO --> SUBMIT  
    FEAT_INFO --> SUBMIT
    QUEST_INFO --> SUBMIT
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-39](), [.github/ISSUE_TEMPLATE/performance_template.md:1-34](), [.github/ISSUE_TEMPLATE/documentation_template.md:1-19](), [.github/ISSUE_TEMPLATE/feature_request.md:1-22](), [.github/ISSUE_TEMPLATE/question_template.md:1-21]()

## Bug Report Guidelines

The `bug_report.md` template is used for reporting functional issues with the MCP server or any of its 13 tools. When filing a bug report, include comprehensive environment information to help maintainers reproduce the issue.

### Required Environment Information

The bug report template requests specific environment details:

- **APKTool Version**: Version of the underlying APKTool CLI being used
- **Plugin Version**: Version of apktool-mcp-server being run  
- **Operating System**: Specific OS version (Windows 11, macOS 14.4, Ubuntu 24.04)
- **Java Version**: JVM version for APKTool compatibility
- **Python Version**: For the FastMCP server environment

### Reproduction Steps and Evidence

Effective bug reports include:
- **Step-by-step reproduction**: Exact sequence of MCP tool calls
- **Sample files**: APK files that demonstrate the issue (sanitized of sensitive data)
- **Error logs**: Complete stack traces and error messages
- **Expected vs. actual behavior**: Clear comparison of what should happen

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-39]()

## Performance Issue Reporting

The `performance_template.md` template captures information about execution speed, memory usage, and resource consumption problems. Performance issues often relate to specific APK characteristics or system resource constraints.

### Performance Metrics to Include

- **Execution time measurements**: Actual vs. expected duration for operations
- **Memory usage**: RAM consumption during tool execution
- **CPU utilization**: Processor usage patterns
- **System specifications**: Hardware details that may impact performance
- **APK characteristics**: File size, complexity, number of classes/resources

### Common Performance Scenarios

Performance issues typically occur with:
- Large APK files during `decode_apk` operations
- Complex Smali code analysis using `get_smali_file` or `search_in_files`
- Resource-intensive `build_apk` operations
- Memory leaks during long-running analysis sessions

Sources: [.github/ISSUE_TEMPLATE/performance_template.md:1-34]()

## Feature Request Process

The `feature_request.md` template guides users through proposing new MCP tools or enhancements to existing functionality. Feature requests should align with the project's goal of enabling AI-assisted APK analysis.

### Feature Request Components

Effective feature requests include:
- **Clear feature description**: Specific functionality being requested
- **Use case justification**: Real-world scenarios where the feature adds value
- **Implementation proposal**: Technical approach or API design suggestions
- **Alternative analysis**: Other solutions considered and why they're insufficient

### MCP Tool Enhancement Areas

Common feature request categories:
- **New MCP tools**: Additional analysis capabilities beyond the existing 13 tools
- **Tool parameter expansion**: Additional options for existing tools like `decode_apk` or `search_in_files`
- **Output format improvements**: Enhanced data structures for AI consumption
- **Integration capabilities**: Better support for specific AI clients or workflows

Sources: [.github/ISSUE_TEMPLATE/feature_request.md:1-22]()

## Issue Lifecycle and Labels

GitHub issues follow a structured lifecycle with automatic labeling based on the template used. The label system helps maintainers triage and prioritize different types of requests.

```mermaid
graph TB
    subgraph "Issue Creation"
        TEMPLATES["GitHub Issue Templates"]
        AUTO_LABELS["Automatic Label Assignment"]
    end
    
    subgraph "Label Categories"
        BUG_LABEL["bug<br/>Functional problems"]
        ENHANCEMENT_LABEL["enhancement<br/>New features"] 
        PERFORMANCE_LABEL["performance<br/>Speed/resource issues"]
        DOCUMENTATION_LABEL["documentation<br/>Wiki/readme problems"]
        QUESTION_LABEL["question<br/>Usage help"]
    end
    
    subgraph "Triage Process"
        REVIEW["Maintainer Review"]
        PRIORITY["Priority Assignment"]
        MILESTONE["Milestone Planning"]
    end
    
    subgraph "Resolution"
        FIX["Code Fix/Implementation"]
        DOCUMENTATION["Doc Updates"]
        RESPONSE["Question Response"]
        CLOSE["Issue Closure"]
    end
    
    TEMPLATES --> AUTO_LABELS
    AUTO_LABELS --> BUG_LABEL
    AUTO_LABELS --> ENHANCEMENT_LABEL
    AUTO_LABELS --> PERFORMANCE_LABEL
    AUTO_LABELS --> DOCUMENTATION_LABEL
    AUTO_LABELS --> QUESTION_LABEL
    
    BUG_LABEL --> REVIEW
    ENHANCEMENT_LABEL --> REVIEW
    PERFORMANCE_LABEL --> REVIEW
    DOCUMENTATION_LABEL --> REVIEW
    QUESTION_LABEL --> REVIEW
    
    REVIEW --> PRIORITY
    PRIORITY --> MILESTONE
    MILESTONE --> FIX
    MILESTONE --> DOCUMENTATION
    MILESTONE --> RESPONSE
    
    FIX --> CLOSE
    DOCUMENTATION --> CLOSE
    RESPONSE --> CLOSE
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:5](), [.github/ISSUE_TEMPLATE/feature_request.md:5](), [.github/ISSUE_TEMPLATE/performance_template.md:5](), [.github/ISSUE_TEMPLATE/documentation_template.md:5](), [.github/ISSUE_TEMPLATE/question_template.md:5]()

## Best Practices for Issue Submission

### Before Submitting an Issue

1. **Search existing issues**: Check if your issue has already been reported
2. **Review documentation**: Ensure the behavior isn't already documented
3. **Test with minimal examples**: Isolate the problem to its essential components
4. **Gather diagnostics**: Collect logs, error messages, and system information

### Quality Issue Characteristics

High-quality issues share common characteristics:
- **Specific titles**: Use descriptive titles with relevant MCP tool names
- **Complete environment info**: Include all requested template fields
- **Reproducible steps**: Provide exact commands or tool invocations
- **Sample data**: Include sanitized APK files or code snippets when relevant
- **Clear expected outcomes**: Describe what should happen versus what actually occurs

### Security Considerations

When submitting issues:
- **Remove sensitive data**: Never include real API keys, passwords, or personal information in APK samples
- **Use test APKs**: Create minimal test cases rather than production applications
- **Follow security policy**: Report security vulnerabilities through the designated process, not public issues

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:32-33](), [.github/ISSUE_TEMPLATE/performance_template.md:30-31]()

---

# Page: Project Information

# Project Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This document provides essential information about the `apktool-mcp-server` project's legal framework, security policies, and community guidelines. It covers the project's licensing terms, vulnerability reporting procedures, code of conduct, and governance structure within the broader Zin's Reverse Engineering MCP Suite ecosystem.

For technical implementation details, see [Overview](#1). For development workflows and contribution processes, see [Development Guide](#5).

## Project Context and Governance

The `apktool-mcp-server` operates as a core component within Zin's Reverse Engineering MCP Suite, providing Model Context Protocol integration for APKTool functionality. The project maintains standard open-source governance practices with clear policies for security, community interaction, and legal compliance.

```mermaid
graph TB
    subgraph "Zin's Reverse Engineering MCP Suite"
        APKTOOL_MCP["apktool-mcp-server<br/>🎯 Current Project"]
        JADX_AI["JADX-AI-MCP"]
        JADX_MCP["JADX-MCP-Server"]
        ZIN_CLIENT["ZIN-MCP-Client"]
    end
    
    subgraph "Project Governance Framework"
        SECURITY["SECURITY.md<br/>Vulnerability Reporting"]
        CODE_OF_CONDUCT["CODE_OF_CONDUCT.md<br/>Community Standards"]
        LICENSE["LICENSE<br/>Apache 2.0"]
        GITHUB_REPO["GitHub Repository<br/>zinja-coder/apktool-mcp-server"]
    end
    
    subgraph "Community Interaction Points"
        ISSUES["GitHub Issues<br/>Bug Reports & Features"]
        DISCUSSIONS["GitHub Discussions<br/>Community Support"]
        SECURITY_ADVISORY["Security Advisories<br/>Vulnerability Reports"]
        PULL_REQUESTS["Pull Requests<br/>Code Contributions"]
    end
    
    APKTOOL_MCP --> SECURITY
    APKTOOL_MCP --> CODE_OF_CONDUCT
    APKTOOL_MCP --> LICENSE
    
    SECURITY --> SECURITY_ADVISORY
    CODE_OF_CONDUCT --> ISSUES
    CODE_OF_CONDUCT --> DISCUSSIONS
    CODE_OF_CONDUCT --> PULL_REQUESTS
    
    GITHUB_REPO --> ISSUES
    GITHUB_REPO --> DISCUSSIONS
    GITHUB_REPO --> SECURITY_ADVISORY
    GITHUB_REPO --> PULL_REQUESTS
    
    style APKTOOL_MCP fill:#e1f5fe
    style SECURITY fill:#ffebee
    style CODE_OF_CONDUCT fill:#f3e5f5
    style LICENSE fill:#e8f5e8
```

**Project Governance Structure**

| Aspect | Implementation | Reference |
|--------|----------------|-----------|
| Repository Management | GitHub-based with issue tracking | `github.com/zinja-coder/apktool-mcp-server` |
| Security Reporting | GitHub Security Advisories | [SECURITY.md:3-5]() |
| Community Standards | Contributor Covenant v2.0 | [CODE_OF_CONDUCT.md:1-129]() |
| Legal Framework | Apache License 2.0 | [LICENSE:1-202]() |
| Response Timeline | 3 working days for security issues | [SECURITY.md:5]() |

Sources: [SECURITY.md:1-6](), [CODE_OF_CONDUCT.md:1-129](), [LICENSE:1-202]()

## Security Policy

The project implements a structured vulnerability disclosure process through GitHub's security advisory system. Security issues require special handling to protect users while coordinating fixes.

```mermaid
flowchart TD
    START["Security Issue Discovered"] --> ADVISORY["Open GitHub Security Advisory<br/>github.com/zinja-coder/jadx-ai/security/advisories"]
    
    ADVISORY --> REPORT_DETAILS["Include Required Information:<br/>• Steps to reproduce<br/>• Affected versions<br/>• Known mitigations"]
    
    REPORT_DETAILS --> REVIEW["Project Team Review<br/>⏱️ Within 3 working days"]
    
    REVIEW --> CONFIRMED{"Issue Confirmed<br/>as Vulnerability?"}
    
    CONFIRMED -->|Yes| MITIGATION["Apply Required Mitigations"]
    CONFIRMED -->|No| RESPONSE["Provide Response<br/>and Close Advisory"]
    
    MITIGATION --> RELEASE["Include in Next Release"]
    RELEASE --> DISCLOSURE["Coordinate Public Disclosure"]
    
    RESPONSE --> END["Process Complete"]
    DISCLOSURE --> END
    
    style ADVISORY fill:#ffebee
    style REVIEW fill:#fff3e0
    style MITIGATION fill:#e8f5e8
    style RELEASE fill:#e1f5fe
```

**Security Policy Implementation**

| Component | Specification | Location |
|-----------|---------------|----------|
| Reporting Channel | GitHub Security Advisories | `github.com/zinja-coder/jadx-ai/security/advisories` |
| Response Timeline | 3 working days maximum | [SECURITY.md:5]() |
| Required Information | Steps, versions, mitigations | [SECURITY.md:5]() |
| Mitigation Timeline | Next release cycle | [SECURITY.md:5]() |

Sources: [SECURITY.md:1-6]()

## Community Guidelines

The project adopts the Contributor Covenant Code of Conduct version 2.0, establishing standards for community interaction and enforcement procedures.

**Community Standards Framework**

| Principle | Implementation | Enforcement |
|-----------|----------------|-------------|
| Inclusive Environment | Harassment-free participation | [CODE_OF_CONDUCT.md:5-10]() |
| Respectful Behavior | Empathy, constructive feedback | [CODE_OF_CONDUCT.md:17-26]() |
| Professional Conduct | No inappropriate behavior | [CODE_OF_CONDUCT.md:28-37]() |
| Community Leadership | Standards enforcement | [CODE_OF_CONDUCT.md:39-49]() |

**Enforcement Guidelines**

The community follows a graduated response system for code of conduct violations:

| Level | Impact | Consequence | Reference |
|-------|--------|-------------|-----------|
| 1. Correction | Inappropriate language | Private warning, possible public apology | [CODE_OF_CONDUCT.md:74-81]() |
| 2. Warning | Single incident/series | No interaction for specified period | [CODE_OF_CONDUCT.md:83-93]() |
| 3. Temporary Ban | Serious violations | Temporary community ban | [CODE_OF_CONDUCT.md:95-104]() |
| 4. Permanent Ban | Pattern of violations | Permanent community ban | [CODE_OF_CONDUCT.md:106-113]() |

**Reporting Mechanisms**

- Community violations: Report to community leaders via GitHub Discussions
- Privacy protection: All reports handled confidentially
- Investigation: Prompt and fair review of all complaints

Sources: [CODE_OF_CONDUCT.md:1-129]()

## License and Legal Framework

The `apktool-mcp-server` project is released under the Apache License 2.0, providing broad permissions for use, modification, and distribution while maintaining appropriate attribution requirements.

**Apache License 2.0 Key Provisions**

| Permission | Requirement | Limitation |
|------------|-------------|------------|
| Commercial Use | Include license copy | No warranty provided |
| Modification | Indicate changes made | No trademark rights |
| Distribution | Retain attribution notices | No patent protection beyond contributions |
| Private Use | Comply with redistribution terms | Limited liability protection |

**License Implementation Details**

- **Full Text**: [LICENSE:1-202]()
- **Copyright Statement**: Lines [LICENSE:189-191]()
- **Terms and Conditions**: [LICENSE:5-176]()
- **Attribution Requirements**: [LICENSE:94-121]()

**Redistribution Requirements**

When redistributing the software or derivative works:

1. **License Copy**: Include Apache License 2.0 text
2. **Attribution Notices**: Retain copyright, patent, trademark notices
3. **Modification Notices**: Mark changed files prominently
4. **NOTICE File**: Include if present in original work

**Patent Grant**

The license includes patent grants from contributors but terminates if patent litigation is initiated against the project or contributors regarding the licensed work.

Sources: [LICENSE:1-202]()

## Project Metadata

**Repository Information**

| Attribute | Value |
|-----------|-------|
| Repository | `github.com/zinja-coder/apktool-mcp-server` |
| License | Apache License 2.0 |
| Code of Conduct | Contributor Covenant v2.0 |
| Security Policy | GitHub Security Advisories |
| Issue Templates | GitHub Issues |

**Legal Compliance**

The project maintains compliance with open-source licensing requirements and provides clear frameworks for community participation and security vulnerability management.

Sources: [SECURITY.md:1-6](), [CODE_OF_CONDUCT.md:1-129](), [LICENSE:1-202]()

---

# Page: Security Policy

# Security Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)

</details>



This document outlines the security policies, vulnerability reporting procedures, and security considerations for the apktool-mcp-server project. It covers security aspects of the MCP server implementation, APK file handling, external command execution, and client interactions.

For information about contributing security improvements, see [Contributing](#5.1). For general community guidelines, see [Community Guidelines](#6.2).

## Vulnerability Reporting

### Reporting Process

Security vulnerabilities should be reported through GitHub's security advisory system to ensure responsible disclosure and coordinated response.

**Reporting Steps:**
1. Navigate to the [GitHub Security Advisories](https://github.com/zinja-coder/apktool-mcp-server/security/advisories) page
2. Click "New draft security advisory" 
3. Provide detailed information including:
   - Steps to reproduce the vulnerability
   - Affected versions and components
   - Potential impact and severity assessment
   - Known mitigations or workarounds

**Response Timeline:**
- Initial response: Within 3 working days
- Vulnerability confirmation: Within 5 working days  
- Mitigation deployment: At next scheduled release or emergency patch

### Vulnerability Scope

The following components are within scope for vulnerability reporting:

| Component | Description | Security Concerns |
|-----------|-------------|-------------------|
| MCP Server Core | FastMCP server implementation | Input validation, protocol security |
| Command Execution | `run_command` helper function | Command injection, privilege escalation |
| File Operations | File read/write operations | Path traversal, arbitrary file access |
| APK Processing | APKTool integration | Malicious APK handling |
| Workspace Management | Project isolation | Directory traversal |

Sources: [SECURITY.md:1-6]()

## Security Architecture

### Threat Model Overview

The apktool-mcp-server operates in a potentially hostile environment where it processes untrusted APK files and exposes file system operations to external clients.

```mermaid
graph TB
    subgraph "External Threats"
        MALICIOUS_APK["Malicious APK Files"]
        MALICIOUS_CLIENT["Compromised AI Client"]
        NETWORK_ATTACK["Network-based Attacks"]
    end
    
    subgraph "apktool-mcp-server Attack Surface"
        MCP_PROTOCOL["MCP Protocol Handler"]
        COMMAND_EXEC["run_command Helper"]
        FILE_OPS["File Operations"]
        WORKSPACE["Workspace Directory"]
    end
    
    subgraph "System Resources"
        FILESYSTEM["Host File System"]
        APKTOOL_CLI["APKTool Binary"]
        PYTHON_RUNTIME["Python Runtime"]
    end
    
    subgraph "Trust Boundaries"
        CLIENT_BOUNDARY["Client Trust Boundary"]
        PROCESS_BOUNDARY["Process Isolation"]
        FILESYSTEM_BOUNDARY["File System Boundary"]
    end
    
    %% Threat vectors
    MALICIOUS_APK --> FILE_OPS
    MALICIOUS_APK --> COMMAND_EXEC
    MALICIOUS_CLIENT --> MCP_PROTOCOL
    NETWORK_ATTACK --> MCP_PROTOCOL
    
    %% Attack surface
    MCP_PROTOCOL --> COMMAND_EXEC
    MCP_PROTOCOL --> FILE_OPS
    COMMAND_EXEC --> APKTOOL_CLI
    FILE_OPS --> WORKSPACE
    WORKSPACE --> FILESYSTEM
    
    %% Trust boundaries
    MCP_PROTOCOL -.-> CLIENT_BOUNDARY
    COMMAND_EXEC -.-> PROCESS_BOUNDARY
    WORKSPACE -.-> FILESYSTEM_BOUNDARY
```

Sources: [apktool_mcp_server.py:1-100]()

### Command Execution Security

The `run_command` helper function poses the highest security risk as it executes external APKTool commands with user-controlled parameters.

```mermaid
graph LR
    subgraph "MCP Tools"
        DECODE["decode_apk"]
        BUILD["build_apk"] 
        CLEAN["clean_project"]
    end
    
    subgraph "Command Construction"
        CMD_BUILDER["Command String Builder"]
        PARAM_VALIDATION["Parameter Validation"]
        PATH_SANITIZATION["Path Sanitization"]
    end
    
    subgraph "Execution Layer"
        RUN_COMMAND["run_command()"]
        SUBPROCESS["subprocess.run()"]
        SHELL_EXEC["Shell Execution"]
    end
    
    subgraph "Security Controls"
        INPUT_FILTER["Input Filtering"]
        PATH_RESTRICT["Path Restrictions"]
        TIMEOUT_LIMIT["Execution Timeout"]
        OUTPUT_CAPTURE["Output Capture"]
    end
    
    %% Data flow
    DECODE --> CMD_BUILDER
    BUILD --> CMD_BUILDER  
    CLEAN --> CMD_BUILDER
    
    CMD_BUILDER --> PARAM_VALIDATION
    PARAM_VALIDATION --> PATH_SANITIZATION
    PATH_SANITIZATION --> RUN_COMMAND
    
    RUN_COMMAND --> SUBPROCESS
    SUBPROCESS --> SHELL_EXEC
    
    %% Security controls
    PARAM_VALIDATION -.-> INPUT_FILTER
    PATH_SANITIZATION -.-> PATH_RESTRICT
    SUBPROCESS -.-> TIMEOUT_LIMIT
    SUBPROCESS -.-> OUTPUT_CAPTURE
```

Sources: [apktool_mcp_server.py:50-80]()

## Security Controls

### Input Validation

All MCP tool parameters must be validated before processing to prevent injection attacks and path traversal vulnerabilities.

**File Path Validation:**
- Restrict paths to workspace directory
- Reject paths containing `..` or absolute paths
- Validate file extensions for expected types

**Command Parameter Sanitization:**
- Escape shell metacharacters
- Validate APK file paths and names
- Restrict output directory locations

### Workspace Isolation

The workspace directory provides security isolation for APK processing operations.

| Security Measure | Implementation | Purpose |
|-----------------|----------------|---------|
| Directory Restriction | All operations confined to workspace | Prevent arbitrary file access |
| Unique Project Paths | Each APK gets isolated subdirectory | Prevent cross-project contamination |
| Cleanup Operations | `clean_project` removes temporary files | Prevent information leakage |
| Permission Controls | Workspace limited to current user | Restrict privilege escalation |

### APK File Security

Processing APK files presents unique security challenges as they may contain malicious code or exploit attempts.

```mermaid
graph TD
    subgraph "APK Security Pipeline"
        APK_INPUT["APK Input File"]
        VALIDATION["File Validation"]
        QUARANTINE["Quarantine Processing"]
        DECODE_SAFE["Safe Decoding"]
        ANALYSIS["Content Analysis"] 
        MODIFICATION["Controlled Modification"]
        REBUILD["Secure Rebuild"]
    end
    
    subgraph "Security Checks"
        SIZE_CHECK["File Size Limits"]
        TYPE_CHECK["File Type Validation"]
        CONTENT_SCAN["Content Scanning"]
        PATH_CHECK["Path Validation"]
    end
    
    subgraph "Isolation Measures"
        WORKSPACE_ISO["Workspace Isolation"]
        PROCESS_ISO["Process Isolation"]
        RESOURCE_LIMIT["Resource Limiting"]
    end
    
    APK_INPUT --> VALIDATION
    VALIDATION --> SIZE_CHECK
    VALIDATION --> TYPE_CHECK
    VALIDATION --> QUARANTINE
    
    QUARANTINE --> DECODE_SAFE
    DECODE_SAFE --> ANALYSIS
    ANALYSIS --> CONTENT_SCAN
    ANALYSIS --> PATH_CHECK
    
    ANALYSIS --> MODIFICATION
    MODIFICATION --> REBUILD
    
    %% Isolation controls
    QUARANTINE -.-> WORKSPACE_ISO
    DECODE_SAFE -.-> PROCESS_ISO
    ANALYSIS -.-> RESOURCE_LIMIT
```

Sources: [apktool_mcp_server.py:100-200]()

## Client Security Considerations

### MCP Protocol Security

The Model Context Protocol provides the communication layer between AI clients and the server, requiring careful security implementation.

**Client Authentication:**
- Currently operates via STDIO transport without authentication
- Relies on process-level isolation for security
- Future versions may implement token-based authentication

**Request Validation:**
- All tool requests must validate parameter schemas
- Implement rate limiting for resource-intensive operations
- Log suspicious request patterns

### Multi-Client Environment

The server supports multiple AI client integrations, each with different security profiles:

| Client Type | Security Model | Risk Level |
|-------------|----------------|------------|
| Claude Desktop | Local process, user context | Low |
| Cherry Studio | Local process, user context | Low |
| ZIN-MCP-Client + Ollama | Local LLM, extended chain | Medium |
| Remote AI Services | Network-based, external trust | High |

Sources: [README.md:1-50]()

## Operational Security

### Logging and Monitoring

Security-relevant events should be logged for audit and incident response purposes.

**Events to Log:**
- Command execution attempts and results
- File access operations outside workspace
- APK processing operations
- Client connection attempts
- Error conditions and exceptions

**Log Security:**
- Sanitize logged data to prevent log injection
- Implement log rotation to prevent disk exhaustion
- Secure log file permissions

### Incident Response

**Response Procedures:**
1. **Detection:** Monitor logs and system behavior for anomalies
2. **Containment:** Isolate affected workspace directories
3. **Eradication:** Remove malicious files and clean workspace
4. **Recovery:** Restore service with enhanced monitoring
5. **Lessons Learned:** Update security controls based on incident

### Security Updates

**Update Policy:**
- Security patches applied within 5 working days of confirmation
- Critical vulnerabilities trigger emergency releases
- Dependencies updated regularly via automated scanning
- APKTool binary updates evaluated for security impact

Sources: [SECURITY.md:1-6]()

---

# Page: Community Guidelines

# Community Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)

</details>



This document establishes the code of conduct and behavioral expectations for all participants in the apktool-mcp-server community. It covers interactions across all project spaces including GitHub repositories, issue tracking, pull requests, and community discussions.

For technical contribution guidelines, see [Contributing](#5.1). For security-related reporting procedures, see [Security Policy](#6.1). For bug reports and feature requests, see [Issue Reporting](#5.2).

## Community Pledge and Standards

The apktool-mcp-server community adopts the Contributor Covenant Code of Conduct version 2.0. All community members pledge to create a harassment-free experience regardless of age, disability, ethnicity, gender identity, experience level, education, socio-economic status, nationality, appearance, race, religion, or sexual orientation.

### Positive Behavior Standards

The following behaviors contribute to a healthy community environment:

| Behavior | Description |
|----------|-------------|
| **Empathy and Kindness** | Demonstrating understanding toward other community members |
| **Respectful Discourse** | Being respectful of differing opinions, viewpoints, and experiences |
| **Constructive Feedback** | Giving and gracefully accepting constructive criticism |
| **Accountability** | Accepting responsibility for mistakes and learning from them |
| **Community Focus** | Prioritizing what benefits the overall community |

### Unacceptable Behavior

The following behaviors are prohibited across all community spaces:

| Prohibited Action | Examples |
|-------------------|----------|
| **Harassment** | Sexualized language, unwanted sexual attention, trolling |
| **Personal Attacks** | Insulting comments, derogatory remarks, political attacks |
| **Privacy Violations** | Publishing private information without consent |
| **Professional Misconduct** | Any conduct inappropriate in a professional setting |

Sources: [CODE_OF_CONDUCT.md:17-37]()

## Community Spaces and Enforcement

### Project Community Architecture

```mermaid
graph TB
    subgraph "apktool-mcp-server Community Spaces"
        REPO[GitHub Repository<br/>"zinja-coder/apktool-mcp-server"]
        ISSUES[GitHub Issues<br/>"Bug Reports & Features"]
        DISCUSSIONS[GitHub Discussions<br/>"Community Q&A"]
        PR[Pull Requests<br/>"Code Contributions"]
        WIKI[Project Wiki<br/>"Documentation"]
    end
    
    subgraph "Code Spaces Under Guidelines"
        MAIN_SERVER[apktool_mcp_server.py<br/>"Main Server Code"]
        MCP_TOOLS[MCP Tool Functions<br/>"decode_apk, build_apk, etc."]
        DOCS[README.md<br/>"Project Documentation"]
        CONFIG[pyproject.toml<br/>"Project Configuration"]
    end
    
    subgraph "Community Leaders"
        MAINTAINERS[Project Maintainers<br/>"Code Review Authority"]
        MODERATORS[Community Moderators<br/>"Conduct Enforcement"]
    end
    
    subgraph "Broader Ecosystem"
        ZIN_SUITE[Zin MCP Suite<br/>"Related Projects"]
        MCP_PROTOCOL[Model Context Protocol<br/>"Technical Standards"]
    end
    
    REPO --> ISSUES
    REPO --> DISCUSSIONS
    REPO --> PR
    REPO --> WIKI
    
    PR --> MAIN_SERVER
    PR --> MCP_TOOLS
    PR --> DOCS
    PR --> CONFIG
    
    MAINTAINERS --> PR
    MODERATORS --> ISSUES
    MODERATORS --> DISCUSSIONS
    
    REPO -.-> ZIN_SUITE
    MAIN_SERVER -.-> MCP_PROTOCOL
    
    style REPO fill:#e3f2fd
    style MAINTAINERS fill:#fff3e0
    style MODERATORS fill:#f3e5f5
```

### Enforcement Scope

Community guidelines apply to all spaces where individuals represent the apktool-mcp-server project, including:

- GitHub repository interactions (issues, pull requests, discussions)
- Official communications using project email addresses
- Social media posts representing the project
- Online or offline events as project representatives

Sources: [CODE_OF_CONDUCT.md:51-57]()

## Enforcement Guidelines and Consequences

### Community Impact Assessment Workflow

```mermaid
graph TD
    REPORT[Conduct Violation Report] --> REVIEW[Community Leaders Review]
    
    REVIEW --> ASSESS{Assess Community Impact}
    
    ASSESS -->|Minor Violation| CORRECTION[Level 1: Correction<br/>"Private Warning"]
    ASSESS -->|Single Incident| WARNING[Level 2: Warning<br/>"Consequences for Continued Behavior"]
    ASSESS -->|Serious Violation| TEMP_BAN[Level 3: Temporary Ban<br/>"Time-Limited Community Exclusion"]
    ASSESS -->|Pattern of Violations| PERM_BAN[Level 4: Permanent Ban<br/>"Complete Community Exclusion"]
    
    CORRECTION --> PRIVATE_WARNING[Private Written Warning<br/>"Explanation of Violation"]
    WARNING --> INTERACTION_BAN[No Interaction Period<br/>"Specified Time Duration"]
    TEMP_BAN --> TEMP_EXCLUSION[Temporary Community Ban<br/>"All Public/Private Interaction Prohibited"]
    PERM_BAN --> PERM_EXCLUSION[Permanent Community Ban<br/>"Complete Project Exclusion"]
    
    PRIVATE_WARNING -.-> PUBLIC_APOLOGY[Public Apology May Be Requested]
    INTERACTION_BAN --> ESCALATION_CHECK{Violation During Ban?}
    TEMP_EXCLUSION --> ESCALATION_CHECK
    
    ESCALATION_CHECK -->|Yes| ESCALATE[Escalate to Higher Level]
    ESCALATION_CHECK -->|No| RESTORE[Community Status Restored]
    
    ESCALATE --> PERM_BAN
    
    style REPORT fill:#ffebee
    style ASSESS fill:#e8f5e8
    style CORRECTION fill:#fff3e0
    style WARNING fill:#ffeaa7
    style TEMP_BAN fill:#fdcb6e
    style PERM_BAN fill:#e17055
```

### Enforcement Consequences Table

| Level | Community Impact | Consequence | Duration |
|-------|------------------|-------------|----------|
| **1. Correction** | Inappropriate language or unprofessional behavior | Private written warning with explanation | Immediate |
| **2. Warning** | Single incident or series of violations | No interaction with involved parties | Specified period |
| **3. Temporary Ban** | Serious violation, sustained inappropriate behavior | Complete community interaction ban | Specified period |
| **4. Permanent Ban** | Pattern of violations, harassment, aggression | Permanent exclusion from community | Permanent |

Sources: [CODE_OF_CONDUCT.md:71-113]()

## Reporting and Investigation Process

### Violation Reporting

Instances of unacceptable behavior should be reported to community leaders through GitHub Discussions. All reports will be:

- Reviewed promptly and fairly
- Investigated with privacy protection for reporters
- Handled with appropriate confidentiality measures

### Community Leader Responsibilities

Community leaders have the authority to:

- Remove, edit, or reject contributions not aligned with the Code of Conduct
- Communicate moderation decisions when appropriate  
- Take corrective action for inappropriate, threatening, or harmful behavior
- Clarify and enforce behavioral standards consistently

Sources: [CODE_OF_CONDUCT.md:39-49](), [CODE_OF_CONDUCT.md:59-67]()

## Community Guidelines in Project Context

### Integration with Development Workflow

The community guidelines integrate with the apktool-mcp-server development process through:

| Development Activity | Community Guideline Application |
|---------------------|--------------------------------|
| **Code Reviews** | Respectful feedback on pull requests in [apktool_mcp_server.py]() |
| **Issue Triage** | Professional discourse when reporting bugs or requesting features |
| **MCP Tool Development** | Collaborative approach to extending the 13 MCP tools |
| **Documentation** | Constructive contributions to project wiki and README |
| **Testing** | Supportive community testing of APK analysis workflows |

### Ecosystem Collaboration

As part of Zin's Reverse Engineering MCP Suite, community guidelines extend to:

- Cross-project collaboration with related MCP servers
- Integration discussions with AI client developers
- Technical standards alignment with Model Context Protocol specifications
- Educational content creation for reverse engineering practices

Sources: [CODE_OF_CONDUCT.md:115-128]()

---

*This Code of Conduct is adapted from the Contributor Covenant, version 2.0. Community Impact Guidelines are inspired by Mozilla's enforcement practices.*

---

# Page: License & Funding

# License & Funding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [LICENSE](LICENSE)

</details>



This document covers the legal licensing terms for the apktool-mcp-server project and information about project funding and sponsorship opportunities. This includes the Apache 2.0 license terms, contribution requirements, and available funding platforms for supporting development.

For information about security policies and vulnerability reporting, see [Security Policy](#6.1). For community interaction guidelines, see [Community Guidelines](#6.2).

## License Terms

The apktool-mcp-server project is licensed under the Apache License Version 2.0, a permissive open-source license that allows broad usage while maintaining certain attribution requirements.

### License Overview

```mermaid
graph TB
    subgraph "Apache 2.0 License Rights"
        USE["Commercial Use"]
        MODIFY["Modification"]
        DISTRIBUTE["Distribution"]
        PRIVATE["Private Use"]
        PATENT["Patent Grant"]
    end
    
    subgraph "License Requirements"
        INCLUDE_LICENSE["Include License Copy"]
        STATE_CHANGES["State Changes"]
        INCLUDE_NOTICE["Include NOTICE File"]
        RETAIN_ATTRIBUTION["Retain Attribution"]
    end
    
    subgraph "License Limitations"
        NO_WARRANTY["No Warranty"]
        NO_LIABILITY["Limited Liability"]
        NO_TRADEMARK["No Trademark Rights"]
    end
    
    LICENSE_FILE[LICENSE:1-202] --> USE
    LICENSE_FILE --> MODIFY
    LICENSE_FILE --> DISTRIBUTE
    LICENSE_FILE --> PRIVATE
    LICENSE_FILE --> PATENT
    
    LICENSE_FILE --> INCLUDE_LICENSE
    LICENSE_FILE --> STATE_CHANGES
    LICENSE_FILE --> INCLUDE_NOTICE
    LICENSE_FILE --> RETAIN_ATTRIBUTION
    
    LICENSE_FILE --> NO_WARRANTY
    LICENSE_FILE --> NO_LIABILITY
    LICENSE_FILE --> NO_TRADEMARK
```

**Sources:** [LICENSE:1-202]()

### Key License Provisions

The Apache 2.0 license grants users extensive rights while maintaining minimal requirements:

| Permission | Description | License Reference |
|------------|-------------|-------------------|
| Commercial Use | Use the software for commercial purposes | [LICENSE:66-72]() |
| Modification | Create derivative works and modifications | [LICENSE:66-72]() |
| Distribution | Distribute copies of the original or modified work | [LICENSE:89-128]() |
| Patent Grant | Receive patent license from contributors | [LICENSE:73-87]() |
| Private Use | Use the software privately without distribution | [LICENSE:66-72]() |

### Attribution Requirements

When using or distributing apktool-mcp-server, you must comply with these attribution requirements:

```mermaid
flowchart TD
    DISTRIBUTION["Distributing apktool-mcp-server"] --> REQUIREMENTS{"Required Actions"}
    
    REQUIREMENTS --> LICENSE_COPY["Include Copy of LICENSE File"]
    REQUIREMENTS --> NOTICE_FILE["Include NOTICE File if Present"]
    REQUIREMENTS --> ATTRIBUTION["Retain Copyright Notices"]
    REQUIREMENTS --> STATE_CHANGES["Document Modifications"]
    
    LICENSE_COPY --> LICENSE_FILE["LICENSE:94-95"]
    NOTICE_FILE --> NOTICE_REF["LICENSE:106-121"]
    ATTRIBUTION --> COPYRIGHT_REF["LICENSE:100-103"]
    STATE_CHANGES --> CHANGES_REF["LICENSE:97-98"]
    
    subgraph "File References"
        LICENSE_FILE
        NOTICE_REF
        COPYRIGHT_REF
        CHANGES_REF
    end
```

**Sources:** [LICENSE:89-128]()

### Warranty Disclaimer

The Apache 2.0 license includes important disclaimers that users and integrators should understand:

- **No Warranty**: Software is provided "AS IS" without warranties of any kind ([LICENSE:143-151]())
- **Limited Liability**: Contributors are not liable for damages arising from software use ([LICENSE:153-163]())
- **Patent Termination**: Patent license terminates if you initiate patent litigation ([LICENSE:81-87]())

**Sources:** [LICENSE:143-174]()

## Funding & Sponsorship

The apktool-mcp-server project accepts funding through multiple platforms to support ongoing development and maintenance.

### Available Funding Platforms

```mermaid
graph LR
    subgraph "Funding Configuration"
        FUNDING_YML[".github/FUNDING.yml:1-5"]
    end
    
    subgraph "GitHub Sponsorship"
        GITHUB_SPONSOR["GitHub Sponsors"]
        GITHUB_USER["zinja-coder"]
    end
    
    subgraph "Ko-fi Support"
        KOFI_PLATFORM["Ko-fi Platform"]
        KOFI_USER["zinjacoder"]
    end
    
    FUNDING_YML --> GITHUB_SPONSOR
    FUNDING_YML --> KOFI_PLATFORM
    
    GITHUB_SPONSOR --> GITHUB_USER
    KOFI_PLATFORM --> KOFI_USER
    
    subgraph "Developer Support"
        RECURRING["Recurring Sponsorship"]
        ONE_TIME["One-time Donations"]
        CUSTOM["Custom Amounts"]
    end
    
    GITHUB_SPONSOR --> RECURRING
    GITHUB_SPONSOR --> ONE_TIME
    KOFI_PLATFORM --> ONE_TIME
    KOFI_PLATFORM --> CUSTOM
```

**Sources:** [.github/FUNDING.yml:1-5]()

### Platform Configuration

The project's funding configuration is defined in the GitHub funding file:

| Platform | Username | Configuration Reference |
|----------|----------|------------------------|
| GitHub Sponsors | `zinja-coder` | [.github/FUNDING.yml:3]() |
| Ko-fi | `zinjacoder` | [.github/FUNDING.yml:4]() |

### How Funding Supports Development

Funding contributions support several aspects of the apktool-mcp-server project:

- **Feature Development**: Implementation of new MCP tools and capabilities
- **Maintenance**: Bug fixes, dependency updates, and security patches
- **Documentation**: Comprehensive wiki maintenance and user guides
- **Integration Support**: Testing with various AI clients and platforms
- **Community**: Responding to issues and supporting users

**Sources:** [.github/FUNDING.yml:1-5]()

## License Compliance for Contributors

### Contribution Licensing

When contributing to apktool-mcp-server, all contributions are automatically licensed under the Apache 2.0 license terms:

```mermaid
flowchart TB
    CONTRIBUTOR["Code Contributor"] --> SUBMISSION["Submit Contribution"]
    
    SUBMISSION --> AUTO_LICENSE{"Automatic Licensing"}
    AUTO_LICENSE --> APACHE_TERMS["Apache 2.0 Terms Apply"]
    
    subgraph "License Sections"
        CONTRIBUTION_DEF["Contribution Definition:LICENSE:48-60"]
        SUBMISSION_TERMS["Submission Terms:LICENSE:130-136"]
        CONTRIBUTOR_DEF["Contributor Definition:LICENSE:62-64"]
    end
    
    AUTO_LICENSE --> CONTRIBUTION_DEF
    AUTO_LICENSE --> SUBMISSION_TERMS
    AUTO_LICENSE --> CONTRIBUTOR_DEF
    
    APACHE_TERMS --> COPYRIGHT_GRANT["Copyright License Grant"]
    APACHE_TERMS --> PATENT_GRANT["Patent License Grant"]
```

**Sources:** [LICENSE:48-64](), [LICENSE:130-136]()

### Third-Party Dependencies

Contributors should be aware of license compatibility when adding dependencies:

- All dependencies must be compatible with Apache 2.0 license
- Popular compatible licenses include MIT, BSD, and other permissive licenses
- GPL-licensed dependencies are generally not compatible
- Check license compatibility before adding new dependencies

**Sources:** [LICENSE:1-202]()

## Legal Considerations

### Trademark Usage

The Apache 2.0 license does not grant rights to use trademarks, trade names, or service marks of the project:

- Project name usage should follow reasonable and customary practices
- Commercial products should not imply endorsement without permission
- Trademark usage is limited to describing the origin of the work

**Sources:** [LICENSE:138-141]()

### International Usage

The Apache 2.0 license is designed to be internationally applicable:

- License terms apply regardless of jurisdiction
- Patent grants are worldwide and royalty-free
- Distribution rights are not geographically limited
- Local law requirements may still apply

**Sources:** [LICENSE:66-87]()