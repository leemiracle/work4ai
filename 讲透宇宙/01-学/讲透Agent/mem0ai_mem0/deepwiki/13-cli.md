<!-- source: DeepWiki mcp.deepwiki.com · repo mem0ai/mem0 · page 13 CLI · fetched 2026-11-13 -->

# CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [cli/node/package.json](cli/node/package.json)
- [cli/node/pnpm-lock.yaml](cli/node/pnpm-lock.yaml)
- [cli/node/src/backend/base.ts](cli/node/src/backend/base.ts)
- [cli/node/src/backend/platform.ts](cli/node/src/backend/platform.ts)
- [cli/node/src/commands/memory.ts](cli/node/src/commands/memory.ts)
- [cli/node/src/config.ts](cli/node/src/config.ts)
- [cli/node/src/index.ts](cli/node/src/index.ts)
- [cli/node/src/telemetry.ts](cli/node/src/telemetry.ts)
- [cli/node/telemetry-sender.cjs](cli/node/telemetry-sender.cjs)
- [cli/node/tests/option-parity.test.ts](cli/node/tests/option-parity.test.ts)
- [cli/node/tests/platform-backend.test.ts](cli/node/tests/platform-backend.test.ts)
- [cli/python/pyproject.toml](cli/python/pyproject.toml)
- [cli/python/src/mem0_cli/__init__.py](cli/python/src/mem0_cli/__init__.py)
- [cli/python/src/mem0_cli/app.py](cli/python/src/mem0_cli/app.py)
- [cli/python/src/mem0_cli/backend/base.py](cli/python/src/mem0_cli/backend/base.py)
- [cli/python/src/mem0_cli/backend/platform.py](cli/python/src/mem0_cli/backend/platform.py)
- [cli/python/src/mem0_cli/commands/memory.py](cli/python/src/mem0_cli/commands/memory.py)
- [cli/python/src/mem0_cli/config.py](cli/python/src/mem0_cli/config.py)
- [cli/python/src/mem0_cli/telemetry.py](cli/python/src/mem0_cli/telemetry.py)
- [cli/python/src/mem0_cli/telemetry_sender.py](cli/python/src/mem0_cli/telemetry_sender.py)
- [cli/python/tests/test_agent_mode.py](cli/python/tests/test_agent_mode.py)
- [cli/python/tests/test_config.py](cli/python/tests/test_config.py)
- [cli/python/tests/test_option_parity.py](cli/python/tests/test_option_parity.py)
- [docs/changelog/sdk.mdx](docs/changelog/sdk.mdx)

</details>



This wiki page provides an overview of the Mem0 command-line interface (CLI), available in both Python (`mem0-cli` package) and Node.js (`@mem0/cli` package) [cli/python/pyproject.toml:6-8](), [cli/node/package.json:2-4](). The CLI serves as a unified operational layer for managing memories, inspecting entities, configuring credentials, and driving AI agent loops directly from the terminal or via programmatic subprocesses [cli/python/src/mem0_cli/app.py:23-32](), [cli/node/src/index.ts:26-26]().

As a parent page, this document outlines the core architecture and high-level capabilities of the CLI. For deep technical details, installation options, command reference, and agent loop behaviors, refer to the child pages:
- [CLI Installation and Commands](#13.1)
- [CLI Configuration and Agent Mode](#13.2)

---

## Overview and Architecture

The Mem0 CLI provides complete option parity across its Python (`mem0_cli.app:app`) and TypeScript (`cli/node/src/index.ts`) implementations [cli/python/pyproject.toml:6-42](), [cli/node/package.json:2-8](). Both clients leverage the `PlatformBackend` to communicate with the hosted Mem0 platform API (`api.mem0.ai`), handling authentication, payload marshaling, and notice interceptions [cli/python/src/mem0_cli/backend/platform.py:19-35](), [cli/node/src/backend/platform.ts:25-38]().

### System Interaction Map

The following diagram details how the entrypoints, configuration managers, and backends interact with the underlying platform endpoints.

**CLI Entity Mapping**
```mermaid
graph TD
    subgraph "CLI Entrypoints"
        P_APP["mem0_cli.app:app"]
        N_INDEX["cli/node/src/index.ts"]
    end

    subgraph "Logic and State"
        CONFIG["load_config() / save_config()"]
        BACKEND["PlatformBackend"]
    end

    subgraph "Platform API Entities"
        MEM["Memories<br/>(/v3/memories/add/ & /v3/memories/search/)"]
        ENT["Entities<br/>(/v2/entities/)"]
        EVT["Events<br/>(/v1/event/)"]
    end

    P_APP -- "uses" --> CONFIG
    N_INDEX -- "uses" --> CONFIG
    P_APP -- "instantiates" --> BACKEND
    N_INDEX -- "instantiates" --> BACKEND
    
    BACKEND -- "POST /v3/memories/add/" --> MEM
    BACKEND -- "POST /v3/memories/search/" --> MEM
    BACKEND -- "GET /v2/entities/" --> ENT
    BACKEND -- "GET /v1/event/" --> EVT
```
Sources: [cli/python/src/mem0_cli/app.py:23-32](), [cli/node/src/index.ts:26-26](), [cli/python/src/mem0_cli/config.py:1-25](), [cli/node/src/config.js:1-50](), [cli/python/src/mem0_cli/backend/platform.py:19-35](), [cli/node/src/backend/platform.ts:25-38]()

---

## Installation and Commands

The CLI supports complete memory lifecycle operations (`init`, `add`, `search`, `list`, `get`, `update`, `delete`) as well as specialized administrative groupings (`config`, `entity`, `event`) [cli/python/src/mem0_cli/app.py:23-55](), [cli/node/src/index.ts:149-172](). Both implementations ensure that flags, arguments, and JSON schemas remain identical across runtimes [cli/python/tests/test_option_parity.py:1-67](), [cli/node/tests/option-parity.test.ts:1-50]().

For a complete breakdown of all available subcommands, argument parsers, and command-line options, see [CLI Installation and Commands](#13.1).

Sources: [cli/python/pyproject.toml:6-42](), [cli/node/package.json:2-8](), [cli/python/src/mem0_cli/app.py:23-55](), [cli/node/src/index.ts:149-172]()

---

## Configuration and Agent Mode

Local configuration is persisted securely at `~/.mem0/config.json`, storing API keys, base URLs, and default scoping attributes (`user_id`, `agent_id`, `app_id`, `run_id`) [cli/python/src/mem0_cli/config.py:19-48](), [cli/node/src/config.js:1-50](). 

To support autonomous LLM tool-calling loops, the CLI provides an Agent Mode via the `--agent` or `--json` flags [cli/python/src/mem0_cli/app.py:217-232](), [cli/node/src/index.ts:102-107](). When active, `is_agent_mode()` suppresses interactive spinners and terminal formatting, returning structured JSON envelopes and injecting the `X-Mem0-Caller-Type: agent` header into `PlatformBackend` requests [cli/python/src/mem0_cli/backend/platform.py:37-41](), [cli/node/src/backend/platform.ts:51-54]().

**CLI Execution Flow**
```mermaid
flowchart LR
    START(["CommandInvoked"]) --> LOAD_CFG["load_config()"]
    LOAD_CFG --> CHECK_MODE{"is_agent_mode()?"}
    
    subgraph "Execution"
        CHECK_MODE -- "Yes" --> SET_STATE["set_agent_mode(true)"]
        CHECK_MODE -- "No" --> UI["Render Spinners/Colors"]
        SET_STATE --> REQ["PlatformBackend._request()"]
        UI --> REQ
    end
    
    REQ --> OUT{"Output Selector"}
    OUT -- "JSON/Agent" --> STDOUT["Structured JSON Output"]
    OUT -- "Text" --> TABLE["Rich Terminal Tables"]
```
Sources: [cli/python/src/mem0_cli/app.py:229-232](), [cli/node/src/index.ts:102-107](), [cli/python/src/mem0_cli/backend/platform.py:37-41](), [cli/node/src/backend/platform.ts:51-54]()

For comprehensive documentation on configuration schema management, precedence rules, telemetry options, and agent tool loops, see [CLI Configuration and Agent Mode](#13.2).

---

