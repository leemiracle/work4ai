<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 7 Client Integration · fetched 2026-11-16 -->

# Client Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/client/disconnect.go](cmd/docker-mcp/client/disconnect.go)
- [docs/generator/reference/docker_mcp_client_connect.yaml](docs/generator/reference/docker_mcp_client_connect.yaml)
- [docs/generator/reference/docker_mcp_client_disconnect.yaml](docs/generator/reference/docker_mcp_client_disconnect.yaml)
- [docs/generator/reference/mcp_client.md](docs/generator/reference/mcp_client.md)
- [docs/generator/reference/mcp_client_connect.md](docs/generator/reference/mcp_client_connect.md)
- [docs/generator/reference/mcp_client_disconnect.md](docs/generator/reference/mcp_client_disconnect.md)
- [img/client/goose.png](img/client/goose.png)
- [img/client/kiro.svg](img/client/kiro.svg)
- [pkg/client/config.yml](pkg/client/config.yml)
- [pkg/client/config_test.go](pkg/client/config_test.go)
- [pkg/client/testdata/add_del/kiro-append/after-add.json](pkg/client/testdata/add_del/kiro-append/after-add.json)
- [pkg/client/testdata/list/opencode.json](pkg/client/testdata/list/opencode.json)
- [pkg/workingset/import_test.go](pkg/workingset/import_test.go)

</details>



This document explains how AI clients (such as VSCode, Claude Desktop, Cursor, and others) integrate with the Docker MCP Gateway. Client integration enables AI applications to discover and use MCP servers managed by the gateway through standardized configuration mechanisms.

**Scope**: This page covers the architecture and mechanisms for connecting AI clients to the gateway. For detailed configuration file structure, see [Client Configuration System](#7.1). For a complete list of supported clients and their specifics, see [Supported Clients](#7.2). For command-line operations, see [Client Connect and Disconnect](#7.3).

## Overview

Client integration in the MCP Gateway allows AI applications to connect to the gateway using the MCP protocol's stdio transport. The gateway acts as a multiplexer, providing access to multiple MCP servers through a single connection point. Clients are configured to execute `docker mcp gateway run` as an MCP server, which starts the gateway and exposes all enabled servers through the unified interface.

The system supports two configuration scopes:
- **System (Global)**: Configuration files stored in user home directories that apply system-wide.
- **Project (Local)**: Configuration files stored in project directories (e.g., `.vscode/mcp.json`).

Sources: [pkg/client/config.yml:1-329]()

## Configuration Architecture

The following diagram shows how client configurations are structured and processed:

```mermaid
graph TB
    ConfigYML["config.yml<br/>Client Definitions"]
    
    subgraph "Configuration Scopes"
        SystemCfg["System Clients<br/>~/.config, ~/Library, %APPDATA%"]
        ProjectCfg["Project Clients<br/>.vscode/, .cursor/, .mcp.json"]
    end
    
    subgraph "Client Categories"
        ClaudeFamily["Claude Family<br/>claude-desktop, claude-code"]
        IDEFamily["IDE Family<br/>vscode, cursor, zed"]
        TerminalFamily["Terminal Family<br/>continue, goose, crush"]
        OtherFamily["Other Clients<br/>cline, kiro, gemini, lmstudio, etc."]
    end
    
    subgraph "Processing Layer"
        YQProcessor["yqProcessor<br/>Parse/Modify Configs"]
        GlobalProc["GlobalCfgProcessor<br/>System-wide operations"]
        LocalProc["LocalCfgProcessor<br/>Project operations"]
    end
    
    subgraph "Operations"
        ListOp["List Operation<br/>Parse MCP servers"]
        SetOp["Set Operation<br/>Add gateway entry"]
        DelOp["Del Operation<br/>Remove gateway entry"]
    end
    
    ConfigYML --> SystemCfg
    ConfigYML --> ProjectCfg
    
    SystemCfg --> ClaudeFamily
    SystemCfg --> IDEFamily
    SystemCfg --> TerminalFamily
    SystemCfg --> OtherFamily
    
    ProjectCfg --> IDEFamily
    
    ClaudeFamily --> YQProcessor
    IDEFamily --> YQProcessor
    TerminalFamily --> YQProcessor
    OtherFamily --> YQProcessor
    
    YQProcessor --> GlobalProc
    YQProcessor --> LocalProc
    
    GlobalProc --> ListOp
    GlobalProc --> SetOp
    GlobalProc --> DelOp
    
    LocalProc --> ListOp
    LocalProc --> SetOp
    LocalProc --> DelOp
```

**Client Configuration System Architecture**

Sources: [pkg/client/config.yml:1-329](), [pkg/client/config_test.go:289-304]()

## Client Definition Structure

Each client is defined in [pkg/client/config.yml]() with the following structure:

| Field | Description |
|-------|-------------|
| `displayName` | Human-readable name shown in UI |
| `source` | Download URL for the client |
| `icon` | URL to client's icon/logo |
| `installCheckPaths` | Paths to check if client is installed (OS-specific) |
| `paths.linux` | Config file paths for Linux |
| `paths.darwin` | Config file paths for macOS |
| `paths.windows` | Config file paths for Windows |
| `yq.list` | yq expression to parse MCP server list |
| `yq.set` | yq expression to add gateway entry |
| `yq.del` | yq expression to remove gateway entry |

The `yq` expressions use the yq command-line tool's syntax to manipulate JSON/YAML configuration files. These expressions are executed with variables:
- `$NAME`: The server name (e.g., "MCP_DOCKER")
- `$JSON`: The server configuration object
- `$SIMPLE_NAME`: Simplified name without special characters

Sources: [pkg/client/config.yml:1-20](), [pkg/client/config.yml:63-65]()

## Configuration Processing Flow

The following diagram illustrates how client configurations are read, modified, and written:

```mermaid
graph LR
    subgraph "Read Path"
        ClientFile["Client Config File<br/>JSON/YAML/JSONC"]
        ParseContent["Parse Content<br/>yq.list expression"]
        MCPLists["MCPJSONLists<br/>STDIOServers, SSEServers, HTTPServers"]
    end
    
    subgraph "Modify Path"
        ModifyOp["Connect/Disconnect<br/>Command"]
        YQSet["yq.set or yq.del<br/>expression"]
        MCPServer["MCPServerSTDIO<br/>command, args, env"]
    end
    
    subgraph "Write Path"
        UpdatedContent["Updated Content<br/>Modified JSON/YAML"]
        WriteFile["Write to File<br/>Preserve format"]
    end
    
    ClientFile --> ParseContent
    ParseContent --> MCPLists
    
    ModifyOp --> YQSet
    YQSet --> MCPServer
    MCPServer --> ClientFile
    
    ClientFile --> UpdatedContent
    UpdatedContent --> WriteFile
```

**Configuration Read-Modify-Write Flow**

The system preserves the original file format (JSON, YAML, or JSONC) and handles environment variable expansion. For example, paths like `$HOME/.config/claude` are resolved to actual locations at runtime.

Sources: [pkg/client/config_test.go:15-167](), [pkg/client/config_test.go:180-287]()

## Client Types and Supported Clients

### System (Global) Clients

System clients are configured in user home directories and apply system-wide. These clients include:

| Client | Display Name | Config Path (macOS) |
|--------|-------------|---------------------|
| `claude-desktop` | Claude Desktop | `~/Library/Application Support/Claude/claude_desktop_config.json` [pkg/client/config.yml:2-13]() |
| `claude-code` | Claude Code | `~/.claude.json` [pkg/client/config.yml:20-34]() |
| `cline` | Cline | `~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json` [pkg/client/config.yml:42-58]() |
| `continue` | Continue.dev | `~/.continue/config.yaml` [pkg/client/config.yml:66-77]() |
| `cursor` | Cursor | `~/.cursor/mcp.json` [pkg/client/config.yml:84-95]() |
| `vscode` | Visual Studio Code | `~/Library/Application Support/Code/User/mcp.json` [pkg/client/config.yml:102-114]() |
| `gemini` | Gemini CLI | `~/.gemini/settings.json` [pkg/client/config.yml:121-132]() |
| `goose` | Goose | `~/.config/goose/config.yaml` [pkg/client/config.yml:139-150]() |
| `lmstudio` | LM Studio | `~/.cache/lm-studio/mcp.json` [pkg/client/config.yml:169-184]() |
| `opencode` | OpenCode | `~/.config/opencode/opencode.json` [pkg/client/config.yml:192-200]() |
| `zed` | Zed | `~/.config/zed/settings.json` [pkg/client/config.yml:256-267]() |
| `kiro` | Kiro | `~/.kiro/settings/mcp.json` [pkg/client/config.yml:226-237]() |

Sources: [pkg/client/config.yml:2-286]()

### Project (Local) Clients

Project clients are configured in project directories and only apply to that specific project:

| Client | Display Name | Project File |
|--------|--------------|--------------|
| `cursor` | Cursor | `.cursor/mcp.json` [pkg/client/config.yml:288-296]() |
| `vscode` | Visual Studio Code | `.vscode/mcp.json` [pkg/client/config.yml:297-305]() |
| `claude-code` | Claude Code | `.mcp.json` [pkg/client/config.yml:306-314]() |
| `kiro` | Kiro | `.kiro/settings/mcp.json` [pkg/client/config.yml:315-323]() |

Sources: [pkg/client/config.yml:288-328]()

## Configuration Format Variations

Different clients use different configuration formats. The following table summarizes the variations:

| Client | Format | Root Key | Transport Field |
|--------|--------|----------|----------------|
| Claude Desktop/Code | JSON | `.mcpServers` | Implicit (stdio) [pkg/client/config.yml:17-19]() |
| Cursor | JSON | `.mcpServers` | Implicit (stdio) [pkg/client/config.yml:99-101]() |
| VSCode | JSON | `.servers` | Explicit: `{"type":"stdio"}` [pkg/client/config.yml:118-120]() |
| Continue.dev | YAML | `.mcpServers` (array) | Implicit (stdio) [pkg/client/config.yml:81-83]() |
| Zed | JSON/JSONC | `.context_servers` | Custom: `{"source":"custom"}` [pkg/client/config.yml:272-274]() |
| Goose | YAML | `.extensions` | `"type": "stdio"` [pkg/client/config.yml:153-168]() |
| OpenCode | JSON | `.mcp` | `"type": "local"` [pkg/client/config.yml:206-214]() |

Sources: [pkg/client/config.yml:16-214]()

## MCPServerSTDIO Structure

When connecting a client to the gateway, an `MCPServerSTDIO` entry is added with the following structure:

```go
type MCPServerSTDIO struct {
    Name    string            // e.g., "MCP_DOCKER"
    Command string            // e.g., "docker"
    Args    []string          // e.g., ["mcp", "gateway", "run"]
    Env     map[string]string // Optional environment variables
}
```

For clients connecting to the gateway, the typical configuration is:
- **Name**: `MCP_DOCKER` (or custom name)
- **Command**: `docker`
- **Args**: `["mcp", "gateway", "run"]` or `["mcp", "gateway", "run", "--profile", "<profile-id>"]`

Sources: [pkg/client/config_test.go:28-33](), [pkg/client/testdata/list/opencode.json:4-8]()

## Profile-Based Client Discovery

Clients can be configured to use specific profiles by including the `--profile` flag in their gateway command. The system can identify which clients are using which profiles by parsing their configurations:

```mermaid
graph TB
    FindProfile["FindClientsByProfile<br/>Search Operation"]
    
    subgraph "Client Configs"
        CursorCfg["Cursor Config<br/>args: [mcp, gateway, run, --profile, test]"]
        ClaudeCfg["Claude Config<br/>args: [mcp, gateway, run, --profile, test]"]
        ZedCfg["Zed Config<br/>args: [mcp, gateway, run]"]
    end
    
    subgraph "Profile Detection"
        ParseArgs["Parse Args<br/>Extract --profile value"]
        MatchProfile["Match Against<br/>Target Profile"]
        DefaultCheck["Check for Default<br/>No --profile flag"]
    end
    
    subgraph "Results"
        MatchedClients["Matched Clients<br/>Using target profile"]
        DefaultClients["Default Clients<br/>Using default profile"]
    end
    
    FindProfile --> CursorCfg
    FindProfile --> ClaudeCfg
    FindProfile --> ZedCfg
    
    CursorCfg --> ParseArgs
    ClaudeCfg --> ParseArgs
    ZedCfg --> DefaultCheck
    
    ParseArgs --> MatchProfile
    MatchProfile --> MatchedClients
    DefaultCheck --> DefaultClients
```

**Profile-Based Client Discovery Flow**

The `matchesProfile` function in the codebase determines if a client configuration matches a given profile by examining the gateway command arguments.

Sources: [pkg/client/config_test.go:306-433]()

## Connect and Disconnect Operations

The `docker mcp client connect` and `docker mcp client disconnect` commands modify client configuration files to add or remove the gateway entry.

### Connect Operation

When connecting a client:
1. Resolve the client's configuration file path based on OS.
2. Read the existing configuration.
3. Execute the `yq.set` expression to add the gateway entry.
4. Write the modified configuration back to the file.

### Disconnect Operation

When disconnecting a client:
1. Resolve the client's configuration file path based on OS.
2. Read the existing configuration.
3. Execute the `yq.del` expression to remove the gateway entry.
4. Write the modified configuration back to the file.

Both operations support the `--global` flag to choose between system and project configurations.

Sources: [cmd/docker-mcp/client/disconnect.go:10-22](), [docs/generator/reference/docker_mcp_client_connect.yaml:1-42](), [docs/generator/reference/docker_mcp_client_disconnect.yaml:1-42]()

## Installation Detection

The system can detect whether a client is installed by checking for the presence of files or directories specified in `installCheckPaths`:

```mermaid
graph LR
    CheckInstall["Check Installation"]
    
    subgraph "Check Paths"
        MacPath["/Applications/Claude.app"]
        WinPath["$AppData\\Claude\\"]
        LinuxPath["~/.config/Code"]
    end
    
    subgraph "Detection Logic"
        PathExists["Path Exists?"]
        OSMatch["OS Matches?"]
        VarExpansion["Expand Variables<br/>$HOME, $APPDATA, etc."]
    end
    
    subgraph "Result"
        IsInstalled["IsInstalled: true"]
        NotInstalled["IsInstalled: false"]
    end
    
    CheckInstall --> MacPath
    CheckInstall --> WinPath
    CheckInstall --> LinuxPath
    
    MacPath --> VarExpansion
    WinPath --> VarExpansion
    LinuxPath --> VarExpansion
    
    VarExpansion --> OSMatch
    OSMatch --> PathExists
    
    PathExists --> IsInstalled
    PathExists --> NotInstalled
```

**Client Installation Detection Flow**

The `installCheckPaths` field supports environment variable expansion (e.g., `$HOME`, `$APPDATA`, `$CLAUDE_CONFIG_DIR`) to locate client installations across different environments.

Sources: [pkg/client/config.yml:6-9](), [pkg/client/config.yml:106-109]()

## Command Reference

The client integration system provides three main commands:

| Command | Description | Flags |
|---------|-------------|-------|
| `docker mcp client connect <client>` | Add gateway to client config | `--global`, `--quiet` [docs/generator/reference/mcp_client_connect.md:4-11]() |
| `docker mcp client disconnect <client>` | Remove gateway from client config | `--global`, `--quiet` [docs/generator/reference/mcp_client_disconnect.md:4-11]() |
| `docker mcp client ls` | List all detected clients and their status | N/A [docs/generator/reference/mcp_client_ls.md:1-12]() |

The `<client>` argument must be one of the supported client identifiers (e.g., `claude-desktop`, `cursor`, `vscode`).

For detailed command documentation, see [Client Connect and Disconnect](#7.3).

Sources: [docs/generator/reference/mcp_client.md:1-17](), [docs/generator/reference/mcp_client_connect.md:1-15](), [docs/generator/reference/mcp_client_disconnect.md:1-15]()

## Integration with Gateway Runtime

When a client connects to the gateway via the stdio transport, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Client as "AI Client<br/>(VSCode, Claude, etc.)"
    participant Gateway as "MCP Gateway<br/>docker mcp gateway run"
    participant ConfigLoader as "Configuration Loader"
    participant Profile as "Profile Database"
    participant Servers as "MCP Servers"
    
    Client->>Gateway: Execute stdio command
    Gateway->>ConfigLoader: Load configuration
    ConfigLoader->>Profile: Read active profile
    Profile-->>ConfigLoader: Profile data
    ConfigLoader->>Gateway: Server definitions
    Gateway->>Servers: Initialize connections
    Gateway-->>Client: MCP protocol (stdin/stdout)
    Client->>Gateway: tools/list request
    Gateway-->>Client: Aggregated tool list
    Client->>Gateway: tools/call request
    Gateway->>Servers: Route to specific server
    Servers-->>Gateway: Tool result
    Gateway-->>Client: Return result
```

**Client-Gateway Communication Flow**

The gateway aggregates capabilities from all enabled servers and presents them as a unified MCP interface to the client. For more details on gateway runtime, see [Gateway Runtime](#3.1).

Sources: [pkg/client/config.yml:1-20](), [pkg/client/testdata/list/opencode.json:1-10]()

---

