<!-- source: DeepWiki mcp.deepwiki.com · repo HarnessRouter/harnessrouter · extra page MCP Bridging, Plugins and Skills · fetched 2026-11-13 -->

# MCP Bridging, Plugins and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gateway/tests/test_google_provider.py](gateway/tests/test_google_provider.py)
- [gateway/tests/test_plugins.py](gateway/tests/test_plugins.py)
- [runner/aider_driver.py](runner/aider_driver.py)
- [runner/aider_mcp_bridge.py](runner/aider_mcp_bridge.py)
- [runner/dsh_driver.py](runner/dsh_driver.py)
- [runner/hr_dsh_server.mjs](runner/hr_dsh_server.mjs)
- [runner/mcp_bridge.py](runner/mcp_bridge.py)
- [runner/tests/test_aider_driver.py](runner/tests/test_aider_driver.py)
- [runner/tests/test_dsh_driver_gemini_schema.py](runner/tests/test_dsh_driver_gemini_schema.py)
- [runner/tests/test_dsh_normalize.py](runner/tests/test_dsh_normalize.py)
- [runner/tests/test_relay_gemini_schema.py](runner/tests/test_relay_gemini_schema.py)
- [runner/tests/test_uhp_plugins.py](runner/tests/test_uhp_plugins.py)
- [scripts/support-matrix/plugins/run-matrix.py](scripts/support-matrix/plugins/run-matrix.py)

</details>



## Purpose and Scope

This page details how the HarnessRouter runner and gateway implement the Unified Harness Protocol (UHP) specification for plugins, skills, and Model Context Protocol (MCP) servers. It covers the end-to-end lifecycle of workspace hydration: gateway-side manifest validation, runner-side file extraction (`_write_plugins`), stdio launcher generation (`_plugin_launchers`), and remote transport translation via `mcp_bridge.py` and `aider_mcp_bridge.py`.

Sources: [runner/tests/test_uhp_plugins.py:1-121](), [gateway/tests/test_plugins.py:1-141](), [runner/mcp_bridge.py:1-82](), [runner/aider_mcp_bridge.py:1-50]()

---

## Gateway-Side Plugin Manifest Validation and Derivation

When a harness is created or updated with agent plugin packages, the gateway validates each package against the standard Agent Plugins schema (`https://agent-plugins.org/schemas/1.0.0/plugin.schema.json` and `mcp.schema.json`). 

Validation ensures that:
- Every package contains a valid `plugin.json` manifest matching its declared name [gateway/tests/test_plugins.py:112-131]().
- Unknown or outdated schemas are rejected with an `unsupported_plugin_schema` error code, returning the list of supported schemas [gateway/tests/test_plugins.py:118-125]().
- Package files do not use path-traversal sequences (e.g., `../`), which are flagged as `plugin_invalid` [gateway/tests/test_plugins.py:133-138]().
- MCP server declarations within `mcp.json` are parsed, preserving placeholders such as `${PLUGIN_DATA}` and `${PLUGIN_ROOT}` unexpanded at the gateway level so the runner can materialize them [gateway/tests/test_plugins.py:83-94]().

Title: Gateway Plugin Manifest Validation Flow
```mermaid
graph TD
    "PluginPackageInput" -->|"POST /v1/harnesses"| gw_validate_plugin["_validate_plugin_manifest"]
    gw_validate_plugin -->|"Schema 1.0.0 Check"| check_schema{"Schema Valid?"}
    check_schema -->|No| err_unsupported["Raise unsupported_plugin_schema"]
    check_schema -->|Yes| check_path{"Traversal ../ Check"}
    check_path -->|Yes| err_invalid["Raise plugin_invalid"]
    check_path -->|No| store_derivation["Derive plugin metadata & store blob"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [gateway/tests/test_plugins.py:1-141]()

---

## Workspace Materialization (`_write_plugins` and Skills)

At the start of turn execution, the runner materializes plugin packages into the session workspace directory using `_write_plugins(workspace_dir, plugins)` [runner/tests/test_uhp_plugins.py:25-30]().

- **Root Directory**: Files are written to `.harness/plugins/<normalized_plugin_name>/` [runner/tests/test_uhp_plugins.py:25-30]().
- **Data Directory**: A dedicated persistent state directory is provisioned at `.harness/plugin-data/<normalized_plugin_name>/` [runner/tests/test_uhp_plugins.py:25-30]().
- **Stale Cleanup**: On subsequent turns, plugins present in the workspace filesystem that are no longer bound to the harness are automatically purged, while active plugin roots are preserved [runner/tests/test_uhp_plugins.py:114-118]().
- **Skills Extraction**: Skills defined within plugin packages or harness settings are written out via `_write_skills` into agent-specific home directories (e.g., `.harness/home/.claude/skills/`) [runner/tests/test_uhp_plugins.py:119-121]().

Title: Workspace Hydration and Skill Materialization Architecture
```mermaid
graph TD
    "HarnessPluginRequest" -->|"_write_plugins()"| WorkspacePluginRoot["WorkspacePluginRoot .harness/plugins/"]
    "HarnessPluginRequest" -->|"_write_plugins()"| PluginDataDirectory["PluginDataDirectory .harness/plugin-data/"]
    WorkspacePluginRoot --> DotCommandsAndBinaries["DotCommandsAndBinaries"]
    PluginDataDirectory --> StateAndWorkspaces["StateAndWorkspaces"]
    HarnessSkillRequest["HarnessSkillRequest"] -->|"_write_skills()"| AgentSkillsDirectory["AgentSkillsDirectory .harness/home/skills/"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [runner/tests/test_uhp_plugins.py:1-121]()

---

## Plugin Launchers and Environment Substitution (`_plugin_launchers`)

To support stdio-based MCP servers declared inside plugins, the runner transforms relative path commands (e.g., `./bin/tool.sh`) into robust executable wrapper scripts using `_plugin_launchers(workspace_dir, mcp_servers)` [runner/tests/test_uhp_plugins.py:32-46]().

### Key Mechanics of `_plugin_launchers`:
1. **Placeholder Expansion**: Placeholders `${PLUGIN_ROOT}` and `${PLUGIN_DATA}` are dynamically expanded in argument arrays and environment overlays [runner/tests/test_uhp_plugins.py:32-46]().
2. **Environment Protection**: Reserved names such as `PLUGIN_ROOT` and `PLUGIN_DATA` cannot be overridden or injected maliciously through custom environment definitions [runner/tests/test_uhp_plugins.py:67-73]().
3. **Security Constraints**: Working directories (`cwd`) are strictly restricted to reside within either the plugin's root directory or its assigned data directory. Commands attempting to escape via relative traversal (e.g., `../../`) are dropped [runner/tests/test_uhp_plugins.py:48-58]().
4. **Wrapper Scripts**: Generates a local executable shell launcher script (e.g., `.launch-<name>.sh`) that exports the required environment variables and executes the underlying binary [runner/tests/test_uhp_plugins.py:32-46]().

Title: Stdio Launcher Generation and Sanitization Pipeline
```mermaid
graph TD
    RawMCPServerConfig["RawMCPServerConfig"] -->|"_plugin_launchers()"| PathSanitizationAndCheck["PathSanitizationAndCheck"]
    PathSanitizationAndCheck -->|Valid| GenerateLaunchScript["GenerateLaunchScript .launch-probe.sh"]
    PathSanitizationAndCheck -->|EscapingPath| DropOrRefuseServer["DropOrRefuseServer"]
    GenerateLaunchScript --> ExportPluginRootAndData["ExportPluginRootAndData PLUGIN_ROOT / PLUGIN_DATA"]
    ExportPluginRootAndData --> ExecStdioProcess["ExecStdioProcess stdio_server"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [runner/tests/test_uhp_plugins.py:1-121]()

---

## Remote MCP Bridging (`mcp_bridge.py` and `aider_mcp_bridge.py`)

Certain agent CLIs in the container runtime (such as Goose 1.50 or DeepSeek Harness clients) only support local stdio-based MCP servers and cannot natively establish Server-Sent Events (SSE) or streamable HTTP connections. The runner resolves this by instantiating `mcp_bridge.py` as a local stdio adapter [runner/mcp_bridge.py:1-14](). Similarly, Aider relies on `aider_mcp_bridge.py` (invoked as `hr-mcp`) to interface with MCP servers through custom shell tool calls governed by `_Gate` checks [runner/aider_mcp_bridge.py:1-50]().

### Data Flow and Operation:
1. **Environment Setup**: The runner spawns `mcp_bridge.py` configured via environment variables:
   - `HR_MCP_URL`: The remote endpoint URL [runner/mcp_bridge.py:11-14]()
   - `HR_MCP_TRANSPORT`: Specifies either `sse` or `http` (streamable HTTP) [runner/mcp_bridge.py:11-14]()
   - `HR_MCP_HEADERS`: JSON-serialized request headers including authentication tokens [runner/mcp_bridge.py:11-14]()
2. **Session Proxying**: The bridge connects to the remote server using the official Python MCP SDK (`sse_client` or `streamablehttp_client`), initializes a `ClientSession`, and exposes a low-level `Server` instance communicating over standard input/output (`stdio_server`) [runner/mcp_bridge.py:20-77]().
3. **Capabilities Forwarding**: Tools, resources, and prompts are proxied transparently between the agent process and the remote HTTP/SSE server without data loss or truncation [runner/mcp_bridge.py:44-75]().

Sources: [runner/mcp_bridge.py:1-82](), [runner/aider_mcp_bridge.py:1-50]()

---

