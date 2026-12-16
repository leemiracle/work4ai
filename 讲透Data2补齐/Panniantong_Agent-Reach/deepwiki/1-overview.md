<!-- source: DeepWiki mcp.deepwiki.com · repo Panniantong/Agent-Reach · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/README_en.md](docs/README_en.md)
- [docs/troubleshooting.md](docs/troubleshooting.md)
- [llms.txt](llms.txt)

</details>



This page introduces Agent Reach: an internet access bridge for AI agents via a single JSON-emitting command-line interface (`agent-reach`), the channel model, the `~/.agent-reach/` state root, the read-only security boundary, and the v1.6 unified-entry rebuild [CHANGELOG.md:26-27](), [llms.txt:3-16](). 

For detailed module-level architecture, see [Architecture](#1.1). For installation and verification steps, see [Getting Started](#1.2).

---

## Core Concepts & The v1.6 Rebuild

Agent Reach acts as a bridge connecting AI agents (such as Claude Code, Codex, and OpenClaw) to platforms that require login walls, specialized search capabilities, or structured parsing (e.g., Bilibili, YouTube, GitHub, V2EX, Xiaohongshu, Twitter/X) [README.md:79-85](), [llms.txt:3-4](). 

The v1.6 architecture introduces several foundational design pillars:
- **Unified Entry**: Agents invoke a single CLI binary (`agent-reach`), routing requests uniformly and emitting a standardized JSON result envelope (`schema_version`, `ok`, `channel`, `action`, `backend`, `items`, `meta`, `error`) [CHANGELOG.md:26-27](), [llms.txt:16]().
- **The Channel Model**: Channels encapsulate platform-specific integrations categorized into `default`, `optional`, and `experimental` tiers [CHANGELOG.md:49](), [llms.txt:22-26]().
- **State Root (`~/.agent-reach/`)**: All binaries, tool versions, isolated browser profiles, cookies, and configuration are consolidated under `~/.agent-reach/` rather than scattering files across the host system [CHANGELOG.md:26-28](), [llms.txt:18-20]().
- **Read-Only Boundary**: Browser sessions and site tool operations execute read-only queries against local user sessions or a dedicated isolated browser (`CloakBrowser`), preserving privacy and avoiding credential harvesting [README.md:94-98](), [CHANGELOG.md:53](), [docs/troubleshooting.md:43-45]().

Sources: [README.md:79-98](), [CHANGELOG.md:26-53](), [llms.txt:3-26](), [docs/troubleshooting.md:43-45]()

---

## System Architecture Bridge

The following diagram maps natural language agent intents and CLI commands down to the exact Python execution entities in the codebase:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL[""Agent Natural Language Request""]
        Cmd[""agent-reach <channel> <action> [args]""]
    end

    subgraph "Code Entity Space"
        CLI[""agent_reach/runtime/cli.py\n(Unified Entrypoint)""]
        Dispatch[""agent_reach/runtime/dispatch.py\n(run_action & Fallback)""]
        Registry[""agent_reach/channels/__init__.py\n(Channel Registry)""]
        BaseChannel[""agent_reach/channels/base.py\n(BaseChannel ABC)""]
        Backend[""agent_reach/backends/\n(clis, cdp, opencli, cloak)""]
    end

    NL --> Cmd
    Cmd --> CLI
    CLI --> Dispatch
    Dispatch --> Registry
    Registry --> BaseChannel
    BaseChannel --> Backend
```
Sources: [CHANGELOG.md:26-62](), [llms.txt:11-17]()

---

## State & Storage Layout

Agent Reach maintains a strict isolation boundary by placing all runtime data under a single state root directory (`~/.agent-reach/`) [CHANGELOG.md:26-27]().

```mermaid
graph TD
    subgraph "State Root Space"
        Root[""~/.agent-reach/""]
        Tools[""tools/\n(Private tool binaries, node, ffmpeg)""]
        Sessions[""sessions/\n(CLI tool login tokens)""]
        Browser[""browser/\n(Dedicated CloakBrowser profile & CDP)""]
        StateJson[""state.json\n(Channels, cooldowns, check evidence)""]
        ConfigYaml[""config.yaml\n(Restricted permissions, API keys)""]
    end

    Root --> Tools
    Root --> Sessions
    Root --> Browser
    Root --> StateJson
    Root --> ConfigYaml
```
Sources: [CHANGELOG.md:26-68](), [docs/troubleshooting.md:72-76]()

---

## Child Pages & Further Reading

- [Architecture](#1.1) — Detailed end-to-end flow from `agent_reach/cli.py` bootstrap to `runtime/cli.py` unified dispatch, channel action backends, URL routing, directory layout (`~/.agent-reach/tools/`, `sessions/`, `state.json`, `config.yaml`), and layer separation (`runtime/`, `channels/`, `backends/`, `utils/`).
- [Getting Started](#1.2) — Instructions for installation via `uv tool install` from release archives, executing `agent-reach setup`, adding optional channels, running diagnostic checks (`doctor`/`check`), and upgrading from v1.5 `pip`/`pipx` installations.

Sources: [CHANGELOG.md:43-57](), [llms.txt:5-10]()

---

