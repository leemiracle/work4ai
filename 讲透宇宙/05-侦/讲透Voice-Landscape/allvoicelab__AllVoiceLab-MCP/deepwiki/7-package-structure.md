<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 7 Package Structure · fetched 2026-12-09 -->

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [allvoicelab_mcp/__init__.py](allvoicelab_mcp/__init__.py)
- [allvoicelab_mcp/tools/__init__.py](allvoicelab_mcp/tools/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the Python package organization and module hierarchy for the AllVoiceLab MCP server. It covers the package configuration, module layout, dependencies, and distribution structure.

For information about the system architecture and how components interact, see [System Architecture](#3). For details on individual tool implementations, see [Tools Reference](#4).

## Package Configuration

The AllVoiceLab MCP server is distributed as a Python package named `allvoicelab-mcp` with the following key characteristics:

| Property | Value |
|----------|-------|
| Package Name | `allvoicelab-mcp` |
| Current Version | `0.0.5` |
| Python Requirement | `>=3.11` |
| Main Module | `allvoicelab_mcp` |
| Entry Point | `allvoicelab_mcp.server:main` |

The package configuration is defined in [pyproject.toml:1-36]() using modern Python packaging standards with `setuptools` as the build backend.

### Console Script

The package provides a console script that serves as the primary entry point:

```
allvoicelab-mcp = "allvoicelab_mcp.server:main"
```

This script is registered in [pyproject.toml:30-31]() and allows users to run the MCP server directly from the command line after installation.

**Sources**: [pyproject.toml:1-36]()

## Module Hierarchy

```mermaid
graph TD
    subgraph "Package Root"
        A[allvoicelab-mcp]
    end
    
    subgraph "Core Modules"
        B[allvoicelab_mcp/]
        C[allvoicelab_mcp/__init__.py]
        D[allvoicelab_mcp/server.py]
    end
    
    subgraph "Tools Subpackage"
        E[allvoicelab_mcp/tools/]
        F[allvoicelab_mcp/tools/__init__.py]
        G[allvoicelab_mcp/tools/base.py]
        H[allvoicelab_mcp/tools/utils.py]
        I[allvoicelab_mcp/tools/speech.py]
        J[allvoicelab_mcp/tools/dubbing.py]
        K[allvoicelab_mcp/tools/voice_info.py]
        L[allvoicelab_mcp/tools/text_translation.py]
        M[allvoicelab_mcp/tools/subtitle_extraction_tool.py]
    end
    
    subgraph "Client Library"
        N[client/]
        O[client/all_voice_lab.py]
        P[client/model.py]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    E --> M
    A --> N
    N --> O
    N --> P
    
    D -.-> G
    I -.-> G
    J -.-> G
    K -.-> G
    L -.-> G
    M -.-> G
    
    G -.-> O
```

The package follows a hierarchical structure with the main `allvoicelab_mcp` module containing the server implementation and a `tools` subpackage for MCP tool implementations. The `client` package provides the AllVoiceLab API client library.

**Sources**: [pyproject.toml:26-28](), [allvoicelab_mcp/__init__.py:1](), [allvoicelab_mcp/tools/__init__.py:1-2]()

## Dependency Structure

```mermaid
graph LR
    subgraph "Core Dependencies"
        A[mcp]
        B[requests]
    end
    
    subgraph "Build Dependencies"
        C[build]
        D[setuptools]
        E[twine]
    end
    
    subgraph "AllVoiceLab MCP"
        F[allvoicelab_mcp.server]
        G[client.all_voice_lab]
        H[tools modules]
    end
    
    subgraph "External Services"
        I[AllVoiceLab APIs]
    end
    
    A --> F
    B --> G
    F --> H
    H --> G
    G --> I
    
    C -.-> F
    D -.-> F
    E -.-> F
```

### Runtime Dependencies

The package requires the following runtime dependencies defined in [pyproject.toml:11-17]():

| Package | Version | Purpose |
|---------|---------|---------|
| `mcp[cli]` | `>=1.6.0` | Model Context Protocol framework and CLI tools |
| `requests` | `>=2.32.3` | HTTP client for API communication |
| `build` | `>=1.2.2.post1` | Package building utilities |
| `setuptools` | `>=45` | Python packaging tools |
| `twine` | `>=6.1.0` | Package upload utilities |

**Sources**: [pyproject.toml:11-17]()

## Package Discovery Configuration

The package uses setuptools automatic discovery with specific inclusion patterns:

```python
[tool.setuptools.packages.find]
where = ["."]
include = ["client*", "allvoicelab_mcp*"]
```

This configuration ensures that both the `client` and `allvoicelab_mcp` package trees are included in the distribution, as defined in [pyproject.toml:26-28]().

### Distribution Manifest

The [MANIFEST.in:1-4]() file specifies additional files to include in the source distribution:

- `README.md` - Package documentation
- `LICENSE` - License file
- All files in `allvoicelabs_mcp*` directories (note: contains typo, should be `allvoicelab_mcp`)
- All files in `client*` directories

**Sources**: [pyproject.toml:26-28](), [MANIFEST.in:1-4]()

## Entry Point and Execution Flow

```mermaid
graph TD
    subgraph "Package Installation"
        A[pip install allvoicelab-mcp]
        B[Console script registration]
    end
    
    subgraph "Execution Path"
        C[allvoicelab-mcp command]
        D[allvoicelab_mcp.server:main]
        E[FastMCP server startup]
        F[Tool registration]
        G[MCP client connection]
    end
    
    subgraph "Tool Modules"
        H[speech.py tools]
        I[dubbing.py tools]
        J[voice_info.py tools]
        K[text_translation.py tools]
        L[subtitle_extraction_tool.py tools]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
    F --> G
```

The execution flow starts with the console script defined in [pyproject.toml:31](), which invokes the `main` function in `allvoicelab_mcp.server`. This function initializes the FastMCP server and registers all available tools from the various tool modules.

**Sources**: [pyproject.toml:30-31]()

## Package Metadata

The package includes comprehensive metadata for PyPI distribution:

- **Keywords**: `mcp`, `text-to-speech`, `speech-to-text`, `voice-cloning` as defined in [pyproject.toml:19-24]()
- **Author**: AllVoiceLab with contact email `tech@allvoicelab.com`
- **License**: Referenced via `LICENSE` file
- **README**: Markdown format documentation

This metadata helps users discover the package and understand its capabilities in the context of MCP servers and voice processing tools.

**Sources**: [pyproject.toml:5-8](), [pyproject.toml:19-24]()

---

