<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/kimi-cli · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/theme/EvolutionBanner.vue](docs/.vitepress/theme/EvolutionBanner.vue)
- [docs/.vitepress/theme/index.ts](docs/.vitepress/theme/index.ts)
- [docs/.vitepress/theme/style.css](docs/.vitepress/theme/style.css)
- [docs/en/guides/getting-started.md](docs/en/guides/getting-started.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/zh/guides/getting-started.md](docs/zh/guides/getting-started.md)
- [docs/zh/index.md](docs/zh/index.md)

</details>



This page serves as a high-level guide for new users to install Kimi Code CLI, configure authentication, and understand basic usage patterns and execution modes. For deep technical details, refer to the respective child pages linked throughout this document.

> [!IMPORTANT]
> **Kimi Code CLI is archived and has evolved into [Kimi Code](https://github.com/MoonshotAI/kimi-code)**. New users should install Kimi Code directly, which handles configuration and session migration automatically [README.md:6-10](), [docs/en/guides/getting-started.md:3-5]().

---

## Installation and Setup

Kimi Code CLI supports installation via multiple channels, including installation scripts, `uv`, standalone binaries, and source checkouts [README.md:16-28](), [docs/en/guides/getting-started.md:33-41](). Initial setup involves configuring the application directory structure under `~/.kimi/` and executing the authentication flow.

For detailed instructions on installation methods across platforms, virtual environment requirements, and initial configuration steps, see [Installation and Setup](#2.1).

### Execution Entry Points and Code Mapping

```mermaid
graph TD
    NL_Shell[""Start Interactive Shell (kimi)""] --> Code_Main[""CLIEntry.main()""]
    NL_Web[""Launch Browser UI (kimi web)""] --> Code_Web[""CLIEntry.web()""]
    NL_ACP[""Run ACP Server (kimi acp)""] --> Code_ACP[""CLIEntry.acp()""]
    Code_Main --> Runtime[""KimiCLI.create()""]
    Code_Web --> Runtime
    Code_ACP --> Runtime
```
Sources: [README.md:86-98](), [docs/en/guides/getting-started.md:33-41]()

---

## Interactive Shell Basics

Shell mode provides an interactive REPL where users can converse with the AI agent using natural language or toggle directly into shell command mode [README.md:65-72](). File context can be attached dynamically using `@` path mentions.

For comprehensive details on prompt modes, file attachments, and switching between agent and shell modes, see [Interactive Shell Basics](#2.2).

Sources: [README.md:63-72](), [docs/en/guides/getting-started.md:17-21]()

---

## Command-Line Options Reference

The `kimi` CLI exposes various subcommands and flags for controlling operational modes, such as `kimi web` for browser UI, `kimi vis` for visualization, `kimi acp` for IDE integration, and `kimi mcp` for Model Context Protocol management [README.md:86-155](), [docs/en/guides/getting-started.md:17-21]().

For a complete reference of all flags, arguments, and execution modifiers across different subcommands, see [Command-Line Options Reference](#2.3).

### Data Directory Structure Mapping

```mermaid
graph TB
    NL_Dir[""User Configuration Directory (~/.kimi/)""] --> Code_Config[""config.toml: load_config()""]
    NL_Dir --> Code_MCP[""mcp.json: load_mcp_config()""]
    NL_Dir --> Code_Creds[""credentials/: OAuthTokenStorage""]
    NL_Dir --> Code_Sessions[""sessions/: SessionManager""]
```
Sources: [README.md:30](), [docs/en/guides/getting-started.md:43]()

---

## Slash Commands Reference

Session control and auxiliary functions are managed via slash commands entered directly into the prompt [docs/en/guides/getting-started.md:62-80](). These are categorized into shell-level utilities and soul-level agent behaviors, including commands like `/login`, `/init`, `/yolo`, and `/btw`.

For a comprehensive reference of all available slash commands and their behavior, see [Slash Commands Reference](#2.4).

Sources: [docs/en/guides/getting-started.md:62-80]()

---

## Keyboard Shortcuts

Shell mode supports various keyboard shortcuts for operational efficiency, such as toggling agent and shell modes (`Ctrl-X`), accessing plan mode (`Shift-Tab`), or managing history and context panels [README.md:67]().

For a complete list of keyboard shortcuts available in interactive shell mode, see [Keyboard Shortcuts](#2.5).

Sources: [README.md:67]()

---

