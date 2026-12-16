<!-- source: DeepWiki mcp.deepwiki.com · repo zinja-coder/apktool-mcp-server · page 2 Installation & Setup · fetched 2026-11-16 -->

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

