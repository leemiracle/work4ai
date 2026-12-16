<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-mcp · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [meson.build](meson.build)
- [test2.sh](test2.sh)

</details>



## Purpose and Scope

This page provides an overview of the installation, build, and configuration options for `r2mcp`. It covers the prerequisites, available installation methods, build artifacts produced, and initial configuration for integrating with MCP clients. For detailed instructions on specific installation methods, see:
- [Installation via r2pm](#2.1) — Document the recommended installation method using radare2's package manager
- [Building from Source](#2.2) — Provide detailed instructions for building r2mcp from source using Meson or Autotools
- [Docker Installation](#2.3) — Explain how to build and run r2mcp in a Docker container
- [Integration with AI Clients](#2.4) — Document configuration for Claude Desktop, VS Code, Zed, and other MCP clients
- [Supervisor Service Setup](#2.5) — Explain how to configure and run the r2mcp-svc supervisor service for tool call mediation

The `r2mcp` system produces three distinct executables and supports multiple deployment modes. Understanding which artifacts you need and which installation method suits your use case is essential before proceeding.

## Installation Methods Overview

The following diagram illustrates the three primary installation approaches and the artifacts they produce:

```mermaid
graph TB
    subgraph "Installation_Methods"
        R2PM["r2pm -Uci r2mcp<br/>(Package Manager)"]
        MAKE["make install<br/>(Source Build)"]
        MESON["meson b && ninja -C b<br/>(Direct Build)"]
        DOCKER["docker build -t r2mcp<br/>(Container)"]
    end
    
    subgraph "Build_System"
        MESON_BUILD["meson.build"]
        MAKEFILE["Makefile"]
        
        R2PM --> MAKEFILE
        MAKE --> MAKEFILE
        MAKEFILE --> MESON_BUILD
        MESON --> MESON_BUILD
        DOCKER --> MESON_BUILD
    end
    
    subgraph "Build_Artifacts"
        EXEC["r2mcp executable<br/>MCP server binary"]
        PLUGIN["core_r2mcp.so<br/>radare2 plugin"]
        SVC["r2mcp-svc<br/>supervisor service"]
        
        MESON_BUILD --> EXEC
        MESON_BUILD --> PLUGIN
        MESON_BUILD --> SVC
    end
    
    subgraph "Installation_Locations"
        R2PM_BIN["~/.local/share/radare2/prefix/bin"]
        SYSTEM_BIN["/usr/local/bin"]
        BUILD_DIR["build directory"]
        CONTAINER["Docker container"]
        
        R2PM --> R2PM_BIN
        MAKE --> SYSTEM_BIN
        MESON --> BUILD_DIR
        DOCKER --> CONTAINER
    end
    
    subgraph "Usage_Contexts"
        MCP_CLIENT["MCP Clients<br/>Claude, VS Code, Zed"]
        R2_SESSION["radare2 session<br/>as plugin"]
        HTTP_SERVER["HTTP supervisor<br/>external service"]
        
        EXEC --> MCP_CLIENT
        PLUGIN --> R2_SESSION
        SVC --> HTTP_SERVER
    end
    
    R2PM_BIN --> MCP_CLIENT
    SYSTEM_BIN --> MCP_CLIENT
    BUILD_DIR --> MCP_CLIENT
    CONTAINER --> MCP_CLIENT
```

Sources: [README.md:23-154](), [meson.build:1-184]()

## Build Artifacts and Dependencies

The `r2mcp` build system produces three separate executables, each serving a distinct purpose:

| Artifact | Source Files | Purpose | Installation Required |
|----------|--------------|---------|----------------------|
| `r2mcp` | [meson.build:114-123]() | Main MCP server executable | Yes |
| `core_r2mcp` | [meson.build:125-134]() | radare2 loadable plugin | Optional |
| `r2mcp-svc` | [meson.build:178-185]() | HTTP supervisor service | Optional |

**Dependency Resolution Flow:**

```mermaid
graph TD
    subgraph "Dependency_Detection"
        PKG_CONFIG["pkg-config check<br/>r_core dependency"]
        FALLBACK["Manual library search"]
        
        PKG_CONFIG -->|found| R_CORE_DEP["r_core_dep"]
        PKG_CONFIG -->|not found| FALLBACK
    end
    
    subgraph "Platform_Specific_Search"
        WINDOWS["Windows/MSVC<br/>r2libdirs search"]
        UNIX["Unix-like<br/>r2_prefixes search"]
        
        FALLBACK --> WINDOWS
        FALLBACK --> UNIX
    end
    
    subgraph "Library_Search_Paths"
        USER_PREFIX["-Dr2_prefix option"]
        DEFAULT_PATHS["Default paths:<br/>C:/radare2/lib<br/>/usr/local/lib<br/>/opt/radare2/lib"]
        
        USER_PREFIX --> WINDOWS
        USER_PREFIX --> UNIX
        DEFAULT_PATHS --> WINDOWS
        DEFAULT_PATHS --> UNIX
    end
    
    subgraph "Required_Dependencies"
        R_CORE["r_core"]
        R_UTIL["r_util"]
        R_CONS["r_cons"]
        R_CONFIG["r_config"]
        R_SOCKET["r_socket (for r2mcp-svc)"]
    end
    
    WINDOWS --> R_CORE_DEP
    UNIX --> R_CORE_DEP
    
    R_CORE_DEP --> R_CORE
    R_CORE_DEP --> R_UTIL
    R_CORE_DEP --> R_CONS
    R_CORE_DEP --> R_CONFIG
    R_CORE_DEP --> R_SOCKET
    
    subgraph "Build_Outputs"
        R_CORE --> EXEC["r2mcp"]
        R_UTIL --> EXEC
        R_CONS --> EXEC
        R_CONFIG --> EXEC
        
        R_CORE --> PLUGIN["core_r2mcp.so"]
        R_UTIL --> PLUGIN
        
        R_SOCKET --> SVC_OUT["r2mcp-svc"]
        R_UTIL --> SVC_OUT
    end
```

Sources: [meson.build:10-111](), [meson.build:158-183]()

The dependency resolution process follows this logic:
1. Attempts `pkg-config` lookup for `r_core` [meson.build:10]()
2. Falls back to manual library search using platform-specific paths [meson.build:15-86]()
3. Searches candidate library names: `r_core`, `r_core-6`, `r_core6`, `r_core64`, `libr_core` [meson.build:65-66]()
4. Supports user-specified prefix via `-Dr2_prefix` option [meson.build:20-21, 46-47]()
5. Resolves additional dependencies: `r_util`, `r_cons`, `r_config`, `r_socket` [meson.build:88-111]()

## Prerequisites

Before installing `r2mcp`, ensure the following dependencies are met:

**Required:**
- **radare2 >= 6.1.2**: The reverse engineering framework that `r2mcp` wraps [README.md:4]()
- **radare2 development files**: Header files and libraries (`libr_core`, `libr_util`, etc.) [meson.build:10-111]()
- **C compiler**: gcc, clang, or MSVC with C11 support [meson.build:5]()
- **Build system**: Either Meson/Ninja or Make [README.md:135-154]()

**Optional:**
- **r2pm**: radare2 package manager (simplifies installation) [README.md:28-34]()
- **Docker**: For containerized deployment [README.md:55-61]()

**Platform-Specific Notes:**

| Platform | Notes |
|----------|-------|
| Linux | Install radare2-dev package or build from source |
| macOS | Install via homebrew or build from source |
| Windows | Use Meson and Ninja as defined in CI [README.md:149-154]() |

Sources: [README.md:1-8](), [meson.build:1-6]()

## Configuration Architecture

The following diagram shows how configuration flows from various sources into the `r2mcp` runtime:

```mermaid
graph TB
    subgraph "Configuration_Sources"
        CLI_ARGS["Command-line Arguments<br/>main.c parse_args"]
        ENV_VARS["Environment Variables<br/>R2MCP_*"]
        CLIENT_CONFIG["MCP Client Config<br/>claude_desktop_config.json<br/>mcp.json"]
        RUNTIME["Runtime Arguments<br/>passed via args array"]
    end
    
    subgraph "Configuration_File_Locations"
        CLAUDE_MAC["~/Library/Application Support/Claude/<br/>claude_desktop_config.json"]
        CLAUDE_WIN["%APPDATA%/Claude/<br/>claude_desktop_config.json"]
        VSCODE["~/Library/Application Support/Code/User/<br/>mcp.json"]
        ZED["~/.config/zed/<br/>settings.json"]
        
        CLIENT_CONFIG --> CLAUDE_MAC
        CLIENT_CONFIG --> CLAUDE_WIN
        CLIENT_CONFIG --> VSCODE
        CLIENT_CONFIG --> ZED
    end
    
    subgraph "Launch_Methods"
        R2PM_LAUNCH["r2pm -r r2mcp"]
        DIRECT_LAUNCH["r2mcp [args]"]
        DOCKER_LAUNCH["docker run r2mcp [args]"]
        
        CLIENT_CONFIG --> R2PM_LAUNCH
        CLIENT_CONFIG --> DIRECT_LAUNCH
        CLIENT_CONFIG --> DOCKER_LAUNCH
    end
    
    subgraph "r2mcp_Runtime"
        MAIN["main function"]
        STATE["ServerState initialization"]
        
        R2PM_LAUNCH --> MAIN
        DIRECT_LAUNCH --> MAIN
        DOCKER_LAUNCH --> MAIN
        CLI_ARGS --> MAIN
        ENV_VARS --> MAIN
        RUNTIME --> MAIN
        
        MAIN --> STATE
    end
    
    subgraph "Operational_Modes"
        MODE_NORMAL["Normal mode:<br/>full tool access"]
        MODE_READONLY["Readonly mode:<br/>-R flag"]
        MODE_MINI["Mini mode:<br/>-m flag"]
        MODE_HTTP["HTTP mode:<br/>-u <url>"]
        
        STATE --> MODE_NORMAL
        STATE --> MODE_READONLY
        STATE --> MODE_MINI
        STATE --> MODE_HTTP
    end
```

Sources: [README.md:68-131](), [meson.build:114-123]()

## Quick Start Guide

**Recommended Installation (via r2pm):**

```bash
# Install r2mcp
r2pm -Uci r2mcp

# Verify installation
r2pm -r r2mcp --version
```

**Basic Configuration for Claude Desktop:**

1. Open Claude Desktop configuration:
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`

2. Add `r2mcp` server:
```json
{
  "mcpServers": {
    "radare2": {
      "command": "r2pm",
      "args": ["-r", "r2mcp"]
    }
  }
}
```

3. Restart Claude Desktop

Sources: [README.md:28-90]()

## Common Configuration Patterns

The following table shows typical configuration patterns for different use cases:

| Use Case | Command Configuration | Args Configuration | Notes |
|----------|----------------------|-------------------|--------|
| Standard MCP | `"r2pm"` | `["-r", "r2mcp"]` | Recommended default [README.md:44-53]() |
| Direct executable | `"/usr/local/bin/r2mcp"` | `[]` | After `make install` [README.md:142-145]() |
| Docker | `"docker"` | `["run", "--rm", "-i", "-v", "/tmp/data:/data", "r2mcp"]` | Requires volume mount [README.md:63-67]() |
| Readonly mode | `"r2pm"` | `["-r", "r2mcp", "-R"]` | Prevents file modifications |
| HTTP mode | `"r2pm"` | `["-r", "r2mcp", "-u", "http://localhost:9080"]` | Connect to remote r2 |

Sources: [README.md:44-66]()

## Installation Method Comparison

| Method | Pros | Cons | Best For |
|--------|------|------|----------|
| **r2pm** | Simplest, automatic updates, no build required | Requires working r2pm | Production use, end users |
| **make install** | System-wide installation, familiar workflow | Requires build tools | System administrators |
| **meson/ninja** | Full control, fastest builds | Manual dependency setup | Development, debugging |
| **Docker** | Isolated environment, reproducible | Larger overhead, volume mounts needed | CI/CD, sandboxed execution |

## File System Layout

After installation, `r2mcp` files are organized as follows:

**r2pm Installation:**
```
~/.local/share/radare2/prefix/
├── bin/
│   └── r2mcp                    # Main executable
│   └── r2mcp-svc                # Supervisor service
└── lib/radare2/plugins/
    └── core_r2mcp.so            # radare2 plugin
```

**System Installation (make install):**
```
/usr/local/
├── bin/
│   └── r2mcp
│   └── r2mcp-svc
└── lib/radare2/<version>/
    └── core_r2mcp.so
```

Sources: [README.md:28-40](), [Makefile:1-5]()

## Integration with MCP Clients

`r2mcp` communicates with MCP clients using JSON-RPC 2.0 over stdin/stdout [README.md:20](). The client launches `r2mcp` as a subprocess and manages the communication channel. The following diagram illustrates the launch and initialization sequence:

```mermaid
sequenceDiagram
    participant Client as "MCP Client<br/>(Claude/VS Code/Zed)"
    participant Config as "Client Config File"
    participant Launcher as "Launch Process<br/>(r2pm/docker/shell)"
    participant R2MCP as "r2mcp process<br/>main.c"
    
    Client->>Config: Read configuration
    Config-->>Client: command + args
    
    Client->>Launcher: spawn(command, args)
    Launcher->>R2MCP: execute with args
    
    R2MCP->>R2MCP: parse_args()
    R2MCP->>R2MCP: init ServerState
    
    Note over R2MCP: Listening on stdin
    
    Client->>R2MCP: initialize JSON-RPC request
    R2MCP->>R2MCP: Capability negotiation
    R2MCP-->>Client: initialize response
    
    Note over Client,R2MCP: Ready for tool/prompt requests
```

Sources: [README.md:68-131](), [meson.build:114-123]()

## Next Steps

After completing installation and basic configuration:
- See [Integration with AI Clients](#2.4) for client-specific setup details
- See [Supervisor Service Setup](#2.5) to enable tool call mediation
- See [Building from Source](#2.2) for advanced build configurations and troubleshooting

---

