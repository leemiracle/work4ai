<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ida-mcp-rs · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This page guides you through installing `ida-mcp`, configuring your environment, and running your first reverse engineering session with an AI agent. It covers the essential steps needed to integrate `ida-mcp` with AI tools like Claude, Cursor, or Codex for headless IDA Pro analysis.

For detailed installation instructions, see [Installation](#2.1). For environment configuration and IDA Pro setup, see [Prerequisites and Setup](#2.2). For comprehensive tool usage and examples, see [Basic Usage](#2.3).

---

## Quick Start Overview

Getting `ida-mcp` operational involves four steps:

```mermaid
graph LR
    A["1. Install IDA Pro 9.4+<br/>with valid license"]
    B["2. Install ida-mcp<br/>binary"]
    C["3. Configure environment<br/>for library linking"]
    D["4. Add to AI agent<br/>configuration"]
    E["5. Open database and<br/>start analysis"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

**Sources:** [README.md:17-189]()

The following table summarizes platform-specific considerations:

| Platform | IDA Installation Path | Binary Distribution | Library Configuration |
|----------|----------------------|---------------------|----------------------|
| macOS | `/Applications/IDA*.app` | Homebrew or release | Auto-detected via RPATH |
| Linux | `~/ida-pro-9.4` or `/opt/ida-pro-9.4` | Homebrew, Snap, or release | `IDADIR` or `LD_LIBRARY_PATH` |
| Windows | `C:\Program Files\IDA*` | Scoop or release | Add to `PATH` or place in IDA dir |

**Sources:** [README.md:58-138](), [snap/snapcraft.yaml:9-14]()

---

## Prerequisites

Before installing `ida-mcp`, verify you have:

### Required Software

1. **IDA Pro 9.4** (or matching version) with a valid license [README.md:19]().
   - Professional, Home, or Essential editions supported [README.md:73-75]().
   - Hex-Rays decompiler optional but required for `decompile` tools [README.md:183-184]().
   - The version of `ida-mcp` must mirror the IDA Pro version (e.g., `v9.4.x` for IDA 9.4) [README.md:56]().

2. **Platform-specific tooling**
   - **Linux (Snap)**: Requires IDA to be installed in `$HOME` due to strict confinement [snap/snapcraft.yaml:23-26]().
   - **Windows**: Requires `ida.dll` and `idalib.dll` to be discoverable [README.md:122]().

**Sources:** [README.md:17-20](), [README.md:56-57](), [snap/snapcraft.yaml:9-14]()

### Architecture Support

`ida-mcp` is distributed for the following architectures:

```mermaid
graph TB
    subgraph "Supported Platforms"
        macOS["macOS arm64<br/>(Apple Silicon)"]
        Linux["Linux x86_64 & arm64"]
        Windows["Windows x86_64"]
    end
    
    subgraph "IDA Pro SDK"
        IDA["IDA Pro 9.4+ SDK<br/>libida.dylib/so/ida.dll"]
    end
    
    macOS --> IDA
    Linux --> IDA
    Windows --> IDA
```

**Sources:** [README.md:30-40](), [snap/snapcraft.yaml:28-34]()

---

## Installation Methods

For details, see [Installation](#2.1).

### Method 1: Package Managers

- **macOS / Linux (Homebrew)**: `brew install blacktop/tap/ida-mcp` [README.md:25-28]().
- **Windows (Scoop)**: `scoop install blacktop/ida-mcp` [README.md:36-39]().
- **Linux (Snap)**: `snap install ida-mcp` (Note: requires IDA in `$HOME`) [snap/snapcraft.yaml:1-26]().
- **Linux (Nix)**: `nix shell github:blacktop/nur#ida-mcp` [README.md:44-48]().

### Method 2: GitHub Releases

Download platform-specific archives from [GitHub Releases](https://github.com/blacktop/ida-mcp-rs/releases). Archives include `Linux_x86_64`, `Linux_arm64`, `Darwin_arm64`, and `Windows_x86_64`.

**Sources:** [README.md:50](), [snap/snapcraft.yaml:58-64]()

---

## Environment Configuration

For details, see [Prerequisites and Setup](#2.2).

### Library Resolution Flow

The binary requires access to IDA's shared libraries at runtime.

```mermaid
graph TB
    Start["ida-mcp binary launches"]
    AutoDetect{"Standard IDA path<br/>detected?"}
    UsesRPATH["Uses baked RPATH<br/>to load libida"]
    ChecksEnv{"Environment variable<br/>configured?"}
    UsesEnv["Uses DYLD_LIBRARY_PATH<br/>IDADIR or PATH"]
    Fails["Library load failure<br/>Error message"]
    Success["IDA library loaded<br/>Server starts"]
    
    Start --> AutoDetect
    AutoDetect -->|"Yes (macOS/Linux)"| UsesRPATH
    AutoDetect -->|No| ChecksEnv
    ChecksEnv -->|Yes| UsesEnv
    ChecksEnv -->|No| Fails
    UsesRPATH --> Success
    UsesEnv --> Success
```

**Sources:** [README.md:129-138]()

---

## AI Agent Integration

`ida-mcp` implements the Model Context Protocol (MCP), allowing AI agents to call IDA Pro tools as functions.

### Supported AI Agents

```mermaid
graph TB
    subgraph "AI Agent Clients"
        Claude["Claude Code<br/>claude mcp add"]
        Cursor["Cursor IDE<br/>.cursor/mcp.json"]
        Gemini["Gemini CLI"]
    end
    
    subgraph "Transport Layer"
        Stdio["stdio transport<br/>JSON-RPC"]
        Http["HTTP/SSE transport<br/>serve-http"]
    end
    
    subgraph "ida-mcp Server"
        Server["IdaMcpServer"]
    end
    
    Claude --> Stdio
    Cursor --> Stdio
    Gemini --> Stdio
    Stdio --> Server
    Http --> Server
```

**Sources:** [README.md:141-164](), [README.md:190-204]()

---

## Your First Analysis Session

For details, see [Basic Usage](#2.3).

### Basic Workflow

```mermaid
sequenceDiagram
    participant User as "AI Agent"
    participant MCP as "ida-mcp Server"
    participant IDA as "idalib (IDA Pro)"
    
    User->>MCP: open_idb(path: "~/malware")
    MCP->>IDA: Open database
    IDA-->>MCP: Analysis started
    MCP-->>User: Success (Quick return)
    
    User->>MCP: list_functions(limit: 20)
    MCP->>IDA: Query functions
    IDA-->>MCP: Function list
    MCP-->>User: JSON response
    
    User->>MCP: analyze_funcs(background: true)
    MCP-->>User: returns task_id
    
    User->>MCP: task_status(task_id: "analyze-1")
    MCP-->>User: Progress status
```

**Sources:** [README.md:166-188]()

### Example Commands
- `open_idb(path: "...")`: Opens a binary for analysis [README.md:172]().
- `list_functions(limit: 20)`: Retrieves function metadata [README.md:175]().
- `decompile(address: "...")`: Generates C-like pseudocode [README.md:184]().
- `analyze_funcs(background: true)`: Starts full auto-analysis in the background [README.md:180]().
- `tool_catalog(query: "...")`: Semantically searches for available tools [README.md:187]().

**Sources:** [README.md:171-188]()

---

