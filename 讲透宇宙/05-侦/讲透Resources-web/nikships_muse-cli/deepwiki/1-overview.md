<!-- source: DeepWiki mcp.deepwiki.com · repo nikships/muse-cli · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/hero.webp](assets/hero.webp)
- [assets/how-it-works.webp](assets/how-it-works.webp)
- [src/muse_cli/__init__.py](src/muse_cli/__init__.py)
- [src/muse_cli/__main__.py](src/muse_cli/__main__.py)
- [src/muse_cli/desc0.bin](src/muse_cli/desc0.bin)

</details>



## Purpose and Scope

`muse-cli` is a Python command-line client designed to interact with a personal `muse.ai` AI agent directly from the terminal [README.md:5-21](). It enables users to chat, monitor events, download files, and manage side chats, feeds, goals, ideas, and sessions without opening a browser [AGENTS.md:5-7](). 

This page serves as a parent overview of the `muse-cli` architecture and repository structure. For detailed installation guides, see [Installation and Getting Started](#1.1). For configuration files and environment variable references, see [Configuration and Environment Variables](#1.2).

Sources: `README.md:5-21`, `AGENTS.md:5-7`

---

## High-Level Architecture

The system bridges user inputs to a personal virtual machine (VM) via an authenticated, encrypted protocol stack. The client parses commands via Python's `argparse`, retrieves authentication tokens using browser cookies, establishes a secure WebSocket transport using the **Noise-XX** protocol framework, and frames messages using Protocol Buffers.

### System Architecture and Code Mapping

```mermaid
graph TD
    UserCLI["User CLI Entrypoint\nsrc/muse_cli/cli.py:main"] --> AuthLayer["Auth & Cookie Exporter\nsrc/muse_cli/browsers.py:load_cookies"]
    AuthLayer --> GatewayClient["Gateway Client\nsrc/muse_cli/gateway.py:Gateway"]
    GatewayClient --> NoiseTransport["Noise-XX WebSocket\nsrc/muse_cli/gateway.py:_read_frame"]
    NoiseTransport --> PersonalVM["Personal VM Gateway\n(Noise-XX / Protobuf)"]
    
    subgraph PythonClient ["muse-cli Python Package"]
        UserCLI
        AuthLayer
        GatewayClient
        NoiseTransport
    end
```
*Figure 1: High-level request lifecycle mapping natural language interactions to specific code entities.*

When a user executes a command, `src/muse_cli/cli.py` invokes corresponding command handlers (`cmd_*`) [AGENTS.md:21-23](). These handlers utilize the `Gateway` class defined in `src/muse_cli/gateway.py` to interact with the backend [AGENTS.md:26-27]().

### Protocol Flow

```mermaid
graph LR
    Command["src/muse_cli/cli.py:cmd_*"] --> TokenCheck["src/muse_cli/gateway.py:Gateway.auth"]
    TokenCheck --> FrameEncoding["src/muse_cli/desc0.bin\nNoiseTransportFrame"]
    FrameEncoding --> WebSocketSend["WebSocket Transport\nsrc/muse_cli/gateway.py"]
```
*Figure 2: Protocol framing pipeline connecting CLI routines to encrypted transport blocks.*

Sources: `AGENTS.md:21-27`, `src/muse_cli/cli.py:1-3`, `src/muse_cli/gateway.py:1-40`

---

## Repository Layout

The codebase is organized into modular Python scripts for CLI parsing, gateway communication, browser extraction, and UI launching, alongside a TypeScript frontend for the full-screen terminal user interface (TUI).

| Path | Description |
| :--- | :--- |
| `src/muse_cli/cli.py` | Argparse setup (`main()`), command dispatchers (`cmd_*`), and configuration loading [AGENTS.md:21-23]() |
| `src/muse_cli/browsers.py` | macOS-only direct extraction of cookies from Chromium browsers [AGENTS.md:24-25]() |
| `src/muse_cli/gateway.py` | `Gateway` client managing tokens, Noise transport, requests, and subscriptions [AGENTS.md:26-27]() |
| `src/muse_cli/chat.py` | Interactive plain text REPL (`muse-cli chat`) [AGENTS.md:28-29]() |
| `src/muse_cli/tui.py` | Python launcher for the Bun/OpenTUI full-screen interface [AGENTS.md:30-32]() |
| `src/muse_cli/tui/` | TypeScript full-screen app built on OpenTUI and Bun [AGENTS.md:33-37]() |
| `src/muse_cli/update.py` | Daily PyPI update check and `muse-cli update` routine [AGENTS.md:38-39]() |
| `src/muse_cli/skill.py` | Skill installation utility copying `SKILL.md` to `~/.agents/skills` [AGENTS.md:40-43]() |
| `tests/` | Unit testing suite using `unittest` with network mocking [AGENTS.md:49-68]() |

Sources: `AGENTS.md:21-59`

---

## Child Pages

For more detailed information, refer to the following child documentation pages:

- [Installation and Getting Started](#1.1) — Covers `install.sh` bootstrapping, `uv`/`pipx` installation methods, first-run authentication export, verification steps, environment variables, and the configuration directory layout.
- [Configuration and Environment Variables](#1.2) — Covers `config.json`, `cookies.txt`, `chat.json`, `update.json`, the `MUSE_*` environment variable reference, and process exit codes.

Sources: `README.md:36-100`, `AGENTS.md:60-110`

---

