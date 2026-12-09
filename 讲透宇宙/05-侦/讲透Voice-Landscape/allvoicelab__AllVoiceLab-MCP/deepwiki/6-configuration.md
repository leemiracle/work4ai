<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 6 Configuration · fetched 2026-12-09 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers all configuration aspects of the AllVoiceLab MCP server, including environment variables, regional API settings, MCP client integration, and file system configuration. For information about the available tools and their usage, see [Tools Reference](#4). For details about the client library implementation, see [Client Library](#5).

## Environment Variables

The AllVoiceLab MCP server requires specific environment variables for authentication and operation. These variables configure API access, regional endpoints, and local file storage.

### Required Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `ALLVOICELAB_API_KEY` | Authentication token for AllVoiceLab APIs | `avl_1234567890abcdef` |
| `ALLVOICELAB_API_DOMAIN` | Regional API endpoint URL | `https://api.allvoicelab.com` |

### Optional Variables

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `ALLVOICELAB_BASE_PATH` | Output directory for generated files | User home directory | `/home/user/allvoicelab_output` |

**Configuration Flow**

```mermaid
graph TD
    A["Environment Variables"] --> B["allvoicelab_mcp.server:main"]
    B --> C["tools.base.get_client()"]
    C --> D["AllVoiceLab.__init__()"]
    
    subgraph "Environment Loading"
        E["ALLVOICELAB_API_KEY"] --> D
        F["ALLVOICELAB_API_DOMAIN"] --> D
        G["ALLVOICELAB_BASE_PATH"] --> H["File Operations"]
    end
    
    subgraph "Client Initialization"
        D --> I["client.all_voice_lab.AllVoiceLab"]
        I --> J["Authentication Headers"]
        I --> K["Regional API Endpoints"]
    end
    
    subgraph "Tool Operations"
        C --> L["tools.speech.text_to_speech"]
        C --> M["tools.dubbing.video_translation_dubbing"]
        C --> N["tools.text_translation.text_translation"]
        H --> O["Output File Management"]
    end
```

Sources: README.md:57-61, allvoicelab_mcp/tools/base.py, client/all_voice_lab.py

## Regional API Configuration

AllVoiceLab operates in multiple regions with dedicated API endpoints. The configuration must match the region where your API key was issued.

### Regional Endpoints

| Region | API Key Source | ALLVOICELAB_API_DOMAIN |
|--------|---------------|------------------------|
| Global | [allvoicelab.com](https://www.allvoicelab.com/workbench/api-keys) | `https://api.allvoicelab.com` |
| Mainland China | [allvoicelab.cn](https://www.allvoicelab.cn/workbench/api-keys) | `https://api.allvoicelab.cn` |

**Regional Configuration Architecture**

```mermaid
graph LR
    subgraph "Global Region"
        A["API Key from allvoicelab.com"] --> B["https://api.allvoicelab.com"]
        B --> C["client.all_voice_lab.AllVoiceLab"]
    end
    
    subgraph "Mainland China Region"
        D["API Key from allvoicelab.cn"] --> E["https://api.allvoicelab.cn"]
        E --> F["client.all_voice_lab.AllVoiceLab"]
    end
    
    subgraph "Client Implementation"
        C --> G["requests.Session"]
        F --> G
        G --> H["HTTP Authentication Headers"]
        G --> I["Regional API Endpoints"]
    end
    
    subgraph "Error Handling"
        J["Mismatched Key/Domain"] --> K["Tool Unavailable Error"]
    end
```

Sources: README.md:41-46, client/all_voice_lab.py

## MCP Client Configuration

The server integrates with MCP clients through standardized configuration files. Each client requires specific configuration syntax and file locations.

### Claude Desktop Configuration

Configuration file location: `claude_desktop_config.json`

```json
{
  "mcpServers": {
    "AllVoiceLab": {
      "command": "uvx",
      "args": ["allvoicelab-mcp"],
      "env": {
        "ALLVOICELAB_API_KEY": "<insert-your-api-key-here>",
        "ALLVOICELAB_API_DOMAIN": "<insert-api-domain-here>",
        "ALLVOICELAB_BASE_PATH": "optional, default is user home directory"
      }
    }
  }
}
```

### Cursor Configuration

Configuration is added through: Cursor → Preferences → Cursor Settings → MCP → Add new global MCP Server

**MCP Client Integration Flow**

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Config as "Configuration File"
    participant UV as "uvx Command"
    participant Server as "allvoicelab_mcp.server:main"
    participant Env as "Environment Variables"
    
    Client->>Config: "Read claude_desktop_config.json"
    Config->>UV: "uvx allvoicelab-mcp"
    UV->>Server: "Execute Python Entry Point"
    Server->>Env: "Load Environment Variables"
    Env->>Server: "ALLVOICELAB_API_KEY, ALLVOICELAB_API_DOMAIN"
    Server->>Client: "MCP Server Ready"
    
    Note over Client,Server: "FastMCP Server Registration"
    Server->>Server: "Register Tools from tools modules"
    Server->>Client: "Tool Capabilities Available"
```

Sources: README.md:48-72, pyproject.toml:30-31

## File System Configuration

The server manages input and output files through configurable directory paths and structured file organization.

### Output Directory Structure

The `ALLVOICELAB_BASE_PATH` environment variable controls where generated files are stored:

```
ALLVOICELAB_BASE_PATH/
├── text_to_speech_outputs/
├── speech_to_speech_outputs/
├── voice_cloning_outputs/
├── video_dubbing_outputs/
├── subtitle_removal_outputs/
└── text_translation_outputs/
```

### File Handling Configuration

```mermaid
graph TD
    subgraph "File Input Sources"
        A["MCP Client File Selection"] --> B["Local File System"]
        B --> C["tools.utils.validate_file_path()"]
    end
    
    subgraph "Output Directory Management"
        D["ALLVOICELAB_BASE_PATH"] --> E["Path Resolution"]
        E --> F["Home Directory Fallback"]
        F --> G["Tool-Specific Subdirectories"]
    end
    
    subgraph "File Operations"
        C --> H["tools.speech.text_to_speech"]
        C --> I["tools.dubbing.video_translation_dubbing"]
        G --> J["Output File Creation"]
        J --> K["TextContent Response"]
    end
    
    subgraph "File Types"
        L["Audio Files: .mp3, .wav"] --> H
        M["Video Files: .mp4, .avi"] --> I
        N["Text Files: .txt, .srt"] --> O["tools.text_translation.text_translation"]
    end
```

Sources: README.md:60, allvoicelab_mcp/tools/utils.py, allvoicelab_mcp/tools/base.py

## Logging Configuration

The server generates detailed logs for debugging and monitoring purposes.

### Log File Locations

| Operating System | Log File Path |
|-----------------|---------------|
| Windows | `C:\Users\<Username>\.mcp\allvoicelab_mcp.log` |
| macOS/Linux | `~/.mcp/allvoicelab_mcp.log` |

### Log Configuration Structure

```mermaid
graph LR
    subgraph "Log Sources"
        A["allvoicelab_mcp.server"] --> D["Central Logger"]
        B["tools modules"] --> D
        C["client.all_voice_lab"] --> D
    end
    
    subgraph "Log Processing"
        D --> E["Log Level Filtering"]
        E --> F["Format Processing"]
        F --> G["File Output"]
    end
    
    subgraph "Log Destinations"
        G --> H["~/.mcp/allvoicelab_mcp.log"]
        G --> I["Console Output"]
    end
    
    subgraph "Log Content Types"
        J["API Request/Response"] --> D
        K["File Operations"] --> D
        L["Error Messages"] --> D
        M["Tool Execution Status"] --> D
    end
```

Sources: README.md:156-160

## Package Configuration

The server's package configuration defines entry points, dependencies, and execution parameters.

### Console Script Entry Point

The `allvoicelab-mcp` command is defined in [pyproject.toml:31]() as:

```toml
[project.scripts]
allvoicelab-mcp = "allvoicelab_mcp.server:main"
```

### Dependency Configuration

Core dependencies required for operation:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `mcp[cli]` | `>=1.6.0` | MCP framework and CLI tools |
| `requests` | `>=2.32.3` | HTTP client for API communication |
| `build` | `>=1.2.2.post1` | Package building |
| `setuptools` | `>=45` | Package setup tools |

**Package Execution Flow**

```mermaid
graph TD
    subgraph "Package Installation"
        A["pip install allvoicelab-mcp"] --> B["setuptools.build_meta"]
        B --> C["Console Script Registration"]
    end
    
    subgraph "Execution Chain"
        D["uvx allvoicelab-mcp"] --> E["allvoicelab_mcp.server:main"]
        E --> F["FastMCP Server Initialization"]
        F --> G["Tool Registration"]
    end
    
    subgraph "Dependency Loading"
        H["mcp[cli]>=1.6.0"] --> F
        I["requests>=2.32.3"] --> J["client.all_voice_lab.AllVoiceLab"]
        J --> K["HTTP Session Management"]
    end
    
    subgraph "Tool Module Loading"
        G --> L["tools.speech"]
        G --> M["tools.dubbing"]
        G --> N["tools.text_translation"]
        G --> O["tools.subtitle_extraction_tool"]
    end
```

Sources: pyproject.toml:11-17, pyproject.toml:30-31

---

