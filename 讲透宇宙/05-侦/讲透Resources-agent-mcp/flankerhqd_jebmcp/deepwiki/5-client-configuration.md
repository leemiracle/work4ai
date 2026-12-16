<!-- source: DeepWiki mcp.deepwiki.com · repo flankerhqd/jebmcp · page 5 Client Configuration · fetched 2026-11-16 -->

# Client Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.roo/mcp.json](.roo/mcp.json)
- [README.md](README.md)
- [sample_cline_mcp_settings.json](sample_cline_mcp_settings.json)

</details>



## Purpose and Scope

This page documents the configuration files used by external AI-powered clients (RooCode, Cline, Cursor) to connect to the jebmcp system. It covers the common JSON schema, server launch parameters, timeout settings, and permission models.

For specific setup instructions for each client, see:
- RooCode setup: [RooCode Configuration](#5.1)
- Cline setup: [Cline Configuration](#5.2)
- Schema field reference: [Configuration Schema Reference](#5.3)
- Permission system details: [Permission Model](#5.4)

For information about the FastMCP server that these configurations launch, see [FastMCP Server](#3).

---

## Configuration File Locations

Each client uses a JSON configuration file to specify how to launch and interact with the jebmcp MCP server:

| Client | Configuration File | Format |
|--------|-------------------|--------|
| RooCode | `.roo/mcp.json` | Project-level configuration |
| Cline | `sample_cline_mcp_settings.json` | User/project configuration |
| Cursor | Similar to Cline | User/project configuration |

**Configuration File Structure**

```mermaid
graph TB
    subgraph "Configuration File"
        ROOT["mcpServers object"]
        JEB["jeb server entry"]
        
        ROOT --> JEB
        
        subgraph "Server Entry Fields"
            CMD["command: 'uv'"]
            ARGS["args: ['--directory', 'jeb-mcp/src/jeb_mcp', 'run', 'server.py']"]
            TIMEOUT["timeout: 1800"]
            DISABLED["disabled: false"]
            AUTO["autoApprove: [method names]"]
            ALLOW["alwaysAllow: [method names]"]
        end
        
        JEB --> CMD
        JEB --> ARGS
        JEB --> TIMEOUT
        JEB --> DISABLED
        JEB --> AUTO
        JEB --> ALLOW
    end
    
    subgraph "Launched Process"
        UV["uv package manager"]
        SERVER["server.py FastMCP server"]
        STDIO["stdio transport"]
    end
    
    CMD --> UV
    ARGS --> UV
    UV --> SERVER
    SERVER --> STDIO
    
    subgraph "Client Process"
        CLIENT["RooCode/Cline/Cursor"]
        MCP_CLIENT["MCP client library"]
    end
    
    CLIENT --> MCP_CLIENT
    MCP_CLIENT <--> STDIO
```

Sources: [README.md:1-132](), [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

## Common Configuration Schema

All clients use a similar JSON structure to configure the jebmcp server. The configuration is nested under the `mcpServers` object with a server name key (typically `"jeb"`).

**Basic Configuration Example**

```json
{
  "mcpServers": {
    "jeb": {
      "command": "uv",
      "args": [
        "--directory",
        "jeb-mcp/src/jeb_mcp",
        "run",
        "server.py"
      ],
      "timeout": 1800,
      "disabled": false,
      "autoApprove": [
        "ping",
        "check_connection",
        "get_manifest",
        "get_class_decompiled_code"
      ]
    }
  }
}
```

Sources: [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

## Server Launch Configuration

### Command Field

The `command` field specifies the executable used to launch the FastMCP server. Both provided configurations use `"uv"`, the modern Python package manager.

```json
"command": "uv"
```

The `uv` command must be installed on the system and available in the PATH. See the uv installation guide at https://docs.astral.sh/uv/getting-started/installation/.

### Arguments Field

The `args` field specifies command-line arguments passed to `uv`. The standard configuration uses:

```json
"args": [
  "--directory",
  "jeb-mcp/src/jeb_mcp",
  "run",
  "server.py"
]
```

**Argument Breakdown:**

| Argument | Purpose |
|----------|---------|
| `--directory` | Sets the working directory for uv |
| `jeb-mcp/src/jeb_mcp` | Path to the directory containing `server.py` (relative to config file) |
| `run` | uv command to execute a Python script |
| `server.py` | The FastMCP server script to execute |

**Path Variations Between Clients:**

The directory path may vary depending on where the configuration file is located:

- RooCode (`.roo/mcp.json`): `"jeb-mcp/src/jeb_mcp"`
- Cline (`sample_cline_mcp_settings.json`): `"jebmcp/src/jeb_mcp"` (note the hyphen difference)

The path must be correct relative to the location of the configuration file.

**Server Launch Flow**

```mermaid
sequenceDiagram
    participant Client as "RooCode/Cline/Cursor"
    participant OS as "Operating System"
    participant UV as "uv process"
    participant Server as "server.py<br/>(FastMCP)"
    participant JEB as "JEB Plugin<br/>(localhost:16161)"
    
    Client->>OS: "Read mcpServers.jeb config"
    Client->>OS: "Spawn process: uv --directory jeb-mcp/src/jeb_mcp run server.py"
    OS->>UV: "Start uv with args"
    UV->>UV: "Change to jeb-mcp/src/jeb_mcp"
    UV->>UV: "Resolve Python environment"
    UV->>Server: "Execute server.py"
    Server->>Server: "Initialize FastMCP instance"
    Server->>Client: "Ready signal via stdio"
    
    Note over Client,Server: "Client and server communicate via stdio (JSON-RPC)"
    
    Client->>Server: "MCP tool call (stdio)"
    Server->>JEB: "HTTP POST to localhost:16161/mcp"
    JEB-->>Server: "JSON-RPC response"
    Server-->>Client: "MCP response (stdio)"
```

Sources: [README.md:56-106](), [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

## Timeout Configuration

The `timeout` field specifies the maximum time (in seconds) to wait for the server to start before considering it failed.

```json
"timeout": 1800
```

**Timeout Value: 1800 seconds (30 minutes)**

This long timeout is necessary because:

1. **APK Loading**: Opening and parsing large APK files can take several minutes
2. **Decompilation**: Decompiling complex methods involves heavy computation
3. **Initial Analysis**: JEB Pro may perform extensive initial analysis on first load
4. **Multiple Operations**: Clients may perform batch operations that take extended time

**Timeout Behavior:**

- If the server fails to respond within 1800 seconds, the client considers it unresponsive
- The timeout applies to the initial server startup, not individual API calls
- Individual MCP tool calls may also have their own timeouts

Sources: [.roo/mcp.json:11](), [sample_cline_mcp_settings.json:11]()

---

## Disabled Flag

The `disabled` field controls whether the server configuration is active:

```json
"disabled": false
```

| Value | Behavior |
|-------|----------|
| `false` | Server is enabled and will be started when needed |
| `true` | Server configuration is ignored; client will not attempt to connect |

This flag allows temporarily disabling the jebmcp server without removing its configuration.

Sources: [.roo/mcp.json:12](), [sample_cline_mcp_settings.json:12]()

---

## Permission Lists

Client configurations include permission lists that control which MCP tools can be invoked automatically without user confirmation.

### autoApprove List

The `autoApprove` field lists methods that can be called automatically by the client without requiring explicit user permission for each invocation.

**Standard autoApprove Configuration:**

```json
"autoApprove": [
  "ping",
  "check_connection",
  "get_manifest",
  "get_all_exported_activities",
  "get_exported_activities_count",
  "get_an_exported_activity_by_index",
  "get_class_decompiled_code",
  "get_method_decompiled_code",
  "get_method_overrides",
  "get_method_callers",
  "get_superclass",
  "get_interfaces",
  "get_class_methods",
  "get_class_fields",
  "rename_class_name",
  "rename_method_name",
  "rename_field_name"
]
```

**Coverage:** Both RooCode and Cline configurations auto-approve nearly all 16 available methods, including potentially destructive operations like `rename_class_name`.

### alwaysAllow List (RooCode Only)

RooCode includes an additional `alwaysAllow` field with similar contents:

```json
"alwaysAllow": [
  "check_connection",
  "get_class_decompiled_code",
  "get_class_fields",
  "ping",
  "get_manifest",
  "get_all_exported_activities",
  "get_exported_activities_count",
  "get_an_exported_activity_by_index",
  "get_method_decompiled_code",
  "get_method_callers",
  "get_method_overrides",
  "get_superclass",
  "get_interfaces",
  "get_class_methods",
  "rename_class_name",
  "rename_method_name",
  "rename_class_field"
]
```

**Note:** The `alwaysAllow` list contains `"rename_class_field"` instead of `"rename_field_name"` in the RooCode configuration.

**Permission Model Diagram**

```mermaid
graph TB
    subgraph "Client Request Flow"
        USER["User/AI Agent Request"]
        CLIENT["MCP Client Logic"]
        CHECK_AUTO["Check autoApprove list"]
        CHECK_ALLOW["Check alwaysAllow list<br/>(RooCode only)"]
        PROMPT["Prompt user for approval"]
        EXECUTE["Execute MCP tool call"]
    end
    
    USER --> CLIENT
    CLIENT --> CHECK_AUTO
    
    CHECK_AUTO -->|"Method in autoApprove"| EXECUTE
    CHECK_AUTO -->|"Method not in autoApprove"| CHECK_ALLOW
    
    CHECK_ALLOW -->|"Method in alwaysAllow"| EXECUTE
    CHECK_ALLOW -->|"Method not in alwaysAllow"| PROMPT
    
    PROMPT -->|"User approves"| EXECUTE
    PROMPT -->|"User denies"| CANCEL["Cancel request"]
    
    subgraph "Tool Categories"
        READ["Read-only operations<br/>get_*, ping, check_connection"]
        WRITE["Write operations<br/>rename_*"]
    end
    
    EXECUTE -.->|"Most calls are"| READ
    EXECUTE -.->|"Some calls are"| WRITE
```

**Security Implications:**

The permissive default configuration grants automatic approval to all operations, including:

- **Read operations**: Safe queries that retrieve data
- **Write operations**: `rename_class_name`, `rename_method_name`, `rename_field_name` that modify APK metadata

This design assumes a **trusted environment** where the client and user have full authorization to analyze and modify target APK files. For more details, see [Permission Model](#5.4).

Sources: [.roo/mcp.json:13-50](), [sample_cline_mcp_settings.json:13-31]()

---

## Method Name Variations

Different client configurations use slightly different method names for the same operation:

| Operation | RooCode (`autoApprove`) | RooCode (`alwaysAllow`) | Cline |
|-----------|------------------------|------------------------|-------|
| Rename field | `rename_field_name` | `rename_class_field` | `rename_class_field` |

Both variations refer to the same underlying API method. The server accepts both names. This inconsistency exists in the provided sample configurations.

Sources: [.roo/mcp.json:30-49](), [sample_cline_mcp_settings.json:30]()

---

## Complete Configuration Comparison

**RooCode Configuration (`.roo/mcp.json`)**

```mermaid
graph LR
    subgraph "RooCode Config"
        R_CMD["command: 'uv'"]
        R_ARGS["args: jeb-mcp/src/jeb_mcp"]
        R_TIMEOUT["timeout: 1800"]
        R_AUTO["autoApprove: 17 methods"]
        R_ALLOW["alwaysAllow: 17 methods"]
    end
    
    subgraph "Cline Config"
        C_CMD["command: 'uv'"]
        C_ARGS["args: jebmcp/src/jeb_mcp"]
        C_TIMEOUT["timeout: 1800"]
        C_AUTO["autoApprove: 17 methods"]
        C_NO_ALLOW["alwaysAllow: not present"]
    end
    
    subgraph "Shared Features"
        SHARED["Both use uv<br/>Both have 1800s timeout<br/>Both auto-approve all methods"]
    end
    
    R_CMD -.-> SHARED
    C_CMD -.-> SHARED
    
    subgraph "Differences"
        DIFF1["Path: jeb-mcp vs jebmcp"]
        DIFF2["RooCode has alwaysAllow"]
        DIFF3["Method name: rename_field_name vs rename_class_field"]
    end
    
    R_ARGS -.-> DIFF1
    C_ARGS -.-> DIFF1
    R_ALLOW -.-> DIFF2
```

**Key Differences:**

| Feature | RooCode | Cline |
|---------|---------|-------|
| Path format | `jeb-mcp/src/jeb_mcp` | `jebmcp/src/jeb_mcp` |
| `alwaysAllow` field | Present (17 methods) | Not present |
| Field rename method | `rename_field_name` (autoApprove)<br/>`rename_class_field` (alwaysAllow) | `rename_class_field` |

**Shared Features:**

- Both use `uv` as the command
- Both set timeout to 1800 seconds
- Both auto-approve nearly identical method lists
- Both are functionally equivalent despite minor differences

Sources: [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34](), [README.md:32-127]()

---

## Configuration Validation Checklist

Before using a client configuration, verify:

1. **Path correctness**: The `--directory` argument points to the directory containing `server.py`, relative to the config file location
2. **uv installation**: The `uv` command is installed and available in PATH
3. **JEB plugin running**: The MCP.py plugin is loaded in JEB Pro and listening on `localhost:16161`
4. **Permission completeness**: All required methods are listed in `autoApprove` or `alwaysAllow`
5. **Timeout sufficiency**: 1800 seconds is recommended for complex APK analysis

**Validation Flow**

```mermaid
graph TB
    START["Start Validation"]
    
    CHECK_UV["Verify: uv installed<br/>Run: uv --version"]
    CHECK_PATH["Verify: server.py exists<br/>at configured path"]
    CHECK_JEB["Verify: JEB plugin running<br/>curl localhost:16161/mcp"]
    CHECK_PERMS["Verify: Required methods<br/>in autoApprove list"]
    
    START --> CHECK_UV
    CHECK_UV -->|"Success"| CHECK_PATH
    CHECK_UV -->|"Failure"| ERR_UV["Install uv from<br/>docs.astral.sh"]
    
    CHECK_PATH -->|"Success"| CHECK_JEB
    CHECK_PATH -->|"Failure"| ERR_PATH["Fix --directory path<br/>in configuration"]
    
    CHECK_JEB -->|"Success"| CHECK_PERMS
    CHECK_JEB -->|"Failure"| ERR_JEB["Start JEB Pro<br/>Run MCP.py script"]
    
    CHECK_PERMS -->|"Success"| READY["Configuration Ready"]
    CHECK_PERMS -->|"Failure"| ERR_PERMS["Add missing methods<br/>to autoApprove"]
```

Sources: [README.md:8-23]()

---

## Troubleshooting Configuration Issues

Common configuration problems and solutions:

| Problem | Symptom | Solution |
|---------|---------|----------|
| Incorrect path | Server fails to start, "file not found" error | Verify `--directory` path is relative to config file location |
| Missing uv | "command not found: uv" | Install uv from https://docs.astral.sh/uv/ |
| JEB not running | Connection timeout, "Connection refused" | Start JEB Pro and execute MCP.py script |
| Method not approved | Client prompts for permission | Add method name to `autoApprove` list |
| Port conflict | Server starts but cannot connect | Verify nothing else is using port 16161 |

For detailed troubleshooting steps, see [Connection Issues](#8.1).

Sources: [README.md:1-132](), [.roo/mcp.json:1-53](), [sample_cline_mcp_settings.json:1-34]()

---

