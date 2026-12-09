<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 8 Development Guide · fetched 2026-12-09 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [allvoicelab_mcp/server.py](allvoicelab_mcp/server.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides technical guidance for developers contributing to the AllVoiceLab MCP server project. It covers project structure, development environment setup, code organization patterns, and build processes.

For information about system architecture and component interactions, see [System Architecture](#3). For package installation and user configuration, see [Getting Started](#2).

## Project Structure

The AllVoiceLab MCP project follows a modular Python package structure designed for extensibility and maintainability. The codebase is organized into distinct layers with clear separation of concerns.

```mermaid
graph TD
    subgraph "Root Directory"
        A["pyproject.toml<br/>Package Definition"]
        B[".gitignore<br/>VCS Configuration"] 
        C["README.md<br/>Documentation"]
        D["LICENSE<br/>Legal Terms"]
    end
    
    subgraph "allvoicelab_mcp/"
        E["server.py<br/>FastMCP Entry Point"]
        F["__init__.py<br/>Package Marker"]
    end
    
    subgraph "allvoicelab_mcp/tools/"
        G["base.py<br/>Client Management"]
        H["speech.py<br/>Voice Processing"]
        I["dubbing.py<br/>Video Processing"]
        J["text_translation.py<br/>Text Processing"]
        K["voice_info.py<br/>Metadata Tools"]
        L["subtitle_extraction_tool.py<br/>OCR Processing"]
        M["utils.py<br/>Shared Utilities"]
    end
    
    subgraph "client/"
        N["all_voice_lab.py<br/>API Client"]
        O["model.py<br/>Data Models"]
        P["__init__.py<br/>Package Marker"]
    end
    
    A --> E
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    G --> N
    H --> M
    I --> M
    J --> M
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bfb,stroke:#333,stroke-width:2px
```

**Project Structure Overview**

The project uses a two-package architecture where `allvoicelab_mcp` contains the MCP server implementation and `client` contains the AllVoiceLab API client library. This separation allows for independent development and testing of the API client.

Sources: [pyproject.toml:26-28](), [allvoicelab_mcp/server.py:1-18]()

## Development Environment Setup

### Prerequisites

The project requires Python 3.11 or higher and uses standard Python packaging tools for development and distribution.

**Required Dependencies:**
- `mcp[cli]>=1.6.0` - Model Context Protocol framework
- `requests>=2.32.3` - HTTP client for API communication
- `build>=1.2.2.post1` - Build system for package creation
- `setuptools>=45` - Package setup utilities
- `twine>=6.1.0` - Package distribution tool

### Development Installation

```bash
# Clone repository
git clone https://github.com/allvoicelab/AllVoiceLab-MCP
cd AllVoiceLab-MCP

# Install in development mode
pip install -e .

# Set required environment variables
export ALLVOICELAB_API_KEY="your_api_key"
export ALLVOICELAB_API_DOMAIN="api.allvoicelab.com"
```

### Package Configuration

The package configuration is defined in `pyproject.toml` using modern Python packaging standards. The build system uses `setuptools` with automatic package discovery.

Sources: [pyproject.toml:10-17](), [pyproject.toml:30-35]()

## Code Organization Architecture

The MCP server follows a layered architecture with clear separation between the protocol layer, tool layer, and API client layer.

```mermaid
graph TB
    subgraph "MCP Protocol Layer"
        A["FastMCP<br/>mcp.server.fastmcp"]
        B["server.py:main()<br/>Entry Point"]
        C["server.py:setup_logging()<br/>Log Configuration"]
    end
    
    subgraph "Tool Registration Layer"
        D["server.py:mcp.tool()<br/>Decorator Pattern"]
        E["server.py:25-36<br/>get_models registration"]
        F["server.py:56-76<br/>text_to_speech registration"]
        G["server.py:149-168<br/>download_dubbing_audio registration"]
    end
    
    subgraph "Tool Implementation Layer"
        H["tools/speech.py<br/>Voice Processing"]
        I["tools/dubbing.py<br/>Video Processing"] 
        J["tools/text_translation.py<br/>Text Processing"]
        K["tools/voice_info.py<br/>Metadata Retrieval"]
        L["tools/base.py:set_client()<br/>Client Management"]
    end
    
    subgraph "API Client Layer"
        M["client/all_voice_lab.py:AllVoiceLab<br/>HTTP Client"]
        N["client/model.py<br/>Response Models"]
    end
    
    subgraph "External Dependencies"
        O["AllVoiceLab API<br/>Remote Service"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
    D --> G
    E --> K
    F --> H
    G --> I
    H --> L
    I --> L
    J --> L
    L --> M
    M --> N
    M --> O
    
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bfb,stroke:#333,stroke-width:2px
    style M fill:#fbb,stroke:#333,stroke-width:2px
```

**Architecture Layers:**

1. **MCP Protocol Layer**: Handles FastMCP server initialization and logging setup
2. **Tool Registration Layer**: Uses decorator pattern to register tools with the MCP framework
3. **Tool Implementation Layer**: Contains business logic for each tool type
4. **API Client Layer**: Abstracts HTTP communication with AllVoiceLab services

Sources: [allvoicelab_mcp/server.py:5](), [allvoicelab_mcp/server.py:20](), [allvoicelab_mcp/server.py:350-378]()

## Tool Development Pattern

Tools in the AllVoiceLab MCP server follow a consistent development pattern that separates concerns and promotes reusability.

```mermaid
flowchart TD
    subgraph "Tool Registration in server.py"
        A["mcp.tool(name, description)<br/>Decorator Application"]
        B["Function Reference<br/>e.g., text_to_speech"]
    end
    
    subgraph "Tool Implementation Module"
        C["tools/speech.py:text_to_speech()<br/>Function Definition"]
        D["Input Validation<br/>Parameter Checking"]
        E["tools/base.py:get_client()<br/>Client Retrieval"]
        F["Business Logic<br/>API Calls"]
        G["tools/utils.py:create_text_content()<br/>Response Formatting"]
    end
    
    subgraph "Shared Infrastructure"
        H["tools/base.py:_client<br/>Global Client Instance"]
        I["client/all_voice_lab.py:AllVoiceLab<br/>HTTP Client"]
        J["tools/utils.py:validate_file_path()<br/>Validation Utilities"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> J
    E --> H
    F --> I
    F --> G
    H --> I
    
    style A fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bfb,stroke:#333,stroke-width:2px
    style H fill:#fbb,stroke:#333,stroke-width:2px
```

**Tool Development Steps:**

1. **Registration**: Tools are registered using the `@mcp.tool()` decorator in `server.py`
2. **Implementation**: Tool logic is implemented in dedicated modules under `tools/`
3. **Client Access**: Tools access the AllVoiceLab client through `get_client()` from `base.py`
4. **Response Formatting**: All tools return `TextContent` objects created via `utils.py`

Sources: [allvoicelab_mcp/server.py:25-36](), [allvoicelab_mcp/tools/base.py](), [allvoicelab_mcp/tools/utils.py]()

## Build and Packaging Process

The project uses modern Python packaging standards with `pyproject.toml` configuration and setuptools build backend.

### Package Metadata

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `allvoicelab-mcp` | PyPI package identifier |
| `version` | `0.0.5` | Semantic version number |
| `requires-python` | `>=3.11` | Minimum Python version |
| `build-backend` | `setuptools.build_meta` | Build system specification |

### Console Script Configuration

The package provides a console script entry point that enables direct execution:

```bash
allvoicelab-mcp  # Executes allvoicelab_mcp.server:main
```

This is configured in [pyproject.toml:30-31]() and maps to the `main()` function in [allvoicelab_mcp/server.py:350-378]().

### Build Commands

```bash
# Build package
python -m build

# Upload to PyPI
python -m twine upload dist/*
```

Sources: [pyproject.toml:1-36](), [pyproject.toml:30-31]()

## Development Workflow

### Environment Variable Management

The application requires two critical environment variables that must be set before development:

| Variable | Purpose | Required |
|----------|---------|----------|
| `ALLVOICELAB_API_KEY` | Authentication token | Yes |
| `ALLVOICELAB_API_DOMAIN` | Regional API endpoint | Yes |
| `ALLVOICELAB_BASE_PATH` | Output file directory | No |

The server validates these on startup in [allvoicelab_mcp/server.py:355-366]() and exits with error code 1 if missing.

### Logging Configuration

The development environment includes comprehensive logging setup through `setup_logging()`:

- **Log Location**: `~/.mcp/allvoicelab_mcp.log`
- **Rotation**: 10MB maximum size, 5 backup files
- **Console Level**: WARNING and above
- **File Level**: INFO and above

Sources: [allvoicelab_mcp/server.py:315-348]()

### Adding New Tools

To add a new tool to the MCP server:

1. **Create Implementation**: Add function to appropriate module in `tools/`
2. **Register Tool**: Add `@mcp.tool()` decorator registration in `server.py`
3. **Import Function**: Add import statement in `server.py`
4. **Follow Patterns**: Use `get_client()` for API access and `create_text_content()` for responses

### Code Quality Standards

The project includes comprehensive `.gitignore` patterns for:
- Python artifacts (`__pycache__/`, `*.pyc`)
- IDE configurations (`.vscode/`, `.idea/`)
- Build artifacts (`build/`, `dist/`, `*.egg-info/`)
- Environment files (`.env`, `venv/`)

Sources: [.gitignore:420-422](), [.gitignore:544-570]()

---

