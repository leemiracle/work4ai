<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 2 Getting Started · fetched 2026-12-09 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides step-by-step instructions for installing, configuring, and setting up the AllVoiceLab Model Context Protocol (MCP) server. The guide covers installation via `uvx`, environment configuration, and integration with MCP clients such as Claude Desktop and Cursor.

For detailed information about the available tools and their capabilities, see [Tools Reference](#4). For advanced configuration options and regional settings, see [Configuration](#6).

## Prerequisites

Before installing the AllVoiceLab MCP server, ensure you have the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥ 3.11 | Runtime environment |
| uv | Latest | Package manager and execution |
| AllVoiceLab API Key | Valid | Authentication with AllVoiceLab services |

### API Key and Regional Configuration

The AllVoiceLab MCP server requires an API key that corresponds to your regional endpoint. **Important**: API keys and domains must match the same region to avoid authentication errors.

| Region | API Key Source | API Domain |
|--------|---------------|------------|
| Global | [AllVoiceLab Global](https://www.allvoicelab.com/workbench/api-keys) | `https://api.allvoicelab.com` |
| Mainland China | [AllVoiceLab China](https://www.allvoicelab.cn/workbench/api-keys) | `https://api.allvoicelab.cn` |

Sources: [README.md:39-46]()

## Installation Process

The installation process involves installing the `uv` package manager and then using it to install the AllVoiceLab MCP package.

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckUV["Check uv Installation"]
    CheckUV -->|Not Installed| InstallUV["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    CheckUV -->|Already Installed| VerifyPython["Verify Python ≥ 3.11"]
    InstallUV --> VerifyPython
    VerifyPython --> InstallMCP["uvx allvoicelab-mcp"]
    InstallMCP --> Verify["Verify Installation"]
    Verify --> Complete["Installation Complete"]
    
    subgraph "Package Details"
        PackageName["allvoicelab-mcp"]
        EntryPoint["allvoicelab_mcp.server:main"]
        Dependencies["mcp[cli]>=1.6.0<br/>requests>=2.32.3"]
    end
    
    InstallMCP -.-> PackageName
    PackageName -.-> EntryPoint
    PackageName -.-> Dependencies
```

### Step 1: Install uv Package Manager

Install the `uv` package manager if not already available:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Step 2: Install AllVoiceLab MCP Server

The MCP server is distributed as a Python package and can be executed directly via `uvx`:

```bash
uvx allvoicelab-mcp
```

This command will automatically download and install the package with all dependencies when first executed by an MCP client.

Sources: [README.md:40](), [pyproject.toml:30-31]()

## Environment Configuration

The AllVoiceLab MCP server requires specific environment variables for proper operation. These variables control API authentication, regional endpoints, and file storage locations.

```mermaid
flowchart LR
    subgraph "Required Environment Variables"
        APIKey["ALLVOICELAB_API_KEY<br/>Authentication token"]
        APIDomain["ALLVOICELAB_API_DOMAIN<br/>Regional endpoint URL"]
    end
    
    subgraph "Optional Environment Variables"
        BasePath["ALLVOICELAB_BASE_PATH<br/>Output file directory<br/>(default: user home)"]
    end
    
    subgraph "AllVoiceLab Client Usage"
        ClientInit["client/all_voice_lab.py<br/>AllVoiceLab.__init__()"]
        APIRequests["HTTP requests to<br/>configured domain"]
        FileOperations["File I/O operations<br/>in base path"]
    end
    
    APIKey --> ClientInit
    APIDomain --> ClientInit
    BasePath --> FileOperations
    ClientInit --> APIRequests
```

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `ALLVOICELAB_API_KEY` | Your AllVoiceLab API authentication key | `avl_key_1234567890abcdef` |
| `ALLVOICELAB_API_DOMAIN` | Regional API endpoint URL | `https://api.allvoicelab.com` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `ALLVOICELAB_BASE_PATH` | Directory for storing output files | User home directory |

Sources: [README.md:58-61](), [README.md:41-46]()

## MCP Client Setup

The AllVoiceLab MCP server integrates with various MCP clients through standardized configuration. Each client requires adding the server configuration to their respective settings files.

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude Desktop/Cursor)"
    participant Config as "claude_desktop_config.json"
    participant UVX as "uvx command"
    participant Server as "allvoicelab_mcp.server:main"
    participant AllVoiceLab as "AllVoiceLab API"
    
    Client->>Config: "Read MCP server configuration"
    Config->>UVX: "Launch: uvx allvoicelab-mcp"
    UVX->>Server: "Execute main() function"
    Server->>Server: "Initialize FastMCP server"
    Server->>Server: "Register tools from tools/ modules"
    Note over Client,AllVoiceLab: "Server ready for tool execution"
    Client->>Server: "Call MCP tool (e.g., text_to_speech)"
    Server->>AllVoiceLab: "Forward API request with auth"
    AllVoiceLab->>Server: "Return result"
    Server->>Client: "Return formatted response"
```

### Claude Desktop Configuration

Add the following configuration to your Claude Desktop settings:

1. Navigate to: **Claude > Settings > Developer > Edit Config**
2. Edit the `claude_desktop_config.json` file:

```json
{
  "mcpServers": {
    "AllVoiceLab": {
      "command": "uvx",
      "args": ["allvoicelab-mcp"],
      "env": {
        "ALLVOICELAB_API_KEY": "<insert-your-api-key-here>",
        "ALLVOICELAB_API_DOMAIN": "<insert-api-domain-here>",
        "ALLVOICELAB_BASE_PATH": "<optional-output-directory>"
      }
    }
  }
}
```

**Windows Users**: Enable "Developer Mode" in Claude Desktop by clicking **Help** in the hamburger menu and selecting **Enable Developer Mode**.

### Cursor Configuration

1. Navigate to: **Cursor > Preferences > Cursor Settings > MCP**
2. Click **Add new global MCP Server**
3. Use the same configuration structure as shown above for Claude Desktop

Sources: [README.md:48-72]()

## Verification and Testing

After completing the installation and configuration, verify that the MCP server is working correctly.

### Basic Connectivity Test

1. Restart your MCP client (Claude Desktop/Cursor)
2. Look for the AllVoiceLab tools in the available tools list
3. Test with a simple command: "Convert 'Hello World' to speech"

### Available Tools Verification

The server should register the following tools upon successful startup:

| Tool Category | Tool Names |
|---------------|------------|
| Voice Processing | `text_to_speech`, `speech_to_speech`, `clone_voice` |
| Video Processing | `video_translation_dubbing`, `remove_subtitle`, `download_dubbing_audio` |
| Text Processing | `text_translation`, `subtitle_extraction` |
| Internal Tools | `get_models`, `get_voices` |

### Log File Locations

Monitor the server logs for troubleshooting:

| Platform | Log File Path |
|----------|---------------|
| Windows | `C:\Users\<Username>\.mcp\allvoicelab_mcp.log` |
| macOS/Linux | `~/.mcp/allvoicelab_mcp.log` |

Sources: [README.md:75-86](), [README.md:154-160]()

## Next Steps

Once the AllVoiceLab MCP server is successfully installed and configured:

1. **Explore Available Tools**: Review the comprehensive tool documentation in [Tools Reference](#4)
2. **Learn System Architecture**: Understand the server's internal structure in [System Architecture](#3)
3. **Advanced Configuration**: Configure regional settings and customization options in [Configuration](#6)
4. **Development Setup**: Set up a development environment using [Development Guide](#8)

The server is now ready to process voice, video, and text operations through your MCP client interface.

Sources: [README.md:87-153]()

---

