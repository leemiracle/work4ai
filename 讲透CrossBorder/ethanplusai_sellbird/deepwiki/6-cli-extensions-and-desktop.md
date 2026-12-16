<!-- source: DeepWiki mcp.deepwiki.com · repo ethanplusai/sellbird · page 6 CLI, Extensions and Desktop · fetched 2026-11-17 -->

# CLI, Extensions and Desktop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/extensions.md](docs/extensions.md)
- [sellbird/cli.py](sellbird/cli.py)
- [sellbird/extensions.py](sellbird/extensions.py)

</details>



## Purpose and Scope
This page provides a high-level overview of user-facing entrypoints into Sellbird that exist outside of the core web dashboard. These entrypoints include the command-line interface (CLI) for process and configuration management, the extension registry and Model Context Protocol (MCP) server for deep integrations and coding agent workflows, and the desktop tray application for background operation. 

For comprehensive technical details, implementation specifics, and parameter listings, please refer to the child pages:
- Command Line Interface: See [Command Line Interface](#6.1)
- Extensions and MCP Server: See [Extensions and MCP Server](#6.2)
- Desktop Tray and Login Item: See [Desktop Tray and Login Item](#6.3)

---

```mermaid
title "User Entrypoints Architecture"
graph TD
    User["User Interaction"] --> CLI["sellbird.cli:main"]
    User --> Tray["sellbird.tray"]
    User --> MCP["sellbird.mcp_server"]
    
    CLI --> Install["sellbird.cli:cmd_install"]
    CLI --> Setup["sellbird.cli:cmd_setup"]
    CLI --> Run["sellbird.cli:cmd_run"]
    CLI --> Train["sellbird.cli:cmd_train"]
    CLI --> Ext["sellbird.extensions:Registry"]

    Run --> Heartbeat["sellbird.main:main"]
    Train --> Trainer["sellbird.trainer:Trainer"]
    Ext --> Plugins["sellbird.extensions:ExtensionError"]
```
Sources: `[sellbird/cli.py:1-183](), [sellbird/extensions.py:1-156]()`

---

## 6.1. Command Line Interface
The command-line interface serves as the primary administrative driver for Sellbird installations. Implemented using standard library argument parsing, `sellbird.cli` manages environment diagnostics, Python version safety checks, dependency installation, and interactive setup initialization [sellbird/cli.py:1-137]().

Key subcommands supported by the CLI include environment initialization via `sellbird setup`, heartbeat execution via `sellbird run`, website assimilation via `sellbird train`, and standard input/output MCP bridging via `sellbird mcp` [sellbird/cli.py:125-183](). For deep dives into status reporting, outbox reviews, suppressions handling, and process PID file management, refer to [Command Line Interface](#6.1).

Sources: `[sellbird/cli.py:1-183]()`

---

## 6.2. Extensions and MCP Server
Sellbird exposes an extension mechanism allowing separate Python packages to augment core capabilities without requiring source patches [sellbird/extensions.py:1-23](). Extensions register through standard `importlib.metadata` entry points under the `sellbird.extensions` group, supplying a callback function that receives a `Registry` instance [sellbird/extensions.py:33-38](), `[docs/extensions.md:22-31]()`.

```mermaid
title "Extension Hook Registration Flow"
graph TD
    EP["importlib.metadata:entry_points"] --> Reg["sellbird.extensions:Registry"]
    Reg --> Router["Registry.add_router()"]
    Reg --> Tick["Registry.add_tick_step()"]
    Reg --> Cmd["Registry.add_cli_command()"]
    Reg --> Rule["Registry.add_send_rule()"]
    Reg --> Header["Registry.add_send_headers()"]
    Reg --> MCP["Registry.add_mcp_tools()"]
    Reg --> Mail["Registry.add_mailbox_connection()"]
```
Sources: `[sellbird/extensions.py:58-145](), [docs/extensions.md:1-68]()`

Through the `Registry` class defined in `sellbird.extensions`, plugins can inject FastAPI `APIRouter` instances, schedule periodic `TickStep` routines into the heartbeat cycle, declare custom CLI commands, register send validation rules, and expose MCP server tools for external coding agents [sellbird/extensions.py:58-145](). For full specifications on registry hooks, entry-point definitions, and `mcp_install` mechanics, see [Extensions and MCP Server](#6.2).

Sources: `[sellbird/extensions.py:1-156](), [docs/extensions.md:1-91]()`

---

## 6.3. Desktop Tray and Login Item
To support persistent background operations without keeping a terminal window open, Sellbird includes desktop integration modules. Built around libraries like `pystray`, the system tray application provides a lightweight menu bar presence for inspecting runtime status, toggling the heartbeat loop, and launching the local web dashboard.

The desktop component also manages operating system login item registrations to ensure unattended availability across system reboots, with cross-platform support tailored for macOS and Windows environments. For detailed implementations of the tray menu callbacks, startup registrations, and platform-specific background handlers, see [Desktop Tray and Login Item](#6.3).

---

