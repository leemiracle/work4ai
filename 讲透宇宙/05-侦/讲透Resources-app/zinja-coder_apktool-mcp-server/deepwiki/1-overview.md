<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/apktool-mcp-server · page 1 Overview · fetched 2026-11-16 -->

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

