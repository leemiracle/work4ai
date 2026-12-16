<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 5 Authentication Framework · fetched 2026-11-16 -->

# Authentication Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MCP.md](MCP.md)
- [cli/commands/auth/__init__.py](cli/commands/auth/__init__.py)
- [cli/commands/auth/analyze.py](cli/commands/auth/analyze.py)
- [cli/commands/auth/login.py](cli/commands/auth/login.py)
- [cli/helpers/auth/_errors.py](cli/helpers/auth/_errors.py)
- [cli/helpers/auth/_generation.py](cli/helpers/auth/_generation.py)
- [cli/helpers/auth/_runtime.py](cli/helpers/auth/_runtime.py)
- [cli/helpers/auth/_usage.py](cli/helpers/auth/_usage.py)
- [tests/auth/test_analyze_logout.py](tests/auth/test_analyze_logout.py)

</details>



The Authentication Framework in Spectral is an LLM-driven subsystem designed to automate the discovery, acquisition, and maintenance of API credentials. Unlike traditional tools that require manual header configuration, Spectral analyzes captured traffic to generate standalone Python scripts that can perform interactive logins and handle token refreshes.

This framework bridges the gap between raw network traces and the **MCP Server**, ensuring that AI agents can execute tools against authenticated endpoints without manual intervention.

## System Overview

The auth subsystem operates through a multi-stage lifecycle: analysis of traces, generation of a handler script, interactive credential acquisition, and automated runtime management.

### The Auth Artifacts
For every application managed by Spectral, the framework maintains two primary files in the application's storage directory [MCP.md:31-46]():
1.  `auth_acquire.py`: An LLM-generated Python script containing logic to login and refresh tokens [MCP.md:53]().
2.  `token.json`: A persisted `TokenState` object containing active headers, body parameters, and expiration metadata [MCP.md:54]().

### High-Level Auth Flow
The following diagram illustrates the transition from trace analysis to a working authenticated state.

**Auth Lifecycle: From Traces to Tokens**
```mermaid
graph TD
    subgraph "Natural Language & Analysis Space"
        A["Capture Bundle"] --> B["spectral auth analyze"]
        B --> C["auth-instructions.j2 Prompt"]
        C --> D["LLM (Conversation)"]
    end

    subgraph "Code Entity Space"
        D --> E["auth_acquire.py"]
        E --> F["acquire_token()"]
        F --> G["token.json (TokenState)"]
        G --> H["MCP Tool Execution"]
    end

    subgraph "Runtime Maintenance"
        H --> I["get_auth() Cascade"]
        I --> J["refresh_token()"]
        J --> G
    end
```
Sources: [cli/commands/auth/analyze.py:42-59](), [cli/helpers/auth/_usage.py:14-36](), [MCP.md:31-46]()

---

## Auth Script Generation
The generation process uses the `Conversation` engine to analyze a `CaptureBundle` and produce a Python script (`auth_acquire.py`). This script must export specific functions that Spectral's runtime can call.

*   **Discovery**: The LLM identifies whether the app uses Bearer tokens, Cookies, Custom Headers, or OAuth2 by inspecting the `Timeline` of traces [cli/commands/auth/analyze.py:52-59]().
*   **Validation Loop**: Generated scripts are not trusted immediately. The framework attempts to execute the script in a sandbox. If a `SyntaxError` or runtime `AuthScriptError` occurs, the traceback is fed back to the LLM for correction in a retry loop (up to 10 attempts) [cli/commands/auth/analyze.py:118-192]().
*   **NoAuth Handling**: If the LLM determines no authentication is required, it returns a `NO_AUTH` sentinel, and no script is generated [cli/helpers/auth/_generation.py:14-21]().

For details on the LLM prompt and the retry logic, see **[Auth Script Generation](#5.1)**.

Sources: [cli/commands/auth/analyze.py:34-112](), [cli/helpers/auth/_generation.py:9-42]()

---

## Token Management and Runtime
Once a script is generated, the framework manages the "Auth Cascade"—a prioritized logic flow used by the MCP server to ensure every request is signed.

### The Auth Cascade
When a tool is called, the system executes the following logic in `get_auth()` [cli/helpers/auth/_usage.py:14-36]():
1.  **Check Persistence**: Load `token.json` and check if `expires_at` is still in the future [cli/helpers/auth/_usage.py:64-69]().
2.  **Auto-Refresh**: If expired but a `refresh_token` exists, call the script's `refresh_token()` function [cli/helpers/auth/_usage.py:39-47]().
3.  **Interactive Login**: If no token exists, prompt the user to run `spectral auth login`, which executes `acquire_token()` [cli/commands/auth/login.py:14-29]().

### Code Entity Interaction
The runtime uses `ModuleType` to dynamically load the generated script and inject helper utilities for user interaction.

**Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Storage"
        Script["auth_acquire.py"]
        State["token.json"]
    end

    subgraph "cli.helpers.auth._runtime"
        Module["call_auth_module_source()"]
        Prompt["_cached_prompt()"]
    end

    subgraph "cli.formats.mcp_tool"
        TState["TokenState Class"]
    end

    Script --> Module
    Module --> TState
    TState --> State
    Module -.-> Prompt
```
Sources: [cli/helpers/auth/_runtime.py:41-83](), [cli/helpers/auth/_usage.py:71-86](), [cli/formats/mcp_tool.py:1-20]()

### Key Components
| Component | Function / Class | Description |
| :--- | :--- | :--- |
| **Persistence** | `TokenState` | Pydantic model storing headers, body_params, and expiry [cli/helpers/auth/_usage.py:71-86](). |
| **Execution** | `call_auth_module` | Loads the script and injects `prompt_text`, `prompt_secret`, and `tell_user` helpers [cli/helpers/auth/_runtime.py:62-70](). |
| **Management** | `spectral auth login` | CLI command to trigger interactive acquisition [cli/commands/auth/login.py:14-29](). |

For details on token persistence and the execution environment, see **[Token Management and Runtime](#5.2)**.

Sources: [cli/helpers/auth/_runtime.py:23-38](), [cli/helpers/auth/_usage.py:14-36](), [cli/commands/auth/login.py:1-44]()

---

