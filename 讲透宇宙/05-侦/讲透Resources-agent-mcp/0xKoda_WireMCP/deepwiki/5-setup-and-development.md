<!-- source: DeepWiki mcp.deepwiki.com · repo 0xKoda/WireMCP · page 5 Setup and Development · fetched 2026-11-16 -->

# Setup and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides a comprehensive guide for setting up WireMCP for both development and deployment environments. It covers the complete workflow from initial installation through development environment configuration and project understanding.

For detailed installation steps and dependency management, see [Installation and Dependencies](#5.1). For advanced development environment configuration and project structure details, see [Development Environment](#5.2).

## Prerequisites Overview

WireMCP requires a specific technology stack to function properly. The system depends on both Node.js runtime environment and Wireshark's `tshark` binary for network analysis capabilities.

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Operating System | Mac/Windows/Linux | Cross-platform support |
| Node.js | v16+ recommended | JavaScript runtime for MCP server |
| npm | Latest version | Package management |
| Wireshark | Latest stable | Provides `tshark` binary |
| tshark | Accessible in PATH | Core network analysis engine |

**System Architecture and Dependencies**

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_MACHINE["Development Machine"]
        NODE_RUNTIME["Node.js Runtime v16+"]
        NPM_CLI["npm CLI"]
        WIRESHARK_INSTALL["Wireshark Installation"]
    end
    
    subgraph "WireMCP Project Structure"
        PACKAGE_JSON["package.json"]
        INDEX_JS["index.js"]
        GITIGNORE[".gitignore"]
        README_MD["README.md"]
    end
    
    subgraph "Runtime Dependencies"
        MCP_SDK["@modelcontextprotocol/sdk"]
        AXIOS["axios"]
        CHILD_PROCESS["child_process"]
        WHICH["which"]
        ZOD["zod"]
        UTIL["util"]
    end
    
    subgraph "External Binaries"
        TSHARK_BINARY["tshark binary"]
        SYSTEM_PATH["System PATH"]
        FALLBACK_PATHS["Fallback Locations"]
    end
    
    DEV_MACHINE --> NODE_RUNTIME
    DEV_MACHINE --> WIRESHARK_INSTALL
    NODE_RUNTIME --> NPM_CLI
    
    NPM_CLI --> PACKAGE_JSON
    PACKAGE_JSON --> MCP_SDK
    PACKAGE_JSON --> AXIOS
    PACKAGE_JSON --> CHILD_PROCESS
    PACKAGE_JSON --> WHICH
    PACKAGE_JSON --> ZOD
    PACKAGE_JSON --> UTIL
    
    INDEX_JS --> MCP_SDK
    INDEX_JS --> TSHARK_BINARY
    
    WHICH --> SYSTEM_PATH
    WHICH --> FALLBACK_PATHS
    WIRESHARK_INSTALL --> TSHARK_BINARY
    TSHARK_BINARY --> SYSTEM_PATH
```

Sources: [package.json:1-19](), [README.md:28-32]()

## Quick Start Guide

The basic setup process involves cloning the repository, installing dependencies, and running the MCP server. WireMCP automatically handles `tshark` binary discovery and provides fallback mechanisms for common installation locations.

**Setup Process Flow**

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "Git Repository"
    participant NPM as "npm Package Manager"
    participant WIREMCP as "WireMCP Server"
    participant TSHARK as "tshark Binary"
    participant MCP_CLIENT as "MCP Client"
    
    DEV->>GIT: "git clone https://github.com/0xkoda/WireMCP.git"
    GIT-->>DEV: "Repository cloned to ./WireMCP"
    
    DEV->>DEV: "cd WireMCP"
    DEV->>NPM: "npm install"
    NPM->>NPM: "Read package.json dependencies"
    NPM-->>DEV: "Dependencies installed to node_modules/"
    
    DEV->>WIREMCP: "node index.js"
    WIREMCP->>TSHARK: "Discover tshark binary location"
    TSHARK-->>WIREMCP: "Binary path resolved"
    WIREMCP-->>DEV: "MCP server listening on stdio"
    
    MCP_CLIENT->>WIREMCP: "MCP protocol connection"
    WIREMCP-->>MCP_CLIENT: "Tools and prompts available"
```

Sources: [README.md:35-49](), [package.json:11-18]()

## Development Workflow

WireMCP follows a standard Node.js development pattern with MCP protocol integration. The development workflow centers around the main entry point and dependency management through npm.

### Core Development Commands

| Command | Purpose | Configuration |
|---------|---------|---------------|
| `npm install` | Install dependencies | Reads [package.json:11-18]() |
| `node index.js` | Start MCP server | Main entry point [package.json:5]() |
| `git status` | Check development changes | Respects [.gitignore:1-55]() |

### File Exclusion Strategy

WireMCP uses a comprehensive `.gitignore` configuration to exclude sensitive and temporary files from version control:

- **Network Data**: PCAP files (`*.pcap`, `*.pcapng`) and capture directories are excluded
- **Dependencies**: `node_modules/` and package lock files
- **Temporary Files**: Logs, temporary directories, and system files
- **Environment Data**: `.env` files and local configuration

Sources: [.gitignore:1-55](), [package.json:6-8]()

## Project Structure and Entry Points

WireMCP's architecture centers around a single main entry point that orchestrates MCP server functionality, tool registration, and external binary integration.

**Core Project Components**

```mermaid
graph LR
    subgraph "Entry Point"
        INDEX_JS["index.js<br/>Main MCP Server"]
    end
    
    subgraph "Configuration Files"
        PACKAGE_JSON["package.json<br/>Dependencies & Metadata"]
        GITIGNORE[".gitignore<br/>File Exclusions"]
        README_MD["README.md<br/>Setup Instructions"]
    end
    
    subgraph "Runtime Dependencies"
        MCP_SDK_DEP["@modelcontextprotocol/sdk<br/>MCP Protocol Implementation"]
        AXIOS_DEP["axios<br/>HTTP Client for Threat Intel"]
        WHICH_DEP["which<br/>Binary Path Resolution"]
        ZOD_DEP["zod<br/>Schema Validation"]
    end
    
    subgraph "External Integration"
        TSHARK_RESOLUTION["tshark Path Discovery"]
        URLHAUS_API["URLhaus Threat API"]
        SYSTEM_INTERFACES["Network Interfaces"]
    end
    
    INDEX_JS --> MCP_SDK_DEP
    INDEX_JS --> AXIOS_DEP
    INDEX_JS --> WHICH_DEP
    INDEX_JS --> ZOD_DEP
    
    PACKAGE_JSON --> MCP_SDK_DEP
    PACKAGE_JSON --> AXIOS_DEP
    PACKAGE_JSON --> WHICH_DEP
    PACKAGE_JSON --> ZOD_DEP
    
    INDEX_JS --> TSHARK_RESOLUTION
    AXIOS_DEP --> URLHAUS_API
    TSHARK_RESOLUTION --> SYSTEM_INTERFACES
```

Sources: [package.json:1-19](), [README.md:1-128]()

## Configuration and Environment Setup

WireMCP supports multiple deployment configurations through MCP client integration. The server operates as a command-line process that communicates via stdio transport with MCP-compliant clients.

### MCP Client Configuration

Different MCP clients require specific configuration formats. The server command remains consistent across clients:

**Command**: `node /path/to/WireMCP/index.js`

### Environment Considerations

| Aspect | Requirement | Notes |
|--------|-------------|-------|
| `tshark` PATH | Auto-discovery | Fallback to common locations |
| Network Permissions | Elevated for live capture | Required for interface access |
| File System Access | Read/write for PCAP files | Temporary file management |
| Internet Access | URLhaus API calls | Optional threat intelligence |

### Binary Discovery Process

WireMCP implements robust `tshark` binary discovery using the `which` package with fallback locations:

1. System PATH search via `which tshark`
2. Common installation paths (e.g., `/Applications/Wireshark.app/Contents/MacOS/tshark` on macOS)
3. Error handling for missing installations

Sources: [README.md:50-78](), [package.json:16]()

## Development Best Practices

### File Management
- PCAP files are automatically excluded from version control
- Temporary files are cleaned up after analysis
- Log files are ignored to prevent repository bloat

### Dependency Management
- Pin specific versions for stability
- Use `npm install` for clean dependency installation
- Monitor for security updates in network-related packages

### Testing Considerations
- Live network capture requires appropriate permissions
- PCAP file analysis can be tested with sample files
- Threat intelligence features require internet connectivity

Sources: [.gitignore:16-19](), [package.json:11-18]()

---

